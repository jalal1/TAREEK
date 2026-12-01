# SPDX-License-Identifier: GPL-3.0-or-later
"""External passenger traffic: E-I/I-E tours and E-E through trips.

Method (external-station practice, NCHRP Report 716 ch. 4.10):

1. Stations = network links on the region boundary (stations.py). Their HPMS
   car volumes give the shares between the stations and, by default, the level.
2. Totals = NextGen NHTS OD vehicle trips per weekday, by partner zone and
   purpose (nextgen.py). E-E trips = NextGen pairs whose line passes over the
   region. With ``external.total_source = 'stations'`` (default) all totals are
   multiplied by one factor so that the inbound crossings equal the station
   car volume x the weekday factor; when less than
   ``external.min_hpms_volume_share`` (0.5) of the station volume has HPMS
   data, the NextGen totals are used as they are ('nextgen').
3. Station choice: for each direction, a partner x station matrix is balanced
   (IPF) so that the rows equal the NextGen partner totals and the columns
   equal the station shares. The seed exp(kappa*(cos(dtheta)-1)) prefers the
   stations in the direction of the partner, seen from the region centroid.
   Through trips use this matrix. Tours use it too with
   ``external.station_choice = 'bearing'`` (default). With the option
   'route' (item 55; rejected as default 2026-11-30: TC 5% A/B made two
   of three near-boundary expressway stations worse) the tours are drawn as before (points 4-5),
   then they exchange stations: each tour gets a station by a logit on
   outside time + free-flow network time to its inside end, balanced to the
   station shares minus the through trips (routes.py). The inside ends and
   the trip lengths stay; only the entry road changes.
4. Tours: inbound and outbound trips of one partner and purpose form
   (in+out)/2 tours. A share v of the tours is made by visitors (station ->
   internal activity -> station), the rest by residents (home -> outside ->
   home). v for work = LODES E-I / (E-I + I-E); v for non-work = config
   (default 0.5; NextGen cannot tell residents from visitors).
5. Internal end: the trip length L is drawn from the partner's NextGen vehicle
   distance mix. The internal end is drawn by attraction among the points
   that are not farther from the station than L minus the shortest outside
   part (station -> nearest partner county centroid).
   Visitors: work -> jobs,
   non-work -> jobs + residents; residents: their home -> residents. A
   visitor leaves by the outbound station of its entry crossing
   (``external.visitor_exit = 'paired'``; 'partner' draws the exit again from
   the partner's station shares, the first version).
6. Times: (go, back) pairs of survey home-based car tours: the departures of
   the first and the last long leg, from a tour whose longest leg is in the
   same NextGen distance group as the trip (``external.tour_times =
   'by_band'``; the first version, 'long_tours', used every tour with a leg
   of at least ``tour_min_miles`` and its first and last leg). The time
   outside the region is added at the external speed. Through trips:
   departure times of survey car trips of at least ``through_min_miles``.

The agents are a subpopulation ("external") with car legs only; MATSim may
re-route them but not change their mode or times.
"""

from __future__ import annotations

import json
import logging
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from data_sources.base_survey_trip import BaseSurveyTrip
from models.external.nextgen import (BAND_EDGES_MI, KM_PER_MILE, PURPOSE_NONWORK, PURPOSE_WORK,
                                     ExternalTotals, Partner, compute_totals)
from models.external.stations import INBOUND, OUTBOUND, Station, build_stations

logger = logging.getLogger(__name__)

ACT_STATION = 'ext_station'
ACT_HOME = 'ext_home'
ACT_WORK = 'ext_work'
ACT_OTHER = 'ext_other'
ACTIVITY_TYPES = (ACT_STATION, ACT_HOME, ACT_WORK, ACT_OTHER)
# Survey activities that make a work tour (Work and WorkRelated).
WORK_ACTIVITIES = BaseSurveyTrip.WORK_ACTIVITIES

#: NHTS 2022 car-driver trips of 10 miles or more: Mon-Fri mean / 7-day mean
#: (measured 1.10 for 10-25 mi, 1.02 for 25-50 mi, 0.94 for 50+ mi).
DEFAULT_WEEKDAY_FACTOR = 1.05

#: external.total_source: 'stations' (default) = the level from the HPMS car
#: volumes at the boundary stations; 'nextgen' = the NextGen totals as they are.
TOTAL_SOURCE_STATIONS = 'stations'
TOTAL_SOURCE_NEXTGEN = 'nextgen'
TOTAL_SOURCES = (TOTAL_SOURCE_STATIONS, TOTAL_SOURCE_NEXTGEN)
#: external.min_hpms_volume_share: below this HPMS share of the station volume,
#: 'stations' falls back to 'nextgen'.
DEFAULT_MIN_HPMS_VOLUME_SHARE = 0.5


class ExternalConfigError(ValueError):
    """The config cannot give a valid external stream."""


# ---------------------------------------------------------------------------
# Survey inputs
# ---------------------------------------------------------------------------

def _seconds(col: pd.Series) -> pd.Series:
    if pd.api.types.is_datetime64_any_dtype(col):
        return col.dt.hour * 3600 + col.dt.minute * 60 + col.dt.second
    if pd.api.types.is_numeric_dtype(col):
        return col.astype(float)
    t = pd.to_datetime(col, errors='coerce')
    return t.dt.hour * 3600 + t.dt.minute * 60 + t.dt.second


def survey_occupancy(survey: pd.DataFrame, min_miles: float = 10.0) -> Optional[float]:
    """Persons per car trip (drivers 'Car' + passengers 'Ride') for long trips."""
    if survey is None or survey.empty or 'mode_type' not in survey:
        return None
    s = survey[pd.to_numeric(survey['distance_miles'], errors='coerce') >= min_miles]
    w = pd.to_numeric(s.get('trip_weight', 1.0), errors='coerce').fillna(0.0)
    drv = w[s['mode_type'] == 'Car'].sum()
    pas = w[s['mode_type'] == 'Ride'].sum()
    if drv <= 0 or (s['mode_type'] == 'Car').sum() < 50:
        return None
    return float((drv + pas) / drv)


VISITOR_EXIT_PAIRED = 'paired'
VISITOR_EXIT_PARTNER = 'partner'
VISITOR_EXIT_MODES = (VISITOR_EXIT_PAIRED, VISITOR_EXIT_PARTNER)


def paired_outbound(st_in: Sequence[Station], st_out: Sequence[Station],
                    max_km: float = 2.0) -> List[Optional[int]]:
    """For each inbound station, the index of the nearest outbound station
    (the other direction of the same crossing), or None when none is within
    ``max_km``."""
    if not st_out:
        return [None] * len(st_in)
    xy_out = np.array([[s.x, s.y] for s in st_out], dtype=float)
    out: List[Optional[int]] = []
    for s in st_in:
        d = np.sqrt(((xy_out - np.array([s.x, s.y])) ** 2).sum(axis=1)) / 1000.0
        k = int(d.argmin())
        out.append(k if d[k] <= max_km else None)
    return out


#: external.station_choice: 'bearing' (default) = the station by the partner's
#: direction, then the inside end around the station; 'route' (option) = the
#: tours are drawn as for 'bearing', then they exchange stations by a balanced
#: logit on travel time (models/external/routes.py).
STATION_CHOICE_ROUTE = 'route'
STATION_CHOICE_BEARING = 'bearing'
STATION_CHOICE_MODES = (STATION_CHOICE_ROUTE, STATION_CHOICE_BEARING)

TOUR_TIMES_BY_BAND = 'by_band'
TOUR_TIMES_LONG = 'long_tours'
TOUR_TIME_MODES = (TOUR_TIMES_BY_BAND, TOUR_TIMES_LONG)
#: A leg of a tour is "long" (it carries the boundary crossing) when it is at
#: least this share of the tour's longest leg.
LONG_LEG_SHARE = 0.5


@dataclass
class TourTimes:
    """Sampler of (go, back) crossing-leg departure times per purpose, and a
    through-trip departure sampler.

    With ``groups`` (mode 'by_band'), a tour is drawn among the survey tours
    whose longest leg is in the same distance group as the external trip.
    """
    tours: Dict[str, np.ndarray]           # purpose -> (n, 2) seconds
    tour_w: Dict[str, np.ndarray]
    through: np.ndarray
    through_w: np.ndarray
    max_leg: Optional[Dict[str, np.ndarray]] = None     # purpose -> (n,) miles
    groups: Optional[Dict[str, List[Tuple[float, float]]]] = None

    def tour(self, purpose: str, rng, trip_miles: Optional[float] = None) -> Tuple[float, float]:
        t, w = self.tours[purpose], self.tour_w[purpose]
        if self.groups is not None and trip_miles is not None:
            for lo, hi in self.groups[purpose]:
                if lo <= trip_miles < hi:
                    m = (self.max_leg[purpose] >= lo) & (self.max_leg[purpose] < hi)
                    t, w = t[m], w[m] / w[m].sum()
                    break
        i = rng.choice(len(t), p=w)
        return float(t[i, 0]), float(t[i, 1])

    def through_departure(self, rng) -> float:
        return float(self.through[rng.choice(len(self.through), p=self.through_w)])


def distance_groups(max_leg: np.ndarray, weights: np.ndarray, min_tours: int,
                    edges: Sequence[float] = BAND_EDGES_MI) -> List[Tuple[float, float]]:
    """NextGen distance bands, merged upward until each group has min_tours
    tours; a short top tail joins the group below it. The last group is open."""
    groups: List[List[float]] = []
    lo = float(edges[0])
    for hi in list(edges[1:-1]) + [math.inf]:
        n = int(((max_leg >= lo) & (max_leg < hi) & (weights > 0)).sum())
        if n >= min_tours:
            groups.append([lo, hi])
            lo = hi
    if not groups:
        return [(0.0, math.inf)]
    groups[-1][1] = math.inf                # the tail (< min_tours) joins the last group
    groups[0][0] = 0.0
    return [(a, b) for a, b in groups]


def survey_tour_times(survey: pd.DataFrame, tour_min_miles: float, through_min_miles: float,
                      min_tours: int = 30, mode: str = TOUR_TIMES_BY_BAND) -> Tuple[TourTimes, Dict]:
    """Home-based car tours from the survey trips: the crossing times.

    ``mode='long_tours'`` (the first version): tours with a leg of at least
    ``tour_min_miles``; the times are the departures of the first and the last
    leg. Measured 2026-11-29 (Madison, Twin Cities): every external trip,
    also a 300 km one, got the times of a 25-50 mile tour, plus the drive time
    outside the region; the planned return crossings were 37% in 18-24 h and
    all crossings 20-21%, against 15-18% at the count links near the boundary.

    ``mode='by_band'`` (default): every home-based car tour, with the
    distance of its longest leg; the external trip draws a tour of its own
    NextGen distance group (``distance_groups``). The times are the
    departures of the first and the last LONG leg (at least half of the
    longest leg), which is where the boundary is crossed, not of a short
    first or last stop near home.
    """
    if mode not in TOUR_TIME_MODES:
        raise ExternalConfigError(f"external.tour_times must be one of {TOUR_TIME_MODES}, got {mode!r}")
    by_band = mode == TOUR_TIMES_BY_BAND
    s = survey.copy()
    s['_t'] = _seconds(s['depart_time'])
    s['_d'] = pd.to_numeric(s['distance_miles'], errors='coerce')
    s['_w'] = pd.to_numeric(s.get('trip_weight', 1.0), errors='coerce').fillna(0.0)
    s = s[s['_t'].notna()].sort_values(['person_id', '_t'])
    tours = {PURPOSE_WORK: [], PURPOSE_NONWORK: []}
    weights = {PURPOSE_WORK: [], PURPOSE_NONWORK: []}
    legs_max = {PURPOSE_WORK: [], PURPOSE_NONWORK: []}
    for _, g in s.groupby('person_id', sort=False):
        o = g['origin_purpose'].to_numpy()
        d = g['destination_purpose'].to_numpy()
        t = g['_t'].to_numpy()
        dist = g['_d'].to_numpy()
        modes = g['mode_type'].to_numpy()
        w = g['_w'].to_numpy()
        i = 0
        n = len(g)
        while i < n:
            if o[i] == 'Home' and d[i] != 'Home':
                j = i
                while j < n and d[j] != 'Home':
                    j += 1
                if j < n:
                    dl = dist[i:j + 1]
                    mx = float(np.nanmax(dl)) if np.isfinite(dl).any() else 0.0
                    if (modes[i] == 'Car' and t[j] > t[i]
                            and (by_band or mx >= tour_min_miles)):
                        # A WorkRelated stop also makes a work tour, as when
                        # it was folded into Work (plan_generation.work_related_stops).
                        p = (PURPOSE_WORK if any(a in WORK_ACTIVITIES for a in d[i:j])
                             else PURPOSE_NONWORK)
                        go, back = t[i], t[j]
                        if by_band and mx > 0:
                            long = np.flatnonzero(dl >= LONG_LEG_SHARE * mx)
                            if len(long) >= 2 and t[i + long[-1]] > t[i + long[0]]:
                                go, back = t[i + long[0]], t[i + long[-1]]
                        tours[p].append((go, back))
                        weights[p].append(w[i])
                        legs_max[p].append(mx)
                i = j + 1
            else:
                i += 1
    info: Dict = {p: len(v) for p, v in tours.items()}
    info['mode'] = mode
    all_t = tours[PURPOSE_WORK] + tours[PURPOSE_NONWORK]
    all_w = weights[PURPOSE_WORK] + weights[PURPOSE_NONWORK]
    all_m = legs_max[PURPOSE_WORK] + legs_max[PURPOSE_NONWORK]
    if len(all_t) < min_tours:
        raise ExternalConfigError(f"Survey has only {len(all_t)} long car tours; need {min_tours}")
    arr, warr, marr = {}, {}, {}
    for p in tours:
        if len(tours[p]) >= min_tours:
            arr[p], warr[p], marr[p] = (np.array(tours[p], float), np.array(weights[p], float),
                                        np.array(legs_max[p], float))
        else:
            arr[p], warr[p], marr[p] = np.array(all_t, float), np.array(all_w, float), np.array(all_m, float)
            info[f'{p}_fallback_all'] = True
        warr[p] = warr[p] / warr[p].sum()
    groups = None
    if by_band:
        groups = {p: distance_groups(marr[p], warr[p], min_tours) for p in arr}
        info['groups'] = {p: [[lo, None if math.isinf(hi) else hi,
                               int(((marr[p] >= lo) & (marr[p] < hi)).sum())] for lo, hi in g]
                          for p, g in groups.items()}
    long = s[(s['mode_type'] == 'Car') & (s['_d'] >= through_min_miles)]
    if len(long) < min_tours:
        long = s[(s['mode_type'] == 'Car') & (s['_d'] >= tour_min_miles)]
    thr, thw = long['_t'].to_numpy(float), long['_w'].to_numpy(float)
    info['through_trips'] = int(len(thr))
    return TourTimes(arr, warr, thr, thw / thw.sum(), marr if by_band else None, groups), info


# ---------------------------------------------------------------------------
# Station choice
# ---------------------------------------------------------------------------

def _bearing(cx: float, cy: float, x: float, y: float) -> float:
    return float(np.degrees(np.arctan2(x - cx, y - cy)) % 360.0)


def station_choice(partners: Sequence[Partner], stations: Sequence[Station], direction: str,
                   row_totals: np.ndarray, centre: Tuple[float, float], kappa: float,
                   iterations: int = 100) -> Tuple[np.ndarray, Dict]:
    """P(station | partner) for one direction, from a balanced partner x station matrix."""
    st = [s for s in stations if s.direction == direction]
    sb = np.radians([s.bearing_deg for s in st])
    pb = np.radians([_bearing(centre[0], centre[1], p.x, p.y) for p in partners])
    seed = np.exp(kappa * (np.cos(pb[:, None] - sb[None, :]) - 1.0))
    col_share = np.array([s.volume for s in st], float)
    col_share = col_share / col_share.sum()
    total = row_totals.sum()
    m = seed * row_totals[:, None]
    col_t = col_share * total
    for _ in range(iterations):
        c = m.sum(axis=0)
        m *= np.divide(col_t, c, out=np.ones_like(c), where=c > 0)[None, :]
        r = m.sum(axis=1)
        m *= np.divide(row_totals, r, out=np.zeros_like(r), where=r > 0)[:, None]
    col_err = float(np.abs(m.sum(axis=0) - col_t).sum() / max(total, 1e-9))
    prob = np.divide(m, m.sum(axis=1, keepdims=True), out=np.zeros_like(m),
                     where=m.sum(axis=1, keepdims=True) > 0)
    return prob, {'stations': len(st), 'column_error_share': round(col_err, 4),
                  'trips': round(float(total))}


# ---------------------------------------------------------------------------
# Internal ends
# ---------------------------------------------------------------------------

class EndSampler:
    """Draw an internal point by attraction among the points within a radius of a station."""

    def __init__(self, xy: np.ndarray, weight: np.ndarray):
        keep = weight > 0
        self.xy = xy[keep]
        self.w = weight[keep].astype(float)
        self._cache: Dict[str, Tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
        # Index of each kept point in the full location arrays (for route times).
        self.full_index = np.flatnonzero(keep)

    def _sorted(self, s: Station):
        if s.station_id not in self._cache:
            d = np.hypot(self.xy[:, 0] - s.x, self.xy[:, 1] - s.y) / 1000.0
            order = np.argsort(d)
            self._cache[s.station_id] = (d[order].astype(np.float32), order,
                                         np.cumsum(self.w[order]))
        return self._cache[s.station_id]

    def draw(self, s: Station, radius_km: float, rng) -> Tuple[int, float]:
        return self._draw(self._sorted(s), radius_km, rng)

    @staticmethod
    def _draw(sorted_pts, radius_km: float, rng) -> Tuple[int, float]:
        d, order, cw = sorted_pts
        k = int(np.searchsorted(d, radius_km, side='right'))
        k = max(k, min(20, len(d)))        # never fewer than the 20 nearest points
        u = rng.random() * cw[k - 1]
        i = int(np.searchsorted(cw[:k], u, side='right'))
        i = min(i, k - 1)
        return int(order[i]), float(d[i])


def _draw_length_km(p: Partner, default_bands: np.ndarray, circuity: float, rng) -> float:
    shares = p.band_shares if p.band_shares is not None else default_bands
    b = rng.choice(len(shares), p=shares)
    lo, hi = BAND_EDGES_MI[b], BAND_EDGES_MI[b + 1]
    return rng.uniform(lo, hi) * KM_PER_MILE / circuity


def _min_outside_km(p: Partner, s: Station) -> float:
    xy = p.county_xy if p.county_xy is not None else np.array([[p.x, p.y]])
    return float(np.min(np.hypot(xy[:, 0] - s.x, xy[:, 1] - s.y))) / 1000.0


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def _stochastic_round(x: float, rng) -> int:
    n = int(math.floor(x))
    return n + int(rng.random() < (x - n))


def _region_geometry(config: Dict):
    from shapely.ops import unary_union
    from utils.region_utils import load_county_polygons
    polys = load_county_polygons(config['region']['counties'], config['data']['data_dir'],
                                 utm_epsg=config['coordinates']['utm_epsg'])
    if not polys:
        raise ExternalConfigError("Region county polygons could not be loaded")
    return unary_union(polys)


def _lodes_boundary(config: Dict) -> Tuple[Optional[pd.DataFrame], Optional[float]]:
    """County-pair LODES boundary jobs, and the visitor share of boundary work tours."""
    try:
        from data_sources.lodes_od import assemble_lodes_od
        res = assemble_lodes_od(config)
    except Exception as exc:  # noqa: BLE001
        logger.warning(f"  External: LODES boundary flows not available ({exc})")
        return None, None
    frames = []
    for f in (res.outbound_flows, res.inbound_flows):
        frames.append(pd.DataFrame({'home_county': f['h_geocode'].str[:5],
                                    'work_county': f['w_geocode'].str[:5], 'jobs': f['jobs']}))
    lb = pd.concat(frames).groupby(['home_county', 'work_county'], as_index=False)['jobs'].sum()
    ei, ie = float(res.totals.inbound_ei or 0), float(res.totals.outbound_ie or 0)
    return lb, (ei / (ei + ie) if ei + ie > 0 else None)


def _locations(config: Dict, converter):
    from models.home_locs_v2 import load_home_locations_by_counties
    from models.work_locs_v2 import load_work_locations_by_counties
    pts, pop, jobs = [], [], []
    for rec in load_home_locations_by_counties(config).values():
        if rec.get('lat') is None or rec.get('lon') is None:
            continue
        pts.append(converter.latlon_to_utm(rec['lat'], rec['lon']))
        pop.append(float(rec.get('n_employees', 0) or 0) + float(rec.get('non_employees', 0) or 0))
        jobs.append(0.0)
    for rec in load_work_locations_by_counties(config).values():
        if rec.get('lat') is None or rec.get('lon') is None:
            continue
        pts.append(converter.latlon_to_utm(rec['lat'], rec['lon']))
        pop.append(0.0)
        jobs.append(float(rec.get('n_employees', 0) or 0))
    return np.array(pts, float), np.array(pop, float), np.array(jobs, float)


def resolve_level_source(source: str, stations: Sequence[Station], min_hpms_share: float) -> str:
    """The level source to use: 'stations' falls back to 'nextgen' with a warning
    when less than ``min_hpms_share`` of the station volume has an HPMS match
    (the rest is capacity x ratio, which cannot set a level)."""
    if source not in TOTAL_SOURCES:
        raise ExternalConfigError(f"external.total_source must be one of {TOTAL_SOURCES}, got {source!r}")
    if source != TOTAL_SOURCE_STATIONS:
        return source
    total = sum(s.volume for s in stations)
    hpms = sum(s.volume for s in stations if s.volume_source == 'hpms')
    share = hpms / total if total > 0 else 0.0
    if share < min_hpms_share:
        logger.warning(f"  External level: only {share:.0%} of the boundary station volume has HPMS data "
                       f"(minimum {min_hpms_share:.0%}); the level falls back to the NextGen flows")
        return TOTAL_SOURCE_NEXTGEN
    return source


def external_level(source: str, st_in: Sequence[Station], st_out: Sequence[Station],
                   weekday_factor: float, nextgen_crossings_in: float) -> Tuple[float, float]:
    """(factor on the NextGen external trips, station car crossings per weekday).

    ``source='stations'``: the factor makes the inbound crossings equal the car
    volume at the stations (mean of the inbound and outbound station volumes,
    times the weekday factor). ``'nextgen'``: factor 1.
    """
    if source not in TOTAL_SOURCES:
        raise ExternalConfigError(f"external.total_source must be one of {TOTAL_SOURCES}, got {source!r}")
    crossings = (sum(s.volume for s in st_in) + sum(s.volume for s in st_out)) / 2.0 * weekday_factor
    if source == 'stations' and nextgen_crossings_in > 0:
        return crossings / nextgen_crossings_in, crossings
    return 1.0, crossings


def generate_external_plans(config: Dict, network_path: Path, survey_df: pd.DataFrame,
                            summary_path: Optional[Path] = None) -> List:
    """Build the external plans (unscaled totals x scaling_factor)."""
    ext = config.get('external', {})
    if not ext.get('enabled', False):
        return []
    if config.get('od_matrix', {}).get('boundary_policy', 'drop') == 'anchor':
        raise ExternalConfigError(
            "external.enabled needs od_matrix.boundary_policy = 'drop': with 'anchor' the LODES "
            "boundary commuters are in the plans already, and the external stream would count "
            "them a second time")

    from models.mode_choice import Leg
    from models.plan_generator import Activity, PersonAttribute, Plan
    from models.freight.departure import seconds_to_hms
    from utils.coordinates import CoordinateConverter

    logger.info("=" * 60)
    logger.info("GENERATING EXTERNAL PASSENGER TRAFFIC")
    logger.info("=" * 60)
    rng = np.random.default_rng(int(ext.get('random_seed',
                                            config.get('plan_generation', {}).get('random_seed', 42))))
    conv = CoordinateConverter(utm_epsg=config['coordinates']['utm_epsg'])
    sf = float(config.get('plan_generation', {}).get('scaling_factor', 1.0))
    circuity = float(ext.get('circuity', config.get('poi_assignment', {}).get('survey_circuity', 1.25)))
    kappa = float(ext.get('direction_kappa', 2.0))
    v_ext = float(ext.get('outside_speed_kmh', 70.0)) / 3.6

    region = _region_geometry(config)
    centre = (region.centroid.x, region.centroid.y)

    occ = ext.get('occupancy')
    if occ is None:
        occ = survey_occupancy(survey_df)
    if occ is None:
        occ = 1.35
        logger.warning("  External: survey occupancy not available; using 1.35")
    wf = float(ext.get('weekday_factor', DEFAULT_WEEKDAY_FACTOR))

    lodes_b, visitor_work = _lodes_boundary(config)
    totals: ExternalTotals = compute_totals(config, region, config['region']['counties'],
                                            float(occ), wf, lodes_b)
    stations, st_stats = build_stations(config, Path(network_path), region, conv)
    times, t_info = survey_tour_times(survey_df, float(ext.get('tour_min_miles', 25.0)),
                                      float(ext.get('through_min_miles', 50.0)),
                                      mode=str(ext.get('tour_times', TOUR_TIMES_BY_BAND)))
    visitor = {PURPOSE_WORK: float(ext.get('visitor_share_work', visitor_work if visitor_work else 0.5)),
               PURPOSE_NONWORK: float(ext.get('visitor_share_nonwork', 0.5))}

    partners = totals.partners
    pidx = {p.partner_id: i for i, p in enumerate(partners)}
    thr_in = np.zeros(len(partners))
    thr_out = np.zeros(len(partners))
    for a, b, v in totals.through:
        thr_in[pidx[a]] += v
        thr_out[pidx[b]] += v
    rows_in = np.array([sum(p.inbound.values()) for p in partners]) + thr_in
    rows_out = np.array([sum(p.outbound.values()) for p in partners]) + thr_out
    p_in, d_in = station_choice(partners, stations, INBOUND, rows_in, centre, kappa)
    p_out, d_out = station_choice(partners, stations, OUTBOUND, rows_out, centre, kappa)
    st_in = [s for s in stations if s.direction == INBOUND]
    st_out = [s for s in stations if s.direction == OUTBOUND]
    # Visitor exit: the outbound station of the same crossing as the entry
    # (the visitor drives home the way it came). Measured 2026-11-29: with an
    # exit drawn again from the partner's station shares, entry and exit were
    # 28 km (Madison) / 70 km (Twin Cities) apart and the leg out was 2.6-3.0x
    # the leg in, mostly in the midday and evening.
    exit_mode = str(ext.get('visitor_exit', VISITOR_EXIT_PAIRED))
    if exit_mode not in VISITOR_EXIT_MODES:
        raise ExternalConfigError(f"external.visitor_exit must be one of {VISITOR_EXIT_MODES}, got {exit_mode!r}")
    paired_exit = paired_outbound(st_in, st_out, float(ext.get('pair_max_km', 2.0))) \
        if exit_mode == VISITOR_EXIT_PAIRED else [None] * len(st_in)
    n_exit_fallback = 0

    # Level: the car volumes at the stations (default, owner Q10 2026-12-01)
    # or NextGen. Every external tour and through trip crosses inbound once,
    # so the NextGen crossings are sum(rows_in). Measured with HPMS 2024/2025
    # and two-way halving: station cars x weekday factor = 1.32-1.38x the
    # NextGen crossings (Madison, Twin Cities). With too little HPMS data the
    # level falls back to NextGen.
    source = resolve_level_source(str(ext.get('total_source', TOTAL_SOURCE_STATIONS)), stations,
                                  float(ext.get('min_hpms_volume_share', DEFAULT_MIN_HPMS_VOLUME_SHARE)))
    level, station_crossings = external_level(source, st_in, st_out, wf, float(rows_in.sum()))
    logger.info(f"  External level: {source}; station cars x weekday factor {station_crossings:,.0f} "
                f"vs NextGen crossings {rows_in.sum():,.0f} -> factor {level:.3f}")
    sf_eff = sf * level

    xy, pop, jobs = _locations(config, conv)
    samplers = {'jobs': EndSampler(xy, jobs), 'pop': EndSampler(xy, pop),
                'mix': EndSampler(xy, jobs / max(jobs.sum(), 1) + pop / max(pop.sum(), 1))}
    bands = [p.band_shares for p in partners if p.band_shares is not None]
    default_bands = np.mean(bands, axis=0) if bands else np.full(8, 1 / 8)

    def latlon(x, y):
        lat, lon = conv.utm_to_latlon(x, y)
        return lon, lat                     # Activity takes x=lon, y=lat

    sub = ext.get('subpopulation', 'external')
    attrs = [PersonAttribute('subpopulation', sub)]
    plans: List = []
    counts = {'visitor': 0, 'resident': 0, 'through': 0}
    expected = {'visitor': 0.0, 'resident': 0.0, 'through': 0.0}
    vol_in = np.zeros(len(st_in))
    vol_out = np.zeros(len(st_out))
    internal_km = []

    choice_mode = str(ext.get('station_choice', STATION_CHOICE_BEARING))
    if choice_mode not in STATION_CHOICE_MODES:
        raise ExternalConfigError(f"external.station_choice must be one of {STATION_CHOICE_MODES}, "
                                  f"got {choice_mode!r}")
    by_route = choice_mode == STATION_CHOICE_ROUTE

    # Pass 1: the tours, as in the first version: the station from the
    # partner's station shares, then the inside end around the station. With
    # 'route', pass 2 then re-chooses the station of each tour (the inside
    # ends and the trip lengths stay).
    tours: List[Dict] = []
    for i, p in enumerate(partners):
        for purpose in (PURPOSE_WORK, PURPOSE_NONWORK):
            n_tours = (p.inbound.get(purpose, 0.0) + p.outbound.get(purpose, 0.0)) / 2.0
            if n_tours <= 0:
                continue
            for kind, share in (('visitor', visitor[purpose]), ('resident', 1 - visitor[purpose])):
                expected[kind] += n_tours * share
                pool_name = ('jobs' if purpose == PURPOSE_WORK else 'mix') if kind == 'visitor' else 'pop'
                pool = samplers[pool_name]
                for _ in range(_stochastic_round(n_tours * share * sf_eff, rng)):
                    t = {'kind': kind, 'purpose': purpose, 'partner': i, 'pool': pool_name}
                    k_in = int(rng.choice(len(st_in), p=p_in[i]))
                    t['k_in'] = k_in
                    if kind == 'visitor' and paired_exit[k_in] is not None:
                        t['k_out'] = paired_exit[k_in]
                    else:
                        t['k_out'] = int(rng.choice(len(st_out), p=p_out[i]))
                        if kind == 'visitor' and exit_mode == VISITOR_EXIT_PAIRED and not by_route:
                            n_exit_fallback += 1
                    L = _draw_length_km(p, default_bands, circuity, rng)
                    t['L'] = L
                    t['t_leave'], t['t_return'] = times.tour(purpose, rng, L * circuity / KM_PER_MILE)
                    si = st_in[k_in]
                    t['zi'], t['dz'] = pool.draw(si, max(L - _min_outside_km(p, si), 2.0), rng)
                    tours.append(t)

    # Pass 2 ('route'): the tours exchange stations. Each tour gets a station
    # by a logit on outside + inside travel time to its inside end, balanced
    # so that the crossings per station keep the station shares.
    route_info = None
    if by_route and tours:
        from models.external.routes import (DEFAULT_ROUTE_THETA_PER_MIN, balanced_logit,
                                            station_point_times)
        theta = float(ext.get('route_theta_per_min', DEFAULT_ROUTE_THETA_PER_MIN))
        t_in, st_kmh = station_point_times(Path(network_path), [s.link_id for s in st_in], xy)
        # Outside part at the free speed of the station road: the road goes on
        # outside the region (a motorway entry is fast outside too). A single
        # outside speed made the inside network look faster than the outside,
        # and the tours entered too early (inside km +50% on TC).
        st_ms = np.clip(st_kmh, 30.0, 130.0) / 3.6
        sxy = np.array([[s.x, s.y] for s in st_in])
        t_out = np.zeros((len(partners), len(st_in)))
        for i, p in enumerate(partners):
            ref = p.county_xy if p.county_xy is not None else np.array([[p.x, p.y]])
            d = np.min(np.hypot(sxy[:, 0][None, :] - ref[:, 0][:, None],
                                sxy[:, 1][None, :] - ref[:, 1][:, None]), axis=0) / 1000.0
            t_out[i] = d * circuity * 1000.0 / st_ms / 60.0
        part = np.array([t['partner'] for t in tours])
        pt = np.array([samplers[t['pool']].full_index[t['zi']] for t in tours])
        cost = t_out[part] + t_in[:, pt].T
        # Targets: the station shares of all inbound crossings, minus the
        # expected through trips (they keep the bearing choice).
        share_in = np.array([s.volume for s in st_in], float)
        share_in = share_in / share_in.sum()
        thr_exp = np.zeros(len(st_in))
        n_thr = 0.0
        for a, b, v in totals.through:
            thr_exp += v * sf_eff * p_in[pidx[a]]
            n_thr += v * sf_eff
        target = np.maximum(share_in * (len(tours) + n_thr) - thr_exp, 0.0)
        prob, route_info = balanced_logit(cost, target, theta)
        cum = np.cumsum(prob, axis=1)
        u = rng.random(len(tours))[:, None] * cum[:, -1:]
        k_all = np.minimum((cum < u).sum(axis=1), len(st_in) - 1)
        for t, k_in in zip(tours, k_all):
            k_in = int(k_in)
            t['k_in'] = k_in
            if t['kind'] == 'visitor' and paired_exit[k_in] is not None:
                t['k_out'] = paired_exit[k_in]
            elif t['kind'] == 'visitor' and exit_mode == VISITOR_EXIT_PAIRED:
                n_exit_fallback += 1          # keeps the pass-1 partner exit
            zx, zy = samplers[t['pool']].xy[t['zi']]
            t['dz'] = float(np.hypot(zx - st_in[k_in].x, zy - st_in[k_in].y)) / 1000.0
        mean_cost = float((prob * cost).sum(axis=1).mean())
        route_info.update(mean_time_min=round(mean_cost, 1), tours=len(tours))
        logger.info(f"  Station by route: {len(tours):,} tours, theta {theta}/min, balance error "
                    f"{route_info['column_error_share']}, mean time {mean_cost:.1f} min")

    # Pass 3: the plans.
    for t in tours:
        si, so = st_in[t['k_in']], st_out[t['k_out']]
        kind, purpose, L, dz = t['kind'], t['purpose'], t['L'], t['dz']
        t_leave, t_return = t['t_leave'], t['t_return']
        internal_km.append(dz)
        zx, zy = samplers[t['pool']].xy[t['zi']]
        out_s = max(L - dz, 0.0) * circuity * 1000.0 / v_ext
        act_in = ACT_WORK if purpose == PURPOSE_WORK else ACT_OTHER
        if kind == 'visitor':
            acts = [Activity(ACT_STATION, *latlon(si.x, si.y),
                             end_time=seconds_to_hms(t_leave + out_s), link=si.link_id),
                    Activity(act_in, *latlon(zx, zy), end_time=seconds_to_hms(
                        max(t_return, t_leave + out_s + 600))),
                    Activity(ACT_STATION, *latlon(so.x, so.y), link=so.link_id)]
        else:
            # Away activity on the inbound link: the agent drives out, then
            # starts the return from inside the boundary.
            acts = [Activity(ACT_HOME, *latlon(zx, zy), end_time=seconds_to_hms(t_leave)),
                    Activity(ACT_STATION, *latlon(si.x, si.y), link=si.link_id,
                             end_time=seconds_to_hms(max(t_return + out_s,
                                                         t_leave + 2 * out_s + 600))),
                    Activity(ACT_HOME, *latlon(zx, zy))]
        plans.append(Plan(person_id=f"external_{len(plans)}", activities=acts,
                          legs=[Leg(mode='car'), Leg(mode='car')], attributes=list(attrs)))
        counts[kind] += 1
        vol_in[t['k_in']] += 1
        vol_out[t['k_out']] += 1

    for a, b, v in totals.through:
        expected['through'] += v
        ia, ib = pidx[a], pidx[b]
        for _ in range(_stochastic_round(v * sf_eff, rng)):
            si = st_in[rng.choice(len(st_in), p=p_in[ia])]
            so = st_out[rng.choice(len(st_out), p=p_out[ib])]
            t0 = times.through_departure(rng) + _min_outside_km(partners[ia], si) * 1000.0 / v_ext
            plans.append(Plan(person_id=f"external_{len(plans)}",
                              activities=[Activity(ACT_STATION, *latlon(si.x, si.y),
                                                   end_time=seconds_to_hms(t0 % 86400), link=si.link_id),
                                          Activity(ACT_STATION, *latlon(so.x, so.y), link=so.link_id)],
                              legs=[Leg(mode='car')], attributes=list(attrs)))
            counts['through'] += 1
            vol_in[st_in.index(si)] += 1
            vol_out[st_out.index(so)] += 1

    logger.info(f"  External plans: {len(plans):,} agents (scaling {sf}): visitors {counts['visitor']:,}, "
                f"residents {counts['resident']:,}, through {counts['through']:,}")
    if internal_km:
        logger.info(f"  Internal end: mean {np.mean(internal_km):.1f} km beeline from the station "
                    f"(median {np.median(internal_km):.1f})")

    if summary_path is not None:
        crossings = {}
        for s, v in list(zip(st_in, vol_in)) + list(zip(st_out, vol_out)):
            d = s.to_dict()
            d['generated_crossings_per_day'] = round(v / sf, 1) if sf > 0 else 0.0
            crossings[s.station_id] = d
        payload = {
            'enabled': True, 'n_agents': len(plans), 'agents_by_kind': counts,
            'tours_or_trips_per_weekday': {k: round(v) for k, v in expected.items()},
            'visitor_share': visitor, 'circuity': circuity, 'direction_kappa': kappa,
            'level': {'total_source': source, 'factor': round(level, 4),
                      'nextgen_crossings_in': round(float(rows_in.sum())),
                      'station_car_crossings_in': round(station_crossings)},
            'nextgen': totals.diagnostics, 'stations': st_stats,
            'station_choice': {'inbound': d_in, 'outbound': d_out, 'mode': choice_mode,
                               'route': route_info},
            'survey_tours': t_info,
            'visitor_exit': {'mode': exit_mode,
                             'inbound_stations_paired': sum(1 for k in paired_exit if k is not None),
                             'inbound_stations': len(st_in), 'visitor_exit_fallbacks': n_exit_fallback},
            'internal_end_km': ({'mean': round(float(np.mean(internal_km)), 2),
                                 'median': round(float(np.median(internal_km)), 2)}
                                if internal_km else {}),
            'station_detail': crossings,
        }
        try:
            summary_path.parent.mkdir(parents=True, exist_ok=True)
            summary_path.write_text(json.dumps(payload, indent=2, default=str), encoding='utf-8')
            logger.info(f"  External summary written to {summary_path}")
        except Exception as exc:  # noqa: BLE001
            logger.warning(f"  Could not write external summary: {exc}")
    return plans

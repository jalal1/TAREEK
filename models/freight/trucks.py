# SPDX-License-Identifier: GPL-3.0-or-later
"""Truck layer: boundary and internal trucks from data, with no level knob.

Selected by ``freight.model = "trucks"`` (the old boundary-cordon model is
``"cordons"``). Measured on 2026-11-29 (Twin Cities, Madison; no MATSim):

* The old model puts every truck across the NETWORK edge (E-I, I-E, E-E; mean
  127 km on Twin Cities), has no internal truck, and its level is the knob
  ``demand_scale`` (0.3 in every example). Edge count stations got 27-43%
  trucks, inner stations almost none.
* TMAS class data cannot set a level in Minnesota: 96 of 114 Twin Cities count
  station-directions report length bins in classes 1-6 (class 4 holds long
  vehicles, not buses). HPMS truck AADT exists for every Federal-aid segment
  and agrees with TMAS where TMAS has the 13 axle classes (8 links: 12.37%
  against 12.40%).

So the level comes from two independent sources, like the external cars come
from NextGen (fix C):

1. **Boundary trucks** cross at the fix C external stations (the region
   boundary). Each station carries the HPMS single-unit and combination AADT
   of its own segment, this direction. A station with no HPMS match gets the
   truck share of the matched stations of its road class. A share of the
   crossings at the through-road stations (motorway, trunk, primary) is
   through traffic (E-E, two crossings per trip, both ends on through roads);
   the rest, and every minor-road crossing, enter and stop (E-I) or start and
   leave (I-E).
2. **Internal trucks** (I-I) from the FHWA Quick Response Freight Manual
   (1996, Table 4.1): truck trip destinations per day per job of four sector
   groups and per household, for single-unit and combination trucks. The rates
   include trips with one end outside the region (QRFM footnote 2), so the
   internal trips are the QRFM trip ends minus the E-I trips of the same class.
   Trips go between block groups by a doubly constrained gravity model with
   the QRFM friction exp(-b t), t in minutes (single-unit b = 0.10,
   combination b = 0.03; QRFM p. 4-19).
   Level (``freight.trucks.internal_level``, item 53): ``"hpms"`` (default)
   = the HPMS region truck-km of each class minus the planned km of the
   boundary and through trucks (``models/freight/hpms_region.py``); QRFM then
   gives only the pattern. ``"qrfm"`` = the QRFM rates set the level (the
   first version; 1.6x the HPMS trucks at the Twin Cities count links).

Light commercial vehicles (four-tire) are not here: they are the work-related
trips of the residents (plan_generation.work_related_stops, fix B1).

The truck share at the count links is a CHECK after MATSim (HPMS on every
link, TMAS where the sensor has 13 classes), never an input.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from models.freight.demand import (
    CLASS_EXTERNAL_TO_INTERNAL,
    CLASS_INTERNAL_TO_EXTERNAL,
    CLASS_THROUGH,
    probabilistic_round,
)

from models.freight.generator import FreightGenerationError, FreightTrip
from utils.logger import setup_logger

logger = setup_logger(__name__)

#: freight.model: 'trucks' (default since owner Q12, 2026-12-01) or 'cordons' (the first version).
MODEL_TRUCKS = 'trucks'
MODEL_CORDONS = 'cordons'
VALID_MODELS = (MODEL_CORDONS, MODEL_TRUCKS)

CLASS_INTERNAL = 'internal'
SINGLE_UNIT = 'single_unit'
COMBINATION = 'combination'
VEHICLE_CLASSES = (SINGLE_UNIT, COMBINATION)

#: QRFM 1996 Table 4.1 (p. 4-4): commercial vehicle trip destinations (or
#: origins) per unit per day, (single-unit, combination). Four-tire vehicles
#: are left out (see the module docstring).
QRFM_RATES: Dict[str, Tuple[float, float]] = {
    'agr_min_constr': (0.289, 0.174),
    'manuf_tcu_wholesale': (0.242, 0.104),
    'retail': (0.253, 0.065),
    'office_services': (0.068, 0.009),
    'households': (0.099, 0.038),
}

#: LODES WAC sector columns of each QRFM group (CNS03 utilities, CNS04
#: construction, CNS05 manufacturing, CNS06 wholesale, CNS07 retail, CNS08
#: transportation and warehousing, CNS09 information = QRFM communications).
LODES_GROUPS: Dict[str, Tuple[str, ...]] = {
    'agr_min_constr': ('CNS01', 'CNS02', 'CNS04'),
    'manuf_tcu_wholesale': ('CNS03', 'CNS05', 'CNS06', 'CNS08', 'CNS09'),
    'retail': ('CNS07',),
    'office_services': tuple(f'CNS{i}' for i in range(10, 21)),
}

#: QRFM friction exp(-b t), b per minute of travel time (p. 4-19).
QRFM_FRICTION_PER_MIN = {SINGLE_UNIT: 0.10, COMBINATION: 0.03}

#: Share of the trucks entering at a station that pass through (E-E). There is
#: no truck OD source for this (NextGen has no trucks; FAF5 is deferred, see
#: docs/freight/design.md §8). Long-haul combination trucks pass through more
#: often than local single-unit trucks. An assumption; set per region with
#: freight.trucks.through_share.
DEFAULT_THROUGH_SHARE = {SINGLE_UNIT: 0.10, COMBINATION: 0.30}

#: Hourly truck volume profiles (share of the daily trucks per hour, 00-23),
#: measured on 215 TMAS station-directions with all 13 classes in Minnesota
#: and Wisconsin, weekdays of 2025 (single-unit = classes 5-7, combination =
#: 8-13). They replace the LTPP "business day" / flat "through" curves for the
#: truck layer: the flat curve put 14% of the through trucks in 00-04 h,
#: TMAS has 6.9% of the combination trucks there. Used as departure hours.
TRUCK_PROFILES = {
    SINGLE_UNIT: [0.0045, 0.0041, 0.0045, 0.0064, 0.0137, 0.0356, 0.0626, 0.0701, 0.072, 0.0722, 0.0717,
                  0.0726, 0.0725, 0.0732, 0.0748, 0.0726, 0.0642, 0.05, 0.0345, 0.024, 0.0173, 0.0122,
                  0.0086, 0.0062],
    COMBINATION: [0.0165, 0.0156, 0.0166, 0.0204, 0.027, 0.0357, 0.0457, 0.0528, 0.0589, 0.0642, 0.0672,
                  0.0678, 0.0669, 0.0649, 0.0617, 0.0564, 0.0504, 0.0443, 0.0381, 0.0324, 0.0286, 0.0258,
                  0.0227, 0.0194],
}


def sample_departures(profile, rng, n: int) -> np.ndarray:
    """Seconds of day: the hour from the profile, uniform inside the hour."""
    p = np.asarray(profile, dtype=float)
    hours = rng.choice(24, size=n, p=p / p.sum())
    return hours * 3600.0 + rng.random(n) * 3600.0


#: Station road classes (OSM) that through trucks enter and leave by.
THROUGH_ROAD_CLASSES = ('motorway', 'trunk', 'primary')

DEFAULTS = {
    'through_road_classes': THROUGH_ROAD_CLASSES,
    'persons_per_household': 2.5,   # ACS 2023 national average
    'speed_kmh': 40.0,              # converts the QRFM per-minute friction to km
    'circuity': 1.25,               # network km per straight-line km
    'zone_digits': 12,              # block group
    # Level of the internal trucks: 'hpms' = region truck-km from HPMS minus
    # the boundary and through km (models/freight/hpms_region.py); 'qrfm' =
    # the QRFM 1996 rates. The QRFM rates gave 1.6x the HPMS trucks at the
    # Twin Cities count links (done.md item 53).
    'internal_level': 'hpms',
}
INTERNAL_LEVELS = ('hpms', 'qrfm')


def settings(config: Dict) -> Dict:
    """freight.trucks with the defaults filled in."""
    cfg = dict(DEFAULTS)
    cfg.update(config.get('freight', {}).get('trucks', {}) or {})
    through = dict(DEFAULT_THROUGH_SHARE)
    through.update(cfg.get('through_share') or {})
    cfg['through_share'] = through
    friction = dict(QRFM_FRICTION_PER_MIN)
    friction.update(cfg.get('friction_per_minute') or {})
    cfg['friction_per_minute'] = friction
    profiles = dict(TRUCK_PROFILES)
    profiles.update(cfg.get('departure_profile') or {})
    cfg['departure_profile'] = profiles
    for v in VEHICLE_CLASSES:
        if len(profiles[v]) != 24 or min(profiles[v]) < 0 or sum(profiles[v]) <= 0:
            raise ValueError(f"freight.trucks.departure_profile.{v} must be 24 non-negative values")
    for v in VEHICLE_CLASSES:
        if not 0.0 <= float(through[v]) < 1.0:
            raise ValueError(f"freight.trucks.through_share.{v} must be in [0, 1), got {through[v]}")
    if cfg['internal_level'] not in INTERNAL_LEVELS:
        raise ValueError(f"freight.trucks.internal_level must be one of {INTERNAL_LEVELS}, "
                         f"got {cfg['internal_level']!r}")
    return cfg


def beta_per_km(friction_per_minute: float, speed_kmh: float, circuity: float) -> float:
    """QRFM per-minute friction as a per-straight-line-km friction."""
    return friction_per_minute * 60.0 / speed_kmh * circuity


# ---------------------------------------------------------------------------
# Trip ends (QRFM x LODES)
# ---------------------------------------------------------------------------

def sector_groups(wac: pd.DataFrame) -> pd.DataFrame:
    """Jobs per QRFM group from LODES WAC rows (one row per block)."""
    out = pd.DataFrame(index=wac.index)
    for group, cols in LODES_GROUPS.items():
        present = [c for c in cols if c in wac.columns]
        out[group] = (wac[present].apply(pd.to_numeric, errors='coerce').fillna(0.0).sum(axis=1)
                      if present else 0.0)
    return out


def trip_ends(units: pd.DataFrame) -> pd.DataFrame:
    """Single-unit and combination trip ends per row of units (jobs by group, households)."""
    out = pd.DataFrame(index=units.index)
    for k, cls in enumerate(VEHICLE_CLASSES):
        out[cls] = sum(units[g].astype(float) * QRFM_RATES[g][k]
                       for g in QRFM_RATES if g in units.columns)
    return out


def load_block_ends(config: Dict, persons_per_household: float) -> pd.DataFrame:
    """Trip ends per census block: geoid, lat, lon, single_unit, combination.

    Jobs by sector come from the LODES WAC file (the same cached download as
    the work locations); households are the residents of the home locations
    divided by ``persons_per_household``.
    """
    from pygris.data import get_lodes
    from models.home_locs_v2 import load_home_locations_by_counties
    from utils.region_utils import RegionHelper

    region = RegionHelper(config)
    fips = region.get_county_fips_mapping()
    abbr = region.get_state_abbr_mapping()
    year = config['data']['lodes']['year']
    frames = []
    for state_fips, county_list in fips.items():
        wac = get_lodes(state=abbr[state_fips], year=year, lodes_type='wac',
                        return_lonlat=True, cache=True)
        wac = wac[wac['w_geocode'].astype(str).str[2:5].isin(county_list)
                  & (wac['w_geocode'].astype(str).str[:2] == state_fips)]
        frames.append(wac)
    if not frames:
        raise FreightGenerationError("No LODES WAC rows for the region counties")
    wac = pd.concat(frames, ignore_index=True)
    jobs = sector_groups(wac)
    jobs_ends = trip_ends(jobs)
    jobs_ends['geoid'] = wac['w_geocode'].astype(str).values
    jobs_ends['lat'] = pd.to_numeric(wac['w_lat'], errors='coerce').values
    jobs_ends['lon'] = pd.to_numeric(wac['w_lon'], errors='coerce').values

    homes = load_home_locations_by_counties(config)
    hh = pd.DataFrame([
        {'geoid': g, 'lat': r.get('lat'), 'lon': r.get('lon'),
         'households': (float(r.get('n_employees') or 0) + float(r.get('non_employees') or 0))
         / persons_per_household}
        for g, r in homes.items()])
    if hh.empty:
        hh = pd.DataFrame(columns=['geoid', 'lat', 'lon', 'households'])
    hh_ends = trip_ends(hh[['households']])
    hh_ends[['geoid', 'lat', 'lon']] = hh[['geoid', 'lat', 'lon']]

    blocks = pd.concat([jobs_ends, hh_ends], ignore_index=True)
    blocks = blocks.dropna(subset=['lat', 'lon'])
    blocks = blocks.groupby('geoid', as_index=False).agg(
        lat=('lat', 'first'), lon=('lon', 'first'),
        single_unit=(SINGLE_UNIT, 'sum'), combination=(COMBINATION, 'sum'))
    info = {'jobs': float(wac['C000'].sum()) if 'C000' in wac else None,
            'jobs_by_group': {g: round(float(jobs[g].sum())) for g in LODES_GROUPS},
            'households': round(float(hh['households'].sum())),
            'persons_per_household': persons_per_household}
    blocks.attrs['info'] = info
    return blocks


@dataclass
class ZoneSet:
    """Block groups with their trip ends, and the blocks inside each one."""
    zone_ids: List[str]
    xy: np.ndarray                     # (n, 2) metres, weighted centroid
    ends: Dict[str, np.ndarray]        # class -> (n,)
    blocks: pd.DataFrame               # geoid, zone index, x, y, lat, lon, ends per class

    def draw_block(self, zone: int, vehicle_class: str, rng) -> pd.Series:
        """A block inside the zone, by its trip ends of this class."""
        rows = self._rows(zone)
        w = rows[vehicle_class].to_numpy(dtype=float)
        if w.sum() <= 0:
            w = np.ones(len(rows))
        return rows.iloc[int(rng.choice(len(rows), p=w / w.sum()))]

    def _rows(self, zone: int) -> pd.DataFrame:
        cache = self.__dict__.setdefault('_by_zone', {})
        if not cache:
            for z, g in self.blocks.groupby('zone'):
                cache[int(z)] = g
        return cache[zone]


def build_zones(blocks: pd.DataFrame, converter, zone_digits: int = 12) -> ZoneSet:
    b = blocks.copy()
    xy = np.array([converter.latlon_to_utm(la, lo) for la, lo in zip(b['lat'], b['lon'])], dtype=float)
    b['x'], b['y'] = xy[:, 0], xy[:, 1]
    b['zone_id'] = b['geoid'].str[:zone_digits]
    b['_w'] = b[SINGLE_UNIT] + b[COMBINATION]
    zones = sorted(b['zone_id'].unique())
    index = {z: i for i, z in enumerate(zones)}
    b['zone'] = b['zone_id'].map(index)
    g = b.groupby('zone')
    w = g['_w'].sum()
    cx = (b['x'] * b['_w']).groupby(b['zone']).sum() / w.where(w > 0)
    cy = (b['y'] * b['_w']).groupby(b['zone']).sum() / w.where(w > 0)
    cx = cx.fillna(g['x'].mean())
    cy = cy.fillna(g['y'].mean())
    ends = {cls: g[cls].sum().to_numpy(dtype=float) for cls in VEHICLE_CLASSES}
    return ZoneSet(zone_ids=zones, xy=np.column_stack([cx.to_numpy(), cy.to_numpy()]),
                   ends=ends, blocks=b.drop(columns=['_w']))


def intrazonal_km(xy: np.ndarray) -> np.ndarray:
    """Half the distance to the nearest other zone centroid (at least 0.3 km)."""
    from scipy.spatial import cKDTree
    if len(xy) < 2:
        return np.full(len(xy), 1.0)
    d, _ = cKDTree(xy).query(xy, k=2)
    return np.maximum(d[:, 1] / 2000.0, 0.3)


def gravity_matrix(ends: np.ndarray, xy: np.ndarray, beta_km: float,
                   iterations: int = 50, tolerance: float = 1e-4) -> np.ndarray:
    """Doubly constrained gravity: row and column sums = ends, friction exp(-beta d).

    Returns trip shares (sum 1). Productions equal attractions because a QRFM
    rate counts destinations "or origins" alike.
    """
    d = np.sqrt(((xy[:, None, :] - xy[None, :, :]) ** 2).sum(axis=2)) / 1000.0
    np.fill_diagonal(d, intrazonal_km(xy))
    f = np.exp(-beta_km * d)
    target = ends / ends.sum()
    a = np.ones(len(ends))
    b = np.ones(len(ends))
    for _ in range(iterations):
        a = np.divide(target, f @ b, out=np.zeros_like(target), where=(f @ b) > 0)
        col = f.T @ a
        b = np.divide(target, col, out=np.zeros_like(target), where=col > 0)
        rows = a * (f @ b)
        if np.abs(rows - target).max() < tolerance * target.max():
            break
    t = a[:, None] * f * b[None, :]
    return t / t.sum()


# ---------------------------------------------------------------------------
# Boundary stations
# ---------------------------------------------------------------------------

def station_trucks(stations: Sequence) -> Tuple[np.ndarray, Dict]:
    """(n, 2) single-unit and combination trucks per day at each station.

    Matched stations use their HPMS truck AADT. The others get the truck share
    and the single-unit fraction of the matched stations of the same road
    class applied to their car volume; a class with no matched station gets
    the FHWA national share of its road class. (Not the mean of all matched
    stations: on Madison those were rural Interstate/trunk/primary roads at
    18.9% trucks, and minor roads with that share doubled the entering trucks.)
    """
    from models.external.stations import EXPECTED_F_SYSTEM, _national_share
    out = np.zeros((len(stations), 2))
    matched = [s for s in stations if s.hpms_single_unit is not None]
    by_class: Dict[str, List] = {}
    for s in matched:
        by_class.setdefault(s.road_class, []).append(s)

    def shares(group):
        su = sum(s.hpms_single_unit for s in group)
        co = sum(s.hpms_combination for s in group)
        car = sum(s.hpms_car_aadt or 0.0 for s in group)
        tot = su + co + car
        return ((su + co) / tot if tot > 0 else 0.0, su / (su + co) if su + co > 0 else 0.5)

    used: Dict[str, Tuple[float, float]] = {}
    for i, s in enumerate(stations):
        if s.hpms_single_unit is not None:
            out[i] = (s.hpms_single_unit, s.hpms_combination)
            continue
        if s.road_class in by_class:
            share, su_frac = shares(by_class[s.road_class])
        else:
            share, su_frac = _national_share(EXPECTED_F_SYSTEM.get(s.road_class, 4))
        used[s.road_class] = (round(share, 4), round(su_frac, 4))
        trucks = s.volume * share / (1.0 - share) if share < 1.0 else 0.0
        out[i] = (trucks * su_frac, trucks * (1.0 - su_frac))
    info = {'n_matched': len(matched), 'n_estimated': len(stations) - len(matched),
            'estimated_share_by_class': used}
    if not matched:
        logger.warning("Truck layer: no boundary station matched HPMS; boundary trucks are 0")
    return out, info


# ---------------------------------------------------------------------------
# Trips
# ---------------------------------------------------------------------------

MIN_THROUGH_SEPARATION_DEG = 90.0


def through_pairs(entry_xy: np.ndarray, exit_xy: np.ndarray, centre) -> np.ndarray:
    """Mask (n_entry, n_exit): the two stations are at least 90 degrees apart
    as seen from the region centre (a crossing, not a skirt; see
    FreightTripGenerator._build_through_pairs)."""
    be = np.degrees(np.arctan2(entry_xy[:, 1] - centre[1], entry_xy[:, 0] - centre[0]))
    bx = np.degrees(np.arctan2(exit_xy[:, 1] - centre[1], exit_xy[:, 0] - centre[0]))
    diff = np.abs(be[:, None] - bx[None, :]) % 360.0
    diff = np.where(diff > 180.0, 360.0 - diff, diff)
    return diff >= MIN_THROUGH_SEPARATION_DEG


def expected_trip_km(shares: np.ndarray, xy: np.ndarray, circuity: float) -> float:
    """Mean network km of a trip drawn from a zone matrix of trip shares."""
    d = np.sqrt(((xy[:, None, :] - xy[None, :, :]) ** 2).sum(axis=2)) / 1000.0
    np.fill_diagonal(d, intrazonal_km(xy))
    return float((shares * d).sum() / max(shares.sum(), 1e-12)) * circuity


def _trip_km(trips: Sequence[FreightTrip], converter, circuity: float) -> float:
    km = 0.0
    for t in trips:
        ox, oy = converter.latlon_to_utm(t.origin_lat, t.origin_lon)
        dx, dy = converter.latlon_to_utm(t.dest_lat, t.dest_lon)
        km += math.hypot(dx - ox, dy - oy) / 1000.0 * circuity
    return km


def generate_truck_trips(config: Dict, stations: Sequence, zones: ZoneSet, converter,
                         rng: np.random.Generator,
                         region_truck_km: Optional[Dict[str, float]] = None
                         ) -> Tuple[List[FreightTrip], Dict]:
    """All truck trips of the region, scaled by plan_generation.scaling_factor.

    ``region_truck_km`` ({class: truck-km per day}, from HPMS,
    ``models.freight.hpms_region``) sets the level of the internal trips: the
    internal km are the region truck-km minus the planned km of the boundary
    and through trips of the same class. QRFM then gives only the pattern
    (trip ends and friction). Without it the QRFM rates set the level.
    """
    from models.external.stations import INBOUND

    cfg = settings(config)
    sf = float(config.get('plan_generation', {}).get('scaling_factor', 1.0))
    circuity = float(cfg['circuity'])
    st_trucks, st_info = station_trucks(stations)
    inbound = np.array([s.direction == INBOUND for s in stations], dtype=bool)
    through_ok = np.array([s.road_class in cfg['through_road_classes'] for s in stations], dtype=bool)
    st_xy = np.array([[s.x, s.y] for s in stations], dtype=float).reshape(-1, 2)
    centre = zones.xy.mean(axis=0)
    trips: List[FreightTrip] = []
    info: Dict = {'stations': st_info, 'by_class': {},
                  'internal_level': 'hpms' if region_truck_km else 'qrfm'}

    def latlon(x, y):
        return converter.utm_to_latlon(x, y)

    def place(zone: int, cls: str) -> Tuple[float, float, str]:
        blk = zones.draw_block(zone, cls, rng)
        return float(blk['lat']), float(blk['lon']), str(blk['geoid'])

    for k, cls in enumerate(VEHICLE_CLASSES):
        beta = beta_per_km(float(cfg['friction_per_minute'][cls]), float(cfg['speed_kmh']),
                           float(cfg['circuity']))
        p_thr = float(cfg['through_share'][cls])
        ends = zones.ends[cls]
        c_in = st_trucks[inbound, k]
        c_out = st_trucks[~inbound, k]
        # Through trucks use the through roads only; minor-road crossings are
        # all trips with a stop in the region.
        n_ee_full = p_thr * st_trucks[inbound & through_ok, k].sum()
        n_ei_full = max(c_in.sum() - n_ee_full, 0.0)
        n_ie_full = max(c_out.sum() - n_ee_full, 0.0)
        n_ii_qrfm = max(ends.sum() - n_ei_full, 0.0)
        counts = probabilistic_round(np.array([n_ei_full, n_ie_full, n_ee_full]) * sf, rng)
        n_ei, n_ie, n_ee = (int(c) for c in counts)
        if ends.sum() <= 0:
            if n_ei or n_ie:
                logger.warning(f"Truck layer: no {cls} trip ends in the region; E-I/I-E dropped")
            n_ei = n_ie = 0
        first = len(trips)

        # Boundary: station by its trucks, internal end by trip ends x friction.
        for trip_class, n_trips, side in ((CLASS_EXTERNAL_TO_INTERNAL, n_ei, inbound),
                                          (CLASS_INTERNAL_TO_EXTERNAL, n_ie, ~inbound)):
            if not n_trips:
                continue
            idx_side = np.flatnonzero(side)
            # The through part of a through-road station is not a stop trip.
            w = st_trucks[idx_side, k] * (1.0 - p_thr * through_ok[idx_side])
            if w.sum() <= 0:
                continue
            chosen = idx_side[rng.choice(len(idx_side), size=n_trips, p=w / w.sum())]
            dep = sample_departures(cfg['departure_profile'][cls], rng, n_trips)
            zone_w: Dict[int, np.ndarray] = {}
            for si, t in zip(chosen, dep):
                si = int(si)
                if si not in zone_w:
                    dist = np.sqrt(((zones.xy - st_xy[si]) ** 2).sum(axis=1)) / 1000.0
                    zw = ends * np.exp(-beta * dist)
                    zone_w[si] = zw / zw.sum() if zw.sum() > 0 else ends / ends.sum()
                z = int(rng.choice(len(ends), p=zone_w[si]))
                zlat, zlon, zg = place(z, cls)
                slat, slon = latlon(*st_xy[si])
                s = stations[si]
                if trip_class == CLASS_EXTERNAL_TO_INTERNAL:
                    trips.append(FreightTrip(trip_class, slat, slon, zlat, zlon, float(t),
                                             origin_cordon=s.station_id, dest_zone=zg,
                                             vehicle_class=cls, origin_link=s.link_id))
                else:
                    trips.append(FreightTrip(trip_class, zlat, zlon, slat, slon, float(t),
                                             origin_zone=zg, dest_cordon=s.station_id,
                                             vehicle_class=cls, dest_link=s.link_id))

        # Through: entry x exit by trucks, both on through roads, on opposite
        # sides of the region. Over all stations, the product weight sent most
        # through trucks across the region on minor roads (Madison: 3.7k of the
        # 45k HPMS trucks on the Interstate count links).
        if n_ee:
            ii, oo = np.flatnonzero(inbound & through_ok), np.flatnonzero(~inbound & through_ok)
            ok = through_pairs(st_xy[ii], st_xy[oo], centre)
            w = st_trucks[ii, k][:, None] * st_trucks[oo, k][None, :] * ok
            if w.sum() <= 0:
                logger.warning(f"Truck layer: no {cls} station pair crosses the region; E-E dropped")
            else:
                pairs = rng.choice(w.size, size=n_ee, p=(w / w.sum()).ravel())
                dep = sample_departures(cfg['departure_profile'][cls], rng, n_ee)
                for idx, t in zip(pairs, dep):
                    a, b = divmod(int(idx), len(oo))
                    sa, sb = stations[int(ii[a])], stations[int(oo[b])]
                    alat, alon = latlon(sa.x, sa.y)
                    blat, blon = latlon(sb.x, sb.y)
                    trips.append(FreightTrip(CLASS_THROUGH, alat, alon, blat, blon, float(t),
                                             origin_cordon=sa.station_id, dest_cordon=sb.station_id,
                                             vehicle_class=cls, origin_link=sa.link_id,
                                             dest_link=sb.link_id))

        # Internal: one draw from the gravity matrix, then a block in each zone.
        level: Dict = {}
        p = gravity_matrix(ends, zones.xy, beta) if ends.sum() > 0 else None
        if region_truck_km and p is not None:
            # The level from HPMS: internal km = region truck-km - the planned
            # km of the boundary and through trips (unscaled).
            boundary_km = _trip_km(trips[first:], converter, circuity) / sf
            mean_km = expected_trip_km(p, zones.xy, circuity)
            internal_km = max(float(region_truck_km[cls]) - boundary_km, 0.0)
            n_ii_full = internal_km / mean_km if mean_km > 0 else 0.0
            if internal_km <= 0:
                logger.warning(f"Truck layer: {cls} boundary + through km ({boundary_km:,.0f}) exceed the "
                               f"HPMS region truck-km ({region_truck_km[cls]:,.0f}); no internal trips")
            level = {'hpms_truck_km': round(float(region_truck_km[cls])), 'boundary_km': round(boundary_km),
                     'internal_km': round(internal_km), 'internal_mean_km': round(mean_km, 2),
                     'qrfm_internal': round(n_ii_qrfm),
                     'internal_vs_qrfm': round(n_ii_full / n_ii_qrfm, 4) if n_ii_qrfm > 0 else None}
        else:
            n_ii_full = n_ii_qrfm if p is not None else 0.0
        n_ii = int(probabilistic_round(np.array([n_ii_full * sf]), rng)[0])
        if n_ii:
            flat = p.ravel()
            pairs = rng.choice(flat.size, size=n_ii, p=flat)
            dep = sample_departures(cfg['departure_profile'][cls], rng, n_ii)
            n = len(ends)
            for idx, t in zip(pairs, dep):
                o, d = divmod(int(idx), n)
                olat, olon, og = place(o, cls)
                dlat, dlon, dg = place(d, cls)
                trips.append(FreightTrip(CLASS_INTERNAL, olat, olon, dlat, dlon, float(t),
                                         origin_zone=og, dest_zone=dg, vehicle_class=cls))
        info['by_class'][cls] = {
            'qrfm_trip_ends': round(float(ends.sum())),
            'boundary_in': round(float(c_in.sum())), 'boundary_out': round(float(c_out.sum())),
            'through_share': p_thr, 'beta_per_km': round(beta, 4),
            'boundary_in_through_roads': round(float(st_trucks[inbound & through_ok, k].sum())),
            'unscaled': {CLASS_EXTERNAL_TO_INTERNAL: round(n_ei_full), CLASS_INTERNAL_TO_EXTERNAL: round(n_ie_full),
                         CLASS_THROUGH: round(n_ee_full), CLASS_INTERNAL: round(n_ii_full)},
            'trips': {CLASS_EXTERNAL_TO_INTERNAL: n_ei, CLASS_INTERNAL_TO_EXTERNAL: n_ie,
                      CLASS_THROUGH: n_ee, CLASS_INTERNAL: n_ii},
            **({'level': level} if level else {}),
        }
    return trips, info


def planned_km(trips: Sequence[FreightTrip], converter, circuity: float) -> Dict[str, Dict[str, float]]:
    """Planned veh-km per vehicle class and trip class (straight line x circuity)."""
    out: Dict[str, Dict[str, float]] = {}
    for t in trips:
        ox, oy = converter.latlon_to_utm(t.origin_lat, t.origin_lon)
        dx, dy = converter.latlon_to_utm(t.dest_lat, t.dest_lon)
        km = math.hypot(dx - ox, dy - oy) / 1000.0 * circuity
        out.setdefault(t.vehicle_class, {}).setdefault(t.trip_class, 0.0)
        out[t.vehicle_class][t.trip_class] += km
    return out


def generate_truck_plans(config: Dict, network_path: Path,
                         summary_path: Optional[Path] = None) -> List:
    """The truck layer end to end: stations, trip ends, trips, plans, summary."""
    from models.external.generator import _region_geometry
    from models.external.stations import build_stations
    from models.freight.plans import trips_to_plans, write_trucks_summary
    from utils.coordinates import CoordinateConverter

    logger.info("=" * 60)
    logger.info("GENERATING TRUCKS (boundary HPMS + internal QRFM)")
    logger.info("=" * 60)
    freight_cfg = config.get('freight', {})
    if float(freight_cfg.get('demand_scale', 1.0)) != 1.0:
        logger.warning(f"freight.demand_scale={freight_cfg.get('demand_scale')} is ignored by "
                       f"freight.model='trucks': the level comes from HPMS and QRFM")
    cfg = settings(config)
    converter = CoordinateConverter(utm_epsg=config['coordinates']['utm_epsg'])
    rng = np.random.default_rng(int(freight_cfg.get('random_seed',
                                                    config.get('plan_generation', {}).get('random_seed', 42))))

    stations, st_stats = build_stations(config, Path(network_path), _region_geometry(config), converter)
    blocks = load_block_ends(config, float(cfg['persons_per_household']))
    zones = build_zones(blocks, converter, int(cfg['zone_digits']))
    region_level = None
    level_info = None
    if cfg['internal_level'] == 'hpms':
        from models.freight.hpms_region import resolve_region_truck_km
        level_info = resolve_region_truck_km(config)
        if level_info is None:
            logger.warning("Truck layer: HPMS region truck-km unavailable; the QRFM rates set the "
                           "internal level")
        else:
            region_level = {SINGLE_UNIT: level_info['single_unit'], COMBINATION: level_info['combination']}
    trips, info = generate_truck_trips(config, stations, zones, converter, rng, region_level)
    info['hpms_region'] = level_info
    info.update(stations_build=st_stats, trip_ends_input=blocks.attrs.get('info', {}),
                n_zones=len(zones.zone_ids), settings={k: cfg[k] for k in cfg})

    km = planned_km(trips, converter, float(cfg['circuity']))
    sf = float(config.get('plan_generation', {}).get('scaling_factor', 1.0))
    info['planned_km_unscaled'] = {v: {c: round(x / sf) for c, x in d.items()} for v, d in km.items()}
    # One blended truck vehicle type (models/freight/vehicles.py): weight the
    # PCE by the planned km of each class.
    tot = {v: sum(d.values()) for v, d in km.items()}
    if sum(tot.values()) > 0:
        config.setdefault('freight', {})['vehicle_mix'] = {
            v: round(tot.get(v, 0.0) / sum(tot.values()), 4) for v in VEHICLE_CLASSES}
        info['vehicle_mix_by_km'] = config['freight']['vehicle_mix']

    by_trip_class: Dict[str, int] = {}
    for t in trips:
        by_trip_class[t.trip_class] = by_trip_class.get(t.trip_class, 0) + 1
    logger.info(f"Truck layer: {len(trips):,} trips {by_trip_class}; "
                f"stations {len(stations)} (HPMS matched {info['stations']['n_matched']}); "
                f"{len(zones.zone_ids):,} zones")
    plans = trips_to_plans(trips, config)
    if summary_path is not None:
        write_trucks_summary(summary_path, trips=trips, info=info, config=config)
    return plans

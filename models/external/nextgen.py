# SPDX-License-Identifier: GPL-3.0-or-later
"""External travel totals from the NextGen NHTS origin-destination data.

Source: FHWA NextGen NHTS Passenger OD, https://nhts.ornl.gov/od (bulk files
under ``/od/assets/data/``). Each row is one zone pair with the annual number of
trips, split by mode (air, rail, vehicle, active/ferry), purpose (work,
non-work) and eight distance bands. The 583 zones are the MSA part in each
state, plus the non-MSA areas of each state. The trips come from location
data (truck drivers removed) and are weighted to the population.

The data has no hour of day and no through trips (only origin and
destination). This module therefore gives only the daily E-I and I-E totals of
the region, by partner zone, purpose and distance band, and the E-E pairs
whose line passes over the region. Station shares, time of day and the
internal trip ends come from other sources (see generator.py).

A region does not always fill its NextGen zones. Madison (Dane County) is 82%
of the Madison MSA zone, so NextGen cannot see the trips between Dane and the
other three MSA counties. For such a "rest of zone", the module uses LODES:
the work trips per LODES boundary job are measured on the part of the
boundary that NextGen does see, and that rate is applied to the LODES jobs
between the region and the rest of its zones. Non-work trips use the
non-work/work ratio of the short NextGen crossings.

Measured on Twin Cities (15 counties = MSA minus Sibley County), 2022 annual
/ 365: 277k vehicle person-trips out and 254k in per day, 34% work. LODES
boundary commuting (295k jobs, ~590k trips) is 2.8 times the NextGen work
crossings.
"""

from __future__ import annotations

import json
import logging
import math
import urllib.request
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple  # noqa: F401

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

NEXTGEN_BASE_URL = "https://nhts.ornl.gov/od/assets/data/"
ZONE_ARCHIVE = "NextGen_OD_Zone_ESRI_11152022.zip"
ZONE_SHAPEFILE = "NextGen_OD_Zone_ESRI_11152022/NextGen_Zone_0825.shp"

#: Vehicle distance bands of the NextGen table, in miles (the last is open).
BAND_COLUMNS = ('vehicle_0_10mi', 'vehicle_10_25mi', 'vehicle_25_50mi', 'vehicle_50_75mi',
                'vehicle_75_100mi', 'vehicle_100_150mi', 'vehicle_150_300mi', 'vehicle_gt300mi')
BAND_EDGES_MI = (0.0, 10.0, 25.0, 50.0, 75.0, 100.0, 150.0, 300.0, 500.0)

PURPOSE_WORK = 'work'
PURPOSE_NONWORK = 'nonwork'

KM_PER_MILE = 1.609344


class NextGenUnavailable(RuntimeError):
    """The NextGen files cannot be found or downloaded."""


# ---------------------------------------------------------------------------
# Files
# ---------------------------------------------------------------------------

def _download(url: str, path: Path, timeout: float = 300.0) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.part')
    logger.info(f"  Downloading {url}")
    with urllib.request.urlopen(url, timeout=timeout) as response, open(tmp, 'wb') as out:
        while True:
            chunk = response.read(1 << 20)
            if not chunk:
                break
            out.write(chunk)
    tmp.replace(path)


def ensure_files(data_dir: Path, year: int = 2022) -> Tuple[Path, Path]:
    """Return (annual OD csv, zone shapefile); download them on first use."""
    root = Path(data_dir) / 'nextgen_od'
    archive = root / f"{year}_Passenger_OD_Annual.zip"
    csv = root / f"{year}_Passenger_OD_Annual_Data.csv"
    zones = root / ZONE_SHAPEFILE
    try:
        if not csv.exists():
            if not archive.exists():
                _download(NEXTGEN_BASE_URL + archive.name, archive)
            with zipfile.ZipFile(archive) as z:
                z.extract(csv.name, root)
        if not zones.exists():
            zarch = root / ZONE_ARCHIVE
            if not zarch.exists():
                _download(NEXTGEN_BASE_URL + ZONE_ARCHIVE, zarch)
            with zipfile.ZipFile(zarch) as z:
                z.extractall(root)
    except Exception as exc:  # noqa: BLE001
        raise NextGenUnavailable(f"NextGen OD files not available: {exc}") from exc
    return csv, zones


def load_county_population(data_dir: Path) -> Dict[str, int]:
    """County population {GEOID: people}, ACS 5-year, cached in data/counties."""
    path = Path(data_dir) / 'counties' / 'county_population.json'
    if path.exists():
        data = json.loads(path.read_text())
        if data:
            return {k: int(v) for k, v in data.items()}
    url = "https://api.census.gov/data/2022/acs/acs5?get=B01003_001E&for=county:*"
    with urllib.request.urlopen(url, timeout=120) as response:
        rows = json.loads(response.read().decode('utf-8'))
    data = {f"{r[1]}{r[2]}": int(r[0]) for r in rows[1:] if r[0] not in (None, '')}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data))
    return data


# ---------------------------------------------------------------------------
# Zones
# ---------------------------------------------------------------------------

@dataclass
class ZoneSet:
    """NextGen zones with their member counties, population and centroid.

    ``centroid`` is the population-weighted mean of the member county
    centroids, in the projected CRS of the run (metres).
    """
    county_zone: Dict[str, str]
    zone_counties: Dict[str, List[str]]
    zone_pop: Dict[str, float]
    zone_name: Dict[str, str]
    centroid: Dict[str, Tuple[float, float]]
    county_centroid: Dict[str, Tuple[float, float]]
    county_pop: Dict[str, float]


def build_zone_set(zone_shp: Path, data_dir: Path, utm_epsg: str) -> ZoneSet:
    """Put every US county into the NextGen zone that holds its centroid."""
    import geopandas as gpd
    from utils.region_utils import load_county_polygons  # noqa: F401  (downloads the shapefile)

    county_shp = Path(data_dir) / 'counties' / 'cb_2022_us_county_500k.shp'
    if not county_shp.exists():
        load_county_polygons(['00000'], str(data_dir))
    counties = gpd.read_file(county_shp)
    counties['GEOID'] = counties['STATEFP'] + counties['COUNTYFP']
    counties = counties.to_crs(utm_epsg)
    pts = counties[['GEOID', 'geometry']].copy()
    pts['geometry'] = counties.geometry.representative_point()

    zones = gpd.read_file(zone_shp).to_crs(utm_epsg)[['zone_id', 'zone_name', 'geometry']]
    joined = gpd.sjoin(pts, zones, how='left', predicate='within')
    # A coastal county centroid can fall just outside a generalised zone polygon.
    missing = joined['zone_id'].isna()
    if missing.any():
        near = gpd.sjoin_nearest(pts[missing.values], zones, how='left')
        joined.loc[missing, 'zone_id'] = near['zone_id'].values
        joined.loc[missing, 'zone_name'] = near['zone_name'].values

    pop = load_county_population(data_dir)
    county_zone, zone_counties, zone_pop, zone_name = {}, {}, {}, {}
    cx, cy, county_centroid, county_pop = {}, {}, {}, {}
    for row in joined.itertuples():
        g, z = row.GEOID, row.zone_id
        if not isinstance(z, str):
            continue
        p = float(pop.get(g, 0))
        x, y = row.geometry.x, row.geometry.y
        county_zone[g] = z
        zone_counties.setdefault(z, []).append(g)
        zone_name[z] = row.zone_name
        zone_pop[z] = zone_pop.get(z, 0.0) + p
        cx[z] = cx.get(z, 0.0) + p * x
        cy[z] = cy.get(z, 0.0) + p * y
        county_centroid[g] = (x, y)
        county_pop[g] = p
    centroid = {z: (cx[z] / zone_pop[z], cy[z] / zone_pop[z]) for z in zone_pop if zone_pop[z] > 0}
    return ZoneSet(county_zone, zone_counties, zone_pop, zone_name, centroid,
                   county_centroid, county_pop)


# ---------------------------------------------------------------------------
# Totals
# ---------------------------------------------------------------------------

@dataclass
class Partner:
    """One outside place that trips cross the boundary to or from.

    ``kind`` is 'zone' (a NextGen zone outside the region) or 'county' (a
    county in the rest of a region zone, estimated from LODES).
    Trip numbers are vehicle trips per weekday (not yet scaled).
    """
    partner_id: str
    name: str
    kind: str
    x: float
    y: float
    counties: List[str]
    inbound: Dict[str, float] = field(default_factory=dict)    # purpose -> trips
    outbound: Dict[str, float] = field(default_factory=dict)
    band_shares: Optional[np.ndarray] = None                 # vehicle distance mix
    county_xy: Optional[np.ndarray] = None                   # member county centroids (m)

    def total(self) -> float:
        return sum(self.inbound.values()) + sum(self.outbound.values())


@dataclass
class ExternalTotals:
    partners: List[Partner]
    through: List[Tuple[str, str, float]]       # (from partner id, to partner id, veh trips)
    diagnostics: Dict


def _read_od(csv: Path) -> pd.DataFrame:
    cols = ['origin_zone_id', 'destination_zone_id', 'mode_vehicle', 'purpose_work',
            'purpose_nonwork', 'annual_total_trips', *BAND_COLUMNS]
    return pd.read_csv(csv, usecols=cols)


def compute_totals(config: Dict, region_geom, region_counties: Sequence[str],
                   occupancy: float, weekday_factor: float,
                   lodes_boundary: Optional[pd.DataFrame] = None) -> ExternalTotals:
    """Daily weekday vehicle trips across the region boundary, by partner.

    Args:
        region_geom: union of the region county polygons (projected CRS).
        occupancy: persons per vehicle trip for the crossing trips (survey).
        weekday_factor: weekday / 7-day mean trip rate (survey).
        lodes_boundary: LODES boundary jobs with columns home_county,
            work_county, jobs (one row per county pair with exactly one end in
            the region). Needed only when the region does not fill its zones.
    """
    ext_cfg = config.get('external', {})
    data_dir = Path(config['data']['data_dir'])
    year = int(ext_cfg.get('nextgen_year', 2022))
    csv, zone_shp = ensure_files(data_dir, year)
    zs = build_zone_set(zone_shp, data_dir, config['coordinates']['utm_epsg'])

    region_counties = list(region_counties)
    region_set = set(region_counties)
    region_zones = sorted({zs.county_zone[c] for c in region_counties if c in zs.county_zone})
    if not region_zones:
        raise NextGenUnavailable("No NextGen zone holds a region county")

    # Region share of each region zone (population), and the rest-of-zone counties.
    coverage = {}
    rest_counties = []
    for z in region_zones:
        inside = sum(zs.county_pop.get(c, 0) for c in zs.zone_counties[z] if c in region_set)
        coverage[z] = inside / zs.zone_pop[z] if zs.zone_pop[z] > 0 else 1.0
        rest_counties += [c for c in zs.zone_counties[z] if c not in region_set]
    logger.info("  NextGen region zones: " + ", ".join(
        f"{z} ({zs.zone_name[z]}, region holds {coverage[z]:.1%} of its people)" for z in region_zones))

    df = _read_od(csv)
    to_day = weekday_factor / 365.0 / occupancy      # annual person trips -> weekday vehicle trips
    rz = set(region_zones)
    o_in, d_in = df.origin_zone_id.isin(rz), df.destination_zone_id.isin(rz)

    # The vehicle share of each purpose is not published; use the row's vehicle
    # share for both purposes (trips across a boundary are 85-95% vehicle).
    veh_share = (df.mode_vehicle / df.annual_total_trips.where(df.annual_total_trips > 0)).fillna(0.0)
    df['veh_work'] = df.purpose_work * veh_share
    df['veh_nonwork'] = df.purpose_nonwork * veh_share

    partners: Dict[str, Partner] = {}

    def partner_for_zone(z: str) -> Partner:
        if z not in partners:
            x, y = zs.centroid.get(z, (np.nan, np.nan))
            partners[z] = Partner(z, zs.zone_name.get(z, z), 'zone', x, y, zs.zone_counties.get(z, []),
                                  {PURPOSE_WORK: 0.0, PURPOSE_NONWORK: 0.0},
                                  {PURPOSE_WORK: 0.0, PURPOSE_NONWORK: 0.0},
                                  np.zeros(len(BAND_COLUMNS)),
                                  np.array([zs.county_centroid[c] for c in zs.zone_counties.get(z, [])
                                            if c in zs.county_centroid] or [(x, y)], dtype=float))
        return partners[z]

    out_rows = df[o_in & ~d_in]
    in_rows = df[~o_in & d_in]
    for rows, side, ext_col, reg_col in ((out_rows, 'outbound', 'destination_zone_id', 'origin_zone_id'),
                                         (in_rows, 'inbound', 'origin_zone_id', 'destination_zone_id')):
        for r in rows.itertuples(index=False):
            cov = coverage[getattr(r, reg_col)]
            p = partner_for_zone(getattr(r, ext_col))
            tgt = getattr(p, side)
            tgt[PURPOSE_WORK] += r.veh_work * to_day * cov
            tgt[PURPOSE_NONWORK] += r.veh_nonwork * to_day * cov
            p.band_shares += np.array([getattr(r, c) for c in BAND_COLUMNS]) * cov
    seen_work = sum(p.inbound[PURPOSE_WORK] + p.outbound[PURPOSE_WORK] for p in partners.values())
    seen_nonwork = sum(p.inbound[PURPOSE_NONWORK] + p.outbound[PURPOSE_NONWORK] for p in partners.values())

    # Short-crossing non-work/work ratio (trips under 25 miles), for rest-of-zone partners.
    short = pd.concat([out_rows, in_rows])
    short_frac = ((short[BAND_COLUMNS[0]] + short[BAND_COLUMNS[1]])
                  / short.mode_vehicle.where(short.mode_vehicle > 0)).fillna(0.0)
    nw_ratio_short = float((short.veh_nonwork * short_frac).sum()
                           / max((short.veh_work * short_frac).sum(), 1e-9))
    short_bands = (short[list(BAND_COLUMNS)].sum().to_numpy()
                   * np.array([1, 1, 1, 0, 0, 0, 0, 0], dtype=float))

    diag = {'region_zones': {z: {'name': zs.zone_name[z], 'region_population_share': round(coverage[z], 4)}
                             for z in region_zones},
            'occupancy': round(occupancy, 3), 'weekday_factor': round(weekday_factor, 3),
            'nextgen_year': year,
            'seen_vehicle_trips': {'work': round(seen_work), 'nonwork': round(seen_nonwork)}}

    # Rest of the region zones, from LODES.
    if rest_counties:
        diag['rest_of_zone'] = _add_rest_of_zone(
            partners, zs, rest_counties, region_set, lodes_boundary,
            seen_work, nw_ratio_short, short_bands)

    # E-E pairs whose straight line between the population centroids passes
    # over the region for at least min_inside_km.
    through, tdiag = _through_pairs(df, zs, rz, region_geom, to_day, partner_for_zone,
                                    min_inside_km=float(ext_cfg.get('through_min_inside_km', 15.0)),
                                    max_centroid_km=float(ext_cfg.get('through_max_centroid_km', 800.0)),
                                    circuity=float(ext_cfg.get('circuity', config.get('poi_assignment', {})
                                                               .get('survey_circuity', 1.25))))
    diag['through'] = tdiag

    for p in partners.values():
        s = p.band_shares.sum() if p.band_shares is not None else 0.0
        p.band_shares = (p.band_shares / s) if s > 0 else None

    plist = sorted(partners.values(), key=lambda p: -p.total())
    diag['vehicle_trips_per_weekday'] = {
        'inbound': round(sum(sum(p.inbound.values()) for p in plist)),
        'outbound': round(sum(sum(p.outbound.values()) for p in plist)),
        'through': round(sum(t[2] for t in through)),
        'work_share': round(sum(p.inbound[PURPOSE_WORK] + p.outbound[PURPOSE_WORK] for p in plist)
                            / max(sum(p.total() for p in plist), 1e-9), 4),
    }
    diag['top_partners'] = [
        {'id': p.partner_id, 'name': p.name, 'kind': p.kind,
         'inbound': round(sum(p.inbound.values())), 'outbound': round(sum(p.outbound.values()))}
        for p in plist[:15]]
    v = diag['vehicle_trips_per_weekday']
    logger.info(f"  External vehicle trips per weekday (NextGen {year}, occupancy {occupancy:.2f}, "
                f"weekday factor {weekday_factor:.2f}): in {v['inbound']:,}, out {v['outbound']:,}, "
                f"through {v['through']:,}, work share {v['work_share']:.1%}")
    return ExternalTotals(plist, through, diag)


def _add_rest_of_zone(partners: Dict[str, Partner], zs: ZoneSet, rest_counties: List[str],
                      region_set: set, lodes_boundary: Optional[pd.DataFrame],
                      seen_work: float, nw_ratio_short: float, short_bands: np.ndarray) -> Dict:
    """Trips between the region and the other counties of its zones (LODES based).

    rate = NextGen work crossings / LODES boundary jobs, both measured on the
    part of the boundary NextGen sees (partners outside the region zones).
    Each LODES job in the rest of the zone then gives rate/2 trips in and
    rate/2 trips out; non-work trips = work trips x the non-work/work ratio of
    NextGen crossings under 25 miles.
    """
    if lodes_boundary is None or lodes_boundary.empty:
        logger.warning(f"  {len(rest_counties)} counties share a NextGen zone with the region, but "
                       f"no LODES boundary flows were given: their trips are left out")
        return {'counties': rest_counties, 'estimated': False}
    lb = lodes_boundary.copy()
    lb['ext'] = np.where(lb.home_county.isin(region_set), lb.work_county, lb.home_county)
    rest_set = set(rest_counties)
    jobs_seen = float(lb.loc[~lb.ext.isin(rest_set), 'jobs'].sum())
    if jobs_seen <= 0 or seen_work <= 0:
        return {'counties': rest_counties, 'estimated': False, 'reason': 'no seen boundary jobs'}
    rate = seen_work / jobs_seen
    bands = short_bands / short_bands.sum() if short_bands.sum() > 0 else None
    per_county = {}
    for c in rest_counties:
        jobs = float(lb.loc[lb.ext == c, 'jobs'].sum())
        if jobs <= 0:
            continue
        work_each_way = rate * jobs / 2.0
        x, y = zs.county_centroid[c]
        partners[c] = Partner(c, f"county {c} (rest of zone)", 'county', x, y, [c],
                              {PURPOSE_WORK: work_each_way, PURPOSE_NONWORK: work_each_way * nw_ratio_short},
                              {PURPOSE_WORK: work_each_way, PURPOSE_NONWORK: work_each_way * nw_ratio_short},
                              None if bands is None else bands.copy(),
                              np.array([(x, y)], dtype=float))
        per_county[c] = round(2 * work_each_way * (1 + nw_ratio_short))
    logger.info(f"  Rest of zone ({len(rest_counties)} counties): {rate:.3f} work crossings per "
                f"LODES boundary job, non-work/work {nw_ratio_short:.2f}; "
                f"{sum(per_county.values()):,} vehicle trips per weekday")
    return {'counties': rest_counties, 'estimated': True,
            'work_trips_per_lodes_job': round(rate, 4),
            'nonwork_per_work_short': round(nw_ratio_short, 3),
            'vehicle_trips_by_county': per_county}


def _through_pairs(df: pd.DataFrame, zs: ZoneSet, region_zones: set, region_geom, to_day: float,
                   partner_for_zone, min_inside_km: float, max_centroid_km: float,
                   circuity: float = 1.25, min_pair_trips: float = 5.0, prefilter_km: float = 150.0
                   ) -> Tuple[List[Tuple[str, str, float]], Dict]:
    """E-E trips of NextGen zone pairs that pass over the region.

    A zone centroid is a poor end point: a non-MSA zone can lie around the
    region (WI-NonMSA (S) around Dane County), so its centroid line to any
    other zone crosses the region although most of its trips do not.
    Instead, each zone pair is split into its county pairs. A county pair
    has weight pop_i x pop_j, re-weighted so that the distance mix of the
    county pairs (beeline x circuity) equals the NextGen vehicle distance mix
    of the zone pair. The through share is the weight of the county pairs
    whose straight line passes over the region for at least min_inside_km.
    """
    import shapely
    c = region_geom.centroid
    near = {z for z, (x, y) in zs.centroid.items()
            if z not in region_zones and math.hypot(x - c.x, y - c.y) <= max_centroid_km * 1000.0}
    sub = df[df.origin_zone_id.isin(near) & df.destination_zone_id.isin(near)
             & (df.origin_zone_id != df.destination_zone_id)
             & (df.mode_vehicle * to_day >= min_pair_trips)]
    if sub.empty:
        return [], {'pairs': 0}
    # Prefilter: the centroid line passes near the region.
    a = np.array([zs.centroid[z] for z in sub.origin_zone_id])
    b = np.array([zs.centroid[z] for z in sub.destination_zone_id])
    lines = shapely.linestrings(np.stack([a, b], axis=1))
    sub = sub[shapely.distance(lines, region_geom) <= prefilter_km * 1000.0]

    edges_km = np.array(BAND_EDGES_MI[1:-1]) * KM_PER_MILE
    county_xy = {z: np.array([zs.county_centroid[k] for k in zs.zone_counties[z]]) for z in near}
    county_p = {z: np.array([zs.county_pop[k] for k in zs.zone_counties[z]], float) for z in near}

    out = []
    n_checked = 0
    for r in sub.itertuples(index=False):
        oz, dz = r.origin_zone_id, r.destination_zone_id
        xa, xb = county_xy[oz], county_xy[dz]
        pa, pb = county_p[oz], county_p[dz]
        w = pa[:, None] * pb[None, :]
        d = np.hypot(xa[:, None, 0] - xb[None, :, 0], xa[:, None, 1] - xb[None, :, 1]) / 1000.0
        band = np.searchsorted(edges_km, d * circuity, side='right')
        target = np.array([getattr(r, col) for col in BAND_COLUMNS], float)
        if target.sum() <= 0 or w.sum() <= 0:
            continue
        have = np.bincount(band.ravel(), weights=w.ravel(), minlength=len(BAND_COLUMNS))
        target = np.where(have > 0, target, 0.0)
        if target.sum() <= 0:
            target = have
        f = np.divide(target / target.sum(), have, out=np.zeros_like(have), where=have > 0)
        omega = w * f[band]
        seg = shapely.linestrings(np.stack([np.repeat(xa, len(xb), axis=0),
                                            np.tile(xb, (len(xa), 1))], axis=1))
        inside = shapely.length(shapely.intersection(seg, region_geom)).reshape(d.shape) / 1000.0
        n_checked += 1
        share = float((omega * (inside >= min_inside_km)).sum() / omega.sum())
        if share > 0:
            partner_for_zone(oz)
            partner_for_zone(dz)
            out.append((oz, dz, float(r.mode_vehicle) * to_day * share))
    total = sum(t[2] for t in out)
    return out, {'pairs': len(out), 'pairs_checked': n_checked, 'vehicle_trips': round(total),
                 'min_inside_km': min_inside_km, 'max_centroid_km': max_centroid_km,
                 'method': 'county pairs, NextGen distance mix'}

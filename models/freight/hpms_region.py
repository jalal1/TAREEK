# SPDX-License-Identifier: GPL-3.0-or-later
"""Truck-km per day of the region counties from HPMS (the truck layer level).

Measured on 2026-11-29 (``private_docs/done.md`` item 53):

* Since 2026-11-30 the rows come from the FHWA state service of the data
  year (``hpms_match.hpms_service_urls``); the old 2020 view is refused.
  The numbers below were measured on that 2020 view.
* The HPMS view ``hpms_v2_view`` repeats each milepoint range of a Route_ID
  once per data item (Dane County and all 15 Twin Cities counties: the raw sum
  of AADT x length is 3.00x the de-duplicated one). The raw sum is 55 M veh-km
  on Dane County against 24 M from WisDOT; de-duplicated it is 18.4 M on
  F_SYSTEM 1-5 (local roads are not in HPMS). So the ranges of one Route_ID
  are counted once here.
* Truck AADT is reported on almost every F_SYSTEM 1-3 segment but on few
  F_SYSTEM 4-7 segments (Twin Cities F4: 32.6 M veh-km, 0.08 M truck-km). A
  range with AADT but no truck AADT gets the truck share of the ranges of the
  same F_SYSTEM that report trucks (veh-km weighted), the same rule as the
  external stations (``models.external.stations.truck_share_by_f_system``).
  An F_SYSTEM with no reported trucks gets the FHWA national urban share.

Result on the 2020 view (single-unit + combination truck-km per day): Dane
County 2.6 M, Twin Cities 15 counties 7.2 M. On the 2024 state services
(2026-11-30): Dane 2.8 M, Twin Cities 11.2 M. The de-duplication is kept for
the state services; it does nothing where a range is given once.
"""

from __future__ import annotations

import gzip
import json
import time
from typing import Dict, List, Optional, Sequence

import numpy as np
import pandas as pd

from utils.logger import setup_logger

logger = setup_logger(__name__)

KM_PER_MILE = 1.609344
ROW_FIELDS = ('OBJECTID', 'Route_ID', 'Begin_Point', 'End_Point', 'F_SYSTEM',
              'AADT', 'AADT_SINGLE_UNIT', 'AADT_COMBINATION', 'DATA_YEAR')


def fetch_county_rows(client, state_fips: str, county_fips: str,
                      max_pages: int = 400, service_url: Optional[str] = None) -> Optional[List[Dict]]:
    """HPMS attribute rows (no geometry) of one county, or None on failure.

    ``client`` is a ``HPMSGeometryClient`` (its cache directory, cache age and
    HTTP request with retry are reused). ``service_url``: the service of the
    county's state (default: the client's first service). The rows have the
    package's field names (``hpms_match.normalise_properties``).
    """
    import models.freight.hpms_match as hm

    url = service_url or client.service_url
    hm.check_service_url(url)
    fld = lambda n: hm.service_field(url, n)  # noqa: E731
    cache = None
    if client.cache_dir is not None:
        cache = client.cache_dir / (f"hpms_rows_{client.service_key(url)}_"
                                    f"{int(state_fips):02d}_{int(county_fips):03d}.json.gz")
        if cache.exists():
            try:
                payload = json.loads(gzip.decompress(cache.read_bytes()).decode('utf-8'))
                age = (time.time() - float(payload['fetched_at'])) / 86400.0
                if age <= client.cache_days:
                    return [hm.normalise_properties(r) for r in payload['rows']]
            except Exception as exc:  # noqa: BLE001 - a bad cache entry is not fatal
                logger.warning(f"Ignoring unreadable HPMS row cache {cache}: {exc}")
    if not client.enabled:
        return None
    rows: List[Dict] = []
    offset = 0
    for _ in range(max_pages):
        params = {'where': f"{fld('State_Code')}={int(state_fips)} AND "
                           f"{fld('COUNTY_CODE')}={int(county_fips)}",
                  'outFields': ','.join(fld(n) for n in ROW_FIELDS), 'returnGeometry': 'false',
                  'orderByFields': fld('OBJECTID'), 'resultOffset': offset,
                  'resultRecordCount': client.page_size, 'f': 'json'}
        payload = client._request(f"{url}/query", params)
        if payload is None:
            return None
        batch = [hm.normalise_properties(f['attributes']) for f in payload.get('features', [])]
        rows.extend(batch)
        if len(batch) < client.page_size and not payload.get('exceededTransferLimit'):
            break
        offset += len(batch)
    else:
        logger.warning(f"HPMS rows of county {state_fips}{county_fips}: page ceiling reached")
        return None
    if cache is not None:
        try:
            cache.parent.mkdir(parents=True, exist_ok=True)
            cache.write_bytes(gzip.compress(json.dumps(
                {'fetched_at': time.time(), 'rows': rows}).encode('utf-8')))
        except Exception as exc:  # noqa: BLE001 - caching must never fail a run
            logger.warning(f"Could not cache HPMS rows (run unaffected): {exc}")
    return rows


def dedup_ranges(rows: Sequence[Dict]) -> pd.DataFrame:
    """One record per elementary milepoint range of each Route_ID.

    Columns: f_system, km, aadt, single_unit, combination. Where copies of a
    range disagree, the copy with the largest AADT is kept; its truck AADT is
    taken from any copy that reports trucks.
    """
    df = pd.DataFrame(list(rows))
    cols = ['f_system', 'km', 'aadt', 'single_unit', 'combination']
    if df.empty:
        return pd.DataFrame(columns=cols)
    for c in ('Begin_Point', 'End_Point', 'AADT', 'AADT_SINGLE_UNIT', 'AADT_COMBINATION', 'F_SYSTEM'):
        df[c] = pd.to_numeric(df.get(c), errors='coerce')
    df = df[(df['End_Point'] > df['Begin_Point']) & (df['AADT'] > 0)]
    out = []
    for _, r in df.groupby('Route_ID', sort=False):
        b = r['Begin_Point'].round(4).to_numpy()
        e = r['End_Point'].round(4).to_numpy()
        aadt = r['AADT'].to_numpy()
        su = r['AADT_SINGLE_UNIT'].fillna(0.0).to_numpy()
        co = r['AADT_COMBINATION'].fillna(0.0).to_numpy()
        fs = r['F_SYSTEM'].fillna(0).to_numpy()
        pts = np.unique(np.concatenate([b, e]))
        lo, hi = pts[:-1], pts[1:]
        cover = (b[None, :] <= lo[:, None]) & (e[None, :] >= hi[:, None])     # (ranges, rows)
        has = cover.any(axis=1)
        if not has.any():
            continue
        lo, hi, cover = lo[has], hi[has], cover[has]
        pick = np.where(cover, aadt[None, :], -1.0).argmax(axis=1)
        truck = (su + co) > 0
        tpick = np.where(cover & truck[None, :], aadt[None, :], -1.0).argmax(axis=1)
        has_t = (cover & truck[None, :]).any(axis=1)
        out.append(pd.DataFrame({
            'f_system': fs[pick].astype(int),
            'km': (hi - lo) * KM_PER_MILE,
            'aadt': aadt[pick],
            'single_unit': np.where(has_t, su[tpick], 0.0),
            'combination': np.where(has_t, co[tpick], 0.0),
        }))
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame(columns=cols)


def region_truck_km(ranges: pd.DataFrame) -> Dict:
    """Truck-km per day by class, with missing truck AADT filled per F_SYSTEM."""
    from models.freight.truck_share import national_truck_share

    by_f: Dict[int, Dict[str, float]] = {}
    tot = {'veh_km': 0.0, 'single_unit': 0.0, 'combination': 0.0,
           'reported_single_unit': 0.0, 'reported_combination': 0.0}
    for f, g in ranges.groupby('f_system'):
        vkm = g['aadt'] * g['km']
        rep = (g['single_unit'] + g['combination']) > 0
        su_r = float((g['single_unit'] * g['km'])[rep].sum())
        co_r = float((g['combination'] * g['km'])[rep].sum())
        vkm_r = float(vkm[rep].sum())
        if vkm_r > 0 and su_r + co_r > 0:
            su_share, co_share, source = su_r / vkm_r, co_r / vkm_r, 'hpms'
        else:
            ts = national_truck_share(int(f) if f else 4, False)
            su_share, co_share, source = float(ts.single_unit), float(ts.combination), 'national'
        vkm_m = float(vkm[~rep].sum())
        su = su_r + vkm_m * su_share
        co = co_r + vkm_m * co_share
        by_f[int(f)] = {'road_km': round(float(g['km'].sum()), 1), 'veh_km': round(float(vkm.sum())),
                        'reported_share': round(vkm_r / float(vkm.sum()), 4) if vkm.sum() > 0 else 0.0,
                        'single_unit_km': round(su), 'combination_km': round(co),
                        'fill_share': [round(su_share, 4), round(co_share, 4)], 'fill_source': source}
        tot['veh_km'] += float(vkm.sum())
        tot['single_unit'] += su
        tot['combination'] += co
        tot['reported_single_unit'] += su_r
        tot['reported_combination'] += co_r
    return {**{k: round(v) for k, v in tot.items()}, 'by_f_system': by_f}


def resolve_region_truck_km(config: Dict) -> Optional[Dict]:
    """Region truck-km per day from HPMS, or None when HPMS cannot be read."""
    import models.freight.hpms_match as hm
    from utils.region_utils import RegionHelper

    hpms_cfg = config.get('freight', {}).get('hpms', {})
    if not hpms_cfg.get('enabled', True):
        return None
    mapping = RegionHelper(config).get_county_fips_mapping()
    client = hm.client_from_config(config, enabled=True)
    override = bool(hpms_cfg.get('service_url'))
    frames, counties = [], []
    for state, county_list in mapping.items():
        urls = [client.service_url] if override else hm.hpms_service_urls(config, [state])
        if not urls:
            logger.warning(f"HPMS: no state service for FIPS {state}")
            return None
        url = urls[0]
        for county in county_list:
            rows = fetch_county_rows(client, state, county, service_url=url)
            if rows is None:
                logger.warning(f"HPMS rows of county {state}{county} unavailable")
                return None
            years = hm.check_feature_years(rows)
            logger.info(f"HPMS rows of county {state}{county}: {len(rows):,}, data years {years}")
            frames.append(dedup_ranges(rows))
            counties.append(f"{state}{county}")
    if not frames:
        return None
    out = region_truck_km(pd.concat(frames, ignore_index=True))
    out['counties'] = counties
    logger.info(f"HPMS region trucks: {out['single_unit'] / 1e6:.2f} M single-unit + "
                f"{out['combination'] / 1e6:.2f} M combination truck-km/day "
                f"({len(counties)} counties, {out['veh_km'] / 1e6:.1f} M veh-km)")
    return out

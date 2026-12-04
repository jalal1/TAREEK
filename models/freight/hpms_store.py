# SPDX-License-Identifier: GPL-3.0-or-later
"""Local store of the HPMS road data: one file per state and data year.

Why: on 2026-12-03 the FHWA HPMS service (``geo.dot.gov``) failed for every
request ("The connection attempt failed", code 500). The runs then worked only
from the tile cache, which is keyed by the exact box, so a new station or box
missed it, and the code fell back quietly to capacity estimates.

Now every HPMS read comes from a local file ``<store_dir>/<ST>_<YEAR>.parquet``
(for example ``data/hpms/AZ_2025.parquet``). The service is used only to fill
a missing file, one time, with the whole state. The files have no expiry.

* Fill sources, in the order of ``FILL_SOURCES``:
  1. ``datahub``: the DOT open data portal (``data.transportation.gov``,
     "HPMS Spatial All Sections", one dataset per year, made by FHWA). Pages of
     50,000 rows of one state in ``:id`` order, with the needed fields only.
  2. ``arcgis``: the FHWA state service on ``geo.dot.gov``. Pages of 2,000
     features in object-id order (``objectid > last``); no deep offset, so the
     page limit of the service cannot cut the download.
  Each source first asks for the count of the state. Each page gets up to 5
  tries, with a pause between pages. The file is written only when the number
  of unique rows equals that count; it is written to a temporary file and then
  renamed. The file metadata records the source.
* Read: the box query (``box_features``), the rows of one county
  (``county_rows``) and the truck statistics of one road class
  (``class_statistics``) are done on the computer with the SQL rules of the
  service (a null value never passes a filter; a sum ignores nulls).
* No silent fallback: when a needed file is missing and the service fails,
  ``HPMSStoreError`` stops the run (``ensure_region`` runs before the plans).

The old tile cache (``hpms_geom_*``, ``hpms_rows_*``, ``hpms_<key>_*.json``)
is no longer read or written.

Command line (fill or show the files)::

    python -m models.freight.hpms_store fill AZ TX --year 2025 [--dir data/hpms]
    python -m models.freight.hpms_store info [--dir data/hpms]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from utils.logger import setup_logger

logger = setup_logger(__name__)

#: Version of the file layout. A file of another version is refused.
STORE_FORMAT = 1
#: Key of the metadata in the parquet schema.
META_KEY = b'tareek_hpms_store'
#: Default folder of the store (relative to the working directory).
DEFAULT_STORE_DIR = 'data/hpms'
#: The service gives at most 2,000 features in a page.
PAGE_SIZE = 2000
#: Rows in one page of the DOT open data portal.
DATAHUB_PAGE_SIZE = 50000
#: The fill sources, tried in this order (see the module text).
FILL_SOURCES = ('datahub', 'arcgis')
#: DOT open data portal: "HPMS Spatial All Sections - <year>" (FHWA).
DATAHUB_URL = 'https://data.transportation.gov/resource/{dataset}.json'
DATAHUB_DATASETS = {2024: '42um-tgh5', 2025: '6uzi-vq42'}
#: Store column -> field name in the DOT open data portal.
DATAHUB_FIELDS = {
    'state_code': 'stateid', 'county_code': 'county_id', 'route_id': 'route_id',
    'begin_point': 'begin_point', 'end_point': 'end_point', 'f_system': 'f_system',
    'urban_code': 'urban_id', 'aadt': 'aadt', 'aadt_single_unit': 'aadt_single_unit',
    'aadt_combination': 'aadt_combination', 'data_year': 'year_record',
    'facility_type': 'facility_type',
}
DATAHUB_GEOMETRY = 'line'
#: Waits (seconds) between the tries of one request: 5 tries in total.
RETRY_WAITS = (10, 30, 60, 120)
#: Pause (seconds) between two pages of a fill. Keeps the request rate low, so
#: that the service does not block this computer (a whole state is many pages).
PAGE_PAUSE = 2.0
#: A generic client name (no personal data); the urllib default is often blocked.
USER_AGENT = 'tareek-hpms-store/1'

#: Store column -> package field name (``hpms_match`` spelling). The service
#: name of each field comes from ``hpms_match.service_field``.
COLUMNS: Dict[str, str] = {
    'objectid': 'OBJECTID',
    'state_code': 'State_Code',
    'county_code': 'COUNTY_CODE',
    'route_id': 'Route_ID',
    'begin_point': 'Begin_Point',
    'end_point': 'End_Point',
    'f_system': 'F_SYSTEM',
    'urban_code': 'URBAN_CODE',
    'aadt': 'AADT',
    'aadt_single_unit': 'AADT_SINGLE_UNIT',
    'aadt_combination': 'AADT_COMBINATION',
    'data_year': 'DATA_YEAR',
    # 4 = ramp, 2 = two-way road, 1 = one-way road. Added 2026-12-04; a file
    # filled before has no such column (it reads as null).
    'facility_type': 'FACILITY_TYPE',
}
_INT_COLUMNS = ('objectid', 'state_code', 'county_code', 'f_system', 'urban_code', 'data_year',
                'facility_type')
_FLOAT_COLUMNS = ('begin_point', 'end_point', 'aadt', 'aadt_single_unit', 'aadt_combination')

#: The properties of a box feature: the same six fields the service gave.
BOX_FIELDS = ('AADT', 'AADT_SINGLE_UNIT', 'AADT_COMBINATION', 'F_SYSTEM', 'URBAN_CODE', 'DATA_YEAR',
              'FACILITY_TYPE')

_SERVICE_RE = re.compile(r'HPMS_FULL_([A-Z]{2})_(\d{4})/FeatureServer/0/?$')


class HPMSStoreError(RuntimeError):
    """A needed HPMS state file is missing and cannot be filled. Stops the run."""


class HPMSServiceError(RuntimeError):
    """The FHWA service did not give a usable answer."""


# ---------------------------------------------------------------------------
# Names and paths
# ---------------------------------------------------------------------------

def store_dir(config: Dict) -> Path:
    """The store folder: ``freight.hpms.cache_dir`` or ``data/hpms``."""
    raw = (config or {}).get('freight', {}).get('hpms', {}).get('cache_dir') or DEFAULT_STORE_DIR
    return Path(raw)


def state_file(directory: Path, state: str, year: int) -> Path:
    return Path(directory) / f"{state.upper()}_{int(year)}.parquet"


def parse_service_url(url: str) -> Tuple[str, int]:
    """(state, year) of an FHWA state service URL."""
    m = _SERVICE_RE.search(url or '')
    if not m:
        raise HPMSStoreError(
            f"HPMS service {url} is not an FHWA state service (HPMS_FULL_<ST>_<YEAR>); "
            f"the local store reads only these services")
    return m.group(1), int(m.group(2))


def service_url(state: str, year: int) -> str:
    from models.freight.hpms_match import HPMS_STATE_SERVICE
    return HPMS_STATE_SERVICE.format(state=state.upper(), year=int(year))


def hpms_needed(config: Dict) -> bool:
    """True when this run reads HPMS (freight or outside traffic, HPMS enabled)."""
    if not config.get('freight', {}).get('hpms', {}).get('enabled', True):
        return False
    return bool(config.get('freight', {}).get('enabled', False)
                or config.get('external', {}).get('enabled', False))


# ---------------------------------------------------------------------------
# Service requests (fill only)
# ---------------------------------------------------------------------------

def _post(url: str, params: Dict, timeout: float) -> Dict:
    """One POST; the parsed JSON. Raises ``HPMSServiceError``."""
    data = urllib.parse.urlencode(params).encode('utf-8')
    try:
        request = urllib.request.Request(url, data=data, headers={'User-Agent': USER_AGENT})
        with urllib.request.urlopen(request, timeout=timeout) as r:
            payload = json.loads(r.read().decode('utf-8'))
    except Exception as exc:  # noqa: BLE001 - reported as a service error
        raise HPMSServiceError(f"{type(exc).__name__}: {exc}") from exc
    if isinstance(payload, dict) and 'error' in payload:
        err = payload['error'] or {}
        raise HPMSServiceError(f"code {err.get('code')}: {err.get('message')}")
    return payload


def _get(url: str, params: Dict, timeout: float):
    """One GET; the parsed JSON. Raises ``HPMSServiceError``."""
    full = f"{url}?{urllib.parse.urlencode(params)}"
    try:
        request = urllib.request.Request(full, headers={'User-Agent': USER_AGENT})
        with urllib.request.urlopen(request, timeout=timeout) as r:
            payload = json.loads(r.read().decode('utf-8'))
    except Exception as exc:  # noqa: BLE001 - reported as a service error
        raise HPMSServiceError(f"{type(exc).__name__}: {exc}") from exc
    if isinstance(payload, dict) and ('error' in payload or 'code' in payload):
        raise HPMSServiceError(f"{payload.get('code')}: {payload.get('message')}")
    return payload


def _with_retry(request: Callable[[], Dict], what: str, waits: Sequence[float]) -> Dict:
    last: Optional[Exception] = None
    for i in range(len(waits) + 1):
        try:
            return request()
        except HPMSServiceError as exc:
            last = exc
            if i < len(waits):
                logger.warning(f"HPMS {what}: {exc}; try {i + 2} of {len(waits) + 1} in {waits[i]:.0f} s")
                time.sleep(waits[i])
    raise HPMSServiceError(str(last))


def _feature_row(feature: Dict, names: Dict[str, str]) -> Tuple[Dict, Optional[Dict]]:
    props = feature.get('properties') or feature.get('attributes') or {}
    low = {str(k).lower(): v for k, v in props.items()}
    row = {col: low.get(names[col]) for col in COLUMNS}
    if row['objectid'] is None:
        row['objectid'] = feature.get('id')
    return row, feature.get('geometry')


def fill_state_arcgis(state: str, year: int, directory: Path, *,
               post: Optional[Callable[[str, Dict, float], Dict]] = None,
               page_size: Optional[int] = None, waits: Optional[Sequence[float]] = None,
               timeout: float = 180.0) -> Dict:
    """Download the whole state from the FHWA service (geo.dot.gov) and write
    its file.

    Returns the metadata. Raises ``HPMSServiceError`` when the service fails or
    the download is not complete (then no file is written), and
    ``HPMSDataYearError`` for rows of a forbidden year.
    """
    from shapely.geometry import shape
    import models.freight.hpms_match as hm

    post = post or _post
    page_size = int(page_size or PAGE_SIZE)
    waits = RETRY_WAITS if waits is None else waits
    state = state.upper()
    url = service_url(state, year)
    hm.check_service_url(url)
    names = {col: hm.service_field(url, pkg) for col, pkg in COLUMNS.items()}
    query = f"{url}/query"

    count_payload = _with_retry(lambda: post(query, {'where': '1=1', 'returnCountOnly': 'true',
                                                     'f': 'json'}, timeout), f"{state} {year} count", waits)
    try:
        n_service = int(count_payload['count'])
    except (KeyError, TypeError, ValueError) as exc:
        raise HPMSServiceError(f"no feature count in the answer ({count_payload!r:.200})") from exc
    logger.info(f"HPMS store: filling {state} {year} from {url}: {n_service:,} features")

    oid = names['objectid']
    rows: List[Dict] = []
    geoms: List[Optional[bytes]] = []
    seen = set()
    last = -1
    page = 0
    t0 = time.time()
    while True:
        params = {'where': f"{oid} > {last}", 'outFields': ','.join(names.values()),
                  'orderByFields': f"{oid} ASC", 'returnGeometry': 'true', 'outSR': '4326',
                  'f': 'geojson', 'resultRecordCount': page_size}
        if page > 0 and PAGE_PAUSE > 0:
            time.sleep(PAGE_PAUSE)
        payload = _with_retry(lambda: post(query, params, timeout), f"{state} {year} page {page + 1}", waits)
        feats = payload.get('features')
        if feats is None:
            raise HPMSServiceError(f"page {page + 1} has no 'features' ({str(payload)[:200]})")
        if not feats:
            break
        top = last
        for f in feats:
            row, g = _feature_row(f, names)
            o = row['objectid']
            if o is None:
                raise HPMSServiceError(f"page {page + 1}: a feature has no object id")
            o = int(o)
            if o <= last:
                raise HPMSServiceError(f"page {page + 1}: object id {o} is not above {last}; "
                                       f"the service does not keep the order")
            if o in seen:
                continue
            seen.add(o)
            top = max(top, o)
            rows.append(row)
            geoms.append(shape(g).wkb if g else None)
        last = top
        page += 1
        if page % 25 == 0:
            logger.info(f"HPMS store: {state} {year}: {len(rows):,} of {n_service:,} "
                        f"({time.time() - t0:.0f} s)")

    if len(rows) != n_service:
        raise HPMSServiceError(f"{state} {year}: downloaded {len(rows):,} unique features, the service "
                               f"reports {n_service:,}; the file is not written")
    hm.check_feature_years([{'DATA_YEAR': y} for y in {r['data_year'] for r in rows}])

    meta = write_state_file(rows, geoms, state, year, directory,
                            {'source': 'arcgis', 'service_count': n_service,
                             'download_seconds': round(time.time() - t0, 1)})
    path = state_file(directory, state, year)
    logger.info(f"HPMS store: wrote {path} ({meta['n_features']:,} features, "
                f"{path.stat().st_size / 1e6:.1f} MB, {meta['download_seconds']:.0f} s)")
    return meta


def fill_state_datahub(state: str, year: int, directory: Path, *,
                       get: Optional[Callable[[str, Dict, float], object]] = None,
                       page_size: Optional[int] = None, waits: Optional[Sequence[float]] = None,
                       timeout: float = 300.0) -> Dict:
    """Download the whole state from the DOT open data portal and write its file.

    Same checks as ``fill_state_arcgis``: the count of the state, unique row
    ids, the year rule; no file when a check or a page fails.
    """
    from shapely.geometry import shape
    import models.freight.hpms_match as hm
    from data_sources.fha_counts_manager import STATE_FIPS_TO_ABBR

    get = get or _get
    page_size = int(page_size or DATAHUB_PAGE_SIZE)
    waits = RETRY_WAITS if waits is None else waits
    state = state.upper()
    dataset = DATAHUB_DATASETS.get(int(year))
    if dataset is None:
        raise HPMSServiceError(f"the DOT open data portal has no HPMS dataset for {year}")
    fips = {v: k for k, v in STATE_FIPS_TO_ABBR.items()}.get(state)
    if fips is None:
        raise HPMSServiceError(f"no state FIPS code for {state}")
    url = DATAHUB_URL.format(dataset=dataset)
    where = f"stateid={int(fips)}"

    count_payload = _with_retry(lambda: get(url, {'$select': 'count(*)', '$where': where}, timeout),
                                f"{state} {year} count (data.transportation.gov)", waits)
    try:
        n_source = int(count_payload[0]['count'])
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise HPMSServiceError(f"no row count in the answer ({str(count_payload)[:200]})") from exc
    logger.info(f"HPMS store: filling {state} {year} from {url}: {n_source:,} rows")

    select = ','.join([':id', *DATAHUB_FIELDS.values(), DATAHUB_GEOMETRY])
    rows: List[Dict] = []
    geoms: List[Optional[bytes]] = []
    seen = set()
    offset = 0
    page = 0
    t0 = time.time()
    while True:
        params = {'$select': select, '$where': where, '$order': ':id',
                  '$limit': page_size, '$offset': offset}
        if page > 0 and PAGE_PAUSE > 0:
            time.sleep(PAGE_PAUSE)
        batch = _with_retry(lambda: get(url, params, timeout), f"{state} {year} page {page + 1}", waits)
        if not isinstance(batch, list):
            raise HPMSServiceError(f"page {page + 1} is not a row list ({str(batch)[:200]})")
        for rec in batch:
            rid = rec.get(':id')
            if rid is None:
                raise HPMSServiceError(f"page {page + 1}: a row has no :id")
            if rid in seen:
                continue
            seen.add(rid)
            row = {col: rec.get(name) for col, name in DATAHUB_FIELDS.items()}
            row['objectid'] = len(rows) + 1
            rows.append(row)
            g = rec.get(DATAHUB_GEOMETRY)
            geoms.append(shape(g).wkb if g else None)
        page += 1
        offset += len(batch)
        logger.info(f"HPMS store: {state} {year}: {len(rows):,} of {n_source:,} "
                    f"({time.time() - t0:.0f} s)")
        if len(batch) < page_size:
            break

    if len(rows) != n_source:
        raise HPMSServiceError(f"{state} {year}: downloaded {len(rows):,} unique rows, the portal "
                               f"reports {n_source:,}; the file is not written")
    hm.check_feature_years([{'DATA_YEAR': y} for y in {r['data_year'] for r in rows}])

    meta = write_state_file(rows, geoms, state, year, directory,
                            {'source': 'datahub', 'service_url': url, 'dataset': dataset,
                             'service_count': n_source,
                             'download_seconds': round(time.time() - t0, 1)})
    path = state_file(directory, state, year)
    logger.info(f"HPMS store: wrote {path} ({meta['n_features']:,} rows, "
                f"{path.stat().st_size / 1e6:.1f} MB, {meta['download_seconds']:.0f} s)")
    return meta


def fill_state(state: str, year: int, directory: Path, sources: Optional[Sequence[str]] = None) -> Dict:
    """Fill one state file from the first source that works (``FILL_SOURCES``).

    Raises ``HPMSServiceError`` (with the reason of each source) when no source
    gives a complete download.
    """
    fills = {'datahub': fill_state_datahub, 'arcgis': fill_state_arcgis}
    errors = []
    for name in (sources or FILL_SOURCES):
        try:
            return fills[name](state, year, directory)
        except HPMSServiceError as exc:
            logger.warning(f"HPMS store: {state} {year} from {name} failed: {exc}")
            errors.append(f"{name}: {exc}")
    raise HPMSServiceError('; '.join(errors))


def write_state_file(rows: Sequence[Dict], geoms: Sequence[Optional[bytes]], state: str, year: int,
                     directory: Path, extra_meta: Optional[Dict] = None) -> Dict:
    """Write one state file (atomic). ``rows``: dicts with the store columns;
    ``geoms``: WKB (lon/lat) or None per row. Returns the metadata."""
    import shapely

    state = state.upper()
    df = pd.DataFrame(list(rows), columns=list(COLUMNS))
    for c in _INT_COLUMNS:
        df[c] = pd.to_numeric(df[c], errors='coerce').astype('Int64')
    for c in _FLOAT_COLUMNS:
        df[c] = pd.to_numeric(df[c], errors='coerce').astype('float64')
    df['route_id'] = df['route_id'].astype('string')
    bounds = shapely.bounds(shapely.from_wkb(np.array(list(geoms), dtype=object)))  # NaN: no geometry
    df['geometry'] = pd.Series(list(geoms), dtype=object)
    df['xmin'], df['ymin'], df['xmax'], df['ymax'] = bounds[:, 0], bounds[:, 1], bounds[:, 2], bounds[:, 3]

    years = df['data_year'].dropna().astype(int).value_counts().sort_index()
    meta = {'format': STORE_FORMAT, 'state': state, 'year': int(year),
            'service_url': service_url(state, year),
            'fetched_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
            'n_features': int(len(df)),
            'data_years': {str(k): int(v) for k, v in years.items()},
            **(extra_meta or {})}
    _write(df, meta, state_file(directory, state, year))
    return meta


def _write(df: pd.DataFrame, meta: Dict, path: Path) -> Path:
    import pyarrow as pa
    import pyarrow.parquet as pq

    path.parent.mkdir(parents=True, exist_ok=True)
    table = pa.Table.from_pandas(df, preserve_index=False)
    schema_meta = dict(table.schema.metadata or {})
    schema_meta[META_KEY] = json.dumps(meta).encode('utf-8')
    table = table.replace_schema_metadata(schema_meta)
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    try:
        pq.write_table(table, tmp, compression='zstd')
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()
    return path


# ---------------------------------------------------------------------------
# Reading
# ---------------------------------------------------------------------------

def read_meta(path: Path) -> Dict:
    import pyarrow.parquet as pq
    raw = (pq.read_schema(path).metadata or {}).get(META_KEY)
    if raw is None:
        raise HPMSStoreError(f"{path} is not an HPMS store file (no metadata)")
    meta = json.loads(raw.decode('utf-8'))
    if meta.get('format') != STORE_FORMAT:
        raise HPMSStoreError(f"{path} has store format {meta.get('format')}, "
                             f"this code reads format {STORE_FORMAT}")
    return meta


def _none(v):
    if v is None or v is pd.NA:
        return None
    if isinstance(v, float) and np.isnan(v):
        return None
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating,)):
        return float(v)
    return v


class StateStore:
    """The HPMS rows of one state and data year, read from its file."""

    def __init__(self, path: Path):
        import pyarrow.parquet as pq
        import models.freight.hpms_match as hm

        self.path = Path(path)
        self.meta = read_meta(self.path)
        self.df = pq.read_table(self.path).to_pandas()
        if 'facility_type' not in self.df:
            self.df['facility_type'] = pd.array([pd.NA] * len(self.df), dtype='Int64')
        # The year rule also for a file that was put there by hand.
        years = self.df['data_year'].dropna().astype(int).unique()
        hm.check_feature_years([{'DATA_YEAR': int(y)} for y in years])

    # -- box query (R1: fetch_bbox) -----------------------------------------

    def box_features(self, bbox: Tuple[float, float, float, float],
                     min_truck_aadt: float = 0.0) -> List[Dict]:
        """Features that intersect the lon/lat box, as the service gave them.

        Same filter as the service query: ``aadt > 0`` and, when
        ``min_truck_aadt > 0``, ``aadt_single_unit + aadt_combination >= min``
        (a null value never passes). Properties have the package names.
        """
        import shapely
        from shapely.geometry import box, mapping

        x0, y0, x1, y1 = (float(v) for v in bbox)
        d = self.df
        m = ((d['xmax'] >= x0) & (d['xmin'] <= x1) & (d['ymax'] >= y0) & (d['ymin'] <= y1)
             & (d['aadt'] > 0))
        if min_truck_aadt > 0:
            m &= (d['aadt_single_unit'] + d['aadt_combination']) >= float(min_truck_aadt)
        cand = d[m.fillna(False).to_numpy(dtype=bool)]
        if cand.empty:
            return []
        geoms = shapely.from_wkb(cand['geometry'].to_numpy())
        hit = shapely.intersects(geoms, box(x0, y0, x1, y1))
        out = []
        for g, (_, r) in zip(geoms[hit], cand[hit].iterrows()):
            out.append({'type': 'Feature', 'geometry': mapping(g),
                        'properties': {COLUMNS[c]: _none(r[c]) for c in
                                       ('aadt', 'aadt_single_unit', 'aadt_combination',
                                        'f_system', 'urban_code', 'data_year', 'facility_type')}})
        return out

    # -- county rows (R2: hpms_region) ---------------------------------------

    def county_rows(self, state_fips, county_fips) -> List[Dict]:
        """All rows of one county (no geometry), with the package names."""
        d = self.df
        m = (d['state_code'] == int(state_fips)) & (d['county_code'] == int(county_fips))
        sub = d[m.fillna(False).to_numpy(dtype=bool)]
        cols = ('objectid', 'route_id', 'begin_point', 'end_point', 'f_system',
                'aadt', 'aadt_single_unit', 'aadt_combination', 'data_year')
        return [{COLUMNS[c]: _none(v) for c, v in zip(cols, vals)}
                for vals in sub[list(cols)].itertuples(index=False, name=None)]

    # -- statistics (R3: truck_share) ---------------------------------------

    def class_statistics(self, state_fips, f_system: int, is_rural: bool) -> Dict:
        """The ``outStatistics`` of ``truck_share``: sums of AADT and truck AADT
        and the count, for one road class, urban or rural, ``aadt > 0``."""
        d = self.df
        urban = d['urban_code']
        m = ((d['state_code'] == int(state_fips)) & (d['f_system'] == int(f_system))
             & ((urban == 99999) if is_rural else (urban != 99999)) & (d['aadt'] > 0))
        sub = d[m.fillna(False).to_numpy(dtype=bool)]
        return {'total_aadt': float(sub['aadt'].sum()),
                'total_su': float(sub['aadt_single_unit'].sum()),
                'total_cu': float(sub['aadt_combination'].sum()),
                'n_segments': int(sub['aadt'].notna().sum())}


_LOADED: Dict[Path, Tuple[float, StateStore]] = {}
#: The files read in this process: {path: metadata}.
USED: Dict[str, Dict] = {}


def ensure_state(state: str, year: int, directory: Path, **fill_kwargs) -> Dict:
    """Metadata of the state file; fills it from the service when it is missing.

    Raises ``HPMSStoreError`` when the file is missing and the service fails.
    """
    from models.freight.hpms_match import FORBIDDEN_HPMS_YEARS, HPMSDataYearError
    if int(year) in FORBIDDEN_HPMS_YEARS:
        raise HPMSDataYearError(f"HPMS data year {year} is not allowed (pandemic year)")
    path = state_file(directory, state, year)
    if path.exists():
        return read_meta(path)
    logger.info(f"HPMS store: {path} is missing; downloading {state} {year} one time")
    try:
        return fill_state(state, year, directory, **fill_kwargs)
    except HPMSServiceError as exc:
        raise HPMSStoreError(
            f"HPMS road data {state.upper()} {year} is not in {path}, and no FHWA source "
            f"(data.transportation.gov, geo.dot.gov) gave it ({exc}). The run stops before the plans. Start the run again when "
            f"the service works, or copy {path.name} from another computer into {path.parent}."
        ) from exc


def load_state(state: str, year: int, directory: Path) -> StateStore:
    """The store of one state and year (filled first when it is missing)."""
    ensure_state(state, year, directory)
    path = state_file(directory, state, year).resolve()
    mtime = path.stat().st_mtime
    hit = _LOADED.get(path)
    if hit is None or hit[0] != mtime:
        store = StateStore(path)
        _LOADED[path] = (mtime, store)
        USED[str(path)] = store.meta
        logger.info(f"HPMS store: read {path.name} ({store.meta['n_features']:,} features, "
                    f"fetched {store.meta['fetched_at']})")
    return _LOADED[path][1]


def load_url(url: str, directory: Path) -> StateStore:
    state, year = parse_service_url(url)
    return load_state(state, year, directory)


def region_state_abbrs(config: Dict) -> List[str]:
    from data_sources.fha_counts_manager import STATE_FIPS_TO_ABBR
    from models.freight.hpms_match import region_states
    out = []
    for st in region_states(config):
        abbr = STATE_FIPS_TO_ABBR.get(f"{int(st):02d}")
        if abbr:
            out.append(abbr)
        else:
            logger.warning(f"HPMS store: no state abbreviation for FIPS {st}; skipped")
    return out


def ensure_region(config: Dict) -> List[Dict]:
    """Make sure that the file of each region state is present (step 2c of a run).

    Returns one record per state: file, state, year, fetch date, features.
    """
    from models.freight.hpms_match import hpms_service_urls
    directory = store_dir(config)
    records = []
    for url in hpms_service_urls(config):
        state, year = parse_service_url(url)
        meta = ensure_state(state, year, directory)
        path = state_file(directory, state, year)
        records.append({'state': state, 'year': year, 'file': str(path),
                        'fetched_at': meta.get('fetched_at'), 'n_features': meta.get('n_features'),
                        'source': meta.get('source'), 'service_url': meta.get('service_url'),
                        'size_mb': round(path.stat().st_size / 1e6, 1)})
    return records


# ---------------------------------------------------------------------------
# Command line
# ---------------------------------------------------------------------------

def _main(argv=None) -> int:
    from models.freight.hpms_match import DEFAULT_HPMS_YEAR
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest='cmd', required=True)
    f = sub.add_parser('fill', help='download the state files that are missing')
    f.add_argument('states', nargs='+')
    f.add_argument('--year', type=int, default=DEFAULT_HPMS_YEAR)
    f.add_argument('--dir', default=DEFAULT_STORE_DIR)
    i = sub.add_parser('info', help='show the state files')
    i.add_argument('--dir', default=DEFAULT_STORE_DIR)
    a = p.parse_args(argv)
    directory = Path(a.dir)
    if a.cmd == 'fill':
        bad = 0
        for st in a.states:
            try:
                meta = ensure_state(st, a.year, directory)
                path = state_file(directory, st, a.year)
                print(f"{st.upper()} {a.year}: {meta['n_features']:,} features, "
                      f"{path.stat().st_size / 1e6:.1f} MB, fetched {meta['fetched_at']} "
                      f"from {meta.get('source')}", flush=True)
            except HPMSStoreError as exc:
                bad += 1
                print(f"{st.upper()} {a.year}: FAILED: {exc}", flush=True)
        return 1 if bad else 0
    for path in sorted(directory.glob('*_*.parquet')):
        try:
            meta = read_meta(path)
            print(f"{path.name}: {meta['n_features']:,} features, {path.stat().st_size / 1e6:.1f} MB, "
                  f"fetched {meta['fetched_at']} from {meta.get('source')}, years {meta.get('data_years')}")
        except Exception as exc:  # noqa: BLE001 - listing only
            print(f"{path.name}: unreadable ({exc})")
    return 0


if __name__ == '__main__':
    raise SystemExit(_main())

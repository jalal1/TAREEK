# SPDX-License-Identifier: GPL-3.0-or-later
"""Truck share — how much of a road's traffic is freight, per region.

The number this module resolves is the single most region-dependent input to the
whole freight model. Measured from live HPMS while designing this: urban
interstate truck share is 16.34% in Alabama, 5.84% in Minnesota and 9.23% in New
York. **A factor of three between regions**, so one global default would be
wrong nearly everywhere.

Resolution order:

  ``config_pinned`` -> ``hpms_store`` -> ``national_table``

``hpms_store`` is the local HPMS state file (``hpms_store``, since 2026-12-03;
before that a live query and a 90-day cache). A missing state file with a
failing service stops the run (``HPMSStoreError``); a road class with no
traffic in HPMS, or ``freight.hpms.enabled: false``, gives the vendored
national table. Each result records which layer supplied it, because a figure
derived from a 1997 national average must never be mistaken for a measured one.

See docs/freight/design.md §3.
"""

from __future__ import annotations

import zipfile
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

from utils.logger import setup_logger

logger = setup_logger(__name__)


# Where a resolved truck share came from. Recorded in freight_summary.json so a
# national-average result is never mistaken for a measured one.
SOURCE_CONFIG_PINNED = 'config_pinned'
SOURCE_HPMS_STORE = 'hpms_store'
#: Labels of runs before 2026-12-03 (live service and its cache); not made now.
SOURCE_HPMS_CACHE = 'hpms_cache'
SOURCE_HPMS_LIVE = 'hpms_live'
SOURCE_NATIONAL_TABLE = 'national_table'


# ---------------------------------------------------------------------------
# Layer 3: the vendored national table
# ---------------------------------------------------------------------------

# FHWA/LTPP, Hallenbeck et al., "Vehicle Volume Distributions by
# Classification" (1997), Table 4 — national truck percentages by functional
# class, from 99 sites in 19 states.
#
# On the 1997 vintage: this is the *fallback*, not the primary. Its role is to
# produce a sane starting number that calibration then moves away from. The
# structural pattern it encodes is stable even as levels shift — rural
# interstates carrying roughly three times the truck share of urban minor
# arterials is a consequence of road function, not of any year's freight
# economy. Our own live HPMS queries corroborate the order of magnitude
# (Minnesota rural interstate 23.11% against the table's 24.5%).
#
# The honest caveat: Alabama urban interstate measures 16.34% against the
# table's 8.5%. **National averages understate freight-heavy regions
# substantially**, which is exactly why HPMS is the primary source.
#
# Keyed by HPMS F_SYSTEM code. single_unit = FHWA classes 4-7, combination =
# classes 8-13.
NATIONAL_TRUCK_SHARES: Dict[Tuple[int, bool], Dict[str, float]] = {
    # (f_system, is_rural): shares
    (1, True):  {'single_unit': 0.035, 'combination': 0.210},  # rural interstate
    (2, True):  {'single_unit': 0.037, 'combination': 0.080},  # rural principal arterial
    (3, True):  {'single_unit': 0.035, 'combination': 0.060},  # rural other principal arterial
    (4, True):  {'single_unit': 0.033, 'combination': 0.053},  # rural minor arterial
    (5, True):  {'single_unit': 0.030, 'combination': 0.040},  # rural major collector
    (6, True):  {'single_unit': 0.028, 'combination': 0.030},  # rural minor collector
    (7, True):  {'single_unit': 0.025, 'combination': 0.020},  # rural local
    (1, False): {'single_unit': 0.026, 'combination': 0.059},  # urban interstate
    (2, False): {'single_unit': 0.037, 'combination': 0.074},  # urban freeway
    (3, False): {'single_unit': 0.032, 'combination': 0.064},  # urban principal arterial
    (4, False): {'single_unit': 0.024, 'combination': 0.032},  # urban minor arterial
    (5, False): {'single_unit': 0.022, 'combination': 0.024},  # urban major collector
    (6, False): {'single_unit': 0.020, 'combination': 0.018},  # urban minor collector
    (7, False): {'single_unit': 0.018, 'combination': 0.012},  # urban local
}

# Used when a region reports no usable functional class at all. Urban
# interstate: the class a boundary freight corridor is most likely to be.
_DEFAULT_CLASS = (1, False)


@dataclass
class TruckShare:
    """A resolved truck share, and the provenance that makes it auditable.

    Attributes:
        single_unit: share of traffic that is single-unit truck (classes 4-7).
        combination: share that is combination truck (classes 8-13).
        source: which layer supplied this. One of the SOURCE_* constants.
        f_system: the functional class it was resolved for, when applicable.
        is_rural: whether that class was the rural variant.
        detail: free-form provenance for the summary (station counts, the
            HPMS query used, cache age).
    """
    single_unit: float
    combination: float
    source: str
    f_system: Optional[int] = None
    is_rural: Optional[bool] = None
    detail: Dict = field(default_factory=dict)

    @property
    def total(self) -> float:
        """Share of traffic that is any kind of truck."""
        return self.single_unit + self.combination

    @property
    def mix(self) -> Dict[str, float]:
        """The split between the two truck types, normalised to 1.

        This is ``vehicle_mix``: while PCE is off it only affects reporting;
        once PCE is on it determines the capacity each truck consumes.
        """
        if self.total <= 0:
            return {'single_unit': 0.5, 'combination': 0.5}
        return {'single_unit': self.single_unit / self.total,
                'combination': self.combination / self.total}

    def to_dict(self) -> Dict:
        return {
            'single_unit': round(self.single_unit, 5),
            'combination': round(self.combination, 5),
            'total': round(self.total, 5),
            'mix': {k: round(v, 4) for k, v in self.mix.items()},
            'source': self.source,
            'f_system': self.f_system,
            'is_rural': self.is_rural,
            'detail': self.detail,
        }


def national_truck_share(f_system: int, is_rural: bool) -> TruckShare:
    """Look up the vendored national table. Cannot fail, needs no network."""
    key = (int(f_system), bool(is_rural))
    shares = NATIONAL_TRUCK_SHARES.get(key)
    if shares is None:
        logger.warning(
            f"No national truck share for f_system={f_system} "
            f"rural={is_rural}; falling back to urban interstate"
        )
        key = _DEFAULT_CLASS
        shares = NATIONAL_TRUCK_SHARES[key]

    return TruckShare(
        single_unit=shares['single_unit'],
        combination=shares['combination'],
        source=SOURCE_NATIONAL_TABLE,
        f_system=key[0],
        is_rural=key[1],
        detail={'table': 'FHWA/LTPP 1997 Table 4'},
    )


# ---------------------------------------------------------------------------
# The offline path: functional class from the .STA file already on disk
# ---------------------------------------------------------------------------

def _parse_f_system(raw: str) -> Optional[Tuple[int, bool]]:
    """Turn a TMAS ``f_system`` value into (code, is_rural).

    The field is a functional-class digit with a U/R suffix — ``1U`` is urban
    interstate, ``3R`` rural principal arterial. Verified against the real file:
    Alabama's 900 station-directions use 1U/1R/3U/3R/4U/4R/5U/5R/2U/7U.
    """
    if not raw:
        return None
    text = str(raw).strip().upper()
    if not text:
        return None

    digits = ''.join(c for c in text if c.isdigit())
    if not digits:
        return None

    is_rural = text.endswith('R')
    try:
        return int(digits), is_rural
    except ValueError:
        return None


def dominant_functional_class(
    station_zip: Path,
    state_abbr: str,
    county_codes: Iterable[str],
    year: int = 2024,
) -> Optional[Tuple[int, bool, Dict]]:
    """Find a region's most common functional class from the TMAS station file.

    This is the offline path, and it needs **no download at all**: the station
    file is national and is already in ``data/FHA_counts/``. Combined with the
    vendored table it produces a defensible truck share for any US region with
    zero network access.

    Returns (f_system, is_rural, detail), or None when the region has no
    stations in the file.
    """
    station_zip = Path(station_zip)
    if not station_zip.exists():
        logger.warning(f"TMAS station file not found: {station_zip}")
        return None

    entry = f"{state_abbr}_{year} (TMAS).STA"
    counties = {str(c).strip().zfill(3) for c in county_codes}

    try:
        import pandas as pd
        with zipfile.ZipFile(station_zip) as zf:
            with zf.open(entry) as handle:
                frame = pd.read_csv(handle, sep='|', dtype=str,
                                    encoding='utf-8', on_bad_lines='skip')
    except KeyError:
        logger.warning(f"TMAS station file has no entry '{entry}'")
        return None
    except Exception as exc:  # noqa: BLE001 - the offline path must not fail a run
        logger.warning(f"Could not read TMAS station file: {exc}")
        return None

    if 'county_code' not in frame.columns or 'f_system' not in frame.columns:
        logger.warning("TMAS station file lacks county_code/f_system columns")
        return None

    regional = frame[frame['county_code'].str.strip().str.zfill(3).isin(counties)]
    if regional.empty:
        logger.warning(
            f"No TMAS stations in counties {sorted(counties)} of {state_abbr}"
        )
        return None

    counts: Counter = Counter()
    for raw in regional['f_system']:
        parsed = _parse_f_system(raw)
        if parsed is not None:
            counts[parsed] += 1

    if not counts:
        logger.warning("TMAS stations carry no parseable f_system values")
        return None

    # Weight by how many station-directions report each class: the class most
    # of the region's monitored road-miles belong to is the right default.
    (f_system, is_rural), n = counts.most_common(1)[0]
    detail = {
        'method': 'tmas_sta_f_system',
        'state': state_abbr,
        'counties': sorted(counties),
        'n_stations': int(sum(counts.values())),
        'n_dominant': int(n),
        'distribution': {f"{code}{'R' if rural else 'U'}": int(c)
                         for (code, rural), c in sorted(counts.items())},
    }
    logger.info(
        f"TMAS f_system for {state_abbr} {sorted(counties)}: "
        f"{f_system}{'R' if is_rural else 'U'} "
        f"({n}/{sum(counts.values())} station-directions)"
    )
    return f_system, is_rural, detail


# ---------------------------------------------------------------------------
# Layer 2: the HPMS state file (local store)
# ---------------------------------------------------------------------------

class HPMSClient:
    """Truck share of one road class from the HPMS state file (local store).

    HPMS gives, for every Federal-Aid highway segment, ``AADT``,
    ``AADT_SINGLE_UNIT`` and ``AADT_COMBINATION`` with ``F_SYSTEM`` and
    ``URBAN_CODE``. That makes it the one source that gives a region-specific
    truck share anywhere in the country.

    Since 2026-12-03 the statistic is computed from the local state file
    (``hpms_store``) with the same filter and sums as the old ``outStatistics``
    query; the service only fills a missing file. A missing file with a failing
    service raises ``HPMSStoreError`` (the run stops); a class with no traffic
    gives None, and the caller uses the national table.
    """

    def __init__(
        self,
        service_url: Optional[str] = None,
        cache_dir: Optional[Path] = None,
        timeout_seconds: float = 30.0,
        enabled: bool = True,
    ):
        """
        Args:
            service_url: the FHWA state service; it names the state file.
            cache_dir: the store folder (default ``data/hpms``).
            enabled: false forces the national table.
        """
        from models.freight.hpms_match import check_service_url
        from models.freight.hpms_store import DEFAULT_STORE_DIR, parse_service_url
        if not service_url:
            raise ValueError("HPMSClient needs a service_url (hpms_match.hpms_service_urls)")
        check_service_url(service_url)
        parse_service_url(service_url)
        self.service_url = service_url
        self.cache_dir = Path(cache_dir) if cache_dir else Path(DEFAULT_STORE_DIR)
        self.timeout_seconds = float(timeout_seconds)
        self.enabled = bool(enabled)

    def query_store(self, state_fips: str, f_system: int,
                    is_rural: bool) -> Optional[TruckShare]:
        """The truck share of one functional class in one state, or None when
        the class has no traffic (or the client is disabled)."""
        if not self.enabled:
            return None
        from models.freight.hpms_store import load_url
        store = load_url(self.service_url, self.cache_dir)
        st = store.class_statistics(state_fips, f_system, is_rural)
        total, single_unit, combination = st['total_aadt'], st['total_su'], st['total_cu']
        n_segments = st['n_segments']
        if total <= 0:
            logger.warning(
                f"HPMS has no traffic for state={state_fips} "
                f"f_system={f_system} rural={is_rural}")
            return None
        share = TruckShare(
            single_unit=single_unit / total,
            combination=combination / total,
            source=SOURCE_HPMS_STORE,
            f_system=f_system,
            is_rural=is_rural,
            detail={
                'method': 'hpms_store',
                'service_url': self.service_url,
                'store_file': str(store.path),
                'fetched_at': store.meta.get('fetched_at'),
                'n_segments': n_segments,
                'total_aadt': round(total, 1),
                'where': (f"state={int(state_fips)} AND f_system={int(f_system)} AND "
                          f"urban {'= 99999' if is_rural else '<> 99999'} AND aadt > 0"),
            },
        )
        logger.info(
            f"HPMS store: state={state_fips} f_system={f_system}"
            f"{'R' if is_rural else 'U'} -> {share.total * 100:.2f}% trucks "
            f"({n_segments:,} segments)")
        return share


# ---------------------------------------------------------------------------
# The resolver
# ---------------------------------------------------------------------------

def resolve_truck_share(
    config: Dict,
    state_fips: str,
    county_codes: Iterable[str],
    state_abbr: Optional[str] = None,
    station_zip: Optional[Path] = None,
) -> TruckShare:
    """Resolve a region's truck share: config, HPMS state file, national table.

    It returns a usable TruckShare, or raises ``HPMSStoreError`` when the HPMS
    state file is missing and the service fails (the run stops). Which layer
    supplied the value is recorded on the result, and belongs in
    ``freight_summary.json``.

    Args:
        config: the whole config dict; reads the ``freight`` section.
        state_fips: 2-digit state FIPS code.
        county_codes: the region's 3-digit county codes.
        state_abbr: 2-letter state code, for the TMAS station file.
        station_zip: path to the TMAS station zip. Defaults to the standard
            location under the configured data directory.

    Returns:
        A TruckShare, never None.
    """
    freight_config = config.get('freight', {})
    hpms_config = freight_config.get('hpms', {})

    # Layer 1: a pinned value in the config. Once a region is calibrated, this
    # makes reproducing a published experiment need no network at all.
    pinned = freight_config.get('truck_share')
    if pinned is not None:
        mix = freight_config.get('vehicle_mix', {})
        single_share = float(mix.get('single_unit', 0.45))
        logger.info(f"Truck share pinned in config: {float(pinned) * 100:.2f}%")
        return TruckShare(
            single_unit=float(pinned) * single_share,
            combination=float(pinned) * (1.0 - single_share),
            source=SOURCE_CONFIG_PINNED,
            detail={'note': 'freight.truck_share set in config'},
        )

    # Which functional class are we asking about? The offline path answers this
    # from a file we already have, so it runs first and its answer is reused by
    # the HPMS layers as the query key.
    f_system, is_rural = _DEFAULT_CLASS
    class_detail: Dict = {'method': 'default_urban_interstate'}

    if station_zip is None and state_abbr:
        data_dir = config.get('data', {}).get('data_dir')
        if data_dir:
            station_zip = Path(data_dir) / 'FHA_counts' / '2024_station_data.zip'

    if station_zip and state_abbr:
        resolved = dominant_functional_class(station_zip, state_abbr, county_codes)
        if resolved is not None:
            f_system, is_rural, class_detail = resolved

    from models.freight.hpms_match import hpms_service_urls
    urls = hpms_service_urls(config, [state_fips])
    if not urls:
        # No state service for this FIPS code: the national table (layer 3).
        fallback = national_truck_share(f_system, is_rural)
        fallback.detail['functional_class'] = class_detail
        return fallback
    client = HPMSClient(
        service_url=urls[0],
        cache_dir=_hpms_cache_dir(config),
        timeout_seconds=hpms_config.get('timeout_seconds', 30),
        enabled=hpms_config.get('enabled', True),
    )

    # Layer 2: the HPMS state file (local store). A missing file with a failing
    # service raises HPMSStoreError and stops the run (no silent fallback).
    measured = client.query_store(state_fips, f_system, is_rural)
    if measured is not None:
        measured.detail.setdefault('functional_class', class_detail)
        return measured

    # Layer 3: the vendored table. Cannot fail.
    fallback = national_truck_share(f_system, is_rural)
    fallback.detail['functional_class'] = class_detail
    logger.info(
        f"Truck share from the national table: {fallback.total * 100:.2f}% "
        f"(f_system={f_system}{'R' if is_rural else 'U'}). This is a 1997 "
        f"national average, not a measurement for this region."
    )
    return fallback


def _hpms_cache_dir(config: Dict) -> Path:
    """The HPMS store folder (``freight.hpms.cache_dir``, default ``data/hpms``)."""
    from models.freight.hpms_store import store_dir
    return store_dir(config)

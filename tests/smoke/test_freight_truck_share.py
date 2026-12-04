# SPDX-License-Identifier: GPL-3.0-or-later
"""Smoke tests for freight truck-share resolution.

No network: the HPMS layer reads a synthetic state file (local store), and
the offline path a synthetic .STA zip. A missing state file with a failing
service stops the run (HPMSStoreError); HPMS off gives the national table.

See docs/freight/design.md §3.
"""

import json
import time
import zipfile

import pytest

from models.freight.truck_share import (
    NATIONAL_TRUCK_SHARES,
    SOURCE_CONFIG_PINNED,
    SOURCE_HPMS_STORE,
    SOURCE_NATIONAL_TABLE,
    HPMSClient,
    TruckShare,
    _parse_f_system,
    dominant_functional_class,
    national_truck_share,
    resolve_truck_share,
)
from models.freight.hpms_match import HPMS_STATE_SERVICE  # noqa: E402

TEST_URL = HPMS_STATE_SERVICE.format(state='AL', year=2024)


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def _write_station_zip(path, state_abbr='AL', year=2024, rows=None):
    """Build a minimal TMAS .STA zip: pipe-delimited, one row per direction."""
    rows = rows or [
        ('073', '1U'), ('073', '1U'), ('073', '1U'),
        ('073', '4U'), ('117', '3R'),
    ]
    header = 'record_type|state_code|station_id|travel_dir|f_system|county_code'
    lines = [header]
    for index, (county, f_system) in enumerate(rows):
        lines.append(f"S|01|{index:06d}|1|{f_system}|{county}")
    with zipfile.ZipFile(path, 'w') as zf:
        zf.writestr(f"{state_abbr}_{year} (TMAS).STA", '\n'.join(lines))
    return path


# ---------------------------------------------------------------------------
# the vendored national table
# ---------------------------------------------------------------------------

@pytest.mark.smoke
def test_national_table_covers_every_functional_class():
    for f_system in range(1, 8):
        for is_rural in (True, False):
            assert (f_system, is_rural) in NATIONAL_TRUCK_SHARES


@pytest.mark.smoke
def test_national_table_shares_are_plausible():
    """Shares are fractions, and rural interstates carry the most freight."""
    for (f_system, is_rural), shares in NATIONAL_TRUCK_SHARES.items():
        total = shares['single_unit'] + shares['combination']
        assert 0.0 < total < 0.5, (f_system, is_rural, total)

    rural_interstate = national_truck_share(1, True).total
    urban_minor_arterial = national_truck_share(4, False).total
    # The structural pattern the design leans on: road function, not vintage.
    assert rural_interstate > 3 * urban_minor_arterial


@pytest.mark.smoke
def test_national_table_never_fails_on_unknown_class():
    share = national_truck_share(99, False)
    assert share.source == SOURCE_NATIONAL_TABLE
    assert share.total > 0


# ---------------------------------------------------------------------------
# f_system parsing
# ---------------------------------------------------------------------------

@pytest.mark.smoke
@pytest.mark.parametrize('raw,expected', [
    ('1U', (1, False)),
    ('1R', (1, True)),
    ('3R', (3, True)),
    (' 4U ', (4, False)),
    ('', None),
    (None, None),
    ('XX', None),
])
def test_parse_f_system(raw, expected):
    assert _parse_f_system(raw) == expected


@pytest.mark.smoke
def test_dominant_functional_class_from_station_file(tmp_path):
    station_zip = _write_station_zip(tmp_path / 'stations.zip')
    result = dominant_functional_class(station_zip, 'AL', ['073', '117'])

    assert result is not None
    f_system, is_rural, detail = result
    assert (f_system, is_rural) == (1, False)      # 1U is the most common
    assert detail['n_stations'] == 5
    assert detail['distribution']['1U'] == 3


@pytest.mark.smoke
def test_dominant_functional_class_filters_by_county(tmp_path):
    station_zip = _write_station_zip(tmp_path / 'stations.zip')
    result = dominant_functional_class(station_zip, 'AL', ['117'])

    assert result is not None
    f_system, is_rural, _ = result
    assert (f_system, is_rural) == (3, True)       # only the 3R row is in 117


@pytest.mark.smoke
def test_dominant_functional_class_missing_file_returns_none(tmp_path):
    assert dominant_functional_class(tmp_path / 'nope.zip', 'AL', ['073']) is None


@pytest.mark.smoke
def test_dominant_functional_class_unknown_county_returns_none(tmp_path):
    station_zip = _write_station_zip(tmp_path / 'stations.zip')
    assert dominant_functional_class(station_zip, 'AL', ['999']) is None


# ---------------------------------------------------------------------------
# TruckShare
# ---------------------------------------------------------------------------

@pytest.mark.smoke
def test_truck_share_mix_normalises():
    share = TruckShare(single_unit=0.04, combination=0.12,
                       source=SOURCE_NATIONAL_TABLE)
    assert share.total == pytest.approx(0.16)
    assert share.mix['single_unit'] == pytest.approx(0.25)
    assert share.mix['combination'] == pytest.approx(0.75)
    assert sum(share.mix.values()) == pytest.approx(1.0)


@pytest.mark.smoke
def test_truck_share_mix_handles_zero_total():
    share = TruckShare(0.0, 0.0, SOURCE_NATIONAL_TABLE)
    assert sum(share.mix.values()) == pytest.approx(1.0)


@pytest.mark.smoke
def test_truck_share_to_dict_is_json_serialisable():
    payload = json.loads(json.dumps(national_truck_share(1, False).to_dict()))
    assert payload['source'] == SOURCE_NATIONAL_TABLE
    assert 'total' in payload


# ---------------------------------------------------------------------------
# the resolver's fallback chain
# ---------------------------------------------------------------------------

@pytest.mark.smoke
def test_pinned_config_wins_and_needs_no_network(tmp_path):
    config = {
        'data': {'data_dir': str(tmp_path)},
        'freight': {'truck_share': 0.163,
                    'vehicle_mix': {'single_unit': 0.28, 'combination': 0.72}},
    }
    share = resolve_truck_share(config, '01', ['073'], state_abbr='AL',
                                station_zip=tmp_path / 'missing.zip')

    assert share.source == SOURCE_CONFIG_PINNED
    assert share.total == pytest.approx(0.163)
    assert share.mix['single_unit'] == pytest.approx(0.28)


@pytest.mark.smoke
def test_falls_back_to_national_table_when_hpms_disabled(tmp_path):
    station_zip = _write_station_zip(tmp_path / 'stations.zip')
    config = {'data': {'data_dir': str(tmp_path)},
              'freight': {'hpms': {'enabled': False}}}

    share = resolve_truck_share(config, '01', ['073'], state_abbr='AL',
                                station_zip=station_zip)

    assert share.source == SOURCE_NATIONAL_TABLE
    assert share.f_system == 1 and share.is_rural is False



@pytest.mark.smoke
def test_resolver_reads_the_hpms_state_file(tmp_path, monkeypatch):
    """Since 2026-12-03 the truck share comes from the local state file."""
    from shapely.geometry import LineString
    import models.freight.hpms_store as hs

    hs._LOADED.clear()
    row = {'objectid': 1, 'state_code': 1, 'county_code': 73, 'route_id': 'r',
           'begin_point': 0.0, 'end_point': 1.0, 'f_system': 1, 'urban_code': 1234,
           'aadt': 1000.0, 'aadt_single_unit': 50.0, 'aadt_combination': 110.0, 'data_year': 2025}
    hs.write_state_file([row], [LineString([(0, 0), (1, 1)]).wkb], 'AL', 2025, tmp_path / 'hpms')
    config = {'freight': {'hpms': {'cache_dir': str(tmp_path / 'hpms')}}}
    monkeypatch.setattr(hs, '_post', lambda *a: (_ for _ in ()).throw(AssertionError("no request")))

    share = resolve_truck_share(config, '01', ['073'])
    assert share.source == SOURCE_HPMS_STORE
    assert share.total == pytest.approx(0.16)
    assert (share.f_system, share.is_rural) == (1, False)


@pytest.mark.smoke
def test_resolver_stops_when_the_state_file_is_missing_and_the_service_fails(tmp_path, monkeypatch):
    """No silent fallback to the national table (2026-12-03)."""
    import models.freight.hpms_store as hs
    from models.freight.hpms_store import HPMSStoreError

    def fail(*a):
        raise hs.HPMSServiceError("code 500: The connection attempt failed.")
    monkeypatch.setattr(hs, '_post', fail)
    monkeypatch.setattr(hs, '_get', fail)
    monkeypatch.setattr(hs, 'RETRY_WAITS', (0,))
    config = {'freight': {'hpms': {'cache_dir': str(tmp_path / 'hpms')}}}
    with pytest.raises(HPMSStoreError, match='AL 2025'):
        resolve_truck_share(config, '01', ['073'])

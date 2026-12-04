# SPDX-License-Identifier: GPL-3.0-or-later
"""Smoke tests for the local HPMS store (models/freight/hpms_store.py).

Synthetic state files and a fake FHWA service; no network.
"""

import re

import pytest
from shapely.geometry import LineString

import models.freight.hpms_match as hm
import models.freight.hpms_store as hs
from models.freight.hpms_match import HPMSDataYearError, HPMSGeometryClient
from models.freight.hpms_store import HPMSStoreError
from models.freight.truck_share import SOURCE_HPMS_STORE, HPMSClient

YEAR = 2025
URL = hs.service_url('AZ', YEAR)


def _row(oid, county=13, aadt=1000.0, su=50.0, co=100.0, f=1, urban=99999, year=YEAR,
         route='R1', b=0.0, e=1.0):
    return {'objectid': oid, 'state_code': 4, 'county_code': county, 'route_id': route,
            'begin_point': b, 'end_point': e, 'f_system': f, 'urban_code': urban,
            'aadt': aadt, 'aadt_single_unit': su, 'aadt_combination': co, 'data_year': year}


def _line(*pts):
    return LineString(pts).wkb


def _write(tmp_path, rows_geoms, state='AZ', year=YEAR):
    rows = [r for r, _ in rows_geoms]
    geoms = [g for _, g in rows_geoms]
    return hs.write_state_file(rows, geoms, state, year, tmp_path)


@pytest.fixture(autouse=True)
def _no_waits(monkeypatch):
    monkeypatch.setattr(hs, 'RETRY_WAITS', (0, 0))
    monkeypatch.setattr(hs, 'PAGE_PAUSE', 0.0)
    # the geo.dot.gov tests below; the DOT portal has its own tests
    monkeypatch.setattr(hs, 'FILL_SOURCES', ('arcgis',))
    hs._LOADED.clear()
    hs.USED.clear()


def _failing_post(url, params, timeout):
    raise hs.HPMSServiceError("code 500: The connection attempt failed.")


# ---------------------------------------------------------------------------
# box query (R1)
# ---------------------------------------------------------------------------

@pytest.mark.smoke
def test_box_query_uses_the_service_filter(tmp_path):
    _write(tmp_path, [
        (_row(1), _line((0.1, 0.1), (0.2, 0.2))),                       # inside
        (_row(2), _line((5.0, 5.0), (5.1, 5.1))),                       # outside
        (_row(3, aadt=0.0), _line((0.3, 0.3), (0.4, 0.4))),             # AADT 0
        (_row(4, su=None, co=None), _line((0.5, 0.5), (0.6, 0.6))),     # no trucks
        (_row(5, su=10.0, co=10.0), _line((0.1, 0.5), (0.2, 0.6))),     # trucks 20
        # its box overlaps the query box, but the line does not touch it
        (_row(6), _line((1.05, 0.9), (1.5, 1.5), (0.9, 1.05))),
        (_row(7), None),                                                # no geometry
    ])
    client = HPMSGeometryClient(service_url=URL, cache_dir=tmp_path)
    bbox = (0.0, 0.0, 1.0, 1.0)

    all_ = client.fetch_bbox(bbox)
    assert len(all_) == 3                       # rows 1, 4, 5
    p = all_[0]['properties']
    assert set(p) == set(hs.BOX_FIELDS)
    trucks = client.fetch_bbox(bbox, min_truck_aadt=50)
    assert len(trucks) == 1                     # row 1 (150); row 4 is null, row 5 is 20
    assert trucks[0]['properties']['AADT_COMBINATION'] == 100.0
    assert trucks[0]['geometry']['type'] == 'LineString'
    # the features parse the same way as service features
    segs = hm.parse_segments(all_, type('C', (), {'latlon_to_utm': staticmethod(lambda la, lo: (lo, la))})(),
                             require_truck=False)
    assert len(segs) == 3


@pytest.mark.smoke
def test_disabled_client_gives_no_features_and_reads_nothing(tmp_path):
    client = HPMSGeometryClient(service_url=URL, cache_dir=tmp_path, enabled=False)
    assert client.fetch_bbox((0, 0, 1, 1)) == []


# ---------------------------------------------------------------------------
# statistics (R3) and county rows (R2)
# ---------------------------------------------------------------------------

@pytest.mark.smoke
def test_class_statistics_follow_sql_null_rules(tmp_path):
    g = _line((0, 0), (1, 1))
    _write(tmp_path, [
        (_row(1, f=1, urban=99999, aadt=1000, su=50, co=150), g),       # rural
        (_row(2, f=1, urban=99999, aadt=500, su=None, co=None), g),     # rural, no trucks
        (_row(3, f=1, urban=12345, aadt=2000, su=40, co=60), g),        # urban
        (_row(4, f=1, urban=None, aadt=9000, su=900, co=900), g),       # null urban: in neither
        (_row(5, f=1, urban=99999, aadt=0, su=5, co=5), g),             # AADT 0
        (_row(6, f=2, urban=99999, aadt=700, su=1, co=1), g),           # other class
    ])
    store = hs.load_state('AZ', YEAR, tmp_path)
    rural = store.class_statistics('04', 1, True)
    assert rural == {'total_aadt': 1500.0, 'total_su': 50.0, 'total_cu': 150.0, 'n_segments': 2}
    urban = store.class_statistics('04', 1, False)
    assert urban == {'total_aadt': 2000.0, 'total_su': 40.0, 'total_cu': 60.0, 'n_segments': 1}
    assert store.class_statistics('04', 3, True)['n_segments'] == 0

    share = HPMSClient(service_url=URL, cache_dir=tmp_path).query_store('04', 1, True)
    assert share.source == SOURCE_HPMS_STORE
    assert share.total == pytest.approx(200 / 1500)
    assert HPMSClient(service_url=URL, cache_dir=tmp_path).query_store('04', 3, True) is None


@pytest.mark.smoke
def test_county_rows_keep_every_row_of_the_county(tmp_path):
    from models.freight.hpms_region import ROW_FIELDS, fetch_county_rows
    _write(tmp_path, [
        (_row(1, county=13, aadt=0.0), None),
        (_row(2, county=13, route='R2', b=1.5, e=2.25), _line((0, 0), (1, 1))),
        (_row(3, county=21), _line((0, 0), (1, 1))),
    ])
    client = HPMSGeometryClient(service_url=URL, cache_dir=tmp_path)
    rows = fetch_county_rows(client, '04', '013')
    assert sorted(r['OBJECTID'] for r in rows) == [1, 2]
    assert set(rows[0]) == set(ROW_FIELDS)
    r2 = next(r for r in rows if r['OBJECTID'] == 2)
    assert (r2['Route_ID'], r2['Begin_Point'], r2['End_Point']) == ('R2', 1.5, 2.25)


# ---------------------------------------------------------------------------
# missing file
# ---------------------------------------------------------------------------

@pytest.mark.smoke
def test_missing_file_and_failing_service_stops(tmp_path, monkeypatch):
    monkeypatch.setattr(hs, '_post', _failing_post)
    client = HPMSGeometryClient(service_url=URL, cache_dir=tmp_path)
    with pytest.raises(HPMSStoreError, match=r"AZ 2025 .*no FHWA source"):
        client.fetch_bbox((0, 0, 1, 1))
    assert not list(tmp_path.iterdir()), "no file may be written"

    # the run step 2c stops too
    monkeypatch.setattr(hm, 'region_states', lambda config: ['04'])
    config = {'freight': {'enabled': True, 'hpms': {'cache_dir': str(tmp_path)}}}
    assert hs.hpms_needed(config)
    with pytest.raises(HPMSStoreError):
        hs.ensure_region(config)

    # and the resolvers do not hide it behind the capacity fallback
    with pytest.raises(HPMSStoreError):
        HPMSClient(service_url=URL, cache_dir=tmp_path).query_store('04', 1, True)


class _FakeService:
    """count + object-id pages, like the FHWA service."""

    def __init__(self, features, count=None, fail_on_page=None, year=YEAR):
        self.features = features
        self.count = len(features) if count is None else count
        self.fail_on_page = fail_on_page
        self.calls = []
        self.pages = 0

    def __call__(self, url, params, timeout):
        self.calls.append(params)
        if params.get('returnCountOnly'):
            return {'count': self.count}
        self.pages += 1
        if self.fail_on_page is not None and self.pages >= self.fail_on_page:
            raise hs.HPMSServiceError("code 500: The connection attempt failed.")
        last = int(re.match(r"objectid > (-?\d+)", params['where']).group(1))
        n = int(params['resultRecordCount'])
        page = [f for f in self.features if f['id'] > last][:n]
        return {'type': 'FeatureCollection', 'features': page}


def _service_features(n, year=YEAR):
    out = []
    for i in range(1, n + 1):
        out.append({'type': 'Feature', 'id': i,
                    'geometry': {'type': 'LineString', 'coordinates': [[0.1 * i, 0.1], [0.1 * i, 0.2]]},
                    'properties': {'objectid': i, 'state_id': 4, 'county_id': 13, 'route_id': f'R{i}',
                                   'begin_point': 0.0, 'end_point': 1.0, 'f_system': 1,
                                   'urban_id': 99999, 'aadt': 100 * i, 'aadt_single_unit': 5,
                                   'aadt_combination': 7, 'data_year': year}})
    return out


@pytest.mark.smoke
def test_missing_file_is_filled_once_then_read(tmp_path, monkeypatch):
    service = _FakeService(_service_features(7))
    monkeypatch.setattr(hs, '_post', service)
    monkeypatch.setattr(hs, 'PAGE_SIZE', 3)

    client = HPMSGeometryClient(service_url=URL, cache_dir=tmp_path)
    feats = client.fetch_bbox((0.0, 0.0, 1.0, 1.0))
    assert len(feats) == 7
    assert service.pages == 4                    # 3 + 3 + 1 + the empty page
    path = hs.state_file(tmp_path, 'AZ', YEAR)
    meta = hs.read_meta(path)
    assert meta['n_features'] == meta['service_count'] == 7
    assert meta['service_url'] == URL and meta['year'] == YEAR and meta['fetched_at']
    assert [p.name for p in tmp_path.iterdir()] == ['AZ_2025.parquet']

    n_calls = len(service.calls)
    hs._LOADED.clear()
    HPMSGeometryClient(service_url=URL, cache_dir=tmp_path).fetch_bbox((0.0, 0.0, 1.0, 1.0))
    assert len(service.calls) == n_calls, "a present file must not call the service"
    assert str(path.resolve()) in hs.USED


@pytest.mark.smoke
@pytest.mark.parametrize('service', [
    _FakeService(_service_features(5), count=6),          # count mismatch
    _FakeService(_service_features(5), fail_on_page=2),   # a page fails after the tries
])
def test_incomplete_download_writes_no_file(tmp_path, service):
    with pytest.raises(hs.HPMSServiceError):
        hs.fill_state_arcgis('AZ', YEAR, tmp_path, post=service, page_size=2, waits=(0,))
    assert not list(tmp_path.iterdir())


# ---------------------------------------------------------------------------
# year rule
# ---------------------------------------------------------------------------

@pytest.mark.smoke
def test_year_rule(tmp_path, monkeypatch):
    with pytest.raises(HPMSDataYearError):
        hs.ensure_state('AZ', 2020, tmp_path)
    with pytest.raises(HPMSDataYearError):
        hm.hpms_year({'freight': {'hpms': {'year': 2020}}})
    # a service that gives 2020 rows: no file
    with pytest.raises(HPMSDataYearError):
        hs.fill_state_arcgis('AZ', YEAR, tmp_path, post=_FakeService(_service_features(3, year=2020)), waits=(0,))
    assert not list(tmp_path.iterdir())
    # a file with 2020 rows that was put there by hand is refused
    _write(tmp_path, [(_row(1, year=2020), _line((0, 0), (1, 1)))])
    with pytest.raises(HPMSDataYearError):
        hs.load_state('AZ', YEAR, tmp_path)


@pytest.mark.smoke
def test_service_url_override_is_refused():
    with pytest.raises(HPMSStoreError, match='not supported'):
        hm.hpms_service_urls({'freight': {'hpms': {'service_url': URL}}}, ['04'])
    with pytest.raises(HPMSDataYearError):
        hm.hpms_service_urls({'freight': {'hpms': {
            'service_url': 'https://x/arcgis/rest/services/hpms_v2_view/FeatureServer/0'}}}, ['04'])


# ---------------------------------------------------------------------------
# DOT open data portal (data.transportation.gov)
# ---------------------------------------------------------------------------

class _FakeDatahub:
    """count(*) + $offset pages in :id order, like the Socrata API."""

    def __init__(self, n, count=None, year=YEAR):
        self.rows = []
        for i in range(1, n + 1):
            r = {':id': f'row-{i:04d}', 'stateid': '4', 'county_id': '13', 'route_id': f'R{i}',
                 'begin_point': '0.0', 'end_point': '1.5', 'f_system': '1', 'urban_id': '99999',
                 'aadt': str(100 * i), 'aadt_single_unit': '5', 'year_record': str(year),
                 'line': {'type': 'LineString', 'coordinates': [[0.1 * i, 0.1], [0.1 * i, 0.2]]}}
            if i % 2:
                r['aadt_combination'] = '7'      # null fields are left out, as in Socrata
            self.rows.append(r)
        self.count = n if count is None else count
        self.calls = []

    def __call__(self, url, params, timeout):
        self.calls.append(params)
        assert 'data.transportation.gov' in url and params['$where'] == 'stateid=4'
        if params.get('$select') == 'count(*)':
            return [{'count': str(self.count)}]
        o, n = int(params['$offset']), int(params['$limit'])
        return self.rows[o:o + n]


@pytest.mark.smoke
def test_datahub_fill_then_read(tmp_path, monkeypatch):
    portal = _FakeDatahub(5)
    monkeypatch.setattr(hs, 'FILL_SOURCES', ('datahub', 'arcgis'))
    monkeypatch.setattr(hs, '_get', portal)
    monkeypatch.setattr(hs, '_post', lambda *a: (_ for _ in ()).throw(AssertionError("geo.dot.gov not needed")))
    monkeypatch.setattr(hs, 'DATAHUB_PAGE_SIZE', 2)

    feats = HPMSGeometryClient(service_url=URL, cache_dir=tmp_path).fetch_bbox((0.0, 0.0, 1.0, 1.0))
    assert len(feats) == 5
    assert sum(1 for f in feats if f['properties']['AADT_COMBINATION'] is None) == 2
    meta = hs.read_meta(hs.state_file(tmp_path, 'AZ', YEAR))
    assert meta['source'] == 'datahub' and meta['dataset'] == '6uzi-vq42'
    assert meta['n_features'] == meta['service_count'] == 5
    assert len(portal.calls) == 1 + 3                      # count + pages of 2, 2, 1
    rows = hs.load_state('AZ', YEAR, tmp_path).county_rows('04', '013')
    assert sorted(r['OBJECTID'] for r in rows) == [1, 2, 3, 4, 5]
    assert rows[0]['End_Point'] == 1.5


@pytest.mark.smoke
def test_datahub_failure_falls_to_the_next_source_and_records_it(tmp_path, monkeypatch):
    monkeypatch.setattr(hs, 'FILL_SOURCES', ('datahub', 'arcgis'))
    monkeypatch.setattr(hs, '_get', _failing_post)
    monkeypatch.setattr(hs, '_post', _FakeService(_service_features(3)))
    hs.ensure_state('AZ', YEAR, tmp_path)
    assert hs.read_meta(hs.state_file(tmp_path, 'AZ', YEAR))['source'] == 'arcgis'


@pytest.mark.smoke
def test_datahub_count_mismatch_writes_no_file(tmp_path):
    with pytest.raises(hs.HPMSServiceError):
        hs.fill_state_datahub('AZ', YEAR, tmp_path, get=_FakeDatahub(5, count=6), page_size=2, waits=(0,))
    assert not list(tmp_path.iterdir())


@pytest.mark.smoke
def test_all_sources_fail_stops(tmp_path, monkeypatch):
    monkeypatch.setattr(hs, 'FILL_SOURCES', ('datahub', 'arcgis'))
    monkeypatch.setattr(hs, '_get', _failing_post)
    monkeypatch.setattr(hs, '_post', _failing_post)
    with pytest.raises(HPMSStoreError, match=r"datahub: .*arcgis: "):
        hs.ensure_state('AZ', YEAR, tmp_path)
    assert not list(tmp_path.iterdir())


@pytest.mark.smoke
def test_ramp_rule_and_old_files_without_facility_type(tmp_path):
    """external.hpms_skip_ramps: a station link does not take a ramp (Phoenix US 60)."""
    import pandas as pd
    import pyarrow as pa
    import pyarrow.parquet as pq

    class Conv:
        @staticmethod
        def latlon_to_utm(lat, lon):
            return lon * 100000.0, lat * 100000.0          # 1e-5 deg = 1 m

    # mainline drawn eastbound only (two-way AADT), 15 m south of the link; a
    # westbound ramp 10 m north of it
    main = _row(1, aadt=74723, su=5168, co=1672, f=2)
    main['facility_type'] = 2
    ramp = _row(2, aadt=3168, su=239, co=300, f=2)
    ramp['facility_type'] = 4
    _write(tmp_path, [(main, _line((0.0, 0.0), (0.01, 0.0))),
                      (ramp, _line((0.01, 0.00025), (0.0, 0.00025)))])
    segs = hm.parse_segments(HPMSGeometryClient(service_url=URL, cache_dir=tmp_path)
                             .fetch_bbox((-1, -1, 1, 1)), Conv(), require_truck=False)
    assert {s.facility_type for s in segs} == {2, 4}
    link = (1000.0 - 100, 15.0, 1000.0 - 200, 15.0)       # westbound, between the two
    assert hm.match_link_to_segment(link, segs, f_system=1)[0].aadt == 3168
    assert hm.match_link_to_segment(link, segs, f_system=1, skip_ramps=True)[0].aadt == 74723

    # a file filled before the column existed still reads (facility_type null)
    path = hs.state_file(tmp_path, 'AZ', YEAR)
    t = pq.read_table(path)
    pq.write_table(t.drop(['facility_type']).replace_schema_metadata(
        {hs.META_KEY: t.schema.metadata[hs.META_KEY]}), path)
    hs._LOADED.clear()
    store = hs.load_state('AZ', YEAR, tmp_path)
    assert store.df['facility_type'].isna().all()
    assert all(f['properties']['FACILITY_TYPE'] is None for f in store.box_features((-1, -1, 1, 1)))

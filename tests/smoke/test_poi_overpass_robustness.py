# SPDX-License-Identifier: GPL-3.0-or-later
"""Overpass requests have a timeout, and the county box comes from the Census polygon."""

import pytest
from shapely.geometry import box

import models.poi_manager as pm


@pytest.mark.smoke
def test_overpass_urlopen_has_a_timeout(monkeypatch):
    seen = {}
    monkeypatch.setattr(pm, '_stdlib_urlopen', lambda req, *a, **kw: seen.update(kw) or 'ok')
    assert pm._overpy_urlopen_with_ua('https://example.invalid/api', b'q') == 'ok'
    assert seen['timeout'] == pm.OVERPASS_SOCKET_TIMEOUT_S


@pytest.mark.smoke
def test_timeout_rotates_the_overpass_server():
    m = pm.POIManager.__new__(pm.POIManager)
    assert m._is_server_error(TimeoutError('The read operation timed out'))


@pytest.mark.smoke
def test_county_box_uses_the_census_polygon(monkeypatch):
    import utils.region_utils as ru
    monkeypatch.setattr(ru, 'load_county_polygons',
                        lambda geoids, data_dir, utm_epsg=None: [box(-105.11, 39.61, -104.60, 39.91)])
    m = pm.POIManager.__new__(pm.POIManager)
    m._data_dir = 'data'
    assert m._get_county_bbox('Denver County', 'Colorado', '08031') == (39.61, -105.11, 39.91, -104.60)


@pytest.mark.smoke
def test_rotation_goes_back_to_the_primary_server():
    m = pm.POIManager.__new__(pm.POIManager)
    m.overpass_urls = ['https://a/api', 'https://b/api']
    m._active_url_idx = 0
    assert m._rotate_overpass_server('429') and m._active_url_idx == 1
    assert m._rotate_overpass_server('timed out') and m._active_url_idx == 0

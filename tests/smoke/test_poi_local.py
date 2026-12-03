# SPDX-License-Identifier: GPL-3.0-or-later
"""POIs from the local OSM extract: tag filter, one element per object, county clip."""

import pytest
from shapely.geometry import box

import models.poi_local as pl

TAGS = {'Dining': {'amenity': ['restaurant', 'cafe']}, 'Shopping': {'shop': ['supermarket']}}


@pytest.mark.smoke
def test_tag_filter_expressions_group_values_by_key():
    assert pl.tag_filter_expressions(TAGS) == ['nw/amenity=cafe,restaurant', 'nw/shop=supermarket']


@pytest.mark.smoke
def test_county_pois_dedupes_filters_and_clips(monkeypatch, tmp_path):
    import utils.region_utils as ru
    monkeypatch.setattr(ru, 'load_county_polygons', lambda g, d, utm_epsg=None: [box(0, 0, 1, 1)])
    monkeypatch.setattr(pl, 'osmium_available', lambda: True)
    monkeypatch.setattr(pl, 'state_extract', lambda s: tmp_path / 'x-latest.osm.pbf')
    monkeypatch.setattr(pl, 'filtered_poi_file', lambda pbf, ex: pbf)
    elements = [
        ('way', '7', {'amenity': 'cafe'}, 0.5, 0.5),          # line copy
        ('way', '7', {'amenity': 'cafe'}, 0.5, 0.5),          # area copy
        ('node', '8', {}, 0.5, 0.5),                          # untagged member node
        ('node', '9', {'amenity': 'parking'}, 0.5, 0.5),      # not a POI tag
        ('node', '10', {'shop': 'supermarket'}, 2.0, 2.0),    # outside the county
        ('node', '11', {'shop': 'supermarket'}, 0.2, 0.3),
    ]
    monkeypatch.setattr(pl, 'iter_poi_elements', lambda f: iter(elements))
    got = pl.county_pois('Testland', '99001', str(tmp_path), TAGS, _cache={})
    assert [g[0] for g in got] == ['7', '11']

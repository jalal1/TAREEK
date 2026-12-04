# SPDX-License-Identifier: GPL-3.0-or-later
"""Smoke tests for the count station rules of 2026-12-03 (Issue 1).

  R1 a part-time (reversible-lane) count is dropped;
  R2 a reversible link is never a count link;
  R3 a count that fits on one roadway is not split, and never onto a road of
     another OSM class;
  R4 a freeway station that counts far fewer lanes than its link, at low use,
     is dropped;
  R5 a count on a ramp link is dropped.

Tiny synthetic inputs only.
"""

import pandas as pd
import pytest

from matsim.counts_generator import HOUR_COLS_UPPER
from tests.smoke.test_fha_perdirection import _make_generator
from tests.smoke.test_parallel_roadways_and_gtfs_fixes import _stations_at, _wire


def _links(spec):
    """spec: (link_id, x, y0, y1, capacity)."""
    return pd.DataFrame([
        {'link_id': lid, 'from_node': f'{lid}_a', 'to_node': f'{lid}_b',
         'from_x': x, 'from_y': y0, 'to_x': x, 'to_y': y1,
         'capacity': cap, 'freespeed': 26.8}
        for lid, x, y0, y1, cap in spec])


def _freeway(highway=None, reversible=()):
    g = _make_generator()
    _wire(g, _links([('mainN', 527, 400, 600, 6000.0), ('mainS', 517, 600, 400, 6000.0),
                     ('sideN', 560, 400, 600, 4000.0)]))
    g._link_highway = highway or {'mainN': 'motorway', 'mainS': 'motorway',
                                  'sideN': 'motorway'}
    g._reversible_links = set(reversible)
    return g


@pytest.mark.smoke
def test_part_time_direction_is_dropped():
    g = _freeway()
    volumes, stations = _stations_at('FHA_51_000001', [(1, 1000), (5, 900)], '1U')
    # Direction 1 counts only in the morning (reversible express lanes).
    for h in HOUR_COLS_UPPER[12:]:
        volumes.loc[volumes['LOCAL_ID'] == 'FHA_51_000001_1', h] = 0.0
    out = g.match_fha_directional_to_links(volumes, stations)
    assert set(out['LOCAL_ID']) == {'FHA_51_000001_5'}


@pytest.mark.smoke
def test_reversible_link_is_not_a_count_link():
    g = _freeway(reversible={'mainN'})
    volumes, stations = _stations_at('FHA_51_000002', [(1, 1000), (5, 900)], '1U')
    out = g.match_fha_directional_to_links(volumes, stations)
    assert 'mainN' not in set(out['matched_link_id'])


@pytest.mark.smoke
def test_count_that_fits_one_roadway_is_not_split():
    g = _freeway()
    volumes, stations = _stations_at('FHA_17_000003', [(1, 1000), (5, 900)], '1U')
    stations['num_lanes'] = 3
    out = g.match_fha_directional_to_links(volumes, stations)
    assert not out['LOCAL_ID'].str.contains('-p').any()


@pytest.mark.smoke
def test_wide_count_is_not_split_onto_another_road_class():
    g = _freeway(highway={'mainN': 'motorway', 'mainS': 'motorway', 'sideN': 'secondary'})
    volumes, stations = _stations_at('FHA_48_000004', [(1, 1000), (5, 900)], '1U')
    stations['num_lanes'] = 7
    out = g.match_fha_directional_to_links(volumes, stations)
    assert not out['LOCAL_ID'].str.contains('-p').any()


@pytest.mark.smoke
def test_part_of_roadway_count_is_dropped():
    g = _freeway()
    # 2 counted lanes, 3-lane links, peak 400 = 0.07 of capacity: a ramp count.
    volumes, stations = _stations_at('FHA_13_000005', [(1, 400), (5, 400)], '1U')
    stations['num_lanes'] = 1
    out = g.match_fha_directional_to_links(volumes, stations)
    assert out.empty


@pytest.mark.smoke
def test_low_use_count_with_lane_data_that_fits_is_kept():
    g = _freeway()
    # Rural interstate: as many lanes as the link, low use. Kept.
    volumes, stations = _stations_at('FHA_04_000006', [(1, 400), (5, 400)], '1R')
    stations['num_lanes'] = 3
    out = g.match_fha_directional_to_links(volumes, stations)
    assert len(out) == 2


@pytest.mark.smoke
def test_count_on_ramp_link_is_dropped():
    g = _make_generator()
    _wire(g, _links([('rampN', 527, 400, 600, 3000.0), ('rampS', 517, 600, 400, 3000.0)]))
    g._link_highway = {'rampN': 'motorway_link', 'rampS': 'motorway_link'}
    volumes, stations = _stations_at('FHA_01_000007', [(1, 600), (5, 600)], '1U')
    out = g.match_fha_directional_to_links(volumes, stations)
    assert out.empty

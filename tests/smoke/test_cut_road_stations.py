# SPDX-License-Identifier: GPL-3.0-or-later
"""Smoke tests for stations at roads cut by the network cleaner (Issue 2, 2026-12-03).

Phoenix: I-10 West crosses the county line in OpenStreetMap, but the network
stops 17 km inside it, so the road had no station. The end of the road with
the same name becomes a station; a road that has a station near its crossing,
or an end of another road, does not.
"""

import pytest
from shapely.geometry import box

from models.external.stations import INBOUND, OUTBOUND, Station, cut_road_stations

REGION = box(0, 0, 100_000, 100_000)


def _st(sid, x, y, direction, name):
    return Station(station_id=sid, link_id=sid, direction=direction, x=x, y=y,
                   road_class='motorway', name=name, capacity=4000.0)


@pytest.mark.smoke
def test_end_of_a_cut_road_becomes_a_station():
    crossings = [(0.0, 50_000.0, 'Pearl Harbor Memorial Highway')]
    ends = [_st('in1', 17_300, 50_000, INBOUND, 'Pearl Harbor Memorial Highway'),
            _st('out1', 17_200, 50_050, OUTBOUND, 'Pearl Harbor Memorial Highway'),
            _st('city', 5_000, 52_000, INBOUND, 'Piestewa Freeway')]
    out = cut_road_stations(crossings, [], ends, REGION, match_km=10.0, max_km=40.0)
    assert sorted(s.station_id for s in out) == ['in1', 'out1']


@pytest.mark.smoke
def test_road_with_a_station_near_its_crossing_gets_none():
    crossings = [(0.0, 50_000.0, 'Black Canyon Freeway')]
    existing = [_st('x', 0, 59_000, INBOUND, 'Black Canyon Freeway')]
    ends = [_st('in1', 17_300, 50_000, INBOUND, 'Black Canyon Freeway')]
    assert cut_road_stations(crossings, existing, ends, REGION, match_km=10.0, max_km=40.0) == []


@pytest.mark.smoke
def test_small_road_station_near_the_crossing_does_not_hide_the_cut():
    crossings = [(0.0, 50_000.0, 'Pearl Harbor Memorial Highway')]
    minor = Station(station_id='t', link_id='t', direction=INBOUND, x=0, y=56_800,
                    road_class='tertiary', name=None, capacity=600.0)
    ends = [_st('in1', 17_300, 50_000, INBOUND, 'Pearl Harbor Memorial Highway')]
    out = cut_road_stations(crossings, [minor], ends, REGION, match_km=10.0, max_km=40.0)
    assert [s.station_id for s in out] == ['in1']


@pytest.mark.smoke
def test_end_too_far_from_the_crossing_is_not_used():
    crossings = [(0.0, 50_000.0, 'Blue Star Memorial Highway')]
    ends = [_st('in1', 45_000, 50_000, INBOUND, 'Blue Star Memorial Highway')]
    assert cut_road_stations(crossings, [], ends, REGION, match_km=10.0, max_km=40.0) == []

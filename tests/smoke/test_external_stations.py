# SPDX-License-Identifier: GPL-3.0-or-later
"""External stations at motorway termini (models/external/stations.find_termini).

Where the network stops before the county line, a motorway ends at its last
interchange inside the region, and that end is the only place where its
traffic can enter or leave. Measured on Madison: the old search (freight
cordon detector, 5 km) found 3 of the 7 motorway corridors.
"""

import pytest
from shapely.geometry import box

from models.external.stations import INBOUND, OUTBOUND, find_termini

pytestmark = pytest.mark.smoke

REGION = box(0, 0, 40000, 40000)


def _network(path, nodes, links):
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<network>', '<nodes>']
    lines += [f'<node id="{n}" x="{x}" y="{y}"/>' for n, (x, y) in nodes.items()]
    lines += ['</nodes>', '<links>']
    for lid, f, t, hw in links:
        lines.append(f'<link id="{lid}" from="{f}" to="{t}" length="1000" freespeed="30" capacity="4000" '
                     f'permlanes="2" oneway="1" modes="car"><attributes>'
                     f'<attribute name="osm:way:highway" class="java.lang.String">{hw}</attribute>'
                     f'</attributes></link>')
    lines += ['</links>', '</network>']
    path.write_text('\n'.join(lines))
    return path


def test_motorway_ends_near_the_boundary_are_stations(tmp_path):
    # An east-west motorway pair that ends 6 km inside the east edge, and a
    # motorway piece deep inside the region (20 km from every edge).
    nodes = {'a': (10000, 20000), 'b': (34000, 20000), 'c': (34000, 20100), 'd': (10000, 20100),
             'm1': (20000, 21000), 'm2': (21000, 21000)}
    links = [('in1', 'b', 'a', 'motorway'),       # westbound: starts at b (enters the region)
             ('out1', 'd', 'c', 'motorway'),      # eastbound: ends at c (leaves the region)
             ('mid', 'm1', 'm2', 'motorway')]
    net = _network(tmp_path / 'network.xml', nodes, links)
    st = find_termini({}, net, REGION, [], max_km=8.0, clear_km=2.0)
    got = {(s.link_id, s.direction) for s in st}
    assert ('in1', INBOUND) in got
    assert ('out1', OUTBOUND) in got
    assert not any(s.link_id == 'mid' for s in st)        # 19 km from the boundary
    assert find_termini({}, net, REGION, [], max_km=5.0, clear_km=2.0) == []


def _st(i, direction, volume):
    from models.external.stations import Station
    return Station(station_id=f's{i}', link_id=f'l{i}', direction=direction, x=0.0, y=0.0,
                   road_class='primary', name=None, capacity=1000.0, volume=volume)


def test_external_level_from_stations():
    from models.external.generator import ExternalConfigError, external_level
    st_in = [_st(0, INBOUND, 60000.0), _st(1, INBOUND, 40000.0)]
    st_out = [_st(2, OUTBOUND, 100000.0)]
    # 100k car crossings x 1.05 against 70k NextGen crossings -> factor 1.5
    factor, crossings = external_level('stations', st_in, st_out, 1.05, 70000.0)
    assert crossings == pytest.approx(105000.0)
    assert factor == pytest.approx(1.5)
    assert external_level('nextgen', st_in, st_out, 1.05, 70000.0)[0] == 1.0
    with pytest.raises(ExternalConfigError):
        external_level('counts', st_in, st_out, 1.05, 70000.0)


def test_level_source_falls_back_to_nextgen_without_enough_hpms_data():
    from models.external.generator import ExternalConfigError, resolve_level_source
    hpms, cap = _st(0, INBOUND, 60000.0), _st(1, INBOUND, 40000.0)
    hpms.volume_source, cap.volume_source = 'hpms', 'capacity'
    assert resolve_level_source('stations', [hpms, cap], 0.5) == 'stations'      # 60% HPMS
    assert resolve_level_source('stations', [hpms, cap], 0.7) == 'nextgen'       # below the minimum
    assert resolve_level_source('stations', [], 0.5) == 'nextgen'                # no stations
    assert resolve_level_source('nextgen', [hpms, cap], 0.5) == 'nextgen'
    with pytest.raises(ExternalConfigError):
        resolve_level_source('counts', [hpms], 0.5)


def test_clipped_trunk_road_is_a_terminus(tmp_path):
    nodes = {'a': (10000, 20000), 'b': (35000, 20000)}
    net = _network(tmp_path / 'network.xml', nodes, [('in1', 'b', 'a', 'trunk')])
    st = find_termini({}, net, REGION, [], max_km=8.0, clear_km=2.0)
    assert {(s.link_id, s.direction, s.road_class) for s in st} >= {('in1', INBOUND, 'trunk')}


def test_trunk_road_that_meets_only_a_minor_road_is_a_terminus(tmp_path):
    # Madison US 18/151: the trunk road stops at County Highway F (tertiary).
    nodes = {'a': (10000, 20000), 'b': (35000, 20000), 'y': (35000, 25000)}
    links = [('in1', 'b', 'a', 'trunk'), ('cty', 'y', 'b', 'tertiary')]
    net = _network(tmp_path / 'network.xml', nodes, links)
    st = find_termini({}, net, REGION, [], max_km=8.0, clear_km=2.0)
    assert ('in1', INBOUND) in {(s.link_id, s.direction) for s in st}


def test_motorway_that_continues_as_another_road_is_not_a_terminus(tmp_path):
    nodes = {'a': (10000, 20000), 'b': (36000, 20000), 'x': (41000, 20000)}
    links = [('in1', 'b', 'a', 'motorway'),
             ('tr', 'x', 'b', 'trunk')]                   # the road goes on as a trunk road
    net = _network(tmp_path / 'network.xml', nodes, links)
    assert find_termini({}, net, REGION, [], max_km=8.0, clear_km=2.0) == []

# SPDX-License-Identifier: GPL-3.0-or-later
"""Smoke tests for the restricted-lanes network step (Issue 3, 2026-12-04).

A reversible or closed main-road lane loses the car mode and keeps its other
modes; a car-only link, a small street, and a normal motorway do not change.
"""

import pytest

from matsim.restricted_lanes import apply_restricted_lanes


def _link(lid, modes, highway, extra='', frm='a', to='b'):
    return (f'\t\t<link id="{lid}" from="{frm}" to="{to}" length="100.0" freespeed="30.0" capacity="2000.0" '
            f'permlanes="1.0" oneway="1" modes="{modes}">\n'
            f'\t\t\t<attributes>\n'
            f'\t\t\t\t<attribute name="osm:way:highway" class="java.lang.String">{highway}</attribute>\n'
            f'{extra}'
            f'\t\t\t</attributes>\n\t\t</link>\n')


def _attr(name, value):
    return f'\t\t\t\t<attribute name="{name}" class="java.lang.String">{value}</attribute>\n'


def _network(tmp_path):
    body = (_link('hov', 'bus,car,pt', 'motorway', _attr('osm:way:oneway', 'reversible'))
            + _link('closed', 'car,pt', 'motorway_link', _attr('osm:way:access', 'no'))
            + _link('caronly', 'car', 'motorway', _attr('osm:way:oneway', 'reversible'))
            + _link('street', 'car', 'residential', _attr('osm:way:access', 'no'))
            + _link('normal', 'bus,car', 'motorway', _attr('osm:way:oneway', 'yes'))
            + _link('back', 'car', 'residential', frm='b', to='a'))
    p = tmp_path / 'network.xml'
    p.write_text('<network>\n\t<links>\n' + body + '\t</links>\n</network>\n', encoding='utf-8')
    return p


def _modes(text, lid):
    i = text.index(f'id="{lid}"')
    j = text.index('modes="', i) + 7
    return text[j:text.index('"', j)]


@pytest.mark.smoke
def test_closed_main_road_lanes_lose_car_only(tmp_path):
    p = _network(tmp_path)
    s = apply_restricted_lanes(p)
    t = p.read_text(encoding='utf-8')
    assert _modes(t, 'hov') == 'bus,pt'
    assert _modes(t, 'closed') == 'pt'
    assert _modes(t, 'caronly') == 'car'      # kept: no link loses all modes
    assert _modes(t, 'street') == 'car'       # small streets are not changed
    assert _modes(t, 'normal') == 'bus,car'
    assert s['links_changed'] == 2 and s['car_only_links_kept'] == 1


@pytest.mark.smoke
def test_second_call_does_not_rewrite(tmp_path):
    p = _network(tmp_path)
    apply_restricted_lanes(p)
    before = p.stat().st_mtime_ns
    s = apply_restricted_lanes(p)
    assert s['links_changed'] == 0
    assert p.stat().st_mtime_ns == before


@pytest.mark.smoke
def test_ramps_cut_off_by_a_closed_lane_lose_car(tmp_path):
    """A ramp that only leads out of a closed HOV lane cannot be reached by car
    after the change; MATSim stops on such links, so they lose car too."""
    rev = _attr('osm:way:oneway', 'reversible')
    body = (_link('main', 'car', 'motorway', frm='a', to='b')
            + _link('back', 'car', 'motorway', frm='b', to='a')
            + _link('hov', 'bus,car', 'motorway', rev, frm='b', to='c')
            + _link('ramp', 'bus,car', 'motorway_link', frm='c', to='a')
            + _link('hov2', 'bus,car', 'motorway', rev, frm='b', to='d')
            + _link('ramp2', 'car', 'motorway_link', frm='d', to='a'))
    p = tmp_path / 'network.xml'
    p.write_text('<network>\n\t<links>\n' + body + '\t</links>\n</network>\n', encoding='utf-8')
    s = apply_restricted_lanes(p)
    t = p.read_text(encoding='utf-8')
    assert _modes(t, 'ramp') == 'bus'
    assert 'id="ramp2"' not in t          # car-only and cut off: removed
    assert _modes(t, 'main') == 'car' and _modes(t, 'back') == 'car'
    assert s['disconnected'] == {'car_removed': 1, 'links_removed': 1}


@pytest.mark.smoke
def test_off(tmp_path):
    p = _network(tmp_path)
    assert apply_restricted_lanes(p, False) == {}
    assert _modes(p.read_text(encoding='utf-8'), 'hov') == 'bus,car,pt'

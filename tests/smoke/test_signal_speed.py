# SPDX-License-Identifier: GPL-3.0-or-later
"""Signal delay as a lower free speed on urban arterials (matsim/signal_speed.py)."""

import re

import pytest

from matsim.signal_speed import apply_signal_speed_factor, settings

pytestmark = pytest.mark.smoke


def _link(lid, hw, speed):
    return (f'<link id="{lid}" from="a" to="b" length="100" freespeed="{speed}" capacity="1000" '
            f'permlanes="1" oneway="1" modes="car" >\n<attributes>\n'
            f'<attribute name="osm:way:highway" class="java.lang.String">{hw}</attribute>\n'
            f'</attributes>\n</link>\n')


def _speeds(path):
    return {m.group(1): float(m.group(2))
            for m in re.finditer(r'<link id="([^"]+)"[^>]*freespeed="([^"]+)"', path.read_text())}


def test_only_slow_arterials_are_slowed(tmp_path):
    net = tmp_path / 'network.xml'
    net.write_text('<network>\n<links>\n' + _link('urban', 'primary', 15.0) + _link('rural', 'primary', 24.6)
                   + _link('fwy', 'motorway', 15.0) + _link('res', 'residential', 10.0) + '</links>\n</network>\n')
    out = apply_signal_speed_factor(net, {'factor': 0.7})
    s = _speeds(net)
    assert s['urban'] == pytest.approx(10.5)
    assert s['rural'] == 24.6 and s['fwy'] == 15.0 and s['res'] == 10.0
    assert out['links_changed'] == 1
    # a second call on the same file changes nothing
    apply_signal_speed_factor(net, {'factor': 0.7})
    assert _speeds(net)['urban'] == pytest.approx(10.5)


def test_settings():
    assert settings(None) is None
    assert settings(0.8)['factor'] == 0.8
    with pytest.raises(ValueError):
        settings({'factor': 1.5})

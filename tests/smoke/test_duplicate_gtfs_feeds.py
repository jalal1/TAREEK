# SPDX-License-Identifier: GPL-3.0-or-later
"""A feed whose trips are all in a larger feed is not converted twice."""

from types import SimpleNamespace

import pytest

from matsim.network_generator import drop_duplicate_feeds


def _feed(tmp_path, feed_id, trips):
    d = tmp_path / feed_id
    d.mkdir()
    lines = ['route_id,service_id,trip_id'] + [f'{r},{s},{t}' for t, r, s in trips]
    (d / 'trips.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return SimpleNamespace(feed_id=feed_id, provider=feed_id), d


@pytest.mark.smoke
def test_feed_inside_a_larger_feed_is_dropped(tmp_path):
    base = [(f't{i}', 'R1', 'WK') for i in range(100)]
    small, ds = _feed(tmp_path, 'mdb-178', base)
    big, db = _feed(tmp_path, 'mdb-2054', base + [('flex1', 'FX', 'WK')])
    other, do = _feed(tmp_path, 'mdb-2280', [('b1', 'BU', 'WK')])
    kept, dropped = drop_duplicate_feeds([small, big, other],
                                         {'mdb-178': ds, 'mdb-2054': db, 'mdb-2280': do})
    assert [f.feed_id for f in kept] == ['mdb-2054', 'mdb-2280']
    assert dropped[0][0].feed_id == 'mdb-178' and dropped[0][1] == 'mdb-2054'


@pytest.mark.smoke
def test_same_trip_ids_of_other_agencies_are_kept(tmp_path):
    a, da = _feed(tmp_path, 'a', [(str(i), 'R1', 'WK') for i in range(50)])
    b, db = _feed(tmp_path, 'b', [(str(i), 'X7', 'SAT') for i in range(50)])
    kept, dropped = drop_duplicate_feeds([a, b], {'a': da, 'b': db})
    assert len(kept) == 2 and not dropped


@pytest.mark.smoke
def test_two_versions_of_one_feed_with_new_ids_are_dropped(tmp_path):
    """Same routes and headsigns, other trip ids (King County Metro mdb-267 / mdb-1330)."""
    old, do = _feed(tmp_path, 'mdb-267', [(f'old{i}', f'R{i % 5}', 'WK') for i in range(100)])
    new, dn = _feed(tmp_path, 'mdb-1330', [(f'new{i}', f'R{i % 5}', 'WK2') for i in range(101)])
    kept, dropped = drop_duplicate_feeds([old, new], {'mdb-267': do, 'mdb-1330': dn})
    assert [f.feed_id for f in kept] == ['mdb-1330']
    assert dropped[0][0].feed_id == 'mdb-267'


@pytest.mark.smoke
def test_same_route_numbers_other_headsigns_are_kept(tmp_path):
    a, da = _feed(tmp_path, 'metro', [(f'a{i}', '1', 'WK') for i in range(40)], headsign='Downtown')
    b, db = _feed(tmp_path, 'pierce', [(f'b{i}', '1', 'WK') for i in range(40)], headsign='Tacoma Dome')
    kept, dropped = drop_duplicate_feeds([a, b], {'metro': da, 'pierce': db})
    assert len(kept) == 2 and not dropped

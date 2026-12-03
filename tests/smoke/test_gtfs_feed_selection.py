# SPDX-License-Identifier: GPL-3.0-or-later
"""Feed selection: an agency with only an inactive feed is kept; ended timetables are skipped."""

import datetime as dt

import pytest

from data_sources.gtfs_manager import GTFSManager
from matsim.network_generator import feed_is_expired, feed_service_end


@pytest.mark.smoke
@pytest.mark.parametrize('a, b, same', [
    ('Regional Transportation District (RTD)', 'Regional Transportation District', True),
    ('Metropolitan Atlanta Rapid Transit Authority (MARTA)', 'metropolitan atlanta rapid transit authority', True),
    ('Gwinnett County Transit', 'CobbLinc', False),
])
def test_agency_key(a, b, same):
    assert (GTFSManager._agency_key(a) == GTFSManager._agency_key(b)) == same


def _cal(tmp_path, end, added=None):
    (tmp_path / 'calendar.txt').write_text(
        'service_id,monday,tuesday,wednesday,thursday,friday,saturday,sunday,start_date,end_date\n'
        f'WK,1,1,1,1,1,0,0,20240101,{end}\n', encoding='utf-8')
    if added:
        (tmp_path / 'calendar_dates.txt').write_text(
            f'service_id,date,exception_type\nWK,{added},1\n', encoding='utf-8')
    return tmp_path


@pytest.mark.smoke
def test_ended_timetable_is_expired(tmp_path):
    d = _cal(tmp_path, '20171231')
    assert feed_is_expired(d, today=dt.date(2026, 12, 2)) == (True, '20171231')
    # A timetable that ended some months ago still shows a running service.
    (tmp_path / 'marta').mkdir()
    d2 = _cal(tmp_path / 'marta', '20260821')
    assert not feed_is_expired(d2, today=dt.date(2026, 12, 2))[0]


@pytest.mark.smoke
def test_added_dates_extend_the_service(tmp_path):
    d = _cal(tmp_path, '20250630', added='20261215')
    assert feed_service_end(d) == '20261215'
    assert not feed_is_expired(d, today=dt.date(2026, 12, 2))[0]


@pytest.mark.smoke
def test_feed_without_dates_is_kept(tmp_path):
    assert feed_is_expired(tmp_path, today=dt.date(2026, 12, 2)) == (False, None)


@pytest.mark.smoke
def test_combined_feed_lists_several_agencies():
    keys = GTFSManager._agency_keys('Metro Transit, Intercity Transit, Community Transit (CT); Pierce Transit')
    assert keys == {'metro transit', 'intercity transit', 'community transit', 'pierce transit'}

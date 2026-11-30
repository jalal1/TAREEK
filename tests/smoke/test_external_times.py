# SPDX-License-Identifier: GPL-3.0-or-later
"""External tour times and visitor exits (item 54, models/external/generator.py).

Measured 2026-11-29: every external trip got the times of a survey tour with
a 25+ mile leg, and a visitor left by a station drawn again from the
partner's station shares (entry and exit 28 km apart on Madison, 70 km on
Twin Cities). The evening count ratio was 1.20 (Madison) and 1.10 (TC).
"""

import math

import numpy as np
import pandas as pd
import pytest

from data_sources.base_survey_trip import BaseSurveyTrip as B
from models.external.generator import (PURPOSE_NONWORK, distance_groups, paired_outbound,
                                       survey_tour_times)
from models.external.stations import INBOUND, OUTBOUND, Station

pytestmark = pytest.mark.smoke


def _tour(pid, legs):
    """legs: (origin, destination, hour, miles)."""
    return [{'person_id': pid, B.ORIGIN_PURPOSE: o, B.DESTINATION_PURPOSE: d,
             'depart_time': pd.Timestamp('2023-05-02') + pd.Timedelta(hours=h),
             'distance_miles': mi, 'mode_type': B.MODE_CAR, 'trip_weight': 1.0}
            for o, d, h, mi in legs]


def test_distance_groups_merge_small_bands():
    max_leg = np.array([5.0] * 40 + [15.0] * 40 + [30.0] * 10 + [60.0] * 5)
    g = distance_groups(max_leg, np.ones(len(max_leg)), min_tours=30)
    assert g == [(0.0, 10.0), (10.0, math.inf)]           # 25+ (15 tours) joins 10-25


def test_crossing_times_are_the_long_legs():
    # Home -> shop (2 mi, 7 h) -> far city (40 mi, 8 h) -> near shop (40 mi, 16 h) -> home (2 mi, 18 h)
    rows = []
    for k in range(30):
        rows += _tour(f'p{k}', [(B.ACT_HOME, B.ACT_SHOPPING, 7, 2.0), (B.ACT_SHOPPING, B.ACT_OTHER, 8, 40.0),
                                (B.ACT_OTHER, B.ACT_SHOPPING, 16, 40.0), (B.ACT_SHOPPING, B.ACT_HOME, 18, 2.0)])
    old, _ = survey_tour_times(pd.DataFrame(rows), 25.0, 50.0, min_tours=5, mode='long_tours')
    new, info = survey_tour_times(pd.DataFrame(rows), 25.0, 50.0, min_tours=5)
    rng = np.random.default_rng(0)
    assert old.tour(PURPOSE_NONWORK, rng) == (7 * 3600.0, 18 * 3600.0)
    assert new.tour(PURPOSE_NONWORK, rng, 40.0) == (8 * 3600.0, 16 * 3600.0)
    assert info['mode'] == 'by_band'


def test_tour_times_follow_the_trip_distance_band():
    rows = []
    for k in range(30):           # short tours: back at 12 h
        rows += _tour(f's{k}', [(B.ACT_HOME, B.ACT_SHOPPING, 10, 5.0), (B.ACT_SHOPPING, B.ACT_HOME, 12, 5.0)])
    for k in range(30):           # long tours: back at 19 h
        rows += _tour(f'l{k}', [(B.ACT_HOME, B.ACT_OTHER, 9, 40.0), (B.ACT_OTHER, B.ACT_HOME, 19, 40.0)])
    t, _ = survey_tour_times(pd.DataFrame(rows), 25.0, 50.0, min_tours=30)
    rng = np.random.default_rng(1)
    assert {t.tour(PURPOSE_NONWORK, rng, 6.0)[1] for _ in range(20)} == {12 * 3600.0}
    assert {t.tour(PURPOSE_NONWORK, rng, 120.0)[1] for _ in range(20)} == {19 * 3600.0}


def _st(i, direction, x, y):
    return Station(station_id=f's{i}', link_id=f'l{i}', direction=direction, x=x, y=y,
                   road_class='primary', name=None, capacity=1000.0)


def test_visitor_leaves_by_the_outbound_station_of_its_entry():
    st_in = [_st(0, INBOUND, 0, 0), _st(1, INBOUND, 30000, 0), _st(2, INBOUND, 0, 90000)]
    st_out = [_st(3, OUTBOUND, 30050, 20), _st(4, OUTBOUND, 30, 0)]
    assert paired_outbound(st_in, st_out, max_km=2.0) == [1, 0, None]


def test_route_logit_keeps_station_totals_and_sorts_by_time():
    from models.external.routes import balanced_logit
    # 4 long tours (motorway entry 10 min faster), 4 short tours (country road 10 min faster).
    cost = np.array([[30.0, 40.0]] * 4 + [[20.0, 10.0]] * 4)
    p, info = balanced_logit(cost, np.array([5.0, 3.0]), theta=0.1)
    assert np.allclose(p.sum(axis=0), [5.0, 3.0], atol=1e-3)
    assert p[0, 0] > p[4, 0]                      # long tours enter more on the motorway
    assert info['column_error_share'] < 1e-3


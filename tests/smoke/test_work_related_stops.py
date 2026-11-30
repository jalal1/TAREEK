# SPDX-License-Identifier: GPL-3.0-or-later
"""Work-related stops as their own activity (fix B1, models/work_related.py).

TBI "Work related" and NHTS WHYTO 4/5 used to map to Work, and every Work
stop went to the one commute work location, so these trips had zero length.
Now they are the activity WorkRelated. With plan_generation.work_related_stops
off (the default), the survey manager folds them back into Work and the plans
do not change. With it on, they get their own locations on LODES blocks.
"""

import numpy as np
import pandas as pd
import pytest

from data_sources.base_survey_trip import BaseSurveyTrip as B
from data_sources.nhts_survey_trip import NHTSSurveyTrip
from data_sources.survey_manager import SurveyManager
from data_sources.tbi_survey import TBISurveyTrip
from models import work_related
from models.chains import (TripChainModel, filter_chains_by_type, is_home_other_home_chain,
                           is_home_work_home_chain)
from models.demand_budget import _source_day_records, main_purpose
from models.plan_generator import _BasePlanGenerator
from models.stop_distance import place_stop

pytestmark = pytest.mark.smoke

WR = B.ACT_WORK_RELATED


def test_activity_constants():
    assert WR == 'WorkRelated'
    assert WR in B.CANONICAL_ACTIVITIES
    assert B.WORK_ACTIVITIES == (B.ACT_WORK, WR)


# ── Loaders ──────────────────────────────────────────────────────────────

def test_nhts_whyto_4_and_5_are_work_related(tmp_path):
    rows = []
    for i, whyto in enumerate([3, 4, 5, 1], start=1):
        rows.append({'HOUSEID': 1, 'PERSONID': i, 'TRIPID': 1, 'TRPTRANS': 3,
                     'WHYTO': whyto, 'WHYFROM': 1, 'WHYTRP1S': 10, 'STRTTIME': 800,
                     'ENDTIME': 820, 'TRVLCMIN': 20, 'TRPMILES': 5.0, 'WTTRDFIN': 100.0,
                     'TDAYDATE': 202210, 'TRAVDAY': 3, 'DRVR_FLG': 1})
    pd.DataFrame(rows).to_csv(tmp_path / 'trips.csv', index=False)
    cfg = {'data': {'data_dir': str(tmp_path),
                    'surveys': [{'type': 'nhts', 'year': '2022', 'file': 'trips.csv'}]}}
    df = NHTSSurveyTrip(cfg).extract_data('2022', 'trips.csv').set_index(B.PERSON_ID)
    assert df.loc['1_1', B.DESTINATION_PURPOSE] == B.ACT_WORK
    assert df.loc['1_2', B.DESTINATION_PURPOSE] == WR     # work errand
    assert df.loc['1_3', B.DESTINATION_PURPOSE] == WR     # other work
    assert df.loc['1_4', B.DESTINATION_PURPOSE] == B.ACT_HOME
    assert NHTSSurveyTrip.LOADER_VERSION >= 3


def _tbi_raw(n_purpose_pairs):
    """Raw TBI rows; each (o_narrow, o_broad, d_narrow, d_broad) is one trip."""
    rows = []
    for i, (on, ob, dn, db) in enumerate(n_purpose_pairs):
        rows.append({
            'person_id': 'p1', 'day_id': 'd1', 'linked_trip_id': str(i),
            'mode_type': 'Household Vehicle',
            'o_bg_2020': '270530001001', 'd_bg_2020': '270530001002',
            'o_purpose_category': on, 'o_purpose_category_broad': ob,
            'd_purpose_category': dn, 'd_purpose_category_broad': db,
            'depart_time': pd.Timestamp('2023-05-02 13:00', tz='UTC') + pd.Timedelta(hours=i),
            'arrive_time': pd.Timestamp('2023-05-02 13:20', tz='UTC') + pd.Timedelta(hours=i),
            'duration_seconds': 1200.0, 'distance_miles': 5.0,
            'trip_o_county': 'Hennepin', 'trip_d_county': 'Hennepin',
            'trip_weight': 10.0,
        })
    return pd.DataFrame(rows)


def test_tbi_narrow_work_related_splits_from_broad_work(tmp_path):
    src = TBISurveyTrip({'data': {'data_dir': str(tmp_path), 'surveys': []}})
    src.metadata['source_year'] = '2023'
    src.data = _tbi_raw([
        ('Home', 'Went home', 'Work', 'Work'),                  # commute
        ('Work', 'Work', 'Work related', 'Work'),               # to a meeting
        ('Work related', 'Work', 'Home', 'Went home'),          # meeting -> home
    ])
    src.clean_data()
    df = src.data.reset_index(drop=True)
    assert df[B.DESTINATION_PURPOSE].tolist() == [B.ACT_WORK, WR, B.ACT_HOME]
    assert df[B.ORIGIN_PURPOSE].tolist() == [B.ACT_HOME, B.ACT_WORK, WR]
    assert TBISurveyTrip.LOADER_VERSION >= 3


# ── Switch: off folds WorkRelated into Work ──────────────────────────────

def _manager(on):
    sm = SurveyManager.__new__(SurveyManager)
    sm.config = {'plan_generation': {'work_related_stops': on}} if on is not None else {}
    return sm


def _trips():
    return pd.DataFrame({B.ORIGIN_PURPOSE: [B.ACT_HOME, WR, B.ACT_WORK],
                         B.DESTINATION_PURPOSE: [WR, B.ACT_WORK, B.ACT_HOME]})


def test_switch_is_off_by_default_and_folds_into_work():
    sm = _manager(None)
    assert sm.work_related_stops is False
    out = sm._fold_work_related(_trips())
    assert WR not in set(out[B.ORIGIN_PURPOSE]) | set(out[B.DESTINATION_PURPOSE])
    assert out[B.DESTINATION_PURPOSE].tolist() == [B.ACT_WORK, B.ACT_WORK, B.ACT_HOME]


def test_fold_does_not_change_the_input():
    df = _trips()
    _manager(False)._fold_work_related(df)
    assert df[B.DESTINATION_PURPOSE].tolist() == [WR, B.ACT_WORK, B.ACT_HOME]


def test_switch_on_keeps_work_related():
    df = _trips()
    out = _manager(True)._fold_work_related(df)
    assert out[B.DESTINATION_PURPOSE].tolist() == [WR, B.ACT_WORK, B.ACT_HOME]


def test_fold_accepts_empty_and_none():
    sm = _manager(False)
    assert sm._fold_work_related(None) is None
    empty = pd.DataFrame(columns=[B.ORIGIN_PURPOSE, B.DESTINATION_PURPOSE])
    assert sm._fold_work_related(empty).empty


# ── A WorkRelated day is a work day ──────────────────────────────────────

def test_chain_filters_count_work_related_as_work():
    assert is_home_work_home_chain('Home-WorkRelated-Home')
    assert not is_home_other_home_chain('Home-WorkRelated-Home')
    assert is_home_other_home_chain('Home-Shopping-Home')
    df = pd.DataFrame({'pattern': ['Home-WorkRelated-Home', 'Home-Shopping-Home']})
    kept = filter_chains_by_type(df, 'contains_work')['pattern'].tolist()
    assert kept == ['Home-WorkRelated-Home']


def _day(dests, start='2023-05-02 07:00'):
    t0 = pd.Timestamp(start)
    n = len(dests)
    return pd.DataFrame({
        B.DESTINATION_PURPOSE: dests,
        B.DEPART_TIME: [t0 + pd.Timedelta(hours=2 * i) for i in range(n)],
        B.ARRIVE_TIME: [t0 + pd.Timedelta(hours=2 * i, minutes=20) for i in range(n)],
        B.TRIP_WEIGHT: 1.0,
    })


def test_main_purpose_skips_work_related():
    # WorkRelated has the longest dwell; the main purpose is still Shopping.
    trips = _day([WR, B.ACT_SHOPPING, B.ACT_HOME])
    trips.loc[1, B.DEPART_TIME] += pd.Timedelta(minutes=30)
    trips.loc[2, B.DEPART_TIME] += pd.Timedelta(hours=5)
    assert main_purpose(trips) == B.ACT_SHOPPING
    assert main_purpose(_day([WR, B.ACT_HOME])) is None


def test_budget_day_with_work_related_is_a_commute_day():
    persons = {'a': {'2023-05-02': _day([WR, B.ACT_HOME])},
               'b': {'2023-05-02': _day([B.ACT_SHOPPING, B.ACT_HOME])}}
    days = _source_day_records(persons, None, [B.ACT_SHOPPING, B.ACT_OTHER], False)
    assert days.set_index('key')['commute'].tolist() == [True, False]


def test_external_tours_to_work_related_are_work_tours():
    """Long survey tours set the external departure times. A tour to a
    WorkRelated stop is a work tour, as when it was folded into Work, so the
    switch does not move the external stream (seen on Madison: 24 of 174
    work tours became non-work tours before the fix)."""
    from models.external.generator import PURPOSE_NONWORK, PURPOSE_WORK, survey_tour_times
    rows = []
    for k in range(40):
        stop = WR if k < 30 else B.ACT_SHOPPING
        for o, d, h in ((B.ACT_HOME, stop, 7), (stop, B.ACT_HOME, 16)):
            rows.append({'person_id': f'p{k}', B.ORIGIN_PURPOSE: o, B.DESTINATION_PURPOSE: d,
                         'depart_time': pd.Timestamp(f'2023-05-02 {h:02d}:00'),
                         'distance_miles': 30.0, 'mode_type': B.MODE_CAR, 'trip_weight': 1.0})
    _, info = survey_tour_times(pd.DataFrame(rows), tour_min_miles=25.0, through_min_miles=50.0,
                                min_tours=5)
    assert info[PURPOSE_WORK] == 30
    assert info[PURPOSE_NONWORK] == 10


# ── Chain model: a tuple of required activities ──────────────────────────

def _chain_model(patterns, max_required=2):
    df = pd.DataFrame({'pattern': patterns, 'probability': 1.0})
    return TripChainModel(df, required_activity=B.WORK_ACTIVITIES, max_required=max_required)


def test_chain_model_accepts_work_related_without_work():
    m = _chain_model(['Home-Work-Home', 'Home-WorkRelated-Home'])
    assert m.required_activity == B.ACT_WORK
    assert m._accepts(['Home', WR, 'Home'], 3, None)
    assert m._accepts(['Home', 'Work', WR, WR, WR, 'Work', 'Home'], 3, None)
    assert not m._accepts(['Home', 'Shopping', 'Home'], 3, None)
    # max_required counts Work only
    assert not m._accepts(['Home', 'Work', 'Work', 'Work', 'Home'], 3, None)
    assert m._required_flag(['Home']) == 0
    assert m._required_flag(['Home', WR]) == 1
    assert m._required_flag(['Home', 'Work', 'Work']) == 2


def test_generated_chains_always_have_a_work_activity():
    np.random.seed(3)
    m = _chain_model(['Home-Work-Home', 'Home-WorkRelated-Home',
                      'Home-Work-WorkRelated-Work-Home', 'Home-WorkRelated-Shopping-Home'])
    for _ in range(300):
        acts = m.sample(method='generated', max_length=8).split('-')
        assert any(a in B.WORK_ACTIVITIES for a in acts), acts
        assert acts.count(B.ACT_WORK) <= 2, acts


def test_single_required_activity_still_works():
    df = pd.DataFrame({'pattern': ['Home-Shopping-Home', 'Home-Dining-Home'], 'probability': 1.0})
    m = TripChainModel(df, required_activity=B.ACT_SHOPPING)
    assert m._accepts(['Home', 'Shopping', 'Home'], 3, None)
    assert not m._accepts(['Home', 'Dining', 'Home'], 3, None)


# ── Locations ────────────────────────────────────────────────────────────

class _Gen(_BasePlanGenerator):
    """Only _assign_locations; every POI request returns a fixed place."""

    def __init__(self):
        self.verbose = False
        self.requested = []

    def _assign_poi_with_retry(self, current_location, act_type):
        self.requested.append(act_type)
        return {'lon': 9.0, 'lat': 9.0}


HOME, WORK, POI = (0.0, 0.0), (5.0, 5.0), (9.0, 9.0)


def _places(chain):
    g = _Gen()
    acts = g._assign_locations(chain, HOME, WORK)
    return [(a.x, a.y) for a in acts], g.requested


def test_first_work_related_takes_the_work_location_on_a_day_without_work():
    places, asked = _places(['Home', WR, WR, 'Home'])
    assert places == [HOME, WORK, POI, HOME]
    assert asked == [WR]


def test_work_related_gets_own_location_on_a_day_with_work():
    places, asked = _places(['Home', 'Work', WR, 'Work', 'Home'])
    assert places == [HOME, WORK, POI, WORK, HOME]
    assert asked == [WR]


def test_has_work_activity_counts_work_related():
    g = _Gen()
    acts = g._assign_locations(['Home', WR, 'Home'], HOME, WORK)
    assert g._has_work_activity(acts)


def test_candidates_weight_jobs_and_residents():
    work = {'w1': {'lat': 1.0, 'lon': 2.0, 'n_employees': 50},
            'w0': {'lat': 1.0, 'lon': 2.0, 'n_employees': 0}}
    home = {'h1': {'lat': 3.0, 'lon': 4.0, 'n_employees': 10, 'non_employees': 15},
            'hx': {'lat': None, 'lon': 4.0, 'n_employees': 10, 'non_employees': 0}}
    c = work_related.build_work_related_candidates(work, home, 0.4)
    assert [(x['block'], x['kind'], x['weight']) for x in c] == [('w1', 'work', 50.0),
                                                                 ('h1', 'home', 10.0)]
    assert [x['block'] for x in work_related.build_work_related_candidates(work, home, 0.0)] == ['w1']


def test_config_helpers_and_duration_defaults():
    assert not work_related.enabled({})
    assert work_related.enabled({'plan_generation': {'work_related_stops': True}})
    assert work_related.home_weight({}) == work_related.DEFAULT_HOME_WEIGHT
    assert work_related.home_weight({'poi_assignment': {'work_related_home_weight': 0.1}}) == 0.1
    cfg = work_related.ensure_duration_defaults({})
    assert cfg['duration_constraints']['activity_durations'][WR]['max_minutes'] == 600
    own = {'duration_constraints': {'activity_durations': {WR: {'min_minutes': 1}}}}
    assert work_related.ensure_duration_defaults(own)['duration_constraints'][
        'activity_durations'][WR] == {'min_minutes': 1}


class _Index:
    def __init__(self, hits):
        self.hits = hits

    def find_in_ring(self, lat, lon, activity, r_min, r_max):
        return self.hits


class _Model:
    def sample_km(self, activity):
        return 2.0


def test_place_stop_draws_by_weight():
    np.random.seed(0)
    hits = [{'block': 'a', 'weight': 1.0, 'lat': 0, 'lon': 0},
            {'block': 'b', 'weight': 9.0, 'lat': 0, 'lon': 0},
            {'block': 'z', 'weight': 0.0, 'lat': 0, 'lon': 0}]
    picks = [place_stop(_Index(hits), 0, 0, WR, _Model())['block'] for _ in range(2000)]
    share_b = picks.count('b') / len(picks)
    assert 0.86 < share_b < 0.94
    assert 'z' not in picks


def test_place_stop_without_weight_stays_uniform():
    np.random.seed(0)
    hits = [{'name': 'a', 'lat': 0, 'lon': 0}, {'name': 'b', 'lat': 0, 'lon': 0}]
    picks = [place_stop(_Index(hits), 0, 0, 'Shopping', _Model())['name'] for _ in range(2000)]
    assert 0.45 < picks.count('a') / len(picks) < 0.55

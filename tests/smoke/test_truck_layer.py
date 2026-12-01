# SPDX-License-Identifier: GPL-3.0-or-later
"""Truck layer (fix B2, models/freight/trucks.py, freight.model = "trucks").

Boundary trucks come from the HPMS truck AADT at the external stations,
internal trucks from the QRFM 1996 trip rates per job and household; no
demand_scale. These tests pin the arithmetic and the trip classes.
"""

import numpy as np
import pandas as pd
import pytest

from models.external.stations import INBOUND, OUTBOUND, Station, station_tiles
from models.freight import trucks as T
from models.freight.demand import (CLASS_EXTERNAL_TO_INTERNAL, CLASS_INTERNAL_TO_EXTERNAL,
                                   CLASS_THROUGH)
from models.freight.generator import FreightTrip

pytestmark = pytest.mark.smoke


class _Conv:
    """lat/lon <-> metres: 1 degree = 100 km, enough for these tests."""

    def latlon_to_utm(self, lat, lon):
        return float(lon) * 1e5, float(lat) * 1e5

    def utm_to_latlon(self, x, y):
        return float(y) / 1e5, float(x) / 1e5


# ── Trip ends ────────────────────────────────────────────────────────────

def test_qrfm_rates_are_table_4_1():
    assert T.QRFM_RATES['agr_min_constr'] == (0.289, 0.174)
    assert T.QRFM_RATES['manuf_tcu_wholesale'] == (0.242, 0.104)
    assert T.QRFM_RATES['retail'] == (0.253, 0.065)
    assert T.QRFM_RATES['office_services'] == (0.068, 0.009)
    assert T.QRFM_RATES['households'] == (0.099, 0.038)
    assert T.QRFM_FRICTION_PER_MIN == {'single_unit': 0.10, 'combination': 0.03}


def test_lodes_columns_go_to_the_right_group():
    wac = pd.DataFrame([{'CNS04': 10, 'CNS05': 20, 'CNS07': 30, 'CNS08': 5, 'CNS09': 1,
                         'CNS15': 100}])
    g = T.sector_groups(wac).iloc[0]
    assert g['agr_min_constr'] == 10          # construction
    assert g['manuf_tcu_wholesale'] == 26     # manufacturing + transport + information
    assert g['retail'] == 30
    assert g['office_services'] == 100        # education


def test_trip_ends_are_rate_times_units():
    units = pd.DataFrame([{'retail': 100, 'office_services': 1000, 'households': 200}])
    e = T.trip_ends(units).iloc[0]
    assert e['single_unit'] == pytest.approx(100 * 0.253 + 1000 * 0.068 + 200 * 0.099)
    assert e['combination'] == pytest.approx(100 * 0.065 + 1000 * 0.009 + 200 * 0.038)


def test_friction_per_minute_becomes_per_km():
    # 0.10/min at 40 km/h and circuity 1.25: 1 straight km = 1.875 min
    assert T.beta_per_km(0.10, 40.0, 1.25) == pytest.approx(0.1875)


def test_settings_defaults_and_bad_through_share():
    s = T.settings({})
    assert s['through_share'] == T.DEFAULT_THROUGH_SHARE
    assert s['persons_per_household'] == 2.5
    with pytest.raises(ValueError):
        T.settings({'freight': {'trucks': {'through_share': {'combination': 1.0}}}})


# ── Gravity ──────────────────────────────────────────────────────────────

def test_gravity_matrix_keeps_trip_ends_and_prefers_near_zones():
    xy = np.array([[0, 0], [1000, 0], [20000, 0]], dtype=float)
    ends = np.array([100.0, 100.0, 200.0])
    p = T.gravity_matrix(ends, xy, beta_km=0.2)
    assert p.sum() == pytest.approx(1.0)
    assert p.sum(axis=1) == pytest.approx(ends / ends.sum(), rel=1e-3)
    assert p.sum(axis=0) == pytest.approx(ends / ends.sum(), rel=1e-3)
    assert p[0, 1] > p[0, 2]


# ── Stations ─────────────────────────────────────────────────────────────

def _station(i, direction, x, y, cls='primary', su=None, co=None, car=None, volume=0.0):
    return Station(station_id=f's{i}', link_id=f'l{i}', direction=direction, x=x, y=y,
                   road_class=cls, name=None, capacity=1000.0, hpms_car_aadt=car,
                   hpms_single_unit=su, hpms_combination=co, volume=volume)


def test_unmatched_station_gets_the_class_share_of_matched_ones():
    st = [_station(0, INBOUND, 0, 0, su=100, co=100, car=1800, volume=1800),
          _station(1, INBOUND, 0, 0, volume=900)]
    t, info = T.station_trucks(st)
    assert t[0].tolist() == [100, 100]
    # 10% trucks, half single-unit: 900 cars -> 100 trucks
    assert t[1].sum() == pytest.approx(100.0)
    assert t[1, 0] == pytest.approx(50.0)
    assert info['n_matched'] == 1 and info['n_estimated'] == 1


def test_class_with_no_matched_station_gets_the_national_share():
    from models.freight.truck_share import national_truck_share
    st = [_station(0, INBOUND, 0, 0, cls='motorway', su=500, co=1500, car=8000, volume=8000),
          _station(1, INBOUND, 0, 0, cls='tertiary', volume=1000)]
    t, _ = T.station_trucks(st)
    share = national_truck_share(5, True).total           # tertiary -> F_SYSTEM 5, rural
    assert t[1].sum() == pytest.approx(1000 * share / (1 - share))
    assert t[1].sum() < 1000 * 0.2 / 0.8                  # not the motorway's 20%


def test_aadt_only_segments_are_kept_when_asked():
    import models.freight.hpms_match as hm
    feats = [{'geometry': {'paths': [[[0.0, 0.0], [0.01, 0.0]]]},
              'attributes': {'AADT': 5000, 'AADT_SINGLE_UNIT': 0, 'AADT_COMBINATION': 0,
                             'F_SYSTEM': 4}},
             {'geometry': {'paths': [[[0.0, 0.1], [0.01, 0.1]]]},
              'attributes': {'AADT': 8000, 'AADT_SINGLE_UNIT': 300, 'AADT_COMBINATION': 100,
                             'F_SYSTEM': 4}}]
    assert len(hm.parse_segments(feats, _Conv())) == 1
    segs = hm.parse_segments(feats, _Conv(), require_truck=False)
    assert len(segs) == 2
    from models.external.stations import truck_share_by_f_system
    share, su_frac = truck_share_by_f_system(segs)[4]
    assert share == pytest.approx(400 / 8000)
    assert su_frac == pytest.approx(0.75)


def test_through_pairs_need_opposite_sides():
    entry = np.array([[-10000.0, 0.0]])
    exits = np.array([[10000.0, 0.0], [-10000.0, 2000.0]])
    ok = T.through_pairs(entry, exits, centre=(0.0, 0.0))
    assert ok.tolist() == [[True, False]]


def test_station_tiles_cover_every_station():
    conv = _Conv()
    st = [_station(i, INBOUND, x, 0) for i, x in enumerate((0.0, 5000.0, 100000.0))]
    tiles = station_tiles(st, conv, tile_km=15.0, pad_km=1.0)
    assert len(tiles) == 2
    for s in st:
        lat, lon = conv.utm_to_latlon(s.x, s.y)
        assert any(t[0] <= lon <= t[2] and t[1] <= lat <= t[3] for t in tiles)


# ── Trips ────────────────────────────────────────────────────────────────

def _zones():
    # Two block groups (12 digits), two blocks each, around (0, 0).
    blocks = pd.DataFrame({
        'geoid': ['270010001001000', '270010001001001', '270010001002000', '270010001002001'],
        'lat': [0.0, 0.01, 0.05, 0.06], 'lon': [0.0, 0.0, 0.05, 0.05],
        'single_unit': [400.0, 600.0, 500.0, 500.0], 'combination': [100.0, 100.0, 0.0, 200.0]})
    return T.build_zones(blocks, _Conv(), 12)


def _stations():
    return [_station(0, INBOUND, -50000, 0, su=1000, co=2000, car=7000),
            _station(1, OUTBOUND, -50000, 0, su=1000, co=2000, car=7000),
            _station(2, INBOUND, 50000, 0, su=1000, co=2000, car=7000),
            _station(3, OUTBOUND, 50000, 0, su=1000, co=2000, car=7000)]


def test_trip_counts_follow_stations_and_qrfm():
    cfg = {'plan_generation': {'scaling_factor': 1.0}}
    trips, info = T.generate_truck_trips(cfg, _stations(), _zones(), _Conv(),
                                         np.random.default_rng(1))
    su = info['by_class']['single_unit']['unscaled']
    # 2,000 single-unit trucks enter, 10% pass through
    assert su[CLASS_EXTERNAL_TO_INTERNAL] == 1800
    assert su[CLASS_INTERNAL_TO_EXTERNAL] == 1800
    assert su[CLASS_THROUGH] == 200
    # QRFM ends 2,000 minus the 1,800 that enter and stop
    assert su[T.CLASS_INTERNAL] == 200
    co = info['by_class']['combination']['unscaled']
    assert co[CLASS_THROUGH] == 1200                  # 30% of 4,000
    assert co[T.CLASS_INTERNAL] == 0                  # 400 ends < 2,800 E-I: never negative
    n = {(t.vehicle_class, t.trip_class): 0 for t in trips}
    for t in trips:
        n[(t.vehicle_class, t.trip_class)] += 1
    assert n[('single_unit', T.CLASS_INTERNAL)] == 200
    assert n[('combination', CLASS_THROUGH)] == 1200


def test_through_trucks_use_through_roads_only():
    st = _stations() + [_station(4, INBOUND, 0, -50000, cls='tertiary', su=500, co=500, car=4000),
                        _station(5, OUTBOUND, 0, 50000, cls='tertiary', su=500, co=500, car=4000)]
    cfg = {'plan_generation': {'scaling_factor': 1.0}}
    trips, info = T.generate_truck_trips(cfg, st, _zones(), _Conv(), np.random.default_rng(4))
    co = info['by_class']['combination']['unscaled']
    assert co[CLASS_THROUGH] == 1200                  # 30% of the 4,000 on primary roads only
    assert co[CLASS_EXTERNAL_TO_INTERNAL] == 4500 - 1200
    for t in trips:
        if t.trip_class == CLASS_THROUGH:
            assert t.origin_link not in ('l4', 'l5') and t.dest_link not in ('l4', 'l5')
    # the tertiary station sends all its trucks in as stop trips
    assert any(t.origin_link == 'l4' for t in trips if t.trip_class == CLASS_EXTERNAL_TO_INTERNAL)


def test_departures_follow_the_measured_truck_profiles():
    assert len(T.TRUCK_PROFILES['single_unit']) == 24
    rng = np.random.default_rng(5)
    t = T.sample_departures(T.TRUCK_PROFILES['combination'], rng, 20000)
    night = np.mean(t < 4 * 3600)
    assert night == pytest.approx(sum(T.TRUCK_PROFILES['combination'][:4]), abs=0.01)   # ~6.9%
    with pytest.raises(ValueError):
        T.settings({'freight': {'trucks': {'departure_profile': {'single_unit': [1.0] * 23}}}})


def test_scaling_factor_scales_every_class():
    cfg = {'plan_generation': {'scaling_factor': 0.1}}
    trips, _ = T.generate_truck_trips(cfg, _stations(), _zones(), _Conv(),
                                      np.random.default_rng(2))
    full, _ = T.generate_truck_trips({'plan_generation': {'scaling_factor': 1.0}}, _stations(),
                                     _zones(), _Conv(), np.random.default_rng(2))
    # eight counts (4 trip classes x 2 vehicle classes), each rounded by at most 1
    assert len(trips) == pytest.approx(0.1 * len(full), abs=8)


def test_boundary_trips_start_or_end_on_the_station_link():
    cfg = {'plan_generation': {'scaling_factor': 1.0}}
    trips, _ = T.generate_truck_trips(cfg, _stations(), _zones(), _Conv(),
                                      np.random.default_rng(3))
    for t in trips:
        if t.trip_class == CLASS_EXTERNAL_TO_INTERNAL:
            assert t.origin_link in ('l0', 'l2') and t.dest_link is None
        elif t.trip_class == CLASS_INTERNAL_TO_EXTERNAL:
            assert t.dest_link in ('l1', 'l3') and t.origin_link is None
        elif t.trip_class == CLASS_THROUGH:
            # entries are inbound stations, exits outbound on the other side
            assert (t.origin_link, t.dest_link) in (('l0', 'l3'), ('l2', 'l1'))
        else:
            assert t.origin_link is None and t.dest_link is None
            assert t.origin_zone[:12] in ('270010001001', '270010001002')


def test_trips_to_plans_pins_the_station_link():
    from models.freight.plans import trips_to_plans
    trip = FreightTrip(CLASS_EXTERNAL_TO_INTERNAL, 1.0, 2.0, 1.1, 2.1, 3600.0,
                       vehicle_class='combination', origin_link='l9')
    plan = trips_to_plans([trip], {'freight': {}})[0]
    assert plan.activities[0].link == 'l9'
    assert plan.activities[1].link is None


def test_unknown_freight_model_is_rejected():
    from models.freight.plans import generate_freight_plans
    with pytest.raises(ValueError):
        generate_freight_plans({'freight': {'enabled': True, 'model': 'magic'}}, network_path='x')


# ── Internal level from HPMS (item 53) ──────────────────────────────────

def _row(route, b, e, aadt, su=0, co=0, f=3):
    return {'Route_ID': route, 'Begin_Point': b, 'End_Point': e, 'AADT': aadt,
            'AADT_SINGLE_UNIT': su, 'AADT_COMBINATION': co, 'F_SYSTEM': f}


def test_hpms_repeated_ranges_count_once():
    """The HPMS view repeats a milepoint range once per data item (3.00x on
    Dane County and on the 15 Twin Cities counties)."""
    from models.freight.hpms_region import KM_PER_MILE, dedup_ranges
    rows = [_row('A', 0.0, 1.0, 1000, 50, 50)] * 3 + [_row('A', 0.5, 2.0, 2000, 0, 0)]
    r = dedup_ranges(rows)
    assert r['km'].sum() == pytest.approx(2.0 * KM_PER_MILE)
    # 0-0.5: the 1,000 row; 0.5-1.0: the 2,000 row, with the trucks of the
    # copy that reports them; 1.0-2.0: the 2,000 row, no trucks
    vkm = (r['aadt'] * r['km']).sum() / KM_PER_MILE
    assert vkm == pytest.approx(0.5 * 1000 + 0.5 * 2000 + 1.0 * 2000)
    assert (r['single_unit'] * r['km']).sum() / KM_PER_MILE == pytest.approx(1.0 * 50)


def test_hpms_missing_truck_aadt_gets_the_share_of_its_f_system():
    from models.freight.hpms_region import dedup_ranges, region_truck_km
    rows = [_row('A', 0.0, 1.0, 1000, 60, 40, f=4),        # 10% trucks, 60% single-unit
            _row('B', 0.0, 3.0, 2000, 0, 0, f=4)]          # no truck AADT
    out = region_truck_km(dedup_ranges(rows))
    km = 1.609344
    assert out['single_unit'] == pytest.approx((60 + 3 * 2000 * 0.06) * km, rel=1e-3)
    assert out['combination'] == pytest.approx((40 + 3 * 2000 * 0.04) * km, rel=1e-3)
    # region_truck_km rounds every total to whole km (60 x 1.609 = 96.6 -> 97)
    assert out['reported_single_unit'] == pytest.approx(60 * km, abs=0.5)


def test_internal_trucks_fill_the_hpms_truck_km():
    """With the HPMS level, boundary + through + internal planned km = the
    region truck-km; QRFM gives only the pattern."""
    cfg = {'plan_generation': {'scaling_factor': 1.0}}
    zones, conv = _zones(), _Conv()
    base, _ = T.generate_truck_trips(cfg, _stations(), zones, conv, np.random.default_rng(6))
    boundary = {v: T._trip_km([t for t in base if t.vehicle_class == v and t.trip_class != T.CLASS_INTERNAL],
                              conv, 1.25) for v in T.VEHICLE_CLASSES}
    target = {'single_unit': boundary['single_unit'] + 2000.0, 'combination': 0.5 * boundary['combination']}
    trips, info = T.generate_truck_trips(cfg, _stations(), zones, conv, np.random.default_rng(6), target)
    su = info['by_class']['single_unit']['level']
    assert su['internal_km'] == pytest.approx(2000.0, rel=0.05)
    n_su = sum(1 for t in trips if t.vehicle_class == 'single_unit' and t.trip_class == T.CLASS_INTERNAL)
    assert n_su == pytest.approx(2000.0 / su['internal_mean_km'], abs=1)
    # boundary km above the region total: no internal combination trucks, never negative
    assert info['by_class']['combination']['trips'][T.CLASS_INTERNAL] == 0
    assert info['internal_level'] == 'hpms'


def test_internal_level_setting_is_checked():
    assert T.settings({})['internal_level'] == 'hpms'
    with pytest.raises(ValueError):
        T.settings({'freight': {'trucks': {'internal_level': 'guess'}}})

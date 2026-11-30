# SPDX-License-Identifier: GPL-3.0-or-later
"""Where a work-related stop goes: a job block or a home block.

A work-related stop (TBI "Work related", NHTS WHYTO 4/5) is a stop made for
the job at a place that is not the usual workplace: a meeting at another
company, a delivery, a worksite, a customer's home. Measured on TBI 2023
(Twin Cities): 955k driver trips and 15.7 M veh-km per weekday, 15% of the
household driver VMT, or 8.0 veh-km per LODES job. This is the same size as
the light commercial vehicle rate of the SANDAG 2022 Commercial Vehicle
Survey (8.0 veh-km per job), which counts employees' private cars used for
business. So these trips are the light commercial traffic of the residents,
and they must come from the household survey, not from a second stream.

OSM has no POI category for "a place where somebody works", so the
candidates are the LODES census blocks: each work block with weight =
jobs, each home block with weight = home_weight x residents. The stop is
then put at a survey stop-to-stop distance (models/stop_distance.py) and
the block inside the ring is drawn by weight.

Config:
    plan_generation.work_related_stops: false (default) | true
    poi_assignment.work_related_home_weight: weight of one resident relative
        to one job (default DEFAULT_HOME_WEIGHT)
"""

from typing import Dict, List

from data_sources.base_survey_trip import BaseSurveyTrip

ACTIVITY = BaseSurveyTrip.ACT_WORK_RELATED

#: Weight of one resident relative to one job. Fitted (maximum likelihood,
#: P(block group) ~ jobs + w x residents) on the TBI 2023 work-related stops
#: that do not start at home: w = 0.395 (all work-related stops: 0.33). Homes
#: then hold 43% of the candidate weight; SANDAG 2022 also finds homes and
#: offices the most common commercial stop places.
DEFAULT_HOME_WEIGHT = 0.4


#: Duration limits used when duration_constraints.activity_durations has no
#: WorkRelated entry (configs written before the type existed). Without an
#: entry the duration sampler fails, and every plan with the stop is drawn
#: again until a chain without it comes up (measured on TC: 3.6k stops in
#: place of ~150k). TBI/NHTS durations: mean 164 min, morning stops longer
#: (worksite days), so the limits follow Work; trimmed before Work.
DEFAULT_DURATION_CONSTRAINTS = {
    'min_minutes': 5,
    'max_minutes': 600,
    'trim_priority': 2,
    'blend_weight': 0,
}


def ensure_duration_defaults(config: Dict) -> Dict:
    """Add the WorkRelated duration limits to a config that has none."""
    dc = config.setdefault('duration_constraints', {})
    ad = dc.setdefault('activity_durations', {})
    if ACTIVITY not in ad:
        ad[ACTIVITY] = dict(DEFAULT_DURATION_CONSTRAINTS)
    return config


def enabled(config: Dict) -> bool:
    return bool(config.get('plan_generation', {}).get('work_related_stops', False))


def home_weight(config: Dict) -> float:
    return float(config.get('poi_assignment', {}).get('work_related_home_weight',
                                                       DEFAULT_HOME_WEIGHT))


def build_work_related_candidates(work_locs: Dict, home_locs: Dict,
                                  home_w: float) -> List[Dict]:
    """POI-like dicts {'lat', 'lon', 'weight', 'block', 'kind'} for WorkRelated."""
    out: List[Dict] = []
    for geoid, rec in (work_locs or {}).items():
        jobs = float(rec.get('n_employees') or 0)
        if jobs > 0 and rec.get('lat') is not None and rec.get('lon') is not None:
            out.append({'lat': float(rec['lat']), 'lon': float(rec['lon']), 'weight': jobs,
                        'block': str(geoid), 'kind': 'work'})
    if home_w > 0:
        for geoid, rec in (home_locs or {}).items():
            res = float(rec.get('n_employees') or 0) + float(rec.get('non_employees') or 0)
            if res > 0 and rec.get('lat') is not None and rec.get('lon') is not None:
                out.append({'lat': float(rec['lat']), 'lon': float(rec['lon']),
                            'weight': home_w * res, 'block': str(geoid), 'kind': 'home'})
    return out

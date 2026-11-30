# SPDX-License-Identifier: GPL-3.0-or-later
"""Calibrate the work OD matrix to the survey commute distance distribution.

LODES gives the zone of the job, not the trip made on a day. Its commutes are
much longer than the commutes people report: on Twin Cities (15 counties) the
model's work car trips had a routed mean of 35.3 km against 16.7 km in TBI
2023; 15.6% of them were longer than 60 km against 2.7%, and 8.4% were shorter
than 5 km against 30.3% (Census CES-WP-17-34 also finds LODES commutes farther
than ACS). The long work trips fill the morning counts, so the morning ratio
looked right while midday and evening were ~20% low.

This module keeps LODES as the prior (where people live and where the jobs
are) and changes only the distance mix:

1. Put each OD cell into a beeline distance band.
2. Get the weighted share of survey Home->Work trips in each band
   (reported distance / circuity = beeline).
3. Balance the matrix on three margins in turn - band totals, row totals
   (workers per home zone), column totals (jobs per work zone) - until the
   band shares match the survey and the zone totals match the input.

The matrix total and every zone total stay the same. Cells that are zero stay
zero.

Config (od_matrix.distance_calibration):
    enabled:      false (default) | true
    bands_km:     beeline band edges, default [0, 2, 5, 10, 15, 20, 30, 40, 60]
                  (the last band is open)
    circuity:     reported / beeline distance, default = poi_assignment.survey_circuity
                  or 1.25
    intrazonal_factor: intrazonal distance = factor * sqrt(zone area), default 0.5
    max_survey_km: survey trips longer than this (reported) are dropped, default 200
    max_iterations: default 100
    tolerance:    largest band-share error (absolute) to stop, default 0.002
"""

import logging
from typing import Dict, Iterable, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from data_sources.base_survey_trip import BaseSurveyTrip as B
from utils.od_diagnostics import cosine_corrected_km

logger = logging.getLogger(__name__)

DEFAULT_BANDS_KM = (0.0, 2.0, 5.0, 10.0, 15.0, 20.0, 30.0, 40.0, 60.0)
MIN_SURVEY_TRIPS = 100
KM_PER_MILE = 1.609344


def _band_labels(edges: Sequence[float]) -> list:
    labels = []
    for i, lo in enumerate(edges):
        hi = edges[i + 1] if i + 1 < len(edges) else None
        labels.append(f"{lo:g}-{hi:g}" if hi is not None else f"{lo:g}+")
    return labels


def survey_band_shares(survey_df: pd.DataFrame, edges: Sequence[float],
                       circuity: float, max_survey_km: float = 200.0
                       ) -> Tuple[Optional[np.ndarray], int]:
    """Weighted share of survey Home->Work trips per beeline band.

    Returns (shares, n_trips); shares is None when the survey has too few
    usable trips.
    """
    need = {B.ORIGIN_PURPOSE, B.DESTINATION_PURPOSE, B.DISTANCE}
    if survey_df is None or survey_df.empty or not need.issubset(survey_df.columns):
        return None, 0
    df = survey_df
    rep_km = pd.to_numeric(df[B.DISTANCE], errors='coerce') * KM_PER_MILE
    if B.TRIP_WEIGHT in df.columns:
        w = pd.to_numeric(df[B.TRIP_WEIGHT], errors='coerce').fillna(0.0)
    else:
        w = pd.Series(1.0, index=df.index)
    keep = ((df[B.ORIGIN_PURPOSE] == B.ACT_HOME) & (df[B.DESTINATION_PURPOSE] == B.ACT_WORK)
            & rep_km.notna() & (rep_km > 0) & (rep_km <= max_survey_km) & (w > 0))
    n = int(keep.sum())
    if n < MIN_SURVEY_TRIPS:
        return None, n
    km = (rep_km[keep] / circuity).to_numpy()
    band = np.searchsorted(np.asarray(edges[1:]), km, side='right')
    shares = np.bincount(band, weights=w[keep].to_numpy(), minlength=len(edges))
    return shares / shares.sum(), n


def blended_band_shares(per_source: Dict[str, pd.DataFrame], weights: Dict[str, float],
                        edges: Sequence[float], circuity: float,
                        max_survey_km: float = 200.0) -> Tuple[Optional[np.ndarray], Dict]:
    """Blend the band shares of several surveys by their weights.

    A source without usable Home->Work distances is left out and the other
    weights are normalised again.
    """
    acc = np.zeros(len(edges))
    wsum = 0.0
    info = {}
    for name, df in per_source.items():
        wt = float(weights.get(name, 0.0))
        if wt <= 0:
            continue
        shares, n = survey_band_shares(df, edges, circuity, max_survey_km)
        info[name] = {"weight": wt, "home_work_trips": n, "used": shares is not None}
        if shares is None:
            continue
        acc += wt * shares
        wsum += wt
    if wsum <= 0:
        return None, info
    return acc / wsum, info


def zone_distance_km(rows: Iterable[str], cols: Iterable[str],
                     home_coords: Dict[str, Tuple[float, float]],
                     work_coords: Dict[str, Tuple[float, float]],
                     zone_sqrt_area: Optional[Dict[str, float]] = None,
                     intrazonal_factor: float = 0.5) -> np.ndarray:
    """Beeline km between home-zone and work-zone centroids.

    Same-zone cells get intrazonal_factor * sqrt(zone area), as in the gravity
    model; the centroid distance there is an artefact of two block tables.
    """
    rows, cols = list(rows), list(cols)
    hc = np.array([home_coords[z] for z in rows], dtype=float)
    wc = np.array([work_coords[z] for z in cols], dtype=float)
    d = cosine_corrected_km(hc, wc)
    if zone_sqrt_area:
        col_pos = {z: j for j, z in enumerate(cols)}
        for i, z in enumerate(rows):
            j = col_pos.get(z)
            if j is not None and z in zone_sqrt_area:
                d[i, j] = max(d[i, j], intrazonal_factor * zone_sqrt_area[z])
    return d


def balance_to_bands(m: np.ndarray, band: np.ndarray, target_shares: np.ndarray,
                     max_iterations: int = 100, tolerance: float = 0.002
                     ) -> Tuple[np.ndarray, Dict]:
    """Three-margin IPF: band totals, row totals, column totals.

    Args:
        m: (n, k) non-negative matrix (the prior).
        band: (n, k) int band index per cell.
        target_shares: (n_bands,) shares that sum to 1.

    Returns:
        (balanced matrix, info). Row and column totals equal those of m after
        the last step; band shares are within `tolerance` when converged.
    """
    m0 = np.asarray(m, dtype=float)
    out = m0.copy()
    total = m0.sum()
    row_t = m0.sum(axis=1)
    col_t = m0.sum(axis=0)
    nb = len(target_shares)
    target = np.asarray(target_shares, dtype=float) * total

    # A band with a target but no prior cells cannot be filled; give its share
    # to the others so the iteration can converge.
    prior_band = np.bincount(band.ravel(), weights=m0.ravel(), minlength=nb)
    empty = (prior_band <= 0) & (target > 0)
    if empty.any():
        logger.warning("  Distance calibration: bands %s have no LODES cells; their survey "
                       "share is spread over the other bands", np.flatnonzero(empty).tolist())
        target[empty] = 0.0
        target *= total / target.sum()

    err = np.inf
    it = 0
    for it in range(1, max_iterations + 1):
        cur = np.bincount(band.ravel(), weights=out.ravel(), minlength=nb)
        f = np.divide(target, cur, out=np.ones(nb), where=cur > 0)
        out *= f[band]
        r = out.sum(axis=1)
        out *= np.divide(row_t, r, out=np.zeros_like(r), where=r > 0)[:, None]
        c = out.sum(axis=0)
        out *= np.divide(col_t, c, out=np.zeros_like(c), where=c > 0)[None, :]
        cur = np.bincount(band.ravel(), weights=out.ravel(), minlength=nb)
        err = float(np.abs(cur / total - target / total).max())
        if err < tolerance:
            break
    row_err = float(np.abs(out.sum(axis=1) - row_t).max())
    return out, {"iterations": it, "max_band_share_error": round(err, 5),
                 "converged": bool(err < tolerance),
                 "max_row_total_error": round(row_err, 4)}


def calibrate_od_distance(matrix: pd.DataFrame,
                          home_coords: Dict[str, Tuple[float, float]],
                          work_coords: Dict[str, Tuple[float, float]],
                          target_shares: np.ndarray,
                          edges: Sequence[float] = DEFAULT_BANDS_KM,
                          zone_sqrt_area: Optional[Dict[str, float]] = None,
                          intrazonal_factor: float = 0.5,
                          max_iterations: int = 100,
                          tolerance: float = 0.002) -> Tuple[pd.DataFrame, Dict]:
    """Return the matrix balanced to the survey band shares, and a diagnostics block.

    Rows or columns without coordinates are kept unchanged and are not counted
    in the band shares.
    """
    rows = [z for z in matrix.index if z in home_coords]
    cols = [z for z in matrix.columns if z in work_coords]
    sub = matrix.loc[rows, cols].to_numpy(dtype=float)
    dist = zone_distance_km(rows, cols, home_coords, work_coords,
                            zone_sqrt_area, intrazonal_factor)
    band = np.searchsorted(np.asarray(edges[1:]), dist, side='right')

    nb = len(edges)
    total = sub.sum()
    before = np.bincount(band.ravel(), weights=sub.ravel(), minlength=nb) / total
    mean_before = float((sub * dist).sum() / total)

    bal, info = balance_to_bands(sub, band, target_shares, max_iterations, tolerance)

    after = np.bincount(band.ravel(), weights=bal.ravel(), minlength=nb) / total
    mean_after = float((bal * dist).sum() / total)

    out = matrix.astype(float).copy()
    out.loc[rows, cols] = bal

    labels = _band_labels(edges)
    diag = {
        "applied": True,
        "bands_km_beeline": labels,
        "lodes_share": {l: round(float(v), 4) for l, v in zip(labels, before)},
        "survey_share": {l: round(float(v), 4) for l, v in zip(labels, target_shares)},
        "calibrated_share": {l: round(float(v), 4) for l, v in zip(labels, after)},
        "mean_beeline_km_before": round(mean_before, 2),
        "mean_beeline_km_after": round(mean_after, 2),
        "total_trips": round(float(total), 1),
        **info,
    }
    logger.info("  Work OD distance calibration: mean beeline %.1f -> %.1f km "
                "(%d iterations, band error %.4f)", mean_before, mean_after,
                info["iterations"], info["max_band_share_error"])
    for l, b, s, a in zip(labels, before, target_shares, after):
        logger.info("    %-7s km  LODES %5.1f%%  survey %5.1f%%  calibrated %5.1f%%",
                    l, b * 100, s * 100, a * 100)
    if not info["converged"]:
        logger.warning("  Distance calibration did not converge (band error %.4f)",
                       info["max_band_share_error"])
    return out, diag

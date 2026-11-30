# SPDX-License-Identifier: GPL-3.0-or-later
"""Entry station by route: free-flow network times and a balanced logit (item 55).

An option only (``external.station_choice = 'route'``); the default is
'bearing'. Rejected as the default on 2026-11-30: in the Twin Cities 5% A/B
two of the three near-boundary stations got worse (009110 1.31 -> 1.56,
000204 1.29 -> 1.45).

Measured 2026-11-30 on the Twin Cities: with the station drawn by bearing
only, the inside distance of an external tour did not depend on the road
class of its station (share of tours that end more than 50 km inside:
motorway/trunk 0.22, primary 0.20, secondary 0.19, tertiary 0.22). Long tours
that came in on country roads joined the trunk roads near the boundary
(count links there 1.31-1.68) and the motorways near the boundary were low
(0.79).

Here the tours are drawn as before (station by bearing, inside end around
it), and then they exchange stations: each tour gets a station by a logit on
the travel time to its inside end: outside (beeline x circuity at the
outside speed) plus inside (free-flow network time from the station to the
end). Shadow prices per station keep the crossings per station equal to
their targets (the HPMS station volumes). The inside ends and the trip
lengths stay; only the sorting of the tours between the stations changes.
"""

import logging
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, Sequence, Tuple

import numpy as np

logger = logging.getLogger(__name__)

#: Logit scale per minute of travel time for the entry station. An
#: assumption (model_state.md A15): a station 1 minute slower has 1/e the
#: odds, so a driver takes nearly the fastest entry. The shadow prices keep
#: the station volumes; theta sets only how strongly the tours sort by time.
#: Measured 2026-11-30 (plans, TC): 0.1 left the tours spread over many
#: stations (inside km +67%); 1.0 sorts them (country-road entries median
#: 11 km inside, motorway 24 km).
DEFAULT_ROUTE_THETA_PER_MIN = 1.0

#: Time used for a point that the network cannot reach from a station.
UNREACHABLE_MIN = 600.0


def _read_car_network(network_path: Path):
    """Node ids and xy, car links (from, to, minutes), link id -> (from, to, km/h)."""
    node_ids, node_xy = [], []
    frm, to, minutes = [], [], []
    link_nodes: Dict[str, Tuple[str, str, float]] = {}
    for _, el in ET.iterparse(network_path, events=('end',)):
        if el.tag == 'node':
            node_ids.append(el.get('id'))
            node_xy.append((float(el.get('x')), float(el.get('y'))))
        elif el.tag == 'link':
            if 'car' in (el.get('modes') or ''):
                a, b = el.get('from'), el.get('to')
                link_nodes[el.get('id')] = (a, b, float(el.get('freespeed')) * 3.6)
                frm.append(a)
                to.append(b)
                minutes.append(float(el.get('length')) / max(float(el.get('freespeed')), 0.1) / 60.0)
            el.clear()
    return node_ids, np.array(node_xy, float), frm, to, np.array(minutes, float), link_nodes


def station_point_times(network_path: Path, station_links: Sequence[str], points_xy: np.ndarray,
                        chunk: int = 16) -> Tuple[np.ndarray, np.ndarray]:
    """Free-flow minutes from the head node of each station link to each point,
    and the free speed (km/h) of each station link.

    A point is snapped to the nearest node with a car link. Returns
    (float32 array [stations, points], speeds [stations]).
    """
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import dijkstra
    from scipy.spatial import cKDTree

    node_ids, node_xy, frm, to, minutes, link_nodes = _read_car_network(Path(network_path))
    index = {n: i for i, n in enumerate(node_ids)}
    a = np.array([index[n] for n in frm])
    b = np.array([index[n] for n in to])
    n = len(node_ids)
    # Parallel links: keep the fastest (csr_matrix would add them).
    order = np.lexsort((minutes, b, a))
    a, b, w = a[order], b[order], minutes[order]
    first = np.ones(len(a), bool)
    first[1:] = (a[1:] != a[:-1]) | (b[1:] != b[:-1])
    graph = csr_matrix((np.maximum(w[first], 1e-6), (a[first], b[first])), shape=(n, n))

    car_nodes = np.unique(np.concatenate([a, b]))
    tree = cKDTree(node_xy[car_nodes])
    _, k = tree.query(points_xy)
    pnode = car_nodes[k]
    uniq, inv = np.unique(pnode, return_inverse=True)

    src = np.array([index[link_nodes[l][1]] for l in station_links])
    out = np.empty((len(src), len(points_xy)), np.float32)
    for c in range(0, len(src), chunk):
        d = dijkstra(graph, directed=True, indices=src[c:c + chunk])[:, uniq]
        d[~np.isfinite(d)] = UNREACHABLE_MIN
        out[c:c + chunk] = d[:, inv].astype(np.float32)
    logger.info(f"  Route times: {len(src)} stations x {len(points_xy):,} points "
                f"({len(uniq):,} nodes), median {float(np.median(out)):.1f} min")
    speeds = np.array([link_nodes[l][2] for l in station_links], float)
    return out, speeds


def balanced_logit(cost_min: np.ndarray, target: np.ndarray, theta: float,
                   iterations: int = 200, tol: float = 1e-4) -> Tuple[np.ndarray, Dict]:
    """P(station | tour) = softmax(-theta * cost + log a_s), with a_s so that the
    expected tours per station equal ``target`` (sum(target) = number of tours).

    cost_min: [tours, stations] minutes. Returns (P [tours, stations], info).
    """
    u = -theta * cost_min.astype(np.float64)
    u -= u.max(axis=1, keepdims=True)
    e = np.exp(u)
    tgt = np.asarray(target, float)
    tgt = tgt / max(tgt.sum(), 1e-12) * cost_min.shape[0]
    log_a = np.zeros(cost_min.shape[1])
    err = np.inf
    for it in range(iterations):
        w = e * np.exp(log_a - log_a.max())[None, :]
        p = w / np.maximum(w.sum(axis=1, keepdims=True), 1e-300)
        col = p.sum(axis=0)
        err = float(np.abs(col - tgt).sum() / max(tgt.sum(), 1e-12))
        if err < tol:
            break
        ok = (col > 0) & (tgt > 0)
        log_a[ok] += np.log(tgt[ok] / col[ok])
        log_a[tgt <= 0] = -50.0
    return p, {'iterations': it + 1, 'column_error_share': round(err, 5), 'theta_per_min': theta}

# SPDX-License-Identifier: GPL-3.0-or-later
"""No car traffic on main-road lanes that are closed to cars in OpenStreetMap.

The network conversion keeps the OSM ``highway`` class but not the access
limits of a way. So a reversible express lane, an HOV or bus-only lane, or a
ramp with ``access=no`` became a normal car road, open all day in one fixed
direction. Measured 2026-12-04 (Issue 3): the reversible HOV/bus lane of the
Verrazzano-Narrows Bridge (OSM motor_vehicle=no, psv=designated, HOV 3+ in
the peaks, oneway=reversible) was a 1-lane car motorway with 813 cars stuck
on it, and an outside-traffic station (2,479 outside cars, 245 trucks) was
put on a reversible "HOV Lane" link. New York has 103 such main-road car
links, Washington DC 219 (the reversible I-95/I-395 Express Lanes, see the
count rules R1/R2 of 2026-12-03), Madison 2.

The step removes the car mode from links of the main road classes whose OSM
way is ``oneway=reversible``, ``access=no`` or ``vehicle=no``. Other modes
(bus, pt) stay, so transit routes on these lanes still run. A link whose only
mode is car is not changed (no link is removed, so the network stays
connected and link IDs do not change). Small streets are not changed:
``access=no`` and ``access=private`` streets often have homes on them.

Config::

    "network": {"restricted_lanes": true}          # on
    "network": {"restricted_lanes": false}         # off (default)
    "network": {"restricted_lanes": {"classes": [...], "reasons": [...]}}

The step changes the network only when a link needs a change, so a second call
does not rewrite the file.
"""

import json
import logging
import os
import re
from pathlib import Path
from typing import Dict, Optional

logger = logging.getLogger(__name__)

MARKER_NAME = 'restricted_lanes.json'
DEFAULT_CLASSES = ('motorway', 'motorway_link', 'trunk', 'trunk_link', 'primary', 'primary_link')
#: (OSM attribute, value) pairs that close a way to cars.
DEFAULT_REASONS = (('osm:way:oneway', 'reversible'), ('osm:way:access', 'no'),
                   ('osm:way:vehicle', 'no'))

_MODES_RE = re.compile(r'(\bmodes=")([^"]*)(")')


def _attr(text: str, name: str) -> Optional[str]:
    m = re.search(r'name="' + re.escape(name) + r'"[^>]*>\s*([^<]*?)\s*<', text)
    return m.group(1) if m else None


def settings(value) -> Optional[Dict]:
    """The step's settings from network.restricted_lanes, or None when off."""
    if value is False or value is None:
        return None
    if value is True:
        value = {}
    reasons = value.get('reasons', DEFAULT_REASONS)
    return {'classes': tuple(value.get('classes', DEFAULT_CLASSES)),
            'reasons': tuple(tuple(r) for r in reasons)}


def apply_restricted_lanes(network_path: Path, value=True,
                           marker_path: Optional[Path] = None) -> Dict:
    """Remove the car mode from closed main-road lanes in ``network_path``, in place."""
    cfg = settings(value)
    if cfg is None:
        return {}
    network_path = Path(network_path)
    marker_path = Path(marker_path) if marker_path else network_path.parent / MARKER_NAME
    tmp_path = network_path.with_name(network_path.name + '.tmp')
    changed, by_reason, car_only = 0, {}, 0

    def _flush(block):
        nonlocal changed, car_only
        text = ''.join(block)
        head = block[0]
        mm = _MODES_RE.search(head)
        if mm is None:
            return text
        modes = [m for m in mm.group(2).split(',') if m]
        if 'car' not in modes or _attr(text, 'osm:way:highway') not in cfg['classes']:
            return text
        reason = next((f"{k.split(':')[-1]}={v}" for k, v in cfg['reasons'] if _attr(text, k) == v), None)
        if reason is None:
            return text
        rest = [m for m in modes if m != 'car']
        if not rest:
            car_only += 1
            return text
        block[0] = head[:mm.start(2)] + ','.join(rest) + head[mm.end(2):]
        changed += 1
        by_reason[reason] = by_reason.get(reason, 0) + 1
        return ''.join(block)

    with open(network_path, encoding='utf-8', newline='') as src, \
            open(tmp_path, 'w', encoding='utf-8', newline='') as dst:
        block = None
        for line in src:
            if block is None:
                if '<link ' in line and '/>' not in line and '</link>' not in line:
                    block = [line]
                else:
                    dst.write(line)
            else:
                block.append(line)
                if '</link>' in line:
                    dst.write(_flush(block))
                    block = None
        if block is not None:
            dst.write(''.join(block))
    disconnected = {'car_removed': 0, 'links_removed': 0}
    if changed:
        os.replace(tmp_path, network_path)
        # MATSim stops when the car network has links that cannot be reached
        # or left (New York 2026-12-04: 18 ramps to and from the HOV lanes).
        disconnected = _keep_largest_car_component(network_path)
    else:
        tmp_path.unlink()
    summary = {'classes': list(cfg['classes']), 'reasons': [list(r) for r in cfg['reasons']],
               'links_changed': changed, 'by_reason': by_reason,
               'car_only_links_kept': car_only, 'disconnected': disconnected}
    if changed or not marker_path.exists():
        marker_path.write_text(json.dumps(summary, indent=2))
    logger.info(f"Restricted lanes: car mode removed from {changed:,} main-road links "
                f"{by_reason}; {car_only} car-only links kept; outside the connected car "
                f"network: car removed from {disconnected['car_removed']}, links removed "
                f"{disconnected['links_removed']}")
    return summary


_LINK_HEAD_RE = re.compile(r'<link\b[^>]*\bid="([^"]+)"[^>]*\bfrom="([^"]+)"[^>]*\bto="([^"]+)"')


def _largest_component(edges):
    """Nodes of the largest strongly connected component (iterative Kosaraju)."""
    from collections import Counter, defaultdict
    out_adj, in_adj = defaultdict(list), defaultdict(list)
    for f, t in edges:
        out_adj[f].append(t)
        in_adj[t].append(f)
    nodes = set(out_adj) | set(in_adj)
    order, seen = [], set()
    for s in nodes:
        if s in seen:
            continue
        seen.add(s)
        stack = [(s, iter(out_adj[s]))]
        while stack:
            v, it = stack[-1]
            w = next(it, None)
            if w is None:
                stack.pop()
                order.append(v)
            elif w not in seen:
                seen.add(w)
                stack.append((w, iter(out_adj[w])))
    comp = {}
    for cid, s in enumerate(reversed(order)):
        if s in comp:
            continue
        comp[s] = cid
        stack = [s]
        while stack:
            v = stack.pop()
            for w in in_adj[v]:
                if w not in comp:
                    comp[w] = cid
                    stack.append(w)
    if not comp:
        return set()
    big = Counter(comp.values()).most_common(1)[0][0]
    return {n for n, c in comp.items() if c == big}


def _keep_largest_car_component(network_path: Path) -> Dict[str, int]:
    """Car mode only on the largest strongly connected car network.

    A link outside it loses the car mode; a car-only link outside it is
    removed (the plans are made on the adjusted network, so no activity is on
    it in a normal run).
    """
    car_edges = {}
    with open(network_path, encoding='utf-8') as f:
        for line in f:
            if '<link ' not in line:
                continue
            m = _LINK_HEAD_RE.search(line)
            mm = _MODES_RE.search(line)
            if m and mm and 'car' in mm.group(2).split(','):
                car_edges[m.group(1)] = (m.group(2), m.group(3))
    keep = _largest_component(car_edges.values())
    outside = {lid for lid, (f, t) in car_edges.items() if f not in keep or t not in keep}
    result = {'car_removed': 0, 'links_removed': 0}
    if not outside:
        return result
    tmp_path = network_path.with_name(network_path.name + '.tmp')
    with open(network_path, encoding='utf-8', newline='') as src, \
            open(tmp_path, 'w', encoding='utf-8', newline='') as dst:
        block = None
        for line in src:
            if block is None:
                m = _LINK_HEAD_RE.search(line) if '<link ' in line else None
                if m and m.group(1) in outside:
                    if '/>' in line or '</link>' in line:
                        block = [line]
                    else:
                        block = [line]
                        continue
                else:
                    dst.write(line)
                    continue
            else:
                block.append(line)
                if '</link>' not in line:
                    continue
            head = block[0]
            mm = _MODES_RE.search(head)
            rest = [x for x in mm.group(2).split(',') if x and x != 'car']
            if rest:
                block[0] = head[:mm.start(2)] + ','.join(rest) + head[mm.end(2):]
                dst.write(''.join(block))
                result['car_removed'] += 1
            else:
                result['links_removed'] += 1
            block = None
    os.replace(tmp_path, network_path)
    return result

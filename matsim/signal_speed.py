# SPDX-License-Identifier: GPL-3.0-or-later
"""Signal delay on urban arterials, as a lower free speed.

The MATSim queue model has no traffic signals: a link is driven at its free
speed (the OSM speed limit) up to its capacity. A real urban arterial loses a
large part of its time at signals; the HCM urban street method puts the
average travel speed of a signalled arterial at about 50-70% of its base
free-flow speed. Without that delay the router sends too much traffic over the
arterials and too little over the freeways. Measured on Madison (2026-11-29):
principal arterial count links 1.13-1.22 of the counts (East Washington Avenue
1.95) while the Interstate links were at 0.72-0.87.

The step multiplies the free speed of the links of the given OSM road classes
whose free speed is at most ``max_freespeed_kmh`` (an urban street; rural
highways of the same class have higher limits) by ``factor``. Capacity, lanes
and link IDs do not change. A marker file records the factor; applying the
step to a network that already has the marker does nothing.

Config::

    "network": {"signal_speed_factor": {"factor": 0.7,
                                        "classes": ["primary", "secondary", "tertiary"],
                                        "max_freespeed_kmh": 60}}

Missing or null means off.
"""

import json
import logging
import os
import re
from pathlib import Path
from typing import Dict, Optional

logger = logging.getLogger(__name__)

MARKER_NAME = 'signal_speed_factor.json'
DEFAULT_CLASSES = ('primary', 'secondary', 'tertiary')
DEFAULT_MAX_FREESPEED_KMH = 60.0

_SPEED_RE = re.compile(r'(\bfreespeed=")([^"]+)(")')
_HW_RE = re.compile(r'name="osm:way:highway"[^>]*>\s*([a-z_]+)\s*<')


def settings(value) -> Optional[Dict]:
    """The step's settings from network.signal_speed_factor, or None when off."""
    if not value:
        return None
    if isinstance(value, (int, float)):
        value = {'factor': float(value)}
    factor = float(value.get('factor', 0.7))
    if not 0.0 < factor <= 1.0:
        raise ValueError(f"network.signal_speed_factor.factor must be in (0, 1], got {factor}")
    return {'factor': factor,
            'classes': tuple(value.get('classes', DEFAULT_CLASSES)),
            'max_freespeed_kmh': float(value.get('max_freespeed_kmh', DEFAULT_MAX_FREESPEED_KMH))}


def apply_signal_speed_factor(network_path: Path, value, marker_path: Optional[Path] = None) -> Dict:
    """Lower the free speed of urban arterial links in ``network_path``, in place."""
    cfg = settings(value)
    network_path = Path(network_path)
    marker_path = Path(marker_path) if marker_path else network_path.parent / MARKER_NAME
    if cfg is None:
        return {}
    # Applied already: the marker is written after the network, so a marker
    # newer than the network file means this copy has the factor. A fresh copy
    # of the network (a rerun of the experiment) is newer and gets it again.
    if marker_path.exists() and marker_path.stat().st_mtime >= network_path.stat().st_mtime:
        logger.info(f"Signal speed factor already applied ({marker_path.name}); skipped")
        return json.loads(marker_path.read_text())
    max_ms = cfg['max_freespeed_kmh'] / 3.6
    tmp_path = network_path.with_name(network_path.name + '.tmp')
    n_changed, by_class = 0, {}

    def _flush(block):
        nonlocal n_changed
        text = ''.join(block)
        m = _HW_RE.search(text)
        if not m or m.group(1) not in cfg['classes']:
            return text
        head = block[0]
        sp = _SPEED_RE.search(head)
        if sp is None or float(sp.group(2)) > max_ms + 1e-6:
            return text
        new = float(sp.group(2)) * cfg['factor']
        block[0] = head[:sp.start(2)] + f"{new:.4f}" + head[sp.end(2):]
        n_changed += 1
        by_class[m.group(1)] = by_class.get(m.group(1), 0) + 1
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
    os.replace(tmp_path, network_path)
    summary = {**cfg, 'classes': list(cfg['classes']), 'links_changed': n_changed, 'by_class': by_class}
    marker_path.write_text(json.dumps(summary, indent=2))
    logger.info(f"Signal speed factor {cfg['factor']}: {n_changed:,} urban arterial links "
                f"(<= {cfg['max_freespeed_kmh']:.0f} km/h) {by_class}")
    return summary

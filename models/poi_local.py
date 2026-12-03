# SPDX-License-Identifier: GPL-3.0-or-later
"""POIs from the local OSM extract, with no public Overpass server.

The road network already needs the Geofabrik extract of each state
(``matsim.osm_downloader``, cached in ``data/osm_cache``). The POIs are in the
same file, so they are read from it:

1. ``osmium tags-filter`` keeps the nodes and ways with a POI tag (one run per
   state file and tag set; the result is cached next to the extract).
2. ``osmium export`` writes them as GeoJSON lines with their OSM type and id.
3. A way gets the centre of its geometry (Overpass ``out center`` gives the
   centre of its box). Only the elements inside the Census county polygon
   are kept.

Colorado: 9 s for the whole state, against hours when the public Overpass
servers are full (2026-12-01: "request queue is full", rate limit 2 queries
per client, and the only second mirror did not answer). The same path works
for every US region, because every region has a Geofabrik state extract.
Overpass stays as the fallback when this path fails.
"""

import hashlib
import json
import shutil
import subprocess
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Tuple

from utils.logger import setup_logger

logger = setup_logger(__name__)


def osmium_available() -> bool:
    return shutil.which('osmium') is not None


def tag_filter_expressions(activity_tags: Dict[str, Dict[str, List[str]]]) -> List[str]:
    """``nw/key=v1,v2`` for every key of the activity tag map (nodes and ways,
    as in the Overpass queries)."""
    by_key: Dict[str, set] = {}
    for tag_map in activity_tags.values():
        for key, values in tag_map.items():
            by_key.setdefault(key, set()).update(values)
    return [f"nw/{k}={','.join(sorted(v))}" for k, v in sorted(by_key.items())]


def filtered_poi_file(state_pbf: Path, expressions: List[str]) -> Path:
    """The state extract reduced to POI elements; made once per extract and tag set."""
    stat = state_pbf.stat()
    key = hashlib.sha1(json.dumps([expressions, stat.st_size, int(stat.st_mtime)]).encode()).hexdigest()[:10]
    out = state_pbf.with_name(state_pbf.name.replace('.osm.pbf', '') + f'.pois_{key}.osm.pbf')
    if out.exists() and out.stat().st_size > 0:
        return out
    tmp = out.with_suffix('.tmp.pbf')
    cmd = ['osmium', 'tags-filter', '--overwrite', '-o', str(tmp), str(state_pbf)] + expressions
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    tmp.replace(out)
    for old in state_pbf.parent.glob(state_pbf.name.replace('.osm.pbf', '') + '.pois_*.osm.pbf'):
        if old != out:
            old.unlink(missing_ok=True)
    logger.info(f"  Local POI file: {out.name} ({out.stat().st_size / 1e6:.1f} MB)")
    return out


def iter_poi_elements(poi_pbf: Path) -> Iterator[Tuple[str, str, dict, float, float]]:
    """(osm type, osm id, tags, lat, lon) of every node and way in the file."""
    from shapely.geometry import shape
    cmd = ['osmium', 'export', '-f', 'geojsonseq', '-x', 'print_record_separator=false',
           '-a', 'type,id', '-o', '-', str(poi_pbf)]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        for line in proc.stdout:
            line = line.strip().lstrip('\x1e')
            if not line:
                continue
            feat = json.loads(line)
            props = feat.get('properties') or {}
            otype = props.pop('@type', None)
            oid = props.pop('@id', None)
            if otype not in ('node', 'way') or oid is None or not feat.get('geometry'):
                continue
            geom = shape(feat['geometry'])
            if geom.is_empty:
                continue
            c = geom if geom.geom_type == 'Point' else geom.centroid
            yield otype, str(oid), props, c.y, c.x
    finally:
        proc.stdout.close()
        rc = proc.wait()
        err = proc.stderr.read()
        proc.stderr.close()
        if rc != 0:
            raise RuntimeError(f"osmium export failed ({rc}): {err[:300]}")


def state_extract(state_name: str) -> Path:
    """The cached Geofabrik extract of a US state; downloaded when missing."""
    from matsim.osm_downloader import OSMDownloader
    region = f"north-america/us/{state_name.lower().replace(' ', '-')}"
    return OSMDownloader().download_osm_pbf_from_geofabrik(region)


def county_pois(state_name: str, county_geoid: str, data_dir: str,
                activity_tags: Dict[str, Dict[str, List[str]]],
                _cache: Dict = {}) -> List[Tuple[str, dict, float, float]]:
    """POI elements inside one county: [(osm id, tags, lat, lon)].

    Raises when osmium, the extract or the county polygon is missing, so the
    caller can fall back to Overpass.
    """
    from shapely.prepared import prep
    from shapely.geometry import Point
    from utils.region_utils import load_county_polygons

    if not osmium_available():
        raise RuntimeError("osmium-tool is not installed")
    polys = load_county_polygons([county_geoid], data_dir)
    if not polys:
        raise RuntimeError(f"no Census polygon for county {county_geoid}")
    poly = prep(polys[0])
    minx, miny, maxx, maxy = polys[0].bounds

    exprs = tag_filter_expressions(activity_tags)
    ck = (state_name, tuple(exprs))
    if ck not in _cache:
        poi_pbf = filtered_poi_file(state_extract(state_name), exprs)
        _cache.clear()
        _cache[ck] = list(iter_poi_elements(poi_pbf))
    wanted = {(k, v) for tag_map in activity_tags.values() for k, vals in tag_map.items() for v in vals}
    out, seen = [], set()
    for otype, oid, tags, lat, lon in _cache[ck]:
        # A closed way comes twice from osmium export (line and area), and
        # the untagged member nodes of a matched way can come too. Keep one
        # element per OSM object, and only the elements with a POI tag, as
        # the Overpass query does.
        if (otype, oid) in seen or not any((k, v) in wanted for k, v in tags.items()):
            continue
        if minx <= lon <= maxx and miny <= lat <= maxy and poly.contains(Point(lon, lat)):
            seen.add((otype, oid))
            out.append((oid, tags, lat, lon))
    return out

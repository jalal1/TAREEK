# SPDX-License-Identifier: GPL-3.0-or-later
"""External stations: the network links that cross the region boundary.

**Why not the freight cordons.** The freight cordon detector finds the
termini of the network, and the network has a buffer around the region
counties. Measured on Twin Cities: the NW cordons sit on St. Cloud city
streets (MN-15, AADT 32k) outside the region, so their HPMS volume is St.
Cloud traffic, not traffic that crosses the region boundary. NextGen counts
trips that cross the county (zone) boundary, so the stations here are put on
that boundary: every car link with one node inside and one node outside the
union of the region counties.

**Volumes.** HPMS AADT minus truck AADT per direction, with a road-class check
(an Interstate segment must not give its volume to a ramp or a local road -
measured: 48 of 280 cordon links were ramps matched to the mainline). A
station without a match gets capacity x (median HPMS car volume / capacity
of the matched stations of the same road class). The volumes are used only
as shares of the NextGen totals between the stations of one side of the
region, never as totals.

**One station per road.** A road that follows the boundary can cross it
several times. Crossings of the same road class, direction and name within
``dedupe_km`` are one station (the largest capacity is kept).
"""

from __future__ import annotations

import logging
import math
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

logger = logging.getLogger(__name__)

INBOUND = 'inbound'
OUTBOUND = 'outbound'

#: OSM road classes that can be a station. Residential, unclassified and
#: service crossings carry local traffic and are left out.
STATION_CLASSES = ('motorway', 'trunk', 'primary', 'secondary', 'tertiary')

#: Road classes whose clipped ends inside the region are stations (find_termini).
TERMINUS_CLASSES = ('motorway', 'trunk')

#: The HPMS F_SYSTEM that each OSM class is expected to match (one class of
#: slack either way is allowed by match_link_to_segment).
EXPECTED_F_SYSTEM = {'motorway': 1, 'trunk': 3, 'primary': 3, 'secondary': 4, 'tertiary': 5}


@dataclass
class Station:
    station_id: str
    link_id: str
    direction: str            # inbound | outbound
    x: float                  # link midpoint, projected metres
    y: float
    road_class: str
    name: Optional[str]
    capacity: float
    hpms_car_aadt: Optional[float] = None
    # HPMS truck AADT of the matched segment, this direction (veh/day). None
    # when no segment matched; the truck layer then estimates it from the
    # truck share of matched stations of the same road class.
    hpms_single_unit: Optional[float] = None
    hpms_combination: Optional[float] = None
    volume: float = 0.0       # weight used for the shares (veh/day)
    volume_source: str = ''   # hpms | capacity
    bearing_deg: float = 0.0  # from the region centroid, clockwise from north

    def to_dict(self) -> Dict:
        return {k: (round(v, 2) if isinstance(v, float) else v) for k, v in self.__dict__.items()}


def _read_network(network_path: Path):
    nodes: Dict[str, Tuple[float, float]] = {}
    links = []
    for _, el in ET.iterparse(network_path, events=('end',)):
        if el.tag == 'node':
            nodes[el.get('id')] = (float(el.get('x')), float(el.get('y')))
        elif el.tag == 'link':
            if 'car' in (el.get('modes') or ''):
                attrs = {a.get('name'): a.text for a in el.iter('attribute')}
                hw = attrs.get('osm:way:highway')
                if hw in STATION_CLASSES:
                    links.append((el.get('id'), el.get('from'), el.get('to'),
                                  float(el.get('capacity')), hw, attrs.get('osm:way:name'),
                                  el.get('oneway')))
            el.clear()
    return nodes, links


def find_crossings(network_path: Path, region_geom) -> List[Station]:
    """Car links of a station class with exactly one node inside the region."""
    from shapely.geometry import Point
    from shapely.prepared import prep

    nodes, links = _read_network(Path(network_path))
    pr = prep(region_geom)
    inside: Dict[str, bool] = {}

    def ins(n: str) -> bool:
        if n not in inside:
            inside[n] = pr.contains(Point(nodes[n]))
        return inside[n]

    c = region_geom.centroid
    out = []
    for lid, f, t, cap, hw, name, _ in links:
        fi, ti = ins(f), ins(t)
        if fi == ti:
            continue
        x = (nodes[f][0] + nodes[t][0]) / 2.0
        y = (nodes[f][1] + nodes[t][1]) / 2.0
        out.append(Station(station_id=f"ext_{lid}", link_id=lid,
                           direction=INBOUND if ti else OUTBOUND, x=x, y=y, road_class=hw,
                           name=name, capacity=cap,
                           bearing_deg=float(np.degrees(np.arctan2(x - c.x, y - c.y)) % 360.0)))
    return out


def dedupe(stations: Sequence[Station], dedupe_km: float = 3.0) -> List[Station]:
    """One station per road, class and direction within dedupe_km."""
    keep: List[Station] = []
    for s in sorted(stations, key=lambda s: -s.capacity):
        same = False
        for k in keep:
            if (k.direction == s.direction and k.road_class == s.road_class
                    and (k.name or '') == (s.name or '')
                    and math.hypot(k.x - s.x, k.y - s.y) <= dedupe_km * 1000.0
                    and (s.name or math.hypot(k.x - s.x, k.y - s.y) <= 300.0)):
                same = True
                break
        if not same:
            keep.append(s)
    return keep


def station_tiles(stations: Sequence[Station], converter, tile_km: float = 15.0,
                  pad_km: float = 2.0) -> List[Tuple[float, float, float, float]]:
    """Lat/lon boxes (min_lon, min_lat, max_lon, max_lat) that cover the stations.

    Stations are grouped by a square grid of ``tile_km``; each group gets the
    box of its stations plus ``pad_km``. The boxes are snapped to 0.001 degree
    so that the HPMS cache key is the same from run to run.
    """
    cells: Dict[Tuple[int, int], List[Station]] = {}
    size = max(tile_km, 1.0) * 1000.0
    for s in stations:
        cells.setdefault((int(math.floor(s.x / size)), int(math.floor(s.y / size))), []).append(s)
    pad = pad_km * 1000.0
    boxes = []
    for key in sorted(cells):
        group = cells[key]
        xs = [s.x for s in group]
        ys = [s.y for s in group]
        lat0, lon0 = converter.utm_to_latlon(min(xs) - pad, min(ys) - pad)
        lat1, lon1 = converter.utm_to_latlon(max(xs) + pad, max(ys) + pad)
        boxes.append((math.floor(min(lon0, lon1) * 1000) / 1000, math.floor(min(lat0, lat1) * 1000) / 1000,
                      math.ceil(max(lon0, lon1) * 1000) / 1000, math.ceil(max(lat0, lat1) * 1000) / 1000))
    return boxes


def truck_share_by_f_system(segments) -> Dict[int, Tuple[float, float]]:
    """{F_SYSTEM: (truck share of AADT, single-unit fraction of trucks)}, from
    the segments that report truck AADT, weighted by AADT."""
    acc: Dict[int, List[float]] = {}
    for sg in segments:
        if sg.truck_aadt <= 0 or sg.aadt <= 0 or sg.f_system is None:
            continue
        a = acc.setdefault(sg.f_system, [0.0, 0.0, 0.0])
        a[0] += sg.aadt
        a[1] += sg.single_unit
        a[2] += sg.combination
    return {f: ((su + co) / aadt, su / (su + co)) for f, (aadt, su, co) in acc.items() if su + co > 0}


def _national_share(f_system: Optional[int]) -> Tuple[float, float]:
    """FHWA national truck share for a road class (rural; stations sit at the
    region edge), and its single-unit fraction."""
    from models.freight.truck_share import national_truck_share
    ts = national_truck_share(int(f_system) if f_system else 4, True)
    su = float(ts.mix.get('single_unit', 0.5))
    return float(ts.total), su


def attach_hpms(stations: List[Station], config: Dict, network_path: Path, converter) -> Dict:
    """Give each station an HPMS car AADT (class checked) or a capacity estimate."""
    import models.freight.hpms_match as hm
    from shapely import STRtree
    from shapely.geometry import LineString, box

    stats: Dict = {'n_stations': len(stations)}
    hpms_cfg = config.get('freight', {}).get('hpms', {})
    if hpms_cfg.get('enabled', True) and stations:
        try:
            client = hm.client_from_config(config, enabled=True)
            # One fetch per tile of stations, not one for the whole ring: the
            # service stops at 40 pages, and on Twin Cities (436 stations) a
            # single bbox was cut off and matched 46 stations only.
            tiles = station_tiles(stations, converter,
                                  float(config.get('external', {}).get('hpms_tile_km', 15.0)))
            features = []
            for tile in tiles:
                features.extend(client.fetch_bbox(tile))
            segs = hm.parse_segments(features, converter, require_truck=False)
            stats['hpms_services'] = list(client.service_urls)
            stats['hpms_data_years'] = hm.check_feature_years(features)
            stats['hpms_tiles'] = len(tiles)
            fsys_share = truck_share_by_f_system(segs)
            stats['truck_share_by_f_system'] = {k: [round(v[0], 4), round(v[1], 4)]
                                                for k, v in fsys_share.items()}
            geom = hm.link_geometry(Path(network_path), link_ids={s.link_id for s in stations})
            # Links whose HPMS AADT (two-way total) is halved: every link by
            # default (freight.hpms.aadt_direction_split = 'always'). With the
            # old 'divided_only', a two-way road gave its full two-way AADT to
            # the inbound AND the outbound station (item 55: Twin Cities
            # boundary car volume x1.71, Madison x1.42).
            halved = hm._directional_links(config, Path(network_path), {s.link_id for s in stations})
            tree = STRtree([LineString(sg.points) for sg in segs]) if segs else None
            # external.hpms_skip_ramps (default off, 2026-12-04): a station does
            # not take the AADT of an HPMS ramp (hpms_match.match_link_to_segment).
            skip_ramps = bool(config.get('external', {}).get('hpms_skip_ramps', False))
            if skip_ramps and segs and all(sg.facility_type is None for sg in segs):
                logger.warning("  External stations: external.hpms_skip_ramps is on, but the HPMS "
                               "file has no FACILITY_TYPE (filled before 2026-12-04); no ramp is "
                               "known. Delete the state file to fill it again")
            stats['hpms_skip_ramps'] = skip_ramps
            n_matched = 0
            n_aadt_only = 0
            for s in stations:
                g = geom.get(s.link_id)
                if g is None or tree is None:
                    continue
                x1, y1, x2, y2 = g
                near = tree.query(box(min(x1, x2) - 200, min(y1, y2) - 200,
                                      max(x1, x2) + 200, max(y1, y2) + 200))
                m = hm.match_link_to_segment(g, [segs[i] for i in near],
                                             f_system=EXPECTED_F_SYSTEM.get(s.road_class),
                                             skip_ramps=skip_ramps)
                if m is None:
                    continue
                seg = m[0]
                div = 2.0 if s.link_id in halved else 1.0
                if seg.truck_aadt > 0:
                    su, co = seg.single_unit, seg.combination
                else:
                    # AADT without truck AADT: the measured truck share of the
                    # segments of the same F_SYSTEM in these tiles.
                    share, su_frac = fsys_share.get(seg.f_system, (None, None))
                    if share is None:
                        share, su_frac = _national_share(seg.f_system)
                    su, co = seg.aadt * share * su_frac, seg.aadt * share * (1.0 - su_frac)
                    n_aadt_only += 1
                s.hpms_car_aadt = max(seg.aadt - su - co, 0.0) / div
                s.hpms_single_unit = max(su, 0.0) / div
                s.hpms_combination = max(co, 0.0) / div
                n_matched += 1
            stats.update(n_segments=len(segs), n_matched=n_matched,
                         n_matched_aadt_only=n_aadt_only)
        except (hm.HPMSDataYearError, hm.HPMSStoreError):
            raise
        except Exception as exc:  # noqa: BLE001 - HPMS is optional
            logger.warning(f"  External stations: HPMS match failed ({exc}); using capacity")
            stats['error'] = str(exc)

    # Capacity fallback scaled by the matched stations of the same class.
    ratios: Dict[str, List[float]] = {}
    for s in stations:
        if s.hpms_car_aadt and s.capacity > 0:
            ratios.setdefault(s.road_class, []).append(s.hpms_car_aadt / s.capacity)
    all_r = [r for v in ratios.values() for r in v]
    default_r = float(np.median(all_r)) if all_r else 8.0
    fallback = {}
    for s in stations:
        if s.hpms_car_aadt:
            s.volume, s.volume_source = s.hpms_car_aadt, 'hpms'
        else:
            r = float(np.median(ratios[s.road_class])) if s.road_class in ratios else default_r
            fallback[s.road_class] = round(r, 2)
            s.volume, s.volume_source = s.capacity * r, 'capacity'
    stats['capacity_ratio_by_class'] = fallback
    stats['volume_by_source'] = {
        src: round(sum(s.volume for s in stations if s.volume_source == src))
        for src in ('hpms', 'capacity')}
    return stats


def find_termini(config: Dict, network_path: Path, region_geom, crossings: Sequence[Station],
                 max_km: float, clear_km: float) -> List[Station]:
    """Motorway-class termini inside the region near its boundary.

    Where the network stops before the county line (measured on Madison: all
    1,057 motorway links lie inside Dane County), the Interstates cannot cross
    the boundary in the model, and the terminus is the only place where their
    traffic can enter. A terminus is a node where a motorway or trunk
    carriageway starts or ends and no road of the same or a higher class
    continues (a road that goes on only as minor roads was cut where it left
    the network). It is kept
    when it is inside the region, at most ``max_km`` from the boundary, and no
    crossing station of the same direction is within ``clear_km`` with at
    least half the capacity of the terminus link.

    Not the freight cordon detector (used before 2026-11-29): on Madison it
    found the termini of 3 of the 7 motorway corridors (it missed I-39/90 to
    the south-east), and the 5 km limit dropped I-94 east, whose network ends
    6.0 km inside the county line: the last link that crosses the line is
    removed, so a motorway stops at its last interchange inside.
    """
    from shapely.geometry import Point

    nodes, links = _read_network(Path(network_path))
    # Ends of the motorway/trunk graph: a node where such a carriageway starts
    # (no road of the same or a higher class leads in) or ends (none leads
    # out). Ramps are motorway_link, not a station class, so an interchange is
    # not an end. Measured on Madison: US 18/151 (trunk) stops 1.1 km inside
    # the county line where it meets County Highway F (tertiary).
    # A lower-class road that runs straight on (within 30 degrees) is the same
    # road downgraded, not a cut: a trunk road that crosses the line and
    # becomes a motorway inside already has its crossing station.
    rank = {c: i for i, c in enumerate(STATION_CLASSES)}
    into: Dict[str, List] = {}
    outof: Dict[str, List] = {}
    mw_from: Dict[str, List] = {}
    mw_to: Dict[str, List] = {}
    for lk in links:
        lid, f, t, cap, hw, name, _ = lk
        outof.setdefault(f, []).append(lk)
        into.setdefault(t, []).append(lk)
        if hw in TERMINUS_CLASSES:
            mw_from.setdefault(f, []).append(lk)
            mw_to.setdefault(t, []).append(lk)

    def heading(lk) -> float:
        (x1, y1), (x2, y2) = nodes[lk[1]], nodes[lk[2]]
        return math.degrees(math.atan2(x2 - x1, y2 - y1))

    def continues(top, others) -> bool:
        for o in others:
            if o[0] == top[0]:
                continue
            if rank[o[4]] <= rank[top[4]]:
                return True
            diff = abs((heading(o) - heading(top) + 180.0) % 360.0 - 180.0)
            if diff <= 30.0:
                return True
        return False

    candidates = []
    for n, lks in mw_from.items():
        top = max(lks, key=lambda l: l[3])
        if not continues(top, into.get(n, [])):      # starts here: traffic enters
            candidates.append((n, INBOUND, top))
    for n, lks in mw_to.items():
        top = max(lks, key=lambda l: l[3])
        if not continues(top, outof.get(n, [])):     # ends here: traffic leaves
            candidates.append((n, OUTBOUND, top))

    boundary = region_geom.boundary
    c = region_geom.centroid
    out = []
    for n, direction, (lid, f, t, cap, hw, name, _) in candidates:
        x, y = nodes[n]
        p = Point(x, y)
        if not region_geom.contains(p) or boundary.distance(p) > max_km * 1000.0:
            continue
        # The same road already crosses the boundary nearby: keep the crossing.
        if any(s.direction == direction and s.capacity >= 0.5 * cap
               and math.hypot(s.x - x, s.y - y) <= clear_km * 1000.0 for s in crossings):
            continue
        out.append(Station(station_id=f"ext_{lid}", link_id=lid, direction=direction, x=x, y=y,
                           road_class=hw, name=name, capacity=cap,
                           bearing_deg=float(np.degrees(np.arctan2(x - c.x, y - c.y)) % 360.0)))
    return out


# ---------------------------------------------------------------------------
# Roads cut by the network cleaner (Issue 2, 2026-12-03)
# ---------------------------------------------------------------------------

#: Geofabrik file name of each state (``<name>-latest.osm.pbf`` in the OSM cache).
STATE_FIPS_TO_GEOFABRIK = {
    '01': 'alabama', '02': 'alaska', '04': 'arizona', '05': 'arkansas', '06': 'california',
    '08': 'colorado', '09': 'connecticut', '10': 'delaware', '11': 'district-of-columbia',
    '12': 'florida', '13': 'georgia', '15': 'hawaii', '16': 'idaho', '17': 'illinois',
    '18': 'indiana', '19': 'iowa', '20': 'kansas', '21': 'kentucky', '22': 'louisiana',
    '23': 'maine', '24': 'maryland', '25': 'massachusetts', '26': 'michigan',
    '27': 'minnesota', '28': 'mississippi', '29': 'missouri', '30': 'montana',
    '31': 'nebraska', '32': 'nevada', '33': 'new-hampshire', '34': 'new-jersey',
    '35': 'new-mexico', '36': 'new-york', '37': 'north-carolina', '38': 'north-dakota',
    '39': 'ohio', '40': 'oklahoma', '41': 'oregon', '42': 'pennsylvania',
    '44': 'rhode-island', '45': 'south-carolina', '46': 'south-dakota', '47': 'tennessee',
    '48': 'texas', '49': 'utah', '50': 'vermont', '51': 'virginia', '53': 'washington',
    '54': 'west-virginia', '55': 'wisconsin', '56': 'wyoming',
}


def osm_boundary_crossings(config: Dict, region_geom, converter,
                           pad_km: float = 30.0) -> Optional[List[Tuple[float, float, str]]]:
    """Points where an OSM motorway or trunk crosses the region line: (x, y, name).

    Read from the Geofabrik state files of the region (the files the network is
    made from), with osmium. None when osmium or a state file is missing; the
    caller then adds no station.
    """
    import json
    import shutil
    import subprocess
    import tempfile
    from shapely.geometry import LineString

    if shutil.which('osmium') is None:
        logger.warning("  External stations: osmium is not installed; cut roads not checked")
        return None
    from matsim.osm_downloader import OSMDownloader
    states = sorted({str(c)[:2] for c in config['region']['counties']})
    pbfs = []
    for st in states:
        name = STATE_FIPS_TO_GEOFABRIK.get(st)
        p = OSMDownloader.CACHE_DIR / f"{name}-latest.osm.pbf" if name else None
        if p is None or not p.exists():
            logger.warning(f"  External stations: no OSM state file for {st} ({p}); cut roads not checked")
            return None
        pbfs.append(p)
    x0, y0, x1, y1 = region_geom.bounds
    pad = pad_km * 1000.0
    la0, lo0 = converter.utm_to_latlon(x0 - pad, y0 - pad)
    la1, lo1 = converter.utm_to_latlon(x1 + pad, y1 + pad)
    boundary = region_geom.boundary
    out: List[Tuple[float, float, str]] = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, pbf in enumerate(pbfs):
            cut, mw = Path(tmp) / f'cut{i}.pbf', Path(tmp) / f'mw{i}.pbf'
            subprocess.run(['osmium', 'extract', '--overwrite', '-b',
                            f'{min(lo0, lo1)},{min(la0, la1)},{max(lo0, lo1)},{max(la0, la1)}',
                            str(pbf), '-o', str(cut)], check=True, capture_output=True)
            subprocess.run(['osmium', 'tags-filter', '--overwrite', str(cut),
                            'w/highway=motorway,trunk', '-o', str(mw)], check=True, capture_output=True)
            res = subprocess.run(['osmium', 'export', '-f', 'geojsonseq', '-x',
                                  'print_record_separator=false', '--geometry-types=linestring',
                                  '-o', '-', str(mw)], check=True, capture_output=True, text=True)
            for line in res.stdout.splitlines():
                line = line.strip().lstrip('\x1e')
                if not line:
                    continue
                feat = json.loads(line)
                name = (feat.get('properties') or {}).get('name')
                coords = feat.get('geometry', {}).get('coordinates') or []
                if not name or len(coords) < 2:
                    continue
                ls = LineString([converter.latlon_to_utm(lat, lon) for lon, lat in coords])
                if not ls.intersects(boundary):
                    continue
                inter = ls.intersection(boundary)
                for pt in ([inter] if inter.geom_type == 'Point' else list(getattr(inter, 'geoms', []))):
                    if pt.geom_type == 'Point':
                        out.append((pt.x, pt.y, name))
    return out


def cut_road_stations(crossings: Sequence[Tuple[float, float, str]], stations: Sequence[Station],
                      ends: Sequence[Station], region_geom, match_km: float,
                      max_km: float) -> List[Station]:
    """Stations at the network end of roads that cross the region line in OSM.

    The network cleaner removes a road that ends without a turn: where the map
    of the network stops past the county line and no interchange is between,
    a motorway loses all links back to its last interchange inside (Phoenix
    I-10 West 17.3 km, I-8 West 11.8 km inside; Madison I-94 6 km). Such a road
    has no crossing station, and the terminus rule takes ends only up to
    ``terminus_max_km`` inside, so its outside traffic cannot enter.

    For an OSM crossing with no station within ``match_km``, the end (in each
    direction) of a network road with the same name, inside the region and at
    most ``max_km`` from the crossing, is a station. A larger terminus limit
    alone is wrong: it also takes the real freeway ends in the cities.
    """
    from shapely.geometry import Point

    done = {s.station_id for s in stations}
    out: List[Station] = []
    for x, y, name in crossings:
        # A station of this road, or of another motorway/trunk, near the
        # crossing carries it already. A small road nearby does not (Phoenix:
        # a tertiary road crosses 6.8 km from I-10 West).
        if any(math.hypot(s.x - x, s.y - y) <= match_km * 1000.0
               and (s.name == name or s.road_class in TERMINUS_CLASSES)
               for s in list(stations) + out):
            continue
        for direction in (INBOUND, OUTBOUND):
            cand = [(math.hypot(e.x - x, e.y - y), e) for e in ends
                    if e.direction == direction and e.name == name and e.station_id not in done
                    and region_geom.contains(Point(e.x, e.y))]
            cand = [c for c in cand if c[0] <= max_km * 1000.0]
            if cand:
                e = min(cand, key=lambda c: c[0])[1]
                done.add(e.station_id)
                out.append(e)
                logger.info(f"  External stations: {name} crosses the region line but the network "
                            f"stops {region_geom.boundary.distance(Point(e.x, e.y)) / 1000:.1f} km "
                            f"inside; {direction} station at its end (link {e.link_id})")
    return out


def build_stations(config: Dict, network_path: Path, region_geom, converter) -> Tuple[List[Station], Dict]:
    ext_cfg = config.get('external', {})
    raw = find_crossings(network_path, region_geom)
    stations = dedupe(raw, float(ext_cfg.get('station_dedupe_km', 3.0)))
    termini = find_termini(config, network_path, region_geom, stations,
                           max_km=float(ext_cfg.get('terminus_max_km', 8.0)),
                           clear_km=float(ext_cfg.get('terminus_clear_km', 2.0)))
    stations += termini
    cut: List[Station] = []
    if ext_cfg.get('cut_roads', True):
        try:
            osm_x = osm_boundary_crossings(config, region_geom, converter)
        except Exception as exc:  # noqa: BLE001 - the check is optional
            logger.warning(f"  External stations: OSM crossing check failed ({exc}); cut roads not checked")
            osm_x = None
        if osm_x:
            max_km = float(ext_cfg.get('cut_road_max_km', 40.0))
            ends = find_termini(config, network_path, region_geom, stations, max_km=max_km,
                                clear_km=float(ext_cfg.get('terminus_clear_km', 2.0)))
            cut = cut_road_stations(osm_x, stations, ends, region_geom,
                                    match_km=float(ext_cfg.get('cut_road_match_km', 10.0)),
                                    max_km=max_km)
            stations += cut
    stats = attach_hpms(stations, config, network_path, converter)
    stats['n_crossing_links'] = len(raw)
    stats['n_termini'] = len(termini)
    stats['n_cut_road_stations'] = len(cut)
    stats['cut_road_stations'] = [f"{s.name} {s.direction} {s.link_id}" for s in cut]
    by_class: Dict[str, int] = {}
    for s in stations:
        by_class[s.road_class] = by_class.get(s.road_class, 0) + 1
    stats['by_class'] = by_class
    n_in = sum(s.direction == INBOUND for s in stations)
    logger.info(f"  External stations: {len(raw)} boundary crossings + {len(termini)} termini -> "
                f"{len(stations)} stations ({n_in} inbound, {len(stations) - n_in} outbound); HPMS matched "
                f"{stats.get('n_matched', 0)}; by class {by_class}")
    if n_in == 0 or n_in == len(stations):
        raise ValueError("External stations need inbound and outbound links on the region boundary; "
                         "check that the network extends past the region counties")
    return stations, stats

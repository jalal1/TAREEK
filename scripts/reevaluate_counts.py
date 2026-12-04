# SPDX-License-Identifier: GPL-3.0-or-later
"""Evaluate an existing run again with a new count set, with no MATSim run.

Use it after a change to the count station rules (matsim/counts_generator.py).
The script:

  1. makes counts.xml and matched_devices.csv again with the current code, for
     the region and network of the run (into OUT_DIR, the run is not changed);
  2. writes a new countscompare.txt: the new observed volume of each count
     link and hour, with the simulated volume of that link and hour from the
     countscompare.txt of the run (the simulation does not depend on the
     counts, so these volumes are the same);
  3. runs the normal evaluator on OUT_DIR.

A link that was not a count link in the run has no simulated volume in its
countscompare.txt. Such links are listed and left out.

Usage (from the repository root):
    python scripts/reevaluate_counts.py experiments/<id> <out_dir>
"""

import argparse
import json
import math
import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from matsim.counts_generator import CountsGenerator  # noqa: E402
from matsim.evaluator import SimulationEvaluator  # noqa: E402


def _last_countscompare(exp: Path) -> Path:
    files = [p for p in (exp / 'output' / 'ITERS').glob('it.*/*.countscompare.txt')]
    if not files:
        raise FileNotFoundError(f"no countscompare.txt under {exp / 'output' / 'ITERS'}")
    return max(files, key=lambda p: int(p.parent.name.split('.')[1]))


def _link(src: Path, dst: Path):
    if dst.exists() or dst.is_symlink():
        dst.unlink()
    os.symlink(src.resolve(), dst)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('experiment', type=Path)
    ap.add_argument('out', type=Path)
    args = ap.parse_args()
    exp, out = args.experiment, args.out
    out.mkdir(parents=True, exist_ok=True)
    cfg = json.loads((exp / 'config_used.json').read_text())

    # 1. counts with the current rules
    db_manager = None
    if cfg.get('counts', {}).get('fha', {}).get('weight', 0.5) > 0:
        from data_sources.fha_counts_manager import FHACountsManager
        from models.models import initialize_tables
        db_manager = initialize_tables(cfg['data']['data_dir'])
        FHACountsManager(cfg, db_manager).setup(rebuild=False)
    counts_path, meta = CountsGenerator(cfg, db_manager=db_manager).generate_counts_xml(
        network_path=exp / 'network.xml', output_path=out / 'counts.xml')
    if counts_path is None:
        sys.exit(f"no counts made: {meta}")

    # 2. new countscompare.txt from the simulated volumes of the run
    old_path = _last_countscompare(exp)
    old = pd.read_csv(old_path, sep='\t')
    old.columns = [c.strip() for c in old.columns]
    sim = {(str(r['Link Id']), int(r['Hour'])): float(r['MATSIM volumes'])
           for _, r in old.iterrows()}
    rows, missing = [], []
    for c in ET.parse(counts_path).getroot().iter('count'):
        link, cs = c.get('loc_id'), c.get('cs_id')
        vols = {int(v.get('h')): float(v.get('val')) for v in c.iter('volume')}
        if (link, 1) not in sim:
            missing.append(cs)
            continue
        for h in range(1, 25):
            s, o = sim.get((link, h), 0.0), vols.get(h, 0.0)
            geh = math.sqrt(2 * (s - o) ** 2 / (s + o)) if s + o > 0 else 0.0
            rel = (s - o) / o if o > 0 else 0.0
            nrel = abs(s - o) / max(s, o) if max(s, o) > 0 else 0.0
            rows.append({'Link Id': link, 'Count Station Id': cs, 'Hour': h,
                         'MATSIM volumes': round(s, 1), 'Count volumes': o,
                         'Relative Error': round(rel, 3),
                         'Normalized Relative Error': round(nrel, 3), 'GEH': round(geh, 3)})
    it_dir = out / 'output' / 'ITERS' / old_path.parent.name
    it_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(it_dir / old_path.name, sep='\t', index=False)
    print(f"count links: {len(rows) // 24} evaluated, {len(missing)} without a simulated "
          f"volume in the run (left out): {missing}")

    # 3. the normal evaluator on the new count set. It also reads the output
    # network, linkstats and events of the run: link them (no copy).
    for name in ('network.xml', 'config_used.json', 'config.xml'):
        if (exp / name).exists():
            _link(exp / name, out / name)
    for p in (exp / 'output').iterdir():
        if p.name != 'ITERS':
            _link(p, out / 'output' / p.name)
    for p in old_path.parent.iterdir():
        if 'countscompare' not in p.name:
            _link(p, it_dir / p.name)
    gt = cfg.get('evaluation', {}).get('ground_truth_data_dir', 'data/evaluation')
    _, m = SimulationEvaluator(experiment_dir=out, ground_truth_data_dir=Path(gt)).run_evaluation(
        generate_spatial_maps=False, generate_per_device_reports=False)
    keys = ['aggregate_sim_obs_ratio', 'station_ratio_cv', 'num_stations_with_ratio',
            'interquartile_mean_ratio', 'correlation', 'geh_lt_5_pct',
            'ratio_morning', 'ratio_midday', 'ratio_evening', 'ratio_night']
    summary = {k: m.get(k) for k in keys}
    (out / 'reevaluation.json').write_text(json.dumps(
        {'experiment': str(exp), 'missing_links': missing, **summary}, indent=1, default=float))
    print(json.dumps(summary, default=float))


if __name__ == '__main__':
    main()

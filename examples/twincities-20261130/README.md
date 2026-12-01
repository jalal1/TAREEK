> Full results (report, figures and data): [TAREEK-examples/twincities-20261130](https://github.com/jalal1/TAREEK-examples/tree/main/twincities-20261130)

# Twin Cities, MN-WI experiment — 2026-11-30

A full Tareek run for the 15-county Minneapolis–Saint Paul region, compared against FHA
directional traffic counts. This run is the first Twin Cities example with all the
count-fit changes of November 2026: work trip lengths from the survey, trips during
work, traffic that crosses the region boundary, a full truck model, and signal delay.
It replaces [twincities-20260928](../twincities-20260928/) as the reference run.

- **Experiment ID:** `tc_all_k115_hl_ext_y25_15_10iter`
- **Region:** 15 counties — Minnesota: Anoka, Carver, Chisago, Dakota, Hennepin, Isanti,
  Le Sueur, Mille Lacs, Ramsey, Scott, Sherburne, Washington, Wright; Wisconsin: Pierce,
  St. Croix
- **Scaling factor:** `0.15` (15% population sample) · **MATSim iterations:** 10 · **Mobsim:** `hermes` (MATSim 2025.0)
- **Demand:** person-first, NHTS 2022 · **Knobs:** `work_scaling_multiplier` 1.15, `nonwork_trip_share` 1.15
- **Outside traffic:** on (visitors, residents who go out, through cars)
- **Trucks:** truck model on (boundary, through and internal trucks), HPMS road data of 2025
- **Runtime:** ~126 min total (plans 21 min, MATSim 83 min, evaluation 19 min) on a 16-CPU server (14 threads)

---

## Full report

**[`report.html`](https://jalal1.github.io/TAREEK-Examples/twincities-20261130/report.html)** is the complete experiment report: the verdict, the
demand check against the household survey, the count validation, the trucks, and all the
evaluation figures. It loads its images from the `evaluation/` folder next to it.

> **How to open it:** [view the report online](https://jalal1.github.io/TAREEK-Examples/twincities-20261130/report.html). To view it offline, clone
> [TAREEK-Examples](https://github.com/jalal1/TAREEK-Examples) (or download it as a ZIP file) and open
> `twincities-20261130/report.html` in a web browser. Keep the `evaluation/` folder next to
> `report.html`, because the report loads its images from it.

To make the same report for your own run:

```bash
python scripts/experiment_report.py experiments/<experiment-id> --no-pdf --link-images
```

---

## What is new in this run

The previous example ([twincities-20260928](../twincities-20260928/)) used calibration
knobs to fill the gaps of the demand. This run adds the missing parts of the traffic, and
the knobs go back near neutral.

| Change | Previous example | This run |
|--------|------------------|----------|
| Work trip length | from the census job flows (LODES) only | the LODES flows are balanced to the survey home-to-work distances (`od_matrix.distance_calibration`) |
| Trips during work | part of the work activity | their own activity, `WorkRelated` (`plan_generation.work_related_stops`) |
| Traffic across the region boundary | boundary commuters moved to the boundary (`boundary_policy` `anchor`) | an outside traffic stream: visitors, residents who go out, and through cars, from the NextGen NHTS long-distance flows (`external`); `boundary_policy` `drop` |
| Level of the outside traffic | — | the HPMS car volume on the boundary roads: ×1.38 the NextGen flows (`external.total_source` `stations`) |
| Trucks | boundary trucks only, `demand_scale` 0.3 | boundary, through and internal trucks (`freight.model` `trucks`); the internal level is the HPMS truck-km of the region |
| Road data (HPMS) | the national 2020 view | the FHWA state data sets of 2025; the two-way AADT is halved for each direction |
| Signal delay | none | free speed × 0.7 on city arterials (`network.signal_speed_factor`) |
| Demand knobs | `work_scaling_multiplier` 1.0, `nonwork_trip_share` **1.4** | **1.15** and **1.15** (a correction for trips that people do not report in the survey) |
| Count stations | 94 directional counts | **138** directional counts (stations found by location; both directions on the same road class) |

Other changes since the previous example are also in this run: car passengers as the
`ride` mode and the `school_bus` mode, stop distances from the survey, and the non-work
knob no longer scales school trips.

### Outside traffic

50,969 agents (9.0% of all agents) cross the region boundary: 25,822 visitors, 21,788
residents who go out and come back, and 3,359 through cars. A visitor goes out on the
road on which it came in. The trip times come from survey car tours of the same length.
The level comes from the HPMS car volume at the 415 boundary stations (325,847 car
crossings per weekday, against 235,741 from NextGen).

### Trucks

73,476 truck trips: 4,572 inbound, 3,922 outbound, 975 through and 64,007 internal. The
internal level makes the planned truck-km equal to the HPMS truck-km of the region:
4.51 million single-unit and 5.37 million combination truck-km per day (2025 data).

---

## How to reproduce

This run used [`config_used.json`](config_used.json). To run it again, copy the config
into the `config/` folder and start it:

```bash
# from the repository root, with the virtualenv activated
cp examples/twincities-20261130/config_used.json config/twincities.json
python run_experiment.py --config config/twincities.json
```

Before you start, change these values in the config for your machine:

| Field | Value in this run | Change to |
|-------|-------------------|-----------|
| `data.data_dir` | server path | `"../data"`, or set the `TAREEK_DATA_DIR` environment variable |
| `matsim.heap_size_gb` | 40 | less than your RAM |
| `plan_generation.num_processes` | 14 | your CPU count, or less |

Output goes to `experiments/<experiment-id>/`. The large files (`network.xml`,
`plans.xml`, the MATSim `output/` folder) are **not** in this folder. The run above
makes them again from the config. The first run downloads the HPMS road data of
Minnesota and Wisconsin; later runs use the cache in `data/hpms`.

For the setup steps, see the **[project README](https://github.com/jalal1/TAREEK#quick-start)**. The API
keys in the config are **optional** — see [Optional API keys](#optional-api-keys).

---

## Configuration

- [`config_used.json`](config_used.json) — the full Tareek config for this run
- [`config.xml`](config.xml) — the MATSim config that Tareek made
- [`counts.xml`](https://github.com/jalal1/TAREEK-examples/blob/main/twincities-20261130/counts.xml) — the observed counts given to MATSim
- [`matched_devices.csv`](https://github.com/jalal1/TAREEK-examples/blob/main/twincities-20261130/matched_devices.csv) — FHA count devices matched to network links
- [`demand_budget.json`](https://github.com/jalal1/TAREEK-examples/blob/main/twincities-20261130/demand_budget.json) — the person-first demand budget
- [`external_summary.json`](https://github.com/jalal1/TAREEK-examples/blob/main/twincities-20261130/external_summary.json) — the outside traffic: stations, level, agents
- [`freight_summary.json`](https://github.com/jalal1/TAREEK-examples/blob/main/twincities-20261130/freight_summary.json) — the truck model: stations, levels, trips
- [`od_matrix_diagnostics.json`](https://github.com/jalal1/TAREEK-examples/blob/main/twincities-20261130/od_matrix_diagnostics.json) — checks on the work OD matrix
- [`experiment_summary.json`](https://github.com/jalal1/TAREEK-examples/blob/main/twincities-20261130/experiment_summary.json) — the full machine-readable run summary
- [`experiment_20261130_224203.log`](https://github.com/jalal1/TAREEK-examples/blob/main/twincities-20261130/experiment_20261130_224203.log) — the run log

### Key parameters

| Parameter | Value | Notes |
|-----------|-------|-------|
| `scaling_factor` (population) | **0.15** | 15% sample of the full population |
| MATSim iterations | **10** | innovation stops after iteration 8 |
| `matsim.version` | `matsim_25` | MATSim 2025.0 |
| `controller.mobsim` | **hermes** | `hermes.endTime` 36:00:00 |
| `flowCapacityFactor` | 0.15 | equal to the scaling factor, copied to hermes |
| `storageCapacityFactor` | 0.18 | 1.2 × the flow factor, copied to hermes |
| `countsScaleFactor` | 6.67 | 1 / flowCapacityFactor |
| `work_scaling_multiplier` | **1.15** | under-reporting correction |
| `nonwork_trip_share` | **1.15** | under-reporting correction |
| `od_matrix.boundary_policy` | `drop` | the outside traffic stream replaces the boundary commuters |
| `external.total_source` | `stations` | level from the HPMS boundary car volume |
| `freight.model` | `trucks` | internal level `hpms` |
| `network.signal_speed_factor` | 0.7 | city arterials only |
| `data.survey_months` | `regular` | Mar-May, Sep-Nov survey days |
| `counts.fha.month` | 10 | October 2024 counts |

### Scenario scale

| | |
|---|---|
| Agents simulated | 563,574 (160,781 work · 278,348 non-work · 50,969 outside · 73,476 trucks) |
| Stuck agents | 698 |
| Network | 276,140 nodes · 636,217 links |
| Generated mode split (legs) | car 73.0% · ride 18.5% · school bus 5.8% · pt 1.4% · walk 1.4% |

---

## Headline results

Simulated against observed link volumes at **138 directional counts** (3,312
station-hours). Values are MATSim's count comparison, the average of iterations 1-10.

| Metric | Value | Target | Status |
|--------|------:|--------|:------:|
| **Overall volume (sim/obs)** | **0.882** | 1.0 ± 0.10 | CHECK |
| Volume level (interquartile mean) | 0.848 | 1.0 ± 0.10 | CHECK |
| Per-station ratio CV | 0.303 | < 0.35 | PASS |
| Correlation (sim vs obs) | 0.930 | > 0.85 | PASS |
| % hourly counts with GEH < 5 | 28.9% | > 85% | CHECK |
| MAE / RMSE | 386 / 582 veh/h | | |

### Against the previous example

On the **92 directional counts that both runs have** (the same counts and hours):

| Metric | twincities-20260928 | This run |
|--------|-------------------:|---------:|
| Overall volume | 0.871 | 0.872 |
| Per-station CV | 0.278 | **0.219** |
| Station ratio p10 / p90 | 0.63 / 1.26 | **0.66 / 1.14** |
| Correlation | 0.877 | **0.924** |
| GEH < 5 | 23.2% | **28.8%** |
| MAE | 505 veh/h | **409 veh/h** |

The total is the same, but the day shape and the errors at the stations are better. The
previous example got its total from a large non-work knob (1.4). This run gets it from
the outside traffic and the trucks, with the knobs at 1.15.

### Time of day

| Block | Hours | Previous example (92 counts) | This run (92 counts) | This run (all 138) |
|-------|-------|----------------------------:|---------------------:|-------------------:|
| Night | 0–3 | 0.46 | 0.36 | 0.36 |
| Morning | 4–9 | 1.06 | **0.90** | 0.92 |
| Midday | 10–17 | 0.82 | **0.88** | 0.89 |
| Evening | 18–23 | 0.77 | **0.86** | 0.85 |

The morning overshoot is gone, and midday and evening are nearer to the counts. The night
is lower than before: the previous example had too many boundary trucks at night.

### Demand against the survey (NHTS 2022)

| Quantity | Simulated | NHTS 2022 | Ratio |
|----------|----------:|----------:|------:|
| Trips per person per day | 2.57 | 2.82 | 0.91 |
| Median trip length (after the 1.25 network correction) | | | 1.06 |
| Mean trip length (after the 1.25 network correction) | | | 0.98 |
| Distance travelled per person | | | 0.89 |
| Car share (driver) | 73.3% | 64.1% | +9.2 pp |
| Ride share (passenger) | 18.5% | 23.3% | −4.8 pp |
| Transit share | 0.9% | 1.5% | −0.6 pp |

The trip lengths now agree with the survey. The previous example had trips that were
too short (median 0.50 of the survey).

### Where the error is

| | |
|---|---|
| ![Station ratios](https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/station_ratio_dotplot.png) | ![Hourly error](https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/hourly_relative_error_box.png) |
| Sim/obs ratio per station, sorted | Signed relative error per hour, all stations |

- 86 of the 138 counts are below 0.9. The total is low in all periods, most in the night.
- More figures are in [`evaluation/`](https://github.com/jalal1/TAREEK-examples/tree/main/twincities-20261130/evaluation/). The full set, with captions, is in
  [`report.html`](https://jalal1.github.io/TAREEK-Examples/twincities-20261130/report.html).

Data: [`evaluation/volume_comparison.csv`](https://github.com/jalal1/TAREEK-examples/blob/main/twincities-20261130/evaluation/volume_comparison.csv) (per hour,
per station) · [`matsim_output/10.countscompare.txt`](https://github.com/jalal1/TAREEK-examples/blob/main/twincities-20261130/matsim_output/10.countscompare.txt) (MATSim's
own count comparison) · [`matsim_output/`](https://github.com/jalal1/TAREEK-examples/tree/main/twincities-20261130/matsim_output/) (mode and score statistics)

---

## MATSim count graphs

MATSim's own count graphs for iteration 10 are in [`graphs/`](https://github.com/jalal1/TAREEK-examples/tree/main/twincities-20261130/graphs/). GitHub does not
show them. Download or clone the folder and open `graphs/start.html` in a browser.

---

## Per-device count reports

Observed and simulated hourly profiles for each matched count direction
(`dir` = FHA direction code, `link` = matched network link). Click a thumbnail to see
it at full size.

<table>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000040_1_linkid_183265.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000040_1_linkid_183265.png" width="100%"></a><br><sub>MN 000040 dir1 (link 183265)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000040_5_linkid_350844.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000040_5_linkid_350844.png" width="100%"></a><br><sub>MN 000040 dir5 (link 350844)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000042_1_linkid_384876.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000042_1_linkid_384876.png" width="100%"></a><br><sub>MN 000042 dir1 (link 384876)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000042_5_linkid_595597.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000042_5_linkid_595597.png" width="100%"></a><br><sub>MN 000042 dir5 (link 595597)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000045_3_linkid_298968.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000045_3_linkid_298968.png" width="100%"></a><br><sub>MN 000045 dir3 (link 298968)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000045_7_linkid_225133.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000045_7_linkid_225133.png" width="100%"></a><br><sub>MN 000045 dir7 (link 225133)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000200_1_linkid_426026.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000200_1_linkid_426026.png" width="100%"></a><br><sub>MN 000200 dir1 (link 426026)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000200_5_linkid_230798.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000200_5_linkid_230798.png" width="100%"></a><br><sub>MN 000200 dir5 (link 230798)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000204_1_linkid_449443.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000204_1_linkid_449443.png" width="100%"></a><br><sub>MN 000204 dir1 (link 449443)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000204_5_linkid_570272.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000204_5_linkid_570272.png" width="100%"></a><br><sub>MN 000204 dir5 (link 570272)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000301_3_linkid_230897.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000301_3_linkid_230897.png" width="100%"></a><br><sub>MN 000301 dir3 (link 230897)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000301_7_linkid_162706.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000301_7_linkid_162706.png" width="100%"></a><br><sub>MN 000301 dir7 (link 162706)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000303_1_linkid_18120.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000303_1_linkid_18120.png" width="100%"></a><br><sub>MN 000303 dir1 (link 18120)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000303_5_linkid_132750.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000303_5_linkid_132750.png" width="100%"></a><br><sub>MN 000303 dir5 (link 132750)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000315_1_linkid_99766.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000315_1_linkid_99766.png" width="100%"></a><br><sub>MN 000315 dir1 (link 99766)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000315_5_linkid_100648.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000315_5_linkid_100648.png" width="100%"></a><br><sub>MN 000315 dir5 (link 100648)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000329_1_linkid_279063.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000329_1_linkid_279063.png" width="100%"></a><br><sub>MN 000329 dir1 (link 279063)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000329_5_linkid_381965.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000329_5_linkid_381965.png" width="100%"></a><br><sub>MN 000329 dir5 (link 381965)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000341_1_linkid_277637.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000341_1_linkid_277637.png" width="100%"></a><br><sub>MN 000341 dir1 (link 277637)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000341_5_linkid_277634.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000341_5_linkid_277634.png" width="100%"></a><br><sub>MN 000341 dir5 (link 277634)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000342_3_linkid_155249.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000342_3_linkid_155249.png" width="100%"></a><br><sub>MN 000342 dir3 (link 155249)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000342_7_linkid_94343.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000342_7_linkid_94343.png" width="100%"></a><br><sub>MN 000342 dir7 (link 94343)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000352_3_linkid_505319.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000352_3_linkid_505319.png" width="100%"></a><br><sub>MN 000352 dir3 (link 505319)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000352_7_linkid_202383.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000352_7_linkid_202383.png" width="100%"></a><br><sub>MN 000352 dir7 (link 202383)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000382_1_linkid_279806.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000382_1_linkid_279806.png" width="100%"></a><br><sub>MN 000382 dir1 (link 279806)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000382_5_linkid_601137.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000382_5_linkid_601137.png" width="100%"></a><br><sub>MN 000382 dir5 (link 601137)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000388_1_linkid_3882.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000388_1_linkid_3882.png" width="100%"></a><br><sub>MN 000388 dir1 (link 3882)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000388_5_linkid_3883.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000388_5_linkid_3883.png" width="100%"></a><br><sub>MN 000388 dir5 (link 3883)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000407_3_linkid_573450.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000407_3_linkid_573450.png" width="100%"></a><br><sub>MN 000407 dir3 (link 573450)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000407_7_linkid_573449.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000407_7_linkid_573449.png" width="100%"></a><br><sub>MN 000407 dir7 (link 573449)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000410_1_linkid_241842.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000410_1_linkid_241842.png" width="100%"></a><br><sub>MN 000410 dir1 (link 241842)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000410_5_linkid_241843.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000410_5_linkid_241843.png" width="100%"></a><br><sub>MN 000410 dir5 (link 241843)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000458_3_linkid_305885.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000458_3_linkid_305885.png" width="100%"></a><br><sub>MN 000458 dir3 (link 305885)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000458_7_linkid_305884.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000458_7_linkid_305884.png" width="100%"></a><br><sub>MN 000458 dir7 (link 305884)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000460_3_linkid_615423.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000460_3_linkid_615423.png" width="100%"></a><br><sub>MN 000460 dir3 (link 615423)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000460_7_linkid_615424.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000460_7_linkid_615424.png" width="100%"></a><br><sub>MN 000460 dir7 (link 615424)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000464_3_linkid_334967.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000464_3_linkid_334967.png" width="100%"></a><br><sub>MN 000464 dir3 (link 334967)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000464_7_linkid_209550.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000464_7_linkid_209550.png" width="100%"></a><br><sub>MN 000464 dir7 (link 209550)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000876_1_linkid_183302.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000876_1_linkid_183302.png" width="100%"></a><br><sub>MN 000876 dir1 (link 183302)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000876_5_linkid_183309.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_000876_5_linkid_183309.png" width="100%"></a><br><sub>MN 000876 dir5 (link 183309)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_006461_3_linkid_216921.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_006461_3_linkid_216921.png" width="100%"></a><br><sub>MN 006461 dir3 (link 216921)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_006461_7_linkid_438999.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_006461_7_linkid_438999.png" width="100%"></a><br><sub>MN 006461 dir7 (link 438999)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_009110_1_linkid_86947.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_009110_1_linkid_86947.png" width="100%"></a><br><sub>MN 009110 dir1 (link 86947)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_009110_5_linkid_86958.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_009110_5_linkid_86958.png" width="100%"></a><br><sub>MN 009110 dir5 (link 86958)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_009556_3_linkid_273688.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_009556_3_linkid_273688.png" width="100%"></a><br><sub>MN 009556 dir3 (link 273688)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_009556_7_linkid_273689.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_009556_7_linkid_273689.png" width="100%"></a><br><sub>MN 009556 dir7 (link 273689)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010069_1_linkid_616023.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010069_1_linkid_616023.png" width="100%"></a><br><sub>MN 010069 dir1 (link 616023)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010069_5_linkid_267515.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010069_5_linkid_267515.png" width="100%"></a><br><sub>MN 010069 dir5 (link 267515)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010205_1_linkid_601160.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010205_1_linkid_601160.png" width="100%"></a><br><sub>MN 010205 dir1 (link 601160)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010205_5_linkid_418858.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010205_5_linkid_418858.png" width="100%"></a><br><sub>MN 010205 dir5 (link 418858)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010206_3_linkid_331001.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010206_3_linkid_331001.png" width="100%"></a><br><sub>MN 010206 dir3 (link 331001)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010206_7_linkid_613184.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010206_7_linkid_613184.png" width="100%"></a><br><sub>MN 010206 dir7 (link 613184)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010225_3_linkid_297376.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010225_3_linkid_297376.png" width="100%"></a><br><sub>MN 010225 dir3 (link 297376)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010225_7_linkid_118544.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010225_7_linkid_118544.png" width="100%"></a><br><sub>MN 010225 dir7 (link 118544)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010310_1_linkid_2872.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010310_1_linkid_2872.png" width="100%"></a><br><sub>MN 010310 dir1 (link 2872)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010310_5_linkid_2225.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010310_5_linkid_2225.png" width="100%"></a><br><sub>MN 010310 dir5 (link 2225)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010338_1_linkid_63207.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010338_1_linkid_63207.png" width="100%"></a><br><sub>MN 010338 dir1 (link 63207)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010338_5_linkid_560915.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010338_5_linkid_560915.png" width="100%"></a><br><sub>MN 010338 dir5 (link 560915)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010390_1_linkid_616521.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010390_1_linkid_616521.png" width="100%"></a><br><sub>MN 010390 dir1 (link 616521)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010390_5_linkid_397204.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010390_5_linkid_397204.png" width="100%"></a><br><sub>MN 010390 dir5 (link 397204)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010398_3_linkid_389891.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010398_3_linkid_389891.png" width="100%"></a><br><sub>MN 010398 dir3 (link 389891)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010398_7_linkid_256564.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010398_7_linkid_256564.png" width="100%"></a><br><sub>MN 010398 dir7 (link 256564)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010454_1_linkid_112768.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010454_1_linkid_112768.png" width="100%"></a><br><sub>MN 010454 dir1 (link 112768)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010454_5_linkid_529043.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010454_5_linkid_529043.png" width="100%"></a><br><sub>MN 010454 dir5 (link 529043)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010730_1_linkid_133075.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010730_1_linkid_133075.png" width="100%"></a><br><sub>MN 010730 dir1 (link 133075)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010730_5_linkid_192643.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010730_5_linkid_192643.png" width="100%"></a><br><sub>MN 010730 dir5 (link 192643)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010794_3_linkid_553222.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010794_3_linkid_553222.png" width="100%"></a><br><sub>MN 010794 dir3 (link 553222)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010794_7_linkid_96972.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010794_7_linkid_96972.png" width="100%"></a><br><sub>MN 010794 dir7 (link 96972)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010800_3_linkid_560822.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010800_3_linkid_560822.png" width="100%"></a><br><sub>MN 010800 dir3 (link 560822)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010800_7_linkid_363641.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010800_7_linkid_363641.png" width="100%"></a><br><sub>MN 010800 dir7 (link 363641)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010808_1_linkid_24616.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010808_1_linkid_24616.png" width="100%"></a><br><sub>MN 010808 dir1 (link 24616)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010808_5_linkid_221467.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010808_5_linkid_221467.png" width="100%"></a><br><sub>MN 010808 dir5 (link 221467)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010830_1_linkid_50755.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010830_1_linkid_50755.png" width="100%"></a><br><sub>MN 010830 dir1 (link 50755)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010830_5_linkid_595594.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010830_5_linkid_595594.png" width="100%"></a><br><sub>MN 010830 dir5 (link 595594)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010840_3_linkid_443713.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010840_3_linkid_443713.png" width="100%"></a><br><sub>MN 010840 dir3 (link 443713)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010840_7_linkid_557805.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010840_7_linkid_557805.png" width="100%"></a><br><sub>MN 010840 dir7 (link 557805)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010899_3_linkid_39168.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010899_3_linkid_39168.png" width="100%"></a><br><sub>MN 010899 dir3 (link 39168)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010899_7_linkid_620177.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010899_7_linkid_620177.png" width="100%"></a><br><sub>MN 010899 dir7 (link 620177)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010919_3_linkid_346960.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010919_3_linkid_346960.png" width="100%"></a><br><sub>MN 010919 dir3 (link 346960)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010919_7_linkid_458289.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_010919_7_linkid_458289.png" width="100%"></a><br><sub>MN 010919 dir7 (link 458289)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011191_3_linkid_106635.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011191_3_linkid_106635.png" width="100%"></a><br><sub>MN 011191 dir3 (link 106635)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011191_7_linkid_463621.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011191_7_linkid_463621.png" width="100%"></a><br><sub>MN 011191 dir7 (link 463621)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011196_3_linkid_325306.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011196_3_linkid_325306.png" width="100%"></a><br><sub>MN 011196 dir3 (link 325306)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011196_7_linkid_603939.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011196_7_linkid_603939.png" width="100%"></a><br><sub>MN 011196 dir7 (link 603939)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011202_3_linkid_595016.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011202_3_linkid_595016.png" width="100%"></a><br><sub>MN 011202 dir3 (link 595016)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011202_7_linkid_80751.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011202_7_linkid_80751.png" width="100%"></a><br><sub>MN 011202 dir7 (link 80751)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011205_3_linkid_114022.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011205_3_linkid_114022.png" width="100%"></a><br><sub>MN 011205 dir3 (link 114022)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011205_7_linkid_304624.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011205_7_linkid_304624.png" width="100%"></a><br><sub>MN 011205 dir7 (link 304624)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011228_1_linkid_124719.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011228_1_linkid_124719.png" width="100%"></a><br><sub>MN 011228 dir1 (link 124719)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011228_5_linkid_120543.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011228_5_linkid_120543.png" width="100%"></a><br><sub>MN 011228 dir5 (link 120543)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011236_3_linkid_441455.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011236_3_linkid_441455.png" width="100%"></a><br><sub>MN 011236 dir3 (link 441455)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011236_7_linkid_117433.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011236_7_linkid_117433.png" width="100%"></a><br><sub>MN 011236 dir7 (link 117433)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011238_3_linkid_501898.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011238_3_linkid_501898.png" width="100%"></a><br><sub>MN 011238 dir3 (link 501898)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011238_7_linkid_458183.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011238_7_linkid_458183.png" width="100%"></a><br><sub>MN 011238 dir7 (link 458183)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011273_1_linkid_457837.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011273_1_linkid_457837.png" width="100%"></a><br><sub>MN 011273 dir1 (link 457837)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011273_5_linkid_527132.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011273_5_linkid_527132.png" width="100%"></a><br><sub>MN 011273 dir5 (link 527132)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011280_1_linkid_24580.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011280_1_linkid_24580.png" width="100%"></a><br><sub>MN 011280 dir1 (link 24580)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011280_5_linkid_58875.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011280_5_linkid_58875.png" width="100%"></a><br><sub>MN 011280 dir5 (link 58875)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011283-p2_7_linkid_314520.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011283-p2_7_linkid_314520.png" width="100%"></a><br><sub>MN 011283-p2 dir7 (link 314520)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011283_3_linkid_102956.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011283_3_linkid_102956.png" width="100%"></a><br><sub>MN 011283 dir3 (link 102956)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011283_7_linkid_500467.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011283_7_linkid_500467.png" width="100%"></a><br><sub>MN 011283 dir7 (link 500467)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011338_3_linkid_303952.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011338_3_linkid_303952.png" width="100%"></a><br><sub>MN 011338 dir3 (link 303952)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011338_7_linkid_331287.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011338_7_linkid_331287.png" width="100%"></a><br><sub>MN 011338 dir7 (link 331287)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011464_1_linkid_605591.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011464_1_linkid_605591.png" width="100%"></a><br><sub>MN 011464 dir1 (link 605591)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011464_5_linkid_92471.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011464_5_linkid_92471.png" width="100%"></a><br><sub>MN 011464 dir5 (link 92471)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011510_1_linkid_21307.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011510_1_linkid_21307.png" width="100%"></a><br><sub>MN 011510 dir1 (link 21307)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011510_5_linkid_331807.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011510_5_linkid_331807.png" width="100%"></a><br><sub>MN 011510 dir5 (link 331807)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011516_1_linkid_397091.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011516_1_linkid_397091.png" width="100%"></a><br><sub>MN 011516 dir1 (link 397091)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011516_5_linkid_558831.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011516_5_linkid_558831.png" width="100%"></a><br><sub>MN 011516 dir5 (link 558831)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011517_1_linkid_466434.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011517_1_linkid_466434.png" width="100%"></a><br><sub>MN 011517 dir1 (link 466434)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011517_5_linkid_109829.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011517_5_linkid_109829.png" width="100%"></a><br><sub>MN 011517 dir5 (link 109829)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011726-p2_7_linkid_20661.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011726-p2_7_linkid_20661.png" width="100%"></a><br><sub>MN 011726-p2 dir7 (link 20661)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011726_3_linkid_460281.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011726_3_linkid_460281.png" width="100%"></a><br><sub>MN 011726 dir3 (link 460281)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011726_7_linkid_460280.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011726_7_linkid_460280.png" width="100%"></a><br><sub>MN 011726 dir7 (link 460280)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011747_3_linkid_194060.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011747_3_linkid_194060.png" width="100%"></a><br><sub>MN 011747 dir3 (link 194060)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011747_7_linkid_592946.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011747_7_linkid_592946.png" width="100%"></a><br><sub>MN 011747 dir7 (link 592946)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011749_3_linkid_274038.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011749_3_linkid_274038.png" width="100%"></a><br><sub>MN 011749 dir3 (link 274038)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011749_7_linkid_274086.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011749_7_linkid_274086.png" width="100%"></a><br><sub>MN 011749 dir7 (link 274086)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011759_1_linkid_149804.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011759_1_linkid_149804.png" width="100%"></a><br><sub>MN 011759 dir1 (link 149804)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011759_5_linkid_184969.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_011759_5_linkid_184969.png" width="100%"></a><br><sub>MN 011759 dir5 (link 184969)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_042507_3_linkid_481141.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_042507_3_linkid_481141.png" width="100%"></a><br><sub>MN 042507 dir3 (link 481141)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_042507_7_linkid_480537.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_27_042507_7_linkid_480537.png" width="100%"></a><br><sub>MN 042507 dir7 (link 480537)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_470102_3_linkid_635880.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_470102_3_linkid_635880.png" width="100%"></a><br><sub>WI 470102 dir3 (link 635880)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_470102_7_linkid_635881.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_470102_7_linkid_635881.png" width="100%"></a><br><sub>WI 470102 dir7 (link 635881)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550002_3_linkid_437236.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550002_3_linkid_437236.png" width="100%"></a><br><sub>WI 550002 dir3 (link 437236)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550002_7_linkid_326038.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550002_7_linkid_326038.png" width="100%"></a><br><sub>WI 550002 dir7 (link 326038)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550006_3_linkid_601842.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550006_3_linkid_601842.png" width="100%"></a><br><sub>WI 550006 dir3 (link 601842)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550006_7_linkid_137592.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550006_7_linkid_137592.png" width="100%"></a><br><sub>WI 550006 dir7 (link 137592)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550008_3_linkid_480452.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550008_3_linkid_480452.png" width="100%"></a><br><sub>WI 550008 dir3 (link 480452)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550008_7_linkid_480451.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550008_7_linkid_480451.png" width="100%"></a><br><sub>WI 550008 dir7 (link 480451)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550153_3_linkid_266598.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550153_3_linkid_266598.png" width="100%"></a><br><sub>WI 550153 dir3 (link 266598)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550153_7_linkid_506892.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550153_7_linkid_506892.png" width="100%"></a><br><sub>WI 550153 dir7 (link 506892)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550154_3_linkid_315440.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550154_3_linkid_315440.png" width="100%"></a><br><sub>WI 550154 dir3 (link 315440)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550154_7_linkid_425888.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550154_7_linkid_425888.png" width="100%"></a><br><sub>WI 550154 dir7 (link 425888)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550216_1_linkid_220380.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550216_1_linkid_220380.png" width="100%"></a><br><sub>WI 550216 dir1 (link 220380)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550216_5_linkid_450419.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550216_5_linkid_450419.png" width="100%"></a><br><sub>WI 550216 dir5 (link 450419)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550880_1_linkid_103381.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550880_1_linkid_103381.png" width="100%"></a><br><sub>WI 550880 dir1 (link 103381)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550880_5_linkid_629789.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/twincities-20261130/evaluation/device_reports/device_FHA_55_550880_5_linkid_629789.png" width="100%"></a><br><sub>WI 550880 dir5 (link 629789)</sub></td>
</tr>
</table>

---

## Optional API keys

`config_used.json` refers to external services. They are **optional**. The pipeline runs
without them, with warnings and some missing data (no live ACS age split). The keys in
this config are **redacted** (`YOUR_..._KEY`). They are free:

| Field in config | Service | Register (free) |
|-----------------|---------|-----------------|
| `data.census_api_key` | U.S. Census API — ACS data | https://api.census.gov/data/key_signup.html |

The truck model and the outside traffic read the public HPMS services of the FHWA and
the NextGen NHTS OD data, which need no key.

**Never commit real keys.**

## Data credit

Map data © OpenStreetMap contributors, available under the
[Open Database License (ODbL)](https://opendatacommons.org/licenses/odbl/).
The road network and the results in this folder use this data. Road data: FHWA Highway
Performance Monitoring System (HPMS), public domain. Long-distance flows: NextGen NHTS
National OD data (FHWA). See [THIRD_PARTY_LICENSES.md](../../THIRD_PARTY_LICENSES.md) for
the other data and software.

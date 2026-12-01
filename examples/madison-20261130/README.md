> Full results (report, figures and data): [TAREEK-examples/madison-20261130](https://github.com/jalal1/TAREEK-examples/tree/main/madison-20261130)

# Madison, WI experiment — 2026-11-30

A full Tareek run for Dane County (Madison), compared against FHA directional traffic
counts. It has the same count-fit changes as the
[Twin Cities example of the same day](../twincities-20261130/): work trip lengths from
the survey, trips during work, traffic that crosses the region boundary, a full truck
model, and signal delay. It replaces [madison-20260928](../madison-20260928/) as the
reference run.

- **Experiment ID:** `mad_k115_hl_ext_y24_10iter`
- **Region:** 1 Wisconsin county — Dane (`55025`, Madison)
- **Scaling factor:** `0.25` (25% population sample) · **MATSim iterations:** 10 · **Mobsim:** `hermes` (MATSim 2025.0)
- **Demand:** person-first, NHTS 2022 · **Knobs:** `work_scaling_multiplier` 1.15, `nonwork_trip_share` 1.15
- **Outside traffic:** on (visitors, residents who go out, through cars)
- **Trucks:** truck model on (boundary, through and internal trucks), HPMS road data of 2024
- **Runtime:** ~23 min total (plans 6 min, MATSim 13 min, evaluation 3.5 min) on a 16-CPU server (14 threads)

> **Road data year.** This run used the HPMS road data of **2024**. Tareek now uses the
> data of 2025 by default. For Wisconsin the two years give nearly the same truck shares
> (single-unit trucks 3.6-4.1% of the interstate traffic in every year), so the effect
> on this run is small.

---

## Full report

**[`report.html`](https://jalal1.github.io/TAREEK-Examples/madison-20261130/report.html)** is the complete experiment report: the verdict, the
demand check against the household survey, the count validation, the trucks, and all the
evaluation figures. It loads its images from the `evaluation/` folder next to it.

> **How to open it:** [view the report online](https://jalal1.github.io/TAREEK-Examples/madison-20261130/report.html). To view it offline, clone
> [TAREEK-Examples](https://github.com/jalal1/TAREEK-Examples) (or download it as a ZIP file) and open
> `madison-20261130/report.html` in a web browser. Keep the `evaluation/` folder next to
> `report.html`, because the report loads its images from it.

To make the same report for your own run:

```bash
python scripts/experiment_report.py experiments/<experiment-id> --no-pdf --link-images
```

---

## What is new in this run

| Change | Previous example | This run |
|--------|------------------|----------|
| Work trip length | from the census job flows (LODES) only | the LODES flows are balanced to the survey home-to-work distances (`od_matrix.distance_calibration`) |
| Trips during work | part of the work activity | their own activity, `WorkRelated` (`plan_generation.work_related_stops`) |
| Traffic across the region boundary | boundary commuters moved to the boundary (`boundary_policy` `anchor`) | an outside traffic stream: visitors, residents who go out, and through cars, from the NextGen NHTS long-distance flows (`external`); `boundary_policy` `drop` |
| Level of the outside traffic | — | the HPMS car volume on the boundary roads: ×1.32 the NextGen flows (`external.total_source` `stations`) |
| Trucks | boundary trucks only, `demand_scale` 0.3 | boundary, through and internal trucks (`freight.model` `trucks`); the internal level is the HPMS truck-km of the county |
| Road data (HPMS) | the national 2020 view | the FHWA Wisconsin data set of 2024; the two-way AADT is halved for each direction |
| Signal delay | none | free speed × 0.7 on city arterials (`network.signal_speed_factor`) |
| Demand knobs | `work_scaling_multiplier` 1.1, `nonwork_trip_share` **1.8** | **1.15** and **1.15** (a correction for trips that people do not report in the survey) |
| Count stations | **10** directional counts | **53** directional counts (stations found by location, not by the county code of the count file) |

Other changes since the previous example are also in this run: car passengers as the
`ride` mode and the `school_bus` mode, stop distances from the survey, and the non-work
knob no longer scales school trips.

The previous example had only 10 counts, because the count file gives the wrong county
code to many Dane County stations. With 53 counts the results are much more certain.

### Outside traffic

39,485 agents (21% of all agents) cross the county boundary: 18,402 visitors, 13,819
residents who go out and come back, and 7,264 through cars. A visitor goes out on the
road on which it came in. The trip times come from survey car tours of the same length.
The level comes from the HPMS car volume at the 106 boundary stations (158,327 car
crossings per weekday, against 120,343 from NextGen).

### Trucks

39,742 truck trips: 4,974 inbound, 5,022 outbound, 1,525 through and 28,221 internal.
The internal level makes the planned truck-km equal to the HPMS truck-km of the county:
1.10 million single-unit and 1.67 million combination truck-km per day (2024 data). The
truck shares of the HPMS data agree with the Wisconsin vehicle-class counts (TMAS) on
the same roads.

---

## How to reproduce

This run used [`config_used.json`](config_used.json). To run it again, copy the config
into the `config/` folder and start it:

```bash
# from the repository root, with the virtualenv activated
cp examples/madison-20261130/config_used.json config/madison.json
python run_experiment.py --config config/madison.json
```

Before you start, change these values in the config for your machine:

| Field | Value in this run | Change to |
|-------|-------------------|-----------|
| `data.data_dir` | server path | `"../data"`, or set the `TAREEK_DATA_DIR` environment variable |
| `matsim.heap_size_gb` | 40 | less than your RAM |
| `plan_generation.num_processes` | 14 | your CPU count, or less |

To use the same road data year as this run, add `"freight": {"hpms": {"year": 2024}}`
to the config. Without it, Tareek reads the 2025 data.

Output goes to `experiments/<experiment-id>/`. The large files (`network.xml`,
`plans.xml`, the MATSim `output/` folder) are **not** in this folder. The run above
makes them again from the config. The first run downloads the HPMS road data of
Wisconsin; later runs use the cache in `data/hpms`.

The MATSim output of this run (events, count graphs) was not kept, so this example has
no `matsim_output/` or `graphs/` folder.

For the setup steps, see the **[project README](https://github.com/jalal1/TAREEK#quick-start)**. The API
keys in the config are **optional** — see [Optional API keys](#optional-api-keys).

---

## Configuration

- [`config_used.json`](config_used.json) — the full Tareek config for this run
- [`config.xml`](config.xml) — the MATSim config that Tareek made
- [`counts.xml`](https://github.com/jalal1/TAREEK-examples/blob/main/madison-20261130/counts.xml) — the observed counts given to MATSim
- [`matched_devices.csv`](https://github.com/jalal1/TAREEK-examples/blob/main/madison-20261130/matched_devices.csv) — FHA count devices matched to network links
- [`demand_budget.json`](https://github.com/jalal1/TAREEK-examples/blob/main/madison-20261130/demand_budget.json) — the person-first demand budget
- [`external_summary.json`](https://github.com/jalal1/TAREEK-examples/blob/main/madison-20261130/external_summary.json) — the outside traffic: stations, level, agents
- [`freight_summary.json`](https://github.com/jalal1/TAREEK-examples/blob/main/madison-20261130/freight_summary.json) — the truck model: stations, levels, trips
- [`od_matrix_diagnostics.json`](https://github.com/jalal1/TAREEK-examples/blob/main/madison-20261130/od_matrix_diagnostics.json) — checks on the work OD matrix
- [`experiment_summary.json`](https://github.com/jalal1/TAREEK-examples/blob/main/madison-20261130/experiment_summary.json) — the full machine-readable run summary
- [`experiment_20261130_213420.log`](https://github.com/jalal1/TAREEK-examples/blob/main/madison-20261130/experiment_20261130_213420.log) — the run log

### Key parameters

| Parameter | Value | Notes |
|-----------|-------|-------|
| `scaling_factor` (population) | **0.25** | 25% sample of the full population |
| MATSim iterations | **10** | innovation stops after iteration 8 |
| `matsim.version` | `matsim_25` | MATSim 2025.0 |
| `controller.mobsim` | **hermes** | `hermes.endTime` 36:00:00 |
| `flowCapacityFactor` | 0.25 | equal to the scaling factor, copied to hermes |
| `storageCapacityFactor` | 0.30 | 1.2 × the flow factor, copied to hermes |
| `countsScaleFactor` | 4.0 | 1 / flowCapacityFactor |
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
| Total population (Dane County) | 561,335 |
| Agents simulated | 186,023 (36,731 work · 70,065 non-work · 39,485 outside · 39,742 trucks) |
| Stuck agents | 96 |
| Network | 36,066 nodes · 81,752 links |
| Generated mode split (legs) | car 77.0% · ride 15.2% · school bus 4.4% · pt 1.9% · walk 1.4% |

---

## Headline results

Simulated against observed link volumes at **53 directional counts** (1,272
station-hours). Values are MATSim's count comparison, the average of iterations 1-10.

| Metric | Value | Target | Status |
|--------|------:|--------|:------:|
| **Overall volume (sim/obs)** | **0.930** | 1.0 ± 0.10 | PASS |
| Volume level (interquartile mean) | 0.875 | 1.0 ± 0.10 | CHECK |
| Per-station ratio CV | 0.309 | < 0.35 | PASS |
| Correlation (sim vs obs) | 0.965 | > 0.85 | PASS |
| % hourly counts with GEH < 5 | 51.6% | > 85% | CHECK |
| MAE / RMSE | 184 / 308 veh/h | | |

### Against the previous example

On the **10 directional counts that both runs have** (the same counts and hours):

| Metric | madison-20260928 | This run |
|--------|-----------------:|---------:|
| Overall volume | 0.813 | **1.025** |
| Per-station CV | **0.156** | 0.262 |
| Correlation | 0.972 | **0.994** |
| GEH < 5 | 41.2% | **67.1%** |
| MAE | 245 veh/h | **113 veh/h** |

The spread between these 10 counts is larger than before, but each other measure is
better. The previous example had a non-work knob of 1.8; this run has 1.15.

### Time of day

| Block | Hours | Previous example (10 counts) | This run (10 counts) | This run (all 53) |
|-------|-------|----------------------------:|---------------------:|------------------:|
| Night | 0–3 | 0.47 | 0.74 | 0.68 |
| Morning | 4–9 | 1.06 | 1.07 | 0.95 |
| Midday | 10–17 | 0.73 | **1.00** | 0.90 |
| Evening | 18–23 | 0.69 | **1.05** | 1.00 |

On all 53 counts, the morning, midday and evening are between 0.90 and 1.00. The midday
and evening gaps of the previous example are closed.

### Demand against the survey (NHTS 2022)

| Quantity | Simulated | NHTS 2022 | Ratio |
|----------|----------:|----------:|------:|
| Trips per person per day | 2.27 | 2.82 | 0.81 |
| Median trip length (after the 1.25 network correction) | | | 0.94 |
| Mean trip length (after the 1.25 network correction) | | | 0.82 |
| Distance travelled per person | | | 0.66 |
| Car share (driver) | 77.4% | 64.1% | +13.3 pp |
| Ride share (passenger) | 15.2% | 23.3% | −8.0 pp |
| Transit share | 1.3% | 1.5% | −0.2 pp |

The residents of Dane County make fewer and shorter trips than the national survey
average. The counts are still near 1.0, because the outside traffic and the trucks are a
large part of the traffic in a single county.

### Where the error is

| | |
|---|---|
| ![Station ratios](https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/station_ratio_dotplot.png) | ![Hourly error](https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/hourly_relative_error_box.png) |
| Sim/obs ratio per station, sorted | Signed relative error per hour, all stations |

- 30 of the 53 counts are below 0.9, 16 are between 0.9 and 1.1, and 7 are above 1.1.
- More figures are in [`evaluation/`](https://github.com/jalal1/TAREEK-examples/tree/main/madison-20261130/evaluation/). The full set, with captions, is in
  [`report.html`](https://jalal1.github.io/TAREEK-Examples/madison-20261130/report.html).

Data: [`evaluation/volume_comparison.csv`](https://github.com/jalal1/TAREEK-examples/blob/main/madison-20261130/evaluation/volume_comparison.csv) (per hour,
per station)

---

## Per-device count reports

Observed and simulated hourly profiles for each matched count direction
(`dir` = FHA direction code, `link` = matched network link). Click a thumbnail to see
it at full size.

<table>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130001_3_linkid_71579.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130001_3_linkid_71579.png" width="100%"></a><br><sub>WI 130001 dir3 (link 71579)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130001_7_linkid_60934.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130001_7_linkid_60934.png" width="100%"></a><br><sub>WI 130001 dir7 (link 60934)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130006_1_linkid_19112.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130006_1_linkid_19112.png" width="100%"></a><br><sub>WI 130006 dir1 (link 19112)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130006_5_linkid_31519.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130006_5_linkid_31519.png" width="100%"></a><br><sub>WI 130006 dir5 (link 31519)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130008_3_linkid_20610.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130008_3_linkid_20610.png" width="100%"></a><br><sub>WI 130008 dir3 (link 20610)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130008_7_linkid_25083.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130008_7_linkid_25083.png" width="100%"></a><br><sub>WI 130008 dir7 (link 25083)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130010_3_linkid_53560.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130010_3_linkid_53560.png" width="100%"></a><br><sub>WI 130010 dir3 (link 53560)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130010_7_linkid_968.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130010_7_linkid_968.png" width="100%"></a><br><sub>WI 130010 dir7 (link 968)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130011_3_linkid_81215.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130011_3_linkid_81215.png" width="100%"></a><br><sub>WI 130011 dir3 (link 81215)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130011_7_linkid_74729.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130011_7_linkid_74729.png" width="100%"></a><br><sub>WI 130011 dir7 (link 74729)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130012_1_linkid_36270.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130012_1_linkid_36270.png" width="100%"></a><br><sub>WI 130012 dir1 (link 36270)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130012_5_linkid_36271.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130012_5_linkid_36271.png" width="100%"></a><br><sub>WI 130012 dir5 (link 36271)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130021_1_linkid_17136.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130021_1_linkid_17136.png" width="100%"></a><br><sub>WI 130021 dir1 (link 17136)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130021_5_linkid_34201.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130021_5_linkid_34201.png" width="100%"></a><br><sub>WI 130021 dir5 (link 34201)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130123_3_linkid_73642.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130123_3_linkid_73642.png" width="100%"></a><br><sub>WI 130123 dir3 (link 73642)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130123_7_linkid_78564.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130123_7_linkid_78564.png" width="100%"></a><br><sub>WI 130123 dir7 (link 78564)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130197_3_linkid_15610.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130197_3_linkid_15610.png" width="100%"></a><br><sub>WI 130197 dir3 (link 15610)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130197_7_linkid_17465.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130197_7_linkid_17465.png" width="100%"></a><br><sub>WI 130197 dir7 (link 17465)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130215_1_linkid_40760.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130215_1_linkid_40760.png" width="100%"></a><br><sub>WI 130215 dir1 (link 40760)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130215_5_linkid_31990.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130215_5_linkid_31990.png" width="100%"></a><br><sub>WI 130215 dir5 (link 31990)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130259_1_linkid_56408.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130259_1_linkid_56408.png" width="100%"></a><br><sub>WI 130259 dir1 (link 56408)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130259_5_linkid_66473.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130259_5_linkid_66473.png" width="100%"></a><br><sub>WI 130259 dir5 (link 66473)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130281_3_linkid_13449.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130281_3_linkid_13449.png" width="100%"></a><br><sub>WI 130281 dir3 (link 13449)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130281_7_linkid_46772.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130281_7_linkid_46772.png" width="100%"></a><br><sub>WI 130281 dir7 (link 46772)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130377_3_linkid_48715.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130377_3_linkid_48715.png" width="100%"></a><br><sub>WI 130377 dir3 (link 48715)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130387_3_linkid_65160.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130387_3_linkid_65160.png" width="100%"></a><br><sub>WI 130387 dir3 (link 65160)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130387_7_linkid_6996.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130387_7_linkid_6996.png" width="100%"></a><br><sub>WI 130387 dir7 (link 6996)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130427_1_linkid_11743.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130427_1_linkid_11743.png" width="100%"></a><br><sub>WI 130427 dir1 (link 11743)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130427_5_linkid_11744.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130427_5_linkid_11744.png" width="100%"></a><br><sub>WI 130427 dir5 (link 11744)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130587_3_linkid_38436.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130587_3_linkid_38436.png" width="100%"></a><br><sub>WI 130587 dir3 (link 38436)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130587_7_linkid_38956.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130587_7_linkid_38956.png" width="100%"></a><br><sub>WI 130587 dir7 (link 38956)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130604_1_linkid_31984.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130604_1_linkid_31984.png" width="100%"></a><br><sub>WI 130604 dir1 (link 31984)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130604_5_linkid_42243.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_130604_5_linkid_42243.png" width="100%"></a><br><sub>WI 130604 dir5 (link 42243)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_131565_3_linkid_35663.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_131565_3_linkid_35663.png" width="100%"></a><br><sub>WI 131565 dir3 (link 35663)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_131565_7_linkid_23009.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_131565_7_linkid_23009.png" width="100%"></a><br><sub>WI 131565 dir7 (link 23009)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_131576_1_linkid_44151.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_131576_1_linkid_44151.png" width="100%"></a><br><sub>WI 131576 dir1 (link 44151)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_131576_5_linkid_44152.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_131576_5_linkid_44152.png" width="100%"></a><br><sub>WI 131576 dir5 (link 44152)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_131959_1_linkid_46429.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_131959_1_linkid_46429.png" width="100%"></a><br><sub>WI 131959 dir1 (link 46429)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_131959_5_linkid_46430.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_131959_5_linkid_46430.png" width="100%"></a><br><sub>WI 131959 dir5 (link 46430)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136051_3_linkid_66314.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136051_3_linkid_66314.png" width="100%"></a><br><sub>WI 136051 dir3 (link 66314)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136051_7_linkid_66313.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136051_7_linkid_66313.png" width="100%"></a><br><sub>WI 136051 dir7 (link 66313)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136053_3_linkid_39166.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136053_3_linkid_39166.png" width="100%"></a><br><sub>WI 136053 dir3 (link 39166)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136053_7_linkid_39165.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136053_7_linkid_39165.png" width="100%"></a><br><sub>WI 136053 dir7 (link 39165)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136055_1_linkid_57267.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136055_1_linkid_57267.png" width="100%"></a><br><sub>WI 136055 dir1 (link 57267)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136055_5_linkid_57387.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136055_5_linkid_57387.png" width="100%"></a><br><sub>WI 136055 dir5 (link 57387)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136056_1_linkid_22928.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136056_1_linkid_22928.png" width="100%"></a><br><sub>WI 136056 dir1 (link 22928)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136056_5_linkid_74583.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136056_5_linkid_74583.png" width="100%"></a><br><sub>WI 136056 dir5 (link 74583)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136109_1_linkid_62562.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136109_1_linkid_62562.png" width="100%"></a><br><sub>WI 136109 dir1 (link 62562)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136109_5_linkid_59976.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136109_5_linkid_59976.png" width="100%"></a><br><sub>WI 136109 dir5 (link 59976)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136113_3_linkid_42061.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136113_3_linkid_42061.png" width="100%"></a><br><sub>WI 136113 dir3 (link 42061)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136113_7_linkid_79793.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136113_7_linkid_79793.png" width="100%"></a><br><sub>WI 136113 dir7 (link 79793)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136130_1_linkid_53670.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136130_1_linkid_53670.png" width="100%"></a><br><sub>WI 136130 dir1 (link 53670)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136130_5_linkid_61221.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261130/evaluation/device_reports/device_FHA_55_136130_5_linkid_61221.png" width="100%"></a><br><sub>WI 136130 dir5 (link 61221)</sub></td>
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

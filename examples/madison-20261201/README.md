> Full results (report, figures and data): [TAREEK-examples/madison-20261201](https://github.com/jalal1/TAREEK-examples/tree/main/madison-20261201)

# Madison, WI experiment — 2026-12-01

A full Tareek run for Dane County (Madison), compared against FHA directional traffic
counts. It is the [Madison run of 2026-11-30](../madison-20261130/) again, now with the
one parameter set that all regions share (the same as the
[Birmingham example of the same day](../birmingham-20261201/)), MATSim 2026.0 and the
HPMS road data of 2025. It replaces [madison-20261130](../madison-20261130/) as the
reference run.

- **Experiment ID:** `mad_std_25_10iter`
- **Region:** 1 Wisconsin county — Dane (`55025`, Madison)
- **Scaling factor:** `0.25` (25% population sample) · **MATSim iterations:** 10 · **Mobsim:** `hermes` (MATSim 2026.0, Java 25)
- **Demand:** person-first, NHTS 2022 · **Knobs:** `work_scaling_multiplier` 1.15, `nonwork_trip_share` 1.15
- **Outside traffic:** on (visitors, residents who go out, through cars)
- **Trucks:** truck model on (boundary, through and internal trucks), HPMS road data of 2025
- **Runtime:** ~22 min total (plans 6 min, MATSim 11 min, evaluation 4 min) on a 16-CPU server (14 threads)

---

## Full report

**[`report.html`](https://jalal1.github.io/TAREEK-Examples/madison-20261201/report.html)** is the complete experiment report: the verdict, the
demand check against the household survey, the count validation, the trucks, and all the
evaluation figures. It loads its images from the `evaluation/` folder next to it.

> **How to open it:** [view the report online](https://jalal1.github.io/TAREEK-Examples/madison-20261201/report.html). To view it offline, clone
> [TAREEK-Examples](https://github.com/jalal1/TAREEK-Examples) (or download it as a ZIP file) and open
> `madison-20261201/report.html` in a web browser. Keep the `evaluation/` folder next to
> `report.html`, because the report loads its images from it.

To make the same report for your own run:

```bash
python scripts/experiment_report.py experiments/<experiment-id> --no-pdf --link-images
```

---

## What is new in this run

Against the [run of 2026-11-30](../madison-20261130/), only the parameters changed. The
model parts are the same.

| Change | Run of 2026-11-30 | This run |
|--------|-------------------|----------|
| Destination weights | none (all places equal) | the shared set: brands, shop types and school types |
| School `alpha` | 0.1 | 0.15 |
| Non-work distance decay `beta` | fixed (2.0; school 1.8) | `"auto"` (from the survey trip lengths) |
| Road data (HPMS) | Wisconsin 2024 | Wisconsin **2025** |
| MATSim | 2025.0 (Java 21) | **2026.0** (Java 25), one thread per events handler |

Against the first Madison example ([madison-20260928](../madison-20260928/)), this run
also has all the count-fit changes of November 2026: work trip lengths from the survey,
trips during work, the outside traffic stream with its level from the HPMS boundary
roads, the truck model, signal delay, the two-way HPMS halving, knobs of 1.15 (before:
1.1 and 1.8), and 53 counts (before: 10). See the
[README of the 2026-11-30 run](../madison-20261130/) for the full table.

### Outside traffic

40,489 agents (23% of all agents) cross the county boundary: 18,872 visitors, 14,173
residents who go out and come back, and 7,444 through cars. The level comes from the
HPMS car volume at the 106 boundary stations (162,317 car crossings per weekday,
against 120,343 from NextGen: ×1.35).

### Trucks

30,227 truck trips: 5,009 inbound, 5,012 outbound, 1,515 through and 18,691 internal.
The internal level makes the planned truck-km equal to the HPMS truck-km of the county:
0.86 million single-unit and 1.44 million combination truck-km per day (2025 data;
the 2024 data gave 1.10 and 1.67 million).

---

## How to reproduce

This run used [`config_used.json`](config_used.json). To run it again, copy the config
into the `config/` folder and start it:

```bash
# from the repository root, with the virtualenv activated
cp examples/madison-20261201/config_used.json config/madison.json
python run_experiment.py --config config/madison.json
```

Before you start, change these values in the config for your machine:

| Field | Value in this run | Change to |
|-------|-------------------|-----------|
| `data.data_dir` | server path | `"../data"`, or set the `TAREEK_DATA_DIR` environment variable |
| `matsim.java_executable` | server path to Java 25 | your Java 25 (or remove it and set `TAREEK_JAVA_25`) |
| `matsim.heap_size_gb` | 40 | less than your RAM |
| `plan_generation.num_processes` | 14 | your CPU count, or less |

MATSim 2026.0 needs Java 25 and its library folder:
`python scripts/install_matsim.py matsim_2026`.

Output goes to `experiments/<experiment-id>/`. The large files (`network.xml`,
`plans.xml`, the MATSim `output/` folder) are **not** in this folder. The run above
makes them again from the config. The first run downloads the HPMS road data of
Wisconsin; later runs use the cache in `data/hpms`.

For the setup steps, see the **[project README](https://github.com/jalal1/TAREEK#quick-start)**. The API
keys in the config are **optional** — see [Optional API keys](#optional-api-keys).

---

## Configuration

- [`config_used.json`](config_used.json) — the full Tareek config for this run
- [`config.xml`](config.xml) — the MATSim config that Tareek made
- [`counts.xml`](https://github.com/jalal1/TAREEK-examples/blob/main/madison-20261201/counts.xml) — the observed counts given to MATSim
- [`matched_devices.csv`](https://github.com/jalal1/TAREEK-examples/blob/main/madison-20261201/matched_devices.csv) — FHA count devices matched to network links
- [`demand_budget.json`](https://github.com/jalal1/TAREEK-examples/blob/main/madison-20261201/demand_budget.json) — the person-first demand budget
- [`external_summary.json`](https://github.com/jalal1/TAREEK-examples/blob/main/madison-20261201/external_summary.json) — the outside traffic: stations, level, agents
- [`freight_summary.json`](https://github.com/jalal1/TAREEK-examples/blob/main/madison-20261201/freight_summary.json) — the truck model: stations, levels, trips
- [`od_matrix_diagnostics.json`](https://github.com/jalal1/TAREEK-examples/blob/main/madison-20261201/od_matrix_diagnostics.json) — checks on the work OD matrix
- [`experiment_summary.json`](https://github.com/jalal1/TAREEK-examples/blob/main/madison-20261201/experiment_summary.json) — the full machine-readable run summary
- [`experiment_20261201_032605.log`](https://github.com/jalal1/TAREEK-examples/blob/main/madison-20261201/experiment_20261201_032605.log) — the run log

### Key parameters

| Parameter | Value | Notes |
|-----------|-------|-------|
| `scaling_factor` (population) | **0.25** | 25% sample of the full population |
| MATSim iterations | **10** | innovation stops after iteration 8 |
| `matsim.version` | `matsim_2026` | MATSim 2026.0 |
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
| Agents simulated | 177,518 (36,731 work · 70,071 non-work · 40,489 outside · 30,227 trucks) |
| Stuck agents | 110 |
| Network | 36,066 nodes · 81,752 links |
| Generated mode split (legs) | car 76.9% · ride 15.6% · school bus 4.6% · pt 1.9% · walk 1.0% |

---

## Headline results

Simulated against observed link volumes at **53 directional counts** (1,272
station-hours). Values are MATSim's count comparison, the average of iterations 1-10.

| Metric | Value | Target | Status |
|--------|------:|--------|:------:|
| **Overall volume (sim/obs)** | **1.003** | 1.0 ± 0.10 | PASS |
| Volume level (interquartile mean) | 0.952 | 1.0 ± 0.10 | PASS |
| Per-station ratio CV | 0.305 | < 0.35 | PASS |
| Correlation (sim vs obs) | 0.962 | > 0.85 | PASS |
| % hourly counts with GEH < 5 | 50.2% | > 85% | CHECK |
| MAE / RMSE | 195 / 325 veh/h | | |

### Against the earlier Madison runs

| Metric | madison-20260928 (10 counts) | This run (same 10) | madison-20261130 (53 counts) | This run (same 53) |
|--------|----:|----:|----:|----:|
| Overall volume | 0.813 | 1.117 | 0.930 | **1.003** |
| Per-station CV | **0.156** | 0.263 | 0.312 | 0.308 |
| Correlation | 0.972 | **0.990** | 0.965 | 0.962 |
| GEH < 5 | 41.2% | **54.2%** | 51.4% | 50.0% |
| MAE | 245 veh/h | **184 veh/h** | 184 veh/h | 195 veh/h |

### Time of day

| Block | Hours | madison-20261130 (53 counts) | This run (53 counts) |
|-------|-------|----:|----:|
| Night | 0–3 | 0.68 | 0.61 |
| Morning | 4–9 | 0.95 | **1.03** |
| Midday | 10–17 | 0.90 | **0.98** |
| Evening | 18–23 | 1.00 | 1.07 |

The total went from 0.93 to 1.00, although there are fewer trucks (the 2025 road data
has fewer truck-km than the 2024 data). The increase comes from the trips of the
residents: with the shared destination settings, the non-work trips are longer (mean
length 0.93 of the survey, before 0.82). The morning and midday are now near 1.0; the
evening is 7% high.

### Demand against the survey (NHTS 2022)

| Quantity | Simulated | NHTS 2022 | Ratio |
|----------|----------:|----------:|------:|
| Trips per person per day | 2.34 | 2.82 | 0.83 |
| Median trip length (after the 1.25 network correction) | | | 1.22 |
| Mean trip length (after the 1.25 network correction) | | | 0.93 |
| Distance travelled per person | | | 0.77 |
| Car share (driver) | 77.1% | 64.1% | +13.0 pp |
| Ride share (passenger) | 15.6% | 23.3% | −7.7 pp |
| Transit share | 1.5% | 1.5% | 0.0 pp |

### Where the error is

| | |
|---|---|
| ![Station ratios](https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/station_ratio_dotplot.png) | ![Hourly error](https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/hourly_relative_error_box.png) |
| Sim/obs ratio per station, sorted | Signed relative error per hour, all stations |

- 14 of the 53 counts are above 1.1, 19 are between 0.9 and 1.1, and 20 are below 0.9.
- More figures are in [`evaluation/`](https://github.com/jalal1/TAREEK-examples/tree/main/madison-20261201/evaluation/). The full set, with captions, is in
  [`report.html`](https://jalal1.github.io/TAREEK-Examples/madison-20261201/report.html).

Data: [`evaluation/volume_comparison.csv`](https://github.com/jalal1/TAREEK-examples/blob/main/madison-20261201/evaluation/volume_comparison.csv) (per hour,
per station) · [`matsim_output/10.countscompare.txt`](https://github.com/jalal1/TAREEK-examples/blob/main/madison-20261201/matsim_output/10.countscompare.txt) (MATSim's
own count comparison) · [`matsim_output/`](https://github.com/jalal1/TAREEK-examples/tree/main/madison-20261201/matsim_output/) (mode and score statistics)

---

## MATSim count graphs

MATSim's own count graphs for iteration 10 are in [`graphs/`](https://github.com/jalal1/TAREEK-examples/tree/main/madison-20261201/graphs/). GitHub does not
show them. Download or clone the folder and open `graphs/start.html` in a browser.

---

## Per-device count reports

Observed and simulated hourly profiles for each matched count direction
(`dir` = FHA direction code, `link` = matched network link). Click a thumbnail to see
it at full size.

<table>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130001_3_linkid_71579.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130001_3_linkid_71579.png" width="100%"></a><br><sub>WI 130001 dir3 (link 71579)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130001_7_linkid_60934.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130001_7_linkid_60934.png" width="100%"></a><br><sub>WI 130001 dir7 (link 60934)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130006_1_linkid_19112.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130006_1_linkid_19112.png" width="100%"></a><br><sub>WI 130006 dir1 (link 19112)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130006_5_linkid_31519.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130006_5_linkid_31519.png" width="100%"></a><br><sub>WI 130006 dir5 (link 31519)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130008_3_linkid_20610.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130008_3_linkid_20610.png" width="100%"></a><br><sub>WI 130008 dir3 (link 20610)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130008_7_linkid_25083.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130008_7_linkid_25083.png" width="100%"></a><br><sub>WI 130008 dir7 (link 25083)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130010_3_linkid_53560.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130010_3_linkid_53560.png" width="100%"></a><br><sub>WI 130010 dir3 (link 53560)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130010_7_linkid_968.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130010_7_linkid_968.png" width="100%"></a><br><sub>WI 130010 dir7 (link 968)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130011_3_linkid_81215.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130011_3_linkid_81215.png" width="100%"></a><br><sub>WI 130011 dir3 (link 81215)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130011_7_linkid_74729.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130011_7_linkid_74729.png" width="100%"></a><br><sub>WI 130011 dir7 (link 74729)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130012_1_linkid_36270.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130012_1_linkid_36270.png" width="100%"></a><br><sub>WI 130012 dir1 (link 36270)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130012_5_linkid_36271.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130012_5_linkid_36271.png" width="100%"></a><br><sub>WI 130012 dir5 (link 36271)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130021_1_linkid_17136.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130021_1_linkid_17136.png" width="100%"></a><br><sub>WI 130021 dir1 (link 17136)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130021_5_linkid_34201.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130021_5_linkid_34201.png" width="100%"></a><br><sub>WI 130021 dir5 (link 34201)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130123_3_linkid_73642.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130123_3_linkid_73642.png" width="100%"></a><br><sub>WI 130123 dir3 (link 73642)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130123_7_linkid_78564.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130123_7_linkid_78564.png" width="100%"></a><br><sub>WI 130123 dir7 (link 78564)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130197_3_linkid_15610.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130197_3_linkid_15610.png" width="100%"></a><br><sub>WI 130197 dir3 (link 15610)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130197_7_linkid_17465.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130197_7_linkid_17465.png" width="100%"></a><br><sub>WI 130197 dir7 (link 17465)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130215_1_linkid_40760.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130215_1_linkid_40760.png" width="100%"></a><br><sub>WI 130215 dir1 (link 40760)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130215_5_linkid_31990.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130215_5_linkid_31990.png" width="100%"></a><br><sub>WI 130215 dir5 (link 31990)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130259_1_linkid_56408.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130259_1_linkid_56408.png" width="100%"></a><br><sub>WI 130259 dir1 (link 56408)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130259_5_linkid_66473.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130259_5_linkid_66473.png" width="100%"></a><br><sub>WI 130259 dir5 (link 66473)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130281_3_linkid_13449.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130281_3_linkid_13449.png" width="100%"></a><br><sub>WI 130281 dir3 (link 13449)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130281_7_linkid_46772.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130281_7_linkid_46772.png" width="100%"></a><br><sub>WI 130281 dir7 (link 46772)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130377_3_linkid_48715.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130377_3_linkid_48715.png" width="100%"></a><br><sub>WI 130377 dir3 (link 48715)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130387_3_linkid_65160.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130387_3_linkid_65160.png" width="100%"></a><br><sub>WI 130387 dir3 (link 65160)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130387_7_linkid_6996.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130387_7_linkid_6996.png" width="100%"></a><br><sub>WI 130387 dir7 (link 6996)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130427_1_linkid_11743.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130427_1_linkid_11743.png" width="100%"></a><br><sub>WI 130427 dir1 (link 11743)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130427_5_linkid_11744.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130427_5_linkid_11744.png" width="100%"></a><br><sub>WI 130427 dir5 (link 11744)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130587_3_linkid_38436.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130587_3_linkid_38436.png" width="100%"></a><br><sub>WI 130587 dir3 (link 38436)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130587_7_linkid_38956.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130587_7_linkid_38956.png" width="100%"></a><br><sub>WI 130587 dir7 (link 38956)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130604_1_linkid_31984.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130604_1_linkid_31984.png" width="100%"></a><br><sub>WI 130604 dir1 (link 31984)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130604_5_linkid_42243.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_130604_5_linkid_42243.png" width="100%"></a><br><sub>WI 130604 dir5 (link 42243)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_131565_3_linkid_35663.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_131565_3_linkid_35663.png" width="100%"></a><br><sub>WI 131565 dir3 (link 35663)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_131565_7_linkid_23009.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_131565_7_linkid_23009.png" width="100%"></a><br><sub>WI 131565 dir7 (link 23009)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_131576_1_linkid_44151.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_131576_1_linkid_44151.png" width="100%"></a><br><sub>WI 131576 dir1 (link 44151)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_131576_5_linkid_44152.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_131576_5_linkid_44152.png" width="100%"></a><br><sub>WI 131576 dir5 (link 44152)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_131959_1_linkid_46429.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_131959_1_linkid_46429.png" width="100%"></a><br><sub>WI 131959 dir1 (link 46429)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_131959_5_linkid_46430.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_131959_5_linkid_46430.png" width="100%"></a><br><sub>WI 131959 dir5 (link 46430)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136051_3_linkid_66314.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136051_3_linkid_66314.png" width="100%"></a><br><sub>WI 136051 dir3 (link 66314)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136051_7_linkid_66313.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136051_7_linkid_66313.png" width="100%"></a><br><sub>WI 136051 dir7 (link 66313)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136053_3_linkid_39166.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136053_3_linkid_39166.png" width="100%"></a><br><sub>WI 136053 dir3 (link 39166)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136053_7_linkid_39165.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136053_7_linkid_39165.png" width="100%"></a><br><sub>WI 136053 dir7 (link 39165)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136055_1_linkid_57267.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136055_1_linkid_57267.png" width="100%"></a><br><sub>WI 136055 dir1 (link 57267)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136055_5_linkid_57387.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136055_5_linkid_57387.png" width="100%"></a><br><sub>WI 136055 dir5 (link 57387)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136056_1_linkid_22928.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136056_1_linkid_22928.png" width="100%"></a><br><sub>WI 136056 dir1 (link 22928)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136056_5_linkid_74583.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136056_5_linkid_74583.png" width="100%"></a><br><sub>WI 136056 dir5 (link 74583)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136109_1_linkid_62562.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136109_1_linkid_62562.png" width="100%"></a><br><sub>WI 136109 dir1 (link 62562)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136109_5_linkid_59976.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136109_5_linkid_59976.png" width="100%"></a><br><sub>WI 136109 dir5 (link 59976)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136113_3_linkid_42061.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136113_3_linkid_42061.png" width="100%"></a><br><sub>WI 136113 dir3 (link 42061)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136113_7_linkid_79793.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136113_7_linkid_79793.png" width="100%"></a><br><sub>WI 136113 dir7 (link 79793)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136130_1_linkid_53670.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136130_1_linkid_53670.png" width="100%"></a><br><sub>WI 136130 dir1 (link 53670)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136130_5_linkid_61221.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/madison-20261201/evaluation/device_reports/device_FHA_55_136130_5_linkid_61221.png" width="100%"></a><br><sub>WI 136130 dir5 (link 61221)</sub></td>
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

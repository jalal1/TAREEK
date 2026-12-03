> Full results (report, figures and data): [TAREEK-examples/newyork-20261201](https://github.com/jalal1/TAREEK-Examples/tree/main/newyork-20261201)

# New York, NY-NJ experiment — 2026-12-01

A full Tareek run for ten counties of New York and New Jersey, compared against FHA
directional traffic counts. It uses the shared parameter set (the
same as the [Birmingham](../birmingham-20261201/) and
[Madison](../madison-20261201/) examples of the same day), MATSim 2026.0 and the HPMS
road data of 2025. Only the region data is different: the counties, the population
sample and the transit seed rates.

- **Experiment ID:** `ny_std_03_10iter`
- **Region:** 10 counties — New York (`36061`), Kings (`36047`), Queens (`36081`), Bronx (`36005`), Richmond (`36085`), Westchester (`36119`), Bergen (`34003`), Hudson (`34017`), Essex (`34013`), Union (`34039`)
- **Scaling factor:** `0.03` (3% population sample) · **MATSim iterations:** 10 · **Mobsim:** `hermes` (MATSim 2026.0, Java 25)
- **Demand:** person-first, NHTS 2022 · **Knobs:** `work_scaling_multiplier` 1.15, `nonwork_trip_share` 1.15
- **Outside traffic:** on (visitors, residents who go out, through cars)
- **Trucks:** truck model on (boundary, through and internal trucks), HPMS road data of 2025
- **Runtime:** ~4 h 05 min total (plans 34 min, MATSim 3 h 04 min, evaluation 27 min) on a 16-CPU / 58 GB server (14 threads, 40 GB heap)

The sample is 3% because the server has 58 GB of memory. A first run at 4% stopped
in iteration 7: the Java heap of 40 GB was full.

---

## Full report

**[`report.html`](https://jalal1.github.io/TAREEK-Examples/newyork-20261201/report.html)** is the complete experiment report: the verdict, the
demand check against the household survey, the count validation, the trucks, and all the
evaluation figures. It loads its images from the `evaluation/` folder next to it.

> **How to open it:** [view the report online](https://jalal1.github.io/TAREEK-Examples/newyork-20261201/report.html). To view it offline, clone
> [TAREEK-Examples](https://github.com/jalal1/TAREEK-Examples) (or download it as a ZIP file) and open
> `newyork-20261201/report.html` in a web browser. Keep the `evaluation/` folder next to
> `report.html`, because the report loads its images from it.

To make the same report for your own run:

```bash
python scripts/experiment_report.py experiments/<experiment-id> --no-pdf --link-images
```

---

## What is new in this run

Against the New York run of 2026-10-06:

| Change | Run of 2026-10-06 | This run |
|--------|-------------------|----------|
| Parameters | tuned for New York only (work 1.1, non-work 2.0, mode rates car 0.28 / rail 0.32 / bus 0.14 / walk 0.26 with blend 1.0) | the shared set of all regions (knobs 1.15 / 1.15, distance decay `"auto"`, transit seeds bus 0.09 / rail 0.29 with blend 0.5) |
| Boundary commuters | anchored at boundary zones | dropped; the outside traffic stream replaces them |
| Outside traffic | none | 106,160 agents (visitors, residents who go out, through cars) |
| Trucks | fixed share (`demand_scale` 0.18) | truck model with the HPMS truck-km level |
| Signal delay | none | `signal_speed_factor` 0.7 on city arterials |
| Sample | 10% (server of 245 GB) | 3% (server of 58 GB) |
| MATSim | 2025.0 | **2026.0** (Java 25) |
| Count stations | 46 directional counts | 50 |

### Outside traffic

106,160 agents (25% of all agents) cross the boundary of the ten counties: 57,468
visitors, 46,823 residents who go out and come back, and 1,869 through cars. The level
comes from the HPMS car volume at the boundary stations (3,526,827 car crossings per
weekday, against 1,982,640 from NextGen: ×1.78).

### Trucks

22,934 truck trips: 6,543 inbound, 5,624 outbound, 1,359 through and 9,408 internal.
The HPMS truck-km of the ten counties is 7.64 million single-unit and 4.08 million
combination truck-km per day (184 million vehicle-km per day on the HPMS roads). The
combination trucks that come in from outside and go through already make 6.70 million
km, more than the HPMS value, so the model makes no internal combination trucks.

---

## How to reproduce

This run used [`config_used.json`](config_used.json). To run it again, copy the config
into the `config/` folder and start it:

```bash
# from the repository root, with the virtualenv activated
cp examples/newyork-20261201/config_used.json config/newyork.json
python run_experiment.py --config config/newyork.json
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
makes them again from the config. The first run downloads the New York and New Jersey
OSM extracts, the GTFS feeds and the HPMS road data of both states.

For the setup steps, see the **[project README](https://github.com/jalal1/TAREEK#quick-start)**. The API
keys in the config are **optional** — see [Optional API keys](#optional-api-keys).

---

## Configuration

- [`config_used.json`](config_used.json) — the full Tareek config for this run
- [`config.xml`](config.xml) — the MATSim config that Tareek made
- [`counts.xml`](https://github.com/jalal1/TAREEK-Examples/blob/main/newyork-20261201/counts.xml) — the observed counts given to MATSim
- [`matched_devices.csv`](https://github.com/jalal1/TAREEK-Examples/blob/main/newyork-20261201/matched_devices.csv) — FHA count devices matched to network links
- [`demand_budget.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/newyork-20261201/demand_budget.json) — the person-first demand budget
- [`external_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/newyork-20261201/external_summary.json) — the outside traffic: stations, level, agents
- [`freight_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/newyork-20261201/freight_summary.json) — the truck model: stations, levels, trips
- [`od_matrix_diagnostics.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/newyork-20261201/od_matrix_diagnostics.json) — checks on the work OD matrix
- [`experiment_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/newyork-20261201/experiment_summary.json) — the full machine-readable run summary
- [`experiment_20261201_120404.log`](https://github.com/jalal1/TAREEK-Examples/blob/main/newyork-20261201/experiment_20261201_120404.log) — the run log

### Key parameters

| Parameter | Value | Notes |
|-----------|-------|-------|
| `scaling_factor` (population) | **0.03** | 3% sample of the full population |
| MATSim iterations | **10** | innovation stops after iteration 8 |
| `matsim.version` | `matsim_2026` | MATSim 2026.0 |
| `controller.mobsim` | **hermes** | `hermes.endTime` 36:00:00 |
| `flowCapacityFactor` | 0.03 | equal to the scaling factor, copied to hermes |
| `storageCapacityFactor` | 0.036 | 1.2 × the flow factor, copied to hermes |
| `countsScaleFactor` | 33.3 | 1 / flowCapacityFactor |
| `work_scaling_multiplier` | **1.15** | under-reporting correction |
| `nonwork_trip_share` | **1.15** | under-reporting correction |
| `modes.bus.config_rate` / `modes.rail.config_rate` | 0.09 / 0.29 | New York transit seeds, blend 0.5 with the survey |
| `od_matrix.boundary_policy` | `drop` | the outside traffic stream replaces the boundary commuters |
| `external.total_source` | `stations` | level from the HPMS boundary car volume |
| `freight.model` | `trucks` | internal level `hpms` |
| `network.signal_speed_factor` | 0.7 | city arterials only |
| `counts.fha.month` | 10 | October 2024 counts |

### Scenario scale

| | |
|---|---|
| Total population (10 counties) | 12,946,426 |
| Agents simulated | 419,935 (87,144 work · 203,697 non-work · 106,160 outside · 22,934 trucks) |
| Stuck agents | 44,960 (10.7%) |
| Network | 318,445 nodes · 745,284 links (roads and transit) |
| Simulated mode split (trips, last iteration) | car 62.2% · ride 16.7% · pt 9.9% · walk 6.3% · school bus 4.8% |
| Highway congestion at 8 AM | severe 9.4% · congested 4.9% of highway km |

---

## Headline results

Simulated against observed link volumes at **50 directional counts** (1,200
station-hours). Values are MATSim's count comparison, the average of iterations 1-10.

| Metric | Value | Target | Status |
|--------|------:|--------|:------:|
| **Overall volume (sim/obs)** | **1.045** | 1.0 ± 0.10 | PASS |
| Volume level (interquartile mean) | 1.010 | 1.0 ± 0.10 | PASS |
| Per-station ratio CV | 0.539 | < 0.35 | CHECK |
| Correlation (sim vs obs) | 0.719 | > 0.85 | CHECK |
| % hourly counts with GEH < 5 | 17.3% | > 85% | CHECK |
| MAE / RMSE | 829 / 1,178 veh/h | | |

### Against the run of 2026-10-06

On the 46 count directions that both runs have, with the same observed values:

| Metric | newyork-20261006 | This run |
|--------|----:|----:|
| Overall volume | 0.827 | **1.070** |
| Volume level (interquartile mean) | 0.761 | **1.007** |
| Per-station CV | 0.816 | **0.538** |
| p10 / p90 of station ratios | 0.23 / **1.53** | **0.69** / 1.78 |
| Correlation | 0.659 | **0.739** |
| GEH < 5 | 11.2% | **17.9%** |
| MAE | 896 veh/h | **817 veh/h** |

### Time of day

| Block | Hours | newyork-20261006 (same 46) | This run (same 46) |
|-------|-------|----:|----:|
| Night | 0–3 | 0.31 | 0.29 |
| Morning | 4–9 | 0.89 | **1.00** |
| Midday | 10–17 | 0.81 | 1.11 |
| Evening | 18–23 | 0.88 | 1.23 |

The stations that were far too low in the run of 2026-10-06 (the New Jersey freeways,
p10 0.23) now get the outside traffic: p10 is 0.69. The level is near 1.0, but the
midday and the evening are too high.

A probable cause is the mode split. With the shared parameters the transit seeds are
blended 0.5 with the national survey, so the model has 62% car and 10% transit trips.
The ACS 2023 commute data of the ten counties gives 44% car and 43% transit. The run
of 2026-10-06 used New York-only mode rates (blend 1.0) for this reason. Congestion is
also high (10.7% stuck agents).

**Known limit of this run:** the subway timetable is in the schedule twice. The
Mobility Database lists the New York City subway as its own feed (`mdb-516`) and also
inside the full MTA New York City Transit feed (`mdb-511`). The subway runs on its own
rail links, so the road counts above do not change, but the subway has twice its real
frequency in this run. Tareek now removes such duplicate feeds (found on 2026-12-01,
after this run).

### Demand against the survey (NHTS 2022)

| Quantity | Simulated | NHTS 2022 | Ratio |
|----------|----------:|----------:|------:|
| Trips per person per day | 2.40 | 2.82 | 0.85 |
| Median trip length (after the 1.25 network correction) | | | 0.79 |
| Mean trip length (after the 1.25 network correction) | | | 0.73 |
| Distance travelled per person | | | 0.62 |
| Car share (driver) | 62.2% | 64.1% | −1.9 pp |
| Ride share (passenger) | 16.7% | 23.3% | −6.5 pp |
| Transit share | 9.9% | 1.5% | +8.4 pp |

The survey reference is the national NHTS, not New York.

### Where the error is

| | |
|---|---|
| ![Station ratios](https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/station_ratio_dotplot.png) | ![Hourly error](https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/hourly_relative_error_box.png) |
| Sim/obs ratio per station, sorted | Signed relative error per hour, all stations |

- 21 of the 50 counts are above 1.1, 5 are between 0.9 and 1.1, and 24 are below 0.9.
- More figures are in [`evaluation/`](https://github.com/jalal1/TAREEK-Examples/tree/main/newyork-20261201/evaluation/). The full set, with captions, is in
  [`report.html`](https://jalal1.github.io/TAREEK-Examples/newyork-20261201/report.html).

Data: [`evaluation/volume_comparison.csv`](https://github.com/jalal1/TAREEK-Examples/blob/main/newyork-20261201/evaluation/volume_comparison.csv) (per hour,
per station) · [`matsim_output/10.countscompare.txt`](https://github.com/jalal1/TAREEK-Examples/blob/main/newyork-20261201/matsim_output/10.countscompare.txt) (MATSim's
own count comparison) · [`matsim_output/`](https://github.com/jalal1/TAREEK-Examples/tree/main/newyork-20261201/matsim_output/) (mode and score statistics)

---

## MATSim count graphs

MATSim's own count graphs for iteration 10 are in [`graphs/`](https://github.com/jalal1/TAREEK-Examples/tree/main/newyork-20261201/graphs/). GitHub does not
show them. Download or clone the folder and open `graphs/start.html` in a browser.

---

## Per-device count reports

Observed and simulated hourly profiles for each matched count direction
(`dir` = FHA direction code, `link` = matched network link). Click a thumbnail to see
it at full size.

<table>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_000017_5_linkid_315260.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_000017_5_linkid_315260.png" width="100%"></a><br><sub>NJ 000017 dir5 (link 315260)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_00003R-p2_3_linkid_598889.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_00003R-p2_3_linkid_598889.png" width="100%"></a><br><sub>NJ 00003R-p2 dir3 (link 598889)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_00003R-p2_7_linkid_598890.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_00003R-p2_7_linkid_598890.png" width="100%"></a><br><sub>NJ 00003R-p2 dir7 (link 598890)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_00003R_3_linkid_33938.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_00003R_3_linkid_33938.png" width="100%"></a><br><sub>NJ 00003R dir3 (link 33938)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_00003R_7_linkid_730001.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_00003R_7_linkid_730001.png" width="100%"></a><br><sub>NJ 00003R dir7 (link 730001)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_000139_3_linkid_7056.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_000139_3_linkid_7056.png" width="100%"></a><br><sub>NJ 000139 dir3 (link 7056)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_000139_7_linkid_51738.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_000139_7_linkid_51738.png" width="100%"></a><br><sub>NJ 000139 dir7 (link 51738)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_00017B_1_linkid_609861.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_00017B_1_linkid_609861.png" width="100%"></a><br><sub>NJ 00017B dir1 (link 609861)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_00017B_5_linkid_609882.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_00017B_5_linkid_609882.png" width="100%"></a><br><sub>NJ 00017B dir5 (link 609882)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_000208_1_linkid_100972.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_000208_1_linkid_100972.png" width="100%"></a><br><sub>NJ 000208 dir1 (link 100972)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_000208_5_linkid_580109.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_000208_5_linkid_580109.png" width="100%"></a><br><sub>NJ 000208 dir5 (link 580109)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_00022C_3_linkid_78074.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_00022C_3_linkid_78074.png" width="100%"></a><br><sub>NJ 00022C dir3 (link 78074)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_000280_7_linkid_564920.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_000280_7_linkid_564920.png" width="100%"></a><br><sub>NJ 000280 dir7 (link 564920)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_000287_1_linkid_566410.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_000287_1_linkid_566410.png" width="100%"></a><br><sub>NJ 000287 dir1 (link 566410)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_000287_5_linkid_566715.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_000287_5_linkid_566715.png" width="100%"></a><br><sub>NJ 000287 dir5 (link 566715)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_0080DL-p2_3_linkid_184746.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_0080DL-p2_3_linkid_184746.png" width="100%"></a><br><sub>NJ 0080DL-p2 dir3 (link 184746)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_0080DL-p2_7_linkid_132973.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_0080DL-p2_7_linkid_132973.png" width="100%"></a><br><sub>NJ 0080DL-p2 dir7 (link 132973)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_0080DL_3_linkid_488795.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_0080DL_3_linkid_488795.png" width="100%"></a><br><sub>NJ 0080DL dir3 (link 488795)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_0080DL_7_linkid_253124.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_0080DL_7_linkid_253124.png" width="100%"></a><br><sub>NJ 0080DL dir7 (link 253124)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_E02123_3_linkid_714945.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_E02123_3_linkid_714945.png" width="100%"></a><br><sub>NJ E02123 dir3 (link 714945)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_E02132_3_linkid_226122.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_E02132_3_linkid_226122.png" width="100%"></a><br><sub>NJ E02132 dir3 (link 226122)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_E03123_3_linkid_262261.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_E03123_3_linkid_262261.png" width="100%"></a><br><sub>NJ E03123 dir3 (link 262261)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_N00440_1_linkid_730028.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_N00440_1_linkid_730028.png" width="100%"></a><br><sub>NJ N00440 dir1 (link 730028)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_N02120_1_linkid_172626.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_N02120_1_linkid_172626.png" width="100%"></a><br><sub>NJ N02120 dir1 (link 172626)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_N02131_1_linkid_18991.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_N02131_1_linkid_18991.png" width="100%"></a><br><sub>NJ N02131 dir1 (link 18991)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_N03121_1_linkid_370725.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_N03121_1_linkid_370725.png" width="100%"></a><br><sub>NJ N03121 dir1 (link 370725)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_S00440_5_linkid_494174.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_S00440_5_linkid_494174.png" width="100%"></a><br><sub>NJ S00440 dir5 (link 494174)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_S02120_5_linkid_559164.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_S02120_5_linkid_559164.png" width="100%"></a><br><sub>NJ S02120 dir5 (link 559164)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_S02131_5_linkid_480549.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_S02131_5_linkid_480549.png" width="100%"></a><br><sub>NJ S02131 dir5 (link 480549)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_S03121_5_linkid_370726.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_S03121_5_linkid_370726.png" width="100%"></a><br><sub>NJ S03121 dir5 (link 370726)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_W02123_7_linkid_714948.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_W02123_7_linkid_714948.png" width="100%"></a><br><sub>NJ W02123 dir7 (link 714948)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_W03123_7_linkid_750933.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_34_W03123_7_linkid_750933.png" width="100%"></a><br><sub>NJ W03123 dir7 (link 750933)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000180_1_linkid_541118.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000180_1_linkid_541118.png" width="100%"></a><br><sub>NY 000180 dir1 (link 541118)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000180_5_linkid_520820.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000180_5_linkid_520820.png" width="100%"></a><br><sub>NY 000180 dir5 (link 520820)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000191_1_linkid_493574.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000191_1_linkid_493574.png" width="100%"></a><br><sub>NY 000191 dir1 (link 493574)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000191_5_linkid_359139.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000191_5_linkid_359139.png" width="100%"></a><br><sub>NY 000191 dir5 (link 359139)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000299_3_linkid_258274.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000299_3_linkid_258274.png" width="100%"></a><br><sub>NY 000299 dir3 (link 258274)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000299_7_linkid_706213.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000299_7_linkid_706213.png" width="100%"></a><br><sub>NY 000299 dir7 (link 706213)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000580_3_linkid_300434.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000580_3_linkid_300434.png" width="100%"></a><br><sub>NY 000580 dir3 (link 300434)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000580_7_linkid_225872.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000580_7_linkid_225872.png" width="100%"></a><br><sub>NY 000580 dir7 (link 225872)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000581_1_linkid_26932.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000581_1_linkid_26932.png" width="100%"></a><br><sub>NY 000581 dir1 (link 26932)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000581_5_linkid_476650.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000581_5_linkid_476650.png" width="100%"></a><br><sub>NY 000581 dir5 (link 476650)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000597_3_linkid_584262.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000597_3_linkid_584262.png" width="100%"></a><br><sub>NY 000597 dir3 (link 584262)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000598_1_linkid_169791.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000598_1_linkid_169791.png" width="100%"></a><br><sub>NY 000598 dir1 (link 169791)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000598_5_linkid_332954.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000598_5_linkid_332954.png" width="100%"></a><br><sub>NY 000598 dir5 (link 332954)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000640_1_linkid_497064.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000640_1_linkid_497064.png" width="100%"></a><br><sub>NY 000640 dir1 (link 497064)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000640_5_linkid_497071.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/newyork-20261201/evaluation/device_reports/device_FHA_36_000640_5_linkid_497071.png" width="100%"></a><br><sub>NY 000640 dir5 (link 497071)</sub></td>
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
National OD data (FHWA). Transit schedules: GTFS feeds from the Mobility Database. See
[THIRD_PARTY_LICENSES.md](../../THIRD_PARTY_LICENSES.md) for the other data and software.

> Full results (report, figures and data): [TAREEK-examples/birmingham-20261201](https://github.com/jalal1/TAREEK-examples/tree/main/birmingham-20261201)

# Birmingham, AL experiment — 2026-12-01

A full Tareek run for Jefferson and Shelby counties (Birmingham), compared against FHA
directional traffic counts. It has the same count-fit changes as the
[Twin Cities](../twincities-20261130/) and [Madison](../madison-20261130/) examples:
work trip lengths from the survey, trips during work, traffic that crosses the region
boundary, a full truck model, and signal delay. It is the first example with the one
parameter set that all regions now share, and the first with MATSim 2026.0. It replaces
[birmingham-20260928](../birmingham-20260928/) as the reference run.

- **Experiment ID:** `bham_all_k115_25_10iter`
- **Region:** 2 Alabama counties — Jefferson (`01073`, Birmingham) and Shelby (`01117`)
- **Scaling factor:** `0.25` (25% population sample) · **MATSim iterations:** 10 · **Mobsim:** `hermes` (MATSim 2026.0, Java 25)
- **Demand:** person-first, NHTS 2022 · **Knobs:** `work_scaling_multiplier` 1.15, `nonwork_trip_share` 1.15
- **Outside traffic:** on (visitors, residents who go out, through cars)
- **Trucks:** truck model on (boundary, through and internal trucks), HPMS road data of 2025
- **Runtime:** ~37 min total (plans 8 min, MATSim 22 min, evaluation 7 min) on a 16-CPU server (14 threads)

---

## Full report

**[`report.html`](https://jalal1.github.io/TAREEK-Examples/birmingham-20261201/report.html)** is the complete experiment report: the verdict, the
demand check against the household survey, the count validation, the trucks, and all the
evaluation figures. It loads its images from the `evaluation/` folder next to it.

> **How to open it:** [view the report online](https://jalal1.github.io/TAREEK-Examples/birmingham-20261201/report.html). To view it offline, clone
> [TAREEK-Examples](https://github.com/jalal1/TAREEK-Examples) (or download it as a ZIP file) and open
> `birmingham-20261201/report.html` in a web browser. Keep the `evaluation/` folder next to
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
| Level of the outside traffic | — | the HPMS car volume on the boundary roads: ×1.13 the NextGen flows (`external.total_source` `stations`) |
| Trucks | boundary trucks only, `demand_scale` 0.3 | boundary, through and internal trucks (`freight.model` `trucks`); the internal level is the HPMS truck-km of the region |
| Road data (HPMS) | the national 2020 view | the FHWA Alabama data set of 2025; the two-way AADT is halved for each direction |
| Signal delay | none | free speed × 0.7 on city arterials (`network.signal_speed_factor`) |
| Demand knobs | `work_scaling_multiplier` 1.2, `nonwork_trip_share` **2.0** | **1.15** and **1.15** (a correction for trips that people do not report in the survey) |
| Parameters | tuned for Birmingham | the one parameter set of all regions: destination weights (brands, shop and school types), school `alpha` 0.15, bus and rail blend weight 0.5, `qsim.stuckTime` 10 |
| MATSim | 2025.0 (Java 21) | **2026.0** (Java 25), one thread per events handler |
| Count stations | 53 directional counts | **58** directional counts |

Other changes since the previous example are also in this run: car passengers as the
`ride` mode and the `school_bus` mode, stop distances from the survey, and the non-work
knob no longer scales school trips.

### Outside traffic

55,044 agents (20% of all agents) cross the region boundary: 27,439 visitors, 20,259
residents who go out and come back, and 7,346 through cars. A visitor goes out on the
road on which it came in. The trip times come from survey car tours of the same length.
The level comes from the HPMS car volume at the 96 boundary stations (217,618 car
crossings per weekday, against 193,447 from NextGen).

### Trucks

53,274 truck trips: 7,535 inbound, 7,540 outbound, 2,405 through and 35,794 internal.
The internal level makes the planned truck-km equal to the HPMS truck-km of the region:
1.51 million single-unit and 2.89 million combination truck-km per day (2025 data). 92
of the 96 boundary stations have HPMS truck data.

---

## How to reproduce

This run used [`config_used.json`](config_used.json). To run it again, copy the config
into the `config/` folder and start it:

```bash
# from the repository root, with the virtualenv activated
cp examples/birmingham-20261201/config_used.json config/birmingham.json
python run_experiment.py --config config/birmingham.json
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
Alabama; later runs use the cache in `data/hpms`.

For the setup steps, see the **[project README](https://github.com/jalal1/TAREEK#quick-start)**. The API
keys in the config are **optional** — see [Optional API keys](#optional-api-keys).

---

## Configuration

- [`config_used.json`](config_used.json) — the full Tareek config for this run
- [`config.xml`](config.xml) — the MATSim config that Tareek made
- [`counts.xml`](https://github.com/jalal1/TAREEK-examples/blob/main/birmingham-20261201/counts.xml) — the observed counts given to MATSim
- [`matched_devices.csv`](https://github.com/jalal1/TAREEK-examples/blob/main/birmingham-20261201/matched_devices.csv) — FHA count devices matched to network links
- [`demand_budget.json`](https://github.com/jalal1/TAREEK-examples/blob/main/birmingham-20261201/demand_budget.json) — the person-first demand budget
- [`external_summary.json`](https://github.com/jalal1/TAREEK-examples/blob/main/birmingham-20261201/external_summary.json) — the outside traffic: stations, level, agents
- [`freight_summary.json`](https://github.com/jalal1/TAREEK-examples/blob/main/birmingham-20261201/freight_summary.json) — the truck model: stations, levels, trips
- [`od_matrix_diagnostics.json`](https://github.com/jalal1/TAREEK-examples/blob/main/birmingham-20261201/od_matrix_diagnostics.json) — checks on the work OD matrix
- [`experiment_summary.json`](https://github.com/jalal1/TAREEK-examples/blob/main/birmingham-20261201/experiment_summary.json) — the full machine-readable run summary
- [`experiment_20261201_023757.log`](https://github.com/jalal1/TAREEK-examples/blob/main/birmingham-20261201/experiment_20261201_023757.log) — the run log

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
| Total population (2 counties) | 893,851 |
| Agents simulated | 274,419 (47,836 work · 118,265 non-work · 55,044 outside · 53,274 trucks) |
| Stuck agents | 130 |
| Network | 89,851 nodes · 204,379 links |
| Generated mode split (legs) | car 76.0% · ride 16.9% · school bus 5.2% · walk 1.2% · pt 0.7% |

---

## Headline results

Simulated against observed link volumes at **58 directional counts** (1,392
station-hours). Values are MATSim's count comparison, the average of iterations 1-10.

| Metric | Value | Target | Status |
|--------|------:|--------|:------:|
| **Overall volume (sim/obs)** | **0.984** | 1.0 ± 0.10 | PASS |
| Volume level (interquartile mean) | 0.934 | 1.0 ± 0.10 | PASS |
| Per-station ratio CV | 0.700 | < 0.35 | CHECK |
| Correlation (sim vs obs) | 0.837 | > 0.85 | CHECK |
| % hourly counts with GEH < 5 | 26.2% | > 85% | CHECK |
| MAE / RMSE | 388 / 579 veh/h | | |

### Against the previous example

On the **48 directional counts that both runs have** (the same counts and hours):

| Metric | birmingham-20260928 | This run |
|--------|-------------------:|---------:|
| Overall volume | **0.929** | 0.900 |
| Per-station CV | 0.735 | **0.704** |
| Station ratio p10 / p90 | 0.50 / 2.10 | **0.51 / 1.63** |
| Correlation | 0.806 | **0.873** |
| GEH < 5 | 22.3% | **28.4%** |
| MAE | 447 veh/h | **361 veh/h** |

The total is near the previous example, but the non-work knob is now 1.15, not 2.0. The
outside traffic and the trucks give the traffic that the large knob gave before.

### Time of day

| Block | Hours | Previous example (48 counts) | This run (48 counts) | This run (all 58) |
|-------|-------|----------------------------:|---------------------:|------------------:|
| Night | 0–3 | 0.35 | **0.57** | 0.63 |
| Morning | 4–9 | 1.09 | 0.86 | 0.93 |
| Midday | 10–17 | 0.88 | **0.92** | 1.00 |
| Evening | 18–23 | 0.88 | **0.96** | 1.06 |

The morning overshoot is gone, and the midday, evening and night are nearer to the counts.

### Demand against the survey (NHTS 2022)

| Quantity | Simulated | NHTS 2022 | Ratio |
|----------|----------:|----------:|------:|
| Trips per person per day | 2.33 | 2.82 | 0.83 |
| Median trip length (after the 1.25 network correction) | | | 1.23 |
| Mean trip length (after the 1.25 network correction) | | | 1.00 |
| Distance travelled per person | | | 0.82 |
| Car share (driver) | 76.2% | 64.1% | +12.1 pp |
| Ride share (passenger) | 16.9% | 23.3% | −6.4 pp |
| Transit share | 0.3% | 1.5% | −1.2 pp |

### Where the error is

| | |
|---|---|
| ![Station ratios](https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/station_ratio_dotplot.png) | ![Hourly error](https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/hourly_relative_error_box.png) |
| Sim/obs ratio per station, sorted | Signed relative error per hour, all stations |

- The total is correct, but the stations spread widely (CV 0.70): 19 of the 58 counts are
  above 1.1 and 32 are below 0.9. Some roads get too much traffic and others too little.
  This is the main open problem for Birmingham; the previous example had the same spread.
- More figures are in [`evaluation/`](https://github.com/jalal1/TAREEK-examples/tree/main/birmingham-20261201/evaluation/). The full set, with captions, is in
  [`report.html`](https://jalal1.github.io/TAREEK-Examples/birmingham-20261201/report.html).

Data: [`evaluation/volume_comparison.csv`](https://github.com/jalal1/TAREEK-examples/blob/main/birmingham-20261201/evaluation/volume_comparison.csv) (per hour,
per station) · [`matsim_output/10.countscompare.txt`](https://github.com/jalal1/TAREEK-examples/blob/main/birmingham-20261201/matsim_output/10.countscompare.txt) (MATSim's
own count comparison) · [`matsim_output/`](https://github.com/jalal1/TAREEK-examples/tree/main/birmingham-20261201/matsim_output/) (mode and score statistics)

---

## MATSim count graphs

MATSim's own count graphs for iteration 10 are in [`graphs/`](https://github.com/jalal1/TAREEK-examples/tree/main/birmingham-20261201/graphs/). GitHub does not
show them. Download or clone the folder and open `graphs/start.html` in a browser.

---

## Per-device count reports

Observed and simulated hourly profiles for each matched count direction
(`dir` = FHA direction code, `link` = matched network link). Click a thumbnail to see
it at full size.

<table>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000114_1_linkid_14240.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000114_1_linkid_14240.png" width="100%"></a><br><sub>AL 000114 dir1 (link 14240)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000114_5_linkid_57301.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000114_5_linkid_57301.png" width="100%"></a><br><sub>AL 000114 dir5 (link 57301)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000115-p2_5_linkid_181728.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000115-p2_5_linkid_181728.png" width="100%"></a><br><sub>AL 000115-p2 dir5 (link 181728)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000115_1_linkid_14256.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000115_1_linkid_14256.png" width="100%"></a><br><sub>AL 000115 dir1 (link 14256)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000115_5_linkid_81860.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000115_5_linkid_81860.png" width="100%"></a><br><sub>AL 000115 dir5 (link 81860)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000116_1_linkid_176314.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000116_1_linkid_176314.png" width="100%"></a><br><sub>AL 000116 dir1 (link 176314)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000116_5_linkid_18294.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000116_5_linkid_18294.png" width="100%"></a><br><sub>AL 000116 dir5 (link 18294)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000117_1_linkid_62831.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000117_1_linkid_62831.png" width="100%"></a><br><sub>AL 000117 dir1 (link 62831)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000117_5_linkid_159046.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000117_5_linkid_159046.png" width="100%"></a><br><sub>AL 000117 dir5 (link 159046)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000118_1_linkid_66619.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000118_1_linkid_66619.png" width="100%"></a><br><sub>AL 000118 dir1 (link 66619)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000118_5_linkid_76481.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000118_5_linkid_76481.png" width="100%"></a><br><sub>AL 000118 dir5 (link 76481)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000119_1_linkid_141936.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000119_1_linkid_141936.png" width="100%"></a><br><sub>AL 000119 dir1 (link 141936)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000119_5_linkid_155974.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000119_5_linkid_155974.png" width="100%"></a><br><sub>AL 000119 dir5 (link 155974)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000122_1_linkid_76679.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000122_1_linkid_76679.png" width="100%"></a><br><sub>AL 000122 dir1 (link 76679)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000122_5_linkid_76614.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000122_5_linkid_76614.png" width="100%"></a><br><sub>AL 000122 dir5 (link 76614)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000123_1_linkid_62751.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000123_1_linkid_62751.png" width="100%"></a><br><sub>AL 000123 dir1 (link 62751)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000123_5_linkid_176307.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000123_5_linkid_176307.png" width="100%"></a><br><sub>AL 000123 dir5 (link 176307)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000129_1_linkid_62312.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000129_1_linkid_62312.png" width="100%"></a><br><sub>AL 000129 dir1 (link 62312)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000129_5_linkid_175052.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000129_5_linkid_175052.png" width="100%"></a><br><sub>AL 000129 dir5 (link 175052)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000134_1_linkid_79982.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000134_1_linkid_79982.png" width="100%"></a><br><sub>AL 000134 dir1 (link 79982)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000134_5_linkid_79983.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000134_5_linkid_79983.png" width="100%"></a><br><sub>AL 000134 dir5 (link 79983)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000148-p2_5_linkid_9208.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000148-p2_5_linkid_9208.png" width="100%"></a><br><sub>AL 000148-p2 dir5 (link 9208)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000148_1_linkid_26653.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000148_1_linkid_26653.png" width="100%"></a><br><sub>AL 000148 dir1 (link 26653)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000148_5_linkid_24792.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000148_5_linkid_24792.png" width="100%"></a><br><sub>AL 000148 dir5 (link 24792)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000422_3_linkid_98424.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000422_3_linkid_98424.png" width="100%"></a><br><sub>AL 000422 dir3 (link 98424)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000422_7_linkid_98425.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000422_7_linkid_98425.png" width="100%"></a><br><sub>AL 000422 dir7 (link 98425)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000426_1_linkid_175311.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000426_1_linkid_175311.png" width="100%"></a><br><sub>AL 000426 dir1 (link 175311)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000426_5_linkid_175310.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000426_5_linkid_175310.png" width="100%"></a><br><sub>AL 000426 dir5 (link 175310)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000701_3_linkid_48269.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000701_3_linkid_48269.png" width="100%"></a><br><sub>AL 000701 dir3 (link 48269)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000701_7_linkid_16819.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000701_7_linkid_16819.png" width="100%"></a><br><sub>AL 000701 dir7 (link 16819)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000717_1_linkid_202744.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000717_1_linkid_202744.png" width="100%"></a><br><sub>AL 000717 dir1 (link 202744)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000717_5_linkid_62531.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_000717_5_linkid_62531.png" width="100%"></a><br><sub>AL 000717 dir5 (link 62531)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001382-p2_5_linkid_97471.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001382-p2_5_linkid_97471.png" width="100%"></a><br><sub>AL 001382-p2 dir5 (link 97471)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001382_5_linkid_97470.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001382_5_linkid_97470.png" width="100%"></a><br><sub>AL 001382 dir5 (link 97470)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001383_5_linkid_30246.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001383_5_linkid_30246.png" width="100%"></a><br><sub>AL 001383 dir5 (link 30246)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001384_1_linkid_79986.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001384_1_linkid_79986.png" width="100%"></a><br><sub>AL 001384 dir1 (link 79986)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001401_5_linkid_78445.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001401_5_linkid_78445.png" width="100%"></a><br><sub>AL 001401 dir5 (link 78445)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001461_1_linkid_193953.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001461_1_linkid_193953.png" width="100%"></a><br><sub>AL 001461 dir1 (link 193953)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001461_5_linkid_154144.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001461_5_linkid_154144.png" width="100%"></a><br><sub>AL 001461 dir5 (link 154144)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001462_1_linkid_139305.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001462_1_linkid_139305.png" width="100%"></a><br><sub>AL 001462 dir1 (link 139305)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001463_1_linkid_185074.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001463_1_linkid_185074.png" width="100%"></a><br><sub>AL 001463 dir1 (link 185074)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001464-p2_5_linkid_79988.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001464-p2_5_linkid_79988.png" width="100%"></a><br><sub>AL 001464-p2 dir5 (link 79988)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001464_5_linkid_139543.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001464_5_linkid_139543.png" width="100%"></a><br><sub>AL 001464 dir5 (link 139543)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001465_5_linkid_19043.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_001465_5_linkid_19043.png" width="100%"></a><br><sub>AL 001465 dir5 (link 19043)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_021381-p2_5_linkid_203935.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_021381-p2_5_linkid_203935.png" width="100%"></a><br><sub>AL 021381-p2 dir5 (link 203935)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_021382_1_linkid_203612.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_021382_1_linkid_203612.png" width="100%"></a><br><sub>AL 021382 dir1 (link 203612)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_021383_1_linkid_203621.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_021383_1_linkid_203621.png" width="100%"></a><br><sub>AL 021383 dir1 (link 203621)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_021384_5_linkid_203597.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_021384_5_linkid_203597.png" width="100%"></a><br><sub>AL 021384 dir5 (link 203597)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_021401_3_linkid_198390.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_021401_3_linkid_198390.png" width="100%"></a><br><sub>AL 021401 dir3 (link 198390)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_021461_1_linkid_19034.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_021461_1_linkid_19034.png" width="100%"></a><br><sub>AL 021461 dir1 (link 19034)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_031381_1_linkid_203620.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_031381_1_linkid_203620.png" width="100%"></a><br><sub>AL 031381 dir1 (link 203620)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_031382_5_linkid_97472.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_031382_5_linkid_97472.png" width="100%"></a><br><sub>AL 031382 dir5 (link 97472)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_031383_5_linkid_203622.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_031383_5_linkid_203622.png" width="100%"></a><br><sub>AL 031383 dir5 (link 203622)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_031384_1_linkid_203923.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-examples/main/birmingham-20261201/evaluation/device_reports/device_FHA_01_031384_1_linkid_203923.png" width="100%"></a><br><sub>AL 031384 dir1 (link 203923)</sub></td>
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

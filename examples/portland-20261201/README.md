> Full results (report, figures and data): [TAREEK-examples/portland-20261201](https://github.com/jalal1/TAREEK-Examples/tree/main/portland-20261201)

# Portland, OR experiment — 2026-12-01

The first Tareek run for Portland, compared against FHA directional traffic counts. It
uses the shared parameter set (the same as the
[Denver](../denver-20261201/), [New York](../newyork-20261201/), [Birmingham](../birmingham-20261201/) and
[Madison](../madison-20261201/) examples of the same day), MATSim 2026.0 and the HPMS
road data of 2025. Only the region data is different: the counties, the population
sample and the transit seed rates.

- **Experiment ID:** `pdx_std_20_10iter`
- **Region:** 3 Oregon counties — Multnomah (`41051`), Washington (`41067`), Clackamas (`41005`)
- **Scaling factor:** `0.20` (20% population sample) · **MATSim iterations:** 10 · **Mobsim:** `hermes` (MATSim 2026.0, Java 25)
- **Demand:** person-first, NHTS 2022 · **Knobs:** `work_scaling_multiplier` 1.15, `nonwork_trip_share` 1.15
- **Outside traffic:** on (visitors, residents who go out, through cars)
- **Trucks:** truck model on (boundary, through and internal trucks), HPMS road data of 2025
- **Runtime:** ~1 h 45 min total (network and plans 24 min, MATSim 1 h 10 min, evaluation 12 min) on a 16-CPU / 58 GB server (14 threads, 40 GB heap)

Clark County, Washington (Vancouver) is not in the region. Its traffic over the
Columbia River bridges comes in as outside traffic.

---

## Full report

**[`report.html`](https://jalal1.github.io/TAREEK-Examples/portland-20261201/report.html)** is the complete experiment report: the verdict, the
demand check against the household survey, the count validation, the trucks, and all the
evaluation figures. It loads its images from the `evaluation/` folder next to it.

> **How to open it:** [view the report online](https://jalal1.github.io/TAREEK-Examples/portland-20261201/report.html). To view it offline, clone
> [TAREEK-Examples](https://github.com/jalal1/TAREEK-Examples) (or download it as a ZIP file) and open
> `portland-20261201/report.html` in a web browser. Keep the `evaluation/` folder next to
> `report.html`, because the report loads its images from it.

To make the same report for your own run:

```bash
python scripts/experiment_report.py experiments/<experiment-id> --no-pdf --link-images
```

---

## Region data

| Item | Value | Source |
|------|-------|--------|
| Transit seeds | bus 0.04, rail 0.02 (blend 0.5 with the survey) | ACS 2023 commute shares of the 3 counties: bus 4.1%, rail 1.7% |
| Transit feeds | TriMet bus, MAX and WES, the Portland Streetcar and smaller feeds | Mobility Database. Three feeds were copies of service in other feeds (ClackCo Connects, Sunset Empire, Columbia County Rider); Tareek kept one copy of each. |
| Shops, schools and other places | from the Oregon OSM extract (Geofabrik) | read with osmium, inside the Census county polygons |

### Outside traffic

49,021 agents (13% of all agents) cross the boundary of the three counties: 26,286
visitors, 18,787 residents who go out and come back, and 3,948 through cars. The level
comes from the HPMS car volume at the boundary stations (255,149 car crossings per
weekday, against 288,152 from NextGen: ×0.885).

### Trucks

58,076 truck trips: 5,272 inbound, 6,160 outbound, 1,321 through and 45,323 internal.
The internal level makes the planned truck-km equal to the HPMS truck-km of the three
counties: 2.88 million single-unit and 1.58 million combination truck-km per day (2025
data; 54.5 million vehicle-km per day on the HPMS roads).

---

## How to reproduce

This run used [`config_used.json`](config_used.json). To run it again, copy the config
into the `config/` folder and start it:

```bash
# from the repository root, with the virtualenv activated
cp examples/portland-20261201/config_used.json config/portland.json
python run_experiment.py --config config/portland.json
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
makes them again from the config. The first run downloads the Oregon OSM extract
(244 MB), the GTFS feeds and the HPMS road data of Oregon.

For the setup steps, see the **[project README](https://github.com/jalal1/TAREEK#quick-start)**. The API
keys in the config are **optional** — see [Optional API keys](#optional-api-keys).

---

## Configuration

- [`config_used.json`](config_used.json) — the full Tareek config for this run
- [`config.xml`](config.xml) — the MATSim config that Tareek made
- [`counts.xml`](https://github.com/jalal1/TAREEK-Examples/blob/main/portland-20261201/counts.xml) — the observed counts given to MATSim
- [`matched_devices.csv`](https://github.com/jalal1/TAREEK-Examples/blob/main/portland-20261201/matched_devices.csv) — FHA count devices matched to network links
- [`demand_budget.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/portland-20261201/demand_budget.json) — the person-first demand budget
- [`external_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/portland-20261201/external_summary.json) — the outside traffic: stations, level, agents
- [`freight_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/portland-20261201/freight_summary.json) — the truck model: stations, levels, trips
- [`od_matrix_diagnostics.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/portland-20261201/od_matrix_diagnostics.json) — checks on the work OD matrix
- [`experiment_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/portland-20261201/experiment_summary.json) — the full machine-readable run summary
- [`experiment_20261201_232754.log`](https://github.com/jalal1/TAREEK-Examples/blob/main/portland-20261201/experiment_20261201_232754.log) — the run log

### Key parameters

| Parameter | Value | Notes |
|-----------|-------|-------|
| `scaling_factor` (population) | **0.20** | 20% sample of the full population |
| MATSim iterations | **10** | innovation stops after iteration 8 |
| `matsim.version` | `matsim_2026` | MATSim 2026.0 |
| `controller.mobsim` | **hermes** | `hermes.endTime` 36:00:00 |
| `flowCapacityFactor` | 0.20 | equal to the scaling factor, copied to hermes |
| `storageCapacityFactor` | 0.24 | 1.2 × the flow factor, copied to hermes |
| `countsScaleFactor` | 5.0 | 1 / flowCapacityFactor |
| `work_scaling_multiplier` | **1.15** | under-reporting correction |
| `nonwork_trip_share` | **1.15** | under-reporting correction |
| `modes.bus.config_rate` / `modes.rail.config_rate` | 0.04 / 0.02 | ACS 2023 transit shares, blend 0.5 with the survey |
| `od_matrix.boundary_policy` | `drop` | the outside traffic stream replaces the boundary commuters |
| `external.total_source` | `stations` | level from the HPMS boundary car volume |
| `freight.model` | `trucks` | internal level `hpms` |
| `network.signal_speed_factor` | 0.7 | city arterials only |
| `counts.fha.month` | 10 | October 2024 counts |

### Scenario scale

| | |
|---|---|
| Total population (3 counties) | 1,836,859 |
| Agents simulated | 391,747 (96,281 work · 188,369 non-work · 49,021 outside · 58,076 trucks) |
| Stuck agents | 1,646 |
| Network | 135,515 nodes · 314,760 links (roads and transit) |
| Simulated mode split (trips, last iteration) | car 72.0% · ride 17.9% · school bus 5.2% · pt 3.3% · walk 1.6% |
| Highway congestion at 8 AM | severe 4.2% · congested 1.4% of highway km |

---

## Headline results

Simulated against observed link volumes at **46 directional counts** (1,104
station-hours). Values are MATSim's count comparison, the average of iterations 1-10.

| Metric | Value | Target | Status |
|--------|------:|--------|:------:|
| **Overall volume (sim/obs)** | **0.909** | 1.0 ± 0.10 | PASS |
| Volume level (interquartile mean) | 0.927 | 1.0 ± 0.10 | PASS |
| Per-station ratio CV | 0.553 | < 0.35 | CHECK |
| Correlation (sim vs obs) | 0.923 | > 0.85 | PASS |
| % hourly counts with GEH < 5 | 33.5% | > 85% | CHECK |
| MAE / RMSE | 396 / 656 veh/h | | |

### Time of day

| Block | Hours | Sim/obs |
|-------|-------|----:|
| Night | 0–3 | 0.33 |
| Morning | 4–9 | 0.91 |
| Midday | 10–17 | 0.88 |
| Evening | 18–23 | 1.05 |

The morning peak (7-8 h) is 0.99 and the midday is 0.86-0.92. The late evening is too
high (1.24 at 22 h, 1.43 at 23 h), as in Seattle and New York. The night is low, as in
all regions.

### Demand against the survey (NHTS 2022)

| Quantity | Simulated | NHTS 2022 | Ratio |
|----------|----------:|----------:|------:|
| Trips per person per day | 2.51 | 2.82 | 0.89 |
| Median trip length (after the 1.25 network correction) | | | 1.04 |
| Mean trip length (after the 1.25 network correction) | | | 0.86 |
| Distance travelled per person | | | 0.76 |
| Car share (driver) | 72.0% | 64.1% | +7.9 pp |
| Ride share (passenger) | 17.9% | 23.3% | −5.4 pp |
| Transit share | 3.3% | 1.5% | +1.8 pp |

### Where the error is

| | |
|---|---|
| ![Station ratios](https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/station_ratio_dotplot.png) | ![Hourly error](https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/hourly_relative_error_box.png) |
| Sim/obs ratio per station, sorted | Signed relative error per hour, all stations |

- 19 of the 46 counts are above 1.1, 7 are between 0.9 and 1.1, and 20 are below 0.9.
- The lowest station is `034005`, a rural road at the west edge of Washington County
  (3,500 vehicles per day per direction): the model sends almost no traffic over it
  (0.00-0.02). The highest stations are small rural roads with fewer than 700 vehicles
  per day (×1.9 to ×2.6), where a few model trips make a large ratio.
- More figures are in [`evaluation/`](https://github.com/jalal1/TAREEK-Examples/tree/main/portland-20261201/evaluation/). The full set, with captions, is in
  [`report.html`](https://jalal1.github.io/TAREEK-Examples/portland-20261201/report.html).

Data: [`evaluation/volume_comparison.csv`](https://github.com/jalal1/TAREEK-Examples/blob/main/portland-20261201/evaluation/volume_comparison.csv) (per hour,
per station) · [`matsim_output/10.countscompare.txt`](https://github.com/jalal1/TAREEK-Examples/blob/main/portland-20261201/matsim_output/10.countscompare.txt) (MATSim's
own count comparison) · [`matsim_output/`](https://github.com/jalal1/TAREEK-Examples/tree/main/portland-20261201/matsim_output/) (mode and score statistics)

---

## MATSim count graphs

MATSim's own count graphs for iteration 10 are in [`graphs/`](https://github.com/jalal1/TAREEK-Examples/tree/main/portland-20261201/graphs/). GitHub does not
show them. Download or clone the folder and open `graphs/start.html` in a browser.

---

## Per-device count reports

Observed and simulated hourly profiles for each matched count direction
(`dir` = FHA direction code, `link` = matched network link). Click a thumbnail to see
it at full size.

<table>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003006_3_linkid_178256.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003006_3_linkid_178256.png" width="100%"></a><br><sub>OR 003006 dir3 (link 178256)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003006_7_linkid_178255.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003006_7_linkid_178255.png" width="100%"></a><br><sub>OR 003006 dir7 (link 178255)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003007_3_linkid_159325.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003007_3_linkid_159325.png" width="100%"></a><br><sub>OR 003007 dir3 (link 159325)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003007_7_linkid_159324.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003007_7_linkid_159324.png" width="100%"></a><br><sub>OR 003007 dir7 (link 159324)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003008_1_linkid_63027.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003008_1_linkid_63027.png" width="100%"></a><br><sub>OR 003008 dir1 (link 63027)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003008_5_linkid_63028.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003008_5_linkid_63028.png" width="100%"></a><br><sub>OR 003008 dir5 (link 63028)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003009_1_linkid_256315.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003009_1_linkid_256315.png" width="100%"></a><br><sub>OR 003009 dir1 (link 256315)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003009_5_linkid_256316.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003009_5_linkid_256316.png" width="100%"></a><br><sub>OR 003009 dir5 (link 256316)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003011_1_linkid_135986.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003011_1_linkid_135986.png" width="100%"></a><br><sub>OR 003011 dir1 (link 135986)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003011_5_linkid_2598.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003011_5_linkid_2598.png" width="100%"></a><br><sub>OR 003011 dir5 (link 2598)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003013_1_linkid_83971.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003013_1_linkid_83971.png" width="100%"></a><br><sub>OR 003013 dir1 (link 83971)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003013_5_linkid_83972.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003013_5_linkid_83972.png" width="100%"></a><br><sub>OR 003013 dir5 (link 83972)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003014_3_linkid_11199.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003014_3_linkid_11199.png" width="100%"></a><br><sub>OR 003014 dir3 (link 11199)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003014_7_linkid_11200.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003014_7_linkid_11200.png" width="100%"></a><br><sub>OR 003014 dir7 (link 11200)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003016_1_linkid_300772.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003016_1_linkid_300772.png" width="100%"></a><br><sub>OR 003016 dir1 (link 300772)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003016_5_linkid_208632.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003016_5_linkid_208632.png" width="100%"></a><br><sub>OR 003016 dir5 (link 208632)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003017_3_linkid_4592.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003017_3_linkid_4592.png" width="100%"></a><br><sub>OR 003017 dir3 (link 4592)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003017_7_linkid_4591.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003017_7_linkid_4591.png" width="100%"></a><br><sub>OR 003017 dir7 (link 4591)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003020_1_linkid_192124.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003020_1_linkid_192124.png" width="100%"></a><br><sub>OR 003020 dir1 (link 192124)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003020_5_linkid_192123.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_003020_5_linkid_192123.png" width="100%"></a><br><sub>OR 003020 dir5 (link 192123)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026001_3_linkid_252570.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026001_3_linkid_252570.png" width="100%"></a><br><sub>OR 026001 dir3 (link 252570)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026001_7_linkid_219275.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026001_7_linkid_219275.png" width="100%"></a><br><sub>OR 026001 dir7 (link 219275)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026003_3_linkid_164793.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026003_3_linkid_164793.png" width="100%"></a><br><sub>OR 026003 dir3 (link 164793)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026003_7_linkid_30567.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026003_7_linkid_30567.png" width="100%"></a><br><sub>OR 026003 dir7 (link 30567)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026014_3_linkid_235685.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026014_3_linkid_235685.png" width="100%"></a><br><sub>OR 026014 dir3 (link 235685)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026014_7_linkid_116246.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026014_7_linkid_116246.png" width="100%"></a><br><sub>OR 026014 dir7 (link 116246)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026016_1_linkid_91249.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026016_1_linkid_91249.png" width="100%"></a><br><sub>OR 026016 dir1 (link 91249)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026016_5_linkid_91368.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026016_5_linkid_91368.png" width="100%"></a><br><sub>OR 026016 dir5 (link 91368)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026018_1_linkid_52607.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026018_1_linkid_52607.png" width="100%"></a><br><sub>OR 026018 dir1 (link 52607)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026018_5_linkid_233622.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026018_5_linkid_233622.png" width="100%"></a><br><sub>OR 026018 dir5 (link 233622)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026022_1_linkid_59972.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026022_1_linkid_59972.png" width="100%"></a><br><sub>OR 026022 dir1 (link 59972)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026022_5_linkid_182836.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026022_5_linkid_182836.png" width="100%"></a><br><sub>OR 026022 dir5 (link 182836)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026028_3_linkid_164344.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026028_3_linkid_164344.png" width="100%"></a><br><sub>OR 026028 dir3 (link 164344)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026028_7_linkid_164325.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_026028_7_linkid_164325.png" width="100%"></a><br><sub>OR 026028 dir7 (link 164325)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034004_3_linkid_216415.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034004_3_linkid_216415.png" width="100%"></a><br><sub>OR 034004 dir3 (link 216415)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034004_7_linkid_216414.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034004_7_linkid_216414.png" width="100%"></a><br><sub>OR 034004 dir7 (link 216414)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034005_3_linkid_1535.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034005_3_linkid_1535.png" width="100%"></a><br><sub>OR 034005 dir3 (link 1535)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034005_7_linkid_218434.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034005_7_linkid_218434.png" width="100%"></a><br><sub>OR 034005 dir7 (link 218434)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034007_3_linkid_56289.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034007_3_linkid_56289.png" width="100%"></a><br><sub>OR 034007 dir3 (link 56289)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034007_7_linkid_199080.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034007_7_linkid_199080.png" width="100%"></a><br><sub>OR 034007 dir7 (link 199080)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034008_1_linkid_168891.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034008_1_linkid_168891.png" width="100%"></a><br><sub>OR 034008 dir1 (link 168891)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034008_5_linkid_92705.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034008_5_linkid_92705.png" width="100%"></a><br><sub>OR 034008 dir5 (link 92705)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034009_3_linkid_20911.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034009_3_linkid_20911.png" width="100%"></a><br><sub>OR 034009 dir3 (link 20911)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034009_7_linkid_20912.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034009_7_linkid_20912.png" width="100%"></a><br><sub>OR 034009 dir7 (link 20912)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034010_3_linkid_230180.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034010_3_linkid_230180.png" width="100%"></a><br><sub>OR 034010 dir3 (link 230180)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034010_7_linkid_112909.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/portland-20261201/evaluation/device_reports/device_FHA_41_034010_7_linkid_112909.png" width="100%"></a><br><sub>OR 034010 dir7 (link 112909)</sub></td>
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

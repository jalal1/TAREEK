> Full results (report, figures and data): [TAREEK-examples/denver-20261201](https://github.com/jalal1/TAREEK-Examples/tree/main/denver-20261201)

# Denver, CO experiment — 2026-12-01

The first Tareek run for Denver, compared against FHA directional traffic counts. It
uses the shared parameter set (the same as the
[New York](../newyork-20261201/),
[Birmingham](../birmingham-20261201/) and [Madison](../madison-20261201/) examples of
the same day), MATSim 2026.0 and the HPMS road data of 2025. Only the region data is
different: the counties, the population sample and the transit seed rates.

- **Experiment ID:** `den_std_15_10iter`
- **Region:** 5 Colorado counties — Denver (`08031`), Arapahoe (`08005`), Jefferson (`08059`), Adams (`08001`), Broomfield (`08014`)
- **Scaling factor:** `0.15` (15% population sample) · **MATSim iterations:** 10 · **Mobsim:** `hermes` (MATSim 2026.0, Java 25)
- **Demand:** person-first, NHTS 2022 · **Knobs:** `work_scaling_multiplier` 1.15, `nonwork_trip_share` 1.15
- **Outside traffic:** on (visitors, residents who go out, through cars)
- **Trucks:** truck model on (boundary, through and internal trucks), HPMS road data of 2025
- **Runtime:** ~1 h 40 min total (plans 18 min, MATSim 1 h 06 min, evaluation 16 min) on a 16-CPU / 58 GB server (14 threads, 40 GB heap)

Boulder County and Douglas County are not in the region. Their traffic comes in as
outside traffic.

---

## Full report

**[`report.html`](https://jalal1.github.io/TAREEK-Examples/denver-20261201/report.html)** is the complete experiment report: the verdict, the
demand check against the household survey, the count validation, the trucks, and all the
evaluation figures. It loads its images from the `evaluation/` folder next to it.

> **How to open it:** [view the report online](https://jalal1.github.io/TAREEK-Examples/denver-20261201/report.html). To view it offline, clone
> [TAREEK-Examples](https://github.com/jalal1/TAREEK-Examples) (or download it as a ZIP file) and open
> `denver-20261201/report.html` in a web browser. Keep the `evaluation/` folder next to
> `report.html`, because the report loads its images from it.

To make the same report for your own run:

```bash
python scripts/experiment_report.py experiments/<experiment-id> --no-pdf --link-images
```

---

## Region data

| Item | Value | Source |
|------|-------|--------|
| Transit seeds | bus 0.02, rail 0.01 (blend 0.5 with the survey) | ACS 2023 commute shares of the 5 counties: bus 2.3%, rail 1.3% |
| Transit feeds | RTD bus and rail, and smaller feeds | Mobility Database. RTD is listed twice (`google_transit.zip` and `google_transit_flex.zip`, which holds all trips of the first); Tareek now keeps only one copy. |
| Shops, schools and other places | from the Colorado OSM extract (Geofabrik) | read with osmium, inside the Census county polygons |

### Outside traffic

113,494 agents (26% of all agents) cross the boundary of the five counties: 60,432
visitors, 50,730 residents who go out and come back, and 2,332 through cars. The level
comes from the HPMS car volume at the boundary stations (769,101 car crossings per
weekday, against 332,074 from NextGen: ×2.32). The factor is high because the NextGen
zone of Denver holds only 14% of its people outside the five counties, while the
boundary roads (to Boulder, Douglas County and the mountains) carry much traffic.

### Trucks

40,609 truck trips: 5,380 inbound, 3,553 outbound, 1,256 through and 30,420 internal.
The internal level makes the planned truck-km equal to the HPMS truck-km of the five
counties: 2.25 million single-unit and 2.43 million combination truck-km per day (2025
data; 84.9 million vehicle-km per day on the HPMS roads).

---

## How to reproduce

This run used [`config_used.json`](config_used.json). To run it again, copy the config
into the `config/` folder and start it:

```bash
# from the repository root, with the virtualenv activated
cp examples/denver-20261201/config_used.json config/denver.json
python run_experiment.py --config config/denver.json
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
makes them again from the config. The first run downloads the Colorado OSM extract
(390 MB), the GTFS feeds and the HPMS road data of Colorado.

For the setup steps, see the **[project README](https://github.com/jalal1/TAREEK#quick-start)**. The API
keys in the config are **optional** — see [Optional API keys](#optional-api-keys).

---

## Configuration

- [`config_used.json`](config_used.json) — the full Tareek config for this run
- [`config.xml`](config.xml) — the MATSim config that Tareek made
- [`counts.xml`](https://github.com/jalal1/TAREEK-Examples/blob/main/denver-20261201/counts.xml) — the observed counts given to MATSim
- [`matched_devices.csv`](https://github.com/jalal1/TAREEK-Examples/blob/main/denver-20261201/matched_devices.csv) — FHA count devices matched to network links
- [`demand_budget.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/denver-20261201/demand_budget.json) — the person-first demand budget
- [`external_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/denver-20261201/external_summary.json) — the outside traffic: stations, level, agents
- [`freight_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/denver-20261201/freight_summary.json) — the truck model: stations, levels, trips
- [`od_matrix_diagnostics.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/denver-20261201/od_matrix_diagnostics.json) — checks on the work OD matrix
- [`experiment_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/denver-20261201/experiment_summary.json) — the full machine-readable run summary
- [`experiment_20261201_185326.log`](https://github.com/jalal1/TAREEK-Examples/blob/main/denver-20261201/experiment_20261201_185326.log) — the run log

### Key parameters

| Parameter | Value | Notes |
|-----------|-------|-------|
| `scaling_factor` (population) | **0.15** | 15% sample of the full population |
| MATSim iterations | **10** | innovation stops after iteration 8 |
| `matsim.version` | `matsim_2026` | MATSim 2026.0 |
| `controller.mobsim` | **hermes** | `hermes.endTime` 36:00:00 |
| `flowCapacityFactor` | 0.15 | equal to the scaling factor, copied to hermes |
| `storageCapacityFactor` | 0.18 | 1.2 × the flow factor, copied to hermes |
| `countsScaleFactor` | 6.67 | 1 / flowCapacityFactor |
| `work_scaling_multiplier` | **1.15** | under-reporting correction |
| `nonwork_trip_share` | **1.15** | under-reporting correction |
| `modes.bus.config_rate` / `modes.rail.config_rate` | 0.02 / 0.01 | ACS 2023 transit shares, blend 0.5 with the survey |
| `od_matrix.boundary_policy` | `drop` | the outside traffic stream replaces the boundary commuters |
| `external.total_source` | `stations` | level from the HPMS boundary car volume |
| `freight.model` | `trucks` | internal level `hpms` |
| `network.signal_speed_factor` | 0.7 | city arterials only |
| `counts.fha.month` | 10 | October 2024 counts |

### Scenario scale

| | |
|---|---|
| Total population (5 counties) | 2,548,575 |
| Agents simulated | 443,404 (96,414 work · 192,887 non-work · 113,494 outside · 40,609 trucks) |
| Stuck agents | 739 |
| Network | 175,075 nodes · 394,949 links (roads and transit) |
| Simulated mode split (trips, last iteration) | car 76.3% · ride 16.3% · school bus 4.9% · pt 1.4% · walk 1.1% |
| Highway congestion at 8 AM | severe 2.2% · congested 1.5% of highway km |

---

## Headline results

Simulated against observed link volumes at **55 directional counts** (1,320
station-hours). Values are MATSim's count comparison, the average of iterations 1-10.

| Metric | Value | Target | Status |
|--------|------:|--------|:------:|
| **Overall volume (sim/obs)** | **0.860** | 1.0 ± 0.10 | LOW |
| Volume level (interquartile mean) | 0.827 | 1.0 ± 0.10 | LOW |
| Per-station ratio CV | 0.338 | < 0.35 | PASS |
| Correlation (sim vs obs) | 0.913 | > 0.85 | PASS |
| % hourly counts with GEH < 5 | 24.1% | > 85% | CHECK |
| MAE / RMSE | 480 / 728 veh/h | | |

### Time of day

| Block | Hours | Sim/obs |
|-------|-------|----:|
| Night | 0–3 | 0.27 |
| Morning | 4–9 | 0.83 |
| Midday | 10–17 | 0.89 |
| Evening | 18–23 | 0.90 |

The day shape is good (morning, midday and evening within 0.83-0.90) and the spread
between the stations is small (CV 0.34). The level is 14% low, the same direction as
Chicago with the shared parameters. The night is low, as in all regions.

### Demand against the survey (NHTS 2022)

| Quantity | Simulated | NHTS 2022 | Ratio |
|----------|----------:|----------:|------:|
| Trips per person per day | 2.50 | 2.82 | 0.89 |
| Median trip length (after the 1.25 network correction) | | | 0.97 |
| Mean trip length (after the 1.25 network correction) | | | 0.78 |
| Distance travelled per person | | | 0.69 |
| Car share (driver) | 76.3% | 64.1% | +12.2 pp |
| Ride share (passenger) | 16.3% | 23.3% | −7.0 pp |
| Transit share | 1.4% | 1.5% | −0.1 pp |

### Where the error is

| | |
|---|---|
| ![Station ratios](https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/station_ratio_dotplot.png) | ![Hourly error](https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/hourly_relative_error_box.png) |
| Sim/obs ratio per station, sorted | Signed relative error per hour, all stations |

- 9 of the 55 counts are above 1.1, 12 are between 0.9 and 1.1, and 34 are below 0.9.
- The lowest and the highest counts are both on freeway stations that Tareek splits over
  parallel roadways (`-p2`, `-p3`; for example station `000511`: 0.36 on the main
  roadway, 1.39 and 0.23 on two parallel parts). The split of the count between the
  parts is uncertain.
- More figures are in [`evaluation/`](https://github.com/jalal1/TAREEK-Examples/tree/main/denver-20261201/evaluation/). The full set, with captions, is in
  [`report.html`](https://jalal1.github.io/TAREEK-Examples/denver-20261201/report.html).

Data: [`evaluation/volume_comparison.csv`](https://github.com/jalal1/TAREEK-Examples/blob/main/denver-20261201/evaluation/volume_comparison.csv) (per hour,
per station) · [`matsim_output/10.countscompare.txt`](https://github.com/jalal1/TAREEK-Examples/blob/main/denver-20261201/matsim_output/10.countscompare.txt) (MATSim's
own count comparison) · [`matsim_output/`](https://github.com/jalal1/TAREEK-Examples/tree/main/denver-20261201/matsim_output/) (mode and score statistics)

---

## MATSim count graphs

MATSim's own count graphs for iteration 10 are in [`graphs/`](https://github.com/jalal1/TAREEK-Examples/tree/main/denver-20261201/graphs/). GitHub does not
show them. Download or clone the folder and open `graphs/start.html` in a browser.

---

## Per-device count reports

Observed and simulated hourly profiles for each matched count direction
(`dir` = FHA direction code, `link` = matched network link). Click a thumbnail to see
it at full size.

<table>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000002_3_linkid_84390.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000002_3_linkid_84390.png" width="100%"></a><br><sub>CO 000002 dir3 (link 84390)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000002_7_linkid_151171.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000002_7_linkid_151171.png" width="100%"></a><br><sub>CO 000002 dir7 (link 151171)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000003_3_linkid_96302.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000003_3_linkid_96302.png" width="100%"></a><br><sub>CO 000003 dir3 (link 96302)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000003_7_linkid_312714.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000003_7_linkid_312714.png" width="100%"></a><br><sub>CO 000003 dir7 (link 312714)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000006_1_linkid_131048.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000006_1_linkid_131048.png" width="100%"></a><br><sub>CO 000006 dir1 (link 131048)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000006_5_linkid_46600.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000006_5_linkid_46600.png" width="100%"></a><br><sub>CO 000006 dir5 (link 46600)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000107_3_linkid_181839.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000107_3_linkid_181839.png" width="100%"></a><br><sub>CO 000107 dir3 (link 181839)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000107_7_linkid_272034.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000107_7_linkid_272034.png" width="100%"></a><br><sub>CO 000107 dir7 (link 272034)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000108_3_linkid_85308.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000108_3_linkid_85308.png" width="100%"></a><br><sub>CO 000108 dir3 (link 85308)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000108_7_linkid_290331.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000108_7_linkid_290331.png" width="100%"></a><br><sub>CO 000108 dir7 (link 290331)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000503-p2_7_linkid_42886.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000503-p2_7_linkid_42886.png" width="100%"></a><br><sub>CO 000503-p2 dir7 (link 42886)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000503_3_linkid_323494.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000503_3_linkid_323494.png" width="100%"></a><br><sub>CO 000503 dir3 (link 323494)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000503_7_linkid_43058.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000503_7_linkid_43058.png" width="100%"></a><br><sub>CO 000503 dir7 (link 43058)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000504_3_linkid_63879.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000504_3_linkid_63879.png" width="100%"></a><br><sub>CO 000504 dir3 (link 63879)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000504_7_linkid_63880.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000504_7_linkid_63880.png" width="100%"></a><br><sub>CO 000504 dir7 (link 63880)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000506_1_linkid_325856.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000506_1_linkid_325856.png" width="100%"></a><br><sub>CO 000506 dir1 (link 325856)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000506_5_linkid_326426.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000506_5_linkid_326426.png" width="100%"></a><br><sub>CO 000506 dir5 (link 326426)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000510_3_linkid_3902.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000510_3_linkid_3902.png" width="100%"></a><br><sub>CO 000510 dir3 (link 3902)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000510_7_linkid_245206.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000510_7_linkid_245206.png" width="100%"></a><br><sub>CO 000510 dir7 (link 245206)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000511-p2_7_linkid_149221.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000511-p2_7_linkid_149221.png" width="100%"></a><br><sub>CO 000511-p2 dir7 (link 149221)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000511-p3_7_linkid_330311.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000511-p3_7_linkid_330311.png" width="100%"></a><br><sub>CO 000511-p3 dir7 (link 330311)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000511_3_linkid_200209.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000511_3_linkid_200209.png" width="100%"></a><br><sub>CO 000511 dir3 (link 200209)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000511_7_linkid_75950.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000511_7_linkid_75950.png" width="100%"></a><br><sub>CO 000511 dir7 (link 75950)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000512_3_linkid_222011.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000512_3_linkid_222011.png" width="100%"></a><br><sub>CO 000512 dir3 (link 222011)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000512_7_linkid_388835.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000512_7_linkid_388835.png" width="100%"></a><br><sub>CO 000512 dir7 (link 388835)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000661_1_linkid_346581.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000661_1_linkid_346581.png" width="100%"></a><br><sub>CO 000661 dir1 (link 346581)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000661_5_linkid_58380.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_000661_5_linkid_58380.png" width="100%"></a><br><sub>CO 000661 dir5 (link 58380)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_100331_3_linkid_10466.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_100331_3_linkid_10466.png" width="100%"></a><br><sub>CO 100331 dir3 (link 10466)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_100331_7_linkid_130260.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_100331_7_linkid_130260.png" width="100%"></a><br><sub>CO 100331 dir7 (link 130260)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_100990_1_linkid_21398.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_100990_1_linkid_21398.png" width="100%"></a><br><sub>CO 100990 dir1 (link 21398)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_100990_5_linkid_150613.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_100990_5_linkid_150613.png" width="100%"></a><br><sub>CO 100990 dir5 (link 150613)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_101018-p2_1_linkid_110363.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_101018-p2_1_linkid_110363.png" width="100%"></a><br><sub>CO 101018-p2 dir1 (link 110363)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_101018-p2_5_linkid_76395.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_101018-p2_5_linkid_76395.png" width="100%"></a><br><sub>CO 101018-p2 dir5 (link 76395)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_101018_1_linkid_334250.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_101018_1_linkid_334250.png" width="100%"></a><br><sub>CO 101018 dir1 (link 334250)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_101018_5_linkid_333858.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_101018_5_linkid_333858.png" width="100%"></a><br><sub>CO 101018 dir5 (link 333858)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_101702_3_linkid_173728.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_101702_3_linkid_173728.png" width="100%"></a><br><sub>CO 101702 dir3 (link 173728)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_101702_7_linkid_173729.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_101702_7_linkid_173729.png" width="100%"></a><br><sub>CO 101702 dir7 (link 173729)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103078-p2_3_linkid_256274.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103078-p2_3_linkid_256274.png" width="100%"></a><br><sub>CO 103078-p2 dir3 (link 256274)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103078-p2_7_linkid_256264.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103078-p2_7_linkid_256264.png" width="100%"></a><br><sub>CO 103078-p2 dir7 (link 256264)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103078_3_linkid_190899.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103078_3_linkid_190899.png" width="100%"></a><br><sub>CO 103078 dir3 (link 190899)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103078_7_linkid_343403.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103078_7_linkid_343403.png" width="100%"></a><br><sub>CO 103078 dir7 (link 343403)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103380_3_linkid_234577.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103380_3_linkid_234577.png" width="100%"></a><br><sub>CO 103380 dir3 (link 234577)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103380_7_linkid_391324.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103380_7_linkid_391324.png" width="100%"></a><br><sub>CO 103380 dir7 (link 391324)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103387_3_linkid_213569.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103387_3_linkid_213569.png" width="100%"></a><br><sub>CO 103387 dir3 (link 213569)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103387_7_linkid_53512.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103387_7_linkid_53512.png" width="100%"></a><br><sub>CO 103387 dir7 (link 53512)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103608_1_linkid_390263.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103608_1_linkid_390263.png" width="100%"></a><br><sub>CO 103608 dir1 (link 390263)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103608_5_linkid_34444.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103608_5_linkid_34444.png" width="100%"></a><br><sub>CO 103608 dir5 (link 34444)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103684_1_linkid_342942.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103684_1_linkid_342942.png" width="100%"></a><br><sub>CO 103684 dir1 (link 342942)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103684_5_linkid_334337.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103684_5_linkid_334337.png" width="100%"></a><br><sub>CO 103684 dir5 (link 334337)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103926_1_linkid_139081.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103926_1_linkid_139081.png" width="100%"></a><br><sub>CO 103926 dir1 (link 139081)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103926_5_linkid_139082.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_103926_5_linkid_139082.png" width="100%"></a><br><sub>CO 103926 dir5 (link 139082)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_104376_1_linkid_305155.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_104376_1_linkid_305155.png" width="100%"></a><br><sub>CO 104376 dir1 (link 305155)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_104376_5_linkid_176586.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_104376_5_linkid_176586.png" width="100%"></a><br><sub>CO 104376 dir5 (link 176586)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_105029_1_linkid_219391.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_105029_1_linkid_219391.png" width="100%"></a><br><sub>CO 105029 dir1 (link 219391)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_105029_5_linkid_342672.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/denver-20261201/evaluation/device_reports/device_FHA_08_105029_5_linkid_342672.png" width="100%"></a><br><sub>CO 105029 dir5 (link 342672)</sub></td>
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

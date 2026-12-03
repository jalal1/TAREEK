> Full results (report, figures and data): [TAREEK-examples/atlanta-20261202](https://github.com/jalal1/TAREEK-Examples/tree/main/atlanta-20261202)

# Atlanta, GA experiment — 2026-12-02

The first Tareek run for Atlanta, compared against FHA directional traffic counts. It
uses the shared parameter set (the same as the
[Denver](../denver-20261201/), [Portland](../portland-20261201/),
[New York](../newyork-20261201/),
[Birmingham](../birmingham-20261201/) and [Madison](../madison-20261201/) examples),
MATSim 2026.0 and the HPMS road data of 2025. Only the region data is different: the
counties, the population sample and the transit seed rates.

- **Experiment ID:** `atl_std_12_10iter`
- **Region:** 4 Georgia counties — Fulton (`13121`), DeKalb (`13089`), Cobb (`13067`), Gwinnett (`13135`)
- **Scaling factor:** `0.12` (12% population sample) · **MATSim iterations:** 10 · **Mobsim:** `hermes` (MATSim 2026.0, Java 25)
- **Demand:** person-first, NHTS 2022 · **Knobs:** `work_scaling_multiplier` 1.15, `nonwork_trip_share` 1.15
- **Outside traffic:** on (visitors, residents who go out, through cars)
- **Trucks:** truck model on (boundary, through and internal trucks), HPMS road data of 2025
- **Runtime:** ~2 h 25 min total (network and plans 25 min, MATSim 1 h 41 min, evaluation 20 min) on a 16-CPU / 58 GB server (14 threads, 40 GB heap)

The four counties hold 58% of the people of the Atlanta metropolitan area. Clayton
County (the airport), Henry, Cherokee, Forsyth and the other counties of the area are
outside the region; their traffic comes in as outside traffic (39% of all agents).

---

## Full report

**[`report.html`](https://jalal1.github.io/TAREEK-Examples/atlanta-20261202/report.html)** is the complete experiment report: the verdict, the
demand check against the household survey, the count validation, the trucks, and all the
evaluation figures. It loads its images from the `evaluation/` folder next to it.

> **How to open it:** [view the report online](https://jalal1.github.io/TAREEK-Examples/atlanta-20261202/report.html). To view it offline, clone
> [TAREEK-Examples](https://github.com/jalal1/TAREEK-Examples) (or download it as a ZIP file) and open
> `atlanta-20261202/report.html` in a web browser. Keep the `evaluation/` folder next to
> `report.html`, because the report loads its images from it.

To make the same report for your own run:

```bash
python scripts/experiment_report.py experiments/<experiment-id> --no-pdf --link-images
```

---

## Region data

| Item | Value | Source |
|------|-------|--------|
| Transit seeds | bus 0.02, rail 0.01 (blend 0.5 with the survey) | ACS 2023 commute shares of the 4 counties: bus 2.0%, rail 1.2% |
| Transit feeds | MARTA (bus and rail), Gwinnett County Transit, CobbLinc, Connect Douglas, Georgia Tech Stinger | Mobility Database. The MARTA feed is marked "inactive" in the catalog, but MARTA runs and has no other feed, so Tareek uses it (its timetable ended on 2026-08-21). Feeds whose timetables ended more than a year ago (the Atlanta Streetcar 2017, Xpress 2025-07 and others) are not used. |
| Shops, schools and other places | from the Georgia OSM extract (Geofabrik) | read with osmium, inside the Census county polygons |

### Outside traffic

235,784 agents (39% of all agents) cross the boundary of the four counties: 131,149
visitors, 98,270 residents who go out and come back, and 6,365 through cars. The level
comes from the HPMS car volume at the boundary stations (1,965,405 car crossings per
weekday, against 841,221 from NextGen: ×2.34).

### Trucks

55,600 truck trips: 16,804 inbound, 16,650 outbound, 3,526 through and 18,620 internal.
The internal level makes the planned truck-km equal to the HPMS truck-km of the four
counties: 4.33 million single-unit and 4.39 million combination truck-km per day (2025
data; 134.5 million vehicle-km per day on the HPMS roads).

---

## How to reproduce

This run used [`config_used.json`](config_used.json). To run it again, copy the config
into the `config/` folder and start it:

```bash
# from the repository root, with the virtualenv activated
cp examples/atlanta-20261202/config_used.json config/atlanta.json
python run_experiment.py --config config/atlanta.json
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
makes them again from the config. The first run downloads the Georgia OSM extract, the
GTFS feeds and the HPMS road data of Georgia.

For the setup steps, see the **[project README](https://github.com/jalal1/TAREEK#quick-start)**. The API
keys in the config are **optional** — see [Optional API keys](#optional-api-keys).

---

## Configuration

- [`config_used.json`](config_used.json) — the full Tareek config for this run
- [`config.xml`](config.xml) — the MATSim config that Tareek made
- [`counts.xml`](https://github.com/jalal1/TAREEK-Examples/blob/main/atlanta-20261202/counts.xml) — the observed counts given to MATSim
- [`matched_devices.csv`](https://github.com/jalal1/TAREEK-Examples/blob/main/atlanta-20261202/matched_devices.csv) — FHA count devices matched to network links
- [`demand_budget.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/atlanta-20261202/demand_budget.json) — the person-first demand budget
- [`external_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/atlanta-20261202/external_summary.json) — the outside traffic: stations, level, agents
- [`freight_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/atlanta-20261202/freight_summary.json) — the truck model: stations, levels, trips
- [`od_matrix_diagnostics.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/atlanta-20261202/od_matrix_diagnostics.json) — checks on the work OD matrix
- [`experiment_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/atlanta-20261202/experiment_summary.json) — the full machine-readable run summary
- [`experiment_20261202_014553.log`](https://github.com/jalal1/TAREEK-Examples/blob/main/atlanta-20261202/experiment_20261202_014553.log) — the run log

### Key parameters

| Parameter | Value | Notes |
|-----------|-------|-------|
| `scaling_factor` (population) | **0.12** | 12% sample of the full population |
| MATSim iterations | **10** | innovation stops after iteration 8 |
| `matsim.version` | `matsim_2026` | MATSim 2026.0 |
| `controller.mobsim` | **hermes** | `hermes.endTime` 36:00:00 |
| `flowCapacityFactor` | 0.12 | equal to the scaling factor, copied to hermes |
| `storageCapacityFactor` | 0.144 | 1.2 × the flow factor, copied to hermes |
| `countsScaleFactor` | 8.33 | 1 / flowCapacityFactor |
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
| Total population (4 counties) | 3,554,087 |
| Agents simulated | 608,577 (95,264 work · 221,929 non-work · 235,784 outside · 55,600 trucks) |
| Stuck agents | 10,409 |
| Network | 252,260 nodes · 541,225 links (roads and transit) |
| Simulated mode split (trips, last iteration) | car 79.5% · ride 14.4% · school bus 4.5% · walk 1.0% · pt 0.6% |
| Highway congestion at 8 AM | severe 3.9% · congested 2.7% of highway km |

---

## Headline results

Simulated against observed link volumes at **94 directional counts** (2,256
station-hours). Values are MATSim's count comparison, the average of iterations 1-10.

| Metric | Value | Target | Status |
|--------|------:|--------|:------:|
| **Overall volume (sim/obs)** | **0.881** | 1.0 ± 0.10 | LOW |
| Volume level (interquartile mean) | 0.808 | 1.0 ± 0.10 | LOW |
| Per-station ratio CV | 1.574 | < 0.35 | CHECK (one station, see below) |
| Correlation (sim vs obs) | 0.839 | > 0.85 | CHECK |
| % hourly counts with GEH < 5 | 16.8% | > 85% | CHECK |
| MAE / RMSE | 781 / 1,173 veh/h | | |

### Time of day

| Block | Hours | Sim/obs |
|-------|-------|----:|
| Night | 0–3 | 0.28 |
| Morning | 4–9 | 0.86 |
| Midday | 10–17 | 0.99 |
| Evening | 18–23 | 0.80 |

From 7 h to 17 h every hour is between 0.90 and 1.07. Unlike Seattle and Portland,
the late evening is low here (0.69-0.79 from 19 h).

### Demand against the survey (NHTS 2022)

| Quantity | Simulated | NHTS 2022 | Ratio |
|----------|----------:|----------:|------:|
| Trips per person per day | 2.36 | 2.82 | 0.84 |
| Median trip length (after the 1.25 network correction) | | | 1.07 |
| Mean trip length (after the 1.25 network correction) | | | 0.85 |
| Distance travelled per person | | | 0.71 |
| Car share (driver) | 79.5% | 64.1% | +15.4 pp |
| Ride share (passenger) | 14.4% | 23.3% | −8.9 pp |
| Transit share | 0.6% | 1.5% | −0.9 pp |

### Where the error is

| | |
|---|---|
| ![Station ratios](https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/station_ratio_dotplot.png) | ![Hourly error](https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/hourly_relative_error_box.png) |
| Sim/obs ratio per station, sorted | Signed relative error per hour, all stations |

- 23 of the 94 counts are above 1.1, 11 are between 0.9 and 1.1, and 60 are below 0.9.
- **One station makes most of the spread.** Station `00R380` on the Downtown Connector
  (I-75/85) counts 6,258 vehicles per day, but it is matched to the 7-lane main roadway
  and gets 17.7 times its count. Its count is the size of a ramp or a side roadway.
  Without this station, the spread is 0.81, not 1.57.
- The Georgia stations with an `R` code (20 count directions) are mostly of this kind:
  together they are 1.69 times their counts. Without them, the total is 0.78 (CV 0.89),
  the same level as Chicago (0.75) and Denver (0.86) with the shared parameters.
- More figures are in [`evaluation/`](https://github.com/jalal1/TAREEK-Examples/tree/main/atlanta-20261202/evaluation/). The full set, with captions, is in
  [`report.html`](https://jalal1.github.io/TAREEK-Examples/atlanta-20261202/report.html).

Data: [`evaluation/volume_comparison.csv`](https://github.com/jalal1/TAREEK-Examples/blob/main/atlanta-20261202/evaluation/volume_comparison.csv) (per hour,
per station) · [`matsim_output/10.countscompare.txt`](https://github.com/jalal1/TAREEK-Examples/blob/main/atlanta-20261202/matsim_output/10.countscompare.txt) (MATSim's
own count comparison) · [`matsim_output/`](https://github.com/jalal1/TAREEK-Examples/tree/main/atlanta-20261202/matsim_output/) (mode and score statistics)

---

## MATSim count graphs

MATSim's own count graphs for iteration 10 are in [`graphs/`](https://github.com/jalal1/TAREEK-Examples/tree/main/atlanta-20261202/graphs/). GitHub does not
show them. Download or clone the folder and open `graphs/start.html` in a browser.

---

## Per-device count reports

Observed and simulated hourly profiles for each matched count direction
(`dir` = FHA direction code, `link` = matched network link). Click a thumbnail to see
it at full size.

<table>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000001_1_linkid_251712.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000001_1_linkid_251712.png" width="100%"></a><br><sub>GA 000001 dir1 (link 251712)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000001_5_linkid_269718.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000001_5_linkid_269718.png" width="100%"></a><br><sub>GA 000001 dir5 (link 269718)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000004_1_linkid_49651.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000004_1_linkid_49651.png" width="100%"></a><br><sub>GA 000004 dir1 (link 49651)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000004_5_linkid_531195.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000004_5_linkid_531195.png" width="100%"></a><br><sub>GA 000004 dir5 (link 531195)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000009-p2_1_linkid_460708.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000009-p2_1_linkid_460708.png" width="100%"></a><br><sub>GA 000009-p2 dir1 (link 460708)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000009_1_linkid_34270.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000009_1_linkid_34270.png" width="100%"></a><br><sub>GA 000009 dir1 (link 34270)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000009_5_linkid_338454.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000009_5_linkid_338454.png" width="100%"></a><br><sub>GA 000009 dir5 (link 338454)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000011_1_linkid_17439.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000011_1_linkid_17439.png" width="100%"></a><br><sub>GA 000011 dir1 (link 17439)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000011_5_linkid_17364.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000011_5_linkid_17364.png" width="100%"></a><br><sub>GA 000011 dir5 (link 17364)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000049_1_linkid_179595.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000049_1_linkid_179595.png" width="100%"></a><br><sub>GA 000049 dir1 (link 179595)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000049_5_linkid_179594.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000049_5_linkid_179594.png" width="100%"></a><br><sub>GA 000049 dir5 (link 179594)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000077-p2_3_linkid_445555.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000077-p2_3_linkid_445555.png" width="100%"></a><br><sub>GA 000077-p2 dir3 (link 445555)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000077_3_linkid_291444.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000077_3_linkid_291444.png" width="100%"></a><br><sub>GA 000077 dir3 (link 291444)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000077_7_linkid_126443.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000077_7_linkid_126443.png" width="100%"></a><br><sub>GA 000077 dir7 (link 126443)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000078_1_linkid_519567.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000078_1_linkid_519567.png" width="100%"></a><br><sub>GA 000078 dir1 (link 519567)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000078_5_linkid_468402.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000078_5_linkid_468402.png" width="100%"></a><br><sub>GA 000078 dir5 (link 468402)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000082_1_linkid_35935.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000082_1_linkid_35935.png" width="100%"></a><br><sub>GA 000082 dir1 (link 35935)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000082_5_linkid_35934.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000082_5_linkid_35934.png" width="100%"></a><br><sub>GA 000082 dir5 (link 35934)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000085_3_linkid_160362.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000085_3_linkid_160362.png" width="100%"></a><br><sub>GA 000085 dir3 (link 160362)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000085_7_linkid_160363.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000085_7_linkid_160363.png" width="100%"></a><br><sub>GA 000085 dir7 (link 160363)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000091_1_linkid_295870.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000091_1_linkid_295870.png" width="100%"></a><br><sub>GA 000091 dir1 (link 295870)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000091_5_linkid_295871.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000091_5_linkid_295871.png" width="100%"></a><br><sub>GA 000091 dir5 (link 295871)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000093_3_linkid_42123.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000093_3_linkid_42123.png" width="100%"></a><br><sub>GA 000093 dir3 (link 42123)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000093_7_linkid_42124.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000093_7_linkid_42124.png" width="100%"></a><br><sub>GA 000093 dir7 (link 42124)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000109_1_linkid_420241.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000109_1_linkid_420241.png" width="100%"></a><br><sub>GA 000109 dir1 (link 420241)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000109_5_linkid_294089.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000109_5_linkid_294089.png" width="100%"></a><br><sub>GA 000109 dir5 (link 294089)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000112_3_linkid_257291.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000112_3_linkid_257291.png" width="100%"></a><br><sub>GA 000112 dir3 (link 257291)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000112_7_linkid_483216.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000112_7_linkid_483216.png" width="100%"></a><br><sub>GA 000112 dir7 (link 483216)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000113_3_linkid_538208.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000113_3_linkid_538208.png" width="100%"></a><br><sub>GA 000113 dir3 (link 538208)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000113_7_linkid_131975.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000113_7_linkid_131975.png" width="100%"></a><br><sub>GA 000113 dir7 (link 131975)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000130_1_linkid_131266.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000130_1_linkid_131266.png" width="100%"></a><br><sub>GA 000130 dir1 (link 131266)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000130_5_linkid_204382.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000130_5_linkid_204382.png" width="100%"></a><br><sub>GA 000130 dir5 (link 204382)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000189_3_linkid_438541.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000189_3_linkid_438541.png" width="100%"></a><br><sub>GA 000189 dir3 (link 438541)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000189_7_linkid_438540.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000189_7_linkid_438540.png" width="100%"></a><br><sub>GA 000189 dir7 (link 438540)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000192_1_linkid_323388.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000192_1_linkid_323388.png" width="100%"></a><br><sub>GA 000192 dir1 (link 323388)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000192_5_linkid_323389.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000192_5_linkid_323389.png" width="100%"></a><br><sub>GA 000192 dir5 (link 323389)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000195_1_linkid_344441.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000195_1_linkid_344441.png" width="100%"></a><br><sub>GA 000195 dir1 (link 344441)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000195_5_linkid_397124.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000195_5_linkid_397124.png" width="100%"></a><br><sub>GA 000195 dir5 (link 397124)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000199_3_linkid_246860.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000199_3_linkid_246860.png" width="100%"></a><br><sub>GA 000199 dir3 (link 246860)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000199_7_linkid_440908.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000199_7_linkid_440908.png" width="100%"></a><br><sub>GA 000199 dir7 (link 440908)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000200_1_linkid_425740.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000200_1_linkid_425740.png" width="100%"></a><br><sub>GA 000200 dir1 (link 425740)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000200_5_linkid_26209.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000200_5_linkid_26209.png" width="100%"></a><br><sub>GA 000200 dir5 (link 26209)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000211_3_linkid_482883.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000211_3_linkid_482883.png" width="100%"></a><br><sub>GA 000211 dir3 (link 482883)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000211_7_linkid_482882.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000211_7_linkid_482882.png" width="100%"></a><br><sub>GA 000211 dir7 (link 482882)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000216_1_linkid_48821.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000216_1_linkid_48821.png" width="100%"></a><br><sub>GA 000216 dir1 (link 48821)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000216_5_linkid_187495.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000216_5_linkid_187495.png" width="100%"></a><br><sub>GA 000216 dir5 (link 187495)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000230_3_linkid_225722.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000230_3_linkid_225722.png" width="100%"></a><br><sub>GA 000230 dir3 (link 225722)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000230_7_linkid_443069.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000230_7_linkid_443069.png" width="100%"></a><br><sub>GA 000230 dir7 (link 443069)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000231_3_linkid_104049.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000231_3_linkid_104049.png" width="100%"></a><br><sub>GA 000231 dir3 (link 104049)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000231_7_linkid_465635.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000231_7_linkid_465635.png" width="100%"></a><br><sub>GA 000231 dir7 (link 465635)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000269_3_linkid_322058.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000269_3_linkid_322058.png" width="100%"></a><br><sub>GA 000269 dir3 (link 322058)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000269_7_linkid_322059.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000269_7_linkid_322059.png" width="100%"></a><br><sub>GA 000269 dir7 (link 322059)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000288_3_linkid_194542.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000288_3_linkid_194542.png" width="100%"></a><br><sub>GA 000288 dir3 (link 194542)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000288_7_linkid_45160.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000288_7_linkid_45160.png" width="100%"></a><br><sub>GA 000288 dir7 (link 45160)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000308_1_linkid_110905.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000308_1_linkid_110905.png" width="100%"></a><br><sub>GA 000308 dir1 (link 110905)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000308_5_linkid_21278.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000308_5_linkid_21278.png" width="100%"></a><br><sub>GA 000308 dir5 (link 21278)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000311_1_linkid_118316.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000311_1_linkid_118316.png" width="100%"></a><br><sub>GA 000311 dir1 (link 118316)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000311_5_linkid_118322.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000311_5_linkid_118322.png" width="100%"></a><br><sub>GA 000311 dir5 (link 118322)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000313_3_linkid_85942.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000313_3_linkid_85942.png" width="100%"></a><br><sub>GA 000313 dir3 (link 85942)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000313_7_linkid_187441.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000313_7_linkid_187441.png" width="100%"></a><br><sub>GA 000313 dir7 (link 187441)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000315_3_linkid_126444.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000315_3_linkid_126444.png" width="100%"></a><br><sub>GA 000315 dir3 (link 126444)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000315_7_linkid_453087.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000315_7_linkid_453087.png" width="100%"></a><br><sub>GA 000315 dir7 (link 453087)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000322-p2_5_linkid_486330.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000322-p2_5_linkid_486330.png" width="100%"></a><br><sub>GA 000322-p2 dir5 (link 486330)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000322_1_linkid_17362.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000322_1_linkid_17362.png" width="100%"></a><br><sub>GA 000322 dir1 (link 17362)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000322_5_linkid_375931.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000322_5_linkid_375931.png" width="100%"></a><br><sub>GA 000322 dir5 (link 375931)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000345_3_linkid_290011.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000345_3_linkid_290011.png" width="100%"></a><br><sub>GA 000345 dir3 (link 290011)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000346-p2_7_linkid_301181.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000346-p2_7_linkid_301181.png" width="100%"></a><br><sub>GA 000346-p2 dir7 (link 301181)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000346-p3_7_linkid_407594.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000346-p3_7_linkid_407594.png" width="100%"></a><br><sub>GA 000346-p3 dir7 (link 407594)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000346-p4_7_linkid_69115.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000346-p4_7_linkid_69115.png" width="100%"></a><br><sub>GA 000346-p4 dir7 (link 69115)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000346_7_linkid_177642.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000346_7_linkid_177642.png" width="100%"></a><br><sub>GA 000346 dir7 (link 177642)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000368_1_linkid_25435.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000368_1_linkid_25435.png" width="100%"></a><br><sub>GA 000368 dir1 (link 25435)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000368_5_linkid_307965.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000368_5_linkid_307965.png" width="100%"></a><br><sub>GA 000368 dir5 (link 307965)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000382_3_linkid_252240.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000382_3_linkid_252240.png" width="100%"></a><br><sub>GA 000382 dir3 (link 252240)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000382_7_linkid_479337.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_000382_7_linkid_479337.png" width="100%"></a><br><sub>GA 000382 dir7 (link 479337)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R350_1_linkid_511018.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R350_1_linkid_511018.png" width="100%"></a><br><sub>GA 00R350 dir1 (link 511018)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R352_7_linkid_67622.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R352_7_linkid_67622.png" width="100%"></a><br><sub>GA 00R352 dir7 (link 67622)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R353_5_linkid_377263.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R353_5_linkid_377263.png" width="100%"></a><br><sub>GA 00R353 dir5 (link 377263)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R357-p2_1_linkid_495487.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R357-p2_1_linkid_495487.png" width="100%"></a><br><sub>GA 00R357-p2 dir1 (link 495487)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R357_1_linkid_368310.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R357_1_linkid_368310.png" width="100%"></a><br><sub>GA 00R357 dir1 (link 368310)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R371-p2_1_linkid_396308.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R371-p2_1_linkid_396308.png" width="100%"></a><br><sub>GA 00R371-p2 dir1 (link 396308)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R371_1_linkid_175579.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R371_1_linkid_175579.png" width="100%"></a><br><sub>GA 00R371 dir1 (link 175579)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R372-p2_3_linkid_495466.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R372-p2_3_linkid_495466.png" width="100%"></a><br><sub>GA 00R372-p2 dir3 (link 495466)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R372_3_linkid_512133.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R372_3_linkid_512133.png" width="100%"></a><br><sub>GA 00R372 dir3 (link 512133)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R373-p2_3_linkid_495467.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R373-p2_3_linkid_495467.png" width="100%"></a><br><sub>GA 00R373-p2 dir3 (link 495467)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R373_3_linkid_304813.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R373_3_linkid_304813.png" width="100%"></a><br><sub>GA 00R373 dir3 (link 304813)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R374_3_linkid_515777.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R374_3_linkid_515777.png" width="100%"></a><br><sub>GA 00R374 dir3 (link 515777)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R376_3_linkid_472629.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R376_3_linkid_472629.png" width="100%"></a><br><sub>GA 00R376 dir3 (link 472629)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R377-p2_7_linkid_472644.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R377-p2_7_linkid_472644.png" width="100%"></a><br><sub>GA 00R377-p2 dir7 (link 472644)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R377_7_linkid_41038.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R377_7_linkid_41038.png" width="100%"></a><br><sub>GA 00R377 dir7 (link 41038)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R378-p2_5_linkid_531792.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R378-p2_5_linkid_531792.png" width="100%"></a><br><sub>GA 00R378-p2 dir5 (link 531792)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R378_5_linkid_334627.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R378_5_linkid_334627.png" width="100%"></a><br><sub>GA 00R378 dir5 (link 334627)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R380_1_linkid_289169.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/atlanta-20261202/evaluation/device_reports/device_FHA_13_00R380_1_linkid_289169.png" width="100%"></a><br><sub>GA 00R380 dir1 (link 289169)</sub></td>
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

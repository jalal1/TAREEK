> Full results (report, figures and data): [TAREEK-examples/houston-20261202](https://github.com/jalal1/TAREEK-Examples/tree/main/houston-20261202)

# Houston, TX experiment — 2026-12-02

A Tareek run for Houston, compared against FHA directional traffic counts. It uses
MATSim 2026.0, the HPMS road data of 2025 and the parameter set of the other examples
(for example [Denver](../denver-20261201/) and [Seattle](../seattle-20261202/)),
with one change for Houston: the two demand knobs are **1.45** (Los Angeles, Chicago and
Phoenix use 1.50; the other examples use 1.15). A first run with the knobs at 1.15 gave a total of 0.743. With 1.45 the total is
0.863, and the demand is still below the NHTS survey (0.91 trips per person).

- **Experiment ID:** `hou_k145_08_10iter`
- **Region:** Harris, Fort Bend and Montgomery counties, Texas (`48201`, `48157`, `48339`)
- **Scaling factor:** `0.08` (8% population sample) · **MATSim iterations:** 10 · **Mobsim:** `hermes` (MATSim 2026.0, Java 25)
- **Demand:** person-first, NHTS 2022 · **Knobs:** `work_scaling_multiplier` 1.45, `nonwork_trip_share` 1.45
- **Outside traffic:** on (visitors, residents who go out, through cars)
- **Trucks:** truck model on (boundary, through and internal trucks), HPMS road data of 2025
- **Runtime:** ~2 h 40 min total (plans 21 min, MATSim 1 h 51 min, evaluation 24 min) on a 16-CPU / 58 GB server (14 threads, 40 GB heap). The network of the first Houston run was used again.

The three counties hold most of the people of the Houston metropolitan area. Galveston,
Brazoria, Waller, Liberty and Chambers counties are outside the region; their traffic
comes in as outside traffic.

---

## Full report

**[`report.html`](https://jalal1.github.io/TAREEK-Examples/houston-20261202/report.html)** is the complete experiment report: the verdict, the
demand check against the household survey, the count validation, the trucks, and all the
evaluation figures. It loads its images from the `evaluation/` folder next to it.

> **How to open it:** [view the report online](https://jalal1.github.io/TAREEK-Examples/houston-20261202/report.html). To view it offline, clone
> [TAREEK-Examples](https://github.com/jalal1/TAREEK-Examples) (or download it as a ZIP file) and open
> `houston-20261202/report.html` in a web browser. Keep the `evaluation/` folder next to
> `report.html`, because the report loads its images from it.

To make the same report for your own run:

```bash
python scripts/experiment_report.py experiments/<experiment-id> --no-pdf --link-images
```

---

## Region data

| Item | Value | Source |
|------|-------|--------|
| Transit seeds | bus 0.02, rail 0.001 (blend 0.5 with the survey) | ACS 2023 commute shares: Harris County bus 2.2%, light rail 0.1%; Fort Bend and Montgomery bus 0.8-0.9% |
| Transit feeds | METRO Houston (bus and light rail), Fort Bend County Transit, Connect Transit | Mobility Database. The Connect Transit feed is marked "inactive", but the agency has no other feed, so Tareek uses it. |
| Shops, schools and other places | from the Texas OSM extract (Geofabrik) | read with osmium, inside the Census county polygons |

### Why the demand knobs are 1.45

The knobs scale the work and non-work plans to correct for the trips that the survey
does not record. With 1.15 the count total was 0.743, and all time blocks were low
(morning 0.71, midday 0.84, evening 0.68), and the trips per person were below the
survey (0.89). With 1.45:

| | Knobs 1.15 | Knobs 1.45 |
|---|---:|---:|
| Agents | 517,175 | 593,381 |
| Count total (sim/obs) | 0.743 | **0.863** |
| Per-station ratio CV | 0.50 | 0.48 |
| Morning / midday / evening | 0.71 / 0.84 / 0.68 | 0.81 / 0.96 / 0.83 |
| Trips per person (NHTS ratio) | 0.89 | 0.91 |
| Distance per person (NHTS ratio) | | 0.85 |

The knobs went up by 26% and the count total went up by 16%. The demand checks stay
below the survey, so the demand is not larger than the survey supports.

### Outside traffic

80,603 agents (13.6% of all agents) cross the region boundary: 42,283 visitors, 36,336
residents who go out and come back, and 1,984 through cars. The level comes from the
HPMS car volume at the boundary stations (1,016,889 car crossings per weekday, against
312,557 from NextGen: ×3.25).

### Trucks

65,565 truck trips: 9,188 inbound, 10,112 outbound, 1,792 through and 44,473 internal.
The HPMS truck-km of the three counties is 8.51 million single-unit and 8.31 million
combination truck-km per day (2025 data; 232.4 million vehicle-km per day on the HPMS
roads, so trucks are 7.2% of the vehicle-km). The boundary and through combination
trucks already use all the combination truck-km, so all internal trucks are
single-unit. Trucks are 11% of the agents. In iteration 10 they are 6.5% of the
simulated volume at the count stations (median station 5.7%).

---

## How to reproduce

This run used [`config_used.json`](config_used.json). To run it again, copy the config
into the `config/` folder and start it:

```bash
# from the repository root, with the virtualenv activated
cp examples/houston-20261202/config_used.json config/houston.json
python run_experiment.py --config config/houston.json
```

Before you start, change these values in the config for your machine:

| Field | Value in this run | Change to |
|-------|-------------------|-----------|
| `data.data_dir` | server path | `"../data"`, or set the `TAREEK_DATA_DIR` environment variable |
| `matsim.java_executable` | server path to Java 25 | your Java 25 (or remove it and set `TAREEK_JAVA_25`) |
| `matsim.heap_size_gb` | 40 | less than your RAM |
| `plan_generation.num_processes` | 14 | your CPU count, or less |
| `network.rebuild_network` | false | true for the first run (no network on disk yet) |

MATSim 2026.0 needs Java 25 and its library folder:
`python scripts/install_matsim.py matsim_2026`.

Output goes to `experiments/<experiment-id>/`. The large files (`network.xml`,
`plans.xml`, the MATSim `output/` folder) are **not** in this folder. The run above
makes them again from the config. The first run downloads the Texas OSM extract,
the GTFS feeds and the HPMS road data of Texas.

For the setup steps, see the **[project README](https://github.com/jalal1/TAREEK#quick-start)**. The API
keys in the config are **optional** — see [Optional API keys](#optional-api-keys).

---

## Configuration

- [`config_used.json`](config_used.json) — the full Tareek config for this run
- [`config.xml`](config.xml) — the MATSim config that Tareek made
- [`counts.xml`](https://github.com/jalal1/TAREEK-Examples/blob/main/houston-20261202/counts.xml) — the observed counts given to MATSim
- [`matched_devices.csv`](https://github.com/jalal1/TAREEK-Examples/blob/main/houston-20261202/matched_devices.csv) — FHA count devices matched to network links
- [`demand_budget.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/houston-20261202/demand_budget.json) — the person-first demand budget
- [`external_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/houston-20261202/external_summary.json) — the outside traffic: stations, level, agents
- [`freight_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/houston-20261202/freight_summary.json) — the truck model: stations, levels, trips
- [`od_matrix_diagnostics.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/houston-20261202/od_matrix_diagnostics.json) — checks on the work OD matrix
- [`experiment_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/houston-20261202/experiment_summary.json) — the full machine-readable run summary
- [`experiment_20261202_183356.log`](https://github.com/jalal1/TAREEK-Examples/blob/main/houston-20261202/experiment_20261202_183356.log) — the run log

### Key parameters

| Parameter | Value | Notes |
|-----------|-------|-------|
| `scaling_factor` (population) | **0.08** | 8% sample of the full population |
| MATSim iterations | **10** | innovation stops after iteration 8 |
| `matsim.version` | `matsim_2026` | MATSim 2026.0 |
| `controller.mobsim` | **hermes** | `hermes.endTime` 36:00:00 |
| `flowCapacityFactor` | 0.08 | equal to the scaling factor, copied to hermes |
| `storageCapacityFactor` | 0.096 | 1.2 × the flow factor, copied to hermes |
| `countsScaleFactor` | 12.5 | 1 / flowCapacityFactor |
| `work_scaling_multiplier` | **1.45** | under-reporting correction, tuned for Houston |
| `nonwork_trip_share` | **1.45** | under-reporting correction, tuned for Houston |
| `modes.bus.config_rate` / `modes.rail.config_rate` | 0.02 / 0.001 | ACS 2023 transit shares, blend 0.5 with the survey |
| `od_matrix.boundary_policy` | `drop` | the outside traffic stream replaces the boundary commuters |
| `external.total_source` | `stations` | level from the HPMS boundary car volume |
| `freight.model` | `trucks` | internal level `hpms` |
| `network.signal_speed_factor` | 0.7 | city arterials only |
| `counts.fha.month` | 10 | October 2024 counts |

### Scenario scale

| | |
|---|---|
| Total population (3 counties) | 6,174,286 |
| Agents simulated | 593,381 (143,110 work · 304,103 non-work · 80,603 outside · 65,565 trucks) |
| Stuck agents | 1,053 |
| Network | 375,069 nodes · 830,286 links (roads and transit) |
| Simulated mode split (trips, last iteration) | car 74.0% · ride 18.5% · school bus 5.5% · walk 1.3% · pt 0.7% |

---

## Headline results

Simulated against observed link volumes at **24 directional counts** (9 count sites,
576 station-hours). Values are MATSim's count comparison, the average of iterations 1-10.

| Metric | Value | Target | Status |
|--------|------:|--------|:------:|
| **Overall volume (sim/obs)** | **0.863** | 1.0 ± 0.10 | LOW |
| Volume level (interquartile mean) | 0.828 | 1.0 ± 0.10 | LOW |
| Per-station ratio CV | 0.485 | < 0.35 | CHECK |
| Correlation (sim vs obs) | 0.850 | > 0.85 | OK |
| % hourly counts with GEH < 5 | 7.6% | > 85% | CHECK |
| MAE / RMSE | 1,107 / 1,433 veh/h | | |

At iteration 10 alone (from its events) the total is 0.95, and 0.88 without the trucks.

### Time of day

| Block | Hours | Sim/obs |
|-------|-------|----:|
| Night | 0–3 | 0.19 |
| Morning | 4–9 | 0.81 |
| Midday | 10–17 | 0.96 |
| Evening | 18–23 | 0.83 |

### Demand against the survey (NHTS 2022)

| Quantity | Simulated | NHTS 2022 | Ratio |
|----------|----------:|----------:|------:|
| Trips per person per day | 2.57 | 2.82 | 0.91 |
| Median trip length (after the 1.25 network correction) | | | 1.08 |
| Mean trip length (after the 1.25 network correction) | | | 0.93 |
| Distance travelled per person | | | 0.85 |
| Car share (driver) | 74.0% | 64.1% | +9.9 pp |
| Ride share (passenger) | 18.5% | 23.3% | −4.8 pp |
| Transit share | 0.7% | 1.5% | −0.8 pp |

### Where the error is

| | |
|---|---|
| ![Station ratios](https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/station_ratio_dotplot.png) | ![Hourly error](https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/hourly_relative_error_box.png) |
| Sim/obs ratio per station, sorted | Signed relative error per hour, all stations |

- 5 of the 24 counts are above 1.1, 5 are between 0.9 and 1.1, and 14 are below 0.9.
  The middle 80% of the counts are between 0.39 and 1.38.
- **Main lanes against parallel roadways.** Some count sites have a count on the main
  lanes and a second count on a parallel roadway. At site `S258` the main lanes are at
  1.50 and 1.68 and the parallel roadway at 0.10 and 0.39; the two together are at 1.12
  and 1.25. At site `S140`, two parallel roadway counts have the same observed value, so
  one count is used two times. The cause is the matching of the counts to the links,
  not the demand. A fix to the matching is planned.
- **Site `S3` in the north-west** is low on all its counts (0.28-0.48). We did not find
  the cause yet.
- **I-10 east of the city (site `A125`)** is at 0.55-0.60. Trucks are 22-25% of the
  simulated volume there.
- **The night is low (0.19)** as in the other regions: the plans have few trips between
  midnight and 4 h.
- More figures are in [`evaluation/`](https://github.com/jalal1/TAREEK-Examples/tree/main/houston-20261202/evaluation/). The full set, with captions, is in
  [`report.html`](https://jalal1.github.io/TAREEK-Examples/houston-20261202/report.html).

Data: [`evaluation/volume_comparison.csv`](https://github.com/jalal1/TAREEK-Examples/blob/main/houston-20261202/evaluation/volume_comparison.csv) (per hour,
per station) · [`matsim_output/10.countscompare.txt`](https://github.com/jalal1/TAREEK-Examples/blob/main/houston-20261202/matsim_output/10.countscompare.txt) (MATSim's
own count comparison) · [`matsim_output/`](https://github.com/jalal1/TAREEK-Examples/tree/main/houston-20261202/matsim_output/) (mode and score statistics)

---

## MATSim count graphs

MATSim's own count graphs for iteration 10 are in [`graphs/`](https://github.com/jalal1/TAREEK-Examples/tree/main/houston-20261202/graphs/). GitHub does not
show them. Download or clone the folder and open `graphs/start.html` in a browser.

---

## Per-device count reports

Observed and simulated hourly profiles for each matched count direction
(`dir` = FHA direction code, `link` = matched network link). Click a thumbnail to see
it at full size.

<table>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_0000S3-p2_7_linkid_789298.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_0000S3-p2_7_linkid_789298.png" width="100%"></a><br><sub>TX 0000S3-p2 dir7 (link 789298)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_0000S3_3_linkid_201997.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_0000S3_3_linkid_201997.png" width="100%"></a><br><sub>TX 0000S3 dir3 (link 201997)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_0000S3_7_linkid_788560.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_0000S3_7_linkid_788560.png" width="100%"></a><br><sub>TX 0000S3 dir7 (link 788560)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00A125_3_linkid_710181.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00A125_3_linkid_710181.png" width="100%"></a><br><sub>TX 00A125 dir3 (link 710181)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00A125_7_linkid_37101.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00A125_7_linkid_37101.png" width="100%"></a><br><sub>TX 00A125 dir7 (link 37101)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00A226-p2_1_linkid_33372.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00A226-p2_1_linkid_33372.png" width="100%"></a><br><sub>TX 00A226-p2 dir1 (link 33372)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00A226_1_linkid_531031.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00A226_1_linkid_531031.png" width="100%"></a><br><sub>TX 00A226 dir1 (link 531031)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00A226_5_linkid_244851.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00A226_5_linkid_244851.png" width="100%"></a><br><sub>TX 00A226 dir5 (link 244851)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00A316_1_linkid_686287.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00A316_1_linkid_686287.png" width="100%"></a><br><sub>TX 00A316 dir1 (link 686287)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00A316_5_linkid_210730.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00A316_5_linkid_210730.png" width="100%"></a><br><sub>TX 00A316 dir5 (link 210730)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S140-p2_5_linkid_143724.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S140-p2_5_linkid_143724.png" width="100%"></a><br><sub>TX 00S140-p2 dir5 (link 143724)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S140-p3_5_linkid_81689.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S140-p3_5_linkid_81689.png" width="100%"></a><br><sub>TX 00S140-p3 dir5 (link 81689)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S140_1_linkid_752443.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S140_1_linkid_752443.png" width="100%"></a><br><sub>TX 00S140 dir1 (link 752443)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S140_5_linkid_531155.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S140_5_linkid_531155.png" width="100%"></a><br><sub>TX 00S140 dir5 (link 531155)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S155_3_linkid_152332.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S155_3_linkid_152332.png" width="100%"></a><br><sub>TX 00S155 dir3 (link 152332)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S155_7_linkid_253648.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S155_7_linkid_253648.png" width="100%"></a><br><sub>TX 00S155 dir7 (link 253648)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S157_3_linkid_433054.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S157_3_linkid_433054.png" width="100%"></a><br><sub>TX 00S157 dir3 (link 433054)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S157_7_linkid_117257.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S157_7_linkid_117257.png" width="100%"></a><br><sub>TX 00S157 dir7 (link 117257)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S165_3_linkid_368375.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S165_3_linkid_368375.png" width="100%"></a><br><sub>TX 00S165 dir3 (link 368375)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S165_7_linkid_377301.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S165_7_linkid_377301.png" width="100%"></a><br><sub>TX 00S165 dir7 (link 377301)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S258-p2_1_linkid_486079.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S258-p2_1_linkid_486079.png" width="100%"></a><br><sub>TX 00S258-p2 dir1 (link 486079)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S258-p2_5_linkid_566304.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S258-p2_5_linkid_566304.png" width="100%"></a><br><sub>TX 00S258-p2 dir5 (link 566304)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S258_1_linkid_681691.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S258_1_linkid_681691.png" width="100%"></a><br><sub>TX 00S258 dir1 (link 681691)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S258_5_linkid_42450.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/houston-20261202/evaluation/device_reports/device_FHA_48_00S258_5_linkid_42450.png" width="100%"></a><br><sub>TX 00S258 dir5 (link 42450)</sub></td>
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

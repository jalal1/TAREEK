> Full results (report, figures and data): [TAREEK-examples/losangeles-20261202](https://github.com/jalal1/TAREEK-Examples/tree/main/losangeles-20261202)

# Los Angeles, CA experiment — 2026-12-02

A Tareek run for Los Angeles and Orange counties, compared against FHA directional
traffic counts. It uses MATSim 2026.0, the HPMS road data of 2025 and the parameter set
of the other examples, with one change for Los Angeles: the two demand knobs are
**1.50** (most other examples use 1.15). A first run with the knobs at 1.15 gave a total
of 0.755. With 1.50 the total is 0.861, the spread between the stations stays the same,
and the demand is still below the NHTS survey (0.88 trips per person).

- **Experiment ID:** `la_k150_025_10iter`
- **Region:** 2 California counties — Los Angeles (`06037`), Orange (`06059`)
- **Scaling factor:** `0.025` (2.5% population sample) · **MATSim iterations:** 10 · **Mobsim:** `hermes` (MATSim 2026.0, Java 25)
- **Demand:** person-first, NHTS 2022 · **Knobs:** `work_scaling_multiplier` 1.50, `nonwork_trip_share` 1.50
- **Outside traffic:** on (visitors, residents who go out, through cars)
- **Trucks:** truck model on (boundary, through and internal trucks), HPMS road data of 2025
- **Runtime:** ~3 h 35 min total (plans 29 min, MATSim 2 h 21 min, evaluation 40 min) on a 16-CPU / 58 GB server (14 threads, 40 GB heap)

The sample is small (2.5%) because the network has 1.1 million links and the region has
13.2 million people. With 40 GB of heap, the server holds about 1.1 million agents and
links together. The flow and storage factors follow the sample, so the counts are
compared at full scale (`countsScaleFactor` 40).

---

## Full report

**[`report.html`](https://jalal1.github.io/TAREEK-Examples/losangeles-20261202/report.html)** is the complete experiment report: the verdict, the
demand check against the household survey, the count validation, the trucks, and all the
evaluation figures. It loads its images from the `evaluation/` folder next to it.

> **How to open it:** [view the report online](https://jalal1.github.io/TAREEK-Examples/losangeles-20261202/report.html). To view it offline, clone
> [TAREEK-Examples](https://github.com/jalal1/TAREEK-Examples) (or download it as a ZIP file) and open
> `losangeles-20261202/report.html` in a web browser. Keep the `evaluation/` folder next to
> `report.html`, because the report loads its images from it.

To make the same report for your own run:

```bash
python scripts/experiment_report.py experiments/<experiment-id> --no-pdf --link-images
```

---

## Region data

| Item | Value | Source |
|------|-------|--------|
| Transit seeds | bus 0.03, rail 0.01 (blend 0.5 with the survey) | ACS 2023 commute shares of the 2 counties: bus 3.4%, rail 0.7% (subway, rail and light rail) |
| Transit feeds | 51 feeds: LA Metro (bus and rail), Metrolink, OCTA, Big Blue Bus, Foothill Transit, Long Beach Transit, LADOT and the city lines | Mobility Database. Feeds whose timetables ended more than a year ago (23 feeds, for example AVTA 2021) are not used. |
| Shops, schools and other places | from the California OSM extract (Geofabrik) | read with osmium, inside the Census county polygons |

### Outside traffic

39,109 agents (9.0% of all agents) cross the boundary of the two counties: 20,615
visitors, 17,561 residents who go out and come back, and 933 through cars. The level
comes from the HPMS car volume at the boundary stations (1,617,040 car crossings per
weekday, against 1,152,543 from NextGen: ×1.40). Most of the outside traffic comes from
Riverside–San Bernardino and Ventura.

### Trucks

77,640 truck trips: 5,003 inbound, 3,963 outbound, 1,217 through and 67,457 internal.
The internal level makes the planned truck-km equal to the HPMS truck-km of the two
counties: 29.1 million single-unit and 25.0 million combination truck-km per day (2025
data; 443.7 million vehicle-km per day on the HPMS roads, so trucks are 12.2% of the
vehicle-km).

Trucks are 17.9% of the agents. In iteration 10 they are 13.9% of the simulated volume
at the count stations (median station 12.6%, highest 39.6%) and 13.4% of the observed
volume. This agrees with the HPMS truck shares of the LA freeways (16.4% on the
Interstates, 12.0% on the other freeways), where most count stations are. Whether the
HPMS truck AADT of California is high is an open question.

---

## How to reproduce

This run used [`config_used.json`](config_used.json). To run it again, copy the config
into the `config/` folder and start it:

```bash
# from the repository root, with the virtualenv activated
cp examples/losangeles-20261202/config_used.json config/losangeles.json
python run_experiment.py --config config/losangeles.json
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
makes them again from the config. The first run downloads the California OSM extract,
the GTFS feeds and the HPMS road data of California.

For the setup steps, see the **[project README](https://github.com/jalal1/TAREEK#quick-start)**. The API
keys in the config are **optional** — see [Optional API keys](#optional-api-keys).

---

## Configuration

- [`config_used.json`](config_used.json) — the full Tareek config for this run
- [`config.xml`](config.xml) — the MATSim config that Tareek made
- [`counts.xml`](https://github.com/jalal1/TAREEK-Examples/blob/main/losangeles-20261202/counts.xml) — the observed counts given to MATSim
- [`matched_devices.csv`](https://github.com/jalal1/TAREEK-Examples/blob/main/losangeles-20261202/matched_devices.csv) — FHA count devices matched to network links
- [`demand_budget.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/losangeles-20261202/demand_budget.json) — the person-first demand budget
- [`external_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/losangeles-20261202/external_summary.json) — the outside traffic: stations, level, agents
- [`freight_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/losangeles-20261202/freight_summary.json) — the truck model: stations, levels, trips
- [`od_matrix_diagnostics.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/losangeles-20261202/od_matrix_diagnostics.json) — checks on the work OD matrix
- [`experiment_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/losangeles-20261202/experiment_summary.json) — the full machine-readable run summary
- [`experiment_20261202_212407.log`](https://github.com/jalal1/TAREEK-Examples/blob/main/losangeles-20261202/experiment_20261202_212407.log) — the run log

### Key parameters

| Parameter | Value | Notes |
|-----------|-------|-------|
| `scaling_factor` (population) | **0.025** | 2.5% sample of the full population |
| MATSim iterations | **10** | innovation stops after iteration 8 |
| `matsim.version` | `matsim_2026` | MATSim 2026.0 |
| `controller.mobsim` | **hermes** | `hermes.endTime` 36:00:00 |
| `flowCapacityFactor` | 0.025 | equal to the scaling factor, copied to hermes |
| `storageCapacityFactor` | 0.03 | 1.2 × the flow factor, copied to hermes |
| `countsScaleFactor` | 40 | 1 / flowCapacityFactor |
| `work_scaling_multiplier` | **1.50** | under-reporting correction, tuned for Los Angeles |
| `nonwork_trip_share` | **1.50** | under-reporting correction, tuned for Los Angeles |
| `modes.bus.config_rate` / `modes.rail.config_rate` | 0.03 / 0.01 | ACS 2023 transit shares, blend 0.5 with the survey |
| `od_matrix.boundary_policy` | `drop` | the outside traffic stream replaces the boundary commuters |
| `external.total_source` | `stations` | level from the HPMS boundary car volume |
| `freight.model` | `trucks` | internal level `hpms` |
| `network.signal_speed_factor` | 0.7 | city arterials only |
| `counts.fha.month` | 10 | October 2024 counts |

### Scenario scale

| | |
|---|---|
| Total population (2 counties) | 13,205,523 |
| Agents simulated | 432,577 (104,523 work · 211,305 non-work · 39,109 outside · 77,640 trucks) |
| Stuck agents | 12,573 (2.9%) |
| Network | 491,846 nodes · 1,100,932 links (roads and transit) |
| Simulated mode split (trips, last iteration) | car 72.7% · ride 18.2% · school bus 4.7% · pt 2.4% · walk 2.0% |

---

## Headline results

Simulated against observed link volumes at **35 directional counts** (23 physical
stations, 840 station-hours). Values are MATSim's count comparison, the average of
iterations 1-10.

| Metric | Value | Target | Status |
|--------|------:|--------|:------:|
| **Overall volume (sim/obs)** | **0.861** | 1.0 ± 0.10 | LOW |
| Volume level (interquartile mean) | 0.923 | 1.0 ± 0.10 | OK |
| Per-station ratio CV | 0.350 | < 0.35 | CHECK |
| Correlation (sim vs obs) | 0.830 | > 0.85 | CHECK |
| % hourly counts with GEH < 5 | 14.8% | > 85% | CHECK |
| MAE / RMSE | 1,225 / 1,640 veh/h | | |

At iteration 10 alone (from its events) the total is 0.96, and 0.83 without the trucks. The earlier iterations, with
more congestion, are in the average too.

### Time of day

| Block | Hours | Sim/obs |
|-------|-------|----:|
| Night | 0–3 | 0.27 |
| Morning | 4–9 | 0.82 |
| Midday | 10–17 | 0.90 |
| Evening | 18–23 | 0.91 |

The night is low, as in the other regions. At night the trucks are 57% of the simulated
volume at the count stations (iteration 10); the car traffic alone is 0.12 of the counts.

### Why the demand knobs are 1.50

The knobs scale the work and non-work plans to correct for the trips that the survey
does not record. With 1.15 the count total was 0.755, all time blocks were low, and the
trips per person were below the survey (0.85). All runs below use the same 35 count
directions.

| Run | Knobs (work / non-work) | Sample | Total | CV | Trips per person (NHTS ratio) |
|-----|------------------------|-------:|------:|---:|---:|
| 2026-10-06 (old example) | 1.1 / 2.0 | 10% | 0.935 | 0.491 | |
| first run of 2026-12-02 | 1.15 / 1.15 | 2.5% | 0.755 | 0.353 | 0.85 |
| this run | 1.50 / 1.50 | 2.5% | **0.861** | **0.350** | 0.88 |

The knobs went up by 30% and the count total went up by 14%. The spread between the
stations stays the same. The demand checks stay below the survey.

### Demand against the survey (NHTS 2022)

| Quantity | Simulated | NHTS 2022 | Ratio |
|----------|----------:|----------:|------:|
| Trips per person per day | 2.48 | 2.82 | 0.88 |
| Median trip length (after the 1.25 network correction) | | | 0.97 |
| Mean trip length (after the 1.25 network correction) | | | 0.85 |
| Distance travelled per person | | | 0.75 |
| Car share (driver) | 72.7% | 64.1% | +8.6 pp |
| Ride share (passenger) | 18.2% | 23.3% | −5.1 pp |
| Transit share | 2.4% | 1.5% | +0.9 pp |
| Walk share | 2.0% | 6.8% | −4.8 pp |

### Where the error is

| | |
|---|---|
| ![Station ratios](https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/station_ratio_dotplot.png) | ![Hourly error](https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/hourly_relative_error_box.png) |
| Sim/obs ratio per station, sorted | Signed relative error per hour, all stations |

- 12 of the 35 counts are above 1.1, 6 are between 0.9 and 1.1, and 17 are below 0.9.
- The middle 80% of the counts are between 0.51 and 1.31.
- The lowest counts are station `071280` (0.33-0.44) and station `129010` (0.44-0.51).
- Without the trucks, the iteration-10 total is 0.83. The car demand is still the low
  part: 2.48 trips per person against 2.82 in the NHTS.
- More figures are in [`evaluation/`](https://github.com/jalal1/TAREEK-Examples/tree/main/losangeles-20261202/evaluation/). The full set, with captions, is in
  [`report.html`](https://jalal1.github.io/TAREEK-Examples/losangeles-20261202/report.html).

Data: [`evaluation/volume_comparison.csv`](https://github.com/jalal1/TAREEK-Examples/blob/main/losangeles-20261202/evaluation/volume_comparison.csv) (per hour,
per station) · [`matsim_output/10.countscompare.txt`](https://github.com/jalal1/TAREEK-Examples/blob/main/losangeles-20261202/matsim_output/10.countscompare.txt) (MATSim's
own count comparison) · [`matsim_output/`](https://github.com/jalal1/TAREEK-Examples/tree/main/losangeles-20261202/matsim_output/) (mode and score statistics)

---

## MATSim count graphs

MATSim's own count graphs for iteration 10 are in [`graphs/`](https://github.com/jalal1/TAREEK-Examples/tree/main/losangeles-20261202/graphs/). GitHub does not
show them. Download or clone the folder and open `graphs/start.html` in a browser.

---

## Per-device count reports

Observed and simulated hourly profiles for each matched count direction
(`dir` = FHA direction code, `link` = matched network link). Click a thumbnail to see
it at full size.

<table>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_070540_3_linkid_784993.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_070540_3_linkid_784993.png" width="100%"></a><br><sub>CA 070540 dir3 (link 784993)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_070540_7_linkid_866457.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_070540_7_linkid_866457.png" width="100%"></a><br><sub>CA 070540 dir7 (link 866457)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_071280_3_linkid_839652.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_071280_3_linkid_839652.png" width="100%"></a><br><sub>CA 071280 dir3 (link 839652)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_071280_7_linkid_839654.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_071280_7_linkid_839654.png" width="100%"></a><br><sub>CA 071280 dir7 (link 839654)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_071730_3_linkid_367556.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_071730_3_linkid_367556.png" width="100%"></a><br><sub>CA 071730 dir3 (link 367556)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_072030_1_linkid_452332.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_072030_1_linkid_452332.png" width="100%"></a><br><sub>CA 072030 dir1 (link 452332)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_072110_5_linkid_1047591.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_072110_5_linkid_1047591.png" width="100%"></a><br><sub>CA 072110 dir5 (link 1047591)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_073600_5_linkid_89969.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_073600_5_linkid_89969.png" width="100%"></a><br><sub>CA 073600 dir5 (link 89969)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_074110_1_linkid_1021322.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_074110_1_linkid_1021322.png" width="100%"></a><br><sub>CA 074110 dir1 (link 1021322)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_074210_1_linkid_429919.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_074210_1_linkid_429919.png" width="100%"></a><br><sub>CA 074210 dir1 (link 429919)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_074650_1_linkid_120593.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_074650_1_linkid_120593.png" width="100%"></a><br><sub>CA 074650 dir1 (link 120593)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_077020_5_linkid_88205.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_077020_5_linkid_88205.png" width="100%"></a><br><sub>CA 077020 dir5 (link 88205)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_077210-p2_3_linkid_647729.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_077210-p2_3_linkid_647729.png" width="100%"></a><br><sub>CA 077210-p2 dir3 (link 647729)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_077210_3_linkid_647734.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_077210_3_linkid_647734.png" width="100%"></a><br><sub>CA 077210 dir3 (link 647734)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_077590_3_linkid_231024.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_077590_3_linkid_231024.png" width="100%"></a><br><sub>CA 077590 dir3 (link 231024)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_077590_7_linkid_301615.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_077590_7_linkid_301615.png" width="100%"></a><br><sub>CA 077590 dir7 (link 301615)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_079020_1_linkid_145673.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_079020_1_linkid_145673.png" width="100%"></a><br><sub>CA 079020 dir1 (link 145673)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_079020_5_linkid_145671.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_079020_5_linkid_145671.png" width="100%"></a><br><sub>CA 079020 dir5 (link 145671)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_122190_1_linkid_18558.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_122190_1_linkid_18558.png" width="100%"></a><br><sub>CA 122190 dir1 (link 18558)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_122190_5_linkid_548927.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_122190_5_linkid_548927.png" width="100%"></a><br><sub>CA 122190 dir5 (link 548927)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_122260_3_linkid_374186.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_122260_3_linkid_374186.png" width="100%"></a><br><sub>CA 122260 dir3 (link 374186)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_122260_7_linkid_757704.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_122260_7_linkid_757704.png" width="100%"></a><br><sub>CA 122260 dir7 (link 757704)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_124010_1_linkid_47252.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_124010_1_linkid_47252.png" width="100%"></a><br><sub>CA 124010 dir1 (link 47252)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_124010_5_linkid_343598.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_124010_5_linkid_343598.png" width="100%"></a><br><sub>CA 124010 dir5 (link 343598)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_126230_1_linkid_174004.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_126230_1_linkid_174004.png" width="100%"></a><br><sub>CA 126230 dir1 (link 174004)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_126230_5_linkid_4512.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_126230_5_linkid_4512.png" width="100%"></a><br><sub>CA 126230 dir5 (link 4512)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_126580_5_linkid_410511.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_126580_5_linkid_410511.png" width="100%"></a><br><sub>CA 126580 dir5 (link 410511)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_126590-p2_1_linkid_895369.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_126590-p2_1_linkid_895369.png" width="100%"></a><br><sub>CA 126590-p2 dir1 (link 895369)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_126590-p2_5_linkid_895562.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_126590-p2_5_linkid_895562.png" width="100%"></a><br><sub>CA 126590-p2 dir5 (link 895562)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_126590_1_linkid_375608.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_126590_1_linkid_375608.png" width="100%"></a><br><sub>CA 126590 dir1 (link 375608)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_126590_5_linkid_862620.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_126590_5_linkid_862620.png" width="100%"></a><br><sub>CA 126590 dir5 (link 862620)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_129010_1_linkid_382420.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_129010_1_linkid_382420.png" width="100%"></a><br><sub>CA 129010 dir1 (link 382420)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_129010_5_linkid_318055.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_129010_5_linkid_318055.png" width="100%"></a><br><sub>CA 129010 dir5 (link 318055)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_129050_1_linkid_273145.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_129050_1_linkid_273145.png" width="100%"></a><br><sub>CA 129050 dir1 (link 273145)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_129050_5_linkid_661734.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/losangeles-20261202/evaluation/device_reports/device_FHA_06_129050_5_linkid_661734.png" width="100%"></a><br><sub>CA 129050 dir5 (link 661734)</sub></td>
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

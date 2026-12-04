> Full results (report, figures and data): [TAREEK-examples/phoenix-20261204](https://github.com/jalal1/TAREEK-Examples/tree/main/phoenix-20261204)

# Phoenix, AZ experiment — 2026-12-04

A Tareek run for Phoenix, compared against FHA directional traffic counts. It uses
MATSim 2026.0, the HPMS road data of 2025 and the parameter set of the other examples,
with one change for Phoenix: the two demand knobs are **1.50** (most other examples use
1.15). It replaces the example of 2026-12-03 (the same config). New in this run: I-10
West and I-8 West now have boundary stations, so the outside traffic and the boundary
trucks to and from California use them (see "What is new in this run"). The total is
0.859 (0.805 in the run of 2026-12-03 with the same count set), and the demand is still
below the NHTS survey (0.87 trips per person).

- **Experiment ID:** `phx_k150_09_cut_10iter`
- **Region:** Maricopa County, Arizona (`04013`)
- **Scaling factor:** `0.09` (9% population sample) · **MATSim iterations:** 10 · **Mobsim:** `hermes` (MATSim 2026.0, Java 25)
- **Demand:** person-first, NHTS 2022 · **Knobs:** `work_scaling_multiplier` 1.50, `nonwork_trip_share` 1.50
- **Outside traffic:** on (visitors, residents who go out, through cars)
- **Trucks:** truck model on (boundary, through and internal trucks), HPMS road data of 2025
- **Runtime:** ~2 h 39 min total (plans 34 min, MATSim 1 h 40 min, evaluation 21 min) on a 16-CPU / 58 GB server (14 threads, 40 GB heap)

Maricopa County holds most of the people of the Phoenix metropolitan area. Pinal County
(San Tan Valley, Casa Grande, Maricopa city) is outside the region; its traffic comes in
as outside traffic. Maricopa is a large county: its west half is desert with the
I-10 and I-8 corridors to California.

---

## Full report

**[`report.html`](https://jalal1.github.io/TAREEK-Examples/phoenix-20261204/report.html)** is the complete experiment report: the verdict, the
demand check against the household survey, the count validation, the trucks, and all the
evaluation figures. It loads its images from the `evaluation/` folder next to it.

> **How to open it:** [view the report online](https://jalal1.github.io/TAREEK-Examples/phoenix-20261204/report.html). To view it offline, clone
> [TAREEK-Examples](https://github.com/jalal1/TAREEK-Examples) (or download it as a ZIP file) and open
> `phoenix-20261204/report.html` in a web browser. Keep the `evaluation/` folder next to
> `report.html`, because the report loads its images from it.

To make the same report for your own run:

```bash
python scripts/experiment_report.py experiments/<experiment-id> --no-pdf --link-images
```

---

## Region data

| Item | Value | Source |
|------|-------|--------|
| Transit seeds | bus 0.01, rail 0.002 (blend 0.5 with the survey) | ACS 2023 commute shares of Maricopa County: bus 1.3%, light rail 0.2% |
| Transit feeds | Valley Metro (bus and light rail), Maricopa Express Transit, City of Coolidge | Mobility Database. The City of Coolidge feed is marked "inactive", but the agency has no other feed, so Tareek uses it. |
| Shops, schools and other places | from the Arizona OSM extract (Geofabrik) | read with osmium, inside the Census county polygon |

### Outside traffic

27,427 agents (5.2% of all agents) cross the county boundary: 15,351 visitors, 10,614
residents who go out and come back, and 1,462 through cars. The level comes from the
HPMS car volume at the boundary stations (307,298 car crossings per weekday, against
207,654 from NextGen: ×1.48). Most of it is to and from Pinal County, in the east.

### Trucks

113,918 truck trips: 6,005 inbound, 6,283 outbound, 731 through and 100,899 internal.
The internal level makes the planned truck-km equal to the HPMS truck-km of the county:
11.77 million single-unit and 9.62 million combination truck-km per day (2025 data;
175.4 million vehicle-km per day on the HPMS roads, so trucks are 12.2% of the
vehicle-km, the same share as Los Angeles). Trucks are 21% of the agents.

---

## How to reproduce

This run used [`config_used.json`](config_used.json). To run it again, copy the config
into the `config/` folder and start it:

```bash
# from the repository root, with the virtualenv activated
cp examples/phoenix-20261204/config_used.json config/phoenix.json
python run_experiment.py --config config/phoenix.json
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
makes them again from the config. The first run downloads the Arizona OSM extract,
the GTFS feeds and the HPMS road data of Arizona.

For the setup steps, see the **[project README](https://github.com/jalal1/TAREEK#quick-start)**. The API
keys in the config are **optional** — see [Optional API keys](#optional-api-keys).

---

## Configuration

- [`config_used.json`](config_used.json) — the full Tareek config for this run
- [`config.xml`](config.xml) — the MATSim config that Tareek made
- [`counts.xml`](https://github.com/jalal1/TAREEK-Examples/blob/main/phoenix-20261204/counts.xml) — the observed counts given to MATSim
- [`matched_devices.csv`](https://github.com/jalal1/TAREEK-Examples/blob/main/phoenix-20261204/matched_devices.csv) — FHA count devices matched to network links
- [`demand_budget.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/phoenix-20261204/demand_budget.json) — the person-first demand budget
- [`external_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/phoenix-20261204/external_summary.json) — the outside traffic: stations, level, agents
- [`freight_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/phoenix-20261204/freight_summary.json) — the truck model: stations, levels, trips
- [`od_matrix_diagnostics.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/phoenix-20261204/od_matrix_diagnostics.json) — checks on the work OD matrix
- [`experiment_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/phoenix-20261204/experiment_summary.json) — the full machine-readable run summary
- [`experiment_20261203_035406.log`](https://github.com/jalal1/TAREEK-Examples/blob/main/phoenix-20261204/experiment_20261203_035406.log) — the run log

### Key parameters

| Parameter | Value | Notes |
|-----------|-------|-------|
| `scaling_factor` (population) | **0.09** | 9% sample of the full population |
| MATSim iterations | **10** | innovation stops after iteration 8 |
| `matsim.version` | `matsim_2026` | MATSim 2026.0 |
| `controller.mobsim` | **hermes** | `hermes.endTime` 36:00:00 |
| `flowCapacityFactor` | 0.09 | equal to the scaling factor, copied to hermes |
| `storageCapacityFactor` | 0.108 | 1.2 × the flow factor, copied to hermes |
| `countsScaleFactor` | 11.11 | 1 / flowCapacityFactor |
| `work_scaling_multiplier` | **1.50** | under-reporting correction, tuned for Phoenix |
| `nonwork_trip_share` | **1.50** | under-reporting correction, tuned for Phoenix |
| `modes.bus.config_rate` / `modes.rail.config_rate` | 0.01 / 0.002 | ACS 2023 transit shares, blend 0.5 with the survey |
| `od_matrix.boundary_policy` | `drop` | the outside traffic stream replaces the boundary commuters |
| `external.total_source` | `stations` | level from the HPMS boundary car volume |
| `freight.model` | `trucks` | internal level `hpms` |
| `network.signal_speed_factor` | 0.7 | city arterials only |
| `counts.fha.month` | 10 | October 2024 counts |

### Scenario scale

| | |
|---|---|
| Total population (1 county) | 4,421,591 |
| Agents simulated | 536,315 (139,854 work · 250,561 non-work · 26,429 outside · 119,471 trucks) |
| Stuck agents | 359 |
| Network | 315,054 nodes · 702,554 links (roads and transit) |
| Simulated mode split (trips, last iteration) | car 75.0% · ride 18.0% · school bus 4.9% · walk 1.1% · pt 0.9% |

---

## What is new in this run

I-10 West and I-8 West had no boundary station in the run of 2026-12-03. The network
cleaner had removed them back to their last interchange, 17.3 km and 11.8 km inside the
county line, and the road-end rule took ends only up to 8 km inside. So no outside car
and no boundary truck could use them. Tareek now finds the motorways and trunk roads
that cross the county line in the OpenStreetMap state file, and puts a station at the
network end of each one that has no station (`external.cut_roads`, on by default). In
Phoenix this adds 4 stations (I-10 West and I-8 West, in and out); Houston, Denver and
Madison get none. The new stations get their volume from HPMS like all others (I-10 West
5,044 cars and 7,926 trucks per day and direction).

Against the run of 2026-12-03, with the same config and the same count set (51 count
directions):

| | 2026-12-03 | This run |
|---|---:|---:|
| Count total (sim/obs) | 0.805 | **0.859** |
| Per-station ratio CV | 0.858 | **0.707** |
| Night / morning / midday / evening | 0.19 / 0.79 / 0.84 / 0.87 | 0.24 / 0.83 / 0.90 / 0.93 |
| I-10 Tonopah (`100075`) | 0.06-0.07 | 0.67-0.73 |
| I-10 Buckeye (`100078`, `100079`) | 0.37-0.55 | 0.68-0.82 |
| I-8 Gila Bend (`100018`) | 0.36-0.38 | 1.09-1.12 |
| US 60 Grand Avenue (`101869`, `101866`) | 5.0 / 2.2 | 5.0 / 2.2 |

---

## Headline results

Simulated against observed link volumes at **51 directional counts** (27 physical
stations, 1,224 station-hours). Values are MATSim's count comparison, the average of
iterations 1-10.

| Metric | Value | Target | Status |
|--------|------:|--------|:------:|
| **Overall volume (sim/obs)** | **0.859** | 1.0 ± 0.10 | LOW |
| Volume level (interquartile mean) | 0.848 | 1.0 ± 0.10 | LOW |
| Per-station ratio CV | 0.707 | < 0.35 | CHECK |
| Correlation (sim vs obs) | 0.879 | > 0.85 | PASS |
| % hourly counts with GEH < 5 | 25.7% | > 85% | CHECK |
| MAE / RMSE | 695 / 1,128 veh/h | | |

At iteration 10 alone (from its events) the total is 0.90, and 0.79 without the trucks.

### Time of day

| Block | Hours | Sim/obs |
|-------|-------|----:|
| Night | 0–3 | 0.24 |
| Morning | 4–9 | 0.83 |
| Midday | 10–17 | 0.90 |
| Evening | 18–23 | 0.93 |

### Why the demand knobs are 1.50

From the runs of 2026-12-02 and 2026-12-03 (before the new I-10 and I-8 stations). The knobs scale the work and non-work plans to correct for the trips that the survey
does not record. With 1.15 the count total was 0.677, all time blocks were low, and the
trips per person were below the survey (0.83). Both runs use the same 52 count
directions (the count set before 2026-12-03).

| | Knobs 1.15 (10%) | Knobs 1.50 (9%) |
|---|---:|---:|
| Count total (sim/obs) | 0.677 | **0.811** |
| Interquartile mean | 0.631 | **0.753** |
| Per-station ratio CV | 0.773 | 0.840 |
| CV without the counts above 2x and below 0.4x | 0.40 | **0.33** |
| GEH < 5 | 17.2% | **19.9%** |
| Night / morning / midday / evening | 0.17 / 0.68 / 0.72 / 0.67 | 0.19 / 0.80 / 0.85 / 0.87 |
| Trips per person (NHTS ratio) | 0.83 | 0.87 |
| Distance per person (NHTS ratio) | 0.74 | 0.78 |

The knobs went up by 30% and the count total went up by 20%. The demand checks stay
below the survey. The CV goes up because three arterial counts that were already too
high get more traffic (see below); without the outliers the spread is smaller.

### Demand against the survey (NHTS 2022)

| Quantity | Simulated | NHTS 2022 | Ratio |
|----------|----------:|----------:|------:|
| Trips per person per day | 2.46 | 2.82 | 0.87 |
| Median trip length (after the 1.25 network correction) | | | 1.05 |
| Mean trip length (after the 1.25 network correction) | | | 0.89 |
| Distance travelled per person | | | 0.78 |
| Car share (driver) | 75.0% | 64.1% | +10.9 pp |
| Ride share (passenger) | 18.0% | 23.3% | −5.3 pp |
| Transit share | 0.9% | 1.5% | −0.6 pp |

### Where the error is

| | |
|---|---|
| ![Station ratios](https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/station_ratio_dotplot.png) | ![Hourly error](https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/hourly_relative_error_box.png) |
| Sim/obs ratio per station, sorted | Signed relative error per hour, all stations |

- 9 of the 51 counts are above 1.1, 12 are between 0.9 and 1.1, and 30 are below 0.9.
  The middle 80% of the counts are between 0.55 and 1.36.
- **The west desert corridors are better, but I-10 is still low.** With the new stations
  (see "What is new in this run"), I-10 near Tonopah (`100075`) is at 0.67-0.73, I-10 near
  Buckeye (`100078`, `100079`) at 0.68-0.82 and I-8 near Gila Bend (`100018`) at 1.09-1.12.
  The HPMS volume of the new I-10 station (12,970 per day and direction) is only 0.80 of the
  Tonopah count, so the station level limits it. I-8 east of Gila Bend (`100023`) stays
  low (0.35); the cause is not checked.
- **Two arterial counts in the north-west are too high:** station `101869` is at
  5.0 and station `101866` at 2.2 (US 60 Grand Avenue). About 90% of their simulated
  traffic is residents (outside traffic 1,100-1,500 per day), so the cause is route
  choice inside the region, not the outside traffic.
- The demand is still below the survey: 2.44 trips per person against 2.82 in the NHTS.
- More figures are in [`evaluation/`](https://github.com/jalal1/TAREEK-Examples/tree/main/phoenix-20261204/evaluation/). The full set, with captions, is in
  [`report.html`](https://jalal1.github.io/TAREEK-Examples/phoenix-20261204/report.html).

Data: [`evaluation/volume_comparison.csv`](https://github.com/jalal1/TAREEK-Examples/blob/main/phoenix-20261204/evaluation/volume_comparison.csv) (per hour,
per station) · [`matsim_output/10.countscompare.txt`](https://github.com/jalal1/TAREEK-Examples/blob/main/phoenix-20261204/matsim_output/10.countscompare.txt) (MATSim's
own count comparison) · [`matsim_output/`](https://github.com/jalal1/TAREEK-Examples/tree/main/phoenix-20261204/matsim_output/) (mode and score statistics)

---

## MATSim count graphs

MATSim's own count graphs for iteration 10 are in [`graphs/`](https://github.com/jalal1/TAREEK-Examples/tree/main/phoenix-20261204/graphs/). GitHub does not
show them. Download or clone the folder and open `graphs/start.html` in a browser.

---

## Per-device count reports

Observed and simulated hourly profiles for each matched count direction
(`dir` = FHA direction code, `link` = matched network link). Click a thumbnail to see
it at full size.

<table>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100018_3_linkid_349556.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100018_3_linkid_349556.png" width="100%"></a><br><sub>AZ 100018 dir3 (link 349556)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100018_7_linkid_399739.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100018_7_linkid_399739.png" width="100%"></a><br><sub>AZ 100018 dir7 (link 399739)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100023_7_linkid_344662.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100023_7_linkid_344662.png" width="100%"></a><br><sub>AZ 100023 dir7 (link 344662)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100075_3_linkid_435440.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100075_3_linkid_435440.png" width="100%"></a><br><sub>AZ 100075 dir3 (link 435440)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100075_7_linkid_435416.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100075_7_linkid_435416.png" width="100%"></a><br><sub>AZ 100075 dir7 (link 435416)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100078_3_linkid_553504.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100078_3_linkid_553504.png" width="100%"></a><br><sub>AZ 100078 dir3 (link 553504)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100078_7_linkid_553497.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100078_7_linkid_553497.png" width="100%"></a><br><sub>AZ 100078 dir7 (link 553497)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100079_3_linkid_426822.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100079_3_linkid_426822.png" width="100%"></a><br><sub>AZ 100079 dir3 (link 426822)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100079_7_linkid_364087.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100079_7_linkid_364087.png" width="100%"></a><br><sub>AZ 100079 dir7 (link 364087)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100082_3_linkid_108637.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100082_3_linkid_108637.png" width="100%"></a><br><sub>AZ 100082 dir3 (link 108637)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100082_7_linkid_79743.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100082_7_linkid_79743.png" width="100%"></a><br><sub>AZ 100082 dir7 (link 79743)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100086_3_linkid_86842.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100086_3_linkid_86842.png" width="100%"></a><br><sub>AZ 100086 dir3 (link 86842)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100086_7_linkid_388968.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100086_7_linkid_388968.png" width="100%"></a><br><sub>AZ 100086 dir7 (link 388968)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100087_3_linkid_26059.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100087_3_linkid_26059.png" width="100%"></a><br><sub>AZ 100087 dir3 (link 26059)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100087_7_linkid_69070.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100087_7_linkid_69070.png" width="100%"></a><br><sub>AZ 100087 dir7 (link 69070)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100091_3_linkid_413968.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100091_3_linkid_413968.png" width="100%"></a><br><sub>AZ 100091 dir3 (link 413968)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100091_7_linkid_338510.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100091_7_linkid_338510.png" width="100%"></a><br><sub>AZ 100091 dir7 (link 338510)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100122_3_linkid_235229.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100122_3_linkid_235229.png" width="100%"></a><br><sub>AZ 100122 dir3 (link 235229)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100122_7_linkid_696100.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100122_7_linkid_696100.png" width="100%"></a><br><sub>AZ 100122 dir7 (link 696100)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100783_3_linkid_506405.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100783_3_linkid_506405.png" width="100%"></a><br><sub>AZ 100783 dir3 (link 506405)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100783_7_linkid_506404.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100783_7_linkid_506404.png" width="100%"></a><br><sub>AZ 100783 dir7 (link 506404)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100788_3_linkid_683029.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100788_3_linkid_683029.png" width="100%"></a><br><sub>AZ 100788 dir3 (link 683029)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100788_7_linkid_683028.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100788_7_linkid_683028.png" width="100%"></a><br><sub>AZ 100788 dir7 (link 683028)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100920_1_linkid_316346.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100920_1_linkid_316346.png" width="100%"></a><br><sub>AZ 100920 dir1 (link 316346)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100920_5_linkid_316355.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100920_5_linkid_316355.png" width="100%"></a><br><sub>AZ 100920 dir5 (link 316355)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100922_1_linkid_581550.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100922_1_linkid_581550.png" width="100%"></a><br><sub>AZ 100922 dir1 (link 581550)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100922_5_linkid_672123.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100922_5_linkid_672123.png" width="100%"></a><br><sub>AZ 100922 dir5 (link 672123)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100926_1_linkid_129260.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100926_1_linkid_129260.png" width="100%"></a><br><sub>AZ 100926 dir1 (link 129260)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100926_5_linkid_130412.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100926_5_linkid_130412.png" width="100%"></a><br><sub>AZ 100926 dir5 (link 130412)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100971_1_linkid_353185.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100971_1_linkid_353185.png" width="100%"></a><br><sub>AZ 100971 dir1 (link 353185)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100971_5_linkid_353186.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100971_5_linkid_353186.png" width="100%"></a><br><sub>AZ 100971 dir5 (link 353186)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100979_1_linkid_690635.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100979_1_linkid_690635.png" width="100%"></a><br><sub>AZ 100979 dir1 (link 690635)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100979_5_linkid_254590.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_100979_5_linkid_254590.png" width="100%"></a><br><sub>AZ 100979 dir5 (link 254590)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101206_1_linkid_569753.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101206_1_linkid_569753.png" width="100%"></a><br><sub>AZ 101206 dir1 (link 569753)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101206_5_linkid_569730.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101206_5_linkid_569730.png" width="100%"></a><br><sub>AZ 101206 dir5 (link 569730)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101213_1_linkid_94271.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101213_1_linkid_94271.png" width="100%"></a><br><sub>AZ 101213 dir1 (link 94271)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101213_5_linkid_94268.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101213_5_linkid_94268.png" width="100%"></a><br><sub>AZ 101213 dir5 (link 94268)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101407_5_linkid_69941.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101407_5_linkid_69941.png" width="100%"></a><br><sub>AZ 101407 dir5 (link 69941)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101408_3_linkid_704590.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101408_3_linkid_704590.png" width="100%"></a><br><sub>AZ 101408 dir3 (link 704590)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101408_7_linkid_50765.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101408_7_linkid_50765.png" width="100%"></a><br><sub>AZ 101408 dir7 (link 50765)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101422_3_linkid_299590.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101422_3_linkid_299590.png" width="100%"></a><br><sub>AZ 101422 dir3 (link 299590)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101422_7_linkid_299591.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101422_7_linkid_299591.png" width="100%"></a><br><sub>AZ 101422 dir7 (link 299591)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101602_1_linkid_150147.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101602_1_linkid_150147.png" width="100%"></a><br><sub>AZ 101602 dir1 (link 150147)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101602_5_linkid_686696.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101602_5_linkid_686696.png" width="100%"></a><br><sub>AZ 101602 dir5 (link 686696)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101823_3_linkid_322097.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101823_3_linkid_322097.png" width="100%"></a><br><sub>AZ 101823 dir3 (link 322097)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101823_7_linkid_322096.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101823_7_linkid_322096.png" width="100%"></a><br><sub>AZ 101823 dir7 (link 322096)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101866_3_linkid_370942.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101866_3_linkid_370942.png" width="100%"></a><br><sub>AZ 101866 dir3 (link 370942)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101866_7_linkid_344821.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101866_7_linkid_344821.png" width="100%"></a><br><sub>AZ 101866 dir7 (link 344821)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101869_3_linkid_558643.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_101869_3_linkid_558643.png" width="100%"></a><br><sub>AZ 101869 dir3 (link 558643)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_104009_1_linkid_404734.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_104009_1_linkid_404734.png" width="100%"></a><br><sub>AZ 104009 dir1 (link 404734)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_104009_5_linkid_567942.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/phoenix-20261204/evaluation/device_reports/device_FHA_04_104009_5_linkid_567942.png" width="100%"></a><br><sub>AZ 104009 dir5 (link 567942)</sub></td>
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

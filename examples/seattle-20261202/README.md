> Full results (report, figures and data): [TAREEK-examples/seattle-20261202](https://github.com/jalal1/TAREEK-Examples/tree/main/seattle-20261202)

# Seattle, WA experiment — 2026-12-02

The first Tareek run for the Seattle region, compared against FHA directional traffic
counts. It uses the shared parameter set (the same as the
[Denver](../denver-20261201/), [New York](../newyork-20261201/), [Birmingham](../birmingham-20261201/) and
[Madison](../madison-20261201/) examples of 2026-12-01), MATSim 2026.0 and the HPMS
road data of 2025. Only the region data is different: the counties, the population
sample and the transit seed rates.

- **Experiment ID:** `sea_std_12_10iter`
- **Region:** 3 Washington counties — King (`53033`), Snohomish (`53061`), Pierce (`53053`)
- **Scaling factor:** `0.12` (12% population sample) · **MATSim iterations:** 10 · **Mobsim:** `hermes` (MATSim 2026.0, Java 25)
- **Demand:** person-first, NHTS 2022 · **Knobs:** `work_scaling_multiplier` 1.15, `nonwork_trip_share` 1.15
- **Outside traffic:** on (visitors, residents who go out, through cars)
- **Trucks:** truck model on (boundary, through and internal trucks), HPMS road data of 2025
- **Runtime:** ~2 h 18 min total (network and plans 29 min, MATSim 1 h 29 min, evaluation 20 min) on a 16-CPU / 58 GB server (14 threads, 40 GB heap)

---

## Full report

**[`report.html`](https://jalal1.github.io/TAREEK-Examples/seattle-20261202/report.html)** is the complete experiment report: the verdict, the
demand check against the household survey, the count validation, the trucks, and all the
evaluation figures. It loads its images from the `evaluation/` folder next to it.

> **How to open it:** [view the report online](https://jalal1.github.io/TAREEK-Examples/seattle-20261202/report.html). To view it offline, clone
> [TAREEK-Examples](https://github.com/jalal1/TAREEK-Examples) (or download it as a ZIP file) and open
> `seattle-20261202/report.html` in a web browser. Keep the `evaluation/` folder next to
> `report.html`, because the report loads its images from it.

To make the same report for your own run:

```bash
python scripts/experiment_report.py experiments/<experiment-id> --no-pdf --link-images
```

---

## Region data

| Item | Value | Source |
|------|-------|--------|
| Transit seeds | bus 0.06, rail 0.01 (blend 0.5 with the survey) | ACS 2023 commute shares of the 3 counties: bus 6.0%, rail 1.3% |
| Transit feeds | one combined Puget Sound feed (King County Metro, Sound Transit, Pierce Transit, Intercity Transit, City of Seattle, the state ferries), Community Transit, Kitsap Transit and smaller feeds | Mobility Database. The catalog lists the same service in up to four feeds. Tareek keeps one copy of each trip: 16 copies were removed. A first run on 2026-12-01 had King County Metro and the ferries twice (other trip ids); its result was almost the same (total 1.015, CV 0.645). |
| Shops, schools and other places | from the Washington OSM extract (Geofabrik) | read with osmium, inside the Census county polygons |

### Outside traffic

46,448 agents (9% of all agents) cross the boundary of the three counties: 22,626
visitors, 17,393 residents who go out and come back, and 6,429 through cars. The level
comes from the HPMS car volume at the boundary stations (397,588 car crossings per
weekday, against 226,828 from NextGen: ×1.75).

### Trucks

66,036 truck trips: 3,459 inbound, 3,269 outbound, 721 through and 58,587 internal.
The internal level makes the planned truck-km equal to the HPMS truck-km of the three
counties: 4.86 million single-unit and 3.21 million combination truck-km per day (2025
data; 113.0 million vehicle-km per day on the HPMS roads).

---

## How to reproduce

This run used [`config_used.json`](config_used.json). To run it again, copy the config
into the `config/` folder and start it:

```bash
# from the repository root, with the virtualenv activated
cp examples/seattle-20261202/config_used.json config/seattle.json
python run_experiment.py --config config/seattle.json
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
makes them again from the config. The first run downloads the Washington OSM extract,
the GTFS feeds and the HPMS road data of Washington.

For the setup steps, see the **[project README](https://github.com/jalal1/TAREEK#quick-start)**. The API
keys in the config are **optional** — see [Optional API keys](#optional-api-keys).

---

## Configuration

- [`config_used.json`](config_used.json) — the full Tareek config for this run
- [`config.xml`](config.xml) — the MATSim config that Tareek made
- [`counts.xml`](https://github.com/jalal1/TAREEK-Examples/blob/main/seattle-20261202/counts.xml) — the observed counts given to MATSim
- [`matched_devices.csv`](https://github.com/jalal1/TAREEK-Examples/blob/main/seattle-20261202/matched_devices.csv) — FHA count devices matched to network links
- [`demand_budget.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/seattle-20261202/demand_budget.json) — the person-first demand budget
- [`external_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/seattle-20261202/external_summary.json) — the outside traffic: stations, level, agents
- [`freight_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/seattle-20261202/freight_summary.json) — the truck model: stations, levels, trips
- [`od_matrix_diagnostics.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/seattle-20261202/od_matrix_diagnostics.json) — checks on the work OD matrix
- [`experiment_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/seattle-20261202/experiment_summary.json) — the full machine-readable run summary
- [`experiment_20261202_041528.log`](https://github.com/jalal1/TAREEK-Examples/blob/main/seattle-20261202/experiment_20261202_041528.log) — the run log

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
| `modes.bus.config_rate` / `modes.rail.config_rate` | 0.06 / 0.01 | ACS 2023 transit shares, blend 0.5 with the survey |
| `od_matrix.boundary_policy` | `drop` | the outside traffic stream replaces the boundary commuters |
| `external.total_source` | `stations` | level from the HPMS boundary car volume |
| `freight.model` | `trucks` | internal level `hpms` |
| `network.signal_speed_factor` | 0.7 | city arterials only |
| `counts.fha.month` | 10 | October 2024 counts |

### Scenario scale

| | |
|---|---|
| Total population (3 counties) | 4,017,729 |
| Agents simulated | 489,771 (130,966 work · 246,321 non-work · 46,448 outside · 66,036 trucks) |
| Stuck agents | 3,063 |
| Network | 251,445 nodes · 565,185 links (roads and transit) |
| Simulated mode split (trips, last iteration) | car 71.5% · ride 18.3% · school bus 5.3% · pt 3.1% · walk 1.8% |
| Highway congestion at 8 AM | severe 4.7% · congested 2.7% of highway km |

---

## Headline results

Simulated against observed link volumes at **90 directional counts** (2,160
station-hours). Values are MATSim's count comparison, the average of iterations 1-10.

| Metric | Value | Target | Status |
|--------|------:|--------|:------:|
| **Overall volume (sim/obs)** | **1.008** | 1.0 ± 0.10 | PASS |
| Volume level (interquartile mean) | 1.001 | 1.0 ± 0.10 | PASS |
| Per-station ratio CV | 0.642 | < 0.35 | CHECK |
| Correlation (sim vs obs) | 0.824 | > 0.85 | CHECK |
| % hourly counts with GEH < 5 | 21.7% | > 85% | CHECK |
| MAE / RMSE | 785 / 1,259 veh/h | | |

### Time of day

| Block | Hours | Sim/obs |
|-------|-------|----:|
| Night | 0–3 | 0.28 |
| Morning | 4–9 | 0.93 |
| Midday | 10–17 | 1.02 |
| Evening | 18–23 | 1.20 |

From 7 h to 18 h every hour is between 0.99 and 1.08. The evening rises from 1.17 at
19 h to 1.43 at 23 h: the late evening is too high, as in New York. The night is low,
as in all regions.

### Demand against the survey (NHTS 2022)

| Quantity | Simulated | NHTS 2022 | Ratio |
|----------|----------:|----------:|------:|
| Trips per person per day | 2.55 | 2.82 | 0.91 |
| Median trip length (after the 1.25 network correction) | | | 1.03 |
| Mean trip length (after the 1.25 network correction) | | | 0.90 |
| Distance travelled per person | | | 0.82 |
| Car share (driver) | 71.5% | 64.1% | +7.5 pp |
| Ride share (passenger) | 18.3% | 23.3% | −5.0 pp |
| Transit share | 3.1% | 1.5% | +1.5 pp |

### Where the error is

| | |
|---|---|
| ![Station ratios](https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/station_ratio_dotplot.png) | ![Hourly error](https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/hourly_relative_error_box.png) |
| Sim/obs ratio per station, sorted | Signed relative error per hour, all stations |

- 32 of the 90 counts are above 1.1, 28 are between 0.9 and 1.1, and 30 are below 0.9.
- The large spread (CV 0.65) comes mostly from a few stations with count-data problems:
  - **I-5 express lanes** (`R49RAA`, Ship Canal Bridge): the counts are about 3 vehicles
    per hour at night, so the station is on the reversible express roadway. The network
    has no reversible lanes, so the station is matched to the main roadway and gets 3.6
    to 4.8 times its count.
  - **Two stations at one point** (`S206AA` direction 3 and `S207AA`): the FHA station
    file gives both the same coordinates. The station with 16,000 vehicles per day is
    matched to a 6-lane freeway (×3.6 to ×4.6), and the station with 130,000 per day to a
    2- to 4-lane road (×0.18 to ×0.21). One of the two locations is wrong in the source data.
- More figures are in [`evaluation/`](https://github.com/jalal1/TAREEK-Examples/tree/main/seattle-20261202/evaluation/). The full set, with captions, is in
  [`report.html`](https://jalal1.github.io/TAREEK-Examples/seattle-20261202/report.html).

Data: [`evaluation/volume_comparison.csv`](https://github.com/jalal1/TAREEK-Examples/blob/main/seattle-20261202/evaluation/volume_comparison.csv) (per hour,
per station) · [`matsim_output/10.countscompare.txt`](https://github.com/jalal1/TAREEK-Examples/blob/main/seattle-20261202/matsim_output/10.countscompare.txt) (MATSim's
own count comparison) · [`matsim_output/`](https://github.com/jalal1/TAREEK-Examples/tree/main/seattle-20261202/matsim_output/) (mode and score statistics)

---

## MATSim count graphs

MATSim's own count graphs for iteration 10 are in [`graphs/`](https://github.com/jalal1/TAREEK-Examples/tree/main/seattle-20261202/graphs/). GitHub does not
show them. Download or clone the folder and open `graphs/start.html` in a browser.

---

## Per-device count reports

Observed and simulated hourly profiles for each matched count direction
(`dir` = FHA direction code, `link` = matched network link). Click a thumbnail to see
it at full size.

<table>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_D10AAA_3_linkid_561051.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_D10AAA_3_linkid_561051.png" width="100%"></a><br><sub>WA D10AAA dir3 (link 561051)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_D10AAA_7_linkid_157296.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_D10AAA_7_linkid_157296.png" width="100%"></a><br><sub>WA D10AAA dir7 (link 157296)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_D12AAA_3_linkid_155342.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_D12AAA_3_linkid_155342.png" width="100%"></a><br><sub>WA D12AAA dir3 (link 155342)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_D12AAA_7_linkid_145016.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_D12AAA_7_linkid_145016.png" width="100%"></a><br><sub>WA D12AAA dir7 (link 145016)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_D13AAA_3_linkid_115022.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_D13AAA_3_linkid_115022.png" width="100%"></a><br><sub>WA D13AAA dir3 (link 115022)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_D13AAA_7_linkid_400214.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_D13AAA_7_linkid_400214.png" width="100%"></a><br><sub>WA D13AAA dir7 (link 400214)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_D14AAA_1_linkid_100836.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_D14AAA_1_linkid_100836.png" width="100%"></a><br><sub>WA D14AAA dir1 (link 100836)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_D14AAA_5_linkid_574680.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_D14AAA_5_linkid_574680.png" width="100%"></a><br><sub>WA D14AAA dir5 (link 574680)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_D1NAAA_1_linkid_59572.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_D1NAAA_1_linkid_59572.png" width="100%"></a><br><sub>WA D1NAAA dir1 (link 59572)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_D3AAAA_3_linkid_257307.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_D3AAAA_3_linkid_257307.png" width="100%"></a><br><sub>WA D3AAAA dir3 (link 257307)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_D3AAAA_7_linkid_424268.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_D3AAAA_7_linkid_424268.png" width="100%"></a><br><sub>WA D3AAAA dir7 (link 424268)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_P19AAA_3_linkid_405431.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_P19AAA_3_linkid_405431.png" width="100%"></a><br><sub>WA P19AAA dir3 (link 405431)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_P19AAA_7_linkid_105704.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_P19AAA_7_linkid_105704.png" width="100%"></a><br><sub>WA P19AAA dir7 (link 105704)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_P1NAAA_1_linkid_8162.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_P1NAAA_1_linkid_8162.png" width="100%"></a><br><sub>WA P1NAAA dir1 (link 8162)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_P1SAAA_5_linkid_180932.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_P1SAAA_5_linkid_180932.png" width="100%"></a><br><sub>WA P1SAAA dir5 (link 180932)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_P20AAA_3_linkid_351635.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_P20AAA_3_linkid_351635.png" width="100%"></a><br><sub>WA P20AAA dir3 (link 351635)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_P20AAA_7_linkid_179276.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_P20AAA_7_linkid_179276.png" width="100%"></a><br><sub>WA P20AAA dir7 (link 179276)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_P3NAAA_1_linkid_276180.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_P3NAAA_1_linkid_276180.png" width="100%"></a><br><sub>WA P3NAAA dir1 (link 276180)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_P3SAAA_5_linkid_472027.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_P3SAAA_5_linkid_472027.png" width="100%"></a><br><sub>WA P3SAAA dir5 (link 472027)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_P6AAAA_1_linkid_66470.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_P6AAAA_1_linkid_66470.png" width="100%"></a><br><sub>WA P6AAAA dir1 (link 66470)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_P6AAAA_5_linkid_65100.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_P6AAAA_5_linkid_65100.png" width="100%"></a><br><sub>WA P6AAAA dir5 (link 65100)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R001AA_1_linkid_3616.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R001AA_1_linkid_3616.png" width="100%"></a><br><sub>WA R001AA dir1 (link 3616)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R001AA_5_linkid_196995.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R001AA_5_linkid_196995.png" width="100%"></a><br><sub>WA R001AA dir5 (link 196995)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R017AA_3_linkid_306531.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R017AA_3_linkid_306531.png" width="100%"></a><br><sub>WA R017AA dir3 (link 306531)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R017AA_7_linkid_228349.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R017AA_7_linkid_228349.png" width="100%"></a><br><sub>WA R017AA dir7 (link 228349)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R034NA_1_linkid_1602.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R034NA_1_linkid_1602.png" width="100%"></a><br><sub>WA R034NA dir1 (link 1602)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R034SA_5_linkid_485012.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R034SA_5_linkid_485012.png" width="100%"></a><br><sub>WA R034SA dir5 (link 485012)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R038AA_3_linkid_207341.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R038AA_3_linkid_207341.png" width="100%"></a><br><sub>WA R038AA dir3 (link 207341)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R038AA_7_linkid_207342.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R038AA_7_linkid_207342.png" width="100%"></a><br><sub>WA R038AA dir7 (link 207342)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R039AA_3_linkid_440581.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R039AA_3_linkid_440581.png" width="100%"></a><br><sub>WA R039AA dir3 (link 440581)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R039AA_7_linkid_370658.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R039AA_7_linkid_370658.png" width="100%"></a><br><sub>WA R039AA dir7 (link 370658)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R044EA_3_linkid_217927.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R044EA_3_linkid_217927.png" width="100%"></a><br><sub>WA R044EA dir3 (link 217927)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R044WA_7_linkid_280108.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R044WA_7_linkid_280108.png" width="100%"></a><br><sub>WA R044WA dir7 (link 280108)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R046AA_5_linkid_571277.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R046AA_5_linkid_571277.png" width="100%"></a><br><sub>WA R046AA dir5 (link 571277)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R052EA_3_linkid_330666.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R052EA_3_linkid_330666.png" width="100%"></a><br><sub>WA R052EA dir3 (link 330666)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R052WA_7_linkid_574858.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R052WA_7_linkid_574858.png" width="100%"></a><br><sub>WA R052WA dir7 (link 574858)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R082NA_1_linkid_172083.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R082NA_1_linkid_172083.png" width="100%"></a><br><sub>WA R082NA dir1 (link 172083)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R082SA_5_linkid_311174.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R082SA_5_linkid_311174.png" width="100%"></a><br><sub>WA R082SA dir5 (link 311174)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R083AA_1_linkid_404711.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R083AA_1_linkid_404711.png" width="100%"></a><br><sub>WA R083AA dir1 (link 404711)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R083AA_5_linkid_404712.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R083AA_5_linkid_404712.png" width="100%"></a><br><sub>WA R083AA dir5 (link 404712)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R090NA_1_linkid_126934.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R090NA_1_linkid_126934.png" width="100%"></a><br><sub>WA R090NA dir1 (link 126934)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R090SA_5_linkid_126758.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R090SA_5_linkid_126758.png" width="100%"></a><br><sub>WA R090SA dir5 (link 126758)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R091AA_1_linkid_239886.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R091AA_1_linkid_239886.png" width="100%"></a><br><sub>WA R091AA dir1 (link 239886)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R091AA_5_linkid_419303.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R091AA_5_linkid_419303.png" width="100%"></a><br><sub>WA R091AA dir5 (link 419303)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R092AA_1_linkid_290988.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R092AA_1_linkid_290988.png" width="100%"></a><br><sub>WA R092AA dir1 (link 290988)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R092AA_5_linkid_308339.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R092AA_5_linkid_308339.png" width="100%"></a><br><sub>WA R092AA dir5 (link 308339)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R101AA_1_linkid_334363.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R101AA_1_linkid_334363.png" width="100%"></a><br><sub>WA R101AA dir1 (link 334363)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R106AA_3_linkid_256634.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R106AA_3_linkid_256634.png" width="100%"></a><br><sub>WA R106AA dir3 (link 256634)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R106AA_7_linkid_118189.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R106AA_7_linkid_118189.png" width="100%"></a><br><sub>WA R106AA dir7 (link 118189)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R107EA_3_linkid_349508.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R107EA_3_linkid_349508.png" width="100%"></a><br><sub>WA R107EA dir3 (link 349508)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R107WA_7_linkid_101040.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R107WA_7_linkid_101040.png" width="100%"></a><br><sub>WA R107WA dir7 (link 101040)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R112AA_1_linkid_258546.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R112AA_1_linkid_258546.png" width="100%"></a><br><sub>WA R112AA dir1 (link 258546)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R112AA_5_linkid_384876.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R112AA_5_linkid_384876.png" width="100%"></a><br><sub>WA R112AA dir5 (link 384876)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R113AA_1_linkid_36626.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R113AA_1_linkid_36626.png" width="100%"></a><br><sub>WA R113AA dir1 (link 36626)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R113AA_5_linkid_303270.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R113AA_5_linkid_303270.png" width="100%"></a><br><sub>WA R113AA dir5 (link 303270)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R117AA_3_linkid_527347.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R117AA_3_linkid_527347.png" width="100%"></a><br><sub>WA R117AA dir3 (link 527347)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R117AA_7_linkid_48706.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R117AA_7_linkid_48706.png" width="100%"></a><br><sub>WA R117AA dir7 (link 48706)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R49RAA-p2_1_linkid_306637.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R49RAA-p2_1_linkid_306637.png" width="100%"></a><br><sub>WA R49RAA-p2 dir1 (link 306637)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R49RAA_1_linkid_396164.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_R49RAA_1_linkid_396164.png" width="100%"></a><br><sub>WA R49RAA dir1 (link 396164)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S189AA_1_linkid_108608.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S189AA_1_linkid_108608.png" width="100%"></a><br><sub>WA S189AA dir1 (link 108608)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S189AA_5_linkid_108606.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S189AA_5_linkid_108606.png" width="100%"></a><br><sub>WA S189AA dir5 (link 108606)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S202AA_1_linkid_533097.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S202AA_1_linkid_533097.png" width="100%"></a><br><sub>WA S202AA dir1 (link 533097)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S204AA_1_linkid_177033.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S204AA_1_linkid_177033.png" width="100%"></a><br><sub>WA S204AA dir1 (link 177033)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S204AA_5_linkid_530653.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S204AA_5_linkid_530653.png" width="100%"></a><br><sub>WA S204AA dir5 (link 530653)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S206AA_3_linkid_172522.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S206AA_3_linkid_172522.png" width="100%"></a><br><sub>WA S206AA dir3 (link 172522)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S206AA_7_linkid_70505.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S206AA_7_linkid_70505.png" width="100%"></a><br><sub>WA S206AA dir7 (link 70505)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S207AA_1_linkid_581680.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S207AA_1_linkid_581680.png" width="100%"></a><br><sub>WA S207AA dir1 (link 581680)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S207AA_5_linkid_581497.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S207AA_5_linkid_581497.png" width="100%"></a><br><sub>WA S207AA dir5 (link 581497)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S208AA_1_linkid_477690.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S208AA_1_linkid_477690.png" width="100%"></a><br><sub>WA S208AA dir1 (link 477690)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S208AA_5_linkid_575799.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S208AA_5_linkid_575799.png" width="100%"></a><br><sub>WA S208AA dir5 (link 575799)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S209AA_1_linkid_463632.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S209AA_1_linkid_463632.png" width="100%"></a><br><sub>WA S209AA dir1 (link 463632)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S209AA_5_linkid_244785.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S209AA_5_linkid_244785.png" width="100%"></a><br><sub>WA S209AA dir5 (link 244785)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S533AA_3_linkid_294346.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S533AA_3_linkid_294346.png" width="100%"></a><br><sub>WA S533AA dir3 (link 294346)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S533AA_7_linkid_294347.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S533AA_7_linkid_294347.png" width="100%"></a><br><sub>WA S533AA dir7 (link 294347)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S547AA_3_linkid_260471.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S547AA_3_linkid_260471.png" width="100%"></a><br><sub>WA S547AA dir3 (link 260471)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S547AA_7_linkid_456559.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S547AA_7_linkid_456559.png" width="100%"></a><br><sub>WA S547AA dir7 (link 456559)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S809NA_1_linkid_194188.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S809NA_1_linkid_194188.png" width="100%"></a><br><sub>WA S809NA dir1 (link 194188)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S809SA_5_linkid_194155.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S809SA_5_linkid_194155.png" width="100%"></a><br><sub>WA S809SA dir5 (link 194155)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S824AA_1_linkid_513638.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S824AA_1_linkid_513638.png" width="100%"></a><br><sub>WA S824AA dir1 (link 513638)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S824AA_5_linkid_305802.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S824AA_5_linkid_305802.png" width="100%"></a><br><sub>WA S824AA dir5 (link 305802)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S825EA_3_linkid_417758.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S825EA_3_linkid_417758.png" width="100%"></a><br><sub>WA S825EA dir3 (link 417758)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S825WA_7_linkid_306525.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S825WA_7_linkid_306525.png" width="100%"></a><br><sub>WA S825WA dir7 (link 306525)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S826AA_3_linkid_400018.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S826AA_3_linkid_400018.png" width="100%"></a><br><sub>WA S826AA dir3 (link 400018)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S826AA_7_linkid_154018.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S826AA_7_linkid_154018.png" width="100%"></a><br><sub>WA S826AA dir7 (link 154018)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S837NA_1_linkid_583658.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S837NA_1_linkid_583658.png" width="100%"></a><br><sub>WA S837NA dir1 (link 583658)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S837SA_5_linkid_295300.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S837SA_5_linkid_295300.png" width="100%"></a><br><sub>WA S837SA dir5 (link 295300)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S839AA_1_linkid_396933.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S839AA_1_linkid_396933.png" width="100%"></a><br><sub>WA S839AA dir1 (link 396933)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S839AA_5_linkid_396943.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S839AA_5_linkid_396943.png" width="100%"></a><br><sub>WA S839AA dir5 (link 396943)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S901AA_3_linkid_204786.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S901AA_3_linkid_204786.png" width="100%"></a><br><sub>WA S901AA dir3 (link 204786)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S901AA_7_linkid_405316.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/seattle-20261202/evaluation/device_reports/device_FHA_53_S901AA_7_linkid_405316.png" width="100%"></a><br><sub>WA S901AA dir7 (link 405316)</sub></td>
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

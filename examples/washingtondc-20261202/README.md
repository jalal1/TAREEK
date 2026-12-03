> Full results (report, figures and data): [TAREEK-examples/washingtondc-20261202](https://github.com/jalal1/TAREEK-Examples/tree/main/washingtondc-20261202)

# Washington, DC experiment — 2026-12-02

The first Tareek run for the Washington, DC area, compared against FHA directional
traffic counts. It uses the shared parameter set (the same as the
[Atlanta](../atlanta-20261202/),
[Seattle](../seattle-20261202/), [Denver](../denver-20261201/),
[Portland](../portland-20261201/), [New York](../newyork-20261201/), [Birmingham](../birmingham-20261201/) and
[Madison](../madison-20261201/) examples), MATSim 2026.0 and the HPMS road data of 2025.
Only the region data is different: the counties, the population sample and the transit
seed rates.

- **Experiment ID:** `dc_std_10_10iter`
- **Region:** the District of Columbia (`11001`), 2 Maryland counties — Montgomery (`24031`), Prince George's (`24033`) — and 3 Virginia counties and cities — Fairfax (`51059`), Arlington (`51013`), Alexandria (`51510`)
- **Scaling factor:** `0.10` (10% population sample) · **MATSim iterations:** 10 · **Mobsim:** `hermes` (MATSim 2026.0, Java 25)
- **Demand:** person-first, NHTS 2022 · **Knobs:** `work_scaling_multiplier` 1.15, `nonwork_trip_share` 1.15
- **Outside traffic:** on (visitors, residents who go out, through cars)
- **Trucks:** truck model on (boundary, through and internal trucks), HPMS road data of 2025
- **Runtime:** ~2 h 35 min total (network and plans 56 min, MATSim 1 h 22 min, evaluation 17 min) on a 16-CPU / 58 GB server (14 threads, 40 GB heap)

Loudoun, Prince William, Frederick, Charles and the other counties of the area are
outside the region. Their traffic and the traffic from Baltimore come in as outside
traffic (29% of all agents).

---

## Full report

**[`report.html`](https://jalal1.github.io/TAREEK-Examples/washingtondc-20261202/report.html)** is the complete experiment report: the verdict, the
demand check against the household survey, the count validation, the trucks, and all the
evaluation figures. It loads its images from the `evaluation/` folder next to it.

> **How to open it:** [view the report online](https://jalal1.github.io/TAREEK-Examples/washingtondc-20261202/report.html). To view it offline, clone
> [TAREEK-Examples](https://github.com/jalal1/TAREEK-Examples) (or download it as a ZIP file) and open
> `washingtondc-20261202/report.html` in a web browser. Keep the `evaluation/` folder next to
> `report.html`, because the report loads its images from it.

To make the same report for your own run:

```bash
python scripts/experiment_report.py experiments/<experiment-id> --no-pdf --link-images
```

---

## Region data

| Item | Value | Source |
|------|-------|--------|
| Transit seeds | bus 0.05, rail 0.09 (blend 0.5 with the survey) | ACS 2023 commute shares of the 6 counties: bus 5.1%, rail 8.9% (subway 8.3%, rail 0.5%, light rail 0.1%) |
| Transit feeds | 19 feeds: WMATA (Metrobus and Metrorail), VRE, the Maryland MTA feeds, Ride On, TheBus, Fairfax Connector, Fairfax CUE, Arlington Transit, DASH, OmniRide, Loudoun County Transit and others | Mobility Database |
| Shops, schools and other places | from the OSM extracts of DC, Maryland and Virginia (Geofabrik) | read with osmium, inside the Census county polygons |

### Outside traffic

140,668 agents (29% of all agents) cross the boundary of the region: 75,482 visitors,
58,767 residents who go out and come back, and 6,419 through cars. The level comes from
the HPMS car volume at the boundary stations (1,415,284 car crossings per weekday,
against 876,377 from NextGen: ×1.61). The largest partners are Baltimore, Loudoun,
Prince William and Frederick.

### Trucks

34,884 truck trips: 6,006 inbound, 5,213 outbound, 1,469 through and 22,196 internal.
The internal level makes the planned truck-km equal to the HPMS truck-km of the region:
3.53 million single-unit and 2.17 million combination truck-km per day (2025 data;
137.5 million vehicle-km per day on the HPMS roads, so trucks are 4.1% of the
vehicle-km).

---

## How to reproduce

This run used [`config_used.json`](config_used.json). To run it again, copy the config
into the `config/` folder and start it:

```bash
# from the repository root, with the virtualenv activated
cp examples/washingtondc-20261202/config_used.json config/washingtondc.json
python run_experiment.py --config config/washingtondc.json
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
makes them again from the config. The first run downloads the OSM extracts of DC,
Maryland and Virginia, the GTFS feeds and the HPMS road data of the three states.

For the setup steps, see the **[project README](https://github.com/jalal1/TAREEK#quick-start)**. The API
keys in the config are **optional** — see [Optional API keys](#optional-api-keys).

---

## Configuration

- [`config_used.json`](config_used.json) — the full Tareek config for this run
- [`config.xml`](config.xml) — the MATSim config that Tareek made
- [`counts.xml`](https://github.com/jalal1/TAREEK-Examples/blob/main/washingtondc-20261202/counts.xml) — the observed counts given to MATSim
- [`matched_devices.csv`](https://github.com/jalal1/TAREEK-Examples/blob/main/washingtondc-20261202/matched_devices.csv) — FHA count devices matched to network links
- [`demand_budget.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/washingtondc-20261202/demand_budget.json) — the person-first demand budget
- [`external_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/washingtondc-20261202/external_summary.json) — the outside traffic: stations, level, agents
- [`freight_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/washingtondc-20261202/freight_summary.json) — the truck model: stations, levels, trips
- [`od_matrix_diagnostics.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/washingtondc-20261202/od_matrix_diagnostics.json) — checks on the work OD matrix
- [`experiment_summary.json`](https://github.com/jalal1/TAREEK-Examples/blob/main/washingtondc-20261202/experiment_summary.json) — the full machine-readable run summary
- [`experiment_20261202_102832.log`](https://github.com/jalal1/TAREEK-Examples/blob/main/washingtondc-20261202/experiment_20261202_102832.log) — the run log

### Key parameters

| Parameter | Value | Notes |
|-----------|-------|-------|
| `scaling_factor` (population) | **0.10** | 10% sample of the full population |
| MATSim iterations | **10** | innovation stops after iteration 8 |
| `matsim.version` | `matsim_2026` | MATSim 2026.0 |
| `controller.mobsim` | **hermes** | `hermes.endTime` 36:00:00 |
| `flowCapacityFactor` | 0.10 | equal to the scaling factor, copied to hermes |
| `storageCapacityFactor` | 0.12 | 1.2 × the flow factor, copied to hermes |
| `countsScaleFactor` | 10 | 1 / flowCapacityFactor |
| `work_scaling_multiplier` | **1.15** | under-reporting correction |
| `nonwork_trip_share` | **1.15** | under-reporting correction |
| `modes.bus.config_rate` / `modes.rail.config_rate` | 0.05 / 0.09 | ACS 2023 transit shares, blend 0.5 with the survey |
| `od_matrix.boundary_policy` | `drop` | the outside traffic stream replaces the boundary commuters |
| `external.total_source` | `stations` | level from the HPMS boundary car volume |
| `freight.model` | `trucks` | internal level `hpms` |
| `network.signal_speed_factor` | 0.7 | city arterials only |
| `counts.fha.month` | 10 | October 2024 counts |

### Scenario scale

| | |
|---|---|
| Total population (6 counties) | 4,267,728 |
| Agents simulated | 492,207 (95,910 work · 220,745 non-work · 140,668 outside · 34,884 trucks) |
| Stuck agents | 4,752 (1.0%) |
| Network | 227,173 nodes · 496,183 links (roads and transit) |
| Simulated mode split (trips, last iteration) | car 74.2% · ride 16.2% · school bus 4.8% · pt 3.1% · walk 1.7% |

---

## Headline results

Simulated against observed link volumes at **50 directional counts** (33 physical
stations, 1,200 station-hours). Values are MATSim's count comparison, the average of
iterations 1-10.

| Metric | Value | Target | Status |
|--------|------:|--------|:------:|
| **Overall volume (sim/obs)** | **1.213** | 1.0 ± 0.10 | HIGH (express-lane counts, see below) |
| Volume level (interquartile mean) | 1.083 | 1.0 ± 0.10 | OK |
| Per-station ratio CV | 0.951 | < 0.35 | CHECK |
| Correlation (sim vs obs) | 0.738 | > 0.85 | CHECK |
| % hourly counts with GEH < 5 | 22.8% | > 85% | CHECK |
| MAE / RMSE | 818 / 1,371 veh/h | | |

### Time of day

| Block | Hours | Sim/obs |
|-------|-------|----:|
| Night | 0–3 | 0.32 |
| Morning | 4–9 | 1.10 |
| Midday | 10–17 | 1.30 |
| Evening | 18–23 | 1.26 |

### Demand against the survey (NHTS 2022)

| Quantity | Simulated | NHTS 2022 | Ratio |
|----------|----------:|----------:|------:|
| Trips per person per day | 2.49 | 2.82 | 0.89 |
| Median trip length (after the 1.25 network correction) | | | 1.03 |
| Mean trip length (after the 1.25 network correction) | | | 0.84 |
| Distance travelled per person | | | 0.75 |
| Car share (driver) | 74.2% | 64.1% | +10.1 pp |
| Ride share (passenger) | 16.2% | 23.3% | −7.1 pp |
| Transit share | 3.1% | 1.5% | +1.6 pp |

### Where the error is

| | |
|---|---|
| ![Station ratios](https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/station_ratio_dotplot.png) | ![Hourly error](https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/hourly_relative_error_box.png) |
| Sim/obs ratio per station, sorted | Signed relative error per hour, all stations |

- 19 of the 50 counts are above 1.1, 13 are between 0.9 and 1.1, and 18 are below 0.9.
  The middle 80% of the counts are between 0.65 and 4.17.
- **The Virginia express-lane counts make most of the excess.** Stations `199760` and
  `199750` on I-95 / I-395 and `090272` on I-495 count 6,000 to 28,000 vehicles per day
  in each direction. This is the size of the Express Lanes, not of the general lanes.
  Tareek matches them to the 3- and 4-lane general lanes, which get 2 to 12 times the
  count. These 9 count directions hold more than all the excess of the region.
- Without these 9 count directions, the total is 0.98 (morning 0.92, midday 1.07,
  evening 0.98). Without the two stations near Silver Spring (`S30012`, `S30013`,
  ×4.8 and ×4.3 on a short link at the DC–Maryland line) too, the total is 0.94 and the
  spread falls from 1.20 to 0.42 (calculated in the same way from
  `volume_comparison.csv`).
- Count matching of express-lane and ramp stations to the main roadway is an open
  problem. It is also in the Seattle and Atlanta examples.
- More figures are in [`evaluation/`](https://github.com/jalal1/TAREEK-Examples/tree/main/washingtondc-20261202/evaluation/). The full set, with captions, is in
  [`report.html`](https://jalal1.github.io/TAREEK-Examples/washingtondc-20261202/report.html).

Data: [`evaluation/volume_comparison.csv`](https://github.com/jalal1/TAREEK-Examples/blob/main/washingtondc-20261202/evaluation/volume_comparison.csv) (per hour,
per station) · [`matsim_output/10.countscompare.txt`](https://github.com/jalal1/TAREEK-Examples/blob/main/washingtondc-20261202/matsim_output/10.countscompare.txt) (MATSim's
own count comparison) · [`matsim_output/`](https://github.com/jalal1/TAREEK-Examples/tree/main/washingtondc-20261202/matsim_output/) (mode and score statistics)

---

## MATSim count graphs

MATSim's own count graphs for iteration 10 are in [`graphs/`](https://github.com/jalal1/TAREEK-Examples/tree/main/washingtondc-20261202/graphs/). GitHub does not
show them. Download or clone the folder and open `graphs/start.html` in a browser.

---

## Per-device count reports

Observed and simulated hourly profiles for each matched count direction
(`dir` = FHA direction code, `link` = matched network link). Click a thumbnail to see
it at full size.

<table>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_11_S10022_5_linkid_486265.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_11_S10022_5_linkid_486265.png" width="100%"></a><br><sub>DC S10022 dir5 (link 486265)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_11_S10023_1_linkid_256261.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_11_S10023_1_linkid_256261.png" width="100%"></a><br><sub>DC S10023 dir1 (link 256261)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_11_S30004_7_linkid_488018.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_11_S30004_7_linkid_488018.png" width="100%"></a><br><sub>DC S30004 dir7 (link 488018)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_11_S30005_3_linkid_488033.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_11_S30005_3_linkid_488033.png" width="100%"></a><br><sub>DC S30005 dir3 (link 488033)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_11_S30012_5_linkid_404544.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_11_S30012_5_linkid_404544.png" width="100%"></a><br><sub>DC S30012 dir5 (link 404544)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_11_S30013_1_linkid_45606.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_11_S30013_1_linkid_45606.png" width="100%"></a><br><sub>DC S30013 dir1 (link 45606)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_11_S30029_3_linkid_429559.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_11_S30029_3_linkid_429559.png" width="100%"></a><br><sub>DC S30029 dir3 (link 429559)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_24_0P0006_1_linkid_465849.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_24_0P0006_1_linkid_465849.png" width="100%"></a><br><sub>MD 0P0006 dir1 (link 465849)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_24_0P0006_5_linkid_176927.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_24_0P0006_5_linkid_176927.png" width="100%"></a><br><sub>MD 0P0006 dir5 (link 176927)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_24_0P0043_1_linkid_418405.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_24_0P0043_1_linkid_418405.png" width="100%"></a><br><sub>MD 0P0043 dir1 (link 418405)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_24_0P0043_5_linkid_215757.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_24_0P0043_5_linkid_215757.png" width="100%"></a><br><sub>MD 0P0043 dir5 (link 215757)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_24_0P0055_1_linkid_239805.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_24_0P0055_1_linkid_239805.png" width="100%"></a><br><sub>MD 0P0055 dir1 (link 239805)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_24_0P0055_5_linkid_453424.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_24_0P0055_5_linkid_453424.png" width="100%"></a><br><sub>MD 0P0055 dir5 (link 453424)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_24_0P0060_1_linkid_114606.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_24_0P0060_1_linkid_114606.png" width="100%"></a><br><sub>MD 0P0060 dir1 (link 114606)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_24_0P0060_5_linkid_57067.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_24_0P0060_5_linkid_57067.png" width="100%"></a><br><sub>MD 0P0060 dir5 (link 57067)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_24_0P0089_1_linkid_124853.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_24_0P0089_1_linkid_124853.png" width="100%"></a><br><sub>MD 0P0089 dir1 (link 124853)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_24_0P0089_5_linkid_124854.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_24_0P0089_5_linkid_124854.png" width="100%"></a><br><sub>MD 0P0089 dir5 (link 124854)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_090078_1_linkid_146047.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_090078_1_linkid_146047.png" width="100%"></a><br><sub>VA 090078 dir1 (link 146047)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_090078_5_linkid_127566.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_090078_5_linkid_127566.png" width="100%"></a><br><sub>VA 090078 dir5 (link 127566)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_090106_3_linkid_378324.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_090106_3_linkid_378324.png" width="100%"></a><br><sub>VA 090106 dir3 (link 378324)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_090170_1_linkid_158380.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_090170_1_linkid_158380.png" width="100%"></a><br><sub>VA 090170 dir1 (link 158380)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_090170_5_linkid_158379.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_090170_5_linkid_158379.png" width="100%"></a><br><sub>VA 090170 dir5 (link 158379)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_090176_1_linkid_110169.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_090176_1_linkid_110169.png" width="100%"></a><br><sub>VA 090176 dir1 (link 110169)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_090176_5_linkid_469038.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_090176_5_linkid_469038.png" width="100%"></a><br><sub>VA 090176 dir5 (link 469038)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_090240_3_linkid_47047.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_090240_3_linkid_47047.png" width="100%"></a><br><sub>VA 090240 dir3 (link 47047)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_090240_7_linkid_22366.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_090240_7_linkid_22366.png" width="100%"></a><br><sub>VA 090240 dir7 (link 22366)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_190029_7_linkid_363860.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_190029_7_linkid_363860.png" width="100%"></a><br><sub>VA 190029 dir7 (link 363860)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_190072_5_linkid_255955.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_190072_5_linkid_255955.png" width="100%"></a><br><sub>VA 190072 dir5 (link 255955)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_190073_5_linkid_281171.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_190073_5_linkid_281171.png" width="100%"></a><br><sub>VA 190073 dir5 (link 281171)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_190086_3_linkid_377951.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_190086_3_linkid_377951.png" width="100%"></a><br><sub>VA 190086 dir3 (link 377951)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_190086_7_linkid_467028.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_190086_7_linkid_467028.png" width="100%"></a><br><sub>VA 190086 dir7 (link 467028)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_190092_1_linkid_57123.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_190092_1_linkid_57123.png" width="100%"></a><br><sub>VA 190092 dir1 (link 57123)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_190092_5_linkid_281964.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_190092_5_linkid_281964.png" width="100%"></a><br><sub>VA 190092 dir5 (link 281964)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_190096_3_linkid_475745.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_190096_3_linkid_475745.png" width="100%"></a><br><sub>VA 190096 dir3 (link 475745)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_190096_7_linkid_138238.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_190096_7_linkid_138238.png" width="100%"></a><br><sub>VA 190096 dir7 (link 138238)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_190097_3_linkid_364936.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_190097_3_linkid_364936.png" width="100%"></a><br><sub>VA 190097 dir3 (link 364936)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_190097_7_linkid_432025.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_190097_7_linkid_432025.png" width="100%"></a><br><sub>VA 190097 dir7 (link 432025)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_199750-p2_1_linkid_72051.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_199750-p2_1_linkid_72051.png" width="100%"></a><br><sub>VA 199750-p2 dir1 (link 72051)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_199750-p2_5_linkid_50514.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_199750-p2_5_linkid_50514.png" width="100%"></a><br><sub>VA 199750-p2 dir5 (link 50514)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_199750_1_linkid_281152.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_199750_1_linkid_281152.png" width="100%"></a><br><sub>VA 199750 dir1 (link 281152)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_199750_5_linkid_33382.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_199750_5_linkid_33382.png" width="100%"></a><br><sub>VA 199750 dir5 (link 33382)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_199760-p2_1_linkid_293816.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_199760-p2_1_linkid_293816.png" width="100%"></a><br><sub>VA 199760-p2 dir1 (link 293816)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_199760_1_linkid_33385.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_199760_1_linkid_33385.png" width="100%"></a><br><sub>VA 199760 dir1 (link 33385)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_199760_5_linkid_292083.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_199760_5_linkid_292083.png" width="100%"></a><br><sub>VA 199760 dir5 (link 292083)</sub></td>
</tr>
<tr>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_401624_1_linkid_476909.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_401624_1_linkid_476909.png" width="100%"></a><br><sub>VA 401624 dir1 (link 476909)</sub></td>
<td width="25%"><a href="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_401624_5_linkid_60461.png"><img src="https://raw.githubusercontent.com/jalal1/TAREEK-Examples/main/washingtondc-20261202/evaluation/device_reports/device_FHA_51_401624_5_linkid_60461.png" width="100%"></a><br><sub>VA 401624 dir5 (link 60461)</sub></td>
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

# What the 2025 study tested

## Three different questions

**Time.** In the original three feeds, 102 of 109 locations passed again. In Romania, five of six did. In the comparison group the counts were 8 of 96 and 0 of 58 respectively. The comparison group deliberately selects less persistent locations. It provides a descriptive benchmark with different environments and observation opportunities. It cannot establish a causal effect.

**Satellite.** Suomi NPP met the threshold in both halves at 104 of 115 NOAA-20 centers. In Romania, the same five centers passed on both platforms in the second half. The two platforms use related sensors and processing. Cross-platform consistency cannot identify a thermal source.

**Location.** Among 115 centers, 36, 44 and 46 were within 500 m, 1 km and 2 km of a 2025 GFMR entry respectively. Seventeen had more than one neighbor at 1 km. Romania had no matches even at 2 km. Neither an unlisted site nor a site below the threshold is a verified negative.

### Romanian facilities

After inspecting the selected coordinates, we looked up seven Romanian cement facilities in Global Energy Monitor's [Global Cement and Concrete Tracker](https://globalenergymonitor.org/projects/global-cement-concrete-tracker). These location records are external context. They carry no daily confirmation of kiln operation or absence of flaring. The post hoc choice of facilities precludes estimating accuracy from this table.

Distances below are to the nearest strict center in the Romania file. Each pair counts distinct UTC dates in January–June and July–December **within 1 km of the plant coordinate**, so slight differences from counts at satellite-derived centers are possible.

| GEM facility | Nearest center | Distance | NOAA-20 dates | Suomi NPP dates |
|---|---|---:|---:|---:|
| [Fieni](https://www.gem.wiki/Heidelberg_Materials_Romania_Fieni_Cement_Plant) | RO-001 | 171 m | 61 / 86 | 52 / 82 |
| [Hoghiz](https://www.gem.wiki/ROMCIM_Hoghiz_Cement_Plant) | RO-002 | 292 m | 55 / 66 | 47 / 72 |
| [Medgidia](https://www.gem.wiki/ROMCIM_Medgidia_Cement_Plant) | RO-003 | 258 m | 44 / 19 | 35 / 20 |
| [Chișcădaga](https://www.gem.wiki/Heidelberg_Materials_Romania_Chi%C8%99c%C4%83daga_Cement_Plant) | RO-004 | 360 m | 44 / 61 | 48 / 55 |
| [Câmpulung](https://www.gem.wiki/Holcim_%28Romania%29_C%C3%A2mpulung_Cement_Plant) | RO-005 | 211 m | 34 / 56 | 37 / 50 |
| [Chistag](https://www.gem.wiki/Holcim_%28Romania%29_Chistag_Cement_Plant) | RO-006 | 309 m | 33 / 57 | 35 / 52 |
| [Tașca](https://www.gem.wiki/Heidelberg_Materials_Romania_Ta%C8%99ca_Cement_Plant) | RO-002 | 120 km | 20 / 22 | 20 / 22 |

Medgidia dropped below 24 dates on both platforms in the second half. At Tașca, neither half met the date threshold. A satellite nondetection cannot distinguish inactivity, cloud or a missed overpass. [Machine-readable results](results/context.json) include the distances before display rounding.

## Reference coverage

The regional extract contains 587 2025 GFMR rows with positive estimated volume. Of these, 63 are within 1 km of at least one strict center. Restricting the descriptive denominator to records labeled for the four countries within the latitude band gives 61 of 237. These are counts of rows, not a recall estimate. Two records labeled Morocco lie near centers in the Algeria file. We retain the original labels and use coordinates for matching. No jurisdiction or facility ownership inference follows.

Country-file boundaries, offshore coverage and intermittent activity differ from the annual inventory. The [date counts](results/availability.csv) measure days with a qualifying detection anywhere in the clipped feed. They cannot provide a site-level exposure denominator. In particular, a day with no detections is not necessarily a day with no observations.

## Robustness and uncertainty

The primary result measures the 2025 sites actually observed. Only six qualified in the new country. A single changed outcome shifts its observed rate by 16.7 percentage points. Results are spatially clustered and the pooled counts are dominated by Algeria. The regional table and counts should accompany any quoted percentage. The 1 km radius and 24-date rule are exploratory design choices inherited from the earlier study. No data from the second half, Suomi NPP or GFMR enter center selection.

The audit checks every exported center using a separate spherical calculation. It tests computation on these files. It does not verify physical causation. The [protocol](PROTOCOL.md) covers the time, satellite and inventory comparisons. The facility review was added afterward.

## What would establish flare detection performance?

Choose an untouched period and region. Collect time-stamped operator or regulator records for documented active and inactive flares, plus independently verified alternative industrial heat sources. Align satellite overpass times, cloud masks and operating windows. Exclude ambiguous observations using predeclared rules. Evaluate at the facility and time-window level with uncertainty grouped by site, and publish errors by source type. Until then, report persistence and proximity only.

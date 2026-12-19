# AetherID · Recurring heat in satellite observations

How often does a location with persistent nighttime heat stay active six months later? This Python study uses NASA FIRMS observations from two VIIRS satellites and compares the resulting locations with a gas flare inventory.

**The heat signal repeated much more often than it coincided with a listed flare.** Across four clipped country feeds, 107 of 115 selected locations passed the same persistence rule in the second half of 2025. Only 44 of 115 had a World Bank flare entry within 1 km. The screen identifies locations for review. It cannot determine the heat source or quantify emissions.

![Share passing the second-half rule. Romania had five of six selected locations pass again and zero of 58 in the comparison group.](results/persistence.svg)

## A test in a new region

The initial study covered Algeria, Tunisia and Italy. We kept the original rule for Romania and recorded the [analysis plan](PROTOCOL.md) before opening the Romanian annual detections. The count of six selected locations is small. This is a retrospective regional replication.

| Country feed | Selected Jan–Jun | Passed again Jul–Dec | Suomi NPP passed both halves | Listed flare within 1 km | Comparison sites passing Jul–Dec |
|---|---:|---:|---:|---:|---:|
| Algeria | 77 | 72 | 71 | 41 | 4 / 40 |
| Tunisia | 9 | 7 | 7 | 3 | 1 / 15 |
| Italy | 23 | 23 | 21 | 0 | 3 / 41 |
| **Romania** | **6** | **5** | **5** | **0** | **0 / 58** |

The six Romanian centers were each within 360 m of a different cement plant listed by Global Energy Monitor. We looked up the plants after seeing the detections. A seventh plant, Tașca, fell below the threshold. [See the facility review](VALIDATION.md#romanian-facilities) for the observation counts, citations and limitations. These comparisons show why repeated heat alone is insufficient evidence of flaring.

## How the screen works

1. Filter the 2025 NOAA-20 records to nominal or high confidence nighttime detections in the selected region. Count each UTC date once within 1 km of a candidate location.
2. Select locations with detections on at least 24 dates across at least four months in January–June. Keep centers more than 2 km apart per feed. Freeze the coordinates.
3. Apply the same rule to July–December. Check both half-years separately on Suomi NPP. Compare against a looser group selected from at least three dates outside the strict centers' neighborhoods.
4. Calculate distances to 2025 GFMR entries. Keep multiple possible matches and unknowns. GFMR also uses VIIRS, so these distances cannot establish independent classification accuracy.

[Validation and limitations](VALIDATION.md) · [Data sources and attribution](DATA.md) · [All group results](results/summary.csv) · [Observation dates by feed](results/availability.csv)

## Run it locally

The 11 synthetic tests use only the Python standard library. Run them from the repository root with Python 3.10 or later.

```sh
python -m unittest -v
```

For the full study, create a virtual environment with `python -m venv .venv`. Activate it with `.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` in bash. The initial download needs curl and internet access.

```sh
python -m pip install -r requirements.txt
python fetch.py
python run.py
python evidence.py
python audit.py
```

- **fetch.py** retrieves eight NASA CSVs and one World Bank workbook. It verifies the pinned files and builds the regional inventory. Allow a few minutes for the first run. [Manual acquisition](DATA.md#obtaining-the-inputs) is available if a host blocks downloads.
- **run.py** writes per-site observations, country summaries, date counts and a reverse inventory lookup under `outputs/`.
- **evidence.py** computes the separate facility review, redraws the figure and checks four artifacts against `results/`. It stops on differences.
- **audit.py** independently recomputes monthly counts, rule outcomes, spacing and 1 km inventory associations for all 269 strict and comparison centers using spherical chord distances.

The default GitHub Actions workflow runs synthetic tests without downloading study data. All computations after acquisition are local. Raw input files and site-level exports are excluded from version control.

## Scope

This is a deterministic geospatial baseline for research. The study covers portions of four country files between 31° and 48° N. It does not provide operational fire alerts, facility attribution or emission estimates. [The next validation step](VALIDATION.md#what-would-establish-flare-detection-performance) requires dated independent labels and observation coverage.

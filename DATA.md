# Data sources and reproducibility

Inputs were retrieved on 19 December 2026. SHA-256 fingerprints in [sources.json](sources.json) identify the exact bytes used, including the regional CSV generated from the workbook. The repository excludes the raw NASA and World Bank downloads and the row-level study exports. The bundled aggregate results describe this particular snapshot.

## Obtaining the inputs

Run `python fetch.py` after installing [requirements.txt](requirements.txt) in a virtual environment. For manual acquisition, create a local `data` directory. Save each NASA file below under its original filename. Save the World Bank workbook as `data/gfmr.xlsx`. Run the same command to verify the inputs and extract the regional inventory.

| 2025 country archive | NOAA-20 | Suomi NPP |
|---|---|---|
| Algeria | [viirs-jpss1_2025_Algeria.csv](https://firms.modaps.eosdis.nasa.gov/data/country/viirs-jpss1_2025_Algeria.csv) | [viirs-snpp_2025_Algeria.csv](https://firms.modaps.eosdis.nasa.gov/data/country/viirs-snpp_2025_Algeria.csv) |
| Tunisia | [viirs-jpss1_2025_Tunisia.csv](https://firms.modaps.eosdis.nasa.gov/data/country/viirs-jpss1_2025_Tunisia.csv) | [viirs-snpp_2025_Tunisia.csv](https://firms.modaps.eosdis.nasa.gov/data/country/viirs-snpp_2025_Tunisia.csv) |
| Italy | [viirs-jpss1_2025_Italy.csv](https://firms.modaps.eosdis.nasa.gov/data/country/viirs-jpss1_2025_Italy.csv) | [viirs-snpp_2025_Italy.csv](https://firms.modaps.eosdis.nasa.gov/data/country/viirs-snpp_2025_Italy.csv) |
| Romania | [viirs-jpss1_2025_Romania.csv](https://firms.modaps.eosdis.nasa.gov/data/country/viirs-jpss1_2025_Romania.csv) | [viirs-snpp_2025_Romania.csv](https://firms.modaps.eosdis.nasa.gov/data/country/viirs-snpp_2025_Romania.csv) |

If a provider updates a file, verification stops. Check the original version and the provider's metadata before making a new analysis. Keep the existing results and hashes together. A revised download is a different snapshot.

## NASA FIRMS

We acknowledge the use of data from NASA's Fire Information for Resource Management System (FIRMS), part of NASA EOSDIS LANCE. The standard VIIRS 375 m active fire products are [NOAA-20 VJ114IMG.002](https://doi.org/10.5067/VIIRS/VJ114IMG.002) and [Suomi NPP VNP14IMG.002](https://doi.org/10.5067/VIIRS/VNP14IMG.002). See the [annual archive manifest](https://firms.modaps.eosdis.nasa.gov/data/country/yearly_summary_files.txt), [attributes and disclaimer](https://firms.modaps.eosdis.nasa.gov/data/country/AttributesReadme.txt) and [VIIRS user guide](https://www.earthdata.nasa.gov/s3fs-public/2024-07/VIIRS_C2_AF-375m_User_Guide_1.0.pdf).

The code requires satellite codes N20 or N, instrument VIIRS, version 2, nighttime flag N and confidence n or h. It counts UTC dates in a 1 km radius after clipping to the study bounds. Fire type is not used to select locations. The source supplies detection pixels, without a complete clear-sky overpass log.

## World Bank GFMR

[Global Gas Flaring Data](https://www.worldbank.org/en/programs/gasflaringreduction/global-flaring-data) · [2012–2025 individual flare location workbook](https://thedocs.worldbank.org/en/doc/b34e0c054bb3fe3695e70154c28eef3f-0400072026/related/Flare-Volume-Estimates-by-individual-Flare-Location-2012-2025.xlsx). Flare gas volumes are attributed to NOAA, the Payne Institute at the Colorado School of Mines and World Bank/GFMR. See the [World Bank data terms](https://data.worldbank.org/summary-terms-of-use) and any source-specific conditions.

From the Dashboard_file worksheet, keep 2025 rows with BCM above zero and coordinates in 31–70° N, 24° W–39° E. Store only ID, latitude, longitude, country label and year in the local extract. The latitude range is wider than the detection screen to retain regional context from the original study. Distance to the nearest entry means nearest within this extract. These data share satellite inputs with the detection study.

## Facility context

The seven reference points in [facilities.json](facilities.json) are credited to Global Energy Monitor, [Global Cement and Concrete Tracker](https://globalenergymonitor.org/projects/global-cement-concrete-tracker). Each row links to the source plant page. Facility names are shortened and coordinates are transcribed in decimal degrees. Distances and counts were calculated for this study. See the [GEM attribution license](https://globalenergymonitor.org/creative-commons-license) and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No endorsement is implied.

## Output dictionary

- `sites.csv` contains the selected coordinates and comparison centers. Prefixes n20 and npp denote NOAA-20 and Suomi NPP. H1 is January–June and H2 is July–December. Monthly fields give twelve space-separated date counts. Distances use a 6,371 km sphere. Matching precedes rounding.
- `summary.csv` groups centers by feed and selection rule. Counts for each proximity radius are cumulative. Multiple matches count once per center in each radius column.
- `availability.csv` counts eligible pixels and dates with any eligible pixel in that clipped feed.
- `inventory_review.csv` maps each regional inventory row to its nearest strict center across all four feeds. The label flag is descriptive only.
- `facility_review.csv` counts detections at documented plant points and identifies the nearest strict center in the Romania file.
- `context.json` and `persistence.svg` summarize the reference checks and the temporal comparison.

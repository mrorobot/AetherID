# Regional replication plan · 2025

This is a local analysis plan, recorded before opening the Romanian annual detections. No public preregistration is claimed. The previous study covered Algeria, Italy and Tunisia. Romania is the additional country because both NASA archives are listed, it mostly fits the existing latitude band, and the regional inventory includes Romanian records. The inventory and European December 2026 snapshot were already available. Treat this as a new country test of the 2025 rule, with no claim of complete geographic blindness.

## Fixed analysis

- Use standard NASA FIRMS VIIRS Collection 2 country CSVs for 2025. Keep nominal or high confidence nighttime records between 31 and 48 degrees north and between 24 degrees west and 39 degrees east, including endpoints. Partial country coverage is intentional. Count UTC dates, never pixels as independent days.
- Use only NOAA-20 from January through June to choose centers. Count dates and months within 1 km of each detection. Require at least 24 dates in at least four months. Rank by dates descending, then months descending, then ascending latitude, longitude and date. Remove centers no more than 2 km from an earlier retained center within the same country. These settings carry over from the original three-country analysis.
- **Primary outcome** is the number and fraction of frozen centers satisfying the same rule in July–December using NOAA-20. A single later detection is a separate descriptive result. If no centers qualify, report no denominator.
- **Cross-platform check** applies the rule at the original centers to Suomi NPP in each half-year. Report counts for both halves together as well. These instruments share a sensor design and processing family. This checks repeatability, without establishing cause.
- **Comparison group** uses centers qualifying for the looser three-date rule from the original study. Remove centers within 2 km of any strict center. Measure the same strict second-half outcome in this group. Groups need not have similar environments or observation opportunities. Do not interpret differences causally.
- **Spatial context** counts 2025 World Bank GFMR positive-volume entries within 0.5, 1 and 2 km. Report one-to-many cases at 1 km. Match coordinates across the regional inventory regardless of country labels. Report the reverse lookup separately. No independent flare labels are available from these two satellite sources.
- **Coverage diagnostic** counts dates with at least one retained detection anywhere in the clipped country file for each sensor and half-year. This does not measure clear-sky observation opportunities at a site. Do not use this count to correct a site rate.
- Report all four feeds separately. Keep the original three-country result distinct from Romania. Do not tune the rule after seeing Romania. No precision, recall, emissions or detection probability claims. Retain null results and do not silently substitute regions or sensors.

## Future independent validation

Use dated operator activity logs or audited site observations, documented inactive periods and a sensor-specific observation mask. Match the time and spatial unit to those records. Define eligible negatives, ambiguous matches and an independent region before estimating error rates. An unlisted location is unknown.

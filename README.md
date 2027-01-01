# Green space and emotional support across Washington

Do fewer adults lack social and emotional support in Washington neighborhoods near public green space, and is green space the reason?

**There is a link, but it cannot be separated from who lives there.** Areas near green space do have fewer adults lacking support. Most of that difference fades once I compare similar places.

![Map of emotional support, green space, and income in Washington](original/map.png)

*Main map: adults lacking support, with the area within one mile of 241 green spaces with mapped trails in green. Lower map: typical income around each of those green spaces. The data show a link, not a cause. [Map notes](original/README.md)*

## What I found

I combined public-land maps, health estimates from the Centers for Disease Control and Prevention (CDC), and Census income data for 1,770 census tracts (areas of roughly 4,000 people). A tract counts as near green space if at least 30% of its land is within a mile of a public green space with a mapped trail.

| | Near green space (313 tracts) | Elsewhere (1,457 tracts) |
|---|---|---|
| Adults lacking support, average | 27.0% | 28.3% |
| Tracts where at least 30% of adults lack support | 15% | 29% |

## What was left after a fairer comparison

The map shows the pattern. I came back to test what explains it.

| Comparing tracts with similar... | Gap, in percentage points |
|---|---|
| (no adjustment) | 1.3 |
| income and population density | 0.9 (p = 0.03) |
| and allowing for neighboring tracts being alike | 0.4 (p = 0.01) |
| and education | 0.2 (p = 0.13, too small to tell apart from zero) |

- **Neighbors.** Nearby tracts resemble each other for reasons the data cannot see, so they are not separate evidence. A spatial error model accounts for that by letting neighbors share what the model cannot explain.
- **Education.** CDC does not measure support in each tract. It [predicts it](https://www.cdc.gov/places/methodology/index.html) from residents' characteristics, which can include education, and parks are not in its model. Tracts near green space have more college graduates than others with similar income and density, so a gap can appear without green space playing any role.

This does not prove that green space has no effect. It means these figures cannot show one. Answering that would take support measured directly from residents, along with how often they use green space.

## Limits

- **The health figures are predictions,** not measurements, so they cannot show what green space does.
- **The trail data cover mostly state and federal land,** so many city parks are not counted.

The [full checks](revisit/CHECKS.md) cover other definitions, cutoffs, and models.

## What's here

- [`original/`](original): the map, with [notes](original/README.md)
- [`original/gis-project/`](original/gis-project): the QGIS project and its data. Open `green-space.qgz`, then the layout "Final Project v4". Some older, unused layers will show as missing.
- [`revisit/`](revisit): the [checks](revisit/CHECKS.md), scripts, data, and [instructions](revisit/README.md)

The [tracts](revisit/data/tracts.geojson), the [one-mile zone](revisit/data/one_mile_zone.geojson), and the [241 green spaces](revisit/data/green_spaces_with_trail.geojson) open as interactive maps on GitHub.

## Sources

- **Green space:** USGS [Protected Areas Database (PAD-US) 4.1](https://www.sciencebase.gov/catalog/item/6759abcfd34edfeb8710a004)
- **Trails:** USGS [National Transportation Dataset](https://apps.nationalmap.gov/downloader/), Washington
- **Support:** [CDC PLACES](https://www.cdc.gov/places/), census tract data, 2024 release
- **Income and boundaries:** [U.S. Census Bureau](https://data.census.gov/), 2019-2023 American Community Survey (table B19013) and 2024 tract boundaries
- **Education and race:** 2020-2024 American Community Survey (tables B15003 and B03002), from IPUMS NHGIS, University of Minnesota, [www.nhgis.org](https://www.nhgis.org/)

## Project history

I made the map in QGIS for a GEOG 360 course project in autumn 2025. In December 2026 I built on it: I refined the data, added regressions and a spatial model, and tested whether education explains the link. The map is the original, with one text note removed.

Li-An Song, University of Washington

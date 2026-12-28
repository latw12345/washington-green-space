# How to rerun the analysis

The main results need only the included data and take about a minute. From this folder:

```
pip install -r requirements.txt
python 03_analysis.py
python 04_spatial_check.py
```

| Script | What it does | Needs a download? |
|---|---|---|
| `00_prepare_inputs.py` | Joins the health and income tables to the tracts, and takes the two ends of each trail segment | Yes |
| `01_prepare_parks.py` | Keeps public green space and calculates the income around each one | Yes |
| `02_measure_access.py` | Measures green space in and near each tract, and writes `data/tracts.csv` (about 5 minutes) | Yes |
| `03_analysis.py` | Averages and regressions ([saved results](results/analysis.txt)) | No |
| `04_spatial_check.py` | Same-county comparison and spatial error model ([saved results](results/spatial_check.txt)) | No |
| `05_education_check.py` | Adds education and race ([saved results](results/education_check.txt)) | Yes, two Census tables that IPUMS NHGIS does not allow to be reposted |

For the scripts that need downloads, put the files in `data/raw/` and run them in order. The top of `00_prepare_inputs.py` and `05_education_check.py` lists each file and its name. The download links are under Sources in the [main README](../README.md).

## Choices made in the data

- **Public green space** is 19 PAD-US land types, such as local, state, and national parks, forests, and wildlife refuges. Of those, 16 occur in Washington. The full list is in `01_prepare_parks.py`.
- **Incomes above $250,000** are reported by the Census as "250,000+". Those 15 tracts are entered as $250,000.
- **Income around green spaces** is not part of the main result. Among the 77 tracts that are at least 30% green space, those with nearby incomes above $75,000 average 25.2% lacking support (52 tracts), versus 25.8% for the rest (25 tracts). The difference is small and was not tested.

## Guide to `data/tracts.csv`

| Column | Meaning |
|---|---|
| `geoid`, `county_fips` | Census tract and county |
| `lack_support_pct` | Adults lacking social and emotional support (%) |
| `median_income` | Median household income |
| `population`, `land_km2` | Residents (from PLACES) and land area |
| `parkland_pct` | Public green space as a share of tract area |
| `within_mile_trail_pct` | Share of the tract within a mile of a green space with a mapped trail |
| `within_mile_trail_open_pct` | Same, counting only green spaces marked open to the public |
| `within_mile_pct` | Same, for any public green space |
| `park_income` | Median income around the tract's green spaces, weighted by area |
| `x_km`, `y_km` | Center of the tract |

Other files in `data/`:

- [`green_spaces.csv`](data/green_spaces.csv): all 5,698 green spaces, with type, size, access, and nearby income
- [`green_spaces_with_trail.geojson`](data/green_spaces_with_trail.geojson): the 241 with a mapped trail
- [`one_mile_zone.geojson`](data/one_mile_zone.geojson): the area within a mile of those 241
- [`tracts.geojson`](data/tracts.geojson): tract shapes with support, green space, and income

The map shapes are simplified.

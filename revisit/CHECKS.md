# The checks in full

The [main README](../README.md) gives the result. This page shows how I tested it.

## What counts as near green space

A tract counts as near if at least 30% of its land is within a mile of a **green space with a mapped trail**: a public green space where a trail segment in the U.S. Geological Survey (USGS) data starts or ends. The mapped trail stands in for a place people can go to walk.

I compared that with two other definitions. "High need" means at least 30% of adults lack support.

| Definition | Tracts that qualify | Adults lacking support: near vs. other | High-need tracts: near vs. other |
|---|---|---|---|
| **Within a mile of a green space with a mapped trail** (main) | 313 | 27.0% vs. 28.3% | 15% vs. 29% |
| At least 30% of the tract is itself green space | 77 | 25.4% vs. 28.2% | 5% vs. 27% |
| Within a mile of any public green space | 1,575 | 28.0% vs. 28.4% | 27% vs. 24% |

The third definition barely separates tracts, because about 9 in 10 tracts are near some park, however small. Requiring a mapped trail narrows it mostly to larger state and federal land.

## Is it income, or how rural a place is?

Tracts near these green spaces may differ in other ways, so I used linear regression to compare tracts with similar income and population density. Density matters because the greenest tracts are mostly rural.

| Gap in adults lacking support, in points | Near a green space with a mapped trail | At least 30% green space |
|---|---|---|
| No adjustment | -1.3 (-2.1 to -0.5) | -2.8 (-3.8 to -1.8) |
| Income | -1.5 (-2.4 to -0.7) | -3.2 (-4.3 to -2.2) |
| Income and density | -0.9 (-1.8 to -0.1) | -2.0 (-3.3 to -0.7) |
| **Income, density, and neighbors being alike** | **-0.4 (-0.8 to -0.1)** | **-0.7 (-1.3 to -0.1)** |

*Negative means fewer adults lack support near green space. 95% intervals in parentheses; 1,767 tracts with complete data. The first three rows allow for tracts in the same county being related (standard errors clustered by county).*

## Why neighbors matter

Ordinary regression assumes that whatever it cannot explain is unrelated from one tract to the next. Here it is not. Moran's I, which runs from about 0 (no spatial pattern) toward 1 (similar tracts sit together), is 0.60 for what the regression leaves unexplained.

A spatial error model fixes this by letting neighboring tracts share whatever the model cannot see, such as a local economy. Afterward almost no pattern is left (-0.04), and the gap falls to 0.4. The model assumes that this sharing is equally strong everywhere, and that each tract's neighbors are its 6 nearest. Using 4 to 15 neighbors gives about the same gap (0.5). Comparing tracts only within the same county does too (0.5, p = 0.03).

## Is it green space, or who lives there?

The Centers for Disease Control and Prevention (CDC) does not measure support in each tract. Its [PLACES model](https://www.cdc.gov/places/methodology/index.html) predicts it from some or all of residents' age, sex, race, and education, plus county poverty and county and state effects. Parks are not in the model. So I added the characteristics that may have produced the numbers:

| Gap near a green space with a mapped trail | Regression | Same county only | Spatial error model |
|---|---|---|---|
| Income and density | -0.9 (p = 0.03) | -0.5 (p = 0.03) | -0.4 (p = 0.01) |
| + education | -0.2 (p = 0.50) | 0.0 (p = 0.78) | -0.2 (p = 0.13) |
| + race | -0.8 (p = 0.03) | -0.4 (p = 0.10) | -0.4 (p = 0.01) |
| + education and race | -0.3 (p = 0.22) | -0.1 (p = 0.53) | -0.2 (p = 0.12) |

Education accounts for much of it; race alone does not. Compared with tracts of similar income and density, tracts near these green spaces have about 7 points more college graduates. What is left could be zero. This does not prove green space has no effect. It means these figures cannot show one, and CDC [advises caution](https://www.cdc.gov/places/faqs/using-data/index.html) with regressions like this for the same reason.

Answering the question would take support measured directly from residents, along with how often they actually use green space.

**The second definition gives a similar answer.** For tracts that are at least 30% green space, adding education cuts the spatial model's gap from 0.7 to 0.4 points, which could be zero (p = 0.12). With education and race, a plain regression still shows a gap of 0.8 (p = 0.02), but the spatial model does not (0.4, p = 0.07).

## Limits

- **The health figures are predictions.** The models also treat them as exact, so the intervals and p-values leave out CDC's own uncertainty.
- **The trail data miss most city parks.** They come only from federal agencies and Washington State Parks. Green Lake Park and Discovery Park in Seattle have no trail in them, and only 17 of the 241 green spaces are local parks or recreation areas.
- **Near is not the same as reachable.** A tract within a mile of a forest's edge may be far from a trail or an entrance.
- **Public access does not change the result.** Using only green spaces marked open to the public gives about the same gap (-0.4, p = 0.04).
- **The 30% cutoff is a judgment call.** The regression gap is 0.9 to 1.1 points at every cutoff from 10% to 50%. The spatial model is less steady: about 0.4 at 10% to 30%, but 0.3 at 40% and 0.2 at 50%, where it could be zero (p = 0.11 and 0.20).
- Education and race are from 2020-2024, while income is from 2019-2023.

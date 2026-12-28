"""Do Washington tracts near public green space have fewer adults lacking support?
Run from this folder: python 03_analysis.py     (needs pandas, statsmodels)
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm

d = pd.read_csv("data/tracts.csv")
HIGH_NEED = 30

definitions = {
    "within_mile_trail_pct": "At least 30% of the tract is within a mile of a green space with a mapped trail (main definition)",
    "parkland_pct": "Check: green space covers at least 30% of the tract",
    "within_mile_pct": "Check: at least 30% of the tract is within a mile of any green space",
}
for col, label in definitions.items():
    print("\n" + label)
    for name, g in d.groupby(d[col] >= 30):
        s = g.lack_support_pct
        print(f"  {'yes' if name else 'no ':3}  tracts = {len(g):5}  average lacking support = {s.mean():.1f}%"
              f"  high need = {(s >= HIGH_NEED).sum()} ({100 * (s >= HIGH_NEED).sum() / len(g):.0f}%)")

green = d[(d.parkland_pct >= 30) & d.park_income.notna()]
print("\nTracts that are at least 30% green space, by the income around their green spaces")
for name, g in green.groupby(green.park_income > 75000):
    print(f"  {'above $75,000' if name else '$75,000 or less':16} tracts = {len(g)}  average lacking support = {g.lack_support_pct.mean():.1f}%")

d["log_income"] = np.log(d.median_income)
d["log_density"] = np.log(d.population.clip(lower=1) / d.land_km2)
m = d.dropna(subset=["lack_support_pct", "log_income", "log_density"])


def fit(col, cutoff, controls):
    X = sm.add_constant(m[controls].assign(green=(m[col] >= cutoff).astype(float)))
    r = sm.OLS(m.lack_support_pct, X).fit(cov_type="cluster", cov_kwds={"groups": m.county_fips})
    lo, hi = r.conf_int().loc["green"]
    return f"gap = {r.params['green']:.1f} points  95% CI [{lo:.1f}, {hi:.1f}]  p = {r.pvalues['green']:.4f}"


print(f"\nLinear regression, n = {len(m)}, standard errors clustered by county")
for col in ("within_mile_trail_pct", "parkland_pct"):
    for controls in ([], ["log_income"], ["log_income", "log_density"]):
        print(f"  {col:26} controls: {', '.join(controls) or 'none':24} {fit(col, 30, controls)}")

print("\nDoes the 30% cutoff matter? Main definition, both controls")
for cutoff in (10, 20, 30, 40, 50):
    print(f"  at least {cutoff}%  green tracts = {(m.within_mile_trail_pct >= cutoff).sum():3}  {fit('within_mile_trail_pct', cutoff, ['log_income', 'log_density'])}")

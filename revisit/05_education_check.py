"""Add education and race to the models.

Needs two Census tables that are not included, because IPUMS NHGIS does not allow them to be reposted. Put them in data/raw/:
  nhgis0001_ds272_20245_tract.csv   IPUMS NHGIS, 2020-2024 ACS, table B03002 (race)
  nhgis0006_ds272_20245_tract.csv   IPUMS NHGIS, 2020-2024 ACS, table B15003 (education)
Usage: python 05_education_check.py [folder with the tables, default data/raw]
"""
import contextlib
import io
from pathlib import Path
import sys
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
warnings.filterwarnings("ignore")
from libpysal.weights import KNN
from spreg import ML_Error

RAW = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/raw")


def table(name):
    t = pd.read_csv(RAW / name, encoding="latin1", low_memory=False)
    t = t[t.STATE == "Washington"]
    return t.set_index(t.GISJOIN.str[1:3] + t.GISJOIN.str[4:7] + t.GISJOIN.str[8:14])


race, school = table("nhgis0001_ds272_20245_tract.csv"), table("nhgis0006_ds272_20245_tract.csv")
d = pd.read_csv("data/tracts.csv", dtype={"geoid": str, "county_fips": str})
d["log_income"] = np.log(d.median_income)
d["log_density"] = np.log(d.population.clip(lower=1) / d.land_km2)
d["bachelors"] = d.geoid.map(100 * school[[f"AUQ8E{i:03d}" for i in range(22, 26)]].sum(axis=1) / school.AUQ8E001)
for name, col in (("black", "AUPFE004"), ("asian", "AUPFE006"), ("hispanic", "AUPFE012")):
    d[name] = d.geoid.map(100 * race[col] / race.AUPFE001)
d = d.dropna(subset=["log_income", "log_density", "bachelors", "black"]).reset_index(drop=True)
y = d.lack_support_pct
w = KNN.from_array(d[["x_km", "y_km"]].values, k=6).symmetrize()
w.transform = "r"
counties = pd.get_dummies(d.county_fips, prefix="c", drop_first=True, dtype=float)

base = ["green", "log_income", "log_density"]
definitions = {"within_mile_trail_pct": "Near a green space with a mapped trail (main definition)",
               "parkland_pct": "Second definition: at least 30% green space"}
for column, title in definitions.items():
    print(f"=== {title} ===\n")
    d["green"] = (d[column] >= 30).astype(float)
    near = d.groupby("green").bachelors.mean()
    b = sm.OLS(d.bachelors, sm.add_constant(d[base])).fit(cov_type="cluster", cov_kwds={"groups": d.county_fips})
    print(f"Adults 25+ with a bachelor's degree or higher: {near[1]:.1f}% in these tracts, {near[0]:.1f}% elsewhere;"
          f" at similar income and density, {b.params['green']:+.1f} points in these tracts (p = {b.pvalues['green']:.4f})\n")
    print(f"{len(d)} tracts. Gap in adults lacking support, in points")
    for label, extra in (("Income and density (main version)", []), ("+ education", ["bachelors"]),
                         ("+ race", ["black", "asian", "hispanic"]), ("+ education and race", ["bachelors", "black", "asian", "hispanic"])):
        X = d[base + extra]
        cluster = dict(cov_type="cluster", cov_kwds={"groups": d.county_fips})
        ols = sm.OLS(y, sm.add_constant(X)).fit(**cluster)
        fe = sm.OLS(y, sm.add_constant(X.join(counties))).fit(**cluster)
        with contextlib.redirect_stdout(io.StringIO()):
            s = ML_Error(y.values, X.values, w=w, method="ord")
        b, se = s.betas[1][0], s.std_err[1]
        print(f"\n{label}")
        print(f"  Linear regression       gap = {ols.params['green']:.2f}  p = {ols.pvalues['green']:.3f}  R2 = {ols.rsquared:.2f}")
        print(f"  Within the same county  gap = {fe.params['green']:.2f}  p = {fe.pvalues['green']:.3f}")
        print(f"  Spatial error model     gap = {b:.2f}  95% CI [{b - 1.96 * se:.2f}, {b + 1.96 * se:.2f}]  p = {s.z_stat[1][1]:.3f}")
    print()

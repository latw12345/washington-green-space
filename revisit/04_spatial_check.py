"""Does the gap survive once we account for neighboring tracts being alike?
Run from this folder: python 04_spatial_check.py     (needs pandas, statsmodels, libpysal, esda, spreg)
"""
import contextlib
import io
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
warnings.filterwarnings("ignore")
from esda import Moran
from libpysal.weights import KNN
from spreg import ML_Error

d = pd.read_csv("data/tracts.csv")
d["log_income"] = np.log(d.median_income)
d["log_density"] = np.log(d.population.clip(lower=1) / d.land_km2)
d = d.dropna(subset=["lack_support_pct", "log_income", "log_density"]).reset_index(drop=True)
y = d.lack_support_pct

w = KNN.from_array(d[["x_km", "y_km"]].values, k=6).symmetrize()
w.transform = "r"
print(f"{len(d)} tracts. Moran's I of the share lacking support: {Moran(y, w, permutations=0).I:.2f}")

for col, label in (("within_mile_trail_pct", "Near a green space with a mapped trail"), ("parkland_pct", "Check: at least 30% green space")):
    X = d[["log_income", "log_density"]].assign(green=(d[col] >= 30).astype(float))
    ols = sm.OLS(y, sm.add_constant(X)).fit(cov_type="cluster", cov_kwds={"groups": d.county_fips})
    print(f"\n{label}")
    print(f"  Linear regression       gap = {ols.params['green']:.2f}  p = {ols.pvalues['green']:.4f}"
          f"  Moran's I of what the model leaves unexplained = {Moran(ols.resid, w, permutations=0).I:.2f}")

    counties = pd.get_dummies(d.county_fips, prefix="c", drop_first=True, dtype=float)
    fe = sm.OLS(y, sm.add_constant(X.join(counties))).fit(cov_type="cluster", cov_kwds={"groups": d.county_fips})
    print(f"  Within the same county  gap = {fe.params['green']:.2f}  p = {fe.pvalues['green']:.4f}")

    with contextlib.redirect_stdout(io.StringIO()):
        s = ML_Error(y.values, X.values, w=w, method="ord", name_x=list(X))
    b, se, p = s.betas[3][0], s.std_err[3], s.z_stat[3][1]
    left = Moran(s.e_filtered.flatten(), w, permutations=0).I
    print(f"  Spatial error model     gap = {b:.2f}  95% CI [{b - 1.96 * se:.2f}, {b + 1.96 * se:.2f}]  p = {p:.4f}"
          f"  (spatial parameter {s.lam:.2f}; Moran's I left = {left:.2f})")

def gap(col="within_mile_trail_pct", cutoff=30, neighbors=6):
    wk = KNN.from_array(d[["x_km", "y_km"]].values, k=neighbors).symmetrize()
    wk.transform = "r"
    X = d[["log_income", "log_density"]].assign(green=(d[col] >= cutoff).astype(float))
    with contextlib.redirect_stdout(io.StringIO()):
        s = ML_Error(y.values, X.values, w=wk, method="ord")
    return f"gap = {s.betas[3][0]:.2f}  p = {s.z_stat[3][1]:.4f}"


print("\nSpatial error model with other choices (main version: 30% cutoff, 6 neighbors)")
for k in (4, 5, 8, 10, 15):
    print(f"  {k:2} nearest neighbors   {gap(neighbors=k)}")
for c in (10, 20, 40, 50):
    print(f"  {c}% cutoff            {gap(cutoff=c)}")
print(f"  only green spaces marked open to the public   {gap('within_mile_trail_open_pct')}")

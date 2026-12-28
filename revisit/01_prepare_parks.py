"""Filter PAD-US to public green space and estimate the typical income around each one.

Inputs, written to data/raw/ by 00_prepare_inputs.py (not included because of size):
  tracts.gpkg      2024 census tracts with MED_INC (median household income)
  padus.gpkg       PAD-US 4.1 for Washington
  trail_ends.gpkg  the two ends of every trail segment mapped by USGS
Usage: python 01_prepare_parks.py
Writes data/raw/parks.gpkg (used by 02_measure_access.py), data/green_spaces.csv and
data/green_spaces_with_trail.geojson
"""
import geopandas as gpd

KEEP = {
    "LP": "Local Park", "LREC": "Local Recreation Area", "LCA": "Local Conservation Area",
    "SP": "State Park", "SREC": "State Recreation Area", "SHCA": "State Historic or Cultural Area",
    "NP": "National Park", "NM": "National Monument", "NRA": "National Recreation Area",
    "NWR": "National Wildlife Refuge", "NT": "National Scenic or Historic Trail", "NF": "National Forest",
    "NG": "National Grassland", "NLS": "National Lakeshore or Seashore", "PUB": "National Public Lands",
    "WSR": "Wild and Scenic River", "ACC": "Access Area", "MPA": "Marine Protected Area",
    "HCA": "Historic or Cultural Area",
}

tracts = gpd.read_file("data/raw/tracts.gpkg")[["GEOID", "MED_INC", "geometry"]]
parks = gpd.read_file("data/raw/padus.gpkg")
if parks.crs != tracts.crs:
    parks = parks.to_crs(tracts.crs)
ends = gpd.read_file("data/raw/trail_ends.gpkg").to_crs(tracts.crs)
parks = parks.loc[parks.Des_Tp.isin(KEEP), ["OBJECTID", "Des_Tp", "Loc_Nm", "Pub_Access", "geometry"]]
tracts["geometry"], parks["geometry"] = tracts.make_valid(), parks.make_valid()

pieces = gpd.overlay(parks[["OBJECTID", "geometry"]], tracts, keep_geom_type=True)
pieces["area"] = pieces.area
known = pieces.dropna(subset=["MED_INC"])
income = (known.area * known.MED_INC).groupby(known.OBJECTID).sum() / known.area.groupby(known.OBJECTID).sum()

parks = parks.drop(columns="geometry").merge(pieces[["OBJECTID", "geometry"]].dissolve("OBJECTID"), on="OBJECTID")
parks = gpd.GeoDataFrame(parks, crs=tracts.crs)
parks["type"] = parks.Des_Tp.map(KEEP)
parks["nearby_income"] = parks.OBJECTID.map(income).round()
parks["area_km2"] = (parks.area / 1e6).round(4)
hit = gpd.sjoin(parks, ends[["geometry"]], predicate="intersects").index.unique()
parks["has_trail"] = parks.index.isin(hit)
parks = parks.rename(columns={"OBJECTID": "padus_id", "Loc_Nm": "name"})
parks["access"] = parks.Pub_Access.map({"OA": "Open", "RA": "Restricted", "UK": "Unknown", "XA": "Closed"})
parks = parks.drop(columns=["Des_Tp", "Pub_Access"])
parks.to_file("data/raw/parks.gpkg")

columns = ["padus_id", "name", "type", "area_km2", "access", "nearby_income", "has_trail"]
parks[columns].to_csv("data/green_spaces.csv", index=False)
small = parks.loc[parks.has_trail, columns[:-1] + ["geometry"]].copy()
small["geometry"] = small.simplify(90).make_valid()
small.to_crs(4326).to_file("data/green_spaces_with_trail.geojson", driver="GeoJSON", COORDINATE_PRECISION=4)
print(len(parks), "green spaces,", int(parks.has_trail.sum()), "with a mapped trail")

"""Measure public green space in each Washington census tract and build data/tracts.csv.

Inputs, in data/raw/ (not included because of size):
  tracts.gpkg  from 00_prepare_inputs.py
  parks.gpkg   from 01_prepare_parks.py
Usage: python 02_measure_access.py     (takes about 5 minutes)
Also writes the map layers data/one_mile_zone.geojson and data/tracts.geojson
"""
import geopandas as gpd
import shapely

MILE = 1609.344
tracts = gpd.read_file("data/raw/tracts.gpkg")
parks = gpd.read_file("data/raw/parks.gpkg").to_crs(tracts.crs)
tracts["geometry"] = tracts.make_valid()
parks["geometry"] = parks.make_valid()

with_trail = parks[parks.has_trail.astype(bool)]


def merge(layer):
    return shapely.union_all(layer.geometry.values)


def share(shape):
    return 100 * shapely.area(shapely.intersection(tracts.geometry.values, shape)) / tracts.area


tracts["parkland_pct"] = share(merge(parks))
zone = shapely.buffer(merge(with_trail), MILE)
tracts["within_mile_trail_pct"] = share(zone)
tracts["within_mile_trail_open_pct"] = share(shapely.buffer(merge(with_trail[with_trail.access == "Open"]), MILE))
tracts["within_mile_pct"] = share(shapely.buffer(merge(parks), MILE))

parts = gpd.overlay(tracts[["GEOID", "geometry"]], parks[["nearby_income", "geometry"]].dropna(), keep_geom_type=True)
parts["area"] = parts.area
total = parts.groupby("GEOID")["area"].sum()
tracts["park_income"] = tracts.GEOID.map((parts.area * parts.nearby_income).groupby(parts.GEOID).sum() / total).round()

tracts["x_km"], tracts["y_km"] = tracts.centroid.x / 1000, tracts.centroid.y / 1000
tracts["land_km2"] = tracts.ALAND / 1e6
tracts = tracts.dropna(subset=["ESP"]).rename(columns={
    "GEOID": "geoid", "COUNTYFP": "county_fips", "ESP": "lack_support_pct", "MED_INC": "median_income", "POP": "population"})
columns = ["geoid", "county_fips", "lack_support_pct", "median_income", "population", "land_km2", "parkland_pct",
           "within_mile_trail_pct", "within_mile_trail_open_pct", "within_mile_pct", "park_income", "x_km", "y_km"]
tracts[columns].round(4).to_csv("data/tracts.csv", index=False)

land = shapely.union_all(tracts.geometry.values)
shape = shapely.make_valid(shapely.simplify(shapely.intersection(zone, land), 150))
gpd.GeoDataFrame({"name": ["Within 1 mile of a green space with a mapped trail"], "fill": ["#7fbf7b"]}, geometry=[shape], crs=tracts.crs
                 ).to_crs(4326).to_file("data/one_mile_zone.geojson", driver="GeoJSON", COORDINATE_PRECISION=4)
layer = tracts[["geoid", "lack_support_pct", "parkland_pct", "median_income", "within_mile_trail_pct", "geometry"]].copy()
layer["geometry"] = layer.simplify(60).make_valid()
layer.round(1).to_crs(4326).to_file("data/tracts.geojson", driver="GeoJSON", COORDINATE_PRECISION=4)
print(len(with_trail), "green spaces have a mapped trail;", len(tracts), "tracts written")

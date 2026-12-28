"""Turn the raw downloads into the three map layers that 01 and 02 use.

Raw files, all in data/raw/ (see README for where to download them):
  cb_2024_53_tract_500k.shp (and companion files)   Census Bureau, 2024 Washington tract boundaries
  places_tracts_2024.csv                            CDC PLACES, census tract data, GIS-friendly format, 2024 release
  ACSDT5Y2023.B19013-Data.csv                       Census Bureau, 2019-2023 ACS, median household income
  PADUS4_1_StateWA.gdb                              USGS PAD-US 4.1, Washington
  TRAN_Washington_State_GDB.gdb                     USGS National Transportation Dataset, Washington
Usage: python 00_prepare_inputs.py [folder with the raw files, default data/raw]
Writes tracts.gpkg, padus.gpkg and trail_ends.gpkg to data/raw/
"""
from pathlib import Path
import sys
import geopandas as gpd
import pandas as pd
import shapely

RAW = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/raw")
OUT = Path("data/raw")
OUT.mkdir(parents=True, exist_ok=True)
CRS = "ESRI:102039"

tracts = gpd.read_file(RAW / "cb_2024_53_tract_500k.shp").to_crs(CRS)
health = pd.read_csv(RAW / "places_tracts_2024.csv", dtype={"TractFIPS": str}, thousands=",").set_index("TractFIPS")
income = pd.read_csv(RAW / "ACSDT5Y2023.B19013-Data.csv", dtype=str).iloc[1:]
income.index = income.GEO_ID.str[-11:]
income = pd.to_numeric(income.B19013_001E.replace("250,000+", "250000"), errors="coerce")
tracts["ESP"] = tracts.GEOID.map(health.EMOTIONSPT_CrudePrev)
tracts["POP"] = tracts.GEOID.map(health.TotalPopulation)
tracts["MED_INC"] = tracts.GEOID.map(income)
tracts[["GEOID", "COUNTYFP", "ALAND", "ESP", "POP", "MED_INC", "geometry"]].to_file(OUT / "tracts.gpkg")

padus = gpd.read_file(RAW / "PADUS4_1_StateWA.gdb", layer="PADUS4_1Comb_DOD_Trib_NGP_Fee_Desig_Ease_State_WA", fid_as_index=True)
padus["OBJECTID"] = padus.index
padus[["OBJECTID", "Des_Tp", "Loc_Nm", "Pub_Access", "geometry"]].reset_index(drop=True).to_file(OUT / "padus.gpkg")

trails = gpd.read_file(RAW / "TRAN_Washington_State_GDB.gdb", layer="Trans_TrailSegment").to_crs(CRS)
ends = []
for line in shapely.force_2d(trails.geometry.values):
    parts = shapely.get_parts(line)
    ends += [shapely.get_point(parts[0], 0), shapely.get_point(parts[-1], -1)]
gpd.GeoDataFrame(geometry=ends, crs=CRS).to_file(OUT / "trail_ends.gpkg")
print(len(tracts), "tracts,", len(padus), "PAD-US areas,", len(trails), "trail segments")

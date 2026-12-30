import pandas as pd

FIRST, LAST = 1910, 2018                                                       
d = pd.read_csv("freeze-thaw.csv", low_memory=False)
w = pd.read_csv("water-bodies.csv")

d = d[~d.lake_code.isin(w[w.related_to.notna()].lake_code)]                    
d = d[d.lake_code != "EK28"]                                                 
d = d[(d.type == "lake") & d.winter_start.between(FIRST, LAST)]                
start = pd.to_datetime(d.winter_start.astype(str) + "-10-01")                  
d["freeze_day"] = (pd.to_datetime(d.ice_on, errors="coerce") - start).dt.days
d["thaw_day"] = (pd.to_datetime(d.ice_off, errors="coerce") - start).dt.days
d["ice_free"] = d.froze.eq("no")
d.loc[d.ice_free, ["freeze_day", "thaw_day", "ice_days"]] = [None, None, 0]
d = d[d.ice_free | (d.freeze_day.notna() & d.thaw_day.notna())]                
print("repeated winters:", d.duplicated(["lake_code", "winter_start"]).sum())
d = d.drop_duplicates(["lake_code", "winter_start"])
known = d.groupby("lake_code").winter_start.agg(["size", "max"])
good = known.index[(known["size"] >= 0.8 * (LAST - FIRST + 1)) & (known["max"] >= 2012)]   
d = d[d.lake_code.isin(good)].merge(w[["lake_code", "mean_depth_m", "surface_area_km2"]], on="lake_code", how="left")
d["name"] = d.name.str.title().str.replace(r" \(\d+\)", "", regex=True)
d["name"] = d.name.replace({"George": "Lake George", "Mirror": "Mirror Lake", "Otsego": "Otsego Lake", "Green": "Green Lake", "Detroit": "Detroit Lake", "Cazenovia": "Cazenovia Lake"})
d[["lake_code", "name", "country", "latitude", "longitude", "mean_depth_m", "surface_area_km2", "winter_start", "freeze_day", "thaw_day", "ice_days", "ice_free"]].sort_values(["lake_code", "winter_start"]).to_csv("lake_ice.csv", index=False)
print(len(d), "winters,", d.lake_code.nunique(), "lakes")

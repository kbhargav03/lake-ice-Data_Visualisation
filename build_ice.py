import json
import pandas as pd

WINTERS = list(range(1910, 2019))            
BASE = range(1950, 1980)                     
COUNTRIES = ["Finland", "Sweden", "Russia", "United States"]

df = pd.read_csv("lake_ice.csv")
assert not df.duplicated(["lake_code", "winter_start"]).any()

def clean(v):
    return None if pd.isna(v) else round(float(v), 1)

lakes = []
for code, d in df.groupby("lake_code"):
    d, first = d.set_index("winter_start"), d.iloc[0]
    old = d[d.index.isin(BASE)]
    lakes.append({"name": first["name"], "country": COUNTRIES.index(first.country), "lat": clean(first.latitude), "depth": clean(first.mean_depth_m),
                  "base": [clean(old.freeze_day.mean()), clean(old.thaw_day.mean()), clean(old.ice_days.mean())],
                  
                  "w": [None if y not in d.index else 0 if d.ice_free[y] else
                        [int(d.freeze_day[y]), int(d.thaw_day[y]), int(d.ice_days[y] if pd.notna(d.ice_days[y]) else d.thaw_day[y] - d.freeze_day[y])] for y in WINTERS]})
lakes.sort(key=lambda k: (k["country"], -k["base"][2]))

page = open("template.html", encoding="utf8").read()
page = page.replace("/*DATA*/", json.dumps({"winters": WINTERS, "countries": COUNTRIES, "lakes": lakes, "rows": len(df)}, ensure_ascii=False).replace("</", "<\\/"))
open("index.html", "w", encoding="utf8").write(page)
print("Saved index.html with", len(lakes), "lakes and", len(df), "winters")

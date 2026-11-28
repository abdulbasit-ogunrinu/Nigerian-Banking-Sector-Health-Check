import requests, pandas as pd, time
url = "https://data360api.worldbank.org/data360/data"
rows=[]
for skip in range(0, 7000, 1000):
    params={"DATABASE_ID":"IMF_FSIC","REF_AREA":"NGA","top":"1000","skip":str(skip)}
    r=requests.get(url,params=params,timeout=90); d=r.json()
    v=d.get("value",[])
    rows+=v
    print(skip, len(v))
    if len(v)<1000: break
df=pd.DataFrame(rows).drop_duplicates()
df.to_csv("data/raw/imf_fsi_nigeria_raw.csv",index=False)
print("rows",len(df))
for ind,g in df.groupby("INDICATOR"):
    print(ind, "|", g["UNIT_MEASURE"].iloc[0], "|", g["FREQ"].unique(), "|", g["TIME_PERIOD"].min(), g["TIME_PERIOD"].max(), len(g))

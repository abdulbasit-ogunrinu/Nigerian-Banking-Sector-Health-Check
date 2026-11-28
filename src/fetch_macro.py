import requests, pandas as pd
inds={"NY.GDP.MKTP.CN":"gdp_current_naira","FP.CPI.TOTL.ZG":"inflation_pct","NY.GDP.MKTP.KD.ZG":"real_gdp_growth_pct","PA.NUS.FCRF":"official_exrate_ngn_usd"}
frames=[]
for code,name in inds.items():
    u=f"https://api.worldbank.org/v2/country/NGA/indicator/{code}?format=json&per_page=100"
    r=requests.get(u,timeout=60); d=r.json()[1]
    t=pd.DataFrame([{"year":int(x["date"]),"indicator":name,"value":x["value"]} for x in d if x["value"] is not None])
    frames.append(t)
df=pd.concat(frames)
df=df.pivot(index="year",columns="indicator",values="value").sort_index()
df.to_csv("data/raw/worldbank_macro_nigeria.csv")
print(df.loc[2014:].round(2).to_string())

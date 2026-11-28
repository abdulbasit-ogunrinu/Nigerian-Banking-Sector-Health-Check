import requests, json, pandas as pd
url="https://www.cbn.gov.ng/api/GetAllMoneyAndCreditStats"
r=requests.get(url,timeout=120)
print(r.status_code, len(r.content))
d=r.json()
print(type(d), len(d))
print(json.dumps(d[0], indent=1)[:1200])
df=pd.DataFrame(d)
print(df.shape)
print(df.columns.tolist())
df.to_csv("data/raw/cbn_money_credit_raw.csv",index=False)
print(df.tail(3).to_string()[:2000])

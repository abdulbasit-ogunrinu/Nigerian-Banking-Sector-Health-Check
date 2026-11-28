# Data sources and definitions

**Project:** Nigerian banking-sector health check, 2015–2026
**Compiled:** 27 November 2026
**Coverage:** 2015-01 to 2026-09 (monthly/quarterly); 2015–2025 (annual)

All raw files in this folder are downloaded snapshots. Nothing here is hand-edited except
the NPL history and the policy-rate table, which are transcribed in `src/config.py` and
documented below.

---

## 1. Monetary policy rate and cash reserve ratio

| Item | Detail |
|---|---|
| Source | Central Bank of Nigeria, Monetary Policy Committee decisions |
| URL | https://www.cbn.gov.ng/MonetaryPolicy/decisions.html |
| Frequency | Event dates, expanded to a month-end series |
| Coverage | January 2015 – November 2026 |
| File | transcribed in `src/config.py` (`POLICY_EVENTS`) |

**Definition.** The MPR is the CBN's policy anchor. The CRR shown is the single/harmonised
CRR for deposit money banks. Before May 2015 the CBN operated a split CRR (20% on private
deposits, 75% on public deposits); the table uses 20% for January–April 2015.

**Transcription rules.** A value takes effect in the month of the MPC meeting and is held
until the next change. The monthly panel is built with a backward merge on month-start
dates, so a decision taken in late February applies to February.

**Latest observations.** MPR 27.50% (Nov 2024 peak) → 27.00% (Sep 2025) → 26.50%
(Feb 2026) → 23.00% (Sep 2026), held in November 2026. CRR 45% (Feb 2024) → 50%
(Sep 2024) → 45% (Sep 2025).

---

## 2. Capital adequacy and liquidity (quarterly)

| Item | Detail |
|---|---|
| Source | IMF Financial Soundness Indicators (FSI), Nigeria, via the World Bank Data360 API |
| API | https://data360api.worldbank.org/data360/data?DATABASE_ID=IMF_FSIC&REF_AREA=NGA |
| File | `imf_fsi_nigeria_raw.csv` (6,411 observations, all indicators) |
| Frequency | Quarterly |
| Coverage | 2015-Q1 – 2026-Q2 |

Series used:

| Code | Meaning |
|---|---|
| `IMF_FSIC_FSI688_CFSI` | Regulatory capital to risk-weighted assets (CAR) |
| `IMF_FSIC_FSI626_CFSI` | Tier-1 capital to risk-weighted assets |
| `IMF_FSIC_FSI283_LIQATTA` | Liquid assets to total assets |
| `IMF_FSIC_FSI765_CFSI` | Liquid assets to short-term liabilities |

**Why the IMF FSI series.** The values reconcile exactly with the CBN Financial Stability
Reports — e.g. CAR 15.25% and liquid assets/short-term liabilities 47.08% at December 2024
match the CBN FSR charts. The FSI series is therefore used as the quarterly backbone, with
CBN FSR figures used to extend and cross-check.

**Liquidity definition caveat.** The FSI measure (liquid assets ÷ short-term liabilities)
is *stricter* than the CBN's statutory liquidity ratio (which allows a broader set of
liquid assets against a defined liability base). All observations exceed the 30% statutory
minimum under either definition, so the "above minimum" conclusion is robust; the *level*
should not be read as the CBN's published liquidity ratio.

---

## 3. Non-performing loans

| Item | Detail |
|---|---|
| Source (2015–2024) | World Bank / IMF FSI series for Nigeria (CBN-derived), annual |
| Source (2025) | CBN Financial Stability Report, December 2025 |
| Source (2026-Q1) | CBN Economic Report, First Quarter 2026 |
| File | transcribed in `src/config.py` (`NPL_ANNUAL`, `NPL_POINTS`) |

**Why not the FSI `AQ1_CFSI` series?** That series is internally inconsistent for Nigeria
(values range from 58% to 137%), so it was rejected. The World Bank annual NPL series and
the CBN FSR semi-annual values are mutually consistent (e.g. 4.87% at December 2024 in
both) and are used instead.

Semi-annual/quarterly observations: 4.95% (Jun 2022), 4.21% (Dec 2022), 4.14% (Jun 2023),
4.34% (Dec 2023), 4.12% (Jun 2024), 4.87% (Dec 2024), 5.76% (Jun 2025), 8.12% (Dec 2025),
9.94% (Mar 2026).

**Benchmark.** The CBN prudential benchmark is 5% of gross loans.

---

## 4. Credit to the private sector (monthly)

| Item | Detail |
|---|---|
| Source | CBN Money and Credit Statistics API |
| URL | https://www.cbn.gov.ng/api/GetAllMoneyAndCreditStats |
| File | `cbn_money_credit_raw.csv` (437 monthly rows, 1960 – Sep 2026) |
| Units | ₦ million in the raw file; converted to ₦ trillion in the panel |

Fields used: `creditToPrivateSector`, `creditToGovernment`, `moneySupply_M2`.

**Series break, January–March 2026.** Credit to the private sector jumps from ₦75.8trn
(Dec 2025) to ₦93.7trn (Jan 2026) and ₦94.6trn (Feb 2026), while M2 is broadly flat;
March 2026 is missing; April 2026 is ₦80.7trn. This is treated as a reporting break, not
an economic event. January and February 2026 are flagged (`cps_break_flag`) and excluded
from growth calculations; the stock chart bridges the gap with a dashed line.

**Growth calculation.** Nominal YoY = 12-month change in the stock. Real YoY deflates
nominal growth by annual headline CPI:
`(1 + nominal/100) / (1 + inflation/100) - 1`.

**Revaluation caveat.** Part of the 2023–2024 nominal surge reflects the naira's
depreciation revaluing foreign-currency-denominated loans, not new lending. This is why
real credit growth and the credit/GDP ratio are given equal weight in the analysis.

**Definition caveat.** `creditToGovernment` is *net credit to government* in the monetary
survey. It is not identical to banks' holdings of FGN securities, so the
government/private credit ratio is used as a directional indicator, not a precise
crowding-out measure.

---

## 5. Macroeconomic context (annual)

| Item | Detail |
|---|---|
| Source | World Bank World Development Indicators, Nigeria |
| API | https://api.worldbank.org/v2/country/NGA/indicator/{code} |
| File | `worldbank_macro_nigeria.csv` |

| Code | Meaning |
|---|---|
| `NY.GDP.MKTP.CN` | GDP, current ₦ |
| `FP.CPI.TOTL.ZG` | Headline CPI inflation, annual % |
| `NY.GDP.MKTP.KD.ZG` | Real GDP growth, annual % |
| `PA.NUS.FCRF` | Official exchange rate, ₦ per US$ |

**GDP rebasing caveat.** Nigeria's GDP series is spliced at 2019 (new base year), so
credit/GDP is only comparable within the post-2019 segment. The annual panel flags
2015–2018 with `gdp_series_break = True`.

---

## 6. CBN Financial Stability Reports and Economic Report

| File | Use |
|---|---|
| `cbn_fsr_dec2024.pdf` / `.txt` | 2022–2024 FSI values, NPL path, policy context |
| `cbn_fsr_jun2025.pdf` / `.txt` | Mid-2025 NPL, CAR, liquidity |
| `cbn_fsr_dec2025.pdf` / `.txt` | Dec 2025 FSI appendix (CAR 12.35%, Tier-1 10.40%, liquid assets/total assets 26.06%, liquid assets/ST liabilities 61.10%, NPL 8.12%, NPL net of provisions/capital 17.72%) |
| `cbn_q1_2026_economic_report.pdf` / `.txt` | Q1 2026 NPL 9.94%, liquidity ratio 67.32%, CAR commentary |

Text was extracted with `src/pdf_to_text.py` (pypdf) so the figures could be quoted with
page references in the report.

---

## 7. Known limitations

1. **Mixed frequencies.** CAR and liquidity are quarterly; NPL is annual/semi-annual; credit
   and policy rates are monthly. The quarterly panel carries NPL only in quarters where the
   CBN reports it, and leaves other quarters blank rather than interpolating.
2. **NPL coverage.** No consistent quarterly NPL series exists for 2015–2024, so
   quarter-on-quarter NPL comparisons are only made where an official observation exists.
3. **Industry vs bank-level data.** All ratios are industry aggregates. No individual-bank
   comparison is made, and the analysis does not name banks.
4. **Definitional differences.** The IMF FSI liquidity measure differs from the CBN
   statutory liquidity ratio; both are reported where available.
5. **2026 is partial.** Quarterly FSI data run to 2026-Q2 and monthly credit data to
   September 2026. Statements about 2026 are provisional.
6. **Correlation is not causation.** Policy timing is compared with indicator movements,
   but no causal claim is made; the event windows are descriptive.

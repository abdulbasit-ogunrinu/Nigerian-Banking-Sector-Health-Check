# Nigerian Banking Sector Health Check, 2015–2026

**Question.** Is Nigeria's banking sector becoming more resilient, or are tighter monetary conditions, rising credit risks and changing economic conditions exposing weaknesses beneath the surface?

**Answer.** Both, but not equally. Capital and liquidity are above regulatory minimums and near decade highs, yet asset quality has deteriorated sharply, real private-sector credit has contracted, and banks are increasingly funded by and lending to the sovereign. **More resilient on paper, more fragile underneath.**

**Coverage:** FSI to 2026 Q2 · monthly credit and policy to Sep 2026 · annual data to 2025 · compiled 27 Nov 2026.

[Live dashboard](https://abdulbasit-ogunrinu.github.io/Nigerian-Banking-Sector-Health-Check/) · [Open local dashboard](outputs/dashboard.html) · [Full analytical report](outputs/report.md) · [Sources and definitions](data/raw/sources.md)

---

## At a glance

| Indicator | Latest | Reference | Status | Read |
|---|---:|---:|---|---|
| Capital adequacy ratio | 13.15% (2026 Q2) | 10% national / 15% international | Pass, but below 15% | Down from 15.25% in 2024; 2025 trough was 12.35% |
| Tier-1 CAR | 11.53% (2026 Q2) | 10% minimum | Pass, narrow | 10.40% in 2025 was barely above the floor |
| Liquidity: liquid assets ÷ short-term liabilities | 65.43% (2026 Q2) | 30% minimum | Pass | Strong, but partly held in government paper |
| NPL ratio | 9.94% (2026 Q1) | 5% benchmark | **Breach** | Up from 4.87% (Dec 2024) and 8.12% (Dec 2025) |
| NPLs net of provisions ÷ capital | 17.72% (Dec 2025) | No formal limit | Watch | Up from 4.91% (Dec 2024); losses are reaching capital |
| MPR | 23.00% (Sep 2026) | Peak 27.50% (Nov 2024) | Easing | 1,100bp tightening cycle, then 450bp of cuts |
| CRR | 45% (Sep 2025–) | Peak 50% (Sep 2024) | Easing | Still historically high |
| Credit to private sector | ₦83.93trn (Sep 2026) | — | Watch | Real growth was −21.0% in 2025 |
| Net credit to government | ₦39.4trn (Sep 2026) | — | Watch | About 32% of total credit to the economy |
| Composite health index | 48.5 / 100 (2025) | 55.5 in 2024 | Fragile | Illustrative, not a regulatory score |

**Bottom line:** the tightening cycle did not break the banks. It changed them — safer as balance sheets, less useful as intermediaries, and more tightly linked to the fiscal position.

---

## Charts

### 1. Capital, liquidity and asset quality

![Capital, liquidity and asset quality](outputs/figures/01_ratio_dashboard.png)

Capital and liquidity remain comfortably above minimums. The break is asset quality: NPLs moved from 4.87% in Dec 2024 to 9.94% in Q1 2026, roughly twice the CBN benchmark.

### 2. Monetary and regulatory policy

![Monetary and regulatory policy timeline](outputs/figures/02_policy_timeline.png)

The MPR rose 1,100bp from Nov 2022 to Nov 2024 and the CRR peaked at 50%. Easing began in Sep 2025 and accelerated in 2026, but the lagged squeeze on borrowers coincides with the 2025–26 NPL jump.

### 3. Indicator heatmap

![Indicator heatmap](outputs/figures/03_indicator_heatmap.png)

Post-2023 liquidity is strongly supportive; capital is adequate; NPLs and real credit growth are the clear stress points. Values are direction-adjusted z-scores; cell labels are underlying levels.

### 4. Private-sector credit

![Private-sector credit analysis](outputs/figures/04_credit_analysis.png)

The 2022–24 credit boom was largely nominal. Real credit fell 6.4% in 2024 and 21.0% in 2025, while government credit rose to ₦39.4trn by Sep 2026.

### 5. Before and after 2023

![Before and after 2023](outputs/figures/05_period_comparison.png)

Versus the 2015–22 average, 2025–26 liquidity is about 19pp higher and real credit growth about 15pp weaker. The system is better funded and less engaged in private lending.

### 6. Buffer–risk map

![Buffer–risk map](outputs/figures/06_risk_map.png)

2024 sat in the high-capital / low-NPL quadrant. 2025 moved left and up — toward the 2017 risk zone — with NPLs above 5% and CAR below the 15% international-bank threshold.

### 7. Composite health index

![Composite health index](outputs/figures/07_composite_index.png)

The equal-weighted, direction-adjusted index puts 2025 at 48.5 (Fragile), down from 55.5 in 2024 and back to the 2015–22 average. It is a communication device, not a regulatory score.

---

## What was measured

| Dimension | Measure | Frequency | Source |
|---|---|---|---|
| Capital | CAR; Tier-1 CAR | Quarterly | IMF FSI via World Bank Data360 |
| Liquidity | Liquid assets ÷ short-term liabilities; ÷ total assets | Quarterly | IMF FSI; CBN FSR |
| Asset quality | NPL ÷ gross loans; NPL net of provisions ÷ capital | Annual / semi-annual | World Bank; CBN FSR |
| Policy | MPR; CRR | Monthly event series | CBN MPC decisions |
| Credit | Private-sector credit; net credit to government | Monthly | CBN Money & Credit Statistics |
| Context | GDP, CPI inflation, real growth, exchange rate | Annual | World Bank WDI |

**Rules applied:** CAR, the statutory liquidity ratio and the CRR are kept distinct. Credit growth is derived. All ratios are industry aggregates; no bank is named. Thresholds are CBN's: CAR 10% / 15%, liquidity 30%, NPL 5%. Policy timing is descriptive, not causal.

**Data decisions that matter**

- **2026 credit break:** private-sector credit jumps from ₦75.8trn (Dec 2025) to ₦93.7trn (Jan 2026), March is missing, and April is ₦80.7trn. Jan–Feb are excluded from growth calculations; the stock chart bridges the gap.
- **FX revaluation:** part of the 2023–24 nominal credit and capital surge reflects naira depreciation revaluing foreign-currency loans. Real, CPI-deflated credit growth is therefore reported alongside nominal growth.
- **Liquidity definition:** the FSI measure used here is stricter than the CBN statutory ratio. The "above minimum" conclusion holds under either definition.
- **GDP rebasing:** the 2019 splice means credit/GDP is comparable only within the post-2019 segment.

---

## What to watch

1. **NPL formation in 2026:** a move above 10% with provisions lagging would turn a capital problem into a solvency problem for weaker banks.
2. **Recapitalisation quality:** genuine equity, not revaluation gains or deferred-tax assets.
3. **Credit after the cuts:** positive real credit growth would show transmission is working; another contraction year would confirm crowding out.
4. **Sovereign exposure:** the government/private credit ratio and FGN holdings are now a first-order risk channel.
5. **FX stability:** renewed depreciation would hit capital and NPLs together, as in 2016–17.

---

## Outputs

| Path | Contents |
|---|---|
| `outputs/dashboard.html` | Self-contained HTML dashboard; all charts embedded as base64 |
| `index.html` | GitHub Pages entry point; regenerated with the dashboard |
| `outputs/report.md` | Full analytical write-up with tables and detailed interpretation |
| `outputs/figures/*.png` | Seven Matplotlib charts shown above |
| `outputs/tables/*.csv`, `key_facts.json` | Scorecard, period comparison, correlations, event windows, heatmap data, composite index |
| `data/processed/*.csv` | Cleaned monthly, quarterly, annual and NPL panels |
| `data/raw/` | Downloaded snapshots, CBN report text and full source notes |

### Dashboard theme

The dashboard and all seven charts use the requested palette.

| Role | Hex |
|---|---|
| Background | `#1D1E1D` |
| Surface | `#292B29` |
| Primary text | `#ECEAE5` |
| Accent | `#B59A7A` |

Status colours (pass / watch / breach) are muted tones derived from this palette so they remain distinguishable without breaking the theme.

---

## Reproducing

Requires Python 3.11+ (built on 3.14).

```bash
pip install -r requirements.txt

python src/fetch_fsi.py           # IMF FSI via World Bank Data360
python src/fetch_money_credit.py  # CBN Money & Credit Statistics API
python src/fetch_macro.py         # World Bank WDI
python src/build_dataset.py       # cleaned panels
python src/analysis.py            # tables, event windows, correlations, index
python src/make_charts.py         # seven figures
python src/build_dashboard.py     # self-contained HTML dashboard
```

Fetch scripts need internet access. Once raw snapshots exist, the pipeline can be re-run offline from `build_dataset.py`.

---

## Limitations

- 2026 is partial: FSI to Q2, credit and policy to Sep 2026.
- NPLs are annual/semi-annual; missing quarters are left blank, not interpolated.
- Industry aggregates only; no bank-level inference.
- Correlations and event windows are descriptive; no causal identification is claimed.
- The composite index is sensitive to component choice and is not a regulatory score.

Full definitions, URLs and caveats: [`data/raw/sources.md`](data/raw/sources.md).

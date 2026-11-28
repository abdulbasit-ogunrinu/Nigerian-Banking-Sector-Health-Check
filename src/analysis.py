"""Analysis tables for the Nigerian banking-sector health check.

Reads data/processed/*.csv and writes summary tables to outputs/tables/.
"""

import json

import numpy as np
import pandas as pd

from config import DATA_PROC, TABLES, THRESHOLDS

pd.set_option("display.width", 220)


def load():
    monthly = pd.read_csv(DATA_PROC / "monthly_panel.csv", parse_dates=["date", "month_end"])
    quarterly = pd.read_csv(DATA_PROC / "quarterly_panel.csv", parse_dates=["qdate"])
    annual = pd.read_csv(DATA_PROC / "annual_panel.csv")
    npl = pd.read_csv(DATA_PROC / "npl_series.csv", parse_dates=["date"])
    return monthly, quarterly, annual, npl


# ------------------------------------------------------------------ summaries
def summary_stats(q: pd.DataFrame) -> pd.DataFrame:
    cols = {
        "car_pct": "Capital adequacy ratio (%)",
        "liquidity_ratio_pct": "Liquidity ratio, liquid assets / short-term liabilities (%)",
        "npl_pct": "Non-performing loans / gross loans (%)",
        "mpr_pct": "Monetary policy rate (%)",
        "crr_pct": "Cash reserve ratio (%)",
        "cps_yoy_pct": "Credit to private sector, nominal YoY (%)",
        "cps_real_yoy_pct": "Credit to private sector, real YoY (%)",
    }
    rows = []
    for c, label in cols.items():
        s = q[c].dropna()
        if s.empty:
            continue
        rows.append(
            {
                "indicator": label,
                "column": c,
                "n": len(s),
                "mean": s.mean(),
                "sd": s.std(),
                "min": s.min(),
                "max": s.max(),
                "latest": s.iloc[-1],
                "latest_quarter": q.loc[s.index[-1], "quarter"],
            }
        )
    return pd.DataFrame(rows)


def period_table(q: pd.DataFrame) -> pd.DataFrame:
    periods = {
        "2015–2022 pre-tightening": ("2015-01-01", "2022-12-31"),
        "2023 transition": ("2023-01-01", "2023-12-31"),
        "2024 aggressive tightening": ("2024-01-01", "2024-12-31"),
        "2025–2026 peak & easing": ("2025-01-01", "2026-12-31"),
    }
    metrics = {
        "car_pct": "CAR (%)",
        "liquidity_ratio_pct": "Liquidity ratio (%)",
        "npl_pct": "NPL ratio (%)",
        "mpr_pct": "MPR (%)",
        "crr_pct": "CRR (%)",
        "cps_yoy_pct": "Nominal credit growth (%)",
        "cps_real_yoy_pct": "Real credit growth (%)",
    }
    rows = []
    for pname, (start, end) in periods.items():
        mask = (q["qdate"] >= start) & (q["qdate"] <= end)
        sub = q[mask]
        row = {"period": pname, "quarters": len(sub)}
        for c, label in metrics.items():
            row[label] = sub[c].mean()
        rows.append(row)
    out = pd.DataFrame(rows)
    # add change vs pre-tightening
    base = out.iloc[0]
    for c in out.columns[2:]:
        out[f"Change vs 2015-22 ({c})"] = out[c] - base[c]
    return out


def scorecard(q: pd.DataFrame, annual: pd.DataFrame) -> pd.DataFrame:
    latest = q.dropna(subset=["car_pct"]).iloc[-1]
    npl_latest = q.dropna(subset=["npl_pct"]).iloc[-1]
    rows = [
        {
            "indicator": "Capital adequacy ratio",
            "latest": latest["car_pct"],
            "as_of": latest["quarter"],
            "benchmark": THRESHOLDS["car_min"],
            "benchmark_note": "CBN minimum 10%; 15% for international banks — currently below the 15% line",
            "status": "Pass" if latest["car_pct"] >= THRESHOLDS["car_min"] else "Breach",
            "trend": "Falling from 15.25% (2024) to 12.35% (2025), stabilising at ~13.2% in 2026",
        },
        {
            "indicator": "Liquidity ratio (liquid assets / short-term liabilities)",
            "latest": latest["liquidity_ratio_pct"],
            "as_of": latest["quarter"],
            "benchmark": THRESHOLDS["liquidity_min"],
            "benchmark_note": "CBN regulatory liquidity ratio minimum 30%",
            "status": "Pass" if latest["liquidity_ratio_pct"] >= THRESHOLDS["liquidity_min"] else "Breach",
            "trend": "Rising sharply since 2024; banks are holding more liquid assets",
        },
        {
            "indicator": "Non-performing loans ratio",
            "latest": npl_latest["npl_pct"],
            "as_of": npl_latest["quarter"],
            "benchmark": THRESHOLDS["npl_max"],
            "benchmark_note": "CBN prudential benchmark 5%",
            "status": "Breach" if npl_latest["npl_pct"] > THRESHOLDS["npl_max"] else "Pass",
            "trend": "Up from 4.87% (Dec 2024) to 8.12% (Dec 2025) and 9.94% (Q1 2026)",
        },
        {
            "indicator": "NPLs net of provisions / capital",
            "latest": 17.72,
            "as_of": "2025-Q4",
            "benchmark": np.nan,
            "benchmark_note": "No formal limit; a key capital-erosion gauge",
            "status": "Watch",
            "trend": "Up from 4.91% (Dec 2024) to 17.72% (Dec 2025)",
        },
        {
            "indicator": "Nominal credit to private sector growth",
            "latest": annual.loc[annual.year == 2025, "cps_yoy_pct"].iloc[0],
            "as_of": "2025-12",
            "benchmark": np.nan,
            "benchmark_note": "No formal target; CBN has referenced double-digit growth",
            "status": "Watch",
            "trend": "Fell from +49.8% (2023) to +24.8% (2024) and -2.8% (2025)",
        },
        {
            "indicator": "Real credit to private sector growth",
            "latest": annual.loc[annual.year == 2025, "cps_real_yoy_pct"].iloc[0],
            "as_of": "2025-12",
            "benchmark": np.nan,
            "benchmark_note": "Nominal growth deflated by headline CPI",
            "status": "Breach",
            "trend": "Negative in four of the last five years; -21.0% in 2025",
        },
    ]
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ events
def event_windows(q: pd.DataFrame) -> pd.DataFrame:
    q = q.set_index("qdate").sort_index()
    events = {
        "Feb 2024: MPR 22.75%, CRR 45%": "2024-03-31",
        "Sep 2024: MPR 27.25%, CRR 50%": "2024-09-30",
        "Sep 2025: first cut, MPR 27.0%, CRR 45%": "2025-09-30",
    }
    metrics = {
        "car_pct": "CAR (%)",
        "liquidity_ratio_pct": "Liquidity (%)",
        "cps_real_yoy_pct": "Real credit growth (%)",
    }
    notes = {
        "Feb 2024: MPR 22.75%, CRR 45%": "Nominal credit growth in 2024Q1 (+66%) is distorted by naira depreciation revaluing FX loans; real growth is used here.",
        "Sep 2024: MPR 27.25%, CRR 50%": "Credit growth decelerates through 2025 as tight policy and high T-bill yields crowd out lending.",
        "Sep 2025: first cut, MPR 27.0%, CRR 45%": "Too early for a full four-quarter response; 2026 data are partial.",
    }
    idx = list(q.index)
    rows = []
    for ename, edate in events.items():
        e = pd.Timestamp(edate)
        if e not in idx:
            continue
        i = idx.index(e)
        for c, label in metrics.items():
            def at(offset):
                j = i + offset
                if 0 <= j < len(idx):
                    return q.iloc[j][c]
                return np.nan

            rows.append(
                {
                    "event": ename,
                    "indicator": label,
                    "t_minus_4q": at(-4),
                    "event_quarter": at(0),
                    "t_plus_4q": at(4),
                    "change_event_vs_t4": at(0) - at(-4),
                    "change_after_vs_event": at(4) - at(0),
                    "note": notes.get(ename, ""),
                }
            )
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ correlations
def correlation_table(q: pd.DataFrame, annual: pd.DataFrame) -> pd.DataFrame:
    pairs = [
        ("MPR (%)", "mpr_pct", "Nominal credit growth (%)", "cps_yoy_pct", 0),
        ("MPR (%)", "mpr_pct", "Real credit growth (%)", "cps_real_yoy_pct", 0),
        ("MPR (%)", "mpr_pct", "Nominal credit growth (%)", "cps_yoy_pct", 4),
        ("MPR (%)", "mpr_pct", "Real credit growth (%)", "cps_real_yoy_pct", 4),
        ("CRR (%)", "crr_pct", "Liquidity ratio (%)", "liquidity_ratio_pct", 0),
        ("CRR (%)", "crr_pct", "CAR (%)", "car_pct", 0),
        ("MPR (%)", "mpr_pct", "CAR (%)", "car_pct", 0),
        ("MPR (%)", "mpr_pct", "Liquidity ratio (%)", "liquidity_ratio_pct", 0),
    ]
    rows = []
    for xl, xc, yl, yc, lag in pairs:
        d = q[["qdate", xc, yc]].dropna().sort_values("qdate").copy()
        if lag:
            d[yc] = d[yc].shift(lag)
        d = d.dropna()
        if len(d) < 8:
            continue
        rows.append(
            {
                "x": xl,
                "y": yl,
                "lag_quarters": lag,
                "n": len(d),
                "pearson_r": d[xc].corr(d[yc], method="pearson"),
                "spearman_r": d[xc].corr(d[yc], method="spearman"),
            }
        )

    # annual NPL relationships
    for xl, xc, yl, yc in [
        ("NPL ratio (%)", "npl_pct", "Nominal credit growth (%)", "cps_yoy_pct"),
        ("MPR (%)", "mpr_avg_pct", "NPL ratio (%)", "npl_pct"),
        ("Real MPR (%)", "real_mpr_pct", "Real credit growth (%)", "cps_real_yoy_pct"),
    ]:
        d = annual[[xc, yc]].dropna()
        rows.append(
            {
                "x": xl,
                "y": yl,
                "lag_quarters": 0,
                "n": len(d),
                "pearson_r": d[xc].corr(d[yc], method="pearson"),
                "spearman_r": d[xc].corr(d[yc], method="spearman"),
            }
        )
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ heatmap
def heatmap_table(annual: pd.DataFrame) -> pd.DataFrame:
    d = annual.set_index("year").copy()
    specs = {
        "Capital adequacy": ("car_pct", 1),
        "Liquidity buffer": ("liquidity_ratio_pct", 1),
        "Asset quality (NPL)": ("npl_pct", -1),
        "Real credit growth": ("cps_real_yoy_pct", 1),
        "Policy tightness (real MPR)": ("real_mpr_pct", -1),
        "Reserve requirement (CRR)": ("crr_avg_pct", -1),
    }
    z = pd.DataFrame(index=d.index)
    raw = pd.DataFrame(index=d.index)
    for label, (col, direction) in specs.items():
        s = d[col].astype(float)
        zz = (s - s.mean()) / s.std()
        z[label] = (zz * direction).clip(-2.5, 2.5)
        raw[label] = s

    z.index.name = "year"
    raw.index.name = "year"
    return z, raw


def health_index(annual: pd.DataFrame, z: pd.DataFrame) -> pd.DataFrame:
    components = [
        "Capital adequacy",
        "Liquidity buffer",
        "Asset quality (NPL)",
        "Real credit growth",
    ]
    out = annual[["year", "regime"]].copy()
    out["composite_z"] = z[components].mean(axis=1).values
    out["score_0_100"] = (
        50 + 15 * out["composite_z"]
    )  # illustrative scaling, not a regulatory score
    out["score_0_100"] = out["score_0_100"].clip(0, 100)
    out["assessment"] = pd.cut(
        out["score_0_100"],
        bins=[-0.1, 35, 50, 65, 100.1],
        labels=["Weak", "Fragile", "Adequate", "Strong"],
    )
    return out


# ------------------------------------------------------------------ main
def main():
    monthly, q, annual, npl = load()

    stats = summary_stats(q)
    periods = period_table(q)
    score = scorecard(q, annual)
    events = event_windows(q)
    corrs = correlation_table(q, annual)
    z, raw = heatmap_table(annual)
    hi = health_index(annual, z)

    stats.to_csv(TABLES / "summary_statistics.csv", index=False)
    periods.to_csv(TABLES / "period_comparison.csv", index=False)
    score.to_csv(TABLES / "risk_scorecard.csv", index=False)
    events.to_csv(TABLES / "policy_event_windows.csv", index=False)
    corrs.to_csv(TABLES / "correlations.csv", index=False)
    z.to_csv(TABLES / "heatmap_zscores.csv")
    raw.to_csv(TABLES / "heatmap_raw_values.csv")
    hi.to_csv(TABLES / "composite_health_index.csv", index=False)

    # key facts for the dashboard
    q2 = q.dropna(subset=["car_pct"]).iloc[-1]
    npl_last = q.dropna(subset=["npl_pct"]).iloc[-1]
    m = monthly.dropna(subset=["cps_ngn_trn"]).iloc[-1]
    facts = {
        "car_latest": round(float(q2["car_pct"]), 2),
        "car_latest_period": q2["quarter"],
        "car_2024": round(float(annual.loc[annual.year == 2024, "car_pct"].iloc[0]), 2),
        "liquidity_latest": round(float(q2["liquidity_ratio_pct"]), 2),
        "npl_latest": round(float(npl_last["npl_pct"]), 2),
        "npl_latest_period": npl_last["quarter"],
        "npl_2024": round(float(annual.loc[annual.year == 2024, "npl_pct"].iloc[0]), 2),
        "mpr_latest": round(float(m["mpr_pct"]), 2),
        "crr_latest": round(float(m["crr_pct"]), 2),
        "cps_latest_trn": round(float(m["cps_ngn_trn"]), 2),
        "cps_latest_period": m["date"].strftime("%b %Y"),
        "cps_yoy_latest": round(float(m["cps_yoy_pct"]), 2),
        "credit_govt_latest_trn": round(float(m["credit_govt_ngn_trn"]), 2),
        "npl_provision_gap": 17.72,
        "health_score_2025": round(float(hi.loc[hi.year == 2025, "score_0_100"].iloc[0]), 1),
        "health_score_2024": round(float(hi.loc[hi.year == 2024, "score_0_100"].iloc[0]), 1),
        "health_score_2015_22_avg": round(
            float(hi.loc[hi.year <= 2022, "score_0_100"].mean()), 1
        ),
    }
    with open(TABLES / "key_facts.json", "w", encoding="utf-8") as f:
        json.dump(facts, f, indent=2)

    print("=== SUMMARY STATISTICS ===")
    print(stats.round(2).to_string(index=False))
    print("\n=== PERIOD COMPARISON ===")
    print(periods.round(2).to_string(index=False))
    print("\n=== SCORECARD ===")
    print(score.round(2).to_string(index=False))
    print("\n=== EVENT WINDOWS ===")
    print(events.round(2).to_string(index=False))
    print("\n=== CORRELATIONS ===")
    print(corrs.round(3).to_string(index=False))
    print("\n=== HEATMAP Z-SCORES ===")
    print(z.round(2).to_string())
    print("\n=== COMPOSITE HEALTH INDEX ===")
    print(hi.round(1).to_string(index=False))
    print("\nKey facts:", json.dumps(facts, indent=2))


if __name__ == "__main__":
    main()


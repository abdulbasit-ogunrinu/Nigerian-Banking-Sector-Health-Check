"""Build the cleaned monthly, quarterly and annual banking-health panels.

Inputs (data/raw):
    cbn_money_credit_raw.csv        CBN Money & Credit Statistics API
    imf_fsi_nigeria_raw.csv         IMF Financial Soundness Indicators (via World Bank Data360)
    worldbank_macro_nigeria.csv     World Bank macro series for Nigeria
    (policy events and NPL history are defined in src/config.py)

Outputs (data/processed):
    monthly_panel.csv
    quarterly_panel.csv
    annual_panel.csv
    npl_series.csv
"""

import numpy as np
import pandas as pd

from config import (
    DATA_PROC,
    DATA_RAW,
    NPL_ANNUAL,
    NPL_POINTS,
    POLICY_EVENTS,
    REGIMES,
    THRESHOLDS,
)

START = "2015-01-01"
END = "2026-09-30"


# ------------------------------------------------------------------ helpers
def regime_for(date: pd.Timestamp) -> str:
    for start, end, label, _ in REGIMES:
        if pd.Timestamp(start) <= date <= pd.Timestamp(end):
            return label.replace("\n", " ")
    return "Outside study period"


def quarter_label(ts: pd.Timestamp) -> str:
    p = pd.Period(ts, freq="Q")
    return f"{p.year}-Q{p.quarter}"


# ------------------------------------------------------------------ 1. policy rates
def build_policy_monthly() -> pd.DataFrame:
    events = pd.DataFrame(
        POLICY_EVENTS, columns=["date", "mpr", "crr", "changed", "decision"]
    )
    events["date"] = pd.to_datetime(events["date"]).dt.to_period("M").dt.to_timestamp()
    events = events.sort_values("date").drop_duplicates("date", keep="last")

    grid = pd.DataFrame({"date": pd.date_range("2015-01-01", END, freq="MS")})
    grid = pd.merge_asof(
        grid, events[["date", "mpr", "crr"]], on="date", direction="backward"
    )
    return grid


# ------------------------------------------------------------------ 2. credit
def build_credit_monthly() -> pd.DataFrame:
    raw = pd.read_csv(DATA_RAW / "cbn_money_credit_raw.csv")
    raw["date"] = pd.to_datetime(
        dict(year=raw["tyear"], month=raw["tmonth"], day=1), errors="coerce"
    )
    raw = raw.dropna(subset=["date"]).sort_values("date")

    df = pd.DataFrame(
        {
            "date": raw["date"],
            "cps_ngn_trn": pd.to_numeric(
                raw["creditToPrivateSector"], errors="coerce"
            )
            / 1e6,
            "credit_govt_ngn_trn": pd.to_numeric(
                raw["creditToGovernment"], errors="coerce"
            )
            / 1e6,
            "m2_ngn_trn": pd.to_numeric(raw["moneySupply_M2"], errors="coerce") / 1e6,
        }
    )
    df = df[df["date"] >= pd.Timestamp("2014-01-01")].copy()

    # There is a visible series break in the CBN money-credit table in
    # Jan-Feb 2026 (credit to private sector jumps ~24% m/m alongside a jump
    # in net domestic credit, while M2 is flat), and March 2026 is missing.
    # Those months are flagged and excluded from growth calculations.
    df["cps_break_flag"] = df["date"].isin(
        [pd.Timestamp("2026-01-01"), pd.Timestamp("2026-02-01")]
    )
    df["cps_analysis"] = df["cps_ngn_trn"].where(~df["cps_break_flag"])

    # Reindex to a complete monthly grid so pct_change(12) compares like months.
    grid = pd.DataFrame({"date": pd.date_range("2014-01-01", END, freq="MS")})
    df = grid.merge(df, on="date", how="left")

    df["cps_yoy_pct"] = df["cps_analysis"].pct_change(12, fill_method=None) * 100
    df["cps_mom_pct"] = df["cps_analysis"].pct_change(1, fill_method=None) * 100
    df["govt_credit_yoy_pct"] = (
        df["credit_govt_ngn_trn"].pct_change(12, fill_method=None) * 100
    )

    macro = pd.read_csv(DATA_RAW / "worldbank_macro_nigeria.csv")
    infl = macro.set_index("year")["inflation_pct"]
    df["year"] = df["date"].dt.year
    df["inflation_pct"] = df["year"].map(infl)
    # Real growth only where a contemporaneous CPI observation exists.
    df["cps_real_yoy_pct"] = (
        (1 + df["cps_yoy_pct"] / 100) / (1 + df["inflation_pct"] / 100) - 1
    ) * 100

    df = df[df["date"] >= pd.Timestamp(START)].copy()
    return df


# ------------------------------------------------------------------ 3. FSI ratios
def build_fsi_quarterly() -> pd.DataFrame:
    raw = pd.read_csv(DATA_RAW / "imf_fsi_nigeria_raw.csv")
    mapping = {
        "IMF_FSIC_FSI688_CFSI": "car_pct",
        "IMF_FSIC_FSI626_CFSI": "tier1_car_pct",
        "IMF_FSIC_FSI283_LIQATTA": "liquid_assets_to_assets_pct",
        "IMF_FSIC_FSI765_CFSI": "liquidity_ratio_pct",
    }
    sub = raw[raw["INDICATOR"].isin(mapping)].copy()
    sub = sub[sub["FREQ"] == "Q"]
    sub["indicator"] = sub["INDICATOR"].map(mapping)
    sub["value"] = pd.to_numeric(sub["OBS_VALUE"], errors="coerce")
    sub["qdate"] = sub["TIME_PERIOD"].apply(
        lambda x: pd.Period(x, freq="Q").end_time.normalize()
    )
    sub = sub[sub["qdate"] >= pd.Timestamp(START)]

    q = sub.pivot_table(
        index="qdate", columns="indicator", values="value", aggfunc="first"
    ).sort_index()
    q = q.reset_index()
    q["quarter"] = q["qdate"].apply(quarter_label)
    return q


# ------------------------------------------------------------------ 4. NPL
def build_npl() -> pd.DataFrame:
    annual = pd.DataFrame(NPL_ANNUAL, columns=["year", "npl_pct", "source"])
    points = pd.DataFrame(NPL_POINTS, columns=["date", "npl_pct", "source"])
    points["date"] = pd.to_datetime(points["date"])

    # Annual series used for the long trend
    annual["date"] = pd.to_datetime(annual["year"].astype(str) + "-12-31")
    annual["quarter"] = annual["year"].astype(str) + "-Q4"
    return annual, points


# ------------------------------------------------------------------ 5. assemble
def main() -> None:
    policy = build_policy_monthly()
    credit = build_credit_monthly()
    fsi = build_fsi_quarterly()
    npl_annual, npl_points = build_npl()

    # ---------------- monthly panel
    monthly = policy.merge(credit, on="date", how="left")
    monthly["year"] = monthly["date"].dt.year
    monthly["month_end"] = monthly["date"] + pd.offsets.MonthEnd(0)
    monthly["regime"] = monthly["date"].apply(regime_for)
    monthly["mpr_change_bp"] = monthly["mpr"].diff() * 100
    monthly["crr_change_bp"] = monthly["crr"].diff() * 100

    monthly = monthly[
        [
            "date",
            "month_end",
            "year",
            "regime",
            "mpr",
            "crr",
            "mpr_change_bp",
            "crr_change_bp",
            "cps_ngn_trn",
            "cps_analysis",
            "cps_break_flag",
            "cps_yoy_pct",
            "cps_mom_pct",
            "cps_real_yoy_pct",
            "credit_govt_ngn_trn",
            "govt_credit_yoy_pct",
            "m2_ngn_trn",
            "inflation_pct",
        ]
    ].rename(
        columns={
            "mpr": "mpr_pct",
            "crr": "crr_pct",
            "cps_ngn_trn": "cps_ngn_trn",
        }
    )
    monthly.to_csv(DATA_PROC / "monthly_panel.csv", index=False)

    # ---------------- quarterly panel
    q = fsi.merge(
        monthly, left_on="qdate", right_on="month_end", how="left", suffixes=("", "_m")
    )

    # quarter-end credit values: only use the final month when it is valid
    monthly_idx = monthly.set_index("date")
    rows = []
    for _, r in q.iterrows():
        qend = r["qdate"]
        qmonths = pd.date_range(
            qend.replace(day=1) - pd.offsets.MonthBegin(2), qend, freq="MS"
        )
        last = qmonths[-1]
        cps = monthly_idx.loc[last, "cps_analysis"] if last in monthly_idx.index else np.nan
        cps_yoy = (
            monthly_idx.loc[last, "cps_yoy_pct"] if last in monthly_idx.index else np.nan
        )
        cps_real = (
            monthly_idx.loc[last, "cps_real_yoy_pct"]
            if last in monthly_idx.index
            else np.nan
        )
        govt = (
            monthly_idx.loc[last, "credit_govt_ngn_trn"]
            if last in monthly_idx.index
            else np.nan
        )
        govt_yoy = (
            monthly_idx.loc[last, "govt_credit_yoy_pct"]
            if last in monthly_idx.index
            else np.nan
        )
        rows.append((cps, cps_yoy, cps_real, govt, govt_yoy))
    q[["cps_ngn_trn", "cps_yoy_pct", "cps_real_yoy_pct", "credit_govt_ngn_trn", "govt_credit_yoy_pct"]] = pd.DataFrame(
        rows, index=q.index
    )

    q["npl_pct"] = np.nan
    for _, p in npl_points.iterrows():
        mask = q["qdate"] == p["date"]
        q.loc[mask, "npl_pct"] = p["npl_pct"]

    q["regime"] = q["qdate"].apply(regime_for)
    q = q[
        [
            "quarter",
            "qdate",
            "regime",
            "car_pct",
            "tier1_car_pct",
            "liquidity_ratio_pct",
            "liquid_assets_to_assets_pct",
            "npl_pct",
            "mpr_pct",
            "crr_pct",
            "cps_ngn_trn",
            "cps_yoy_pct",
            "cps_real_yoy_pct",
            "credit_govt_ngn_trn",
            "govt_credit_yoy_pct",
        ]
    ].sort_values("qdate")
    q.to_csv(DATA_PROC / "quarterly_panel.csv", index=False)

    # ---------------- annual panel
    qq = q.set_index("qdate")
    macro = pd.read_csv(DATA_RAW / "worldbank_macro_nigeria.csv").set_index("year")

    annual_rows = []
    for year in range(2015, 2026):
        q4 = pd.Timestamp(f"{year}-12-31")
        row = {"year": year}
        if q4 in qq.index:
            r = qq.loc[q4]
            row.update(
                {
                    "car_pct": r["car_pct"],
                    "tier1_car_pct": r["tier1_car_pct"],
                    "liquidity_ratio_pct": r["liquidity_ratio_pct"],
                    "liquid_assets_to_assets_pct": r["liquid_assets_to_assets_pct"],
                }
            )
        m = monthly[monthly["year"] == year]
        row["mpr_avg_pct"] = m["mpr_pct"].mean()
        row["crr_avg_pct"] = m["crr_pct"].mean()
        row["mpr_dec_pct"] = m["mpr_pct"].iloc[-1] if len(m) else np.nan
        row["crr_dec_pct"] = m["crr_pct"].iloc[-1] if len(m) else np.nan
        dec = m[m["date"].dt.month == 12]
        row["cps_dec_ngn_trn"] = dec["cps_analysis"].iloc[0] if len(dec) else np.nan
        row["cps_yoy_pct"] = dec["cps_yoy_pct"].iloc[0] if len(dec) else np.nan
        row["cps_real_yoy_pct"] = (
            dec["cps_real_yoy_pct"].iloc[0] if len(dec) else np.nan
        )
        row["credit_govt_dec_ngn_trn"] = (
            dec["credit_govt_ngn_trn"].iloc[0] if len(dec) else np.nan
        )
        row["govt_credit_yoy_pct"] = (
            dec["govt_credit_yoy_pct"].iloc[0] if len(dec) else np.nan
        )
        if year in macro.index:
            row["gdp_current_ngn_trn"] = macro.loc[year, "gdp_current_naira"] / 1e12
            row["inflation_pct"] = macro.loc[year, "inflation_pct"]
            row["real_gdp_growth_pct"] = macro.loc[year, "real_gdp_growth_pct"]
            row["exchange_rate_ngn_usd"] = macro.loc[year, "official_exrate_ngn_usd"]
        row["npl_pct"] = npl_annual.loc[npl_annual["year"] == year, "npl_pct"].iloc[0]
        annual_rows.append(row)

    annual = pd.DataFrame(annual_rows)
    annual["real_mpr_pct"] = annual["mpr_avg_pct"] - annual["inflation_pct"]
    annual["cps_to_gdp_pct"] = (
        annual["cps_dec_ngn_trn"] / annual["gdp_current_ngn_trn"] * 100
    )
    annual["govt_to_private_credit_ratio"] = (
        annual["credit_govt_dec_ngn_trn"] / annual["cps_dec_ngn_trn"]
    )
    # Nigeria's GDP series is spliced at 2019 (new base year); credit/GDP is
    # only comparable within the post-2019 segment.
    annual["gdp_series_break"] = annual["year"] <= 2018
    annual["regime"] = annual["year"].apply(lambda y: regime_for(pd.Timestamp(f"{y}-06-30")))
    annual.to_csv(DATA_PROC / "annual_panel.csv", index=False)

    # ---------------- NPL series
    npl = npl_annual[["date", "year", "npl_pct", "source"]].copy()
    npl["frequency"] = "annual"
    pts = npl_points.copy()
    pts["year"] = pts["date"].dt.year
    pts["frequency"] = "semi-annual / quarterly"
    npl_all = pd.concat([npl, pts], ignore_index=True).sort_values("date")
    npl_all.to_csv(DATA_PROC / "npl_series.csv", index=False)

    # ---------------- console summary
    pd.set_option("display.width", 200)
    print("Monthly panel:", monthly.shape, monthly["date"].min().date(), monthly["date"].max().date())
    print("Quarterly panel:", q.shape)
    print("Annual panel:", annual.shape)
    print("\nQuarterly tail:\n", q.drop(columns=["qdate"]).tail(6).round(2).to_string(index=False))
    print("\nAnnual panel:\n", annual.round(2).to_string(index=False))
    print("\nNPL series:\n", npl_all.drop(columns=["date"]).round(2).to_string(index=False))
    print("\nCredit to government (Dec, NGN trn):")
    print(annual[["year", "credit_govt_dec_ngn_trn", "cps_dec_ngn_trn", "govt_to_private_credit_ratio"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()

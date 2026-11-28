"""Generate the figures for the Nigerian banking-sector health check."""

import base64
import io

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from config import (
    ACCENT,
    BACKGROUND,
    BAD,
    COLORS,
    CRR,
    DATA_PROC,
    FIGURES,
    GRID,
    LINE,
    LIQUIDITY,
    MPR,
    MUTED,
    NOMINAL,
    OK,
    OK_SOFT,
    REGIMES,
    SURFACE,
    TABLES,
    TEXT,
    THRESHOLDS,
)

plt.rcParams.update(
    {
        "figure.dpi": 150,
        "savefig.dpi": 200,
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "figure.facecolor": BACKGROUND,
        "axes.facecolor": SURFACE,
        "savefig.facecolor": BACKGROUND,
        "text.color": TEXT,
        "axes.labelcolor": TEXT,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "axes.edgecolor": LINE,
        "axes.linewidth": 0.8,
        "axes.grid": True,
        "grid.color": GRID,
        "grid.linewidth": 0.7,
        "axes.axisbelow": True,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "legend.frameon": False,
        "legend.fontsize": 9,
    }
)

STRESS_CMAP = LinearSegmentedColormap.from_list(
    "stress_to_support", ["#8A5550", "#5A4A42", "#3E413C", "#4C6356", "#7FA78B"]
)
YEAR_CMAP = LinearSegmentedColormap.from_list(
    "warm_years", ["#5A5046", ACCENT, "#E3CDB0"]
)

SRC = (
    "Sources: CBN Statistical Bulletin / Money & Credit Statistics; CBN Financial Stability Reports; "
    "IMF Financial Soundness Indicators (via World Bank Data360); World Bank WDI. "
    "Analysis: Nigerian banking sector health check."
)


def load():
    monthly = pd.read_csv(DATA_PROC / "monthly_panel.csv", parse_dates=["date", "month_end"])
    monthly["cps_break_flag"] = monthly["cps_break_flag"].fillna(False).astype(bool)
    quarterly = pd.read_csv(DATA_PROC / "quarterly_panel.csv", parse_dates=["qdate"])
    annual = pd.read_csv(DATA_PROC / "annual_panel.csv")
    npl = pd.read_csv(DATA_PROC / "npl_series.csv", parse_dates=["date"])
    return monthly, quarterly, annual, npl


def shade_regimes(ax, label=False, y=0.97):
    """Shade the policy regimes. Labels are rendered once per figure by
    regime_legend() so they never collide with plot annotations."""
    for start, end, _lab, color in REGIMES:
        ax.axvspan(
            pd.Timestamp(start),
            pd.Timestamp(end),
            color=color,
            alpha=0.18,
            lw=0,
            zorder=0,
        )


def regime_legend(fig, y=0.905, x=0.01):
    handles = [
        Patch(facecolor=color, edgecolor=LINE, alpha=0.45, label=lab.replace("\n", " "))
        for _s, _e, lab, color in REGIMES
    ]
    fig.legend(
        handles=handles,
        loc="upper left",
        bbox_to_anchor=(x, y),
        ncol=len(handles),
        fontsize=8,
        handlelength=1.1,
        handleheight=0.9,
        columnspacing=1.1,
        frameon=False,
    )


def title_block(fig, title, subtitle, y_title=0.975, y_sub=0.935):
    fig.text(0.01, y_title, title, ha="left", va="top", fontsize=17, fontweight="bold", color=TEXT)
    fig.text(0.01, y_sub, subtitle, ha="left", va="top", fontsize=10.3, color=MUTED)


def year_axis(ax, start="2015-01-01", end="2026-12-31"):
    ax.set_xlim(pd.Timestamp(start), pd.Timestamp(end))
    ax.xaxis.set_major_locator(mdates.YearLocator(1))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))


def source_note(fig, y=0.01):
    fig.text(0.01, y, SRC, fontsize=7.2, color=MUTED, ha="left")


def save(fig, name):
    path = FIGURES / name
    fig.savefig(path, bbox_inches="tight", facecolor=BACKGROUND)
    plt.close(fig)
    print("saved", path)


# ------------------------------------------------------------------ 1. ratio dashboard
def chart_ratio_dashboard(q, annual, npl):
    fig, axes = plt.subplots(3, 1, figsize=(12.5, 10.4), sharex=True)
    fig.subplots_adjust(hspace=0.18, top=0.845, bottom=0.075)

    # --- CAR
    ax = axes[0]
    shade_regimes(ax)
    ax.plot(q["qdate"], q["car_pct"], color=COLORS["car"], lw=2.4, marker="o", ms=3.2, zorder=3)
    ax.axhline(THRESHOLDS["car_min"], color=BAD, ls="--", lw=1.1, zorder=2)
    ax.axhline(THRESHOLDS["car_intl"], color=MUTED, ls=":", lw=1.2, zorder=2)
    ax.text(pd.Timestamp("2015-02-01"), THRESHOLDS["car_min"] + 0.35, "CBN minimum 10%", color=BAD, fontsize=8)
    ax.text(pd.Timestamp("2015-02-01"), THRESHOLDS["car_intl"] + 0.35, "15% international-bank threshold", color=MUTED, fontsize=8)
    ax.annotate(
        "2024 peak 15.25%",
        xy=(pd.Timestamp("2024-12-31"), 15.25),
        xytext=(pd.Timestamp("2023-02-01"), 16.6),
        fontsize=8.5,
        color=TEXT,
        arrowprops=dict(arrowstyle="->", color=TEXT, lw=0.9),
    )
    ax.annotate(
        "2025 trough 11.66%",
        xy=(pd.Timestamp("2025-09-30"), 11.66),
        xytext=(pd.Timestamp("2025-05-01"), 10.2),
        fontsize=8.5,
        color=BAD,
        ha="left",
        arrowprops=dict(arrowstyle="->", color=BAD, lw=0.9),
    )
    ax.set_ylabel("Per cent")
    ax.set_title("Capital adequacy ratio", loc="left")
    ax.set_ylim(9.5, 18.5)
    ax.text(0.995, 0.90, f"Latest: {q['car_pct'].dropna().iloc[-1]:.2f}% ({q.dropna(subset=['car_pct']).iloc[-1]['quarter']})",
            transform=ax.transAxes, ha="right", va="top", fontsize=8.5, color=TEXT, fontweight="bold")

    # --- Liquidity
    ax = axes[1]
    shade_regimes(ax)
    ax.plot(q["qdate"], q["liquidity_ratio_pct"], color=COLORS["liquidity"], lw=2.4, marker="o", ms=3.2, zorder=3)
    ax.axhline(THRESHOLDS["liquidity_min"], color=BAD, ls="--", lw=1.1, zorder=2)
    ax.text(pd.Timestamp("2015-02-01"), THRESHOLDS["liquidity_min"] + 1.2, "CBN regulatory liquidity minimum 30%", color=BAD, fontsize=8)
    ax.annotate(
        "2026Q2: 65.4%\n(liquid assets / short-term liabilities)",
        xy=(pd.Timestamp("2026-06-30"), 65.43),
        xytext=(pd.Timestamp("2022-08-01"), 60.5),
        fontsize=8.5,
        color=LIQUIDITY,
        arrowprops=dict(arrowstyle="->", color=LIQUIDITY, lw=0.9),
    )
    ax.set_ylabel("Per cent")
    ax.set_title("Liquidity buffer", loc="left")
    ax.set_ylim(25, 70)

    # --- NPL
    ax = axes[2]
    shade_regimes(ax)
    ann = annual[["year", "npl_pct"]].copy()
    ann["date"] = pd.to_datetime(ann["year"].astype(str) + "-12-31")
    ax.step(ann["date"], ann["npl_pct"], where="post", color=COLORS["npl"], lw=2.3, zorder=3)
    ax.plot(ann["date"], ann["npl_pct"], "o", color=COLORS["npl"], ms=4, zorder=4)
    # 2026 Q1 observation
    ax.plot([pd.Timestamp("2026-03-31")], [9.94], "o", color=COLORS["npl"], ms=5, zorder=4)
    ax.plot(
        [pd.Timestamp("2025-12-31"), pd.Timestamp("2026-03-31")],
        [8.12, 9.94],
        color=COLORS["npl"],
        lw=1.6,
        ls="--",
        zorder=3,
    )
    ax.axhline(THRESHOLDS["npl_max"], color=BAD, ls="--", lw=1.1, zorder=2)
    ax.text(pd.Timestamp("2015-02-01"), THRESHOLDS["npl_max"] + 0.35, "CBN prudential benchmark 5%", color=BAD, fontsize=8)
    ax.annotate(
        "2017 peak 14.8%",
        xy=(pd.Timestamp("2017-12-31"), 14.81),
        xytext=(pd.Timestamp("2018-04-01"), 13.4),
        fontsize=8.5,
        color=BAD,
        arrowprops=dict(arrowstyle="->", color=BAD, lw=0.9),
    )
    ax.annotate(
        "2026Q1: 9.94%\nabove the 5% limit",
        xy=(pd.Timestamp("2026-03-31"), 9.94),
        xytext=(pd.Timestamp("2022-11-01"), 11.6),
        fontsize=8.5,
        color=BAD,
        arrowprops=dict(arrowstyle="->", color=BAD, lw=0.9),
    )
    ax.set_ylabel("Per cent")
    ax.set_title("Asset quality: non-performing loans / gross loans", loc="left")
    ax.set_ylim(0, 17)
    ax.set_xlabel("")

    year_axis(axes[-1], "2015-01-01", "2026-09-30")
    title_block(
        fig,
        "Nigerian banking sector: capital, liquidity and asset quality, 2015–2026",
        "Buffers have strengthened since 2023, but asset quality has deteriorated sharply since 2025.",
    )
    regime_legend(fig, y=0.902)
    source_note(fig, 0.005)
    save(fig, "01_ratio_dashboard.png")


# ------------------------------------------------------------------ 2. policy timeline
def chart_policy_timeline(monthly, q):
    fig, axes = plt.subplots(3, 1, figsize=(12.5, 10.4), sharex=True)
    fig.subplots_adjust(hspace=0.16, top=0.845, bottom=0.075)

    # MPR
    ax = axes[0]
    shade_regimes(ax)
    ax.step(monthly["date"], monthly["mpr_pct"], where="post", color=MPR, lw=2.6)
    ax.fill_between(monthly["date"], monthly["mpr_pct"], step="post", color=MPR, alpha=0.10)
    ax.set_ylabel("Per cent")
    ax.set_title("Monetary Policy Rate (MPR)", loc="left")
    ax.set_ylim(9, 30)
    ax.annotate(
        "Peak 27.50%\nNov 2024",
        xy=(pd.Timestamp("2024-11-01"), 27.5),
        xytext=(pd.Timestamp("2025-03-01"), 21.8),
        fontsize=8.5,
        color=MPR,
        ha="left",
        arrowprops=dict(arrowstyle="->", color=MPR, lw=0.9),
    )
    ax.annotate(
        "23.00%\nSep 2026",
        xy=(pd.Timestamp("2026-09-01"), 23.0),
        xytext=(pd.Timestamp("2026-07-15"), 18.0),
        fontsize=8.5,
        color=MPR,
        ha="right",
        arrowprops=dict(arrowstyle="->", color=MPR, lw=0.9),
    )

    # CRR
    ax = axes[1]
    shade_regimes(ax)
    ax.step(monthly["date"], monthly["crr_pct"], where="post", color=CRR, lw=2.6)
    ax.fill_between(monthly["date"], monthly["crr_pct"], step="post", color=CRR, alpha=0.10)
    ax.set_ylabel("Per cent")
    ax.set_title("Cash Reserve Ratio (CRR), deposit money banks", loc="left")
    ax.set_ylim(15, 55)
    ax.annotate(
        "50% (Sep 2024 – Aug 2025)",
        xy=(pd.Timestamp("2024-09-30"), 50),
        xytext=(pd.Timestamp("2019-06-01"), 52.6),
        fontsize=8.5,
        color=CRR,
        arrowprops=dict(arrowstyle="->", color=CRR, lw=0.9),
    )
    ax.annotate(
        "45% from Sep 2025",
        xy=(pd.Timestamp("2026-03-01"), 45),
        xytext=(pd.Timestamp("2021-06-01"), 38.5),
        fontsize=8.5,
        color=CRR,
        arrowprops=dict(arrowstyle="->", color=CRR, lw=0.9),
    )

    # Credit growth
    ax = axes[2]
    shade_regimes(ax)
    m = monthly.dropna(subset=["cps_yoy_pct"])
    ax.bar(m["date"], m["cps_yoy_pct"], width=24, color=NOMINAL, edgecolor="none", label="Nominal YoY")
    ax.plot(m["date"], m["cps_real_yoy_pct"], color=COLORS["credit"], lw=2.2, label="Real YoY (CPI-deflated)")
    ax.axhline(0, color=MUTED, lw=0.9)
    ax.set_ylabel("Per cent")
    ax.set_title("Credit to the private sector: annual growth", loc="left")
    ax.set_ylim(-35, 82)
    ax.legend(loc="upper right", ncol=2)
    ax.annotate(
        "2023–24 nominal surge\npartly FX revaluation",
        xy=(pd.Timestamp("2024-02-01"), 66),
        xytext=(pd.Timestamp("2020-01-01"), 62),
        fontsize=8.3,
        color=MUTED,
        arrowprops=dict(arrowstyle="->", color=MUTED, lw=0.9),
    )
    ax.annotate(
        "2025: nominal credit\ncontracts (-2.8%)",
        xy=(pd.Timestamp("2025-12-01"), -2.8),
        xytext=(pd.Timestamp("2022-03-01"), -30),
        fontsize=8.3,
        color=BAD,
        arrowprops=dict(arrowstyle="->", color=BAD, lw=0.9),
    )

    # event markers on the MPR panel
    for d, lab in [
        ("2023-06-14", "FX float\nJun 2023"),
        ("2024-02-27", "MPR 22.75%\nCRR 45%"),
        ("2024-09-24", "MPR 27.25%\nCRR 50%"),
        ("2025-09-23", "First cut\nSep 2025"),
    ]:
        for a in axes:
            a.axvline(pd.Timestamp(d), color=MUTED, lw=0.9, ls=(0, (2, 3)), alpha=0.75, zorder=1)
        axes[0].text(
            pd.Timestamp(d),
            0.02,
            lab,
            transform=axes[0].get_xaxis_transform(),
            fontsize=7.0,
            color=MUTED,
            ha="left",
            va="bottom",
            rotation=90,
            linespacing=1.05,
        )

    year_axis(axes[-1], "2015-01-01", "2026-12-31")
    title_block(
        fig,
        "Monetary and regulatory policy timeline, 2015–2026",
        "A 1,100bp tightening cycle peaked in late 2024; easing began in September 2025 and accelerated in 2026.",
    )
    regime_legend(fig, y=0.902)
    source_note(fig, 0.005)
    save(fig, "02_policy_timeline.png")


# ------------------------------------------------------------------ 3. heatmap
def chart_heatmap():
    z = pd.read_csv(TABLES / "heatmap_zscores.csv", index_col="year")
    raw = pd.read_csv(TABLES / "heatmap_raw_values.csv", index_col="year")

    fig, ax = plt.subplots(figsize=(13.2, 6.8))
    fig.subplots_adjust(top=0.855, bottom=0.255, left=0.095, right=0.955)

    norm = TwoSlopeNorm(vmin=-2.5, vcenter=0, vmax=2.5)
    im = ax.imshow(z.values, aspect="auto", cmap=STRESS_CMAP, norm=norm)

    ax.set_xticks(range(len(z.columns)))
    ax.set_xticklabels(z.columns, rotation=28, ha="right", fontsize=8.8)
    ax.set_yticks(range(len(z.index)))
    ax.set_yticklabels(z.index, fontsize=9.5)
    ax.set_xticks(np.arange(-0.5, len(z.columns), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(z.index), 1), minor=True)
    ax.grid(which="minor", color=SURFACE, linewidth=1.4)
    ax.tick_params(which="minor", length=0)
    ax.grid(which="major", visible=False)

    fmt = {
        "Capital adequacy": ("{:.1f}", ""),
        "Liquidity buffer": ("{:.1f}", ""),
        "Asset quality (NPL)": ("{:.1f}", ""),
        "Real credit growth": ("{:+.1f}%", "%"),
        "Policy tightness (real MPR)": ("{:+.1f}", ""),
        "Reserve requirement (CRR)": ("{:.1f}", ""),
    }
    for i, row in enumerate(z.index):
        for j, col in enumerate(z.columns):
            val = raw.loc[row, col]
            f, _ = fmt[col]
            txt = f.format(val)
            if row == 2023 and col == "Real credit growth":
                txt += "*"
            ax.text(j, i, txt, ha="center", va="center", fontsize=8.2, color=TEXT)

    cbar = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.015)
    cbar.set_label("Standard deviations from 2015–2025 average\n(direction-adjusted: green = supportive, red = stress)", fontsize=8.5)
    cbar.ax.tick_params(labelsize=8)

    title_block(
        fig,
        "Indicator heatmap: where the sector was strong and where it was stressed",
        "Green cells indicate supportive conditions; red cells indicate stress. Values shown are the underlying indicator levels.",
    )
    fig.text(
        0.01,
        0.052,
        "* 2023 real credit growth is inflated by the naira float revaluing foreign-currency loans. "
        "Real MPR = annual average MPR minus headline CPI inflation; a positive value means policy was tight in real terms.",
        fontsize=7.6,
        color=MUTED,
    )
    source_note(fig, 0.018)
    save(fig, "03_indicator_heatmap.png")


# ------------------------------------------------------------------ 4. credit analysis
def chart_credit(monthly, annual):
    fig = plt.figure(figsize=(12.5, 9.8))
    gs = fig.add_gridspec(3, 1, height_ratios=[1.05, 1.0, 0.95], hspace=0.42, top=0.845, bottom=0.075)

    # stock
    ax = fig.add_subplot(gs[0])
    shade_regimes(ax)
    m = monthly.copy()
    m["cps_plot"] = m["cps_ngn_trn"].where(~m["cps_break_flag"])
    ax.plot(m["date"], m["cps_plot"], color=COLORS["credit"], lw=2.4)
    ax.fill_between(m["date"], m["cps_plot"], color=COLORS["credit"], alpha=0.08)
    # dashed bridge over the 2026 series break
    bridge = m[(m["date"] >= "2025-12-01") & (m["date"] <= "2026-04-01")]
    ax.plot(bridge["date"], bridge["cps_plot"], color=COLORS["credit"], lw=1.3, ls="--")
    ax.scatter([pd.Timestamp("2026-04-01")], [80.73], s=22, color=COLORS["credit"], zorder=4)
    ax.annotate(
        "Series break / missing month\n(Jan–Mar 2026)",
        xy=(pd.Timestamp("2026-02-01"), 84),
        xytext=(pd.Timestamp("2022-01-01"), 88),
        fontsize=8,
        color=MUTED,
        arrowprops=dict(arrowstyle="->", color=MUTED, lw=0.8),
    )
    ax.set_ylabel("₦ trillion")
    ax.set_title("Outstanding credit to the private sector (stock)", loc="left")
    ax.set_ylim(0, 100)
    ax.text(
        0.995,
        0.08,
        "Sep 2026: ₦83.9trn",
        transform=ax.transAxes,
        ha="right",
        fontsize=9,
        color=COLORS["credit"],
        fontweight="bold",
    )
    year_axis(ax, "2015-01-01", "2026-12-31")
    shade_regimes(ax)

    # growth
    ax = fig.add_subplot(gs[1])
    shade_regimes(ax)
    mm = monthly.dropna(subset=["cps_yoy_pct"])
    ax.bar(mm["date"], mm["cps_yoy_pct"], width=24, color=NOMINAL, edgecolor="none", label="Nominal YoY")
    ax.plot(mm["date"], mm["cps_real_yoy_pct"], color=COLORS["credit"], lw=2.2, label="Real YoY (CPI-deflated)")
    ax.axhline(0, color=MUTED, lw=0.9)
    ax.set_ylabel("Per cent")
    ax.set_title("Credit growth: nominal vs real", loc="left")
    ax.set_ylim(-35, 75)
    ax.legend(loc="upper right", ncol=2)
    ax.annotate(
        "Nominal growth turns negative\nin 2025; real growth deeply negative",
        xy=(pd.Timestamp("2025-12-01"), -2.8),
        xytext=(pd.Timestamp("2022-08-01"), -30),
        fontsize=8.2,
        color=BAD,
        arrowprops=dict(arrowstyle="->", color=BAD, lw=0.9),
    )
    year_axis(ax, "2015-01-01", "2026-12-31")

    # private vs government
    ax = fig.add_subplot(gs[2])
    a = annual.dropna(subset=["cps_yoy_pct"]).copy()
    x = np.arange(len(a))
    w = 0.38
    ax.bar(x - w / 2, a["cps_yoy_pct"], width=w, color=COLORS["credit"], label="Private sector")
    ax.bar(x + w / 2, a["govt_credit_yoy_pct"], width=w, color=MPR, label="Government (net)")
    ax.axhline(0, color=MUTED, lw=0.9)
    ax.set_xticks(x)
    ax.set_xticklabels(a["year"].astype(int), fontsize=9)
    ax.set_ylabel("Per cent")
    ax.set_title("Annual credit growth: private sector vs government", loc="left")
    ax.legend(loc="upper right", ncol=2)
    ax.set_ylim(-50, 175)
    ymax = ax.get_ylim()[1]
    for xi, val in zip(x, a["cps_yoy_pct"]):
        ax.text(xi - w / 2, val + 0.02 * ymax if val >= 0 else val - 0.06 * ymax, f"{val:.0f}", ha="center", fontsize=7.4, color=COLORS["credit"])
    for xi, val in zip(x, a["govt_credit_yoy_pct"]):
        ax.text(xi + w / 2, val + 0.02 * ymax if val >= 0 else val - 0.06 * ymax, f"{val:.0f}", ha="center", fontsize=7.4, color=MPR)

    title_block(
        fig,
        "Private-sector credit: a boom, a slowdown and a contraction",
        "Nominal credit doubled between 2022 and 2024, but real credit has been falling since 2024. In 2025, credit to government grew while private credit contracted.",
    )
    regime_legend(fig, y=0.902)
    source_note(fig, 0.005)
    save(fig, "04_credit_analysis.png")


# ------------------------------------------------------------------ 5. pre/post comparison
def chart_period_comparison():
    p = pd.read_csv(TABLES / "period_comparison.csv")
    metrics = [
        ("CAR (%)", "Capital adequacy", "{:.1f}%"),
        ("Liquidity ratio (%)", "Liquidity buffer", "{:.1f}%"),
        ("NPL ratio (%)", "NPL ratio", "{:.1f}%"),
        ("Real credit growth (%)", "Real credit growth", "{:+.1f}%"),
        ("MPR (%)", "MPR (average)", "{:.1f}%"),
        ("CRR (%)", "CRR (average)", "{:.1f}%"),
    ]
    periods = p["period"].tolist()
    colors = [MUTED, MPR, BAD, LIQUIDITY]
    fig, axes = plt.subplots(2, 3, figsize=(13.2, 7.4))
    fig.subplots_adjust(hspace=0.45, wspace=0.25, top=0.83, bottom=0.08)

    for ax, (col, title, fmt) in zip(axes.flat, metrics):
        vals = p[col].values
        bars = ax.bar(range(len(vals)), vals, color=colors, width=0.62)
        ax.set_xticks(range(len(vals)))
        ax.set_xticklabels(["2015–22", "2023", "2024", "2025–26"], fontsize=8.5)
        ax.axhline(0, color=MUTED, lw=0.8)
        ax.set_title(title, loc="left", fontsize=11)
        ax.set_ylim(min(0, np.nanmin(vals) * 1.25), np.nanmax(vals) * 1.28)
        for b, v in zip(bars, vals):
            ax.text(
                b.get_x() + b.get_width() / 2,
                v + (0.02 * (ax.get_ylim()[1] - ax.get_ylim()[0]) if v >= 0 else -0.07 * (ax.get_ylim()[1] - ax.get_ylim()[0])),
                fmt.format(v),
                ha="center",
                fontsize=8.2,
                color=TEXT,
                fontweight="bold",
            )
        ax.grid(axis="x", visible=False)

    fig.suptitle(
        "What changed after 2023? Period averages of key indicators",
        x=0.01,
        y=0.965,
        ha="left",
        fontsize=17,
        fontweight="bold",
        color=TEXT,
    )
    fig.text(
        0.01,
        0.915,
        "Capital and liquidity buffers are higher than the 2015–22 norm; NPLs and real credit have deteriorated sharply.",
        fontsize=10.5,
        color=MUTED,
    )
    source_note(fig, 0.005)
    save(fig, "05_period_comparison.png")


# ------------------------------------------------------------------ 6. risk map
def chart_risk_map(annual):
    d = annual.dropna(subset=["car_pct", "npl_pct"]).copy()
    fig, ax = plt.subplots(figsize=(9.8, 7.6))
    fig.subplots_adjust(top=0.845, bottom=0.11, left=0.10, right=0.965)

    sizes = 80 + (d["cps_yoy_pct"].fillna(0).clip(-10, 60) + 10) * 8
    sc = ax.scatter(
        d["car_pct"],
        d["npl_pct"],
        s=sizes,
        c=d["year"],
        cmap=YEAR_CMAP,
        alpha=0.92,
        edgecolor=SURFACE,
        linewidth=1.2,
        zorder=3,
    )
    ax.axvline(15, color=MUTED, ls=":", lw=1.2)
    ax.axhline(5, color=BAD, ls="--", lw=1.2)
    ax.text(15.1, 15.3, "15% CAR", fontsize=8, color=MUTED)
    ax.text(10.6, 5.25, "5% NPL benchmark", fontsize=8, color=BAD)

    for _, r in d.iterrows():
        y = r["year"]
        if y in (2015, 2017, 2022, 2024, 2025):
            dx, dy = 0.25, 0.45
            if y == 2017:
                dx, dy = 0.3, -0.9
            if y == 2024:
                dx, dy = 0.25, 0.55
            if y == 2025:
                dx, dy = 0.3, 0.2
            ax.annotate(
                str(int(y)),
                (r["car_pct"] + dx, r["npl_pct"] + dy),
                fontsize=9,
                fontweight="bold",
                color=TEXT,
            )

    ax.set_xlabel("Capital adequacy ratio (%)")
    ax.set_ylabel("Non-performing loans ratio (%)")
    ax.set_xlim(9.8, 18.6)
    ax.set_ylim(3, 16)
    cbar = fig.colorbar(sc, ax=ax, fraction=0.03, pad=0.02)
    cbar.set_label("Year", fontsize=9)

    # size legend
    handles = [
        Line2D([0], [0], marker="o", color=MUTED, markerfacecolor=MUTED, markersize=6, label="-10%"),
        Line2D([0], [0], marker="o", color=MUTED, markerfacecolor=MUTED, markersize=10, label="10%"),
        Line2D([0], [0], marker="o", color=MUTED, markerfacecolor=MUTED, markersize=14, label="30%"),
    ]
    ax.legend(handles=handles, title="Nominal credit growth", loc="upper right", fontsize=8, title_fontsize=8)

    title_block(
        fig,
        "Buffer–risk map: capital versus asset quality",
        "2017 combined weak capital with double-digit NPLs. 2024 looked strong on both counts. 2025 moved back toward the risk zone.",
        y_title=0.975,
        y_sub=0.93,
    )
    source_note(fig, 0.005)
    save(fig, "06_risk_map.png")


# ------------------------------------------------------------------ 7. composite
def chart_composite():
    hi = pd.read_csv(TABLES / "composite_health_index.csv")
    fig, ax = plt.subplots(figsize=(11.8, 6.0))
    fig.subplots_adjust(top=0.775, bottom=0.12, left=0.08, right=0.97)

    colors = {"Strong": OK, "Adequate": OK_SOFT, "Fragile": MPR, "Weak": BAD}
    bars = ax.bar(hi["year"].astype(str), hi["score_0_100"], color=[colors.get(a, MUTED) for a in hi["assessment"]], width=0.62)
    ax.axhline(50, color=MUTED, lw=0.9, ls="--")
    ax.set_ylim(0, 75)
    ax.set_ylabel("Composite score (0–100)")
    for b, v in zip(bars, hi["score_0_100"]):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.4, f"{v:.0f}", ha="center", fontsize=9, fontweight="bold")
    title_block(
        fig,
        "Illustrative composite banking-health index",
        "Equal-weighted average of direction-adjusted z-scores for CAR, liquidity, NPLs and real credit growth. Not a regulatory score.",
        y_title=0.975,
        y_sub=0.912,
    )
    handles = [Patch(color=c, label=k) for k, c in colors.items()]
    ax.legend(handles=handles, loc="upper left", ncol=4, fontsize=8.5)
    source_note(fig, 0.005)
    save(fig, "07_composite_index.png")


def main():
    monthly, q, annual, npl = load()
    chart_ratio_dashboard(q, annual, npl)
    chart_policy_timeline(monthly, q)
    chart_heatmap()
    chart_credit(monthly, annual)
    chart_period_comparison()
    chart_risk_map(annual)
    chart_composite()


if __name__ == "__main__":
    main()

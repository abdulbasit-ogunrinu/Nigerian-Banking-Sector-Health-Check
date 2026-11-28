"""Build a self-contained HTML dashboard from the processed data and figures.

Embeds every chart as a base64 data URI so the file can be shared without the
figures folder. Reads outputs/tables/*.csv|json and outputs/figures/*.png.
Writes both outputs/dashboard.html and the GitHub Pages entry point index.html.
"""

import base64
import json
from pathlib import Path

import pandas as pd

from config import BASE, FIGURES, OUTPUTS, TABLES

FIG_ORDER = [
    ("01_ratio_dashboard.png", "Capital, liquidity and asset quality"),
    ("02_policy_timeline.png", "Monetary and regulatory policy"),
    ("03_indicator_heatmap.png", "Indicator heatmap"),
    ("04_credit_analysis.png", "Private-sector credit"),
    ("05_period_comparison.png", "Before and after 2023"),
    ("06_risk_map.png", "Buffer–risk map"),
    ("07_composite_index.png", "Composite health index"),
]


def b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


def fmt(v, digits=1):
    try:
        if pd.isna(v):
            return "—"
        return f"{float(v):,.{digits}f}"
    except (TypeError, ValueError):
        return str(v)


def pct(v, digits=2):
    try:
        if pd.isna(v):
            return "—"
        return f"{float(v):,.{digits}f}%"
    except (TypeError, ValueError):
        return str(v)


def status_class(s: str) -> str:
    s = str(s).lower()
    if s == "pass":
        return "ok"
    if s in {"breach", "fail"}:
        return "bad"
    return "watch"


def build() -> Path:
    facts = json.loads((TABLES / "key_facts.json").read_text(encoding="utf-8"))
    score = pd.read_csv(TABLES / "risk_scorecard.csv")
    periods = pd.read_csv(TABLES / "period_comparison.csv")
    index = pd.read_csv(TABLES / "composite_health_index.csv")

    # ---------------- cards
    cards = [
        ("Capital adequacy", f"{facts['car_latest']:.2f}%", f"2026 Q2 · minimum 10%", "ok",
         "Down from 15.25% in 2024"),
        ("Liquidity buffer", f"{facts['liquidity_latest']:.1f}%", "2026 Q2 · minimum 30%", "ok",
         "Liquid assets ÷ short-term liabilities"),
        ("NPL ratio", f"{facts['npl_latest']:.2f}%", "2026 Q1 · benchmark 5%", "bad",
         "Up from 4.87% in Dec 2024"),
        ("Policy rate", f"{facts['mpr_latest']:.2f}%", "MPR · Sep 2026", "watch",
         "Peak was 27.50% in Nov 2024"),
        ("Private credit", f"₦{facts['cps_latest_trn']:.1f}trn", f"{facts['cps_latest_period']}", "watch",
         f"{facts['cps_yoy_latest']:+.1f}% YoY"),
        ("Composite health", f"{facts['health_score_2025']:.0f}/100", "2025 · illustrative", "watch",
         "2024: 55.5 · 2015–22 avg: 48.5"),
    ]

    cards_html = "\n".join(
        f"""<div class="card {cls}">
              <div class="card-label">{label}</div>
              <div class="card-value">{value}</div>
              <div class="card-sub">{sub}</div>
              <div class="card-note">{note}</div>
            </div>"""
        for label, value, sub, cls, note in cards
    )

    # ---------------- scorecard rows
    score_rows = "\n".join(
        f"""<tr>
              <td>{r['indicator']}</td>
              <td class="num">{pct(r['latest'], 2)}</td>
              <td class="nowrap">{r['as_of']}</td>
              <td class="num">{pct(r['benchmark'], 1)}</td>
              <td><span class="pill {status_class(r['status'])}">{r['status']}</span></td>
              <td class="trend">{r['trend']}</td>
            </tr>"""
        for _, r in score.iterrows()
    )

    # ---------------- period table
    period_cols = ["CAR (%)", "Liquidity ratio (%)", "NPL ratio (%)", "MPR (%)", "CRR (%)",
                   "Nominal credit growth (%)", "Real credit growth (%)"]
    head = "".join(f"<th>{c}</th>" for c in period_cols)
    period_rows = "\n".join(
        "<tr><td>"
        + r["period"].replace("–", "–")
        + "</td>"
        + "".join(f'<td class="num">{fmt(r[c], 1)}</td>' for c in period_cols)
        + "</tr>"
        for _, r in periods.iterrows()
    )

    # ---------------- composite mini-table
    index_rows = "\n".join(
        f"<tr><td>{int(r['year'])}</td><td class='num'>{fmt(r['score_0_100'], 1)}</td>"
        f"<td>{r['assessment']}</td></tr>"
        for _, r in index.iterrows()
    )

    # ---------------- figures
    figures_html = []
    for i, (name, caption) in enumerate(FIG_ORDER, 1):
        p = FIGURES / name
        if not p.exists():
            continue
        figures_html.append(
            f"""<figure id="fig{i}">
                  <img src="data:image/png;base64,{b64(p)}" alt="{caption}">
                  <figcaption><span class="fignum">Figure {i}</span> {caption}</figcaption>
                </figure>"""
        )
    figures_html = "\n".join(figures_html)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Nigeria Banking Sector Health Check, 2015–2026</title>
<style>
  :root {{
    --bg:#1D1E1D; --surface:#292B29; --text:#ECEAE5; --accent:#B59A7A;
    --muted:#A7A69F; --line:#3D403C; --ok:#8FB49A; --bad:#C88079; --watch:var(--accent);
  }}
  * {{ box-sizing:border-box; }}
  html {{ scroll-behavior:smooth; }}
  body {{ margin:0; background:var(--bg); color:var(--text);
         font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
         line-height:1.55; }}
  .wrap {{ max-width:1180px; margin:0 auto; padding:0 24px 64px; }}
  header {{ background:linear-gradient(135deg,#1D1E1D 0%,#292B29 72%,#34302A 100%);
            color:var(--text); padding:56px 0 40px; margin-bottom:28px;
            border-bottom:1px solid var(--line); }}
  header .wrap {{ padding-bottom:0; }}
  .kicker {{ text-transform:uppercase; letter-spacing:.16em; font-size:12px; color:var(--accent); margin-bottom:10px; }}
  h1 {{ font-size:clamp(26px,4vw,44px); line-height:1.1; margin:0 0 14px; max-width:20ch; }}
  .lede {{ font-size:17px; max-width:72ch; color:var(--muted); margin:0; }}
  .q-label {{ text-transform:uppercase; letter-spacing:.14em; font-size:11.5px; color:var(--accent); margin:2px 0 8px; }}
  .question {{ font-size:19px; line-height:1.45; max-width:78ch; color:var(--text); margin:0; font-weight:500; }}
  .verdict {{ display:inline-block; margin-top:22px; padding:10px 16px; border-radius:999px;
              background:rgba(181,154,122,.12); border:1px solid rgba(181,154,122,.4);
              font-size:14px; font-weight:600; color:var(--text); }}
  .grid {{ display:grid; grid-template-columns:repeat(6,minmax(0,1fr)); gap:14px; margin:26px 0 8px; }}
  .card {{ background:var(--surface); border:1px solid var(--line); border-radius:14px; padding:16px 16px 14px;
           border-top:4px solid var(--muted); }}
  .card.ok {{ border-top-color:var(--ok); }}
  .card.bad {{ border-top-color:var(--bad); }}
  .card.watch {{ border-top-color:var(--watch); }}
  .card-label {{ font-size:12px; text-transform:uppercase; letter-spacing:.08em; color:var(--muted); }}
  .card-value {{ font-size:30px; font-weight:800; color:var(--text); margin:6px 0 2px; letter-spacing:-.02em; }}
  .card-sub {{ font-size:12.5px; color:var(--muted); }}
  .card-note {{ font-size:12px; color:var(--muted); opacity:.75; margin-top:6px; }}
  section {{ margin:38px 0; }}
  h2 {{ font-size:23px; color:var(--text); margin:0 0 6px; letter-spacing:-.01em; }}
  h2 .n {{ color:var(--accent); margin-right:8px; }}
  .sub {{ color:var(--muted); margin:0 0 18px; max-width:80ch; }}
  .panel {{ background:var(--surface); border:1px solid var(--line); border-radius:16px; padding:22px; }}
  .panel p:first-child {{ margin-top:0; }}
  .panel p:last-child {{ margin-bottom:0; }}
  .panel strong, .callout strong {{ color:var(--accent); }}
  table {{ width:100%; border-collapse:collapse; font-size:13.5px; }}
  th {{ text-align:left; font-size:11.5px; text-transform:uppercase; letter-spacing:.06em;
        color:var(--muted); border-bottom:2px solid var(--line); padding:9px 8px; }}
  td {{ padding:10px 8px; border-bottom:1px solid var(--line); vertical-align:top; }}
  tr:last-child td {{ border-bottom:none; }}
  .num {{ text-align:right; font-variant-numeric:tabular-nums; white-space:nowrap; }}
  .nowrap {{ white-space:nowrap; }}
  .trend {{ color:var(--muted); font-size:12.5px; }}
  .pill {{ display:inline-block; padding:2px 9px; border-radius:999px; font-size:11.5px; font-weight:700; }}
  .pill.ok {{ background:rgba(143,180,154,.16); color:var(--ok); }}
  .pill.bad {{ background:rgba(200,128,121,.16); color:var(--bad); }}
  .pill.watch {{ background:rgba(181,154,122,.16); color:var(--accent); }}
  figure {{ margin:26px 0; background:var(--surface); border:1px solid var(--line); border-radius:16px;
            padding:10px 10px 6px; overflow:hidden; }}
  figure img {{ width:100%; height:auto; display:block; border-radius:10px; }}
  figcaption {{ font-size:12.5px; color:var(--muted); padding:10px 8px 6px; }}
  .fignum {{ color:var(--accent); font-weight:700; margin-right:6px; }}
  .cols {{ display:grid; grid-template-columns:1fr 1fr; gap:18px; }}
  .callout {{ border-left:4px solid var(--accent); background:rgba(181,154,122,.07); padding:14px 16px; border-radius:0 10px 10px 0; }}
  .callout.warn {{ border-left-color:var(--bad); background:rgba(200,128,121,.07); }}
  ul.tight {{ margin:8px 0 0; padding-left:20px; }}
  ul.tight li {{ margin:6px 0; }}
  .foot {{ color:var(--muted); font-size:12px; margin-top:34px; border-top:1px solid var(--line); padding-top:16px; }}
  .foot code {{ color:var(--accent); }}
  .toc {{ display:flex; flex-wrap:wrap; gap:8px; margin:0 0 6px; }}
  .toc a {{ font-size:12.5px; text-decoration:none; color:var(--text); background:var(--surface);
            border:1px solid var(--line); padding:5px 10px; border-radius:999px; }}
  .toc a:hover {{ border-color:var(--accent); color:var(--accent); }}
  @media (max-width:1100px) {{ .grid {{ grid-template-columns:repeat(3,minmax(0,1fr)); }} }}
  @media (max-width:760px) {{ .cols {{ grid-template-columns:1fr; }} .grid {{ grid-template-columns:repeat(2,minmax(0,1fr)); }} }}
  @media print {{ body,header,figure,.card,.panel {{ -webkit-print-color-adjust:exact; print-color-adjust:exact; }} figure {{ break-inside:avoid; }} }}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <div class="kicker">Data analysis · 2015–2026</div>
    <h1>Nigeria's banking sector, 2015–2026</h1>
    <p class="q-label">The question</p>
    <p class="question">Is Nigeria's banking sector becoming more resilient, or are tighter
    monetary conditions, rising credit risks and changing economic conditions exposing
    weaknesses beneath the surface?</p>
    <div class="verdict">Verdict: more resilient on paper, more fragile underneath</div>
  </div>
</header>

<div class="wrap">
  <div class="toc">
    <a href="#fig1">Buffers</a><a href="#fig2">Policy</a><a href="#fig3">Heatmap</a>
    <a href="#fig4">Credit</a><a href="#fig5">Pre/post 2023</a><a href="#fig6">Risk map</a>
    <a href="#fig7">Index</a><a href="#scorecard">Scorecard</a><a href="#method">Method</a>
  </div>

  <div class="grid">
    {cards_html}
  </div>

  <section>
    <h2><span class="n">01</span>The short answer</h2>
    <div class="panel">
      <p>The sector passes the tests regulators run and fails the test the economy needs.
      CAR is 13.15% against a 10% minimum and the strict liquidity buffer is 65.4% against
      a 30% minimum. But NPLs have risen from 4.87% (Dec 2024) to <strong>9.94%</strong>
      (Mar 2026) — roughly twice the 5% benchmark — while NPLs net of provisions rose to
      17.72% of capital. Real credit to the private sector fell 21% in 2025, and net credit
      to government now accounts for about a third of total credit to the economy.</p>
      <p>The tightening cycle did not break the banks. It changed them: safer as balance
      sheets, less useful as intermediaries, and more tightly linked to the fiscal position.</p>
    </div>
  </section>

  {figures_html}

  <section id="scorecard">
    <h2><span class="n">02</span>Risk scorecard</h2>
    <p class="sub">Latest official observation against the applicable CBN threshold.
    "Watch" means no formal limit exists or the indicator is directional.</p>
    <div class="panel" style="overflow-x:auto">
      <table>
        <thead><tr><th>Indicator</th><th class="num">Latest</th><th>As of</th>
        <th class="num">Threshold</th><th>Status</th><th>Trend</th></tr></thead>
        <tbody>{score_rows}</tbody>
      </table>
    </div>
  </section>

  <section>
    <h2><span class="n">03</span>Before and after 2023</h2>
    <p class="sub">Period averages. The post-2023 period delivered a higher liquidity buffer,
    a slightly lower capital ratio and a collapse in real credit growth.</p>
    <div class="panel" style="overflow-x:auto">
      <table>
        <thead><tr><th>Period</th>{head}</tr></thead>
        <tbody>{period_rows}</tbody>
      </table>
    </div>
  </section>

  <section>
    <h2><span class="n">04</span>What to watch</h2>
    <div class="cols">
      <div class="callout warn">
        <strong>NPL formation in 2026.</strong> A move above 10% with provisions lagging
        would turn a capital problem into a solvency problem for weaker banks.
      </div>
      <div class="callout">
        <strong>Recapitalisation.</strong> Look for genuine equity, not revaluation gains
        or deferred-tax assets, by the March 2026 deadline.
      </div>
      <div class="callout">
        <strong>Credit after the cuts.</strong> Real credit growth turning positive would
        show transmission is working; another year of contraction confirms crowding out.
      </div>
      <div class="callout">
        <strong>Sovereign exposure.</strong> The government/private credit ratio and banks'
        holdings of FGN securities are now a first-order risk channel.
      </div>
    </div>
  </section>

  <section>
    <h2><span class="n">05</span>Composite index, year by year</h2>
    <p class="sub">Equal-weighted, direction-adjusted z-scores for CAR, liquidity, NPLs and
    real credit growth. Illustrative only — not a regulatory score.</p>
    <div class="panel" style="max-width:520px">
      <table>
        <thead><tr><th>Year</th><th class="num">Score (0–100)</th><th>Assessment</th></tr></thead>
        <tbody>{index_rows}</tbody>
      </table>
    </div>
  </section>

  <section id="method">
    <h2><span class="n">06</span>Method and caveats</h2>
    <div class="panel">
      <ul class="tight">
        <li><strong>Sources.</strong> CBN Money &amp; Credit Statistics; CBN Financial Stability
        Reports (Dec 2024, Jun 2025, Dec 2025); CBN Q1 2026 Economic Report; CBN MPC decisions;
        IMF Financial Soundness Indicators via World Bank Data360; World Bank WDI.</li>
        <li><strong>Frequency.</strong> CAR and liquidity quarterly; NPL annual/semi-annual;
        MPR, CRR and credit monthly. No interpolation of missing NPL quarters.</li>
        <li><strong>Definitions.</strong> CAR, the liquidity ratio and the CRR are kept distinct.
        The FSI liquidity measure (liquid assets ÷ short-term liabilities) is stricter than the
        CBN statutory ratio.</li>
        <li><strong>Credit.</strong> Jan–Feb 2026 are excluded as a reporting break (the stock
        jumps from ₦75.8trn to ₦93.7trn and March is missing). Nominal growth is deflated by CPI
        because naira depreciation revalued FX loans in 2023–24.</li>
        <li><strong>Inference.</strong> Event windows and correlations are descriptive; policy
        timing is not treated as proof of causation.</li>
        <li><strong>Coverage.</strong> Industry aggregates only; 2026 is partial (FSI to Q2,
        credit to September).</li>
      </ul>
    </div>
  </section>

  <div class="foot">
    Built with Python, Pandas, NumPy and Matplotlib. Full write-up in
    <code>outputs/report.md</code>; data notes in <code>data/raw/sources.md</code>.
  </div>
</div>
</body>
</html>
"""
    out = OUTPUTS / "dashboard.html"
    out.write_text(html, encoding="utf-8")
    print("wrote", out, f"({out.stat().st_size/1e6:.2f} MB)")

    index = BASE / "index.html"
    index.write_text(html, encoding="utf-8")
    print("wrote", index, f"({index.stat().st_size/1e6:.2f} MB)")
    return out


if __name__ == "__main__":
    build()

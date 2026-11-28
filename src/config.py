"""Shared configuration for the Nigerian banking-sector health check."""

from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DATA_RAW = BASE / "data" / "raw"
DATA_PROC = BASE / "data" / "processed"
FIGURES = BASE / "outputs" / "figures"
TABLES = BASE / "outputs" / "tables"
OUTPUTS = BASE / "outputs"

for _p in (DATA_RAW, DATA_PROC, FIGURES, TABLES, OUTPUTS):
    _p.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- palette
# Core palette requested for the dashboard.
BACKGROUND = "#1D1E1D"
SURFACE = "#292B29"
TEXT = "#ECEAE5"
ACCENT = "#B59A7A"

# Supporting tones derived from the core palette, kept muted so the accent
# stays dominant and the charts remain readable on dark surfaces.
MUTED = "#A7A69F"
SOFT_TEXT = "#C8C6BF"
LINE = "#3D403C"
GRID = "#353833"

OK = "#8FB49A"
OK_SOFT = "#A9C8A5"
WATCH = ACCENT
BAD = "#C88079"
NOMINAL = "#5F7078"

LIQUIDITY = "#87A9A2"
MPR = "#CBA66F"
CRR = "#9C8CAE"
CREDIT = "#9EB6C7"
REAL_CREDIT = "#7E9AA5"

COLORS = {
    "car": ACCENT,
    "liquidity": LIQUIDITY,
    "npl": BAD,
    "mpr": MPR,
    "crr": CRR,
    "credit": CREDIT,
    "growth": CREDIT,
    "real_growth": REAL_CREDIT,
}

# ---------------------------------------------------------------- regimes
REGIMES = [
    ("2015-01-01", "2022-12-31", "Pre-tightening\n(2015–2022)", "#4A4E49"),
    ("2023-01-01", "2023-12-31", "Transition\n(2023)", "#6A5B45"),
    ("2024-01-01", "2024-12-31", "Aggressive tightening\n(2024)", "#6C4945"),
    ("2025-01-01", "2025-12-31", "Peak & pivot\n(2025)", "#476056"),
    ("2026-01-01", "2026-12-31", "Easing\n(2026)", "#4A5665"),
]

# ---------------------------------------------------------------- policy events
# Effective dates of MPC decisions that changed the MPR and/or CRR.
# CRR is the single/harmonised rate for deposit money banks. Before May 2015
# the CBN operated a split CRR (20% private / 75% public); 20% is used here.
POLICY_EVENTS = [
    ("2015-01-01", 13.00, 20.00, "anchor", "MPR 13.0%; CRR 20% private / 75% public"),
    ("2015-05-19", 13.00, 31.00, "CRR", "CRR harmonised at 31%"),
    ("2015-09-22", 13.00, 25.00, "CRR", "CRR cut to 25%"),
    ("2015-11-24", 11.00, 20.00, "MPR, CRR", "MPR cut to 11%; CRR cut to 20%"),
    ("2016-03-22", 12.00, 22.50, "MPR, CRR", "MPR raised to 12%; CRR to 22.5%"),
    ("2016-07-26", 14.00, 22.50, "MPR", "MPR raised to 14%"),
    ("2019-03-26", 13.50, 22.50, "MPR", "MPR cut to 13.5%"),
    ("2020-01-24", 13.50, 27.50, "CRR", "CRR raised to 27.5%"),
    ("2020-05-28", 12.50, 27.50, "MPR", "MPR cut to 12.5%"),
    ("2020-09-22", 11.50, 27.50, "MPR", "MPR cut to 11.5%"),
    ("2022-05-24", 13.00, 27.50, "MPR", "MPR raised to 13.0%"),
    ("2022-07-19", 14.00, 27.50, "MPR", "MPR raised to 14.0%"),
    ("2022-09-27", 15.50, 32.50, "MPR, CRR", "MPR to 15.5%; CRR to 32.5%"),
    ("2022-11-22", 16.50, 32.50, "MPR", "MPR to 16.5%"),
    ("2023-01-24", 17.50, 32.50, "MPR", "MPR to 17.5%"),
    ("2023-03-21", 18.00, 32.50, "MPR", "MPR to 18.0%"),
    ("2023-05-24", 18.50, 32.50, "MPR", "MPR to 18.5%"),
    ("2023-07-25", 18.75, 32.50, "MPR", "MPR to 18.75%"),
    ("2024-02-27", 22.75, 45.00, "MPR, CRR", "MPR to 22.75%; CRR to 45%"),
    ("2024-03-26", 24.75, 45.00, "MPR", "MPR to 24.75%"),
    ("2024-05-21", 26.25, 45.00, "MPR", "MPR to 26.25%"),
    ("2024-07-23", 26.75, 45.00, "MPR", "MPR to 26.75%"),
    ("2024-09-24", 27.25, 50.00, "MPR, CRR", "MPR to 27.25%; CRR to 50%"),
    ("2024-11-26", 27.50, 50.00, "MPR", "MPR to 27.50% (peak)"),
    ("2025-09-23", 27.00, 45.00, "MPR, CRR", "MPR cut to 27.0%; CRR cut to 45%"),
    ("2026-02-24", 26.50, 45.00, "MPR", "MPR cut to 26.5%"),
    ("2026-09-22", 23.00, 45.00, "MPR", "MPR cut to 23.0%"),
]

# Major events used in the timeline / event windows
KEY_EVENTS = {
    "2023-06-14": "FX liberalisation\n(naira float)",
    "2024-02-27": "MPR 22.75%\nCRR 45%",
    "2024-09-24": "MPR 27.25%\nCRR 50%",
    "2024-11-26": "MPR peak\n27.50%",
    "2025-09-23": "First cut\nMPR 27.0%",
    "2026-09-22": "MPR 23.0%",
}

# ---------------------------------------------------------------- thresholds
THRESHOLDS = {
    "car_min": 10.0,          # CBN minimum, national banks
    "car_intl": 15.0,         # CBN minimum, international banks
    "liquidity_min": 30.0,    # CBN regulatory liquidity ratio
    "npl_max": 5.0,           # CBN prudential benchmark
}

# ---------------------------------------------------------------- NPL history
# Annual NPL ratio: World Bank / IMF FSI series (CBN-derived) 2015-2024,
# CBN Financial Stability Report (Dec 2025) for 2025.
NPL_ANNUAL = [
    (2015, 4.8609, "World Bank / IMF FSI"),
    (2016, 12.8151, "World Bank / IMF FSI"),
    (2017, 14.8096, "World Bank / IMF FSI"),
    (2018, 11.6745, "World Bank / IMF FSI"),
    (2019, 6.0347, "World Bank / IMF FSI"),
    (2020, 6.0245, "World Bank / IMF FSI"),
    (2021, 4.9338, "World Bank / IMF FSI"),
    (2022, 4.0149, "World Bank / IMF FSI"),
    (2023, 4.3834, "World Bank / IMF FSI"),
    (2024, 4.8749, "World Bank / IMF FSI"),
    (2025, 8.12, "CBN Financial Stability Report, Dec 2025"),
]

# Higher-frequency NPL observations reported in CBN Financial Stability Reports
NPL_POINTS = [
    ("2022-06-30", 4.95, "CBN FSR Dec 2024"),
    ("2022-12-31", 4.21, "CBN FSR Dec 2024"),
    ("2023-06-30", 4.14, "CBN FSR Dec 2024"),
    ("2023-12-31", 4.34, "CBN FSR Dec 2024"),
    ("2024-06-30", 4.12, "CBN FSR Dec 2024"),
    ("2024-12-31", 4.87, "CBN FSR Dec 2024"),
    ("2025-06-30", 5.76, "CBN FSR Dec 2025"),
    ("2025-12-31", 8.12, "CBN FSR Dec 2025"),
    ("2026-03-31", 9.94, "CBN Q1 2026 Economic Report"),
]

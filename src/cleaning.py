"""Cleaning rules, category mappings and a step-by-step cleaning log.

Kept outside the notebook so the rules are defined once, are easy to review,
and the same mapping can be reused by later notebooks or the dashboard.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field, asdict
from pathlib import Path

import numpy as np
import pandas as pd

# ------------------------------------------------------------------ categories
# 24 raw labels -> 16 compass points + Calm + Variable
WIND_DIRECTION_MAP = {
    "CALM": "Calm", "Calm": "Calm",
    "VAR": "Variable", "Variable": "Variable",
    "North": "N", "South": "S", "East": "E", "West": "W",
}

# Ordered rules: the first matching pattern decides the family.
WEATHER_FAMILY_RULES = [
    ("Thunderstorm / Severe", r"thunder|t-storm|tornado|funnel|squall"),
    ("Snow / Ice",            r"snow|sleet|ice pellets|wintry|freezing rain|freezing drizzle|hail"),
    ("Rain",                  r"rain|drizzle|shower"),
    ("Fog / Haze / Smoke",    r"fog|mist|haze|smoke|dust|sand|ash"),
    ("Cloudy",                r"cloud|overcast"),
    ("Clear",                 r"fair|clear"),
]
WEATHER_FAMILY_ORDER = [name for name, _ in WEATHER_FAMILY_RULES]

# Labels that look like a category but actually mean "no information".
DISGUISED_MISSING = {"Weather_Condition": ["N/A Precipitation"]}


def weather_family(label: str | float) -> str | float:
    if not isinstance(label, str):
        return np.nan
    low = label.lower()
    for name, pattern in WEATHER_FAMILY_RULES:
        if re.search(pattern, low):
            return name
    return "Other"


def weather_intensity(label: str | float) -> str | float:
    """Light / Moderate / Heavy for precipitation and storms; NaN for clear, cloudy or fog/haze."""
    fam = weather_family(label)
    if not isinstance(fam, str) or fam not in ("Rain", "Snow / Ice", "Thunderstorm / Severe"):
        return np.nan
    if label.startswith("Light"):
        return "Light"
    if label.startswith("Heavy"):
        return "Heavy"
    return "Moderate"


# ------------------------------------------------------------------ outliers
# Physically possible ranges. Values outside are recording errors -> set to NaN.
PLAUSIBLE = {
    "Temperature(F)":    (-50, 130),   # US records: -80 F (AK, not in data) to 134 F (Death Valley)
    "Humidity(%)":       (1, 100),
    "Pressure(in)":      (19, 32),     # highest US stations ~20 inHg, sea level ~28-31
    "Wind_Speed(mph)":   (0, 100),     # sustained 100+ mph only in major hurricanes
    "Precipitation(in)": (0, 5),       # hourly; the 9.9-10.0 cluster is a placeholder value
}
VISIBILITY_CAP_MI = 10                 # US ASOS/METAR report "10" meaning "10 miles or more"
MAX_DURATION_H = 24                    # 99.5% of incidents clear in < 21 h

# Highway-type roads: interstates, US / state routes, freeways, expressways, highways, turnpikes, parkways.
HIGHWAY_PATTERN = (r"^(?:Interstate|US Highway|State Route|SR-|US-)|\bI-\d"
                   r"|\b(?:Hwy|Highway|Fwy|Freeway|Expy|Expressway|Tpke|Turnpike|Pkwy|Parkway|Byp|Bypass)\b")


# ------------------------------------------------------------------ cleaning log
@dataclass
class Step:
    step: str
    columns: str
    problem: str
    action: str
    justification: str
    rows_before: int
    rows_after: int
    cols_before: int
    cols_after: int
    values_changed: int = 0


@dataclass
class CleaningLog:
    steps: list[Step] = field(default_factory=list)

    def add(self, before: tuple[int, int], after: pd.DataFrame, *, step: str, columns: str,
            problem: str, action: str, justification: str, values_changed: int = 0) -> None:
        s = Step(step, columns, problem, action, justification,
                 before[0], after.shape[0], before[1], after.shape[1], int(values_changed))
        self.steps.append(s)
        print(f"[{len(self.steps):>2}] {step}: rows {s.rows_before:,} -> {s.rows_after:,}, "
              f"cols {s.cols_before} -> {s.cols_after}, values changed {s.values_changed:,}")

    def to_frame(self) -> pd.DataFrame:
        out = pd.DataFrame([asdict(s) for s in self.steps])
        out.index = range(1, len(out) + 1)
        out["rows_removed"] = out["rows_before"] - out["rows_after"]
        return out

    def to_markdown(self) -> str:
        t = self.to_frame()
        head = ("| # | Step | Column(s) | Problem found (before) | Action taken | Justification "
                "| Rows before → after | Cols before → after | Values changed |\n"
                "|---|---|---|---|---|---|---|---|---|\n")
        rows = []
        for i, r in t.iterrows():
            cells = [str(i), r.step, r.columns, r.problem, r.action, r.justification,
                     f"{r.rows_before:,} → {r.rows_after:,}", f"{r.cols_before} → {r.cols_after}",
                     f"{r.values_changed:,}"]
            rows.append("| " + " | ".join(c.replace("|", "/") for c in cells) + " |")
        return head + "\n".join(rows) + "\n"

    def write(self, path: Path, notes: str = "") -> None:
        text = ("# Cleaning & Transformation Log\n\n"
                "Generated automatically by `notebooks/02_cleaning_wrangling.ipynb`, so it always matches the code.\n"
                "Issues were identified in `notebooks/01_load_and_profile.ipynb` (section 10). "
                "Before/after figures: `reports/figures/02_*.png`.\n\n"
                + self.to_markdown() + "\n" + notes)
        Path(path).write_text(text, encoding="utf-8")

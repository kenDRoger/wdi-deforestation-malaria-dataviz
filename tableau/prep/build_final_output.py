#!/usr/bin/env python3
"""Build data/processed/FInal_output.csv from data/raw, without Tableau Prep.

Run from the repository root:

    python3 tableau/prep/build_final_output.py

Output schema matches what tableau/Course-Project.twb expects from its text
connection (its 17 columns, exact names) plus Forest Lost 1Yr, which the Prep
flow also outputs. Years 1999-2023 are kept on purpose:
the 2000 forest-loss value needs the 1999 forest area. Missing cells are written as empty, never zero. Aggregate World Bank
entities are kept but flagged IsAggregate=true.
"""

from __future__ import annotations

import logging
import sys
from functools import reduce
from pathlib import Path

import numpy as np
import pandas as pd
import xlrd

logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stdout)
log = logging.getLogger("build_final_output")

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed" / "FInal_output.csv"

FILES = {
    "Forest area (% of land area)": "API_AG.LND.FRST.ZS_DS2_en_excel_v2_34874.xls",
    "Land area (sq. km)": "API_AG.LND.TOTL.K2_DS2_en_excel_v2_36115.xls",
    "Incidence of malaria (per 1,000 population at risk)": "API_SH.MLR.INCD.P3_DS2_en_excel_v2_37518.xls",
    "Population, total": "API_SP.POP.TOTL_DS2_en_excel_v2_290931.xls",
    "Rural population (% of total population)": "API_SP.RUR.TOTL.ZS_DS2_en_excel_v2_36872.xls",
}
YEARS = [str(y) for y in range(1960, 2026)]
YEAR_MIN, YEAR_MAX = 1999, 2023

# Column order follows the workbook's text connection; Forest Lost 1Yr sits
# with the forest measures, mirroring the Prep flow's output layout. Tableau
# binds text-connection fields by header name, not position.
COLUMNS = [
    "Forest Area (sq. km)",
    "Forest Lost 1Yr",
    "Rural Population Density (per sq. km of land area)",
    "Rural Population",
    "Land area (sq. km)",
    "Incidence of malaria (per 1,000 population at risk)",
    "Population, total",
    "Forest area (% of land area)",
    "Year",
    "Rural population (% of total population)",
    "Indicator Code",
    "Country Name",
    "Country Code",
    "Country Code-1",
    "Region",
    "IsAggregate",
    "IncomeGroup",
    "TableName",
]


def load_indicator(path: Path, name: str) -> pd.DataFrame:
    """Read one WDI payload's Data sheet into long form: code, name, year, <indicator>."""
    sheet = xlrd.open_workbook(str(path)).sheet_by_name("Data")
    header = [sheet.cell_value(3, c) for c in range(sheet.ncols)]
    year_cols = [c for c, h in enumerate(header) if str(h) in YEARS]
    rows = []
    for r in range(4, sheet.nrows):
        code = sheet.cell_value(r, 1)
        if not code:
            continue
        country = sheet.cell_value(r, 0)
        for c in year_cols:
            value = sheet.cell_value(r, c)
            if value == "" or value is None:
                continue
            rows.append((code, country, int(float(header[c])), float(value)))
    return pd.DataFrame(rows, columns=["Country Code", "Country Name", "Year", name])


def load_metadata(path: Path) -> pd.DataFrame:
    """Country metadata sheet: Region, IncomeGroup; blank Region marks an aggregate."""
    sheet = xlrd.open_workbook(str(path)).sheet_by_name("Metadata - Countries")
    rows = [
        {
            "Country Code": sheet.cell_value(r, 0),
            "Region": sheet.cell_value(r, 1),
            "IncomeGroup": sheet.cell_value(r, 2),
        }
        for r in range(1, sheet.nrows)
    ]
    return pd.DataFrame(rows)


def add_forest_lost(df: pd.DataFrame) -> pd.DataFrame:
    """Bake annual net forest loss into the output, mirroring the Tableau Prep flow's
    MultiRowCalc node — but with the workbook's stricter year-contiguity guard: a
    loss value is only written when the previous row is exactly Year - 1 and both
    forest areas are non-null. Missing stays missing; it is never zero."""
    df = df.sort_values(["Country Code", "Year"])
    prev_area = df.groupby("Country Code")["Forest Area (sq. km)"].shift(1)
    prev_year = df.groupby("Country Code")["Year"].shift(1)
    contiguous = prev_year == df["Year"] - 1
    df["Forest Lost 1Yr"] = prev_area - df["Forest Area (sq. km)"]
    df.loc[~(contiguous & prev_area.notna() & df["Forest Area (sq. km)"].notna()), "Forest Lost 1Yr"] = np.nan
    return df


def drop_empty_countries(df: pd.DataFrame) -> pd.DataFrame:
    """Mirror the Prep flow's Clean node: drop countries with no valid observation in
    any of forest %, malaria, rural %, or land area. Currently a no-op on this data
    (every entity reports something); kept as a safety net so the CSV and a
    re-run of the Prep flow agree on row membership."""
    observed = [
        "Forest area (% of land area)",
        "Incidence of malaria (per 1,000 population at risk)",
        "Rural population (% of total population)",
        "Land area (sq. km)",
    ]
    valid = df.groupby("Country Name")[observed].transform(lambda g: g.notna()).sum(axis=1)
    keep = df["Country Name"].map(df.groupby("Country Name")[observed].apply(lambda g: g.notna().sum().sum()) > 0)
    dropped = sorted(set(df.loc[~keep, "Country Name"]))
    if dropped:
        log.info(f"  dropped {len(dropped)} countries with no valid data: {', '.join(dropped)}")
    return df[keep].copy()


def main() -> int:
    frames = [load_indicator(RAW / path, name) for name, path in FILES.items()]
    panel = reduce(lambda a, b: a.merge(b, on=["Country Code", "Country Name", "Year"], how="outer"), frames)
    meta = load_metadata(RAW / FILES["Forest area (% of land area)"])
    panel = panel.merge(meta, on="Country Code", how="left")

    # Derived measures, same formulas as the Tableau Prep flow.
    panel["Forest Area (sq. km)"] = panel["Forest area (% of land area)"] * panel["Land area (sq. km)"] / 100
    panel["Rural Population"] = panel["Population, total"] * panel["Rural population (% of total population)"] / 100
    panel["Rural Population Density (per sq. km of land area)"] = panel["Rural Population"] / panel["Land area (sq. km)"]

    panel = panel[(panel.Year >= YEAR_MIN) & (panel.Year <= YEAR_MAX)].copy()
    panel = drop_empty_countries(panel)
    panel["IsAggregate"] = np.where(panel.Region == "", "true", "false")
    # Join artifacts the workbook's connection still references.
    panel["Indicator Code"] = ""
    panel["Country Code-1"] = panel["Country Code"]
    panel["TableName"] = "FInal_output"
    panel = add_forest_lost(panel)

    out = panel[COLUMNS]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT, index=False, na_rep="")

    real = panel[panel.IsAggregate == "false"]
    log.info(f"wrote {len(out)} rows to {OUT.relative_to(ROOT)}")
    log.info(f"  entities {panel['Country Code'].nunique()} (aggregates {(panel.IsAggregate == 'true').sum()})")
    log.info(f"  real-entity rows {len(real)}, years {YEAR_MIN}-{YEAR_MAX}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

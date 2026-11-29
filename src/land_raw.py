"""Landing step: copy every raw export into data/raw/landing/*.parquet AS TEXT (no renaming, no typing, no cleaning),
so that all the cleaning is visible in sql/01_staging.sql. Same role as the 'Source' step of a Power Query query.
Run: python src/land_raw.py
"""
from __future__ import annotations

import pandas as pd

from common import RAW

LAND = RAW / "landing"
LAND.mkdir(parents=True, exist_ok=True)
for f in sorted(RAW.glob("production_export_*.xlsx")):
    df = pd.read_excel(f, dtype=str, engine="openpyxl").fillna("")
    df.to_parquet(LAND / f"{f.stem}.parquet", index=False)
    print(f"  {f.name}: {df.shape}")
for name, sep in [("billing_export", ";"), ("payroll_activity", ","), ("engagements", ","), ("deadlines", ","), ("clients", ","),
                  ("staff", ","), ("training", ","), ("report_usage", ","), ("managers", ",")]:
    df = pd.read_csv(RAW / f"{name}.csv", sep=sep, dtype=str, keep_default_na=False, encoding="utf-8")
    df.to_parquet(LAND / f"{name}.parquet", index=False)
    print(f"  {name}.csv: {df.shape}")

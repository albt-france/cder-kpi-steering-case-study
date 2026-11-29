"""Rebuild everything from scratch, in order. Run from the repository root: python run_all.py
Collects only what is missing (cached in data/raw/), then: simulation, landing, SQL + tests, leakage demo, truth check,
second implementation, Power BI project, key numbers, Excel pack, documents, dashboard, PDF, README and notebook.
Stops at the first failure."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STEPS = [
    "src/collect_public.py",      # public data (polite, cached; keeps existing files if offline)
    "src/simulate_firm.py",       # SIMULATED exports of the fictional firm, seed 42 -> data/raw/
    "src/land_raw.py",            # raw files landed as text
    "src/run_sql.py",             # sql/01..07 + 99_tests.sql -> data/output, data/sim
    "src/churn_leakage.py",       # M7: churn score with / without the leaking field
    "src/compare_truth.py",       # the 8 planted events found from the outputs
    "src/validate_model.py",      # pandas re-implementation of the DAX measures vs SQL reference values
    "tools/build_pbip.py",        # powerbi/CDERCaseStudy.pbip (TMDL + PBIR, RLS)
    "src/key_numbers.py",
    "src/build_workbook.py",      # excel/site_kpi_pack.xlsx
    "src/build_docs.py",
    "src/build_dashboard.py",     # site/dashboard/index.html + docs/img capture
    "src/build_pdf.py",           # site/report/cder_kpi_steering_case_study.pdf
    "src/build_readme.py",
    "notebooks/build_notebook.py",
]
env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
for step in STEPS:
    print(f"== {step}", flush=True)
    if subprocess.run([sys.executable, step], cwd=ROOT, env=env).returncode:
        sys.exit(f"failed: {step}")
print("all steps done")

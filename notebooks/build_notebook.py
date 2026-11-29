"""Build and execute notebooks/cder_case_study.ipynb (short outputs; reads data/output and data/public).
Run from the repository root: python notebooks/build_notebook.py
"""
from __future__ import annotations

import json
from pathlib import Path

import nbformat
from nbconvert.preprocessors import ExecutePreprocessor

ROOT = Path(__file__).resolve().parents[1]
NB = ROOT / "notebooks" / "cder_case_study.ipynb"
md, code = nbformat.v4.new_markdown_cell, nbformat.v4.new_code_cell
cells = [
    md("# CDER: a first-year data plan for a 19-site accounting and advisory firm\n"
       "Independent case study based on public data · not affiliated with or endorsed by CDER.\n\n"
       "**Part 1 is PUBLIC DATA** about CDER and its territory. **Parts 2-7 are SIMULATED**: a fictional multi-site accounting "
       "and advisory firm of similar scale, never CDER. Every number below is read from `data/output/` (built by `python run_all.py`)."),
    code("import warnings; warnings.filterwarnings('ignore')\nimport json, pandas as pd\nfrom pathlib import Path\n"
         "ROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()\nO = ROOT / 'data' / 'output'\n"
         "o = lambda n, **kw: pd.read_csv(O / f'{n}.csv', **kw)\nK = json.loads((O / 'key_numbers.json').read_text(encoding='utf-8'))\n"
         "pd.set_option('display.width', 140); pd.set_option('display.max_columns', 12)"),
    md("## 1. Real context (PUBLIC DATA)\nCDER's 19 agencies by department, active accounting legal units (SIRENE counts, no names) and "
       "business creations (INSEE). No cause is attributed to changes in public series."),
    code("o('public_dept', dtype={'dept': str})[['dept', 'dept_name', 'cder_agencies', 'accounting_units', 'creations_2025', 'units_per_10k_creations']].round(1)"),
    code("o('public_eurostat').set_index('year').round(1)  # France, NACE M69.2 (Eurostat SBS)"),
    md("## 2. Source inventory and data quality (SIMULATED, M1)\nNine sources from three tools and registers; every cleaning rule is in "
       "`sql/01_staging.sql`. The database merge left clients under two IDs."),
    code("o('client_ids')"),
    code("t = o('tests'); print(f\"{t.passed.sum()} / {len(t)} SQL checks pass\"); t.head(8)"),
    code("o('month_close')[['month_start', 'missing_on_5th', 'missing_on_10th']].tail(3).round(3)  # -> month closed on the 10th"),
    md("## 3. Steering KPIs (SIMULATED, M2-M3)\nReference values computed in SQL, reproduced from the Power BI model tables by a second implementation."),
    code("v = o('validation'); print(f\"{v.match.sum()} / {len(v)} reference values reproduced\"); v[['kpi_id', 'context', 'sql', 'pandas', 'match']].head(10).round(4)"),
    md("## 4. Performance levers (SIMULATED, M4)\n### WIP: Site 07 vs the firm (WIP is seasonal: compare in the same month)"),
    code("w = o('wip_site'); w[w.site.isin(['All sites', 'Site 07'])].pivot(index='month_start', columns='site', values='wip_days').loc['2026-01-01':].round(0)"),
    md("### Realisation: mix effect (Simpson's paradox)"),
    code("o('simpson').round(4)"),
    md("### Fee indexation applied or not (2026 vs 2025, same engagements)"),
    code("i = o('indexation'); i[i.indexation == 'not applied'].round(3)"),
    code("o('indexation_gap').round(0)"),
    md("### DSO by segment"),
    code("d = o('dso_segment'); d[d.month_start.isin(['2025-10-01', '2026-10-01'])].pivot(index='segment', columns='month_start', values='dso').round(1)"),
    md("## 5. The December false signal\nMonth-on-month +38 % in December 2025, but year-on-year and rolling-12-month growth are normal: "
       "year-end fixed-fee balance invoices. Classified **not escalated**."),
    code("dec = o('december'); dec[dec.month_start.isin(['2024-12-01', '2025-11-01', '2025-12-01'])][['month_start', 'billed', 'billed_mom', 'billed_yoy', 'billed_r12_yoy']].round(3)"),
    code("o('signals')[['signal', 'entity', 'period', 'classification']]"),
    md("## 6. Adoption (SIMULATED, M5)"),
    code("o('adoption_coaching').round(2)"),
    md("## 7. Data and AI backlog: a leak caught (SIMULATED, M7)\nNo LLM is called. A churn score that uses `termination_reason` "
       "(filled only after a client leaves) looks perfect; without it, it is modest."),
    code("o('churn_leakage')[['model', 'auc', 'precision_top_decile', 'base_rate']].round(3)"),
    code("tc = o('truth_check'); print(f\"{tc.found.sum()} / {len(tc)} planted events found from the outputs\"); tc[['event_id', 'found', 'evidence']]"),
]
nb = nbformat.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                                                      "language_info": {"name": "python"}})
ExecutePreprocessor(timeout=300, kernel_name="python3").preprocess(nb, {"metadata": {"path": str(ROOT / "notebooks")}})
for c in nb.cells:  # no execution timestamps
    c.get("metadata", {}).pop("execution", None)
nbformat.write(nb, NB)
txt = NB.read_text(encoding="utf-8")
assert "Users" not in txt, "a local path leaked into the notebook outputs"
print(f"notebooks/{NB.name}: {len(cells)} cells executed")

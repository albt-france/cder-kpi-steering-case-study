"""Write README.md and site/index.html (GitHub Pages home) from the key numbers. Run: python src/build_readme.py"""
from __future__ import annotations

from common import AI, FICT, FOOT, OFFER_URL, PAGES_URL, PDF_NAME, ROOT, SITE, TITLE, key_numbers

K = key_numbers()
results = [
    f"**{K['events']} planted issues found** from the outputs alone, including a December 2025 jump of {K['dec_mom']} vs November that was seasonal "
    f"(YoY {K['dec_yoy']}) and is classified *not escalated*.",
    f"**Site 07 holds {K['wip_s07_oct26']} of unbilled WIP** vs {K['wip_firm_oct26']} for the firm after 3 departures not replaced "
    f"(about {K['wip_excess']} of time not invoiced); WIP is judged against the firm because it is seasonal.",
    f"**Realisation up {K['simpson_total']} in total while every service line fell** ({K['simpson_lines']}): a mix effect towards payroll, "
    "not an efficiency gain.",
    f"**{K['validation']} reference values proven twice** (SQL and the Power BI model tables), {K['tests']} SQL checks, and a churn score whose "
    f"perfect AUC ({K['auc_leak']}) was a leak: honest score {K['auc_clean']}.",
]
readme = f"""# {TITLE}

**[Read the report (PDF)]({PAGES_URL}/report/{PDF_NAME}) · [Open the interactive dashboard]({PAGES_URL}/dashboard/)**

<sub>Backup links in the repository: [`site/report/{PDF_NAME}`](site/report/{PDF_NAME}) · [`site/dashboard/index.html`](site/dashboard/index.html)</sub>

How would a first data analyst at a multi-site accounting association structure the data, define the steering KPIs with the
direction and the CFO office, ship a reliable Power BI model, find the real performance levers and get managers to use the
indicators, without being fooled by seasonality and data quality?

- **Real part (PUBLIC DATA):** CDER's published facts (as stated by CDER in its job offer of 17 Nov 2026), its 19 agencies over 6
  departments, accounting units and business creations per department (SIRENE, INSEE) and the French accounting market (Eurostat).
- **Simulated part (SIMULATED):** {FICT}, with messy exports of three tools and 8 hidden events. It is never presented as CDER and
  uses no CDER internal data.

## Key results (simulated firm)
""" + "\n".join(f"{i}. {r}" for i, r in enumerate(results, 1)) + f"""

![Dashboard, Performance drivers tab (SIMULATED data)](docs/img/dashboard_drivers.png)

## What is inside, mission by mission

| Mission of the offer | Deliverable |
|---|---|
| M1 identify, collect, structure | [`docs/data_inventory.md`](docs/data_inventory.md), [`docs/data_issues_log.md`](docs/data_issues_log.md), [`sql/01_staging.sql`](sql/01_staging.sql), [`sql/02_client_mapping.sql`](sql/02_client_mapping.sql) |
| M2 steering KPIs | [`docs/kpi_dictionary.md`](docs/kpi_dictionary.md) (15 KPIs, DAX + SQL, owners, thresholds, traps), [`sql/04_kpis_monthly.sql`](sql/04_kpis_monthly.sql) |
| M3 Power BI | [`powerbi/CDERCaseStudy.pbip`](powerbi/) (TMDL + PBIR, star schema, 31 measures, RLS 'Site manager', 4 pages), [`tests/dax_validation.dax`](tests/dax_validation.dax), [`excel/site_kpi_pack.xlsx`](excel/site_kpi_pack.xlsx) |
| M4 performance levers | [`sql/05_drivers.sql`](sql/05_drivers.sql) (WIP, mix vs rate, indexation, DSO, signal triage), [`docs/decision_memo.md`](docs/decision_memo.md) |
| M5 help managers | [`docs/manager_guide.md`](docs/manager_guide.md), [`docs/runbook_month_end.md`](docs/runbook_month_end.md), [`sql/06_adoption.sql`](sql/06_adoption.sql) |
| M6 value from data | [`docs/data_value_plan.md`](docs/data_value_plan.md) (12 months, measurable success criteria) |
| M7 data and AI | [`docs/ai_use_cases.md`](docs/ai_use_cases.md) (scored backlog, guardrails, leakage demonstrated by [`src/churn_leakage.py`](src/churn_leakage.py)) |

Also: one notebook ([`notebooks/cder_case_study.ipynb`](notebooks/cder_case_study.ipynb)), assumptions ([`docs/assumptions.md`](docs/assumptions.md)).

## Methods
1. **Collect** public data politely ([`src/collect_public.py`](src/collect_public.py)): neutral User-Agent, at most 1 request per second,
   disk cache, HTTP codes logged in [`data/public/collection_log.csv`](data/public/collection_log.csv); no blocked site retried.
2. **Simulate** the fictional firm ([`src/simulate_firm.py`](src/simulate_firm.py), seed 42): 4 zone production exports with different
   layouts, a French-format billing export, payroll, engagement letters, deadlines, client master, HR (no names), training, report usage.
3. **Land, clean and model in DuckDB SQL** ([`sql/`](sql/)): staging, ID mapping, facts, KPIs with window functions, drivers, adoption,
   public context, {K['tests']} tests.
4. **Prove**: a second implementation in pandas recomputes {K['validation']} reference values from the tables Power BI loads
   ([`src/validate_model.py`](src/validate_model.py)); the 8 planted events are found from the outputs ([`src/compare_truth.py`](src/compare_truth.py)).
5. **Deliver**: Power BI project generated as TMDL/PBIR ([`tools/build_pbip.py`](tools/build_pbip.py)), Excel pack with live formulas and a
   Controls tab, 5-tab dashboard, 7-page PDF, documents.

**AI note.** {AI}

## How to re-run
```
pip install -r requirements.txt
python run_all.py
```
`run_all.py` collects only what is missing from the cache, regenerates the simulated exports, runs the SQL and its tests, the checks, the
Power BI project, the Excel pack, the documents, the dashboard, the PDF and the notebook (Microsoft Edge is used to print the PDF).
Power BI Desktop: open `powerbi/CDERCaseStudy.pbip`, set the `DataFolder` parameter to `<your clone>\\data\\`, refresh, then run
`tests/dax_validation.dax` in the DAX query view and compare with `data/output/reference_values.csv`.
The project was validated as files (model tables + DAX queries); it was not opened in Power BI Desktop for this study.

## Sources and licences (read 29 Nov 2026)
| Source | Use | Licence |
|---|---|---|
| [CDER job offer]({OFFER_URL}) (published 17 Nov 2026) on its careers portal, and cder.fr (home page, agency sitemap) | facts as stated by CDER, 19 agencies | quoted with link and date; 3 requests in total, allowed by robots.txt |
| SIRENE, Recherche d'entreprises API | CDER legal facts; counts of active 69.20Z legal units per department | Licence Ouverte (Etalab); counts only, no names or rows stored |
| INSEE Melodi, business creations by department | territory context; order of magnitude for new clients | Licence Ouverte |
| Eurostat SBS `sbs_ovw_act`, NACE M69.2, France | market context; productivity order of magnitude | free reuse with source (CC BY 4.0) |
| date.nager.at | French public holidays (working days) | open API |
| BODACC | not used: rate-limited (429) until 1 Dec 2026, not retried | - |

## Limits
- No CDER internal data: the firm in tabs 2-5 and pages 2-5 is fictional; its size is calibrated on CDER's published figures and its
  productivity on Eurostat, as orders of magnitude.
- The filing calendar is simulated: nothing here is tax, legal or payroll advice, and nothing comments on CDER's services or tools.
- Public changes (business creations, market growth) are shown without any cause attributed.
- The Power BI project was not opened in Power BI Desktop; screenshots come from the HTML dashboard.

---
*{FOOT}*
"""
(ROOT / "README.md").write_text(readme, encoding="utf-8")

home = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE}</title>
<style>
:root {{ --bg:#F4F4F2; --card:#FFFFFF; --ink:#0B0B0B; --muted:#52514E; --accent:#2A78D6; --line:#E1E0D9; }}
* {{ box-sizing: border-box; }}
body {{ margin:0; font-family:'Segoe UI', Arial, sans-serif; background:var(--bg); color:var(--ink); }}
main {{ max-width:800px; margin:0 auto; padding:56px 16px 32px; }}
h1 {{ font-size:28px; line-height:1.25; margin:0 0 12px; }}
p {{ font-size:16px; line-height:1.5; color:var(--muted); }}
.buttons {{ display:flex; gap:12px; flex-wrap:wrap; margin:28px 0; }}
a.btn {{ display:inline-block; padding:12px 20px; border-radius:8px; text-decoration:none; font-weight:600; font-size:16px; }}
a.primary {{ background:var(--accent); color:#FFFFFF; }}
a.secondary {{ background:var(--card); color:var(--accent); border:1px solid var(--line); }}
ul {{ color:var(--muted); line-height:1.6; background:var(--card); border:1px solid var(--line); border-radius:8px; padding:14px 14px 14px 34px; }}
footer {{ margin-top:40px; font-size:13px; color:var(--muted); border-top:1px solid var(--line); padding-top:12px; }}
</style>
</head>
<body>
<main>
<h1>{TITLE}</h1>
<p>A Power BI KPI steering case study for the Data Analyst role at CDER: public facts about CDER and its territory, and a simulated
firm of similar scale (never CDER) to show the data foundation, the KPIs, the Power BI model, the levers and the adoption plan.
Every visual says whether it shows public or simulated data.</p>
<div class="buttons">
<a class="btn primary" href="report/{PDF_NAME}">Read the report (PDF)</a>
<a class="btn secondary" href="dashboard/">Open the interactive dashboard</a>
</div>
<ul>
""" + "\n".join(f"<li>{r.replace('**', '')}</li>" for r in results).replace("*not escalated*", "not escalated") + f"""
</ul>
<footer>{FOOT}</footer>
</main>
</body>
</html>
"""
(SITE / "index.html").write_text(home, encoding="utf-8")
(SITE / ".nojekyll").write_text("", encoding="utf-8")
print("README.md and site/index.html written")

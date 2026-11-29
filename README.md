# CDER: a first-year data plan for a 19-site accounting and advisory firm, from scattered exports to KPIs managers actually use

**[Read the report (PDF)](https://albt-france.github.io/cder-kpi-steering-case-study/report/cder_kpi_steering_case_study.pdf) · [Open the interactive dashboard](https://albt-france.github.io/cder-kpi-steering-case-study/dashboard/)**

<sub>Backup links in the repository: [`site/report/cder_kpi_steering_case_study.pdf`](site/report/cder_kpi_steering_case_study.pdf) · [`site/dashboard/index.html`](site/dashboard/index.html)</sub>

How would a first data analyst at a multi-site accounting association structure the data, define the steering KPIs with the
direction and the CFO office, ship a reliable Power BI model, find the real performance levers and get managers to use the
indicators, without being fooled by seasonality and data quality?

- **Real part (PUBLIC DATA):** CDER's published facts (as stated by CDER in its job offer of 17 Nov 2026), its 19 agencies over 6
  departments, accounting units and business creations per department (SIRENE, INSEE) and the French accounting market (Eurostat).
- **Simulated part (SIMULATED):** a fictional multi-site accounting and advisory firm of similar scale, with messy exports of three tools and 8 hidden events. It is never presented as CDER and
  uses no CDER internal data.

## Key results (simulated firm)
1. **8 / 8 planted issues found** from the outputs alone, including a December 2025 jump of +38.0 % vs November that was seasonal (YoY +3.9 %) and is classified *not escalated*.
2. **Site 07 holds 63 days of unbilled WIP** vs 29 days for the firm after 3 departures not replaced (about €283 k of time not invoiced); WIP is judged against the firm because it is seasonal.
3. **Realisation up +0.60 pt in total while every service line fell** (-0.23 to -0.61 pt): a mix effect towards payroll, not an efficiency gain.
4. **25 / 25 reference values proven twice** (SQL and the Power BI model tables), 24 / 24 SQL checks, and a churn score whose perfect AUC (1.00) was a leak: honest score 0.59.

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
   public context, 24 / 24 tests.
4. **Prove**: a second implementation in pandas recomputes 25 / 25 reference values from the tables Power BI loads
   ([`src/validate_model.py`](src/validate_model.py)); the 8 planted events are found from the outputs ([`src/compare_truth.py`](src/compare_truth.py)).
5. **Deliver**: Power BI project generated as TMDL/PBIR ([`tools/build_pbip.py`](tools/build_pbip.py)), Excel pack with live formulas and a
   Controls tab, 5-tab dashboard, 7-page PDF, documents.

**AI note.** AI-assisted workflow: I used Claude, mainly to write scripts faster. I drove the project: I defined the questions, chose and validated the data sources, made the analytical decisions and checked every result.

## How to re-run
```
pip install -r requirements.txt
python run_all.py
```
`run_all.py` collects only what is missing from the cache, regenerates the simulated exports, runs the SQL and its tests, the checks, the
Power BI project, the Excel pack, the documents, the dashboard, the PDF and the notebook (Microsoft Edge is used to print the PDF).
Power BI Desktop: open `powerbi/CDERCaseStudy.pbip`, set the `DataFolder` parameter to `<your clone>\data\`, refresh, then run
`tests/dax_validation.dax` in the DAX query view and compare with `data/output/reference_values.csv`.
The project was validated as files (model tables + DAX queries); it was not opened in Power BI Desktop for this study.

## Sources and licences (read 29 Nov 2026)
| Source | Use | Licence |
|---|---|---|
| [CDER job offer](https://careers.flatchr.io/company/cder/vacancy/5qorw9wyerodyelr-data-analyst-h-f) (published 17 Nov 2026) on its careers portal, and cder.fr (home page, agency sitemap) | facts as stated by CDER, 19 agencies | quoted with link and date; 3 requests in total, allowed by robots.txt |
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
*Independent case study based on public data · not affiliated with or endorsed by CDER*

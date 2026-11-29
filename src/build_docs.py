"""Write the business documents in docs/ (English) from the shared content and the key numbers, so every figure matches
the outputs: data_inventory, kpi_dictionary, data_issues_log, runbook_month_end, manager_guide, data_value_plan,
ai_use_cases, decision_memo, assumptions. Run: python src/build_docs.py
"""
from __future__ import annotations

import pandas as pd

from common import FICT, FOOT, OUT, ROOT, key_numbers
from content import AI_CASES, GUARDRAILS, INVENTORY, KPIS, ROADMAP

K = key_numbers()
D = ROOT / "docs"
SIMTAG = f"> **SIMULATED** — everything below describes {FICT}, not CDER. Site names are codes (Site 01-19).\n"


def md_table(cols, rows):
    esc = lambda x: str(x).replace("|", "\\|")  # noqa: E731
    return "\n".join(["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)] + ["| " + " | ".join(esc(x) for x in r) + " |" for r in rows])


def write(name, title, body):
    (D / name).write_text(f"# {title}\n\n{body.strip()}\n\n---\n*{FOOT}*\n", encoding="utf-8")


tests = pd.read_csv(OUT / "tests.csv")
eurostat = pd.read_csv(OUT / "public_eurostat.csv").set_index("year")

write("data_inventory.md", "Data inventory (M1)", f"""{SIMTAG}
Every source the steering KPIs need, with a business owner (a role, never a person), its refresh, its key, the quality
issues found and how Power Query reads it. Raw files are landed as text (`src/land_raw.py`) and cleaned in
`sql/01_staging.sql`, so every cleaning rule is visible and tested.

{md_table(["Source", "File", "Owner (role)", "Refresh", "Key / grain", "Quality issues found", "Power Query access"], INVENTORY)}

## Structure delivered
- **Facts** (`sql/03_fact_tables.sql`): time, invoices, unbilled WIP, receivables, deadlines, clients, staff, usage.
- **Model tables** (`data/sim/*.csv`): the exact tables Power BI and the Excel pack load (star schema, `docs/kpi_dictionary.md`).
- **Checks**: {K["tests"]} SQL tests on every run (`sql/99_tests.sql`, results in `data/output/tests.csv`).
""")

write("kpi_dictionary.md", "KPI dictionary (M2)", f"""{SIMTAG}
15 steering KPIs, one definition each, the same in SQL (`sql/04_kpis_monthly.sql`), in DAX (`tools/build_pbip.py`,
measures of `powerbi/CDERCaseStudy.SemanticModel`) and in the Excel pack. Reference values: `data/output/reference_values.csv`.

{md_table(["KPI", "Definition", "DAX", "SQL", "Grain", "Owner (role)", "Threshold", "Trap"], KPIS)}

## Rules that apply to every KPI
- **Month closed on the 10th**: a month is published once the time entries are complete (`docs/runbook_month_end.md`).
- **Snapshots vs flows**: WIP, receivables, active clients and FTE are month-end snapshots (never summed across months);
  fees, hours and deadlines are flows.
- **Seasonality**: fees, hours and WIP follow the filing calendar; growth is read on a rolling 12 months, a site against the
  firm in the same month.
- **Mix**: a ratio (realisation, DSO) is read by line or segment AND in total.
- **HR**: shown only for groups of 5 people or more.
""")

issues = [
    ("I01", "Production exports", "column names, site codes, months", "consistency", "high", "4 zone layouts (names, `S07` vs `SITE 07`, `03/2025` vs `2025-03`, decimal commas)",
     "all rows", "Resolved - rule action applied", "Unified in sql/01_staging.sql", "Production director", "K4, K5"),
    ("I02", "Production vs billing", "client_id", "uniqueness", "critical", f"{K['dup_clients']} clients re-keyed in the production tool after the Sept 2025 database merge; billing kept the old IDs",
     f"{K['dup_clients']} clients", "Resolved - rule action applied", "Mapping table from the production note (sql/02_client_mapping.sql); fix at source requested", "Production director + CFO office", "D1, D2"),
    ("I03", "Production", "entry_date", "timeliness", "medium", f"{K['late_entry']} of a month's hours entered after the 5th of the next month",
     "~8 % of rows", "Accepted - flagged", "Month closed on the 10th (runbook)", "Site managers", "month_close.csv"),
    ("I04", "Billing", "amount, dates", "validity", "medium", "';' separator, decimal comma, dd/mm/yyyy, empty strings for missing payments",
     "all rows", "Resolved - rule action applied", "Typed in sql/01_staging.sql", "CFO office", "T1"),
    ("I05", "Engagement letters", "annual_fee", "accuracy", "high", "January 2026 indexation not applied to Farming engagements at Sites 03, 06, 11, 14",
     f"{K['idx_engagements']} engagements", "Open - research", f"Escalated to the CFO office ({K['idx_gap']} a year)", "Site managers", "out_indexation"),
    ("I06", "Client master", "termination_reason", "leakage risk", "high", "filled only after a client leaves: must never feed a predictive model",
     "churned clients", "Accepted - flagged", "Excluded from the churn features (docs/ai_use_cases.md)", "Client service", "churn_leakage.csv"),
    ("I07", "Report usage", "weeks", "completeness", "low", "weeks without views are absent from the log", "-", "Resolved - rule action applied",
     "Full manager x report x week grid rebuilt", "Data analyst", "fact_usage"),
    ("I08", "Deadlines", "fiscal_year_end", "consistency", "low", "non-calendar year ends for part of the farm clients", "~35 % of farm clients", "Noted - systemic",
     "Due dates computed from each year end", "Production director", "B4"),
]
write("data_issues_log.md", "Data issues log (M1)", f"""{SIMTAG}
Format: one row per issue, with the rule or test that detects it, a severity, a status and the decision taken.
Statuses: `Open - research` → `Closed - corrected at source`; `Accepted - flagged`; `Resolved - rule action applied`; `Noted - systemic`.

{md_table(["ID", "Source", "Field", "Dimension", "Severity", "Description", "Records", "Status", "Decision", "Owner (role)", "Detected by"], issues)}

## Automated checks ({K["tests"]} pass)
{md_table(["Test", "Passed", "Detail"], tests.values.tolist())}
""")

write("runbook_month_end.md", "Runbook: month-end data close", f"""{SIMTAG}
Goal: a monthly pack the direction and the CFO office can trust, published on a fixed date.

| Working day | Step | Owner (role) | Check before moving on |
|---|---|---|---|
| D+1 to D+5 | Time entries completed by the teams | Site managers | Reminder on D+3 to anyone with missing days |
| D+5 | Billing run of progress invoices for the month | CFO office | Invoices dated in the month or early next month |
| **D+10** | **Month closed**: exports extracted (production x4, billing, payroll, engagements, deadlines, HR) | Data analyst | On the 5th, {K["late_entry"]} of hours are still missing; on the 10th, 0 % |
| D+10 | `python run_all.py` (land, SQL, tests, model tables) | Data analyst | All {K["tests"]} SQL tests pass; 25 / 25 reference values reproduced |
| D+11 | Refresh Power BI; run `tests/dax_validation.dax`; compare with `data/output/reference_values.csv` | Data analyst | Same values to 0.01 EUR / 1e-6 |
| D+11 | Reconcile billed fees with the general ledger | CFO office | Gap below 0.5 % |
| D+12 | Publish; signal triage reviewed (`data/output/signals.csv`) | Data analyst + CFO office | Every signal has a classification and an owner |

## Before every refresh
1. New site, service or column name in an export? Update `sql/01_staging.sql` and `ref_service`, never the report.
2. New client IDs without a match in the client master? Check the production notes (database merges) and `client_map`.
3. HR tables: no group under 5 people (test H1).
4. December and spring: expect seasonal peaks; read growth on the rolling 12 months.
""")

write("manager_guide.md", "Manager guide: read your report in 5 minutes (M5)", f"""{SIMTAG}
## The 5-minute read
1. **Cards** (top): last month with data. Growth is the *rolling 12 months* vs the 12 months before.
2. **Your site vs the firm** (Site performance page): WIP days, DSO, on-time rate. A gap only matters when it lasts 2 months.
3. **One action**: write down one thing you will check this week (a client to invoice, a reminder to send, a deadline at risk).

## Three questions to ask every month
- *Is this month normal for the season?* Compare with the same month last year, not with last month.
- *Is it my site, or the whole firm?* If the firm moves the same way, it is the calendar.
- *Is it a total or a line?* Realisation can rise in total while it falls in every service line (mix effect).

## What a gap means, and what it does not
| You see | It may mean | It does not mean |
|---|---|---|
| Fees **{K["dec_mom"]}** in December vs November | Year-end fixed-fee balance invoices (every December) | Growth: December is only {K["dec_yoy"]} vs last December, and the rolling 12 months {K["dec_r12"]} |
| WIP days **{K["wip_s07_oct26"]}** at your site vs {K["wip_firm_oct26"]} for the firm | Invoicing falls behind production (capacity, absences) | A productivity problem of the team |
| DSO up **{K["dso_wine_delta"]}** for one segment | Clients of that segment pay later | A billing error (check the due dates first) |
| Realisation up **{K["simpson_total"]}** in total | More payroll work in the mix | Each service line became more efficient |
| Last month's hours **{K["late_entry"]}** lower on the 5th | Late time entries | A drop in activity: wait for the 10th |

## Coaching and adoption
In the simulated rollout, the 'Site performance' page was opened by {K["adopt_pre"]} of Zone C managers in its first 10 weeks;
after one 45-minute session with this guide (week of 11 May 2026), {K["adopt_post"]} opened it each week (views {K["views_ratio"]}).
Adoption is tracked in the report itself (Adoption % measure) and reviewed each quarter.
""")

write("data_value_plan.md", "12-month data value plan (M6)", f"""{SIMTAG}
A plan for a first, newly created data role, to make data a shared, trusted asset rather than a reporting chore.

{md_table(["When", "Phase", "Deliverables", "Success criteria (measurable)"], ROADMAP)}

## Principles
- **One certified model** (Power BI, TMDL in Git): every report reads the same measures; no KPI is redefined in a page.
- **Owners are roles**: each source and KPI has a business owner who signs its definition.
- **Fix at source**: the issues log tracks what must change in the tools (e.g. the database merge, the indexation routine).
- **Measure adoption and decisions**, not only views: a quarterly review lists decisions taken on an indicator.
- **Data culture**: monthly 30-minute "data café" per zone, glossary in the report, office hours with the data analyst.
""")

write("ai_use_cases.md", "Data and AI use cases (M7)", f"""{SIMTAG}
A scored backlog for discussion with the direction. **No LLM is called in this study**: the prototypes use rules and
statistics. Scores 1-5 (risk: 5 = highest).

{md_table(["Use case", "Value", "Feasibility", "Risk", "Data needed", "Approach"], AI_CASES)}

## The churn score and its leak (demonstrated)
A logistic regression on client features at a 31 Oct 2025 snapshot, target = client left between Nov 2025 and Oct 2026
(`src/churn_leakage.py`, features from `sql/05_drivers.sql`):
- with `termination_reason` (from today's client master): **AUC {K["auc_leak"]}**, which looks perfect because the field is
  filled only after a client leaves (target leakage);
- without it: **AUC {K["auc_clean"]}**, modest: usable at most as a ranked call list for managers, never as an automatic decision.

Lesson for any model: list for each feature *when* it is known; anything recorded after the outcome is excluded.

## Guardrails
""" + "\n".join(f"- {g}" for g in GUARDRAILS))

write("decision_memo.md", "Decision memo: three recommendations for the direction and the CFO", f"""{SIMTAG}
**1. Fix identities and the month close before publishing any dashboard.** {K["dup_clients"]} clients had two IDs after the
September 2025 database merge: without a mapping, client counts and WIP were wrong. Close the month on the 10th
({K["late_entry"]} of hours are missing on the 5th). *Decision asked:* validate the month-end calendar and the owner of the
client master.

**2. Steer on rolling 12 months and peer comparison.** The December 2025 jump ({K["dec_mom"]} vs November) was seasonal
(YoY {K["dec_yoy"]}); it was classified *not escalated*. Realisation rose {K["simpson_total"]} in total while every service line
fell ({K["simpson_lines"]}): a mix effect, not an efficiency gain. *Decision asked:* adopt the KPI dictionary and its
thresholds as the reference.

**3. Act on three levers.**
- Site 07: WIP {K["wip_s07_oct26"]} vs {K["wip_firm_oct26"]} for the firm after 3 departures not replaced, about {K["wip_excess"]}
  of time not invoiced → lend capacity and run a weekly billing review until it is back under 35 days.
- Fee indexation not applied to Farming at 4 sites: {K["idx_gap"]} a year on {K["idx_engagements"]} engagements → apply at
  renewal and add the check to the January routine.
- Winegrowing payment delays: DSO {K["dso_wine_oct26"]} ({K["dso_wine_delta"]}), about {K["wine_cash"]} of cash → reminder
  calendar by segment.

*Not advice on taxation, law or payroll rules; figures are simulated.*
""")

write("assumptions.md", "Assumptions (simulated firm)", f"""{SIMTAG}
| Topic | Assumption | Basis |
|---|---|---|
| Size | 19 sites in 4 zones, ~700 staff, ~8,000 active clients | CDER's published figures, as stated by CDER (offer of 17 Nov 2026) |
| Period | Jan 2024 - Oct 2026, monthly (weekly for report usage) | - |
| Segments | Farming, Winegrowing, Trades & retail, Liberal professions, Business creators | sectors listed on cder.fr |
| Productivity | billed fees ≈ {K["rev_per_staff"]} per FTE in 2025 | Eurostat M69.2 France 2024: net turnover per person employed {K["eu_turn_pp"]} (order of magnitude only) |
| New creator clients | ~0.4 % of the business creations of the 6 departments, per month | INSEE Melodi ({K["crea_6dept_2025"]} creations in 2025), order of magnitude only |
| Training | ~400 actions and ~20,000 hours a year ({K["training_2025"]} in 2025) | as stated by CDER, applied to the fictional firm |
| Rates and fees | standard hourly rates by service line; fixed annual fees; payroll per payslip; +2.5 % in 2025, +3 % in 2026 | simulation parameters |
| Seasonality | annual accounts work in the 4 months after each year end; bookkeeping peaks in Jan-Feb; payroll hours +30 % in January | simulation parameters |
| Billing | monthly progress invoices in arrears; year-end fixed-fee balance invoices in December | calibrated so December = +38 % vs November |
| Payments | due in 30 days; ~10 % of clients pay late | simulation parameters |
| Deadlines | tax return filing ≈ year end + 4.5 months; accounts approval ≈ year end + 6 months | simulated calendar, not a statement of legal deadlines |
| Year ends | 35 % of farm and winegrowing clients close on 31 Mar, 30 Jun or 30 Sep | simulation parameters |
| Late entries | 8 % of a month's time entered after the 5th of the next month | simulation parameters |

## The 8 planted events
WIP build-up at Site 07; seasonal December peak (false signal); duplicated client IDs after a database merge; mix effect in
realisation (Simpson); target leakage in a churn score; fee indexation not applied (Farming, 4 sites); Winegrowing payment
delays; low adoption then coaching in Zone C. All found from the outputs: {K["events"]} (`src/compare_truth.py`).

## Public context (not used as causes)
Eurostat M69.2 France: enterprises {K["eu_ent"]}, persons employed {K["eu_emp"]}, net turnover {K["eu_turn"]} (2021-2024).
""")
print("docs/: 9 documents written")

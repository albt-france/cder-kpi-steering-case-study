# Data inventory (M1)

> **SIMULATED** — everything below describes a fictional multi-site accounting and advisory firm of similar scale, not CDER. Site names are codes (Site 01-19).

Every source the steering KPIs need, with a business owner (a role, never a person), its refresh, its key, the quality
issues found and how Power Query reads it. Raw files are landed as text (`src/land_raw.py`) and cleaned in
`sql/01_staging.sql`, so every cleaning rule is visible and tested.

| Source | File | Owner (role) | Refresh | Key / grain | Quality issues found | Power Query access |
|---|---|---|---|---|---|---|
| Production & time | production_export_[a-d].xlsx | Production director | Monthly (closed on the 10th) | client x service x month | 4 layouts (names, site codes, month formats, decimal commas); 310 clients re-keyed after a database merge; 8 % of hours entered after the 5th | Folder connector + one function per layout; month closed on the 10th |
| Billing | billing_export.csv | Finance (CFO office) | Daily | invoice number | ';' separator, decimal comma, dd/mm/yyyy, French headers, empty strings | Csv.Document, fr-FR culture |
| Payroll activity | payroll_activity.csv | Payroll manager | Monthly | client x month | none blocking | Csv.Document |
| Engagement letters | engagements.csv | Site managers | Yearly (January) | engagement id | January 2026 fee indexation missing for Farming at 4 sites | Csv.Document |
| Filing deadlines | deadlines.csv | Production director | Weekly | client x deadline x fiscal year | non-calendar year ends for part of the farm clients | Csv.Document |
| Client master | clients.csv | Client service | Daily | client id | termination_reason filled only after a client leaves (never a model input) | Csv.Document |
| HR | staff.csv | HR | Monthly | employee id (no names) | published only for groups of 5 or more | Csv.Document, aggregated upstream |
| Training | training.csv | HR / training | Monthly | action x employee | none blocking | Csv.Document |
| Report usage | report_usage.csv | Data analyst | Weekly | manager x report x week | weeks without views absent: grid rebuilt | Csv.Document |

## Structure delivered
- **Facts** (`sql/03_fact_tables.sql`): time, invoices, unbilled WIP, receivables, deadlines, clients, staff, usage.
- **Model tables** (`data/sim/*.csv`): the exact tables Power BI and the Excel pack load (star schema, `docs/kpi_dictionary.md`).
- **Checks**: 24 / 24 SQL tests on every run (`sql/99_tests.sql`, results in `data/output/tests.csv`).

---
*Independent case study based on public data · not affiliated with or endorsed by CDER*

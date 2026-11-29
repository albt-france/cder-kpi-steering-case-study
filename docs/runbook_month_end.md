# Runbook: month-end data close

> **SIMULATED** — everything below describes a fictional multi-site accounting and advisory firm of similar scale, not CDER. Site names are codes (Site 01-19).

Goal: a monthly pack the direction and the CFO office can trust, published on a fixed date.

| Working day | Step | Owner (role) | Check before moving on |
|---|---|---|---|
| D+1 to D+5 | Time entries completed by the teams | Site managers | Reminder on D+3 to anyone with missing days |
| D+5 | Billing run of progress invoices for the month | CFO office | Invoices dated in the month or early next month |
| **D+10** | **Month closed**: exports extracted (production x4, billing, payroll, engagements, deadlines, HR) | Data analyst | On the 5th, 8.5 % of hours are still missing; on the 10th, 0 % |
| D+10 | `python run_all.py` (land, SQL, tests, model tables) | Data analyst | All 24 / 24 SQL tests pass; 25 / 25 reference values reproduced |
| D+11 | Refresh Power BI; run `tests/dax_validation.dax`; compare with `data/output/reference_values.csv` | Data analyst | Same values to 0.01 EUR / 1e-6 |
| D+11 | Reconcile billed fees with the general ledger | CFO office | Gap below 0.5 % |
| D+12 | Publish; signal triage reviewed (`data/output/signals.csv`) | Data analyst + CFO office | Every signal has a classification and an owner |

## Before every refresh
1. New site, service or column name in an export? Update `sql/01_staging.sql` and `ref_service`, never the report.
2. New client IDs without a match in the client master? Check the production notes (database merges) and `client_map`.
3. HR tables: no group under 5 people (test H1).
4. December and spring: expect seasonal peaks; read growth on the rolling 12 months.

---
*Independent case study based on public data · not affiliated with or endorsed by CDER*

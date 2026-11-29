# Data issues log (M1)

> **SIMULATED** — everything below describes a fictional multi-site accounting and advisory firm of similar scale, not CDER. Site names are codes (Site 01-19).

Format: one row per issue, with the rule or test that detects it, a severity, a status and the decision taken.
Statuses: `Open - research` → `Closed - corrected at source`; `Accepted - flagged`; `Resolved - rule action applied`; `Noted - systemic`.

| ID | Source | Field | Dimension | Severity | Description | Records | Status | Decision | Owner (role) | Detected by |
|---|---|---|---|---|---|---|---|---|---|---|
| I01 | Production exports | column names, site codes, months | consistency | high | 4 zone layouts (names, `S07` vs `SITE 07`, `03/2025` vs `2025-03`, decimal commas) | all rows | Resolved - rule action applied | Unified in sql/01_staging.sql | Production director | K4, K5 |
| I02 | Production vs billing | client_id | uniqueness | critical | 310 clients re-keyed in the production tool after the Sept 2025 database merge; billing kept the old IDs | 310 clients | Resolved - rule action applied | Mapping table from the production note (sql/02_client_mapping.sql); fix at source requested | Production director + CFO office | D1, D2 |
| I03 | Production | entry_date | timeliness | medium | 8.5 % of a month's hours entered after the 5th of the next month | ~8 % of rows | Accepted - flagged | Month closed on the 10th (runbook) | Site managers | month_close.csv |
| I04 | Billing | amount, dates | validity | medium | ';' separator, decimal comma, dd/mm/yyyy, empty strings for missing payments | all rows | Resolved - rule action applied | Typed in sql/01_staging.sql | CFO office | T1 |
| I05 | Engagement letters | annual_fee | accuracy | high | January 2026 indexation not applied to Farming engagements at Sites 03, 06, 11, 14 | 1,382 engagements | Open - research | Escalated to the CFO office (€162 k a year) | Site managers | out_indexation |
| I06 | Client master | termination_reason | leakage risk | high | filled only after a client leaves: must never feed a predictive model | churned clients | Accepted - flagged | Excluded from the churn features (docs/ai_use_cases.md) | Client service | churn_leakage.csv |
| I07 | Report usage | weeks | completeness | low | weeks without views are absent from the log | - | Resolved - rule action applied | Full manager x report x week grid rebuilt | Data analyst | fact_usage |
| I08 | Deadlines | fiscal_year_end | consistency | low | non-calendar year ends for part of the farm clients | ~35 % of farm clients | Noted - systemic | Due dates computed from each year end | Production director | B4 |

## Automated checks (24 / 24 pass)
| Test | Passed | Detail |
|---|---|---|
| K1 invoice number unique | True | 536069 invoices |
| K2 client master key unique | True | 9064 clients |
| K3 one progress invoice per time record | True | max 1 |
| K4 every service label mapped | True | 0 unmapped rows |
| K5 every site code standardised | True | 0 rows |
| D1 no production ID outside the client master after mapping | True | 310 before, 0 after |
| D2 mapping is one-to-one | True | 310 mapped IDs |
| D3 time total unchanged by the mapping | True | staging vs fact time value |
| T1 billed in the model = sum of invoices (to Oct 2026) | True | model vs invoice lines |
| T2 hours in the model = hours in the exports | True | model vs exports |
| T3 every invoice joins the client master | True | billing vs fact |
| T4 34 months in the calendar | True | Jan 2024 - Oct 2026 |
| H1 no published HR group under 5 people | True | min headcount 5 |
| H2 every site has 5 staff or more (site-level HR table) | True | min 19 |
| B1 realisation between 70 % and 120 % (rolling 12 months, all sites) | True | 0.898 - 0.903 |
| B2 DSO between 20 and 90 days (all sites) | True | 20.1 - 48.7 |
| B3 WIP days between 5 and 120 (every site) | True | 11.0 - 63.3 |
| B4 deadlines on time between 50 % and 100 % | True | 0.723 |
| B5 no negative amounts | True | billing + time |
| B6 active clients 7,000-9,000 every month | True | 7905 - 7972 |
| P1 19 CDER agencies over 6 departments | True | 19 agencies |
| P2 sitemap count = reference table | True | agency sitemap |
| E2 December peak classified not escalated | True | triage rule |
| E1 only the planted site flagged for WIP | True | WIP rule |

---
*Independent case study based on public data · not affiliated with or endorsed by CDER*

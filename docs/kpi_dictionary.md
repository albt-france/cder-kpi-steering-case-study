# KPI dictionary (M2)

> **SIMULATED** — everything below describes a fictional multi-site accounting and advisory firm of similar scale, not CDER. Site names are codes (Site 01-19).

15 steering KPIs, one definition each, the same in SQL (`sql/04_kpis_monthly.sql`), in DAX (`tools/build_pbip.py`,
measures of `powerbi/CDERCaseStudy.SemanticModel`) and in the Excel pack. Reference values: `data/output/reference_values.csv`.

| KPI | Definition | DAX | SQL | Grain | Owner (role) | Threshold | Trap |
|---|---|---|---|---|---|---|---|
| Billed fees | Fees invoiced excl. VAT by invoice date | SUM ( Production[Billed] ) | SUM(billed) | site x segment x service x month | CFO | - | Seasonal (spring, December): never compare two months, use R12 |
| Billed fees R12 YoY % | Rolling 12 months vs the 12 months before | DIVIDE ( [Billed fees R12] - [Billed fees R12 PY], [Billed fees R12 PY] ) | SUM OVER 12 ROWS / LAG 12 - 1 | month | CFO | < 0 % for 3 months: review | Needs 24 months of history |
| Hours | Hours recorded in the production tool | SUM ( Production[Hours] ) | SUM(hours) | client x service x month | Production director | - | About 8 % missing before the 10th: month closed on the 10th |
| Realisation % | Billed fees / time value of the billed time | DIVIDE ( [Billed fees], [Billed time value] ) | SUM(billed)/SUM(billed_tv) | invoice month | CFO + site managers | < 85 %: amber | Mix effect: read by service line AND in total |
| Unbilled WIP | Time value recorded and not invoiced at month end | snapshot of Production[WIP] at the last month | time records with no invoice by month end | month end | Site managers | - | Snapshot: never sum across months |
| WIP days | WIP / average daily time value of the last 3 months | DIVIDE ( wip, DIVIDE ( tv_3m, days_3m ) ) | wip / (tv_3m / days_3m) | month end | Site managers | > 35 and > 1.6x the firm: escalate | Seasonal: compare with the firm or last year |
| Open receivables | Invoices not paid at month end | snapshot of Receivables[OpenAR] | invoice_date <= month end < paid_date | month end | CFO (credit control) | - | Snapshot |
| Overdue % | Open receivables past the 30-day due date / open receivables | DIVIDE ( [Overdue receivables], [Open receivables] ) | overdue / open | month end | CFO (credit control) | > 25 %: amber | Due-date rule must be the same in every tool |
| DSO | Open receivables / billed fees of the last 3 months x days | DIVIDE ( ar, b_3m ) * days_3m | open_ar / billed_3m * days_3m | month end | CFO | > 45 days or +10 days YoY: escalate | December invoices lift the denominator in Q1 |
| On time % | Deadlines completed on or before the due date / due | DIVIDE ( [Deadlines on time], [Deadlines due] ) | on_time / due | due month | Production director | < 90 %: amber | Simulated calendar, not a statement of legal deadlines |
| Active clients | Clients with an active engagement at month end | snapshot of Clients[ActiveClients] | start <= month end < end | month end | Client service | - | Count after the ID mapping only |
| Retention 12m % | 1 - clients lost in 12 months / clients active 12 months earlier | 1 - DIVIDE ( lost_12m, active_12m_ago ) | 1 - lost_r12 / active_12m_ago | month | Direction | < 93 %: review | Duplicated IDs fake both losses and gains |
| Hours per production FTE | Monthly hours recorded per production FTE | DIVIDE ( [Hours], SUM ( Staff[ProductionFTE] ) ) | hours / production_fte | site x month | Site managers | > 140 h: workload alert | HR shown only for groups of 5 or more |
| Training hours per FTE | Training hours / average FTE | DIVIDE ( SUM ( Staff[TrainingHours] ), avg FTE ) | training / avg fte | site x year | HR | - | Group size >= 5 |
| Adoption % | Manager-weeks with at least one report view / manager-weeks since launch | DIVIDE ( SUM ( Usage[ActiveManagers] ), SUM ( Usage[Managers] ) ) | active / managers | zone x report x week | Data analyst | < 40 % after 8 weeks: coach | Views are not decisions: pair with a review ritual |

## Rules that apply to every KPI
- **Month closed on the 10th**: a month is published once the time entries are complete (`docs/runbook_month_end.md`).
- **Snapshots vs flows**: WIP, receivables, active clients and FTE are month-end snapshots (never summed across months);
  fees, hours and deadlines are flows.
- **Seasonality**: fees, hours and WIP follow the filing calendar; growth is read on a rolling 12 months, a site against the
  firm in the same month.
- **Mix**: a ratio (realisation, DSO) is read by line or segment AND in total.
- **HR**: shown only for groups of 5 people or more.

---
*Independent case study based on public data · not affiliated with or endorsed by CDER*

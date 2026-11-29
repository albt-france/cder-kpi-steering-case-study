# Assumptions (simulated firm)

> **SIMULATED** — everything below describes a fictional multi-site accounting and advisory firm of similar scale, not CDER. Site names are codes (Site 01-19).

| Topic | Assumption | Basis |
|---|---|---|
| Size | 19 sites in 4 zones, ~700 staff, ~8,000 active clients | CDER's published figures, as stated by CDER (offer of 17 Nov 2026) |
| Period | Jan 2024 - Oct 2026, monthly (weekly for report usage) | - |
| Segments | Farming, Winegrowing, Trades & retail, Liberal professions, Business creators | sectors listed on cder.fr |
| Productivity | billed fees ≈ €124 k per FTE in 2025 | Eurostat M69.2 France 2024: net turnover per person employed €127 k (order of magnitude only) |
| New creator clients | ~0.4 % of the business creations of the 6 departments, per month | INSEE Melodi (48,378 creations in 2025), order of magnitude only |
| Training | ~400 actions and ~20,000 hours a year (400 actions, 20,962 h in 2025) | as stated by CDER, applied to the fictional firm |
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
delays; low adoption then coaching in Zone C. All found from the outputs: 8 / 8 (`src/compare_truth.py`).

## Public context (not used as causes)
Eurostat M69.2 France: enterprises 21,690 to 23,700, persons employed 188,726 to 221,053, net turnover €22.0 bn to €28.0 bn (2021-2024).

---
*Independent case study based on public data · not affiliated with or endorsed by CDER*

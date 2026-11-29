-- 03_fact_tables.sql : facts at a stable grain (time, invoices, WIP, receivables, deadlines, clients, staff, usage)
-- and the model_* tables exported to data/sim/ for Power BI and Excel.

-- time per client x service x month (mapped IDs), with the share entered by the 5th / 10th of the next month
CREATE OR REPLACE TABLE fact_time AS
SELECT t.client_id, c.site, c.segment, t.service, t.month_start,
       SUM(t.hours) AS hours, SUM(t.time_value) AS time_value,
       SUM(t.hours) FILTER (WHERE t.entry_date <= t.month_start + INTERVAL 1 MONTH + INTERVAL 4 DAY) AS hours_by_5th,
       SUM(t.hours) FILTER (WHERE t.entry_date <= t.month_start + INTERVAL 1 MONTH + INTERVAL 9 DAY) AS hours_by_10th
FROM time_m t
JOIN stg_clients c USING (client_id)
GROUP BY ALL;

CREATE OR REPLACE TABLE fact_invoice AS
SELECT b.invoice_no, b.invoice_date, b.billing_client_id AS client_id, c.site, c.segment, b.service, b.invoice_type,
       b.period_month, b.amount, b.due_date, b.paid_date
FROM stg_billing b
JOIN stg_clients c ON c.client_id = b.billing_client_id;

-- each time record is invoiced by one progress invoice (same client, service and period)
CREATE OR REPLACE TABLE time_billing AS
SELECT t.*, i.invoice_date, i.amount AS billed
FROM fact_time t
LEFT JOIN fact_invoice i
       ON i.invoice_type = 'Progress' AND i.client_id = t.client_id AND i.service = t.service AND i.period_month = t.month_start;

-- unbilled WIP at each month end = time value recorded up to that month and not invoiced by its last day
CREATE OR REPLACE TABLE fact_wip AS
SELECT m.month_start, tb.site, tb.segment, tb.service, SUM(tb.time_value) AS wip
FROM dim_month m
JOIN time_billing tb ON tb.month_start <= m.month_start AND (tb.invoice_date IS NULL OR tb.invoice_date > m.month_end)
GROUP BY ALL;

-- same, WITHOUT the client mapping (what a report would show if built on raw IDs)
CREATE OR REPLACE TABLE fact_wip_unmapped AS
WITH t AS (SELECT prod_client_id, site, service, month_start, SUM(time_value) AS time_value FROM stg_time GROUP BY ALL),
     tb AS (SELECT t.*, i.invoice_date FROM t LEFT JOIN stg_billing i
            ON i.invoice_type = 'Progress' AND i.billing_client_id = t.prod_client_id AND i.service = t.service AND i.period_month = t.month_start)
SELECT m.month_start, tb.site, SUM(tb.time_value) AS wip
FROM dim_month m
JOIN tb ON tb.month_start <= m.month_start AND (tb.invoice_date IS NULL OR tb.invoice_date > m.month_end)
GROUP BY ALL;

-- billed fees by invoice month; time value of the time records those invoices cover (realisation denominator)
CREATE OR REPLACE TABLE fact_billing_month AS
SELECT CAST(date_trunc('month', invoice_date) AS DATE) AS month_start, site, segment, service,
       SUM(amount) AS billed, SUM(amount) FILTER (WHERE invoice_type = 'Year-end balance') AS billed_year_end
FROM fact_invoice
WHERE invoice_date <= DATE '2026-10-31'
GROUP BY ALL;

CREATE OR REPLACE TABLE fact_billed_tv AS
SELECT CAST(date_trunc('month', invoice_date) AS DATE) AS month_start, site, segment, service, SUM(time_value) AS billed_time_value
FROM time_billing
WHERE invoice_date <= DATE '2026-10-31'
GROUP BY ALL;

-- open and overdue receivables at each month end
CREATE OR REPLACE TABLE fact_ar AS
SELECT m.month_start, i.site, i.segment, SUM(i.amount) AS open_ar,
       COALESCE(SUM(i.amount) FILTER (WHERE i.due_date < m.month_end), 0) AS overdue_ar
FROM dim_month m
JOIN fact_invoice i ON i.invoice_date <= m.month_end AND (i.paid_date IS NULL OR i.paid_date > m.month_end)
GROUP BY ALL;

CREATE OR REPLACE TABLE fact_deadline AS
SELECT CAST(date_trunc('month', d.due_date) AS DATE) AS month_start, c.site, c.segment, d.deadline_type,
       COUNT(*) AS due, COUNT(*) FILTER (WHERE d.completed_date <= d.due_date) AS on_time
FROM stg_deadlines d
JOIN stg_clients c USING (client_id)
GROUP BY ALL;

CREATE OR REPLACE TABLE fact_clients AS
SELECT m.month_start, c.site, c.segment,
       COUNT(*) FILTER (WHERE c.start_date <= m.month_end AND (c.end_date IS NULL OR c.end_date > m.month_end)) AS active_clients,
       COUNT(*) FILTER (WHERE c.start_date BETWEEN m.month_start AND m.month_end) AS new_clients,
       COUNT(*) FILTER (WHERE c.end_date BETWEEN m.month_start AND m.month_end) AS lost_clients
FROM dim_month m CROSS JOIN stg_clients c
GROUP BY ALL;

CREATE OR REPLACE TABLE fact_staff AS
SELECT m.month_start, s.site, s.role_group,
       SUM(s.fte) FILTER (WHERE s.hire_date <= m.month_end AND (s.exit_date IS NULL OR s.exit_date > m.month_end)) AS fte,
       COUNT(*) FILTER (WHERE s.hire_date <= m.month_end AND (s.exit_date IS NULL OR s.exit_date > m.month_end)) AS headcount,
       COUNT(*) FILTER (WHERE s.exit_date BETWEEN m.month_start AND m.month_end) AS leavers
FROM dim_month m CROSS JOIN stg_staff s
GROUP BY ALL;

CREATE OR REPLACE TABLE fact_training AS
SELECT CAST(date_trunc('month', t.training_date) AS DATE) AS month_start, s.site, SUM(t.hours) AS training_hours
FROM stg_training t JOIN stg_staff s USING (employee_id)
WHERE t.training_date <= DATE '2026-10-31'
GROUP BY ALL;

CREATE OR REPLACE TABLE fact_payroll AS
SELECT p.month_start, c.site, SUM(p.payslips) AS payslips
FROM stg_payroll p JOIN stg_clients c USING (client_id)
GROUP BY ALL;

-- report usage: full grid manager x report x week from launch (0 views kept), to measure adoption
CREATE OR REPLACE TABLE ref_report AS
SELECT * FROM (VALUES ('Executive', DATE '2025-01-06'), ('Billing & receivables', DATE '2025-09-01'),
                      ('Deadlines & workload', DATE '2026-01-05'), ('Site performance', DATE '2026-03-02')) t(report, launch_week);

CREATE OR REPLACE TABLE fact_usage AS
WITH weeks AS (SELECT CAST(w AS DATE) AS week_start FROM generate_series(DATE '2025-01-06', DATE '2026-10-26', INTERVAL 7 DAY) g(w)),
grid AS (SELECT w.week_start, m.manager_id, m.site, r.report FROM weeks w CROSS JOIN stg_managers m CROSS JOIN ref_report r
         WHERE w.week_start >= r.launch_week)
SELECT g.week_start, g.site, g.report, COUNT(*) AS managers,
       COUNT(*) FILTER (WHERE COALESCE(u.views, 0) > 0) AS active_managers, SUM(COALESCE(u.views, 0)) AS views
FROM grid g
LEFT JOIN stg_usage u USING (week_start, manager_id, report)
GROUP BY ALL;

-- ============================================================ model tables (data/sim, read by Power BI and Excel)
CREATE OR REPLACE TABLE model_Site AS
SELECT r.site AS Site, r.zone AS Zone, COUNT(m.manager_id) AS Managers
FROM ref_site r LEFT JOIN stg_managers m USING (site) GROUP BY ALL ORDER BY 1;

CREATE OR REPLACE TABLE model_Service AS SELECT service AS ServiceCode, service_name AS Service, service_order AS ServiceOrder FROM ref_service;

CREATE OR REPLACE TABLE model_Segment AS
SELECT * FROM (VALUES ('Farming', 1), ('Winegrowing', 2), ('Trades & retail', 3), ('Liberal professions', 4), ('Business creators', 5)) t(Segment, SegmentOrder);

CREATE OR REPLACE TABLE model_Date AS
SELECT CAST(d AS DATE) AS Date, year(d) AS Year, month(d) AS MonthNumber, strftime(d, '%b') AS MonthShort,
       strftime(d, '%Y-%m') AS YearMonth, year(d) * 100 + month(d) AS YearMonthNumber, CAST(date_trunc('month', d) AS DATE) AS MonthStart,
       'Q' || quarter(d) AS Quarter
FROM generate_series(DATE '2024-01-01', DATE '2026-12-31', INTERVAL 1 DAY) g(d);

CREATE OR REPLACE TABLE model_Production AS
WITH keys AS (
    SELECT month_start, site, segment, service FROM fact_time
    UNION SELECT month_start, site, segment, service FROM fact_billing_month
    UNION SELECT month_start, site, segment, service FROM fact_wip
)
SELECT k.month_start AS MonthStart, k.site AS Site, k.segment AS Segment, k.service AS ServiceCode,
       ROUND(COALESCE(SUM(t.hours), 0), 2) AS Hours, ROUND(COALESCE(SUM(t.time_value), 0), 2) AS TimeValue,
       ROUND(COALESCE(any_value(b.billed), 0), 2) AS Billed, ROUND(COALESCE(any_value(b.billed_year_end), 0), 2) AS BilledYearEnd,
       ROUND(COALESCE(any_value(v.billed_time_value), 0), 2) AS BilledTimeValue, ROUND(COALESCE(any_value(w.wip), 0), 2) AS WIP
FROM keys k
LEFT JOIN fact_time t USING (month_start, site, segment, service)
LEFT JOIN fact_billing_month b USING (month_start, site, segment, service)
LEFT JOIN fact_billed_tv v USING (month_start, site, segment, service)
LEFT JOIN fact_wip w USING (month_start, site, segment, service)
GROUP BY ALL
ORDER BY 1, 2, 3, 4;

CREATE OR REPLACE TABLE model_Receivables AS
SELECT month_start AS MonthStart, site AS Site, segment AS Segment, ROUND(open_ar, 2) AS OpenAR, ROUND(overdue_ar, 2) AS OverdueAR
FROM fact_ar ORDER BY 1, 2, 3;

CREATE OR REPLACE TABLE model_Deadlines AS
SELECT month_start AS MonthStart, site AS Site, segment AS Segment, deadline_type AS DeadlineType, due AS Due, on_time AS OnTime
FROM fact_deadline ORDER BY 1, 2, 3, 4;

CREATE OR REPLACE TABLE model_Clients AS
SELECT month_start AS MonthStart, site AS Site, segment AS Segment, active_clients AS ActiveClients, new_clients AS NewClients,
       lost_clients AS LostClients
FROM fact_clients ORDER BY 1, 2, 3;

-- HR: site level only (every site has >= 5 staff); role groups are published in out_staff_groups with small groups merged
CREATE OR REPLACE TABLE model_Staff AS
SELECT s.month_start AS MonthStart, s.site AS Site, ROUND(SUM(s.fte), 2) AS FTE, SUM(s.headcount) AS Headcount, SUM(s.leavers) AS Leavers,
       ROUND(SUM(s.fte) FILTER (WHERE s.role_group IN ('Accounting production', 'Payroll', 'Legal & advisory', 'Chartered accountants & managers')), 2) AS ProductionFTE,
       COALESCE(any_value(t.training_hours), 0) AS TrainingHours, COALESCE(any_value(p.payslips), 0) AS Payslips
FROM fact_staff s
LEFT JOIN fact_training t USING (month_start, site)
LEFT JOIN fact_payroll p USING (month_start, site)
GROUP BY ALL ORDER BY 1, 2;

CREATE OR REPLACE TABLE model_Usage AS
SELECT week_start AS WeekStart, site AS Site, report AS Report, managers AS Managers, active_managers AS ActiveManagers, views AS Views
FROM fact_usage ORDER BY 1, 2, 3;

-- RLS demo: fictional reserved-domain accounts, one per site manager
CREATE OR REPLACE TABLE model_SiteAccess AS
SELECT 'site' || right(site, 2) || '.manager@example.com' AS UserPrincipalName, site AS Site FROM ref_site ORDER BY 2;

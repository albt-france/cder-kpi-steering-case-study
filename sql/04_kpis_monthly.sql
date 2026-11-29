-- 04_kpis_monthly.sql : every steering KPI by site (and 'All sites') and month, rolling 12 months, YoY and MoM,
-- computed from the model_* tables exactly as the DAX measures do (reference values for tests/dax_validation.dax).

CREATE OR REPLACE TABLE out_kpi_site_month AS
WITH p AS (
    SELECT COALESCE(Site, 'All sites') AS site, MonthStart AS month_start, SUM(Hours) AS hours, SUM(TimeValue) AS time_value,
           SUM(Billed) AS billed, SUM(BilledYearEnd) AS billed_year_end, SUM(BilledTimeValue) AS billed_tv, SUM(WIP) AS wip
    FROM model_Production GROUP BY GROUPING SETS ((Site, MonthStart), (MonthStart))
), r AS (
    SELECT COALESCE(Site, 'All sites') AS site, MonthStart AS month_start, SUM(OpenAR) AS open_ar, SUM(OverdueAR) AS overdue_ar
    FROM model_Receivables GROUP BY GROUPING SETS ((Site, MonthStart), (MonthStart))
), d AS (
    SELECT COALESCE(Site, 'All sites') AS site, MonthStart AS month_start, SUM(Due) AS due, SUM(OnTime) AS on_time
    FROM model_Deadlines GROUP BY GROUPING SETS ((Site, MonthStart), (MonthStart))
), c AS (
    SELECT COALESCE(Site, 'All sites') AS site, MonthStart AS month_start, SUM(ActiveClients) AS active_clients,
           SUM(NewClients) AS new_clients, SUM(LostClients) AS lost_clients
    FROM model_Clients GROUP BY GROUPING SETS ((Site, MonthStart), (MonthStart))
), s AS (
    SELECT COALESCE(Site, 'All sites') AS site, MonthStart AS month_start, SUM(FTE) AS fte, SUM(ProductionFTE) AS production_fte,
           SUM(Leavers) AS leavers, SUM(TrainingHours) AS training_hours, SUM(Payslips) AS payslips
    FROM model_Staff GROUP BY GROUPING SETS ((Site, MonthStart), (MonthStart))
), j AS (
    SELECT p.*, r.open_ar, r.overdue_ar, COALESCE(d.due, 0) AS due, COALESCE(d.on_time, 0) AS on_time, c.active_clients,
           c.new_clients, c.lost_clients, s.fte, s.production_fte, s.leavers, s.training_hours, s.payslips,
           day(m.month_end) AS days, m.working_days
    FROM p
    JOIN dim_month m USING (month_start)
    LEFT JOIN r USING (site, month_start) LEFT JOIN d USING (site, month_start)
    LEFT JOIN c USING (site, month_start) LEFT JOIN s USING (site, month_start)
), w AS (
    SELECT j.*,
           SUM(billed) OVER w12 AS billed_r12, SUM(billed_tv) OVER w12 AS billed_tv_r12,
           SUM(time_value) OVER w3 AS tv_3m, SUM(billed) OVER w3 AS billed_3m, SUM(days) OVER w3 AS days_3m,
           SUM(lost_clients) OVER w12 AS lost_r12, LAG(active_clients, 12) OVER wo AS active_12m_ago,
           SUM(due) OVER w12 AS due_r12, SUM(on_time) OVER w12 AS on_time_r12,
           LAG(billed, 1) OVER wo AS billed_prev_month, LAG(billed, 12) OVER wo AS billed_py
    FROM j
    WINDOW wo AS (PARTITION BY site ORDER BY month_start),
           w12 AS (PARTITION BY site ORDER BY month_start ROWS BETWEEN 11 PRECEDING AND CURRENT ROW),
           w3 AS (PARTITION BY site ORDER BY month_start ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)
)
SELECT w.*,
       billed_r12 / NULLIF(billed_tv_r12, 0) AS realisation_r12,
       billed_r12 / NULLIF(LAG(billed_r12, 12) OVER (PARTITION BY site ORDER BY month_start), 0) - 1 AS billed_r12_yoy,
       billed / NULLIF(billed_prev_month, 0) - 1 AS billed_mom,
       billed / NULLIF(billed_py, 0) - 1 AS billed_yoy,
       wip / NULLIF(tv_3m / days_3m, 0) AS wip_days,
       open_ar / NULLIF(billed_3m, 0) * days_3m AS dso,
       overdue_ar / NULLIF(open_ar, 0) AS overdue_pct,
       on_time_r12 / NULLIF(due_r12, 0) AS on_time_r12_pct,
       1 - lost_r12 / NULLIF(active_12m_ago, 0) AS retention_12m,
       hours / NULLIF(production_fte, 0) AS hours_per_production_fte
FROM w
ORDER BY site, month_start;

-- DSO by segment (E7) and realisation by segment x site x year-to-date (E6)
CREATE OR REPLACE TABLE out_dso_segment AS
WITH b AS (SELECT MonthStart AS month_start, Segment AS segment, SUM(Billed) AS billed FROM model_Production GROUP BY ALL),
     r AS (SELECT MonthStart AS month_start, Segment AS segment, SUM(OpenAR) AS open_ar FROM model_Receivables GROUP BY ALL),
     j AS (SELECT b.*, r.open_ar, day(m.month_end) AS days FROM b JOIN r USING (month_start, segment) JOIN dim_month m USING (month_start))
SELECT month_start, segment, open_ar, billed,
       open_ar / NULLIF(SUM(billed) OVER w3, 0) * SUM(days) OVER w3 AS dso
FROM j
WINDOW w3 AS (PARTITION BY segment ORDER BY month_start ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)
ORDER BY segment, month_start;

-- ============================================================ reference values (same filters as tests/dax_validation.dax)
CREATE OR REPLACE TABLE out_reference_values AS
WITH k AS (SELECT * FROM out_kpi_site_month),
y AS (SELECT year(MonthStart) AS yr, month(MonthStart) AS mo, * FROM model_Production),
st AS (SELECT year(MonthStart) AS yr, * FROM model_Staff)
SELECT 'BILLED_2025' AS kpi_id, 'Billed fees' AS measure, 'Year 2025' AS context, SUM(Billed) AS value FROM y WHERE yr = 2025
UNION ALL SELECT 'HOURS_2025', 'Hours', 'Year 2025', SUM(Hours) FROM y WHERE yr = 2025
UNION ALL SELECT 'TV_2025', 'Time value', 'Year 2025', SUM(TimeValue) FROM y WHERE yr = 2025
UNION ALL SELECT 'REAL_2025', 'Realisation %', 'Year 2025', SUM(Billed) / SUM(BilledTimeValue) FROM y WHERE yr = 2025
UNION ALL SELECT 'REAL_YTD25', 'Realisation %', 'Jan-Oct 2025', SUM(Billed) / SUM(BilledTimeValue) FROM y WHERE yr = 2025 AND mo <= 10
UNION ALL SELECT 'REAL_YTD26', 'Realisation %', 'Jan-Oct 2026', SUM(Billed) / SUM(BilledTimeValue) FROM y WHERE yr = 2026
UNION ALL SELECT 'BILLED_R12_OCT26', 'Billed fees R12', 'Oct 2026', billed_r12 FROM k WHERE site = 'All sites' AND month_start = DATE '2026-10-01'
UNION ALL SELECT 'BILLED_R12_YOY_OCT26', 'Billed fees R12 YoY %', 'Oct 2026', billed_r12_yoy FROM k WHERE site = 'All sites' AND month_start = DATE '2026-10-01'
UNION ALL SELECT 'BILLED_MOM_DEC25', 'Billed fees MoM %', 'Dec 2025', billed_mom FROM k WHERE site = 'All sites' AND month_start = DATE '2025-12-01'
UNION ALL SELECT 'BILLED_YOY_DEC25', 'Billed fees YoY %', 'Dec 2025', billed_yoy FROM k WHERE site = 'All sites' AND month_start = DATE '2025-12-01'
UNION ALL SELECT 'WIP_OCT26', 'Unbilled WIP', 'Oct 2026', wip FROM k WHERE site = 'All sites' AND month_start = DATE '2026-10-01'
UNION ALL SELECT 'WIP_DAYS_OCT26', 'WIP days', 'Oct 2026', wip_days FROM k WHERE site = 'All sites' AND month_start = DATE '2026-10-01'
UNION ALL SELECT 'WIP_DAYS_S07_FEB26', 'WIP days', 'Feb 2026, Site 07', wip_days FROM k WHERE site = 'Site 07' AND month_start = DATE '2026-02-01'
UNION ALL SELECT 'WIP_DAYS_S07_JUN26', 'WIP days', 'Jun 2026, Site 07', wip_days FROM k WHERE site = 'Site 07' AND month_start = DATE '2026-06-01'
UNION ALL SELECT 'AR_OCT26', 'Open receivables', 'Oct 2026', open_ar FROM k WHERE site = 'All sites' AND month_start = DATE '2026-10-01'
UNION ALL SELECT 'OVERDUE_PCT_OCT26', 'Overdue receivables %', 'Oct 2026', overdue_pct FROM k WHERE site = 'All sites' AND month_start = DATE '2026-10-01'
UNION ALL SELECT 'DSO_OCT26', 'DSO', 'Oct 2026', dso FROM k WHERE site = 'All sites' AND month_start = DATE '2026-10-01'
UNION ALL SELECT 'DSO_WINE_OCT26', 'DSO', 'Oct 2026, Winegrowing', dso FROM out_dso_segment WHERE segment = 'Winegrowing' AND month_start = DATE '2026-10-01'
UNION ALL SELECT 'ONTIME_YTD26', 'Deadlines on time %', 'Jan-Oct 2026', SUM(OnTime) * 1.0 / SUM(Due) FROM model_Deadlines WHERE year(MonthStart) = 2026
UNION ALL SELECT 'ACTIVE_OCT26', 'Active clients', 'Oct 2026', active_clients FROM k WHERE site = 'All sites' AND month_start = DATE '2026-10-01'
UNION ALL SELECT 'RETENTION_OCT26', 'Client retention 12m %', 'Oct 2026', retention_12m FROM k WHERE site = 'All sites' AND month_start = DATE '2026-10-01'
UNION ALL SELECT 'HOURS_PER_FTE_2025', 'Hours per production FTE (monthly)', 'Year 2025',
                 (SELECT SUM(Hours) FROM y WHERE yr = 2025) / (SELECT SUM(ProductionFTE) FROM st WHERE yr = 2025)
UNION ALL SELECT 'TRAINING_PER_FTE_2025', 'Training hours per FTE', 'Year 2025',
                 (SELECT SUM(TrainingHours) / (SUM(FTE) / COUNT(DISTINCT MonthStart)) FROM st WHERE yr = 2025)
UNION ALL SELECT 'ADOPT_SP_ZC_PRE', 'Adoption %', 'Site performance, Zone C, weeks of 2 Mar - 4 May 2026',
                 SUM(u.ActiveManagers) * 1.0 / SUM(u.Managers) FROM model_Usage u JOIN model_Site s USING (Site)
                 WHERE s.Zone = 'Zone C' AND u.Report = 'Site performance' AND u.WeekStart BETWEEN DATE '2026-03-02' AND DATE '2026-05-04'
UNION ALL SELECT 'ADOPT_SP_ZC_POST', 'Adoption %', 'Site performance, Zone C, weeks of 18 May - 20 Jul 2026',
                 SUM(u.ActiveManagers) * 1.0 / SUM(u.Managers) FROM model_Usage u JOIN model_Site s USING (Site)
                 WHERE s.Zone = 'Zone C' AND u.Report = 'Site performance' AND u.WeekStart BETWEEN DATE '2026-05-18' AND DATE '2026-07-20';

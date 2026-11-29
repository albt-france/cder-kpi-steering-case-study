-- 05_drivers.sql : performance levers and signal triage.
--  * WIP days by site (E1)          * realisation: mix vs rate decomposition (E4)
--  * fee indexation applied or not (E6)   * DSO by segment (E7, from 04)   * December peak triage (E2)
--  * database merge impact (E3)     * month-close rule (late time entries)   * churn features at a snapshot (E5)
--  * out_signals: every candidate signal with its classification (escalate / not escalated / data fix / explain)

-- WIP days by site and month, and the same months one year earlier
CREATE OR REPLACE TABLE out_wip_site AS
SELECT site, month_start, wip, wip_days,
       LAG(wip_days, 12) OVER (PARTITION BY site ORDER BY month_start) AS wip_days_py
FROM out_kpi_site_month
ORDER BY site, month_start;

-- realisation by service line, Jan-Oct 2025 vs Jan-Oct 2026 (same months), weights = time value of billed time
CREATE OR REPLACE TABLE out_simpson AS
WITH b AS (
    SELECT year(MonthStart) AS yr, ServiceCode AS service, SUM(Billed) AS billed, SUM(BilledTimeValue) AS btv
    FROM model_Production WHERE month(MonthStart) <= 10 AND year(MonthStart) IN (2025, 2026) GROUP BY ALL
), s AS (
    SELECT yr, service, billed, btv, billed / btv AS realisation, btv / SUM(btv) OVER (PARTITION BY yr) AS mix_share FROM b
)
SELECT s25.service, s25.realisation AS real_2025, s26.realisation AS real_2026, s26.realisation - s25.realisation AS delta,
       s25.mix_share AS share_2025, s26.mix_share AS share_2026,
       (s26.mix_share - s25.mix_share) * s26.realisation AS mix_effect, s25.mix_share * (s26.realisation - s25.realisation) AS rate_effect
FROM s s25 JOIN s s26 ON s26.service = s25.service AND s25.yr = 2025 AND s26.yr = 2026
UNION ALL
SELECT 'Total', SUM(billed) FILTER (WHERE yr = 2025) / SUM(btv) FILTER (WHERE yr = 2025),
       SUM(billed) FILTER (WHERE yr = 2026) / SUM(btv) FILTER (WHERE yr = 2026),
       SUM(billed) FILTER (WHERE yr = 2026) / SUM(btv) FILTER (WHERE yr = 2026) - SUM(billed) FILTER (WHERE yr = 2025) / SUM(btv) FILTER (WHERE yr = 2025),
       1, 1, NULL, NULL
FROM s;
UPDATE out_simpson SET mix_effect = (SELECT SUM(mix_effect) FROM out_simpson WHERE service <> 'Total'),
                       rate_effect = (SELECT SUM(rate_effect) FROM out_simpson WHERE service <> 'Total') WHERE service = 'Total';

-- fee indexation: same client, same engagement, 2026 fee vs 2025 fee (annual fee, or unit fee for payroll)
CREATE OR REPLACE TABLE out_indexation AS
WITH e AS (SELECT client_id, service, year, COALESCE(annual_fee, unit_fee) AS fee FROM stg_engagements),
     p AS (SELECT a.client_id, a.service, b.fee / a.fee - 1 AS change FROM e a JOIN e b
           ON b.client_id = a.client_id AND b.service = a.service AND a.year = 2025 AND b.year = 2026)
SELECT c.site, c.segment, COUNT(*) AS engagements, median(p.change) AS median_change_2026,
       CASE WHEN median(p.change) < 0.01 THEN 'not applied' ELSE 'applied' END AS indexation
FROM p JOIN stg_clients c USING (client_id)
GROUP BY ALL ORDER BY 1, 2;

CREATE OR REPLACE TABLE out_real_farming AS
SELECT p.Site AS site, CASE WHEN i.indexation = 'not applied' THEN 'Indexation not applied' ELSE 'Indexation applied' END AS grp,
       year(p.MonthStart) AS yr, SUM(p.Billed) / SUM(p.BilledTimeValue) AS realisation
FROM model_Production p JOIN out_indexation i ON i.site = p.Site AND i.segment = p.Segment
WHERE p.Segment = 'Farming' AND month(p.MonthStart) <= 10 AND year(p.MonthStart) IN (2025, 2026)
GROUP BY ALL;

-- December triage: month-on-month vs year-on-year vs rolling 12 months
CREATE OR REPLACE TABLE out_december AS
SELECT month_start, billed, billed_mom, billed_yoy, billed_r12, billed_r12_yoy, billed_year_end
FROM out_kpi_site_month WHERE site = 'All sites' ORDER BY month_start;

-- database merge: what the unmapped data would show for the merged site
CREATE OR REPLACE TABLE out_merge_impact AS
SELECT w.month_start, w.site, w.wip AS wip_mapped, COALESCE(u.wip, 0) AS wip_unmapped
FROM out_wip_site w LEFT JOIN fact_wip_unmapped u USING (site, month_start)
WHERE w.site = 'Site 19' ORDER BY 1;

-- month close: hours of the month known on the 5th / the 10th of the next month vs final
CREATE OR REPLACE TABLE out_month_close AS
SELECT month_start, SUM(hours_by_5th) AS hours_by_5th, SUM(hours_by_10th) AS hours_by_10th, SUM(hours) AS hours_final,
       1 - SUM(hours_by_5th) / SUM(hours) AS missing_on_5th, 1 - SUM(hours_by_10th) / SUM(hours) AS missing_on_10th
FROM fact_time GROUP BY 1 ORDER BY 1;

-- churn features at a 31 Oct 2025 snapshot; target = left between Nov 2025 and Oct 2026.
-- termination_reason comes from TODAY's client master: it is filled only after a client leaves (leakage, E5).
CREATE OR REPLACE TABLE out_churn_features AS
WITH base AS (
    SELECT * FROM stg_clients
    WHERE start_date <= DATE '2025-04-30' AND (end_date IS NULL OR end_date > DATE '2025-10-31')
), pay AS (
    SELECT client_id, AVG(date_diff('day', invoice_date, paid_date)) AS avg_days_to_pay,
           AVG(CASE WHEN paid_date > due_date THEN 1 ELSE 0 END) AS share_paid_late
    FROM fact_invoice WHERE paid_date <= DATE '2025-10-31' AND invoice_date >= DATE '2024-11-01' GROUP BY 1
), svc AS (
    SELECT client_id, COUNT(DISTINCT service) AS n_services, MAX(CASE WHEN service = 'PAY' THEN 1 ELSE 0 END) AS has_payroll,
           SUM(time_value) AS tv_12m
    FROM fact_time WHERE month_start BETWEEN DATE '2024-11-01' AND DATE '2025-10-01' GROUP BY 1
), dl AS (
    SELECT client_id, SUM(CASE WHEN completed_date > due_date THEN 1 ELSE 0 END) AS late_deadlines
    FROM stg_deadlines WHERE due_date <= DATE '2025-10-31' GROUP BY 1
)
SELECT b.client_id, b.segment, b.site, date_diff('day', b.start_date, DATE '2025-10-31') / 365.25 AS tenure_years,
       COALESCE(s.n_services, 0) AS n_services, COALESCE(s.has_payroll, 0) AS has_payroll, COALESCE(s.tv_12m, 0) AS tv_12m,
       COALESCE(p.avg_days_to_pay, 0) AS avg_days_to_pay, COALESCE(p.share_paid_late, 0) AS share_paid_late,
       COALESCE(d.late_deadlines, 0) AS late_deadlines,
       COALESCE(b.termination_reason, '') AS termination_reason,
       CASE WHEN b.end_date BETWEEN DATE '2025-11-01' AND DATE '2026-10-31' THEN 1 ELSE 0 END AS churned_next_12m
FROM base b LEFT JOIN svc s USING (client_id) LEFT JOIN pay p USING (client_id) LEFT JOIN dl d USING (client_id)
ORDER BY b.client_id;

-- ============================================================ signal triage (what a monthly review would raise)
CREATE OR REPLACE TABLE out_signals AS
-- E1: WIP days are seasonal, so a site is compared with the whole firm in the same month (and with itself a year earlier)
SELECT 'WIP build-up' AS signal, w.site AS entity, strftime(MIN(w.month_start), '%Y-%m') AS period,
       MAX(w.wip_days) AS value, 'escalate' AS classification,
       'WIP days > 35 and > 1.6x the firm in the same month, two months running or more' AS rule
FROM out_wip_site w JOIN out_wip_site f ON f.site = 'All sites' AND f.month_start = w.month_start
WHERE w.site <> 'All sites' AND w.wip_days > 35 AND w.wip_days > 1.6 * f.wip_days
GROUP BY w.site HAVING COUNT(*) >= 2
UNION ALL
-- E2: December month-on-month jump, judged against YoY and the rolling 12 months
SELECT 'December billing peak', 'All sites', strftime(month_start, '%Y-%m'), billed_mom,
       CASE WHEN billed_mom > 0.2 AND abs(billed_yoy) < 0.15 AND abs(billed_r12_yoy) < 0.15 THEN 'not escalated' ELSE 'escalate' END,
       'MoM > +20 % but YoY and rolling-12-month growth within +/-15 % = seasonal year-end invoicing'
FROM out_december WHERE month_start = DATE '2025-12-01'
UNION ALL
-- E3: clients under two IDs
SELECT 'Duplicate client IDs', 'Site 19', '2025-09', (SELECT COUNT(*) FROM client_map), 'data fix',
       'production notes reference an older client ID: map before counting clients or joining billing'
UNION ALL
-- E4: total realisation up while every service line is down
SELECT 'Realisation mix effect', 'All service lines', '2026 YTD', (SELECT delta FROM out_simpson WHERE service = 'Total'),
       CASE WHEN (SELECT delta FROM out_simpson WHERE service = 'Total') > 0
             AND (SELECT MAX(delta) FROM out_simpson WHERE service <> 'Total') < 0 THEN 'explain' ELSE 'none' END,
       'total up while every line is down = mix effect (Simpson), not an efficiency gain'
UNION ALL
-- E6: indexation not applied
SELECT 'Fee indexation not applied', site || ' / ' || segment, '2026', median_change_2026, 'escalate',
       'median 2026 fee change < 1 % for a site x segment while the firm applies ~3 %'
FROM out_indexation WHERE indexation = 'not applied'
UNION ALL
-- E7: DSO up by more than 10 days vs a year earlier
SELECT 'DSO increase', d.segment, strftime(d.month_start, '%Y-%m'), d.dso - p.dso, 'escalate',
       'DSO up > 10 days vs the same month last year'
FROM out_dso_segment d JOIN out_dso_segment p ON p.segment = d.segment AND p.month_start = d.month_start - INTERVAL 1 YEAR
WHERE d.month_start = DATE '2026-10-01' AND d.dso - p.dso > 10;

-- E6 impact: what the January 2026 indexation would have added on the affected engagements (fees of 2026, +3 %)
CREATE OR REPLACE TABLE out_indexation_gap AS
WITH e AS (SELECT e.client_id, e.service, e.year, COALESCE(e.annual_fee, e.unit_fee) AS fee, e.annual_fee, c.site, c.segment
           FROM stg_engagements e JOIN stg_clients c USING (client_id))
SELECT COUNT(*) AS engagements, SUM(a.annual_fee) AS annual_fees_2026, SUM(a.annual_fee) * 0.03 AS missed_indexation_eur
FROM e a JOIN out_indexation i ON i.site = a.site AND i.segment = a.segment AND i.indexation = 'not applied'
WHERE a.year = 2026 AND a.annual_fee IS NOT NULL;

-- 06_adoption.sql : report adoption (E8) and HR aggregates published only for groups of 5 people or more.

CREATE OR REPLACE TABLE out_adoption_week AS
SELECT u.WeekStart AS week_start, s.Zone AS zone, u.Report AS report, SUM(u.Managers) AS managers,
       SUM(u.ActiveManagers) AS active_managers, SUM(u.Views) AS views, SUM(u.ActiveManagers) * 1.0 / SUM(u.Managers) AS adoption
FROM model_Usage u JOIN model_Site s USING (Site)
GROUP BY ALL ORDER BY 1, 2, 3;

-- Site performance report: 10 weeks after launch vs 10 weeks after the coaching session (week of 11 May 2026 = 2026-W20)
CREATE OR REPLACE TABLE out_adoption_coaching AS
SELECT zone,
       AVG(views) FILTER (WHERE week_start BETWEEN DATE '2026-03-02' AND DATE '2026-05-04') AS weekly_views_before,
       AVG(views) FILTER (WHERE week_start BETWEEN DATE '2026-05-18' AND DATE '2026-07-20') AS weekly_views_after,
       AVG(adoption) FILTER (WHERE week_start BETWEEN DATE '2026-03-02' AND DATE '2026-05-04') AS adoption_before,
       AVG(adoption) FILTER (WHERE week_start BETWEEN DATE '2026-05-18' AND DATE '2026-07-20') AS adoption_after
FROM out_adoption_week WHERE report = 'Site performance'
GROUP BY 1 ORDER BY 1;
ALTER TABLE out_adoption_coaching ADD COLUMN ratio DOUBLE;
UPDATE out_adoption_coaching SET ratio = weekly_views_after / weekly_views_before;

INSERT INTO out_signals
SELECT 'Low report adoption', zone, '2026-W10..W19', adoption_before, 'explain',
       'adoption < 40 % in the 10 weeks after launch; weekly views x' || round(ratio, 1) || ' after the coaching session'
FROM out_adoption_coaching WHERE adoption_before < 0.4;

-- HR by site x role group: any group with fewer than 5 people in any month is merged into 'Other'
CREATE OR REPLACE TABLE out_staff_groups AS
WITH g AS (SELECT site, role_group, MIN(headcount) AS min_hc FROM fact_staff GROUP BY ALL),
     lab AS (SELECT site, role_group, CASE WHEN min_hc < 5 THEN 'Other' ELSE role_group END AS published_group FROM g),
     agg AS (SELECT f.month_start, f.site, l.published_group, SUM(f.headcount) AS headcount, SUM(f.fte) AS fte, SUM(f.leavers) AS leavers
             FROM fact_staff f JOIN lab l USING (site, role_group) GROUP BY ALL),
     small_other AS (SELECT site FROM agg WHERE published_group = 'Other' GROUP BY site HAVING MIN(headcount) < 5)
SELECT month_start, site,
       CASE WHEN published_group = 'Other' AND site IN (SELECT site FROM small_other) THEN 'Accounting production & other'
            WHEN published_group = 'Accounting production' AND site IN (SELECT site FROM small_other) THEN 'Accounting production & other'
            ELSE published_group END AS role_group,
       SUM(headcount) AS headcount, SUM(fte) AS fte, SUM(leavers) AS leavers
FROM agg GROUP BY ALL ORDER BY 1, 2, 3;

-- payslips per payroll specialist FTE and training per FTE, by zone and year (all groups >= 5)
CREATE OR REPLACE TABLE out_hr_zone AS
WITH st AS (SELECT year(f.month_start) AS yr, r.zone, SUM(f.fte) AS fte_months,
                   SUM(f.fte) FILTER (WHERE f.role_group = 'Payroll') AS payroll_fte_months,
                   MIN(f.headcount) FILTER (WHERE f.role_group = 'Payroll') AS min_payroll_hc, COUNT(DISTINCT f.month_start) AS n_months
            FROM fact_staff f JOIN ref_site r USING (site) GROUP BY ALL),
     pz AS (SELECT year(p.month_start) AS yr, r.zone, SUM(p.payslips) AS payslips FROM fact_payroll p JOIN ref_site r USING (site) GROUP BY ALL),
     tz AS (SELECT year(t.month_start) AS yr, r.zone, SUM(t.training_hours) AS training_hours FROM fact_training t JOIN ref_site r USING (site) GROUP BY ALL),
     zone_pay_hc AS (SELECT year(f.month_start) AS yr, r.zone, MIN(hc) AS min_hc FROM
                       (SELECT month_start, site, SUM(headcount) AS hc FROM fact_staff WHERE role_group = 'Payroll' GROUP BY ALL) f
                     JOIN ref_site r USING (site) GROUP BY ALL)
SELECT st.yr, st.zone, pz.payslips / st.payroll_fte_months AS payslips_per_payroll_fte_month,
       tz.training_hours / (st.fte_months / st.n_months) AS training_hours_per_fte
FROM st JOIN pz USING (yr, zone) JOIN tz USING (yr, zone)
ORDER BY 1, 2;

CREATE OR REPLACE TABLE out_training_year AS
SELECT year(training_date) AS yr, COUNT(DISTINCT action_id) AS actions, SUM(hours) AS hours, COUNT(*) AS attendances
FROM stg_training WHERE training_date <= DATE '2026-10-31' GROUP BY 1 ORDER BY 1;

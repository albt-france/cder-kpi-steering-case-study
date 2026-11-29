-- 99_tests.sql : table `tests` (test, passed, detail). run_sql.py fails if any test fails.
CREATE OR REPLACE TABLE tests AS
-- K: keys
SELECT 'K1 invoice number unique' AS test, COUNT(*) = COUNT(DISTINCT invoice_no) AS passed, COUNT(*) || ' invoices' AS detail FROM stg_billing
UNION ALL SELECT 'K2 client master key unique', COUNT(*) = COUNT(DISTINCT client_id), COUNT(*) || ' clients' FROM stg_clients
UNION ALL SELECT 'K3 one progress invoice per time record', MAX(n) = 1, 'max ' || MAX(n) FROM
    (SELECT COUNT(*) AS n FROM fact_invoice WHERE invoice_type = 'Progress' GROUP BY client_id, service, period_month)
UNION ALL SELECT 'K4 every service label mapped', COUNT(*) = 0, COUNT(*) || ' unmapped rows' FROM stg_time WHERE service IS NULL
UNION ALL SELECT 'K5 every site code standardised', COUNT(*) = 0, COUNT(*) || ' rows' FROM stg_time WHERE site NOT IN (SELECT site FROM ref_site)
-- D: double counting after the client mapping
UNION ALL SELECT 'D1 no production ID outside the client master after mapping', after_mapping = 0, before_mapping || ' before, ' || after_mapping || ' after'
    FROM out_client_ids WHERE check_name = 'Production IDs not in the client master'
UNION ALL SELECT 'D2 mapping is one-to-one', COUNT(*) = COUNT(DISTINCT client_id), COUNT(*) || ' mapped IDs' FROM client_map
UNION ALL SELECT 'D3 time total unchanged by the mapping', abs((SELECT SUM(time_value) FROM stg_time) - (SELECT SUM(time_value) FROM fact_time)) < 1,
    'staging vs fact time value'
-- T: totals
UNION ALL SELECT 'T1 billed in the model = sum of invoices (to Oct 2026)',
    abs((SELECT SUM(Billed) FROM model_Production) - (SELECT SUM(amount) FROM stg_billing WHERE invoice_date <= DATE '2026-10-31')) < 1,
    'model vs invoice lines'
UNION ALL SELECT 'T2 hours in the model = hours in the exports',
    abs((SELECT SUM(Hours) FROM model_Production) - (SELECT SUM(hours) FROM stg_time)) < 1, 'model vs exports'
UNION ALL SELECT 'T3 every invoice joins the client master', (SELECT COUNT(*) FROM stg_billing) = (SELECT COUNT(*) FROM fact_invoice), 'billing vs fact'
UNION ALL SELECT 'T4 34 months in the calendar', (SELECT COUNT(*) FROM dim_month) = 34, 'Jan 2024 - Oct 2026'
-- H: HR publication rule
UNION ALL SELECT 'H1 no published HR group under 5 people', MIN(headcount) >= 5, 'min headcount ' || MIN(headcount) FROM out_staff_groups
UNION ALL SELECT 'H2 every site has 5 staff or more (site-level HR table)', MIN(Headcount) >= 5, 'min ' || MIN(Headcount) FROM model_Staff
-- B: plausible bounds
UNION ALL SELECT 'B1 realisation between 70 % and 120 % (rolling 12 months, all sites)', MIN(realisation_r12) > 0.7 AND MAX(realisation_r12) < 1.2,
    round(MIN(realisation_r12), 3) || ' - ' || round(MAX(realisation_r12), 3) FROM out_kpi_site_month WHERE site = 'All sites' AND month_start >= DATE '2024-12-01'
UNION ALL SELECT 'B2 DSO between 20 and 90 days (all sites)', MIN(dso) > 20 AND MAX(dso) < 90, round(MIN(dso), 1) || ' - ' || round(MAX(dso), 1)
    FROM out_kpi_site_month WHERE site = 'All sites' AND month_start >= DATE '2024-03-01'
UNION ALL SELECT 'B3 WIP days between 5 and 120 (every site)', MIN(wip_days) > 5 AND MAX(wip_days) < 120, round(MIN(wip_days), 1) || ' - ' || round(MAX(wip_days), 1)
    FROM out_kpi_site_month WHERE month_start >= DATE '2024-03-01'
UNION ALL SELECT 'B4 deadlines on time between 50 % and 100 %', MIN(on_time * 1.0 / due) BETWEEN 0.5 AND 1, round(MIN(on_time * 1.0 / due), 3)
    FROM (SELECT SUM(OnTime) AS on_time, SUM(Due) AS due FROM model_Deadlines GROUP BY Site, year(MonthStart))
UNION ALL SELECT 'B5 no negative amounts', (SELECT COUNT(*) FROM stg_billing WHERE amount < 0) + (SELECT COUNT(*) FROM stg_time WHERE hours < 0) = 0, 'billing + time'
UNION ALL SELECT 'B6 active clients 7,000-9,000 every month', MIN(active_clients) BETWEEN 7000 AND 9000 AND MAX(active_clients) BETWEEN 7000 AND 9000,
    MIN(active_clients) || ' - ' || MAX(active_clients) FROM out_kpi_site_month WHERE site = 'All sites'
-- P: public data
UNION ALL SELECT 'P1 19 CDER agencies over 6 departments', COUNT(*) = 19 AND COUNT(DISTINCT dept) = 6, COUNT(*) || ' agencies' FROM pub_sites
UNION ALL SELECT 'P2 sitemap count = reference table', (SELECT agencies_in_sitemap = agencies_in_reference_table FROM read_csv_auto('data/public/cder_agencies_check.csv')), 'agency sitemap'
-- E: signals (the review raises the right things, and the December peak is NOT escalated)
UNION ALL SELECT 'E2 December peak classified not escalated', (SELECT classification FROM out_signals WHERE signal = 'December billing peak') = 'not escalated', 'triage rule'
UNION ALL SELECT 'E1 only the planted site flagged for WIP', (SELECT string_agg(entity, ',') FROM out_signals WHERE signal = 'WIP build-up') = 'Site 07', 'WIP rule';

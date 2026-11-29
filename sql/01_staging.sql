-- 01_staging.sql : one clean, typed table per raw export (names unified, separators, decimal commas and dates fixed).
-- Raw files are landed as text by src/land_raw.py (data/raw/landing/*.parquet): all the cleaning happens here.

CREATE OR REPLACE TABLE ref_service AS
SELECT * FROM (VALUES ('BK', 'Bookkeeping', 1), ('AA', 'Annual accounts & tax return', 2), ('PAY', 'Payroll', 3),
                      ('LEG', 'Legal', 4), ('ADV', 'Advisory', 5)) t(service, service_name, service_order);

-- Production / time: 4 zone exports, 4 layouts (names, site codes, month formats, decimal commas)
CREATE OR REPLACE TABLE stg_time AS
WITH u AS (
    SELECT 'Zone A' AS src_zone, "Client ID" AS prod_client_id, "Site" AS site, "Mission" AS service_raw,
           CAST("Month" AS DATE) AS month_start, CAST("Hours" AS DOUBLE) AS hours,
           CAST("Time value (EUR)" AS DOUBLE) AS time_value, CAST("Entry date" AS DATE) AS entry_date, "Notes" AS note
    FROM read_parquet('data/raw/landing/production_export_a.parquet')
    UNION ALL
    SELECT 'Zone B', client_code, 'Site ' || substr(site, 2), service, CAST(month || '-01' AS DATE), CAST(hrs AS DOUBLE),
           CAST(value_eur AS DOUBLE), CAST(strptime(entered_on, '%d/%m/%Y') AS DATE), comment
    FROM read_parquet('data/raw/landing/production_export_b.parquet')
    UNION ALL
    SELECT 'Zone C', "CLIENT", 'Site ' || right("SITE", 2), "SERVICE_LINE", CAST(strptime('01/' || "MONTH", '%d/%m/%Y') AS DATE),
           CAST(replace("HOURS", ',', '.') AS DOUBLE), CAST(replace("VALUE", ',', '.') AS DOUBLE),
           CAST(strptime("ENTRY_DATE", '%d/%m/%Y') AS DATE), "NOTE"
    FROM read_parquet('data/raw/landing/production_export_c.parquet')
    UNION ALL
    SELECT 'Zone D', "Code client", "Agence", "Ligne de service", CAST("Mois" || '-01' AS DATE), CAST("Heures" AS DOUBLE),
           CAST("Valeur (EUR)" AS DOUBLE), CAST("Date de saisie" AS DATE), "Commentaire"
    FROM read_parquet('data/raw/landing/production_export_d.parquet')
)
SELECT u.src_zone, u.prod_client_id, u.site, s.service, u.service_raw, u.month_start, u.hours, u.time_value, u.entry_date, u.note
FROM u
LEFT JOIN ref_service s ON upper(trim(u.service_raw)) IN (s.service, upper(s.service_name));

-- Billing: ';' separator, decimal comma, dd/mm/yyyy, French headers, empty strings for missing values
CREATE OR REPLACE TABLE stg_billing AS
SELECT "N° facture" AS invoice_no,
       CAST(strptime("Date facture", '%d/%m/%Y') AS DATE) AS invoice_date,
       "Client" AS billing_client_id, "Site" AS site, "Code prestation" AS service, "Type" AS invoice_type,
       CASE WHEN "Période" = '' THEN NULL ELSE CAST("Période" || '-01' AS DATE) END AS period_month,
       CAST(replace("Montant HT", ',', '.') AS DECIMAL(14, 2)) AS amount,
       CAST(strptime("Echéance", '%d/%m/%Y') AS DATE) AS due_date,
       CASE WHEN "Date règlement" = '' THEN NULL ELSE CAST(strptime("Date règlement", '%d/%m/%Y') AS DATE) END AS paid_date
FROM read_parquet('data/raw/landing/billing_export.parquet');

CREATE OR REPLACE TABLE stg_clients AS
SELECT client_id, site, segment, CAST(fy_end_month AS INTEGER) AS fy_end_month, CAST(start_date AS DATE) AS start_date,
       CASE WHEN end_date = '' THEN NULL ELSE CAST(end_date AS DATE) END AS end_date,
       NULLIF(termination_reason, '') AS termination_reason, services_contracted, CAST(employees AS INTEGER) AS employees
FROM read_parquet('data/raw/landing/clients.parquet');

CREATE OR REPLACE TABLE stg_payroll AS
SELECT client_id, CAST(month || '-01' AS DATE) AS month_start, CAST(payslips AS INTEGER) AS payslips
FROM read_parquet('data/raw/landing/payroll_activity.parquet');

CREATE OR REPLACE TABLE stg_engagements AS
SELECT engagement_id, client_id, service, CAST(year AS INTEGER) AS year, fee_basis,
       TRY_CAST(NULLIF(annual_fee_eur, '') AS DOUBLE) AS annual_fee, TRY_CAST(NULLIF(unit_fee_eur, '') AS DOUBLE) AS unit_fee
FROM read_parquet('data/raw/landing/engagements.parquet');

CREATE OR REPLACE TABLE stg_deadlines AS
SELECT client_id, deadline_type, CAST(fiscal_year_end AS DATE) AS fiscal_year_end, CAST(due_date AS DATE) AS due_date,
       CAST(completed_date AS DATE) AS completed_date
FROM read_parquet('data/raw/landing/deadlines.parquet');

CREATE OR REPLACE TABLE stg_staff AS
SELECT employee_id, site, role, CAST(fte AS DOUBLE) AS fte, CAST(hire_date AS DATE) AS hire_date,
       CASE WHEN exit_date = '' THEN NULL ELSE CAST(exit_date AS DATE) END AS exit_date,
       CASE WHEN role IN ('Accountant', 'Accounting assistant') THEN 'Accounting production'
            WHEN role = 'Payroll specialist' THEN 'Payroll'
            WHEN role IN ('Chartered accountant', 'Site manager') THEN 'Chartered accountants & managers'
            WHEN role IN ('Legal advisor', 'Advisor') THEN 'Legal & advisory'
            ELSE 'Support' END AS role_group
FROM read_parquet('data/raw/landing/staff.parquet');

CREATE OR REPLACE TABLE stg_training AS
SELECT action_id, CAST(date AS DATE) AS training_date, employee_id, topic, CAST(hours AS DOUBLE) AS hours
FROM read_parquet('data/raw/landing/training.parquet');

CREATE OR REPLACE TABLE stg_usage AS
SELECT manager_id, site, report, CAST(week_start AS DATE) AS week_start, CAST(views AS INTEGER) AS views
FROM read_parquet('data/raw/landing/report_usage.parquet');

CREATE OR REPLACE TABLE stg_managers AS SELECT manager_id, site FROM read_parquet('data/raw/landing/managers.parquet');

CREATE OR REPLACE TABLE ref_site AS
SELECT DISTINCT site, CASE WHEN CAST(right(site, 2) AS INT) <= 6 THEN 'Zone A' WHEN CAST(right(site, 2) AS INT) <= 11 THEN 'Zone B'
                           WHEN CAST(right(site, 2) AS INT) <= 15 THEN 'Zone C' ELSE 'Zone D' END AS zone
FROM stg_clients;

CREATE OR REPLACE TABLE holidays AS SELECT CAST(date AS DATE) AS d, name FROM read_csv_auto('data/public/holidays_fr.csv');

CREATE OR REPLACE TABLE dim_month AS
SELECT CAST(m AS DATE) AS month_start, CAST(last_day(m) AS DATE) AS month_end, year(m) AS year, month(m) AS month,
       strftime(m, '%Y-%m') AS year_month,
       (SELECT COUNT(*) FROM generate_series(CAST(m AS DATE), CAST(last_day(m) AS DATE), INTERVAL 1 DAY) g(d)
        WHERE isodow(g.d) <= 5 AND CAST(g.d AS DATE) NOT IN (SELECT d FROM holidays)) AS working_days
FROM generate_series(DATE '2024-01-01', DATE '2026-10-01', INTERVAL 1 MONTH) t(m);

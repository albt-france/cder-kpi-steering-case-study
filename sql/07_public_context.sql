-- 07_public_context.sql : PUBLIC DATA only. CDER's footprint (agency sitemap), accounting legal units per department
-- (SIRENE counts), business creations (INSEE) and the French accounting market (Eurostat SBS, NACE M69.2).

CREATE OR REPLACE TABLE pub_sites AS SELECT * FROM read_csv('data/reference/sites_public.csv', types = {'dept': 'VARCHAR'});
CREATE OR REPLACE TABLE pub_units AS SELECT * FROM read_csv('data/public/sirene_accounting_units.csv', types = {'dept': 'VARCHAR'});
CREATE OR REPLACE TABLE pub_crea AS SELECT * FROM read_csv('data/public/insee_creations.csv', types = {'dept': 'VARCHAR'});
CREATE OR REPLACE TABLE pub_eurostat AS SELECT * FROM read_csv_auto('data/public/eurostat_m692_fr.csv');

CREATE OR REPLACE TABLE out_public_dept AS
WITH s AS (SELECT dept, COUNT(*) AS cder_agencies FROM pub_sites GROUP BY 1),
     c AS (SELECT dept, MAX(creations) FILTER (WHERE year = 2022) AS creations_2022, MAX(creations) FILTER (WHERE year = 2025) AS creations_2025
           FROM pub_crea WHERE series = 'total' GROUP BY 1),
     mi AS (SELECT dept, MAX(creations) FILTER (WHERE year = 2025) AS micro_2025 FROM pub_crea WHERE series = 'micro_entrepreneurs' GROUP BY 1)
SELECT u.dept, u.dept_name, COALESCE(s.cder_agencies, 0) AS cder_agencies, u.accounting_units_69_20Z AS accounting_units,
       c.creations_2022, c.creations_2025, mi.micro_2025, c.creations_2025 / c.creations_2022 - 1 AS creations_change_2022_2025,
       u.accounting_units_69_20Z / c.creations_2025 * 10000 AS units_per_10k_creations
FROM pub_units u LEFT JOIN s USING (dept) LEFT JOIN c USING (dept) LEFT JOIN mi USING (dept)
WHERE u.dept <> 'R44'
ORDER BY cder_agencies DESC, u.dept;

CREATE OR REPLACE TABLE out_public_creations AS
SELECT dept, dept_name, year, creations FROM pub_crea WHERE series = 'total' AND year >= 2015 ORDER BY 1, 3;

CREATE OR REPLACE TABLE out_public_eurostat AS
SELECT year,
       MAX(value) FILTER (WHERE indicator = 'ENT_NR') AS enterprises,
       MAX(value) FILTER (WHERE indicator = 'EMP_NR') AS persons_employed,
       MAX(value) FILTER (WHERE indicator = 'NETTUR_MEUR') AS net_turnover_meur,
       MAX(value) FILTER (WHERE indicator = 'NETTUR_EMP_TEUR') AS turnover_per_person_teur
FROM pub_eurostat GROUP BY 1 ORDER BY 1;

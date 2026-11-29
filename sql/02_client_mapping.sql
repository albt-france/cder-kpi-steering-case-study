-- 02_client_mapping.sql : after the September 2025 database merge, some clients exist under two IDs
-- (new ID in the production tool, original ID in billing and in the client master). The production note keeps the old ID.

CREATE OR REPLACE TABLE client_map AS
SELECT prod_client_id,
       any_value(regexp_extract(note, 'Migrated from (C[0-9]{5})', 1)) AS client_id,
       min(month_start) AS first_month_new_id
FROM stg_time
WHERE note LIKE 'Migrated from %'
GROUP BY prod_client_id;

CREATE OR REPLACE TABLE time_m AS
SELECT t.*, COALESCE(m.client_id, t.prod_client_id) AS client_id
FROM stg_time t
LEFT JOIN client_map m USING (prod_client_id);

-- impact: distinct clients seen in production + billing, before and after the mapping
CREATE OR REPLACE TABLE out_client_ids AS
WITH ids_before AS (SELECT prod_client_id AS id FROM stg_time UNION SELECT billing_client_id FROM stg_billing),
     ids_after AS (SELECT client_id AS id FROM time_m UNION SELECT billing_client_id FROM stg_billing)
SELECT 'Distinct client IDs (production + billing)' AS check_name,
       (SELECT COUNT(*) FROM ids_before) AS before_mapping, (SELECT COUNT(*) FROM ids_after) AS after_mapping
UNION ALL
SELECT 'Production IDs not in the client master',
       (SELECT COUNT(DISTINCT prod_client_id) FROM stg_time WHERE prod_client_id NOT IN (SELECT client_id FROM stg_clients)),
       (SELECT COUNT(DISTINCT client_id) FROM time_m WHERE client_id NOT IN (SELECT client_id FROM stg_clients))
UNION ALL
SELECT 'Clients with two IDs (mapping rows)', (SELECT COUNT(*) FROM client_map), 0;

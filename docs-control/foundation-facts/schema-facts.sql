-- schema-facts.sql: the read-only catalog reads behind docs-control/foundation-facts/schema-facts.json (RL-61).
-- Run each query read-only against bc_platform_dev (the bc-postgres MCP tool pg_query, which accepts SELECT only,
-- or psql with default_transaction_read_only=on) and record its rows, in this order, under the key named in its header.
-- Each query reads the system catalog only. No row of any table is read, and nothing is written.

-- query: state_columns
SELECT n.nspname AS schema_name, c.relname AS table_name, a.attname AS column_name
FROM pg_attribute a JOIN pg_class c ON c.oid = a.attrelid JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE c.relkind = 'r' AND a.attnum > 0 AND NOT a.attisdropped
  AND a.attname IN ('governance_state_code', 'lifecycle_state', 'lifecycle_state_code', 'intent_state_code')
  AND n.nspname NOT IN ('pg_catalog', 'information_schema')
ORDER BY 1, 2, 3;

-- query: state_checks
SELECT n.nspname AS schema_name, c.relname AS table_name, a.attname AS column_name, con.conname AS constraint_name, pg_get_constraintdef(con.oid) AS constraint_def
FROM pg_constraint con JOIN pg_class c ON c.oid = con.conrelid JOIN pg_namespace n ON n.oid = c.relnamespace
JOIN pg_attribute a ON a.attrelid = c.oid AND a.attnum = ANY (con.conkey)
WHERE con.contype = 'c' AND c.relkind = 'r'
  AND a.attname IN ('governance_state_code', 'lifecycle_state', 'lifecycle_state_code', 'intent_state_code')
  AND pg_get_constraintdef(con.oid) LIKE '%= ANY (ARRAY[%'
ORDER BY 1, 2, 3, 4;

-- query: transition_edges
WITH fn AS (
  SELECT n.nspname AS schema_name, p.proname AS function_name, pg_get_functiondef(p.oid) AS body
  FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace
  WHERE (n.nspname, p.proname) IN (('contract','fn_contract_version_transition_legal'),('mcf','fn_mcv_state_transition_check'),('metric','fn_intentional_reuse_pattern_transition_legal'))
), region AS (
  SELECT schema_name, function_name, md5(body) AS body_md5,
         coalesce(substring(body from 'NOT IN \((.*?)\) THEN'), substring(body from 'IF NOT \((.*?)\n  \) THEN')) AS edge_region,
         body
  FROM fn
)
SELECT r.schema_name, r.function_name, r.body_md5, m.ord AS edge_ordinal,
       coalesce(m.pair[1], m.pair[3]) AS from_state_code, coalesce(m.pair[2], m.pair[4]) AS to_state_code,
       (r.body ~ ('IF\s+OLD\.governance_state_code=''' || coalesce(m.pair[1], m.pair[3]) || '''\s+AND\s+NEW\.governance_state_code=''' || coalesce(m.pair[2], m.pair[4]) || '''\s+THEN\s+RAISE EXCEPTION')) AS hard_closed_flag
FROM region r
CROSS JOIN LATERAL regexp_matches(r.edge_region, '\(''([a-z_]+)'', ''([a-z_]+)''\)|OLD\.governance_state_code=''([a-z_]+)''\s+AND NEW\.governance_state_code=''([a-z_]+)''', 'g') WITH ORDINALITY AS m(pair, ord)
ORDER BY 1, 2, 4;

-- query: transition_triggers
SELECT n.nspname AS schema_name, c.relname AS table_name, t.tgname AS trigger_name, pn.nspname || '.' || p.proname AS function_name
FROM pg_trigger t JOIN pg_class c ON c.oid = t.tgrelid JOIN pg_namespace n ON n.oid = c.relnamespace
JOIN pg_proc p ON p.oid = t.tgfoid JOIN pg_namespace pn ON pn.oid = p.pronamespace
WHERE NOT t.tgisinternal
  AND (pn.nspname, p.proname) IN (('contract','fn_contract_version_transition_legal'),('mcf','fn_mcv_state_transition_check'),('metric','fn_intentional_reuse_pattern_transition_legal'))
ORDER BY 1, 2, 3;

-- query: contract_kind_checks
SELECT n.nspname AS schema_name, c.relname AS table_name, con.conname AS constraint_name, pg_get_constraintdef(con.oid) AS kind_check_def
FROM pg_constraint con JOIN pg_class c ON c.oid = con.conrelid JOIN pg_namespace n ON n.oid = c.relnamespace
JOIN pg_attribute a ON a.attrelid = c.oid AND a.attnum = ANY (con.conkey)
WHERE con.contype = 'c' AND c.relkind = 'r' AND a.attname = 'contract_family_code'
  AND pg_get_constraintdef(con.oid) LIKE '%= ANY (ARRAY[%'
ORDER BY 1, 2, 3;

-- query: contract_version_tables
SELECT n.nspname AS schema_name, c.relname AS table_name
FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE c.relkind = 'r' AND n.nspname IN ('contract', 'mcf') AND c.relname LIKE '%contract_version'
ORDER BY 1, 2;

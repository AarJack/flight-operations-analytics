-- ============================================================
-- CAA AIRPORT DIMENSION
-- ============================================================

DROP TABLE IF EXISTS gold.dim_caa_airport CASCADE;

CREATE TABLE gold.dim_caa_airport AS
SELECT
    ROW_NUMBER() OVER (
        ORDER BY reporting_airport
    )::INTEGER AS caa_airport_key,
    reporting_airport
FROM (
    SELECT DISTINCT reporting_airport
    FROM gold.fact_punctuality
    WHERE reporting_airport IS NOT NULL
) airports;


-- ============================================================
-- KEYS / INDEXES
-- ============================================================

ALTER TABLE gold.dim_caa_airport
ADD PRIMARY KEY (caa_airport_key);

CREATE UNIQUE INDEX ux_dim_caa_airport_name
ON gold.dim_caa_airport (reporting_airport);


-- ============================================================
-- AIRPORT ENRICHMENT ATTRIBUTES
-- Populated by src/enrich_airports.py
-- ============================================================

ALTER TABLE gold.dim_caa_airport
    ADD COLUMN airport_iata VARCHAR(3),
    ADD COLUMN city VARCHAR(100),
    ADD COLUMN country VARCHAR(100),
    ADD COLUMN latitude NUMERIC(9,6),
    ADD COLUMN longitude NUMERIC(9,6),
    ADD COLUMN is_uk_airport BOOLEAN;
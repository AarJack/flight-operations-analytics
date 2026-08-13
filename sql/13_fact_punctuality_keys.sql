-- ============================================================
-- ADD DIMENSION KEYS TO EXISTING CAA FACT TABLE
-- ============================================================


-- Add key columns
ALTER TABLE gold.fact_punctuality
ADD COLUMN IF NOT EXISTS caa_airport_key BIGINT,
ADD COLUMN IF NOT EXISTS caa_airline_key BIGINT,
ADD COLUMN IF NOT EXISTS caa_route_key BIGINT;


-- ============================================================
-- AIRPORT KEY
-- ============================================================

UPDATE gold.fact_punctuality f
SET caa_airport_key = d.caa_airport_key
FROM gold.dim_caa_airport d
WHERE f.reporting_airport = d.reporting_airport;


-- ============================================================
-- AIRLINE KEY
-- ============================================================

UPDATE gold.fact_punctuality f
SET caa_airline_key = d.caa_airline_key
FROM gold.dim_caa_airline d
WHERE f.airline_name = d.airline_name;


-- ============================================================
-- ROUTE KEY
-- ============================================================

UPDATE gold.fact_punctuality f
SET caa_route_key = d.caa_route_key
FROM gold.dim_caa_route d
WHERE f.reporting_airport = d.reporting_airport
  AND f.origin_destination = d.origin_destination
  AND f.origin_destination_country
      IS NOT DISTINCT FROM d.origin_destination_country
  AND f.arrival_departure = d.arrival_departure;


-- ============================================================
-- INDEXES
-- ============================================================

CREATE INDEX IF NOT EXISTS ix_fact_punctuality_airport
ON gold.fact_punctuality (caa_airport_key);

CREATE INDEX IF NOT EXISTS ix_fact_punctuality_airline
ON gold.fact_punctuality (caa_airline_key);

CREATE INDEX IF NOT EXISTS ix_fact_punctuality_route
ON gold.fact_punctuality (caa_route_key);
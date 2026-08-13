-- ============================================================
-- CAA AIRPORT DIMENSION
-- ============================================================

DROP TABLE IF EXISTS gold.dim_caa_airport CASCADE;

CREATE TABLE gold.dim_caa_airport AS
SELECT
    ROW_NUMBER() OVER (
        ORDER BY reporting_airport
    ) AS caa_airport_key,
    reporting_airport
FROM (
    SELECT DISTINCT reporting_airport
    FROM gold.fact_punctuality
    WHERE reporting_airport IS NOT NULL
) airports;

ALTER TABLE gold.dim_caa_airport
ADD PRIMARY KEY (caa_airport_key);

CREATE UNIQUE INDEX ux_dim_caa_airport_name
ON gold.dim_caa_airport (reporting_airport);
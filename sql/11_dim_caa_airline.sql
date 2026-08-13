-- ============================================================
-- CAA AIRLINE DIMENSION
-- ============================================================

DROP TABLE IF EXISTS gold.dim_caa_airline CASCADE;

CREATE TABLE gold.dim_caa_airline AS
SELECT
    ROW_NUMBER() OVER (
        ORDER BY airline_name
    ) AS caa_airline_key,
    airline_name
FROM (
    SELECT DISTINCT airline_name
    FROM gold.fact_punctuality
    WHERE airline_name IS NOT NULL
) airlines;

ALTER TABLE gold.dim_caa_airline
ADD PRIMARY KEY (caa_airline_key);

CREATE UNIQUE INDEX ux_dim_caa_airline_name
ON gold.dim_caa_airline (airline_name);
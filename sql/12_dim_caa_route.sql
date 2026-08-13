-- ============================================================
-- CAA ROUTE DIMENSION
-- ============================================================

DROP TABLE IF EXISTS gold.dim_caa_route CASCADE;

CREATE TABLE gold.dim_caa_route AS
SELECT
    ROW_NUMBER() OVER (
        ORDER BY
            reporting_airport,
            origin_destination,
            arrival_departure
    ) AS caa_route_key,

    reporting_airport,
    origin_destination,
    origin_destination_country,
    arrival_departure

FROM (
    SELECT DISTINCT
        reporting_airport,
        origin_destination,
        origin_destination_country,
        arrival_departure
    FROM gold.fact_punctuality
    WHERE reporting_airport IS NOT NULL
      AND origin_destination IS NOT NULL
      AND arrival_departure IS NOT NULL
) routes;

ALTER TABLE gold.dim_caa_route
ADD PRIMARY KEY (caa_route_key);
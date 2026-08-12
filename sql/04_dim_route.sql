-- ============================================================
-- Flight Operations Analytics
-- Gold Layer: Route Dimension
-- ============================================================

DROP TABLE IF EXISTS gold.dim_route CASCADE;

CREATE TABLE gold.dim_route (
    route_key SERIAL PRIMARY KEY,
    route VARCHAR(20),
    departure_iata VARCHAR(10),
    arrival_iata VARCHAR(10)
);

INSERT INTO gold.dim_route (
    route,
    departure_iata,
    arrival_iata
)
SELECT DISTINCT
    route,
    departure_iata,
    arrival_iata
FROM staging.flights
WHERE departure_iata IS NOT NULL
  AND arrival_iata IS NOT NULL;
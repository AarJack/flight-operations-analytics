-- ============================================================
-- Flight Operations Analytics
-- Gold Layer: Airline Dimension
-- ============================================================

DROP TABLE IF EXISTS gold.dim_airline CASCADE;

CREATE TABLE gold.dim_airline (
    airline_key SERIAL PRIMARY KEY,
    airline_name VARCHAR(150),
    airline_iata VARCHAR(10),
    airline_icao VARCHAR(10)
);

INSERT INTO gold.dim_airline (
    airline_name,
    airline_iata,
    airline_icao
)
SELECT DISTINCT
    airline_name,
    airline_iata,
    airline_icao
FROM staging.flights
WHERE airline_name IS NOT NULL;
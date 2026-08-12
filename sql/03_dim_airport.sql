-- ============================================================
-- Flight Operations Analytics
-- Gold Layer: Airport Dimension
-- ============================================================

DROP TABLE IF EXISTS gold.dim_airport CASCADE;

CREATE TABLE gold.dim_airport (
    airport_key SERIAL PRIMARY KEY,
    airport_name VARCHAR(200),
    airport_iata VARCHAR(10),
    airport_icao VARCHAR(10),
    airport_timezone VARCHAR(100)
);

INSERT INTO gold.dim_airport (
    airport_name,
    airport_iata,
    airport_icao,
    airport_timezone
)

SELECT DISTINCT
    airport_name,
    airport_iata,
    airport_icao,
    airport_timezone

FROM (
    SELECT
        departure_airport AS airport_name,
        departure_iata AS airport_iata,
        departure_icao AS airport_icao,
        departure_timezone AS airport_timezone
    FROM staging.flights

    UNION

    SELECT
        arrival_airport AS airport_name,
        arrival_iata AS airport_iata,
        arrival_icao AS airport_icao,
        arrival_timezone AS airport_timezone
    FROM staging.flights
) AS airports

WHERE airport_iata IS NOT NULL;
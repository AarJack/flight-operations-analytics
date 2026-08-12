-- ============================================================
-- Flight Operations Analytics
-- Gold Layer: Flight Fact Table
-- ============================================================

DROP TABLE IF EXISTS gold.fact_flights CASCADE;

CREATE TABLE gold.fact_flights (
    flight_key SERIAL PRIMARY KEY,

    date_key INTEGER,
    airline_key INTEGER,
    departure_airport_key INTEGER,
    arrival_airport_key INTEGER,
    route_key INTEGER,

    flight_number VARCHAR(20),
    flight_iata VARCHAR(20),
    flight_icao VARCHAR(20),
    flight_status VARCHAR(50),

    departure_scheduled TIMESTAMPTZ,
    departure_estimated TIMESTAMPTZ,
    departure_actual TIMESTAMPTZ,
    departure_delay NUMERIC,

    arrival_scheduled TIMESTAMPTZ,
    arrival_estimated TIMESTAMPTZ,
    arrival_actual TIMESTAMPTZ,
    arrival_delay NUMERIC,

    aircraft_registration VARCHAR(50),
    aircraft_iata VARCHAR(20),
    aircraft_icao VARCHAR(20),
    aircraft_icao24 VARCHAR(50),

    CONSTRAINT fk_date
        FOREIGN KEY (date_key)
        REFERENCES gold.dim_date(date_key),

    CONSTRAINT fk_airline
        FOREIGN KEY (airline_key)
        REFERENCES gold.dim_airline(airline_key),

    CONSTRAINT fk_departure_airport
        FOREIGN KEY (departure_airport_key)
        REFERENCES gold.dim_airport(airport_key),

    CONSTRAINT fk_arrival_airport
        FOREIGN KEY (arrival_airport_key)
        REFERENCES gold.dim_airport(airport_key),

    CONSTRAINT fk_route
        FOREIGN KEY (route_key)
        REFERENCES gold.dim_route(route_key)
);


INSERT INTO gold.fact_flights (
    date_key,
    airline_key,
    departure_airport_key,
    arrival_airport_key,
    route_key,
    flight_number,
    flight_iata,
    flight_icao,
    flight_status,
    departure_scheduled,
    departure_estimated,
    departure_actual,
    departure_delay,
    arrival_scheduled,
    arrival_estimated,
    arrival_actual,
    arrival_delay,
    aircraft_registration,
    aircraft_iata,
    aircraft_icao,
    aircraft_icao24
)

SELECT
    TO_CHAR(s.flight_date::DATE, 'YYYYMMDD')::INTEGER,

    a.airline_key,

    dep.airport_key,

    arr.airport_key,

    r.route_key,

    s.flight_number,
    s.flight_iata,
    s.flight_icao,
    s.flight_status,

    s.departure_scheduled::TEXT::TIMESTAMPTZ,
    s.departure_estimated::TEXT::TIMESTAMPTZ,
    NULLIF(s.departure_actual::TEXT, 'nan')::TIMESTAMPTZ,
    s.departure_delay,

    s.arrival_scheduled::TEXT::TIMESTAMPTZ,
    s.arrival_estimated::TEXT::TIMESTAMPTZ,
    NULLIF(s.arrival_actual::TEXT, 'nan')::TIMESTAMPTZ,
    s.arrival_delay,

    s.aircraft_registration,
    s.aircraft_iata,
    s.aircraft_icao,
    s.aircraft_icao24

FROM staging.flights s

LEFT JOIN gold.dim_airline a
    ON s.airline_iata = a.airline_iata

LEFT JOIN gold.dim_airport dep
    ON s.departure_iata = dep.airport_iata

LEFT JOIN gold.dim_airport arr
    ON s.arrival_iata = arr.airport_iata

LEFT JOIN gold.dim_route r
    ON s.route = r.route;
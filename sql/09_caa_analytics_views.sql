-- ============================================================
-- CAA ANALYTICS VIEWS
-- Source: gold.fact_punctuality
-- ============================================================


-- ============================================================
-- 1. MONTHLY PERFORMANCE
-- ============================================================

CREATE OR REPLACE VIEW gold.vw_caa_monthly_performance AS

SELECT
    reporting_period,

    SUM(total_flights) AS total_flights,
    SUM(number_flights_matched) AS matched_flights,
    SUM(number_flights_cancelled) AS cancelled_flights,

    ROUND(
        (
            100.0 * SUM(number_flights_cancelled)
            / NULLIF(SUM(total_flights), 0)
        )::numeric,
        2
    ) AS cancellation_rate_percent,

    ROUND(
        (
            SUM(number_flights_matched * on_time_percent)
            / NULLIF(SUM(number_flights_matched), 0)
        )::numeric,
        2
    ) AS on_time_percent,

    ROUND(
        (
            SUM(number_flights_matched * average_delay_mins)
            / NULLIF(SUM(number_flights_matched), 0)
        )::numeric,
        2
    ) AS average_delay_mins

FROM gold.fact_punctuality

GROUP BY reporting_period;


-- ============================================================
-- 2. AIRPORT PERFORMANCE
-- ============================================================

CREATE OR REPLACE VIEW gold.vw_caa_airport_performance AS

SELECT
    reporting_period,
    reporting_airport,

    SUM(total_flights) AS total_flights,
    SUM(number_flights_matched) AS matched_flights,
    SUM(number_flights_cancelled) AS cancelled_flights,

    ROUND(
        (
            100.0 * SUM(number_flights_cancelled)
            / NULLIF(SUM(total_flights), 0)
        )::numeric,
        2
    ) AS cancellation_rate_percent,

    ROUND(
        (
            SUM(number_flights_matched * on_time_percent)
            / NULLIF(SUM(number_flights_matched), 0)
        )::numeric,
        2
    ) AS on_time_percent,

    ROUND(
        (
            SUM(number_flights_matched * average_delay_mins)
            / NULLIF(SUM(number_flights_matched), 0)
        )::numeric,
        2
    ) AS average_delay_mins

FROM gold.fact_punctuality

GROUP BY
    reporting_period,
    reporting_airport;


-- ============================================================
-- 3. AIRLINE PERFORMANCE
-- ============================================================

CREATE OR REPLACE VIEW gold.vw_caa_airline_performance AS

SELECT
    reporting_period,
    airline_name,

    SUM(total_flights) AS total_flights,
    SUM(number_flights_matched) AS matched_flights,
    SUM(number_flights_cancelled) AS cancelled_flights,

    ROUND(
        (
            100.0 * SUM(number_flights_cancelled)
            / NULLIF(SUM(total_flights), 0)
        )::numeric,
        2
    ) AS cancellation_rate_percent,

    ROUND(
        (
            SUM(number_flights_matched * on_time_percent)
            / NULLIF(SUM(number_flights_matched), 0)
        )::numeric,
        2
    ) AS on_time_percent,

    ROUND(
        (
            SUM(number_flights_matched * average_delay_mins)
            / NULLIF(SUM(number_flights_matched), 0)
        )::numeric,
        2
    ) AS average_delay_mins

FROM gold.fact_punctuality

GROUP BY
    reporting_period,
    airline_name;


-- ============================================================
-- 4. ROUTE PERFORMANCE
-- ============================================================

CREATE OR REPLACE VIEW gold.vw_caa_route_performance AS

SELECT
    reporting_period,
    reporting_airport,
    origin_destination,
    origin_destination_country,
    arrival_departure,

    SUM(total_flights) AS total_flights,
    SUM(number_flights_matched) AS matched_flights,
    SUM(number_flights_cancelled) AS cancelled_flights,

    ROUND(
        (
            100.0 * SUM(number_flights_cancelled)
            / NULLIF(SUM(total_flights), 0)
        )::numeric,
        2
    ) AS cancellation_rate_percent,

    ROUND(
        (
            SUM(number_flights_matched * on_time_percent)
            / NULLIF(SUM(number_flights_matched), 0)
        )::numeric,
        2
    ) AS on_time_percent,

    ROUND(
        (
            SUM(number_flights_matched * average_delay_mins)
            / NULLIF(SUM(number_flights_matched), 0)
        )::numeric,
        2
    ) AS average_delay_mins

FROM gold.fact_punctuality

GROUP BY
    reporting_period,
    reporting_airport,
    origin_destination,
    origin_destination_country,
    arrival_departure;
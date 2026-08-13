-- ============================================================
-- GOLD FACT TABLE: CAA PUNCTUALITY
-- Source: staging.caa_punctuality
-- Grain:
-- One row per reporting month / airport / route /
-- airline / arrival-departure / scheduled-charter combination
-- ============================================================

DROP TABLE IF EXISTS gold.fact_punctuality;

CREATE TABLE gold.fact_punctuality AS

SELECT
    reporting_period::date AS reporting_period,

    reporting_airport,
    origin_destination_country,
    origin_destination,
    airline_name,
    arrival_departure,
    scheduled_charter,

    -- Flight volumes
    number_flights_matched,
    actual_flights_unmatched,
    number_flights_cancelled,
    total_flights,

    -- Punctuality distribution
    flights_more_than_15_minutes_early_percent,
    flights_15_minutes_early_to_1_minute_early_percent,
    flights_0_to_15_minutes_late_percent,
    flights_between_16_and_30_minutes_late_percent,
    flights_between_31_and_60_minutes_late_percent,
    flights_between_61_and_120_minutes_late_percent,
    flights_between_121_and_180_minutes_late_percent,
    flights_between_181_and_360_minutes_late_percent,
    flights_more_than_360_minutes_late_percent,

    -- Other performance metrics
    flights_unmatched_percent,
    flights_cancelled_percent,
    average_delay_mins,
    on_time_percent,

    -- Previous-year comparison supplied by CAA
    previous_year_month_flights_matched,
    previous_year_month_early_to_15_mins_late_percent,
    previous_year_month_average_delay

FROM staging.caa_punctuality;
-- ============================================================
-- Flight Operations Analytics
-- Gold Layer: Analytics Views
-- ============================================================

CREATE OR REPLACE VIEW gold.vw_airline_performance AS

WITH airline_metrics AS (

    SELECT
        a.airline_name,
        a.airline_iata,

        COUNT(*) AS total_flights,

        COUNT(*) FILTER (
            WHERE f.flight_status = 'cancelled'
        ) AS cancelled_flights,

        COUNT(*) FILTER (
            WHERE f.flight_status = 'active'
        ) AS active_flights,

        ROUND(
            AVG(f.departure_delay)
            FILTER (WHERE f.departure_delay IS NOT NULL),
            2
        ) AS avg_departure_delay,

        ROUND(
            AVG(f.arrival_delay)
            FILTER (WHERE f.arrival_delay IS NOT NULL),
            2
        ) AS avg_arrival_delay

    FROM gold.fact_flights f

    INNER JOIN gold.dim_airline a
        ON f.airline_key = a.airline_key

    GROUP BY
        a.airline_name,
        a.airline_iata
),

performance AS (

    SELECT
        *,

        ROUND(
            cancelled_flights::NUMERIC
            / NULLIF(total_flights, 0)
            * 100,
            2
        ) AS cancellation_rate,

        CASE
            WHEN avg_departure_delay IS NULL
                THEN 'No Delay Data'

            WHEN avg_departure_delay <= 15
                THEN 'On Time'

            WHEN avg_departure_delay <= 30
                THEN 'Minor Delay'

            ELSE 'Major Delay'
        END AS delay_category

    FROM airline_metrics
)

SELECT
    *,

    RANK() OVER (
        ORDER BY total_flights DESC
    ) AS flight_volume_rank

FROM performance;
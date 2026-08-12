-- ============================================================
-- Flight Operations Analytics
-- Gold Layer: Date Dimension
-- ============================================================

DROP TABLE IF EXISTS gold.dim_date CASCADE;

CREATE TABLE gold.dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date DATE NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    month_number INTEGER NOT NULL,
    month_name VARCHAR(20) NOT NULL,
    day_of_month INTEGER NOT NULL,
    day_of_week INTEGER NOT NULL,
    day_name VARCHAR(20) NOT NULL,
    is_weekend BOOLEAN NOT NULL
);

INSERT INTO gold.dim_date (
    date_key,
    full_date,
    year,
    quarter,
    month_number,
    month_name,
    day_of_month,
    day_of_week,
    day_name,
    is_weekend
)

SELECT
    TO_CHAR(date_value, 'YYYYMMDD')::INTEGER AS date_key,
    date_value AS full_date,
    EXTRACT(YEAR FROM date_value)::INTEGER AS year,
    EXTRACT(QUARTER FROM date_value)::INTEGER AS quarter,
    EXTRACT(MONTH FROM date_value)::INTEGER AS month_number,
    TRIM(TO_CHAR(date_value, 'Month')) AS month_name,
    EXTRACT(DAY FROM date_value)::INTEGER AS day_of_month,
    EXTRACT(ISODOW FROM date_value)::INTEGER AS day_of_week,
    TRIM(TO_CHAR(date_value, 'Day')) AS day_name,

    CASE
        WHEN EXTRACT(ISODOW FROM date_value) IN (6, 7)
        THEN TRUE
        ELSE FALSE
    END AS is_weekend

FROM GENERATE_SERIES(
    '2025-01-01'::DATE,
    '2027-12-31'::DATE,
    '1 day'::INTERVAL
) AS date_value;
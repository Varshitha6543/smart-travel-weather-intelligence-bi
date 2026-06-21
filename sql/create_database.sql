CREATE TABLE IF NOT EXISTS destination_dimension (
    destination_key SERIAL PRIMARY KEY,
    openweather_city_id BIGINT NOT NULL UNIQUE,
    city_name VARCHAR(100) NOT NULL,
    country_code VARCHAR(10) NOT NULL,
    latitude NUMERIC(10, 6),
    longitude NUMERIC(10, 6),
    timezone_offset_seconds INTEGER,
    last_updated TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS weather_observations (
    observation_key BIGSERIAL PRIMARY KEY,
    destination_key INTEGER NOT NULL
        REFERENCES destination_dimension(destination_key),
    temperature_c NUMERIC(8, 2),
    feels_like_c NUMERIC(8, 2),
    minimum_temperature_c NUMERIC(8, 2),
    maximum_temperature_c NUMERIC(8, 2),
    pressure_hpa NUMERIC(10, 2),
    humidity_percent NUMERIC(8, 2),
    visibility_metres NUMERIC(12, 2),
    wind_speed_mps NUMERIC(8, 2),
    wind_direction_degrees NUMERIC(8, 2),
    wind_gust_mps NUMERIC(8, 2),
    cloudiness_percent NUMERIC(8, 2),
    weather_main VARCHAR(100),
    weather_description VARCHAR(255),
    rain_1h_mm NUMERIC(10, 2),
    rain_3h_mm NUMERIC(10, 2),
    snow_1h_mm NUMERIC(10, 2),
    precipitation_total_mm NUMERIC(10, 2),
    observed_at_utc TIMESTAMP NOT NULL,
    observation_date DATE NOT NULL,
    observation_hour INTEGER,
    snapshot_date DATE NOT NULL,
    collected_at_utc TIMESTAMP NOT NULL,
    UNIQUE (
        destination_key,
        observed_at_utc
    )
);

CREATE TABLE IF NOT EXISTS travel_weather_kpi_summary (
    kpi_key BIGSERIAL PRIMARY KEY,
    destination_key INTEGER NOT NULL
        REFERENCES destination_dimension(destination_key),
    travel_comfort_score NUMERIC(10, 2),
    travel_recommendation VARCHAR(100),
    weather_risk_level VARCHAR(50),
    temperature_difference_c NUMERIC(8, 2),
    is_outdoor_friendly BOOLEAN,
    snapshot_date DATE NOT NULL,
    created_at TIMESTAMP NOT NULL,
    UNIQUE (
        destination_key,
        snapshot_date
    )
);


select table_name
from information_schema.tables
where table_schema = 'public';
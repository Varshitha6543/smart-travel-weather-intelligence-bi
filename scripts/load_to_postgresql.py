import os
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


PROJECT_ROOT = Path(__file__).resolve().parent.parent

CLEAN_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "weather_cleaned.csv"
)

load_dotenv(PROJECT_ROOT / ".env")


def create_database_engine():
    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME"),
    )

    return create_engine(
        connection_url,
        pool_pre_ping=True,
    )


def prepare_dataframe():
    if not CLEAN_FILE.exists():
        raise FileNotFoundError(
            "Cleaned weather CSV does not exist."
        )

    dataframe = pd.read_csv(CLEAN_FILE)

    datetime_columns = [
        "observed_at_utc",
        "collected_at_utc",
        "observation_date",
        "snapshot_date",
    ]

    for column in datetime_columns:
        dataframe[column] = pd.to_datetime(
            dataframe[column],
            errors="coerce",
        )

    dataframe = dataframe.dropna(
        subset=[
            "openweather_city_id",
            "city_name",
            "country_code",
            "observed_at_utc",
            "snapshot_date",
        ]
    )

    return dataframe


def load_to_postgresql():
    dataframe = prepare_dataframe()
    engine = create_database_engine()

    print("Connecting to PostgreSQL...")

    with engine.begin() as connection:
        connection.execute(text("SELECT 1"))

        print("PostgreSQL connection successful.")

        destination_rows = dataframe[
            [
                "openweather_city_id",
                "city_name",
                "country_code",
                "latitude",
                "longitude",
                "timezone_offset_seconds",
            ]
        ].drop_duplicates(
            subset=["openweather_city_id"]
        )

        print("Loading destination dimension...")

        for row in destination_rows.to_dict("records"):
            connection.execute(
                text(
                    """
                    INSERT INTO destination_dimension (
                        openweather_city_id,
                        city_name,
                        country_code,
                        latitude,
                        longitude,
                        timezone_offset_seconds,
                        last_updated
                    )
                    VALUES (
                        :openweather_city_id,
                        :city_name,
                        :country_code,
                        :latitude,
                        :longitude,
                        :timezone_offset_seconds,
                        :last_updated
                    )
                    ON CONFLICT (openweather_city_id)
                    DO UPDATE SET
                        city_name = EXCLUDED.city_name,
                        country_code = EXCLUDED.country_code,
                        latitude = EXCLUDED.latitude,
                        longitude = EXCLUDED.longitude,
                        timezone_offset_seconds =
                            EXCLUDED.timezone_offset_seconds,
                        last_updated = EXCLUDED.last_updated
                    """
                ),
                {
                    **row,
                    "last_updated": datetime.now(),
                },
            )

        destination_lookup = pd.read_sql(
            """
            SELECT
                destination_key,
                openweather_city_id
            FROM destination_dimension
            """,
            connection,
        )

        dataframe = dataframe.merge(
            destination_lookup,
            on="openweather_city_id",
            how="left",
        )

        print("Loading weather observations...")

        for row in dataframe.to_dict("records"):
            connection.execute(
                text(
                    """
                    INSERT INTO weather_observations (
                        destination_key,
                        temperature_c,
                        feels_like_c,
                        minimum_temperature_c,
                        maximum_temperature_c,
                        pressure_hpa,
                        humidity_percent,
                        visibility_metres,
                        wind_speed_mps,
                        wind_direction_degrees,
                        wind_gust_mps,
                        cloudiness_percent,
                        weather_main,
                        weather_description,
                        rain_1h_mm,
                        rain_3h_mm,
                        snow_1h_mm,
                        precipitation_total_mm,
                        observed_at_utc,
                        observation_date,
                        observation_hour,
                        snapshot_date,
                        collected_at_utc
                    )
                    VALUES (
                        :destination_key,
                        :temperature_c,
                        :feels_like_c,
                        :minimum_temperature_c,
                        :maximum_temperature_c,
                        :pressure_hpa,
                        :humidity_percent,
                        :visibility_metres,
                        :wind_speed_mps,
                        :wind_direction_degrees,
                        :wind_gust_mps,
                        :cloudiness_percent,
                        :weather_main,
                        :weather_description,
                        :rain_1h_mm,
                        :rain_3h_mm,
                        :snow_1h_mm,
                        :precipitation_total_mm,
                        :observed_at_utc,
                        :observation_date,
                        :observation_hour,
                        :snapshot_date,
                        :collected_at_utc
                    )
                    ON CONFLICT (
                        destination_key,
                        observed_at_utc
                    )
                    DO UPDATE SET
                        temperature_c =
                            EXCLUDED.temperature_c,
                        feels_like_c =
                            EXCLUDED.feels_like_c,
                        humidity_percent =
                            EXCLUDED.humidity_percent,
                        wind_speed_mps =
                            EXCLUDED.wind_speed_mps,
                        weather_main =
                            EXCLUDED.weather_main,
                        weather_description =
                            EXCLUDED.weather_description,
                        precipitation_total_mm =
                            EXCLUDED.precipitation_total_mm,
                        collected_at_utc =
                            EXCLUDED.collected_at_utc
                    """
                ),
                row,
            )

        print("Loading travel-weather KPIs...")

        for row in dataframe.to_dict("records"):
            connection.execute(
                text(
                    """
                    INSERT INTO travel_weather_kpi_summary (
                        destination_key,
                        travel_comfort_score,
                        travel_recommendation,
                        weather_risk_level,
                        temperature_difference_c,
                        is_outdoor_friendly,
                        snapshot_date,
                        created_at
                    )
                    VALUES (
                        :destination_key,
                        :travel_comfort_score,
                        :travel_recommendation,
                        :weather_risk_level,
                        :temperature_difference_c,
                        :is_outdoor_friendly,
                        :snapshot_date,
                        :collected_at_utc
                    )
                    ON CONFLICT (
                        destination_key,
                        snapshot_date
                    )
                    DO UPDATE SET
                        travel_comfort_score =
                            EXCLUDED.travel_comfort_score,
                        travel_recommendation =
                            EXCLUDED.travel_recommendation,
                        weather_risk_level =
                            EXCLUDED.weather_risk_level,
                        temperature_difference_c =
                            EXCLUDED.temperature_difference_c,
                        is_outdoor_friendly =
                            EXCLUDED.is_outdoor_friendly,
                        created_at =
                            EXCLUDED.created_at
                    """
                ),
                row,
            )

    print("PostgreSQL loading completed.")


if __name__ == "__main__":
    try:
        load_to_postgresql()

    except Exception as error:
        print(
            f"\nDatabase loading failed: {error}"
        )
        sys.exit(1)
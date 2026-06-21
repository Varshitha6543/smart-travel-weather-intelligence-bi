import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_FOLDER = PROJECT_ROOT / "data" / "raw"

RAW_FOLDER.mkdir(parents=True, exist_ok=True)

load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("OPENWEATHER_API_KEY")

API_URL = "https://api.openweathermap.org/data/2.5/weather"

DESTINATIONS = [
    {"requested_city": "Munich", "country_code": "DE"},
    {"requested_city": "Paris", "country_code": "FR"},
    {"requested_city": "Rome", "country_code": "IT"},
    {"requested_city": "Amsterdam", "country_code": "NL"},
    {"requested_city": "Barcelona", "country_code": "ES"},
    {"requested_city": "Zurich", "country_code": "CH"},
    {"requested_city": "Vienna", "country_code": "AT"},
    {"requested_city": "Prague", "country_code": "CZ"},
    {"requested_city": "Berlin", "country_code": "DE"},
    {"requested_city": "Milan", "country_code": "IT"},
    {"requested_city": "Lisbon", "country_code": "PT"},
    {"requested_city": "Copenhagen", "country_code": "DK"},
]


def request_city_weather(destination: dict) -> dict:
    if not API_KEY:
        raise ValueError(
            "OPENWEATHER_API_KEY is missing from .env."
        )

    city_query = (
        f"{destination['requested_city']},"
        f"{destination['country_code']}"
    )

    response = requests.get(
        API_URL,
        params={
            "q": city_query,
            "appid": API_KEY,
            "units": "metric",
        },
        timeout=30,
    )

    if response.status_code != 200:
        raise RuntimeError(
            f"Weather request failed for {city_query}: "
            f"{response.status_code} - {response.text}"
        )

    return response.json()


def parse_weather(
    destination: dict,
    payload: dict,
    collected_at: datetime,
) -> dict:
    weather_items = payload.get("weather", [{}])
    weather = weather_items[0] if weather_items else {}

    api_timestamp = payload.get("dt")

    observed_at = (
        pd.to_datetime(
            api_timestamp,
            unit="s",
            utc=True,
        )
        if api_timestamp is not None
        else pd.NaT
    )

    rain_data = payload.get("rain", {})
    snow_data = payload.get("snow", {})

    return {
        "openweather_city_id": payload.get("id"),
        "requested_city": destination["requested_city"],
        "city_name": payload.get("name"),
        "country_code": payload.get("sys", {}).get("country"),
        "latitude": payload.get("coord", {}).get("lat"),
        "longitude": payload.get("coord", {}).get("lon"),
        "temperature_c": payload.get("main", {}).get("temp"),
        "feels_like_c": payload.get("main", {}).get("feels_like"),
        "minimum_temperature_c": payload.get("main", {}).get("temp_min"),
        "maximum_temperature_c": payload.get("main", {}).get("temp_max"),
        "pressure_hpa": payload.get("main", {}).get("pressure"),
        "humidity_percent": payload.get("main", {}).get("humidity"),
        "visibility_metres": payload.get("visibility"),
        "wind_speed_mps": payload.get("wind", {}).get("speed"),
        "wind_direction_degrees": payload.get("wind", {}).get("deg"),
        "wind_gust_mps": payload.get("wind", {}).get("gust"),
        "cloudiness_percent": payload.get("clouds", {}).get("all"),
        "weather_main": weather.get("main"),
        "weather_description": weather.get("description"),
        "rain_1h_mm": rain_data.get("1h", 0),
        "rain_3h_mm": rain_data.get("3h", 0),
        "snow_1h_mm": snow_data.get("1h", 0),
        "observed_at_utc": observed_at,
        "timezone_offset_seconds": payload.get("timezone"),
        "sunrise_utc": pd.to_datetime(
            payload.get("sys", {}).get("sunrise"),
            unit="s",
            utc=True,
            errors="coerce",
        ),
        "sunset_utc": pd.to_datetime(
            payload.get("sys", {}).get("sunset"),
            unit="s",
            utc=True,
            errors="coerce",
        ),
        "collected_at_utc": collected_at,
    }


def extract_weather() -> pd.DataFrame:
    collected_at = datetime.now(timezone.utc)

    records = []
    raw_payload = {}

    for destination in DESTINATIONS:
        city = destination["requested_city"]

        print(f"Collecting weather for {city}...")

        try:
            payload = request_city_weather(destination)
            raw_payload[city] = payload

            records.append(
                parse_weather(
                    destination,
                    payload,
                    collected_at,
                )
            )

        except Exception as error:
            print(
                f"Warning: {city} could not be collected: "
                f"{error}"
            )

    dataframe = pd.DataFrame(records)

    if dataframe.empty:
        raise RuntimeError(
            "No destination weather records were collected."
        )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    json_path = (
        RAW_FOLDER
        / f"openweather_raw_{timestamp}.json"
    )

    csv_path = (
        RAW_FOLDER
        / "weather_latest.csv"
    )

    with json_path.open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            raw_payload,
            file,
            indent=2,
            ensure_ascii=False,
            default=str,
        )

    dataframe.to_csv(
        csv_path,
        index=False,
    )

    print(
        f"Extraction completed: "
        f"{len(dataframe)} destinations."
    )
    print(f"Raw CSV saved to: {csv_path}")
    print(f"Raw JSON saved to: {json_path}")

    return dataframe


if __name__ == "__main__":
    try:
        extract_weather()

    except Exception as error:
        print(f"\nExtraction failed: {error}")
        sys.exit(1)
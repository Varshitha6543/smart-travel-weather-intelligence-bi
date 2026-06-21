import sys
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "weather_latest.csv"
)

PROCESSED_FOLDER = (
    PROJECT_ROOT
    / "data"
    / "processed"
)

PROCESSED_FILE = (
    PROCESSED_FOLDER
    / "weather_cleaned.csv"
)

PROCESSED_FOLDER.mkdir(
    parents=True,
    exist_ok=True,
)


def calculate_temperature_score(
    temperature: float,
) -> float:
    if 18 <= temperature <= 26:
        return 40

    if 14 <= temperature < 18:
        return 32

    if 26 < temperature <= 30:
        return 30

    if 8 <= temperature < 14:
        return 20

    if 30 < temperature <= 35:
        return 15

    return 5


def calculate_comfort_score(row) -> float:
    score = calculate_temperature_score(
        row["temperature_c"]
    )

    humidity = row["humidity_percent"]

    if 35 <= humidity <= 70:
        score += 15
    elif 25 <= humidity < 35 or 70 < humidity <= 80:
        score += 10
    else:
        score += 4

    wind_speed = row["wind_speed_mps"]

    if wind_speed <= 5:
        score += 15
    elif wind_speed <= 8:
        score += 9
    elif wind_speed <= 12:
        score += 4

    visibility = row["visibility_metres"]

    if visibility >= 10000:
        score += 10
    elif visibility >= 5000:
        score += 7
    elif visibility >= 2000:
        score += 3

    cloudiness = row["cloudiness_percent"]

    if cloudiness <= 40:
        score += 10
    elif cloudiness <= 75:
        score += 7
    else:
        score += 3

    precipitation = (
        row["rain_1h_mm"]
        + row["rain_3h_mm"]
        + row["snow_1h_mm"]
    )

    if precipitation == 0:
        score += 10
    elif precipitation <= 2:
        score += 5

    weather_text = (
        f"{row['weather_main']} "
        f"{row['weather_description']}"
    ).lower()

    severe_terms = [
        "thunderstorm",
        "tornado",
        "squall",
        "heavy rain",
        "heavy snow",
    ]

    if any(
        term in weather_text
        for term in severe_terms
    ):
        score -= 20

    return round(
        max(0, min(score, 100)),
        2,
    )


def classify_recommendation(score: float) -> str:
    if score >= 80:
        return "Excellent for Travel"

    if score >= 65:
        return "Good for Travel"

    if score >= 50:
        return "Travel with Caution"

    return "Not Recommended"


def classify_weather_risk(row) -> str:
    weather_text = (
        f"{row['weather_main']} "
        f"{row['weather_description']}"
    ).lower()

    if (
        "thunderstorm" in weather_text
        or row["wind_speed_mps"] > 12
        or row["visibility_metres"] < 1000
    ):
        return "High Risk"

    if (
        row["rain_1h_mm"] > 2
        or row["rain_3h_mm"] > 5
        or row["snow_1h_mm"] > 0
        or row["wind_speed_mps"] > 8
    ):
        return "Moderate Risk"

    return "Low Risk"


def clean_weather() -> pd.DataFrame:
    if not RAW_FILE.exists():
        raise FileNotFoundError(
            "Raw weather CSV not found. "
            "Run extract_weather.py first."
        )

    dataframe = pd.read_csv(RAW_FILE)

    print("Raw records:", len(dataframe))

    dataframe = dataframe.drop_duplicates(
        subset=[
            "openweather_city_id",
            "observed_at_utc",
        ],
        keep="last",
    ).copy()

    text_columns = [
        "requested_city",
        "city_name",
        "country_code",
        "weather_main",
        "weather_description",
    ]

    for column in text_columns:
        dataframe[column] = (
            dataframe[column]
            .fillna("Unknown")
            .astype(str)
            .str.strip()
        )

    dataframe["city_name"] = (
        dataframe["city_name"]
        .str.title()
    )

    dataframe["country_code"] = (
        dataframe["country_code"]
        .str.upper()
    )

    numeric_columns = [
        "openweather_city_id",
        "latitude",
        "longitude",
        "temperature_c",
        "feels_like_c",
        "minimum_temperature_c",
        "maximum_temperature_c",
        "pressure_hpa",
        "humidity_percent",
        "visibility_metres",
        "wind_speed_mps",
        "wind_direction_degrees",
        "wind_gust_mps",
        "cloudiness_percent",
        "rain_1h_mm",
        "rain_3h_mm",
        "snow_1h_mm",
        "timezone_offset_seconds",
    ]

    for column in numeric_columns:
        dataframe[column] = pd.to_numeric(
            dataframe[column],
            errors="coerce",
        )

    datetime_columns = [
        "observed_at_utc",
        "sunrise_utc",
        "sunset_utc",
        "collected_at_utc",
    ]

    for column in datetime_columns:
        dataframe[column] = pd.to_datetime(
            dataframe[column],
            errors="coerce",
            utc=True,
        )

    zero_fill_columns = [
        "rain_1h_mm",
        "rain_3h_mm",
        "snow_1h_mm",
        "wind_gust_mps",
        "cloudiness_percent",
    ]

    for column in zero_fill_columns:
        dataframe[column] = (
            dataframe[column].fillna(0)
        )

    dataframe["visibility_metres"] = (
        dataframe["visibility_metres"]
        .fillna(10000)
    )

    dataframe = dataframe.dropna(
        subset=[
            "openweather_city_id",
            "city_name",
            "latitude",
            "longitude",
            "temperature_c",
            "humidity_percent",
            "wind_speed_mps",
            "observed_at_utc",
            "collected_at_utc",
        ]
    ).copy()

    if dataframe.empty:
        raise ValueError(
            "No valid destination records remain."
        )

    dataframe["travel_comfort_score"] = (
        dataframe.apply(
            calculate_comfort_score,
            axis=1,
        )
    )

    dataframe["travel_recommendation"] = (
        dataframe["travel_comfort_score"]
        .apply(classify_recommendation)
    )

    dataframe["weather_risk_level"] = (
        dataframe.apply(
            classify_weather_risk,
            axis=1,
        )
    )

    dataframe["temperature_difference_c"] = (
        dataframe["temperature_c"]
        - dataframe["feels_like_c"]
    ).round(2)

    dataframe["precipitation_total_mm"] = (
        dataframe["rain_1h_mm"]
        + dataframe["rain_3h_mm"]
        + dataframe["snow_1h_mm"]
    ).round(2)

    dataframe["is_outdoor_friendly"] = (
        (
            dataframe["travel_comfort_score"]
            >= 65
        )
        & (
            dataframe["weather_risk_level"]
            == "Low Risk"
        )
    )

    dataframe["observation_date"] = (
        dataframe["observed_at_utc"].dt.date
    )

    dataframe["observation_hour"] = (
        dataframe["observed_at_utc"].dt.hour
    )

    dataframe["snapshot_date"] = (
        dataframe["collected_at_utc"].dt.date
    )

    dataframe = dataframe.sort_values(
        by="travel_comfort_score",
        ascending=False,
    )

    dataframe.to_csv(
        PROCESSED_FILE,
        index=False,
    )

    print("Clean records:", len(dataframe))
    print(
        "Best destination:",
        dataframe.iloc[0]["city_name"],
    )
    print(
        "Highest comfort score:",
        dataframe["travel_comfort_score"].max(),
    )
    print(
        "Processed CSV saved to:",
        PROCESSED_FILE,
    )

    return dataframe


if __name__ == "__main__":
    try:
        clean_weather()

    except Exception as error:
        print(f"\nCleaning failed: {error}")
        sys.exit(1)
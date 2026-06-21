import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL


PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

connection_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME"),
)

engine = create_engine(connection_url)


queries = {
    "Destinations": """
        SELECT COUNT(*) AS total
        FROM destination_dimension
    """,
    "Weather observations": """
        SELECT COUNT(*) AS total
        FROM weather_observations
    """,
    "KPI records": """
        SELECT COUNT(*) AS total
        FROM travel_weather_kpi_summary
    """,
}

for label, query in queries.items():
    result = pd.read_sql(query, engine)

    print(
        f"{label}: "
        f"{result.iloc[0]['total']}"
    )


comparison_query = """
SELECT
    d.city_name,
    d.country_code,
    w.temperature_c,
    w.feels_like_c,
    w.humidity_percent,
    w.wind_speed_mps,
    w.weather_main,
    w.weather_description,
    w.precipitation_total_mm,
    k.travel_comfort_score,
    k.travel_recommendation,
    k.weather_risk_level,
    k.is_outdoor_friendly
FROM destination_dimension d
JOIN weather_observations w
    ON d.destination_key = w.destination_key
JOIN travel_weather_kpi_summary k
    ON d.destination_key = k.destination_key
    AND w.snapshot_date = k.snapshot_date
ORDER BY
    k.travel_comfort_score DESC
"""

comparison = pd.read_sql(
    comparison_query,
    engine,
)

print("\nDestination ranking:")
print(comparison.to_string(index=False))
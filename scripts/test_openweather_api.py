import json
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("OPENWEATHER_API_KEY")

API_URL = "https://api.openweathermap.org/data/2.5/weather"


def test_openweather_api() -> None:
    if not API_KEY:
        raise ValueError(
            "OPENWEATHER_API_KEY is missing from .env."
        )

    parameters = {
        "q": "Munich,DE",
        "appid": API_KEY,
        "units": "metric",
    }

    response = requests.get(
        API_URL,
        params=parameters,
        timeout=30,
    )

    print("Status code:", response.status_code)
    print("Request URL:", response.url.replace(API_KEY, "HIDDEN_KEY"))

    try:
        print(
            json.dumps(
                response.json(),
                indent=2,
                ensure_ascii=False,
            )
        )
    except ValueError:
        print(response.text)

    if response.status_code != 200:
        sys.exit(1)


if __name__ == "__main__":
    test_openweather_api()
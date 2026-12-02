import os
import requests
from datetime import datetime
from dotenv import load_dotenv

from app.utils.cache import cached
from app.models import Rate

load_dotenv()

URL = "https://api.coingecko.com/api/v3/exchange_rates"


def parse_exchange_rates(data):
    now = datetime.now()
    rates = []
    for code, info in data["rates"].items():
        if info["value"] <= 0:
            continue  # некоректне значення не беремо
        rates.append(Rate(asset=code.upper(), quote="BTC", source="coingecko",
                          value=1 / info["value"], fetched_at=now))
    return rates


@cached(120)
def fetch_coingecko_rates():
    api_key = os.getenv("COINGECKO_API_KEY")
    if not api_key:
        raise RuntimeError("Немає COINGECKO_API_KEY у .env")
    response = requests.get(URL, headers={"x-cg-demo-api-key": api_key}, timeout=10)
    response.raise_for_status()
    return parse_exchange_rates(response.json())
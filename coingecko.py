import os
import requests
from dotenv import load_dotenv, find_dotenv
from datetime import datetime
from models import Rate

COIN_IDS = {"BTC": "bitcoin", "ETH": "ethereum", "USDT": "tether"}
API_URL = "https://api.coingecko.com/api/v3/simple/price"

def parse_coingecko_response(data, asset):
    coin_id = COIN_IDS[asset]
    if coin_id not in data:
        raise ValueError(f"CoinGecko не повернув дані для {asset}")
    return Rate(
        asset=asset,
        quote="USD",
        source="coingecko",
        value=data[coin_id]["usd"],
        fetched_at=datetime.now(),
    )


def fetch_coingecko_rate(asset):
    if asset not in COIN_IDS:
        raise ValueError(f"Невідомий актив: {asset}")

    load_dotenv(find_dotenv())
    api_key = os.getenv("COINGECKO_API_KEY")
    if not api_key:
        raise RuntimeError("Немає COINGECKO_API_KEY у .env")

    response = requests.get(
        API_URL,
        params={"ids": COIN_IDS[asset], "vs_currencies": "usd"},
        headers={"x-cg-demo-api-key": api_key},
        timeout=10,
    )
    response.raise_for_status()
    return parse_coingecko_response(response.json(), asset)
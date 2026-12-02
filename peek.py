import os
import requests
from dotenv import load_dotenv

load_dotenv()

# НБУ без valcode: усі валюти
nbu = requests.get(
    "https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?json",
    timeout=10,
).json()
print("НБУ:", len(nbu), "валют")
print(nbu[:2])

# CoinGecko: усі курси відносно BTC
cg = requests.get(
    "https://api.coingecko.com/api/v3/exchange_rates",
    headers={"x-cg-demo-api-key": os.getenv("COINGECKO_API_KEY")},
    timeout=10,
).json()
rates = cg["rates"]
print("CoinGecko:", len(rates), "активів")
print(list(rates.items())[:3])
print("uah є:", "uah" in rates)
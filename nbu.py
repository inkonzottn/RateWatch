import requests
from datetime import datetime
from models import Rate


def fetch_nbu_rate(currency):
    url = f"https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?valcode={currency}&json"
    response = requests.get(url, timeout=10)
    data = response.json()

    if not data:
        raise ValueError(f"НБУ не знає валюту: {currency}")

    item = data[0]
    return Rate(
        asset=currency,
        quote="UAH",
        source="nbu",
        value=item["rate"],
        fetched_at=datetime.now(),
    )


if __name__ == "__main__":
    print(fetch_nbu_rate("USD"))
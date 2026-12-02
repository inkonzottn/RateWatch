import requests
from datetime import datetime

from app.utils.cache import cached
from app.models import Rate

NBU_URL = "https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?json"


def parse_nbu_response(data):
    now = datetime.now()
    return [
        Rate(asset=item["cc"], quote="UAH", source="nbu",
             value=item["rate"], fetched_at=now)
        for item in data
    ]


@cached(120)
def fetch_nbu_rates():
    response = requests.get(NBU_URL, timeout=10)
    response.raise_for_status()
    return parse_nbu_response(response.json())
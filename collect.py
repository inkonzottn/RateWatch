import db
from nbu import fetch_nbu_rate
from coingecko import fetch_coingecko_rate
from collector import process_rate

db.init_db()
rate = fetch_nbu_rate("USD")


jobs = [
    (fetch_nbu_rate, "USD"),
    (fetch_nbu_rate, "EUR"),
    (fetch_coingecko_rate, "BTC"),
    (fetch_coingecko_rate, "ETH"),
]

for fetch, asset in jobs:
    try:
        rate = fetch(asset)
    except Exception as e:
        db.log_event("ERROR", f"{fetch.__name__}({asset}): {e}")
        print(f"ПОМИЛКА {asset}: {e}")
        continue

    ok, reason = process_rate(rate)
    if ok:
        print(f"Збережено: {rate.source}/{rate.asset} = {rate.value}")
    else:
        print(f"ВІДХИЛЕНО: {rate.source}/{rate.asset} = {rate.value} ({reason})")
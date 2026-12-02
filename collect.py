from nbu import fetch_nbu_rate
from db import init_db, save_rate, get_history, get_last_value
from validation import validate_rate

init_db()
rate = fetch_nbu_rate("USD")

previous = get_last_value(rate.asset, rate.source)
ok, reason = validate_rate(rate, previous)

if ok:
    save_rate(rate)
    print(f"Збережено: {rate.asset} = {rate.value}")
else:
    print(f"ВІДХИЛЕНО: {rate.asset} = {rate.value} ({reason})")

for row in get_history("USD"):
    print(row)
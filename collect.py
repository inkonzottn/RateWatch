import db
from nbu import fetch_nbu_rate
from collector import process_rate

db.init_db()
rate = fetch_nbu_rate("USD")

ok, reason = process_rate(rate)
if ok:
    print(f"Збережено: {rate.asset} = {rate.value}")
else:
    print(f"ВІДХИЛЕНО: {rate.asset} = {rate.value} ({reason})")

for row in db.get_history("USD"):
    print(row)
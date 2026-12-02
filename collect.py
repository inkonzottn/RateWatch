from nbu import fetch_nbu_rate
from db import init_db, save_rate, get_history

init_db()
rate = fetch_nbu_rate("USD")
save_rate(rate)

for row in get_history("USD"):
    print(row)
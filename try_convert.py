from converter import convert

for a, b in [("USD", "UAH"), ("ETH", "UAH"), ("BTC", "EUR"), ("EUR", "JPY")]:
    r = convert(a, b)
    print(f"1 {r.asset} = {r.value} {r.quote} ({r.source})")
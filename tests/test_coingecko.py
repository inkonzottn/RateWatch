from app.sources.coingecko import parse_exchange_rates

def test_value_is_inverted():
    data = {"rates": {"btc": {"value": 1.0}, "eth": {"value": 4.0}}}
    rates = parse_exchange_rates(data)
    eth = next(r for r in rates if r.asset == "ETH")
    assert eth.quote == "BTC"
    assert eth.value == 0.25


def test_zero_value_skipped():
    data = {"rates": {"btc": {"value": 1.0}, "bad": {"value": 0}}}
    assets = [r.asset for r in parse_exchange_rates(data)]
    assert "BAD" not in assets
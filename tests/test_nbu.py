from app.sources.nbu import parse_nbu_response

def test_parse_nbu():
    data = [{"cc": "USD", "rate": 41.5}, {"cc": "EUR", "rate": 45.0}]
    rates = parse_nbu_response(data)
    assert len(rates) == 2
    assert rates[0].asset == "USD"
    assert rates[0].quote == "UAH"
    assert rates[0].value == 41.5
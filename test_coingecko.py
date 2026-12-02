import pytest
from coingecko import parse_coingecko_response


def test_parse_valid_response():
    data = {"bitcoin": {"usd": 97000.5}}
    rate = parse_coingecko_response(data, "BTC")
    assert rate.asset == "BTC"
    assert rate.quote == "USD"
    assert rate.source == "coingecko"
    assert rate.value == 97000.5


def test_parse_missing_coin():
    with pytest.raises(ValueError):
        parse_coingecko_response({}, "BTC")
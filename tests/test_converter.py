from datetime import datetime

import pytest

from app.services import converter
from app.models import Rate

NOW = datetime.now()


def fake_nbu():
    return [Rate("USD", "UAH", "nbu", 40.0, NOW),
            Rate("EUR", "UAH", "nbu", 44.0, NOW)]


def fake_cg():
    # BTC = 100000 USD, ETH = 0.05 BTC, 1 USD = 40 UAH
    return [Rate("BTC", "BTC", "coingecko", 1.0, NOW),
            Rate("ETH", "BTC", "coingecko", 0.05, NOW),
            Rate("USD", "BTC", "coingecko", 0.00001, NOW),
            Rate("UAH", "BTC", "coingecko", 0.00001 / 40, NOW)]


@pytest.fixture(autouse=True)
def fake_sources(monkeypatch):
    monkeypatch.setattr(converter, "fetch_nbu_rates", fake_nbu)
    monkeypatch.setattr(converter, "fetch_coingecko_rates", fake_cg)


def test_fiat_pair_uses_nbu():
    r = converter.convert("EUR", "USD")
    assert r.source == "nbu"
    assert r.value == pytest.approx(1.1)


def test_fiat_to_uah():
    r = converter.convert("USD", "UAH")
    assert r.source == "nbu"
    assert r.value == pytest.approx(40.0)


def test_crypto_uses_coingecko():
    r = converter.convert("ETH", "USD")
    assert r.source == "coingecko"
    assert r.value == pytest.approx(5000)


def test_crypto_to_uah():
    assert converter.convert("ETH", "UAH").value == pytest.approx(200000)


def test_case_insensitive():
    assert converter.convert("eth", "usd").asset == "ETH"


def test_unknown_asset():
    with pytest.raises(converter.UnknownAssetError):
        converter.convert("ETH", "XXX")


def test_same_asset():
    with pytest.raises(ValueError):
        converter.convert("USD", "USD")
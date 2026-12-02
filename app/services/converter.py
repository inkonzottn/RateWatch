from datetime import datetime

from app.models import Rate
from app.sources.coingecko import fetch_coingecko_rates
from app.sources.nbu import fetch_nbu_rates


class UnknownAssetError(ValueError):
    pass


def build_table(rates):
    # актив -> ціна однієї одиниці в спільній "мірі"
    return {r.asset: r.value for r in rates}


def cross_rate(table, from_asset, to_asset):
    for code in (from_asset, to_asset):
        if code not in table:
            raise UnknownAssetError(f"Невідомий актив: {code}")
    return table[from_asset] / table[to_asset]


def convert(from_asset, to_asset):
    from_asset = from_asset.upper()
    to_asset = to_asset.upper()
    if from_asset == to_asset:
        raise ValueError("Активи збігаються, вкажи іншу валюту")

    nbu_table = build_table(fetch_nbu_rates())
    nbu_table["UAH"] = 1.0

    if from_asset in nbu_table and to_asset in nbu_table:
        source, table = "nbu", nbu_table
    else:
        source = "coingecko"
        table = build_table(fetch_coingecko_rates())

    value = cross_rate(table, from_asset, to_asset)
    return Rate(from_asset, to_asset, source, value, datetime.now())

def supported_assets():
    codes = {r.asset for r in fetch_nbu_rates()}
    codes.add("UAH")
    codes |= {r.asset for r in fetch_coingecko_rates()}
    return codes


def is_supported(asset):
    return asset.upper() in supported_assets()
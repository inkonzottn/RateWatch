from app.utils.formatting import format_value

def test_large_value():
    assert format_value(4000000) == "4,000,000.00"


def test_small_value():
    assert format_value(0.000123456789) == "0.000123457"
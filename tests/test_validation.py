from datetime import datetime
from app.models import Rate
from app.services.validation import validate_rate


def make_rate(value):
    return Rate("USD", "UAH", "nbu", value, datetime.now())


def test_normal_value():
    assert validate_rate(make_rate(41.5), 41.0)[0] is True


def test_zero_rejected():
    assert validate_rate(make_rate(0))[0] is False


def test_negative_rejected():
    assert validate_rate(make_rate(-5))[0] is False


def test_jump_rejected():
    assert validate_rate(make_rate(415.0), 41.5)[0] is False


def test_first_value_accepted():
    assert validate_rate(make_rate(41.5), None)[0] is True
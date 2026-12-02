from datetime import datetime

import pytest

import db
from collector import process_rate
from models import Rate


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    db.init_db()


def make_rate(value):
    return Rate("USD", "nbu", value, datetime.now())


def test_first_rate_is_saved():
    ok, _ = process_rate(make_rate(41.5))
    assert ok is True
    assert db.get_last_value("USD", "nbu") == 41.5


def test_bad_rate_is_not_saved():
    process_rate(make_rate(41.5))
    ok, _ = process_rate(make_rate(415.0))
    assert ok is False
    assert db.get_last_value("USD", "nbu") == 41.5


def test_bad_rate_is_logged():
    process_rate(make_rate(41.5))
    process_rate(make_rate(415.0))
    events = db.get_events()
    assert len(events) == 1
    assert "відхилено" in events[0][1]


def test_good_rate_is_not_logged():
    process_rate(make_rate(41.5))
    assert db.get_events() == []
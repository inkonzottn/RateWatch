import pytest

from app import db


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    db.init_db()


def test_default_is_uah_when_not_set():
    assert db.get_default(1) == "UAH"


def test_set_and_get_default():
    db.set_default(1, "EUR")
    assert db.get_default(1) == "EUR"


def test_default_is_per_user():
    db.set_default(1, "EUR")
    assert db.get_default(2) == "UAH"


def test_change_default():
    db.set_default(1, "EUR")
    db.set_default(1, "BTC")
    assert db.get_default(1) == "BTC"


def test_add_subscription():
    db.add_subscription(1, "BTC", 5.0)
    subs = db.get_subscriptions(1)
    assert len(subs) == 1
    assert subs[0][1] == "BTC"
    assert subs[0][2] == 5.0
    assert subs[0][3] is None  # last_value ще нема


def test_remove_subscription():
    db.add_subscription(1, "BTC", 5.0)
    db.remove_subscription(1, "BTC")
    assert db.get_subscriptions(1) == []


def test_get_subscriptions_all_users():
    db.add_subscription(1, "BTC", 5.0)
    db.add_subscription(2, "ETH", 3.0)
    assert len(db.get_subscriptions()) == 2
    assert len(db.get_subscriptions(1)) == 1


def test_update_last_value_without_alert():
    db.add_subscription(1, "BTC", 5.0)
    db.update_last_value(1, "BTC", 97000.0)
    sub = db.get_subscriptions(1)[0]
    assert sub[3] == 97000.0
    assert sub[4] is None  # сповіщення не було


def test_update_last_value_with_alert():
    db.add_subscription(1, "BTC", 5.0)
    db.update_last_value(1, "BTC", 97000.0, alerted=True)
    sub = db.get_subscriptions(1)[0]
    assert sub[3] == 97000.0
    assert sub[4] is not None  # час сповіщення записано


def test_log_event():
    db.log_event("WARNING", "тест")
    events = db.get_events()
    assert len(events) == 1
    assert events[0][1] == "тест"
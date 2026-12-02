from datetime import datetime, timedelta

import pytest

from app import db
from app.services import alerts
from app.models import Rate


@pytest.fixture(autouse=True)
def setup(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    db.init_db()


def fake_price(monkeypatch, value, seen=None):
    def fake_convert(asset, quote):
        if seen is not None:
            seen.append(quote)
        return Rate(asset, quote, "test", value, datetime.now())
    monkeypatch.setattr(alerts, "convert", fake_convert)


def test_first_cycle_sets_baseline_no_alert(monkeypatch):
    fake_price(monkeypatch, 100.0)
    db.add_subscription(1, "BTC", 5.0)
    sent = []
    alerts.run_alert_cycle(lambda c, t: sent.append((c, t)))
    assert sent == []
    assert db.get_subscriptions(1)[0][3] == 100.0


def test_alert_when_threshold_exceeded(monkeypatch):
    fake_price(monkeypatch, 110.0)
    db.add_subscription(1, "BTC", 5.0)
    db.update_last_value(1, "BTC", 100.0)
    sent = []
    alerts.run_alert_cycle(lambda c, t: sent.append((c, t)))
    assert len(sent) == 1
    assert "+10.00%" in sent[0][1]
    assert db.get_subscriptions(1)[0][3] == 110.0


def test_no_alert_below_threshold(monkeypatch):
    fake_price(monkeypatch, 102.0)
    db.add_subscription(1, "BTC", 5.0)
    db.update_last_value(1, "BTC", 100.0)
    sent = []
    alerts.run_alert_cycle(lambda c, t: sent.append((c, t)))
    assert sent == []


def test_cooldown_blocks_second_alert(monkeypatch):
    fake_price(monkeypatch, 110.0)
    db.add_subscription(1, "BTC", 5.0)
    db.update_last_value(1, "BTC", 100.0, alerted=True)  # щойно сповіщали
    sent = []
    alerts.run_alert_cycle(lambda c, t: sent.append((c, t)))
    assert sent == []


def test_uses_users_default_quote(monkeypatch):
    seen = []
    fake_price(monkeypatch, 100.0, seen)
    db.set_default(1, "EUR")
    db.add_subscription(1, "BTC", 5.0)
    alerts.run_alert_cycle(lambda c, t: None)
    assert seen == ["EUR"]


def test_suspicious_jump_logged_not_alerted(monkeypatch):
    fake_price(monkeypatch, 1000.0)
    db.add_subscription(1, "BTC", 5.0)
    db.update_last_value(1, "BTC", 100.0)
    sent = []
    alerts.run_alert_cycle(lambda c, t: sent.append((c, t)))
    assert sent == []
    assert len(db.get_events()) == 1


def test_changing_default_resets_baseline():
    db.add_subscription(1, "BTC", 5.0)
    db.update_last_value(1, "BTC", 100.0)
    db.set_default(1, "EUR")
    assert db.get_subscriptions(1)[0][3] is None
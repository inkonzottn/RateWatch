from datetime import datetime, timedelta

import pytest

from app import db
from app.services import digest
from app.models import Rate


@pytest.fixture(autouse=True)
def setup(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    db.init_db()
    monkeypatch.setattr(
        digest, "convert",
        lambda a, q: Rate(a, q, "test", 100.0, datetime.now()),
    )


def test_is_due_first_time():
    assert digest.is_due(None, 6, datetime.now()) is True


def test_not_due_yet():
    recent = (datetime.now() - timedelta(hours=1)).isoformat()
    assert digest.is_due(recent, 6, datetime.now()) is False


def test_due_after_interval():
    old = (datetime.now() - timedelta(hours=7)).isoformat()
    assert digest.is_due(old, 6, datetime.now()) is True


def test_sends_in_default_quote_and_marks_sent():
    db.set_default(1, "EUR")
    db.add_digest(1, "BTC", 6)
    sent = []
    digest.run_digest_cycle(lambda c, t: sent.append((c, t)))
    assert len(sent) == 1
    assert "EUR" in sent[0][1]
    assert db.get_digests(1)[0][3] is not None


def test_second_cycle_does_not_resend():
    db.add_digest(1, "BTC", 6)
    sent = []
    digest.run_digest_cycle(lambda c, t: sent.append(t))
    digest.run_digest_cycle(lambda c, t: sent.append(t))
    assert len(sent) == 1


def test_remove_digest():
    db.add_digest(1, "BTC", 6)
    db.remove_digest(1, "BTC")
    assert db.get_digests(1) == []
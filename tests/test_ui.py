from datetime import datetime

from app.bot import ui
from app.models import Rate

def labels(kb):
    return [b.text for row in kb.inline_keyboard for b in row]


def datas(kb):
    return [b.callback_data for row in kb.inline_keyboard for b in row]


def rate():
    return Rate("BTC", "UAH", "test", 1234.5, datetime.now())


def test_card_in_default_quote_has_alert_buttons():
    kb = ui.rate_keyboard("BTC", "UAH", "UAH", False, False)
    assert "🔔 Сповістити про зміну курсу" in labels(kb)
    assert "💱 Показати в іншій валюті" in labels(kb)


def test_one_off_view_has_no_alert_buttons_and_returns_to_default():
    kb = ui.rate_keyboard("BTC", "EUR", "UAH", False, False)
    assert "🔔 Сповістити про зміну курсу" not in labels(kb)
    assert "⬅️ Назад до UAH" in labels(kb)


def test_card_text_states_currency_of_alerts():
    text = ui.rate_text(rate(), "UAH", 5.0, 24)
    assert "5% (у UAH)" in text and "щодня (у UAH)" in text


def test_card_text_off_state():
    assert ui.rate_text(rate(), "UAH", None, None).count("вимкнено") == 2


def test_one_off_view_is_labeled():
    r = Rate("BTC", "EUR", "test", 10.0, datetime.now())
    text = ui.rate_text(r, "UAH", None, None)
    assert "Разовий перегляд" in text and "UAH" in text


def test_quote_screen_hides_asset_and_default():
    kb = ui.quote_keyboard("BTC", "UAH")
    assert "BTC" not in labels(kb) and "UAH" not in labels(kb)
    assert "⬅️ Назад" in labels(kb)

def test_alert_screen_has_back_and_off():
    kb = ui.alert_keyboard("BTC", "UAH", 5.0)
    assert "⬅️ Назад" in labels(kb)
    assert "🚫 Вимкнути" in labels(kb)
    assert "✓ 5%" in labels(kb)


def test_alert_screen_no_off_button_when_inactive():
    assert "🚫 Вимкнути" not in labels(ui.alert_keyboard("BTC", "UAH", None))


def test_digest_screen_has_back():
    assert "⬅️ Назад" in labels(ui.digest_keyboard("BTC", "UAH", None))


def test_settings_has_back():
    assert "menu" in datas(ui.settings_keyboard("UAH"))


def test_callback_data_within_telegram_limit():
    for kb in (
        ui.rate_keyboard("DOGECOIN", "UAH", "UAH", True, True),
        ui.alert_keyboard("DOGECOIN", "UAH", 5.0),
        ui.digest_keyboard("DOGECOIN", "UAH", 24),
    ):
        assert all(len(d.encode()) <= 64 for d in datas(kb))


def test_empty_subs_text_explains():
    assert "Поки порожньо" in ui.subs_text("UAH", [], [])


def test_commands_screen_has_copyable_commands():
    text = ui.commands_text()
    assert "<code>/rate BTC</code>" in text
    assert "<code>/setdefault USD</code>" in text


def test_menu_has_commands_button():
    assert "📖 Команди" in labels(ui.menu_keyboard())
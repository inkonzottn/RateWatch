from datetime import datetime, timedelta

import db
from converter import convert
from validation import validate_rate

COOLDOWN = timedelta(hours=1)


def check_alert(last_value, current_value, threshold_pct, last_alert_at, now):
    """Повертає (чи слати, зміна у %)."""
    if last_value is None:
        return False, 0.0
    change = (current_value - last_value) / last_value * 100
    if abs(change) < threshold_pct:
        return False, change
    if last_alert_at is not None:
        if now - datetime.fromisoformat(last_alert_at) < COOLDOWN:
            return False, change
    return True, change


def run_alert_cycle(send):
    for chat_id, asset, threshold, last_value, last_alert_at in db.get_subscriptions():
        quote = db.get_default(chat_id)
        try:
            rate = convert(asset, quote)
        except Exception as e:
            db.log_event("ERROR", f"alert {asset}->{quote}: {e}")
            continue

        ok, reason = validate_rate(rate, last_value, max_jump_pct=50)
        if not ok:
            db.log_event("WARNING", f"{asset}/{quote}: {rate.value} відхилено ({reason})")
            continue

        fire, change = check_alert(
            last_value, rate.value, threshold, last_alert_at, datetime.now()
        )
        if fire:
            sign = "+" if change > 0 else ""
            send(chat_id, f"{asset}: {sign}{change:.2f}%, зараз {rate.value:.6g} {quote}")
            db.update_last_value(chat_id, asset, rate.value, alerted=True)
        elif last_value is None:
            db.update_last_value(chat_id, asset, rate.value)
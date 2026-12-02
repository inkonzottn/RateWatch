from datetime import datetime, timedelta

import db
from converter import convert
from formatting import format_value


def is_due(last_sent_at, interval_hours, now):
    if last_sent_at is None:
        return True
    return now - datetime.fromisoformat(last_sent_at) >= timedelta(hours=interval_hours)


def run_digest_cycle(send):
    for chat_id, asset, interval, last_sent_at in db.get_digests():
        if not is_due(last_sent_at, interval, datetime.now()):
            continue
        quote = db.get_default(chat_id)
        try:
            rate = convert(asset, quote)
        except Exception as e:
            db.log_event("ERROR", f"digest {asset}->{quote}: {e}")
            continue
        send(chat_id, f"1 {asset} = {format_value(rate.value)} {quote} ({rate.source})")
        db.mark_digest_sent(chat_id, asset)
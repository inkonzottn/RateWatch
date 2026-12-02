import db
from validation import validate_rate


def process_rate(rate):
    previous = db.get_last_value(rate.asset, rate.source)
    ok, reason = validate_rate(rate, previous)

    if ok:
        db.save_rate(rate)
    else:
        db.log_event(
            "WARNING",
            f"{rate.source}/{rate.asset}: {rate.value} відхилено ({reason})",
        )

    return ok, reason
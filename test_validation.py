from datetime import datetime
from models import Rate
from validation import validate_rate


def make_rate(value):
    return Rate("USD", "nbu", value, datetime.now())


# нормальне значення
assert validate_rate(make_rate(41.5), 41.0)[0] is True

# нуль і від'ємне
assert validate_rate(make_rate(0))[0] is False
assert validate_rate(make_rate(-5))[0] is False

# стрибок ×10
assert validate_rate(make_rate(415.0), 41.5)[0] is False

# перший запис, порівнювати ні з чим
assert validate_rate(make_rate(41.5), None)[0] is True

print("Усі перевірки пройшли")
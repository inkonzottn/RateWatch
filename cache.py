import time
from functools import wraps


def cached(ttl_seconds):
    def decorator(func):
        store = {}

        @wraps(func)
        def wrapper(*args):
            now = time.monotonic()
            if args in store:
                saved_at, value = store[args]
                if now - saved_at < ttl_seconds:
                    return value
            value = func(*args)
            store[args] = (now, value)
            return value

        wrapper.clear_cache = store.clear
        return wrapper

    return decorator
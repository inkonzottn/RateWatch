from app.utils.cache import cached

def test_cached_calls_once():
    calls = []

    @cached(60)
    def f():
        calls.append(1)
        return 42

    assert f() == 42
    assert f() == 42
    assert len(calls) == 1
def validate_rate(rate, previous_value=None, max_jump_pct=30):
    if not isinstance(rate.value, (int, float)):
        return False, "значення не є числом"

    if rate.value <= 0:
        return False, "значення має бути більше нуля"

    if previous_value is not None:
        change_pct = abs(rate.value - previous_value) / previous_value * 100
        if change_pct > max_jump_pct:
            return False, f"різкий стрибок на {change_pct:.1f}%"

    return True, "ok"
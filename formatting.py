def format_value(value):
    if value >= 1:
        return f"{value:,.2f}"
    return f"{value:.6g}"
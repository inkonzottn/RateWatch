from aiogram.types import InlineKeyboardButton as Btn
from aiogram.types import InlineKeyboardMarkup as Markup

from app.utils.formatting import format_value

QUICK_QUOTES = ["UAH", "USD", "EUR", "BTC"]
POPULAR = ["BTC", "ETH", "USD", "EUR"]
THRESHOLDS = (1, 5, 10)
INTERVALS = (6, 24, 168)


def interval_label(hours):
    names = {6: "кожні 6 годин", 24: "щодня", 168: "щотижня"}
    return names.get(hours, f"кожні {hours:g} год")


# ---------- картка курсу ----------

def rate_text(rate, default, threshold, digest_hours):
    head = (
        f"<b>{rate.asset} → {rate.quote}</b>\n\n"
        f"<b>{format_value(rate.value)}</b> {rate.quote}\n"
        f"<i>1 {rate.asset} · {rate.source} · {rate.fetched_at:%H:%M}</i>"
    )
    if rate.quote != default:
        return head + f"\n\n👀 Разовий перегляд. Твоя основна валюта: {default}"

    alert = (
        f"🔔 Сповіщу, коли курс зміниться на {threshold:g}% (у {default})"
        if threshold is not None else "🔕 Сповіщення про зміну: вимкнено"
    )
    digest = (
        f"⏰ Курс у чат: {interval_label(digest_hours)} (у {default})"
        if digest_hours is not None else "⏰ Курс у чат за розкладом: вимкнено"
    )
    return f"{head}\n\n{alert}\n{digest}"


def rate_keyboard(asset, quote, default, alert_on, digest_on):
    refresh = [Btn(text="🔄 Оновити", callback_data=f"rate:{asset}:{quote}")]
    other = [Btn(text="💱 Показати в іншій валюті", callback_data=f"quote:{asset}")]

    if quote != default:
        back = [Btn(text=f"⬅️ Назад до {default}", callback_data=f"rate:{asset}:{default}")]
        return Markup(inline_keyboard=[refresh, other, back])

    return Markup(inline_keyboard=[
        refresh,
        [Btn(
            text="🔔 Сповіщення увімкнено · змінити" if alert_on
            else "🔔 Сповістити про зміну курсу",
            callback_data=f"alert:{asset}:{quote}",
        )],
        [Btn(
            text="⏰ Курс у чат увімкнено · змінити" if digest_on
            else "⏰ Присилати курс за розкладом",
            callback_data=f"digest:{asset}:{quote}",
        )],
        other,
        [Btn(text="⬅️ Меню", callback_data="menu")],
    ])

def quote_text(asset, default):
    return (
        f"<b>💱 {asset} в іншій валюті</b>\n\n"
        "Обери, у чому показати курс. Це разовий перегляд: "
        f"твоя основна валюта ({default}) не зміниться.\n\n"
        f"Потрібної нема? Напиши <code>/rate {asset} JPY</code>\n"
        "Змінити основну назавжди: ⚙️ Налаштування в меню."
    )


def quote_keyboard(asset, default):
    options = [
        Btn(text=q, callback_data=f"rate:{asset}:{q}")
        for q in QUICK_QUOTES if q not in (asset, default)
    ]
    rows = [options] if options else []
    rows.append([Btn(text="⚙️ Змінити основну валюту", callback_data="settings")])
    rows.append([Btn(text="⬅️ Назад", callback_data=f"rate:{asset}:{default}")])
    return Markup(inline_keyboard=rows)

# ---------- екран сповіщень ----------

def alert_text(asset, default_quote):
    return (
        f"<b>🔔 Сповіщення про зміну курсу</b>\n\n"
        f"Напишу тобі, коли {asset} зміниться на вибраний відсоток. "
        f"Зміна рахується у твоїй валюті: <b>{default_quote}</b>.\n\n"
        f"Обери, наскільки велика зміна тебе цікавить:"
    )


def alert_keyboard(asset, quote, current):
    options = [
        Btn(
            text=f"✓ {p}%" if current == p else f"{p}%",
            callback_data=f"setalert:{asset}:{quote}:{p}",
        )
        for p in THRESHOLDS
    ]
    rows = [options]
    if current is not None:
        rows.append([Btn(text="🚫 Вимкнути", callback_data=f"setalert:{asset}:{quote}:0")])
    rows.append([Btn(text="⬅️ Назад", callback_data=f"rate:{asset}:{quote}")])
    return Markup(inline_keyboard=rows)


# ---------- екран розкладу ----------

def digest_text(asset, default_quote):
    return (
        f"<b>⏰ Курс у чат за розкладом</b>\n\n"
        f"Буду сам надсилати поточний курс {asset} у <b>{default_quote}</b>, "
        f"навіть якщо він не змінився.\n\n"
        f"Як часто?"
    )


def digest_keyboard(asset, quote, current):
    options = [
        Btn(
            text=("✓ " if current == h else "") + interval_label(h).replace("кожні ", ""),
            callback_data=f"setdig:{asset}:{quote}:{h}",
        )
        for h in INTERVALS
    ]
    rows = [options]
    if current is not None:
        rows.append([Btn(text="🚫 Вимкнути", callback_data=f"setdig:{asset}:{quote}:0")])
    rows.append([Btn(text="⬅️ Назад", callback_data=f"rate:{asset}:{quote}")])
    return Markup(inline_keyboard=rows)


# ---------- меню, налаштування, підписки ----------

def menu_text(default_quote):
    return (
        "<b>💱 Курси валют і крипти</b>\n\n"
        "Тут можна:\n"
        "• подивитись курс будь-якої валюти чи монети\n"
        "• отримати сповіщення, коли курс різко змінився\n"
        "• отримувати курс у чат за розкладом\n\n"
        f"Курс показується в: <b>{default_quote}</b>\n"
        "Обери актив:"
    )


def menu_keyboard():
    return Markup(inline_keyboard=[
        [Btn(text=a, callback_data=f"open:{a}") for a in POPULAR],
        [Btn(text="🔍 Інший актив", callback_data="other")],
        [Btn(text="📋 Мої підписки", callback_data="mysubs")],
        [Btn(text="⚙️ Налаштування", callback_data="settings")],
    ])


def other_text():
    return (
        "<b>🔍 Інший актив</b>\n\n"
        "Напиши команду з кодом валюти чи монети:\n"
        "<code>/rate SOL</code>\n"
        "<code>/rate JPY</code>\n"
        "<code>/rate BTC EUR</code> (у конкретній валюті)"
    )


def back_to_menu_keyboard():
    return Markup(inline_keyboard=[[Btn(text="⬅️ Меню", callback_data="menu")]])


def settings_text(current):
    return (
        "<b>⚙️ Налаштування</b>\n\n"
        f"Основна валюта: <b>{current}</b>\n"
        "У ній показується курс і приходять сповіщення.\n\n"
        "Інша? Напиши, наприклад, <code>/setdefault JPY</code>"
    )


def settings_keyboard(current):
    row = [
        Btn(text=f"✓ {q}" if q == current else q, callback_data=f"setdef:{q}")
        for q in QUICK_QUOTES
    ]
    return Markup(inline_keyboard=[row, [Btn(text="⬅️ Меню", callback_data="menu")]])


def subs_text(default_quote, subs, digests):
    if not subs and not digests:
        return (
            "<b>📋 Мої підписки</b>\n\n"
            "Поки порожньо. Відкрий будь-який актив і натисни "
            "«Сповістити про зміну курсу» або «Присилати курс за розкладом»."
        )
    lines = ["<b>📋 Мої підписки</b>", f"<i>Усе рахується в {default_quote}</i>", ""]
    for _, asset, threshold, *_ in subs:
        lines.append(f"🔔 {asset}: при зміні на {threshold:g}%")
    for _, asset, hours, _ in digests:
        lines.append(f"⏰ {asset}: {interval_label(hours)}")
    lines.append("\nНатисни актив, щоб змінити чи вимкнути:")
    return "\n".join(lines)


def subs_keyboard(assets):
    rows = [[Btn(text=a, callback_data=f"open:{a}") for a in assets[i:i + 4]]
            for i in range(0, len(assets), 4)]
    rows.append([Btn(text="⬅️ Меню", callback_data="menu")])
    return Markup(inline_keyboard=rows)


def menu_keyboard():
    return Markup(inline_keyboard=[
        [Btn(text=a, callback_data=f"open:{a}") for a in POPULAR],
        [Btn(text="🔍 Інший актив", callback_data="other")],
        [Btn(text="📋 Мої підписки", callback_data="mysubs")],
        [
            Btn(text="📖 Команди", callback_data="commands"),
            Btn(text="⚙️ Налаштування", callback_data="settings"),
        ],
    ])

def commands_text():
    return (
        "<b>📖 Команди</b>\n"
        "<i>Натисни на команду, щоб скопіювати, і встав у чат.</i>\n\n"
        "<code>/start</code>\n"
        "Відкрити головне меню\n\n"
        "<code>/rate BTC</code>\n"
        "Курс у твоїй основній валюті\n\n"
        "<code>/rate BTC EUR</code>\n"
        "Курс у вказаній валюті (разово)\n\n"
        "<code>/setdefault USD</code>\n"
        "Змінити основну валюту\n\n"
        "<code>/default</code>\n"
        "Показати основну валюту\n\n"
        "Замість BTC, EUR чи USD можна будь-який код: "
        "<code>SOL</code>, <code>JPY</code>, <code>PLN</code> тощо."
    )
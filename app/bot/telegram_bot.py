import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command, CommandObject
from aiogram.types import CallbackQuery, Message
from dotenv import load_dotenv

from app import db
from app.bot import ui
from app.services.converter import convert, is_supported

load_dotenv()
dp = Dispatcher()
HTML = "HTML"


def chat_of(callback):
    return callback.message.chat.id


def current_settings(chat_id, asset):
    sub = next((s for s in db.get_subscriptions(chat_id) if s[1] == asset), None)
    dig = next((d for d in db.get_digests(chat_id) if d[1] == asset), None)
    return (sub[2] if sub else None), (dig[2] if dig else None)


async def render_rate(chat_id, asset, quote):
    rate = await asyncio.to_thread(convert, asset, quote)
    default = db.get_default(chat_id)
    threshold, hours = current_settings(chat_id, asset)
    return (
        ui.rate_text(rate, default, threshold, hours),
        ui.rate_keyboard(asset, quote, default, threshold is not None, hours is not None),
    )

async def edit(callback, text, keyboard):
    try:
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode=HTML)
    except TelegramBadRequest as e:
        if "not modified" not in str(e):
            raise


async def show_rate(callback, asset, quote, toast=None):
    try:
        text, keyboard = await render_rate(chat_of(callback), asset, quote)
    except ValueError as e:
        await callback.answer(str(e), show_alert=True)
        return
    except Exception as e:
        db.log_event("ERROR", f"rate {asset}->{quote}: {e}")
        await callback.answer("Не вдалося отримати курс, спробуй пізніше.", show_alert=True)
        return
    await edit(callback, text, keyboard)
    await callback.answer(toast)


# ---------- команди ----------

@dp.message(Command("start"))
async def cmd_start(message: Message):
    default = db.get_default(message.chat.id)
    await message.answer(ui.menu_text(default), reply_markup=ui.menu_keyboard(), parse_mode=HTML)


@dp.message(Command("default"))
async def cmd_default(message: Message):
    await message.answer(f"Твоя валюта: {db.get_default(message.chat.id)}")


@dp.message(Command("setdefault"))
async def cmd_setdefault(message: Message, command: CommandObject):
    if not command.args:
        await message.answer("Приклад: /setdefault EUR")
        return
    quote = command.args.split()[0].upper()
    try:
        supported = await asyncio.to_thread(is_supported, quote)
    except Exception as e:
        db.log_event("ERROR", f"setdefault {quote}: {e}")
        await message.answer("Не вдалося перевірити валюту, спробуй пізніше.")
        return
    if not supported:
        await message.answer(f"Не знаю такої валюти: {quote}")
        return
    db.set_default(message.chat.id, quote)
    await message.answer(f"✅ Основна валюта: {quote}")


@dp.message(Command("rate"))
async def cmd_rate(message: Message, command: CommandObject):
    args = (command.args or "").split()
    if not args or len(args) > 2:
        await message.answer("Приклад: /rate BTC або /rate BTC EUR")
        return
    asset = args[0].upper()
    quote = args[1].upper() if len(args) == 2 else db.get_default(message.chat.id)
    try:
        text, keyboard = await render_rate(message.chat.id, asset, quote)
    except ValueError as e:
        await message.answer(str(e))
        return
    except Exception as e:
        db.log_event("ERROR", f"rate {asset}->{quote}: {e}")
        await message.answer("Не вдалося отримати курс, спробуй пізніше.")
        return
    await message.answer(text, reply_markup=keyboard, parse_mode=HTML)


# ---------- навігація ----------

@dp.callback_query(F.data == "menu")
async def cb_menu(callback: CallbackQuery):
    await edit(callback, ui.menu_text(db.get_default(chat_of(callback))), ui.menu_keyboard())
    await callback.answer()


@dp.callback_query(F.data == "other")
async def cb_other(callback: CallbackQuery):
    await edit(callback, ui.other_text(), ui.back_to_menu_keyboard())
    await callback.answer()


@dp.callback_query(F.data == "commands")
async def cb_commands(callback: CallbackQuery):
    await edit(callback, ui.commands_text(), ui.back_to_menu_keyboard())
    await callback.answer()


@dp.callback_query(F.data == "settings")
async def cb_settings(callback: CallbackQuery):
    current = db.get_default(chat_of(callback))
    await edit(callback, ui.settings_text(current), ui.settings_keyboard(current))
    await callback.answer()


@dp.callback_query(F.data.startswith("setdef:"))
async def cb_setdef(callback: CallbackQuery):
    quote = callback.data.split(":")[1]
    db.set_default(chat_of(callback), quote)
    await edit(callback, ui.settings_text(quote), ui.settings_keyboard(quote))
    await callback.answer(f"✅ Основна валюта: {quote}")


@dp.callback_query(F.data == "mysubs")
async def cb_mysubs(callback: CallbackQuery):
    chat_id = chat_of(callback)
    subs = db.get_subscriptions(chat_id)
    digests = db.get_digests(chat_id)
    assets = sorted({s[1] for s in subs} | {d[1] for d in digests})
    await edit(
        callback,
        ui.subs_text(db.get_default(chat_id), subs, digests),
        ui.subs_keyboard(assets),
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("open:"))
async def cb_open(callback: CallbackQuery):
    asset = callback.data.split(":")[1]
    await show_rate(callback, asset, db.get_default(chat_of(callback)))


@dp.callback_query(F.data.startswith("rate:"))
async def cb_rate(callback: CallbackQuery):
    _, asset, quote = callback.data.split(":")
    await show_rate(callback, asset, quote)


@dp.callback_query(F.data.startswith("quote:"))
async def cb_quote(callback: CallbackQuery):
    asset = callback.data.split(":")[1]
    default = db.get_default(chat_of(callback))
    await edit(callback, ui.quote_text(asset, default), ui.quote_keyboard(asset, default))
    await callback.answer()

# ---------- сповіщення ----------

@dp.callback_query(F.data.startswith("alert:"))
async def cb_alert(callback: CallbackQuery):
    _, asset, quote = callback.data.split(":")
    chat_id = chat_of(callback)
    threshold, _ = current_settings(chat_id, asset)
    await edit(
        callback,
        ui.alert_text(asset, db.get_default(chat_id)),
        ui.alert_keyboard(asset, quote, threshold),
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("setalert:"))
async def cb_setalert(callback: CallbackQuery):
    _, asset, quote, pct = callback.data.split(":")
    chat_id = chat_of(callback)
    pct = float(pct)
    if pct == 0:
        db.remove_subscription(chat_id, asset)
        toast = f"🔕 Сповіщення про {asset} вимкнено"
    else:
        db.add_subscription(chat_id, asset, pct)
        toast = f"🔔 Готово: напишу, коли {asset} зміниться на {pct:g}%"
    await show_rate(callback, asset, quote, toast)


# ---------- розклад ----------

@dp.callback_query(F.data.startswith("digest:"))
async def cb_digest(callback: CallbackQuery):
    _, asset, quote = callback.data.split(":")
    chat_id = chat_of(callback)
    _, hours = current_settings(chat_id, asset)
    await edit(
        callback,
        ui.digest_text(asset, db.get_default(chat_id)),
        ui.digest_keyboard(asset, quote, hours),
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("setdig:"))
async def cb_setdig(callback: CallbackQuery):
    _, asset, quote, hours = callback.data.split(":")
    chat_id = chat_of(callback)
    hours = float(hours)
    if hours == 0:
        db.remove_digest(chat_id, asset)
        toast = f"⏰ Розклад для {asset} вимкнено"
    else:
        db.add_digest(chat_id, asset, hours)
        toast = f"⏰ Готово: курс {asset} {ui.interval_label(hours)}"
    await show_rate(callback, asset, quote, toast)


async def main():
    token = os.getenv("TELEGRAM_TOKEN")
    if not token:
        raise RuntimeError("Немає TELEGRAM_TOKEN у .env")
    db.init_db()
    bot = Bot(token=token)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
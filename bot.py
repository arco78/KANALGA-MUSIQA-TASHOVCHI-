import asyncio
import html
import json
import os
from pathlib import Path

from aiohttp import web
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    WebAppInfo,
)

# --- Sozlamalar (Render -> Environment dan olinadi) ---
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip().strip('"').strip("'")
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://arco78.github.io/KANALGA-MUSIQA-TASHOVCHI-/").strip()
CHANNEL = os.getenv("CHANNEL_USERNAME", "@arco_muzzz").strip()
PORT = int(os.getenv("PORT", "10000"))

OWNER_IDS = {6546431946}
env_owners = os.getenv("OWNER_IDS", "").strip()
if env_owners:
    for part in env_owners.split(","):
        if part.strip().isdigit():
            OWNER_IDS.add(int(part.strip()))

USERS_FILE = Path("users.json")


def load_users() -> dict:
    if USERS_FILE.exists():
        try:
            return json.loads(USERS_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def save_user(user) -> None:
    if not user:
        return
    users = load_users()
    users[str(user.id)] = {
        "username": user.username or "",
        "first_name": user.first_name or "",
    }
    try:
        USERS_FILE.write_text(json.dumps(users, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass


def main_keyboard() -> InlineKeyboardMarkup:
    channel_slug = CHANNEL.lstrip("@")
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🎮 ARCO Coin o‘ynash",
                    web_app=WebAppInfo(url=WEBAPP_URL),
                )
            ],
            [
                InlineKeyboardButton(
                    text=f"📢 {CHANNEL}",
                    url=f"https://t.me/{channel_slug}",
                ),
                InlineKeyboardButton(
                    text="✅ Tekshirish",
                    callback_data="check_sub",
                ),
            ],
        ]
    )


async def is_subscribed(bot: Bot, user_id: int) -> bool:
    try:
        member = await bot.get_chat_member(CHANNEL, user_id)
        return member.status in ("member", "administrator", "creator")
    except Exception:
        return True


def setup_dispatcher(bot: Bot) -> Dispatcher:
    dp = Dispatcher()

    @dp.message(CommandStart())
    async def cmd_start(message: Message):
        save_user(message.from_user)
        raw_name = message.from_user.first_name if message.from_user else "do‘st"
        name = html.escape(raw_name)
        text = (
            f"❄️ Salom, <b>{name}</b>!\n\n"
            f"<b>ARCO Coin — Qishki Mavsum</b> botiga xush kelibsiz!\n"
            f"Tanga yig‘ing, 1,000 ta skin va 1,000 ta kartani oching.\n\n"
            f"📢 Kanalimiz: {html.escape(CHANNEL)}"
        )
        await message.answer(text, parse_mode="HTML", reply_markup=main_keyboard())

    @dp.callback_query(F.data == "check_sub")
    async def cb_check_sub(call: CallbackQuery):
        save_user(call.from_user)
        ok = await is_subscribed(bot, call.from_user.id)
        if ok:
            await call.answer("✅ Obuna tasdiqlandi! O‘ynashni boshlang!", show_alert=True)
        else:
            await call.answer(f"❌ Avval {CHANNEL} kanaliga obuna bo‘ling!", show_alert=True)

    @dp.message(Command("stats"))
    async def cmd_stats(message: Message):
        if not message.from_user or message.from_user.id not in OWNER_IDS:
            return
        users = load_users()
        await message.answer(
            f"👑 <b>Bot statistikasi</b>\n\n"
            f"👥 Jami foydalanuvchilar: <b>{len(users)}</b>\n"
            f"🌐 Mini App: {html.escape(WEBAPP_URL)}\n"
            f"📢 Kanal: {html.escape(CHANNEL)}",
            parse_mode="HTML",
        )

    @dp.message(F.text.func(lambda t: bool(t) and t.strip().lower() in {"stats", "stat", "statistika"}))
    async def text_stats(message: Message):
        if not message.from_user or message.from_user.id not in OWNER_IDS:
            return
        await cmd_stats(message)

    return dp


async def start_health_server() -> web.AppRunner:
    app = web.Application()

    async def health(_req):
        return web.json_response({"ok": True, "bot": "ARCO Coin"})

    app.router.add_get("/", health)
    app.router.add_get("/health", health)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    print(f"[ARCO Bot] Health server listening on 0.0.0.0:{PORT}")
    return runner


async def main():
    if not BOT_TOKEN or ":" not in BOT_TOKEN:
        raise SystemExit(
            "[XATO] BOT_TOKEN topilmadi yoki noto‘g‘ri! "
            "Render -> Environment bo‘limida BOT_TOKEN nomli o‘zgaruvchiga @BotFather tokenini kiriting."
        )

    runner = await start_health_server()
    bot = Bot(token=BOT_TOKEN)
    dp = setup_dispatcher(bot)

    try:
        await bot.delete_webhook(drop_pending_updates=True)
        print("[ARCO Bot] Polling boshlandi...")
        await dp.start_polling(bot)
    finally:
        await bot.session.close()
        await runner.cleanup()


if __name__ == "__main__":
    asyncio.run(main())

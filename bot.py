import asyncio
import os
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, FSInputFile
import yt_dlp

from tag_editor import edit_mp3_tags

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHANNEL_ID = os.environ["CHANNEL_ID"]
ADMIN_ID = int(os.environ["ADMIN_ID"])
DEFAULT_ALBUM = os.environ.get("DEFAULT_ALBUM", CHANNEL_ID)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


def download_track(query: str) -> dict:
    os.makedirs("downloads", exist_ok=True)
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": "downloads/track_%(id)s.%(ext)s",
        "noplaylist": True,
        "default_search": "ytsearch1",
        "quiet": True,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(query, download=True)
        if "entries" in info:
            info = info["entries"][0]

        mp3_path = f"downloads/track_{info['id']}.mp3"
        title = info.get("track") or info.get("title") or query
        artist = info.get("artist") or info.get("uploader") or "Unknown Artist"
        album = info.get("album") or DEFAULT_ALBUM

        return {
            "mp3_path": mp3_path,
            "title": title,
            "artist": artist,
            "album": album,
        }


@dp.message(CommandStart())
async def cmd_start(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    await message.answer(
        "Salom! Qanday ishlaydi:\n"
        "1. Avval botga <b>muqova rasm</b> tashlang.\n"
        "2. Keyin o‘sha rasmga <b>Reply</b> qilib <b>audio</b> yuboring (ixtiyoriy: izohiga <code>Muallif - Nomi - Albom</code> yozing).\n"
        "3. Yoki shunchaki musiqa nomini yozib yuboring.",
        parse_mode="HTML",
    )


@dp.message(F.audio)
async def handle_audio(message: Message):
    if message.from_user.id != ADMIN_ID:
        return

    os.makedirs("downloads", exist_ok=True)
    status = await message.answer("🎧 Audio qayta ishlanmoqda...")

    audio = message.audio
    mp3_path = f"downloads/user_{audio.file_unique_id}.mp3"
    cover_path = f"downloads/cover_{audio.file_unique_id}.jpg"
    has_cover = False

    try:
        await bot.download(audio, destination=mp3_path)

        title = audio.title or "Yangi trek"
        artist = audio.performer or CHANNEL_ID
        album = DEFAULT_ALBUM

        if message.caption:
            parts = [p.strip() for p in message.caption.split("-")]
            if len(parts) >= 2:
                artist, title = parts[0], parts[1]
            if len(parts) >= 3 and parts[2]:
                album = parts[2]

        reply_msg = message.reply_to_message
        if reply_msg and reply_msg.photo:
            reply_photo = reply_msg.photo[-1]
            await bot.download(reply_photo, destination=cover_path)
            has_cover = True
        elif audio.thumbnail:
            await bot.download(audio.thumbnail, destination=cover_path)
            has_cover = True

        await asyncio.to_thread(
            edit_mp3_tags,
            mp3_path=mp3_path,
            title=title,
            artist=artist,
            album=album,
            cover_local_path=cover_path if has_cover else None,
        )

        await bot.send_audio(
            chat_id=CHANNEL_ID,
            audio=FSInputFile(mp3_path),
            thumbnail=FSInputFile(cover_path) if has_cover else None,
            title=title,
            performer=artist,
            caption=f"🎵 <b>{artist} — {title}</b>\n💿 Albom: {album}\n\n👉 {CHANNEL_ID}",
            parse_mode="HTML",
        )
        await status.edit_text("✅ Rasm (APIC + thumbnail) va teglar bilan kanalga joylandi!")

    except Exception as e:
        await status.edit_text(f"❌ Xatolik: {e}")

    finally:
        for path in (mp3_path, cover_path):
            if os.path.exists(path):
                os.remove(path)


@dp.message(F.text)
async def handle_search(message: Message):
    if message.from_user.id != ADMIN_ID:
        return

    status = await message.answer("🔎 Qidirilmoqda...")
    track = None
    try:
        track = await asyncio.to_thread(download_track, message.text)

        await asyncio.to_thread(
            edit_mp3_tags,
            mp3_path=track["mp3_path"],
            title=track["title"],
            artist=track["artist"],
            album=track["album"],
        )

        await bot.send_audio(
            chat_id=CHANNEL_ID,
            audio=FSInputFile(track["mp3_path"]),
            title=track["title"],
            performer=track["artist"],
            caption=(
                f"🎵 <b>{track['artist']} — {track['title']}</b>\n"
                f"💿 Albom: {track['album']}\n\n👉 {CHANNEL_ID}"
            ),
            parse_mode="HTML",
        )
        await status.edit_text(
            f"✅ Kanalga joylandi:\n<b>{track['artist']} — {track['title']}</b>",
            parse_mode="HTML",
        )
    except Exception as e:
        await status.edit_text(f"❌ Xatolik: {e}")
    finally:
        if track and os.path.exists(track["mp3_path"]):
            os.remove(track["mp3_path"])


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
 import json
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardMarkup,
    KeyboardButton,
    WebAppInfo,
)

BOT_TOKEN = "BOT_TOKENINGIZNI_BU_YERGA_YOZING"
REQUIRED_CHANNEL = "@arco_muzzz"  # Majburiy obuna kanali
WEBAPP_URL = "https://arco78.github.io/KANALGA-MUSIQA-TASHOVCHI-/"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


async def is_subscribed(user_id: int) -> bool:
    """Foydalanuvchi majburiy kanalga a'zo yoki yo'qligini tekshiradi."""
    try:
        member = await bot.get_chat_member(chat_id=REQUIRED_CHANNEL, user_id=user_id)
        return member.status in {"member", "administrator", "creator"}
    except Exception:
        return False


def sub_keyboard() -> InlineKeyboardMarkup:
    channel_username = REQUIRED_CHANNEL.lstrip("@")
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📢 Kanalga a'zo bo'lish",
                    url=f"https://t.me/{channel_username}",
                )
            ],
            [
                InlineKeyboardButton(
                    text="✅ Obunani tekshirish",
                    callback_data="check_sub",
                )
            ],
        ]
    )


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(
                    text="🎧 ARCO MUSIC STUDIO",
                    web_app=WebAppInfo(url=WEBAPP_URL),
                )
            ]
        ],
        resize_keyboard=True,
    )


@dp.message(CommandStart())
async def cmd_start(message: Message):
    if not await is_subscribed(message.from_user.id):
        await message.answer(
            f"Bot va Mini App’dan foydalanish uchun avval {REQUIRED_CHANNEL} kanaliga obuna bo‘ling!",
            reply_markup=sub_keyboard(),
        )
        return

    await message.answer(
        "Xush kelibsiz! Musiqa qidirish va kanalga yuborish uchun pastdagi tugmani bosing:",
        reply_markup=main_menu_keyboard(),
    )


@dp.callback_query(F.data == "check_sub")
async def on_check_sub(callback: CallbackQuery):
    if await is_subscribed(callback.from_user.id):
        await callback.message.delete()
        await callback.message.answer(
            "✅ Obuna tasdiqlandi! Endi Mini App’dan foydalanishingiz mumkin:",
            reply_markup=main_menu_keyboard(),
        )
        await callback.answer()
    else:
        await callback.answer(
            "❌ Siz hali kanalga obuna bo‘lmadingiz!",
            show_alert=True,
        )


@dp.message(F.web_app_data)
async def on_webapp_data(message: Message):
    # Mini App'dan ma'lumot kelganda ham obunani qayta tekshiramiz
    if not await is_subscribed(message.from_user.id):
        await message.answer(
            f"Kanalga yuborish uchun avval {REQUIRED_CHANNEL} kanaliga obuna bo‘ling!",
            reply_markup=sub_keyboard(),
        )
        return

    try:
        data = json.loads(message.web_app_data.data)
    except json.JSONDecodeError:
        await message.answer("❌ Ma’lumot formatida xatolik yuz berdi.")
        return

    title = data.get("title") or "Noma’lum trek"
    artist = data.get("artist") or "Noma’lum ijrochi"
    cover_url = data.get("cover_url") or ""
    caption_extra = data.get("caption") or ""
    preview_url = data.get("preview_url") or ""

    post_text = f"🎵 <b>{title}</b>\n👤 Ijrochi: <b>{artist}</b>"
    if caption_extra:
        post_text += f"\n\n📝 {caption_extra}"
    if preview_url:
        post_text += f"\n\n🔗 <a href='{preview_url}'>Tinglash (Preview)</a>"
    post_text += f"\n\nKanalimiz: {REQUIRED_CHANNEL}"

    if cover_url.startswith("http"):
        await bot.send_photo(
            chat_id=REQUIRED_CHANNEL,
            photo=cover_url,
            caption=post_text,
            parse_mode="HTML",
        )
    else:
        await bot.send_message(
            chat_id=REQUIRED_CHANNEL,
            text=post_text,
            parse_mode="HTML",
        )

    await message.answer(f"✅ Trek {REQUIRED_CHANNEL} kanaliga muvaffaqiyatli yuborildi!")
    

import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, MessageEntity

BOT_TOKEN = "YOUR_BOT_TOKEN"

# Siz bergan paketlardagi custom_emoji_id larni shu yerga qo'ying:
# https://t.me/addemoji/giftstgnew
# https://t.me/addemoji/Hamster_Kombat1
# https://t.me/addemoji/Arcoemojis
# https://t.me/addemoji/adaptive3_by_TgEmojiBot
# https://t.me/addemoji/neprobiwaemiy_by_TgEmodziBot
CUSTOM_EMOJIS = {
    "gift": "5312536423851630001",     # giftstgnew ID
    "hamster": "5312536423851630002",  # Hamster_Kombat1 ID
    "arco": "5312536423851630003",     # Arcoemojis ID
    "adaptive": "5312536423851630004", # adaptive3_by_TgEmojiBot ID
    "shield": "5312536423851630005",   # neprobiwaemiy_by_TgEmodziBot ID
}

# Haqiqiy foydalanuvchilar bazasi (demo userlar yo'q)
USERS_DB: dict[int, dict] = {}


async def get_real_stats() -> dict:
    total_users = len(USERS_DB)
    total_balance = sum(u.get("balance", 0) for u in USERS_DB.values())
    top_user = max(USERS_DB.values(), key=lambda x: x.get("balance", 0), default=None)
    return {
        "total_users": total_users,
        "active_today": total_users,
        "total_balance": total_balance,
        "top_name": top_user["name"] if top_user else "Hozircha yo‘q",
        "top_balance": top_user["balance"] if top_user else 0,
    }


def make_custom_emoji_entity(text: str, emoji_char: str, custom_emoji_id: str) -> MessageEntity:
    # UTF-16 offset hisoblash (Telegram custom_emoji uchun muhim)
    utf16_offset = len(text.encode("utf-16-le")) // 2
    utf16_length = len(emoji_char.encode("utf-16-le")) // 2
    return MessageEntity(
        type="custom_emoji",
        offset=utf16_offset,
        length=utf16_length,
        custom_emoji_id=custom_emoji_id,
    )


dp = Dispatcher()


@dp.message(Command("stats"))
@dp.message(F.text.casefold() == "stats")
async def stats_handler(message: Message):
    uid = message.from_user.id
    USERS_DB.setdefault(uid, {
        "name": message.from_user.full_name or "Foydalanuvchi",
        "balance": 0,
    })

    s = await get_real_stats()

    # Har bir qatorga custom emoji biriktiramiz
    lines = [
        ("Statistika ARCO COIN", "🎁", CUSTOM_EMOJIS["gift"]),
        (f"Foydalanuvchilar: {s['total_users']}", "🐹", CUSTOM_EMOJIS["hamster"]),
        (f"Bugun faol: {s['active_today']}", "⚡", CUSTOM_EMOJIS["arco"]),
        (f"Jami balans: {s['total_balance']:,}", "🛡️", CUSTOM_EMOJIS["shield"]),
        (f"Eng kuchli: {s['top_name']} ({s['top_balance']:,})", "✨", CUSTOM_EMOJIS["adaptive"]),
    ]

    full_text = ""
    entities: list[MessageEntity] = []

    for label, emo, emo_id in lines:
        entities.append(make_custom_emoji_entity(full_text, emo, emo_id))
        full_text += f"{emo} {label}\n"

    await message.answer(full_text.strip(), entities=entities)


async def main():
    bot = Bot(token=BOT_TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

import json
import os
from telebot import TeleBot

BOT_TOKEN = os.getenv("BOT_TOKEN", "SIZNING_BOT_TOKENINGIZ")
OWNER_ID = 6546431946
CHANNEL_ID = "@arco_muzzz"
ADMINS_FILE = "admins.json"

bot = TeleBot(BOT_TOKEN)


def load_admins() -> set[int]:
    if not os.path.exists(ADMINS_FILE):
        return set()
    try:
        with open(ADMINS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return {int(x) for x in data}
    except Exception:
        return set()


def save_admins(admins: set[int]) -> None:
    with open(ADMINS_FILE, "w", encoding="utf-8") as f:
        json.dump(sorted(list(admins)), f, indent=2)


def is_admin(user_id: int) -> bool:
    return user_id == OWNER_ID or user_id in load_admins()


@bot.message_handler(commands=["start"])
def cmd_start(message):
    bot.reply_to(
        message,
        "Salom! ARCO MUSIC boti tayyor. Mini App orqali musiqa qidirib kanalga yuborishingiz mumkin.",
    )


@bot.message_handler(commands=["addadmin"])
def cmd_add_admin(message):
    if message.from_user.id != OWNER_ID:
        bot.reply_to(message, "Bu buyruq faqat asosiy admin uchun.")
        return

    parts = message.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        bot.reply_to(message, "Foydalanish: /addadmin 123456789")
        return

    target_id = int(parts[1])
    admins = load_admins()
    admins.add(target_id)
    save_admins(admins)
    bot.reply_to(message, f"Foydalanuvchi {target_id} admin qilib qo‘shildi.")


@bot.message_handler(commands=["deladmin"])
def cmd_del_admin(message):
    if message.from_user.id != OWNER_ID:
        bot.reply_to(message, "Bu buyruq faqat asosiy admin uchun.")
        return

    parts = message.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        bot.reply_to(message, "Foydalanish: /deladmin 123456789")
        return

    target_id = int(parts[1])
    admins = load_admins()
    admins.discard(target_id)
    save_admins(admins)
    bot.reply_to(message, f"Foydalanuvchi {target_id} adminlikdan olindi.")


@bot.message_handler(commands=["admins"])
def cmd_list_admins(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "Sizda admin huquqi yo‘q.")
        return

    admins = sorted(list(load_admins()))
    text = f"Asosiy admin: {OWNER_ID}\nQo‘shimcha adminlar: {admins if admins else 'Yo‘q'}"
    bot.reply_to(message, text)


@bot.message_handler(content_types=["web_app_data"])
def handle_webapp_data(message):
    sender_id = message.from_user.id

    try:
        payload = json.loads(message.web_app_data.data)
    except Exception:
        bot.send_message(message.chat.id, "Ma’lumot formatida xatolik.")
        return

    action = payload.get("action")

    if action == "manage_admin":
        if sender_id != OWNER_ID:
            bot.send_message(message.chat.id, "Admin qo‘shish yoki olish faqat asosiy admin uchun.")
            return

        mode = payload.get("mode")
        target_id = payload.get("target_user_id")

        if not isinstance(target_id, int):
            bot.send_message(message.chat.id, "Noto‘g‘ri Telegram ID.")
            return

        admins = load_admins()
        if mode == "add":
            admins.add(target_id)
            save_admins(admins)
            bot.send_message(message.chat.id, f"✅ {target_id} admin qilib qo‘shildi.")
        elif mode == "remove":
            admins.discard(target_id)
            save_admins(admins)
            bot.send_message(message.chat.id, f"🗑 {target_id} adminlikdan olindi.")
        else:
            bot.send_message(message.chat.id, "Noma’lum admin buyrug‘i.")
        return

    if action == "publish_music":
        if not is_admin(sender_id):
            bot.send_message(message.chat.id, "Kanalga musiqa yuborish faqat adminlar uchun.")
            return

        title = (payload.get("title") or "").strip()
        artist = (payload.get("artist") or "").strip()
        cover_url = (payload.get("cover_url") or "").strip()
        caption = (payload.get("caption") or "").strip()
        preview_url = (payload.get("preview_url") or "").strip()

        post_text = f"🎵 <b>{title or 'Noma’lum trek'}</b>\n🎤 {artist or 'Noma’lum ijrochi'}"
        if caption:
            post_text += f"\n\n{caption}"
        if preview_url:
            post_text += f"\n\n🎧 <a href=\"{preview_url}\">Preview</a>"

        try:
            if cover_url:
                bot.send_photo(CHANNEL_ID, cover_url, caption=post_text, parse_mode="HTML")
            else:
                bot.send_message(CHANNEL_ID, post_text, parse_mode="HTML")
            bot.send_message(message.chat.id, "✅ Kanalga yuborildi!")
        except Exception as e:
            bot.send_message(message.chat.id, f"Kanalga yuborishda xatolik: {e}")


if __name__ == "__main__":
    print("Bot ishga tushdi...")
    bot.infinity_polling(skip_pending=True)
  

import html

# bot = telebot.TeleBot(...) shu koddan OLDIN yaratilgan bo'lishi kerak.
# Owner Telegram raqamli ID
OWNER_IDS = []  # ra1kxim raqamli ID (ixtiyoriy, masalan [123456789])
OWNER_USERNAMES = ["ra1kxim"]  # username o'zgarsa, shu yerni ham o'zgartiring


def is_owner_user(user) -> bool:
    if not user:
        return False
    uid = getattr(user, "id", None)
    uname = (getattr(user, "username", "") or "").lstrip("@").lower()
    return (uid in OWNER_IDS) or (bool(uname) and uname in OWNER_USERNAMES)


def is_stats_text(message) -> bool:
    words = (message.text or "").strip().lower().split()
    if len(words) != 1:
        return False
    return words[0] == "stats" or words[0].split("@")[0] == "/stats"


# Bu handler umumiy matn handler'laridan YUQORIDA tursin.
@bot.message_handler(func=is_stats_text)
def handle_stats_command(message):
    user = message.from_user
    if not is_owner_user(user):
        return  # owner bo'lmasa jimgina o'tkazib yuboriladi

    full_name = " ".join(p for p in (user.first_name, user.last_name) if p) or "Ko'rsatilmagan"
    nick = f"@{user.username}" if user.username else full_name

    text = (
        "📊 <b>OWNER STATISTIKASI</b>\n\n"
        f"👤 <b>Nick:</b> {html.escape(nick)}\n"
        f"🪪 <b>Ism:</b> {html.escape(full_name)}\n"
        f"🆔 <b>ID:</b> <code>{user.id}</code>"
    )
    bot.reply_to(message, text, parse_mode="HTML")

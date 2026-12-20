"""ARCO COIN boti. Qo'shimcha kutubxona kerak emas (faqat Python 3.8+).
Render: Start command -> python bot.py ; Environment -> BOT_TOKEN
"""
import csv, html, io, json, os, re, sqlite3, threading, time, urllib.error, urllib.request, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOKEN = os.environ.get("BOT_TOKEN", "")
WEBAPP_URL = os.environ.get("WEBAPP_URL", "https://arco78.github.io/KANALGA-MUSIQA-TASHOVCHI-/")
OWNER_USERNAME = "ra1kxim"
OWNER_ID = int(os.environ.get("OWNER_ID", "0") or 0)   # ixtiyoriy, username'dan ishonchliroq
DB_PATH = os.environ.get("DB_PATH", "arco.db")
# Premium emoji to'plamlari (birinchisi ustun)
EMOJI_SETS = ["Arcoemojis", "giftstgnew", "Hamster_Kombat1",
              "adaptive3_by_TgEmojiBot", "neprobiwaemiy_by_TgEmodziBot"]
EMOJI = {}          # oddiy emoji -> custom_emoji_id
BOT_NAME = ""

db = sqlite3.connect(DB_PATH, check_same_thread=False)
db.execute("""CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY, username TEXT, name TEXT,
    joined INTEGER, seen INTEGER, ref_by INTEGER)""")
db.execute("CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY, v TEXT)")
db.commit()


def api(method, data=None, body=None, content_type="application/json", timeout=70):
    url = f"https://api.telegram.org/bot{TOKEN}/{method}"
    if body is None:
        body = json.dumps(data or {}).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": content_type})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return json.load(e)
        except Exception:
            return {"ok": False, "error_code": e.code, "description": str(e)}


# ---------- Premium emoji ----------
def load_emoji():
    for name in EMOJI_SETS:
        res = api("getStickerSet", {"name": name})
        if not res.get("ok"):
            print("Emoji to'plami yuklanmadi:", name, res.get("description"))
            continue
        for s in res["result"]["stickers"]:
            if s.get("custom_emoji_id") and s.get("emoji"):
                EMOJI.setdefault(s["emoji"].replace("️", ""), s["custom_emoji_id"])
    print("Premium emoji:", len(EMOJI))


def premium(text):
    if not EMOJI:
        return text
    keys = sorted(EMOJI, key=len, reverse=True)
    pattern = "(" + "|".join(map(re.escape, keys)) + ")️?"
    return re.sub(pattern, lambda m: f'<tg-emoji emoji-id="{EMOJI[m.group(1)]}">{m.group(0)}</tg-emoji>', text)


CHANNEL = "arco_muzzz"
REQUIRED = ["arco_muzzz", "arcocoin_news"]     # majburiy obuna kanallari (bot ikkalasida ADMIN bo'lishi shart)
MENU = {"👥 Do'stlarim": "ref", "📢 Kanal": "channel", "🆘 Yordam": "help", "📖 Qo'llanma": "guide"}


def menu_keyboard():
    """Pastdagi doimiy tugmalar (eski musiqa tugmalari shu bilan almashadi)."""
    return {"keyboard": [[{"text": "🎮 ARCO Coin o'ynash", "web_app": {"url": WEBAPP_URL}}],
                         [{"text": "👥 Do'stlarim"}, {"text": "📢 Kanal"}],
                         [{"text": "📖 Qo'llanma"}, {"text": "🆘 Yordam"}]],
            "resize_keyboard": True, "is_persistent": True}


def missing_channels(uid):
    """Foydalanuvchi obuna bo'lmagan kanallar ro'yxati."""
    out = []
    for ch in REQUIRED:
        res = api("getChatMember", {"chat_id": "@" + ch, "user_id": uid})
        ok = res.get("ok") and (res["result"]["status"] in ("member", "administrator", "creator")
                                or (res["result"]["status"] == "restricted" and res["result"].get("is_member")))
        if not ok:
            if not res.get("ok"):
                print("Obuna tekshirib bo'lmadi:", ch, res.get("description"))   # bot kanalda admin emas
            out.append(ch)
    return out


def ask_subscribe(chat_id, missing):
    rows = [[{"text": "📢 @" + ch, "url": "https://t.me/" + ch}] for ch in missing]
    rows.append([{"text": "✅ Tekshirish", "callback_data": "chk"}])
    send(chat_id, "🔒 Botdan foydalanish uchun quyidagi kanallarga obuna bo'ling, so'ng <b>Tekshirish</b>ni bosing:",
         keyboard={"inline_keyboard": rows})


def send(chat_id, text, button=False, keyboard=None):
    data = {"chat_id": chat_id, "text": premium(text), "parse_mode": "HTML"}
    if button:
        b = {"text": "ARCO COIN o'ynash", "web_app": {"url": WEBAPP_URL}}
        if "🎄" in EMOJI:
            b["icon_custom_emoji_id"] = EMOJI["🎄"]
        data["reply_markup"] = {"inline_keyboard": [[b]]}
    if keyboard:
        data["reply_markup"] = keyboard
    res = api("sendMessage", data)
    if not res.get("ok"):                      # premium emoji ruxsat etilmasa: oddiy holda
        data["text"] = text
        if button and "inline_keyboard" in data.get("reply_markup", {}):
            data["reply_markup"]["inline_keyboard"][0][0].pop("icon_custom_emoji_id", None)
        res = api("sendMessage", data)
        if not res.get("ok"):
            print("Xabar yuborilmadi:", res.get("description"))
    return res


# ---------- Baza ----------
def register(user, ref=None):
    """Foydalanuvchini saqlaydi. Yangi bo'lsa True qaytaradi."""
    now, uid = int(time.time()), user["id"]
    name = " ".join(x for x in (user.get("first_name"), user.get("last_name")) if x)
    new = db.execute("SELECT 1 FROM users WHERE id=?", (uid,)).fetchone() is None
    if new:
        if ref == uid or not db.execute("SELECT 1 FROM users WHERE id=?", (ref,)).fetchone():
            ref = None
        db.execute("INSERT INTO users VALUES(?,?,?,?,?,?)", (uid, user.get("username"), name, now, now, ref))
    else:
        db.execute("UPDATE users SET username=?, name=?, seen=? WHERE id=?", (user.get("username"), name, now, uid))
    db.commit()
    return new


def count(sql, *args):
    return db.execute(sql, args).fetchone()[0]


def is_owner(user):
    return user["id"] == OWNER_ID or (user.get("username") or "").lower() == OWNER_USERNAME


def send_db(chat_id):
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["id", "username", "ism", "qoshilgan", "oxirgi", "taklif_qilgan"])
    safe = lambda v: "'" + v if isinstance(v, str) and v[:1] in "=+-@" else v   # Excel formulasiga qarshi
    for r in db.execute("SELECT * FROM users ORDER BY joined"):
        stamp = lambda t: time.strftime("%Y-%m-%d %H:%M", time.gmtime(t + 5 * 3600))
        w.writerow([r[0], safe(r[1]), safe(r[2]), stamp(r[3]), stamp(r[4]), r[5]])
    boundary = uuid.uuid4().hex
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{chat_id}\r\n"
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"document\"; filename=\"arco_users.csv\"\r\n"
            f"Content-Type: text/csv\r\n\r\n").encode() + out.getvalue().encode("utf-8-sig") + f"\r\n--{boundary}--\r\n".encode()
    return api("sendDocument", body=body, content_type=f"multipart/form-data; boundary={boundary}")


# ---------- Buyruqlar ----------
def welcome(chat):
    send(chat, "🎄 <b>ARCO COIN</b> ga xush kelibsiz!\n🪙 Tangani bosing, 🚀 kartalarni oling, 🎁 mukofotlarni yig'ing.", button=True)
    send(chat, "👇 Pastdagi menyudan foydalaning", keyboard=menu_keyboard())


def handle_callback(cb):
    user, data = cb["from"], cb.get("data")
    chat = cb["message"]["chat"]["id"] if cb.get("message") else user["id"]
    if data != "chk":
        return api("answerCallbackQuery", {"callback_query_id": cb["id"]})
    missing = [] if is_owner(user) else missing_channels(user["id"])
    if missing:
        api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "Hali hamma kanalga obuna bo'lmadingiz", "show_alert": True})
        return
    api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "✅ Rahmat!"})
    welcome(chat)



def handle(update):
    if update.get("callback_query"):
        return handle_callback(update["callback_query"])
    msg = update.get("message") or {}
    user, text = msg.get("from"), (msg.get("text") or msg.get("caption") or "").strip()
    if not user or not text or msg["chat"].get("type") != "private":
        return
    chat = msg["chat"]["id"]
    parts = text.split()
    cmd = MENU.get(text) or parts[0].lower().split("@")[0].lstrip("/")
    ref = None
    if cmd == "start" and len(parts) > 1 and re.fullmatch(r"ref_\d{1,15}", parts[1]):
        ref = int(parts[1][4:])
    new = register(user, ref)
    if not is_owner(user):
        missing = missing_channels(user["id"])
        if missing:
            if new:                                    # taklif qilgan do'stga xabar (obunadan qat'i nazar)
                row = db.execute("SELECT ref_by FROM users WHERE id=?", (user["id"],)).fetchone()
                if row and row[0]:
                    send(row[0], f"👥 Yangi do'stingiz qo'shildi: <b>{html.escape(user.get('first_name') or '')}</b> 🎉")
            return ask_subscribe(chat, missing)

    if cmd == "start":
        welcome(chat)
        if new:
            row = db.execute("SELECT ref_by FROM users WHERE id=?", (user["id"],)).fetchone()
            if row and row[0]:
                send(row[0], f"👥 Yangi do'stingiz qo'shildi: <b>{html.escape(user.get('first_name') or '')}</b> 🎉")
    elif cmd == "qollanma" and is_owner(user) and (msg.get("video") or msg.get("animation") or msg.get("photo") or msg.get("document") or len(parts) > 1 or msg.get("reply_to_message")):
        src = msg.get("reply_to_message") or msg      # egasi: video/rasm/matn + "/qollanma" (yoki unga reply)
        db.execute("REPLACE INTO kv VALUES('guide', ?)", (json.dumps([src["chat"]["id"], src["message_id"]]),))
        db.commit()
        send(chat, "✅ Qo'llanma saqlandi. Endi foydalanuvchilar «📖 Qo'llanma» ni bosganda shu xabar yuboriladi.")
    elif cmd in ("guide", "qollanma"):
        row = db.execute("SELECT v FROM kv WHERE k='guide'").fetchone()
        ok = False
        if row:
            cid, mid = json.loads(row[0])
            ok = api("copyMessage", {"chat_id": chat, "from_chat_id": cid, "message_id": mid}).get("ok")
        if not ok:
            send(chat, "📖 Qo'llanma tez orada qo'shiladi.\n🆘 Savol bo'lsa: @" + OWNER_USERNAME)
    elif cmd == "channel":
        send(chat, "📢 Rasmiy kanallar:\n" + "\n".join(f"https://t.me/{c}" for c in REQUIRED))
    elif cmd == "help":
        send(chat, f"🆘 Savol yoki muammo bo'lsa, egasiga yozing: @{OWNER_USERNAME}\n🎮 O'ynash: pastdagi «ARCO Coin o'ynash» tugmasi.")
    elif cmd == "ref":
        one = count("SELECT COUNT(*) FROM users WHERE ref_by=?", user["id"])
        two = count("SELECT COUNT(*) FROM users WHERE ref_by IN (SELECT id FROM users WHERE ref_by=?)", user["id"])
        send(chat, f"👥 1-daraja do'stlar: <b>{one}</b>\n👥 2-daraja do'stlar: <b>{two}</b>\n🔗 https://t.me/{BOT_NAME}?start=ref_{user['id']}")
    elif cmd in ("stats", "stat", "db"):
        if not is_owner(user):
            return                                  # owner bo'lmasa jim
        if cmd == "db":
            if not send_db(chat).get("ok"):
                send(chat, "❌ Bazani yuborib bo'lmadi")
            return
        day = int(time.time()) - 86400
        nick = "@" + user["username"] if user.get("username") else user.get("first_name", "")
        send(chat, "📊 <b>OWNER STATISTIKASI</b>\n\n"
             f"👤 Nick: {html.escape(nick)}\n🆔 ID: <code>{user['id']}</code>\n\n"
             f"👥 Jami foydalanuvchi: <b>{count('SELECT COUNT(*) FROM users')}</b>\n"
             f"✨ 24 soatda yangi: <b>{count('SELECT COUNT(*) FROM users WHERE joined>?', day)}</b>\n"
             f"🔥 24 soatda botga yozgan: <b>{count('SELECT COUNT(*) FROM users WHERE seen>?', day)}</b>\n"
             f"🔗 Taklif bilan kelgan: <b>{count('SELECT COUNT(*) FROM users WHERE ref_by IS NOT NULL')}</b>")


# ---------- Ishga tushirish ----------
class Health(BaseHTTPRequestHandler):               # Render port ochilishini kutadi
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ARCO COIN bot ishlayapti")

    do_HEAD = lambda self: (self.send_response(200), self.end_headers())

    def log_message(self, *args):
        pass


def main():
    global BOT_NAME
    if not TOKEN:
        raise SystemExit("BOT_TOKEN o'rnatilmagan")
    server = ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), Health)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    me = api("getMe")
    if not me.get("ok"):
        raise SystemExit("Token noto'g'ri: " + str(me.get("description")))
    BOT_NAME = me["result"]["username"]
    print("Bot:", BOT_NAME)
    api("deleteWebhook")
    api("setMyCommands", {"commands": [{"command": "start", "description": "O'yinni boshlash"},
                                       {"command": "ref", "description": "Taklif havolasi"}]})
    load_emoji()
    offset = 0
    while True:
        try:
            res = api("getUpdates", {"offset": offset, "timeout": 50, "allowed_updates": ["message", "callback_query"]})
            if not res.get("ok"):
                print("getUpdates:", res.get("description"))   # 409 = bot ikki joyda ishlayapti
                time.sleep(5)
                continue
            for u in res["result"]:
                offset = u["update_id"] + 1
                try:
                    handle(u)
                except Exception as e:
                    print("Xato:", e)
        except Exception as e:
            print("Tarmoq xatosi:", type(e).__name__)
            time.sleep(5)


if __name__ == "__main__":
    main()

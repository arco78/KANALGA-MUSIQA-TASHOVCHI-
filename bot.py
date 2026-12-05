import html, json, logging, os, sys, threading, time, urllib.error, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

OWNER_ID = 6546431946
CHANNEL = "@arco_muzzz"
WEBAPP_URL = "https://arco78.github.io/KANALGA-MUSIQA-TASHOVCHI-/"
TOKEN = os.environ.get("BOT_TOKEN", "").strip()
FILE = Path(os.environ.get("DATA_DIR") or ".") / "admins.json"
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", stream=sys.stdout)
log = logging.getLogger("arco")


class ApiError(Exception):
    pass


def api(method, wait=20, **params):
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{TOKEN}/{method}",
        data=json.dumps(params).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=wait) as res:
            return json.load(res)["result"]
    except urllib.error.HTTPError as e:
        try:
            text = json.load(e).get("description", "")
        except ValueError:
            text = ""
        raise ApiError(f"{e.code} {text}") from None
    except Exception as e:
        raise ApiError(f"Tarmoq xatosi: {type(e).__name__}") from None


def to_id(value):
    text = str(value).strip()
    return int(text) if text.isascii() and text.isdigit() and 0 < len(text) <= 16 and int(text) else None


def load_admins():
    ids = {OWNER_ID}
    ids.update(filter(None, map(to_id, os.environ.get("ADMIN_IDS", "").split(","))))
    try:
        ids.update(filter(None, map(to_id, json.loads(FILE.read_text())["admins"])))
    except FileNotFoundError:
        pass
    except Exception as e:
        log.error("admins.json o'qilmadi: %s", e)
    return ids


admins = load_admins()


def send(chat, text, **extra):
    try:
        api("sendMessage", chat_id=chat, text=text, **extra)
    except ApiError as e:
        log.error("Javob yuborilmadi: %s", e)


def subscribed(chat, user):
    if user in admins:
        return True
    try:
        m = api("getChatMember", chat_id=CHANNEL, user_id=user)
        if m["status"] in ("creator", "administrator", "member") or m.get("is_member"):
            return True
    except ApiError as e:
        log.error("Obuna tekshirilmadi: %s", e)
    buttons = [[{"text": "📢 Kanalga obuna bo'lish", "url": "https://t.me/" + CHANNEL[1:]}],
               [{"text": "✅ Tekshirish", "callback_data": "check"}]]
    send(chat, f"🔒 Avval {CHANNEL} kanaliga obuna bo'ling, so'ng «Tekshirish» ni bosing.",
         reply_markup={"inline_keyboard": buttons})
    return False


def start(chat, user):
    url = WEBAPP_URL + ("?role=owner" if user == OWNER_ID else "")
    button = {"text": "🎵 ARCO MUSIC STUDIO ni ochish", "web_app": {"url": url}}
    send(chat, f"🎧 ARCO MUSIC STUDIO ga xush kelibsiz!\n📢 Kanal: {CHANNEL}\n\n"
               "Pastdagi tugma orqali ilovani oching yoki qo'shiq nomini yozing.\n\n"
               "/admins - adminlar ro'yxati\n/addadmin ID - admin qo'shish\n"
               f"/deladmin ID - admin olish\n\n🆔 Sizning ID: {user}",
         reply_markup={"keyboard": [[button]], "resize_keyboard": True, "is_persistent": True})


def nick(user):
    try:
        info = api("getChat", chat_id=user)
    except ApiError:
        return f"<code>{user}</code>"
    if info.get("username"):
        name = "@" + info["username"]
    else:
        name = f'<a href="tg://user?id={user}">{html.escape(info.get("first_name") or "Foydalanuvchi")}</a>'
    return f"{name} — <code>{user}</code>"


def manage(chat, user, mode, target):
    target = to_id(target)
    if user != OWNER_ID:
        return send(chat, "⛔ Bu amal faqat bot egasiga ruxsat etilgan.")
    if mode not in ("add", "remove") or not target:
        return send(chat, "❌ ID yoki amal noto'g'ri. Namuna: /addadmin 123456789")
    if target == OWNER_ID:
        return send(chat, "ℹ️ Bu bot egasi.")
    new = admins | {target} if mode == "add" else admins - {target}
    try:
        FILE.parent.mkdir(parents=True, exist_ok=True)
        FILE.write_text(json.dumps({"admins": sorted(new)}))
    except OSError:
        return send(chat, "❌ admins.json saqlanmadi.")
    admins.clear()
    admins.update(new)
    send(chat, f"✅ Admin {'qo‘shildi' if mode == 'add' else 'olib tashlandi'}: {target}")


def clean(data, key, limit):
    value = data.get(key)
    return value.strip()[:limit] if isinstance(value, str) else ""


def link(data, key):
    url = clean(data, key, 2000)
    return url if url.startswith(("http://", "https://")) and " " not in url else ""


def publish(chat, user, data):
    if user not in admins:
        return send(chat, "⛔ Faqat bot egasi va adminlar joylay oladi.")
    title = clean(data, "title", 150)
    if not title:
        return send(chat, "❌ Qo'shiq nomi kiritilishi shart.")
    artist, note = clean(data, "artist", 100), clean(data, "caption", 700)
    cover, preview = link(data, "cover_url"), link(data, "preview_url")
    text = f"🎵 <b>{html.escape(title)}</b>"
    if artist:
        text += f"\n🎤 <i>{html.escape(artist)}</i>"
    if note:
        text += f"\n\n{html.escape(note)}"
    if preview:
        text += f'\n\n▶️ <a href="{html.escape(preview)}">Tinglash</a>'
    text += f"\n\n🎧 {CHANNEL}"
    try:
        if cover:
            try:
                api("sendPhoto", 40, chat_id=CHANNEL, photo=cover, caption=text, parse_mode="HTML")
                return send(chat, "✅ Post kanalga joylandi!")
            except ApiError as e:
                if str(e).startswith("Tarmoq"):
                    raise
                log.warning("Rasm yuborilmadi: %s", e)
        api("sendMessage", chat_id=CHANNEL, text=text, parse_mode="HTML")
        send(chat, "✅ Post kanalga joylandi!")
    except ApiError as e:
        send(chat, f"❌ Xato: {e}\nQayta yuborishdan oldin kanalni tekshiring.")


def handle(update):
    query = update.get("callback_query")
    if query:
        chat, user = query["message"]["chat"]["id"], query["from"]["id"]
        api("answerCallbackQuery", callback_query_id=query["id"])
        if subscribed(chat, user):
            start(chat, user)
        return
    msg = update.get("message")
    if not msg or msg["chat"]["type"] != "private":
        return
    chat, user = msg["chat"]["id"], msg["from"]["id"]
    if not subscribed(chat, user):
        return
    if "web_app_data" in msg:
        try:
            data = json.loads(msg["web_app_data"]["data"])
            action = data.get("action")
        except (ValueError, AttributeError):
            return send(chat, "❌ Noto'g'ri ma'lumot keldi.")
        if action == "manage_admin":
            return manage(chat, user, data.get("mode"), data.get("target_user_id"))
        if action == "publish_music":
            return publish(chat, user, data)
        return send(chat, "❌ Noma'lum amal.")
    if "audio" in msg:
        if user not in admins:
            return send(chat, "⛔ Audio joylash faqat adminlarga ruxsat etilgan.")
        try:
            api("sendAudio", chat_id=CHANNEL, audio=msg["audio"]["file_id"],
                caption=msg.get("caption") or f"🎧 {CHANNEL}")
            return send(chat, "✅ Audio kanalga joylandi!")
        except ApiError as e:
            return send(chat, f"❌ Xato: {e}")
    parts = msg.get("text", "").split()
    command = parts[0].split("@")[0].lower() if parts else ""
    if command in ("/addadmin", "/deladmin"):
        mode = "add" if command == "/addadmin" else "remove"
        return manage(chat, user, mode, parts[1] if len(parts) > 1 else "")
    if command == "/admins":
        if user not in admins:
            return send(chat, "⛔ Ro'yxat faqat adminlar uchun.")
        others = "\n".join("• " + nick(i) for i in sorted(admins - {OWNER_ID})) or "• yo'q"
        return send(chat, f"👑 Egasi: {nick(OWNER_ID)}\n\n🛡 Adminlar:\n{others}", parse_mode="HTML")
    if parts and not command.startswith("/"):
        url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(" ".join(parts)[:100])
        button = [[{"text": "▶️ YouTube'da to'liq tinglash", "url": url}]]
        return send(chat, "🔎 Qidiruv natijasi:", reply_markup={"inline_keyboard": button})
    start(chat, user)


class Health(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        if self.command == "GET":
            self.wfile.write(b"OK")

    do_HEAD = do_GET

    def log_message(self, *args):
        pass


def main():
    if not TOKEN:
        sys.exit("BOT_TOKEN topilmadi. Render da Environment bo'limiga qo'shing.")
    if os.environ.get("PORT"):
        server = ThreadingHTTPServer(("0.0.0.0", int(os.environ["PORT"])), Health)
        threading.Thread(target=server.serve_forever, daemon=True).start()
    offset = 0
    ready = False
    while True:
        try:
            if not ready:
                api("deleteWebhook")
                ready = True
                log.info("Polling boshlandi")
            updates = api("getUpdates", 40, offset=offset, timeout=25,
                          allowed_updates=["message", "callback_query"])
        except ApiError as e:
            log.error("%s", e)
            if str(e).startswith(("401", "404")):
                sys.exit("BOT_TOKEN noto'g'ri.")
            time.sleep(5)
            continue
        for update in updates:
            offset = update["update_id"] + 1
            try:
                handle(update)
            except Exception:
                log.exception("Xabarni qayta ishlashda xato")


if __name__ == "__main__":
    main() 

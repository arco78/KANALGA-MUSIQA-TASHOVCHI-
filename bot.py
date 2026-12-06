import html, json, logging, os, sys, threading, time, urllib.error, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

OWNER_ID = 6546431946
CHANNEL = "@arco_muzzz"
BOT = "musiqatashabot"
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


SAVED = FILE.parent / "saved.json"


def load_saved():
    try:
        return json.loads(SAVED.read_text())
    except FileNotFoundError:
        return {}
    except Exception as e:
        log.error("saved.json o'qilmadi: %s", e)
        return {}


def write_saved(data):
    try:
        SAVED.parent.mkdir(parents=True, exist_ok=True)
        SAVED.write_text(json.dumps(data))
        return True
    except OSError:
        return False


def media(msg):
    for kind in ("audio", "video"):
        if kind in msg:
            return kind, msg[kind]["file_id"]
    return None


def save(user, msg):
    item = media(msg)
    if not item:
        return "❌ Fayl topilmadi."
    data = load_saved()
    items = data.get(str(user), [])
    if list(item) in items:
        return "ℹ️ Bu fayl allaqachon saqlangan."
    data[str(user)] = (items + [list(item)])[-20:]
    return "💾 Saqlandi! Ro'yxat: /saved" if write_saved(data) else "❌ Saqlanmadi."


def show_saved(chat, user):
    items = load_saved().get(str(user), [])
    if not items:
        return send(chat, "📂 Hozircha bo'sh. Audio yoki video yuboring va «Saqlash» ni bosing.")
    for kind, file_id in items:
        try:
            api("send" + kind.title(), chat_id=chat, **{kind: file_id})
        except ApiError as e:
            log.error("Saqlangan fayl yuborilmadi: %s", e)
    send(chat, "🗑 Ro'yxatni tozalash: /clearsaved")


def share_buttons():
    invite = "https://t.me/share/url?url=" + urllib.parse.quote("https://t.me/" + BOT, safe="")
    return [[{"text": "📤 Guruhga qo'shish", "url": f"https://t.me/{BOT}?startgroup=true"}],
            [{"text": "🔗 Do'stlarga ulashish", "url": invite}]]


cache = {}


def youtube(words):
    return "https://www.youtube.com/results?search_query=" + urllib.parse.quote(words[:100])


def find(words):
    key = words.lower()
    if key not in cache:
        args = urllib.parse.urlencode({"term": words, "media": "music", "entity": "song", "limit": 50})
        try:
            with urllib.request.urlopen("https://itunes.apple.com/search?" + args, timeout=15) as res:
                songs = json.load(res)["results"]
        except Exception as e:
            log.error("Qidiruv xatosi: %s", type(e).__name__)
            return []
        if len(cache) >= 100:
            cache.clear()
        cache[key] = songs
    return cache[key]


def name_of(song):
    return f"{song.get('artistName', '?')} - {song.get('trackName', '?')}"[:150]


def page_view(words, songs, page):
    first = page * 10
    part = songs[first:first + 10]
    lines = [f"🔍 {words}", ""]
    for n, song in enumerate(part, 1):
        minutes, seconds = divmod(song.get("trackTimeMillis", 0) // 1000, 60)
        lines.append(f"{n}. {name_of(song)}  {minutes}:{seconds:02d}")
    numbers = [{"text": str(n), "callback_data": f"n:{first + n - 1}"} for n in range(1, len(part) + 1)]
    rows = [numbers[i:i + 5] for i in range(0, len(numbers), 5)]
    last = (len(songs) - 1) // 10
    rows.append([{"text": "⬅️", "callback_data": f"p:{max(page - 1, 0)}"},
                 {"text": "❌", "callback_data": "x"},
                 {"text": "➡️", "callback_data": f"p:{min(page + 1, last)}"}])
    rows.append([{"text": "▶️ YouTube'da qidirish", "url": youtube(words)}])
    return "\n".join(lines), {"inline_keyboard": rows}


def search(chat, message_id, words):
    words = " ".join(words)[:100]
    songs = find(words)
    if not songs:
        button = [[{"text": "▶️ YouTube'da qidirish", "url": youtube(words)}]]
        return send(chat, "😕 Ro'yxat topilmadi.", reply_markup={"inline_keyboard": button})
    text, markup = page_view(words, songs, 0)
    send(chat, text, reply_to_message_id=message_id, reply_markup=markup)


def send_song(chat, song):
    name = name_of(song)
    rows = [[{"text": "▶️ To'liq tinglash (YouTube)", "url": youtube(name)}]]
    if song.get("trackViewUrl"):
        rows.append([{"text": "🍎 Apple Music", "url": song["trackViewUrl"]}])
    markup = {"inline_keyboard": rows}
    if song.get("previewUrl"):
        try:
            return api("sendAudio", 40, chat_id=chat, audio=song["previewUrl"],
                       title=song.get("trackName", ""), performer=song.get("artistName", ""),
                       caption=f"🎵 {name}\n⏱ 30 soniyalik namuna", reply_markup=markup)
        except ApiError as e:
            log.error("Namuna yuborilmadi: %s", e)
    send(chat, f"🎵 {name}", reply_markup=markup)


def search_click(query):
    data, message = query["data"], query["message"]
    chat, message_id = message["chat"]["id"], message["message_id"]
    answer = {"callback_query_id": query["id"]}
    if data == "x":
        api("answerCallbackQuery", **answer)
        return api("deleteMessage", chat_id=chat, message_id=message_id)
    words = (message.get("reply_to_message") or {}).get("text", "").split()
    if words and words[0].startswith("/"):
        words = words[1:]
    words = " ".join(words)[:100]
    songs = find(words) if words else []
    kind, _, value = data.partition(":")
    number = int(value) if value.isdigit() else -1
    pages = (len(songs) + 9) // 10
    if not 0 <= number < (pages if kind == "p" else len(songs)):
        return api("answerCallbackQuery", text="Qaytadan qidiring.", **answer)
    api("answerCallbackQuery", **answer)
    if kind == "n":
        return send_song(chat, songs[number])
    text, markup = page_view(words, songs, number)
    if text != message.get("text", "").strip():
        api("editMessageText", chat_id=chat, message_id=message_id, text=text, reply_markup=markup)


def start(chat, user):
    url = WEBAPP_URL + ("?role=owner" if user == OWNER_ID else "")
    button = {"text": "🎵 ARCO MUSIC STUDIO ni ochish", "web_app": {"url": url}}
    send(chat, f"🎧 ARCO MUSIC STUDIO ga xush kelibsiz!\n📢 Kanal: {CHANNEL}\n\n"
               "Pastdagi tugma orqali ilovani oching.\n\n"
               "/admins - adminlar ro'yxati\n/addadmin ID - admin qo'shish\n"
               f"/deladmin ID - admin olish\n/saved - saqlanganlar\n\n🆔 Sizning ID: {user}",
         reply_markup={"keyboard": [[button]], "resize_keyboard": True, "is_persistent": True})
    send(chat, "👇 Botni guruhga qo'shing yoki ulashing.\nGuruhda: /qidir qo'shiq nomi",
         reply_markup={"inline_keyboard": share_buttons()})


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
        data = query.get("data", "")
        if data == "x" or data.startswith(("n:", "p:")):
            return search_click(query)
        chat, user = query["message"]["chat"]["id"], query["from"]["id"]
        if query.get("data") == "save":
            original = query["message"].get("reply_to_message") or {}
            api("answerCallbackQuery", callback_query_id=query["id"],
                text=save(user, original), show_alert=True)
            return
        api("answerCallbackQuery", callback_query_id=query["id"])
        if subscribed(chat, user):
            start(chat, user)
        return
    msg = update.get("message")
    if not msg or "from" not in msg:
        return
    chat, user = msg["chat"]["id"], msg["from"]["id"]
    if msg["chat"]["type"] != "private":
        words = msg.get("text", "").split()
        if words and words[0].lower() in ("/qidir", "/qidir@" + BOT) and words[1:]:
            search(chat, msg["message_id"], words[1:])
        return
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
    item = media(msg)
    if item:
        kind, file_id = item
        text = "📥 Fayl qabul qilindi."
        if user in admins:
            try:
                api("send" + kind.title(), chat_id=CHANNEL, **{kind: file_id},
                    caption=msg.get("caption") or f"🎧 {CHANNEL}")
                text = "✅ Kanalga joylandi!"
            except ApiError as e:
                text = f"❌ Xato: {e}"
        buttons = [[{"text": "💾 Saqlash", "callback_data": "save"}]] + share_buttons()
        return send(chat, text, reply_to_message_id=msg["message_id"],
                    reply_markup={"inline_keyboard": buttons})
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
    if command == "/saved":
        return show_saved(chat, user)
    if command == "/clearsaved":
        data = load_saved()
        data.pop(str(user), None)
        return send(chat, "🗑 Tozalandi." if write_saved(data) else "❌ Tozalanmadi.")
    if "://" in msg.get("text", ""):
        return send(chat, "ℹ️ Havoladan yuklab olish yo'q. O'zingizning video yoki "
                          "audio faylingizni yuboring (adminlar uchun kanalga joylanadi).")
    if command == "/qidir" and parts[1:]:
        return search(chat, msg["message_id"], parts[1:])
    if parts and not command.startswith("/"):
        return search(chat, msg["message_id"], parts)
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


# ===== SUPPORT TIZIMI =====
SUPPORT_ASK = "✍️ Support: savolingizni shu xabarga javob qilib yozing."
InlineKeyboardButton(text="👨‍💻 Admin / Support", url="https://t.me/arcoxan")


def support_target(msg):
    reply = msg.get("reply_to_message") or {}
    if not reply.get("from", {}).get("is_bot"):
        return None
    first = (reply.get("text") or reply.get("caption") or "").split("\n")[0]
    return to_id(first[9:]) if first.startswith("#support_") else None


def support_send(msg, chat, user, text):
    info = msg["from"]
    name = "@" + info["username"] if info.get("username") else info.get("first_name", "")
    head = f"#support_{user}\n👤 {name}\n↩️ Javob berish uchun shu xabarga reply qiling."
    sent = 0
    for admin in sorted(admins):
        try:
            if text:
                api("sendMessage", chat_id=admin, text=f"{head}\n\n{text[:3500]}")
            else:
                caption = f"{head}\n\n{msg.get('caption', '')}"[:1000]
                api("copyMessage", chat_id=admin, from_chat_id=chat,
                    message_id=msg["message_id"], caption=caption)
            sent += 1
        except ApiError as e:
            log.error("Support yuborilmadi: %s", e)
    send(chat, "✅ Xabaringiz adminlarga yuborildi." if sent else "❌ Yuborilmadi, keyinroq urining.")


def support(update):
    msg = update.get("message")
    if not msg or "from" not in msg or msg["chat"]["type"] != "private":
        return False
    chat, user = msg["chat"]["id"], msg["from"]["id"]
    text = msg.get("text", "")
    words = text.split(maxsplit=1)
    command = words[0].split("@")[0].lower() if words else ""
    target = support_target(msg) if user in admins else None
    asked = (msg.get("reply_to_message") or {})
    answering = asked.get("from", {}).get("is_bot") and asked.get("text") == SUPPORT_ASK
    if not (target or answering or command == "/support"):
        return False
    if target:
        try:
            api("sendMessage", chat_id=target, text="💬 Support javobi:")
            api("copyMessage", chat_id=target, from_chat_id=chat, message_id=msg["message_id"])
            send(chat, "✅ Javob yuborildi.")
        except ApiError as e:
            send(chat, f"❌ Javob yuborilmadi: {e}")
        return True
    if not subscribed(chat, user):
        return True
    if command == "/support":
        text = words[1] if len(words) > 1 else ""
        if not text:
            send(chat, SUPPORT_ASK, reply_markup={"force_reply": True})
            return True
    support_send(msg, chat, user, text)
    return True


handle_other = handle


def handle(update):
    if not support(update):
        handle_other(update)


if __name__ == "__main__":
    STATS = FILE.parent / "stats.json"
stats_lock = threading.Lock()


def stats_load():
    try:
        return json.loads(STATS.read_text())
    except Exception:
        return {"since": time.strftime("%Y-%m-%d"), "users": {}, "searches": 0,
                "posts": 0, "saves": 0, "files": 0, "today": {}}


def stats_track(update):
    msg, query = update.get("message"), update.get("callback_query")
    src = (msg or query or {}).get("from")
    if not src or src.get("is_bot"):
        return
    day = time.strftime("%Y-%m-%d")
    with stats_lock:
        d = stats_load()
        d["users"][str(src["id"])] = day
        t = d["today"]
        if t.get("day") != day:
            t.clear()
            t["day"] = day
        t.setdefault("users", [])
        if src["id"] not in t["users"]:
            t["users"].append(src["id"])
        if query:
            if query.get("data") == "save":
                d["saves"] += 1
        elif msg and msg["chat"]["type"] == "private":
            if "web_app_data" in msg:
                if '"publish_music"' in msg["web_app_data"].get("data", ""):
                    d["posts"] += 1
            elif media(msg):
                d["files"] += 1
            else:
                text = msg.get("text", "")
                if text and not text.startswith("/") and "://" not in text:
                    d["searches"] += 1
        try:
            STATS.parent.mkdir(parents=True, exist_ok=True)
            STATS.write_text(json.dumps(d))
        except OSError:
            pass


def stats_text():
    d = stats_load()
    day = time.strftime("%Y-%m-%d")
    week = time.time() - 7 * 86400
    week_day = time.strftime("%Y-%m-%d", time.localtime(week))
    users = d["users"]
    active_week = sum(1 for v in users.values() if v >= week_day)
    today = d["today"] if d["today"].get("day") == day else {}
    return ("📊 <b>ARCO statistika</b>\n"
            f"🗓 Boshlangan: {d['since']}\n\n"
            f"👥 Jami foydalanuvchi: <b>{len(users)}</b>\n"
            f"🔥 Bugun faol: <b>{len(today.get('users', []))}</b>\n"
            f"📅 7 kunda faol: <b>{active_week}</b>\n\n"
            f"🔎 Qidiruvlar: <b>{d['searches']}</b>\n"
            f"📤 Kanalga joylangan: <b>{d['posts']}</b>\n"
            f"📁 Qabul qilingan fayllar: <b>{d['files']}</b>\n"
            f"💾 Saqlashlar: <b>{d['saves']}</b>\n"
            f"🛡 Adminlar: <b>{len(admins)}</b>")


handle_support = handle


def handle(update):
    try:
        stats_track(update)
    except Exception as e:
        log.error("stats xato: %s", e)
    msg = update.get("message") or {}
    if msg.get("from", {}).get("id") == OWNER_ID and msg["chat"]["type"] == "private":
        text = msg.get("text", "").split()
        wa = msg.get("web_app_data", {}).get("data", "")
        if (text and text[0].split("@")[0].lower() == "/stats") or '"action":"stats"' in wa.replace(" ", ""):
    return send(msg["chat"]["id"], stats_text(), parse_mode="HTML")
    handle_support(update)
    main()
    

"""ARCO COIN boti v2. Qo'shimcha kutubxona kerak emas (faqat Python 3.8+).
Render: Start command -> python bot.py ; Environment -> BOT_TOKEN
"""
import csv, html, io, json, os, re, sqlite3, threading, time, urllib.error, urllib.request, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOKEN = os.environ.get("BOT_TOKEN", "")
BASE_WEBAPP_URL = os.environ.get("WEBAPP_URL", "https://arco78.github.io/KANALGA-MUSIQA-TASHOVCHI-/").strip()
if not BASE_WEBAPP_URL.endswith("/") and "?" not in BASE_WEBAPP_URL:
    BASE_WEBAPP_URL += "/"
WEBAPP_VER = "9"
WEBAPP_URL = BASE_WEBAPP_URL if "?" in BASE_WEBAPP_URL else f"{BASE_WEBAPP_URL}?v={WEBAPP_VER}"

OWNER_USERNAME = "ra1kxim"
OWNER_ID = int(os.environ.get("OWNER_ID", "6546431946") or 6546431946)
FB_URL = os.environ.get("FB_URL", "https://arco-coin-default-rtdb.firebaseio.com").strip().rstrip("/")
DB_PATH = os.environ.get("DB_PATH", "arco.db")

VIP_STARS_PRICE = 15
VIP_PAYLOAD_PREFIX = "arco_vip_admin_royal:"

# Premium emoji to'plamlari (birinchisi ustun)
EMOJI_SETS = ["Arcoemojis", "giftstgnew", "Hamster_Kombat1",
              "adaptive3_by_TgEmojiBot", "neprobiwaemiy_by_TgEmodziBot"]
EMOJI = {}          # oddiy emoji -> custom_emoji_id
BOT_NAME = ""
BROADCAST_LOCK = threading.Lock()
BROADCAST_RUNNING = False

db = sqlite3.connect(DB_PATH, check_same_thread=False)
db.execute("""CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY, username TEXT, name TEXT,
    joined INTEGER, seen INTEGER, ref_by INTEGER)""")
db.execute("CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY, v TEXT)")
db.execute("""CREATE TABLE IF NOT EXISTS vip_orders(
    charge_id TEXT PRIMARY KEY, user_id INTEGER, stars INTEGER, created INTEGER)""")
db.execute("""CREATE TABLE IF NOT EXISTS bans(
    user_id INTEGER PRIMARY KEY, created INTEGER)""")
db.commit()


def fmt(n):
    try:
        return f"{int(n):,}"
    except Exception:
        return "0"


def fmt_time(s):
    s = int(s or 0)
    h, m, sc = s // 3600, (s % 3600) // 60, s % 60
    if h > 0:
        return f"{h}s {m}d {sc}s"
    if m > 0:
        return f"{m}d {sc}s"
    return f"{sc}s"


def get_rank(bal):
    bal = float(bal or 0)
    if bal >= 1e8:
        return "👑 ARCO IMPERATOR"
    if bal >= 1e7:
        return "❄️ QOR CHEMPION"
    if bal >= 1e6:
        return "💎 MUZ OLMOS"
    if bal >= 2e5:
        return "🥇 SOVUQ OLTIN"
    if bal >= 1e4:
        return "🥈 QOR KUMUSHI"
    return "🥉 QOR BRONZA"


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


def fb_get(path):
    if not FB_URL.startswith("https://"):
        return None
    url = f"{FB_URL}/{path.lstrip('/')}.json"
    try:
        with urllib.request.urlopen(url, timeout=12) as r:
            return json.load(r)
    except Exception as e:
        print("Firebase GET xato:", type(e).__name__, e)
        return None


def fb_put(path, payload):
    if not FB_URL.startswith("https://"):
        return False
    url = f"{FB_URL}/{path.lstrip('/')}.json"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="PUT",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return 200 <= r.status < 300
    except Exception as e:
        print("Firebase PUT xato:", type(e).__name__, e)
        return False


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
REQUIRED = ["arco_muzzz", "arcocoin_news"]     # bot ikkalasida ADMIN bo'lishi shart
MENU = {
    "🎮 ARCO Coin o'ynash": "play",
    "⭐ 15 Stars VIP": "vip",
    "🏆 Top 10": "top",
    "👤 Profilim": "profile",
    "👥 Do'stlarim": "ref",
    "📢 Kanal": "channel",
    "🆘 Yordam": "help",
    "📖 Qo'llanma": "guide",
}


def menu_keyboard():
    """Pastdagi tugmalar. O'ynash tugmasi inline web_app yuboradi — barcha profillarda real ID beradi."""
    return {
        "keyboard": [
            [{"text": "🎮 ARCO Coin o'ynash"}, {"text": "⭐ 15 Stars VIP"}],
            [{"text": "🏆 Top 10"}, {"text": "👤 Profilim"}],
            [{"text": "👥 Do'stlarim"}, {"text": "📢 Kanal"}],
            [{"text": "📖 Qo'llanma"}, {"text": "🆘 Yordam"}],
        ],
        "resize_keyboard": True,
        "is_persistent": True,
    }


def play_inline_keyboard():
    b = {"text": "🎮 ARCO COIN o'ynash", "web_app": {"url": WEBAPP_URL}}
    if "🎄" in EMOJI:
        b["icon_custom_emoji_id"] = EMOJI["🎄"]
    return {"inline_keyboard": [[b]]}


def admin_inline_keyboard():
    return {
        "inline_keyboard": [
            [{"text": "📊 Statistika", "callback_data": "adm_stats"}, {"text": "🏆 Top 10", "callback_data": "adm_top"}],
            [{"text": "⭐ VIP ro'yxat", "callback_data": "adm_vip"}, {"text": "📥 CSV baza", "callback_data": "adm_db"}],
            [{"text": "📢 Rassilka yo'riqnomasi", "callback_data": "adm_bcast"}],
        ]
    }


def missing_channels(uid):
    out = []
    for ch in REQUIRED:
        res = api("getChatMember", {"chat_id": "@" + ch, "user_id": uid})
        ok = res.get("ok") and (
            res["result"]["status"] in ("member", "administrator", "creator")
            or (res["result"]["status"] == "restricted" and res["result"].get("is_member"))
        )
        if not ok:
            if not res.get("ok"):
                print("Obuna tekshirib bo'lmadi:", ch, res.get("description"))
            out.append(ch)
    return out


def ask_subscribe(chat_id, missing):
    rows = [[{"text": "📢 @" + ch, "url": "https://t.me/" + ch}] for ch in missing]
    rows.append([{"text": "✅ Tekshirish", "callback_data": "chk"}])
    send(
        chat_id,
        "🔒 Botdan foydalanish uchun quyidagi kanallarga obuna bo'ling, so'ng <b>Tekshirish</b>ni bosing:",
        keyboard={"inline_keyboard": rows},
    )


def send(chat_id, text, button=False, keyboard=None):
    data = {"chat_id": chat_id, "text": premium(text), "parse_mode": "HTML"}
    if button:
        data["reply_markup"] = play_inline_keyboard()
    if keyboard:
        data["reply_markup"] = keyboard
    res = api("sendMessage", data)
    if not res.get("ok"):
        data["text"] = text
        if button and "inline_keyboard" in data.get("reply_markup", {}):
            data["reply_markup"]["inline_keyboard"][0][0].pop("icon_custom_emoji_id", None)
        res = api("sendMessage", data)
        if not res.get("ok"):
            print("Xabar yuborilmadi:", res.get("description"))
    return res


def send_vip_invoice(chat_id, uid):
    """Hamma (adminlar ham) uchun 15 ⭐ Stars Imperial Admin invoice yuboradi."""
    payload = f"{VIP_PAYLOAD_PREFIX}{uid}:{int(time.time())}"
    res = api("sendInvoice", {
        "chat_id": chat_id,
        "title": "👑 Imperial Admin Tema (VIP)",
        "description": "15 Stars paketi: Imperial Admin tema + 100,000,000 $ARCO + 1,000,000 / soat + jonli Top'ga chiqish!",
        "payload": payload,
        "provider_token": "",
        "currency": "XTR",
        "prices": [{"label": "Imperial Admin VIP", "amount": VIP_STARS_PRICE}],
    })
    if not res.get("ok"):
        print("sendInvoice xato:", res.get("description"))
        send(chat_id, f"⚠️ Avtomatik invoice ochilmadi. @{OWNER_USERNAME} ga 15 ⭐ yuborib, ID: <code>{uid}</code> ni bildiring.")


def create_vip_invoice_link(uid):
    payload = f"{VIP_PAYLOAD_PREFIX}{uid}:{int(time.time())}"
    res = api("createInvoiceLink", {
        "title": "👑 Imperial Admin Tema (VIP)",
        "description": "15 Stars paketi: Imperial Admin tema + 100,000,000 $ARCO + 1,000,000 / soat + jonli Top!",
        "payload": payload,
        "provider_token": "",
        "currency": "XTR",
        "prices": [{"label": "Imperial Admin VIP", "amount": VIP_STARS_PRICE}],
    })
    return res.get("result") if res.get("ok") else None


def grant_vip_firebase(uid, stars, charge_id=""):
    return fb_put(f"vip_grants/{uid}", {
        "stars": int(stars),
        "grantedBy": "telegram_stars_bot",
        "chargeId": str(charge_id)[:80],
        "at": int(time.time() * 1000),
    })


# ---------- Baza & Reyting ----------
def register(user, ref=None):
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


def is_banned(uid):
    return db.execute("SELECT 1 FROM bans WHERE user_id=?", (uid,)).fetchone() is not None


def count(sql, *args):
    return db.execute(sql, args).fetchone()[0]


def is_owner(user):
    return user["id"] == OWNER_ID or (user.get("username") or "").lower() == OWNER_USERNAME


def send_db(chat_id):
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["id", "username", "ism", "qoshilgan", "oxirgi", "taklif_qilgan"])
    safe = lambda v: "'" + v if isinstance(v, str) and v[:1] in "=+-@" else v
    for r in db.execute("SELECT * FROM users ORDER BY joined"):
        stamp = lambda t: time.strftime("%Y-%m-%d %H:%M", time.gmtime(t + 5 * 3600))
        w.writerow([r[0], safe(r[1]), safe(r[2]), stamp(r[3]), stamp(r[4]), r[5]])
    boundary = uuid.uuid4().hex
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{chat_id}\r\n"
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"document\"; filename=\"arco_users.csv\"\r\n"
            f"Content-Type: text/csv\r\n\r\n").encode() + out.getvalue().encode("utf-8-sig") + f"\r\n--{boundary}--\r\n".encode()
    return api("sendDocument", body=body, content_type=f"multipart/form-data; boundary={boundary}")


def send_top10(chat_id):
    obj = fb_get("players")
    if not obj or not isinstance(obj, dict):
        return send(chat_id, "⚠️ Hozircha reyting yuklanmadi — keyinroq urinib ko'ring.", button=True)
    rows = []
    for uid, v in obj.items():
        if not isinstance(v, dict):
            continue
        rows.append((str(uid), str(v.get("name") or "Player"), int(v.get("bal") or 0), int(v.get("taps") or 0)))
    rows.sort(key=lambda x: x[2], reverse=True)
    medals = ["🥇", "🥈", "🥉"]
    lines = ["🏆 <b>ARCO COIN — TOP 10 (JONLI)</b>\n"]
    for i, (uid, name, bal, taps) in enumerate(rows[:10]):
        m = medals[i] if i < 3 else f"<b>{i + 1}.</b>"
        own = "👑 <b>[OWNER]</b> " if uid == str(OWNER_ID) else ""
        lines.append(f"{m} {own}{html.escape(name)} — <b>{fmt(bal)}</b> $ARCO <i>({fmt(taps)} tap)</i>")
    lines.append(f"\n👥 Jami o'yinchilar: <b>{len(rows)}</b>")
    send(chat_id, "\n".join(lines), button=True)


def send_profile(chat_id, user):
    uid = user["id"]
    nick = "@" + user["username"] if user.get("username") else (user.get("first_name") or "Player")
    pl = fb_get(f"players/{uid}") or {}
    vip = fb_get(f"vip_grants/{uid}")
    bal = int(pl.get("bal") or 0) if isinstance(pl, dict) else 0
    taps = int(pl.get("taps") or 0) if isinstance(pl, dict) else 0
    pt = int(pl.get("pt") or 0) if isinstance(pl, dict) else 0
    has_vip = isinstance(vip, dict) and int(vip.get("stars") or 0) >= VIP_STARS_PRICE
    one = count("SELECT COUNT(*) FROM users WHERE ref_by=?", uid)
    two = count("SELECT COUNT(*) FROM users WHERE ref_by IN (SELECT id FROM users WHERE ref_by=?)", uid)
    own_tag = "👑 <b>[OWNER]</b> " if uid == OWNER_ID else ""
    send(
        chat_id,
        "👤 <b>SIZNING PROFILINGIZ</b>\n\n"
        f"• Nick: {own_tag}{html.escape(nick)}\n"
        f"• Telegram ID: <code>{uid}</code>\n"
        f"• Daraja: <b>{get_rank(bal)}</b>\n"
        f"• Balans: <b>{fmt(bal)} $ARCO</b>\n"
        f"• Taplar: <b>{fmt(taps)}</b>\n"
        f"• O'ynagan vaqt: <b>{fmt_time(pt)}</b>\n"
        f"• Imperial Admin VIP: <b>{'✅ Faol' if has_vip else '❌ Olinmagan (15 ⭐)'}</b>\n"
        f"• Do'stlar: <b>{one}</b> (1-LV) / <b>{two}</b> (2-LV)",
        button=True,
    )


def send_owner_stats(chat_id, user):
    day = int(time.time()) - 86400
    nick = "@" + user["username"] if user.get("username") else user.get("first_name", "")
    vip_cnt = count("SELECT COUNT(*) FROM vip_orders")
    ban_cnt = count("SELECT COUNT(*) FROM bans")
    fb_players = fb_get("players")
    fb_cnt = len(fb_players) if isinstance(fb_players, dict) else 0
    send(
        chat_id,
        "📊 <b>OWNER STATISTIKASI</b>\n\n"
        f"👑 Owner: {html.escape(nick)} (<code>{user['id']}</code>)\n\n"
        f"👥 Bot foydalanuvchilari: <b>{count('SELECT COUNT(*) FROM users')}</b>\n"
        f"🎮 O'yindagi o'yinchilar (Firebase): <b>{fb_cnt}</b>\n"
        f"✨ 24 soatda yangi: <b>{count('SELECT COUNT(*) FROM users WHERE joined>?', day)}</b>\n"
        f"🔥 24 soatda faol: <b>{count('SELECT COUNT(*) FROM users WHERE seen>?', day)}</b>\n"
        f"🔗 Taklif bilan kelgan: <b>{count('SELECT COUNT(*) FROM users WHERE ref_by IS NOT NULL')}</b>\n"
        f"⭐ 15 Stars VIP olganlar: <b>{vip_cnt}</b>\n"
        f"🚫 Bloklanganlar: <b>{ban_cnt}</b>",
        keyboard=admin_inline_keyboard(),
    )


def send_vip_list(chat_id):
    grants = fb_get("vip_grants") or {}
    if not isinstance(grants, dict) or not grants:
        return send(chat_id, "⭐ Hozircha 15 Stars VIP olganlar yo'q.")
    lines = ["⭐ <b>15 STARS VIP RO'YXATI</b>\n"]
    for uid, v in list(grants.items())[:30]:
        if isinstance(v, dict):
            lines.append(f"• ID: <code>{html.escape(str(uid))}</code> — {int(v.get('stars') or 0)} ⭐ ({html.escape(str(v.get('grantedBy') or ''))})")
    send(chat_id, "\n".join(lines))


def run_broadcast(owner_chat, text=None, from_chat=None, from_msg_id=None):
    global BROADCAST_RUNNING
    if not BROADCAST_LOCK.acquire(blocking=False):
        return send(owner_chat, "⏳ Hozir boshqa rassilka ketmoqda, tugashini kuting.")
    BROADCAST_RUNNING = True
    rows = [r[0] for r in db.execute("SELECT id FROM users ORDER BY joined").fetchall()]

    def worker():
        global BROADCAST_RUNNING
        ok_cnt = fail_cnt = 0
        try:
            for uid in rows:
                if is_banned(uid):
                    continue
                if from_chat and from_msg_id:
                    r = api("copyMessage", {"chat_id": uid, "from_chat_id": from_chat, "message_id": from_msg_id})
                else:
                    r = send(uid, text)
                if r and r.get("ok"):
                    ok_cnt += 1
                else:
                    fail_cnt += 1
                time.sleep(0.05)
            send(owner_chat, f"✅ <b>Rassilka tugadi!</b>\n📤 Yuborildi: <b>{ok_cnt}</b>\n❌ Yetib bormadi: <b>{fail_cnt}</b>\n👥 Jami: <b>{len(rows)}</b>")
        finally:
            BROADCAST_RUNNING = False
            BROADCAST_LOCK.release()

    send(owner_chat, f"🚀 Rassilka boshlandi ({len(rows)} ta foydalanuvchi)...")
    threading.Thread(target=worker, daemon=True).start()


# ---------- Buyruqlar ----------
def welcome(chat):
    send(chat, "🎄 <b>ARCO COIN</b> ga xush kelibsiz!\n🪙 Tangani bosing, 🚀 kartalarni oling, 🎁 mukofotlarni yig'ing.", button=True)
    send(chat, "👇 Pastdagi menyudan foydalaning", keyboard=menu_keyboard())


def handle_pre_checkout(pq):
    payload = pq.get("invoice_payload") or ""
    ok = (
        payload.startswith(VIP_PAYLOAD_PREFIX)
        and pq.get("currency") == "XTR"
        and int(pq.get("total_amount") or 0) >= VIP_STARS_PRICE
    )
    api("answerPreCheckoutQuery", {
        "pre_checkout_query_id": pq["id"],
        "ok": ok,
        **({} if ok else {"error_message": "To'lov ma'lumotlari noto'g'ri."}),
    })


def handle_successful_payment(chat_id, user, sp):
    payload = sp.get("invoice_payload") or ""
    charge_id = sp.get("telegram_payment_charge_id") or ""
    stars = int(sp.get("total_amount") or 0)
    if not payload.startswith(VIP_PAYLOAD_PREFIX) or sp.get("currency") != "XTR" or stars < VIP_STARS_PRICE:
        return
    uid = user["id"]
    if db.execute("SELECT 1 FROM vip_orders WHERE charge_id=?", (charge_id,)).fetchone():
        return
    db.execute("INSERT INTO vip_orders VALUES(?,?,?,?)", (charge_id, uid, stars, int(time.time())))
    db.commit()
    ok = grant_vip_firebase(uid, stars, charge_id)
    if ok:
        send(
            chat_id,
            "🎉 <b>To'lov tasdiqlandi!</b>\n👑 <b>Imperial Admin Tema + 100,000,000 $ARCO + 1,000,000/soat</b> akkauntingizga qo'shildi!\n\nO'yinni oching — mukofot avtomatik tushadi 👇",
            button=True,
        )
    else:
        send(chat_id, f"✅ {stars} ⭐ to'lov olindi! Bazaga yozishda xato bo'ldi, @{OWNER_USERNAME} ga ID <code>{uid}</code> ni yuboring.")
    if OWNER_ID:
        nick = "@" + user["username"] if user.get("username") else html.escape(user.get("first_name") or "")
        send(OWNER_ID, f"⭐ <b>YANGI 15 STARS VIP!</b>\n👤 {nick} (ID: <code>{uid}</code>)\n💰 {stars} XTR · Firebase: {'✅' if ok else '❌'}")


def handle_callback(cb):
    user, data = cb["from"], cb.get("data")
    chat = cb["message"]["chat"]["id"] if cb.get("message") else user["id"]
    if data == "chk":
        missing = [] if is_owner(user) else missing_channels(user["id"])
        if missing:
            api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "Hali hamma kanalga obuna bo'lmadingiz", "show_alert": True})
            return
        api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "✅ Rahmat!"})
        return welcome(chat)
    if data and data.startswith("adm_"):
        if not is_owner(user):
            return api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "Ruxsat yo'q", "show_alert": True})
        api("answerCallbackQuery", {"callback_query_id": cb["id"]})
        if data == "adm_stats":
            return send_owner_stats(chat, user)
        if data == "adm_top":
            return send_top10(chat)
        if data == "adm_vip":
            return send_vip_list(chat)
        if data == "adm_db":
            if not send_db(chat).get("ok"):
                send(chat, "❌ Bazani yuborib bo'lmadi")
            return
        if data == "adm_bcast":
            return send(
                chat,
                "📢 <b>Rassilka & Owner buyruqlari:</b>\n\n"
                "• <code>/send Xabar matni</code> — barchaga matn yuborish\n"
                "• Rasm/video/postga reply qilib <code>/send</code> — postni barchaga tarqatish\n"
                "• <code>/givevip ID</code> — 15 ⭐ VIP berish\n"
                "• <code>/find @user_yoki_ID</code> — o'yinchini qidirish\n"
                "• <code>/ban ID</code> / <code>/unban ID</code> — bloklash/ochish\n"
                "• <code>/stats</code> · <code>/db</code> · <code>/admin</code>",
            )
    return api("answerCallbackQuery", {"callback_query_id": cb["id"]})


def handle(update):
    if update.get("pre_checkout_query"):
        return handle_pre_checkout(update["pre_checkout_query"])
    if update.get("callback_query"):
        return handle_callback(update["callback_query"])
    msg = update.get("message") or {}
    user = msg.get("from")
    chat_obj = msg.get("chat") or {}
    if not user or chat_obj.get("type") != "private":
        return
    chat = chat_obj["id"]
    if msg.get("successful_payment"):
        register(user)
        return handle_successful_payment(chat, user, msg["successful_payment"])
    if not is_owner(user) and is_banned(user["id"]):
        return
    text = (msg.get("text") or msg.get("caption") or "").strip()
    if not text:
        return
    parts = text.split()
    cmd = MENU.get(text) or parts[0].lower().split("@")[0].lstrip("/")
    ref = None
    if cmd == "start" and len(parts) > 1 and re.fullmatch(r"ref_\d{1,15}", parts[1]):
        ref = int(parts[1][4:])
    new = register(user, ref)
    if not is_owner(user):
        missing = missing_channels(user["id"])
        if missing:
            if new:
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
    elif cmd == "play":
        send(chat, "🎮 O'yinni ochish uchun pastdagi tugmani bosing:", button=True)
    elif cmd == "vip":
        send_vip_invoice(chat, user["id"])
    elif cmd == "top":
        send_top10(chat)
    elif cmd == "profile":
        send_profile(chat, user)
    elif cmd == "qollanma" and is_owner(user) and (msg.get("video") or msg.get("animation") or msg.get("photo") or msg.get("document") or len(parts) > 1 or msg.get("reply_to_message")):
        src = msg.get("reply_to_message") or msg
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
        send(chat, f"🆘 Savol yoki muammo bo'lsa, egasiga yozing: @{OWNER_USERNAME}\n🎮 O'ynash: «ARCO Coin o'ynash» tugmasi.")
    elif cmd == "ref":
        one = count("SELECT COUNT(*) FROM users WHERE ref_by=?", user["id"])
        two = count("SELECT COUNT(*) FROM users WHERE ref_by IN (SELECT id FROM users WHERE ref_by=?)", user["id"])
        send(chat, f"👥 1-daraja do'stlar: <b>{one}</b>\n👥 2-daraja do'stlar: <b>{two}</b>\n🔗 https://t.me/{BOT_NAME}?start=ref_{user['id']}")
    # ---------- Faqat OWNER buyruqlari ----------
    elif cmd in ("admin", "panel") and is_owner(user):
        send(chat, "👑 <b>OWNER BOSHQARUV PANELI</b>\nKerakli bo'limni tanlang:", keyboard=admin_inline_keyboard())
    elif cmd in ("stats", "stat") and is_owner(user):
        send_owner_stats(chat, user)
    elif cmd == "db" and is_owner(user):
        if not send_db(chat).get("ok"):
            send(chat, "❌ Bazani yuborib bo'lmadi")
    elif cmd in ("send", "broadcast") and is_owner(user):
        reply = msg.get("reply_to_message")
        body = text.split(None, 1)[1].strip() if len(parts) > 1 else ""
        if reply:
            run_broadcast(chat, from_chat=reply["chat"]["id"], from_msg_id=reply["message_id"])
        elif body:
            run_broadcast(chat, text=body)
        else:
            send(chat, "ℹ️ Ishlatish: <code>/send Xabar matni</code> yoki postga reply qilib <code>/send</code> yozing.")
    elif cmd == "givevip" and is_owner(user):
        if len(parts) < 2 or not re.fullmatch(r"\d{3,20}", parts[1]):
            return send(chat, "ℹ️ Ishlatish: <code>/givevip 8455798841</code>")
        tid = int(parts[1])
        ok = grant_vip_firebase(tid, VIP_STARS_PRICE, f"owner_{int(time.time())}")
        send(chat, f"{'✅' if ok else '❌'} ID <code>{tid}</code> ga 15⭐ Imperial Admin VIP {'berildi!' if ok else 'yozishda xatolik!'}")
    elif cmd == "find" and is_owner(user):
        if len(parts) < 2:
            return send(chat, "ℹ️ Ishlatish: <code>/find @username</code> yoki <code>/find ID</code>")
        q = parts[1].lstrip("@")
        if re.fullmatch(r"\d{3,20}", q):
            row = db.execute("SELECT id, username, name, joined, seen FROM users WHERE id=?", (int(q),)).fetchone()
        else:
            row = db.execute("SELECT id, username, name, joined, seen FROM users WHERE LOWER(username)=LOWER(?)", (q,)).fetchone()
        if not row:
            return send(chat, "❌ Foydalanuvchi bot bazasida topilmadi.")
        uid = row[0]
        pl = fb_get(f"players/{uid}") or {}
        bal = int(pl.get("bal") or 0) if isinstance(pl, dict) else 0
        taps = int(pl.get("taps") or 0) if isinstance(pl, dict) else 0
        banned = "🚫 Bloklangan" if is_banned(uid) else "✅ Faol"
        send(chat, f"🔍 <b>QIDIRUV NATIJASI</b>\n• ID: <code>{uid}</code>\n• Nick: @{html.escape(row[1] or '-')}\n• Ism: {html.escape(row[2] or '-')}\n• Balans: <b>{fmt(bal)} $ARCO</b> ({fmt(taps)} tap)\n• Holat: {banned}")
    elif cmd == "ban" and is_owner(user):
        if len(parts) < 2 or not re.fullmatch(r"\d{3,20}", parts[1]):
            return send(chat, "ℹ️ Ishlatish: <code>/ban 123456789</code>")
        tid = int(parts[1])
        if tid == OWNER_ID:
            return send(chat, "❌ Egasini bloklab bo'lmaydi.")
        db.execute("REPLACE INTO bans VALUES(?,?)", (tid, int(time.time())))
        db.commit()
        send(chat, f"🚫 ID <code>{tid}</code> bloklandi.")
    elif cmd == "unban" and is_owner(user):
        if len(parts) < 2 or not re.fullmatch(r"\d{3,20}", parts[1]):
            return send(chat, "ℹ️ Ishlatish: <code>/unban 123456789</code>")
        tid = int(parts[1])
        db.execute("DELETE FROM bans WHERE user_id=?", (tid,))
        db.commit()
        send(chat, f"✅ ID <code>{tid}</code> blokdan chiqarildi.")


# ---------- HTTP Server (Render health + optional Stars invoice API) ----------
class Health(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self):
        self.send_response(200)
        self._cors()
        self.end_headers()
        self.wfile.write(b"ARCO COIN bot v2 ishlayapti")

    def do_HEAD(self):
        self.send_response(200)
        self._cors()
        self.end_headers()

    def do_POST(self):
        if self.path.rstrip("/") != "/create-invoice":
            self.send_response(404)
            self._cors()
            self.end_headers()
            return
        try:
            n = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(min(n, 4096)) or b"{}")
            uid = str(body.get("userId") or "")
            if not re.fullmatch(r"\d{3,20}", uid):
                raise ValueError("Invalid userId")
            inv = create_vip_invoice_link(int(uid))
            if not inv:
                raise RuntimeError("Invoice yaratilmadi")
            out = json.dumps({"invoiceUrl": inv}).encode()
            self.send_response(200)
            self._cors()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(out)
        except Exception as e:
            out = json.dumps({"error": str(e)}).encode()
            self.send_response(400)
            self._cors()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(out)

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
    api("setChatMenuButton", {
        "menu_button": {"type": "web_app", "text": "ARCO Coin", "web_app": {"url": WEBAPP_URL}}
    })
    api("setMyCommands", {
        "commands": [
            {"command": "start", "description": "O'yinni boshlash"},
            {"command": "top", "description": "Top 10 reyting (jonli)"},
            {"command": "profile", "description": "Mening profilim"},
            {"command": "vip", "description": "15 Stars Imperial Admin VIP"},
            {"command": "ref", "description": "Taklif havolasi"},
            {"command": "channel", "description": "Rasmiy kanallar"},
            {"command": "help", "description": "Yordam"},
        ]
    })
    load_emoji()
    offset = 0
    while True:
        try:
            res = api("getUpdates", {
                "offset": offset,
                "timeout": 50,
                "allowed_updates": ["message", "callback_query", "pre_checkout_query"],
            })
            if not res.get("ok"):
                print("getUpdates:", res.get("description"))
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

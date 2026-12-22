"""ARCO COIN boti v3. Qo'shimcha kutubxona kerak emas (faqat Python 3.8+).
Render: Start command -> python bot.py ; Environment -> BOT_TOKEN
"""
import copy, csv, html, io, json, os, re, sqlite3, threading, time, urllib.error, urllib.request, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOKEN = os.environ.get("BOT_TOKEN", "")
BASE_WEBAPP_URL = os.environ.get("WEBAPP_URL", "https://arco78.github.io/KANALGA-MUSIQA-TASHOVCHI-/").strip()
if not BASE_WEBAPP_URL.endswith("/") and "?" not in BASE_WEBAPP_URL:
    BASE_WEBAPP_URL += "/"
WEBAPP_VER = f"19-{int(time.time())}"
WEBAPP_URL = BASE_WEBAPP_URL if "?" in BASE_WEBAPP_URL else f"{BASE_WEBAPP_URL}?v={WEBAPP_VER}"

OWNER_USERNAME = "ra1kxim"
OWNER_ID = int(os.environ.get("OWNER_ID", "6546431946") or 6546431946)
FB_URL = os.environ.get("FB_URL", "https://arco-coin-default-rtdb.firebaseio.com").strip().rstrip("/")
DB_PATH = os.environ.get("DB_PATH", "arco.db")

VIP_STARS_PRICE = 15
VIP_PAYLOAD_PREFIX = "arco_vip_admin_royal:"
VIP_THEME_PREFIX = "arco_vip_theme:"
VIP_CATALOG = {
    "admin_royal":   {"name": "Imperial Admin",   "stars": 15,  "coins": 100000000,  "pph": 1000000,  "tap": 10},
    "vip_emerald":   {"name": "Emerald Monarch",  "stars": 20,  "coins": 150000000,  "pph": 1500000,  "tap": 15},
    "vip_ruby":      {"name": "Ruby Sovereign",   "stars": 30,  "coins": 250000000,  "pph": 2500000,  "tap": 25},
    "vip_sapphire":  {"name": "Sapphire Duke",    "stars": 40,  "coins": 350000000,  "pph": 3500000,  "tap": 35},
    "vip_amethyst":  {"name": "Amethyst Baron",   "stars": 50,  "coins": 500000000,  "pph": 5000000,  "tap": 50},
    "vip_cyber":     {"name": "Cyber Matrix",     "stars": 65,  "coins": 700000000,  "pph": 7000000,  "tap": 65},
    "vip_aurora":    {"name": "Aurora Celestial", "stars": 80,  "coins": 900000000,  "pph": 9000000,  "tap": 80},
    "vip_solar":     {"name": "Solar Titan",      "stars": 100, "coins": 1200000000, "pph": 12000000, "tap": 100},
    "vip_frost":     {"name": "Diamond Glacier",  "stars": 115, "coins": 1400000000, "pph": 14000000, "tap": 120},
    "vip_bronze":    {"name": "Imperial Chronos", "stars": 130, "coins": 1600000000, "pph": 16000000, "tap": 140},
    "vip_obsidian":  {"name": "Obsidian Phantom", "stars": 150, "coins": 2000000000, "pph": 20000000, "tap": 175},
    "owner_supreme": {"name": "Owner Supreme",    "stars": 220, "coins": 2500000000, "pph": 25000000, "tap": 250},
}

# Premium emoji to'plamlari (birinchisi ustun)
EMOJI_SETS = ["Arcoemojis", "giftstgnew", "Hamster_Kombat1",
              "adaptive3_by_TgEmojiBot", "neprobiwaemiy_by_TgEmodziBot"]
EMOJI = {}
BOT_NAME = ""
BROADCAST_LOCK = threading.Lock()
BROADCAST_RUNNING = False
ADMIN_CACHE = {"ids": set(), "at": 0}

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


def strip_btn_styles(kb):
    """Agar Telegram eski serverda 'style' maydonini rad etsa, oddiy holatga qaytaradi."""
    if not isinstance(kb, dict):
        return kb
    cp = copy.deepcopy(kb)
    for key in ("keyboard", "inline_keyboard"):
        if key in cp and isinstance(cp[key], list):
            for row in cp[key]:
                for btn in row:
                    if isinstance(btn, dict):
                        btn.pop("style", None)
    return cp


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


def fb_delete(path):
    if not FB_URL.startswith("https://"):
        return False
    url = f"{FB_URL}/{path.lstrip('/')}.json"
    req = urllib.request.Request(url, method="DELETE")
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return 200 <= r.status < 300
    except Exception as e:
        print("Firebase DELETE xato:", type(e).__name__, e)
        return False


def get_admin_ids(force=False):
    now = time.time()
    if force or now - ADMIN_CACHE["at"] > 30:
        obj = fb_get("admins")
        ADMIN_CACHE["ids"] = {str(k) for k, v in obj.items() if v} if isinstance(obj, dict) else set()
        ADMIN_CACHE["at"] = now
    return ADMIN_CACHE["ids"]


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
REQUIRED = ["arco_muzzz", "arcocoin_news"]
MENU = {
    "🎮 ARCO Coin o'ynash": "play",
    "⭐ 15 Stars VIP": "vip",
    "🏆 Top 10": "top",
    "👤 Profilim": "profile",
    "👥 Do'stlarim": "ref",
    "📢 Kanal": "channel",
    "🆘 Yordam": "help",
    "📖 Qo'llanma": "guide",
    "🛡️ Admin": "admin",
}


def menu_keyboard(staff=False):
    """Rangli tugmalar (Bot API 9.4+): success=yashil, primary=ko'k, danger=qizil."""
    rows = [
        [{"text": "🎮 ARCO Coin o'ynash", "style": "success"}, {"text": "⭐ 15 Stars VIP", "style": "danger"}],
        [{"text": "🏆 Top 10", "style": "primary"}, {"text": "👤 Profilim", "style": "success"}],
        [{"text": "👥 Do'stlarim", "style": "primary"}, {"text": "📢 Kanal", "style": "primary"}],
        [{"text": "📖 Qo'llanma", "style": "primary"}, {"text": "🆘 Yordam", "style": "danger"}],
    ]
    if staff:
        rows.append([{"text": "🛡️ Admin", "style": "danger"}])
    return {"keyboard": rows, "resize_keyboard": True, "is_persistent": True}


def play_inline_keyboard():
    b = {"text": "🎮 ARCO COIN o'ynash", "web_app": {"url": WEBAPP_URL}, "style": "success"}
    if "🎄" in EMOJI:
        b["icon_custom_emoji_id"] = EMOJI["🎄"]
    return {"inline_keyboard": [[b]]}


def admin_inline_keyboard(owner_flag=False):
    rows = [
        [{"text": "📊 Statistika", "callback_data": "adm_stats", "style": "primary"}, {"text": "🏆 Top 10", "callback_data": "adm_top", "style": "success"}],
        [{"text": "🛡️ Adminlar", "callback_data": "adm_list", "style": "primary"}],
    ]
    if owner_flag:
        rows[1].insert(0, {"text": "⭐ VIP ro'yxat", "callback_data": "adm_vip", "style": "danger"})
        rows.append([{"text": "📥 CSV baza", "callback_data": "adm_db", "style": "success"}, {"text": "📢 Buyruqlar", "callback_data": "adm_bcast", "style": "danger"}])
    else:
        rows.append([{"text": "📢 Buyruqlar", "callback_data": "adm_bcast", "style": "primary"}])
    return {"inline_keyboard": rows}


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
    rows = [[{"text": "📢 @" + ch, "url": "https://t.me/" + ch, "style": "primary"}] for ch in missing]
    rows.append([{"text": "✅ Tekshirish", "callback_data": "chk", "style": "success"}])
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
        if "reply_markup" in data:
            data["reply_markup"] = strip_btn_styles(data["reply_markup"])
        if button and "inline_keyboard" in data.get("reply_markup", {}):
            data["reply_markup"]["inline_keyboard"][0][0].pop("icon_custom_emoji_id", None)
        res = api("sendMessage", data)
        if not res.get("ok"):
            print("Xabar yuborilmadi:", res.get("description"))
    return res


def send_vip_invoice(chat_id, uid, theme_id="admin_royal"):
    """Hamma (adminlar va egasi ham) uchun pulli VIP/Owner tema invoice yuboradi."""
    t = VIP_CATALOG.get(theme_id) or VIP_CATALOG["admin_royal"]
    tid = theme_id if theme_id in VIP_CATALOG else "admin_royal"
    payload = (
        f"{VIP_PAYLOAD_PREFIX}{uid}:{int(time.time())}"
        if tid == "admin_royal"
        else f"{VIP_THEME_PREFIX}{tid}:{uid}:{int(time.time())}"
    )
    res = api("sendInvoice", {
        "chat_id": chat_id,
        "title": f"👑 {t['name']} ({t['stars']} ⭐)",
        "description": f"{t['stars']} Stars paketi: {t['name']} + {fmt(t['coins'])} $ARCO + {fmt(t['pph'])}/soat + {t['tap']}/tap!",
        "payload": payload,
        "provider_token": "",
        "currency": "XTR",
        "prices": [{"label": t["name"], "amount": t["stars"]}],
    })
    if not res.get("ok"):
        print("sendInvoice xato:", res.get("description"))
        send(chat_id, f"⚠️ Avtomatik invoice ochilmadi. @{OWNER_USERNAME} ga {t['stars']} ⭐ yuborib, ID: <code>{uid}</code> va tema: <code>{tid}</code> ni bildiring.")


def create_vip_invoice_link(uid, theme_id="admin_royal"):
    t = VIP_CATALOG.get(theme_id) or VIP_CATALOG["admin_royal"]
    tid = theme_id if theme_id in VIP_CATALOG else "admin_royal"
    payload = (
        f"{VIP_PAYLOAD_PREFIX}{uid}:{int(time.time())}"
        if tid == "admin_royal"
        else f"{VIP_THEME_PREFIX}{tid}:{uid}:{int(time.time())}"
    )
    res = api("createInvoiceLink", {
        "title": f"👑 {t['name']} ({t['stars']} ⭐)",
        "description": f"{t['stars']} Stars: +{fmt(t['coins'])} $ARCO · +{fmt(t['pph'])}/soat · +{t['tap']}/tap!",
        "payload": payload,
        "provider_token": "",
        "currency": "XTR",
        "prices": [{"label": t["name"], "amount": t["stars"]}],
    })
    return res.get("result") if res.get("ok") else None


def grant_vip_firebase(uid, stars, charge_id="", theme_id="admin_royal"):
    tid = theme_id if theme_id in VIP_CATALOG else "admin_royal"
    meta = {
        "stars": int(stars),
        "themeId": tid,
        "grantedBy": "telegram_stars_bot",
        "chargeId": str(charge_id)[:80],
        "at": int(time.time() * 1000),
    }
    ok = fb_put(f"vip_themes/{uid}/{tid}", meta)
    if tid == "admin_royal":
        ok = fb_put(f"vip_grants/{uid}", meta) and ok
    return ok


# ---------- Baza & Rollar ----------
def register(user, ref=None):
    now, uid = int(time.time()), user["id"]
    name = " ".join(x for x in (user.get("first_name"), user.get("last_name")) if x)
    new = db.execute("SELECT 1 FROM users WHERE id=?", (uid,)).fetchone() is None
    if new:
        if ref == uid:
            ref = None
        db.execute("INSERT INTO users VALUES(?,?,?,?,?,?)", (uid, user.get("username"), name, now, now, ref))
    else:
        db.execute("UPDATE users SET username=?, name=?, seen=? WHERE id=?", (user.get("username"), name, now, uid))
    db.commit()
    return new


def fb_register_referral(uid, ref):
    """Referalni Firebase'ga yozadi (bir marta). Mini App shu yerdan statistikani oladi."""
    try:
        uid, ref = str(uid), str(ref)
        if uid == ref or fb_get(f"referrals/{uid}"):
            return
        up = fb_get(f"referrals/{ref}")                # sikl (A->B, B->A) bo'lmasin
        if isinstance(up, dict) and str(up.get("by")) == uid:
            return
        fb_put(f"referrals/{uid}", {"by": ref, "at": int(time.time() * 1000), "src": "bot"})
    except Exception as e:
        print("Referal yozilmadi:", e)


def ref_stats_loop():
    """Firebase 'referrals' dan 1/2-daraja do'stlar soni va 10%/5% daromadni hisoblab, ref_stats/{uid} ga yozadi."""
    first = True
    last = {}
    while True:
        try:
            if first:                                   # eski (sqlite) referallarni Firebase'ga ko'chirish
                first = False
                for uid, ref in db.execute("SELECT id, ref_by FROM users WHERE ref_by IS NOT NULL").fetchall():
                    fb_register_referral(uid, ref)
            refs = fb_get("referrals")
            by = {}
            if isinstance(refs, dict):
                for k, v in refs.items():
                    if isinstance(v, dict) and re.fullmatch(r"\d{1,20}", str(v.get("by") or "")) and re.fullmatch(r"\d{1,20}", str(k)):
                        by[str(k)] = str(v["by"])
            l1, l2 = {}, {}
            for inv, r1 in by.items():
                if r1 == inv:
                    continue
                l1.setdefault(r1, []).append(inv)
                r2 = by.get(r1)
                if r2 and r2 != inv and r2 != r1:
                    l2.setdefault(r2, []).append(inv)
            earned = {}
            for inv in by:
                v = fb_get(f"cloud_saves/{inv}/totalEarned")
                earned[inv] = min(float(v), 1e15) if isinstance(v, (int, float)) and v > 0 else 0.0
            for ref in set(l1) | set(l2):
                st = {
                    "c1": len(l1.get(ref, [])), "c2": len(l2.get(ref, [])),
                    "e1": int(sum(earned.get(i, 0) for i in l1.get(ref, [])) * 0.10),
                    "e2": int(sum(earned.get(i, 0) for i in l2.get(ref, [])) * 0.05),
                }
                if last.get(ref) != st:
                    if fb_put(f"ref_stats/{ref}", {**st, "t": int(time.time() * 1000)}):
                        last[ref] = st
        except Exception as e:
            print("Referal hisob xato:", e)
        time.sleep(45)


def is_banned(uid):
    return db.execute("SELECT 1 FROM bans WHERE user_id=?", (uid,)).fetchone() is not None


def count(sql, *args):
    return db.execute(sql, args).fetchone()[0]


def is_owner(user):
    return user["id"] == OWNER_ID or (user.get("username") or "").lower() == OWNER_USERNAME


def is_staff(user):
    return is_owner(user) or str(user["id"]) in get_admin_ids()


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
    admins = get_admin_ids(force=True)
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
        tag = "👑 <b>[OWNER]</b> " if uid == str(OWNER_ID) else ("🛡️ <b>[ADMIN]</b> " if uid in admins else "")
        lines.append(f"{m} {tag}{html.escape(name)} — <b>{fmt(bal)}</b> $ARCO <i>({fmt(taps)} tap)</i>")
    lines.append(f"\n👥 Jami o'yinchilar: <b>{len(rows)}</b>")
    send(chat_id, "\n".join(lines), button=True)


def send_profile(chat_id, user):
    uid = user["id"]
    nick = "@" + user["username"] if user.get("username") else (user.get("first_name") or "Player")
    pl = fb_get(f"players/{uid}") or {}
    vip = fb_get(f"vip_grants/{uid}")
    admins = get_admin_ids(force=True)
    bal = int(pl.get("bal") or 0) if isinstance(pl, dict) else 0
    taps = int(pl.get("taps") or 0) if isinstance(pl, dict) else 0
    pt = int(pl.get("pt") or 0) if isinstance(pl, dict) else 0
    has_vip = isinstance(vip, dict) and int(vip.get("stars") or 0) >= VIP_STARS_PRICE
    one = count("SELECT COUNT(*) FROM users WHERE ref_by=?", uid)
    two = count("SELECT COUNT(*) FROM users WHERE ref_by IN (SELECT id FROM users WHERE ref_by=?)", uid)
    tag = "👑 <b>[OWNER]</b> " if uid == OWNER_ID else ("🛡️ <b>[ADMIN]</b> " if str(uid) in admins else "")
    send(
        chat_id,
        "👤 <b>SIZNING PROFILINGIZ</b>\n\n"
        f"• Nick: {tag}{html.escape(nick)}\n"
        f"• Telegram ID: <code>{uid}</code>\n"
        f"• Daraja: <b>{get_rank(bal)}</b>\n"
        f"• Balans: <b>{fmt(bal)} $ARCO</b>\n"
        f"• Taplar: <b>{fmt(taps)}</b>\n"
        f"• O'ynagan vaqt: <b>{fmt_time(pt)}</b>\n"
        f"• Imperial Admin VIP: <b>{'✅ Faol' if has_vip else '❌ Olinmagan (15 ⭐)'}</b>\n"
        f"• Do'stlar: <b>{one}</b> (1-LV) / <b>{two}</b> (2-LV)",
        button=True,
    )


def send_admin_list(chat_id):
    admins = sorted(get_admin_ids(force=True))
    lines = ["🛡️ <b>ARCO COIN ADMINLARI</b>\n", f"👑 <b>[OWNER]</b> @{OWNER_USERNAME} (<code>{OWNER_ID}</code>)"]
    if admins:
        for aid in admins:
            row = db.execute("SELECT username, name FROM users WHERE id=?", (int(aid),)).fetchone() if aid.isdigit() else None
            lbl = ("@" + row[0] if row and row[0] else (row[1] if row and row[1] else "Admin"))
            lines.append(f"• 🛡️ {html.escape(lbl)} — <code>{html.escape(aid)}</code>")
    else:
        lines.append("\n<i>Hozircha tayinlangan adminlar yo'q.</i>")
    lines.append("\n<i>Admin berish:</i> <code>/addadmin ID</code>\n<i>Admin olish:</i> <code>/deladmin ID</code>")
    send(chat_id, "\n".join(lines))


def send_owner_stats(chat_id, user):
    day = int(time.time()) - 86400
    nick = "@" + user["username"] if user.get("username") else user.get("first_name", "")
    vip_cnt = count("SELECT COUNT(*) FROM vip_orders")
    ban_cnt = count("SELECT COUNT(*) FROM bans")
    fb_players = fb_get("players")
    fb_cnt = len(fb_players) if isinstance(fb_players, dict) else 0
    adm_cnt = len(get_admin_ids(force=True))
    send(
        chat_id,
        "📊 <b>ADMIN / OWNER STATISTIKASI</b>\n\n"
        f"👤 Siz: {html.escape(nick)} (<code>{user['id']}</code>)\n\n"
        f"👥 Bot foydalanuvchilari: <b>{count('SELECT COUNT(*) FROM users')}</b>\n"
        f"🎮 O'yindagi o'yinchilar (Firebase): <b>{fb_cnt}</b>\n"
        f"🛡️ Adminlar: <b>{adm_cnt}</b>\n"
        f"✨ 24 soatda yangi: <b>{count('SELECT COUNT(*) FROM users WHERE joined>?', day)}</b>\n"
        f"🔥 24 soatda faol: <b>{count('SELECT COUNT(*) FROM users WHERE seen>?', day)}</b>\n"
        f"🔗 Taklif bilan kelgan: <b>{count('SELECT COUNT(*) FROM users WHERE ref_by IS NOT NULL')}</b>\n"
        f"⭐ 15 Stars VIP olganlar: <b>{vip_cnt}</b>\n"
        f"🚫 Bloklanganlar: <b>{ban_cnt}</b>",
        keyboard=admin_inline_keyboard(is_owner(user)),
    )


def send_vip_list(chat_id):
    grants = fb_get("vip_grants") or {}
    themes = fb_get("vip_themes") or {}
    lines = ["⭐ <b>VIP & OWNER TEMALAR RO'YXATI (12 ta)</b>\n"]
    seen = 0
    if isinstance(grants, dict):
        for uid, v in list(grants.items())[:20]:
            if isinstance(v, dict):
                seen += 1
                lines.append(f"• ID <code>{html.escape(str(uid))}</code> — Imperial Admin ({int(v.get('stars') or 15)} ⭐)")
    if isinstance(themes, dict):
        for uid, mp in list(themes.items())[:30]:
            if not isinstance(mp, dict):
                continue
            for tid, v in mp.items():
                if tid == "admin_royal" and isinstance(grants, dict) and str(uid) in grants:
                    continue
                if isinstance(v, dict):
                    seen += 1
                    t = VIP_CATALOG.get(tid, {"name": tid, "stars": v.get("stars") or 0})
                    lines.append(f"• ID <code>{html.escape(str(uid))}</code> — {html.escape(str(t['name']))} ({int(v.get('stars') or 0)} ⭐)")
    if not seen:
        return send(chat_id, "⭐ Hozircha VIP olganlar yo'q.")
    lines.append("\n<i>Berish:</i> <code>/givevip ID [tema_id]</code>\n<i>Olish:</i> <code>/delvip ID [tema_id]</code>")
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
def welcome(chat, user=None):
    send(chat, "🎄 <b>ARCO COIN</b> ga xush kelibsiz!\n🪙 Tangani bosing, 🚀 kartalarni oling, 🎁 mukofotlarni yig'ing.", button=True)
    send(chat, "👇 Pastdagi menyudan foydalaning", keyboard=menu_keyboard(is_staff(user) if user else False))


def _parse_vip_payload(payload):
    if payload.startswith(VIP_PAYLOAD_PREFIX):
        return "admin_royal", VIP_CATALOG["admin_royal"]["stars"]
    if payload.startswith(VIP_THEME_PREFIX):
        rest = payload[len(VIP_THEME_PREFIX):]
        tid = rest.split(":", 1)[0]
        if tid in VIP_CATALOG:
            return tid, VIP_CATALOG[tid]["stars"]
    return None, 0


def handle_pre_checkout(pq):
    payload = pq.get("invoice_payload") or ""
    tid, req_stars = _parse_vip_payload(payload)
    ok = (
        tid is not None
        and pq.get("currency") == "XTR"
        and int(pq.get("total_amount") or 0) >= req_stars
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
    tid, req_stars = _parse_vip_payload(payload)
    if tid is None or sp.get("currency") != "XTR" or stars < req_stars:
        return
    t = VIP_CATALOG[tid]
    uid = user["id"]
    if db.execute("SELECT 1 FROM vip_orders WHERE charge_id=?", (charge_id,)).fetchone():
        return
    db.execute("INSERT INTO vip_orders VALUES(?,?,?,?)", (charge_id, uid, stars, int(time.time())))
    db.commit()
    ok = grant_vip_firebase(uid, stars, charge_id, tid)
    if ok:
        send(
            chat_id,
            f"🎉 <b>To'lov tasdiqlandi!</b>\n👑 <b>{html.escape(t['name'])} + {fmt(t['coins'])} $ARCO + {fmt(t['pph'])}/soat + {t['tap']}/tap</b> akkauntingizga qo'shildi!\n\nO'yinni oching — mukofot avtomatik tushadi 👇",
            button=True,
        )
    else:
        send(chat_id, f"✅ {stars} ⭐ to'lov olindi! Bazaga yozishda xato bo'ldi, @{OWNER_USERNAME} ga ID <code>{uid}</code> va tema <code>{tid}</code> ni yuboring.")
    if OWNER_ID:
        nick = "@" + user["username"] if user.get("username") else html.escape(user.get("first_name") or "")
        send(OWNER_ID, f"⭐ <b>YANGI VIP: {html.escape(t['name'])}!</b>\n👤 {nick} (ID: <code>{uid}</code>)\n💰 {stars} XTR · Firebase: {'✅' if ok else '❌'}")


def handle_callback(cb):
    user, data = cb["from"], cb.get("data")
    chat = cb["message"]["chat"]["id"] if cb.get("message") else user["id"]
    if data == "chk":
        missing = [] if is_staff(user) else missing_channels(user["id"])
        if missing:
            api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "Hali hamma kanalga obuna bo'lmadingiz", "show_alert": True})
            return
        api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "✅ Rahmat!"})
        return welcome(chat, user)
    if data and data.startswith("adm_"):
        if not is_staff(user):
            return api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "Ruxsat yo'q", "show_alert": True})
        api("answerCallbackQuery", {"callback_query_id": cb["id"]})
        if data == "adm_stats":
            return send_owner_stats(chat, user)
        if data == "adm_top":
            return send_top10(chat)
        if data == "adm_vip":
            if not is_owner(user):
                return send(chat, "❌ VIP bo'limi faqat Owner uchun!")
            return send_vip_list(chat)
        if data == "adm_list":
            return send_admin_list(chat)
        if data == "adm_db":
            if not is_owner(user):
                return send(chat, "❌ Faqat Owner uchun!")
            if not send_db(chat).get("ok"):
                send(chat, "❌ Bazani yuborib bo'lmadi")
            return
        if data == "adm_bcast":
            if is_owner(user):
                return send(
                    chat,
                    "👑 <b>Owner buyruqlari:</b>\n\n"
                    "• <code>/addadmin ID</code> — admin berish\n"
                    "• <code>/deladmin ID</code> — admin olish\n"
                    "• <code>/admins</code> — adminlar ro'yxati\n"
                    "• <code>/givevip ID</code> — 15 ⭐ VIP berish\n"
                    "• <code>/delvip ID</code> — VIPni bekor qilish\n"
                    "• <code>/find @user_yoki_ID</code> — o'yinchini qidirish\n"
                    "• <code>/send Xabar</code> — rassilka\n"
                    "• <code>/ban ID</code> / <code>/unban ID</code>\n"
                    "• <code>/stats</code> · <code>/db</code> · <code>/admin</code>",
                )
            return send(
                chat,
                "🛡️ <b>Admin buyruqlari (Tartib nazorati):</b>\n\n"
                "• <code>/find @user_yoki_ID</code> — o'yinchini qidirish\n"
                "• <code>/ban ID</code> — qoidabuzarni bloklash\n"
                "• <code>/unban ID</code> — blokdan chiqarish\n"
                "• <code>/top</code> · <code>/stats</code> · <code>/admins</code>\n"
                "<i>VIP va balans faqat Owner vakolatida.</i>",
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
    if not is_staff(user) and is_banned(user["id"]):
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
    if new and ref:
        threading.Thread(target=fb_register_referral, args=(user["id"], ref), daemon=True).start()
    if not is_staff(user):
        missing = missing_channels(user["id"])
        if missing:
            if new:
                row = db.execute("SELECT ref_by FROM users WHERE id=?", (user["id"],)).fetchone()
                if row and row[0]:
                    send(row[0], f"👥 Yangi do'stingiz qo'shildi: <b>{html.escape(user.get('first_name') or '')}</b> 🎉")
            return ask_subscribe(chat, missing)

    if cmd == "start":
        welcome(chat, user)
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
        fs = fb_get(f"ref_stats/{user['id']}")
        if isinstance(fs, dict):
            one, two = int(fs.get("c1") or 0), int(fs.get("c2") or 0)
            e1, e2 = int(fs.get("e1") or 0), int(fs.get("e2") or 0)
        else:
            one = count("SELECT COUNT(*) FROM users WHERE ref_by=?", user["id"])
            two = count("SELECT COUNT(*) FROM users WHERE ref_by IN (SELECT id FROM users WHERE ref_by=?)", user["id"])
            e1 = e2 = 0
        send(chat, f"👥 1-daraja do'stlar: <b>{one}</b> · {fmt(e1)} $ARCO (10%)\n👥 2-daraja do'stlar: <b>{two}</b> · {fmt(e2)} $ARCO (5%)\n🔗 https://t.me/{BOT_NAME}?start=ref_{user['id']}")
    # ---------- Admin & Owner buyruqlari ----------
    elif cmd in ("admin", "panel") and is_staff(user):
        title = "👑 <b>OWNER & ADMIN PANEL</b>" if is_owner(user) else "🛡️ <b>ADMIN PANEL</b>"
        send(chat, f"{title}\nKerakli bo'limni tanlang:", keyboard=admin_inline_keyboard(is_owner(user)))
    elif cmd in ("stats", "stat") and is_staff(user):
        send_owner_stats(chat, user)
    elif cmd == "admins" and is_staff(user):
        send_admin_list(chat)
    elif cmd == "givevip" and is_owner(user):
        if len(parts) < 2 or not re.fullmatch(r"\d{3,20}", parts[1]):
            return send(chat, "ℹ️ Ishlatish: <code>/givevip ID [tema_id]</code>\nMisol: <code>/givevip 8455798841 owner_supreme</code>")
        tid_user = int(parts[1])
        theme_id = parts[2].lower() if len(parts) > 2 else "admin_royal"
        if theme_id not in VIP_CATALOG:
            return send(chat, "❌ Tema topilmadi. Mavjud: " + ", ".join(f"<code>{k}</code>" for k in VIP_CATALOG))
        t = VIP_CATALOG[theme_id]
        fb_delete(f"revoked_vip_themes/{tid_user}/{theme_id}")
        if theme_id == "admin_royal":
            fb_delete(f"revoked_vip/{tid_user}")
        ok = grant_vip_firebase(tid_user, t["stars"], f"owner_{user['id']}_{int(time.time())}", theme_id)
        send(chat, f"{'✅' if ok else '❌'} ID <code>{tid_user}</code> ga <b>{t['name']}</b> ({t['stars']}⭐) {'berildi!' if ok else 'yozishda xatolik!'}")
    elif cmd == "delvip" and is_owner(user):
        if len(parts) < 2 or not re.fullmatch(r"\d{3,20}", parts[1]):
            return send(chat, "ℹ️ Ishlatish: <code>/delvip ID [tema_id]</code>")
        tid_user = str(parts[1])
        theme_id = parts[2].lower() if len(parts) > 2 else "admin_royal"
        if theme_id not in VIP_CATALOG:
            return send(chat, "❌ Tema topilmadi. Mavjud: " + ", ".join(f"<code>{k}</code>" for k in VIP_CATALOG))
        t = VIP_CATALOG[theme_id]
        now_ms = int(time.time() * 1000)
        fb_delete(f"vip_themes/{tid_user}/{theme_id}")
        ok = fb_put(f"revoked_vip_themes/{tid_user}/{theme_id}", {"at": now_ms, "by": str(user["id"])})
        if theme_id == "admin_royal":
            fb_delete(f"vip_grants/{tid_user}")
            ok = fb_put(f"revoked_vip/{tid_user}", {"at": now_ms, "by": str(user["id"])}) and ok
        cs = fb_get(f"cloud_saves/{tid_user}")
        owned_in_cs = False
        if isinstance(cs, dict):
            if theme_id == "admin_royal" and (cs.get("adminOwned") or cs.get("adminPackClaimed")):
                owned_in_cs = True
                cs.update({"adminOwned": False, "adminPackClaimed": False})
            elif theme_id != "admin_royal" and isinstance(cs.get("vipOwned"), dict) and cs["vipOwned"].get(theme_id):
                owned_in_cs = True
                cs["vipOwned"].pop(theme_id, None)
                if isinstance(cs.get("vipClaimed"), dict):
                    cs["vipClaimed"].pop(theme_id, None)
        if owned_in_cs:
            new_bal = max(0, int(cs.get("balance") or 0) - t["coins"])
            new_earn = max(0, int(cs.get("totalEarned") or 0) - t["coins"])
            new_hr = max(0, int(cs.get("hourBonus") or 0) - t["pph"])
            cs.update({"balance": new_bal, "totalEarned": new_earn, "hourBonus": new_hr, "updatedAt": now_ms})
            fb_put(f"cloud_saves/{tid_user}", cs)
            pl = fb_get(f"players/{tid_user}")
            if isinstance(pl, dict):
                pl.update({"bal": new_bal, "t": now_ms})
                fb_put(f"players/{tid_user}", pl)
        send(chat, f"{'✅' if ok else '❌'} ID <code>{tid_user}</code> dan <b>{t['name']}</b> olib tashlandi!")
    elif cmd == "find" and is_staff(user):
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
        role = "👑 OWNER" if uid == OWNER_ID else ("🛡️ ADMIN" if str(uid) in get_admin_ids() else "O'yinchi")
        banned = "🚫 Bloklangan" if is_banned(uid) else "✅ Faol"
        send(chat, f"🔍 <b>QIDIRUV NATIJASI</b>\n• ID: <code>{uid}</code>\n• Nick: @{html.escape(row[1] or '-')}\n• Rol: <b>{role}</b>\n• Ism: {html.escape(row[2] or '-')}\n• Balans: <b>{fmt(bal)} $ARCO</b> ({fmt(taps)} tap)\n• Holat: {banned}")
    elif cmd == "ban" and is_staff(user):
        if len(parts) < 2 or not re.fullmatch(r"\d{3,20}", parts[1]):
            return send(chat, "ℹ️ Ishlatish: <code>/ban 123456789</code>")
        tid = int(parts[1])
        if tid == OWNER_ID:
            return send(chat, "❌ Egasini bloklab bo'lmaydi.")
        if str(tid) in get_admin_ids() and not is_owner(user):
            return send(chat, "❌ Adminni bloklab bo'lmaydi.")
        db.execute("REPLACE INTO bans VALUES(?,?)", (tid, int(time.time())))
        db.commit()
        fb_put(f"banned/{tid}", {"by": str(user["id"]), "at": int(time.time() * 1000)})
        send(chat, f"🚫 ID <code>{tid}</code> bloklandi (bot va o'yinda).")
    elif cmd == "unban" and is_staff(user):
        if len(parts) < 2 or not re.fullmatch(r"\d{3,20}", parts[1]):
            return send(chat, "ℹ️ Ishlatish: <code>/unban 123456789</code>")
        tid = int(parts[1])
        db.execute("DELETE FROM bans WHERE user_id=?", (tid,))
        db.commit()
        fb_delete(f"banned/{tid}")
        send(chat, f"✅ ID <code>{tid}</code> blokdan chiqarildi.")
    # ---------- Faqat OWNER buyruqlari ----------
    elif cmd == "addadmin" and is_owner(user):
        if len(parts) < 2 or not re.fullmatch(r"\d{3,20}", parts[1]):
            return send(chat, "ℹ️ Ishlatish: <code>/addadmin 8455798841</code>")
        tid = parts[1]
        if tid == str(OWNER_ID):
            return send(chat, "👑 Siz allaqachon asosiy Ownersiz.")
        ok = fb_put(f"admins/{tid}", {"by": str(user["id"]), "at": int(time.time() * 1000)})
        if ok:
            ADMIN_CACHE["ids"].add(tid)
            send(chat, f"🛡️ ID <code>{tid}</code> ga <b>ADMIN</b> huquqi berildi! (Tartib nazorati uchun)")
            send(int(tid), "🛡️ Sizga <b>ARCO COIN Admin</b> (tartib nazorati) huquqi berildi. /start bosing!", keyboard=menu_keyboard(staff=True))
        else:
            send(chat, "❌ Firebase ga yozishda xato!")
    elif cmd == "deladmin" and is_owner(user):
        if len(parts) < 2 or not re.fullmatch(r"\d{3,20}", parts[1]):
            return send(chat, "ℹ️ Ishlatish: <code>/deladmin 8455798841</code>")
        tid = parts[1]
        ok = fb_delete(f"admins/{tid}")
        if ok:
            ADMIN_CACHE["ids"].discard(tid)
            send(chat, f"✅ ID <code>{tid}</code> dan ADMIN huquqi olindi.")
        else:
            send(chat, "❌ Firebase dan o'chirishda xato!")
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


# ---------- HTTP Server (Render health + Stars invoice API) ----------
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
        self.wfile.write(b"ARCO COIN bot v3 ishlayapti")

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
            theme_id = str(body.get("themeId") or body.get("item") or "admin_royal")
            if theme_id not in VIP_CATALOG:
                theme_id = "admin_royal"
            if not re.fullmatch(r"\d{3,20}", uid):
                raise ValueError("Invalid userId")
            inv = create_vip_invoice_link(int(uid), theme_id)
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


def firebase_sync_loop():
    """Owner o'yin ichidan yuborgan bot xabarlari, kanallar va banlarni sinxronlaydi."""
    base_req = ["arco_muzzz", "arcocoin_news"]
    while True:
        try:
            # 1) Dinamik kanallar (config/channels)
            chs = fb_get("config/channels")
            dyn = list(base_req)
            if isinstance(chs, dict):
                for v in chs.values():
                    if isinstance(v, dict):
                        uname = re.sub(r"[^a-zA-Z0-9_]", "", str(v.get("username") or "").lstrip("@"))
                        if uname and uname.lower() not in [x.lower() for x in dyn]:
                            dyn.append(uname)
            REQUIRED[:] = dyn

            # 2) Ban ro'yxati sinxroni
            bobj = fb_get("banned")
            if isinstance(bobj, dict):
                for k, v in bobj.items():
                    if v and re.fullmatch(r"\d{3,20}", str(k)) and int(k) != OWNER_ID:
                        db.execute("REPLACE INTO bans VALUES(?,?)", (int(k), int(time.time())))
                db.commit()

            # 3) O'yindan yuborilgan bot rassilkasi (bot_broadcasts)
            bq = fb_get("bot_broadcasts")
            if isinstance(bq, dict):
                for key, item in bq.items():
                    if not isinstance(item, dict) or item.get("status") != "pending":
                        continue
                    if str(item.get("by") or "") != str(OWNER_ID):
                        fb_put(f"bot_broadcasts/{key}", {"status": "rejected", "at": int(time.time() * 1000)})
                        continue
                    msg_txt = str(item.get("text") or "").strip()
                    if not msg_txt:
                        fb_delete(f"bot_broadcasts/{key}")
                        continue
                    fb_put(f"bot_broadcasts/{key}", {**item, "status": "sending"})
                    uids = [r[0] for r in db.execute("SELECT id FROM users").fetchall()]
                    ok_c = fail_c = 0
                    safe_txt = html.escape(msg_txt)
                    for uid in uids:
                        if is_banned(uid):
                            continue
                        r = api("sendMessage", {"chat_id": uid, "text": f"👑 <b>ARCO COIN E'LON:</b>\n\n{safe_txt}", "parse_mode": "HTML"})
                        if r.get("ok"):
                            ok_c += 1
                        else:
                            fail_c += 1
                        time.sleep(0.04)
                    fb_put(f"bot_broadcasts/{key}", {**item, "status": "sent", "sent": ok_c, "failed": fail_c, "doneAt": int(time.time() * 1000)})
                    if OWNER_ID:
                        send(OWNER_ID, f"📣 <b>O'yindan yuborilgan rassilka tugadi!</b>\n✅ Yuborildi: <b>{ok_c}</b> · ❌ Xato: <b>{fail_c}</b>")
        except Exception as e:
            print("FB sync xato:", e)
        time.sleep(12)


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
            {"command": "admin", "description": "Admin / Owner panel"},
            {"command": "ref", "description": "Taklif havolasi"},
            {"command": "channel", "description": "Rasmiy kanallar"},
            {"command": "help", "description": "Yordam"},
        ]
    })
    load_emoji()
    threading.Thread(target=firebase_sync_loop, daemon=True).start()
    threading.Thread(target=ref_stats_loop, daemon=True).start()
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

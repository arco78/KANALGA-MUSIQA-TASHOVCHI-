"""ARCO COIN boti v3. Qo'shimcha kutubxona kerak emas (faqat Python 3.8+).
Render: Start command -> python bot.py ; Environment -> BOT_TOKEN
"""
import copy, csv, html, io, json, os, random, re, sqlite3, threading, time, urllib.error, urllib.request, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOKEN = os.environ.get("BOT_TOKEN", "")
BASE_WEBAPP_URL = os.environ.get("WEBAPP_URL", "https://arco78.github.io/KANALGA-MUSIQA-TASHOVCHI-/").strip()
if not BASE_WEBAPP_URL.endswith("/") and "?" not in BASE_WEBAPP_URL:
    BASE_WEBAPP_URL += "/"
WEBAPP_VER = f"28-{int(time.time())}"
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
    "owner_supreme":       {"name": "Owner Supreme",    "stars": 220,  "coins": 2500000000,  "pph": 25000000,  "tap": 250},
    "vip_celestial_throne":{"name": "Celestial Throne", "stars": 250,  "coins": 3000000000,  "pph": 30000000,  "tap": 300},
    "vip_phoenix_nova":    {"name": "Phoenix Nova",     "stars": 290,  "coins": 3500000000,  "pph": 35000000,  "tap": 350},
    "vip_quantum_prism":   {"name": "Quantum Prism",    "stars": 340,  "coins": 4200000000,  "pph": 42000000,  "tap": 420},
    "vip_void_emperor":    {"name": "Void Emperor",     "stars": 400,  "coins": 5000000000,  "pph": 50000000,  "tap": 500},
    "vip_golden_seraph":   {"name": "Golden Seraph",    "stars": 470,  "coins": 6000000000,  "pph": 60000000,  "tap": 600},
    "vip_chrono_infinity": {"name": "Chrono Infinity",  "stars": 550,  "coins": 7500000000,  "pph": 75000000,  "tap": 750},
    "vip_aurora_eclipse":  {"name": "Aurora Eclipse",   "stars": 650,  "coins": 9000000000,  "pph": 90000000,  "tap": 900},
    "vip_crimson_dragon":  {"name": "Crimson Dragon",   "stars": 780,  "coins": 11000000000, "pph": 110000000, "tap": 1100},
    "vip_astral_glacier":  {"name": "Astral Glacier",   "stars": 920,  "coins": 14000000000, "pph": 140000000, "tap": 1400},
    "vip_omega_sovereign": {"name": "Omega Sovereign",  "stars": 1100, "coins": 20000000000, "pph": 200000000, "tap": 2000},
    "dragon_inferno":      {"name": "Inferno Dragon",   "stars": 2000, "coins": 50000000000, "pph": 500000000, "tap": 5000},
    "titan_galaktika":     {"name": "Titan Galaktika",  "stars": 5000, "coins": 150000000000, "pph": 1500000000, "tap": 15000},
    "sovereign_absolute_10k": {"name": "Absolute Sovereign 10K", "stars": 10000, "coins": 500000000000, "pph": 5000000000, "tap": 50000},
    # 💳 LIVE ARCO CARD TEMALARI (Telegram Stars)
    "card_matrix_live":    {"name": "💳 Cyber Matrix Card",   "stars": 80,  "coins": 50000000,   "pph": 500000,   "tap": 15},
    "card_aurora_live":    {"name": "💳 Aurora Silk Card",    "stars": 95,  "coins": 75000000,   "pph": 750000,   "tap": 20},
    "card_thunder_live":   {"name": "💳 Zeus Lightning Card", "stars": 120, "coins": 120000000,  "pph": 1200000,  "tap": 30},
    "card_dragon_live":    {"name": "💳 Inferno Dragon Card", "stars": 150, "coins": 200000000,  "pph": 2000000,  "tap": 45},
    "card_holo_prism":     {"name": "💳 Holo Prism Card",     "stars": 180, "coins": 300000000,  "pph": 3000000,  "tap": 60},
    "card_gold_sovereign": {"name": "💳 Imperial Gold Card",  "stars": 250, "coins": 500000000,  "pph": 5000000,  "tap": 90},
}

# Premium emoji to'plamlari (birinchisi ustun)
EMOJI_SETS = ["Arcoemojis", "giftstgnew", "Hamster_Kombat1",
              "adaptive3_by_TgEmojiBot", "neprobiwaemiy_by_TgEmodziBot"]
EMOJI = {}
BOT_NAME = ""
BROADCAST_LOCK = threading.Lock()
BROADCAST_RUNNING = False
WHEEL_LOCK = threading.Lock()
_SYS_RNG = random.SystemRandom()
ADMIN_CACHE = {"ids": set(), "at": 0}
OWNER_STATE = {}
ADMIN_BONUS_CD = {}
DL_CACHE = {"data": None, "at": 0}
GH_RELEASES_URL = "https://github.com/arco78/KANALGA-MUSIQA-TASHOVCHI-/releases/latest"
DOWNLOAD_PAGE_URL = "https://arco78.github.io/KANALGA-MUSIQA-TASHOVCHI-/download.html"
DEFAULT_APK_URL = f"{GH_RELEASES_URL}/download/arco-coin.apk"
DEFAULT_IPA_URL = f"{GH_RELEASES_URL}/download/arco-coin.ipa"
DEFAULT_EXE_URL = f"{GH_RELEASES_URL}/download/arco-coin.exe"

db = sqlite3.connect(DB_PATH, check_same_thread=False)
db.execute("""CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY, username TEXT, name TEXT,
    joined INTEGER, seen INTEGER, ref_by INTEGER)""")
db.execute("CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY, v TEXT)")
db.execute("""CREATE TABLE IF NOT EXISTS vip_orders(
    charge_id TEXT PRIMARY KEY, user_id INTEGER, stars INTEGER, created INTEGER)""")
db.execute("""CREATE TABLE IF NOT EXISTS bans(
    user_id INTEGER PRIMARY KEY, created INTEGER)""")
db.execute("""CREATE TABLE IF NOT EXISTS mutes(
    user_id INTEGER PRIMARY KEY, until INTEGER, created INTEGER)""")
db.execute("""CREATE TABLE IF NOT EXISTS ref_events(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    inviter_id INTEGER, inviter_nick TEXT,
    invitee_id INTEGER, invitee_nick TEXT, invitee_name TEXT,
    status TEXT, created INTEGER)""")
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


CHANNEL = "arco_news"
REQUIRED = ["arco_news", "arcocoin_news", "arcocoin_chat"]
MENU = {
    "🎮 ARCO Coin o'ynash": "play",
    "⭐ VIP Do'kon": "vip",
    "⭐ 15 Stars VIP": "vip",
    "🏆 Top 10": "top",
    "🎉 Konkurs": "konkurs",
    "👤 Profilim": "profile",
    "👥 Do'stlarim": "ref",
    "📥 APK / Yuklab olish": "download",
    "🐉 Inferno Dragon": "dragon",
    "📢 Kanal": "channel",
    "🆘 Yordam": "help",
    "📖 Qo'llanma": "guide",
    "🛡️ Admin": "admin",
    "👑 Owner": "owner",
    "📊 Statistika": "stat",
    "📣 Xabar": "xabar",
}


def menu_keyboard(staff=False, owner_flag=False):
    """Rangli tugmalar (Bot API 9.4+): success=yashil, primary=ko'k, danger=qizil."""
    rows = [
        [{"text": "🎮 ARCO Coin o'ynash", "style": "success"}, {"text": "⭐ VIP Do'kon", "style": "danger"}],
        [{"text": "🏆 Top 10", "style": "primary"}, {"text": "🎉 Konkurs", "style": "success"}],
        [{"text": "👤 Profilim", "style": "success"}, {"text": "👥 Do'stlarim", "style": "primary"}],
        [{"text": "📥 APK / Yuklab olish", "style": "success"}, {"text": "🐉 Inferno Dragon", "style": "danger"}],
        [{"text": "📢 Kanal", "style": "primary"}, {"text": "📖 Qo'llanma", "style": "primary"}],
        [{"text": "🆘 Yordam", "style": "danger"}],
    ]
    if owner_flag:
        rows[-1].append({"text": "👑 Owner", "style": "danger"})
        rows.append([{"text": "📊 Statistika", "style": "primary"}, {"text": "📣 Xabar", "style": "danger"}])
    elif staff:
        rows[-1].append({"text": "🛡️ Admin", "style": "danger"})
    return {"keyboard": rows, "resize_keyboard": True, "is_persistent": True}


def play_inline_keyboard():
    b = {"text": "🎮 ARCO COIN o'ynash", "web_app": {"url": WEBAPP_URL}, "style": "success"}
    if "🎄" in EMOJI:
        b["icon_custom_emoji_id"] = EMOJI["🎄"]
    return {"inline_keyboard": [[b]]}


def get_download_links():
    """Live app_version.json (60s kesh) + GitHub releases zaxira havolalar."""
    now = time.time()
    if DL_CACHE["data"] and now - DL_CACHE["at"] < 60:
        return DL_CACHE["data"]
    info = {
        "ver": "2.9",
        "build": 53,
        "notes": "🎄 Yangi Yil v2.9: 15 sekundli Katta Baraban (random g'olib), Inferno Dragon (2,000 ⭐), tuzatilgan iOS IPA va iOS 27 Liquid Glass!",
        "apk": DEFAULT_APK_URL,
        "ipa": DEFAULT_IPA_URL,
        "exe": DEFAULT_EXE_URL,
        "page": DOWNLOAD_PAGE_URL,
        "releases": GH_RELEASES_URL,
    }
    try:
        cfg = fb_get("config/app_version")
        if isinstance(cfg, dict):
            if cfg.get("ver"):
                info["build"] = int(cfg["ver"])
            if cfg.get("displayVer"):
                info["ver"] = str(cfg["displayVer"])
            if cfg.get("notes"):
                info["notes"] = str(cfg["notes"])[:280]
            if str(cfg.get("apkUrl") or "").startswith("https://"):
                info["apk"] = str(cfg["apkUrl"])
            if str(cfg.get("ipaUrl") or "").startswith("https://"):
                info["ipa"] = str(cfg["ipaUrl"])
            if str(cfg.get("exeUrl") or "").startswith("https://"):
                info["exe"] = str(cfg["exeUrl"])
    except Exception:
        pass
    DL_CACHE["data"] = info
    DL_CACHE["at"] = now
    return info


def group_play_keyboard():
    """Guruh/superguruh uchun Telegram API ruxsat beradigan URL tugmalar (web_app guruhda ishlamaydi!)."""
    bot_u = BOT_NAME or "musiqatashabot"
    dl = get_download_links()
    return {
        "inline_keyboard": [
            [{"text": "🎮 ARCO COIN o'ynash", "url": f"https://t.me/{bot_u}?startapp=play", "style": "success"}],
            [
                {"text": "📥 Android APK", "url": dl["apk"], "style": "primary"},
                {"text": "🍎 iOS IPA", "url": dl["ipa"], "style": "primary"},
            ],
            [
                {"text": "💻 Windows EXE", "url": dl["exe"]},
                {"text": "🌐 Yuklab olish sahifasi", "url": dl["page"]},
            ],
        ]
    }


def download_keyboard(is_group=False):
    bot_u = BOT_NAME or "musiqatashabot"
    dl = get_download_links()
    play_btn = (
        {"text": "🎮 ARCO COIN o'ynash", "url": f"https://t.me/{bot_u}?startapp=play", "style": "success"}
        if is_group
        else {"text": "🎮 ARCO COIN o'ynash", "web_app": {"url": WEBAPP_URL}, "style": "success"}
    )
    return {
        "inline_keyboard": [
            [{"text": "🤖 Android APK yuklab olish", "url": dl["apk"], "style": "success"}],
            [{"text": "🍎 iPhone IPA yuklab olish", "url": dl["ipa"], "style": "primary"}],
            [{"text": "💻 Windows EXE yuklab olish", "url": dl["exe"], "style": "primary"}],
            [{"text": "🌐 Barcha versiyalar (Web)", "url": dl["page"]}, {"text": "📦 GitHub Releases", "url": dl["releases"]}],
            [play_btn],
        ]
    }


def admin_inline_keyboard(owner_flag=False):
    rows = [
        [{"text": "📊 Statistika", "callback_data": "adm_stats", "style": "primary"}, {"text": "🏆 Top 10", "callback_data": "adm_top", "style": "success"}],
        [{"text": "🎉 Konkurs Top", "callback_data": "adm_konkurs", "style": "success"}, {"text": "🔗 Ref Jurnali", "callback_data": "adm_reflog", "style": "primary"}],
        [{"text": "🛡️ Klanlar", "callback_data": "adm_klan", "style": "primary"}, {"text": "🛡️ Adminlar", "callback_data": "adm_list", "style": "primary"}],
    ]
    if owner_flag:
        rows[2].insert(0, {"text": "⭐ VIP ro'yxat", "callback_data": "adm_vip", "style": "danger"})
        rows.append([{"text": "📣 Xabar yuborish", "callback_data": "adm_ask_xabar", "style": "danger"}, {"text": "🎉 Konkurs e'lon", "callback_data": "adm_ask_konkurs", "style": "success"}])
        rows.append([{"text": "📥 CSV baza", "callback_data": "adm_db", "style": "success"}, {"text": "📋 Buyruqlar", "callback_data": "adm_bcast", "style": "primary"}])
    else:
        rows.append([{"text": "📋 Buyruqlar", "callback_data": "adm_bcast", "style": "primary"}])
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
        try:
            is_grp_chat = int(chat_id) < 0
        except Exception:
            is_grp_chat = False
        data["reply_markup"] = group_play_keyboard() if is_grp_chat else play_inline_keyboard()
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


def _resolve_vip_theme(token):
    tok = str(token or "").strip().lower()
    if tok in VIP_CATALOG:
        return tok
    if tok.isdigit():
        st = int(tok)
        for tid, t in VIP_CATALOG.items():
            if int(t["stars"]) == st:
                return tid
    return None


def send_vip_shop(chat_id):
    """Barcha VIP va Mythic temalarni narxi va bonuslari bilan ko'rsatadi."""
    cnt = len(VIP_CATALOG)
    try:
        is_grp = int(chat_id) < 0
    except Exception:
        is_grp = False
    lines = [f"⭐ <b>ARCO COIN — VIP & MYTHIC TEMALAR DO'KONI ({cnt} ta)</b>\n", "Kerakli temani tanlang — to'lov (Telegram Stars) bot orqali avtomatik tasdiqlanadi:\n"]
    rows = []
    pair = []
    bot_u = BOT_NAME or "musiqatashabot"
    for tid, t in VIP_CATALOG.items():
        prefix = "👑 " if tid == "sovereign_absolute_10k" else ("🌌 " if tid == "titan_galaktika" else ("🐉 " if tid == "dragon_inferno" else ("🎬 " if tid.startswith("card_") else "✨ ")))
        lines.append(
            f"{prefix}<b>{html.escape(t['name'])}</b> — <b>{t['stars']} ⭐</b> "
            f"<i>(+{fmt(t['coins'])} · +{fmt(t['pph'])}/s · +{t['tap']}/tap)</i>"
        )
        if is_grp:
            btn = {"text": f"{t['name']} · {t['stars']}⭐", "url": f"https://t.me/{bot_u}?start=vip_{tid}", "style": "danger" if t["stars"] >= 100 else "primary"}
        else:
            btn = {"text": f"{t['name']} · {t['stars']}⭐", "callback_data": f"buyvip:{tid}", "style": "danger" if t["stars"] >= 100 else "primary"}
        pair.append(btn)
        if len(pair) == 2:
            rows.append(pair)
            pair = []
    if pair:
        rows.append(pair)
    send(chat_id, "\n".join(lines), keyboard={"inline_keyboard": rows})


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
def sync_bot_stats(new_user=None):
    """Real unikal foydalanuvchilar sonini hisoblab Firebase config/bot_stats.json ga jonli yozadi."""
    try:
        now = int(time.time())
        total_u = max(0, count("SELECT COUNT(*) FROM users"))
        new_24 = max(0, count("SELECT COUNT(*) FROM users WHERE joined>?", now - 86400))
        act_30 = max(0, count("SELECT COUNT(*) FROM users WHERE seen>?", now - 30 * 86400))
        fb_put("config/bot_stats", {
            "total": total_u,
            "new24": new_24,
            "active30d": act_30,
            "version": "2.8",
            "updatedAt": int(time.time() * 1000),
        })
        if new_user and OWNER_ID and int(new_user.get("id") or 0) != OWNER_ID:
            nick = "@" + new_user["username"] if new_user.get("username") else html.escape(new_user.get("first_name") or "Yangi")
            send(OWNER_ID, f"🆕 <b>Yangi obunachi!</b> {nick} (<code>{new_user['id']}</code>)\n👥 Jami obunachi: <b>{fmt(total_u)} ta</b> · 30 kun faol: <b>{fmt(act_30)} ta</b>")
        return total_u
    except Exception as e:
        print("bot_stats sync xato:", e)
        return 0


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
    if new:
        threading.Thread(target=sync_bot_stats, args=(user,), daemon=True).start()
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


def _fmt_user_label(uid):
    row = db.execute("SELECT username, name FROM users WHERE id=?", (int(uid),)).fetchone() if str(uid).isdigit() else None
    if row:
        uname, name = row[0], row[1]
        return ("@" + uname if uname else (name or f"ID:{uid}")), (name or f"ID:{uid}")
    return f"ID:{uid}", f"ID:{uid}"


def push_global_sms(title, body, kind="konkurs"):
    """Barcha o'yinchilarning ARCO Watch SMS qismiga jonli bildirishnoma yuboradi."""
    now_ms = int(time.time() * 1000)
    payload = {"id": f"gs_{now_ms}", "title": str(title)[:90], "body": str(body)[:280], "kind": kind, "at": now_ms}
    fb_put("global_sms", payload)


def record_and_notify_ref(user, ref, is_new):
    """Har bir referal urinishini (qo'shildi / avval bor edi / o'zini o'zi) log qilib Owner + ARCO Watch SMS ga yuboradi."""
    try:
        uid = int(user["id"])
        u_nick = "@" + user["username"] if user.get("username") else f"ID:{uid}"
        u_name = " ".join(x for x in (user.get("first_name"), user.get("last_name")) if x) or "O'yinchi"
        if ref == uid:
            status = "self"
            inv_nick, inv_name = u_nick, u_name
        else:
            status = "joined" if is_new else "already"
            inv_nick, inv_name = _fmt_user_label(ref)
        now = int(time.time())
        now_ms = int(time.time() * 1000)
        db.execute(
            "INSERT INTO ref_events(inviter_id,inviter_nick,invitee_id,invitee_nick,invitee_name,status,created) VALUES(?,?,?,?,?,?,?)",
            (int(ref), inv_nick, uid, u_nick, u_name, status, now),
        )
        db.commit()
        day_ago = now - 86400
        tot_ref = count("SELECT COUNT(*) FROM users WHERE ref_by=?", int(ref))
        day_ref = count("SELECT COUNT(*) FROM users WHERE ref_by=? AND joined>?", int(ref), day_ago)
        badge = "✅ QO'SHILDI" if status == "joined" else ("⚠️ AVVAL BOR EDI" if status == "already" else "❌ O'ZINI O'ZI")
        sms_title = f"REF · {inv_nick} → {u_nick}"
        sms_body = f"{badge} | {u_name} (ID:{uid}) · {inv_nick} jami: {tot_ref} (bugun: {day_ref})"
        fb_put(f"owner_ref_sms/r_{now_ms}_{uid}", {
            "title": sms_title[:90],
            "body": sms_body[:260],
            "inviterId": str(ref),
            "inviterNick": inv_nick,
            "inviteeId": str(uid),
            "inviteeNick": u_nick,
            "inviteeName": u_name,
            "status": status,
            "total": tot_ref,
            "today": day_ref,
            "at": now_ms,
        })
        if OWNER_ID:
            send(
                OWNER_ID,
                f"🔗 <b>REFERAL SMS — {badge}</b>\n\n"
                f"👤 Taklif qilgan: <b>{html.escape(inv_nick)}</b> ({html.escape(inv_name)} | <code>{ref}</code>)\n"
                f"🆕 Kelgan odam: <b>{html.escape(u_nick)}</b> ({html.escape(u_name)} | <code>{uid}</code>)\n"
                f"📊 {html.escape(inv_nick)} natijasi: bugun <b>{day_ref}</b> · jami <b>{tot_ref}</b> ta!",
            )
        if status == "joined" and int(ref) != OWNER_ID:
            send(int(ref), f"🎉 Yangi do'stingiz qo'shildi: <b>{html.escape(u_nick)}</b> ({html.escape(u_name)})!\n📊 Jami takliflaringiz: <b>{tot_ref}</b> ta")
    except Exception as e:
        print("record_and_notify_ref xato:", e)


def _progress_bar(pct, width=10):
    p = max(0.0, min(1.0, float(pct or 0)))
    filled = int(round(p * width))
    return "▓" * filled + "░" * (width - filled)


def get_contest_data():
    row = db.execute("SELECT v FROM kv WHERE k='contest'").fetchone()
    if row:
        try:
            d = json.loads(row[0])
            if isinstance(d, dict):
                return d
        except Exception:
            pass
    fb_c = fb_get("config/contest")
    return fb_c if isinstance(fb_c, dict) else {"active": False, "title": "Haftalik Referal Konkurs", "prize": "10,000,000 $ARCO", "startedAt": 0, "endAt": 0}


def save_contest_data(d):
    db.execute("REPLACE INTO kv VALUES('contest', ?)", (json.dumps(d),))
    db.commit()
    fb_put("config/contest", d)


# ---------- 🎄 Yangi Yil Katta Baraban (15 sekundli random g'olib) ----------
def get_wheel_data():
    w = fb_get("config/wheel")
    return w if isinstance(w, dict) else {}


def wheel_participants_list(w):
    pm = w.get("participants") if isinstance(w, dict) else None
    if not isinstance(pm, dict):
        return []
    out = []
    for k, v in pm.items():
        if isinstance(v, dict):
            out.append({
                "id": str(v.get("id") or k),
                "name": str(v.get("name") or f"ID {k}"),
                "at": int(v.get("at") or 0),
            })
    out.sort(key=lambda x: x["at"])
    return out


def open_new_wheel(prize="10,000,000 $ARCO", title="🎄 Yangi Yil Katta Baraban", by_id=None):
    now_ms = int(time.time() * 1000)
    wid = f"w_{now_ms // 1000}"
    w = {
        "id": wid,
        "title": str(title or "🎄 Yangi Yil Katta Baraban")[:80],
        "prize": str(prize or "10,000,000 $ARCO")[:80],
        "status": "open",
        "durationSec": 15,
        "createdAt": now_ms,
        "spinStartedAt": 0,
        "endAt": 0,
        "by": str(by_id or OWNER_ID),
        "participants": {},
        "winner": None,
    }
    fb_put("config/wheel", w)
    return w


def join_wheel_user(user):
    w = get_wheel_data()
    if not w or w.get("status") != "open":
        return None, "closed"
    uid = str(user["id"])
    pm = w.get("participants") if isinstance(w.get("participants"), dict) else {}
    if uid in pm:
        return w, "already"
    nick = "@" + user["username"] if user.get("username") else (user.get("first_name") or f"ID {uid}")
    entry = {"id": uid, "name": nick[:40], "at": int(time.time() * 1000)}
    fb_put(f"config/wheel/participants/{uid}", entry)
    pm[uid] = entry
    w["participants"] = pm
    return w, "joined"


def wheel_inline_keyboard(w, staff_flag=False, is_group=False):
    wid = str(w.get("id") or "now")
    st = w.get("status") or "open"
    rows = []
    if st == "open":
        rows.append([{"text": "🎉 Barabanga qo'shilish", "callback_data": f"wjoin:{wid}", "style": "success"}])
    if staff_flag:
        if st == "open":
            rows.append([
                {"text": "🎰 15s Aylantirish", "callback_data": f"wspin:{wid}", "style": "danger"},
                {"text": "🔄 Yangi Baraban", "callback_data": "wnew", "style": "primary"},
            ])
        elif st == "done":
            rows.append([{"text": "➕ Yangi Baraban boshlash", "callback_data": "wnew", "style": "primary"}])
    bot_u = BOT_NAME or "musiqatashabot"
    rows.append([
        {"text": "🎡 O'yinda ko'rish", "url": f"https://t.me/{bot_u}?startapp=wheel"}
        if is_group else
        {"text": "🎡 O'yinda Katta Baraban", "web_app": {"url": WEBAPP_URL}, "style": "primary"}
    ])
    return {"inline_keyboard": rows}


def wheel_status_text(w):
    if not w:
        return (
            "🎄 <b>YANGI YIL KATTA BARABAN (15s)</b>\n\n"
            "⚪ Hozircha faol baraban yo'q.\n"
            "<i>Owner <code>/baraban boshla Mukofot</code> buyrug'i bilan boshlaydi!</i>"
        )
    plist = wheel_participants_list(w)
    st = w.get("status") or "open"
    st_lbl = "🟢 QO'SHILISH OCHIQ" if st == "open" else ("🎰 AYLANMOQDA (15s)..." if st == "spinning" else "🏆 YAKUNLANDI")
    lines = [
        f"🎄 <b>{html.escape(str(w.get('title') or 'Yangi Yil Katta Baraban'))}</b>",
        f"📌 Holat: <b>{st_lbl}</b>",
        f"🎁 Mukofot: <b>{html.escape(str(w.get('prize') or 'Maxsus sovrin'))}</b>",
        f"⏱️ Aylanish: <b>15 sekund (100% random!)</b>",
        f"👥 Ishtirokchilar: <b>{len(plist)} ta</b>",
    ]
    if plist:
        preview = ", ".join(html.escape(p["name"]) for p in plist[-10:])
        lines.append(f"\n📝 Qo'shilganlar: <i>{preview}</i>" + (f" <i>(+{len(plist)-10} ta)</i>" if len(plist) > 10 else ""))
    if st == "done" and isinstance(w.get("winner"), dict):
        wn = w["winner"]
        lines.append(
            f"\n🎉 <b>G'OLIB: {html.escape(str(wn.get('name') or ''))}</b> "
            f"(<code>{html.escape(str(wn.get('id') or ''))}</code>)"
        )
    elif st == "open":
        lines.append("\n👇 <b>Qatnashish uchun «Barabanga qo'shilish» tugmasini bosing!</b> (Reyting ahamiyatsiz — hamma teng imkoniyatda!)")
    return "\n".join(lines)


def send_wheel(chat_id, staff_flag=False):
    w = get_wheel_data()
    try:
        is_grp = int(chat_id) < 0
    except Exception:
        is_grp = False
    send(chat_id, wheel_status_text(w), keyboard=wheel_inline_keyboard(w, staff_flag, is_grp))


def start_wheel_spin_async(chat_id, staff_flag=True):
    if not WHEEL_LOCK.acquire(blocking=False):
        return send(chat_id, "⏳ Baraban hozir aylanmoqda! 15 sekund kuting...")
    w = get_wheel_data()
    plist = wheel_participants_list(w)
    if not w or w.get("status") != "open":
        WHEEL_LOCK.release()
        return send(chat_id, "⚠️ Hozir ochiq baraban yo'q. Yangi ochish: <code>/baraban boshla Mukofot</code>")
    if len(plist) < 1:
        WHEEL_LOCK.release()
        return send(chat_id, "⚠️ Hali hech kim qo'shilmagan! Avval bolalar <b>🎉 Barabanga qo'shilish</b> tugmasini bossin.")

    winner = _SYS_RNG.choice(plist)
    now_ms = int(time.time() * 1000)
    w["status"] = "spinning"
    w["spinStartedAt"] = now_ms
    w["endAt"] = now_ms + 15000
    w["winner"] = winner
    fb_put("config/wheel", w)

    # Initial Telegram roulette message
    res = send(
        chat_id,
        f"🎡 <b>{html.escape(str(w.get('title') or 'Katta Baraban'))} — 15s AYLANMOQDA!</b>\n\n"
        f"🎁 Mukofot: <b>{html.escape(str(w.get('prize') or ''))}</b>\n"
        f"👥 Ishtirokchilar: <b>{len(plist)} ta</b>\n"
        f"⏳ Qoldi: <b>15s</b>\n"
        f"<code>{_progress_bar(0, 12)}</code>\n"
        f"👉 <b>{_SYS_RNG.choice(plist)['name']}</b>",
    )
    mid = res.get("result", {}).get("message_id") if isinstance(res, dict) and res.get("ok") else None

    def worker():
        try:
            steps = [13, 11, 9, 7, 5, 3, 2, 1]
            start_t = time.time()
            for rem in steps:
                target_t = start_t + (15 - rem)
                sleep_s = max(0.2, target_t - time.time())
                time.sleep(sleep_s)
                if mid:
                    pick = _SYS_RNG.choice(plist)
                    prog = (15 - rem) / 15.0
                    txt = (
                        f"🎡 <b>{html.escape(str(w.get('title') or 'Katta Baraban'))} — AYLANMOQDA!</b>\n\n"
                        f"🎁 Mukofot: <b>{html.escape(str(w.get('prize') or ''))}</b>\n"
                        f"👥 Ishtirokchilar: <b>{len(plist)} ta</b>\n"
                        f"⏳ Qoldi: <b>{rem}s</b>\n"
                        f"<code>{_progress_bar(prog, 12)}</code>\n"
                        f"👉 <b>{html.escape(pick['name'])}</b>"
                    )
                    api("editMessageText", {"chat_id": chat_id, "message_id": mid, "text": txt, "parse_mode": "HTML"})
            # Wait exact end of 15s
            left = (start_t + 15.0) - time.time()
            if left > 0:
                time.sleep(left)
            w["status"] = "done"
            w["finishedAt"] = int(time.time() * 1000)
            fb_put("config/wheel", w)
            push_global_sms(
                "🏆 Baraban g'olibi!",
                f"{winner['name']} — {w.get('prize') or ''} yutdi! (100% random)",
                "konkurs",
            )
            win_txt = (
                "🎉🎄 <b>YANGI YIL KATTA BARABAN — G'OLIB!</b> 🎄🎉\n\n"
                f"📌 <b>{html.escape(str(w.get('title') or 'Katta Baraban'))}</b>\n"
                f"🏆 G'olib: <b>{html.escape(winner['name'])}</b> (<code>{html.escape(winner['id'])}</code>)\n"
                f"🎁 Mukofot: <b>{html.escape(str(w.get('prize') or ''))}</b>\n"
                f"👥 Qatnashganlar: <b>{len(plist)} ta</b> · <i>100% random tanlandi!</i>\n\n"
                f"Tabriklaymiz! Sovrinni olish uchun @{OWNER_USERNAME} ga yozing!"
            )
            if mid:
                r = api("editMessageText", {"chat_id": chat_id, "message_id": mid, "text": win_txt, "parse_mode": "HTML"})
                if not r.get("ok"):
                    send(chat_id, win_txt)
            else:
                send(chat_id, win_txt)
            # Notify winner directly in DM
            if str(winner["id"]).isdigit():
                send(
                    int(winner["id"]),
                    f"🎉 <b>TABRIKLAYMIZ, {html.escape(winner['name'])}!</b>\n\n"
                    f"Siz <b>{html.escape(str(w.get('title') or 'Yangi Yil Katta Baraban'))}</b> da RANDOM g'olib bo'ldingiz!\n"
                    f"🎁 Mukofot: <b>{html.escape(str(w.get('prize') or ''))}</b>\n"
                    f"📩 Sovrinni olish uchun @{OWNER_USERNAME} ga yozing!",
                )
        finally:
            WHEEL_LOCK.release()

    threading.Thread(target=worker, daemon=True).start()


def get_ref_leaderboard(since_ts=0, limit=10):
    if since_ts > 0:
        rows = db.execute(
            "SELECT ref_by, COUNT(*) as c FROM users WHERE ref_by IS NOT NULL AND joined>=? GROUP BY ref_by ORDER BY c DESC LIMIT ?",
            (int(since_ts), limit),
        ).fetchall()
    else:
        rows = db.execute(
            "SELECT ref_by, COUNT(*) as c FROM users WHERE ref_by IS NOT NULL GROUP BY ref_by ORDER BY c DESC LIMIT ?",
            (limit,),
        ).fetchall()
    out = []
    for inv_id, cnt in rows:
        nick, name = _fmt_user_label(inv_id)
        out.append((str(inv_id), nick, name, int(cnt)))
    return out


def send_konkurs(chat_id, staff_flag=False):
    c = get_contest_data()
    day = int(time.time()) - 86400
    started = int(c.get("startedAt") or 0) // 1000 if int(c.get("startedAt") or 0) > 1e12 else int(c.get("startedAt") or 0)
    end_at = int(c.get("endAt") or 0) // 1000 if int(c.get("endAt") or 0) > 1e12 else int(c.get("endAt") or 0)
    active = bool(c.get("active"))
    top_all = get_ref_leaderboard(0, 10)
    top_day = get_ref_leaderboard(day, 5)
    top_c = get_ref_leaderboard(started, 10) if (active and started > 0) else top_all
    medals = ["🥇", "🥈", "🥉"]
    lines = [
        f"🎉 <b>{html.escape(str(c.get('title') or 'Haftalik Konkurs'))}</b>",
        f"📌 Holat: <b>{'🟢 FAOL' if active else '⚪ Kutilmoqda'}</b>",
        f"🎁 Mukofot: <b>{html.escape(str(c.get('prize') or 'Kelishiladi'))}</b>",
    ]
    if active and end_at > time.time():
        lines.append(f"⏳ Qoldi: <b>{fmt_time(end_at - time.time())}</b>")
    lines.append("\n🏆 <b>TOP REFERALLAR (Konkurs / Jami):</b>")
    if top_c:
        max_c = max(1, top_c[0][3])
        for i, (iid, nick, name, cnt) in enumerate(top_c):
            m = medals[i] if i < 3 else f"<b>{i+1}.</b>"
            lines.append(f"{m} {html.escape(nick)} — <b>{cnt} ta</b> {_progress_bar(cnt/max_c, 6)}")
    else:
        lines.append("<i>Hozircha takliflar yo'q.</i>")
    lines.append("\n🔥 <b>BUGUNGI (24 SOAT) TOP 5:</b>")
    if top_day:
        for i, (iid, nick, name, cnt) in enumerate(top_day):
            lines.append(f"• {html.escape(nick)} — <b>+{cnt} ta</b>")
    else:
        lines.append("<i>Bugun hali referal yo'q.</i>")
    if staff_flag:
        lines.append("\n<i>Owner: <code>/konkurs boshla | Nomi | Mukofot | 7</code>\n<code>/konkurs tugat</code> · <code>/reflog</code></i>")
    send(chat_id, "\n".join(lines), button=True)


def send_reflog(chat_id):
    rows = db.execute(
        "SELECT inviter_id, inviter_nick, invitee_id, invitee_nick, invitee_name, status, created FROM ref_events ORDER BY id DESC LIMIT 18"
    ).fetchall()
    if not rows:
        return send(chat_id, "🔗 Hozircha referal hodisalari jurnali bo'sh.")
    lines = ["🔗 <b>OXIRGI REFERAL SMS JURNALI (18 ta)</b>\n"]
    for inv_id, inv_nick, ue_id, ue_nick, ue_name, st, ts in rows:
        ico = "✅" if st == "joined" else ("⚠️" if st == "already" else "❌")
        tstr = time.strftime("%H:%M", time.gmtime(ts + 5 * 3600))
        lines.append(f"{ico} <code>{tstr}</code> <b>{html.escape(inv_nick or str(inv_id))}</b> → <b>{html.escape(ue_nick or str(ue_id))}</b> ({html.escape(ue_name or '-')})")
    send(chat_id, "\n".join(lines))


def send_clans(chat_id, full=True):
    """Firebase /clans dan barcha klanlar, qo'shilgan va chiqib ketgan a'zolarni ko'rsatadi."""
    data = fb_get("clans")
    if not isinstance(data, dict) or not data:
        return send(chat_id, "🛡️ Hozircha birorta klan yaratilmagan.")
    lines = ["🛡️ <b>ARCO COIN — KLANLAR VA A'ZOLAR</b>\n"]
    items = []
    for cid, c in data.items():
        if not isinstance(c, dict):
            continue
        m_obj = c.get("members") if isinstance(c.get("members"), dict) else {}
        active = [m for m in m_obj.values() if isinstance(m, dict) and m.get("status") != "left"]
        left = [m for m in m_obj.values() if isinstance(m, dict) and m.get("status") == "left"]
        active.sort(key=lambda x: int(x.get("donated") or 0), reverse=True)
        items.append((len(active), int(c.get("treasury") or 0), cid, c, active, left))
    items.sort(key=lambda x: (x[0], x[1]), reverse=True)
    for _, tr, cid, c, active, left in items[:15]:
        cname = html.escape(str(c.get("name") or cid))
        owner_id = str(c.get("ownerId") or "")
        lines.append(f"🛡️ <b>{cname}</b> — Xazina: <b>{fmt(tr)}</b> $ARCO")
        lines.append(f"   ✅ Qo'shilganlar: <b>{len(active)}</b> · 🚪 Chiqqanlar: <b>{len(left)}</b>")
        if full:
            for m in active[:20]:
                un = str(m.get("username") or "").lstrip("@")
                nm = html.escape(str(m.get("name") or m.get("id") or "O'yinchi"))
                lbl = f"@{html.escape(un)}" if un else nm
                crown = "👑 " if str(m.get("id") or "") == owner_id else ""
                don = fmt(int(m.get("donated") or 0))
                lines.append(f"   • {crown}{lbl} (<code>{html.escape(str(m.get('id') or ''))}</code>) · +{don}")
            if len(active) > 20:
                lines.append(f"   <i>... va yana {len(active) - 20} ta a'zo</i>")
            if left:
                lnames = ", ".join(
                    ("@" + html.escape(str(m.get("username")).lstrip("@"))) if m.get("username")
                    else html.escape(str(m.get("name") or m.get("id") or "?"))
                    for m in left[:10]
                )
                lines.append(f"   🚪 Chiqqanlar: {lnames}" + (f" (+{len(left) - 10})" if len(left) > 10 else ""))
        lines.append("")
    send(chat_id, "\n".join(lines)[:4000], button=True)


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


def is_muted(uid):
    row = db.execute("SELECT until FROM mutes WHERE user_id=?", (uid,)).fetchone()
    if not row:
        return False
    until = int(row[0] or 0)
    if until > 0 and time.time() > until:
        db.execute("DELETE FROM mutes WHERE user_id=?", (uid,))
        db.commit()
        return False
    return True


def set_mute_user(uid, minutes=0, by_id=OWNER_ID):
    now = int(time.time())
    mins = max(0, int(minutes or 0))
    until_s = now + mins * 60 if mins > 0 else 0
    db.execute("REPLACE INTO mutes VALUES(?,?,?)", (int(uid), until_s, now))
    db.commit()
    fb_put(
        f"muted/{uid}",
        {
            "by": str(by_id),
            "at": now * 1000,
            "minutes": mins,
            "until": until_s * 1000 if until_s > 0 else 0,
        },
    )


def clear_mute_user(uid):
    db.execute("DELETE FROM mutes WHERE user_id=?", (int(uid),))
    db.commit()
    fb_delete(f"muted/{uid}")


# ---------- Avto Zayavka Qabul (chat_join_request) ----------
def get_kv_json(key, default=None):
    row = db.execute("SELECT v FROM kv WHERE k=?", (key,)).fetchone()
    if not row:
        return default
    try:
        return json.loads(row[0])
    except Exception:
        return default


def set_kv_json(key, value):
    db.execute("REPLACE INTO kv VALUES(?, ?)", (key, json.dumps(value)))
    db.commit()


def _delete_later(chat_id, msg_id, delay_s=2.0):
    if not chat_id or not msg_id:
        return
    def _run():
        try:
            if delay_s > 0:
                time.sleep(delay_s)
            api("deleteMessage", {"chat_id": chat_id, "message_id": msg_id})
        except Exception:
            pass
    threading.Thread(target=_run, daemon=True).start()


def get_auto_approve_cfg():
    cfg = get_kv_json("auto_approve")
    if not isinstance(cfg, dict):
        cfg = {"enabled": True, "notify": True, "clean_join": True, "clean_sms": True}
    return {
        "enabled": bool(cfg.get("enabled", True)),
        "notify": bool(cfg.get("notify", True)),
        "clean_join": bool(cfg.get("clean_join", True)),
        "clean_sms": bool(cfg.get("clean_sms", True)),
    }


def is_auto_approve_on():
    return get_auto_approve_cfg()["enabled"]


def set_auto_approve_cfg(enabled=None, notify=None, clean_join=None, clean_sms=None, by_id=OWNER_ID, push_fb=True):
    cur = get_auto_approve_cfg()
    if enabled is not None:
        cur["enabled"] = bool(enabled)
    if notify is not None:
        cur["notify"] = bool(notify)
    if clean_join is not None:
        cur["clean_join"] = bool(clean_join)
    if clean_sms is not None:
        cur["clean_sms"] = bool(clean_sms)
    cur["by"] = str(by_id or OWNER_ID)
    cur["at"] = int(time.time() * 1000)
    set_kv_json("auto_approve", cur)
    if push_fb:
        try:
            fb_put("config/auto_approve", cur)
        except Exception:
            pass
    return cur


def get_jr_stats():
    st = get_kv_json("jr_stats")
    if not isinstance(st, dict):
        return {"approved": 0, "declined": 0, "chats": {}}
    if not isinstance(st.get("chats"), dict):
        st["chats"] = {}
    return st


def record_jr_stat(chat_id, chat_title, status="approved"):
    st = get_jr_stats()
    k = "approved" if status == "approved" else "declined"
    st[k] = int(st.get(k, 0)) + 1
    ck = str(chat_id)
    ch = st["chats"].get(ck) if isinstance(st["chats"].get(ck), dict) else {"title": str(chat_title or ck), "approved": 0, "declined": 0}
    ch["title"] = str(chat_title or ch.get("title") or ck)[:60]
    ch[k] = int(ch.get(k, 0)) + 1
    ch["lastAt"] = int(time.time() * 1000)
    st["chats"][ck] = ch
    set_kv_json("jr_stats", st)
    return st


def send_zayavka_panel(chat_id):
    cfg = get_auto_approve_cfg()
    st = get_jr_stats()
    status_txt = "✅ <b>YOQILGAN (srazu qabul qiladi)</b>" if cfg["enabled"] else "⏸ <b>O'CHIRILGAN (qo'lda tasdiqlash)</b>"
    notif_txt = "🔔 Yoqilgan" if cfg["notify"] else "🔕 O'chirilgan"
    cj_txt = "🧹 <b>YOQILGAN (srazu o'chiradi)</b>" if cfg["clean_join"] else "⏸ O'chirilgan"
    cs_txt = "🗑️ <b>YOQILGAN (2s dan keyin o'chiradi)</b>" if cfg["clean_sms"] else "⏸ O'chirilgan"
    lines = [
        "⚡ <b>AVTO ZAYAVKA BOSHQARUVI</b>\n",
        f"• Avto-qabul: {status_txt}",
        f"• Chat keldi/ketdi SMS tozalash: {cj_txt}",
        f"• \"Zayavka qabul\" SMS tozalash: {cs_txt}",
        f"• Owner xabarnomasi: <b>{notif_txt}</b>",
        f"• Jami qabul qilingan: <b>{fmt(st.get('approved', 0))} ta</b>",
        f"• Rad etilgan (ban): <b>{fmt(st.get('declined', 0))} ta</b>",
    ]
    chats = sorted(st.get("chats", {}).values(), key=lambda x: int(x.get("lastAt") or 0), reverse=True)[:6]
    if chats:
        lines.append("\n<b>Oxirgi chat/kanallar:</b>")
        for c in chats:
            lines.append(f"  • {html.escape(str(c.get('title') or 'Chat'))}: ✅ {fmt(c.get('approved', 0))}")
    lines.append("\n<i>Bot chatdagi \"qo'shildi / chiqdi / zayavka qabul qilindi\" xabarlarini va o'zining qabul SMSini darhol tozalaydi!</i>")
    kb = {
        "inline_keyboard": [
            [
                {"text": "⏸ Avto-qabul OFF" if cfg["enabled"] else "✅ Avto-qabul ON", "callback_data": "jr_toggle"},
                {"text": "🔕 Xabar OFF" if cfg["notify"] else "🔔 Xabar ON", "callback_data": "jr_notify_toggle"},
            ],
            [
                {"text": "⏸ Chat tozalash OFF" if cfg["clean_join"] else "🧹 Chat tozalash ON", "callback_data": "jr_clean_join_toggle"},
                {"text": "⏸ SMS tozalash OFF" if cfg["clean_sms"] else "🗑️ SMS tozalash ON", "callback_data": "jr_clean_sms_toggle"},
            ]
        ]
    }
    api("sendMessage", {
        "chat_id": chat_id,
        "text": "\n".join(lines),
        "parse_mode": "HTML",
        "reply_markup": kb,
    })


def _log_jr_fb(chat_id, chat_title, user_obj, status):
    try:
        uid = int(user_obj["id"])
        now_ms = int(time.time() * 1000)
        nick = ("@" + user_obj["username"]) if user_obj.get("username") else str(user_obj.get("first_name") or uid)
        fb_put(f"join_requests/{now_ms}_{uid}", {
            "chatId": str(chat_id),
            "chatTitle": str(chat_title or chat_id)[:60],
            "userId": str(uid),
            "nick": nick[:48],
            "name": str(user_obj.get("first_name") or "")[:48],
            "status": status,
            "at": now_ms,
        })
    except Exception:
        pass


def handle_chat_join_request(jr):
    if not isinstance(jr, dict):
        return
    chat_obj = jr.get("chat") or {}
    user = jr.get("from") or {}
    chat_id = chat_obj.get("id")
    uid = user.get("id")
    if not chat_id or not uid:
        return
    chat_title = str(chat_obj.get("title") or chat_obj.get("username") or f"Chat {chat_id}")
    nick = ("@" + user["username"]) if user.get("username") else html.escape(user.get("first_name") or str(uid))
    uname = str(user.get("username") or "")
    fname = (str(user.get("first_name") or "") + (" " + str(user.get("last_name") or "") if user.get("last_name") else "")).strip()

    try:
        now_s = int(time.time())
        db.execute("INSERT OR IGNORE INTO users(id, username, name, joined, seen, ref_by) VALUES(?,?,?,?,?,NULL)", (int(uid), uname, fname, now_s, now_s))
        db.execute("UPDATE users SET username=?, name=?, seen=? WHERE id=?", (uname, fname, now_s, int(uid)))
        db.commit()
    except Exception:
        pass

    if is_banned(int(uid)):
        api("declineChatJoinRequest", {"chat_id": chat_id, "user_id": int(uid)})
        record_jr_stat(chat_id, chat_title, "declined")
        threading.Thread(target=_log_jr_fb, args=(chat_id, chat_title, user, "declined_banned"), daemon=True).start()
        bcfg = get_auto_approve_cfg()
        if OWNER_ID and bcfg["notify"]:
            nr = api("sendMessage", {
                "chat_id": OWNER_ID,
                "text": f"🚫 <b>Banlangan foydalanuvchi zayavkasi rad etildi!</b>\n👤 {nick} (<code>{uid}</code>)\n💬 {html.escape(chat_title)}",
                "parse_mode": "HTML",
            })
            if bcfg.get("clean_sms") and isinstance(nr, dict) and nr.get("ok"):
                mid_b = (nr.get("result") or {}).get("message_id")
                if mid_b:
                    _delete_later(OWNER_ID, mid_b, 2.0)
        return

    cfg = get_auto_approve_cfg()
    if cfg["enabled"]:
        res = api("approveChatJoinRequest", {"chat_id": chat_id, "user_id": int(uid)})
        desc = str(res.get("description") or "")
        if res.get("ok") or "USER_ALREADY_PARTICIPANT" in desc.upper():
            record_jr_stat(chat_id, chat_title, "approved")
            threading.Thread(target=_log_jr_fb, args=(chat_id, chat_title, user, "approved"), daemon=True).start()
            try:
                api("sendMessage", {
                    "chat_id": int(uid),
                    "text": f"✅ <b>Xush kelibsiz!</b>\nSiz <b>{html.escape(chat_title)}</b> ga qabul qilindingiz! 🎉\n\nARCO Coin o'yinini boshlash uchun pastdagi tugmani bosing 👇",
                    "parse_mode": "HTML",
                    "reply_markup": {"inline_keyboard": [[{"text": "🎮 ARCO Coin", "web_app": {"url": WEBAPP_URL}}]]},
                })
            except Exception:
                pass
            if OWNER_ID and cfg["notify"]:
                nr = api("sendMessage", {
                    "chat_id": OWNER_ID,
                    "text": f"✅ <b>Zayavka srazu qabul qilindi!</b>\n👤 {nick} (<code>{uid}</code>)\n💬 {html.escape(chat_title)}",
                    "parse_mode": "HTML",
                })
                if cfg.get("clean_sms") and isinstance(nr, dict) and nr.get("ok"):
                    mid_n = (nr.get("result") or {}).get("message_id")
                    if mid_n:
                        _delete_later(OWNER_ID, mid_n, 2.0)
        else:
            if OWNER_ID:
                send(OWNER_ID, f"⚠️ <b>Zayavkani qabul qilib bo'lmadi:</b>\n👤 {nick} (<code>{uid}</code>)\n💬 {html.escape(chat_title)}\nSabab: <code>{html.escape(desc[:120])}</code>\n<i>(Botga admin huquqi va \"Foydalanuvchi qo'shish\" ruxsatini tekshiring)</i>")
    else:
        if OWNER_ID:
            api("sendMessage", {
                "chat_id": OWNER_ID,
                "text": f"📩 <b>Yangi zayavka!</b>\n👤 {nick} (<code>{uid}</code>)\n💬 {html.escape(chat_title)}",
                "parse_mode": "HTML",
                "reply_markup": {
                    "inline_keyboard": [[
                        {"text": "✅ Qabul qilish", "callback_data": f"jr_ok:{chat_id}:{uid}"},
                        {"text": "❌ Rad etish", "callback_data": f"jr_no:{chat_id}:{uid}"},
                    ]]
                },
            })


def resolve_target_uid(msg, parts):
    """Reply yoki /cmd ID dan foydalanuvchi ID sini oladi."""
    if len(parts) > 1 and re.fullmatch(r"\d{3,20}", parts[1]):
        return int(parts[1]), 2
    reply = msg.get("reply_to_message") or {}
    r_from = reply.get("from") or {}
    if r_from.get("id"):
        return int(r_from["id"]), 1
    return None, 1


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


def send_balance(chat_id, user, is_anon=False):
    if is_anon or not user or user.get("id") == 1087968824:
        bot_u = BOT_NAME or "musiqatashabot"
        return send(
            chat_id,
            f"💰 <b>ARCO COIN BALANS</b>\n\nSiz anonim admin sifatida yozdingiz. Shaxsiy balansingizni ko'rish uchun oddiy profil bilan <code>/balans</code> yozing yoki botga o'ting: https://t.me/{bot_u}",
            button=True,
        )
    uid = user["id"]
    nick = "@" + user["username"] if user.get("username") else (user.get("first_name") or "Player")
    all_pl = fb_get("players") or {}
    pl = all_pl.get(str(uid)) if isinstance(all_pl, dict) else {}
    if not isinstance(pl, dict):
        pl = {}
    bal = int(pl.get("bal") or 0)
    taps = int(pl.get("taps") or 0)
    pph = int(pl.get("pph") or 0)
    rank_pos = "-"
    total_pl = 0
    if isinstance(all_pl, dict):
        ranked = sorted(
            [(str(k), int(v.get("bal") or 0)) for k, v in all_pl.items() if isinstance(v, dict)],
            key=lambda x: x[1],
            reverse=True,
        )
        total_pl = len(ranked)
        for i, (k, _) in enumerate(ranked, 1):
            if k == str(uid):
                rank_pos = f"#{i}"
                break
    tag = "👑 <b>[OWNER]</b> " if uid == OWNER_ID else ("🛡️ <b>[ADMIN]</b> " if str(uid) in get_admin_ids() else "")
    send(
        chat_id,
        f"💰 {tag}<b>{html.escape(nick)} — BALANS</b>\n\n"
        f"• Balans: <b>{fmt(bal)} $ARCO</b>\n"
        f"• Reyting: <b>{rank_pos} / {total_pl}</b>\n"
        f"• Daraja: <b>{get_rank(bal)}</b>\n"
        f"• Soatlik daromad: <b>+{fmt(pph)}/soat</b>\n"
        f"• Jami taplar: <b>{fmt(taps)}</b>",
        button=True,
    )


def send_download(chat_id, mode="all"):
    dl = get_download_links()
    try:
        is_grp = int(chat_id) < 0
    except Exception:
        is_grp = False
    if mode == "apk":
        txt = (
            f"🤖 <b>ARCO COIN v{html.escape(dl['ver'])} — ANDROID APK</b>\n\n"
            f"📦 Versiya: <b>v{html.escape(dl['ver'])} (build {dl['build']})</b>\n"
            f"✨ {html.escape(dl['notes'])}\n\n"
            "<b>O'rnatish:</b>\n"
            "1️⃣ Pastdagi <b>Android APK yuklab olish</b> tugmasini bosing\n"
            "2️⃣ Faylni ochib <i>Noma'lum manbalardan o'rnatish</i>ga ruxsat bering\n"
            "3️⃣ Ilova yangilanganda o'zi ichida xabar chiqadi!\n\n"
            f"🔗 To'g'ridan-to'g'ri havola:\n{html.escape(dl['apk'])}"
        )
    elif mode == "ipa":
        txt = (
            f"🍎 <b>ARCO COIN v{html.escape(dl['ver'])} — iPHONE (iOS IPA)</b>\n\n"
            f"📦 Versiya: <b>v{html.escape(dl['ver'])} (build {dl['build']})</b>\n"
            "<b>iPhone uchun 2 ta qulay usul:</b>\n"
            "1️⃣ <b>Safari Web App (eng oson):</b> yuklab olish sahifasini Safari'da ochib → <i>Ulashish → Bosh ekranga qo'shish</i>\n"
            "2️⃣ <b>IPA fayl:</b> pastdagi tugmadan <code>arco-coin.ipa</code> ni yuklab olib AltStore / Sideloadly / Scarlet orqali o'rnating!\n\n"
            f"🔗 IPA havola:\n{html.escape(dl['ipa'])}"
        )
    elif mode == "exe":
        txt = (
            f"💻 <b>ARCO COIN v{html.escape(dl['ver'])} — WINDOWS EXE</b>\n\n"
            f"📦 Versiya: <b>v{html.escape(dl['ver'])} (build {dl['build']})</b>\n"
            "Pastdagi tugmadan kompyuter uchun <code>arco-coin.exe</code> faylini yuklab oling va ishga tushiring!\n\n"
            f"🔗 EXE havola:\n{html.escape(dl['exe'])}"
        )
    elif mode == "version":
        txt = (
            f"🔄 <b>ARCO COIN — HOZIRGI VERSIYA</b>\n\n"
            f"📌 Versiya: <b>v{html.escape(dl['ver'])}</b> (build <b>{dl['build']}</b>)\n"
            f"📝 Yangiliklar: {html.escape(dl['notes'])}\n\n"
            "👇 O'zingizga kerakli platformani tanlab yuklab oling:"
        )
    else:
        txt = (
            f"📥 <b>ARCO COIN v{html.escape(dl['ver'])} — YUKLAB OLISH MARKAZI</b>\n\n"
            f"✨ {html.escape(dl['notes'])}\n\n"
            "🤖 <b>Android (.apk):</b> To'g'ridan-to'g'ri o'rnatish\n"
            "🍎 <b>iPhone (.ipa):</b> AltStore / Sideloadly / Safari App\n"
            "💻 <b>Windows (.exe):</b> Kompyuter versiyasi\n"
            "🎮 <b>Telegram / Web:</b> O'rnatmasdan darhol o'ynash\n\n"
            "👇 Kerakli tugmani bosing:"
        )
    send(chat_id, txt, keyboard=download_keyboard(is_grp))


def send_dragon_info(chat_id):
    t = VIP_CATALOG.get("dragon_inferno")
    if not t:
        return send_vip_shop(chat_id)
    try:
        is_grp = int(chat_id) < 0
    except Exception:
        is_grp = False
    bot_u = BOT_NAME or "musiqatashabot"
    txt = (
        "🐉 <b>INFERNO DRAGON — MYTHIC LIVE (2,000 ⭐)</b>\n\n"
        "🔥 Og'zidan jonli <b>tutun va olov</b> chiqadigan, orqa foni yonib turuvchi afsonaviy ajdarho temasi!\n"
        "💎 Maxsus olovli ajdarho tangasi + ultra-clean iOS 27 Liquid Glass!\n\n"
        f"• 💰 Bonus: <b>+{fmt(t['coins'])} $ARCO</b>\n"
        f"• ⚡ Soatlik daromad: <b>+{fmt(t['pph'])} / soat</b>\n"
        f"• 👆 Har bir tap: <b>+{fmt(t['tap'])} / tap</b>\n"
        f"• ⭐ Narxi: <b>{t['stars']} Telegram Stars</b>"
    )
    buy_btn = (
        {"text": "🔥 2,000 ⭐ Sotib olish (Botda)", "url": f"https://t.me/{bot_u}?start=vip_dragon_inferno", "style": "danger"}
        if is_grp
        else {"text": "🔥 2,000 ⭐ Stars bilan sotib olish", "callback_data": "buyvip:dragon_inferno", "style": "danger"}
    )
    play_btn = (
        {"text": "🎮 O'yinni ochish", "url": f"https://t.me/{bot_u}?startapp=play", "style": "success"}
        if is_grp
        else {"text": "🎮 O'yinni ochish", "web_app": {"url": WEBAPP_URL}, "style": "success"}
    )
    send(chat_id, txt, keyboard={"inline_keyboard": [[buy_btn], [play_btn]]})


def send_stars_info(chat_id):
    try:
        is_grp = int(chat_id) < 0
    except Exception:
        is_grp = False
    bot_u = BOT_NAME or "musiqatashabot"
    txt = (
        "⭐ <b>TELEGRAM STARS BILAN VIP OLISH</b>\n\n"
        f"• Jami temalar: <b>{len(VIP_CATALOG)} ta</b> (15 ⭐ dan 10,000 ⭐ MAX gacha)\n"
        "• Eng mashhurlari:\n"
        "   - Imperial Admin — <b>15 ⭐</b> (+100M, +1M/soat)\n"
        "   - Owner Supreme — <b>220 ⭐</b> (+2.5B, +25M/soat)\n"
        "   - Omega Sovereign — <b>1,100 ⭐</b> (+20B, +200M/soat)\n"
        "   - 🐉 Inferno Dragon — <b>2,000 ⭐</b> (+50B, +500M/soat)\n\n"
        "To'lov avtomatik tasdiqlanadi va tema darhol o'yinda ochiladi!"
    )
    kb = {"inline_keyboard": [[
        {"text": "⭐ VIP Do'konni ochish", "url": f"https://t.me/{bot_u}?start=vip", "style": "primary"}
        if is_grp else
        {"text": "⭐ VIP Do'konni ochish", "callback_data": "open_vip_shop", "style": "primary"}
    ]]}
    send(chat_id, txt, keyboard=kb)


def send_rules(chat_id):
    send(
        chat_id,
        "📜 <b>ARCO COIN — GURUH VA O'YIN QOIDALARI</b>\n\n"
        "1️⃣ Hurmat bilan muloqot qiling (so'kish/haqorat — mute/ban)\n"
        "2️⃣ Spam, reklama va begona havolalar taqiqlanadi\n"
        "3️⃣ Aldash, bot/skript va firibgarlik — doimiy ban\n"
        "4️⃣ Savol yoki VIP to'lov muammosi bo'lsa: @" + OWNER_USERNAME + "\n"
        "5️⃣ Barcha rasmiy yangiliklar faqat rasmiy kanallarda e'lon qilinadi!",
        button=True,
    )


def send_faq(chat_id):
    send(
        chat_id,
        "❓ <b>KO'P SO'RALADIGAN SAVOLLAR (FAQ)</b>\n\n"
        "<b>• O'yinni qanday yuklab olaman?</b>\n"
        "<code>/apk</code> (Android), <code>/ipa</code> (iPhone), <code>/exe</code> (Windows) yoki <code>/download</code> yozing.\n\n"
        "<b>• Balans va o'rnimni qanday ko'raman?</b>\n"
        "<code>/balans</code> yoki <code>/profile</code>, reyting uchun <code>/top</code>.\n\n"
        "<b>• VIP tema qanday olinadi?</b>\n"
        "<code>/vip</code> yoki <code>/dragon</code> yozib Telegram Stars bilan to'lang — avtomatik ochiladi!\n\n"
        "<b>• Do'st taklif qilsam nima beradi?</b>\n"
        "1-daraja: <b>10%</b>, 2-daraja: <b>5%</b> bonus! Havola: <code>/ref</code>.\n\n"
        f"🆘 Yordam: @{OWNER_USERNAME}",
        button=True,
    )


def send_about(chat_id):
    dl = get_download_links()
    total_u = max(0, count("SELECT COUNT(*) FROM users"))
    send(
        chat_id,
        f"ℹ️ <b>ARCO COIN v{html.escape(dl['ver'])}</b>\n\n"
        "✨ Ultra-clean iOS 27 Liquid Glass dizayni\n"
        f"👥 Bot obunachilar: <b>{fmt(total_u)}</b>\n"
        f"🎨 VIP & Mythic temalar: <b>{len(VIP_CATALOG)} ta</b>\n"
        "📱 Platformalar: Telegram · Android APK · iPhone IPA · Windows EXE\n"
        f"👑 Egasi: @{OWNER_USERNAME}",
        button=True,
    )


def send_help(chat_id, is_group=False, staff_flag=False):
    lines = [
        "📋 <b>ARCO COIN — BARCHA BUYRUQLAR</b>\n",
        "🎮 <b>O'yin va Profil:</b>",
        "• <code>/play</code> — O'yinni ochish",
        "• <code>/balans</code> — Balans va o'rningiz",
        "• <code>/profile</code> — To'liq profilingiz",
        "• <code>/top</code> — Jonli Top 10 reyting",
        "• <code>/ref</code> — Taklif havolasi (10% / 5%)",
        "• <code>/baraban</code> — 15s Katta Baraban (random g'olib!)",
        "• <code>/konkurs</code> — Haftalik konkurs",
        "• <code>/klan</code> — Klanlar va a'zolar\n",
        "📥 <b>Ilovani yuklab olish:</b>",
        "• <code>/download</code> — Barcha versiyalar (APK/IPA/EXE)",
        "• <code>/apk</code> — Android APK yuklab olish",
        "• <code>/ipa</code> — iPhone IPA yuklab olish",
        "• <code>/exe</code> — Windows EXE yuklab olish",
        "• <code>/version</code> — Hozirgi versiya va yangiliklar\n",
        "⭐ <b>Temalar va Ma'lumot:</b>",
        f"• <code>/vip</code> — VIP temalar do'koni ({len(VIP_CATALOG)} ta)",
        "• <code>/dragon</code> — Inferno Dragon (2,000 ⭐)",
        "• <code>/stars</code> — Stars narxlari",
        "• <code>/guide</code> — Qo'llanma",
        "• <code>/faq</code> — Ko'p so'raladigan savollar",
        "• <code>/rules</code> — Qoidalar",
        "• <code>/channel</code> — Rasmiy kanallar",
        "• <code>/admins</code> — Owner & Adminlar",
        "• <code>/id</code> — Sizning Telegram ID",
        f"• <code>/support</code> — Egasi bilan aloqa (@{OWNER_USERNAME})",
        "• <code>/info</code> — ARCO Coin haqida",
    ]
    if staff_flag:
        lines += [
            "\n🛡️ <b>Admin / Owner (Guruh + Bot):</b>",
            "• <code>/stats</code> — Jonli statistika",
            "• <code>/ban</code> · <code>/unban</code> — Bloklash / ochish",
            "• <code>/mute [daq]</code> · <code>/unmute</code> — Mut qilish / ochish",
            "• <code>/del</code> — Xabarni o'chirish (reply bilan)",
            "• <code>/baraban boshla Mukofot</code> · <code>/baraban aylantir</code>",
        ]
        if not is_group:
            lines.append("• <code>/owner</code> · <code>/admin</code> · <code>/setver</code> · <code>/xabar</code>")
    send(chat_id, "\n".join(lines), button=True)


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
    now = int(time.time())
    day = now - 86400
    week = now - 7 * 86400
    nick = "@" + user["username"] if user.get("username") else user.get("first_name", "")
    total_u = max(0, count("SELECT COUNT(*) FROM users"))
    new_24 = count("SELECT COUNT(*) FROM users WHERE joined>?", day)
    act_24 = count("SELECT COUNT(*) FROM users WHERE seen>?", day)
    new_7d = count("SELECT COUNT(*) FROM users WHERE joined>?", week)
    refs_tot = count("SELECT COUNT(*) FROM users WHERE ref_by IS NOT NULL")
    refs_24 = count("SELECT COUNT(*) FROM users WHERE ref_by IS NOT NULL AND joined>?", day)
    vip_cnt = count("SELECT COUNT(*) FROM vip_orders")
    ban_cnt = count("SELECT COUNT(*) FROM bans")
    fb_players = fb_get("players")
    fb_cnt = len(fb_players) if isinstance(fb_players, dict) else 0
    adm_cnt = len(get_admin_ids(force=True))
    ev = fb_get("config/event") or {}
    ev_m = int(ev.get("mult") or 1) if isinstance(ev, dict) else 1
    top_ref = get_ref_leaderboard(0, 3)
    ref_lines = "\n".join(f"   {['🥇','🥈','🥉'][i]} {html.escape(r[1])} — <b>{r[3]} ta</b>" for i, r in enumerate(top_ref)) or "   <i>Hozircha yo'q</i>"
    act_pct = (act_24 / total_u) if total_u else 0
    ref_pct = (refs_tot / total_u) if total_u else 0
    send(
        chat_id,
        "╔══════════════════════╗\n"
        "   📊 <b>ARCO COIN v2.8 STATISTIKA</b>\n"
        "╚══════════════════════╝\n"
        f"👤 {html.escape(nick)} (<code>{user['id']}</code>)\n\n"
        f"👥 Bot obunachilar (real): <b>{fmt(total_u)}</b>\n"
        f"📅 Oxirgi 30 kun faol: <b>{fmt(count('SELECT COUNT(*) FROM users WHERE seen>?', now - 30 * 86400))}</b>\n"
        f"🎮 O'yinchilar (Cloud): <b>{fmt(fb_cnt)}</b>\n"
        f"🔥 24s faol: <b>{fmt(act_24)}</b> ({int(act_pct*100)}%)\n"
        f"<code>{_progress_bar(act_pct, 12)}</code>\n\n"
        f"✨ Bugun yangi: <b>+{fmt(new_24)}</b> · Haftalik: <b>+{fmt(new_7d)}</b>\n"
        f"🔗 Jami referal: <b>{fmt(refs_tot)}</b> ({int(ref_pct*100)}%) · Bugun: <b>+{fmt(refs_24)}</b>\n"
        f"<code>{_progress_bar(ref_pct, 12)}</code>\n\n"
        f"🏆 <b>Top 3 Referallar:</b>\n{ref_lines}\n\n"
        f"⚡ Event: <b>x{ev_m}</b> · 🛡️ Admin: <b>{adm_cnt}</b> · ⭐ VIP: <b>{vip_cnt}</b> · 🚫 Ban: <b>{ban_cnt}</b>",
        keyboard=admin_inline_keyboard(is_owner(user)),
    )


def send_vip_list(chat_id):
    grants = fb_get("vip_grants") or {}
    themes = fb_get("vip_themes") or {}
    lines = [f"⭐ <b>VIP & OWNER TEMALAR RO'YXATI ({len(VIP_CATALOG)} ta)</b>\n"]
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
    total_u = max(0, count("SELECT COUNT(*) FROM users"))
    send(
        chat,
        f"🎄 <b>ARCO COIN v2.8</b> ga xush kelibsiz!\n"
        f"👥 Jami real o'yinchilar: <b>{fmt(total_u)} ta</b>\n"
        "🪙 Tangani bosing, 🚀 kartalarni oling, 🎉 konkurslarda yuting!",
        button=True,
    )
    send(chat, "👇 Pastdagi menyudan foydalaning", keyboard=menu_keyboard(is_staff(user) if user else False, is_owner(user) if user else False))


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
    if data and data.startswith("buyvip:"):
        tid = data.split(":", 1)[1].strip()
        if tid not in VIP_CATALOG:
            return api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "Tema topilmadi", "show_alert": True})
        api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": f"⭐ {VIP_CATALOG[tid]['stars']} Stars to'lov yuborilmoqda..."})
        target_dm = user["id"] if int(chat) < 0 else chat
        return send_vip_invoice(target_dm, user["id"], tid)
    if data == "open_vip_shop":
        api("answerCallbackQuery", {"callback_query_id": cb["id"]})
        return send_vip_shop(user["id"] if int(chat) < 0 else chat)
    if data and data.startswith("wjoin:"):
        w, res_st = join_wheel_user(user)
        if res_st == "closed":
            return api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "⏳ Hozir qo'shilish yopiq yoki baraban tugagan!", "show_alert": True})
        if res_st == "already":
            return api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "✅ Siz allaqachon barabandasiz! Omad tilaymiz!", "show_alert": False})
        cnt = len(wheel_participants_list(w))
        api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": f"🎉 Qo'shildingiz! (#{cnt} ishtirokchi)", "show_alert": False})
        try:
            msg_obj = cb.get("message") or {}
            if msg_obj.get("message_id"):
                is_grp = int(chat) < 0
                api("editMessageText", {
                    "chat_id": chat,
                    "message_id": msg_obj["message_id"],
                    "text": premium(wheel_status_text(w)),
                    "parse_mode": "HTML",
                    "reply_markup": wheel_inline_keyboard(w, is_staff(user), is_grp),
                })
        except Exception:
            pass
        return
    if data and data.startswith("wspin:"):
        if not is_staff(user):
            return api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "Faqat Owner/Admin aylantiradi!", "show_alert": True})
        api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "🎰 15 sekundli baraban boshlandi!"})
        return start_wheel_spin_async(chat, True)
    if data == "wnew":
        if not is_staff(user):
            return api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "Faqat Owner/Admin ochadi!", "show_alert": True})
        api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "🎄 Yangi Katta Baraban ochildi!"})
        nw = open_new_wheel("10,000,000 $ARCO", "🎄 Yangi Yil Katta Baraban", user["id"])
        return send(chat, wheel_status_text(nw), keyboard=wheel_inline_keyboard(nw, True, int(chat) < 0))
    if data and data.startswith("adm_"):
        if not is_staff(user):
            return api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "Ruxsat yo'q", "show_alert": True})
        api("answerCallbackQuery", {"callback_query_id": cb["id"]})
        if data == "adm_stats":
            return send_owner_stats(chat, user)
        if data == "adm_top":
            return send_top10(chat)
        if data == "adm_konkurs":
            return send_konkurs(chat, True)
        if data == "adm_reflog":
            return send_reflog(chat)
        if data == "adm_klan":
            return send_clans(chat, True)
        if data == "adm_vip":
            if not is_owner(user):
                return send(chat, "❌ VIP bo'limi faqat Owner uchun!")
            return send_vip_list(chat)
        if data == "adm_list":
            return send_admin_list(chat)
        if data == "adm_ask_xabar":
            if not is_owner(user):
                return send(chat, "❌ Faqat Owner uchun!")
            OWNER_STATE[user["id"]] = "await_xabar"
            return send(chat, "📣 <b>Hammaga yuboriladigan xabar matnini yozing</b> (bekor qilish uchun: <code>/bekor</code>).\nBu xabar botga HAM, ARCO Watch SMS ga HAM boradi!")
        if data == "adm_ask_konkurs":
            if not is_owner(user):
                return send(chat, "❌ Faqat Owner uchun!")
            OWNER_STATE[user["id"]] = "await_konkurs"
            return send(chat, "🎉 <b>Haftalik konkurs matnini yozing!</b>\nFormat: <code>Konkurs nomi | Mukofot | Kun soni</code>\nYoki oddiy matn yozsangiz ham barchaga e'lon qilinadi (bekor: <code>/bekor</code>).")
        if data == "jr_toggle":
            if not is_staff(user):
                return api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "Faqat Admin/Owner!", "show_alert": True})
            new_cfg = set_auto_approve_cfg(enabled=not is_auto_approve_on(), by_id=user["id"], push_fb=True)
            api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "✅ Avto-qabul YOQILDI!" if new_cfg["enabled"] else "⏸ Avto-qabul O'CHIRILDI"})
            return send_zayavka_panel(chat)
        if data == "jr_notify_toggle":
            if not is_staff(user):
                return api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "Faqat Admin/Owner!", "show_alert": True})
            cur_n = get_auto_approve_cfg()["notify"]
            new_cfg = set_auto_approve_cfg(notify=not cur_n, by_id=user["id"], push_fb=True)
            api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "🔔 Xabarnoma ON" if new_cfg["notify"] else "🔕 Xabarnoma OFF"})
            return send_zayavka_panel(chat)
        if data == "jr_clean_join_toggle":
            if not is_staff(user):
                return api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "Faqat Admin/Owner!", "show_alert": True})
            cur_cj = get_auto_approve_cfg()["clean_join"]
            new_cfg = set_auto_approve_cfg(clean_join=not cur_cj, by_id=user["id"], push_fb=True)
            api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "🧹 Chat tozalash ON" if new_cfg["clean_join"] else "⏸ Chat tozalash OFF"})
            return send_zayavka_panel(chat)
        if data == "jr_clean_sms_toggle":
            if not is_staff(user):
                return api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "Faqat Admin/Owner!", "show_alert": True})
            cur_cs = get_auto_approve_cfg()["clean_sms"]
            new_cfg = set_auto_approve_cfg(clean_sms=not cur_cs, by_id=user["id"], push_fb=True)
            api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "🗑️ SMS tozalash ON" if new_cfg["clean_sms"] else "⏸ SMS tozalash OFF"})
            return send_zayavka_panel(chat)
        if data and (data.startswith("jr_ok:") or data.startswith("jr_no:")):
            if not is_staff(user):
                return api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "Faqat Admin/Owner!", "show_alert": True})
            parts_cb = data.split(":")
            if len(parts_cb) == 3:
                act_cb, ch_s, u_s = parts_cb
                try:
                    ch_i, u_i = int(ch_s), int(u_s)
                    if act_cb == "jr_ok":
                        r = api("approveChatJoinRequest", {"chat_id": ch_i, "user_id": u_i})
                        if r.get("ok"):
                            record_jr_stat(ch_i, ch_s, "approved")
                            api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "✅ Zayavka qabul qilindi!"})
                            sr = api("sendMessage", {"chat_id": chat, "text": f"✅ Zayavka qabul qilindi! (ID: <code>{u_i}</code>)", "parse_mode": "HTML"})
                            if get_auto_approve_cfg().get("clean_sms") and isinstance(sr, dict) and sr.get("ok"):
                                _delete_later(chat, (sr.get("result") or {}).get("message_id"), 2.0)
                        else:
                            api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": str(r.get("description") or "Xato")[:100], "show_alert": True})
                    else:
                        r = api("declineChatJoinRequest", {"chat_id": ch_i, "user_id": u_i})
                        record_jr_stat(ch_i, ch_s, "declined")
                        api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "❌ Zayavka rad etildi!"})
                        send(chat, f"❌ Zayavka rad etildi! (ID: <code>{u_i}</code>)")
                except Exception as e:
                    api("answerCallbackQuery", {"callback_query_id": cb["id"], "text": str(e)[:100], "show_alert": True})
            return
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
                    "👑 <b>OWNER FULL BUYRUQLAR:</b>\n\n"
                    "• <code>/ban ID</code> (yoki reply) — Telegram + O'yin ban\n"
                    "• <code>/unban ID</code> — bandan chiqarish\n"
                    "• <code>/mute ID [daqiqa]</code> (0=doimiy, reply ham ishlaydi)\n"
                    "• <code>/unmute ID</code> — mutdan chiqarish\n"
                    "• <code>/del</code> (xabarga reply) — xabarni o'chirish\n"
                    "• <code>/deluser ID</code> — foydalanuvchini butunlay o'chirish\n"
                    "• <code>/setver 50 [havola] [izoh]</code> — barchaga Obnovleniya\n"
                    "• <code>/addcoin ID SUM</code> · <code>/subcoin ID SUM</code> · <code>/zero ID</code>\n"
                    "• <code>/givecoin ID SUM</code> · <code>/takecoin ID SUM</code> · <code>/zerocoin ID</code>\n"
                    "• <code>/giveaura ID SUM</code> · <code>/resetuser ID</code>\n"
                    "• <code>/xabar Matn</code> · <code>/sms Matn</code> · <code>/event x2|x3|x5|off</code>\n"
                    "• <code>/promo KOD SUMMA LIMIT</code> · <code>/konkurs boshla|tugat</code>\n"
                    "• <code>/addadmin ID</code> · <code>/deladmin ID</code> · <code>/givevip ID [tema]</code> · <code>/delvip ID [tema]</code>\n"
                    "• <code>/find @user</code> · <code>/reflog</code> · <code>/stats</code> · <code>/db</code> · <code>/owner</code>",
                )
            return send(
                chat,
                "🛡️ <b>ADMIN BUYRUQLARI (VIP yopiq):</b>\n\n"
                "• <code>/find @user_yoki_ID</code> — o'yinchini qidirish\n"
                "• <code>/reflog</code> — kim kimni qo'shganini ko'rish\n"
                "• <code>/konkurs</code> — konkurs Top-10\n"
                "• <code>/bonus ID SUM</code> — kichik bonus (max 50,000, 10d cooldown)\n"
                "• <code>/energy ID</code> — energiyasini 100% to'ldirish\n"
                "• <code>/ban ID</code> / <code>/unban ID</code>\n"
                "• <code>/mute ID [daq]</code> / <code>/unmute ID</code> / <code>/del</code> (reply)\n"
                "• <code>/top</code> · <code>/stats</code> · <code>/admins</code>\n"
                "<i>VIP, Stars, rassilka, o'chirish va obnovleniya faqat Owner vakolatida.</i>",
            )
    return api("answerCallbackQuery", {"callback_query_id": cb["id"]})


def handle(update):
    if update.get("chat_join_request"):
        return handle_chat_join_request(update["chat_join_request"])
    if update.get("pre_checkout_query"):
        return handle_pre_checkout(update["pre_checkout_query"])
    if update.get("callback_query"):
        return handle_callback(update["callback_query"])
    msg = update.get("message") or {}
    user = msg.get("from")
    chat_obj = msg.get("chat") or {}
    chat_type = chat_obj.get("type")
    chat = chat_obj.get("id")
    if not chat:
        return
    # Instant cleanup of "X joined / X left / join request accepted" service messages in groups/supergroups
    if chat_type in ("group", "supergroup") and (msg.get("new_chat_members") or msg.get("left_chat_member")):
        if get_auto_approve_cfg().get("clean_join", True):
            mid_svc = msg.get("message_id")
            if mid_svc:
                api("deleteMessage", {"chat_id": chat, "message_id": mid_svc})
        return
    text = (msg.get("text") or msg.get("caption") or "").strip()
    sender_chat = msg.get("sender_chat") or {}
    is_anon_group = (
        chat_type in ("group", "supergroup")
        and (
            (sender_chat.get("id") and sender_chat.get("id") == chat)
            or (user and user.get("id") == 1087968824)
        )
    )
    if not user and not is_anon_group:
        return

    # ---------- Guruh / Superguruh buyruqlari va moderatsiyasi ----------
    if chat_type in ("group", "supergroup"):
        grp_staff = is_anon_group or (user and is_staff(user))
        if not grp_staff and user and (is_banned(user["id"]) or is_muted(user["id"])):
            api("deleteMessage", {"chat_id": chat, "message_id": msg.get("message_id")})
            return
        if not text.startswith("/"):
            return
        g_parts = text.split()
        tok0 = g_parts[0].lower().lstrip("/")
        if "@" in tok0:
            raw_g, target_bot = tok0.split("@", 1)
            if BOT_NAME and target_bot != BOT_NAME.lower():
                return
        else:
            raw_g = tok0
        g_alias = {
            "oyin": "play", "game": "play",
            "balance": "balans", "bal": "balans", "tangalar": "balans", "hisob": "balans",
            "profil": "profile", "me": "profile",
            "reyting": "top", "leaderboard": "top", "rating": "top",
            "android": "apk", "ios": "ipa", "iphone": "ipa",
            "pc": "exe", "windows": "exe", "komp": "exe",
            "yuklab": "download", "yuklash": "download", "app": "download", "ilova": "download", "skachat": "download", "dl": "download",
            "versiya": "version", "yangilanish": "version", "update": "version",
            "tema": "vip", "temalar": "vip", "themes": "vip", "shop": "vip", "dokon": "vip",
            "ajdarho": "dragon", "inferno": "dragon",
            "tolov": "stars", "narx": "stars",
            "wheel": "baraban", "ruletka": "baraban", "giveaway": "baraban", "random": "baraban",
            "contest": "konkurs", "klanlar": "klan", "clan": "klan", "clans": "klan",
            "referal": "ref", "taklif": "ref", "link": "ref",
            "kanal": "channel", "kanallar": "channel", "community": "channel",
            "qollanma": "guide", "savol": "faq",
            "qoida": "rules", "qoidalar": "rules",
            "myid": "id", "adminlar": "admins",
            "aloqa": "support", "ega": "support",
            "yordam": "help", "commands": "help", "buyruqlar": "help",
            "about": "info", "haqida": "info",
            "stat": "stats", "statistika": "stats",
            "avto": "zayavka", "auto": "zayavka", "joinreq": "zayavka", "zayavkalar": "zayavka", "avtoqabul": "zayavka",
        }
        g_cmd = g_alias.get(raw_g, raw_g)
        if user and not is_anon_group:
            try:
                register(user)
            except Exception:
                pass
        # --- Hammaga ochiq guruh buyruqlari ---
        if g_cmd in ("start", "play"):
            dl = get_download_links()
            return send(
                chat,
                f"🎮 <b>ARCO COIN v{html.escape(dl['ver'])}</b>\n\n"
                "👇 O'yinni ochish yoki telefon/kompyuterga yuklab olish uchun tugmani bosing:",
                button=True,
            )
        if g_cmd == "balans":
            return send_balance(chat, user, is_anon=is_anon_group)
        if g_cmd == "profile":
            if is_anon_group or not user or user.get("id") == 1087968824:
                return send_balance(chat, user, is_anon=True)
            return send_profile(chat, user)
        if g_cmd == "top":
            return send_top10(chat)
        if g_cmd in ("apk", "ipa", "exe", "version", "download"):
            return send_download(chat, "all" if g_cmd == "download" else g_cmd)
        if g_cmd == "vip":
            return send_vip_shop(chat)
        if g_cmd == "dragon":
            return send_dragon_info(chat)
        if g_cmd == "stars":
            return send_stars_info(chat)
        if g_cmd == "baraban":
            sub = g_parts[1].lower() if len(g_parts) > 1 else ""
            if sub in ("boshla", "start", "new", "ochish") and grp_staff:
                raw = text.split(None, 2)[2].strip() if len(g_parts) > 2 else ""
                bits = [x.strip() for x in raw.split("|")] if raw else []
                prize = bits[0] if bits and bits[0] else "10,000,000 $ARCO"
                title = bits[1] if len(bits) > 1 and bits[1] else "🎄 Yangi Yil Katta Baraban"
                nw = open_new_wheel(prize, title, OWNER_ID if is_anon_group else user["id"])
                return send(chat, wheel_status_text(nw), keyboard=wheel_inline_keyboard(nw, True, True))
            if sub in ("aylantir", "spin", "go", "roll") and grp_staff:
                return start_wheel_spin_async(chat, True)
            return send_wheel(chat, bool(grp_staff))
        if g_cmd == "konkurs":
            return send_konkurs(chat, bool(grp_staff))
        if g_cmd == "klan":
            return send_clans(chat, bool(grp_staff))
        if g_cmd == "ref":
            if is_anon_group or not user or user.get("id") == 1087968824:
                return send(chat, f"🔗 Shaxsiy taklif havolangizni olish uchun botga o'ting: https://t.me/{BOT_NAME or 'musiqatashabot'}?start=ref")
            one = count("SELECT COUNT(*) FROM users WHERE ref_by=?", user["id"])
            two = count("SELECT COUNT(*) FROM users WHERE ref_by IN (SELECT id FROM users WHERE ref_by=?)", user["id"])
            return send(chat, f"👥 1-daraja: <b>{one}</b> (10%) · 2-daraja: <b>{two}</b> (5%)\n🔗 https://t.me/{BOT_NAME or 'musiqatashabot'}?start=ref_{user['id']}")
        if g_cmd == "channel":
            return send(chat, "📢 Rasmiy kanallar:\n" + "\n".join(f"https://t.me/{c}" for c in REQUIRED), button=True)
        if g_cmd == "guide":
            row = db.execute("SELECT v FROM kv WHERE k='guide'").fetchone()
            if row:
                cid, mid = json.loads(row[0])
                if api("copyMessage", {"chat_id": chat, "from_chat_id": cid, "message_id": mid}).get("ok"):
                    return
            return send(chat, f"📖 Qo'llanma: <code>/faq</code> yoki <code>/help</code>\n🆘 Savol: @{OWNER_USERNAME}", button=True)
        if g_cmd == "faq":
            return send_faq(chat)
        if g_cmd == "rules":
            return send_rules(chat)
        if g_cmd == "info":
            return send_about(chat)
        if g_cmd == "support":
            return send(chat, f"📩 Savol, hamkorlik yoki VIP to'lov bo'yicha:\n👑 Owner: @{OWNER_USERNAME}\n🤖 Bot: @{BOT_NAME or 'musiqatashabot'}", button=True)
        if g_cmd == "id":
            uid_txt = "Anonim Admin" if is_anon_group else f"<code>{user['id']}</code>"
            return send(chat, f"🆔 Sizning ID: {uid_txt}\n💬 Guruh ID: <code>{chat}</code>")
        if g_cmd == "admins":
            return send_admin_list(chat)
        if g_cmd == "help":
            return send_help(chat, is_group=True, staff_flag=bool(grp_staff))
        # --- Staff (Owner / Admin / Anon Admin) moderatsiya ---
        if not grp_staff:
            return
        if g_cmd == "zayavka":
            if not grp_staff:
                return
            if len(g_parts) >= 2:
                sub_gz = g_parts[1].lower()
                if sub_gz in ("on", "yoq", "1", "true"):
                    set_auto_approve_cfg(enabled=True, by_id=(user["id"] if user else OWNER_ID), push_fb=True)
                elif sub_gz in ("off", "ochir", "0", "false"):
                    set_auto_approve_cfg(enabled=False, by_id=(user["id"] if user else OWNER_ID), push_fb=True)
            return send_zayavka_panel(chat)
        if g_cmd == "stats":
            stat_u = user if (user and not is_anon_group) else {"id": OWNER_ID, "username": OWNER_USERNAME, "first_name": "Owner"}
            return send_owner_stats(chat, stat_u)
        if g_cmd == "del":
            rep = msg.get("reply_to_message")
            if rep and rep.get("message_id"):
                api("deleteMessage", {"chat_id": chat, "message_id": rep["message_id"]})
            api("deleteMessage", {"chat_id": chat, "message_id": msg.get("message_id")})
            return
        by_id = str(OWNER_ID if is_anon_group else user["id"])
        if g_cmd == "ban":
            tid, _ = resolve_target_uid(msg, g_parts)
            if not tid:
                return send(chat, "ℹ️ Ishlatish: xabarga reply qilib <code>/ban</code> yoki <code>/ban ID</code>")
            if tid == OWNER_ID or (str(tid) in get_admin_ids() and not (is_anon_group or is_owner(user))):
                return send(chat, "❌ Owner/Adminni bloklab bo'lmaydi.")
            db.execute("REPLACE INTO bans VALUES(?,?)", (tid, int(time.time())))
            db.commit()
            fb_put(f"banned/{tid}", {"by": by_id, "at": int(time.time() * 1000)})
            api("banChatMember", {"chat_id": chat, "user_id": tid})
            return send(chat, f"🚫 ID <code>{tid}</code> guruh + bot + o'yinda bloklandi!")
        if g_cmd == "unban":
            tid, _ = resolve_target_uid(msg, g_parts)
            if not tid:
                return send(chat, "ℹ️ Ishlatish: <code>/unban ID</code> yoki reply")
            db.execute("DELETE FROM bans WHERE user_id=?", (tid,))
            db.commit()
            fb_delete(f"banned/{tid}")
            api("unbanChatMember", {"chat_id": chat, "user_id": tid, "only_if_banned": True})
            return send(chat, f"✅ ID <code>{tid}</code> blokdan chiqarildi!")
        if g_cmd == "mute":
            tid, arg_i = resolve_target_uid(msg, g_parts)
            if not tid:
                return send(chat, "ℹ️ Ishlatish: reply <code>/mute [daqiqa]</code> yoki <code>/mute ID [daqiqa]</code>")
            if tid == OWNER_ID or (str(tid) in get_admin_ids() and not (is_anon_group or is_owner(user))):
                return send(chat, "❌ Owner/Adminni mut qilib bo'lmaydi.")
            mins = int(g_parts[arg_i]) if len(g_parts) > arg_i and g_parts[arg_i].isdigit() else 60
            set_mute_user(tid, mins, int(by_id))
            until_date = int(time.time()) + mins * 60 if mins > 0 else 0
            perms = {
                "can_send_messages": False,
                "can_send_audios": False,
                "can_send_documents": False,
                "can_send_photos": False,
                "can_send_videos": False,
                "can_send_video_notes": False,
                "can_send_voice_notes": False,
                "can_send_polls": False,
                "can_send_other_messages": False,
                "can_add_web_page_previews": False,
            }
            api("restrictChatMember", {"chat_id": chat, "user_id": tid, "permissions": perms, "until_date": until_date})
            label = f"{mins} daqiqaga" if mins > 0 else "doimiy"
            return send(chat, f"🔇 ID <code>{tid}</code> {label} mut qilindi (guruh + o'yin)!")
        if g_cmd == "unmute":
            tid, _ = resolve_target_uid(msg, g_parts)
            if not tid:
                return send(chat, "ℹ️ Ishlatish: <code>/unmute ID</code> yoki reply")
            clear_mute_user(tid)
            perms = {
                "can_send_messages": True,
                "can_send_audios": True,
                "can_send_documents": True,
                "can_send_photos": True,
                "can_send_videos": True,
                "can_send_video_notes": True,
                "can_send_voice_notes": True,
                "can_send_polls": True,
                "can_send_other_messages": True,
                "can_add_web_page_previews": True,
            }
            api("restrictChatMember", {"chat_id": chat, "user_id": tid, "permissions": perms})
            return send(chat, f"🔊 ID <code>{tid}</code> mutdan chiqarildi!")
        return

    if not user:
        return
    if chat_type != "private":
        return
    if msg.get("successful_payment"):
        register(user)
        return handle_successful_payment(chat, user, msg["successful_payment"])
    if not is_staff(user) and is_banned(user["id"]):
        return
    if not text:
        return
    parts = text.split()
    raw_cmd = MENU.get(text) or parts[0].lower().split("@")[0].lstrip("/")
    cmd_alias = {
        "statistika": "stats",
        "stat": "stats",
        "konkurslar": "konkurs",
        "xabarlar": "xabar",
        "rassilka": "xabar",
        "elonyubor": "xabar",
        "bekor": "cancel",
        "zero": "zerocoin",
        "addcoin": "givecoin",
        "subcoin": "takecoin",
        "deleteuser": "deluser",
        "oyin": "play", "game": "play",
        "balance": "balans", "bal": "balans", "tangalar": "balans", "hisob": "balans",
        "profil": "profile", "me": "profile",
        "reyting": "top", "leaderboard": "top", "rating": "top",
        "android": "apk", "ios": "ipa", "iphone": "ipa",
        "pc": "exe", "windows": "exe", "komp": "exe",
        "yuklab": "download", "yuklash": "download", "app": "download", "ilova": "download", "skachat": "download", "dl": "download",
        "versiya": "version", "yangilanish": "version", "update": "version",
        "tema": "vip", "temalar": "vip", "themes": "vip", "shop": "vip", "dokon": "vip",
        "ajdarho": "dragon", "inferno": "dragon",
        "tolov": "stars", "narx": "stars",
        "wheel": "baraban", "ruletka": "baraban", "giveaway": "baraban", "random": "baraban",
        "contest": "konkurs", "referal": "ref", "taklif": "ref", "link": "ref",
        "kanal": "channel", "kanallar": "channel", "community": "channel",
        "savol": "faq", "qoida": "rules", "qoidalar": "rules",
        "myid": "id", "adminlar": "admins", "aloqa": "support", "ega": "support",
        "yordam": "help", "commands": "help", "buyruqlar": "help",
        "about": "info", "haqida": "info",
    }
    cmd = cmd_alias.get(raw_cmd, raw_cmd)
    ref = None
    if cmd == "start" and len(parts) > 1 and re.fullmatch(r"ref_\d{1,15}", parts[1]):
        ref = int(parts[1][4:])
    new = register(user, ref)
    if new and ref:
        threading.Thread(target=fb_register_referral, args=(user["id"], ref), daemon=True).start()
    if ref is not None:
        threading.Thread(target=record_and_notify_ref, args=(user, ref, new), daemon=True).start()
    # Owner interaktiv kutish holati (xabar / konkurs)
    if is_owner(user) and user["id"] in OWNER_STATE and cmd not in MENU.values() and not text.startswith("/"):
        st = OWNER_STATE.pop(user["id"])
        if st == "await_xabar":
            push_global_sms("👑 ARCO E'LON", text, "xabar")
            return run_broadcast(chat, text=f"👑 <b>ARCO COIN E'LON:</b>\n\n{html.escape(text)}")
        if st == "await_konkurs":
            bits = [x.strip() for x in text.split("|")]
            title = bits[0] if bits and bits[0] else "Haftalik Konkurs"
            prize = bits[1] if len(bits) > 1 and bits[1] else "10,000,000 $ARCO"
            try:
                days = max(1, min(30, int(bits[2]))) if len(bits) > 2 else 7
            except Exception:
                days = 7
            now_ms = int(time.time() * 1000)
            c_obj = {"active": True, "title": title, "prize": prize, "startedAt": now_ms, "endAt": now_ms + days * 86400 * 1000}
            save_contest_data(c_obj)
            push_global_sms(f"🎉 {title}", f"Mukofot: {prize} · Muddat: {days} kun! Do'stlarni taklif qiling!", "konkurs")
            msg_b = f"🎉 <b>YANGI KONKURS E'LON QILINDI!</b>\n\n📌 <b>{html.escape(title)}</b>\n🎁 Mukofot: <b>{html.escape(prize)}</b>\n⏳ Muddat: <b>{days} kun</b>\n\n👇 Do'stlaringizni taklif qilib g'olib bo'ling!\n🔗 https://t.me/{BOT_NAME}?start=ref_ID"
            return run_broadcast(chat, text=msg_b)
    if not is_staff(user):
        missing = missing_channels(user["id"])
        if missing:
            return ask_subscribe(chat, missing)

    if cmd == "cancel" and is_owner(user):
        OWNER_STATE.pop(user["id"], None)
        return send(chat, "✅ Bekor qilindi.")
    if cmd == "start":
        arg = parts[1].lower() if len(parts) > 1 else ""
        if arg.startswith("vip_"):
            tid_v = _resolve_vip_theme(arg[4:])
            if tid_v:
                return send_vip_invoice(chat, user["id"], tid_v)
            return send_vip_shop(chat)
        if arg == "vip":
            return send_vip_shop(chat)
        if arg in ("baraban", "wheel"):
            return send_wheel(chat, is_staff(user))
        if arg in ("apk", "ipa", "exe", "download"):
            return send_download(chat, "all" if arg == "download" else arg)
        welcome(chat, user)
    elif cmd == "play":
        send(chat, "🎮 O'yinni ochish uchun pastdagi tugmani bosing:", button=True)
    elif cmd == "balans":
        send_balance(chat, user)
    elif cmd in ("apk", "ipa", "exe", "version", "download"):
        send_download(chat, "all" if cmd == "download" else cmd)
    elif cmd == "dragon":
        send_dragon_info(chat)
    elif cmd == "stars":
        send_stars_info(chat)
    elif cmd == "faq":
        send_faq(chat)
    elif cmd == "rules":
        send_rules(chat)
    elif cmd == "info":
        send_about(chat)
    elif cmd == "support":
        send(chat, f"📩 Savol, hamkorlik yoki VIP to'lov bo'yicha:\n👑 Owner: @{OWNER_USERNAME}\n🤖 Bot: @{BOT_NAME or 'musiqatashabot'}", button=True)
    elif cmd == "id":
        send(chat, f"🆔 Sizning Telegram ID: <code>{user['id']}</code>")
    elif cmd == "vip":
        if len(parts) > 1:
            tid_v = _resolve_vip_theme(parts[1])
            if tid_v:
                return send_vip_invoice(chat, user["id"], tid_v)
        send_vip_shop(chat)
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
        send_help(chat, is_group=False, staff_flag=is_staff(user))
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
    # ---------- Konkurs & Statistika ----------
    elif cmd == "baraban":
        sub = parts[1].lower() if len(parts) > 1 else ""
        if sub in ("boshla", "start", "new", "ochish", "elon") and is_staff(user):
            raw = text.split(None, 2)[2].strip() if len(parts) > 2 else ""
            bits = [x.strip() for x in raw.split("|")] if raw else []
            prize = bits[0] if bits and bits[0] else "10,000,000 $ARCO"
            title = bits[1] if len(bits) > 1 and bits[1] else "🎄 Yangi Yil Katta Baraban"
            nw = open_new_wheel(prize, title, user["id"])
            if sub == "elon":
                push_global_sms(title, f"Mukofot: {prize} · 15s Katta Barabanga qo'shiling!", "konkurs")
                return run_broadcast(chat, text=wheel_status_text(nw) + f"\n\n👇 Botda: https://t.me/{BOT_NAME or 'musiqatashabot'}?start=baraban")
            return send(chat, wheel_status_text(nw), keyboard=wheel_inline_keyboard(nw, True, False))
        if sub in ("aylantir", "spin", "go", "roll") and is_staff(user):
            return start_wheel_spin_async(chat, True)
        send_wheel(chat, is_staff(user))
    elif cmd == "konkurs":
        sub = parts[1].lower() if len(parts) > 1 else ""
        if sub in ("boshla", "elon", "e'lon", "start", "new") and is_owner(user):
            raw = text.split(None, 2)[2].strip() if len(parts) > 2 else ""
            if not raw:
                OWNER_STATE[user["id"]] = "await_konkurs"
                return send(chat, "🎉 Konkurs matnini yozing:\n<code>Nomi | Mukofot | Kun soni</code>\n(Bekor qilish: <code>/bekor</code>)")
            bits = [x.strip() for x in raw.split("|")]
            title = bits[0] or "Haftalik Konkurs"
            prize = bits[1] if len(bits) > 1 and bits[1] else "10,000,000 $ARCO"
            try:
                days = max(1, min(30, int(bits[2]))) if len(bits) > 2 else 7
            except Exception:
                days = 7
            now_ms = int(time.time() * 1000)
            c_obj = {"active": True, "title": title, "prize": prize, "startedAt": now_ms, "endAt": now_ms + days * 86400 * 1000}
            save_contest_data(c_obj)
            nw = open_new_wheel(prize, title, user["id"])
            push_global_sms(f"🎉 {title}", f"Mukofot: {prize} · 15s Katta Barabanga qo'shiling!", "konkurs")
            return run_broadcast(chat, text=f"🎉 <b>YANGI KONKURS + KATTA BARABAN E'LON QILINDI!</b>\n\n📌 <b>{html.escape(title)}</b>\n🎁 Mukofot: <b>{html.escape(prize)}</b>\n⏳ Muddat: <b>{days} kun</b> · 🎡 <b>15s Random Baraban ochildi!</b>\n\nQo'shilish uchun botda <code>/baraban</code> yoki o'yindagi Omad bo'limiga kiring!")
        if sub in ("tugat", "stop", "end", "yakun") and is_owner(user):
            c = get_contest_data()
            started = int(c.get("startedAt") or 0) // 1000 if int(c.get("startedAt") or 0) > 1e12 else int(c.get("startedAt") or 0)
            winners = get_ref_leaderboard(started, 3) if started > 0 else get_ref_leaderboard(0, 3)
            c["active"] = False
            save_contest_data(c)
            wl = "\n".join(f"{['🥇','🥈','🥉'][i]} {html.escape(w[1])} (ID:<code>{w[0]}</code>) — <b>{w[3]} ta</b>" for i, w in enumerate(winners)) or "<i>G'oliblar yo'q</i>"
            push_global_sms("🏆 Konkurs yakunlandi!", f"{c.get('title','Konkurs')} tugadi! G'oliblar aniqlandi.", "konkurs")
            return send(chat, f"🏆 <b>KONKURS YAKUNLANDI!</b>\n\n{wl}")
        return send_konkurs(chat, is_staff(user))
    # ---------- Admin & Owner buyruqlari ----------
    elif cmd in ("admin", "panel", "owner") and is_staff(user):
        title = "👑 <b>OWNER FULL PANEL</b>" if is_owner(user) else "🛡️ <b>ADMIN PANEL</b>"
        send(chat, f"{title}\nKerakli bo'limni tanlang:", keyboard=admin_inline_keyboard(is_owner(user)))
    elif cmd in ("stats", "stat") and is_staff(user):
        send_owner_stats(chat, user)
    elif cmd == "reflog" and is_staff(user):
        send_reflog(chat)
    elif cmd in ("klan", "klanlar", "clan", "clans"):
        send_clans(chat, is_staff(user))
    elif cmd == "bonus" and is_staff(user):
        if len(parts) < 3 or not re.fullmatch(r"\d{3,20}", parts[1]) or not re.fullmatch(r"\d{1,9}", parts[2]):
            return send(chat, "ℹ️ Ishlatish: <code>/bonus ID SUMMA</code> (Admin max 50,000)")
        tid_b, amt = parts[1], int(parts[2])
        if not is_owner(user):
            if amt > 50000:
                return send(chat, "❌ Admin maksimum <b>50,000 $ARCO</b> bonus bera oladi.")
            last_cd = ADMIN_BONUS_CD.get(user["id"], 0)
            if time.time() - last_cd < 600:
                return send(chat, f"⏳ Keyingi admin bonusga: <b>{fmt_time(600 - (time.time() - last_cd))}</b>")
            ADMIN_BONUS_CD[user["id"]] = time.time()
        fb_put(f"owner_adjustments/{tid_b}", {"mode": "add", "amount": amt, "by": str(user["id"]), "at": int(time.time() * 1000)})
        send(chat, f"🎁 ID <code>{tid_b}</code> ga <b>+{fmt(amt)} $ARCO</b> bonus yuborildi!")
    elif cmd == "energy" and is_staff(user):
        if len(parts) < 2 or not re.fullmatch(r"\d{3,20}", parts[1]):
            return send(chat, "ℹ️ Ishlatish: <code>/energy ID</code>")
        fb_put(f"owner_adjustments/{parts[1]}", {"mode": "energy", "amount": 100, "by": str(user["id"]), "at": int(time.time() * 1000)})
        send(chat, f"⚡ ID <code>{parts[1]}</code> energiyasi 100% ga to'ldirildi!")
    elif cmd == "admins" and is_staff(user):
        send_admin_list(chat)
    elif cmd == "givevip" and is_owner(user):
        # Qabul qiladi: /givevip ID | /givevip ID tema_id | /givevip ID 80 | /givevip 80 ID
        tid_user = None
        theme_id = "admin_royal"
        if len(parts) >= 3:
            a1, a2 = parts[1], parts[2]
            if re.fullmatch(r"\d{5,20}", a1):
                tid_user = int(a1)
                resolved = _resolve_vip_theme(a2)
                if not resolved:
                    return send(chat, "❌ Tema yoki Stars narxi topilmadi.\nMavjud: " + ", ".join(f"<code>{k}</code>({v['stars']}⭐)" for k, v in VIP_CATALOG.items()))
                theme_id = resolved
            elif re.fullmatch(r"\d{5,20}", a2):
                resolved = _resolve_vip_theme(a1)
                if not resolved:
                    return send(chat, "❌ Tema yoki Stars narxi topilmadi.\nMavjud: " + ", ".join(f"<code>{k}</code>({v['stars']}⭐)" for k, v in VIP_CATALOG.items()))
                tid_user = int(a2)
                theme_id = resolved
        elif len(parts) == 2 and re.fullmatch(r"\d{5,20}", parts[1]):
            tid_user = int(parts[1])
        if tid_user is None:
            opts = "\n".join(f"• <code>{k}</code> — {t['name']} (<b>{t['stars']} ⭐</b>)" for k, t in VIP_CATALOG.items())
            return send(
                chat,
                "ℹ️ Ishlatish:\n"
                "• <code>/givevip ID tema_id</code>\n"
                "• <code>/givevip ID 80</code> (yoki <code>/givevip 80 ID</code>)\n\n"
                f"<b>Mavjud 12 ta tema:</b>\n{opts}",
            )
        t = VIP_CATALOG[theme_id]
        fb_delete(f"revoked_vip_themes/{tid_user}/{theme_id}")
        if theme_id == "admin_royal":
            fb_delete(f"revoked_vip/{tid_user}")
        ok = grant_vip_firebase(tid_user, t["stars"], f"owner_{user['id']}_{int(time.time())}", theme_id)
        send(chat, f"{'✅' if ok else '❌'} ID <code>{tid_user}</code> ga <b>{t['name']}</b> ({t['stars']}⭐) {'berildi!' if ok else 'yozishda xatolik!'}")
    elif cmd == "delvip" and is_owner(user):
        if len(parts) < 2 or not re.fullmatch(r"\d{3,20}", parts[1]):
            return send(chat, "ℹ️ Ishlatish: <code>/delvip ID [tema_id_yoki_stars]</code>")
        tid_user = str(parts[1])
        theme_id = _resolve_vip_theme(parts[2]) if len(parts) > 2 else "admin_royal"
        if not theme_id or theme_id not in VIP_CATALOG:
            return send(chat, "❌ Tema topilmadi. Mavjud: " + ", ".join(f"<code>{k}</code>({v['stars']}⭐)" for k, v in VIP_CATALOG.items()))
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
        banned = "🚫 Bloklangan" if is_banned(uid) else ("🔇 Mut" if is_muted(uid) else "✅ Faol")
        send(chat, f"🔍 <b>QIDIRUV NATIJASI</b>\n• ID: <code>{uid}</code>\n• Nick: @{html.escape(row[1] or '-')}\n• Rol: <b>{role}</b>\n• Ism: {html.escape(row[2] or '-')}\n• Balans: <b>{fmt(bal)} $ARCO</b> ({fmt(taps)} tap)\n• Holat: {banned}")
    elif cmd == "ban" and is_staff(user):
        tid, _ = resolve_target_uid(msg, parts)
        if not tid:
            return send(chat, "ℹ️ Ishlatish: <code>/ban 123456789</code> (yoki reply)")
        if tid == OWNER_ID:
            return send(chat, "❌ Egasini bloklab bo'lmaydi.")
        if str(tid) in get_admin_ids() and not is_owner(user):
            return send(chat, "❌ Adminni bloklab bo'lmaydi.")
        db.execute("REPLACE INTO bans VALUES(?,?)", (tid, int(time.time())))
        db.commit()
        fb_put(f"banned/{tid}", {"by": str(user["id"]), "at": int(time.time() * 1000)})
        send(chat, f"🚫 ID <code>{tid}</code> bloklandi (bot va o'yinda).")
    elif cmd == "unban" and is_staff(user):
        tid, _ = resolve_target_uid(msg, parts)
        if not tid:
            return send(chat, "ℹ️ Ishlatish: <code>/unban 123456789</code> (yoki reply)")
        db.execute("DELETE FROM bans WHERE user_id=?", (tid,))
        db.commit()
        fb_delete(f"banned/{tid}")
        send(chat, f"✅ ID <code>{tid}</code> blokdan chiqarildi.")
    elif cmd == "mute" and is_staff(user):
        tid, arg_i = resolve_target_uid(msg, parts)
        if not tid:
            return send(chat, "ℹ️ Ishlatish: <code>/mute ID [daqiqa]</code> (0 = doimiy)")
        if tid == OWNER_ID:
            return send(chat, "❌ Egasini mut qilib bo'lmaydi.")
        if str(tid) in get_admin_ids() and not is_owner(user):
            return send(chat, "❌ Adminni mut qilib bo'lmaydi.")
        mins = int(parts[arg_i]) if len(parts) > arg_i and parts[arg_i].isdigit() else 60
        set_mute_user(tid, mins, user["id"])
        send(chat, f"🔇 ID <code>{tid}</code> mut qilindi ({f'{mins} daqiqa' if mins > 0 else 'doimiy'}).")
    elif cmd == "unmute" and is_staff(user):
        tid, _ = resolve_target_uid(msg, parts)
        if not tid:
            return send(chat, "ℹ️ Ishlatish: <code>/unmute ID</code>")
        clear_mute_user(tid)
        send(chat, f"🔊 ID <code>{tid}</code> mutdan chiqarildi.")
    elif cmd == "del" and is_staff(user):
        rep = msg.get("reply_to_message")
        if rep and rep.get("message_id"):
            api("deleteMessage", {"chat_id": chat, "message_id": rep["message_id"]})
        api("deleteMessage", {"chat_id": chat, "message_id": msg.get("message_id")})
    # ---------- Faqat OWNER buyruqlari ----------
    elif cmd == "deluser" and is_owner(user):
        tid, _ = resolve_target_uid(msg, parts)
        if not tid:
            return send(chat, "ℹ️ Ishlatish: <code>/deluser ID</code>")
        if tid == OWNER_ID:
            return send(chat, "❌ Ownerni o'chirib bo'lmaydi.")
        t_str = str(tid)
        for path in (
            f"players/{t_str}",
            f"cloud_saves/{t_str}",
            f"auth_users/{t_str}",
            f"admins/{t_str}",
            f"banned/{t_str}",
            f"muted/{t_str}",
            f"vip_grants/{t_str}",
            f"vip_themes/{t_str}",
        ):
            fb_delete(path)
        db.execute("DELETE FROM users WHERE id=?", (tid,))
        db.execute("DELETE FROM bans WHERE user_id=?", (tid,))
        db.execute("DELETE FROM mutes WHERE user_id=?", (tid,))
        db.commit()
        ADMIN_CACHE["ids"].discard(t_str)
        send(chat, f"🗑️ ID <code>{tid}</code> Firebase + Bot bazasidan butunlay o'chirildi!")
    elif cmd == "setver" and is_owner(user):
        if len(parts) < 2 or not parts[1].isdigit():
            cur = fb_get("config/app_version") or {}
            return send(
                chat,
                f"🔄 Hozirgi bulut versiyasi: <b>v{cur.get('version', '?')}</b>\n"
                "Yangilash (iOS IPA, Android APK va Windows EXE uchun): <code>/setver 52 [havola] [izoh]</code>\n"
                "Misol: <code>/setver 52 https://github.com/arco78/KANALGA-MUSIQA-TASHOVCHI-/releases/latest Yangi Liquid Glass dizayn</code>\n"
                "<i>ℹ️ Yangilanish oynasi Telegram bot va oddiy brauzerda chiqmaydi — faqat IPA, APK va EXE ilovada chiqadi.</i>",
            )
        ver_n = int(parts[1])
        def_url = "https://github.com/arco78/KANALGA-MUSIQA-TASHOVCHI-/releases/latest"
        url_v = parts[2] if len(parts) > 2 and parts[2].startswith("https://") else def_url
        note_start = 3 if (len(parts) > 2 and parts[2].startswith("https://")) else 2
        notes_v = " ".join(parts[note_start:]).strip() or "Yangi versiya chiqdi! Ilovani yangilang."
        ok = fb_put(
            "config/app_version",
            {
                "version": ver_n,
                "url": url_v,
                "ipaUrl": "https://github.com/arco78/KANALGA-MUSIQA-TASHOVCHI-/releases/latest/download/arco-coin.ipa",
                "apkUrl": "https://github.com/arco78/KANALGA-MUSIQA-TASHOVCHI-/releases/latest/download/arco-coin.apk",
                "exeUrl": "https://github.com/arco78/KANALGA-MUSIQA-TASHOVCHI-/releases/latest/download/arco-coin.exe",
                "notes": notes_v[:260],
                "at": int(time.time() * 1000),
                "by": str(user["id"]),
            },
        )
        send(chat, f"{'✅' if ok else '❌'} Obnovleniya <b>v{ver_n}</b> saqlandi — <b>iOS IPA, Android APK va Windows EXE</b> ilovalarida chiqadi (Telegram bot va oddiy brauzerda chiqmaydi).\n🔗 {html.escape(url_v)}")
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
    elif cmd in ("givecoin", "takecoin", "zerocoin", "giveaura") and is_owner(user):
        if len(parts) < 2 or not re.fullmatch(r"\d{3,20}", parts[1]):
            return send(chat, f"ℹ️ Ishlatish: <code>/{cmd} ID [SUMMA]</code>")
        tid_c = parts[1]
        amt_c = int(parts[2]) if len(parts) > 2 and re.fullmatch(r"\d{1,15}", parts[2]) else 0
        if cmd != "zerocoin" and amt_c <= 0:
            return send(chat, "❌ Musbat summa kiriting!")
        mode = "zero" if cmd == "zerocoin" else ("add" if cmd == "givecoin" else ("sub" if cmd == "takecoin" else "aura"))
        fb_put(f"owner_adjustments/{tid_c}", {"mode": mode, "amount": amt_c, "by": str(user["id"]), "at": int(time.time() * 1000)})
        send(chat, f"✅ ID <code>{tid_c}</code> uchun <b>{mode.upper()}</b> ({fmt(amt_c)}) navbatga qo'shildi!")
    elif cmd == "resetuser" and is_owner(user):
        if len(parts) < 2 or not re.fullmatch(r"\d{3,20}", parts[1]):
            return send(chat, "ℹ️ Ishlatish: <code>/resetuser ID</code>")
        tid_r = parts[1]
        fb_put(f"owner_adjustments/{tid_r}", {"mode": "zero", "amount": 0, "by": str(user["id"]), "at": int(time.time() * 1000)})
        fb_delete(f"players/{tid_r}")
        send(chat, f"♻️ ID <code>{tid_r}</code> natijasi tozalandi!")
    elif cmd == "event" and is_owner(user):
        if len(parts) < 2:
            ev = fb_get("config/event") or {"mult": 1}
            return send(chat, f"⚡ Hozirgi Event: <b>x{ev.get('mult',1)}</b>\nO'zgartirish: <code>/event x2</code> | <code>/event x3</code> | <code>/event x5</code> | <code>/event off</code>")
        v = parts[1].lower().lstrip("x")
        mult = 1 if v in ("off", "0", "1") else max(1, min(10, int(v))) if v.isdigit() else 1
        fb_put("config/event", {"mult": mult, "at": int(time.time() * 1000), "by": str(user["id"])})
        push_global_sms(f"⚡ EVENT x{mult}!", "Hamma taplar x" + str(mult) + " bo'ldi!" if mult > 1 else "Event tugadi, oddiy rejim.", "event")
        send(chat, f"✅ Global Event: <b>x{mult}</b> (barcha o'yinchilar va ARCO Watch SMS ga yuborildi)!")
    elif cmd == "promo" and is_owner(user):
        if len(parts) < 4 or not re.fullmatch(r"[A-Za-z0-9_-]{3,24}", parts[1]) or not parts[2].isdigit() or not parts[3].isdigit():
            return send(chat, "ℹ️ Ishlatish: <code>/promo KOD SUMMA LIMIT</code>\nMisol: <code>/promo ARCO2026 50000 100</code>")
        code = parts[1].upper()
        rew, lim = int(parts[2]), max(1, int(parts[3]))
        fb_put(f"config/promos/{code}", {"code": code, "reward": rew, "limit": lim, "used": 0, "at": int(time.time() * 1000)})
        push_global_sms(f"🎁 Promo kod: {code}", f"+{fmt(rew)} $ARCO! Faqat {lim} kishi uchun!", "promo")
        send(chat, f"✅ Promo kod <code>{code}</code> yaratildi: <b>+{fmt(rew)} $ARCO</b> ({lim} ta joy)!")
    elif cmd == "sms" and is_owner(user):
        body = text.split(None, 1)[1].strip() if len(parts) > 1 else ""
        if not body:
            return send(chat, "ℹ️ Ishlatish: <code>/sms Xabar matni</code>")
        push_global_sms("👑 ARCO SMS", body, "sms")
        send(chat, "✅ Xabar barcha foydalanuvchilarning ARCO Watch SMS ga yuborildi!")
    elif cmd in ("send", "broadcast", "xabar") and is_owner(user):
        reply = msg.get("reply_to_message")
        body = text.split(None, 1)[1].strip() if len(parts) > 1 else ""
        if reply:
            return run_broadcast(chat, from_chat=reply["chat"]["id"], from_msg_id=reply["message_id"])
        if body:
            push_global_sms("👑 ARCO E'LON", body, "xabar")
            return run_broadcast(chat, text=f"👑 <b>ARCO COIN E'LON:</b>\n\n{html.escape(body)}")
        OWNER_STATE[user["id"]] = "await_xabar"
        send(chat, "📣 <b>Xabar matnini yozing</b> — keyingi yozgan xabaringiz HAMMA o'yinchilarga (bot + ARCO Watch SMS) boradi!\n(Bekor qilish: <code>/bekor</code>)")
    elif cmd in ("zayavka", "avto", "auto", "joinreq", "zayavkalar", "avtoqabul") and is_staff(user):
        if len(parts) >= 2:
            sub_z = parts[1].lower()
            if sub_z in ("on", "yoq", "1", "true", "start"):
                set_auto_approve_cfg(enabled=True, by_id=user["id"], push_fb=True)
                send(chat, "✅ <b>Avto Zayavka Qabul YOQILDI!</b>\nEndi bot admin bo'lgan barcha chat/kanallarda zayavkalar <b>srazu</b> qabul qilinadi.")
            elif sub_z in ("off", "ochir", "0", "false", "stop"):
                set_auto_approve_cfg(enabled=False, by_id=user["id"], push_fb=True)
                send(chat, "⏸ <b>Avto Zayavka Qabul O'CHIRILDI!</b>\nEndi har bir zayavka sizga tugma bilan keladi.")
            elif sub_z == "notify" and len(parts) >= 3:
                nv = parts[2].lower() in ("on", "yoq", "1", "true")
                set_auto_approve_cfg(notify=nv, by_id=user["id"], push_fb=True)
                send(chat, "🔔 Owner zayavka xabarnomasi <b>YOQILDI</b>!" if nv else "🔕 Owner zayavka xabarnomasi <b>O'CHIRILDI</b>!")
            elif sub_z in ("clean", "tozala", "del") and len(parts) >= 3:
                cv = parts[2].lower() in ("on", "yoq", "1", "true")
                set_auto_approve_cfg(clean_join=cv, clean_sms=cv, by_id=user["id"], push_fb=True)
                send(chat, "🧹 Chat keldi/ketdi va zayavka SMS avto-tozalash <b>YOQILDI</b>!" if cv else "⏸ Avto-tozalash <b>O'CHIRILDI</b>!")
        return send_zayavka_panel(chat)
    elif cmd == "xabar" and not is_owner(user):
        send(chat, "❌ Hammaga xabar yuborish faqat Owner uchun!")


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
    base_req = ["arco_news", "arcocoin_news", "arcocoin_chat"]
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

            # 2) Ban va Mute ro'yxati sinxroni
            bobj = fb_get("banned")
            if isinstance(bobj, dict):
                for k, v in bobj.items():
                    if v and re.fullmatch(r"\d{3,20}", str(k)) and int(k) != OWNER_ID:
                        db.execute("REPLACE INTO bans VALUES(?,?)", (int(k), int(time.time())))
                db.commit()
            mobj = fb_get("muted")
            if isinstance(mobj, dict):
                for k, v in mobj.items():
                    if isinstance(v, dict) and re.fullmatch(r"\d{3,20}", str(k)) and int(k) != OWNER_ID:
                        until_ms = int(v.get("until") or 0)
                        db.execute("REPLACE INTO mutes VALUES(?,?,?)", (int(k), until_ms // 1000 if until_ms > 0 else 0, int(time.time())))
                db.commit()

            # 2.5) Avto Zayavka Qabul sozlamasi sinxroni (config/auto_approve)
            aa = fb_get("config/auto_approve")
            if isinstance(aa, dict):
                cur_aa = get_auto_approve_cfg()
                fb_en = bool(aa.get("enabled", True))
                fb_nt = bool(aa.get("notify", cur_aa["notify"]))
                fb_cj = bool(aa.get("clean_join", cur_aa["clean_join"]))
                fb_cs = bool(aa.get("clean_sms", cur_aa["clean_sms"]))
                if fb_en != cur_aa["enabled"] or fb_nt != cur_aa["notify"] or fb_cj != cur_aa["clean_join"] or fb_cs != cur_aa["clean_sms"]:
                    set_auto_approve_cfg(enabled=fb_en, notify=fb_nt, clean_join=fb_cj, clean_sms=fb_cs, by_id=aa.get("by") or OWNER_ID, push_fb=False)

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
                    b_type = str(item.get("type") or "xabar")
                    hdr = "🎉 <b>ARCO KONKURS E'LON:</b>" if b_type == "konkurs" else "👑 <b>ARCO COIN E'LON:</b>"
                    push_global_sms("🎉 ARCO KONKURS" if b_type == "konkurs" else "👑 ARCO E'LON", msg_txt, b_type)
                    uids = [r[0] for r in db.execute("SELECT id FROM users").fetchall()]
                    ok_c = fail_c = 0
                    safe_txt = html.escape(msg_txt)
                    for uid in uids:
                        if is_banned(uid):
                            continue
                        r = api("sendMessage", {"chat_id": uid, "text": f"{hdr}\n\n{safe_txt}", "parse_mode": "HTML"})
                        if r.get("ok"):
                            ok_c += 1
                        else:
                            fail_c += 1
                        time.sleep(0.04)
                    fb_put(f"bot_broadcasts/{key}", {**item, "status": "sent", "sent": ok_c, "failed": fail_c, "doneAt": int(time.time() * 1000)})
                    if OWNER_ID:
                        send(OWNER_ID, f"📣 <b>O'yindan yuborilgan {b_type} tugadi!</b>\n✅ Yuborildi: <b>{ok_c}</b> · ❌ Xato: <b>{fail_c}</b>")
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
    public_cmds = [
        {"command": "play", "description": "🎮 O'yinni ochish"},
        {"command": "balans", "description": "💰 Balans va reyting o'rni"},
        {"command": "top", "description": "🏆 Top 10 jonli reyting"},
        {"command": "profile", "description": "👤 Mening profilim"},
        {"command": "download", "description": "📥 Yuklab olish (APK/IPA/EXE)"},
        {"command": "apk", "description": "🤖 Android APK yuklab olish"},
        {"command": "ipa", "description": "🍎 iPhone IPA yuklab olish"},
        {"command": "exe", "description": "💻 Windows EXE yuklab olish"},
        {"command": "version", "description": "🔄 Hozirgi versiya va yangiliklar"},
        {"command": "dragon", "description": "🐉 Inferno Dragon (2,000 ⭐)"},
        {"command": "vip", "description": f"⭐ VIP Temalar ({len(VIP_CATALOG)} ta)"},
        {"command": "stars", "description": "⭐ Telegram Stars narxlari"},
        {"command": "baraban", "description": "🎡 15s Katta Baraban (random g'olib)"},
        {"command": "konkurs", "description": "🎉 Haftalik konkurs & Top Ref"},
        {"command": "klan", "description": "🛡️ Klanlar va a'zolar"},
        {"command": "ref", "description": "🔗 Taklif havolasi (10%/5%)"},
        {"command": "guide", "description": "📖 Qo'llanma"},
        {"command": "faq", "description": "❓ Ko'p so'raladigan savollar"},
        {"command": "rules", "description": "📜 Qoidalar"},
        {"command": "channel", "description": "📢 Rasmiy kanallar"},
        {"command": "admins", "description": "🛡️ Owner & Adminlar"},
        {"command": "id", "description": "🆔 Mening ID raqamim"},
        {"command": "support", "description": "📩 Owner bilan aloqa"},
        {"command": "info", "description": "ℹ️ ARCO Coin haqida"},
        {"command": "help", "description": "📋 Barcha buyruqlar"},
    ]
    admin_grp_cmds = public_cmds + [
        {"command": "stats", "description": "📊 Statistika (Admin/Owner)"},
        {"command": "ban", "description": "🚫 Bloklash (reply/ID)"},
        {"command": "unban", "description": "✅ Blokdan chiqarish"},
        {"command": "mute", "description": "🔇 Mut qilish (reply [daq])"},
        {"command": "unmute", "description": "🔊 Mutdan chiqarish"},
        {"command": "del", "description": "🗑️ Xabarni o'chirish (reply)"},
        {"command": "zayavka", "description": "✅ Avto zayavka qabul (Admin/Owner)"},
    ]
    private_cmds = [{"command": "start", "description": "🚀 O'yinni boshlash"}] + public_cmds + [
        {"command": "stats", "description": "📊 Statistika (Admin/Owner)"},
        {"command": "admin", "description": "🛡️ Admin / Owner panel"},
        {"command": "zayavka", "description": "✅ Avto zayavka qabul (ON/OFF)"},
        {"command": "owner", "description": "👑 Owner full boshqaruv"},
        {"command": "xabar", "description": "📣 Hammaga xabar (Owner)"},
    ]
    api("setMyCommands", {"commands": private_cmds})
    api("setMyCommands", {"commands": public_cmds, "scope": {"type": "all_group_chats"}})
    api("setMyCommands", {"commands": admin_grp_cmds, "scope": {"type": "all_chat_administrators"}})
    load_emoji()
    threading.Thread(target=firebase_sync_loop, daemon=True).start()
    threading.Thread(target=ref_stats_loop, daemon=True).start()
    offset = 0
    while True:
        try:
            res = api("getUpdates", {
                "offset": offset,
                "timeout": 50,
                "allowed_updates": ["message", "callback_query", "pre_checkout_query", "chat_join_request"],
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

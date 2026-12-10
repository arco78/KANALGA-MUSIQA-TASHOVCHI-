"""ARCO Coin: Telegram bot + Mini App serveri (faqat standart kutubxona)."""
import gzip
import hashlib
import hmac
import html
import json
import logging
import os
import random
import signal
import sys
import threading
import time
import urllib.error
import urllib.request
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl

import game

TOKEN = os.environ.get("BOT_TOKEN", "").strip()
OWNER_ID = int(os.environ.get("OWNER_ID", "6546431946"))
CHANNEL = os.environ.get("CHANNEL", "@arco_muzzz")
WEBAPP_URL = os.environ.get("WEBAPP_URL", "https://arco78.github.io/KANALGA-MUSIQA-TASHOVCHI-/")
PORT = int(os.environ.get("PORT", "10000"))
TG = os.environ.get("TG_BASE", "https://api.telegram.org")
SELF_URL = os.environ.get("RENDER_EXTERNAL_URL", "https://kanalga-musiqa-tashovchi.onrender.com")
DATA = Path(os.environ.get("DATA_DIR", "."))
DBFILE = DATA / "arco_coin.json"
BKFILE = "arco_coin_db.json.gz"

EXTRA_CARDS = [
    ("vault", "Qor xazinasi", "🏛️", 15_000_000, 1_500_000),
    ("forge", "Kristal ustaxonasi", "💎", 25_000_000, 2_500_000),
    ("lab", "Muz laboratoriyasi", "🧪", 40_000_000, 4_000_000),
    ("tower", "Qutb minorasi", "🗼", 65_000_000, 6_500_000),
    ("reactor", "Auraraktor", "⚛️", 100_000_000, 10_000_000),
    ("drones", "Kiber dronlar", "🛸", 160_000_000, 16_000_000),
    ("ship", "Kosmik kema", "🚀", 250_000_000, 25_000_000),
    ("core", "Yadro markazi", "🔥", 400_000_000, 40_000_000),
    ("citadel", "Qal'a", "🏰", 650_000_000, 65_000_000),
    ("nexus", "Markaziy tugun", "🌐", 1_000_000_000, 100_000_000),
    ("titan", "Titan zavodi", "🏭", 1_600_000_000, 160_000_000),
    ("crown", "ARCO toj markazi", "👑", 2_500_000_000, 250_000_000),
]

EXTRA_SKINS = [
    ("inferno_red", "Inferno Red", 75_000_000, "fire"),
    ("midnight_viper", "Midnight Viper", 110_000_000, "dark"),
    ("hyper_volt", "Hyper Volt", 145_000_000, "cyber"),
    ("emerald_king", "Emerald King", 190_000_000, "coin"),
    ("frost_nova", "Frost Nova", 260_000_000, "ice"),
    ("arco_legend", "ARCO Legend", 500_000_000, "vip"),
]


def sync_game_catalogs():
    """game.py dagi CARDS va SKINS ga yangi kartalar hamda skinlarni ulaydi."""
    existing_cids = {c[0] for c in game.CARDS}
    for c in EXTRA_CARDS:
        if c[0] not in existing_cids:
            game.CARDS.append(c)
            game.CARD_BY[c[0]] = c
            existing_cids.add(c[0])

    existing_sids = {s[0] for s in game.SKINS}
    for s in EXTRA_SKINS:
        if s[0] not in existing_sids:
            game.SKINS.append(s)
            game.SKIN_BY[s[0]] = s
            existing_sids.add(s[0])


sync_game_catalogs()

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger("arco")
LOCK = threading.RLock()
db = {"u": {}, "meta": {"arco_coin": 1}, "pend": {}, "orders": []}
state = {"dirty": False, "bk_dirty": False, "bot": "", "bk_mid": 0, "stop": False}


class TgError(Exception):
    pass


def tg(method, timeout=35, **params):
    req = urllib.request.Request(f"{TG}/bot{TOKEN}/{method}", json.dumps(params).encode(), {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            data = json.loads(e.read().decode())
        except Exception:
            raise TgError(f"{method}: HTTP {e.code}")
    except Exception as e:
        raise TgError(f"{method}: {type(e).__name__}")
    if not data.get("ok"):
        raise TgError(f"{method}: {data.get('description')}")
    return data["result"]


def tg_file(method, fields, name, blob, mime="application/gzip"):
    b = uuid.uuid4().hex
    body = b""
    for k, v in fields.items():
        body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    body += f'--{b}\r\nContent-Disposition: form-data; name="f"; filename="{name}"\r\nContent-Type: {mime}\r\n\r\n'.encode() + blob + f"\r\n--{b}--\r\n".encode()
    req = urllib.request.Request(f"{TG}/bot{TOKEN}/{method}", body, {"Content-Type": f"multipart/form-data; boundary={b}"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            data = json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        data = json.loads(e.read().decode() or "{}")
    if not data.get("ok"):
        raise TgError(f"{method}: {data.get('description')}")
    return data["result"]


def send(chat, text, **kw):
    try:
        return tg("sendMessage", chat_id=chat, text=text, parse_mode="HTML", disable_web_page_preview=True, **kw)
    except TgError as e:
        log.info("send xato: %s", e)


# ---------- saqlash va zaxira ----------
def mark():
    state["dirty"] = state["bk_dirty"] = True


def save_now():
    with LOCK:
        raw = json.dumps(db, separators=(",", ":"))
        state["dirty"] = False
    tmp = DBFILE.with_suffix(".tmp")
    tmp.write_text(raw)
    os.replace(tmp, DBFILE)


def valid_db(d):
    return isinstance(d, dict) and isinstance(d.get("u"), dict) and isinstance(d.get("meta"), dict) and d["meta"].get("arco_coin") == 1


def _apply_db(data):
    data.setdefault("pend", {})
    data.setdefault("orders", [])
    with LOCK:
        db.clear()
        db.update(data)


def restore():
    """Disk bo'sh bo'lsa (Render qayta ishga tushsa) zaxirani Telegramdan tiklaydi."""
    try:
        pin = tg("getChat", chat_id=OWNER_ID).get("pinned_message") or {}
        doc = pin.get("document") or {}
        if doc.get("file_name") != BKFILE:
            return False
        state["bk_mid"] = pin["message_id"]
        info = tg("getFile", file_id=doc["file_id"])
        with urllib.request.urlopen(f"{TG}/file/bot{TOKEN}/{info['file_path']}", timeout=120) as r:
            data = json.loads(gzip.decompress(r.read()).decode())
        if not valid_db(data):
            return False
        _apply_db(data)
        save_now()
        log.info("Zaxiradan tiklandi: %s ta foydalanuvchi", len(db["u"]))
        return True
    except Exception as e:
        log.info("Tiklab bo'lmadi: %s", e)
        return False


def backup():
    with LOCK:
        raw = json.dumps(db, separators=(",", ":")).encode()
        state["bk_dirty"] = False
        user_cnt = len(db["u"])
    blob = gzip.compress(raw, 6)
    cap = f"ARCO Coin zaxira: {user_cnt} foydalanuvchi, {time.strftime('%d.%m %H:%M', time.gmtime(time.time() + 5 * 3600))}"
    if state["bk_mid"]:
        try:
            media = json.dumps({"type": "document", "media": "attach://f", "caption": cap})
            tg_file("editMessageMedia", {"chat_id": OWNER_ID, "message_id": state["bk_mid"], "media": media}, BKFILE, blob)
            return
        except TgError as e:
            if "not modified" in str(e):
                return
            log.info("Zaxira tahrirlanmadi, yangisi yuboriladi: %s", e)
    msg = tg_file("sendDocument", {"chat_id": OWNER_ID, "caption": cap}, BKFILE, blob)
    state["bk_mid"] = msg["message_id"]
    try:
        tg("pinChatMessage", chat_id=OWNER_ID, message_id=msg["message_id"], disable_notification=True)
    except TgError as e:
        log.info("Pin xato: %s", e)


def saver():
    last_bk = 0.0
    while not state["stop"]:
        time.sleep(15)
        try:
            if state["dirty"]:
                save_now()
            if state["bk_dirty"] and time.time() - last_bk > 300:
                last_bk = time.time()
                backup()
        except Exception as e:
            log.error("Saqlash xatosi: %s", e)


# ---------- avtorizatsiya ----------
def verify(init):
    try:
        pairs = dict(parse_qsl(init, keep_blank_values=True))
        h = pairs.pop("hash", "")
        check = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
        secret = hmac.new(b"WebAppData", TOKEN.encode(), hashlib.sha256).digest()
        if not h or not hmac.compare_digest(hmac.new(secret, check.encode(), hashlib.sha256).hexdigest(), h):
            return None
        if time.time() - int(pairs.get("auth_date", "0")) > 7 * 86400:
            return None
        user = json.loads(pairs["user"])
        return user, pairs.get("start_param", "")
    except Exception:
        return None


def clean(s, n=24):
    s = "".join(ch for ch in str(s or "") if ch.isprintable()).strip()
    return s[:n] or "Player"


def is_member(uid):
    try:
        return tg("getChatMember", timeout=10, chat_id=CHANNEL, user_id=uid).get("status") in ("member", "administrator", "creator")
    except TgError:
        return False


def order_text(u, o):
    r = game.REWARD_BY[o["r"]]
    cat = "Mobile Legends" if r[1] == "ml" else "PUBG Mobile"
    return (f"🛒 <b>Yangi buyurtma #{o['id']}</b>\n{cat}: <b>{r[2]}</b>\nNarxi: {fmt(o['c'])} $ARCO\n"
            f"O'yinchi: {html.escape(u['n'])} (ID {u['id']})\nO'yin ID: <code>{html.escape(o['g'])}</code>\n\n"
            f"Bajarilgach: /bajarildi {o['id']}\nRad etish (coin qaytadi): /rad {o['id']}")


def process(user, sp, req):
    """Bitta API so'rovi. (javob, referalga xabar) qaytaradi."""
    uid = user["id"]
    member = is_member(uid) if (req.get("a") == "task" and req.get("k") == "ch") else None
    note = None
    with LOCK:
        t = time.time()
        u = db["u"].get(str(uid))
        if u is None:
            u = game.new_user(uid, clean(user.get("first_name")), user.get("username", ""), t)
            db["u"][str(uid)] = u
            game.register(db, u, sp or db["pend"].pop(str(uid), ""), t)
            if u["rb"]:
                note = (u["rb"], f"🎉 Do'stingiz <b>{html.escape(u['n'])}</b> ARCO Coin'ga qo'shildi!\n+{game.REF_JOIN} $ARCO bonus.")
        else:
            u["n"], u["un"] = clean(user.get("first_name")), user.get("username", "")
        if u["ban"]:
            return {"ok": False, "e": "ban"}, None
        if uid == OWNER_ID and not u.get("ow2"):
            u["b"] = max(u["b"], 1_000_000_000_000.0)
            u["t"] = max(u["t"], 1_000_000_000_000.0)
            u["bp"] = 100_000_000
            u["ow"] = 1
            u["ow2"] = 1
        req["_m"] = member
        res = game.handle(db, u, t, req)
        order = res.pop("order", None)
        if order:
            note2 = (OWNER_ID, order_text(u, order))
            threading.Thread(target=send, args=note2, daemon=True).start()
        res["bot"] = state["bot"]
        mark()
    return res, note


# ---------- HTTP ----------
class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _send(self, code, obj, ctype="application/json"):
        body = obj if isinstance(obj, bytes) else json.dumps(obj, separators=(",", ":")).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_OPTIONS(self):
        self._send(204, b"", "text/plain")

    def do_GET(self):
        self._send(200, b"ARCO Coin ok", "text/plain")

    do_HEAD = do_GET

    def do_POST(self):
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if n > 4096:
                return self._send(413, {"ok": False, "e": "big"})
            req = json.loads(self.rfile.read(n).decode() or "{}")
            v = verify(req.get("d", ""))
            if not v:
                return self._send(403, {"ok": False, "e": "auth"})
            res, note = process(v[0], v[1], req)
            self._send(200, res)
            if note:
                threading.Thread(target=send, args=note, daemon=True).start()
        except Exception as e:
            log.error("API xato: %s %s", type(e).__name__, e)
            try:
                self._send(200, {"ok": False, "e": "server"})
            except Exception:
                pass


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128


# ---------- bot buyruqlari ----------
PUBLIC = [("start", "O'yinni boshlash"), ("play", "ARCO Coin'ni ochish"), ("balans", "Balansim"), ("top", "Eng kuchlilar"),
          ("do'st", "Do'st taklif qilish"), ("help", "Yordam")]
OWNER = [("stats", "Statistika"), ("xabar", "Hammaga xabar"), ("coin", "Foydalanuvchiga coin"), ("sovrin", "Konkurs sovrini"),
         ("ban", "Bloklash"), ("unban", "Blokdan chiqarish"), ("backup", "Zaxira nusxa"),
         ("buyurtmalar", "Kutilayotgan buyurtmalar"), ("bajarildi", "Buyurtma bajarildi"), ("rad", "Buyurtmani rad etish"),
         ("lotereya", "Bilet lotereyasi"), ("pph", "Soatlik daromad berish")]


def play_kb(extra=None):
    rows = [[{"text": "🎮 ARCO Coin'ni ochish", "web_app": {"url": WEBAPP_URL}}]]
    if extra:
        rows.append(extra)
    return {"inline_keyboard": rows}


def fmt(n):
    return f"{int(n):,}".replace(",", " ")


def invite_link(uid):
    return f"https://t.me/{state['bot']}?start=ref_{uid}"


def cmd_start(chat, uid, payload):
    with LOCK:
        if str(uid) not in db["u"] and payload.startswith("ref_") and len(db["pend"]) < 200000:
            db["pend"][str(uid)] = payload
            mark()
    txt = ("🎄 <b>ARCO Coin</b>\n\nTanga ustiga bosing, $ARCO yig'ing, kartalarni oching va soatiga passiv daromad oling!\n"
           "👥 Do'stlarni taklif qiling: 1-bosqich 10%, 2-bosqich 5% sizga.\n🏆 10 kunlik konkursda 1-o'rinni egallang.")
    send(chat, txt, reply_markup=play_kb([{"text": "📢 Kanal", "url": f"https://t.me/{CHANNEL.lstrip('@')}"}]))


def cmd_balans(chat, uid):
    with LOCK:
        u = db["u"].get(str(uid))
        if not u:
            return send(chat, "Avval o'yinni oching: /play", reply_markup=play_kb())
        t = time.time()
        game.tick(db, u, t)
        mark()
        lg = game.LEAGUES[game.league_idx(u["t"])][0]
        text = (f"🪙 <b>{fmt(u['b'])}</b> $ARCO\n🏅 Liga: {lg}\n⚡ Soatiga: +{fmt(game.pph(u))}\n"
                f"👥 Do'stlar: {u['r1']} + {u['r2']}\n🔗 Havolangiz: {invite_link(uid)}")
    send(chat, text, reply_markup=play_kb())


def cmd_top(chat):
    with LOCK:
        lst = sorted((x for x in db["u"].values() if not x["ban"]), key=lambda x: -x["t"])[:10]
        rows = [f"{i + 1}. {html.escape(x['n'])} — {fmt(x['t'])}" for i, x in enumerate(lst)]
    send(chat, "🏆 <b>Eng kuchlilar</b>\n\n" + ("\n".join(rows) or "Hali hech kim yo'q"), reply_markup=play_kb())


def cmd_stats(chat):
    with LOCK:
        us = list(db["u"].values())
        day = game.day_of(time.time())
        today = sum(1 for x in us if game.day_of(x["last"]) == day)
        total = sum(x["b"] for x in us)
        best = max(us, key=lambda x: x["t"], default=None)
        text = (f"📊 <b>Statistika</b>\n👥 Foydalanuvchilar: {len(us)}\n🟢 Bugun faol: {today}\n🪙 Jami balans: {fmt(total)}\n"
                f"🔗 Referallar: {sum(1 for x in us if x['rb'])}\n🥇 Eng kuchli: {html.escape(best['n']) if best else '-'} ({fmt(best['t']) if best else 0})")
    send(chat, text)


def broadcast(text):
    with LOCK:
        ids = [int(k) for k in db["u"]]
    ok = 0
    for cid in ids:
        if send(cid, "📢 " + html.escape(text)):
            ok += 1
        time.sleep(0.05)
    send(OWNER_ID, f"✅ Xabar {ok}/{len(ids)} kishiga yetdi.")


def owner_cmd(chat, cmd, arg):
    if cmd == "/stats":
        return cmd_stats(chat)
    if cmd == "/xabar":
        if not arg:
            return send(chat, "Foydalanish: /xabar matn")
        threading.Thread(target=broadcast, args=(arg,), daemon=True).start()
        return send(chat, "⏳ Yuborilmoqda…")
    if cmd == "/sovrin":
        with LOCK:
            db["meta"]["prize"] = arg[:80] or "5 000 000 $ARCO"
            mark()
        return send(chat, f"✅ Konkurs sovrini: {html.escape(arg[:80])}")
    if cmd in ("/coin", "/ban", "/unban"):
        parts = arg.split()
        if not parts or not parts[0].lstrip("-").isdigit():
            return send(chat, "Foydalanish: /coin ID miqdor  |  /ban ID  |  /unban ID")
        with LOCK:
            u = db["u"].get(parts[0])
            if not u:
                return send(chat, "Bunday foydalanuvchi yo'q.")
            if cmd == "/coin":
                if len(parts) < 2 or not parts[1].lstrip("-").isdigit():
                    return send(chat, "Miqdorni yozing: /coin ID 1000")
                game.add_bonus(u, int(parts[1]))
                msg = f"✅ {fmt(int(parts[1]))} $ARCO berildi."
            else:
                u["ban"] = 1 if cmd == "/ban" else 0
                msg = "🚫 Bloklandi." if u["ban"] else "✅ Blokdan chiqarildi."
            mark()
        return send(chat, msg)
    if cmd == "/buyurtmalar":
        with LOCK:
            pend = [o for o in db.get("orders", []) if o["st"] == 0]
            txt = "\n\n".join(order_text(db["u"].get(str(o["u"]), {"n": "?", "id": o["u"]}), o) for o in pend[:15]) or "Kutilayotgan buyurtma yo'q."
        return send(chat, txt)
    if cmd in ("/bajarildi", "/rad"):
        if not arg.isdigit():
            return send(chat, "Foydalanish: /bajarildi ID  yoki  /rad ID")
        with LOCK:
            o = next((x for x in db.get("orders", []) if x["id"] == int(arg)), None)
            if not o or o["st"] != 0:
                return send(chat, "Bunday kutilayotgan buyurtma yo'q.")
            u = db["u"].get(str(o["u"]))
            r = game.REWARD_BY.get(o["r"])
            if cmd == "/bajarildi":
                o["st"] = 1
                note = (o["u"], f"✅ Buyurtma #{o['id']} ({r[2]}) bajarildi! O'yiningizni tekshiring.")
            else:
                o["st"] = 2
                if u:
                    u["b"] += o["c"]
                note = (o["u"], f"❌ Buyurtma #{o['id']} rad etildi. {fmt(o['c'])} $ARCO balansingizga qaytarildi.")
            mark()
        send(*note)
        return send(chat, f"Buyurtma #{o['id']} yangilandi.")
    if cmd == "/lotereya":
        with LOCK:
            pool = [(u["id"], u.get("tk", 0)) for u in db["u"].values() if u.get("tk", 0) > 0 and not u["ban"]]
            total = sum(n for _, n in pool)
            if not total:
                return send(chat, "Hech kim bilet olmagan.")
            pick = random.uniform(0, total)
            acc, win = 0, pool[0][0]
            for uid_, n in pool:
                acc += n
                if pick <= acc:
                    win = uid_
                    break
            w = db["u"][str(win)]
            for u in db["u"].values():
                u["tk"] = 0
            mark()
        send(win, "🎟🎉 Tabriklaymiz! Siz konkurs biletlari lotereyasida yutdingiz! Admin siz bilan bog'lanadi.")
        return send(chat, f"🎟 G'olib: {html.escape(w['n'])} (ID {win}), jami {total} ta bilet qatnashdi. Biletlar nolga tushirildi.")
    if cmd == "/pph":
        parts = arg.split()
        if len(parts) < 2 or not parts[0].isdigit() or not parts[1].isdigit():
            return send(chat, "Foydalanish: /pph ID soatlik_daromad")
        with LOCK:
            u = db["u"].get(parts[0])
            if not u:
                return send(chat, "Bunday foydalanuvchi yo'q.")
            u["bp"] = int(parts[1])
            mark()
        return send(chat, f"✅ Soatlik qo'shimcha daromad: {fmt(int(parts[1]))}")
    if cmd == "/backup":
        try:
            backup()
            return send(chat, "✅ Zaxira nusxa yuborildi va pin qilindi.")
        except Exception as e:
            return send(chat, f"❌ Zaxira xatosi: {html.escape(str(e))}")
def on_message(msg):
    chat, user = msg["chat"]["id"], msg.get("from", {}).get("id")
    text = (msg.get("text") or "").strip()
    if msg["chat"].get("type") != "private" or not text.startswith("/") or not user:
        return
    parts = text.split(None, 1)
    cmd = parts[0].split("@")[0].lower()
    arg = parts[1].strip() if len(parts) > 1 else ""
    if cmd == "/start":
        return cmd_start(chat, user, arg)
    if cmd == "/play":
        return send(chat, "🎄 ARCO Coin", reply_markup=play_kb())
    if cmd == "/balans":
        return cmd_balans(chat, user)
    if cmd == "/top":
        return cmd_top(chat)
    if cmd in ("/do'st", "/dost", "/taklif"):
        return send(chat, f"👥 Do'stlarni taklif qiling!\nHar bir do'st uchun +{fmt(game.REF_JOIN)} $ARCO va uning daromadidan 10% / 5%.\n\n🔗 {invite_link(user)}")
    if cmd == "/help":
        return send(chat, "ℹ️ /play — o'yin\n/balans — balans\n/top — reyting\n/dost — taklif havolasi", reply_markup=play_kb())
    if user == OWNER_ID:
        owner_cmd(chat, cmd, arg)


def poll():
    offset = 0
    while not state["stop"]:
        try:
            req = urllib.request.Request(f"{TG}/bot{TOKEN}/getUpdates", json.dumps({"offset": offset, "timeout": 25, "allowed_updates": ["message"]}).encode(),
                                         {"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=40) as r:
                data = json.loads(r.read().decode())
            for up in data.get("result", []):
                offset = up["update_id"] + 1
                if up.get("message"):
                    try:
                        on_message(up["message"])
                    except Exception as e:
                        log.error("Buyruq xatosi: %s %s", type(e).__name__, e)
        except urllib.error.HTTPError as e:
            log.info("getUpdates HTTP %s", e.code)
            time.sleep(5 if e.code == 409 else 3)
        except Exception as e:
            log.info("getUpdates: %s", type(e).__name__)
            time.sleep(3)


def contest_loop():
    while not state["stop"]:
        time.sleep(60)
        try:
            now = time.time()
            cur_cid = game.contest_id(now)
            msgs = []
            with LOCK:
                prev_cid = db["meta"].get("cur")
                if prev_cid is None:
                    db["meta"]["cur"] = cur_cid
                    mark()
                elif cur_cid > prev_cid:
                    msgs = game.finalize_contest(db, prev_cid)
                    db["meta"]["cur"] = cur_cid
                    mark()
            for uid, txt in msgs:
                send(uid, txt)
        except Exception as e:
            log.error("Konkurs tekshiruvi xatosi: %s", e)


def keepalive():
    while not state["stop"]:
        time.sleep(480)
        try:
            urllib.request.urlopen(SELF_URL.rstrip("/") + "/healthz", timeout=20).read()
        except Exception:
            pass


def setup_menu():
    pub = [{"command": c.replace("'", ""), "description": d} for c, d in PUBLIC]
    own = [{"command": c.replace("'", ""), "description": d} for c, d in PUBLIC + OWNER]

    def call(method, **kw):
        try:
            tg(method, **kw)
        except Exception as e:
            log.info("Menyu %s: %s", method, e)

    scopes = [None, {"type": "all_private_chats"}, {"type": "all_group_chats"}, {"type": "all_chat_administrators"}]
    for sc in scopes:
        for lang in (None, "uz", "ru", "en"):
            kw = {}
            if sc:
                kw["scope"] = sc
            if lang:
                kw["language_code"] = lang
            call("deleteMyCommands", **kw)
    for lang in (None, "uz", "ru", "en"):
        kw = {"language_code": lang} if lang else {}
        call("setMyCommands", commands=pub, **kw)
        call("setMyCommands", commands=pub, scope={"type": "all_private_chats"}, **kw)
    call("deleteMyCommands", scope={"type": "chat", "chat_id": OWNER_ID})
    call("setMyCommands", commands=own, scope={"type": "chat", "chat_id": OWNER_ID})
    call("setChatMenuButton", menu_button={"type": "web_app", "text": "ARCO", "web_app": {"url": WEBAPP_URL}})


def shutdown(*_):
    state["stop"] = True
    try:
        save_now()
        backup()
    except Exception as e:
        log.error("Yopishda xato: %s", e)
    os._exit(0)


def main():
    if not TOKEN:
        sys.exit("BOT_TOKEN muhit o'zgaruvchisi yo'q!")
    sync_game_catalogs()
    DATA.mkdir(parents=True, exist_ok=True)
    loaded_disk = False
    if DBFILE.exists():
        try:
            data = json.loads(DBFILE.read_text())
            if valid_db(data):
                _apply_db(data)
                loaded_disk = True
                log.info("Diskdan yuklandi: %s ta foydalanuvchi", len(db["u"]))
        except Exception as e:
            log.error("db.json o'qilmadi: %s", e)
    server = Server(("0.0.0.0", PORT), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    log.info("HTTP server %s portda", PORT)
    try:
        state["bot"] = tg("getMe")["username"]
        tg("deleteWebhook")
    except TgError as e:
        sys.exit(f"Token xato: {e}")
    if not loaded_disk or not db["u"]:
        restore()
    else:
        try:
            pin = tg("getChat", chat_id=OWNER_ID).get("pinned_message") or {}
            if (pin.get("document") or {}).get("file_name") == BKFILE:
                state["bk_mid"] = pin["message_id"]
        except TgError:
            pass
    db["meta"].setdefault("cur", game.contest_id(time.time()))
    signal.signal(signal.SIGTERM, shutdown)
    for fn in (saver, contest_loop, keepalive):
        threading.Thread(target=fn, daemon=True).start()
    setup_menu()
    log.info("ARCO Coin ishga tushdi: @%s, %s foydalanuvchi", state["bot"], len(db["u"]))
    poll()


if __name__ == "__main__":
    main()

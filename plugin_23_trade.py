# ===== SAVDO: ARCO birjasi (virtual) va coin sovg'a =====
import math
import random

TRADE = FILE.parent / "trade.json"
GIFT_DAY = 10_000_000
T_BASE, T_MIN, T_MAX, T_FEE, T_CAP = 71.0, 55.0, 90.0, 0.05, 200
_t_st = jload(TRADE, {"price": T_BASE, "hist": []})
_t_get = Health.do_GET
_t_handle = handle


def _t_tick():
    while True:
        time.sleep(60)
        try:
            with _q_lock:
                p = float(_t_st["price"])
                p = p * (1 + random.gauss(0, 0.012)) + (T_BASE - p) * 0.05
                p = round(min(T_MAX, max(T_MIN, p)), 2)
                _t_st["price"] = p
                _t_st["hist"] = (_t_st["hist"] + [[int(time.time()), p]])[-120:]
                jsave(TRADE, _t_st)
        except Exception as e:
            log.error("Birja xatosi: %s", type(e).__name__)


if not _t_st.get("v71"):
    _t_st.update({"price": T_BASE, "hist": [], "v71": 1})
if not _t_st["hist"]:
    _t_st["hist"] = [[int(time.time()), _t_st["price"]]]
threading.Thread(target=_t_tick, daemon=True).start()


def _t_view(uid):
    with _q_lock:
        data = jload(QUEST, {})
        u = _qget(data, uid)
        price = float(_t_st["price"])
        board = []
        for k, v in data.items():
            if v.get("units"):
                board.append((v["pts"] - v.get("spent", 0) + v["units"] * price, k))
        board.sort(reverse=True)
        return {"ok": True, "price": price, "hist": [h[1] for h in _t_st["hist"][-60:]], "units": u.get("units", 0),
                "coins": u["pts"] - u["spent"], "fee": T_FEE, "cap": T_CAP,
                "top": [{"name": _qname(k), "worth": int(w), "me": k == str(uid)} for w, k in board[:5]]}


def _t_trade(uid, side, n):
    if not 1 <= n <= 50:
        return {"ok": False, "error": "n"}
    with _q_lock:
        data = jload(QUEST, {})
        u = _qget(data, uid)
        price = float(_t_st["price"])
        units = u.get("units", 0)
        if side == "buy":
            cost = math.ceil(n * price)
            if units + n > T_CAP:
                return {"ok": False, "error": "cap"}
            if u["pts"] - u["spent"] < cost:
                return {"ok": False, "error": "coins", "need": cost}
            u["spent"] += cost
            u["units"] = units + n
        else:
            if units < n:
                return {"ok": False, "error": "units"}
            cost = -math.floor(n * price * (1 - T_FEE))
            u["spent"] += cost
            u["units"] = units - n
        jsave(QUEST, data)
        return {"ok": True, "coins": u["pts"] - u["spent"], "units": u["units"], "price": price, "cost": abs(cost)}


def _t_find(who):
    who = who.strip().lstrip("@").lower()
    if who.isdigit():
        return who
    for k, v in names_load().items():
        if v and str(v[0]).lower() == who:
            return k
    return None


def _t_gift(uid, who, n):
    to = _t_find(who or "")
    if not to or to == str(uid):
        return {"ok": False, "error": "to"}
    if not 1 <= n <= GIFT_DAY:
        return {"ok": False, "error": "n"}
    with _q_lock:
        data = jload(QUEST, {})
        if to not in data and to not in names_load():
            return {"ok": False, "error": "to"}
        u = _qget(data, uid)
        day = _qday()
        if u.get("gday") != day:
            u["gday"], u["gsent"] = day, 0
        if u["gsent"] + n > GIFT_DAY:
            return {"ok": False, "error": "daily"}
        if u["pts"] - u["spent"] < n:
            return {"ok": False, "error": "coins"}
        u["spent"] += n
        u["gsent"] += n
        _qget(data, to)["spent"] -= n
        jsave(QUEST, data)
        left = u["pts"] - u["spent"]
    try:
        send(int(to), f"🎁 {html.escape(_qname(uid))} sizga {n} 🪙 ARCO coin yubordi!", parse_mode="HTML")
    except Exception:
        pass
    return {"ok": True, "coins": left, "to": _qname(to)}


def _t_get_new(self):
    route = self.path.split("?")[0]
    if route not in ("/trade", "/trade_buy", "/trade_sell", "/gift"):
        return _t_get(self)
    try:
        q = dict(_up.parse_qsl(_up.urlparse(self.path).query))
        uid = _check_user(q.get("initData", ""))
        if uid is None:
            return _check_reply(self, 403, {"ok": False, "error": "initData"})
        n = int(q.get("n", "0") or 0)
        if route == "/trade":
            out = _t_view(uid)
        elif route == "/gift":
            out = _t_gift(uid, q.get("to", ""), n)
        else:
            out = _t_trade(uid, "buy" if route == "/trade_buy" else "sell", n)
        return _check_reply(self, 200, out)
    except Exception as e:
        log.error("%s xatosi: %s", route, type(e).__name__)
        _check_reply(self, 200, {"ok": False, "error": "server"})


Health.do_GET = _t_get_new
Health.do_HEAD = _t_get_new


def handle(update):
    msg = update.get("message") or {}
    words = (msg.get("text") or "").split()
    cmd = words[0].split("@")[0].lower() if words else ""
    if cmd == "/sovga" and msg.get("chat", {}).get("type") == "private":
        chat, user = msg["chat"]["id"], msg["from"]["id"]
        if len(words) != 3 or not words[2].isdigit():
            return send(chat, "🎁 Foydalanish: /sovga @username 50\nyoki: /sovga ID 50")
        res = _t_gift(user, words[1], int(words[2]))
        if res["ok"]:
            return send(chat, f"✅ {res['to']} ga {words[2]} 🪙 yuborildi. Qoldiq: {res['coins']}")
        err = {"to": "Foydalanuvchi topilmadi (u botga kirgan bo'lishi kerak).", "n": "Miqdor 1 dan 10 000 000 gacha.",
               "coins": "Coin yetmaydi.", "daily": "Kunlik limit: 10 000 000 coin."}.get(res["error"], "Xato.")
        return send(chat, "❌ " + err)
    if cmd == "/birja" and msg.get("chat", {}).get("type") == "private":
        return send(msg["chat"]["id"], f"📈 ARCO narxi: {_t_st['price']} 🪙\nSavdo qilish uchun Mini App'dagi 📈 tugmasini oching.")
    _t_handle(update)

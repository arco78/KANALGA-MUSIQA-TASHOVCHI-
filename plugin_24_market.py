# ===== BOZOR (o'zaro savdo) va KUNLIK AUKSION: faqat ARCO coin bilan =====
import random

MKT = FILE.parent / "market.json"
AUC = FILE.parent / "auction.json"
M_FEE = 0.10
_m_get = Health.do_GET


def _m_load():
    return jload(MKT, {"next": 1, "list": []})


def _m_view(uid):
    with _q_lock:
        data = jload(QUEST, {})
        u = _qget(data, uid)
        rows = _m_load()["list"][-60:]
        return {"ok": True, "coins": u["pts"] - u["spent"], "own": u["own"], "fee": M_FEE, "list": [
            {"id": x["id"], "tid": x["tid"], "price": x["price"], "mine": x["seller"] == str(uid),
             "seller": _qname(x["seller"])} for x in reversed(rows)]}


def _m_sell(uid, tid, price):
    if not 1 <= price <= 5000:
        return {"ok": False, "error": "price"}
    with _q_lock:
        data = jload(QUEST, {})
        u = _qget(data, uid)
        mk = _m_load()
        if tid not in u["own"]:
            return {"ok": False, "error": "own"}
        mine = [x for x in mk["list"] if x["seller"] == str(uid)]
        if len(mine) >= 3 or any(x["tid"] == tid for x in mine):
            return {"ok": False, "error": "limit"}
        mk["list"].append({"id": mk["next"], "tid": tid, "price": price, "seller": str(uid), "ts": int(time.time())})
        mk["next"] += 1
        jsave(MKT, mk)
    return {"ok": True}


def _m_cancel(uid, lid):
    with _q_lock:
        mk = _m_load()
        before = len(mk["list"])
        mk["list"] = [x for x in mk["list"] if not (x["id"] == lid and x["seller"] == str(uid))]
        jsave(MKT, mk)
    return {"ok": len(mk["list"]) < before}


def _m_buy(uid, lid):
    note = None
    with _q_lock:
        mk = _m_load()
        item = next((x for x in mk["list"] if x["id"] == lid), None)
        if not item:
            return {"ok": False, "error": "gone"}
        if item["seller"] == str(uid):
            return {"ok": False, "error": "mine"}
        data = jload(QUEST, {})
        buyer, seller = _qget(data, uid), _qget(data, item["seller"])
        if item["tid"] not in seller["own"]:
            mk["list"].remove(item)
            jsave(MKT, mk)
            return {"ok": False, "error": "gone"}
        if item["tid"] in buyer["own"]:
            return {"ok": False, "error": "have"}
        if buyer["pts"] - buyer["spent"] < item["price"]:
            return {"ok": False, "error": "coins"}
        buyer["spent"] += item["price"]
        buyer["own"].append(item["tid"])
        seller["own"].remove(item["tid"])
        seller["spent"] -= int(item["price"] * (1 - M_FEE))
        mk["list"].remove(item)
        jsave(MKT, mk)
        jsave(QUEST, data)
        note = (int(item["seller"]), f"🔄 Bozorda #{item['tid']} sotildi: +{int(item['price'] * (1 - M_FEE))} 🪙 ARCO coin")
        left = buyer["pts"] - buyer["spent"]
    try:
        send(note[0], note[1])
    except Exception:
        pass
    return {"ok": True, "coins": left, "tid": item["tid"]}


# ---------- Auksion ----------
def _a_day_end():
    start = int((time.time() + 5 * 3600) // 86400) * 86400 - 5 * 3600
    return start, start + 22 * 3600


def _a_load():
    return jload(AUC, {"day": "", "tid": 0, "end": 0, "bid": 0, "by": "", "min": 100, "done": True, "last": None})


def _a_finish(a, data):
    """Auksionni yakunlaydi (q_lock ichida chaqiriladi). Xabar yuboriladigan juftlikni qaytaradi."""
    a["done"] = True
    if not a["by"]:
        return None
    w = _qget(data, a["by"])
    if a["tid"] in w["own"]:
        w["spent"] -= a["bid"]
        a["last"] = {"tid": a["tid"], "by": _qname(a["by"]), "bid": a["bid"]}
        return (int(a["by"]), "🔨 Auksion yutdingiz, lekin bu mavzu sizda bor edi. Coin qaytarildi.")
    w["own"].append(a["tid"])
    a["last"] = {"tid": a["tid"], "by": _qname(a["by"]), "bid": a["bid"]}
    return (int(a["by"]), f"🔨 Tabriklaymiz! Auksionda #{a['tid']} raqamli mavzuni yutdingiz ({a['bid']} 🪙). U do'konda sizniki.")


def _a_tick():
    while True:
        time.sleep(30)
        try:
            msg = None
            with _q_lock:
                a = _a_load()
                data = jload(QUEST, {})
                now = time.time()
                if not a["done"] and now >= a["end"]:
                    msg = _a_finish(a, data)
                    jsave(QUEST, data)
                    jsave(AUC, a)
                if a["day"] != _qday():
                    if not a["done"]:
                        msg = _a_finish(a, data)
                        jsave(QUEST, data)
                    _, end = _a_day_end()
                    a = {"day": _qday(), "tid": random.randint(101, 1700), "end": end, "bid": 0, "by": "",
                         "min": random.choice([100, 150, 200]), "done": False, "last": a.get("last")}
                    jsave(AUC, a)
            if msg:
                send(msg[0], msg[1])
        except Exception as e:
            log.error("Auksion xatosi: %s", type(e).__name__)


def _a_view(uid):
    with _q_lock:
        a = _a_load()
        u = _qget(jload(QUEST, {}), uid)
        return {"ok": True, "tid": a["tid"], "bid": a["bid"], "by": _qname(a["by"]) if a["by"] else "", "min": a["min"],
                "end": a["end"], "active": (not a["done"]) and time.time() < a["end"], "mine": a["by"] == str(uid),
                "last": a.get("last"), "coins": u["pts"] - u["spent"], "step": 5}


def _a_bid(uid, amount):
    out = None
    with _q_lock:
        a = _a_load()
        data = jload(QUEST, {})
        if a["done"] or time.time() >= a["end"]:
            return {"ok": False, "error": "closed"}
        if amount < max(a["min"], a["bid"] + 5):
            return {"ok": False, "error": "low", "need": max(a["min"], a["bid"] + 5)}
        u = _qget(data, uid)
        charge = amount - (a["bid"] if a["by"] == str(uid) else 0)
        if u["pts"] - u["spent"] < charge:
            return {"ok": False, "error": "coins"}
        if a["by"] and a["by"] != str(uid):
            prev = _qget(data, a["by"])
            prev["spent"] -= a["bid"]
            out = (int(a["by"]), f"🔨 Auksionda sizning taklifingiz oshib ketdi. {a['bid']} 🪙 qaytarildi.")
        u["spent"] += charge
        a["bid"], a["by"] = amount, str(uid)
        jsave(QUEST, data)
        jsave(AUC, a)
        left = u["pts"] - u["spent"]
    if out:
        try:
            send(out[0], out[1])
        except Exception:
            pass
    return {"ok": True, "coins": left}


threading.Thread(target=_a_tick, daemon=True).start()


def _m_get_new(self):
    route = self.path.split("?")[0]
    if route not in ("/mkt", "/mkt_sell", "/mkt_buy", "/mkt_cancel", "/auc", "/auc_bid"):
        return _m_get(self)
    try:
        q = dict(_up.parse_qsl(_up.urlparse(self.path).query))
        uid = _check_user(q.get("initData", ""))
        if uid is None:
            return _check_reply(self, 403, {"ok": False, "error": "initData"})
        num = lambda k: int(q.get(k, "0") or 0)
        out = {"/mkt": lambda: _m_view(uid), "/mkt_sell": lambda: _m_sell(uid, num("tid"), num("price")),
               "/mkt_buy": lambda: _m_buy(uid, num("lid")), "/mkt_cancel": lambda: _m_cancel(uid, num("lid")),
               "/auc": lambda: _a_view(uid), "/auc_bid": lambda: _a_bid(uid, num("n"))}[route]()
        return _check_reply(self, 200, out)
    except Exception as e:
        log.error("%s xatosi: %s", route, type(e).__name__)
        _check_reply(self, 200, {"ok": False, "error": "server"})


Health.do_GET = _m_get_new
Health.do_HEAD = _m_get_new
      

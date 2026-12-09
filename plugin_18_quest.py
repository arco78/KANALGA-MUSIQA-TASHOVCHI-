import math
# ===== ARCO COIN: tanga, kunlik vazifa, nishon, reyting, referal, mavzu do'koni =====
TPRICE = [30, 80, 80, 80, 80, 80, 80, 80, 80, 80, 80, 80, 80, 80, 0, 70, 60, 50, 50, 60, 60, 60, 0, 50, 50, 60, 80, 70, 60, 50, 50, 50, 0, 60, 50, 70, 70, 60, 50, 60, 0, 50, 80, 50, 60, 60, 70, 50, 60, 60, 0, 60, 60, 50, 60, 50, 60, 50, 60, 50, 0, 50, 80, 60, 50, 50, 60, 40, 100, 100, 120, 120, 80, 100, 120, 110, 100, 100, 120, 100, 100, 90, 100, 100, 100, 100, 100, 100, 90, 120, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100]
QUEST = FILE.parent / "quest.json"
QTASKS = [("search", "🔎 3 ta qo'shiq qidiring", 3, 5),
          ("game", "🎮 O'yinda 2 ta to'g'ri javob (/oyin)", 2, 5),
          ("save", "💾 1 ta qo'shiqni saqlang", 1, 3)]
QLEVELS = [(0, "🥉 Yangi"), (25, "🎧 Tinglovchi"), (100, "🎸 Musiqasevar"), (300, "🔥 Pro"), (1000, "👑 Legenda")]
QREF = 10
QLOGIN = 2
QSTREAK = {3: 5, 7: 15, 30: 50}
QSKIP = ("🔎", "💾", "🆘", "🎵")
_q_lock = threading.Lock()


def _qday(shift=0):
    return time.strftime("%Y-%m-%d", time.gmtime(time.time() + 5 * 3600 - shift * 86400))


def _qget(data, uid):
    u = data.setdefault(str(uid), {"pts": 0, "streak": 0, "last": "", "day": "", "t": {}, "ok": [],
                                   "refs": 0, "by": "", "paid": 0, "games": 0, "found": 0, "spent": 0, "own": []})
    for k, v in (("pts", 0), ("streak", 0), ("last", ""), ("day", ""), ("t", {}), ("ok", []), ("refs", 0),
                 ("by", ""), ("paid", 0), ("games", 0), ("found", 0), ("spent", 0), ("own", [])):
        if k not in u:
            u[k] = v
    if str(uid) == str(OWNER_ID) and not u.get("grant1"):
        u["pts"] += 10000
        u["grant1"] = 1
    fix = str(uid) == str(OWNER_ID) and not u.get("grant2")
    if fix and u["pts"] - u["spent"] < OWNER_COINS:
        u["pts"] += OWNER_COINS - (u["pts"] - u["spent"])
    lv = _qlv(u["pts"])
    if lv > u.get("lv", 1):
        u["spent"] -= sum(_qreward(x) for x in range(u.get("lv", 1) + 1, lv + 1))
        u["lv"] = lv
    if fix:
        u["spent"], u["grant2"] = u["pts"] - OWNER_COINS, 1
    if u.get("day") != _qday():
        u["day"], u["t"], u["ok"] = _qday(), {}, []
    return u


LV_MAX = 10000
OWNER_COINS = 1_000_000
LV_TIERS = [(1, "🥉 Yangi"), (10, "🎧 Tinglovchi"), (50, "🎸 Musiqasevar"), (150, "🔥 Pro"), (400, "💎 Usta"),
            (1000, "🏆 Chempion"), (2500, "🌟 Afsona"), (5000, "🚀 Titan"), (9000, "👑 Legenda"), (10000, "🌌 ARCO Xudosi")]
QCUSTOM = FILE.parent / "custom_themes.json"


def _qcum(lv):
    """lv-darajaga yetish uchun jami ball: har daraja oldingisidan (20 + daraja) ball qimmatroq."""
    return 20 * (lv - 1) + lv * (lv - 1) // 2


def _qlv(pts):
    lv = max(1, min(LV_MAX, (-39 + math.isqrt(1681 + 8 * max(int(pts), 0))) // 2))
    while lv < LV_MAX and _qcum(lv + 1) <= pts:
        lv += 1
    while lv > 1 and _qcum(lv) > pts:
        lv -= 1
    return lv


def _qlvname(lv):
    tier = [t for t in LV_TIERS if lv >= t[0]][-1][1]
    return f"{tier} · {lv}-daraja"


def _qreward(lv):
    return 5 + lv // 100


def _qlevel(pts):
    lv = _qlv(pts)
    cur = (_qcum(lv), _qlvname(lv))
    nxt = (_qcum(lv + 1), _qlvname(lv + 1)) if lv < LV_MAX else None
    return cur, nxt


def _qtier(tid):
    r = ((tid * 2654435761) % 4294967296) % 1000
    return 0 if r < 600 else 1 if r < 850 else 2 if r < 950 else 3 if r < 990 else 4


def _qprice(tid):
    """Narx narvonning o'z darajasiga (oddiy..mifik) qarab belgilanadi."""
    if 1 <= tid <= len(TPRICE) and TPRICE[tid - 1] == 0:
        return 0
    if tid == 2001:
        return 1000
    if tid >= 50001:
        for x in jload(QCUSTOM, []):
            if x.get("id") == tid:
                return int(x.get("price", 0))
        return None
    if not (1 <= tid <= 2000 or 10001 <= tid <= 18099 or 20001 <= tid <= 24900 or 30001 <= tid <= 35000):
        return None
    return (30 + 10 * (tid % 4), 80 + 10 * (tid % 8), 200 + 25 * (tid % 9), 600 + 75 * (tid % 9), 2000 + 250 * (tid % 13))[_qtier(tid)]


def _qbadges(u):
    out = [_qlevel(u["pts"])[0][1]]
    if u["streak"] >= 7:
        out.append("🔥 7 kun ketma-ket")
    if u["refs"] >= 3:
        out.append("🤝 3 ta do'st")
    if u["games"] >= 10:
        out.append("🎮 O'yinchi")
    if u["found"] >= 50:
        out.append("🔎 Izlovchi")
    return out


def _qname(uid):
    un, full = names_load().get(str(uid), ["", ""])
    return ("@" + un) if un else (full or str(uid))[:24]


def _qtouch(uid, event=None, count=True):
    """Ball hisoblaydi. (xabarlar ro'yxati, boshqalarga xabarlar) qaytaradi."""
    notes, others = [], []
    with _q_lock:
        data = jload(QUEST, {})
        u = _qget(data, uid)
        today = _qday()
        if u["last"] != today:
            u["streak"] = u["streak"] + 1 if u["last"] == _qday(1) else 1
            u["last"] = today
            u["pts"] += QLOGIN
            notes.append(f"📅 Kunlik kirish: +{QLOGIN} 🪙 ARCO coin (ketma-ket: {u['streak']} kun)")
            if u["streak"] in QSTREAK:
                u["pts"] += QSTREAK[u["streak"]]
                notes.append(f"🔥 {u['streak']} kun ketma-ket! Bonus: +{QSTREAK[u['streak']]} 🪙")
        if event and count:
            u["t"][event] = u["t"].get(event, 0) + 1
            if event == "game":
                u["games"] += 1
            if event == "search":
                u["found"] += 1
            for key, title, goal, reward in QTASKS:
                if u["t"].get(key, 0) >= goal and key not in u["ok"]:
                    u["ok"].append(key)
                    u["pts"] += reward
                    notes.append(f"✅ Vazifa bajarildi: {title[2:]} → +{reward} 🪙")
            if len(u["ok"]) == len(QTASKS) and "all" not in u["ok"]:
                u["ok"].append("all")
                u["pts"] += 5
                notes.append("🎉 Bugungi barcha vazifalar bajarildi! Bonus: +5 🪙")
            if event == "search" and u["by"] and not u["paid"]:
                u["paid"] = 1
                ref = _qget(data, u["by"])
                ref["pts"] += QREF
                ref["refs"] += 1
                others.append((int(u["by"]), f"🤝 Do'stingiz {html.escape(_qname(uid))} botdan foydalandi: +{QREF} 🪙 ARCO coin!"))
        jsave(QUEST, data)
    return notes, others


def _qrank(data, uid):
    mine = data.get(str(uid), {}).get("pts", 0)
    return 1 + sum(1 for v in data.values() if v.get("pts", 0) > mine)


def _qsummary(uid):
    with _q_lock:
        data = jload(QUEST, {})
        u = _qget(data, uid)
        top = sorted(data.items(), key=lambda kv: kv[1].get("pts", 0), reverse=True)[:10]
        top = [{"name": _qname(k), "pts": v.get("pts", 0), "me": k == str(uid)} for k, v in top if v.get("pts", 0) > 0]
        cur, nxt = _qlevel(u["pts"])
        return {"pts": u["pts"], "coins": u["pts"] - u.get("spent", 0), "own": u.get("own", []), "level": cur[1], "next": (nxt[0] - u["pts"]) if nxt else 0,
                "nextName": nxt[1] if nxt else "", "lv": _qlv(u["pts"]), "lvmax": LV_MAX, "lvAt": cur[0],
                "nextAt": nxt[0] if nxt else cur[0], "reward": _qreward(_qlv(u["pts"]) + 1), "units": u.get("units", 0),
                "joined": u.get("first", ""), "found": u.get("found", 0), "games": u.get("games", 0), "paid": u.get("paid", 0),
                "spent": u.get("spent", 0), "streak": u["streak"], "rank": _qrank(data, uid),
                "tasks": [{"title": t, "done": min(u["t"].get(k, 0), g), "goal": g, "reward": r}
                          for k, t, g, r in QTASKS],
                "badges": _qbadges(u), "refs": u["refs"], "top": top,
                "link": f"https://t.me/{BOT}?start=ref_{uid}"}


def _qbuy(uid, tid):
    price = _qprice(tid) if tid >= 1 else None
    if price is None:
        return {"ok": False, "error": "id"}
    with _q_lock:
        data = jload(QUEST, {})
        u = _qget(data, uid)
        if price == 0 or tid in u["own"]:
            return {"ok": True, "coins": u["pts"] - u["spent"], "own": u["own"]}
        if u["pts"] - u["spent"] < price:
            return {"ok": False, "error": "coins", "coins": u["pts"] - u["spent"], "need": price}
        u["spent"] += price
        u["own"].append(tid)
        jsave(QUEST, data)
        return {"ok": True, "coins": u["pts"] - u["spent"], "own": u["own"]}


def _qmember(user):
    if user in admins:
        return True
    try:
        m = api("getChatMember", chat_id=CHANNEL, user_id=user)
        return m["status"] in ("creator", "administrator", "member") or bool(m.get("is_member"))
    except ApiError:
        return False


def _qsend_notes(chat, notes, others):
    if notes:
        try:
            send(chat, "\n".join(notes))
        except Exception:
            pass
    for uid, text in others:
        try:
            send(uid, text, parse_mode="HTML")
        except Exception:
            pass


def _qcommand(chat, user, cmd):
    s = _qsummary(user)
    if cmd == "/coin":
        cmd = "/ball"
    if cmd == "/vazifa":
        lines = [("✅" if t["done"] >= t["goal"] else "⬜") + f" {t['title']} — {t['done']}/{t['goal']} (+{t['reward']})"
                 for t in s["tasks"]]
        return send(chat, "📅 <b>Bugungi vazifalar</b>\n\n" + "\n".join(lines) +
                    f"\n\n🔥 Ketma-ket kun: {s['streak']}\n🪙 ARCO coin: {s['coins']}\n\nProfil: /ball · Reyting: /liga",
                    parse_mode="HTML")
    if cmd == "/ball":
        nxt = f"\n⏭ Keyingi daraja ({s['nextName']}) uchun: {s['next']} coin" if s["next"] else "\n🏆 Eng yuqori daraja!"
        with _q_lock:
            badges = _qbadges(_qget(jload(QUEST, {}), user))
        return send(chat, f"🏅 <b>Sizning profilingiz</b>\n\n{s['level']}\n🪙 ARCO coin: {s['coins']} (jami topilgan: {s['pts']})\n"
                    f"📊 O'rningiz: #{s['rank']}\n🔥 Ketma-ket kun: {s['streak']}\n🤝 Takliflar: {s['refs']}{nxt}\n\n"
                    "🎖 Nishonlar: " + ", ".join(badges), parse_mode="HTML")
    if cmd == "/liga":
        if not s["top"]:
            return send(chat, "🏆 Reyting hozircha bo'sh. /vazifa bilan boshlang!")
        rows = [f"{n}. {html.escape(t['name'])} — {t['pts']}" + (" 👈" if t["me"] else "")
                for n, t in enumerate(s["top"], 1)]
        return send(chat, "🏆 <b>Eng faol foydalanuvchilar</b>\n\n" + "\n".join(rows) +
                    f"\n\nSizning jami coiningiz: {s['pts']} (#{s['rank']})", parse_mode="HTML")
    share = "https://t.me/share/url?url=" + urllib.parse.quote(s["link"]) + "&text=" + urllib.parse.quote(
        "🎧 ARCO MUSIC STUDIO — musiqa bir bosishda!")
    return send(chat, f"🤝 <b>Do'stlarni taklif qiling</b>\n\nHar bir do'st botdan foydalansa: +{QREF} 🪙 ARCO coin.\n\n"
                f"🔗 Sizning havolangiz:\n{s['link']}\n\nTaklif qilganlar: {s['refs']}", parse_mode="HTML",
                reply_markup={"inline_keyboard": [[{"text": "📤 Do'stlarga yuborish", "url": share}]]})


_quest_prev = handle


def handle(update):
    msg = update.get("message") or {}
    q = update.get("callback_query")
    uid = chat = event = None
    before = 0
    try:
        if q:
            uid = q["from"]["id"]
            data = str(q.get("data", ""))
            if data == "save":
                event = "save"
            elif data.startswith("gq:") and data != "gq:next" and data.split(":")[1] != "next":
                event, before = "game", jload(GAME, {}).get(str(uid), 0)
        elif msg.get("chat", {}).get("type") == "private" and "from" in msg:
            uid = chat = msg["from"]["id"]
            text = msg.get("text") or ""
            words = text.split()
            cmd = words[0].split("@")[0].lower() if words else ""
            if cmd == "/start" and len(words) > 1 and words[1].startswith("ref_"):
                ref = words[1][4:]
                if ref.isdigit() and ref != str(uid) and str(uid) not in names_load() and ref in names_load():
                    with _q_lock:
                        data = jload(QUEST, {})
                        u = _qget(data, uid)
                        if not u["by"]:
                            u["by"] = ref
                            jsave(QUEST, data)
            elif cmd == "/coin" and uid == OWNER_ID and len(words) == 3 and words[1].lstrip("-").isdigit() and words[2].lstrip("-").isdigit():
                with _q_lock:
                    data = jload(QUEST, {})
                    _qget(data, words[1])["pts"] += int(words[2])
                    jsave(QUEST, data)
                try:
                    send(int(words[1]), f"🎁 Sizga {words[2]} 🪙 ARCO coin sovg'a qilindi!")
                except Exception:
                    pass
                return send(chat, "✅ Berildi.")
            elif cmd in ("/vazifa", "/ball", "/liga", "/dost", "/coin"):
                if not subscribed(chat, uid):
                    return
                notes, others = _qtouch(uid)
                _qsend_notes(chat, notes, others)
                return _qcommand(chat, uid, cmd)
            elif words and not text.startswith("/") and "://" not in text and not text.startswith(QSKIP):
                event = "search"
    except Exception as e:
        log.error("Quest oldi xatosi: %s", type(e).__name__)
        event = None
    _quest_prev(update)
    if uid is None:
        return
    try:
        if event == "game" and jload(GAME, {}).get(str(uid), 0) <= before:
            event = None
        if q and event is None and not str(q.get("data", "")).startswith("gq:"):
            return
        if event == "search" and not _qmember(uid):
            return
        notes, others = _qtouch(uid, event)
        _qsend_notes(uid, notes, others)
    except Exception as e:
        log.error("Quest xatosi: %s", type(e).__name__)


_q_get = Health.do_GET


def _q_get_new(self):
    route = self.path.split("?")[0]
    if route == "/buy":
        try:
            query = dict(_up.parse_qsl(_up.urlparse(self.path).query))
            uid = _check_user(query.get("initData", ""))
            if uid is None:
                return _check_reply(self, 403, {"ok": False, "error": "initData"})
            return _check_reply(self, 200, _qbuy(uid, int(query.get("id", "0") or 0)))
        except Exception as e:
            log.error("/buy xatosi: %s", type(e).__name__)
            return _check_reply(self, 200, {"ok": False, "error": "server"})
    if route != "/me":
        return _q_get(self)
    try:
        query = dict(_up.parse_qsl(_up.urlparse(self.path).query))
        uid = _check_user(query.get("initData", ""))
        if uid is None:
            return _check_reply(self, 403, {"ok": False, "error": "initData"})
        notes, others = _qtouch(uid)
        _qsend_notes(uid, notes, others)
        return _check_reply(self, 200, dict(_qsummary(uid), ok=True))
    except Exception as e:
        log.error("/me xatosi: %s", type(e).__name__)
        _check_reply(self, 200, {"ok": False, "error": "server"})


Health.do_GET = _q_get_new
Health.do_HEAD = _q_get_new

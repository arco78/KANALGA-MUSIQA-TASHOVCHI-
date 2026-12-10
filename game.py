"""ARCO Coin: o'yin qoidalari (server hisoblaydi, mijozga ishonilmaydi)."""
import math
import time

TZ = 5 * 3600                      # Toshkent vaqti
OFFLINE_CAP = 3 * 3600             # yo'qligida eng ko'pi bilan 3 soatlik daromad
TAP_RATE, TAP_BURST = 25, 80       # soniyasiga eng ko'pi 25 ta bosish
TURBO_SEC, TURBO_CD, TURBO_MULT = 20, 7200, 5
FULL_ENERGY_DAY = 3
REF_JOIN, REF_JOIN_NEW, REF_JOIN_L2 = 5000, 2500, 1000
REF_PCT = (0.10, 0.05)
CONTEST_DAYS = 10
PRIZES = (5_000_000, 1_000_000, 500_000)

LEAGUES = [("Snow Bronze ❄️", 0), ("Snow Silver 🥈", 25_000), ("Snow Gold 🥇", 150_000), ("Frost Platinum 💠", 1_000_000),
           ("Ice Diamond 💎", 5_000_000), ("Aurora Master 🌌", 25_000_000), ("Arctic Legend 👑", 100_000_000)]
BOOSTS = {"mt": ("Multitap", "Har bosishga +1", 1000, 2.0, 20), "el": ("Energiya limiti", "+500 energiya", 1000, 1.9, 20),
          "rl": ("Tiklanish tezligi", "+1 energiya/soniya", 2500, 2.1, 10)}
CARDS = [("santa", "Santa ustaxonasi", "🎅", 500, 100), ("elf", "Elf jamoasi", "🧝", 1500, 280), ("deer", "Bug'u ekspress", "🦌", 4000, 700),
         ("gift", "Sovg'a zavodi", "🎁", 10_000, 1600), ("candy", "Shirinlik labi", "🍬", 25_000, 3800), ("bank", "Qor banki", "🏦", 60_000, 8500),
         ("mine", "Muz koni", "⛏️", 150_000, 20_000), ("star", "Yulduz minorasi", "⭐", 350_000, 44_000),
         ("exch", "Shimol birjasi", "📈", 800_000, 95_000), ("tree", "Kripto archa", "🎄", 1_800_000, 200_000),
         ("aur", "Aurora tuguni", "🌌", 4_000_000, 420_000), ("sleigh", "Mega chana", "🛷", 9_000_000, 900_000)]
CARD_MAX, CARD_GROW = 25, 1.4
TIERS = [("t10", "10K TIER", "Basic Pack", 10_000, 5_000, "🎁"), ("t100", "100K TIER", "Active Pack", 100_000, 25_000, "🎀"),
         ("t200", "200K TIER", "Advanced", 200_000, 60_000, "🎗️"), ("t1m", "1M TIER", "Champion", 1_000_000, 500_000, "👑")]
SKINS = [("ice", "Classic Ice", 0), ("gold", "Gold Rush", 50_000), ("neon", "Neon Red", 250_000), ("emerald", "Emerald", 500_000),
         ("diamond", "Diamond Ice", 2_000_000), ("cosmic", "Cosmic", 10_000_000),
         ("ruby", "Ruby Flame", 1_000_000), ("aurora", "Aurora", 5_000_000), ("sunset", "Sunset", 20_000_000), ("obsidian", "Obsidian", 50_000_000)]
DAILY = [500, 1000, 2000, 4000, 8000, 15_000, 25_000, 50_000, 100_000, 250_000]
TASKS = [("ch", "Kanalga obuna bo'ling", 25_000, "channel", 0), ("r3", "3 ta do'st taklif qiling", 50_000, "refs", 3),
         ("r10", "10 ta do'st taklif qiling", 250_000, "refs", 10), ("r50", "50 ta do'st taklif qiling", 1_500_000, "refs", 50),
         ("c1", "Birinchi kartani oling", 5_000, "cards", 1), ("c5", "5 ta kartani oching", 50_000, "cards", 5),
         ("lg", "Snow Silver ligasiga yeting", 25_000, "league", 1)]
# Mukofot do'koni: (id, toifa, nomi, narxi $ARCO). ml = Mobile Legends, pubg = PUBG Mobile, tk = konkurs bileti.
# Narxlarni shu yerda o'zgartirasiz.
REWARDS = [("ml11", "ml", "11 💎", 200_000), ("ml56", "ml", "56 💎", 1_000_000), ("ml86", "ml", "86 💎", 1_500_000),
           ("ml172", "ml", "172 💎", 3_000_000), ("ml257", "ml", "257 💎", 4_500_000), ("ml429", "ml", "429 💎", 7_500_000),
           ("ml706", "ml", "706 💎", 12_000_000),
           ("uc30", "pubg", "30 UC", 500_000), ("uc60", "pubg", "60 UC", 1_000_000), ("uc325", "pubg", "325 UC", 5_000_000),
           ("uc660", "pubg", "660 UC", 10_000_000), ("uc1800", "pubg", "1800 UC", 27_000_000), ("uc3850", "pubg", "3850 UC", 55_000_000),
           ("uc8100", "pubg", "8100 UC", 110_000_000),
           ("tk1", "tk", "1 ta bilet", 100_000), ("tk5", "tk", "5 ta bilet", 450_000), ("tk20", "tk", "20 ta bilet", 1_600_000)]
TICKETS = {"tk1": 1, "tk5": 5, "tk20": 20}
MAX_PENDING = 3
REWARD_BY = {r[0]: r for r in REWARDS}
CARD_BY = {c[0]: c for c in CARDS}
TIER_BY = {t[0]: t for t in TIERS}
TASK_BY = {t[0]: t for t in TASKS}
SKIN_BY = {s[0]: s for s in SKINS}


def day_of(t):
    return int((t + TZ) // 86400)


def contest_id(t):
    return int((t + TZ) // (CONTEST_DAYS * 86400))


def contest_end(t):
    return (contest_id(t) + 1) * CONTEST_DAYS * 86400 - TZ


def emax(u):
    return 1000 + 500 * u["el"]


def regen(u):
    return 2 + u["rl"]


def tapv(u):
    return 1 + u["mt"]


def pph(u):
    return sum(CARD_BY[k][4] * v for k, v in u["cd"].items() if k in CARD_BY) + u.get("bp", 0)


def card_cost(cid, lvl):
    return int(CARD_BY[cid][3] * CARD_GROW ** lvl)


def boost_cost(key, lvl):
    return int(BOOSTS[key][2] * BOOSTS[key][3] ** lvl)


def league_idx(total):
    idx = 0
    for i, (_, need) in enumerate(LEAGUES):
        if total >= need:
            idx = i
    return idx


def new_user(uid, name, username, t):
    return {"id": uid, "n": name, "un": username, "b": 0.0, "t": 0.0, "mt": 0, "el": 0, "rl": 0, "en": 1000.0, "ent": t,
            "tkn": float(TAP_BURST), "tkt": t, "last": t, "tu": 0, "tr": 0, "cd": {}, "rb": 0, "r1": 0, "r2": 0, "re": 0.0,
            "dy": 0, "dd": -1, "tasks": [], "tiers": [], "sk": "ice", "sks": ["ice"], "ce": 0.0, "ci": contest_id(t),
            "fe": 0, "fd": day_of(t), "taps": 0, "j": int(t), "ban": 0}


def _contest(u, amt, t):
    if u.get("ow"):
        return
    cid = contest_id(t)
    if u["ci"] != cid:
        u["ci"], u["ce"] = cid, 0.0
    u["ce"] += amt


def add_bonus(u, amt):
    """Bonus (mukofot): balansga va umumiy hisobga qo'shiladi, konkurs va referal foiziga kirmaydi."""
    u["b"] += amt
    u["t"] += amt


def add_earn(db, u, amt, t):
    if amt <= 0:
        return
    add_bonus(u, amt)
    _contest(u, amt, t)
    p = db["u"].get(str(u["rb"])) if u["rb"] else None
    if p:
        g = amt * REF_PCT[0]
        add_bonus(p, g)
        p["re"] += g
        p2 = db["u"].get(str(p["rb"])) if p["rb"] else None
        if p2 and p2 is not u:
            g2 = amt * REF_PCT[1]
            add_bonus(p2, g2)
            p2["re"] += g2


def register(db, u, start_param, t):
    """Yangi foydalanuvchini taklif qilgan odamga bog'laydi (faqat bir marta)."""
    if not start_param or not start_param.startswith("ref_") or u["rb"]:
        return
    pid = start_param[4:]
    p = db["u"].get(pid)
    if not p or p["id"] == u["id"] or p["rb"] == u["id"]:
        return
    u["rb"] = p["id"]
    add_bonus(u, REF_JOIN_NEW)
    add_bonus(p, REF_JOIN)
    p["r1"] += 1
    p2 = db["u"].get(str(p["rb"])) if p["rb"] else None
    if p2:
        p2["r2"] += 1
        add_bonus(p2, REF_JOIN_L2)


def tick(db, u, t):
    """Vaqt bo'yicha hisob: passiv daromad, energiya, bosish chegarasi. Offlayn daromadni qaytaradi."""
    dt = max(0.0, t - u["last"])
    gain = 0.0
    rate = pph(u)
    if rate > 0 and dt > 0:
        gain = rate / 3600.0 * min(dt, OFFLINE_CAP)
        add_earn(db, u, gain, t)
    u["last"] = t
    u["en"] = min(float(emax(u)), u["en"] + regen(u) * max(0.0, t - u["ent"]))
    u["ent"] = t
    u["tkn"] = min(float(TAP_BURST), u["tkn"] + TAP_RATE * max(0.0, t - u["tkt"]))
    u["tkt"] = t
    return gain


def do_taps(db, u, n, prev, t):
    try:
        n = int(n)
    except (TypeError, ValueError):
        return 0
    n = max(0, min(n, 600))
    acc = min(n, int(u["tkn"]))
    if acc <= 0:
        return 0
    u["tkn"] -= acc
    span = max(t - prev, 0.001)
    frac = min(1.0, max(0.0, (min(u["tu"], t) - prev) / span)) if u["tu"] > prev else 0.0
    turbo = round(acc * frac)
    use = min(acc - turbo, int(u["en"]))
    u["en"] -= use
    done = turbo + use
    add_earn(db, u, (turbo * TURBO_MULT + use) * tapv(u), t)
    u["taps"] += done
    return done


def _daily_next(u, t):
    """Bugun olinadigan (yoki keyingi) kunlik mukofotning tartib raqami (0 dan)."""
    today = day_of(t)
    if u["dd"] == today:
        return u["dy"] % len(DAILY)
    return (((u["dy"] + 1) if u["dd"] == today - 1 else 1) - 1) % len(DAILY)


def view(db, u, t):
    idx = league_idx(u["t"])
    lo = LEAGUES[idx][1]
    hi = LEAGUES[idx + 1][1] if idx + 1 < len(LEAGUES) else None
    prog = 1.0 if hi is None else (u["t"] - lo) / (hi - lo)
    if u["fd"] != day_of(t):
        u["fd"], u["fe"] = day_of(t), 0
    cid = contest_id(t)
    return {"b": int(u["b"]), "t": int(u["t"]), "tap": tapv(u), "pph": int(pph(u)), "en": int(u["en"]), "emax": emax(u),
            "regen": regen(u), "tu": u["tu"], "tr": u["tr"], "lg": idx, "lgp": round(min(1.0, max(0.0, prog)), 4),
            "mt": u["mt"], "el": u["el"], "rl": u["rl"], "bc": {k: boost_cost(k, u[k]) for k in BOOSTS},
            "cd": {c[0]: [u["cd"].get(c[0], 0), card_cost(c[0], u["cd"].get(c[0], 0)),
                          c[4] * (u["cd"].get(c[0], 0) + 1) - c[4] * u["cd"].get(c[0], 0)] for c in CARDS},
            "dy": u["dy"], "dok": u["dd"] != day_of(t), "dn": _daily_next(u, t),
            "tiers": u["tiers"], "tasks": u["tasks"], "sk": u["sk"], "sks": u["sks"], "r1": u["r1"], "r2": u["r2"],
            "re": int(u["re"]), "fe": FULL_ENERGY_DAY - u["fe"], "ce": int(u["ce"] if u["ci"] == cid else 0),
            "tk": u.get("tk", 0), "cend": contest_end(t), "cards": sum(1 for v in u["cd"].values() if v > 0), "now": t}


def config():
    return {"leagues": LEAGUES, "boosts": {k: list(v) for k, v in BOOSTS.items()}, "cards": [list(c) for c in CARDS],
            "tiers": [list(x) for x in TIERS], "skins": [list(s) for s in SKINS], "daily": DAILY,
            "tasks": [list(x) for x in TASKS], "cmax": CARD_MAX, "turbo": [TURBO_SEC, TURBO_CD, TURBO_MULT],
            "ref": [REF_PCT[0], REF_PCT[1], REF_JOIN, REF_JOIN_NEW], "prizes": list(PRIZES), "rewards": [list(r) for r in REWARDS]}


def err(code):
    return {"ok": False, "e": code}


def act_boost(db, u, key):
    if key not in BOOSTS:
        return err("bad")
    if u[key] >= BOOSTS[key][4]:
        return err("max")
    cost = boost_cost(key, u[key])
    if u["b"] < cost:
        return err("coins")
    u["b"] -= cost
    u[key] += 1
    if key == "el":
        u["en"] = min(u["en"] + 500, float(emax(u)))
    return {"ok": True}


def act_card(db, u, cid):
    if cid not in CARD_BY:
        return err("bad")
    lvl = u["cd"].get(cid, 0)
    if lvl >= CARD_MAX:
        return err("max")
    cost = card_cost(cid, lvl)
    if u["b"] < cost:
        return err("coins")
    u["b"] -= cost
    u["cd"][cid] = lvl + 1
    return {"ok": True}


def act_turbo(db, u, t):
    if t < u["tr"]:
        return err("wait")
    u["tu"], u["tr"] = t + TURBO_SEC, t + TURBO_CD
    return {"ok": True}


def act_energy(db, u, t):
    if u["fd"] != day_of(t):
        u["fd"], u["fe"] = day_of(t), 0
    if u["fe"] >= FULL_ENERGY_DAY:
        return err("limit")
    u["fe"] += 1
    u["en"] = float(emax(u))
    return {"ok": True}


def act_daily(db, u, t):
    today = day_of(t)
    if u["dd"] == today:
        return err("done")
    u["dy"] = u["dy"] + 1 if u["dd"] == today - 1 else 1
    u["dd"] = today
    reward = DAILY[(u["dy"] - 1) % len(DAILY)]
    add_bonus(u, reward)
    return {"ok": True, "reward": reward}


def act_tier(db, u, tid):
    tr = TIER_BY.get(tid)
    if not tr:
        return err("bad")
    if tid in u["tiers"]:
        return err("done")
    if u["t"] < tr[3]:
        return err("locked")
    u["tiers"].append(tid)
    add_bonus(u, tr[4])
    return {"ok": True, "reward": tr[4]}


def _task_ok(u, task, member):
    kind, need = task[3], task[4]
    if kind == "channel":
        return bool(member)
    if kind == "refs":
        return u["r1"] >= need
    if kind == "cards":
        return sum(1 for v in u["cd"].values() if v > 0) >= need
    if kind == "league":
        return league_idx(u["t"]) >= need
    return False


def act_task(db, u, tid, member):
    task = TASK_BY.get(tid)
    if not task:
        return err("bad")
    if tid in u["tasks"]:
        return err("done")
    if not _task_ok(u, task, member):
        return err("notyet")
    u["tasks"].append(tid)
    add_bonus(u, task[2])
    return {"ok": True, "reward": task[2]}


def act_skin(db, u, sid):
    sk = SKIN_BY.get(sid)
    if not sk:
        return err("bad")
    if sid not in u["sks"]:
        if u["b"] < sk[2]:
            return err("coins")
        u["b"] -= sk[2]
        u["sks"].append(sid)
    u["sk"] = sid
    return {"ok": True}


def act_order(db, u, rid, gid, t):
    r = REWARD_BY.get(rid)
    if not r:
        return err("bad")
    if u["b"] < r[3]:
        return err("coins")
    if r[1] == "tk":
        u["b"] -= r[3]
        u["tk"] = u.get("tk", 0) + TICKETS[rid]
        return {"ok": True, "tk": u["tk"]}
    gid = "".join(ch for ch in str(gid or "") if ch.isprintable()).strip()[:40]
    if len(gid) < 4:
        return err("gid")
    orders = db.setdefault("orders", [])
    if sum(1 for o in orders if o["u"] == u["id"] and o["st"] == 0) >= MAX_PENDING:
        return err("pending")
    u["b"] -= r[3]
    db["oid"] = db.get("oid", 0) + 1
    o = {"id": db["oid"], "u": u["id"], "r": rid, "g": gid, "c": r[3], "t": int(t), "st": 0}
    orders.append(o)
    return {"ok": True, "oid": o["id"], "order": o}


def my_orders(db, u):
    mine = [o for o in db.get("orders", []) if o["u"] == u["id"]][-10:]
    return {"ok": True, "orders": [{"id": o["id"], "r": o["r"], "g": o["g"], "st": o["st"], "t": o["t"]} for o in reversed(mine)]}


_lb = {"t": 0.0, "list": [], "rank": {}}


def _board(db, t):
    if t - _lb["t"] > 20 or not _lb["list"]:
        lst = sorted((x for x in db["u"].values() if not x["ban"]), key=lambda x: -x["t"])
        _lb["list"] = lst[:100]
        _lb["rank"] = {x["id"]: i + 1 for i, x in enumerate(lst)}
        _lb["t"] = t
    return _lb


def top(db, u, t):
    lb = _board(db, t)
    return {"ok": True, "top": [{"n": x["n"], "t": int(x["t"]), "lg": league_idx(x["t"]), "me": x["id"] == u["id"]} for x in lb["list"][:50]],
            "rank": lb["rank"].get(u["id"], len(db["u"])), "users": len(db["u"])}


def contest(db, u, t):
    cid = contest_id(t)
    rows = sorted((x for x in db["u"].values() if x["ci"] == cid and x["ce"] > 0 and not x["ban"]), key=lambda x: -x["ce"])
    mine = next((i + 1 for i, x in enumerate(rows) if x["id"] == u["id"]), 0)
    return {"ok": True, "top": [{"n": x["n"], "c": int(x["ce"]), "me": x["id"] == u["id"]} for x in rows[:20]], "rank": mine,
            "end": contest_end(t), "prize": db["meta"].get("prize", "5 000 000 $ARCO"), "prizes": list(PRIZES),
            "last": db["meta"].get("last")}


def friends(db, u, t):
    rows = [x for x in db["u"].values() if x["rb"] == u["id"]]
    rows.sort(key=lambda x: -x["t"])
    return {"ok": True, "list": [{"n": x["n"], "t": int(x["t"])} for x in rows[:30]]}


def finalize_contest(db, cid):
    """Tugagan konkurs g'oliblarini aniqlaydi va mukofot beradi. Xabarlar ro'yxatini qaytaradi."""
    rows = sorted((x for x in db["u"].values() if x["ci"] == cid and x["ce"] > 0 and not x["ban"]), key=lambda x: -x["ce"])[:3]
    out, top3 = [], []
    for i, x in enumerate(rows):
        add_bonus(x, PRIZES[i])
        top3.append({"n": x["n"], "c": int(x["ce"])})
        out.append((x["id"], f"🏆 Konkurs yakunlandi! Siz {i + 1}-o'rinni egalladingiz.\nMukofot: +{PRIZES[i]:,} $ARCO".replace(",", " ")))
    db["meta"]["last"] = {"id": cid, "top": top3}
    return out


def handle(db, u, t, req):
    """Bitta so'rovni bajaradi. req: dict (a = amal)."""
    a = req.get("a")
    prev = u["last"]
    off = tick(db, u, t)
    taps = do_taps(db, u, req.get("n", 0), prev, t) if a in ("sync", "init") else 0
    res = {"ok": True}
    if a == "boost":
        res = act_boost(db, u, req.get("k"))
    elif a == "card":
        res = act_card(db, u, req.get("k"))
    elif a == "turbo":
        res = act_turbo(db, u, t)
    elif a == "energy":
        res = act_energy(db, u, t)
    elif a == "daily":
        res = act_daily(db, u, t)
    elif a == "tier":
        res = act_tier(db, u, req.get("k"))
    elif a == "task":
        res = act_task(db, u, req.get("k"), req.get("_m"))
    elif a == "skin":
        res = act_skin(db, u, req.get("k"))
    elif a == "order":
        res = act_order(db, u, req.get("k"), req.get("g"), t)
    elif a == "orders":
        res = my_orders(db, u)
    elif a == "top":
        res = top(db, u, t)
    elif a == "contest":
        res = contest(db, u, t)
    elif a == "friends":
        res = friends(db, u, t)
    elif a not in ("sync", "init"):
        res = err("bad")
    res["s"] = view(db, u, t)
    res["taps"] = taps
    if a == "init":
        res["cfg"] = config()
        res["off"] = int(off) if (t - prev) > 60 else 0
    return res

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

# 5 ta Xarita: (id, nomi, emoji, ochish_narxi, xarita_daromad_koeffitsienti)
MAPS = [
    ("m_snow", "Qorli Vodiy", "❄️", 0, 1.0),
    ("m_neon", "Neon Shahar", "🔴", 500_000, 1.25),
    ("m_magma", "Vulqon Vodiysi", "🌋", 5_000_000, 1.5),
    ("m_orbit", "Kosmik Stansiya", "🌌", 50_000_000, 1.85),
    ("m_citadel", "ARCO Imperiyasi", "👑", 250_000_000, 2.25),
]

# Har bir xarita ichida 10 tadan pribor/karta:
# map_id: [(card_id, nomi, emoji, boshlangich_narx, soatlik_daromad), ...]
MAP_CARDS = {
    "m_snow": [
        ("sn1", "Qor burg'ulagich", " drill" if False else "🧊", 1_000, 250),
        ("sn2", "Termo-stansiya", "🌡️", 2_500, 550),
        ("sn3", "Muz generatori", "❄️", 6_000, 1_200),
        ("sn4", "Shamol turbinasi", "💨", 14_000, 2_700),
        ("sn5", "Qorli radar", "📡", 32_000, 6_000),
        ("sn6", "Kristal stansiya", "💠", 75_000, 13_500),
        ("sn7", "Chana yo'li", "🛷", 170_000, 30_000),
        ("sn8", "Muz ombori", "🏭", 380_000, 66_000),
        ("sn9", "Qorli mayoq", "🗼", 850_000, 145_000),
        ("sn10", "Arktika markazi", "🏔️", 1_900_000, 320_000),
    ],
    "m_neon": [
        ("nn1", "Neon reaktor", "⚡", 25_000, 5_500),
        ("nn2", "Kiber-kassa", "💳", 55_000, 12_000),
        ("nn3", "Lazer minorasi", "🔴", 120_000, 26_000),
        ("nn4", "Reklama ekrani", "📺", 260_000, 56_000),
        ("nn5", "Tranzit stansiyasi", "🚇", 580_000, 125_000),
        ("nn6", "Server markazi", "🖥️", 1_300_000, 275_000),
        ("nn7", "Drondrom", "🛸", 2_900_000, 600_000),
        ("nn8", "Neon zavodi", "🏭", 6_500_000, 1_300_000),
        ("nn9", "Impuls qalqoni", "🛡️", 14_500_000, 2_850_000),
        ("nn10", "Mega-gumbaz", "🌆", 32_000_000, 6_200_000),
    ],
    "m_magma": [
        ("mg1", "Magma nasosi", "🔥", 300_000, 65_000),
        ("mg2", "Issiqlik pechi", "♨️", 650_000, 140_000),
        ("mg3", "Bazalt koni", "🪨", 1_450_000, 310_000),
        ("mg4", "Bug' turbinasi", "⚙️", 3_200_000, 680_000),
        ("mg5", "Lava ko'prigi", "🌉", 7_100_000, 1_500_000),
        ("mg6", "Geotermal stansiya", "🌋", 15_800_000, 3_300_000),
        ("mg7", "Kul filtri", "🌫️", 35_000_000, 7_200_000),
        ("mg8", "Magma yadrosi", "☢️", 78_000_000, 15_800_000),
        ("mg9", "Olovli qalqon", "🛡️", 175_000_000, 34_500_000),
        ("mg10", "Krater markazi", "💥", 390_000_000, 76_000_000),
    ],
    "m_orbit": [
        ("ob1", "Quyosh paneli", "☀️", 3_500_000, 750_000),
        ("ob2", "Kislorod moduli", "🫧", 7_800_000, 1_650_000),
        ("ob3", "Antennali tarmoq", "🛰️", 17_500_000, 3_600_000),
        ("ob4", "Meteorit qalqoni", "☄️", 39_000_000, 8_000_000),
        ("ob5", "Gravitatsiya halqasi", "🪐", 86_000_000, 17_500_000),
        ("ob6", "Kosmik dok", "🚀", 190_000_000, 38_500_000),
        ("ob7", "Kvant kompyuteri", "💻", 420_000_000, 85_000_000),
        ("ob8", "Yoqilg'i baki", "⛽", 930_000_000, 188_000_000),
        ("ob9", "Orbita laboratoriyasi", "🔬", 2_050_000_000, 415_000_000),
        ("ob10", "Yulduzli darvoza", "🌌", 4_500_000_000, 910_000_000),
    ],
    "m_citadel": [
        ("ct1", "ARCO markazi", "🅰️", 40_000_000, 8_500_000),
        ("ct2", "Tanga zarb sexi", "🪙", 90_000_000, 19_000_000),
        ("ct3", "VIP xazina", "💰", 200_000_000, 42_000_000),
        ("ct4", "Xavfsizlik tizimi", "🔐", 440_000_000, 92_000_000),
        ("ct5", "Global birja", "📊", 980_000_000, 205_000_000),
        ("ct6", "Turnir arenasi", "🏟️", 2_150_000_000, 450_000_000),
        ("ct7", "Legendalar zali", "🏛️", 4_750_000_000, 990_000_000),
        ("ct8", "Kripto-xob", "🌐", 10_500_000_000, 2_180_000_000),
        ("ct9", "Tizim yadrosi", "🧠", 23_000_000_000, 4_800_000_000),
        ("ct10", "Imperator taxti", "👑", 50_000_000_000, 10_500_000_000),
    ],
}

TIERS = [("t10", "10K TIER", "Basic Pack", 10_000, 5_000, "🎁"), ("t100", "100K TIER", "Active Pack", 100_000, 25_000, "🎀"),
         ("t200", "200K TIER", "Advanced", 200_000, 60_000, "🎗️"), ("t1m", "1M TIER", "Champion", 1_000_000, 500_000, "👑")]

# 22 ta Skin: (id, nomi, narxi, uslub_turi)
SKINS = [
    ("ice", "Classic Ice", 0, "coin"),
    ("gold", "Gold Rush", 50_000, "coin"),
    ("neon", "Neon Red", 250_000, "coin"),
    ("emerald", "Emerald", 500_000, "coin"),
    ("diamond", "Diamond Ice", 2_000_000, "coin"),
    ("cosmic", "Cosmic", 10_000_000, "coin"),
    ("ruby", "Ruby Flame", 1_000_000, "coin"),
    ("aurora", "Aurora", 5_000_000, "coin"),
    ("sunset", "Sunset", 20_000_000, "coin"),
    ("obsidian", "Obsidian", 50_000_000, "coin"),
    ("arco_crimson", "ARCO Crimson", 1_500_000, "neon"),
    ("dark_glass", "Dark Glass", 3_500_000, "glass"),
    ("cyber_samurai", "Cyber Samurai", 8_000_000, "neon"),
    ("magma_core", "Magma Core", 15_000_000, "fire"),
    ("blood_moon", "Blood Moon", 25_000_000, "neon"),
    ("arctic_crown", "Arctic Crown", 40_000_000, "ice"),
    ("shadow_viper", "Shadow Viper", 65_000_000, "dark"),
    ("plasma_blue", "Plasma Blue", 90_000_000, "cyber"),
    ("toxic_lime", "Toxic Lime", 120_000_000, "cyber"),
    ("royal_purple", "Royal Purple", 160_000_000, "vip"),
    ("solar_flare", "Solar Flare", 220_000_000, "fire"),
    ("zero_gravity", "Zero Gravity", 300_000_000, "space"),
]

DAILY = [500, 1000, 2000, 4000, 8000, 15_000, 25_000, 50_000, 100_000, 250_000]
TASKS = [("ch", "Kanalga obuna bo'ling", 25_000, "channel", 0), ("r3", "3 ta do'st taklif qiling", 50_000, "refs", 3),
         ("r10", "10 ta do'st taklif qiling", 250_000, "refs", 10), ("r50", "50 ta do'st taklif qiling", 1_500_000, "refs", 50),
         ("c1", "Birinchi kartani oling", 5_000, "cards", 1), ("c5", "5 ta kartani oching", 50_000, "cards", 5),
         ("lg", "Snow Silver ligasiga yeting", 25_000, "league", 1)]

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
MAP_BY = {m[0]: m for m in MAPS}
MAP_CARD_BY = {c[0]: (mid, c) for mid, lst in MAP_CARDS.items() for c in lst}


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


def current_map(u):
    mp = u.get("mp", "m_snow")
    return mp if mp in MAP_BY else "m_snow"


def map_mult(u):
    return MAP_BY[current_map(u)][4]


def map_card_cost(cid, lvl):
    _, c = MAP_CARD_BY[cid]
    return int(c[3] * CARD_GROW ** lvl)


def pph(u):
    base = sum(CARD_BY[k][4] * v for k, v in u["cd"].items() if k in CARD_BY)
    mcards = sum(MAP_CARD_BY[k][1][4] * v for k, v in u.get("mcd", {}).items() if k in MAP_CARD_BY)
    return (base + mcards) * map_mult(u) + u.get("bp", 0)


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
            "tkn": float(TAP_BURST), "tkt": t, "last": t, "tu": 0, "tr": 0, "cd": {}, "mcd": {},
            "mp": "m_snow", "mps": ["m_snow"], "rb": 0, "r1": 0, "r2": 0, "re": 0.0,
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
    mcd_u = u.setdefault("mcd", {})
    mps_u = u.setdefault("mps", ["m_snow"])
    mult = map_mult(u)
    mcd_view = {}
    for _, lst in MAP_CARDS.items():
        for c in lst:
            lvl = mcd_u.get(c[0], 0)
            mcd_view[c[0]] = [lvl, map_card_cost(c[0], lvl), int(c[4] * mult)]
    return {"b": int(u["b"]), "t": int(u["t"]), "tap": tapv(u), "pph": int(pph(u)), "en": int(u["en"]), "emax": emax(u),
            "regen": regen(u), "tu": u["tu"], "tr": u["tr"], "lg": idx, "lgp": round(min(1.0, max(0.0, prog)), 4),
            "mt": u["mt"], "el": u["el"], "rl": u["rl"], "bc": {k: boost_cost(k, u[k]) for k in BOOSTS},
            "cd": {c[0]: [u["cd"].get(c[0], 0), card_cost(c[0], u["cd"].get(c[0], 0)),
                          c[4] * (u["cd"].get(c[0], 0) + 1) - c[4] * u["cd"].get(c[0], 0)] for c in CARDS},
            "mp": current_map(u), "mps": mps_u, "mcd": mcd_view,
            "dy": u["dy"], "dok": u["dd"] != day_of(t), "dn": _daily_next(u, t),
            "tiers": u["tiers"], "tasks": u["tasks"], "sk": u["sk"], "sks": u["sks"], "r1": u["r1"], "r2": u["r2"],
            "re": int(u["re"]), "fe": FULL_ENERGY_DAY - u["fe"], "ce": int(u["ce"] if u["ci"] == cid else 0),
            "tk": u.get("tk", 0), "cend": contest_end(t),
            "cards": sum(1 for v in u["cd"].values() if v > 0) + sum(1 for v in mcd_u.values() if v > 0), "now": t}


def config():
    return {"leagues": LEAGUES, "boosts": {k: list(v) for k, v in BOOSTS.items()}, "cards": [list(c) for c in CARDS],
            "maps": [list(m) for m in MAPS], "map_cards": {k: [list(x) for x in v] for k, v in MAP_CARDS.items()},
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


def act_map(db, u, mid):
    m = MAP_BY.get(mid)
    if not m:
        return err("bad")
    mps = u.setdefault("mps", ["m_snow"])
    if mid not in mps:
        if u["b"] < m[3]:
            return err("coins")
        u["b"] -= m[3]
        mps.append(mid)
    u["mp"] = mid
    return {"ok": True}


def act_map_card(db, u, cid):
    if cid not in MAP_CARD_BY:
        return err("bad")
    mcd = u.setdefault("mcd", {})
    lvl = mcd.get(cid, 0)
    if lvl >= CARD_MAX:
        return err("max")
    cost = map_card_cost(cid, lvl)
    if u["b"] < cost:
        return err("coins")
    u["b"] -= cost
    mcd[cid] = lvl + 1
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
        total_cards = sum(1 for v in u["cd"].values() if v > 0) + sum(1 for v in u.get("mcd", {}).values() if v > 0)
        return total_cards >= need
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
    rows = sorted((x for x in db["u"].values() if x.get("ci") == cid and not x.get("ban")), key=lambda x: -x.get("ce", 0))
    mine = next((i + 1 for i, x in enumerate(rows) if x["id"] == u["id"]), len(rows) + 1)
    return {"ok": True, "top": [{"n": x["n"], "c": int(x.get("ce", 0)), "me": x["id"] == u["id"]} for x in rows[:20]], "rank": mine,
            "end": contest_end(t), "prize": db["meta"].get("prize", "5 000 000 $ARCO"), "prizes": list(PRIZES),
            "last": db["meta"].get("last")}

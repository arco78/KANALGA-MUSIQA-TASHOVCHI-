import json, threading, time
import __main__ as bot

STATS = bot.FILE.parent / "stats.json"
lock = threading.Lock()


def load():
    try:
        return json.loads(STATS.read_text())
    except Exception:
        return {"since": time.strftime("%Y-%m-%d"), "users": {}, "searches": 0,
                "posts": 0, "saves": 0, "files": 0, "today": {}}


def track(update):
    msg, query = update.get("message"), update.get("callback_query")
    src = (msg or query or {}).get("from")
    if not src or src.get("is_bot"):
        return
    day = time.strftime("%Y-%m-%d")
    with lock:
        d = load()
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
            elif bot.media(msg):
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


def report():
    d = load()
    day = time.strftime("%Y-%m-%d")
    week_day = time.strftime("%Y-%m-%d", time.localtime(time.time() - 7 * 86400))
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
            f"🛡 Adminlar: <b>{len(bot.admins)}</b>")


old_handle = bot.handle


def handle(update):
    try:
        track(update)
    except Exception as e:
        bot.log.error("stats xato: %s", e)
    msg = update.get("message") or {}
    if msg.get("from", {}).get("id") == bot.OWNER_ID and msg["chat"]["type"] == "private":
        words = msg.get("text", "").split()
        raw = msg.get("web_app_data", {}).get("data", "").replace(" ", "")
        if (words and words[0].split("@")[0].lower() == "/stats") or '"action":"stats"' in raw:
            return bot.send(msg["chat"]["id"], report(), parse_mode="HTML")
    old_handle(update)


bot.handle = handle
bot.main()

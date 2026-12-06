# ===== SUPPORT TIZIMI =====
SUPPORT_ASK = "✍️ Support: savolingizni shu xabarga javob qilib yozing."


def support_target(msg):
    reply = msg.get("reply_to_message") or {}
    if not reply.get("from", {}).get("is_bot"):
        return None
    first = (reply.get("text") or reply.get("caption") or "").split("\n")[0]
    return to_id(first[9:]) if first.startswith("#support_") else None


def support_send(msg, chat, user, text):
    info = msg["from"]
    name = "@" + info["username"] if info.get("username") else info.get("first_name", "")
    head = f"#support_{user}\n👤 {name}\n↩️ Javob berish uchun shu xabarga reply qiling."
    sent = 0
    for admin in sorted(admins):
        try:
            if text:
                api("sendMessage", chat_id=admin, text=f"{head}\n\n{text[:3500]}")
            else:
                caption = f"{head}\n\n{msg.get('caption', '')}"[:1000]
                api("copyMessage", chat_id=admin, from_chat_id=chat,
                    message_id=msg["message_id"], caption=caption)
            sent += 1
        except ApiError as e:
            log.error("Support yuborilmadi: %s", e)
    send(chat, "✅ Xabaringiz adminlarga yuborildi." if sent else "❌ Yuborilmadi, keyinroq urining.")


def support(update):
    msg = update.get("message")
    if not msg or "from" not in msg or msg["chat"]["type"] != "private":
        return False
    chat, user = msg["chat"]["id"], msg["from"]["id"]
    text = msg.get("text", "")
    words = text.split(maxsplit=1)
    command = words[0].split("@")[0].lower() if words else ""
    target = support_target(msg) if user in admins else None
    asked = (msg.get("reply_to_message") or {})
    answering = asked.get("from", {}).get("is_bot") and asked.get("text") == SUPPORT_ASK
    if not (target or answering or command == "/support"):
        return False
    if target:
        try:
            api("sendMessage", chat_id=target, text="💬 Support javobi:")
            api("copyMessage", chat_id=target, from_chat_id=chat, message_id=msg["message_id"])
            send(chat, "✅ Javob yuborildi.")
        except ApiError as e:
            send(chat, f"❌ Javob yuborilmadi: {e}")
        return True
    if not subscribed(chat, user):
        return True
    if command == "/support":
        text = words[1] if len(words) > 1 else ""
        if not text:
            send(chat, SUPPORT_ASK, reply_markup={"force_reply": True})
            return True
    support_send(msg, chat, user, text)
    return True


handle_other = handle


def handle(update):
    if not support(update):
        handle_other(update)


STATS = FILE.parent / "stats.json"
stats_lock = threading.Lock()


def stats_load():
    try:
        return json.loads(STATS.read_text())
    except Exception:
        return {"since": time.strftime("%Y-%m-%d"), "users": {}, "searches": 0,
                "posts": 0, "saves": 0, "files": 0, "today": {}}


def stats_track(update):
    msg, query = update.get("message"), update.get("callback_query")
    src = (msg or query or {}).get("from")
    if not src or src.get("is_bot"):
        return
    day = time.strftime("%Y-%m-%d")
    with stats_lock:
        d = stats_load()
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
            elif media(msg):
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


def stats_text():
    d = stats_load()
    day = time.strftime("%Y-%m-%d")
    week = time.time() - 7 * 86400
    week_day = time.strftime("%Y-%m-%d", time.localtime(week))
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
            f"🛡 Adminlar: <b>{len(admins)}</b>")


handle_support = handle


BUTTONS = {"💾 Saqlanganlar": "/saved", "🆘 Support": "/support"}


def handle(update):
    msg0 = update.get("message") or {}
    if msg0.get("text") == "🔎 Qidirish":
        return send(msg0["chat"]["id"], "🔎 Qo'shiq yoki ijrochi nomini yozing 👇")
    if msg0.get("text") in BUTTONS:
        msg0["text"] = BUTTONS[msg0["text"]]
    try:
        stats_track(update)
    except Exception as e:
        log.error("stats xato: %s", e)
    msg = update.get("message") or {}
    if msg.get("from", {}).get("id") == OWNER_ID and msg["chat"]["type"] == "private":
        text = msg.get("text", "").split()
        wa = msg.get("web_app_data", {}).get("data", "")
        if (text and text[0].split("@")[0].lower() == "/stats") or '"action":"stats"' in wa.replace(" ", ""):
            return send(msg["chat"]["id"], stats_text(), parse_mode="HTML")
    handle_support(update)


if __name__ == "__main__":
    main()

# ===== BLOKLASH VA SPAMDAN HIMOYA: /ban ID, /unban ID, /banlar =====
BANS = FILE.parent / "bans.json"
spam = {}
_ban_prev = handle


def handle(update):
    msg = update.get("message") or {}
    src = (msg or update.get("callback_query") or {}).get("from") or (update.get("callback_query") or {}).get("from")
    if src and src["id"] != OWNER_ID and src["id"] not in admins:
        if str(src["id"]) in jload(BANS, []):
            return
        now = time.time()
        recent = [t for t in spam.get(src["id"], []) if now - t < 10] + [now]
        spam[src["id"]] = recent
        if len(recent) > 8:
            if len(recent) == 9:
                send(src["id"], "⏳ Juda tez yozyapsiz. Bir oz kuting.")
            return
    words = msg.get("text", "").split()
    cmd = words[0].split("@")[0].lower() if words else ""
    if cmd in ("/ban", "/unban", "/banlar") and src and src["id"] == OWNER_ID and msg["chat"]["type"] == "private":
        chat = msg["chat"]["id"]
        bans = jload(BANS, [])
        if cmd == "/banlar":
            return send(chat, "🚫 Bloklanganlar:\n" + ("\n".join(bans) if bans else "yo'q"))
        target = to_id(words[1]) if len(words) > 1 else None
        if not target or target == OWNER_ID:
            return send(chat, "❌ ID noto'g'ri. Namuna: /ban 123456789")
        if cmd == "/ban" and str(target) not in bans:
            bans.append(str(target))
        if cmd == "/unban" and str(target) in bans:
            bans.remove(str(target))
        jsave(BANS, bans)
        return send(chat, f"{'🚫 Bloklandi' if cmd == '/ban' else '✅ Blokdan chiqdi'}: {target}")
    _ban_prev(update)
  

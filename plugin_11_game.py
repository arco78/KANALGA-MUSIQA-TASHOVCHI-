# ===== "QO'SHIQNI TOP" O'YINI: /oyin, /reyting =====
import random

GAME = FILE.parent / "game.json"
ARTISTS = ["Taylor Swift", "Ed Sheeran", "Dua Lipa", "The Weeknd", "Rihanna", "Eminem", "Imagine Dragons",
           "Coldplay", "Adele", "Bruno Mars", "Billie Eilish", "Shakira", "Maroon 5", "Drake", "Ariana Grande"]
games = {}


def new_round(chat):
    names = {}
    for _ in range(4):
        artist = random.choice(ARTISTS)
        names = {}
        for s in find(artist):
            if s.get("previewUrl") and s.get("trackName") and s.get("artistName", "").lower().startswith(
                    artist.lower()[:5]):
                names.setdefault(s["trackName"].split(" (")[0][:40], s)
        if len(names) >= 4:
            break
    if len(names) < 4:
        return send(chat, "😕 Hozir savol tayyorlanmadi, keyinroq urinib ko'ring.")
    pick = random.sample(list(names.items()), 4)
    right = random.randrange(4)
    gid = str(int(time.time() * 1000))[-9:]
    games[gid] = {"ans": right, "done": [], "title": pick[right][0]}
    while len(games) > 200:
        games.pop(next(iter(games)))
    rows = [[{"text": f"{n + 1}. {name}", "callback_data": f"gq:{gid}:{n}"}] for n, (name, _) in enumerate(pick)]
    try:
        api("sendAudio", 40, chat_id=chat, audio=pick[right][1]["previewUrl"],
            caption=f"🎮 Bu qaysi qo'shiq?\n🎤 Ijrochi: {pick[right][1].get('artistName', '?')}",
            reply_markup={"inline_keyboard": rows})
    except ApiError as e:
        log.error("O'yin audiosi yuborilmadi: %s", e)
        send(chat, "😕 Audio yuborilmadi, qayta urinib ko'ring: /oyin")


_game_prev = handle


def handle(update):
    q = update.get("callback_query")
    if q and str(q.get("data", "")).startswith("gq:"):
        parts = q["data"].split(":")
        chat, mid, uid = q["message"]["chat"]["id"], q["message"]["message_id"], str(q["from"]["id"])
        if parts[1] == "next":
            api("answerCallbackQuery", callback_query_id=q["id"])
            return new_round(chat)
        g = games.get(parts[1])
        if not g:
            return api("answerCallbackQuery", callback_query_id=q["id"], text="Bu savol eskirgan. /oyin")
        if uid in g["done"]:
            return api("answerCallbackQuery", callback_query_id=q["id"], text="Siz allaqachon javob berdingiz.")
        g["done"].append(uid)
        try:
            right = int(parts[2]) == g["ans"]
        except (ValueError, IndexError):
            right = False
        data = jload(GAME, {})
        if right:
            data[uid] = data.get(uid, 0) + 1
            jsave(GAME, data)
        api("answerCallbackQuery", callback_query_id=q["id"], show_alert=True,
            text=(f"✅ To'g'ri! +1 ball. Jami: {data.get(uid, 0)}" if right
                  else f"❌ Noto'g'ri. To'g'ri javob: {g['title']}"))
        try:
            api("editMessageReplyMarkup", chat_id=chat, message_id=mid,
                reply_markup={"inline_keyboard": [[{"text": "🎮 Keyingi savol", "callback_data": "gq:next"}]]})
        except ApiError:
            pass
        return
    msg = update.get("message") or {}
    words = msg.get("text", "").split()
    cmd = words[0].split("@")[0].lower() if words else ""
    if cmd in ("/oyin", "/reyting") and msg.get("chat", {}).get("type") == "private":
        chat, user = msg["chat"]["id"], msg["from"]["id"]
        if not subscribed(chat, user):
            return
        if cmd == "/oyin":
            return new_round(chat)
        data = jload(GAME, {})
        board = sorted(data.items(), key=lambda kv: kv[1], reverse=True)[:10]
        if not board:
            return send(chat, "🏆 Reyting hozircha bo'sh. /oyin bilan boshlang!")
        names = names_load()
        lines = []
        for n, (uid, pts) in enumerate(board, 1):
            u, full = names.get(uid, ["", ""])
            lines.append(f"{n}. {('@' + u) if u else (html.escape(full) or uid)} — {pts}")
        return send(chat, "🏆 <b>O'yin reytingi</b>\n\n" + "\n".join(lines) + f"\n\nSizning ballingiz: {data.get(str(user), 0)}\n"
                    "O'ynash: /oyin", parse_mode="HTML")
    _game_prev(update)
  

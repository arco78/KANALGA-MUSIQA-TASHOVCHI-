# ===== IJROCHI SAHIFASI: /artist ism =====
_artist_prev = handle


def handle(update):
    msg = update.get("message") or {}
    words = msg.get("text", "").split(maxsplit=1)
    if (words and words[0].split("@")[0].lower() == "/artist" and msg.get("chat", {}).get("type") == "private"):
        chat, user = msg["chat"]["id"], msg["from"]["id"]
        if not subscribed(chat, user):
            return
        name = words[1].strip()[:60] if len(words) > 1 else ""
        if not name:
            return send(chat, "🎤 Ijrochi nomini yozing. Namuna: /artist Coldplay")
        args = urllib.parse.urlencode({"term": name, "media": "music", "entity": "song",
                                       "attribute": "artistTerm", "limit": 25})
        try:
            with urllib.request.urlopen("https://itunes.apple.com/search?" + args, timeout=15) as res:
                songs = json.load(res)["results"]
        except Exception:
            return send(chat, "😕 Qidiruvda xato, keyinroq urinib ko'ring.")
        seen, rows = set(), []
        for s in songs:
            title = s.get("trackName", "").split(" (")[0]
            if title and title.lower() not in seen:
                seen.add(title.lower())
                rows.append([{"text": f"{len(rows) + 1}. {title}"[:60], "url": youtube(name_of(s))}])
            if len(rows) == 10:
                break
        if not rows:
            return send(chat, "😕 Bu ijrochi topilmadi.")
        artist = songs[0].get("artistName", name)
        return send(chat, f"🎤 <b>{html.escape(artist)}</b> — mashhur qo'shiqlar\n(bosing: YouTube'da tinglash)",
                    parse_mode="HTML", reply_markup={"inline_keyboard": rows})
    _artist_prev(update)
          

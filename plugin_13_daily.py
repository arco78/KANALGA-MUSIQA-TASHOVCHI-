# ===== KUN QO'SHIG'I: har kuni 09:00 (Toshkent), egasi uchun /kunqoshigi =====
DAILY = FILE.parent / "daily.json"


def post_daily():
    top = [k for k, _ in sorted(jload(TOP, {}).items(), key=lambda kv: kv[1], reverse=True)[:5]]
    terms = top + ARTISTS if "ARTISTS" in globals() else top or ["Coldplay"]
    random.shuffle(terms)
    for term in terms[:6]:
        songs = [s for s in find(term) if s.get("previewUrl")]
        if songs:
            s = random.choice(songs)
            name = name_of(s)
            markup = rx_markup({})
            markup["inline_keyboard"].append([{"text": "▶️ To'liq tinglash (YouTube)", "url": youtube(name)}])
            api("sendAudio", 40, chat_id=CHANNEL, audio=s["previewUrl"], title=s.get("trackName", ""),
                performer=s.get("artistName", ""),
                caption=f"🌅 <b>Kun qo'shig'i</b>\n🎵 {html.escape(name)}\n\n🎧 {CHANNEL}",
                parse_mode="HTML", reply_markup=markup)
            return True
    return False


def daily_loop():
    while True:
        time.sleep(60)
        try:
            now = time.gmtime(time.time() + 5 * 3600)
            day = time.strftime("%Y-%m-%d", now)
            if now.tm_hour == 9 and jload(DAILY, {}).get("last") != day:
                jsave(DAILY, {"last": day})
                post_daily()
        except Exception:
            log.exception("Kun qo'shig'i xatosi")


threading.Thread(target=daily_loop, daemon=True).start()
_daily_prev = handle


def handle(update):
    msg = update.get("message") or {}
    words = msg.get("text", "").split()
    if (words and words[0].split("@")[0].lower() == "/kunqoshigi" and msg.get("from", {}).get("id") == OWNER_ID
            and msg["chat"]["type"] == "private"):
        try:
            ok = post_daily()
        except ApiError as e:
            return send(msg["chat"]["id"], f"❌ Xato: {e}")
        return send(msg["chat"]["id"], "✅ Kanalga joylandi." if ok else "😕 Qo'shiq topilmadi.")
    _daily_prev(update)
  

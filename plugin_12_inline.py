# ===== INLINE REJIM: istalgan chatda @bot qo'shiq nomi =====
# Eslatma: BotFather'da /setinline ni yoqish kerak.
_inl_api = api


def api(method, wait=20, **params):
    if method == "getUpdates":
        params["allowed_updates"] = ["message", "callback_query", "inline_query"]
    return _inl_api(method, wait, **params)


_inl_prev = handle


def handle(update):
    iq = update.get("inline_query")
    if iq:
        text = (iq.get("query") or "").strip()[:100]
        results = []
        if len(text) >= 2:
            for s in find(text)[:20]:
                if not s.get("trackName"):
                    continue
                name = name_of(s)
                body = f"🎵 {name}"
                if s.get("trackViewUrl"):
                    body += "\n" + s["trackViewUrl"]
                results.append({
                    "type": "article", "id": str(s.get("trackId", len(results))),
                    "title": s.get("trackName", "")[:60], "description": s.get("artistName", ""),
                    "thumbnail_url": s.get("artworkUrl100", ""),
                    "input_message_content": {"message_text": body},
                    "reply_markup": {"inline_keyboard": [
                        [{"text": "▶️ YouTube", "url": youtube(name)}],
                        [{"text": "🎧 @" + BOT, "url": "https://t.me/" + BOT}]]}})
        try:
            api("answerInlineQuery", inline_query_id=iq["id"], results=results[:20], cache_time=300,
                is_personal=False)
        except ApiError as e:
            log.error("Inline javob xatosi: %s", e)
        return
    _inl_prev(update)
  

# ===== CHARTLAR: /chart (iTunes mashhur qo'shiqlar) =====
CHARTS = {"us": "🌍 Dunyo (AQSH)", "ru": "🇷🇺 Rossiya", "tr": "🇹🇷 Turkiya", "kz": "🇰🇿 Qozog'iston",
          "kr": "🇰🇷 Koreya", "gb": "🇬🇧 Britaniya"}


def chart_text(code):
    url = f"https://itunes.apple.com/{code}/rss/topsongs/limit=10/json"
    with urllib.request.urlopen(url, timeout=15) as res:
        entries = json.load(res)["feed"]["entry"]
    lines = [f"{n}. {html.escape(e['im:artist']['label'])} — {html.escape(e['im:name']['label'])}"
             for n, e in enumerate(entries, 1)]
    return f"📈 <b>Top 10: {CHARTS[code]}</b>\n\n" + "\n".join(lines)


def chart_menu(chat):
    names = list(CHARTS.items())
    rows = [[{"text": n, "callback_data": "ch:" + c} for c, n in names[i:i + 2]] for i in range(0, len(names), 2)]
    send(chat, "📈 Qaysi chart?", reply_markup={"inline_keyboard": rows})


_chart_prev = handle


def handle(update):
    q = update.get("callback_query")
    if q and str(q.get("data", "")).startswith("ch:"):
        code = q["data"][3:]
        api("answerCallbackQuery", callback_query_id=q["id"])
        if code in CHARTS:
            try:
                send(q["message"]["chat"]["id"], chart_text(code), parse_mode="HTML")
            except Exception as e:
                log.error("Chart xatosi: %s", type(e).__name__)
                send(q["message"]["chat"]["id"], "😕 Bu chart hozir mavjud emas.")
        return
    msg = update.get("message") or {}
    words = msg.get("text", "").split()
    if (words and words[0].split("@")[0].lower() == "/chart" and msg.get("chat", {}).get("type") == "private"):
        if subscribed(msg["chat"]["id"], msg["from"]["id"]):
            chart_menu(msg["chat"]["id"])
        return
    _chart_prev(update)
  

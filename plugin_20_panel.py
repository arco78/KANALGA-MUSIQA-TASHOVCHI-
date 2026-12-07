# ===== MINI APP BOSHQARUV PANELI: ega va adminlar uchun tugmalar =====
PANEL_CMD = {"rejalar": "/rejalar", "top": "/top", "admins": "/admins", "backup": "/backup",
             "kunqoshigi": "/kunqoshigi", "banlar": "/banlar", "konkurs": "/konkurs", "xabar": "/xabar"}
PANEL_OWNER_ONLY = {"admins", "backup", "kunqoshigi", "banlar", "konkurs", "xabar"}
_panel_prev = handle
_panel_start_prev = start


def start(chat, user):
    global WEBAPP_URL
    old = WEBAPP_URL
    if user in admins and user != OWNER_ID:
        WEBAPP_URL = old + ("&" if "?" in old else "?") + "role=admin"
    try:
        return _panel_start_prev(chat, user)
    finally:
        WEBAPP_URL = old


def handle(update):
    msg = update.get("message") or {}
    wa = (msg.get("web_app_data") or {}).get("data")
    if wa and msg.get("chat", {}).get("type") == "private":
        try:
            action = json.loads(wa).get("action")
        except (ValueError, AttributeError):
            action = None
        if action in PANEL_CMD:
            chat, user = msg["chat"]["id"], msg["from"]["id"]
            if user != OWNER_ID and (action in PANEL_OWNER_ONLY or user not in admins):
                return send(chat, "⛔ Bu amal sizga ruxsat etilmagan.")
            new = {k: v for k, v in msg.items() if k != "web_app_data"}
            new["text"] = PANEL_CMD[action]
            update = dict(update, message=new)
    _panel_prev(update)
  

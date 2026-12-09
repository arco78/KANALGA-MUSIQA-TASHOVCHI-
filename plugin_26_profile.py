# ===== PROFIL: pastki "profile" tugmasi, /profile va /panel =====
_pf_api = api
_pf_handle = handle
PF_URL = WEBAPP_URL.split("?")[0]


def _pf_btn(tab):
    return {"text": "profile" if tab == "profile" else "👑 Admin panel", "web_app": {"url": f"{PF_URL}?tab={tab}"}}


def api(method, *a, **p):
    mk = p.get("reply_markup")
    if method == "sendMessage" and mk:
        try:
            d = json.loads(mk) if isinstance(mk, str) else mk
            rows = d.get("keyboard") if isinstance(d, dict) else None
            if rows and not any(b.get("text") == "profile" for r in rows for b in r if isinstance(b, dict)):
                rows.insert(1, [_pf_btn("profile")])
                p["reply_markup"] = json.dumps(d) if isinstance(mk, str) else d
        except Exception:
            pass
    return _pf_api(method, *a, **p)


def _pf_text(uid):
    s = _qsummary(uid)
    price = float(globals().get("_t_st", {}).get("price", 0) or 0)
    units, coins = s.get("units", 0), s["coins"]
    worth = coins + int(units * price)
    span = max(1, s["nextAt"] - s["lvAt"])
    done = min(10, max(0, int(10 * (s["pts"] - s["lvAt"]) / span))) if s["next"] else 10
    bar = "▰" * done + "▱" * (10 - done)
    return (f"👤 <b>Profil</b>\n\n🪙 <b>Balans:</b> {coins:,} ARCO coin\n"
            f"📈 <b>Birja:</b> {units} birlik (≈ {int(units * price):,} 🪙)\n💰 <b>Umumiy boylik:</b> {worth:,} 🪙\n\n"
            f"🎚 <b>Daraja:</b> {s['level']}\n{bar}  {s['lv']:,} / {s['lvmax']:,}\n"
            + (f"⏭ Keyingi darajagacha: {s['next']:,} ball (mukofot +{s['reward']} 🪙)\n" if s["next"] else "🏆 Eng yuqori daraja!\n")
            + f"\n🏅 O'rin: #{s['rank']}   🔥 Ketma-ket: {s['streak']} kun\n🤝 Takliflar: {s['refs']}   🎮 O'yinlar: {s['games']}   🔎 Qidiruvlar: {s['found']}\n"
              f"🎨 Sotib olingan: {len(s['own'])} ta")


def handle(update):
    msg = update.get("message") or {}
    text = (msg.get("text") or "").strip()
    words = text.split()
    cmd = words[0].split("@")[0].lower() if words else ""
    if msg.get("chat", {}).get("type") == "private" and (cmd == "/profile" or text.lower() == "profile"):
        user = msg["from"]["id"]
        kb = {"inline_keyboard": [[{"text": "👤 Profilni ochish", "web_app": {"url": f"{PF_URL}?tab=profile"}}]]}
        return send(msg["chat"]["id"], _pf_text(user), parse_mode="HTML", reply_markup=kb)
    if cmd == "/panel" and msg.get("chat", {}).get("type") == "private":
        user = msg["from"]["id"]
        if user != OWNER_ID and user not in admins:
            return
        kb = {"inline_keyboard": [[{"text": "👑 Admin panelni ochish", "web_app": {"url": f"{PF_URL}?tab=admin"}}]]}
        return send(msg["chat"]["id"], "👑 Admin / Ega paneli", reply_markup=kb)
    _pf_handle(update)

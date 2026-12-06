# ===== KONKURS: /konkurs matn, /konkurs_yakun raqam (faqat ega) =====
KN = FILE.parent / "konkurs.json"
kn_lock = threading.Lock()


def kn_button(num, count, closed=False):
    text = f"🔒 Yopildi ({count})" if closed else f"🎉 Qatnashaman ({count})"
    return {"inline_keyboard": [[{"text": text, "callback_data": f"kn:{num}"}]]}


_kn_prev = handle


def handle(update):
    q = update.get("callback_query")
    if q and str(q.get("data", "")).startswith("kn:"):
        num, uid = q["data"][3:], q["from"]["id"]
        with kn_lock:
            data = jload(KN, {})
            c = data.get(num)
            if not c:
                return api("answerCallbackQuery", callback_query_id=q["id"], text="Konkurs topilmadi.")
            if c.get("closed"):
                return api("answerCallbackQuery", callback_query_id=q["id"], text="Konkurs yakunlangan.")
            if uid in c["users"]:
                note = "Siz allaqachon qatnashyapsiz ✅"
            else:
                c["users"].append(uid)
                note = "Qatnashasiz! Omad 🍀"
                jsave(KN, data)
            count = len(c["users"])
        api("answerCallbackQuery", callback_query_id=q["id"], text=note, show_alert=True)
        try:
            api("editMessageReplyMarkup", chat_id=q["message"]["chat"]["id"],
                message_id=q["message"]["message_id"], reply_markup=kn_button(num, count))
        except ApiError:
            pass
        return
    msg = update.get("message") or {}
    words = msg.get("text", "").split(maxsplit=1)
    cmd = words[0].split("@")[0].lower() if words else ""
    if cmd in ("/konkurs", "/konkurs_yakun") and msg.get("from", {}).get("id") == OWNER_ID \
            and msg["chat"]["type"] == "private":
        chat = msg["chat"]["id"]
        arg = words[1].strip() if len(words) > 1 else ""
        if cmd == "/konkurs":
            if not arg:
                return send(chat, "🎁 <b>Konkurs</b>\n\n<code>/konkurs Sovg'a: Telegram Premium. "
                                  "Qatnashing!</code>\n\nYakunlash: <code>/konkurs_yakun 1</code>",
                            parse_mode="HTML")
            with kn_lock:
                data = jload(KN, {})
                num = str(max([int(k) for k in data], default=0) + 1)
                res = api("sendMessage", chat_id=CHANNEL, parse_mode="HTML",
                          text=f"🎁 <b>KONKURS</b>\n\n{html.escape(arg)}\n\nQatnashish uchun tugmani bosing 👇",
                          reply_markup=kn_button(num, 0))
                data[num] = {"text": arg, "users": [], "msg": res["message_id"]}
                jsave(KN, data)
            return send(chat, f"✅ Konkurs #{num} kanalga joylandi.\nYakunlash: /konkurs_yakun {num}")
        data = jload(KN, {})
        c = data.get(arg)
        if not c or c.get("closed"):
            return send(chat, "❌ Bunday ochiq konkurs yo'q. Namuna: /konkurs_yakun 1")
        if not c["users"]:
            return send(chat, "😕 Hali hech kim qatnashmagan.")
        win = random.choice(c["users"])
        c["closed"] = True
        c["winner"] = win
        jsave(KN, data)
        u, full = names_load().get(str(win), ["", ""])
        label = ("@" + u) if u else (html.escape(full) or str(win))
        try:
            api("editMessageReplyMarkup", chat_id=CHANNEL, message_id=c["msg"],
                reply_markup=kn_button(arg, len(c["users"]), closed=True))
            api("sendMessage", chat_id=CHANNEL, reply_to_message_id=c["msg"], parse_mode="HTML",
                text=f'🏆 G\'olib: <a href="tg://user?id={win}">{label}</a>\nTabriklaymiz! 🎉',
                reply_markup={"inline_keyboard": []})
        except ApiError as e:
            log.error("Konkurs yakuni kanalga yozilmadi: %s", e)
        return send(chat, f'🏆 G\'olib: <a href="tg://user?id={win}">{label}</a> (ID {win})\n'
                          f"Ishtirokchilar: {len(c['users'])}", parse_mode="HTML")
    _kn_prev(update)
  

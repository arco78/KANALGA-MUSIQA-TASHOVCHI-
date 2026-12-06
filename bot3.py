 exec(compile((Path(__file__).parent / "bot2.py").read_text(encoding="utf-8").replace('if __name__ == "__main__":\n    main()', ""), "bot2.py", "exec"))

# ===== XABAR (OMMAVIY YUBORISH) — faqat ega =====
pending = {}
handle_before_xabar = handle


NAMES = FILE.parent / "names.json"


def names_load():
    try:
        return json.loads(NAMES.read_text())
    except Exception:
        return {}


def names_track(update):
    src = (update.get("message") or update.get("callback_query") or {}).get("from")
    if not src or src.get("is_bot"):
        return
    info = [src.get("username") or "", (src.get("first_name") or "") + " " + (src.get("last_name") or "")]
    info[1] = info[1].strip()
    data = names_load()
    if data.get(str(src["id"])) != info:
        data[str(src["id"])] = info
        try:
            NAMES.parent.mkdir(parents=True, exist_ok=True)
            NAMES.write_text(json.dumps(data))
        except OSError:
            pass


def ago(day):
    try:
        n = (time.mktime(time.strptime(time.strftime("%Y-%m-%d"), "%Y-%m-%d"))
             - time.mktime(time.strptime(day, "%Y-%m-%d"))) // 86400
    except ValueError:
        return "?"
    return "bugun" if n < 1 else "kecha" if n < 2 else f"{int(n)} kun oldin"


def users_report(chat):
    users = stats_load()["users"]
    names = names_load()
    rows = sorted(users.items(), key=lambda kv: kv[1], reverse=True)
    if not rows:
        return send(chat, "👥 Hozircha foydalanuvchi yo'q.")
    lines = []
    for n, (uid, day) in enumerate(rows, 1):
        username, full = names.get(uid, ["", ""])
        who = "@" + username if username else ""
        shown = html.escape(full) if full else ""
        label = " — ".join(x for x in (who, shown) if x) or "ismi noma'lum"
        lines.append(f'{n}. <a href="tg://user?id={uid}">{label}</a> · <code>{uid}</code> · {ago(day)}')
    head = f"👥 <b>Foydalanuvchilar ({len(rows)})</b>\n\n"
    chunk = head
    for line in lines:
        if len(chunk) + len(line) > 3800:
            send(chat, chunk, parse_mode="HTML")
            chunk = ""
        chunk += line + "\n"
    send(chat, chunk, parse_mode="HTML")


def xabar_run(owner_chat, src, text):
    ids = [int(u) for u in stats_load()["users"] if int(u) != OWNER_ID]
    ok = fail = 0
    for uid in ids:
        try:
            if src:
                api("copyMessage", chat_id=uid, from_chat_id=owner_chat, message_id=src)
            else:
                api("sendMessage", chat_id=uid, text=text)
            ok += 1
        except ApiError:
            fail += 1
        time.sleep(0.05)
    send(owner_chat, f"📨 Xabar yuborildi.\n✅ Yetib bordi: {ok}\n🚫 Yetmadi (bot bloklangan): {fail}")


def handle(update):
    try:
        names_track(update)
    except Exception as e:
        log.error("names xato: %s", e)
    query = update.get("callback_query")
    if query and str(query.get("data", "")).startswith("bc_"):
        if query["from"]["id"] != OWNER_ID:
            return api("answerCallbackQuery", callback_query_id=query["id"])
        api("answerCallbackQuery", callback_query_id=query["id"])
        chat, mid = query["message"]["chat"]["id"], query["message"]["message_id"]
        job = pending.pop(OWNER_ID, None)
        try:
            api("editMessageReplyMarkup", chat_id=chat, message_id=mid, reply_markup={"inline_keyboard": []})
        except ApiError:
            pass
        if query["data"] != "bc_yes" or not job:
            return send(chat, "❌ Bekor qilindi." if query["data"] == "bc_no" else "ℹ️ Eskirgan so'rov.")
        send(chat, "⏳ Yuborilmoqda…")
        threading.Thread(target=xabar_run, args=(chat, job["src"], job["text"]), daemon=True).start()
        return
    msg = update.get("message") or {}
    words = msg.get("text", "").split(maxsplit=1)
    raw = msg.get("web_app_data", {}).get("data", "").replace(" ", "")
    if (msg.get("from", {}).get("id") == OWNER_ID and msg.get("chat", {}).get("type") == "private"
            and ((words and words[0].split("@")[0].lower() == "/users") or '"action":"users"' in raw)):
        return users_report(msg["chat"]["id"])
    if (msg.get("from", {}).get("id") == OWNER_ID and msg.get("chat", {}).get("type") == "private"
            and words and words[0].split("@")[0].lower() == "/xabar"):
        chat = msg["chat"]["id"]
        reply = msg.get("reply_to_message")
        text = words[1].strip() if len(words) > 1 else ""
        if not reply and not text:
            return send(chat, "📨 <b>Hammaga xabar yuborish</b>\n\n"
                              "• <code>/xabar Salom hammaga!</code>\n"
                              "• yoki istalgan xabarga (rasm, audio, matn) reply qilib <code>/xabar</code> yozing",
                        parse_mode="HTML")
        count = len([u for u in stats_load()["users"] if int(u) != OWNER_ID])
        pending[OWNER_ID] = {"src": reply["message_id"] if reply else None, "text": text}
        if reply:
            api("copyMessage", chat_id=chat, from_chat_id=chat, message_id=reply["message_id"])
        else:
            send(chat, text)
        return send(chat, f"👆 Shu xabar <b>{count}</b> ta foydalanuvchiga yuboriladi. Tasdiqlaysizmi?",
                    parse_mode="HTML",
                    reply_markup={"inline_keyboard": [[{"text": "✅ Yuborish", "callback_data": "bc_yes"},
                                                       {"text": "❌ Bekor", "callback_data": "bc_no"}]]})
    handle_before_xabar(update)


if __name__ == "__main__":
    main()

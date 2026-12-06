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


# ===== BOT UXLAB QOLMASLIGI UCHUN: o'ziga har 4 daqiqada murojaat =====
def ping_loop():
    url = os.environ.get("RENDER_EXTERNAL_URL") or "https://kanalga-musiqa-tashovchi.onrender.com"
    while True:
        time.sleep(240)
        try:
            urllib.request.urlopen(url, timeout=20).read(10)
        except Exception:
            pass


threading.Thread(target=ping_loop, daemon=True).start()


# ===== KANAL POSTLARIGA REAKSIYA TUGMALARI (👍🔥❤️) =====
RX = FILE.parent / "reactions.json"
RX_ICONS = ["👍", "🔥", "❤️"]
rx_lock = threading.Lock()


def rx_load():
    try:
        return json.loads(RX.read_text())
    except Exception:
        return {}


def rx_save(data):
    try:
        RX.parent.mkdir(parents=True, exist_ok=True)
        RX.write_text(json.dumps(data))
    except OSError:
        pass


def rx_markup(counts):
    row = [{"text": (i + " " + str(counts[i])) if counts.get(i) else i, "callback_data": "rx:" + str(n)}
           for n, i in enumerate(RX_ICONS)]
    return {"inline_keyboard": [row]}


_rx_api = api


def api(method, wait=20, **params):
    if (method in ("sendPhoto", "sendMessage", "sendAudio", "sendVideo", "copyMessage")
            and str(params.get("chat_id")) == CHANNEL and "reply_markup" not in params):
        params["reply_markup"] = rx_markup({})
    return _rx_api(method, wait, **params)


_rx_prev = handle


def handle(update):
    q = update.get("callback_query")
    if q and str(q.get("data", "")).startswith("rx:"):
        try:
            idx = int(q["data"][3:])
            icon = RX_ICONS[idx]
        except (ValueError, IndexError):
            return api("answerCallbackQuery", callback_query_id=q["id"])
        m = q["message"]
        key = f'{m["chat"]["id"]}:{m["message_id"]}'
        uid = str(q["from"]["id"])
        with rx_lock:
            data = rx_load()
            post = data.setdefault(key, {})
            voters = post.setdefault(str(idx), [])
            if uid in voters:
                voters.remove(uid)
                note = "Olib tashlandi"
            else:
                voters.append(uid)
                note = icon
            rx_save(data)
            counts = {RX_ICONS[int(k)]: len(v) for k, v in post.items()}
        api("answerCallbackQuery", callback_query_id=q["id"], text=note)
        try:
            api("editMessageReplyMarkup", chat_id=m["chat"]["id"], message_id=m["message_id"],
                reply_markup=rx_markup(counts))
        except ApiError:
            pass
        return
    _rx_prev(update)


# ===== REJALASHTIRILGAN POSTLAR (adminlar uchun, Toshkent vaqti) =====
import calendar

SCHED = FILE.parent / "schedule.json"
UZ_OFFSET = 5 * 3600
sched_lock = threading.Lock()
SCHED_HELP = ("🗓 <b>Rejalashtirilgan post</b>\n\n"
              "• <code>/rejalash 2026-12-31 18:30 Matn</code>\n"
              "• <code>/rejalash ertaga 10:00 Matn</code>\n"
              "• Audio, rasm yoki videoga reply qilib: <code>/rejalash bugun 21:00</code>\n\n"
              "/rejalar — ro'yxat\n/rejabekor 3 — bekor qilish\n"
              "Vaqt Toshkent vaqti bilan.")


def sched_load():
    try:
        return json.loads(SCHED.read_text())
    except Exception:
        return []


def sched_save(items):
    try:
        SCHED.parent.mkdir(parents=True, exist_ok=True)
        SCHED.write_text(json.dumps(items))
        return True
    except OSError:
        return False


def fmt_when(ts):
    return time.strftime("%Y-%m-%d %H:%M", time.gmtime(ts + UZ_OFFSET))


def sched_loop():
    while True:
        time.sleep(20)
        try:
            with sched_lock:
                items = sched_load()
                now = time.time()
                due = [i for i in items if i["ts"] <= now]
                if due:
                    sched_save([i for i in items if i["ts"] > now])
            for it in due if items else []:
                try:
                    if it["src"]:
                        api("copyMessage", chat_id=CHANNEL, from_chat_id=it["chat"], message_id=it["src"])
                    else:
                        api("sendMessage", chat_id=CHANNEL, text=it["text"])
                    send(it["by"], "✅ Rejalashtirilgan post kanalga joylandi.")
                except ApiError as e:
                    send(it["by"], f"❌ Rejalashtirilgan post joylanmadi: {e}")
        except Exception:
            log.exception("Rejalashtirish xatosi")


threading.Thread(target=sched_loop, daemon=True).start()
_sched_prev = handle


def handle(update):
    msg = update.get("message") or {}
    words = msg.get("text", "").split(maxsplit=3)
    cmd = words[0].split("@")[0].lower() if words else ""
    if cmd in ("/rejalash", "/rejalar", "/rejabekor") and msg.get("chat", {}).get("type") == "private":
        user, chat = msg["from"]["id"], msg["chat"]["id"]
        if user not in admins:
            return send(chat, "⛔ Faqat adminlar uchun.")
        if cmd == "/rejalar":
            items = sorted(sched_load(), key=lambda i: i["ts"])
            if not items:
                return send(chat, "🗓 Rejalashtirilgan post yo'q.\n\n" + SCHED_HELP, parse_mode="HTML")
            lines = [f"#{i['id']} · {fmt_when(i['ts'])} · " + (i["text"][:40] or "📎 fayl") for i in items]
            return send(chat, "🗓 Rejalar:\n\n" + "\n".join(lines) + "\n\nBekor: /rejabekor raqam")
        if cmd == "/rejabekor":
            num = words[1] if len(words) > 1 else ""
            with sched_lock:
                items = sched_load()
                rest = [i for i in items if str(i["id"]) != num]
                if len(rest) == len(items):
                    return send(chat, "❌ Bunday raqam topilmadi. /rejalar")
                sched_save(rest)
            return send(chat, f"🗑 #{num} bekor qilindi.")
        reply = msg.get("reply_to_message")
        if len(words) < 3 or (not reply and len(words) < 4):
            return send(chat, SCHED_HELP, parse_mode="HTML")
        day = words[1].lower()
        if day in ("bugun", "ertaga"):
            base = time.time() + UZ_OFFSET + (86400 if day == "ertaga" else 0)
            day = time.strftime("%Y-%m-%d", time.gmtime(base))
        try:
            ts = calendar.timegm(time.strptime(day + " " + words[2], "%Y-%m-%d %H:%M")) - UZ_OFFSET
        except ValueError:
            return send(chat, "❌ Sana yoki vaqt noto'g'ri.\n\n" + SCHED_HELP, parse_mode="HTML")
        if ts <= time.time():
            return send(chat, "❌ Bu vaqt o'tib ketgan.")
        with sched_lock:
            items = sched_load()
            new_id = max([i["id"] for i in items], default=0) + 1
            items.append({"id": new_id, "ts": ts, "chat": chat, "by": user,
                          "src": reply["message_id"] if reply else None,
                          "text": "" if reply else words[3].strip()})
            saved = sched_save(items)
        return send(chat, (f"🗓 Rejalashtirildi: #{new_id} · {fmt_when(ts)} (Toshkent vaqti)" if saved
                           else "❌ Saqlanmadi."))
    _sched_prev(update)


# ===== /top (mashhur qidiruvlar), /taklif (do'st taklif qilish), kengaytirilgan statistika =====
TOP = FILE.parent / "top.json"
REFS = FILE.parent / "referrals.json"


def jload(path, default):
    try:
        return json.loads(path.read_text())
    except Exception:
        return default


def jsave(path, data):
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data))
    except OSError:
        pass


def top_list(limit=10):
    q = jload(TOP, {})
    return sorted(q.items(), key=lambda kv: kv[1], reverse=True)[:limit]


_old_stats_text = stats_text


def stats_text():
    text = _old_stats_text()
    top = top_list(3)
    if top:
        text += "\n\n🏆 <b>Top qidiruv:</b>\n" + "\n".join(
            f"{n}. {html.escape(k)} — {v}" for n, (k, v) in enumerate(top, 1))
    refs = jload(REFS, {"by": {}, "count": {}})
    if refs["by"]:
        text += f"\n\n🎁 Taklif orqali kelganlar: <b>{len(refs['by'])}</b>"
    return text


_top_prev = handle


def handle(update):
    msg = update.get("message") or {}
    if msg.get("chat", {}).get("type") == "private" and "from" in msg:
        user, chat = msg["from"]["id"], msg["chat"]["id"]
        text = msg.get("text", "")
        parts = text.split()
        cmd = parts[0].split("@")[0].lower() if parts else ""
        if cmd == "/start" and len(parts) > 1 and parts[1].startswith("ref_"):
            inviter = to_id(parts[1][4:])
            if inviter and inviter != user and str(user) not in stats_load()["users"]:
                refs = jload(REFS, {"by": {}, "count": {}})
                if str(user) not in refs["by"]:
                    refs["by"][str(user)] = inviter
                    refs["count"][str(inviter)] = refs["count"].get(str(inviter), 0) + 1
                    jsave(REFS, refs)
                    send(inviter, f"🎉 Do'stingiz botga qo'shildi! Jami taklif: {refs['count'][str(inviter)]}")
        elif cmd == "/top":
            if not subscribed(chat, user):
                return
            top = top_list()
            if not top:
                return send(chat, "🏆 Hozircha reyting bo'sh. Qo'shiq qidirib ko'ring!")
            return send(chat, "🏆 <b>Eng ko'p qidirilganlar</b>\n\n" + "\n".join(
                f"{n}. {html.escape(k)} — {v}" for n, (k, v) in enumerate(top, 1)), parse_mode="HTML")
        elif cmd == "/taklif":
            refs = jload(REFS, {"by": {}, "count": {}})
            mine = refs["count"].get(str(user), 0)
            board = sorted(refs["count"].items(), key=lambda kv: kv[1], reverse=True)[:5]
            names = names_load()
            lines = []
            for n, (uid, c) in enumerate(board, 1):
                u, full = names.get(uid, ["", ""])
                lines.append(f"{n}. {('@' + u) if u else (html.escape(full) or uid)} — {c}")
            link_url = f"https://t.me/{BOT}?start=ref_{user}"
            return send(chat, f"🎁 <b>Do'stlarni taklif qiling</b>\n\nSizning havolangiz:\n{link_url}\n\n"
                              f"👥 Siz taklif qilganlar: <b>{mine}</b>"
                              + ("\n\n🏅 <b>Reyting:</b>\n" + "\n".join(lines) if lines else ""),
                        parse_mode="HTML")
        elif (text and not text.startswith("/") and "://" not in text
              and not msg.get("reply_to_message") and "web_app_data" not in msg):
            key = " ".join(text.lower().split())[:60]
            top = jload(TOP, {})
            top[key] = top.get(key, 0) + 1
            if len(top) > 500:
                for k, _ in sorted(top.items(), key=lambda kv: kv[1])[:100]:
                    top.pop(k, None)
            jsave(TOP, top)
    _top_prev(update)


# ===== BOTDA KO'P TIL (/til) =====
ULANG = FILE.parent / "userlang.json"
LANG_NAMES = {"uz": "🇺🇿 O'zbekcha", "ru": "🇷🇺 Русский", "en": "🇬🇧 English",
              "tr": "🇹🇷 Türkçe", "kk": "🇰🇿 Қазақша", "ko": "🇰🇷 한국어"}
TXT = {
    "uz": {"tag": "Musiqa — bir bosishda", "l1": "Qo'shiq yoki ijrochi nomini yozing, men topib beraman",
           "l2": "Audio yoki videoni yuboring va saqlab qo'ying", "l3": "Ilova orqali kanalga musiqa joylang",
           "l4": "Savol bo'lsa", "ch": "Kanal", "search": "🔎 Qidirish", "saved": "💾 Saqlanganlar",
           "support": "🆘 Support", "ask": "🔎 Qo'shiq yoki ijrochi nomini yozing 👇",
           "share": "👇 Botni guruhga qo'shing yoki do'stlarga ulashing.\nGuruhda: /qidir qo'shiq nomi"},
    "ru": {"tag": "Музыка — в один клик", "l1": "Напишите название песни или исполнителя, я найду",
           "l2": "Отправьте аудио или видео и сохраните", "l3": "Публикуйте музыку в канал через приложение",
           "l4": "Вопросы", "ch": "Канал", "search": "🔎 Поиск", "saved": "💾 Сохранённые",
           "support": "🆘 Поддержка", "ask": "🔎 Напишите название песни или исполнителя 👇",
           "share": "👇 Добавьте бота в группу или поделитесь с друзьями.\nВ группе: /qidir название"},
    "en": {"tag": "Music — in one tap", "l1": "Type a song or artist name and I'll find it",
           "l2": "Send audio or video and save it", "l3": "Post music to the channel via the app",
           "l4": "Questions", "ch": "Channel", "search": "🔎 Search", "saved": "💾 Saved",
           "support": "🆘 Support", "ask": "🔎 Type a song or artist name 👇",
           "share": "👇 Add the bot to a group or share it with friends.\nIn groups: /qidir song name"},
    "tr": {"tag": "Müzik — tek dokunuşta", "l1": "Şarkı veya sanatçı adını yazın, ben bulayım",
           "l2": "Ses veya video gönderin ve kaydedin", "l3": "Uygulama ile kanala müzik paylaşın",
           "l4": "Sorunuz varsa", "ch": "Kanal", "search": "🔎 Ara", "saved": "💾 Kaydedilenler",
           "support": "🆘 Destek", "ask": "🔎 Şarkı veya sanatçı adını yazın 👇",
           "share": "👇 Botu gruba ekleyin veya arkadaşlarınızla paylaşın.\nGrupta: /qidir şarkı adı"},
    "kk": {"tag": "Музыка — бір басуда", "l1": "Ән немесе орындаушы атын жазыңыз, мен тауып беремін",
           "l2": "Аудио немесе бейне жіберіп, сақтап қойыңыз", "l3": "Қосымша арқылы арнаға музыка жариялаңыз",
           "l4": "Сұрақ болса", "ch": "Арна", "search": "🔎 Іздеу", "saved": "💾 Сақталғандар",
           "support": "🆘 Қолдау", "ask": "🔎 Ән немесе орындаушы атын жазыңыз 👇",
           "share": "👇 Ботты топқа қосыңыз немесе достарыңызбен бөлісіңіз.\nТопта: /qidir ән атауы"},
    "ko": {"tag": "음악을 한 번에", "l1": "곡 또는 가수 이름을 입력하면 찾아드려요",
           "l2": "오디오나 영상을 보내 저장하세요", "l3": "앱으로 채널에 음악을 게시하세요",
           "l4": "문의", "ch": "채널", "search": "🔎 검색", "saved": "💾 저장됨",
           "support": "🆘 지원", "ask": "🔎 곡 또는 가수 이름을 입력하세요 👇",
           "share": "👇 봇을 그룹에 추가하거나 친구와 공유하세요.\n그룹에서: /qidir 곡 이름"},
}
LANG_BTN = "🌐 Til / Lang"
SEARCH_BTNS = {v["search"] for v in TXT.values()}
SAVED_BTNS = {v["saved"] for v in TXT.values()}
SUPPORT_BTNS = {v["support"] for v in TXT.values()}


def ulang_load():
    try:
        return json.loads(ULANG.read_text())
    except Exception:
        return {}


def ulang_set(user, code):
    data = ulang_load()
    data[str(user)] = code
    try:
        ULANG.parent.mkdir(parents=True, exist_ok=True)
        ULANG.write_text(json.dumps(data))
    except OSError:
        pass


def lang_of(user):
    code = ulang_load().get(str(user), "uz")
    return code if code in TXT else "uz"


def start(chat, user):
    L = TXT[lang_of(user)]
    url = WEBAPP_URL + ("?role=owner" if user == OWNER_ID else "")
    keyboard = [[{"text": "🎵 A

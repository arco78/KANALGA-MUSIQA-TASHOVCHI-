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
    keyboard = [[{"text": "🎵 ARCO MUSIC STUDIO", "web_app": {"url": url}}],
                [{"text": L["search"]}, {"text": L["saved"]}],
                [{"text": L["support"]}, {"text": LANG_BTN}]]
    text = (f"🎧 <b>ARCO MUSIC STUDIO</b>\n<i>{L['tag']}</i>\n\n"
            f"🔎 {L['l1']}\n💾 {L['l2']}\n🎬 {L['l3']}\n🆘 {L['l4']}: /support\n"
            f"🎁 /taklif · 🏆 /top\n\n📢 {L['ch']}: {CHANNEL}")
    if user in admins:
        text += "\n\n🛡 <b>Admin:</b> audio/video → kanalga, /rejalash — rejalashtirish"
    if user == OWNER_ID:
        text += ("\n\n👑 <b>Ega:</b>\n/stats — statistika\n/users — foydalanuvchilar\n"
                 "/xabar — hammaga xabar\n/admins · /addadmin ID · /deladmin ID")
    text += f"\n\n🆔 <code>{user}</code>"
    send(chat, text, parse_mode="HTML",
         reply_markup={"keyboard": keyboard, "resize_keyboard": True, "is_persistent": True})
    send(chat, L["share"], reply_markup={"inline_keyboard": share_buttons()})


def lang_menu(chat):
    names = list(LANG_NAMES.items())
    rows = [[{"text": n, "callback_data": "lg:" + c} for c, n in names[i:i + 2]] for i in range(0, len(names), 2)]
    send(chat, "🌐 Tilni tanlang / Choose language / Выберите язык",
         reply_markup={"inline_keyboard": rows})


_til_prev = handle


def handle(update):
    q = update.get("callback_query")
    if q and str(q.get("data", "")).startswith("lg:"):
        code = q["data"][3:]
        api("answerCallbackQuery", callback_query_id=q["id"])
        if code in TXT:
            ulang_set(q["from"]["id"], code)
            start(q["message"]["chat"]["id"], q["from"]["id"])
        return
    msg = update.get("message") or {}
    if msg.get("chat", {}).get("type") == "private" and "from" in msg:
        user, chat = msg["from"]["id"], msg["chat"]["id"]
        if str(user) not in ulang_load():
            hint = (msg["from"].get("language_code") or "uz")[:2]
            ulang_set(user, hint if hint in TXT else "uz")
        text = msg.get("text", "")
        if text == LANG_BTN or text.split("@")[0].lower() == "/til":
            return lang_menu(chat)
        if text in SEARCH_BTNS:
            return send(chat, TXT[lang_of(user)]["ask"])
        if text in SAVED_BTNS:
            msg["text"] = "/saved"
        elif text in SUPPORT_BTNS:
            msg["text"] = "/support
  _til_prev(update)
  

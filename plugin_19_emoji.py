# ===== PREMIUM EMOJI: @Arcoemojis to'plami, bot xabarlarida oddiy emojilar o'rniga =====
EMOJI_SETS = ["Arcoemojis", "RestrictedEmoji", "t_me_dswwlm_by_fStikBot", "NotFlags", "emojisbyisakovkhusniddin"]
_em = {"map": {}, "all": [], "t": 0.0}
_em_prev_api = api
_em_prev_handle = handle


def _em_norm(ch):
    return ch.replace("️", "")


def _em_load(force=False):
    if _em["all"] and not force and time.time() - _em["t"] < 3600:
        return
    if time.time() - _em["t"] < 60 and not force:
        return
    _em["t"] = time.time()
    items = []
    for name in EMOJI_SETS:
        try:
            st = _em_prev_api("getStickerSet", name=name)
            items += [(s.get("emoji", ""), s["custom_emoji_id"]) for s in st.get("stickers", [])
                      if s.get("custom_emoji_id")]
        except Exception as e:
            log.error("Premium emoji to'plami yuklanmadi (%s): %s", name, type(e).__name__)
    if items:
        _em["all"] = items
        mp = {}
        for ch, cid in items:
            mp.setdefault(_em_norm(ch), (ch, cid))
        _em["map"] = mp
        log.info("Premium emoji yuklandi: %s ta", len(items))


def _em_apply(text):
    if "<tg-emoji" in text or not _em["map"]:
        return text
    out, inside = [], False
    for ch in text:
        if ch == "<":
            inside = True
        elif ch == ">":
            inside = False
        hit = None if inside else _em["map"].get(_em_norm(ch))
        if hit and ch != "️":
            out.append(f'<tg-emoji emoji-id="{hit[1]}">{ch}</tg-emoji>')
        else:
            out.append(ch)
    return "".join(out)


def api(method, *a, **p):
    if method in ("sendMessage", "editMessageText") and p.get("parse_mode") == "HTML" and p.get("text"):
        try:
            _em_load()
            new = _em_apply(p["text"])
        except Exception:
            new = p["text"]
        if new != p["text"]:
            try:
                return _em_prev_api(method, *a, **dict(p, text=new))
            except ApiError as e:
                log.error("Premium emoji bilan yuborilmadi, oddiy variant: %s", e)
    return _em_prev_api(method, *a, **p)


def _em_test(chat):
    _em_load(True)
    items = _em["all"][:90]
    if not items:
        return send(chat, "❌ Emoji to'plamlari topilmadi yoki bo'sh.")
    text, ents = "", []
    for ch, cid in items:
        off = len(text.encode("utf-16-le")) // 2
        text += ch + " "
        ents.append({"type": "custom_emoji", "offset": off, "length": len(ch.encode("utf-16-le")) // 2,
                     "custom_emoji_id": cid})
    _em_prev_api("sendMessage", chat_id=chat, text=text.strip(), entities=ents)
    chars = " ".join(sorted({c for c, _ in _em["all"]}))
    send(chat, f"✨ To'plamda {len(_em['all'])} ta emoji bor.\nO'rniga qo'yiladigan belgilar: {chars}\n\n"
               "Yuqoridagi xabarda emojilar animatsiyali/maxsus ko'rinsa — bot premium emojini ishlata oladi. "
               "Oddiy emoji ko'rinsa — Telegram botga ruxsat bermagan.")


def handle(update):
    msg = update.get("message") or {}
    words = (msg.get("text") or "").split()
    if (words and words[0].split("@")[0].lower() == "/emojilar" and msg.get("chat", {}).get("type") == "private"
            and msg.get("from", {}).get("id") == OWNER_ID):
        return _em_test(msg["chat"]["id"])
    _em_prev_handle(update)


try:
    _em_load(True)
except Exception:
    pass
    

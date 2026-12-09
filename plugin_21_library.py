# ===== TO'LIQ QO'SHIQLAR: kanal kutubxonasi + Audius (qonuniy, ochiq musiqa) =====
LIB = FILE.parent / "library.json"
AUDIUS = ["https://api.audius.co", "https://discoveryprovider.audius.co"]
AUDIUS_APP = "ARCOMUSIC"
_lib_cache = {}
_lib_lock = threading.Lock()
_lib_prev_find = find
_lib_prev_send = send_song
_lib_prev_name = name_of
_lib_prev_api = api
_lib_prev_handle = handle


def _lib_add(audio, caption=""):
    try:
        uid = audio.get("file_unique_id") or audio["file_id"]
        title = (audio.get("title") or "").strip()
        perf = (audio.get("performer") or "").strip()
        if not title:
            title = (audio.get("file_name") or caption.split("\n")[0] or "").rsplit(".", 1)[0].strip()
        if not title:
            return
        with _lib_lock:
            data = jload(LIB, [])
            if any(x.get("u") == uid for x in data):
                return
            data.append({"u": uid, "id": audio["file_id"], "t": title[:120], "a": perf[:80],
                         "d": audio.get("duration", 0)})
            jsave(LIB, data[-3000:])
    except Exception as e:
        log.error("Kutubxonaga qo'shilmadi: %s", type(e).__name__)


def api(method, *a, **p):
    aud = str(p.get("audio", ""))
    if method == "sendAudio" and aud.startswith("http") and (".m4a" in aud or "itunes" in aud or "mzstatic" in aud):
        try:
            return _lib_preview(p)
        except Exception as e:
            log.error("Namuna audio sifatida yuborilmadi (%s), oddiy usul", type(e).__name__)
    res = _lib_prev_api(method, *a, **p)
    if method == "sendAudio" and str(p.get("chat_id")).lower() == CHANNEL.lower() and isinstance(res, dict):
        if res.get("audio"):
            _lib_add(res["audio"], p.get("caption") or "")
    return res


def _lib_local(words):
    parts = [w for w in words.lower().split() if w]
    out = []
    for x in jload(LIB, []):
        hay = (x.get("a", "") + " " + x.get("t", "")).lower()
        if parts and all(w in hay for w in parts):
            out.append({"artistName": x.get("a") or "Kanal", "trackName": x["t"],
                        "trackTimeMillis": x.get("d", 0) * 1000, "_full": ("file", x["id"])})
    return out[:10]


def _lib_audius(words):
    for base in AUDIUS:
        try:
            url = base + "/v1/tracks/search?" + urllib.parse.urlencode(
                {"query": words, "app_name": AUDIUS_APP, "limit": 8})
            with urllib.request.urlopen(url, timeout=8) as res:
                rows = json.load(res).get("data") or []
            out = []
            for t in rows:
                if t.get("is_streamable") is False or not t.get("id"):
                    continue
                out.append({"artistName": (t.get("user") or {}).get("name", "?"), "trackName": t.get("title", "?"),
                            "trackTimeMillis": int(t.get("duration") or 0) * 1000,
                            "_full": ("url", f"{base}/v1/tracks/{t['id']}/stream?app_name={AUDIUS_APP}")})
            return out[:8]
        except Exception as e:
            log.error("Audius qidiruvi: %s", type(e).__name__)
    return []


def find(words):
    key = words.lower()
    hit = _lib_cache.get(key)
    if hit and time.time() - hit[0] < 600:
        return hit[1]
    songs = _lib_local(words) + _lib_audius(words) + _lib_prev_find(words)
    if len(_lib_cache) >= 100:
        _lib_cache.clear()
    _lib_cache[key] = (time.time(), songs)
    return songs


def name_of(song):
    return ("✅ " if song.get("_full") else "") + _lib_prev_name(song)


def _lib_mp(blob, filename, mime, fields):
    boundary = "----arco" + str(int(time.time() * 1000))
    body = b""
    for k, v in fields.items():
        body += f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    body += (f'--{boundary}\r\nContent-Disposition: form-data; name="audio"; filename="{filename}"\r\n'
             f"Content-Type: {mime}\r\n\r\n").encode() + blob + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{TOKEN}/sendAudio", data=body,
                                 headers={"Content-Type": "multipart/form-data; boundary=" + boundary})
    return json.load(urllib.request.urlopen(req, timeout=90))["result"]


def _lib_download(url):
    with urllib.request.urlopen(url, timeout=45) as res:
        blob = res.read(30 * 1024 * 1024 + 1)
    if len(blob) > 30 * 1024 * 1024:
        raise ValueError("katta")
    return blob


def _lib_upload(chat, url, caption, title, perf):
    fields = {"chat_id": chat, "caption": caption, "title": title, "performer": perf}
    _lib_mp(_lib_download(url), "track.mp3", "audio/mpeg", fields)


def _lib_preview(p):
    """iTunes namunasi fayl bo'lib emas, audio pleyer bo'lib chiqishi uchun: yuklab, audio sifatida yuboramiz."""
    title, perf = p.get("title", ""), p.get("performer", "")
    name = (f"{perf} - {title}" if title else "track")
    name = "".join(c for c in name if c.isalnum() or c in " -_.")[:60].strip() or "track"
    fields = {"chat_id": p["chat_id"], "duration": 30}
    for k in ("caption", "title", "performer"):
        if p.get(k):
            fields[k] = p[k]
    if p.get("reply_markup"):
        fields["reply_markup"] = json.dumps(p["reply_markup"])
    blob = b""
    for _ in range(3):
        blob = _lib_download(p["audio"])
        if len(blob) >= 250_000:
            break
    return _lib_mp(blob, name + ".m4a", "audio/mp4", fields)


def send_song(chat, song):
    full = song.get("_full")
    if not full:
        return _lib_prev_send(chat, song)
    title, perf = song.get("trackName", ""), song.get("artistName", "")
    cap = f"🎵 {perf} - {title}\n✅ To'liq qo'shiq"
    try:
        if full[0] == "file":
            return _lib_prev_api("sendAudio", 40, chat_id=chat, audio=full[1], caption=cap)
        try:
            return _lib_prev_api("sendAudio", 40, chat_id=chat, audio=full[1], title=title, performer=perf, caption=cap)
        except ApiError as e:
            log.error("Audius URL bilan yuborilmadi (%s), yuklab yuboriladi", e)
            return _lib_upload(chat, full[1], cap, title, perf)
    except Exception as e:
        log.error("To'liq qo'shiq yuborilmadi: %s", type(e).__name__)
    send(chat, f"🎵 {perf} - {title}\n😕 Hozir yuborib bo'lmadi, boshqa natijani tanlang.")


_lib_prev_pv = page_view
_KEYS = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]


def page_view(words, songs, page):
    text, markup = _lib_prev_pv(words, songs, page)
    try:
        first = page * 10
        last = (len(songs) - 1) // 10
        lines = [f"🎧 {words}", f"📄 {len(songs)} ta natija · sahifa {page + 1}/{last + 1}", ""]
        for n, s in enumerate(songs[first:first + 10]):
            m, sec = divmod(s.get("trackTimeMillis", 0) // 1000, 60)
            mark = "✅" if s.get("_full") else "🎵"
            lines.append(f"{_KEYS[n]} {mark} {_lib_prev_name(s)}  ·  {m}:{sec:02d}")
        lines += ["", "✅ to'liq qo'shiq  ·  🎵 30 soniyalik namuna", "👇 Raqamni bosing"]
        text = "\n".join(lines)
        for row in markup["inline_keyboard"]:
            for b in row:
                b["text"] = {"⬅️": "⬅️ Oldingi", "❌": "❌ Yopish", "➡️": "Keyingi ➡️"}.get(b["text"], b["text"])
    except Exception as e:
        log.error("Dizayn xatosi: %s", type(e).__name__)
    return text, markup


def handle(update):
    post = update.get("channel_post")
    if post:
        if str(post.get("chat", {}).get("username", "")).lower() == CHANNEL.lstrip("@").lower() and post.get("audio"):
            _lib_add(post["audio"], post.get("caption") or "")
        return
    msg = update.get("message") or {}
    words = (msg.get("text") or "").split()
    if (words and words[0].split("@")[0].lower() == "/kutubxona" and msg.get("chat", {}).get("type") == "private"
            and msg.get("from", {}).get("id") in admins | {OWNER_ID}):
        return send(msg["chat"]["id"], f"📚 Kanal kutubxonasi: {len(jload(LIB, []))} ta to'liq qo'shiq.\n"
                    "Kanalga audio joylasangiz (bot orqali yoki botni kanalga admin qilib), u avtomatik qo'shiladi "
                    "va qidiruvda ✅ belgisi bilan birinchi chiqadi.")
    _lib_prev_handle(update)


def _lib_params_fix():
    prev = _lib_prev_api

    def wrapped(method, *a, **p):
        if method == "getUpdates" and "allowed_updates" in p:
            p["allowed_updates"] = sorted(set(p["allowed_updates"]) | {"channel_post"})
        return prev(method, *a, **p)
    return wrapped


_lib_prev_api = _lib_params_fix()

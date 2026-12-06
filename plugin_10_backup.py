# ===== ZAXIRA (BACKUP): /backup, har kuni avtomatik, /restore =====
BACKUP_FILES = ["admins.json", "stats.json", "names.json", "userlang.json", "referrals.json", "top.json",
                "reactions.json", "schedule.json", "saved.json", "game.json", "konkurs.json", "bans.json",
                "daily.json"]


def send_doc(chat, path, caption=""):
    boundary = "----arco" + str(int(time.time() * 1000))

    def field(name, value):
        return f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode()

    body = field("chat_id", chat) + field("caption", caption)
    body += (f'--{boundary}\r\nContent-Disposition: form-data; name="document"; filename="{path.name}"\r\n'
             "Content-Type: application/json\r\n\r\n").encode() + path.read_bytes() + b"\r\n"
    body += f"--{boundary}--\r\n".encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{TOKEN}/sendDocument", data=body,
                                 headers={"Content-Type": "multipart/form-data; boundary=" + boundary})
    urllib.request.urlopen(req, timeout=30).read()


def do_backup(chat):
    sent = 0
    for name in BACKUP_FILES:
        path = FILE.parent / name
        if path.exists() and path.stat().st_size > 2:
            try:
                send_doc(chat, path, "💾 " + name)
                sent += 1
            except Exception as e:
                log.error("Backup yuborilmadi %s: %s", name, type(e).__name__)
    send(chat, f"💾 Zaxira: {sent} ta fayl yuborildi.\nTiklash: faylga reply qilib /restore yozing.")


def backup_loop():
    last = ""
    while True:
        time.sleep(60)
        try:
            now = time.gmtime(time.time() + 5 * 3600)
            day = time.strftime("%Y-%m-%d", now)
            if now.tm_hour == 3 and day != last:
                last = day
                do_backup(OWNER_ID)
        except Exception:
            log.exception("Avto-zaxira xatosi")


threading.Thread(target=backup_loop, daemon=True).start()
_backup_prev = handle


def handle(update):
    msg = update.get("message") or {}
    words = msg.get("text", "").split()
    cmd = words[0].split("@")[0].lower() if words else ""
    if cmd in ("/backup", "/restore") and msg.get("from", {}).get("id") == OWNER_ID \
            and msg["chat"]["type"] == "private":
        chat = msg["chat"]["id"]
        if cmd == "/backup":
            return do_backup(chat)
        doc = (msg.get("reply_to_message") or {}).get("document") or {}
        name = doc.get("file_name", "")
        if name not in BACKUP_FILES:
            return send(chat, "♻️ Tiklash: zaxira faylining o'ziga reply qilib /restore yozing.")
        try:
            info = api("getFile", file_id=doc["file_id"])
            raw = urllib.request.urlopen(
                f"https://api.telegram.org/file/bot{TOKEN}/{info['file_path']}", timeout=30).read()
            json.loads(raw.decode("utf-8"))
            (FILE.parent / name).write_bytes(raw)
        except Exception as e:
            return send(chat, f"❌ Tiklanmadi: {type(e).__name__}")
        if name == "admins.json":
            admins.clear()
            admins.update(load_admins())
        return send(chat, f"✅ {name} tiklandi.")
    _backup_prev(update)
  

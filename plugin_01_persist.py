# ===== MA'LUMOTLAR YO'QOLMASLIGI: adminlar va statistika Telegram'da (egasining chatida, pin) saqlanadi =====
import hashlib

DB_NAME = "arco_db.json"
_db_state = {"msg": None, "hash": "", "admin_hash": "", "last": 0.0}


def _db_files():
    return {p.name: p.read_text(encoding="utf-8") for p in sorted(FILE.parent.glob("*.json"))
            if p.name != DB_NAME and p.stat().st_size > 0}


def _db_restore():
    try:
        chat = api("getChat", chat_id=OWNER_ID)
        doc = (chat.get("pinned_message") or {}).get("document") or {}
        if doc.get("file_name") != DB_NAME:
            log.info("Zaxira topilmadi (birinchi ishga tushish).")
            return
        _db_state["msg"] = chat["pinned_message"]["message_id"]
        info = api("getFile", file_id=doc["file_id"])
        raw = urllib.request.urlopen(
            f"https://api.telegram.org/file/bot{TOKEN}/{info['file_path']}", timeout=30).read()
        data = json.loads(raw.decode("utf-8"))
        n = 0
        for name, text in data.items():
            path = FILE.parent / Path(name).name
            if path.suffix == ".json" and not path.exists():
                json.loads(text)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
                n += 1
        admins.clear()
        admins.update(load_admins())
        log.info("Zaxiradan tiklandi: %s ta fayl", n)
    except Exception as e:
        log.error("Tiklashda xato: %s", type(e).__name__)


def _db_save():
    files = _db_files()
    if not files:
        return
    path = FILE.parent / DB_NAME
    path.write_text(json.dumps(files, ensure_ascii=False), encoding="utf-8")
    boundary = "----arco" + str(int(time.time() * 1000))

    def field(name, value):
        return f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode()

    body = field("chat_id", OWNER_ID) + field("disable_notification", "true")
    body += (f'--{boundary}\r\nContent-Disposition: form-data; name="document"; filename="{DB_NAME}"\r\n'
             "Content-Type: application/json\r\n\r\n").encode() + path.read_bytes() + b"\r\n"
    body += f"--{boundary}--\r\n".encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{TOKEN}/sendDocument", data=body,
                                 headers={"Content-Type": "multipart/form-data; boundary=" + boundary})
    new_id = json.load(urllib.request.urlopen(req, timeout=40))["result"]["message_id"]
    try:
        api("pinChatMessage", chat_id=OWNER_ID, message_id=new_id, disable_notification=True)
        for mid in (new_id + 1, _db_state["msg"]):
            if mid:
                try:
                    api("deleteMessage", chat_id=OWNER_ID, message_id=mid)
                except ApiError:
                    pass
        _db_state["msg"] = new_id
    except ApiError as e:
        log.error("Zaxira pin qilinmadi: %s", e)
    _db_state["last"] = time.time()


def _db_loop():
    while True:
        time.sleep(20)
        try:
            files = _db_files()
            admin_hash = hashlib.md5(files.get("admins.json", "").encode()).hexdigest()
            all_hash = hashlib.md5(json.dumps(files, sort_keys=True).encode()).hexdigest()
            if all_hash == _db_state["hash"]:
                continue
            admin_changed = admin_hash != _db_state["admin_hash"]
            if admin_changed or time.time() - _db_state["last"] > 600:
                _db_save()
                _db_state["hash"], _db_state["admin_hash"] = all_hash, admin_hash
        except Exception as e:
            log.error("Avto-saqlash xatosi: %s", type(e).__name__)


_db_restore()
_f0 = _db_files()
_db_state["hash"] = hashlib.md5(json.dumps(_f0, sort_keys=True).encode()).hexdigest()
_db_state["admin_hash"] = hashlib.md5(_f0.get("admins.json", "").encode()).hexdigest()
threading.Thread(target=_db_loop, daemon=True).start()

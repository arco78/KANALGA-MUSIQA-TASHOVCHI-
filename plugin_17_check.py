# ===== MINI APP UCHUN MAJBURIY OBUNA TEKSHIRUVI: /check?initData=... =====
import hashlib
import hmac
import urllib.parse as _up

REQUIRED_CHANNELS = [CHANNEL]
_health_get = Health.do_GET


def _check_user(init_data):
    pairs = dict(_up.parse_qsl(init_data, keep_blank_values=True))
    got = pairs.pop("hash", "")
    text = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    secret = hmac.new(b"WebAppData", TOKEN.encode(), hashlib.sha256).digest()
    if not got or not hmac.compare_digest(hmac.new(secret, text.encode(), hashlib.sha256).hexdigest(), got):
        return None
    if time.time() - int(pairs.get("auth_date", "0") or 0) > 86400 * 2:
        return None
    return json.loads(pairs["user"])["id"]


def _check_reply(self, code, data):
    body = json.dumps(data).encode()
    self.send_response(code)
    self.send_header("Content-Type", "application/json")
    self.send_header("Access-Control-Allow-Origin", "*")
    self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
    self.send_header("Cache-Control", "no-store")
    self.send_header("Content-Length", str(len(body)))
    self.end_headers()
    if self.command != "HEAD":
        self.wfile.write(body)


def _health_get_new(self):
    if not self.path.startswith("/check"):
        return _health_get(self)
    try:
        query = dict(_up.parse_qsl(_up.urlparse(self.path).query))
        user = _check_user(query.get("initData", ""))
        if user is None:
            return _check_reply(self, 403, {"ok": False, "error": "initData"})
        if user == OWNER_ID or user in admins:
            return _check_reply(self, 200, {"ok": True, "missing": []})
        missing = []
        for ch in REQUIRED_CHANNELS:
            try:
                m = api("getChatMember", chat_id=ch, user_id=user)
                if not (m["status"] in ("creator", "administrator", "member") or m.get("is_member")):
                    missing.append(ch)
            except ApiError as e:
                log.error("Mini App obuna tekshiruvi: %s", e)
        return _check_reply(self, 200, {"ok": not missing, "missing": [
            {"channel": c, "url": "https://t.me/" + c.lstrip("@")} for c in missing]})
    except Exception as e:
        log.error("/check xatosi: %s", type(e).__name__)
        _check_reply(self, 200, {"ok": True, "missing": [], "error": "server"})


def _health_options(self):
    self.send_response(204)
    self.send_header("Access-Control-Allow-Origin", "*")
    self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
    self.send_header("Access-Control-Allow-Headers", "*")
    self.end_headers()


Health.do_GET = _health_get_new
Health.do_HEAD = _health_get_new
Health.do_OPTIONS = _health_options
  

# ===== ADMIN / EGA PANELI (Mini App uchun API) va qo'shimcha mavzular =====
import re

_ad_get = Health.do_GET
_AD_ROUTES = ("/themes", "/adm", "/adm_theme", "/adm_theme_del", "/adm_give", "/adm_cast")
_AD_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def _ad_role(uid):
    return "owner" if str(uid) == str(OWNER_ID) else ("admin" if uid in admins else "")


def _ad_list():
    return jload(QCUSTOM, [])


def _ad_info(uid, role):
    out = {"ok": True, "role": role, "custom": _ad_list(), "levels": LV_MAX}
    if role == "owner":
        st = jload(FILE.parent / "stats.json", {})
        with _q_lock:
            q = jload(QUEST, {})
        out["stats"] = {"users": len(st.get("users", {})), "searches": st.get("searches", 0), "saves": st.get("saves", 0),
                        "posts": st.get("posts", 0), "players": len(q), "circulation": sum(v.get("pts", 0) - v.get("spent", 0) for v in q.values()),
                        "admins": len(admins)}
    return out


def _ad_add(uid, q):
    name = re.sub(r"[<>&\"|\n]", "", q.get("name", "")).strip()[:24]
    cols = [q.get(k, "") for k in ("c1", "c2", "c3", "a", "a2")]
    if not name or not all(_AD_HEX.match(c) for c in cols):
        return {"ok": False, "error": "data"}
    try:
        price = int(q.get("price", "0"))
    except ValueError:
        return {"ok": False, "error": "price"}
    if not 0 <= price <= 1_000_000:
        return {"ok": False, "error": "price"}
    desc = re.sub(r"[<>&\"|\n]", "", q.get("desc", "")).strip()[:40] or "maxsus mavzu"
    with _q_lock:
        lst = _ad_list()
        if len(lst) >= 2000:
            return {"ok": False, "error": "limit"}
        nid = max([50000] + [x["id"] for x in lst]) + 1
        lst.append({"id": nid, "name": name, "desc": desc, "c": cols[:3], "a": cols[3], "a2": cols[4],
                    "mode": "l" if q.get("m") == "l" else "d", "price": price, "by": str(uid), "ts": int(time.time())})
        jsave(QCUSTOM, lst)
    return {"ok": True, "id": nid, "custom": lst}


def _ad_del(uid, role, tid):
    with _q_lock:
        lst = _ad_list()
        keep = [x for x in lst if not (x["id"] == tid and (role == "owner" or x.get("by") == str(uid)))]
        jsave(QCUSTOM, keep)
    return {"ok": len(keep) < len(lst), "custom": keep}


def _ad_give(to, n):
    if not to.lstrip("-").isdigit() or not -1_000_000_000 <= n <= 1_000_000_000 or n == 0:
        return {"ok": False, "error": "data"}
    with _q_lock:
        data = jload(QUEST, {})
        u = _qget(data, to)
        u["pts"] += n
        jsave(QUEST, data)
    try:
        send(int(to), f"🎁 Ega sizga {n:+,} 🪙 ARCO coin berdi.")
    except Exception:
        pass
    return {"ok": True}


def _ad_cast(text):
    text = text.strip()[:500]
    if not text:
        return {"ok": False, "error": "data"}
    ids = list(names_load().keys())

    def run():
        for k in ids:
            try:
                send(int(k), "📢 " + text)
            except Exception:
                pass
            time.sleep(0.06)
    threading.Thread(target=run, daemon=True).start()
    return {"ok": True, "queued": len(ids)}


def _ad_get_new(self):
    route = self.path.split("?")[0]
    if route not in _AD_ROUTES:
        return _ad_get(self)
    try:
        if route == "/themes":
            return _check_reply(self, 200, {"ok": True, "list": _ad_list()})
        q = dict(_up.parse_qsl(_up.urlparse(self.path).query))
        uid = _check_user(q.get("initData", ""))
        if uid is None:
            return _check_reply(self, 403, {"ok": False, "error": "initData"})
        role = _ad_role(uid)
        if not role:
            return _check_reply(self, 200, {"ok": False, "error": "role"})
        num = lambda k: int(q.get(k, "0") or 0)
        if route == "/adm":
            out = _ad_info(uid, role)
        elif route == "/adm_theme":
            out = _ad_add(uid, q)
        elif route == "/adm_theme_del":
            out = _ad_del(uid, role, num("id"))
        elif role != "owner":
            out = {"ok": False, "error": "owner"}
        elif route == "/adm_give":
            out = _ad_give(q.get("to", ""), num("n"))
        else:
            out = _ad_cast(q.get("text", ""))
        return _check_reply(self, 200, out)
    except Exception as e:
        log.error("%s xatosi: %s", route, type(e).__name__)
        _check_reply(self, 200, {"ok": False, "error": "server"})


Health.do_GET = _ad_get_new
Health.do_HEAD = _ad_get_new

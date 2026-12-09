# ===== BUYRUQLAR MENYUSI: hamma, admin va ega o'z buyruqlarini ko'radi =====
MENU_PUBLIC = [
    ("start", "Botni ishga tushirish"), ("qidir", "Qo'shiq qidirish"), ("saved", "Saqlangan qo'shiqlar"),
    ("top", "Mashhur qidiruvlar"), ("chart", "Hit-parad"), ("artist", "Ijrochi sahifasi"),
    ("oyin", "Qo'shiqni topish o'yini"), ("reyting", "O'yin reytingi"), ("vazifa", "Kunlik vazifalar"),
    ("ball", "Qisqa profil va ARCO coin"), ("profile", "Profil: balans, daraja, statistika"), ("liga", "Eng faol foydalanuvchilar"), ("taklif", "Do'stlarni taklif qilish"),
    ("sovga", "Do'stga coin yuborish"), ("birja", "ARCO birjasi narxi"), ("til", "Tilni o'zgartirish"),
    ("support", "Yordam"),
]
MENU_ADMIN = [
    ("rejalash", "Postni rejalashtirish"), ("rejalar", "Rejalashtirilgan postlar"),
    ("rejabekor", "Rejani bekor qilish"), ("kutubxona", "Kanal kutubxonasi"), ("panel", "Admin / Ega paneli"),
]
MENU_OWNER = [
    ("stats", "Statistika"), ("users", "Foydalanuvchilar ro'yxati"), ("xabar", "Hammaga xabar yuborish"),
    ("admins", "Adminlar ro'yxati"), ("addadmin", "Admin qo'shish"), ("deladmin", "Adminni o'chirish"),
    ("ban", "Foydalanuvchini bloklash"), ("unban", "Blokdan chiqarish"), ("banlar", "Bloklanganlar"),
    ("backup", "Zaxira nusxa"), ("restore", "Zaxiradan tiklash"), ("kunqoshigi", "Kun qo'shig'ini yuborish"),
    ("konkurs", "Konkurs boshlash"), ("konkurs_yakun", "Konkursni yakunlash"), ("coin", "Foydalanuvchiga coin berish"),
    ("emojilar", "Premium emojilarni tekshirish"),
]


def _menu_cmds(*parts):
    return [{"command": c, "description": d} for part in parts for c, d in part]


def _menu_set(cmds, scope):
    try:
        api("setMyCommands", commands=cmds, scope=scope)
        return True
    except Exception as e:
        log.error("Menyu o'rnatilmadi (%s): %s", scope.get("type"), type(e).__name__)
        return False


def _menu_loop():
    time.sleep(8)
    done = {}
    base_ok = False
    while True:
        try:
            if not base_ok:
                base_ok = _menu_set(_menu_cmds(MENU_PUBLIC), {"type": "all_private_chats"})
                _menu_set(_menu_cmds(MENU_PUBLIC[:3]), {"type": "all_group_chats"})
            want = {OWNER_ID: _menu_cmds(MENU_PUBLIC, MENU_ADMIN, MENU_OWNER)}
            for a in set(admins) - {OWNER_ID}:
                want[a] = _menu_cmds(MENU_PUBLIC, MENU_ADMIN)
            for uid, cmds in want.items():
                if done.get(uid) != len(cmds) and _menu_set(cmds, {"type": "chat", "chat_id": uid}):
                    done[uid] = len(cmds)
            for uid in [u for u in done if u not in want]:
                try:
                    api("deleteMyCommands", scope={"type": "chat", "chat_id": uid})
                    del done[uid]
                except Exception as e:
                    log.error("Menyu o'chirilmadi: %s", type(e).__name__)
                    done.pop(uid, None)
        except Exception as e:
            log.error("Menyu xatosi: %s", type(e).__name__)
        time.sleep(60)


threading.Thread(target=_menu_loop, daemon=True).start()

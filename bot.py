#!/usr/bin/env python3
"""ARCO MUSIC STUDIO - @arco_muzzz kanaliga musiqa joylaydigan Telegram bot.

Faqat Python standart kutubxonasi ishlatiladi (long polling). PORT o'zgaruvchisi
berilsa (Render Web Service), kichik "health check" HTTP server ham ishga tushadi.

Muhit o'zgaruvchilari:
    BOT_TOKEN  (shart)     @BotFather bergan token.
    ADMIN_IDS  (ixtiyoriy) Doimiy adminlar ID lari, vergul bilan.
    DATA_DIR   (ixtiyoriy) admins.json saqlanadigan papka (Render persistent disk).
    PORT       (ixtiyoriy) Render Web Service uchun avtomatik beriladi.
"""

import html
import json
import logging
import os
import re
import signal
import sys
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

OWNER_ID = 6546431946
CHANNEL = "@arco_muzzz"
WEBAPP_URL = "https://arco78.github.io/KANALGA-MUSIQA-TASHOVCHI-/"

DATA_DIR = Path(os.environ.get("DATA_DIR") or Path(__file__).resolve().parent)
ADMINS_FILE = DATA_DIR / "admins.json"

POLL_TIMEOUT = 25
CAPTION_LIMIT = 1024
MESSAGE_LIMIT = 4096

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    stream=sys.stdout,
)
log = logging.getLogger("arco-bot")


# ---------------------------------------------------------------- Telegram API

class ApiError(Exception):
    """Telegram so'rovni qabul qilib, rad etdi."""

    def __init__(self, code, description, retry_after=0):
        super().__init__(f"{code}: {description}")
        self.code = code
        self.description = description
        self.retry_after = retry_after


class NetworkError(Exception):
    """Telegramdan javob yo'q; so'rov bajarilgan bo'lishi ham mumkin."""


class Telegram:
    def __init__(self, token):
        self._base = f"https://api.telegram.org/bot{token}/"

    def _request(self, method, params, timeout):
        request = urllib.request.Request(
            self._base + method,
            data=json.dumps(params).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                body = json.load(response)
        except urllib.error.HTTPError as exc:
            try:
                body = json.load(exc)
            except (ValueError, OSError):
                raise NetworkError(f"Telegramdan HTTP {exc.code}") from None
        except Exception as exc:  # DNS, TLS, timeout, uzilish, noto'g'ri JSON
            # Faqat xato turi saqlanadi: matnda token bor URL chiqib qolishi mumkin.
            raise NetworkError(type(exc).__name__) from None

        if not isinstance(body, dict):
            raise NetworkError("Telegramdan kutilmagan javob")
        if body.get("ok"):
            return body.get("result")
        raise ApiError(
            body.get("error_code", 0),
            body.get("description", "Noma'lum xato"),
            (body.get("parameters") or {}).get("retry_after", 0),
        )

    def call(self, method, timeout=20, **params):
        for attempt in range(3):
            try:
                return self._request(method, params, timeout)
            except ApiError as exc:
                # 429 da hech narsa bajarilmaydi, shuning uchun qayta urinish xavfsiz.
                if exc.code != 429 or attempt == 2 or exc.retry_after > 30:
                    raise
                log.warning("%s: so'rovlar cheklandi, %s soniya kutilmoqda", method, exc.retry_after)
                time.sleep(exc.retry_after + 1)


# --------------------------------------------------------------- Adminlarni saqlash

def parse_user_id(value):
    """To'g'ri Telegram ID ni qaytaradi, aks holda None."""
    if isinstance(value, bool):
        return None
    if isinstance(value, str):
        value = value.strip()
        if not re.fullmatch(r"[0-9]{1,16}", value):
            return None
        value = int(value)
    if not isinstance(value, int) or not 0 < value < 2**52:
        return None
    return value


class AdminStore:
    def __init__(self, path, env_ids=""):
        self.path = path
        self.fixed = {OWNER_ID}
        for part in env_ids.split(","):
            if part.strip():
                user_id = parse_user_id(part)
                if user_id:
                    self.fixed.add(user_id)
                else:
                    log.warning("ADMIN_IDS dagi noto'g'ri qiymat o'tkazib yuborildi: %r", part)
        self.ids = set(self.fixed)
        self._load()

    def _load(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            items = data.get("admins") if isinstance(data, dict) else data
            if not isinstance(items, list):
                raise ValueError("adminlar ro'yxati kutilgan")
            self.ids.update(filter(None, map(parse_user_id, items)))
        except FileNotFoundError:
            log.info("%s topilmadi, yangisi yaratiladi", self.path)
        except (OSError, ValueError) as exc:
            log.error("%s o'qilmadi: %s", self.path, exc)
            try:
                self.path.replace(self.path.with_suffix(".json.bak"))
                log.warning("Buzilgan fayl admins.json.bak nomi bilan saqlandi")
            except OSError as backup_error:
                log.error("Zaxira nusxa olinmadi: %s", backup_error)
        try:
            self._save(self.ids)
        except OSError as exc:
            log.error("%s yozilmadi: %s", self.path, exc)

    def _save(self, ids):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix(".json.tmp")
        temp.write_text(json.dumps({"admins": sorted(ids)}, indent=2), encoding="utf-8")
        os.replace(temp, self.path)

    def change(self, mode, user_id):
        """Admin qo'shadi yoki olib tashlaydi, egasiga javob matnini qaytaradi."""
        if mode == "add":
            if user_id in self.ids:
                return f"ℹ️ {user_id} allaqachon admin."
            updated = self.ids | {user_id}
            success = f"✅ Admin qo'shildi: {user_id}"
        else:
            if user_id == OWNER_ID:
                return "⛔ Bot egasini olib tashlab bo'lmaydi."
            if user_id in self.fixed:
                return f"⛔ {user_id} ADMIN_IDS da yozilgan. Uni Render sozlamalaridan o'chiring."
            if user_id not in self.ids:
                return f"ℹ️ {user_id} adminlar ro'yxatida yo'q."
            updated = self.ids - {user_id}
            success = f"✅ Admin olib tashlandi: {user_id}"
        try:
            self._save(updated)
        except OSError as exc:
            log.error("Adminlarni saqlashda xato: %s", exc)
            return "❌ admins.json saqlanmadi. Hech narsa o'zgarmadi."
        self.ids = updated
        log.info("Admin o'zgarishi: %s %s", mode, user_id)
        return success


# ------------------------------------------------------------- Post tayyorlash

def clean_text(value, limit):
    if not isinstance(value, str):
        return ""
    value = value.encode("utf-8", "ignore").decode("utf-8").strip()
    return value if len(value) <= limit else value[: limit - 1].rstrip() + "…"


def clean_url(value):
    """Xavfsiz http(s) havolani yoki bo'sh satrni qaytaradi."""
    if not isinstance(value, str):
        return ""
    value = value.strip()
    if not value or len(value) > 2000 or any(c.isspace() or not c.isprintable() for c in value):
        return ""
    try:
        parts = urlsplit(value)
        if parts.scheme.lower() not in ("http", "https") or not parts.hostname:
            return ""
    except ValueError:
        return ""
    return value


def utf16_length(text):
    return len(text.encode("utf-16-le")) // 2


def build_post(title, artist, caption, preview_url, limit):
    """Telegram limitiga sig'adigan HTML post tayyorlaydi."""

    def render(note):
        plain = [f"🎵 {title}"]
        rich = [f"🎵 <b>{html.escape(title)}</b>"]
        if artist:
            plain.append(f"🎤 {artist}")
            rich.append(f"🎤 <i>{html.escape(artist)}</i>")
        if note:
            plain += ["", note]
            rich += ["", html.escape(note)]
        if preview_url:
            plain += ["", "▶️ Tinglash"]
            rich += ["", f'▶️ <a href="{html.escape(preview_url)}">Tinglash</a>']
        plain += ["", f"🎧 {CHANNEL}"]
        rich += ["", f"🎧 {CHANNEL}"]
        return "\n".join(plain), "\n".join(rich)

    note = caption
    plain_text, rich_text = render(note)
    while note and utf16_length(plain_text) > limit:
        excess = utf16_length(plain_text) - limit
        note = note[: max(0, len(note) - excess - 1)].rstrip()
        plain_text, rich_text = render(note + "…" if note else "")
    return rich_text


# ------------------------------------------------------------------------- Bot

class Bot:
    def __init__(self, api, admins):
        self.api = api
        self.admins = admins
        self.username = ""

    def reply(self, chat_id, text, **extra):
        try:
            self.api.call("sendMessage", chat_id=chat_id, text=text, **extra)
        except (ApiError, NetworkError) as exc:
            log.error("%s ga javob yuborilmadi: %s", chat_id, exc)

    def handle_update(self, update):
        message = update.get("message")
        if not message:
            return
        user_id = (message.get("from") or {}).get("id")
        chat = message.get("chat") or {}
        if not user_id or chat.get("type") != "private":
            return

        if "web_app_data" in message:
            self.handle_web_app(chat["id"], user_id, message["web_app_data"].get("data", ""))
            return

        parts = (message.get("text") or "").split()
        if not parts:
            return
        if not parts[0].startswith("/"):
            self.reply(chat["id"], "ℹ️ Boshlash uchun /start buyrug'ini yuboring.")
            return
        command, _, target = parts[0].partition("@")
        if target and target.lower() != self.username.lower():
            return
        command = command.lower()

        if command == "/start":
            self.cmd_start(chat["id"], user_id)
        elif command == "/admins":
            self.cmd_admins(chat["id"], user_id)
        elif command in ("/addadmin", "/deladmin"):
            mode = "add" if command == "/addadmin" else "remove"
            argument = parts[1] if len(parts) == 2 else ""
            self.manage_admin(chat["id"], user_id, mode, argument, f"Namuna: {command} 123456789")
        else:
            self.reply(chat["id"], "❓ Noma'lum buyruq. Yordam uchun /start yuboring.")

    def cmd_start(self, chat_id, user_id):
        text = (
            "🎧 ARCO MUSIC STUDIO ga xush kelibsiz!\n"
            f"📢 Kanal: {CHANNEL}\n\n"
            "1️⃣ Pastdagi tugma orqali Mini App ni oching\n"
            "2️⃣ Qo'shiqni qidiring yoki ma'lumotlarni qo'lda kiriting\n"
            "3️⃣ «Kanalga yuborish» tugmasini bosing\n\n"
            "📋 Buyruqlar:\n"
            "/admins - adminlar ro'yxati\n"
            "/addadmin <user_id> - admin qo'shish (faqat egasi)\n"
            "/deladmin <user_id> - admin olish (faqat egasi)\n\n"
            f"🆔 Sizning ID: {user_id}"
        )
        # sendData() faqat REPLY klaviatura tugmasidan ochilgan Mini App da ishlaydi.
        keyboard = {
            "keyboard": [[{"text": "🎵 ARCO MUSIC STUDIO ni ochish", "web_app": {"url": WEBAPP_URL}}]],
            "resize_keyboard": True,
            "is_persistent": True,
        }
        self.reply(chat_id, text, reply_markup=keyboard)

    def cmd_admins(self, chat_id, user_id):
        if user_id not in self.admins.ids:
            self.reply(chat_id, "⛔ Ro'yxatni faqat bot egasi va adminlar ko'ra oladi.")
            return
        others = sorted(self.admins.ids - {OWNER_ID})
        listing = "\n".join(f"• {i}" for i in others) or "• hozircha yo'q"
        self.reply(chat_id, f"👑 Bot egasi: {OWNER_ID}\n\n🛡 Adminlar:\n{listing}")

    def manage_admin(self, chat_id, user_id, mode, target, invalid_message):
        if user_id != OWNER_ID:
            self.reply(chat_id, "⛔ Admin qo'shish va olish faqat bot egasiga ruxsat etilgan.")
            return
        if mode not in ("add", "remove"):
            self.reply(chat_id, '❌ "mode" qiymati "add" yoki "remove" bo\'lishi kerak.')
            return
        target_id = parse_user_id(target)
        if target_id is None:
            self.reply(chat_id, f"❌ ID noto'g'ri. {invalid_message}")
            return
        self.reply(chat_id, self.admins.change(mode, target_id))

    def handle_web_app(self, chat_id, user_id, raw):
        try:
            data = json.loads(raw)
            if not isinstance(data, dict):
                raise ValueError("not an object")
        except (ValueError, TypeError, RecursionError):
            self.reply(chat_id, "❌ Mini App noto'g'ri JSON yubordi.")
            return

        action = data.get("action")
        if action == "manage_admin":
            self.manage_admin(
                chat_id, user_id, data.get("mode"), data.get("target_user_id"),
                "ID faqat musbat raqamlardan iborat bo'lishi kerak.",
            )
        elif action == "publish_music":
            self.publish_music(chat_id, user_id, data)
        else:
            self.reply(chat_id, "❌ Mini App dan noma'lum amal keldi.")

    def publish_music(self, chat_id, user_id, data):
        if user_id not in self.admins.ids:
            self.reply(chat_id, "⛔ Musiqani faqat bot egasi va adminlar joylay oladi.")
            return

        title = clean_text(data.get("title"), 200)
        artist = clean_text(data.get("artist"), 150)
        caption = clean_text(data.get("caption"), 3500)
        if not title:
            self.reply(chat_id, "❌ Qo'shiq nomi kiritilishi shart.")
            return

        cover_url = clean_url(data.get("cover_url"))
        preview_url = clean_url(data.get("preview_url"))
        warnings = []
        if data.get("cover_url") and not cover_url:
            warnings.append("Muqova havolasi noto'g'ri, u tashlab ketildi.")
        if data.get("preview_url") and not preview_url:
            warnings.append("Tinglash havolasi noto'g'ri, u tashlab ketildi.")

        try:
            sent = None
            if cover_url:
                try:
                    sent = self.api.call(
                        "sendPhoto", timeout=40, chat_id=CHANNEL, photo=cover_url,
                        caption=build_post(title, artist, caption, preview_url, CAPTION_LIMIT),
                        parse_mode="HTML",
                    )
                except ApiError as exc:
                    log.warning("sendPhoto rad etildi, matn yuboriladi: %s", exc)
                    warnings.append(f"Muqova yuborilmadi, post matn ko'rinishida joylandi. Telegram javobi: {exc.description}")
            if sent is None:
                preview = {"url": preview_url} if preview_url else {"is_disabled": True}
                sent = self.api.call(
                    "sendMessage", chat_id=CHANNEL,
                    text=build_post(title, artist, caption, preview_url, MESSAGE_LIMIT),
                    parse_mode="HTML", link_preview_options=preview,
                )
        except ApiError as exc:
            log.error("Joylashda xato: %s", exc)
            self.reply(
                chat_id,
                f"❌ Post joylanmadi.\nTelegram javobi: {exc.description}\n\n"
                f"Bot {CHANNEL} kanalida admin ekanini va post yozish huquqi borligini tekshiring.",
            )
            return
        except NetworkError as exc:
            # Avtomatik qayta urinilmaydi: Telegram postni qabul qilgan bo'lishi mumkin.
            log.error("Joylash paytida tarmoq xatosi: %s", exc)
            self.reply(
                chat_id,
                f"⚠️ Tarmoq xatosi, natija noma'lum. Qayta yuborishdan oldin {CHANNEL} kanalini tekshiring.",
            )
            return

        message_id = (sent or {}).get("message_id")
        log.info("%s-post joylandi, foydalanuvchi %s", message_id, user_id)
        result = f"✅ Post {CHANNEL} kanaliga joylandi!"
        if message_id:
            result += f"\nhttps://t.me/{CHANNEL.lstrip('@')}/{message_id}"
        if warnings:
            result += "\n\n⚠️ " + "\n⚠️ ".join(warnings)
        self.reply(chat_id, result)


# ------------------------------------------------------------------- Ishga tushirish

class HealthHandler(BaseHTTPRequestHandler):
    def _respond(self, with_body):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", "2")
        self.end_headers()
        if with_body:
            self.wfile.write(b"OK")

    def do_GET(self):
        self._respond(True)

    def do_HEAD(self):
        self._respond(False)

    def log_message(self, *args):
        pass


def start_health_server():
    port = os.environ.get("PORT")
    if not port:
        log.info("PORT berilmagan, health server o'chiq")
        return
    server = ThreadingHTTPServer(("0.0.0.0", int(port)), HealthHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    log.info("Health server %s-portda ishlayapti", port)


class Shutdown(BaseException):
    """Kutishni to'xtatish uchun signal ishlovchisi chiqaradi."""


class Runner:
    def __init__(self, bot):
        self.bot = bot
        self.offset = 0
        self.stopping = False
        self.waiting = False

    def stop(self, signum, _frame):
        log.info("%s signali olindi, bot to'xtatilmoqda", signum)
        self.stopping = True
        if self.waiting:  # davom etayotgan joylash uzilmaydi
            self.waiting = False
            raise Shutdown()

    def wait(self, function):
        """To'xtatsa bo'ladigan amalni bajaradi (polling yoki kutish)."""
        try:
            self.waiting = True
            if self.stopping:
                raise Shutdown()
            return function()
        finally:
            self.waiting = False

    def connect(self):
        delay = 2
        while True:
            try:
                me = self.wait(lambda: self.bot.api.call("getMe"))
                # Polling va webhook birga ishlamaydi.
                self.wait(lambda: self.bot.api.call("deleteWebhook", drop_pending_updates=False))
                self.bot.username = me.get("username", "")
                log.info("@%s sifatida ulandi", self.bot.username)
                return
            except ApiError as exc:
                if exc.code in (401, 404):
                    log.critical("Telegram BOT_TOKEN ni rad etdi. Render dagi qiymatni tekshiring.")
                    sys.exit(1)
                log.error("Ishga tushishda xato: %s", exc)
            except NetworkError as exc:
                log.error("Telegramga ulanib bo'lmadi: %s", exc)
            self.wait(lambda: time.sleep(delay))
            delay = min(delay * 2, 60)

    def check_channel(self):
        try:
            me = self.bot.api.call("getMe")
            member = self.bot.api.call("getChatMember", chat_id=CHANNEL, user_id=me["id"])
            allowed = member.get("status") == "administrator" and member.get("can_post_messages")
            if allowed:
                log.info("Kanal tekshirildi: bot %s ga post yoza oladi", CHANNEL)
            else:
                log.warning("Bot %s ga post yoza olmaydi. Uni kanalga admin qiling.", CHANNEL)
        except (ApiError, NetworkError) as exc:
            log.warning("%s kanalini tekshirib bo'lmadi: %s", CHANNEL, exc)

    def poll(self):
        delay = 2
        while not self.stopping:
            try:
                updates = self.wait(lambda: self.bot.api._request(
                    "getUpdates",
                    {"offset": self.offset, "timeout": POLL_TIMEOUT, "allowed_updates": ["message"]},
                    POLL_TIMEOUT + 10,
          ":
            self.cmd_start(chat["id"], user_id)
        elif command == "/admins":
            self.cmd_admins(chat["id"], user_id)
        elif command in ("/addadmin", "/deladmin"):
            mode = "add" if command == "/addadmin" else "remove"
            argument = parts[1] if len(parts) == 2 else ""
            self.manage_admin(chat["id"], user_id, mode, argument, f"Usage: {command} <user_id>")
        else:
            self.reply(chat["id"], "Unknown command. Send /start for help.")

    def cmd_start(self, chat_id, user_id):
        text = (
            "🎧 Welcome to ARCO MUSIC STUDIO!\n"
            f"Channel: {CHANNEL}\n\n"
            "• Tap the button below to open the Mini App\n"
            "• Fill in the track details and publish\n"
            "• /admins - list admins\n"
            "• /addadmin <user_id> and /deladmin <user_id> - owner only\n\n"
            f"Your Telegram ID: {user_id}"
        )
        # sendData() only works when the Mini App is opened from a REPLY keyboard
        # button. An inline web_app button would never deliver web_app_data.
        keyboard = {
            "keyboard": [[{"text": "🎵 Open ARCO Music Studio", "web_app": {"url": WEBAPP_URL}}]],
            "resize_keyboard": True,
            "is_persistent": True,
        }
        self.reply(chat_id, text, reply_markup=keyboard)

    def cmd_admins(self, chat_id, user_id):
        if user_id not in self.admins.ids:
            self.reply(chat_id, "⛔ Only the owner and admins can see this list.")
            return
        others = sorted(self.admins.ids - {OWNER_ID})
        listing = "\n".join(f"• {i}" for i in others) or "• none yet"
        self.reply(chat_id, f"👑 Owner: {OWNER_ID}\n\n🛡 Admins:\n{listing}")

    def manage_admin(self, chat_id, user_id, mode, target, invalid_message):
        if user_id != OWNER_ID:
            self.reply(chat_id, "⛔ Only the owner can add or remove admins.")
            return
        if mode not in ("add", "remove"):
            self.reply(chat_id, '❌ "mode" must be "add" or "remove".')
            return
        target_id = parse_user_id(target)
        if target_id is None:
            self.reply(chat_id, f"❌ Invalid user ID. {invalid_message}")
            return
        self.reply(chat_id, self.admins.change(mode, target_id))

    def handle_web_app(self, chat_id, user_id, raw):
        try:
            data = json.loads(raw)
            if not isinstance(data, dict):
                raise ValueError("not an object")
        except (ValueError, TypeError, RecursionError):
            self.reply(chat_id, "❌ The Mini App sent invalid JSON.")
            return

        action = data.get("action")
        if action == "manage_admin":
            self.manage_admin(
                chat_id, user_id, data.get("mode"), data.get("target_user_id"),
                '"target_user_id" must be a positive number.',
            )
        elif action == "publish_music":
            self.publish_music(chat_id, user_id, data)
        else:
            self.reply(chat_id, "❌ Unknown Mini App action.")

    def publish_music(self, chat_id, user_id, data):
        if user_id not in self.admins.ids:
            self.reply(chat_id, "⛔ Only the owner and admins can publish music.")
            return

        title = clean_text(data.get("title"), 200)
        artist = clean_text(data.get("artist"), 150)
        caption = clean_text(data.get("caption"), 3500)
        if not title:
            self.reply(chat_id, "❌ Track title is required.")
            return

        cover_url = clean_url(data.get("cover_url"))
        preview_url = clean_url(data.get("preview_url"))
        warnings = []
        if data.get("cover_url") and not cover_url:
            warnings.append("The cover URL was invalid and was skipped.")
        if data.get("preview_url") and not preview_url:
            warnings.append("The preview URL was invalid and was skipped.")

        try:
            sent = None
            if cover_url:
                try:
                    sent = self.api.call(
                        "sendPhoto", timeout=40, chat_id=CHANNEL, photo=cover_url,
                        caption=build_post(title, artist, caption, preview_url, CAPTION_LIMIT),
                        parse_mode="HTML",
                    )
                except ApiError as exc:
                    log.warning("sendPhoto rejected, falling back to text: %s", exc)
                    warnings.append(f"Cover could not be sent ({exc.description}). Posted as text.")
            if sent is None:
                preview = {"url": preview_url} if preview_url else {"is_disabled": True}
                sent = self.api.call(
                    "sendMessage", chat_id=CHANNEL,
                    text=build_post(title, artist, caption, preview_url, MESSAGE_LIMIT),
                    parse_mode="HTML", link_preview_options=preview,
                )
        except ApiError as exc:
            log.error("Publishing failed: %s", exc)
            self.reply(
                chat_id,
                f"❌ Not published: {exc.description}\n\n"
                f"Check that the bot is an admin of {CHANNEL} with permission to post.",
            )
            return
        except NetworkError as exc:
            # No automatic retry: Telegram may already have accepted the post.
            log.error("Network problem while publishing: %s", exc)
            self.reply(
                chat_id,
                f"⚠️ Network problem, result unknown. Check {CHANNEL} before trying again.",
            )
            return

        message_id = (sent or {}).get("message_id")
        log.info("Published message %s by user %s", message_id, user_id)
        result = f"✅ Published to {CHANNEL}"
        if message_id:
            result += f"\nhttps://t.me/{CHANNEL.lstrip('@')}/{message_id}"
        if warnings:
            result += "\n\n⚠️ " + "\n⚠️ ".join(warnings)
        self.reply(chat_id, result)


# ------------------------------------------------------------------- Lifecycle

class HealthHandler(BaseHTTPRequestHandler):
    def _respond(self, with_body):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", "2")
        self.end_headers()
        if with_body:
            self.wfile.write(b"OK")

    def do_GET(self):
        self._respond(True)

    def do_HEAD(self):
        self._respond(False)

    def log_message(self, *args):
        pass


def start_health_server():
    port = os.environ.get("PORT")
    if not port:
        log.info("PORT not set, health server disabled")
        return
    server = ThreadingHTTPServer(("0.0.0.0", int(port)), HealthHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    log.info("Health server listening on port %s", port)


class Shutdown(BaseException):
    """Raised by the signal handler to interrupt waiting."""


class Runner:
    def __init__(self, bot):
        self.bot = bot
        self.offset = 0
        self.stopping = False
        self.waiting = False

    def stop(self, signum, _frame):
        log.info("Signal %s received, shutting down", signum)
        self.stopping = True
        if self.waiting:  # never interrupt a publish that is in progress
            self.waiting = False
            raise Shutdown()

    def wait(self, function):
        """Run an interruptible operation (polling or sleeping)."""
        try:
            self.waiting = True
            if self.stopping:
                raise Shutdown()
            return function()
        finally:
            self.waiting = False

    def connect(self):
        delay = 2
        while True:
            try:
                me = self.wait(lambda: self.bot.api.call("getMe"))
                # Polling and webhooks are mutually exclusive.
                self.wait(lambda: self.bot.api.call("deleteWebhook", drop_pending_updates=False))
                self.bot.username = me.get("username", "")
                log.info("Connected as @%s", self.bot.username)
                return
            except ApiError as exc:
                if exc.code in (401, 404):
                    log.critical("BOT_TOKEN was rejected by Telegram. Check it in Render.")
                    sys.exit(1)
                log.error("Startup error: %s", exc)
            except NetworkError as exc:
                log.error("Cannot reach Telegram: %s", exc)
            self.wait(lambda: time.sleep(delay))
            delay = min(delay * 2, 60)

    def check_channel(self):
        try:
            me = self.bot.api.call("getMe")
            member = self.bot.api.call("getChatMember", chat_id=CHANNEL, user_id=me["id"])
            allowed = member.get("status") == "administrator" and member.get("can_post_messages")
            if allowed:
                log.info("Channel check OK: bot can post to %s", CHANNEL)
            else:
                log.warning("Bot cannot post to %s. Make it a channel admin.", CHANNEL)
        except (ApiError, NetworkError) as exc:
            log.warning("Channel check failed for %s: %s", CHANNEL, exc)

    def poll(self):
        delay = 2
        while not self.stopping:
            try:
                updates = self.wait(lambda: self.bot.api._request(
                    "getUpdates",
                    {"offset": self.offset, "timeout": POLL_TIMEOUT, "allowed_updates": ["message"]},
                    POLL_TIMEOUT + 10,
                ))
                delay = 2
            except ApiError as exc:
                if exc.code == 401:
                    log.critical("BOT_TOKEN is no longer valid")
                    sys.exit(1)
                if exc.code == 409:
                    log.warning(
                        "Conflict: another instance is polling or a webhook is set. "
                        "Normal for a short time during a deploy. %s", exc.description,
                    )
                    try:
               

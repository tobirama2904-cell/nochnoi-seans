#!/usr/bin/env python3
"""
НОЧНОЙ СЕАНС · Private Cinema Club — 24/7 Serverless Cloud Bot Worker (GitHub Actions)
Zero hardcoded secrets: uses TELEGRAM_BOT_TOKEN & GH_DISPATCH_TOKEN from encrypted GitHub Secrets.
"""
import json
import mimetypes
import os
import random
import string
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"].strip()
GH_TOKEN = os.environ.get("GH_DISPATCH_TOKEN", "").strip()
GH_REPO = os.environ.get("GITHUB_REPOSITORY", "tobirama2904-cell/nochnoi-seans")
BOT_USERNAME = "kod_neiro_post_bot"
REQUIRED_CHANNEL = "@nochnoiseans"
OWNER_CHAT_ID = 7565769679
WEBAPP_URL = "https://tobirama2904-cell.github.io/nochnoi-seans"

API_BASE = f"https://api.telegram.org/bot{BOT_TOKEN}"
WELCOME_IMG = Path(__file__).resolve().parent / "posters" / "club_welcome_4k.jpg"
CACHED_WELCOME_FILE_ID = ""


def tg_call(method, payload=None):
    req = urllib.request.Request(
        f"{API_BASE}/{method}",
        data=json.dumps(payload or {}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=35) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return {"ok": False, "code": e.code, "description": e.read().decode("utf-8", errors="ignore")}
    except Exception as e:
        return {"ok": False, "description": str(e)}


def tg_upload_photo(chat_id, image_path: Path, caption: str, reply_markup: dict = None):
    boundary = "----NSBoundary" + uuid.uuid4().hex
    parts = []
    def add_field(k, v):
        parts.append(f"--{boundary}\r\n".encode())
        parts.append(f'Content-Disposition: form-data; name="{k}"\r\n\r\n'.encode())
        parts.append(f"{v}\r\n".encode())
    add_field("chat_id", str(chat_id))
    add_field("caption", caption)
    add_field("parse_mode", "HTML")
    if reply_markup:
        add_field("reply_markup", json.dumps(reply_markup, ensure_ascii=False))
    mime = mimetypes.guess_type(str(image_path))[0] or "image/jpeg"
    parts.append(f"--{boundary}\r\n".encode())
    parts.append(
        f'Content-Disposition: form-data; name="photo"; filename="{image_path.name}"\r\n'
        f"Content-Type: {mime}\r\n\r\n".encode()
    )
    parts.append(image_path.read_bytes() + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    req = urllib.request.Request(
        f"{API_BASE}/sendPhoto",
        data=b"".join(parts),
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception as e:
        return {"ok": False, "description": str(e)}


def is_subscribed(user_id: int) -> bool:
    res = tg_call("getChatMember", {"chat_id": REQUIRED_CHANNEL, "user_id": user_id})
    if not res.get("ok"):
        return True
    status = res.get("result", {}).get("status", "left")
    return status in ("creator", "administrator", "member", "restricted")


def send_welcome(chat_id: int, param: str = ""):
    global CACHED_WELCOME_FILE_ID
    app_url = WEBAPP_URL + "/"
    extra = ""
    if param.startswith("room_"):
        tok = param.replace("room_", "", 1)
        app_url = f"{WEBAPP_URL}/?room={tok}"
        extra = f"\nСессия парного показа синхронизирована.\n"
    elif param == "dossier":
        app_url = f"{WEBAPP_URL}/?tab=dossier"

    caption = (
        "<b>НОЧНОЙ СЕАНС · PRIVATE CLUB</b>\n"
        f"{extra}\n"
        "Доступ резидента подтверждён.\n"
        "Откройте приложение клуба для парного выбора фильма на вечер, работы с закрытым досье 35mm и проверки индекса насмотренности."
    )
    kb = {
        "inline_keyboard": [
            [{"text": "Войти в закрытый клуб", "web_app": {"url": app_url}}],
            [{"text": "Основной канал · @nochnoiseans", "url": "https://t.me/nochnoiseans"}],
            [{"text": "Founder Pass · 50 Stars", "callback_data": "buy_founder_50"}],
        ]
    }
    if CACHED_WELCOME_FILE_ID:
        r = tg_call("sendPhoto", {
            "chat_id": chat_id,
            "photo": CACHED_WELCOME_FILE_ID,
            "caption": caption,
            "parse_mode": "HTML",
            "reply_markup": kb,
        })
        if r.get("ok"):
            return
    if WELCOME_IMG.exists():
        r = tg_upload_photo(chat_id, WELCOME_IMG, caption, kb)
        if r.get("ok"):
            photos = r["result"].get("photo", [])
            if photos:
                CACHED_WELCOME_FILE_ID = photos[-1]["file_id"]
            return
    tg_call("sendMessage", {"chat_id": chat_id, "text": caption, "parse_mode": "HTML", "reply_markup": kb})


def send_gate(chat_id: int, param: str = ""):
    cb = ("verify_" + param)[:64]
    kb = {
        "inline_keyboard": [
            [{"text": "Подписаться на @nochnoiseans", "url": "https://t.me/nochnoiseans"}],
            [{"text": "Проверить статус резидента", "callback_data": cb}],
        ]
    }
    tg_call("sendMessage", {
        "chat_id": chat_id,
        "text": (
            "<b>ЗАКРЫТЫЙ ДОСТУП · НОЧНОЙ СЕАНС</b>\n\n"
            "Вход в закрытый клуб доступен только подписчикам основного канала @nochnoiseans.\n"
            "Подпишитесь на канал и нажмите проверку ниже."
        ),
        "parse_mode": "HTML",
        "reply_markup": kb,
    })


def send_invoice(chat_id: int, tier: str = "founder"):
    if tier == "syndicate":
        title = "Синдикат · Приоритетный запуск"
        desc = "Персональная брендированная сборка закрытого клуба под ваш Telegram-канал."
        payload = "syndicate_250"
        amount = 250
    else:
        title = "НОЧНОЙ СЕАНС · Founder Pass"
        desc = "Статус основателя клуба, полный архив разборов 4K и приоритетные квоты."
        payload = "founder_50"
        amount = 50
    tg_call("sendInvoice", {
        "chat_id": chat_id,
        "title": title,
        "description": desc,
        "payload": payload,
        "provider_token": "",
        "currency": "XTR",
        "prices": [{"label": title, "amount": amount}],
    })


def trigger_next_run():
    if not GH_TOKEN:
        return
    try:
        req = urllib.request.Request(
            f"https://api.github.com/repos/{GH_REPO}/actions/workflows/bot_24_7.yml/dispatches",
            data=json.dumps({"ref": "main"}).encode("utf-8"),
            headers={
                "Authorization": f"token {GH_TOKEN}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "nochnoi-seans-worker",
            },
            method="POST",
        )
        urllib.request.urlopen(req, timeout=15)
    except Exception as e:
        print("Respawn note:", e, flush=True)


def main():
    tg_call("setChatMenuButton", {
        "menu_button": {"type": "web_app", "text": "Клуб", "web_app": {"url": WEBAPP_URL + "/"}}
    })
    start_ts = time.time()
    max_seconds = 52 * 60  # 52 minutes per cycle, then seamless handoff
    offset = 0
    while time.time() - start_ts < max_seconds:
        try:
            resp = tg_call("getUpdates", {
                "offset": offset,
                "timeout": 25,
                "allowed_updates": ["message", "callback_query", "pre_checkout_query"],
            })
            for upd in resp.get("result", []):
                offset = upd["update_id"] + 1
                if "pre_checkout_query" in upd:
                    tg_call("answerPreCheckoutQuery", {
                        "pre_checkout_query_id": upd["pre_checkout_query"]["id"],
                        "ok": True,
                    })
                    continue
                if "message" in upd:
                    msg = upd["message"]
                    cid = msg["chat"]["id"]
                    uid = msg.get("from", {}).get("id", cid)
                    uname = msg.get("from", {}).get("username", "")
                    txt = (msg.get("text") or "").strip()
                    if "successful_payment" in msg:
                        tg_call("sendMessage", {
                            "chat_id": cid,
                            "text": "<b>СТАТУС АКТИВИРОВАН</b>\n\nПривилегии Founder Pass закреплены за вашим пропуском резидента.",
                            "parse_mode": "HTML",
                        })
                        continue
                    if txt.startswith("/start"):
                        parts = txt.split(maxsplit=1)
                        param = parts[1].strip() if len(parts) > 1 else ""
                        if param.startswith("lead_"):
                            lead_raw = param.replace("lead_", "", 1)
                            tg_call("sendMessage", {
                                "chat_id": OWNER_CHAT_ID,
                                "text": f"<b>НОВАЯ ЗАЯВКА В СИНДИКАТ</b>\nОт: @{uname} (ID {uid})\nДанные: <code>{lead_raw}</code>",
                                "parse_mode": "HTML",
                            })
                            tg_call("sendMessage", {
                                "chat_id": cid,
                                "text": "<b>ЗАЯВКА В СИНДИКАТ ПРИНЯТА</b>\n\nВаш канал передан куратору на подключение.",
                                "parse_mode": "HTML",
                            })
                            continue
                        if is_subscribed(uid):
                            send_welcome(cid, param)
                        else:
                            send_gate(cid, param)
                    elif txt.startswith("/pair"):
                        code = "NS-" + "".join(random.choices(string.digits, k=4))
                        link = f"https://t.me/{BOT_USERNAME}?start=room_{code}"
                        kb = {
                            "inline_keyboard": [
                                [{"text": "Открыть парный сеанс", "web_app": {"url": f"{WEBAPP_URL}/?room={code}"}}],
                                [{"text": "Пригласить второго зрителя", "url": f"https://t.me/share/url?url={link}&text=Парный%20кино-сеанс%20({code}):"}],
                            ]
                        }
                        tg_call("sendMessage", {
                            "chat_id": cid,
                            "text": f"<b>ПАРНЫЙ СЕАНС СОЗДАН</b>\n\nКод комнаты: <code>{code}</code>\nОтправьте приглашение второму зрителю.",
                            "parse_mode": "HTML",
                            "reply_markup": kb,
                        })
                    elif txt.startswith("/pass"):
                        send_invoice(cid, "founder")
                    elif txt.startswith("/syndicate"):
                        kb = {
                            "inline_keyboard": [
                                [{"text": "Подать заявку внутри клуба", "web_app": {"url": WEBAPP_URL + "/"}}],
                                [{"text": "Приоритетный запуск (250 Stars)", "callback_data": "buy_syndicate_250"}],
                            ]
                        }
                        tg_call("sendMessage", {
                            "chat_id": cid,
                            "text": "<b>PRIVATE SYNDICATE</b>\n\nИнтеграция закрытого кино-клуба в ваш Telegram-канал (50/50 RevShare без вложений либо выкуп под ключ).",
                            "parse_mode": "HTML",
                            "reply_markup": kb,
                        })
                if "callback_query" in upd:
                    cq = upd["callback_query"]
                    cid = cq["message"]["chat"]["id"]
                    uid = cq["from"]["id"]
                    cb = cq.get("data", "")
                    tg_call("answerCallbackQuery", {"callback_query_id": cq["id"]})
                    if cb.startswith("verify_"):
                        param = cb.replace("verify_", "", 1)
                        if is_subscribed(uid):
                            send_welcome(cid, param)
                        else:
                            send_gate(cid, param)
                    elif cb == "buy_founder_50":
                        send_invoice(cid, "founder")
                    elif cb == "buy_syndicate_250":
                        send_invoice(cid, "syndicate")
        except Exception as e:
            print("Poll error:", e, flush=True)
            time.sleep(3)
    trigger_next_run()


if __name__ == "__main__":
    main()

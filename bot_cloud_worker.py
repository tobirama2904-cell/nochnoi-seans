#!/usr/bin/env python3
"""
НОЧНОЙ СЕАНС · 24/7 Cloud Bot Worker v3.2 (Stars XTR + AdsGram USDT Hybrid)
"""
import base64, json, os, re, time, urllib.error, urllib.parse, urllib.request

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
ADSGRAM_TOKEN = os.environ.get("ADSGRAM_TOKEN", "")
GH_TOKEN = os.environ.get("GH_DISPATCH_TOKEN", "")
OWNER_ID = 7565769679
WEBAPP_URL = "https://tobirama2904-cell.github.io/nochnoi-seans/"
API = f"https://api.telegram.org/bot{TOKEN}"

STATE_PATH = "/tmp/adsgram_blocks.json"

def load_blocks():
    if os.path.exists(STATE_PATH):
        try:
            return json.load(open(STATE_PATH))
        except Exception:
            pass
    return {"tma_block": os.environ.get("ADSGRAM_TMA_BLOCK", ""), "bot_block": os.environ.get("ADSGRAM_BOT_BLOCK", "")}

def save_blocks(data):
    with open(STATE_PATH, "w") as f:
        json.dump(data, f)

def tg(method, payload=None, timeout=35):
    data = json.dumps(payload or {}).encode("utf-8")
    req = urllib.request.Request(
        f"{API}/{method}",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception as e:
        print(f"[tg error] {method}: {e}", flush=True)
        return {"ok": False}

def send_adsgram_bot_ad(chat_id, user_id, bot_block_id):
    """Official AdsGram Bot Monetization API (CPC in USDT, protect_content=True)."""
    if not ADSGRAM_TOKEN or not bot_block_id:
        return False
    clean_id = re.sub(r"^bot-", "", str(bot_block_id).strip())
    url = f"https://api.adsgram.ai/advbot?tgid={user_id}&blockid={clean_id}&language=ru&token={ADSGRAM_TOKEN}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "NochnoiSeansBot/3.2"})
        with urllib.request.urlopen(req, timeout=8) as r:
            ad = json.loads(r.read().decode("utf-8"))
        if not ad.get("text_html"):
            return False
        buttons = []
        if ad.get("button_name") and ad.get("click_url"):
            buttons.append([{"text": ad["button_name"], "url": ad["click_url"]}])
        if ad.get("button_reward_name") and ad.get("reward_url"):
            buttons.append([{"text": ad["button_reward_name"], "url": ad["reward_url"]}])
        markup = {"inline_keyboard": buttons} if buttons else {}
        if ad.get("image_url"):
            tg("sendPhoto", {
                "chat_id": chat_id,
                "photo": ad["image_url"],
                "caption": ad["text_html"],
                "parse_mode": "HTML",
                "protect_content": True,
                "reply_markup": markup,
            })
        else:
            tg("sendMessage", {
                "chat_id": chat_id,
                "text": ad["text_html"],
                "parse_mode": "HTML",
                "protect_content": True,
                "disable_web_page_preview": True,
                "reply_markup": markup,
            })
        return True
    except Exception as e:
        print(f"[adsgram bot ad] no fill or error: {e}", flush=True)
        return False

def patch_github_pages_block_id(new_block_id):
    """Automatically injects AdsGram blockId into live index.html on GitHub Pages!"""
    if not GH_TOKEN:
        return False
    headers = {
        "Authorization": f"token {GH_TOKEN}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "ns-auto-patcher",
        "Content-Type": "application/json",
    }
    try:
        req = urllib.request.Request("https://api.github.com/repos/tobirama2904-cell/nochnoi-seans/contents/index.html", headers=headers)
        with urllib.request.urlopen(req, timeout=15) as r:
            meta = json.loads(r.read().decode("utf-8"))
        raw_html = base64.b64decode(meta["content"]).decode("utf-8")
        updated = re.sub(
            r'const ADSGRAM_BLOCK_ID = .*?;',
            f'const ADSGRAM_BLOCK_ID = new URLSearchParams(window.location.search).get("block") || "{new_block_id}";',
            raw_html,
        )
        put_body = json.dumps({
            "message": f"Auto-activate AdsGram blockId {new_block_id}",
            "content": base64.b64encode(updated.encode("utf-8")).decode("utf-8"),
            "sha": meta["sha"],
        }).encode("utf-8")
        put_req = urllib.request.Request(
            "https://api.github.com/repos/tobirama2904-cell/nochnoi-seans/contents/index.html",
            data=put_body, headers=headers, method="PUT"
        )
        with urllib.request.urlopen(put_req, timeout=20) as pr:
            return pr.status in (200, 201)
    except Exception as e:
        print("[patch_github_pages_block_id error]", e, flush=True)
        return False

def send_welcome(chat_id, param=""):
    blocks = load_blocks()
    url = WEBAPP_URL
    qs = []
    if param.startswith("room_"):
        qs.append("room=" + urllib.parse.quote(param[5:]))
    if blocks.get("tma_block"):
        qs.append("block=" + urllib.parse.quote(blocks["tma_block"]))
    if qs:
        url = f"{WEBAPP_URL}?{'&'.join(qs)}"

    caption = (
        "<b>НОЧНОЙ СЕАНС · PRIVATE CLUB</b>\n\n"
        "Закрытый кинематографический клуб и синхронный куратор вечернего просмотра.\n\n"
        "· <b>Сеанс на двоих</b> — мгновенный выбор из 16 картин с партнёром за 30 секунд\n"
        "· <b>Слепой тест 35mm</b> — проверка насмотренности и статус в Stories\n"
        "· <b>Сейф канона</b> — засекреченные досье главных премьер 2026–2027"
    )
    kb = {
        "inline_keyboard": [
            [{"text": "Войти в Приватный Клуб", "web_app": {"url": url}}],
            [{"text": "Канал «Ночной Сеанс»", "url": "https://t.me/nochnoiseans"}],
        ]
    }
    tg("sendPhoto", {
        "chat_id": chat_id,
        "photo": f"{WEBAPP_URL}posters/dune.jpg",
        "caption": caption,
        "parse_mode": "HTML",
        "reply_markup": kb,
    })

def main():
    start_ts = time.time()
    max_run = 5 * 3600 + 25 * 60
    offset = 0
    print("[worker v3.2] Started 24/7 Stars + AdsGram Hybrid polling...", flush=True)

    while time.time() - start_ts < max_run:
        res = tg("getUpdates", {"offset": offset, "timeout": 25, "allowed_updates": ["message", "pre_checkout_query"]}, timeout=35)
        for upd in res.get("result", []):
            offset = upd["update_id"] + 1
            if "pre_checkout_query" in upd:
                tg("answerPreCheckoutQuery", {"pre_checkout_query_id": upd["pre_checkout_query"]["id"], "ok": True})
                continue

            msg = upd.get("message") or {}
            chat_id = (msg.get("chat") or {}).get("id")
            user = msg.get("from") or {}
            uid = user.get("id", chat_id)
            if not chat_id:
                continue

            # Stars payment notification to Owner
            if "successful_payment" in msg:
                sp = msg["successful_payment"]
                amt = sp.get("total_amount", 0)
                pld = sp.get("invoice_payload", "")
                tg("sendMessage", {
                    "chat_id": chat_id,
                    "text": f"<b>Статус подтверждён ({amt} ★).</b>\nДоступ активирован в вашем приложении «Ночной Сеанс».",
                    "parse_mode": "HTML",
                })
                tg("sendMessage", {
                    "chat_id": OWNER_ID,
                    "text": f"💰 <b>НОВАЯ ОПЛАТА TELEGRAM STARS!</b>\nСумма: <b>+{amt} ★</b>\nПакет: <code>{pld}</code>\nПокупатель: @{user.get('username','id')} (<code>{uid}</code>)",
                    "parse_mode": "HTML",
                })
                continue

            # WebApp B2B lead forwarding
            wad = msg.get("web_app_data")
            if wad:
                tg("sendMessage", {
                    "chat_id": OWNER_ID,
                    "text": f"🏛 <b>НОВАЯ B2B-ЗАЯВКА СИНДИКАТА</b>\nОт: @{user.get('username','id')} (<code>{uid}</code>)\nДанные: <code>{wad.get('data','')}</code>",
                    "parse_mode": "HTML",
                })
                continue

            text = (msg.get("text") or "").strip()

            # Owner 1-message AdsGram Block auto-activator!
            if uid == OWNER_ID and re.match(r"^(int-\d+|task-\d+|bot-\d+|\d{3,8})$", text, re.I):
                blocks = load_blocks()
                if text.lower().startswith("bot-"):
                    blocks["bot_block"] = text
                    save_blocks(blocks)
                    tg("sendMessage", {"chat_id": chat_id, "text": f"✅ Рекламный блок бота <code>{text}</code> активирован! Теперь бот показывает нативную рекламу AdsGram за USDT.", "parse_mode": "HTML"})
                else:
                    blocks["tma_block"] = text
                    save_blocks(blocks)
                    ok_gh = patch_github_pages_block_id(text)
                    tg("sendMessage", {"chat_id": chat_id, "text": f"✅ Блок Mini App <code>{text}</code> автоматически вшит в GitHub Pages (статус: {ok_gh})! Показы за USDT запущены.", "parse_mode": "HTML"})
                continue

            if text.startswith("/start"):
                parts = text.split(maxsplit=1)
                send_welcome(chat_id, parts[1] if len(parts) > 1 else "")
                blocks = load_blocks()
                if blocks.get("bot_block"):
                    send_adsgram_bot_ad(chat_id, uid, blocks["bot_block"])

    # Self-respawn before 6h GitHub Actions limit
    if GH_TOKEN:
        dreq = urllib.request.Request(
            "https://api.github.com/repos/tobirama2904-cell/nochnoi-seans/actions/workflows/bot_24_7.yml/dispatches",
            data=json.dumps({"ref": "main"}).encode("utf-8"),
            headers={
                "Authorization": f"token {GH_TOKEN}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "nochnoi-seans-bot",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        urllib.request.urlopen(dreq, timeout=15)

if __name__ == "__main__":
    main()

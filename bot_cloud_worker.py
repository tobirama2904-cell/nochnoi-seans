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
            with open(STATE_PATH) as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "tma_block": os.environ.get("ADSGRAM_TMA_BLOCK", "62998"),
        "bot_block": os.environ.get("ADSGRAM_BOT_BLOCK", "63002"),
    }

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
    """Automatically injects AdsGram blockId into live index.html on GitHub Pages."""
    if not GH_TOKEN:
        return False
    headers = {
        "Authorization": f"token {GH_TOKEN}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "ns-auto-patcher",
        "Content-Type": "application/json",
    }
    try:
        req = urllib.request.Request(
            "https://api.github.com/repos/tobirama2904-cell/nochnoi-seans/contents/index.html",
            headers=headers,
        )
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
            data=put_body,
            headers=headers,
            method="PUT",
        )
        with urllib.request.urlopen(put_req, timeout=20) as pr:
            return pr.status in (200, 201)
    except Exception as e:
        print("[patch_github_pages_block_id error]", e, flush=True)
        return False


APEX_HUB_URL = "https://tobirama2904-cell.github.io/freedom-pay-hub/"

def handle_apex_order(chat_id, user, param):
    uname = user.get("username")
    uid = user.get("id", chat_id)
    fname = (user.get("first_name") or "Клиент").replace("<", "").replace(">", "")
    user_tag = f"@{uname}" if uname else f'<a href="tg://user?id={uid}">{fname}</a>'

    if param.startswith("pay_"):
        parts = param[4:].split("-")
        svc = parts[0].upper() if len(parts) > 0 else "STRIPE"
        orig_usd = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 20
        retail_usdt = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 28
        profit_usdt = retail_usdt - orig_usd
        profit_tjs = round(profit_usdt * 9.3)

        client_txt = (
            f"<b>APEX PAY · ЗАЯВКА НА ОПЛАТУ ПРИНЯТА</b>\n\n"
            f"· Сервис: <b>{svc} (счёт ${orig_usd})</b>\n"
            f"· Сумма к оплате под ключ: <b>{retail_usdt} USDT</b> (или <b>{round(retail_usdt*9.3)} TJS</b> / экв.)\n"
            f"· Срок проведения с корпоративной карты Visa: <b>3–5 минут</b> после подтверждения.\n\n"
            f"Нажмите кнопку ниже, чтобы отправить платёжную ссылку <code>checkout.stripe.com</code> оператору и получить реквизиты."
        )
        q = urllib.parse.quote(f"Здравствуйте! Заявка из бота: оплата {svc} (${orig_usd}) за {retail_usdt} USDT. Готов скинуть ссылку и оплатить.")
        kb = {"inline_keyboard": [
            [{"text": "Подтвердить заказ у оператора", "url": f"https://t.me/Desss4116?text={q}"}],
            [{"text": "Открыть калькулятор APEX PAY", "web_app": {"url": APEX_HUB_URL}}],
        ]}
        tg("sendMessage", {"chat_id": chat_id, "text": client_txt, "parse_mode": "HTML", "reply_markup": kb})

        owner_txt = (
            f"🔥 <b>НОВЫЙ ЗАКАЗ НА ОПЛАТУ ИИ (СХЕМА №1 · БЕЗ СВОИХ ВЛОЖЕНИЙ)</b>\n\n"
            f"· Клиент: {user_tag} (ID: <code>{uid}</code>)\n"
            f"· Запрос: <b>{svc} (офиц. чек ${orig_usd})</b>\n"
            f"· Получаешь предоплату от клиента: <b>{retail_usdt} USDT</b> (~{round(retail_usdt*9.3)} TJS)\n"
            f"· Себестоимость на твоей Visa Freedom Bank TJ: <b>${orig_usd}</b>\n"
            f"· <b>ТВОЯ ЧИСТАЯ ПРИБЫЛЬ С 0 СВОИХ ДЕНЕГ: +${profit_usdt} (+{profit_tjs} сомони)</b>\n\n"
            f"<i>Инструкция: 1) Сначала прими от клиента {retail_usdt} USDT / сомони. 2) Пополни виртуальную Visa Freedom Bank TJ ровно на ${orig_usd}. 3) Оплати его ссылку Stripe — разница +${profit_usdt} уже твоя!</i>"
        )
        tg("sendMessage", {"chat_id": OWNER_ID, "text": owner_txt, "parse_mode": "HTML"})
        return True

    if param.startswith("str_"):
        parts = param[4:].split("-")
        pkg = parts[0].upper() if len(parts) > 0 else "STARS"
        retail_usdt = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 19
        recv = parts[2] if len(parts) > 2 else "не_указан"
        profit_est = max(2, round(retail_usdt * 0.21, 1))

        client_txt = (
            f"<b>APEX STARS · ЗАЯВКА НА НАЧИСЛЕНИЕ</b>\n\n"
            f"· Пакет: <b>{pkg}</b>\n"
            f"· Получатель: <b>@{recv}</b>\n"
            f"· К оплате: <b>{retail_usdt} USDT</b> (~{round(retail_usdt*9.3)} TJS)\n\n"
            f"Нажмите кнопку ниже для мгновенного получения реквизитов и зачисления через Fragment."
        )
        q = urllib.parse.quote(f"Здравствуйте! Заявка на пакет {pkg} ({retail_usdt} USDT) для @{recv}.")
        kb = {"inline_keyboard": [
            [{"text": "Оплатить и получить Stars / Premium", "url": f"https://t.me/Desss4116?text={q}"}],
            [{"text": "Открыть витрину пакетов", "web_app": {"url": APEX_HUB_URL}}],
        ]}
        tg("sendMessage", {"chat_id": chat_id, "text": client_txt, "parse_mode": "HTML", "reply_markup": kb})

        owner_txt = (
            f"⭐ <b>ЗАКАЗ НА STARS / PREMIUM (СХЕМА №5 · С ПРЕДОПЛАТЫ КЛИЕНТА)</b>\n\n"
            f"· Клиент: {user_tag} (ID: <code>{uid}</code>)\n"
            f"· Пакет: <b>{pkg}</b> на аккаунт <code>@{recv}</code>\n"
            f"· Берёшь предоплату: <b>{retail_usdt} USDT</b>\n"
            f"· <b>ТВОЯ ЧИСТАЯ МАРЖА С СДЕЛКИ: ~+${profit_est} USDT</b> (отправляешь через fragment.com с его же TON/USDT)"
        )
        tg("sendMessage", {"chat_id": OWNER_ID, "text": owner_txt, "parse_mode": "HTML"})
        return True

    if param.startswith("b2b_"):
        parts = param[4:].split("-")
        tariff = parts[0].upper() if len(parts) > 0 else "B2B_PRO"
        usdt = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 350
        prepay = round(usdt / 2)

        client_txt = (
            f"<b>APEX STUDIO · ЗАЯВКА НА РАЗРАБОТКУ TELEGRAM MINI APP</b>\n\n"
            f"· Тариф: <b>{tariff}</b>\n"
            f"· Стоимость под ключ: <b>${usdt}</b> ({round(usdt*9.3)} TJS)\n"
            f"· Старт работ: <b>предоплата 50% (${prepay} / {round(prepay*9.3)} TJS)</b>\n"
            f"· Срок сдачи готового приложения: <b>24 часа</b> (0 TJS в месяц за сервер)\n\n"
            f"Нажмите кнопку ниже, чтобы прислать название вашего проекта и меню/прайс."
        )
        q = urllib.parse.quote(f"Здравствуйте! Хочу заказать Telegram Mini App ({tariff}, ${usdt}, предоплата 50% ${prepay}).")
        kb = {"inline_keyboard": [
            [{"text": "Обсудить запуск с руководителем", "url": f"https://t.me/Desss4116?text={q}"}],
            [{"text": "Посмотреть демо-приложения", "web_app": {"url": APEX_HUB_URL}}],
        ]}
        tg("sendMessage", {"chat_id": chat_id, "text": client_txt, "parse_mode": "HTML", "reply_markup": kb})

        owner_txt = (
            f"🏦 <b>КРУПНЫЙ B2B-ЗАКАЗ НА MINI APP (СХЕМА №2 · 100% ЧИСТАЯ ПРИБЫЛЬ!)</b>\n\n"
            f"· Заказчик: {user_tag} (ID: <code>{uid}</code>)\n"
            f"· Тариф: <b>{tariff} — ${usdt} ({round(usdt*9.3)} сомони)</b>\n"
            f"· <b>БЕРИ ПРЕДОПЛАТУ 50% ПРЯМО СЕЙЧАС: ${prepay} ({round(prepay*9.3)} сомони) на Freedom Bank TJ!</b>\n"
            f"· Себестоимость для тебя: <b>0 сомони</b> (скидываешь его прайс в Arena — я за 15 минут собираю и деплою готовый апп!)"
        )
        tg("sendMessage", {"chat_id": OWNER_ID, "text": owner_txt, "parse_mode": "HTML"})
        return True

    return False

def send_owner_cash_hub(chat_id):
    txt = (
        "💼 <b>ПУЛЬТ БЫСТРЫХ ДЕНЕГ С 0 СОМОНИ (СХЕМЫ 1 + 2 + 3 + 5)</b>\n\n"
        "<b>1. Живая витрина «APEX PAY & STUDIO» (уже в облаке 24/7):</b>\n"
        f"<code>{APEX_HUB_URL}</code>\n"
        "· Вкладка <b>Оплата ИИ</b> — приём заказов на ChatGPT/Claude/Cursor/Stripe с наценкой +38% (сначала берёшь 100% предоплату, из неё платишь картой Freedom Bank TJ).\n"
        "· Вкладка <b>Stars & Prem</b> — продажа Stars и Premium с наценкой +25% без своих вложений.\n"
        "· Вкладка <b>Mini App Бизнесу</b> — 3 живых интерактивных демо (iStore, Доставка, Барбершоп) для продажи кафе и магазинам Худжанда/Душанбе/СНГ за <b>1 900 – 3 200 TJS</b> с предоплатой 50%!\n\n"
        "<b>2. Авто-магазин Stars без своей оборотки (Схема №5):</b>\n"
        "Открой @nnstorestarsbot -> создай партнёрского бота бесплатно и поставь свою наценку +30% (оплаты РФ/СБП и выдачу звёзд берёт на себя их шлюз).\n\n"
        "<b>3. Клиппинг за чужой счёт ($1–$5 за 1 000 просмотров в USDT, 0 вложений):</b>\n"
        "· <code>https://darebay.com/en/tasks</code> (вывод в USDT TON от 10 USDT, 0 подписчиков)\n"
        "· <code>https://contentrewards.com/discover</code> (Таджикистан открыт, тысячи долларов в пулах)"
    )
    kb = {"inline_keyboard": [
        [{"text": "Открыть витрину APEX PAY & STUDIO", "web_app": {"url": APEX_HUB_URL}}],
        [{"text": "Открыть клуб «Ночной Сеанс»", "url": "https://t.me/kod_neiro_post_bot/club"}],
    ]}
    tg("sendMessage", {"chat_id": chat_id, "text": txt, "parse_mode": "HTML", "disable_web_page_preview": True, "reply_markup": kb})


CURATED_PICKS = {
    "thriller": [
        ("Остров проклятых (2010) · Мартин Скорсезе", "Психологический нео-нуар, где вода и огонь в каждом кадре выдают правду задолго до развязки на маяке."),
        ("Пленницы (2013) · Дени Вильнёв", "Холодный лабиринт вины и одержимости с безупречной операторской работой Роджера Дикинса."),
        ("Семь (1995) · Дэвид Финчер", "Эталонный мрачный детектив с хронометражем дождя и финалом, изменившим законы жанра."),
    ],
    "scifi": [
        ("Интерстеллар (2014) · Кристофер Нолан", "На планете Миллер каждые 1,25 секунды метронома на фоне равны суткам, прошедшим на Земле."),
        ("Дюна: Часть вторая (2024) · Дени Вильнёв", "История превращения мессии в императора через визуальный масштаб Арракиса и инфракрасную съёмку Гьеди Прайм."),
        ("Прибытие (2016) · Дени Вильнёв", "Нелинейная лингвистическая фантастика, где структура языка меняет само восприятие времени."),
    ],
    "arena": [
        ("Голодные игры: Рассвет жатвы · Протокол 50-й Арены", "Двойная Квартальная Бойня на 48 трибутов: отравленная флора арены, монтаж Плутарха и раскол Капитолия."),
        ("Баллада о змеях и певчих птицах (2023)", "Хроника 10-х Игр и точка невозврата молодого Кориолана Сноу в Дистрикте 12."),
    ],
}

QUIZ_QUESTIONS = [
    {
        "q": "<b>Вопрос 1 из 3 · Деталь кадра</b>\nЧто на самом деле отсчитывают щелчки саундтрека Циммера на водной планете Миллер в «Интерстелларе»?",
        "opts": [
            ("Уровень радиации Гаргантюа", "quiz_0_0"),
            ("Каждые 1,25 сек = 1 земные сутки", "quiz_0_1"),
            ("Пульс экипажа в скафандрах", "quiz_0_0"),
        ],
        "explain_ok": "Точно! Каждые 1,25 секунды щелчка на фоне означают полные сутки, ушедшие на Земле.",
    },
    {
        "q": "<b>Вопрос 2 из 3 · Канон 50-х Игр</b>\nКому Мейсили Доннер передаёт золотую брошь сойки-пересмешницы перед уходом на Жатву?",
        "opts": [
            ("Хеймитчу Эбернети", "quiz_1_0"),
            ("Астерид (будущей матери Китнисс)", "quiz_1_1"),
            ("Плутарху Хевенсби", "quiz_1_0"),
        ],
        "explain_ok": "Верно! Именно так брошь сойки попадает в семью будущей матери Китнисс Эвердин.",
    },
    {
        "q": "<b>Вопрос 3 из 3 · Код Скорсезе</b>\nВ каких сценах «Острова проклятых» вокруг героя Ди Каприо всегда появляется огонь, спички или сигаретный дым?",
        "opts": [
            ("Когда он погружается в защитную галлюцинацию", "quiz_2_1"),
            ("Только во время допросов персонала", "quiz_2_0"),
            ("Только в воспоминаниях о войне", "quiz_2_0"),
        ],
        "explain_ok": "Безупречно! Огонь маркирует иллюзию Тедди Дэниелса, а вода всегда возвращает жестокую реальность.",
    },
]

SECRET_FACTS = [
    "<b>Скрытая улика · «Рассвет жатвы»</b>\nВ книге Сьюзен Коллинз пропаганда Капитолия полностью перекраивает хронологию 50-й арены: зрителям показывают триумфальную нарезку, вырезая настоящую историю двойника Лу-Лу и бунт трибутов.",
    "<b>Скрытая улика · «Во все тяжкие» [62 Sm]</b>\nВ сериале ровно 62 эпизода. 62-й элемент таблицы Менделеева — Самарий (Sm), изотоп которого в медицине используют для облегчения боли при онкологии лёгких.",
    "<b>Скрытая улика · «Бойцовский клуб»</b>\nДо официального появления Тайлера Дёрдена Дэвид Финчер четырежды вклеивает его фигуру ровно на один плёночный кадр (1/24 секунды) за спиной Рассказчика.",
]

def send_pick_menu(chat_id, msg_id=None):
    txt = "<b>ПОДБОР КАРТИНЫ НА ВЕЧЕР</b>\nВыберите атмосферу сегодняшнего сеанса — куратор выдаст проверенную рекомендацию с разбором скрытой детали:"
    kb = {"inline_keyboard": [
        [{"text": "Психологический триллер с двойным дном", "callback_data": "pick_thriller_0"}],
        [{"text": "Большая научная фантастика", "callback_data": "pick_scifi_0"}],
        [{"text": "Вселенная Панема и 50-х Игр", "callback_data": "pick_arena_0"}],
        [{"text": "Синхронный выбор вдвоём (Mini App)", "url": "https://t.me/kod_neiro_post_bot/club"}],
    ]}
    if msg_id:
        tg("editMessageText", {"chat_id": chat_id, "message_id": msg_id, "text": txt, "parse_mode": "HTML", "reply_markup": kb})
    else:
        tg("sendMessage", {"chat_id": chat_id, "text": txt, "parse_mode": "HTML", "reply_markup": kb})

def send_quiz_step(chat_id, step=0, score=0, msg_id=None, prefix=""):
    if step >= len(QUIZ_QUESTIONS):
        rank = "Хранитель 35mm канона" if score == 3 else ("Насмотренный зритель" if score == 2 else "Гость ночного зала")
        txt = (
            f"{prefix}<b>ТЕСТ ЗАВЕРШЁН · РЕЗУЛЬТАТ: {score} ИЗ 3</b>\n"
            f"Ваш статус: <b>{rank}</b>.\n\n"
            f"Полный слепой тест по стоп-кадрам с выдачей именного сертификата для Stories доступен внутри клуба."
        )
        kb = {"inline_keyboard": [
            [{"text": "Пройти тест заново", "callback_data": "quiz_start"}],
            [{"text": "Подобрать фильм на вечер", "callback_data": "pick_menu"}],
            [{"text": "Открыть Приватный Клуб", "url": "https://t.me/kod_neiro_post_bot/club"}],
        ]}
        if msg_id:
            tg("editMessageText", {"chat_id": chat_id, "message_id": msg_id, "text": txt, "parse_mode": "HTML", "reply_markup": kb})
        else:
            tg("sendMessage", {"chat_id": chat_id, "text": txt, "parse_mode": "HTML", "reply_markup": kb})
        return True

    qobj = QUIZ_QUESTIONS[step]
    txt = (prefix + "\n\n" if prefix else "") + qobj["q"]
    kb = {"inline_keyboard": [
        [{"text": label, "callback_data": f"qans_{step}_{score}_{1 if code.endswith('_1') else 0}"}]
        for (label, code) in qobj["opts"]
    ]}
    if msg_id:
        tg("editMessageText", {"chat_id": chat_id, "message_id": msg_id, "text": txt, "parse_mode": "HTML", "reply_markup": kb})
    else:
        tg("sendMessage", {"chat_id": chat_id, "text": txt, "parse_mode": "HTML", "reply_markup": kb})
    return False

def send_secret_fact(chat_id, idx=0, msg_id=None):
    fact = SECRET_FACTS[idx % len(SECRET_FACTS)]
    next_idx = (idx + 1) % len(SECRET_FACTS)
    kb = {"inline_keyboard": [
        [{"text": "Следующая скрытая улика", "callback_data": f"fact_{next_idx}"}],
        [{"text": "Открыть все засекреченные досье", "url": "https://t.me/kod_neiro_post_bot/club?startapp=vault"}],
    ]}
    if msg_id:
        tg("editMessageText", {"chat_id": chat_id, "message_id": msg_id, "text": fact, "parse_mode": "HTML", "reply_markup": kb})
    else:
        tg("sendMessage", {"chat_id": chat_id, "text": fact, "parse_mode": "HTML", "reply_markup": kb})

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
            [
                {"text": "Подобрать фильм в чате", "callback_data": "pick_menu"},
                {"text": "Кино-тест (3 вопроса)", "callback_data": "quiz_start"},
            ],
            [
                {"text": "Скрытая улика кадра", "callback_data": "fact_0"},
                {"text": "Канал «Ночной Сеанс»", "url": "https://t.me/nochnoiseans"},
            ],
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
        res = tg("getUpdates", {"offset": offset, "timeout": 25, "allowed_updates": ["message", "callback_query", "pre_checkout_query"]}, timeout=35)
        for upd in res.get("result", []):
            offset = upd["update_id"] + 1
            if "callback_query" in upd:
                cq = upd["callback_query"]
                cq_id = cq["id"]
                cmsg = cq.get("message") or {}
                c_chat = (cmsg.get("chat") or {}).get("id")
                c_mid = cmsg.get("message_id")
                c_uid = (cq.get("from") or {}).get("id", c_chat)
                data = cq.get("data") or ""
                tg("answerCallbackQuery", {"callback_query_id": cq_id})
                if not c_chat:
                    continue
                if data == "pick_menu":
                    send_pick_menu(c_chat)
                elif data.startswith("pick_"):
                    _, genre, s_idx = data.split("_")
                    arr = CURATED_PICKS.get(genre, CURATED_PICKS["thriller"])
                    idx = int(s_idx) % len(arr)
                    title, desc = arr[idx]
                    nxt = (idx + 1) % len(arr)
                    kb = {"inline_keyboard": [
                        [{"text": "Следующая картина в этом жанре", "callback_data": f"pick_{genre}_{nxt}"}],
                        [{"text": "Сменить атмосферу", "callback_data": "pick_menu"}],
                        [{"text": "Выбрать вдвоём в Mini App", "url": "https://t.me/kod_neiro_post_bot/club"}],
                    ]}
                    tg("editMessageText", {
                        "chat_id": c_chat,
                        "message_id": c_mid,
                        "text": f"<b>РЕКОМЕНДАЦИЯ КУРАТОРА</b>\n\n<b>{title}</b>\n{desc}",
                        "parse_mode": "HTML",
                        "reply_markup": kb,
                    })
                elif data == "quiz_start":
                    send_quiz_step(c_chat, 0, 0)
                elif data.startswith("qans_"):
                    _, stp, scr, ok = data.split("_")
                    stp_i, scr_i, ok_i = int(stp), int(scr), int(ok)
                    new_scr = scr_i + ok_i
                    note = "✅ " + QUIZ_QUESTIONS[stp_i]["explain_ok"] if ok_i else "❌ Не совсем! " + QUIZ_QUESTIONS[stp_i]["explain_ok"]
                    done = send_quiz_step(c_chat, stp_i + 1, new_scr, c_mid, note + "\n\n")
                    if done:
                        blocks = load_blocks()
                        if blocks.get("bot_block"):
                            send_adsgram_bot_ad(c_chat, c_uid, blocks["bot_block"])
                elif data.startswith("fact_"):
                    idx = int(data.split("_")[1])
                    send_secret_fact(c_chat, idx)
                    if idx == 1:
                        blocks = load_blocks()
                        if blocks.get("bot_block"):
                            send_adsgram_bot_ad(c_chat, c_uid, blocks["bot_block"])
                continue

            if "pre_checkout_query" in upd:
                tg("answerPreCheckoutQuery", {"pre_checkout_query_id": upd["pre_checkout_query"]["id"], "ok": True})
                continue

            msg = upd.get("message") or {}
            chat_id = (msg.get("chat") or {}).get("id")
            user = msg.get("from") or {}
            uid = user.get("id", chat_id)
            if not chat_id:
                continue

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

            wad = msg.get("web_app_data")
            if wad:
                tg("sendMessage", {
                    "chat_id": OWNER_ID,
                    "text": f"🏛 <b>НОВАЯ B2B-ЗАЯВКА СИНДИКАТА</b>\nОт: @{user.get('username','id')} (<code>{uid}</code>)\nДанные: <code>{wad.get('data','')}</code>",
                    "parse_mode": "HTML",
                })
                continue

            text = (msg.get("text") or "").strip()

            if uid == OWNER_ID and re.match(r"^(int-\d+|task-\d+|bot-\d+|\d{3,8})$", text, re.I):
                blocks = load_blocks()
                if text.lower().startswith("bot-"):
                    blocks["bot_block"] = text
                    save_blocks(blocks)
                    tg("sendMessage", {"chat_id": chat_id, "text": f"✅ Рекламный блок бота <code>{text}</code> активирован! Нативные показы AdsGram за USDT включены.", "parse_mode": "HTML"})
                else:
                    blocks["tma_block"] = text
                    save_blocks(blocks)
                    ok_gh = patch_github_pages_block_id(text)
                    tg("sendMessage", {"chat_id": chat_id, "text": f"✅ Блок Mini App <code>{text}</code> автоматически прописан в GitHub Pages (статус: {ok_gh})! Показы за USDT запущены.", "parse_mode": "HTML"})
                continue

            if uid == OWNER_ID and text.lower().startswith("/cash"):
                send_owner_cash_hub(chat_id)
                continue

            if text.startswith("/pick"):
                send_pick_menu(chat_id)
                continue
            if text.startswith("/quiz"):
                send_quiz_step(chat_id, 0, 0)
                continue
            if text.startswith("/fact"):
                send_secret_fact(chat_id, int(time.time()) % 3)
                blocks = load_blocks()
                if blocks.get("bot_block"):
                    send_adsgram_bot_ad(chat_id, uid, blocks["bot_block"])
                continue

            if text.startswith("/start"):
                parts = text.split(maxsplit=1)
                param = parts[1] if len(parts) > 1 else ""
                if handle_apex_order(chat_id, user, param):
                    continue
                send_welcome(chat_id, param)
                blocks = load_blocks()
                if blocks.get("bot_block"):
                    send_adsgram_bot_ad(chat_id, uid, blocks["bot_block"])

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

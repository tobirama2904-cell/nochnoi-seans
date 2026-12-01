#!/usr/bin/env python3
"""
Automated twice-daily 4K Editorial Publisher for @nochnoiseans Telegram Channel.
Drives continuous engagement & Telegram Stars conversions inside @kod_neiro_post_bot.
"""
import datetime
import json
import mimetypes
import os
import urllib.request
import uuid
from pathlib import Path

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"].strip()
CHANNEL = "@nochnoiseans"
BOT_USER = "kod_neiro_post_bot"
BASE = Path(__file__).resolve().parent / "posters"

POSTS = [
    {
        "img": "shutter.jpg",
        "caption": (
            "<b>УЛИКА ПЕРВОГО КАДРА · ОСТРОВ ПРОКЛЯТЫХ</b>\n\n"
            "При повторном просмотре фильма Скорсезе обратите внимание на руки «опытного федерального маршала» Чака Оула на пристани: он почти десять секунд не может отстегнуть собственную кобуру.\n\n"
            "Настоящий врач-психиатр никогда не носил табельного оружия — постановка начинается с первой секунды.\n\n"
            "Полное интерактивное досье по семи скрытым уликам Эшклиффа открыто в архиве клуба."
        ),
        "btn": "Открыть Архив Эшклифф",
        "url": f"https://t.me/{BOT_USER}/club?startapp=vault"
    },
    {
        "img": "interstellar.jpg",
        "caption": (
            "<b>ЦЕНА ОДНОГО ЧАСА · ГАРГАНТЮА</b>\n\n"
            "В сцене на водной планете Миллер фоновый метроном Ханса Циммера отбивает удар каждые 1,25 секунды. Каждый такой щелчок равен целому прошедшему дню на Земле.\n\n"
            "Подберите идеальный фильм на сегодняшний вечер вдвоём без долгих споров внутри закрытого клуба."
        ),
        "btn": "Синхронизировать парный сеанс",
        "url": f"https://t.me/{BOT_USER}/club"
    },
    {
        "img": "dune3.jpg",
        "caption": (
            "<b>ЗАГОВОР ЛИЦЕДЕЛОВ · ДЮНА: ЧАСТЬ ТРЕТЬЯ</b>\n\n"
            "Двенадцать лет священного джихада превратили Пола Атрейдеса в заложника собственного пророчества. Орден Бене Гессерит и Тлейлаксу готовят удар не армией, а памятью о погибшем друге.\n\n"
            "Засекреченное досье №019 по финалу трилогии Дени Вильнёва доступно резидентам клуба."
        ),
        "btn": "Открыть Досье №019",
        "url": f"https://t.me/{BOT_USER}/club?startapp=vault"
    },
    {
        "img": "fight_club.jpg",
        "caption": (
            "<b>ЧЕТЫРЕ КАДРА ПО 1/24 СЕКУНДЫ</b>\n\n"
            "Задолго до встречи в самолёте Дэвид Финчер четырежды вклеил фигуру Тайлера Дёрдена в кадр: у копировального аппарата, в коридоре клиники, на собрании и на ночной улице.\n\n"
            "Проверьте, насколько точно вы считываете культовое кино по одному немому кадру за 6 секунд."
        ),
        "btn": "Проверить свой Кино-Индекс",
        "url": f"https://t.me/{BOT_USER}/club"
    },
    {
        "img": "doomsday.jpg",
        "caption": (
            "<b>ПРОТОКОЛ ЛАТВЕРИИ · СУДНЫЙ ДЕНЬ</b>\n\n"
            "Почему Виктор фон Дум снимает маску именно перед Питером Паркером? Главное оружие Дума — лицо человека, против которого рука Мстителей не поднимется в решающую секунду.\n\n"
            "Разбор протокола №026 уже загружен в закрытый сейф клуба."
        ),
        "btn": "Войти в закрытый сейф",
        "url": f"https://t.me/{BOT_USER}/club?startapp=vault"
    },
    {
        "img": "inception.jpg",
        "caption": (
            "<b>НАСТОЯЩИЙ ТОТЕМ КОББА</b>\n\n"
            "Волчок принадлежал Мол, а не самому Доминику. Настоящий маркер реальности в «Начале» — обручальное кольцо на левой руке ДиКаприо: оно появляется исключительно внутри слоёв сна.\n\n"
            "Проверьте совместимость вашего кино-вкуса в паре и откройте закрытый ночной сет-лист."
        ),
        "btn": "Открыть психо-профиль пары",
        "url": f"https://t.me/{BOT_USER}/club"
    },
]

def publish():
    now = datetime.datetime.now(datetime.timezone.utc)
    slot = 0 if now.hour < 13 else 1
    idx = (now.toordinal() * 2 + slot) % len(POSTS)
    item = POSTS[idx]
    img_path = BASE / item["img"]

    boundary = "----NSAuto" + uuid.uuid4().hex
    parts = []
    def field(k, v):
        parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode())
    field("chat_id", CHANNEL)
    field("caption", item["caption"])
    field("parse_mode", "HTML")
    field("reply_markup", json.dumps({"inline_keyboard": [[{"text": item["btn"], "url": item["url"]}]]}, ensure_ascii=False))

    mime = mimetypes.guess_type(str(img_path))[0] or "image/jpeg"
    parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"photo\"; filename=\"{img_path.name}\"\r\nContent-Type: {mime}\r\n\r\n".encode())
    parts.append(img_path.read_bytes() + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())

    req = urllib.request.Request(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto",
        data=b"".join(parts),
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}
    )
    with urllib.request.urlopen(req, timeout=40) as r:
        print("AUTOPOST_OK:", r.read().decode("utf-8")[:250])

if __name__ == "__main__":
    publish()

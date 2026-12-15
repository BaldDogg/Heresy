from functools import lru_cache
from settings import (
    CYAN,
    GOLD,
    INK,
    RED,
    RES,
    ROOT,
    WHITE,
    clamp,
    diamond,
    line,
    middle,
    pg,
    poly,
    surf,
)
from emperor import WARN

from background import mix


@lru_cache(None)
def font(size):
    return pg.font.Font(str(ROOT / "assets/font.ttf"), size)


@lru_cache(384)
def lettering(st, size, color):
    return font(size).render(st, True, color)


def text(s, st, x, y, size=22, c=WHITE, align="center", shadow=True):
    img = lettering(st, size, c)
    box = img.get_rect()
    setattr(
        box,
        {"center": "center", "left": "midleft", "right": "midright"}[align],
        (round(x), round(y)),
    )
    if shadow:
        s.blit(lettering(st, size, INK), box.move(2, 3))
    s.blit(img, box)


def frame(s, x, y, w, h, body=INK, edge="#a35b52", bevel=10):
    for i, c in [(0, INK), (2, edge), (4, body)]:
        a, b, u, v = x + i, y + i, x + w - i, y + h - i
        z = bevel
        poly(
            s,
            c,
            (a + z, b),
            (u - z, b),
            (u, b + z),
            (u, v - z),
            (u - z, v),
            (a + z, v),
            (a, v - z),
            (a, b + z),
        )


def shade(s, v=140):
    f = surf(*RES)
    f.fill((14, 5, 31, v))
    s.blit(f, (0, 0))


@lru_cache(None)
def logo():
    abc = {
        "З": [30, 3, 3, 14, 3, 3, 30],
        "У": [17, 17, 17, 15, 1, 3, 30],
        "Б": [31, 16, 16, 30, 17, 17, 30],
        "Ы": [17, 17, 17, 29, 21, 21, 29],
        "П": [31, 17, 17, 17, 17, 17, 17],
        "Е": [31, 16, 16, 30, 16, 16, 31],
        "С": [15, 16, 16, 16, 16, 16, 15],
        "К": [17, 18, 20, 24, 20, 18, 17],
        "А": [14, 17, 17, 31, 17, 17, 17],
    }
    pixels = []
    ox = 0
    for ch in "ЗУБЫ ПЕСКА":
        if ch == " ":
            ox += 3
            continue
        for y, bits in enumerate(abc[ch]):
            for x in range(5):
                if bits & (16 >> x):
                    pixels.append(((ox + x) * 13, 15 * y))
        ox += 6
    s = surf((ox - 1) * 13 + 26, 140)
    for pad, dy, color in [(8, 10, INK), (6, 6, "#8e293a"), (5, 0, INK), (0, 0, None)]:
        for x, y in pixels:
            pg.draw.rect(
                s,
                color or mix("#fff7cf", "#ffad3b", y / 90),
                (x + 13 - pad, y + 10 - pad + dy, 13 + 2 * pad, 15 + 2 * pad),
            )
    for x, y in pixels:
        if (x, y - 15) not in pixels:
            line(s, "#fffada", (x + 13, y + 11), (x + 25, y + 11), 3)
    return s


MENU = {
    "menu": ["Начать игру", "Управление", "Настройки звука", "Выход"],
    "pause": ["Продолжить", "Управление", "Настройки звука", "В главное меню"],
    "help": ["Назад"],
    "audio": ["Музыка", "Эффекты", "Назад"],
}


def buttons(page):
    if page == "setup":
        return [pg.Rect(206 + 448 * (i % 2), 155 + 194 * (i // 2), 420, 116 if i < 2 else 66) for i in range(4)] + [
            pg.Rect(209, 535, 284, 62),
            pg.Rect(507, 535, 361, 62),
            pg.Rect(883, 535, 187, 62),
        ]
    return [
        pg.Rect(
            457,
            {"menu": 347, "pause": 255, "help": 558, "audio": 265}[page] + i * (100 if page == "audio" else 68),
            366,
            57,
        )
        for i in range(len(MENU[page]))
    ]


def ornament(s, x, y, w, c):
    for k in (-1, 1):
        a = x + w * k
        line(s, INK, (a, y + 2), (a + k * 76, y + 2), 3)
        line(s, c, (a, y), (a + k * 76, y), 2)
        diamond(s, c, a + 86 * k, y, 6)
        diamond(s, c, a + 102 * k, y, 3)


def menu(s, page, selected, audio):
    if page == "menu":
        middle(s, logo(), 640, 85)
        ornament(s, 640, 172, 319, GOLD)
        frame(s, 325, 149, 630, 46, INK, "#ed8047", 14)
        text(s, "ШАЙ-ХУЛУД   ПРОТИВ   ИМПЕРАТОРА ЧЕЛОВЕЧЕСТВА", 640, 171, 22, WHITE)
        text(s, "ПЛАНЕТА  СОЛЬ-9", 640, 663, 17, "#ffc391")
        ornament(s, 640, 663, 108, "#bc675a")
    else:
        shade(s, 164)
        frame(s, 175, 71, 930, 575, "#241634", "#f3994b", 24)
        title = {"pause": "ПАУЗА", "help": "УПРАВЛЕНИЕ", "audio": "НАСТРОЙКИ ЗВУКА"}[page]
        text(s, title, 640, 133, 40, GOLD)
        ornament(s, 640, 134, font(40).size(title)[0] // 2 + 32, GOLD)
    if page == "help":
        for j, (a, b, c, d) in enumerate(
            [
                ("ИГРОК 1", "ИГРОК 2", "ШАЙ-ХУЛУД", "ИМПЕРАТОР"),
                ("A / D", "← / →", "Движение", "Движение"),
                ("W / S", "↑ / ↓", "Всплыть / нырнуть", "Взлететь / сесть"),
                ("F / ЛКМ", "J", "Укус", "Меч"),
                ("Пробел", "K", "Бросок", "Волна"),
                ("E", "L", "Буря", "Луч"),
                ("Q", "U", "—", "Щит"),
                ("C", "I", "—", "Гнев"),
            ]
        ):
            for i, st in enumerate((a, b, c, d)):
                text(
                    s,
                    st,
                    (300, 472, 692, 949)[i],
                    190 + j * 36,
                    19,
                    GOLD if not j else CYAN if i < 2 else WHITE,
                )
        line(s, "#784059", (222, 463), (1058, 463), 2)
        text(s, "Гнев достаёт под землёй. Уходи из красной зоны!", 640, 490, 20, GOLD)
        text(
            s,
            "Аптечка foodhub лечит до 15% здоровья.   Esc — пауза.   R — реванш.",
            640,
            523,
            19,
        )
    if page == "audio":
        text(
            s,
            ("Стрелки влево и вправо или щелчок по шкале" if audio.enabled else "Аудиоустройство недоступно"),
            640,
            205,
            20,
        )
    for i, b in enumerate(buttons(page)):
        sel = i == selected
        if page == "audio" and i < 2:
            text(
                s,
                MENU[page][i],
                b.x - 30,
                b.centery,
                25,
                GOLD if sel else WHITE,
                "right",
            )
            frame(s, b.x, b.y + 11, b.w, 36, INK, GOLD if sel else "#966073")
            pg.draw.rect(
                s,
                GOLD if sel else CYAN,
                (b.x + 10, b.y + 21, round((b.w - 20) * audio.volumes[i]), 16),
            )
            text(
                s,
                str(round(audio.volumes[i] * 100)) + "%",
                b.right + 30,
                b.centery,
                24,
                WHITE,
                "left",
            )
            continue
        frame(s, *b, "#ffb23f" if sel else "#271530", WHITE if sel else "#d6754c")
        if sel:
            line(s, "#ffe67f", (b.left + 14, b.top + 6), (b.right - 14, b.top + 6), 3)
            for d in (-1, 1):
                x = b.centerx + 150 * d
                poly(
                    s,
                    "#8c3430",
                    (x + 5 * d, b.centery - 8),
                    (x + 5 * d, b.centery + 8),
                    (x - 5 * d, b.centery),
                )
        text(
            s,
            MENU[page][i],
            b.centerx,
            b.centery,
            25,
            INK if sel else WHITE,
            shadow=not sel,
        )


def gauge(s, x, y, w, h, k, c):
    frame(s, x, y, w, h, "#32162a", "#ab6256", 5)
    width = int((w - 14) * clamp(k, 0, 1))
    if width:
        pg.draw.rect(s, c, (x + 7, y + 6, width, h - 12))
        line(s, mix(c, WHITE, 0.6), (x + 7, y + 7), (x + 6 + width, y + 7), 3)
        line(s, mix(c, INK, 0.4), (x + 7, y + h - 8), (x + 6 + width, y + h - 8), 2)


@lru_cache(None)
def icon(i):
    s = surf(24, 24)
    if i == 0:
        for j in range(3):
            x = 3 + j * 7
            poly(s, WHITE, (x - 2, 3), (x + 4, 3), (x + 1, 13))
            poly(s, GOLD, (x, 20), (x + 6, 20), (x + 3, 13))
    if i == 1:
        poly(s, GOLD, (1, 12), (12, 1), (23, 12), (12, 8))
        poly(s, WHITE, (6, 19), (12, 9), (18, 19), (12, 16))
        line(s, GOLD, (2, 22), (22, 22))
    if i == 2:
        for j in range(5):
            pg.draw.arc(s, CYAN, (j * 2, 2 + j * 4, 24 - j * 4, 6), 0.2, 4.7, 2)
    if i == 3:
        for j in range(2):
            line(s, CYAN, (4, j * 7 + 2), (12, j * 7 + 8), 3)
            line(s, CYAN, (12, j * 7 + 8), (20, j * 7 + 2), 3)
        for j in range(3):
            line(s, GOLD, (j * 2, 18 + j * 2), (23 - j * 2, 18 + j * 2))
    return pg.transform.scale_by(s, 2)


def hud(s, f):
    p, b = f.p, f.b
    for i, (name, hp, total, c) in enumerate([("ШАЙ-ХУЛУД", p.hp, 500, RED), ("ИМПЕРАТОР ЧЕЛОВЕЧЕСТВА", b.hp, 1000, GOLD)]):
        x = 30 if not i else 780
        first = (f.first == "worm") == (i == 0)
        owner = "1" if first else "2" if f.duel else "ИИ"
        frame(s, x, 14, 44, 35, INK, CYAN if first else GOLD, 5)
        text(s, owner, x + 22, 31, 17, CYAN if first else GOLD)
        text(s, name, x + 53, 32, 21 if not i else 18, WHITE, "left")
        text(s, f"{hp} / {total}", x + 470, 33, 18, c, "right")
        gauge(s, x, 54, 470, 30, hp / total, c)
    if f.h:
        h = f.h
        frame(s, 513, 10, 254, 78, INK, "#ed66ff")
        text(s, "ХОРУС", 533, 32, 19, "#ffb3eb", "left")
        text(s, f"{h.hp} / 600" if h.hp else "ВЫБЫЛ", 747, 32, 17, WHITE, "right")
        gauge(s, 521, 50, 238, 28, h.hp / 600, "#e765e6")
        text(s, f"{int(f.t)//60:02}:{int(f.t)%60:02}", 640, 104, 17)
        if f.out_timer:
            text(s, f.out, 640, 138, 20, GOLD)
        else:
            if h.hp and h.state == "warn":
                msg = {
                    "claw": "КОГТИ",
                    "rift": "РАЗЛОМ",
                    "slam": "ОБВАЛ • УЙДИ В СТОРОНУ",
                }[h.active]
                frame(s, 22, 93, 386, 43, INK, "#ed66ff")
                text(s, msg, 215, 114, 17, "#ffb3eb")
            if b.hp and b.state in ("warn", "rest", "shield"):
                msg = WARN[b.active] if b.state == "warn" else "ЩИТ" if b.state == "shield" else "ИСТОЩЕНИЕ"
                frame(s, 837, 93, 423, 43, INK, GOLD)
                text(s, msg, 1048, 114, 17, GOLD)
        for x, y, msg, c, _ in f.fx.labels:
            text(s, msg, 2 * x, 2 * y, 21, c)
        if not f.duel and not f.roster[f.first].hp:
            text(s, "ВЫ ВЫБЫЛИ   •   Бой продолжается", 640, 651, 24)
            text(s, "Esc   —   пауза и выход в меню", 640, 686, 17, GOLD)
        else:
            controls(s, f)
        return
    frame(s, 533, 18, 214, 65, INK, GOLD)
    text(s, "ФАЗА  " + ("I", "II", "III")[b.phase - 1], 640, 38, 21, GOLD)
    text(s, f"{int(f.t)//60:02}:{int(f.t)%60:02}", 640, 63, 18)
    if b.state in ("warn", "rest", "shield"):
        msg = WARN[b.active] if b.state == "warn" else "ЩИТ" if b.state == "shield" else "ИМПЕРАТОР ИСТОЩЁН"
        w = font(19).size(msg)[0] + 48
        frame(s, 640 - w // 2, 97, w, 40, INK, RED if b.state == "warn" else CYAN)
        text(s, msg, 640, 116, 19, "#ff9679" if b.state == "warn" else CYAN)
    elif f.speech:
        text(s, f.speech, 640, 112, 23, WHITE)
    if p.last >= 30:
        text(s, "БЕЗ УРОНА   " + str(int(p.last)) + " / 60", 640, 158, 17, CYAN)
    for x, y, msg, c, _ in f.fx.labels:
        text(s, msg, x * 2, y * 2, 23, c)
    if f.duel or f.first == "emperor":
        controls(s, f)
        return
    # A continuous footer keeps the hotkeys away from the sand.
    text(s, "ВЫНОСЛИВОСТЬ", 33, 639, 19, CYAN, "left")
    text(s, str(int(p.stamina)) + " / 100", 333, 639, 18, WHITE, "right")
    gauge(s, 30, 660, 310, 25, p.stamina / 100, CYAN)
    for i, (key, title, ability) in enumerate(
        [
            ("F / ЛКМ", "Укус", "bite"),
            ("Пробел", "Бросок", "jump"),
            ("E", "Буря", "storm"),
            ("S / W", "Нырок", "dig"),
        ]
    ):
        x = 385 + i * 218
        cool = p.cool.get(ability, 0)
        frame(s, x, 618, 69, 69, INK, "#90525a" if cool else GOLD, 9)
        middle(s, icon(i), x + 34, 652)
        text(s, key, x + 84, 637, 19, GOLD, "left")
        title = f"{cool:.1f} с".replace(".", ",") if cool else title
        if i == 3 and p.buried:
            title = "Всплыть"
        text(s, title, x + 84, 667, 22, WHITE, "left")


def setup(s, g):
    from animations import head, monarch

    shade(s, 156)
    frame(s, 156, 40, 968, 632, "#241634", "#f3994b", 25)
    text(s, "ВЫБОР БОЙЦА", 640, 84, 38, GOLD)
    ornament(s, 640, 84, 189, GOLD)
    text(s, "ИГРОК 1", 640, 129, 20, CYAN)
    text(s, "СОПЕРНИК", 640, 316, 20, CYAN)
    rects = buttons("setup")
    for i, rect in enumerate(rects):
        active = i in (int(g.first == "emperor"), 2 + int(g.duel))
        focus = g.sel == i
        hot = focus and i >= 4
        frame(
            s,
            *rect,
            "#ffb23f" if hot else "#164451" if active else "#301b39",
            WHITE if focus else CYAN if active else "#885069",
        )
        if focus:
            diamond(s, GOLD, rect.x + 17, rect.centery, 5, 8)
        if i < 2:
            preview = head(2, False) if i == 0 else monarch(g.time, "menu")
            preview = preview.subsurface((0, 0, 110, 110) if i == 0 else (64, 38, 108, 105))
            middle(s, pg.transform.scale(preview, (100, 96)), rect.x + 80, rect.centery)
            text(
                s,
                ("Шай-Хулуд", "Император Человечества")[i],
                rect.x + 139,
                rect.centery - 16,
                19 if i else 24,
                CYAN if active else WHITE,
                "left",
            )
            text(
                s,
                ("500 здоровья", "1000 здоровья")[i],
                rect.x + 139,
                rect.centery + 20,
                18,
                WHITE,
                "left",
            )
        else:
            title = ["Компьютер", "Игрок 2", "В бой", "Сразу с Хорусом", "Назад"][i - 2]
            text(
                s,
                title,
                rect.centerx,
                rect.centery,
                24,
                INK if hot else CYAN if active else WHITE,
                shadow=not hot,
            )
    other = "Император" if g.first == "worm" else "Шай-Хулуд"
    text(
        s,
        ("Игрок 2" if g.duel else "Компьютер") + " играет за " + ("Императора" if other == "Император" else "Шай-Хулуда"),
        640,
        455,
        23,
    )
    text(
        s,
        "Игрок 1   •   WASD, F, Пробел, E, Q, C" + ("       Игрок 2   •   Стрелки, J, K, L, U, I" if g.duel else ""),
        640,
        494,
        19,
        GOLD,
    )
    text(s, "Стрелки и Enter или щелчок мышью", 640, 631, 18, "#e1ac97")


def controls(s, f):
    """Both players get a stable position in the HUD, regardless of character."""
    for side in range(2 if f.duel else 1):
        worm = (f.first == "worm") == (side == 0)
        who = f.p if worm else f.b
        x = 24 + side * 636
        w = 594 if f.duel else 1232
        tint = CYAN if not side else GOLD
        text(
            s,
            ("1   " if not side else "2   ") + ("ШАЙ-ХУЛУД" if worm else "ИМПЕРАТОР"),
            x,
            609,
            17,
            tint,
            "left",
        )
        if not who.hp:
            text(s, "ВЫБЫЛ ИЗ БОЯ", x + w // 2, 662, 20, RED)
            continue
        keys = ["F", "Пробел", "E", "Q", "C"] if not side else ["J", "K", "L", "U", "I"]
        updown = "W / S" if not side else "↑ / ↓"
        if worm:
            gauge(s, x + 180, 599, w - 190, 20, f.p.stamina / 100, CYAN)
            steps = [
                ("bite", "Укус"),
                ("jump", "Бросок"),
                ("storm", "Буря"),
                ("dive", "Всплыть" if f.p.buried else "Нырок"),
            ]
            keys[3] = updown
        else:
            steps = [
                ("slash", "Меч"),
                ("wave", "Волна"),
                ("beam", "Луч"),
                ("shield", "Щит"),
                ("wrath", "Гнев"),
            ]
            cooldown = who.cool["lift"]
            state = "Полёт" if who.flight else "Взлёт"
            if not who.flight and cooldown > 0.05:
                state += f"  {cooldown:.1f} с".replace(".", ",")
            text(
                s,
                updown + "   " + state + " / посадка",
                x + w - 6,
                609,
                17,
                tint,
                "right",
            )
        for i, (tag, label) in enumerate(steps):
            wid = w // len(steps)
            left = x + i * wid
            cd = who.cool.get(tag, 0)
            frame(s, left, 628, wid - 6, 71, INK, "#744451" if cd > 0.05 else tint, 7)
            text(
                s,
                keys[i] + "  " + label if not f.duel or cd > 0.05 else keys[i],
                left + wid // 2 - 3,
                647,
                15 if f.duel and cd > 0.05 else 18,
                tint,
            )
            info = f"{cd:.1f} с".replace(".", ",") if cd > 0.05 else label if f.duel else "Готово"
            text(
                s,
                info,
                left + wid // 2 - 3,
                676,
                18,
                WHITE if cd <= 0.05 else "#eea58c",
            )


def ending(s, f):
    from cinema import NAMES, COLORS, MOVES

    shade(s, 137)
    frame(s, 123, 141, 1034, 440, "#21152f", COLORS[f.winner], 22)
    if f.winner == "horus":
        a = "ПОБЕДА ХОРУСА"
    elif f.duel:
        a = "ПОБЕДА ИГРОКА " + ("1" if f.winner == f.first else "2")
    else:
        a = "ПОБЕДА" if f.winner == f.first else "ПОРАЖЕНИЕ"
    text(s, a, 640, 224, 53, COLORS[f.winner])
    text(s, NAMES[f.winner] + "   •   " + MOVES[f.winner], 640, 310, 25)
    line(s, "#925360", (254, 353), (1026, 353), 2)
    phrase = {
        "worm": "Червь остался сытым.",
        "emperor": "Планета присоединена к Империуму.",
        "horus": "Отец отвлёкся. Галактика раскололась.",
    }[f.winner]
    text(s, phrase, 640, 405, 28)
    text(s, "R   —   реванш          Esc   —   главное меню", 640, 509, 22, CYAN)

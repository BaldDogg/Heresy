"""Playable champions. Each move has its own recovery, warning and hit zone."""

from math import sin, cos, pi
from settings import G, STEP, WHITE, GOLD, clamp, pg, line, dot, diamond, poly
from regalia import champion

BASE = ("worm", "emperor", "horus")
# Display name, legion, fighting style, base health, colour, finisher
PROFILES = {
    "curze": ("Кёрз", "VIII · Повелители Ночи", "Засада", 675, "#79cbff", "ПРИГОВОР НОЧИ"),
    "lorgar": ("Лоргар", "XVII · Несущие Слово", "Псайкер", 810, "#ff9971", "ПОСЛЕДНИЙ СТИХ"),
    "lion": ("Лев", "I · Тёмные Ангелы", "Дуэлянт", 770, "#73e8b2", "РЫЦАРСКИЙ СУД"),
    "sanguinius": ("Сангвиний", "IX · Кровавые Ангелы", "Полёт", 685, "#ffe096", "АЛЫЕ КРЫЛЬЯ"),
    "ferrus": ("Феррус Манус", "X · Железные Руки", "Тяжеловес", 905, "#d0e7f6", "ЖЕЛЕЗНАЯ ХВАТКА"),
    "fulgrim": ("Фулгрим", "III · Дети Императора", "Фехтование", 700, "#e2a8ff", "СОВЕРШЕНСТВО"),
    "russ": ("Леман Русс", "VI · Космические Волки", "Преследование", 766, "#8cdcff", "ВОЙ ФЕНРИСА"),
    "magnus": ("Магнус", "XV · Тысяча Сынов", "Псайкер", 705, "#ff7097", "ОКО ЦИКЛОПА"),
    "dorn": ("Рогал Дорн", "VII · Имперские Кулаки", "Защита", 894, "#ffcf60", "ПОСЛЕДНИЙ РЕДУТ"),
    "perturabo": ("Пертурабо", "IV · Железные Воины", "Осада", 875, "#f7b976", "ЖЕЛЕЗНАЯ КЛЕТКА"),
    "khan": ("Джагатай", "V · Белые Шрамы", "Скорость", 664, "#fff1da", "БЕЛЫЙ ШКВАЛ"),
    "mortarion": ("Мортарион", "XIV · Гвардия Смерти", "Истощение", 851, "#bef272", "СЕМЬ КОЛОКОЛОВ"),
    "vulkan": ("Вулкан", "XVIII · Саламандры", "Возрождение", 767, "#6aefa4", "ГОРНИЛО НОКТЮРНА"),
    "corax": ("Коракс", "XIX · Гвардия Ворона", "Налёт", 670, "#afc9f9", "ТЕНЬ ВОРОНА"),
    "angron": ("Ангрон", "XII · Пожиратели Миров", "Ярость", 813, "#ff785f", "ГВОЗДИ МЯСНИКА"),
    "guilliman": ("Жиллиман", "XIII · Ультрамарины", "Тактика", 802, "#77b6ff", "ГНЕВ УЛЬТРАМАРА"),
    "alpharius": ("Альфарий", "XX · Альфа-Легион", "Обман", 701, "#67efdc", "ВТОРАЯ ГОЛОВА"),
    "leto": ("Лето II", "Бог-Император Дюны", "Предвидение", 855, "#70e1ff", "ЗОЛОТОЙ ПУТЬ"),
}
SPEED = {
    "curze": 204,
    "lorgar": 144,
    "lion": 175,
    "sanguinius": 204,
    "ferrus": 126,
    "fulgrim": 199,
    "russ": 188,
    "magnus": 155,
    "dorn": 131,
    "perturabo": 125,
    "khan": 233,
    "mortarion": 122,
    "vulkan": 137,
    "corax": 214,
    "angron": 179,
    "guilliman": 165,
    "alpharius": 194,
    "leto": 142,
}
SIDES = BASE + tuple(PROFILES)
TITLES = dict(zip(BASE, ("Шай-Хулуд", "Император", "Хорус")))
TITLES.update({k: v[0] for k, v in PROFILES.items()})
HP = dict(zip(BASE, (500, 1000, 760)))
HP.update({k: v[3] for k, v in PROFILES.items()})
BIND = ("basic", "special", "skill", "guard", "ultimate")
# Title, cooldown, cast time, damage, radius, targeting
MOVES = {
    "curze": (
        ("Когти", 0.73, 0.19, 39, 50, "near"),
        ("Из тени", 3.8, 0.47, 60, 57, "blink"),
        ("Гроза", 5.2, 0.65, 53, 42, "fork"),
        ("Видение", 6.4, 0, 0, 0, "veil"),
        ("Приговор", 11.5, 0.92, 95, 98, "dive"),
    ),
    "lorgar": (
        ("Иллюминарум", 1.08, 0.35, 57, 69, "near"),
        ("Литания", 3.6, 0.59, 49, 146, "pulse"),
        ("Печать", 4.7, 0.72, 67, 59, "seal"),
        ("Оберег", 7.5, 0, 0, 0, "ward"),
        ("Реквием", 12, 1.1, 103, 55, "choir"),
    ),
    "lion": (
        ("Клинок", 0.88, 0.26, 46, 54, "near"),
        ("Лесной шаг", 3.6, 0.49, 55, 56, "blink"),
        ("Присяга", 5.1, 0.64, 66, 45, "fork"),
        ("Стойка", 7.6, 0, 0, 0, "ward"),
        ("Калибан", 11.8, 1.04, 106, 101, "dive"),
    ),
    "sanguinius": (
        ("Копьё", 0.77, 0.23, 40, 54, "near"),
        ("Взлёт", 3.6, 0.49, 55, 75, "dive"),
        ("Заря", 5.1, 0.64, 66, 68, "seal"),
        ("Видение", 5.3, 0, 0, 0, "veil"),
        ("Ярость", 11.8, 1.13, 106, 99, "charge"),
    ),
    "ferrus": (
        ("Кулак", 1.08, 0.32, 56, 54, "near"),
        ("Разлом", 3.6, 0.49, 55, 136, "pulse"),
        ("Захват", 5.1, 0.64, 60, 68, "pull"),
        ("Закалка", 7.6, 0, 0, 0, "ward"),
        ("Горгон", 11.8, 1.04, 106, 76, "choir"),
    ),
    "fulgrim": (
        ("Выпад", 0.79, 0.23, 41, 54, "near"),
        ("Финт", 3.6, 0.58, 55, 73, "charge"),
        ("Трель", 5.1, 0.64, 66, 136, "pulse"),
        ("Парирование", 5.3, 0, 0, 0, "veil"),
        ("Экстаз", 11.8, 1.04, 106, 76, "blink"),
    ),
    "russ": (
        ("Клык", 0.83, 0.24, 43, 54, "near"),
        ("Прыжок", 3.6, 0.49, 55, 75, "dive"),
        ("Вой", 5.1, 0.64, 66, 136, "pulse"),
        ("Инстинкт", 5.3, 0, 0, 0, "veil"),
        ("Охота", 11.8, 1.04, 106, 61, "fork"),
    ),
    "magnus": (
        ("Посох", 0.96, 0.28, 50, 54, "near"),
        ("Искажение", 3.6, 0.49, 55, 45, "fork"),
        ("Око", 5.1, 0.64, 50, 55, "leech"),
        ("Завеса", 7.6, 0, 0, 0, "ward"),
        ("Варп", 11.8, 1.04, 106, 76, "choir"),
    ),
    "dorn": (
        ("Зубья", 1.06, 0.31, 55, 54, "near"),
        ("Прорыв", 3.6, 0.58, 55, 73, "charge"),
        ("Редут", 5.1, 0.64, 66, 136, "pulse"),
        ("Бастион", 7.6, 0, 0, 0, "ward"),
        ("Стенолом", 11.8, 1.04, 106, 92, "seal"),
    ),
    "perturabo": (
        ("Молот", 1.08, 0.32, 56, 54, "near"),
        ("Обстрел", 3.6, 0.49, 55, 68, "seal"),
        ("Клещи", 5.1, 0.64, 66, 45, "fork"),
        ("Броня", 7.6, 0, 0, 0, "ward"),
        ("Осада", 11.8, 1.04, 106, 76, "choir"),
    ),
    "khan": (
        ("Сабля", 0.65, 0.19, 34, 54, "near"),
        ("Вихрь", 3.6, 0.58, 55, 73, "charge"),
        ("Гром", 5.1, 0.64, 66, 45, "fork"),
        ("Ветер", 5.3, 0, 0, 0, "veil"),
        ("Молния", 11.8, 1.04, 106, 76, "blink"),
    ),
    "mortarion": (
        ("Коса", 1.1, 0.32, 57, 54, "near"),
        ("Туман", 3.6, 0.49, 55, 136, "pulse"),
        ("Жатва", 5.1, 0.64, 50, 55, "leech"),
        ("Мгла", 7.6, 0, 0, 0, "ward"),
        ("Мор", 11.8, 1.04, 100, 92, "pull"),
    ),
    "vulkan": (
        ("Молот", 1.04, 0.31, 54, 54, "near"),
        ("Кратер", 3.6, 0.49, 55, 75, "dive"),
        ("Пламя", 5.1, 0.64, 66, 68, "seal"),
        ("Чешуя", 7.6, 0, 0, 0, "ward"),
        ("Ноктюрн", 11.8, 1.04, 106, 184, "pulse"),
    ),
    "corax": (
        ("Когти", 0.73, 0.22, 38, 54, "near"),
        ("Налёт", 3.6, 0.49, 55, 75, "dive"),
        ("Тень", 5.1, 0.64, 66, 56, "blink"),
        ("Сумрак", 5.3, 0, 0, 0, "veil"),
        ("Ворон", 11.8, 1.04, 106, 61, "fork"),
    ),
    "angron": (
        ("Топор", 0.87, 0.26, 45, 54, "near"),
        ("Натиск", 3.6, 0.58, 55, 73, "charge"),
        ("Цепь", 5.1, 0.64, 60, 68, "pull"),
        ("Ярость", 5.3, 0, 0, 0, "veil"),
        ("Арена", 11.8, 1.04, 106, 184, "pulse"),
    ),
    "guilliman": (
        ("Гладиус", 0.92, 0.27, 48, 54, "near"),
        ("Фланг", 3.6, 0.58, 55, 73, "charge"),
        ("Залп", 5.1, 0.64, 66, 68, "seal"),
        ("Эгида", 7.6, 0, 0, 0, "ward"),
        ("Ультрамар", 11.8, 1.04, 106, 76, "choir"),
    ),
    "alpharius": (
        ("Копьё", 0.81, 0.24, 42, 54, "near"),
        ("Подмена", 3.6, 0.49, 55, 56, "blink"),
        ("Близнец", 5.1, 0.64, 66, 45, "fork"),
        ("Мираж", 5.3, 0, 0, 0, "veil"),
        ("Гидра", 11.8, 1.04, 106, 76, "choir"),
    ),
    "leto": (
        ("Хвост", 1.01, 0.31, 52, 61, "near"),
        ("Таран", 3.9, 0.55, 56, 72, "charge"),
        ("Голос", 5.2, 0.65, 54, 76, "voice"),
        ("Видение", 7.8, 0, 0, 0, "oracle"),
        ("Путь", 12, 1.1, 101, 56, "choir"),
    ),
}


class Champion:
    def __init__(self, key):
        self.key = key
        self.hp = self.maximum = HP[key]
        self.x, self.y, self.face = 320, G - 51, 1
        self.cool = dict.fromkeys(BIND, 0)
        self.state, self.active = "move", "basic"
        self.left = self.duration = self.flash = self.shield = self.storm = self.air = 0
        self.walk = False
        self.zones = ()
        self.think, self.turn = 0.7, 0
        self.speed = SPEED[key]
        self.oracle_ready = False
        self.rebirth = key == "vulkan"
        self.buffer = None

    @property
    def move(self):
        return MOVES[self.key][BIND.index(self.active)]

    def hurt(self, damage, fx, source):
        if self.shield:
            if source != "storm":
                caption = "УКЛОНЕНИЕ" if self.key == "curze" else "ОБЕРЕГ"
                if self.oracle_ready:
                    self.oracle_ready = False
                    self.cool["special"] = 0
                    caption = "ТАРАН ГОТОВ"
                    fx.burst(self.x, self.y, 22, "ice")
                fx.label(self.x, self.y - 50, caption, PROFILES[self.key][4])
                fx.audio.play("block")
            return False
        self.hp = max(0, self.hp - damage)
        if not self.hp and self.rebirth:
            self.hp, self.rebirth, self.shield = 135, False, 1.2
            fx.burst(self.x, self.y, 49, "gold", 1.6)
            fx.label(self.x, self.y - 76, "ВЕЧНЫЙ", GOLD)
        self.flash = 0.13
        fx.burst(self.x, self.y, 12, "ice" if self.key == "curze" else "gold")
        fx.label(self.x, self.y - 50, "−" + str(damage), WHITE)
        if source != "storm":
            fx.shake = 3
            fx.audio.play("crunch")
        return True

    def decide(self, foe):
        dist = abs(self.x - foe.x)
        if getattr(foe, "state", "") == "warn" and foe.left < 0.23 and not self.cool["guard"] and self.turn % 3:
            return 0, ["guard"]
        axis = self.face if dist > 75 else 0
        if self.think > 0:
            return axis, ()
        pattern = ("special", "basic", "skill", "ultimate", "basic")
        for i in range(len(pattern)):
            key = pattern[(self.turn + i) % len(pattern)]
            if self.cool[key] or (key == "basic" and dist > 90):
                continue
            if MOVES[self.key][BIND.index(key)][-1] == "pulse" and dist > 135:
                continue
            self.turn += i + 1
            self.think = 1.05
            return axis, [key]
        return axis, ()

    def begin(self, key, foe, fx, ai):
        self.active = key
        _, cool, delay, _, r, mode = self.move
        self.cool[key] = cool
        if not delay:
            self.oracle_ready = mode == "oracle"
            self.shield = 0.72 if mode == "veil" else (1.84 if self.key == "dorn" else 1.39)
            fx.audio.play("block")
            return
        self.left = self.duration = delay + (0.19 if ai else 0)
        self.state = "warn"
        self.origin = self.x
        self.aim = foe.x
        centers = {
            "near": (self.x + 52 * self.face,),
            "pulse": (self.x,),
            "fork": (foe.x, foe.x - 125 * self.face),
            "choir": (foe.x - 164, foe.x, foe.x + 164),
        }.get(mode, (foe.x,))
        self.zones = tuple((x, r) for x in centers if -r < x < 640 + r)
        fx.audio.play("pulse" if self.key == "lorgar" else "warn")

    def update(self, foes, t, fx, manual, mobility):
        foe = foes[0]
        self.left -= STEP
        self.think -= STEP
        for tag in self.cool:
            self.cool[tag] = max(0, self.cool[tag] - STEP)
        self.shield = max(0, self.shield - STEP)
        self.flash = max(0, self.flash - STEP)
        self.walk = False
        if manual is not None:
            for tag in manual[1]:
                if tag != "basic" and self.cool[tag] < 0.32:
                    self.buffer = tag, t + 0.34
                    break
        if self.state == "move":
            self.face = 1 if foe.x > self.x else -1
            axis, actions = self.decide(foe) if manual is None else manual
            if self.buffer and self.buffer[1] >= t:
                actions = (self.buffer[0], *actions)
            self.walk = bool(axis)
            self.x = clamp(self.x + axis * self.speed * mobility * STEP * (0.7 if self.storm else 1), 42, 598)
            for key in actions:
                if not self.cool[key]:
                    self.buffer = None
                    self.begin(key, foe, fx, manual is None)
                    break
        elif self.state == "warn":
            _, _, _, damage, _, mode = self.move
            q = min(1, 1 - self.left / self.duration)
            if mode == "blink" and q > 0.6:
                self.x = clamp(self.aim + 50 * self.face, 42, 598)
                self.shield = max(self.shield, 0.1)
            if mode == "charge":
                self.x = clamp(self.origin + (self.aim - 35 * self.face - self.origin) * q * q, 42, 598)
            if mode == "dive":
                self.x = self.origin + (self.aim - self.origin) * q
                self.y = G - 51 - 143 * sin(pi * q)
                self.air = 1 - q
            if self.left <= 0:
                if self.key == "angron" and self.hp < self.maximum * 0.4:
                    damage = round(damage * 1.26)
                if mode == "blink":
                    self.face = 1 if self.aim > self.x else -1
                self.y = G - 51
                self.state = "hit"
                self.left = 0.25 if manual is not None else 0.49
                fx.shake = 3 if mode == "near" else 5
                fx.audio.play("strike" if mode == "near" else "rupture")
                for x, r in self.zones:
                    fx.burst(x, G, 21, "ice" if self.key == "curze" else "gold", 1.4)
                for unit in foes:
                    if mode in ("near", "blink", "pulse") and unit.y < G - 125:
                        continue
                    if any(abs(unit.x - x) < r + 9 for x, r in self.zones):
                        old = unit.hp
                        if hasattr(unit, "buried"):
                            unit.hurt(round(damage * 0.65), fx, mode in ("dive", "choir"))
                        else:
                            unit.hurt(damage, fx, self.key)
                        if unit.hp < old:
                            if mode == "voice":
                                unit.x = clamp(unit.x + (75 if unit.x >= self.x else -75), 42, 598)
                            if mode == "pull":
                                unit.x = clamp(self.x + 63 * self.face, 42, 598)
                            if mode == "leech":
                                gained = min(self.maximum - self.hp, (old - unit.hp) // 2)
                                self.hp += gained
                                fx.label(self.x, self.y - 68, "+" + str(gained), GOLD)
        elif self.left <= 0:
            self.state = "move"

    def marks(self, s, t):
        if self.state == "move":
            return
        color = PROFILES[self.key][4]
        mode = self.move[-1]
        for x, r in self.zones:
            if self.state == "warn":
                fill = round(r * clamp(1 - self.left / self.duration, 0, 1))
                line(s, "#190e27", (x - r, G - 3), (x + r, G - 3), 7)
                line(s, color, (x - fill, G - 3), (x + fill, G - 3), 4)
                for d in (-1, 1):
                    diamond(s, WHITE, x + r * d, G - 4, 3, 6)
                    for i in range(7):
                        dot(s, color, x + d * r, G - 10 - (i * 18 + t * 65) % 126, 1)
            elif self.key == "leto":
                from atreides import impact
                impact(s, mode, self.x, self.face, x, r, t)
            elif mode in ("pull", "leech"):
                for n in range(13):
                    a = n / 12
                    xx = x + (self.x - x) * a
                    yy = G - 50 + sin(a * pi * 3 + t * 16) * 10
                    pg.draw.circle(s, color, (int(xx), int(yy)), 6, 2)
                    diamond(s, WHITE, xx, yy, 2, 4)
            elif self.key in ("vulkan", "angron", "guilliman") and mode != "near":
                for i in range(17):
                    u = x + (i - 8) * r / 9
                    h = 60 + 45 * sin(i * 7 + t * 16)
                    for c, n in (("#e53720", 0), (GOLD, 12), (WHITE, 27)):
                        poly(s, c, (u - 10, G), (u + 8, G - h + n), (u + 10, G))
            elif self.key in ("dorn", "perturabo", "ferrus") and mode != "near":
                for i in range(9):
                    u = x + (i - 4) * r / 5
                    h = 64 + 38 * sin(t * 21 + i)
                    poly(s, "#35243d", (u - 14, G), (u - 6, G - h), (u + 13, G))
                    line(s, color, (u - 6, G - h), (u + 13, G), 3)
                    diamond(s, WHITE, u, G - h - 15, 2, 6)
            elif self.key in ("fulgrim", "sanguinius", "corax", "russ") and mode != "near":
                for i in range(16):
                    a = i * pi / 8 + t * 4
                    u, v = x + r * cos(a), G - 62 + 56 * sin(a)
                    poly(s, color, (u, v), (u + 6, v + 11), (u + 19, v + 14), (u + 8, v + 4))
                    line(s, WHITE, (u, v), (u + 17, v + 12))
            elif mode in ("fork", "dive", "seal", "choir"):
                for d in (-1, 1):
                    pts = [(x + d * 12 + sin(i * 25 + t * 41) * 14, i * 18) for i in range(17)]
                    pg.draw.lines(s, color, False, pts, 7)
                    pg.draw.lines(s, WHITE, False, pts, 2)
            else:
                pg.draw.arc(s, color, (x - r, G - 111, 2 * r, 118), 0, pi * 1.7, 5)
                pg.draw.arc(s, WHITE, (x - r, G - 111, 2 * r, 118), 0.5, pi, 2)

    def draw(self, s, t):
        if self.key == "angron" and self.hp < self.maximum * 0.4:
            for i in range(19):
                dot(s, "#ff4a26", self.x + 46 * sin(i), G - (i * 45 + t * 137) % 114, 2)
        if self.key == "alpharius" and self.state == "warn" and self.active in ("skill", "ultimate"):
            for u, _ in self.zones[1:]:
                champion(s, self.key, u, G - 57, t, 0.79, -self.face, pose="wind")
        if self.key == "magnus" and self.state == "warn":
            for i in range(28):
                a = t * 3 + pi * i / 14
                diamond(s, "#ff5ad4", self.x + 66 * cos(a), self.y + 71 * sin(a), 3, 6)
        if self.shield:
            for i in range(24):
                a = t * 3 + pi * i / 12
                diamond(s, PROFILES[self.key][4], self.x + 55 * cos(a), self.y + 67 * sin(a), 2, 4)
        champion(s, self.key, self.x, self.y, t, 1, self.face, self.walk, self.state, self.flash > 0.06)

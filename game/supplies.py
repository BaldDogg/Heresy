"""The foodhub capsule is contested. No pickup at full health or while buried."""

from math import sin
from settings import G, WHITE, INK, STEP, pg, poly, line, dot
from interface import text, frame

LIME = "#76ff9e"


class Delivery:
    def __init__(self, x):
        self.target = x
        self.x = x
        self.y = -24
        self.age = 0
        self.landed = False

    def tick(self, p, b, fx, horus=None, roster=None):
        self.age += STEP
        if not self.landed:
            self.x = self.target + 15 * sin(self.age * 3.1)
            self.y = min(G - 13, self.y + STEP * 91)
            if self.y >= G - 13:
                self.landed = True
                fx.burst(self.x, G, 16)
        possible = []
        units = [(p, 500, 75, 38), (b, 1000, 150, 49)]
        if horus:
            units.append((horus, horus.maximum, round(horus.maximum * 0.15), 52))
        if roster:
            for unit in roster.values():
                if unit not in (p, b, horus):
                    units.append((unit,unit.maximum,round(unit.maximum*.15),52))
        for unit, limit, amount, h in units:
            if unit is p and p.buried:
                continue
            if 0 < unit.hp < limit and abs(unit.x - self.x) <= 36 and abs(unit.y - self.y) <= h:
                possible.append(
                    (
                        (unit.x - self.x) ** 2 + (0 if self.landed else (unit.y - self.y) ** 2),
                        unit,
                        limit,
                        amount,
                    )
                )
        if possible:
            _, winner, limit, amount = min(possible, key=lambda a: a[0])
            gain = min(amount, limit - winner.hp)
            winner.hp += gain
            fx.label(self.x, self.y - 47, "+" + str(gain), LIME)
            fx.burst(self.x, self.y, 26, "ice")
            fx.audio.play("heal")
            return False
        return self.age < 10.5

    def draw(self, s, t):
        x, y = round(self.x), round(self.y)
        if self.landed:
            y -= round(2 + 2 * sin(4 * t))
        if not self.landed:
            for i in (-1, 1):
                line(s, INK, (x + i * 23, y - 34), (x + i * 7, y - 7), 2)
                line(s, WHITE, (x + i * 23, y - 34), (x + i * 7, y - 7))
            for i in range(5):
                a = x - 25 + i * 10
                h = 15 - abs(2 - i) ** 2 * 2
                poly(
                    s,
                    "#eb333b" if i % 2 == 0 else WHITE,
                    (a, y - 34),
                    (a, y - 39 - h // 2),
                    (a + 5, y - 39 - h),
                    (a + 10, y - 39 - h // 2),
                    (a + 10, y - 34),
                    (a + 5, y - 37),
                )
            line(s, INK, (x - 25, y - 33), (x + 25, y - 33))
        else:
            for i in range(5):
                a = x + int(sin(i * 12.2 + t) * 18)
                j = y - int((t * 28 + 10 * i) % 32)
                dot(s, LIME, a, j, 1)
        frame(s, x - 17, y - 13, 34, 26, "#087363", LIME, 3)
        pg.draw.rect(s, WHITE, (x - 2, y - 7, 5, 15))
        pg.draw.rect(s, WHITE, (x - 7, y - 2, 15, 5))
        line(s, "#a8ffd4", (x - 11, y - 10), (x + 12, y - 10))

    def label(self, out):
        x = round(self.x * 2)
        y = round(self.y * 2) - 49
        if y < 106:
            return
        pg.draw.rect(out, INK, (x - 49, y - 14, 98, 28), border_radius=7)
        text(out, "foodhub", x, y, 19, LIME, shadow=False)


class Supplies:
    def __init__(self):
        self.box = None
        self.count = 0

    def update(self, frames, p, b, fx, horus=None, roster=None):
        if frames >= 240 and (frames - 240) % 720 == 0:
            x = (302, 469, 165, 385, 230, 535, 110)[self.count % 7]
            self.box = Delivery(x)
            self.count += 1
            fx.audio.play("drop")
        if self.box and not self.box.tick(p, b, fx, horus, roster):
            self.box = None

"""Paint the landscape once. Move the planes independently during play."""

import random
from math import sin, cos, sqrt
from settings import G, GOLD, H, INK, W, clamp, diamond, dot, line, pg, poly, surf


def mix(a, b, k):
    return tuple(round(i + (j - i) * k) for i, j in zip(pg.Color(a)[:3], pg.Color(b)[:3]))


def ship(s, x, y, k, c="#633456"):
    def hull(color, *pts):
        poly(s, color, *[(x + u * k, y + v * k) for u, v in pts])

    hull(
        c,
        (-30, 0),
        (-7, -3),
        (-1, -6),
        (8, -6),
        (9, -9),
        (10, -5),
        (17, -4),
        (18, -2),
        (25, -2),
        (22, 2),
        (14, 3),
        (10, 6),
        (4, 6),
        (1, 4),
        (-16, 3),
        (-19, 1),
    )
    hull("#a84760", (-28, 0), (4, -2), (19, -1), (2, 0))
    line(s, "#ffdea2", (x + 23 * k, y), (x + 34 * k, y))
    for j in (-14, -11, -7, 4, 6, 9, 13):
        s.set_at((int(x + j * k), int(y + k)), pg.Color(GOLD))


class Desert:
    def __init__(self):
        rng = random.Random(741)
        rr = rng.randint
        self.sky = sky = surf(720, H)
        keys = [
            (0, "#241643"),
            (49, "#652461"),
            (102, "#c63c60"),
            (153, "#ff6a46"),
            (210, "#ffcd79"),
            (359, "#ff9251"),
        ]
        for (y0, a), (y1, b) in zip(keys, keys[1:]):
            for y in range(y0, y1):
                line(sky, mix(a, b, (y - y0) / (y1 - y0)), (0, y), (719, y))
        for _ in range(220):
            x, y = rr(0, 719), rr(0, 103)
            sky.set_at((x, y), rng.choice(["#f8ada0", "#a46c9d", "#feb385"]))
            if rr(0, 21) == 0:
                diamond(sky, "#ffdfb6", x, y, 1, 2)
        for x, y, r in [(505, 78, 19), (346, 154, 61)]:
            glow = surf(r * 5, r * 5)
            for j in range(2 * r, r, -1):
                dot(glow, (255, 100, 45, int(118 * (2 - j / r) ** 2)), r * 2, r * 2, j)
            sky.blit(glow, (x - r * 2, y - r * 2))
            pg.draw.circle(sky, "#ffac67", (x, y), r + 4, 1)
            for j in range(-r, r + 1):
                w = int(sqrt(r * r - j * j))
                if j > 8 and j % 7 <= j // 19:
                    continue
                line(
                    sky,
                    mix("#fffedd", "#ffb54d", (j + r) / (2 * r)),
                    (x - w, y + j),
                    (x + w, y + j),
                )
            if r == 19:
                dot(sky, "#dd5967", x - 4, y - 4, 17)
                line(sky, "#ffb087", (x - 32, y + 10), (x + 32, y - 10))
        for _ in range(72):
            x, y = rr(0, 720), rr(54, 199)
            a = rr(8, 94)
            if abs(x - 346) < 73 and y < 166:
                continue
            c = mix(sky.get_at((min(719, x), y)), "#962857", 0.45)
            poly(
                sky,
                c,
                (x - a, y),
                (x - 7, y - rr(1, 5)),
                (x + 10, y - 2),
                (x + a // 2, y),
            )
            line(sky, "#ff9663", (x - a // 2, y + 2), (x + 6, y + 2))
        self.rocks = rocks = surf(720, H)
        for i in range(47):
            x, y = rr(0, 719), rr(145, 202)
            if abs(x - 355) < 112:
                y += 38
            w = rr(5, 45)
            c = rng.choice(["#c65457", "#cf5753", "#d25c53"])
            poly(
                rocks,
                c,
                (x - w, 226),
                (x - w * 0.4, y + 11),
                (x - w * 0.2, y),
                (x + w * 0.15, y - 2),
                (x + w * 0.3, y + 22),
                (x + w, 224),
            )
        # Wind-cut basalt columns with broken sunlit facets.
        for x, y, w in [
            (28, 102, 19),
            (87, 124, 27),
            (128, 155, 15),
            (190, 115, 13),
            (212, 145, 8),
            (542, 129, 20),
            (584, 160, 14),
            (650, 97, 25),
            (689, 71, 12),
        ]:
            for i in range(7):
                xx = x + rr(-w, w)
                yy = y + rr(0, 46)
                a = rr(3, 13)
                poly(
                    rocks,
                    "#873455",
                    (xx - a, 224),
                    (xx, yy + 3),
                    (xx + a, yy),
                    (xx + a + 4, yy + 50),
                    (xx + a * 3, 223),
                )
                poly(
                    rocks,
                    "#f57850",
                    (xx + a, yy),
                    (xx + a + 3, yy + 50),
                    (xx + a - 4, yy + 14),
                )
                line(rocks, "#ab3e4f", (xx + a - 3, yy + 28), (xx + a - 5, yy + 57))
            for j in range(17):
                xx = rr(x - 45, x + 45)
                yy = rr(176, 216)
                pg.draw.rect(rocks, "#9b3b50", (xx, yy, rr(4, 14), 45))
        self.dunes = []
        for i, (base, amp, light, dark, edge) in enumerate(
            [
                (207, 17, "#ff984e", "#d95641", "#ffca68"),
                (232, 22, "#f47136", "#ac3040", "#ffaf49"),
                (258, 18, "#df4c29", "#762340", "#ff9031"),
            ]
        ):
            layer = surf(720, H)
            for x in range(720):
                t = x / (46 + 12 * i) + 1.85 * i
                y = int(base + amp * (sin(t) + 0.32 * sin(2 * t + 0.45)))
                m = cos(t) + 0.64 * cos(2 * t + 0.45)
                line(
                    layer,
                    mix(dark, light, clamp(0.65 + m * 0.57, 0, 1)),
                    (x, y),
                    (x, 300),
                )
                length = int(1 + 13 * max(0, m))
                line(layer, light, (x, y), (x, y + length))
                line(layer, edge, (x, y), (x, y + 1))
                if rr(1, 3) == 1:
                    n = rr(0, 9)
                    line(
                        layer,
                        light,
                        (x, y + length + n),
                        (x + rr(1, 5), y + length + n),
                    )
            self.dunes.append(layer)
        self.floor = f = surf()
        keys = [
            (G, "#ffe38b"),
            (G + 2, "#ffaa44"),
            (G + 7, "#eb5826"),
            (G + 17, "#95263a"),
            (G + 27, "#462043"),
            (359, INK),
        ]
        for (y0, a), (y1, b) in zip(keys, keys[1:]):
            for y in range(y0, y1 + 1):
                line(f, mix(a, b, (y - y0) / (y1 - y0)), (0, y), (W, y))
        for _ in range(1220):
            x, y = rr(0, W), rr(G + 1, G + 35)
            line(
                f,
                f.get_at((0, clamp(y + rr(-4, 6), G, G + 52))),
                (x, y),
                (x + rr(1, 10), y),
            )
        for _ in range(145):
            x, y = rr(0, W), rr(G + 12, G + 39)
            a = rr(2, 15)
            poly(
                f,
                "#2d1433",
                (x - 2 * a, y + a),
                (x, y),
                (x + a, y + 3),
                (x + a * 2, y + a + 5),
            )
            line(f, "#ab3834", (x - a, y + a // 2), (x, y))
        self.wind = [(rr(0, W), rr(134, G), rr(6, 33)) for i in range(52)]

        # No blending needed for fully painted sky and floor. Only blit the
        # visible strips of the transparent planes behind the fighters.
        self.sky = sky.convert()
        self.floor = f.subsurface((0,G,W,H-G)).convert()
        self.rocks = rocks.subsurface((0,60,720,200)).copy()
        self.dunes = [layer.subsurface((0,170,720,G-170)).copy() for layer in self.dunes]

    def draw(self, s, t, focus=320):
        u = (focus - 320) / 320
        s.blit(self.sky, (-40 - round(u * 3), 0))
        for x, y, k in [
            (105, 72, 0.86),
            (138, 83, 0.38),
            (72, 80, 0.35),
            (563, 120, 0.58),
        ]:
            ship(s, x - 9 * u - 10 * sin(t * 0.09), y + sin(t * 0.7 + x) * 1.5, k)
        s.blit(self.rocks, (-40 - round(u * 11), 60))
        for i, layer in enumerate(self.dunes):
            s.blit(layer, (-40 - round(u * (17 + 10 * i)), 170))
        s.blit(self.floor, (0, G))
        for x, y, v in self.wind:
            xx = (x - t * v) % W
            yy = y + 3 * sin(t + x)
            line(s, "#ffce78", (xx, yy), (xx + v // 11, yy))

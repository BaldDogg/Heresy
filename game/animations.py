"""Small hand-plotted sprites. Articulated parts are composed at run time."""

from functools import lru_cache
from math import sin, cos, pi
from settings import (
    CYAN,
    GOLD,
    INK,
    RED,
    WHITE,
    diamond,
    dot,
    line,
    math,
    middle,
    pg,
    poly,
    surf,
)

VIOLET = "#352249"
BLUE = "#2e5371"
SEA = "#258692"
MINT = "#4edbcb"
BONE = "#ffdfa1"
FIRE = "#ff6824"
RUST = "#9c3d29"
BRASS = "#df7727"
DARK = "#4c2133"


@lru_cache(None)
def plate(i):
    s = surf(62, 72)
    # Dorsal blade and hooked ventral scales
    poly(s, INK, (15, 24), (5, 0), (26, 12), (37, 24))
    poly(s, SEA, (14, 17), (8, 3), (25, 14), (30, 22))
    poly(s, MINT, (8, 3), (25, 13), (31, 20), (25, 16))
    poly(s, INK, (13, 49), (9, 64), (30, 57), (40, 49))
    for j, c in enumerate([INK, VIOLET, BLUE, SEA]):
        pg.draw.ellipse(s, c, (8 + j * 2, 13 + j * 2, 45 - j * 4, 47 - j * 6))
    poly(
        s,
        VIOLET,
        (9, 39),
        (19, 46),
        (35, 46),
        (51, 33),
        (46, 51),
        (34, 58),
        (23, 57),
        (15, 52),
    )
    poly(s, INK, (14, 25), (28, 33), (43, 28), (39, 38), (29, 44), (15, 40), (9, 34))
    poly(s, SEA, (11, 27), (26, 32), (36, 31), (28, 38), (17, 38), (5, 31))
    line(s, MINT, (7, 31), (23, 35), 2)
    line(s, CYAN, (24, 35), (30, 34))
    line(s, "#74ede0", (18, 20), (33, 16), 2)
    line(s, BONE, (33, 16), (40, 18))
    line(s, BLUE, (15, 43), (26, 49), 2)
    for k in range(3):
        line(s, INK, (20 + 5 * k, 52), (23 + 5 * k, 56))
    if i % 2:
        diamond(s, BONE, 20, 26, 2)
    return s


@lru_cache(None)
def head(jaw, blink):
    s = surf(112, 112)
    # Horned carapace
    for side in (-1, 1):

        def draw(c, *points):
            poly(s, c, *[(x, 56 + side * y) for x, y in points])

        draw(
            INK,
            (12, 2),
            (4, 18),
            (20, 15),
            (9, 37),
            (34, 29),
            (25, 49),
            (54, 39),
            (69, 31),
            (79, 7),
        )
        draw(
            BLUE,
            (15, 10),
            (10, 22),
            (32, 16),
            (14, 32),
            (42, 23),
            (31, 44),
            (59, 32),
            (67, 10),
        )
        draw(SEA, (14, 32), (48, 20), (30, 33), (32, 24))
        draw(MINT, (31, 44), (51, 29), (65, 31))
    for r, c in [(35, INK), (33, BLUE), (31, SEA), (27, BLUE)]:
        pg.draw.ellipse(s, c, (48 - r, 56 - r, r * 2, r * 2))
    poly(s, VIOLET, (15, 48), (36, 38), (65, 42), (74, 74), (37, 81), (18, 72), (30, 62))
    poly(s, INK, (15, 39), (45, 42), (61, 56), (31, 58), (21, 50), (5, 51))
    poly(s, SEA, (6, 40), (22, 32), (46, 36), (60, 48), (34, 42))
    line(s, MINT, (9, 39), (30, 34), 2)
    for x, y, w in [(26, 46, 3), (36, 48, 5), (48, 52, 4)]:
        diamond(s, CYAN, x, y, w, 1 if blink else 3)
        if not blink:
            dot(s, WHITE, x + 1, y, 1)
    for n in range(3):
        line(s, SEA, (17 + n * 6, 58 + n), (27 + n * 6, 66 + n), 2)
        line(s, CYAN, (23 + n * 6, 63 + n), (26 + n * 6, 65 + n))
    cx, cy = 69, 56
    a, b = 18 + jaw * 2, 24 + jaw * 3
    for k, c in [
        (5, INK),
        (3, SEA),
        (1, BONE),
        (-1, "#a1383b"),
        (-4, "#681734"),
        (-8, "#310e2a"),
        (-12, "#12091d"),
    ]:
        pg.draw.ellipse(s, c, (cx - a - k, cy - b - k, 2 * (a + k) + 1, 2 * (b + k) + 1))
    for ring, n in [(0.56, 14), (0.95, 23)]:
        for i in range(n):
            t = i * 2 * pi / n

            def loc(off, length):
                return cx + (a * ring - length) * cos(t + off), cy + (b * ring - length) * sin(t + off)

            l = (5 + (i % 3) * 2) if ring > 0.7 else 4
            poly(
                s,
                "#e97751" if ring < 0.7 else BONE,
                loc(-0.115, 0),
                loc(0.11, 0),
                loc(0.04, l),
            )
            line(s, WHITE if ring > 0.7 else "#ffa466", loc(0.11, 0), loc(0.04, l))
    for side in (-1, 1):

        def tusk(c, *pts):
            poly(s, c, *[(x, 56 + side * y) for x, y in pts])

        h = b + 4
        tusk(
            INK,
            (39, 26),
            (62, h + 5),
            (89, h + 1),
            (104, h - 18),
            (85, h - 9),
            (64, h - 10),
        )
        tusk(
            "#d38149",
            (45, 27),
            (66, h + 3),
            (87, h),
            (100, h - 14),
            (82, h - 7),
            (66, h - 8),
        )
        tusk(
            WHITE,
            (47, 27),
            (68, h + 2),
            (86, h - 1),
            (100, h - 14),
            (82, h - 4),
            (64, h - 3),
        )
    return s


@lru_cache(360)
def ring_frame(i, angle, scale):
    stamp = pg.transform.rotate(plate(i % 2), -angle)
    return pg.transform.scale_by(stamp, scale * max(0.18, 1 - i * 0.044))


def segment(s, x, y, tangent, i, scale=1):
    if -120 < x < 760 and -120 < y < 480:
        middle(s, ring_frame(i, round(tangent / 3) * 3, scale), x, y)


@lru_cache(84)
def mouth_frame(jaw, blink, facing, angle, hurt):
    img = head(jaw, blink)
    if hurt:
        img = img.copy()
        img.fill((150, 55, 50, 0), special_flags=pg.BLEND_RGBA_ADD)
    img = pg.transform.rotate(img, angle)
    return pg.transform.flip(img, True, False) if facing < 0 else img


def mouth(s, x, y, t, facing=1, angle=0, wide=False, scale=1, hurt=False):
    a = 3 if wide else int(1.45 + 1.35 * sin(t * 4))
    img = mouth_frame(a, t % 3.8 < 0.12, facing, round(angle), hurt)
    middle(s, img if scale == 1 else pg.transform.scale_by(img, scale), x, y)


def menu_worm(s, t):
    for i in range(12, 0, -1):
        x = 126 - i * 23
        y = 189 + i * i * 2.7 + 6 * sin(t * 1.7 - i * 0.23)
        segment(s, x, y, -math.degrees(math.atan(i * 0.235)), i, 2.06)
    mouth(s, 126, 189 + 6 * sin(t * 1.7), t, 1, 7, False, 2.03)


def blade(s, x, y, angle, t):
    # Local coordinates along the flaming edge
    a = math.radians(angle)

    def pt(u, v):
        return (x + cos(a) * u - sin(a) * v, y + sin(a) * u + cos(a) * v)

    def fill(c, *pts):
        poly(s, c, *[pt(*p) for p in pts])

    for j in range(10):
        u = 10 + 5 * j
        k = sin(j * 3 + t * 14) * 4
        fill(
            "#ff491a",
            (u - 6, -3),
            (u + 3, -13 + k),
            (u + 2, -7),
            (u + 10, -12 + k),
            (u + 3, 4),
        )
    fill(RUST, (3, -5), (46, -4), (71, 0), (58, 4), (46, 6), (4, 6))
    fill("#ffbb26", (4, -4), (46, -3), (70, 0), (57, 3), (45, 4), (4, 5))
    fill(WHITE, (7, -1), (46, -2), (68, 0), (53, 1), (43, 2), (8, 3))
    fill(INK, (-12, -2), (6, -3), (6, 3), (-12, 2))
    fill(GOLD, (10, -14), (6, -4), (6, 4), (11, 14), (1, 8), (2, -9))
    line(s, WHITE, pt(9, -12), pt(2, -7))
    dot(s, GOLD, *pt(-12, 0), 3)


# The two human sprites share armour joints, but have distinct silhouettes.
EBONY = "#15101f"
BRONZE = "#652735"
SHADE = "#9d4826"
OCHRE = "#d98734"
LIGHT = "#ffd369"
STEEL = "#344054"


def jewel(s, x, y, r):
    for radius, c in [
        (r + 2, EBONY),
        (r + 1, GOLD),
        (r, "#7c0d26"),
        (r - 1, "#da2017"),
    ]:
        dot(s, c, x, y, max(1, radius))
    line(s, "#ff9348", (x - 1, y + r - 2), (x + 1, y + r - 2))
    dot(s, WHITE, x - 1, y - r // 2)


def eagle(s, x, y, w):
    for d in (-1, 1):
        for j in range(4):
            outer = x + d * (w - 2 * j)
            h = y + j * 2
            poly(s, SHADE, (x, h + 1), (outer, h - 5), (outer - d * 2, h), (x, h + 4))
            line(s, WHITE if j == 0 else LIGHT, (x, h), (outer, h - 5))
    diamond(s, LIGHT, x, y + 3, 3, 7)
    line(s, WHITE, (x, y - 3), (x - 3, y - 2), 2)


def shell(s, x, y, w, h, black=False):
    colors = (EBONY, "#222137", STEEL, "#536371", "#a59c84") if black else (EBONY, BRONZE, SHADE, OCHRE, LIGHT)
    for i, c in enumerate(colors):
        pg.draw.ellipse(s, c, (x - w + i, y - h + i, 2 * w - 2 * i, 2 * h - i * 2 - (i > 1) * 2))
    poly(
        s,
        colors[2],
        (x, y - h + 2),
        (x + w - 3, y),
        (x + w - 6, y + h - 5),
        (x + 3, y + h - 3),
        (x + 5, y),
    )
    line(s, WHITE, (x - w + 3, y - 2), (x - 3, y - h + 2), 2)
    line(s, LIGHT, (x - w + 1, y + 2), (x + w - 1, y + 2), 2)
    line(s, SHADE, (x - w + 3, y + 4), (x + w - 2, y + 4))
    for j in range(-1, 2):
        dot(s, WHITE, x + j * (w - 5), y + 3)


# Skin, temple shadow, forehead light, rim light. Keep the crown clear of
# armour, headgear and neural leads, including in the small selection cards.
SCALPS = {
    "angron": ("#b05a3f", "#74302b", "#dc8051", "#ffba76"),
    "perturabo": ("#dcab94", "#985d5c", "#f7caaa", "#fff1c8"),
    "vulkan": ("#372332", "#201729", "#573242", "#db683e"),
    "alpharius": ("#e8ae81", "#a46752", "#ffd099", "#ffebbe"),
    "lorgar": ("#bc7354", "#804132", "#e79a60", "#ffd889"),
    "horus": ("#c48971", "#86483c", "#ebbea0", "#ffdfb1"),
}


def shaved_head(s, key, x, y):
    """Three-quarter view facing right, anchored on the eye line."""
    skin, shadow, lit, rim = SCALPS[key]
    ink = "#100e20"
    pg.draw.ellipse(s, ink, (x - 13, y - 16, 26, 28))
    pg.draw.ellipse(s, shadow, (x - 11, y - 14, 22, 24))
    pg.draw.ellipse(s, skin, (x - 8, y - 14, 19, 22))
    pg.draw.ellipse(s, lit, (x - 5, y - 13, 15, 11))
    poly(s, ink, (x - 10, y + 3), (x + 10, y - 2), (x + 12, y + 4), (x + 8, y + 13), (x, y + 13))
    poly(s, skin, (x - 9, y + 1), (x + 9, y - 3), (x + 10, y + 4), (x + 7, y + 11), (x + 1, y + 11))
    poly(s, shadow, (x - 7, y + 1), (x + 1, y + 4), (x + 1, y + 9), (x - 6, y + 5))
    poly(s, lit, (x + 1, y + 1), (x + 8, y), (x + 9, y + 4), (x + 6, y + 6), (x + 3, y + 5))
    line(s, lit, (x + 2, y + 9), (x + 6, y + 9))
    line(s, rim, (x - 4, y - 12), (x + 2, y - 13), 2)
    line(s, rim, (x + 3, y - 12), (x + 6, y - 11))
    dot(s, skin, x - 8, y + 1, 3)
    line(s, shadow, (x - 9, y), (x - 8, y + 2))
    if key in ("angron", "perturabo"):
        # Connected sockets trail back behind the ear, leaving the forehead bare.
        lead, edge = ("#91291e", "#ff9434") if key == "angron" else ("#475069", "#bbd7e2")
        for i in range(3):
            u, v = x - 7 - 2 * i, y - 9 + 5 * i
            path = [(u, v), (x - 16 - i * 3, v - 2), (x - 24 - i * 3, v + 4), (x - 27 - i * 4, v + 17)]
            pg.draw.lines(s, ink, False, path, 5)
            pg.draw.lines(s, lead, False, path, 3)
            pg.draw.lines(s, edge, False, path, 1)
            dot(s, ink, u, v, 3)
            dot(s, edge, u, v, 2)
            dot(s, lead, u, v, 1)
    if key == "angron":
        pg.draw.lines(s, "#8c241b", False, [(x + 6, y - 10), (x + 1, y - 4), (x + 3, y - 4), (x - 2, y + 4)], 2)
    if key == "perturabo":
        for i in range(3):
            dot(s, "#766777", x - 3 + i * 4, y - 6, 2)
            dot(s, "#fff3ca", x - 3 + i * 4, y - 7, 1)


def face(s, x, y, hair, t):
    # Three-quarter view. The emperor looks left, Horus right.
    d = -1 if hair else 1
    skin = "#e49157" if hair else "#c48971"
    lit = "#ffd08a" if hair else "#ebbea0"
    if hair:
        for i in range(5):
            n = int(sin(5 * t + i * 0.72) * 3)
            poly(
                s,
                EBONY,
                (x - 8, y - 7),
                (x + 8, y - 10),
                (x + 17, y - 5 + i * 3),
                (x + 37 + n, y - 5 + i * 4),
                (x + 26, y + 1 + i * 3),
                (x + 13, y + i * 4),
                (x + 7, y + 16),
                (x - 12, y + 14),
            )
            line(s, "#503043", (x + 7, y - 8 + i * 3), (x + 25 + n, y - 5 + i * 4))
        pg.draw.ellipse(s, EBONY, (x - 11, y - 13, 22, 25))

    def pt(a, b):
        return x + a * d, y + b

    if hair:
        dot(s, BRONZE, x, y - 2, 10)
        dot(s, skin, x, y - 2, 9)
        dot(s, lit, x + d * 2, y - 4, 6)
        poly(s, skin, pt(-6, -3), pt(7, -3), pt(7, 6), pt(3, 10), pt(-2, 9), pt(-6, 4))
        poly(s, lit, pt(-3, -1), pt(6, -2), pt(7, 4), pt(4, 8), pt(0, 8))
        poly(s, "#a84b35", pt(-6, 1), pt(-1, 4), pt(-2, 7), pt(-5, 5))
    else:
        shaved_head(s, "horus", x, y)
    line(s, EBONY, pt(-5, -3), pt(1, -1), 2)
    line(s, EBONY, pt(4, -1), pt(7, -3), 2)
    line(s, WHITE, pt(-2, 0), pt(0, 0))
    line(s, WHITE, pt(5, 0), pt(6, 0))
    line(s, "#a45636", pt(3, -1), pt(4, 3))
    line(s, BRONZE, pt(4, 3), pt(2, 3))
    line(s, EBONY, pt(-1, 6), pt(5, 6))
    if hair:
        poly(
            s,
            EBONY,
            pt(-10, -8),
            pt(5, -11),
            pt(1, -7),
            pt(-5, -5),
            pt(-8, 10),
            pt(-10, 13),
        )
        poly(s, EBONY, pt(6, -8), pt(9, -9), pt(10, 11), pt(7, 3))
        for side in (-1, 1):
            for i in range(4):
                diamond(s, LIGHT, x + side * (4 + i * 2), y - 6 - i, 2, 2 + i // 2)
        jewel(s, x, y - 6, 1)
        poly(
            s,
            EBONY,
            (x - 8, y - 6),
            (x - 11, y - 1),
            (x - 10, y + 11),
            (x - 15, y + 15),
            (x - 11, y + 2),
            (x - 13, y - 6),
            (x - 8, y - 11),
            (x + 1, y - 14),
            (x + 10, y - 10),
            (x + 15, y - 4),
            (x + 10, y - 3),
            (x + 5, y - 9),
            (x, y - 8),
        )
        line(s, "#593246", (x - 10, y - 7), (x - 4, y - 11))
        for i in range(3):
            line(s, "#442d46", (x + 7 + i * 2, y + 2), (x + 14 + i * 4, y + 12 + i * 2))
        line(s, "#f9be34", (x - 9, y - 7), (x - 2, y - 5))
        line(s, "#f9be34", (x + 1, y - 5), (x + 9, y - 8))
    else:
        line(s, "#9b6155", pt(-3, -6), pt(5, -5))
        line(s, "#944838", pt(-6, -7), pt(-1, 3))
        for i in range(4):
            line(s, EBONY, pt(-8, i * 3 - 3), pt(-15, i * 4 - 2), 3)
            line(s, "#8e8991", pt(-8, i * 3 - 4), pt(-15, i * 4 - 3))


def boots(s, t, walk, black=False):
    for d in (-1, 1):
        step = round(6 * sin(12 * t)) * d if walk else 0
        x = 110 + 16 * d + step
        y = 152 - max(0, step)
        line(s, EBONY, (110 + 10 * d, 114), (x, y - 7), 17)
        poly(
            s,
            EBONY,
            (x - 8, y - 19),
            (x + 8, y - 17),
            (x + 10, y),
            (x - 16, y),
            (x - 14, y - 7),
            (x - 8, y - 10),
        )
        poly(
            s,
            STEEL if black else SHADE,
            (x - 7, y - 19),
            (x + 6, y - 16),
            (x + 7, y - 3),
            (x - 13, y - 3),
            (x - 8, y - 9),
        )
        poly(s, LIGHT, (x - 6, y - 17), (x + 1, y - 17), (x - 4, y - 8), (x - 11, y - 6))
        for i in (0, 3, 6):
            line(s, OCHRE, (x - 11 + i, y - 6), (x - 9 + i, y - 3))
        line(s, GOLD, (x - 13, y - 2), (x + 8, y - 2))
        shell(s, x, y - 18, 10, 9, black)
        if black:
            jewel(s, x, y - 19, 4)
        else:
            eagle(s, x, y - 20, 8)


@lru_cache(48)
def monarch(t, pose="idle", phase=1, walk=False):
    s = surf(220, 210)
    y = 75 + round(1.6 * sin(t * 4)) + (5 if pose == "rest" else 0)
    # Backlit halo with tiny rays
    for r in range(35, 0, -1):
        dot(s, (255, 172, 46, min(248, (36 - r) * 10)), 105, y, r)
    for r in (26, 28, 33):
        pg.draw.circle(s, WHITE, (105, y), r, 1)
    for i in range(36):
        a = i * pi / 18 + t * 0.16
        length = 31 if i % 3 else 37
        line(
            s,
            WHITE,
            (105 + 23 * cos(a), y + 23 * sin(a)),
            (105 + length * cos(a), y + length * sin(a)),
        )
    dot(s, "#fff69c", 105, y, 22)
    # Split red mantle, gold trim and fur
    for k in range(4):
        h = y + 27 + k * 12
        w = round(5 * sin(4 * t + k))
        a = 187 - 4 * k
        poly(
            s,
            "#58132b",
            (94, 93),
            (135, h - 13),
            (161, h + w - 7),
            (a, h + w + 5),
            (a - 12, h + 3),
            (a - 3, h + 12),
            (126, h + 8),
            (85, 140),
        )
        poly(
            s,
            "#b3122b",
            (109, 91),
            (145, h - 10),
            (a - 4, h + w + 3),
            (155, h + 1),
            (121, h + 10),
        )
        line(s, "#ed3523", (133, h - 12), (164, h + w - 5), 2)
        line(s, GOLD, (152, h + 4), (a - 6, h + w + 10))
    boots(s, t, walk)
    for i in range(3):
        h = 115 + 5 * i
        w = 17 + 4 * i
        poly(
            s,
            BRONZE,
            (110 - w, h),
            (110 + w, h),
            (116 + w, h + 8),
            (110, h + 4),
            (104 - w, h + 8),
        )
        for side in (-1, 1):
            line(s, OCHRE, (110 + side * w, h + 1), (110 + side * (w + 4), h + 7), 4)
            line(s, LIGHT, (110, h + 3), (110 + side * (w + 4), h + 7))
    poly(s, "#981735", (99, 113), (120, 113), (111, 140), (102, 136))
    line(s, "#ff4936", (103, 116), (105, 134), 3)
    # Left pauldron and arm
    shell(s, 86, y + 17, 19, 16)
    eagle(s, 85, y + 14, 16)
    # Chest plate and embossed wings
    shell(s, 109, y + 27, 23, 20)
    eagle(s, 106, y + 24, 20)
    for i in range(3):
        for d in (-1, 1):
            line(s, BRONZE, (106, 111 + i * 3), (106 + 13 * d, 106 + i * 3), 2)
            line(s, GOLD, (106, 110 + i * 3), (106 + 13 * d, 105 + i * 3))
    jewel(s, 107, 119, 4)
    face(s, 104, y, True, t)
    # Right arm and articulated black claw
    lift = 18 if pose in ("cast", "raised", "menu") else 0
    cx, cy = 152, y + 27 - lift + round(2 * sin(t * 5))
    line(s, EBONY, (132, 96), (cx, cy + 6), 17)
    line(s, SHADE, (133, 96), (cx, cy + 5), 12)
    shell(s, cx, cy, 12, 15)
    jewel(s, cx, cy, 4)
    for i in range(4):
        x = cx - 12 + 7 * i
        h = cy - 7 - abs(2 - i) * 2
        poly(
            s,
            EBONY,
            (x, h + 2),
            (x + 3, h),
            (x + 5, h - 11),
            (x + 2, h - 18),
            (x - 5, h - 23),
            (x, h - 15),
        )
        line(s, "#a0948b", (x + 3, h - 3), (x + 4, h - 12))
        line(s, LIGHT, (x - 3, h - 22), (x + 2, h - 17))
    shell(s, 133, y + 17, 19, 16)
    eagle(s, 132, y + 14, 16)
    jewel(s, 133, y + 17, 3)
    hand = (84, 79) if pose == "raised" else (76, 98) if pose in ("wind", "cast") else (77, 116)
    angle = {
        "menu": 10 + sin(t * 3) * 3,
        "wind": 217,
        "slash": 147,
        "cast": 199,
        "raised": 262,
        "rest": 148,
    }.get(pose, 158 + sin(t * 4) * 3)
    line(s, EBONY, (84, y + 24), hand, 14)
    line(s, OCHRE, (83, y + 23), hand, 10)
    blade(s, *hand, angle, t)
    shell(s, *hand, 9, 8)
    for i in range(3):
        line(
            s,
            BRONZE,
            (hand[0] - 5 + i * 3, hand[1] - 2),
            (hand[0] - 4 + i * 3, hand[1] + 4),
        )
    if phase == 3:
        for i in range(17):
            diamond(
                s,
                "#fff688",
                110 + int(sin(i * 42) * 42),
                145 - int((t * 42 + i * 19) % 106),
                1,
                3,
            )
    return s


def king(s, x, y, t, facing=-1, pose="idle", phase=1, walk=False, scale=1, hurt=False):
    # Animate the detailed armour independently of movement and hit detection.
    img = monarch(int(t * 24) / 24, pose, phase, walk)
    if facing == 1:
        img = pg.transform.flip(img, True, False)
    if hurt:
        img = img.copy()
        img.fill((130, 100, 85, 0), special_flags=pg.BLEND_RGBA_ADD)
    middle(s, pg.transform.scale_by(img, scale), x, y)


def horus(s, x, y, t, scale=1.42, facing=1, walk=False, casting=False, flash=False):
    # The pelt, boots and casting effects repeat every pi/2 seconds.
    phase = int(t * 80 / pi) % 40
    img = horus_frame(phase, walk, casting)
    if flash:
        img = img.copy()
        img.fill((117, 52, 61, 0), special_flags=pg.BLEND_RGBA_ADD)
    if facing < 0:
        img = pg.transform.flip(img, True, False)
    middle(s, pg.transform.scale_by(img, max(0.01, scale)), x, y)


@lru_cache(64)
def horus_frame(phase, walk, casting):
    t = phase * pi / 80
    img = surf(220, 210)
    boots(img, t, walk, True)
    for i in range(9):
        a = (i - 4) * 0.305
        poly(
            img,
            EBONY,
            (110 + 25 * sin(a - 0.16), 83 - 25 * cos(a - 0.16)),
            (110 + 38 * sin(a), 83 - 42 * cos(a)),
            (110 + 25 * sin(a + 0.16), 83 - 25 * cos(a + 0.16)),
        )
        line(
            img,
            "#928482",
            (110 + 25 * sin(a - 0.16), 83 - 25 * cos(a - 0.16)),
            (110 + 38 * sin(a), 83 - 42 * cos(a)),
        )
    for r, c in [
        (27, EBONY),
        (25, "#837266"),
        (22, "#251824"),
        (19, "#9f261e"),
        (15, "#fe4a19"),
    ]:
        dot(img, c, 110, 79, r)
    for i in range(12):
        a = i * pi / 11
        dot(img, GOLD, 110 + 23 * cos(a), 79 - 23 * sin(a), 1)
    for d in (-1, 1):
        xx = 110 + 36 * d
        line(img, EBONY, (110 + 23 * d, 94), (xx, 123), 22)
        shell(img, xx, 117, 12, 15, True)
        for i in range(4):
            a = xx + i * 5 - 8
            poly(
                img,
                EBONY,
                (a, 124),
                (a + 4, 124),
                (a + d * 6, 139),
                (a + d * 4, 145),
                (a + d * 3, 136),
            )
            line(img, "#cab6aa", (a, 125), (a + d * 4, 141))
    shell(img, 110, 104, 28, 25, True)
    for d in (-1, 1):
        shell(img, 110 + 26 * d, 94, 20, 16, True)
        jewel(img, 110 + 27 * d, 96, 5)
        for i in range(15):
            a = 110 + d * (15 + i * 2)
            b = 74 + int(i * 0.6 + i * i * 0.053 + sin(i + t * 4))
            h = 8 + (7 * i) % 6
            poly(
                img,
                "#372731",
                (a - 6, b - 4),
                (a + 4, b - 4),
                (a + d * 9, b + h + 3),
                (a, b + 3),
            )
            poly(
                img,
                "#98897a",
                (a - 4, b - 4),
                (a + 3, b - 4),
                (a + d * 8, b + h),
                (a, b + 2),
            )
            line(img, "#f1deb3", (a, b - 4), (a + d * 5, b + h - 5))
    # Wolf head hanging over the left pauldron
    poly(
        img,
        "#342b30",
        (56, 80),
        (63, 69),
        (65, 59),
        (74, 69),
        (87, 75),
        (85, 89),
        (69, 92),
        (58, 89),
    )
    poly(img, "#ad9781", (56, 80), (69, 68), (81, 77), (72, 82), (65, 83))
    dot(img, RED, 67, 77, 2)
    for i in range(4):
        diamond(img, WHITE, 60 + 4 * i, 85, 1, 3)
    face(img, 109, 80, False, t)
    for i in range(3):
        pg.draw.arc(img, "#bd8b52", (90 + i * 3, 87 + i * 3, 40 - 6 * i, 17), pi, 2 * pi, 2)
    jewel(img, 111, 105, 7)
    diamond(img, EBONY, 111, 105, 2, 6)
    jewel(img, 111, 122, 5)
    diamond(img, EBONY, 111, 122, 2, 5)
    if casting:
        for i in range(3):
            line(
                img,
                "#fe2749",
                (147 + 4 * i, 128),
                (183 + 3 * i, 102 + int(4 * sin(t * 24 + i))),
                3,
            )
            line(
                img,
                WHITE,
                (147 + 4 * i, 127),
                (181 + 3 * i, 101 + int(4 * sin(t * 24 + i))),
            )
        jewel(img, 111, 105, 10)
        diamond(img, EBONY, 111, 105, 3, 9)
    return img

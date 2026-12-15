"""Small articulated pixel sprites. The same poses are used at every scale."""

from math import sin, cos, pi
from settings import pg, surf, poly, line, dot, diamond, WHITE, GOLD
from animations import SCALPS, shaved_head
from regalia import INK, SILVER, BRASS, plate, skull, jewel

# Trim, enamel shadow, enamel, light, mantle, hair, hand prop
COSTUMES = {
    "lion": ("eac68b", "101c28", "163635", "487976", "efe4be", "daa05f", "sword"),
    "sanguinius": ("ffda79", "7f361b", "d7812b", "ffe894", "bf1629", "ffce65", "spear"),
    "ferrus": ("c4844a", "101423", "333041", "6d7380", "282333", "231c2b", "hammer"),
    "fulgrim": ("ffc767", "341557", "7331aa", "c488ed", "c32a4e", "fff0e3", "sabre"),
    "russ": ("e69b4c", "223553", "506b89", "95c5d4", "827267", "ebbc71", "sword"),
    "magnus": ("ffdf76", "89341c", "c66920", "ffe082", "fff0de", "d10a29", "staff"),
    "dorn": ("fff091", "8e4519", "e5932c", "ffe088", "bd1828", "fff4da", "chain"),
    "perturabo": ("db9258", "302b39", "605867", "a2a19a", "85222d", None, "hammer"),
    "khan": ("c3854d", "8e5851", "dfc6a9", "fff0d3", "af1a24", "211822", "sabre"),
    "mortarion": ("c2934d", "655740", "bca567", "ebe4b7", "b8ae72", None, "scythe"),
    "vulkan": ("ffc159", "0c3833", "187039", "79cb68", "f3e5b6", None, "hammer"),
    "corax": ("a2b7c7", "131120", "25253c", "5c6076", "282338", "151126", "talons"),
    "angron": ("ffce71", "7c2d1f", "ac5124", "ed9845", "aa1827", None, "axe"),
    "guilliman": ("ffc96c", "0c2159", "20489f", "6397f2", "d62930", "ecc16e", "flame"),
    "alpharius": ("bcd3ec", "0c3049", "0c607a", "26b4bc", "a8172b", None, "spear"),
}
IRON = (INK, "#434054", "#aac8d5", "#586075", "#8ca3b2", "#f6fbff")
RED = "#d7242d"


def plumage(s, x, y, d, metal, t):
    # Rows of individual flight feathers pivot independently.
    for layer in range(3):
        for i in range(9):
            a = 0.42 + i * 0.21 + 0.10 * sin(t + layer * 0.24)
            r = 93 - layer * 16 - i * 1.5
            tip = (x + cos(a - 1.42) * d * r, y + sin(a - 1.42) * r)
            a1 = (x + 14 * d, y - 26 + 6 * layer + i * 3)
            a2 = (x + 28 * d, y - 15 + 5 * layer + i * 4)
            mid = (tip[0] - d * (13 if metal else 25), tip[1] + (6 if metal else 17))
            if not metal:
                base = (x + cos(a - 1.11) * d * (r - 24), y + sin(a - 1.11) * (r - 24))
                poly(s, "#5d4355", a1, tip, base, a2)
                poly(s, ("#dbbcb1", "#ffe1bd", WHITE)[layer], a1, (tip[0] - d * 2, tip[1] + 3), base, a2)
                mid = base
            poly(s, INK, (x, y + 8), a1, tip, mid, a2)
            poly(
                s,
                ("#27283e", "#464561", "#73758e")[layer] if metal else ("#957285", "#e2c6bb", "#fff4d9")[layer],
                a1,
                (tip[0] - d * 4, tip[1] + 2),
                mid,
                a2,
            )
            line(s, "#8cb2c9" if metal else WHITE, a1, tip, 2 if metal else 1)
    if metal:
        for i, c in enumerate((INK, SILVER, "#434256", INK)):
            dot(s, c, x + 29 * d, y - 14, 15 - 2 * i)
        for i in range(8):
            line(s, "#91abba", (x + 29 * d, y - 14), (x + 29 * d + 8 * cos(i * pi / 4), y - 14 + 8 * sin(i * pi / 4)), 2)


def hand_prop(s, x, y, kind, wind, hit, body, t, reverse=1):
    a = (-1.52 if wind else -0.08 if hit else -0.85) + 0.038 * sin(t)
    if kind == "scythe" and not hit:
        a = -1.24

    def p(i, j=0):
        return x + reverse * (cos(a) * i - sin(a) * j), y + sin(a) * i + cos(a) * j

    length = 69 if kind in ("scythe", "staff", "spear") else 52
    if kind == "talons":
        for i in range(-1, 2):
            poly(
                s,
                SILVER,
                (x, y + i * 6),
                (x + reverse * 26, y - 3 + i * 8),
                (x + reverse * 45, y + 6 + i * 8),
                (x + reverse * 25, y + i * 8 + 2),
            )
        return
    shaft = kind in ("scythe", "spear", "axe", "hammer", "staff")
    for w, c in ((7, INK), (4, "#9d362c"), (1, BRASS)):
        line(s, c, p(-45 if shaft else -17), p(length if shaft else 14), w)
    if kind in ("hammer", "axe"):
        for i, c in enumerate((INK, body[2], body[3], body[4])):
            w = 13 - i
            h = 23 - i
            poly(s, c, p(52 - w, -h), p(52 + w, -h), p(52 + w, h), p(52 - w, h))
        if kind == "axe":
            for d in (-1, 1):
                poly(s, SILVER, p(44, 11 * d), p(65, 13 * d), p(78, 26 * d), p(55, 30 * d), p(32, 23 * d))
                line(s, WHITE, p(78, 26 * d), p(55, 30 * d), 2)
        else:
            for d in (-1, 1):
                for i in (12, 19):
                    line(s, body[2], p(37, i * d), p(66, i * d), 3)
        jewel(s, *p(52), 5)
    elif kind == "scythe":
        poly(s, INK, p(61, 14), p(75, 7), p(80, -17), p(77, -47), p(56, -84), p(61, -42))
        poly(s, "#a6c1a8", p(64, 11), p(72, 7), p(78, -17), p(75, -47), p(56, -84), p(66, -42))
        line(s, WHITE, p(56, -84), p(66, -42), 2)
        line(s, WHITE, p(66, -42), p(64, 10), 2)
        jewel(s, *p(68), 4)
    elif kind == "staff":
        for d in (-1, 1):
            poly(s, GOLD, p(51), p(56, 15 * d), p(84, d * 21), p(65, d * 10), p(68, 0))
        diamond(s, "#ff4abd", *p(72), 6, 9)
    else:
        start = 54 if kind == "spear" else 13
        end = 88 if kind == "spear" else 75
        curve = 14 if kind == "sabre" else 0
        if kind == "flame":
            for i in range(12):
                h = 19 + i * 4
                poly(s, "#f54d14", p(h, -4), p(h + 12, -20 + 9 * sin(i + t * 6)), p(h + 8, 4))
                poly(s, GOLD, p(h, -4), p(h + 10, -12 + 5 * sin(i + t * 6)), p(h + 8, 4))
        if kind == "chain":
            for i in range(11):
                u = 14 + i * 5
                poly(s, WHITE, p(u, 5), p(u + 2, 12), p(u + 6, 5))
        edge = RED if kind == "chain" else WHITE if kind == "flame" else "#e2eeff"
        poly(s, INK, p(start, -8), p(end - 18, -7), p(end + 3, curve), p(end - 14, 8), p(start, 8))
        poly(s, edge, p(start, -6), p(end - 17, -5), p(end, curve), p(end - 15, 6), p(start, 6))
        poly(s, "#8c2630" if kind == "chain" else "#909cb2", p(start, 0), p(end, curve), p(end - 15, 6), p(start, 6))
        line(s, INK, p(start, -16), p(start, 16), 6)
        line(s, body[2], p(start, -15), p(start, 15), 4)
        jewel(s, *p(start), 4)


def render(k, phase, walk, pose):
    t = phase * pi / 12
    s = surf(206, 168)
    trim, shadow, main, hi, cape, hair, weapon = COSTUMES[k]
    trim, shadow, main, hi, cape = ["#" + c for c in (trim, shadow, main, hi, cape)]
    hair = "#" + hair if hair else None
    body = (INK, "#512e31", trim, shadow, main, hi)
    wind = pose in ("wind", "raised", "warn")
    hit = pose in ("strike", "slash", "hit")
    y = 48 + round(1.7 * sin(t)) + (3 if hit else 0)
    x = 91 + (6 if hit else -3 if wind else 0)
    wide = 5 if k in ("vulkan", "perturabo", "ferrus", "dorn", "angron") else 0
    for i in range(8):
        u = x - 28 + i * 7
        v = u - 34 + 7 * sin(t + i * 0.6)
        poly(s, shadow, (u, y + 9), (u + 14, y + 16), (v + 17, 127), (v - 6, 145 - i))
        poly(s, cape, (u, y + 9), (u + 10, y + 24), (v + 11, 127), (v - 4, 141 - i))
        line(s, trim, (v - 4, 141 - i), (v + 11, 127))
    if k in ("sanguinius", "corax"):
        for d in (-1, 1):
            plumage(s, x, y + 24, d, k == "corax", t)
    if k in ("lion", "vulkan", "guilliman", "ferrus", "angron", "perturabo"):
        for r, c in ((27, INK), (25, trim), (22, shadow)):
            pg.draw.circle(s, c, (x, y), r, 3)
        for i in range(7):
            a = pi * (1 + i / 6)
            poly(
                s,
                trim,
                (x + 22 * cos(a - 0.1), y + 22 * sin(a - 0.1)),
                (x + 38 * cos(a), y + 38 * sin(a)),
                (x + 24 * cos(a + 0.1), y + 24 * sin(a + 0.1)),
            )
    if k == "mortarion":
        for i in range(4):
            u = x - 29 - i * 8
            v = y - 19 + 5 * i
            for w, c in ((10, INK), (7, BRASS), (4, shadow)):
                pg.draw.lines(s, c, False, [(x - 24, 90), (u, v + 12), (u - 5, v)], w)
            line(s, WHITE, (u - 9, v + 2), (u, v - 1), 2)
            for n in range(3):
                dot(s, "#a2db44", u + 4 * sin(t * 3 + i) - 6, v - 7 - n * 6, 2)
    if k == "ferrus":
        joints = [(x - 22, y + 21), (x - 47, y - 6), (x - 37, y - 31), (x - 4, y - 34 + 4 * sin(t))]
        for w, c in ((10, INK), (6, trim), (3, shadow)):
            pg.draw.lines(s, c, False, joints, w)
        for u, v in joints:
            dot(s, trim, u, v, 6)
            dot(s, INK, u, v, 3)
        for d in (-1, 1):
            line(s, SILVER, joints[-1], (x + 14, y - 34 + 7 * d), 3)
    for d in (-1, 1):
        a = round(sin(3 * t) * 7 * d) if walk else 0
        u = 91 + 18 * d + a
        v = 135 - abs(a)
        line(s, INK, (x + 11 * d, 89), (u, v), 23)
        plate(s, u, v - 11, 13, 18, body)
        plate(s, u + 2, v - 22, 12, 10, body)
        plate(s, u + 4, v + 3, 16, 9, body)
        line(s, INK, (u - 11, v + 10), (u + 19, v + 10), 3)
        diamond(s, trim, u, v - 21, 3, 6)
    plate(s, x, 79, 25 + wide, 29, body)
    plate(s, x, 69, 32 + wide, 20, body)
    for i in range(-2, 3):
        v = x + i * 7
        end = 112 + 9 * (1 - abs(i) / 2) + 3 * sin(i + t)
        poly(s, INK, (v - 5, 94), (v + 5, 94), (v + 3, end), (v - 4, end + 5))
        poly(s, cape, (v - 4, 95), (v + 4, 95), (v + 1, end), (v - 3, end + 2))
        dot(s, trim, v - 1, end - 2, 2)
    line(s, INK, (x - 22, 93), (x + 22, 93), 7)
    line(s, trim, (x - 22, 91), (x + 22, 91), 2)
    if k in ("angron", "mortarion"):
        skull(s, x, 93)
    else:
        jewel(s, x, 93, 5)
    for d in (-1, 1):
        for i in range(4):
            poly(s, trim, (x, y + 22 + i * 2), (x + d * (23 - i * 4), y + 14 + i * 4), (x + d * 9, y + 29 + i * 2))
    jewel(s, x, y + 25, 5)
    # Faces, wind-blown hair, crown or hood
    skin = {
        "vulkan": "#372332",
        "magnus": "#b93139",
        "mortarion": "#a4a28a",
        "angron": "#b05a3f",
        "corax": "#ece1d9",
        "fulgrim": "#ffdabb",
    }.get(k, "#e8ae81")
    long = k in ("lion", "sanguinius", "russ", "corax", "magnus", "fulgrim")
    if long:
        length, drop = {
            "sanguinius": (42, 36),
            "corax": (55, -19),
            "fulgrim": (78, 22),
            "lion": (31, 18),
            "russ": (30, -3),
            "magnus": (72, -8),
        }[k]
        low = {"magnus": "#780a27", "corax": "#312639", "fulgrim": "#b490ae"}.get(k, "#9f572d")
        for i in range(8):
            v = y - 7 + 4 * i
            u = x - length + 9 * sin(i * 3 + t)
            h = v + drop + 8 * sin(t + i * 0.6)
            a = (x + 5, v - 8)
            b = (x - 19, v - 10)
            m = ((x + u) * 0.5 - 2, v + drop * 0.52 - 8 + 6 * sin(2 * t + i))
            poly(s, low, a, b, m, (u, h), (m[0], m[1] + 14), (x - 10, v + 15))
            poly(s, hair, a, b, m, (u + 4, h), (m[0], m[1] + 10), (x - 8, v + 13))
            line(s, low, (u, h), (m[0], m[1] + 6))
    if k == "khan":
        for i in range(4):
            pg.draw.lines(
                s,
                INK,
                False,
                [
                    (x, y - 9),
                    (x + 4, y - 29),
                    (x - 15, y - 40 + i * 3),
                    (x - 41, y - 30 + 5 * sin(t + i)),
                    (x - 65, y - 37 + i * 5),
                ],
                4,
            )
        line(s, GOLD, (x - 5, y - 21), (x + 6, y - 21), 4)
    if k == "mortarion":
        for d, c in ((18, INK), (16, hi), (13, shadow)):
            poly(s, c, (x - d, y + 11), (x - d + 2, y - 9), (x + 5, y - d - 7), (x + d, y - 8), (x + d, y + 16))
    if k in SCALPS:
        shaved_head(s, k, x + 3, y)
    else:
        dot(s, INK, x + 3, y, 13)
        dot(s, skin, x + 3, y, 11)
        poly(s, skin, (x, y + 1), (x + 16, y + 2), (x + 11, y + 12), (x + 2, y + 11))
    if hair:
        for i in range(7):
            u = x - 10 + i * 3
            line(s, hair, (u, y - 6), (u + (4 if k == "dorn" else -4), y - 11 - (i % 3)), 5)
        if long:
            for i in range(3):
                line(s, hair, (x - 3 - i * 4, y - 7), (x - 9 - i * 3, y + 15 + 4 * i), 4)
    if k in ("guilliman", "sanguinius"):
        for i in range(6):
            diamond(s, "#99b342", x - 10 + i * 3, y - 5 - i, 3, 4)
    if k == "magnus":
        diamond(s, GOLD, x + 6, y - 10, 9, 13)
        diamond(s, "#ff38b3", x + 6, y - 8, 3, 6)
    if k in SCALPS:
        line(s, INK, (x - 1, y - 3), (x + 5, y - 1), 2)
        line(s, INK, (x + 8, y - 1), (x + 12, y - 3), 2)
        for u in (x + 3, x + 10):
            line(s, INK, (u - 2, y), (u + 1, y), 3)
            line(s, WHITE, (u - 1, y), (u, y))
        line(s, SCALPS[k][1], (x + 6, y), (x + 7, y + 4))
        line(s, SCALPS[k][1], (x + 7, y + 4), (x + 9, y + 4))
        line(s, INK, (x + 3, y + 7), (x + 9, y + 7))
        if k == "angron":
            line(s, INK, (x + 3, y + 7), (x + 10, y + 7), 3)
            line(s, WHITE, (x + 4, y + 6), (x + 9, y + 6))
    else:
        for u in ([x + 7] if k == "magnus" else [x + 3, x + 12]):
            line(s, INK, (u - 2, y - 2), (u + 2, y), 2)
            line(s, RED if k == "vulkan" else "#ffc5fe" if k == "magnus" else WHITE, (u - 1, y + 1), (u + 1, y + 1), 2)
        line(s, INK, (x + 5, y + 7), (x + 11, y + 7))
        if k not in ("vulkan", "mortarion"):
            line(s, "#874337", (x + 7, y + 4), (x + 10, y + 4))
            line(s, INK, (x - 1, y - 3), (x + 5, y - 1), 2)
            line(s, INK, (x + 10, y - 1), (x + 14, y - 3), 2)
    if long:
        for i in range(3):
            poly(s, hair, (x - 11 + i * 4, y - 8), (x - 6 + i * 4, y - 9), (x - 14 + i * 6, y + 14 + i * 4))
    if k == "russ":
        for i in (0, 1):
            diamond(s, WHITE, x + 5 + 5 * i, y + 8, 1, 3)
    if k == "khan":
        pg.draw.lines(s, RED, False, [(x + 12, y - 11), (x + 6, y - 5), (x + 10, y - 5), (x + 3, y + 4)], 2)
        line(s, INK, (x + 1, y + 6), (x + 11, y + 5), 2)
    if k in ("khan", "lion", "russ"):
        poly(s, hair, (x - 4, y + 2), (x + 4, y + 9), (x + 12, y + 9), (x + 7, y + 16), (x - 2, y + 10))
    if k == "mortarion":
        line(s, INK, (x - 3, y + 8), (x + 15, y + 8), 8)
        for i in range(5):
            line(s, "#acfa48", (x + i * 3, y + 6), (x + i * 3, y + 10))
    if k == "alpharius":
        pg.draw.lines(s, main, False, [(x - 5, y + 5), (x - 2, y), (x - 5, y - 4), (x - 2, y - 8), (x + 1, y - 7)], 2)
        line(s, main, (x - 5, y - 4), (x + 1, y - 4))
    if k == "vulkan":
        for u in (x + 3, x + 10):
            line(s, "#ef2221", (u - 2, y + 1), (u + 1, y + 1), 3)
            dot(s, "#ffdb56", u, y + 1)
        line(s, "#24131e", (x + 7, y + 4), (x + 9, y + 4))
    for d in (-1, 1):
        u = x + d * (27 + wide)
        v = y + 17
        handx = u + (15 if d > 0 else 0) + (13 if hit else -6 if wind else 0)
        handy = y + (27 if wind else 32 if hit else 45) + (6 if d < 0 else 0)
        line(s, INK, (u, v), (handx, handy), 21)
        line(s, skin if k == "angron" else main, (u, v), (handx, handy), 16)
        gauntlet = IRON if k == "ferrus" else body
        plate(s, handx - 4, handy - 8, 12, 14, gauntlet)
        plate(s, u, v, 20 + wide, 18, body)
        if k in ("russ", "khan"):
            for i in range(7):
                diamond(s, "#b89678" if i % 2 else WHITE, u - 12 + i * 4, v - 10 + sin(i) * 3, 5, 8)
            if k == "russ":
                for n in range(8):
                    dot(s, GOLD, x - 11 - d * 2 * sin(n) - 12 * (d < 0), y + 9 + 4 * n, 3)
                skull(s, u, v + 3)
        if k in ("dorn", "lion", "fulgrim", "vulkan"):
            for i in range(4):
                poly(
                    s,
                    RED if k == "lion" else trim,
                    (u, v + i * 2),
                    (u + d * (25 - i * 4), v + i * 5 - 19),
                    (u + d * 9, v + i * 2 + 2),
                )
            jewel(s, u, v + 4, 4)
        if k == "guilliman":
            pg.draw.arc(s, WHITE, (u - 8, v - 10, 16, 16), -0.7, pi + 1, 3)
            for j in (-1, 1):
                line(s, WHITE, (u + j * 4, v + 5), (u + j * 10, v + 5), 3)
        if k == "alpharius":
            for n in range(4):
                for m in range(4):
                    a = u - 12 + 7 * n + (m % 2) * 3
                    b = v - 9 + m * 5
                    pg.draw.lines(s, hi, False, [(a, b), (a + 3, b + 3), (a + 6, b)])
            for i in range(3):
                poly(
                    s,
                    "#4dab83",
                    (u, v - 8),
                    (u + 7 * d, v - 24 - i * 3),
                    (u + 19 * d, v - 21 + i * 4),
                    (u + 8 * d, v - 17 + i * 3),
                )
        if k == "perturabo":
            for i in range(5):
                a = u - 18 + 8 * i
                poly(s, GOLD if i % 2 else INK, (a, v - 6), (a + 8, v - 6), (a + 3, v + 6), (a - 5, v + 6))
            for i in (-1, 0, 1):
                poly(s, SILVER, (u + i * 12 - 4, v - 13), (u + i * 15, v - 30), (u + i * 12 + 4, v - 13))
        if k in ("angron", "ferrus"):
            for i in range(13):
                dot(s, SILVER, u + i * d, v + 5 + i * 4, 2)
                dot(s, INK, u + i * d, v + 5 + i * 4, 1)
            if k == "angron":
                skull(s, u, v)
        if k == "magnus":
            poly(
                s,
                WHITE,
                (x + d * 9, y + 29),
                (u, y + 17),
                (u + d * 7, y - 19),
                (u + d * 10, y + 19),
                (x + d * 14, y + 36),
            )
            diamond(s, "#4ffffa", x + d * 13, 104, 3, 7)
        if k == "sanguinius":
            for i in range(3):
                jewel(s, u - 8 + 8 * i, v - 4 + 4 * (i % 2), 4)
        if d > 0 or weapon in ("axe", "talons"):
            hand_prop(s, handx, handy, weapon, wind, hit, body, t, d)
        plate(s, handx, handy, 12 if k == "guilliman" else 10, 10, gauntlet)
    return s

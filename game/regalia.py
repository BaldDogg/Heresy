"""Articulated armour, cloaks and heraldry based on the two supplied portraits."""

from math import sin, cos, pi
from functools import lru_cache
from settings import pg, surf, middle, line, poly, dot, diamond, WHITE, GOLD
from animations import jewel, shaved_head

INK = "#100e20"
SILVER = "#bdeaff"
BRASS = "#dca05b"


def skull(s, x, y, k=1):
    for off, col in [(1, INK), (0, "#ceaf8a")]:
        dot(s, col, x, y, 4 * k + off)
        pg.draw.rect(s, col, (x - 2 * k - off, y, 4 * k + 2 * off, 6 * k + off))
    for d in (-1, 1):
        dot(s, INK, x + 2 * k * d, y, k)
    line(s, INK, (x, y + 2 * k), (x, y + 3 * k))
    line(s, WHITE, (x - 2 * k, y - 2 * k), (x, y - 3 * k))


def plate(s, x, y, w, h, colors):
    for i, c in enumerate(colors):
        a, b = w - i, h - i
        poly(
            s,
            c,
            (x - a, y - 2),
            (x - int(a * 0.72), y - b + 3),
            (x + 3, y - b),
            (x + a - 3, y - b // 2),
            (x + a, y + 3),
            (x + a // 2, y + b - 1),
            (x - 3, y + b),
            (x - a + 2, y + b // 2),
        )
    line(s, colors[2], (x - w + 2, y + 2), (x + w - 1, y + 4), 2)
    line(s, colors[-1], (x - w + 5, y - 3), (x - 1, y - h + 3), 2)
    for d in (-1, 1):
        dot(s, WHITE, x + d * (w - 5), y + 3, 1)
    poly(s, colors[3], (x + 2, y - h + 3), (x + w - 4, y), (x + 4, y + 1))


@lru_cache(144)
def sprite(key, phase, walk, pose):
    if key not in ("curze", "lorgar"):
        from panoply import render

        return render(key, phase, walk, pose)
    t = phase * 2 * pi / 24
    night = key == "curze"
    body = (
        (INK, "#473141", "#c49066", "#142047", "#293d6a", "#7ab4db")
        if night
        else (INK, "#553025", BRASS, "#564331", "#94806a", "#ffeac0")
    )
    c = surf(206, 168)
    high = pose in ("wind", "warn", "raised")
    hit = pose in ("hit", "strike", "slash")
    y = 51 + round(1.7 * sin(t))
    # Cape and mobile greaves
    for i in range(7):
        x = 68 + i * 8
        trail = x - 28 + round(7 * sin(t + i))
        poly(c, INK, (x, y + 8), (x + 15, y + 16), (trail + 11, 133), (trail, 145 + i % 3 * 3))
        poly(c, "#29162c" if night else "#80242b", (x + 1, y + 16), (x + 10, y + 28), (trail + 7, 130), (trail, 141))
        line(c, "#49314b" if night else "#d4502e", (x + 2, y + 28), (trail - 1, 138))
    for d in (-1, 1):
        step = round(sin(t * 3) * 6 * d) if walk else 0
        x = 91 + 18 * d + step
        line(c, INK, (91 + d * 11, 92), (x, 127), 19)
        plate(c, x, 121 - abs(step), 12, 19, body)
        plate(c, x, 108 - abs(step), 13, 10, body)
        plate(c, x + 3, 137 - max(0, step), 15, 8, body)
        if night:
            skull(c, x, 107 - abs(step))
        else:
            diamond(c, BRASS, x, 108 - abs(step), 4, 7)
    plate(c, 90, y + 29, 31, 34, body)
    if not night:
        # Split parchment tabard with fine script
        for d in (-1, 1):
            poly(c, INK, (86, 91), (101, 91), (99 + d * 10, 131), (87 + d * 8, 136))
            poly(c, "#e3bf82", (87, 93), (98, 94), (98 + d * 10, 129), (89 + d * 8, 132))
            for j in range(10):
                a = 90 + int(j * d * 0.84)
                line(c, "#916837", (a, 99 + 3 * j), (a + 5 - j % 3, 99 + 3 * j))
    for i in range(4):
        for d in (-1, 1):
            x = 93 + d * (22 - i * 3)
            line(c, INK, (93, y + 26 + 4 * i), (x, y + 19 + 5 * i), 5)
            line(c, "#ecdfba" if night else BRASS, (93, y + 25 + 4 * i), (x, y + 18 + 5 * i), 2)
    plate(c, 94, y + 45, 21, 8, body)
    skull(c, 94, y + 45)
    # Shoulder rims and rack of spikes / burning book
    if night:
        for i in range(9):
            x = 47 + 11 * i
            h = y - 14 - abs(4 - i) * 3
            poly(c, INK, (x - 3, y + 7), (x - 4, h), (x + 6, y + 14))
            line(c, "#867787", (x - 3, h + 2), (x + 1, y))
    else:
        line(c, INK, (66, y - 11), (66, y + 4), 6)
        line(c, BRASS, (66, y - 11), (66, y + 4), 2)
        for i in range(10):
            x = 47 + 4 * i
            for k, col in [(0, "#f95220"), (7, "#ffbe31"), (11, WHITE)]:
                poly(
                    c,
                    col,
                    (x - 6, y - 11),
                    (x + int(4 * sin(i + t * 2)), y - 35 + int(sin(t + i) * 6) + k),
                    (x + 4, y - 8),
                )
        for d in (-1, 1):
            for a, col in [(0, INK), (2, BRASS), (4, "#fff3c2")]:
                poly(c, col, (66, y - 24 + a), (66 + d * (17 - a), y - 27 + a), (66 + d * (17 - a), y - 12), (66, y - 8))
    # Faces are drawn in three-quarter view
    x = 96
    if night:
        dot(c, INK, x - 4, y - 1, 18)
        for i in range(7):
            a = 53 + round(7 * sin(t + i * 0.4))
            poly(c, INK, (x - 7, y - 14 + i * 3), (a, y + 2 * i + 6), (a + 16, y + i * 4 + 7), (x + 5, y + 9))
            line(c, "#323043", (x - 10, y - 10 + 3 * i), (a + 3, y + i * 4 + 8))
    if night:
        dot(c, INK, x, y - 1, 12)
        dot(c, "#aab1b7", x, y - 1, 10)
        dot(c, "#e3e5d7", x + 3, y - 3, 7)
        poly(c, "#aab1b7", (x - 7, y), (x + 9, y - 2), (x + 8, y + 9), (x + 2, y + 13), (x - 5, y + 8))
    else:
        shaved_head(c, "lorgar", x, y)
    for d in [-1, 1]:
        a = x + 3 + 4 * d
        line(c, INK, (a - 3 * d, y + 1), (a + 2 * d, y - 1), 3)
        dot(c, "#080617" if night else GOLD, a, y + 1, 1)
    line(c, INK, (x + 4, y + 2), (x + 5, y + 5))
    line(c, INK, (x, y + 8), (x + 6, y + 8))
    if night:
        for i in (-8, -5, 7, 10):
            poly(c, INK, (x + i - 5, y - 12), (x + i, y - 16), (x + i + 1, y + 6 + abs(i)))
        skull(c, 93, y + 19, 2)
    else:
        for i in range(3):
            line(c, "#813323", (x - 8, y - 5 + i * 2), (x - 3 - i, y - 5 + i * 2))
            dot(c, GOLD, x - 5 - i, y - 5 + i * 2)
        jewel(c, 94, y + 21, 6)
    for d in (-1, 1):
        a = 91 + 32 * d
        plate(c, a, y + 10, 20, 18, body)
        if night:
            for j in range(3):
                poly(c, "#8b2036", (a, y + 5), (a + d * (18 + j * 2), y - 5 + j * 5), (a + d * 10, y + 11 + j * 2))
            skull(c, a, y + 6)
            for j in range(2):
                px = a + 8 * j
                pg.draw.lines(c, SILVER, False, [(px, y - 3), (px - 3, y + 5), (px + 2, y + 8), (px - 5, y + 18)])
        else:
            for j in range(5):
                line(c, WHITE, (a + d * 2, y + 10), (a + d * (15 - j), y - 7 + j * 3), 2)
            jewel(c, a, y + 6, 3)
    if night:
        for d in (1, -1):
            x = 91 + 32 * d
            ax = x + (38 if hit else 15)
            ay = y + (10 if high else 20 if hit else 39)
            line(c, INK, (x, y + 24), (ax, ay), 17)
            plate(c, ax, ay, 12, 11, body)
            for k in range(4):
                v = ay + k * 4 - 7
                pts = [(ax + 6, v), (ax + 23, v - 4), (ax + 37, v - 26 if high else v + 5)]
                pg.draw.lines(c, INK, False, pts, 4)
                pg.draw.lines(c, SILVER, False, pts, 2)
                line(c, WHITE, pts[1], pts[2])
    else:
        # A two-handed, flanged crozius and suspended censer.
        angle = -1.13 if high else -0.03 if hit else -0.52

        def at(length, off=0):
            return round((111 if high else 101) + length * cos(angle) - off * sin(angle)), round(
                y + 40 + length * sin(angle) + off * cos(angle)
            )

        for size, col in [(8, INK), (5, "#843d29"), (2, BRASS)]:
            line(c, col, at(-55), at(59), size)
        for a in range(-48, 49, 10):
            line(c, GOLD, at(a, -3), at(a, 3), 2)
        for a in (-24, 18):
            plate(c, *at(a), 11, 9, body)
        x, m = at(63)
        for j in range(9):
            v = pi * 2 * j / 9
            poly(c, BRASS, (x - 5, m - 5), (x + 22 * cos(v), m + 22 * sin(v)), (x + 6, m + 6))
        plate(c, x, m, 14, 14, body)
        jewel(c, x, m, 5)
        x, m = at(39)
        for j in range(8):
            dot(c, BRASS, x + int(j * sin(t)), m + 3 * j, 1)
        diamond(c, GOLD, x + int(8 * sin(t)), m + 26, 6, 9)
    return c


def champion(s, key, x, y, t, z, face, walk=False, pose="idle", hurt=False):
    if key == "leto":
        from atreides import draw_leto
        return draw_leto(s, x, y, t, z, face, walk, pose, hurt)
    img = sprite(key, int(t * 16) % 24, walk, pose)
    if hurt:
        img = img.copy()
        img.fill((130, 60, 55, 0), special_flags=pg.BLEND_RGBA_ADD)
    if face < 0:
        img = pg.transform.flip(img, True, False)
    middle(s, pg.transform.scale_by(img, 0.84 * z), x + 10 * face * z, y)

"""Frame-directed interludes. The combat clock stays frozen while these play."""

from math import sin, cos, pi
from functools import lru_cache
from settings import (
    W,
    H,
    G,
    ROOT,
    INK,
    WHITE,
    GOLD,
    CYAN,
    RED,
    pg,
    clamp,
    surf,
    poly,
    line,
    dot,
    diamond,
    middle,
)
from animations import king, horus, mouth, segment
from background import ship
from interface import text, frame, ornament
from warmaster import VIOLET

NAMES = {"worm": "ШАЙ-ХУЛУД", "emperor": "ИМПЕРАТОР ЧЕЛОВЕЧЕСТВА", "horus": "ХОРУС"}
COLORS = {"worm": CYAN, "emperor": GOLD, "horus": VIOLET}
MOVES = {"worm": "ВЕЛИКИЙ ГЛОТОК", "emperor": "СУД ИМПЕРАТОРА", "horus": "ОКО УЖАСА"}
from legions import PROFILES
from regalia import champion
from echoes import ECHO, duel
for key, data in PROFILES.items():
    NAMES[key]=data[0].upper()
    COLORS[key]=data[4]
    MOVES[key]=data[5]

LENGTH = {"intro": 420, "arrival": 300, "finish": 342}
CUES = {
    "intro": {
        1: "flyby",
        88: "phase",
        188: "jump",
        225: "dig",
        301: "strike",
        380: "rupture",
    },
    "arrival": {1: "eclipse", 54: "pulse", 91: "rupture", 210: "phase", 258: "strike"},
    "finish": {
        1: "eclipse",
        61: "pulse",
        90: "flyby",
        132: "jump",
        210: "rupture",
        252: "phase",
    },
}
BLACK = "#0d071a"


def smooth(x):
    k = clamp(x, 0, 1)
    return k * k * (3 - 2 * k)


def tint(s, color, a):
    img = surf()
    img.fill((*pg.Color(color)[:3], int(clamp(a, 0, 255))))
    s.blit(img, (0, 0))


def sparks(s, x, y, t, n, color, origin=0):
    for i in range(n):
        a = i * 2.39
        k = ((t * 1.35 + i * 0.327) % 1) if not origin else min(1, max(0, t))
        r = k * (90 + (i * 77) % 250)
        u, v = cos(a), sin(a) * 0.67
        line(
            s,
            WHITE if i % 4 == 0 else color,
            (x + u * r, y + v * r),
            (x + u * (r + 7 + i % 29), y + v * (r + 7 + i % 29)),
            1 + i % 2,
        )


def portal(s, x, y, r, t):
    r = int(r)
    if r < 2:
        return
    for i, c in [(4, "#622051"), (2, VIOLET), (0, INK), (-5, "#4e1546"), (-11, BLACK)]:
        dot(s, c, x, y, max(1, r + i))
    for j in range(3):
        pts = []
        for i in range(72):
            a = pi * i / 36 + j * 0.1
            q = r * (0.84 + 0.08 * sin(i * 1.7 + t * 9 + j) + 0.08 * cos(4 * a + t))
            pts.append((x + cos(a) * q, y + sin(a) * q))
        pg.draw.lines(s, (RED, VIOLET, WHITE)[j], True, pts, 1)
    for i in range(12):
        a = i * pi / 6 + t * 0.43
        line(
            s,
            VIOLET,
            (x + cos(a) * r, y + sin(a) * r),
            (x + cos(a) * (r + 14), y + sin(a) * (r + 14)),
            2,
        )
    for c, k in [("#8b003d", 0.79), (RED, 0.68), (GOLD, 0.55)]:
        poly(
            s,
            c,
            (x - r * k, y),
            (x, y - r * k * 0.48),
            (x + r * k, y),
            (x, y + r * k * 0.48),
        )
    diamond(s, BLACK, x, y, r * 0.115, r * 0.36)


def actor(s, key, x, y, t, z=1, face=1, pose="idle"):
    if z < 0.04:
        return
    if key in PROFILES:
        champion(s,key,x,y,t,z,face,pose=pose)
    elif key == "worm":
        for i in range(9, 0, -1):
            segment(
                s,
                x - face * i * 13 * z,
                y + z * (i * i * 0.91 + sin(t * 5 - i * 0.36) * 5),
                (-1 if face == 1 else 1) * i * 5 + (180 if face < 0 else 0),
                i,
                z,
            )
        mouth(s, x, y, t, face, 7, pose == "strike", z)
    elif key == "emperor":
        king(s, x, y, t, face, pose, 3, False, z)
    else:
        horus(s, x, y, t, z, face, False, pose != "idle")


def splash(s, key, t, face=1):
    tint(s, BLACK, 145)
    c = COLORS[key]
    x = 210 if face == 1 else 427
    if key == "leto":
        x -= 46 * face
    sparks(s, x, 181, t, 94, c)
    for i in range(20):
        h = 47 + i * 14
        a = int((t * 203 + i * 143) % 820) - 130
        line(s, c, (a, h), (a + i * 6, h - 9))
    actor(
        s,
        key,
        x,
        208 + 6 * sin(4 * t),
        t,
        2.25 + 0.39 * t,
        face,
        "strike" if key != "emperor" else "menu",
    )


def opening(s, j, t):
    if j < 88:
        q = j / 88
        tint(s, BLACK, 90 * (1 - q))
        for i in range(7):
            x = 470 - i * 49 - 60 * q
            ship(s, x, 97 + i % 3 * 23, 0.5 + 0.18 * i, INK)
        ship(s, 592 - 486 * q, 135 + 30 * q, 4.6, BLACK)
        for i in range(13):
            x = 64 + i * 44
            y = 65 + (j * 2 + i * 19) % 180
            line(s, GOLD, (x, y), (x + 9, y - 22))
        tint(s, BLACK, 245 * (1 - smooth(j / 21)))
    elif j < 188:
        q = (j - 88) / 100
        tint(s, INK, 90)
        sparks(s, 417, 160, t, 58, GOLD)
        king(
            s,
            428 - 33 * q,
            210 + 5 * sin(t * 4),
            t,
            -1,
            "menu",
            3,
            False,
            2.2 + 0.49 * q,
        )
        for i in range(17):
            diamond(s, GOLD, 85 + i * 30, (i * 39 - 93 * t) % 310, 1, 3)
    elif j < 301:
        q = (j - 188) / 113
        x = 88 + 157 * smooth(q * 1.7)
        y = 363 - 186 * smooth(q * 2.8) + 8 * sin(t * 7)
        actor(s, "worm", x, y, t, 2.14 + 0.57 * q, 1, "strike" if q > 0.4 else "idle")
        for i in range(97):
            k = (q * 2.2 + i * 0.097) % 1
            u = 160 + sin(i * 7) * k * 328
            v = G - k * (1 - k) * (255 + 270 * cos(i * 0.1))
            dot(s, GOLD if i % 2 else WHITE, u, v, 1 + i % 3)
    else:
        versus(s, t, smooth((j - 301) / 34))
    if j in range(88, 97) or j in range(188, 197) or j in range(301, 310):
        tint(s, WHITE, 135 * (1 - (j - max(v for v in (88, 188, 301) if v <= j)) / 9))


def versus(s, t, q):
    for side in (-1, 1):
        col = CYAN if side < 0 else GOLD
        a = 320 - side * 62
        b = 320 + side * 62
        r = 320 + 320 * side
        layer = surf()
        poly(layer, (*pg.Color(col)[:3], 95), (r, 0), (382, 0), (258, H), (r, H))
        s.blit(layer, (0, 0))
        for n in range(24):
            x = 320 + side * (91 + (n * 51 - t * 298) % 249)
            y = (n * 43) % 276 + 38
            line(s, col, (x, y), (x + side * (18 + n * 2), y - 6))
    actor(s, "worm", -88 + 260 * q, 180, t, 2.38, 1, "strike")
    actor(s, "emperor", 735 - 269 * q, 193, t, 2.35, -1, "menu")
    line(s, BLACK, (382, 0), (258, H), 15)
    line(s, WHITE, (382, 0), (258, H), 3)
    diamond(s, BLACK, 320, 180, 52, 61)
    diamond(s, GOLD, 320, 180, 46, 55)
    diamond(s, INK, 320, 180, 43, 52)


def arrival(s, j, t):
    tint(s, "#26072d", 150)
    if j < 208:
        portal(s, 320, 143, (102 + 3 * sin(6 * t)) * smooth(j / 50), t)
        sparks(s, 320, 143, t, 75, VIOLET)
        actor(s, "worm", 100, 241, t, 1.05)
        actor(s, "emperor", 532, 230, t, 1.06, -1)
        u = smooth((j - 34) / 57)
        y = -101 + 305 * u
        if j > 91:
            y += sin(t * 8) * 2
        if j > 34:
            horus(s, 320, y, t, 1.53, 1, False, j > 153)
        if 91 <= j < 135:
            q = (j - 91) / 44
            pg.draw.ellipse(s, VIOLET, (320 - 272 * q, G - 33 * q, 544 * q + 1, 55 * q + 1), 3)
            sparks(s, 320, G, q, 80, RED, 1)
    else:
        splash(s, "horus", (j - 208) / 92)
    if 91 <= j < 102:
        tint(s, WHITE, (102 - j) * 14)


def finish(s, winner, victim, j, t):
    c = COLORS[winner]
    if j >= 258:
        splash(s, winner, (j - 258) / 84, -1)
        return
    if j < 90:
        splash(s, winner, j / 90)
        return
    if winner == "leto" or (victim == "leto" and (winner, victim) in ECHO):
        from atreides import finale
        finale(s, winner, victim, j, t)
        return
    if (winner,victim) in ECHO or winner in PROFILES:
        duel(s,winner,victim,j,t)
        return
    tint(s, BLACK, 125)
    q = smooth((j - 126) / 81)
    hit = clamp((j - 210) / 50, 0, 1)
    if winner == "worm":
        x = 370
        y = 430 - 265 * smooth((j - 130) / 73) + 125 * hit
        for i in range(9, 0, -1):
            segment(s, x + 8 * sin(i * 0.5 + t * 4), y + 25 * i, -90, i, 1.98)
        mouth(s, x, y, t, 1, 90, j < 222, 2.13)
        if j < 210:
            actor(
                s,
                victim,
                x,
                211 - 73 * q,
                t,
                1.38 * (1 - smooth((j - 161) / 49)),
                -1,
                "wind",
            )
        if j < 217:
            for i in range(88):
                k = ((j - 90) * 0.013 + i * 0.21) % 1
                dot(s, GOLD, x + sin(i * 8) * k * 290, G - 590 * k * (1 - k), 1 + i % 3)
        if 202 < j < 249:
            for r in range(42, 0, -6):
                dot(s, GOLD if r > 22 else WHITE, x, y - 28, int(r * (249 - j) / 48))
    elif winner == "emperor":
        king(
            s,
            168 + 94 * q,
            200 - 65 * sin(q * pi),
            t,
            1,
            "raised" if j < 195 else "slash",
            3,
            False,
            1.6,
        )
        if j < 210:
            s.set_clip((0, 0, W, G))
            actor(s, victim, 429, 213, t, 1.35, -1)
            s.set_clip(None)
        if 111 < j < 228:
            for i in range(14):
                a = t * 3 + i * pi / 7
                line(
                    s,
                    GOLD,
                    (425 + cos(a) * 119, 174 + sin(a) * 119),
                    (425 + cos(a) * 135, 174 + sin(a) * 135),
                    3,
                )
            for w, col in [(1, "#ff4532"), (0.8, GOLD), (0.58, WHITE)]:
                width = round((4 + 122 * smooth((j - 193) / 17)) * (1 - smooth((j - 212) / 16)) * w)
                if width:
                    poly(
                        s,
                        col,
                        (478 - width, 0),
                        (478 + width, 0),
                        (403 + width, 283),
                        (403 - width, 283),
                    )
            if j > 198:
                line(s, WHITE, (85, 269), (605, 85), 4)
    else:
        portal(s, 418, 174, (126 + 6 * sin(11 * t)) * (1 - hit), t)
        horus(s, 170, 196, t, 1.6, 1, False, True)
        if j < 210:
            s.set_clip((0, 0, W, G))
            actor(
                s,
                victim,
                366 + 52 * q,
                223 - q * 49,
                t,
                1.38 * (1 - smooth((j - 162) / 48)),
                -1,
            )
            s.set_clip(None)
        if 133 < j < 223:
            for i in range(3):
                pts = [(217 + k * 12, 194 + 7 * i + sin(k * 93 + t * 43) * 14 - 2 * k) for k in range(18)]
                pg.draw.lines(s, VIOLET, False, pts, 6)
                pg.draw.lines(s, WHITE, False, pts, 1)
    if j >= 210:
        sparks(s, 402, 173, hit, 120, c, 1)
        tint(s, WHITE, 218 * (1 - smooth(hit * 4)))


def draw(s, f):
    j = f.cut
    t = j / 60
    if f.scene == "intro":
        if f.expanded or ("horus" in f.pair and not f.direct):
            tint(s, "#280e35", 110)
            for i, key in enumerate(f.pair):
                face = 1 - 2*i
                x = 320 - face * (156 + 200*(1-smooth(j/65)))
                actor(s, key, x, 193, t, 1.77, face, "wind")
                sparks(s, x, 242, t, 25, COLORS[key])
            if j < 20:
                tint(s, WHITE, 180 - j * 9)
        else:
            opening(s, j, t)
    elif f.scene == "arrival":
        if f.expanded:
            extra=next(k for k in ("horus","emperor","worm") if k not in f.pair)
            for i,key in enumerate(f.pair):
                actor(s,key,111+418*i,212,t,1.21,1-2*i,"wind")
            portal(s,320,171,140*smooth(j/90),t)
            actor(s,extra,320,187-280*(1-smooth((j-55)/105)),t,1.9,1,"strike")
            sparks(s,320,225,t,80,COLORS[extra])
        else:
            arrival(s, j, t)
    elif f.scene == "finish":
        finish(s, f.winner, f.victim, j, t)
    f.fx.draw(s)


def text_width(title):
    from interface import font
    return font(23).size(title)[0]//2+24


def overlay(s, f):
    j = f.cut
    for y in (0, 622):
        pg.draw.rect(s, BLACK, (0, y, 1280, 98))
    caption = ""
    color = GOLD
    if f.scene == "intro":
        top = "АРРАКИС    /    ОРБИТА" if j < 88 else "ВЫСАДКА ИМПЕРИУМА"
        if j < 88:
            caption = "Местная фауна не ответила на ультиматум."
        elif j < 188:
            caption = "Император: «Эта планета принадлежит человечеству!»"
        elif j < 301:
            caption = "Шай-Хулуд: «ГРРРРРРРРРРР!»"
        else:
            top = "ДУЭЛЬ"
            text(s, "VS", 640, 357, 56, WHITE)
            caption = "ШАЙ-ХУЛУД     ×     ИМПЕРАТОР ЧЕЛОВЕЧЕСТВА" if j < 380 else "В БОЙ!"
        if f.expanded or ("horus" in f.pair and not f.direct):
            top = "ДУЭЛЬ   /   АРРАКИС"
            text(s, "VS", 640, 357, 56, WHITE)
            caption = "    ×    ".join("ЛЕТО II АТРЕЙДЕС" if k == "leto" else NAMES[k] for k in f.pair)
        elif f.direct and j >= 301:
            caption = "ТРОЕ НА АРЕНЕ"
    elif f.scene == "arrival":
        top = "СБОЙ СВЯЗИ    /    ТРЕТИЙ СИГНАЛ"
        color = VIOLET
        if f.expanded:
            extra=next(k for k in ("horus","emperor","worm") if k not in f.pair)
            caption="На арену выходит "+NAMES[extra]+"!" if j<175 else "Трое на арене. Останется только один."
        elif j < 91:
            caption = "Обнаружен разрыв в пространстве."
        elif j < 208:
            caption = "Хорус: «Батя, ты чем занят вообще?»"
        else:
            text(s, "ЕРЕСЬ", 963, 299, 74, WHITE)
            text(s, "ХОРУСА", 963, 383, 74, VIOLET)
            caption = "Трое на арене. Останется только один."
    else:
        top = "ФАТАЛИТИ"
        color = COLORS[f.winner]
        caption = MOVES[f.winner]
        if (f.winner,f.victim) in ECHO:
            place,_,line_text,ending=ECHO[f.winner,f.victim]
            top=place+"    /    ИНАЯ ИСТОРИЯ"
            caption = "«"+line_text+"»" if j<258 else ending
        if j < 90:
            text(s, "ФАТАЛИТИ", 943, 342, 58, color)
            text(s, MOVES[f.winner], 943, 406, 30)
            caption = NAMES[f.winner]
        if j >= 258:
            text(s, "ПОБЕДИТЕЛЬ", 315, 312, 29, color)
            name = NAMES[f.winner]
            if f.winner == "emperor":
                text(s, "ИМПЕРАТОР", 315, 378, 48)
                text(s, "ЧЕЛОВЕЧЕСТВА", 315, 433, 42)
            else:
                text(s, name, 315, 391, 58)
    text(s, top, 640, 49, 23, color)
    ornament(s, 640, 48, max(238,text_width(top)), color)
    text(s, caption, 640, 661, 29, WHITE)
    text(s, "Enter   •   пропустить", 640, 701, 15, "#baaac4")


def advance(f):
    f.cut += 1
    f.fx.tick()
    cue = CUES[f.scene].get(f.cut)
    if cue:
        f.fx.audio.play(cue)
    if f.scene == "finish" and f.cut == 210:
        f.fx.shake = 6
        f.fx.burst(
            402,
            175,
            96,
            "ice" if f.winner == "worm" else "gold" if f.winner == "emperor" else "hit",
            1.8,
        )
        f.fx.audio.play({"worm": "crunch", "emperor": "strike", "horus": "wave", "curze":"strike"}.get(f.winner,"pulse"))
    if f.scene == "arrival" and f.cut == 91:
        f.fx.shake = 5
        f.fx.burst(320, G, 99, force=2)
    short = f.scene == "intro" and (f.expanded or ("horus" in f.pair and not f.direct))
    if f.cut >= (144 if short else LENGTH[f.scene]):
        f.skip()


@lru_cache(None)
def portrait():
    return pg.image.load(str(ROOT / "assets" / "colleague.png")).convert()


def notice(s, f):
    if not f.slow:
        return
    x = 24 if f.p.x + f.b.x >= 640 else 824
    y = 154
    frame(s, x, y, 432, 115, "#20162e", "#ff9974", 8)
    s.blit(portrait(), (x + 10, y + 10))
    text(s, "РАБОЧИЙ ЧАТ", x + 119, y + 21, 15, GOLD, "left")
    text(s, "Ребят, займитесь работой,", x + 119, y + 47, 19, WHITE, "left")
    text(s, "пожалуйста.", x + 119, y + 69, 19, WHITE, "left")
    text(
        s,
        ("ОБА ИГРОКА" if f.duel else "СКОРОСТЬ") + "   −40%     " + f"{f.slow/60:.1f}".replace(".", ",") + " с",
        x + 119,
        y + 92,
        16,
        "#ff9679",
        "left",
    )
    line(s, RED, (x + 10, y + 108), (x + 10 + round(410 * f.slow / 240), y + 108), 3)

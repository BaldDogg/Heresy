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
    dot,
    line,
    middle,
    pg,
    poly,
    surf,
)
from emperor import WARN
from legions import SIDES, TITLES, PROFILES, HP, BIND, MOVES as SKILLS
from background import mix


def roster_pages(sides):
    """Keep the original four pages and the wire order independent."""
    pages = [sides[i:i+5] for i in range(0,20,5)]
    for i, key in enumerate(sides[20:]):
        if i < 4:
            pages[i] += (key,)
        elif (i-4) % 6 == 0:
            pages.append((key,))
        else:
            pages[-1] += (key,)
    return tuple(pages)


PAGES = roster_pages(SIDES)
SETUP_ROWS = ((0,1,7,12,13,18),(2,3,11),(8,9,10,14,15,19),(4,5,6))
SLOTS = SETUP_ROWS[0]+SETUP_ROWS[2]


def setup_rows(page):
    n = len(PAGES[page])
    top, modes, bottom, start = SETUP_ROWS
    return top[:n], modes, bottom[:n], start


def selection_at(index):
    row = 0 if index in SETUP_ROWS[0] else 2
    return row,SETUP_ROWS[row].index(index)


def fighter_count(n):
    label = "БОЙЦОВ"
    if n % 100 not in range(11, 15):
        if n % 10 == 1:
            label = "БОЕЦ"
        elif n % 10 in (2, 3, 4):
            label = "БОЙЦА"
    return f"{n} {label}"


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
    "menu": ["Выбор бойца", "Управление", "Настройки звука", "Выход"],
    "pause": ["Продолжить", "Управление", "Настройки звука", "В главное меню"],
    "help": ["Назад"],
    "audio": ["Музыка", "Эффекты", "Назад"],
}


def buttons(page, pick_page=0):
    if page == "webinfo":
        return [pg.Rect(474, 478, 332, 60)]
    if page == "setup":
        rows = setup_rows(pick_page)
        rects = [pg.Rect(0,0,0,0) for _ in range(20)]
        for ids,y,h in zip(rows,(101,311,416,568),(194,54,76,58)):
            span = min(360,1080//len(ids))
            start = 645 - span*len(ids)//2
            for col, idx in enumerate(ids):
                rects[idx]=pg.Rect(start+span*col,y,span-10,h)
        rects[16:18]=[pg.Rect(44,160,50,73),pg.Rect(1186,160,50,73)]
        return rects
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
        text(s, fighter_count(len(SIDES)), 640, 663, 17, "#ffc391")
        ornament(s, 640, 663, 108, "#bc675a")
    else:
        shade(s, 164)
        frame(s, 175, 71, 930, 575, "#241634", "#f3994b", 24)
        title = {"pause": "ПАУЗА", "help": "УПРАВЛЕНИЕ", "audio": "НАСТРОЙКИ ЗВУКА"}[page]
        text(s, title, 640, 133, 40, GOLD)
        ornament(s, 640, 134, font(40).size(title)[0] // 2 + 32, GOLD)
    if page == "help":
        for j, row in enumerate(
            [
                ("ИГРОК 1", "ИГРОК 2", "ШАЙ-ХУЛУД", "ИМПЕРАТОР", "ХОРУС"),
                ("A / D", "← / →", "Движение", "Движение", "Движение"),
                ("W / S", "↑ / ↓", "Всплыть / нырнуть", "Взлететь / сесть", "—"),
                ("F / ЛКМ", "J", "Укус", "Меч", "Когти"),
                ("Пробел", "K", "Бросок", "Волна", "Обвал"),
                ("E", "L", "Буря", "Луч", "Разлом"),
                ("Q", "U", "—", "Щит", "Рывок"),
                ("C", "I", "—", "Гнев", "—"),
            ]
        ):
            for i, st in enumerate(row):
                text(
                    s,
                    st,
                    (268, 410, 580, 785, 987)[i],
                    185 + j * 33,
                    19,
                    GOLD if not j else CYAN if i < 2 else WHITE,
                )
        text(s,"Лето II и остальные примархи    •    F, Пробел, E — атаки     Q — защита     C — особый приём",640,446,17,CYAN)
        line(s, "#784059", (222, 463), (1058, 463), 2)
        text(s, "Гнев и обвал пробивают песок. Через секунду под землёй опасна и волна.", 640, 490, 20, GOLD)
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
    if f.expanded:
        return legion_hud(s,f)
    p, b = f.p, f.b
    def owner(key):
        if f.online:
            return "Я" if key == f.local else "2"
        return str(f.players.index(key)+1) if key in f.players else "ИИ"

    from cinema import NAMES
    names = {"worm": RED, "emperor": GOLD, "horus": "#ed66ff"}
    if not p.hp and "worm" not in f.roster:
        edges = ("horus", "emperor")
    else:
        edges = ("worm", "emperor" if "emperor" in f.roster else "horus")
    for x, key in zip((30,780), edges):
        unit = f.roster[key]
        total = {"worm":500,"emperor":1000,"horus":760}[key]
        c = names[key]
        color = CYAN if key == f.local else GOLD
        frame(s, x, 14, 44, 35, INK, color, 5)
        text(s, owner(key), x+22, 31, 17, color)
        text(s, NAMES[key], x+53, 32, 18 if key=="emperor" else 21, WHITE, "left")
        text(s, f"{unit.hp} / {total}", x+470,33,18,c,"right")
        gauge(s,x,54,470,30,unit.hp/total,c)
    if f.h:
        h = f.h
        if f.triple:
            frame(s,513,10,254,78,INK,"#ed66ff")
            text(s, owner("horus")+"  ХОРУС",528,32,17,"#ffb3eb","left")
            text(s, f"{h.hp} / 600" if h.hp else "ВЫБЫЛ",747,32,17,WHITE,"right")
            gauge(s,521,50,238,28,h.hp/600,"#e765e6")
        else:
            frame(s,533,18,214,65,INK,"#ed66ff")
            text(s,"ДУЭЛЬ",640,50,22,"#ffb3eb")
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
            ("S / W", "Нырок", "dive"),
        ]
    ):
        x = 385 + i * 218
        cool = p.cool.get(ability, 0)
        frame(s, x, 618, 69, 69, INK, "#90525a" if cool else GOLD, 9)
        middle(s, icon(i), x + 34, 652)
        text(s, key, x + 84, 637, 19, GOLD, "left")
        title = f"{cool:.1f} с".replace(".", ",") if cool else ("Нужно 22" if ability == "jump" and p.stamina < 22 else title)
        if i == 3 and p.buried:
            title = "Всплыть"
        text(s, title, x + 84, 667, 22, WHITE, "left")


def setup(s, g):
    from cinema import actor, COLORS
    shade(s, 166)
    if g.page == "webinfo":
        frame(s,170,135,940,450,"#241634",GOLD,20)
        text(s,"ОНЛАЙН • КОМНАТЫ",640,215,36,GOLD)
        text(s,"Для игры по коду откройте веб-версию на обоих компьютерах.",640,307,22)
        text(s,"Попросите у друга ссылку на игру.",640,380,29,CYAN)
        r=buttons("webinfo")[0]
        frame(s,*r,"#ffb23f",WHITE)
        text(s,"Назад",640,r.centery,23,INK,shadow=False)
        return
    frame(s,28,17,1224,688,"#1d122b","#f3994b",23)
    text(s,"ВЫБЕРИ БОЙЦА",640,57,32,GOLD)
    ornament(s,640,57,190,GOLD)
    second=g.second if g.second and g.first!=g.second else ("emperor" if g.first=="worm" else "worm")
    text(s,"ИГРОК 1   /   "+TITLES[g.first].upper(),109,79,16,CYAN,"left")
    if len(SIDES)>5:
        text(s,f"PgUp   {g.pick_page+1} / {len(PAGES)}   PgDn",1170,79,16,WHITE,"right")
    text(s,("ИГРОК 2" if g.duel else "СОПЕРНИК   •   ИИ")+"   /   "+TITLES[second].upper(),109,391,18,CYAN,"left")
    active = 3 if g.duel else 2
    for i,r in enumerate(buttons("setup", g.pick_page)):
        if not r.w:
            continue
        focused=i==g.sel
        if i in SLOTS:
            row,col=selection_at(i)
            key=PAGES[g.pick_page][col]
            selected=key==(g.first if not row else second)
            edge=WHITE if focused else CYAN if selected else "#794c6d"
            frame(s,*r,"#15404c" if selected else "#30203e",edge,10)
            if not row:
                old=s.get_clip()
                s.set_clip((r.x+6,r.y+4,r.w-12,112))
                for k in range(10,0,-1):
                    dot(s,mix("#15404c" if selected else "#30203e",COLORS[key],.027*(11-k)),r.centerx,r.y+68,7*k)
                size = {"worm": 1, "leto": 0.85}.get(key, 1.14)
                actor(s,key,r.centerx,r.y+76,g.time if selected else 0,size,1 if col<3 else -1)
                s.set_clip(old)
                line(s,edge,(r.x+6,r.y+116),(r.right-7,r.y+116))
                title=PROFILES[key][1] if key in PROFILES else {"worm":"Арракис","emperor":"Человечество","horus":"XVI · Сыны Хоруса"}[key]
                size = next(n for n in (14,13,12,11,10) if font(n).size(title)[0] <= r.w-12)
                text(s,title,r.centerx,r.y+170,size,WHITE)
            ty=r.y+(139 if not row else 23)
            size = 21 if font(21).size(TITLES[key])[0] <= r.w-32 else 18
            text(s,TITLES[key],r.centerx,ty,size,COLORS[key])
            if row:
                text(s,f"{HP[key]} ОЗ",r.centerx,r.y+53,16,WHITE)
            if selected:
                diamond(s,CYAN,r.x+17,r.y+17,5,8)
            if focused:
                diamond(s,WHITE,r.right-16,r.y+17,4,7)
        else:
            title={2:"Против ИИ",3:"На одной клавиатуре",11:"Онлайн по коду",4:"Дуэль",5:"Бой втроём",6:"Назад",16:"‹",17:"›"}[i]
            bg="#ffb23f" if focused else "#15404c" if i==active else "#452657" if i==11 else "#2f1e40"
            frame(s,*r,bg,WHITE if focused else CYAN if i==active else "#9a5f73",10)
            text(s,title,r.centerx,r.centery,21,INK if focused else WHITE,shadow=not focused)
    extra=next(k for k in ("horus","emperor","worm") if k not in (g.first,second))
    from echoes import ECHO
    story=ECHO.get((g.first,second))
    text(s,("ОСОБОЕ ФАТАЛИТИ   •   "+story[0] if story else "ДУЭЛЬ НА АРРАКИСЕ"),640,515,18,GOLD)
    text(s,"В бою втроём присоединится "+TITLES[extra]+" под управлением ИИ.",640,542,16,"#efb89c")
    text(s,"Игрок 1    WASD · F · Пробел · E · Q · C" + ("         Игрок 2    Стрелки · J · K · L · U · I" if g.duel else ""),640,651,18,CYAN)
    text(s,"Стрелки и Enter или мышь    •    Esc — назад",640,680,16,"#e0ad9c")


def legion_hud(s,f):
    from cinema import COLORS
    for n,key in enumerate(f.roster):
        unit=f.roster[key]
        x,w=(30+750*n,470) if not f.triple else (20+420*n,400)
        color=COLORS[key]
        owner=("Я" if key==f.local else "2") if f.online else str(f.players.index(key)+1) if key in f.players else "ИИ"
        frame(s,x,15,w,70,INK,color)
        total=getattr(unit,"maximum",HP[key])
        text(s,owner+"  "+TITLES[key].upper(),x+14,37,18,color,"left")
        text(s,f"{unit.hp} / {total}",x+w-15,37,16,WHITE,"right")
        gauge(s,x+10,55,w-20,21,unit.hp/total,color)
        if not unit.hp:
            text(s,"ВЫБЫЛ",x+w//2,108,17,color)
        elif getattr(unit,"state","")=="warn":
            if key in PROFILES:
                title=unit.move[0].upper()
            elif key=="horus":
                title={"claw":"КОГТИ","rift":"РАЗЛОМ","slam":"ОБВАЛ"}[unit.active]
            else:
                title=WARN[unit.active]
            frame(s,x,93,w,37,INK,color)
            text(s,title,x+w//2,111,17,color)
    if not f.triple:
        frame(s,529,18,222,64,INK,GOLD)
        text(s,"ДУЭЛЬ",640,37,18,GOLD)
        text(s,f"{int(f.t)//60:02}:{int(f.t)%60:02}",640,62,18)
    for x,y,msg,c,_ in f.fx.labels:
        text(s,msg,2*x,2*y,21,c)
    if f.out_timer:
        text(s,f.out,640,145,19,GOLD)
    controls(s,f)


def controls(s, f):
    for side, key in enumerate((f.local,) if f.online else f.players):
        worm = key == "worm"
        who = f.roster[key]
        split = f.duel and not f.online
        x = 24 + side * 636
        w = 594 if split else 1232
        tint = CYAN if not side else GOLD
        text(
            s,
            ("Я   " if f.online else "1   " if not side else "2   ") + TITLES[key].upper(),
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
        elif key in PROFILES:
            steps = [(tag,m[0]) for tag,m in zip(BIND,SKILLS[key])]
            style=PROFILES[key][2]
            if key=="leto":
                style = "Видение  •  блок восстанавливает таран"
                if not split:
                    steps[-1] = ("ultimate", "Золотой путь")
            if key=="vulkan":
                style="Возрождение готово" if who.rebirth else "Возрождение потрачено"
            if key=="angron" and who.hp<who.maximum*.4:
                style="Ярость   +26% урона"
            text(s,style,x+w-6,609,17,tint,"right")
        elif key == "horus":
            steps = [("claw","Когти"), ("slam","Обвал"), ("rift","Разлом"), ("dash","Рывок")]
            text(s, "Рывок по направлению движения", x+w-6,609,17,tint,"right")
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
                keys[i] + "  " + label if not split or cd > 0.05 else keys[i],
                left + wid // 2 - 3,
                647,
                15 if split and cd > 0.05 else 18,
                tint,
            )
            info = f"{cd:.1f} с".replace(".", ",") if cd > 0.05 else label if split else "Готово"
            if worm and tag == "jump" and not cd and who.stamina < 22:
                info = "Нужно 22"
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
    if f.online:
        a = "ПОБЕДА" if f.winner == f.local else "ПОРАЖЕНИЕ"
    elif f.winner not in f.players and f.triple and f.duel:
        a = "ПОБЕДА ИИ"
    elif f.winner == "horus" and f.winner not in f.players:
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
        "leto":"Будущее пошло по Золотому пути.",
        "curze":"Ночь вынесла свой приговор.",
        "lorgar":"В песках раздалось последнее слово.",
    }.get(f.winner,"Бой окончен.")
    from echoes import ECHO
    if (f.winner,f.victim) in ECHO:
        phrase=ECHO[f.winner,f.victim][3]
    text(s, phrase, 640, 405, 28)
    text(s, "R — запросить реванш     Esc — выйти" if f.online else "R   —   реванш          Esc   —   главное меню", 640, 509, 22, CYAN)

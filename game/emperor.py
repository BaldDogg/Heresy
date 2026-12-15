from math import sin, pi
from settings import (
    CYAN,
    G,
    GOLD,
    INK,
    RED,
    STEP,
    W,
    WHITE,
    approach,
    clamp,
    diamond,
    dot,
    line,
    middle,
    pg,
    poly,
    surf,
)
from animations import king

WARN = {
    "slash": "УДАР КЛИНКОМ",
    "wave": "УДАРНАЯ ВОЛНА",
    "beam": "ПСИ-ЛУЧ",
    "wrath": "ГНЕВ ИМПЕРАТОРА  •  УЙДИ В СТОРОНУ",
}
CYCLES = {
    1: ("slash", "wave", "slash", "wave"),
    2: ("beam", "shield", "beam", "rest", "wave", "rest"),
    3: ("wrath", "beam", "slash", "rest", "wrath", "wave", "rest"),
}


MANUAL_CD = {
    "slash": 0.79,
    "wave": 3.35,
    "beam": 3.8,
    "shield": 7.5,
    "wrath": 11,
    "lift": 5.2,
}


class King:
    def __init__(self):
        self.x, self.y = 513, G - 47
        self.face = -1
        self.hp = 1000
        self.cool = {name: 0 for name in MANUAL_CD}
        self.flight = 0
        self.pending = None
        self.until = 0
        self.phase = 1
        self.state = "move"
        self.left = 1.25
        self.index = 0
        self.active = ""
        self.flash = self.dodge = self.dodge_cd = 0
        self.zones = []
        self.struck = set()
        self.moving = False
        self.njump = 0
        self.seen_air = False
        self.human = False

    def hurt(self, n, fx, source):
        if self.state == "shield":
            fx.burst(self.x, self.y, 8, "ice")
            fx.label(self.x, self.y - 56, "ЩИТ", CYAN)
            fx.audio.play("block")
            return
        self.hp = max(0, self.hp - n)
        self.flash = 0.13
        fx.label(self.x, self.y - 57, "−" + str(n), GOLD)
        fx.burst(self.x, self.y, 9 if source == "storm" else 24, "gold")
        if source != "storm":
            fx.shake = 4 if n == 50 else 2
            fx.audio.play("crunch")
        phase = 3 if self.hp < 300 else 2 if self.hp <= 700 else 1
        if phase > self.phase:
            self.phase = phase
            # A promotion must not cancel an attack already telegraphed.
            if self.state in ("move", "rest", "recover"):
                self.state = "move"
                self.left = 0.55
            self.index = 0
            self.dodge = 0
            fx.burst(self.x, self.y, 60, "gold", 1.45)
            fx.audio.play("phase")

    def prepare(self, p, fx, a=None):
        if a is None:
            a = CYCLES[self.phase][self.index % len(CYCLES[self.phase])]
            self.index += 1
            if a == "slash" and abs(p.x - self.x) > 127:
                a = "wave" if self.phase == 1 else "beam"
        if a in ("rest", "shield"):
            self.state = a
            self.left = 1.28 if a == "rest" else 1.65
            if a == "shield":
                fx.audio.play("block")
            return
        self.state = "warn"
        self.active = a
        self.duration = {"slash": 0.50, "wave": 0.82, "beam": 0.78, "wrath": 1.26}[a] * (0.84 if self.phase == 3 else 1)
        self.left = self.duration
        self.struck = set()
        self.origin = self.x
        self.zones = {
            "slash": [(self.x + 46 * self.face, 79)],
            "wave": [(self.x, 243)],
            "beam": [(p.x, 47)],
            "wrath": [(p.x + i * 185, 54) for i in (-3, -2, -1, 0, 1, 2, 3) if -53 < p.x + i * 185 < W + 53],
        }[a]
        fx.audio.play("warn")

    def impact(self, p, fx):
        a = self.active
        if a == "wave":
            ok = abs(abs(p.x - self.origin) - (self.duration - self.left) * 450) < 29 and p.y > G - 87
        else:
            ok = any(abs(p.x - x) < w + 12 for x, w in self.zones)
            if a == "slash":
                ok = ok and p.y > G - 121
        if ok and p not in self.struck:
            deep = a == "wave" and getattr(p, "depth_time", 0) >= 1.0 and getattr(p, "buried", False)
            damage = 26 if deep else {"slash": 44, "wave": 52, "beam": 55, "wrath": 80}[a]
            if self.human and a == "slash" and hasattr(p, "buried"):
                damage = 30
            landed = p.hurt(damage, fx, a == "wrath" or deep)

            if landed:
                self.struck.add(p)

    def control(self, p, fx, dt, axis, actions):
        self.x = clamp(self.x + axis * dt * (157 + 8 * self.phase), 42, W - 42)
        self.moving = bool(axis)
        self.face = 1 if p.x > self.x else -1
        for action in actions:
            if action == "land":
                self.flight = 0
            elif action in self.cool and not self.cool[action]:
                self.cool[action] = MANUAL_CD[action]
                if action == "lift":
                    self.flight = 2.2
                    fx.burst(self.x, G, 18, "gold")
                else:
                    if action in ("slash", "wave"):
                        self.flight = 0
                    self.prepare(p, fx, action)
                    if action != "shield":
                        self.duration *= 0.69 if action == "slash" else 0.87
                        self.left = self.duration
                    break

    def update(self, p, t, fx, manual=None, mobility=1, extra=()):
        speed = 0.70 if p.storm else 1
        dt = STEP * speed
        self.left -= STEP
        self.flash = max(0, self.flash - STEP)
        self.dodge_cd = max(0, self.dodge_cd - dt)
        self.moving = False
        dx = p.x - self.x
        if self.state not in ("warn", "hit"):
            self.face = 1 if dx > 0 else -1
        for key in self.cool:
            self.cool[key] = max(0, self.cool[key] - STEP)
        self.flight = max(0, self.flight - STEP)
        airborne = (
            self.flight > 0
            if manual is not None
            else (self.phase == 2 and self.state != "rest" and not (self.state in ("warn", "hit") and self.active == "wave"))
        )
        target = G - 47 - (103 + 10 * sin(t * 3) if airborne else 0)
        self.y = approach(self.y, target, 265 * dt)
        if not p.air:
            self.seen_air = False
        if manual is not None:
            axis, actions = manual
            if self.state == "shield":
                self.x = clamp(self.x + axis * dt * mobility * 136, 42, W - 42)
                self.moving = bool(axis)
            if self.state != "move":
                for action in actions:
                    if action in self.cool and action != "slash" and self.cool[action] < 0.38:
                        self.pending = action
                        self.until = t + 0.42
                        break
        if manual is not None and self.state == "move":
            actions = list(actions)
            if self.pending and t < self.until:
                actions.insert(0, self.pending)
            self.pending = None
            self.control(p, fx, dt * mobility, axis, actions)
        elif self.state == "move":
            if p.air and not self.seen_air and self.phase == 1 and not self.dodge_cd and abs(dx) < 128:
                self.seen_air = True
                self.njump += 1
                if self.njump % 2 == 1:
                    self.dodge = 0.29
                    self.dodge_cd = 3.8
                    self.dest = clamp(self.x - self.face * 96, 48, 592)
                    if abs(self.dest - self.x) < 45:
                        self.dest = self.x + self.face * 110
            if self.dodge > 0:
                self.dodge -= dt
                self.x = approach(self.x, self.dest, 355 * dt)
                self.moving = True
                fx.burst(self.x, G, 2, force=0.45)
            else:
                if abs(dx) > 54:
                    self.x = approach(
                        self.x,
                        p.x - 54 * self.face,
                        (94 if self.phase < 3 else 143) * dt,
                    )
                    self.moving = True
                if self.left <= 0:
                    self.prepare(p, fx)
        elif self.state == "warn" and self.left <= 0:
            self.state = "hit"
            self.duration = 0.54 if self.active == "wave" else 0.23
            self.left = self.duration
            fx.audio.play("wave" if self.active == "wave" else "strike")
            fx.shake = 4 if self.active == "wrath" else 2
            for x, w in self.zones:
                fx.burst(x, G, 24, "gold")
            for enemy in (p, *extra):
                if enemy.hp:
                    self.impact(enemy, fx)
        elif self.state == "hit":
            for enemy in (p, *extra):
                if enemy.hp:
                    self.impact(enemy, fx)
            if self.left <= 0:
                self.state = "recover"
                self.left = (0.42 if self.phase != 3 else 0.25) if manual is None else 0.14
        elif self.left <= 0:
            self.state = "move"
            self.left = {1: 0.72, 2: 0.41, 3: 0.34}[self.phase]

    def ground_marks(self, s, t):
        if self.state != "warn":
            return
        k = clamp(1 - self.left / self.duration, 0, 1)
        for x, r in self.zones:
            top = 43 if self.active in ("beam", "wrath") else G - 15
            veil = surf(r * 2, G - top)
            veil.fill((255, 17, 40, 45 + int(k * 47)))
            s.blit(veil, (x - r, top))
            for d in (-1, 1):
                line(s, "#ffddd0", (x + d * r, top), (x + d * r, G + 2))
                a = x + r * d
                poly(s, INK, (a - 6, G + 6), (a + 6, G + 6), (a, G - 4))
                diamond(s, RED, a, G + 2, 3, 5)
            line(s, INK, (x - r, G - 1), (x + r, G - 1), 5)
            line(s, RED, (x - r, G - 1), (x + r, G - 1), 3)
            line(s, WHITE, (x - r * k, G - 1), (x + r * k, G - 1), 2)
            if top == 43:
                for j in range(4):
                    y = 70 + j * 38 + int(t * 68) % 38
                    line(s, WHITE, (x - 6, y), (x, y + 4), 2)
                    line(s, WHITE, (x + 6, y), (x, y + 4), 2)

    def draw(self, s, t):
        pose = "idle"
        if self.state == "warn":
            pose = "wind" if self.active == "slash" else "cast"
        if self.state == "hit":
            pose = "slash" if self.active == "slash" else "raised"
        if self.state == "rest":
            pose = "rest"
        if self.phase == 3 or self.state == "shield":
            img = surf(174, 174)
            c = (255, 190, 20) if self.phase == 3 else (36, 230, 255)
            for i in range(85, 0, -4):
                dot(img, (*c, round(138 * (1 - i / 86))), 87, 87, i)
            middle(s, img, self.x, self.y)
        king(
            s,
            self.x,
            self.y,
            t,
            self.face,
            pose,
            self.phase,
            self.moving,
            1,
            self.flash > 0.035,
        )
        if self.state == "shield":
            for j in range(8):
                a = t * 2 + j * pi / 4
                pg.draw.arc(s, CYAN, (self.x - 54, self.y - 66, 108, 132), a, a + 0.7, 3)
        if self.state == "hit":
            k = clamp(1 - self.left / self.duration, 0, 1)
            if self.active == "wave":
                for d in [-1, 1]:
                    x = self.origin + d * k * 243
                    for i, c in enumerate(("#ed4b25", GOLD, WHITE)):
                        poly(
                            s,
                            c,
                            (x - 22 + d * i * 4, G),
                            (x + 22 - d * i * 4, G),
                            (x, G - 50 + i * 9),
                            (x - 5, G - 21),
                        )
            elif self.active == "slash":
                rect = (self.x - 113, self.y - 84, 226, 154)
                for i, c in enumerate([RED, GOLD, WHITE]):
                    a = 2.62 if self.face < 0 else -0.95
                    pg.draw.arc(s, c, rect, a, a + 1.45, 12 - 4 * i)
            else:
                for x, w in self.zones:
                    for m, c in [(1, RED), (0.89, GOLD), (0.65, WHITE)]:
                        ww = max(2, int(w * m * (1 - k**4)))
                        pg.draw.rect(s, c, (x - ww, 0, ww * 2, G))
                    diamond(s, WHITE, x, G - 3, w + 17, 10)

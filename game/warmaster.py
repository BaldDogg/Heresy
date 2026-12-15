"""Third fighter. One wind-up telegraphs the same area used for damage."""

from math import sin, pi, cos
from settings import (
    G,
    W,
    STEP,
    clamp,
    approach,
    pg,
    INK,
    WHITE,
    RED,
    poly,
    diamond,
    line,
    dot,
)
from animations import horus

VIOLET = "#ed66ff"
FUCHSIA = "#9e126a"


COOLDOWNS = {"claw": 0.93, "slam": 4.2, "rift": 3.6, "dash": 3.2}


class Horus:
    def __init__(self):
        self.x, self.y = 320, G - 51
        self.hp = self.maximum = 600
        self.cool = dict.fromkeys(COOLDOWNS, 0)
        self.dash = 0
        self.direction = -1
        self.buffer = None
        self.human = False
        self.state = "move"
        self.active = ""
        self.left = 1.15
        self.flash = 0
        self.face = -1
        self.turn = 0
        self.walk = False
        self.air = 0
        self.storm = 0
        self.zones = []
        self.mark = None

    def hurt(self, n, fx, source):
        if not self.hp or self.dash > 0:
            return False
        self.hp = max(0, self.hp - n)
        self.flash = 0.13
        fx.burst(self.x, self.y, 18, "hit")
        fx.label(self.x, self.y - 59, "−" + str(n), VIOLET)
        if source != "storm":
            fx.shake = 3
            fx.audio.play("crunch")
        return True

    def update(self, foes, t, fx, manual=None, mobility=1):
        self.flash = max(0, self.flash - STEP)
        dt = STEP * (0.70 if self.storm else 1)
        self.left -= STEP
        for key in self.cool:
            self.cool[key] = max(0, self.cool[key] - STEP)
        if manual is not None:
            axis, actions = manual
            if self.dash > 0:
                self.dash = max(0, self.dash - STEP)
                self.x = clamp(self.x + self.direction * 625 * dt * mobility, 42, W-42)
                fx.burst(self.x, self.y, 3, "ice")
                return
            for key in actions:
                if key in self.cool and key != "claw" and self.cool[key] < 0.32:
                    self.buffer = key, t + 0.34
                    break
            self.mark = foes[0]
        self.walk = False
        if self.mark not in foes:
            self.mark = min(foes, key=lambda obj: abs(obj.x - self.x))
        target = self.mark
        if self.state == "move":
            self.face = 1 if target.x > self.x else -1
            if manual is not None:
                self.x = clamp(self.x + axis * 174 * dt * mobility, 42, W-42)
                self.walk = bool(axis)
                if self.buffer and self.buffer[1] >= t:
                    actions = [self.buffer[0], *actions]
                self.buffer = None
                attack = next((a for a in actions if a in self.cool and not self.cool[a]), None)
                if not attack:
                    return
                self.cool[attack] = COOLDOWNS[attack]
                if attack == "dash":
                    self.dash = 0.20
                    self.direction = axis or self.face
                    fx.audio.play("flyby")
                    return
            elif abs(target.x - self.x) > 73:
                self.x = approach(self.x, target.x - 70 * self.face, 134 * dt)
                self.walk = True
            if manual is not None or self.left <= 0:
                self.active = attack if manual is not None else ("claw", "rift", "slam", "rift")[self.turn % 4]
                if manual is None and abs(target.x - self.x) > 115 and self.active == "claw":
                    self.active = "rift"
                self.state = "warn"
                casting = {"claw": 0.38, "rift": 0.67, "slam": 0.86} if manual is not None else {"claw": 0.62, "rift": 0.9, "slam": 1.08}
                self.left = self.duration = casting[self.active]
                if self.active == "claw":
                    self.zones = [(self.x + 53 * self.face, 68)]
                elif self.active == "slam":
                    self.zones = [(target.x, 93)]
                else:
                    self.zones = [(unit.x, 49) for unit in foes]
                fx.audio.play("pulse")
        elif self.state == "warn":
            if self.active == "slam":
                u = clamp(1 - self.left / self.duration, 0, 1)
                self.y = G - 51 - 142 * sin(pi * u)
                self.x = approach(self.x, self.zones[0][0], 800 * STEP)
            if self.left <= 0:
                self.y = G - 51
                self.state = "hit"
                self.left = 0.18 if manual is not None else 0.29
                fx.shake = 5
                fx.audio.play("rupture")
                for x, w in self.zones:
                    fx.burst(x, G, 33, "hit", 1.45)
                for unit in foes:
                    if not any(abs(unit.x - x) < r + 10 for x, r in self.zones):
                        continue
                    if self.active != "rift" and unit.y < G - 128:
                        continue
                    n = {"claw": 50, "rift": 57, "slam": 73}[self.active]
                    if hasattr(unit, "buried"):
                        unit.hurt(35 if self.human and self.active == "claw" else n, fx, self.active == "slam")
                    else:
                        unit.hurt(round(n * 1.35), fx, "horus")
        elif self.state == "hit" and self.left <= 0:
            self.state = "rest"
            self.left = 0.19 if manual is not None else 0.51
        elif self.state == "rest" and self.left <= 0:
            self.state = "move"
            self.turn += 1
            self.left = 0.75
            self.mark = next((x for x in foes if x is not target), target)

    def marks(self, s, t):
        if self.state not in ("warn", "hit"):
            return
        for x, r in self.zones:
            top = 67 if self.active == "rift" else G - 18
            if self.state == "warn":
                k = 1 - self.left / self.duration
                for d in (-1, 1):
                    line(s, VIOLET, (x + d * r, top), (x + d * r, G + 9), 2)
                    diamond(s, WHITE, x + d * r, G + 6, 3, 5)
                line(s, INK, (x - r, G + 6), (x + r, G + 6), 6)
                line(s, FUCHSIA, (x - r, G + 6), (x + r, G + 6), 4)
                line(s, VIOLET, (x - r * k, G + 6), (x + r * k, G + 6), 3)
                for i in range(14):
                    j = x + r * sin(i * 8.2 + t)
                    diamond(s, VIOLET, j, G - ((i * 15 + t * 42) % 42), 1, 3)
            elif self.active == "rift":
                for d in (-1, 0, 1):
                    pts = [(x + d * 25 + sin(i * 29 + t * 54) * 14, i * 20) for i in range(15)]
                    for w, c in [(9, FUCHSIA), (5, VIOLET), (2, WHITE)]:
                        pg.draw.lines(s, c, False, pts, w)
            else:
                for i in range(3):
                    a = x - r + 8 * i
                    poly(
                        s,
                        FUCHSIA,
                        (a, G - 8 - i * 8),
                        (a + 2 * r, G - 108 + i * 8),
                        (a + 74, G - 24),
                        (a + 12, G),
                    )
                    line(s, VIOLET, (a, G - 3 - i * 8), (a + 2 * r, G - 108 + i * 8), 4)
                    line(s, WHITE, (a, G - 3 - i * 8), (a + 2 * r, G - 108 + i * 8))

    def draw(self, s, t):
        horus(
            s,
            self.x,
            self.y + sin(t * 5) * 1.5,
            t,
            1.08,
            self.face,
            self.walk,
            self.state in ("warn", "hit"),
            self.flash > 0.035,
        )

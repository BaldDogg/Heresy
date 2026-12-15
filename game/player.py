from math import hypot, atan2, degrees, sin, pi
from settings import CYAN, G, INK, RED, STEP, W, clamp, line, poly
from animations import segment, mouth


class Worm:
    def __init__(self):
        self.x, self.y = 134, G - 33
        self.hp = 500
        self.stamina = 100
        self.face = 1
        self.buried = False
        self.depth_time = 0
        self.air = 0
        self.windup = 0
        self.landed = False
        self.inv = 0
        self.bite = 0
        self.bitten = False
        self.cool = {"bite": 0, "jump": 0, "storm": 0, "dive": 0}
        self.storm = self.pulse = 0
        self.tail = [[self.x - 14 * i, self.y + min(43, i * i * 0.6)] for i in range(1, 18)]
        self.last = 0

    def hurt(self, n, fx, deep=False):
        if self.inv > 0 or (self.buried and not deep):
            return False
        self.inv = 0.61
        self.hp = max(0, self.hp - n)
        self.last = 0
        fx.burst(self.x, min(G, self.y), 24, "hit")
        fx.label(self.x, min(G, self.y) - 42, "−" + str(n), RED)
        fx.audio.play("hit")
        fx.shake = 4
        return True

    def act(self, key, fx):
        if key == "down" and not self.windup and not self.air and not self.buried and self.stamina >= 14 and not self.cool["dive"]:
            self.buried = True
            self.bite = 0
            fx.burst(self.x, G, 22)
            fx.audio.play("dig")
        elif key == "up" and self.buried and not self.windup:
            self.buried = False
            self.cool["dive"] = 0.65
            self.y = G - 33
            fx.burst(self.x, G, 18)
        elif key == "jump" and not self.air and not self.cool["jump"] and self.stamina >= 22:
            # A surface launch includes an automatic dive.
            self.windup = 1 if self.buried else 10
            self.buried = True
            self.bite = 0
            self.cool[key] = 3.4
            self.stamina -= 22
            fx.burst(self.x, G, 17)
            fx.audio.play("dig")
        elif key == "storm" and not self.cool[key]:
            self.cool[key] = 12
            self.storm = 3.1
            self.pulse = 0
            fx.audio.play("storm")
        elif key == "bite" and not self.buried and not self.cool[key]:
            self.bite = 0.22
            self.bitten = False
            self.cool[key] = 0.94
            fx.audio.play("bite")

    def move(self, d, t, fx, mobility=1):
        self.last += STEP
        self.depth_time = self.depth_time + STEP if self.buried else 0
        self.inv = max(0, self.inv - STEP)
        for k in self.cool:
            self.cool[k] = max(0, self.cool[k] - STEP)
        for k in ("air", "bite", "storm", "pulse"):
            setattr(self, k, max(0, getattr(self, k) - STEP))
        if self.windup:
            self.windup -= 1
            if not self.windup:
                self.air = 0.86
                self.landed = False
                self.buried = False
                fx.shake = 2
                fx.burst(self.x, G, 49, force=1.5)
                fx.audio.play("jump")
        if self.buried:
            self.stamina = max(0, self.stamina - 22 * STEP)
            if not self.stamina:
                self.act("up", fx)
        else:
            self.stamina = min(100, self.stamina + 14 * STEP)
        if d:
            self.face = d
        self.x = clamp(self.x + d * (222 if self.buried else 173) * STEP * mobility, 32, W - 32)
        if self.air:
            u = 1 - self.air / 0.86
            self.y = G - 33 - 155 * 4 * u * (1 - u)
            if self.air <= STEP:
                fx.burst(self.x, G, 24)
                fx.shake = 1.5
        elif self.buried:
            self.y = G + 55
            fx.burst(self.x, G, 2, force=0.44)
        else:
            self.y = G - 33 + sin(t * 5) * 3
            if d and int(t * 60) % 3 == 0:
                fx.burst(self.x - 21 * d, G, 1, force=0.35)
        # Distance constraints blended with a trailing wave, even at zero velocity.
        x, y = self.x, self.y
        for i, p in enumerate(self.tail):
            dx, dy = p[0] - x, p[1] - y
            dx -= self.face * (4 if not self.air else 1.4)
            dy += 0.9 + 1.6 * sin(t * 4 - i * 0.48)
            n = max(0.01, hypot(dx, dy))
            length = 15 - i * 0.42
            x += length * dx / n
            y += length * dy / n
            p[:] = x, y

    def attack(self, b, fx, others=()):
        if not self.air and not self.buried and b.y > G - 90:
            # Resolve body overlap after surfacing. Keep the target in biting range.
            if abs(b.x - self.x) < 46:
                side = 1 if b.x > self.x else -1
                b.x = clamp(self.x + 46 * side, 42, W - 42)
                self.x = b.x - 46 * side
        if self.storm and self.pulse < 1e-8:
            self.pulse = 0.5
            for target in (b, *others):
                target.hurt(4, fx, "storm")
        if self.buried:
            return
        for target in (b, *others):
            if target.hp:
                self.contact(target, fx)

    def contact(self, b, fx):
        dx = b.x - self.x
        dy = b.y - self.y
        if self.air and not self.landed and abs(dx) < 62 and abs(dy) < 72:
            self.landed = True
            b.hurt(50, fx, "jump")
        elif self.bite and not self.bitten and -32 <= dx * self.face <= 81 and abs(dy) < 67:
            self.bitten = True
            b.hurt(25, fx, "bite")

    def draw(self, s, t):
        old = s.get_clip()
        s.set_clip((0, 0, W, G + 3))
        if not self.buried:
            for i in reversed(range(len(self.tail))):
                x, y = self.tail[i]
                a, b = self.tail[i - 1] if i else (self.x, self.y)
                segment(s, x, y, degrees(atan2(b - y, a - x)), i)
            angle = 55 * sin((self.air / 0.86 - 0.5) * pi) if self.air else 4 * sin(t * 3)
            mouth(
                s,
                self.x + (7 * self.face if self.bite else 0),
                self.y,
                t,
                self.face,
                angle,
                self.bite > 0.08 or bool(self.air),
                1,
                self.inv > 0.4 and int(t * 20) % 2,
            )
        else:
            x = self.x
            for i in range(3):
                y = G + i * 4
                poly(
                    s,
                    ["#fff394", "#ffc44a", "#d55724"][i],
                    (x - 43, y + 1),
                    (x - 22, y - 5),
                    (x - 6, y - 15),
                    (x + 8, y - 14),
                    (x + 27, y - 4),
                    (x + 43, y + 1),
                )
            for j in range(3):
                line(s, INK, (x - 7 + j * 6, G - 20), (x - 2 + j * 6, G - 17), 2)
                line(s, CYAN, (x - 7 + j * 6, G - 21), (x - 2 + j * 6, G - 18))
        s.set_clip(old)

import random
from settings import CYAN, G, GOLD, RED, STEP, W, WHITE, clamp, line, pg
from math import sin, cos, pi


class Effects:
    def __init__(self, audio):
        self.audio = audio
        self.age = 0
        self.bits = []
        self.labels = []
        self.shake = 0
        self.rng = random.Random(632)

    def burst(self, x, y, n=14, kind="sand", force=1):
        cs = {
            "sand": ("#ff993f", "#ffca62", "#ffe6a2", "#c44420"),
            "gold": (GOLD, WHITE, "#ff7b32"),
            "ice": (CYAN, "#1ea8cd", WHITE),
            "hit": (RED, "#ff8b38", WHITE),
        }[kind]
        r = self.rng
        for i in range(n):
            angle = r.uniform(-pi, 0 if kind == "sand" else pi)
            v = r.uniform(35, 179) * force
            self.bits.append(
                (
                    x + r.uniform(-9, 9),
                    y,
                    v * cos(angle),
                    v * sin(angle),
                    r.uniform(0.16, 0.56),
                    r.choice(cs),
                    r.randint(1, 3),
                    kind == "sand",
                    self.age,
                )
            )

    def label(self, x, y, text, c):
        self.labels.append([clamp(x, 45, W - 45), y, text, c, 0.7])

    def tick(self):
        self.shake = max(0, self.shake - STEP * 20)
        # Keep immutable launch parameters. During rollback, the clock can
        # advance many steps without integrating every spark on every step.
        self.age += 1
        if self.age % 8 == 0:
            self.bits = [p for p in self.bits[-580:] if (self.age - p[8]) * STEP < p[4]]
        for p in self.labels:
            p[1] -= 36 * STEP
            p[4] -= STEP
        self.labels = [p for p in self.labels if p[4] > 0]

    def draw(self, s):
        for x, y, vx, vy, t, c, r, sand, birth in self.bits:
            elapsed = (self.age - birth) * STEP
            t -= elapsed
            if t <= 0:
                continue
            gravity = 490 if sand else 230
            y += elapsed * (vy + 0.5 * gravity * (elapsed - STEP))
            if y >= G + 8:
                continue
            x += vx * elapsed
            vy += gravity * elapsed
            if sand:
                pg.draw.rect(s, c, (x, y, r, r))
            else:
                line(s, c, (x, y), (x - vx * 0.032, y - vy * 0.032), 1 + int(t > 0.28))

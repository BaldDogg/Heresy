"""Decisions for the CPU-controlled worm. The worm uses normal player actions."""

from settings import G


class WormBot:
    def __init__(self):
        self.defences = 0
        self.next_bite = 0
        self.previous = ""
        self.hide_until = 0
        self.dodge_x = None

    def decide(self, f, target_unit=None):
        p, b, t = f.p, target_unit or f.b, f.t
        dx = b.x - p.x
        target = b.x
        reach = 50
        actions = []
        if b.state == "warn" and self.previous != "warn":
            self.defences += 1
            self.dodge_x = None
            if b.active == "wrath" and self.defences % 3 == 0:
                self.dodge_x = p.x + (91 if p.x < 320 else -91)
        self.previous = b.state
        if b.state == "warn" and b.active != "wrath" and self.defences % 3 == 1 and b.left < 0.24:
            self.hide_until = t + 0.61
        if self.dodge_x is not None and b.state in ("warn", "hit"):
            target = self.dodge_x
            reach = 5
        elif (box := f.supplies.box) and box.y > G - 69 and p.hp <= 430 and abs(p.x - box.x) < 188:
            target = box.x
            reach = 12
        if t < self.hide_until:
            actions.append("down")
        else:
            if p.buried:
                actions.append("up")
            if abs(dx) < 78 and b.state != "shield":
                if t >= self.next_bite and not p.cool["bite"]:
                    actions.append("bite")
                    self.next_bite = t + 1.23
                if not p.cool["jump"] and (b.y < G - 85 or (t > 3 and int(t * 2) % 9 == 0)):
                    actions.append("jump")
            if t > 2 and b.state != "shield" and not p.cool["storm"]:
                actions.append("storm")
        axis = 0 if abs(target - p.x) < reach else (1 if target > p.x else -1)
        if not axis and p.face * dx < 0 and abs(dx) > 24:
            axis = 1 if dx > 0 else -1
        return axis, actions

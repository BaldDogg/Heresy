"""Зубы песка — fixed-step arcade game."""

import os
import sys
import asyncio
import time
import pygame

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
from math import sin, cos
from settings import (
    CYAN,
    FPS,
    G,
    H,
    INK,
    RES,
    STEP,
    W,
    WHITE,
    approach,
    clamp,
    dot,
    line,
    middle,
    pg,
    poly,
    surf,
)
from player import Worm
from emperor import King
from particles import Effects
from sounds import Audio
from background import Desert
from animations import king, menu_worm, head
import interface as ui
from supplies import Supplies
from rival import WormBot

QUOTES = [
    "Я покорил тысячи миров. И меня остановит червяк?!",
    "Эта планета принадлежит человечеству!",
    "Малкадор, что это за хуйня?!",
    "Хорус хотя бы разговаривал…",
    "Я запрещаю тебе существовать!",
]
REPLIES = ["ГРРРРРРРРРРРРРРРРР", "ХРУМ", "…"]


import cinema
from warmaster import Horus

from legions import SIDES, BASE, PROFILES, Champion, BIND


def opponent(first, second):
    if second in SIDES and second != first:
        return second
    return "emperor" if first == "worm" else "worm"


class Fight:
    def __init__(self, audio, first="worm", duel=False, direct=False, intro=True, second=None):
        self.first = first
        self.second = opponent(first, second)
        self.players = (first, self.second) if duel else (first,)
        self.pair = (first, self.second)
        self.online = False
        self.local = first
        self.duel = duel
        self.direct = direct
        self.fx = Effects(audio)
        self.t = 0
        self.frames = 0
        self.scene = None
        self.result = None
        self.cut = 0
        self.winner = self.victim = None
        self.reset_roster(False)
        if intro:
            self.show("intro")
        elif direct:
            self.reset_roster(True)

    def reset_roster(self, triple):
        self.p, self.b = Worm(), King()
        self.expanded = any(key in PROFILES for key in self.pair)
        self.triple = triple
        self.h = Horus() if triple or "horus" in self.pair else None
        self.bot = WormBot() if "worm" not in self.players else None
        self.roster = {"worm": self.p, "emperor": self.b}
        if self.h:
            self.roster["horus"] = self.h
        if not triple and self.h:
            self.h.hp = self.h.maximum = 760
            if "worm" not in self.pair:
                self.p.hp = 0
                self.h.x, self.h.face = 134, 1
            else:
                self.b.hp = 0
                self.h.x = 513
            self.roster = {k:v for k,v in self.roster.items() if k in self.pair}
        if self.expanded:
            keys = self.pair
            if triple:
                keys += (next(k for k in ("horus","emperor","worm") if k not in keys),)
            units = {"worm":self.p, "emperor":self.b, "horus":self.h}
            for k, unit in units.items():
                if unit and k not in keys:
                    unit.hp = 0
            self.roster = {k:Champion(k) if k in PROFILES else units[k] for k in keys}
            for i, unit in enumerate(self.roster.values()):
                pos = (134,513,320)[i]
                if unit is self.p:
                    for part in unit.tail:
                        part[0] += pos-unit.x
                unit.x, unit.face = pos, (-1 if i==1 else 1)
        self.b.human = "emperor" in self.players
        if self.h:
            self.h.human = "horus" in self.players
        if not self.p.hp:
            self.bot = None
        self.supplies = Supplies()
        self.fx = Effects(self.fx.audio)
        self.round_frames = 0
        self.slow = 0
        self.speech = ""
        self.out = ""
        self.out_timer = 0
        self.fx.audio.music(3 if triple else 1)

    def show(self, name):
        self.scene = name
        self.fx.audio.stop_effects()
        self.fx.audio.music(0 if name == "intro" else 3)
        self.fx = Effects(self.fx.audio)
        self.cut = 0

    def skip(self):
        if not self.scene:
            return
        scene = self.scene
        self.fx.audio.stop_effects()
        self.scene = None
        self.cut = 0
        if scene == "finish":
            self.fx.audio.music(0)
            self.fx.shake = 0
        elif scene == "intro" and self.direct:
            self.show("arrival")
        else:
            self.reset_roster(scene == "arrival")

    @property
    def finished(self):
        return bool(self.result) and not self.scene

    def live(self):
        return [key for key, unit in self.roster.items() if unit.hp > 0]

    def targets(self, who):
        me = self.roster[who]
        others = [unit for key, unit in self.roster.items() if key != who and unit.hp]
        return sorted(others, key=lambda x: abs(me.x - x.x) + 0.25 * abs(me.y - x.y))

    def separate(self):
        # Resolve grounded overlaps, including the case where a fighter is cornered.
        units = sorted(
            [u for u in self.roster.values() if u.hp and G - 86 < u.y < G],
            key=lambda u: u.x,
        )
        for _ in range(3):
            for a, b in zip(units, units[1:]):
                if b.x - a.x < 56:
                    mid = max(71, min(569, (a.x + b.x) / 2))
                    a.x, b.x = mid - 28, mid + 28

    def resolve(self, before):
        live = self.live()
        dead = [key for key in before if key not in live]
        for key in dead:
            obj = self.roster[key]
            self.fx.burst(obj.x, obj.y, 66, "hit", 1.45)
            self.fx.audio.play("rupture")
            self.out = cinema.NAMES[key] + " ВЫБЫВАЕТ"
            self.out_timer = 112
            if key == "worm":
                self.p.storm = 0
        if len(live) == 1:
            self.winner = live[0]
            self.victim = dead[-1] if dead else next(k for k in self.roster if k != self.winner)
            self.result = {"worm": "win", "emperor": "loss"}.get(self.winner, self.winner)
            self.show("finish")
        elif not self.expanded and not self.h and self.p.last >= 60 - 1e-8:
            self.show("arrival")

    def update(self, axis=0, commands=(), other_axis=0, other_commands=(), h_axis=0, h_commands=(), extras=None):
        if self.scene:
            cinema.advance(self)
            return
        if self.result:
            return
        self.frames += 1
        self.round_frames += 1
        self.t = self.frames * STEP
        self.fx.tick()
        p, b, h = self.p, self.b, self.h
        before = self.live()
        self.out_timer = max(0, self.out_timer - 1)
        self.slow = max(0, self.slow - 1)
        # One radio interruption per 18 s, shared by both humans in a local duel.
        if (self.round_frames - 540) % 1080 == 0 and (self.duel or self.roster[self.first].hp):
            self.slow = 240
            self.fx.audio.play("chime")
        if self.slow == 222:
            self.fx.audio.radio(True)
            self.fx.audio.play("comms")
        if self.slow == 64:
            self.fx.audio.radio(False)
        speed = 0.60 if self.slow else 1
        if p.hp and len(before) > 1:
            targets = self.targets("worm")
            if self.bot:
                axis, commands = self.bot.decide(self, targets[0])
            for action in commands:
                p.act(action, self.fx)
            p.move(axis, self.t, self.fx, 1 if self.bot else speed)
            p.attack(targets[0], self.fx, targets[1:])
        if h:
            h.storm = p.storm if p.hp else 0
        if b.hp and len(self.live()) > 1:
            manual = (other_axis, other_commands) if "emperor" in self.players else None
            targets = self.targets("emperor")
            b.update(
                targets[0],
                self.t,
                self.fx,
                manual,
                speed if manual is not None else 1,
                targets[1:],
            )
        if h and h.hp and len(self.live()) > 1:
            manual_h = (h_axis, h_commands) if "horus" in self.players else None
            h.update(self.targets("horus"), self.t, self.fx, manual_h, speed if manual_h is not None else 1)
        for name, unit in self.roster.items():
            if name in PROFILES and unit.hp and len(self.live())>1:
                manual = (extras or {}).get(name,(0,())) if name in self.players else None
                unit.storm = p.storm if p.hp else 0
                unit.update(self.targets(name),self.t,self.fx,manual,speed if manual is not None else 1)
        if h or self.expanded:
            self.separate()
        if len(self.live()) > 1:
            self.supplies.update(self.round_frames, p, b, self.fx, h, self.roster)
        self.fx.audio.music(3 if h else b.phase)
        n = self.frames // 420
        sub = self.frames % 420
        self.speech = QUOTES[n % len(QUOTES)] if 20 <= sub < 193 else REPLIES[n % 3] if 202 <= sub < 293 else ""
        if p.storm and p.hp:
            for foe in self.targets("worm"):
                for i in range(3):
                    self.fx.burst(foe.x + 65 * sin(self.t * 11 + i), G, 1, "sand", 1.45)
        self.resolve(before)

    def draw(self, s):
        if self.scene:
            cinema.draw(s, self)
            return
        if self.result:
            cinema.splash(s, self.winner, 1, -1)
            return
        p, b, t, h = self.p, self.b, self.t, self.h
        if h:
            cinema.tint(s, "#370940", 45)
            if h.hp:
                h.marks(s, t)
        if b.hp:
            b.ground_marks(s, t)
        if p.storm and p.hp:
            for i in range(130):
                y = G - ((i * 137 + t * 78) % 207)
                x = (i * 41 + t * 250 + 31 * sin(y * 0.02 + t * 6)) % W
                line(s, "#ffe384", (x, y), (x + 3 + i % 12, y - 2))
        for key, unit in self.roster.items():
            if key in PROFILES and unit.hp:
                unit.marks(s,t)
        for unit in self.roster.values():
            if unit and unit.hp and unit.y < G:
                w = 46 if unit.y > G - 95 else 27
                pg.draw.ellipse(s, "#842335", (unit.x - w, G - 3, 2 * w, 7))
        if h and h.hp:
            h.draw(s, t)
        if b.hp:
            b.draw(s, t)
        if p.hp:
            p.draw(s, t)
        for key, unit in self.roster.items():
            if key in PROFILES and unit.hp:
                unit.draw(s,t)
        if self.supplies.box:
            self.supplies.box.draw(s, t)
        self.fx.draw(s)

    def overlay(self, out):
        if self.scene:
            cinema.overlay(out, self)
        elif self.result:
            ui.ending(out, self)
        else:
            if self.supplies.box:
                self.supplies.box.label(out)
            ui.hud(out, self)
            cinema.notice(out, self)


# Use SDL hardware scancodes so the Russian keyboard layout works too.
SCAN = {
    4: "left",
    7: "right",
    22: "down",
    26: "up",
    8: "skill",
    9: "basic",
    20: "guard",
    6: "ultimate",
    21: "retry",
    13: "2basic",
    14: "2special",
    15: "2skill",
    24: "2guard",
    12: "2ultimate",
}
KEY = {
    pg.K_a: "left",
    pg.K_d: "right",
    pg.K_s: "down",
    pg.K_w: "up",
    pg.K_LEFT: "2left",
    pg.K_RIGHT: "2right",
    pg.K_DOWN: "2down",
    pg.K_UP: "2up",
    pg.K_SPACE: "special",
    pg.K_f: "basic",
    pg.K_e: "skill",
    pg.K_q: "guard",
    pg.K_c: "ultimate",
    pg.K_j: "2basic",
    pg.K_k: "2special",
    pg.K_l: "2skill",
    pg.K_u: "2guard",
    pg.K_i: "2ultimate",
    pg.K_r: "retry",
    pg.K_ESCAPE: "back",
    pg.K_RETURN: "enter",
    pg.K_KP_ENTER: "enter",
}
BINDINGS = {
    "horus": {"basic": "claw", "special": "slam", "skill": "rift", "guard": "dash"},
    "worm": {
        "up": "up",
        "down": "down",
        "basic": "bite",
        "special": "jump",
        "skill": "storm",
    },
    "emperor": {
        "up": "lift",
        "down": "land",
        "basic": "slash",
        "special": "wave",
        "skill": "beam",
        "guard": "shield",
        "ultimate": "wrath",
    },
}


BINDINGS.update({name:{tag:tag for tag in BIND} for name in PROFILES})


class Game:
    def __init__(self):
        pg.mixer.pre_init(22050, -16, 2, 512)
        pg.init()
        pg.display.set_caption("Зубы песка • Шай-Хулуд против Императора Человечества")
        self.out = pg.display.set_mode(RES)
        pg.display.set_icon(head(2, False))
        self.world = pg.Surface((W, H))
        self.desert = Desert()
        self.audio = Audio()
        self.audio.music(0)
        self.fight = None
        self.page = "menu"
        self.parent = "menu"
        self.sel = 0
        self.first = "worm"
        self.second = None
        self.net = None
        self.pick_page = 0
        self.web = sys.platform == "emscripten"
        self.duel = False
        self.direct = False
        self.running = True
        self.time = 0
        self.held = set()
        self.actions = []

    def go(self, page):
        self.sel = 0
        self.actions.clear()
        self.held.clear()
        if page in ("audio", "help"):
            self.parent = self.page
        if page == "pause" and self.page == "fight":
            self.audio.pause(True)
        if page in ("fight", "menu"):
            self.audio.pause(False)
        if page == "menu":
            self.fight = None
            self.audio.stop_effects()
            self.audio.music(0)
        self.page = page
        if page == "setup":
            self.parent = "menu"
            self.sel = 4

    def start(self, intro=True):
        self.go("fight")
        self.audio.stop_effects()
        self.fight = Fight(self.audio, self.first, self.duel, self.direct, intro, self.second)
        if self.net:
            self.fight.online = True
            self.fight.local = self.fight.pair[self.net.index]

    def turn_page(self, delta):
        self.pick_page = (self.pick_page+delta) % len(ui.PAGES)
        if self.sel in ui.SLOTS:
            row,col = ui.selection_at(self.sel)
            ids = ui.setup_rows(self.pick_page)[row]
            self.sel = ids[min(col,len(ids)-1)]

    def choose(self):
        self.audio.play("select")
        if self.page in ("menu", "pause"):
            if self.sel == 0:
                if self.page == "menu":
                    self.go("setup")
                else:
                    self.go("fight")
            elif self.sel == 3:
                if self.page == "pause":
                    self.go("menu")
                else:
                    self.running = False
            else:
                self.go("help" if self.sel == 1 else "audio")
        elif self.page == "setup":
            if self.sel in ui.SLOTS:
                row, col = ui.selection_at(self.sel)
                key = ui.PAGES[self.pick_page][col]
                if row==0:
                    old=self.first
                    self.first=key
                    self.second=opponent(key,self.second if self.second!=key else old)
                else:
                    if key==self.first:
                        self.first=opponent(key,self.second)
                    self.second=key
            elif self.sel in (16,17):
                self.turn_page(1 if self.sel==17 else -1)
                self.sel=0
            elif self.sel == 11:
                if self.web:
                    import platform
                    platform.window.heresyLobby(SIDES.index(self.first))
                    self.go("lobby")
                else:
                    self.go("webinfo")
            elif self.sel in (2, 3):
                self.duel = self.sel == 3
            elif self.sel in (4, 5):
                self.direct = self.sel == 5
                self.start()
            else:
                self.go("menu")
        elif self.page == "webinfo":
            self.go("setup")
        elif self.page == "audio" and self.sel < 2:
            self.audio.adjust(self.sel, 0.1 if self.audio.volumes[self.sel] < 1 else -1)
        else:
            self.go(self.parent)

    def event(self, e):
        if e.type == pg.QUIT:
            self.running = False
            return
        if self.page == "lobby":
            return
        if self.net:
            self.net.event(self, e)
            return
        if e.type == pg.WINDOWFOCUSLOST:
            self.held.clear()
            if self.page == "fight" and not self.fight.result:
                self.go("pause")
            return
        if e.type in (pg.MOUSEMOTION, pg.MOUSEBUTTONDOWN) and self.page != "fight":
            for i, box in enumerate(ui.buttons(self.page,self.pick_page)):
                if box.collidepoint(e.pos):
                    self.sel = i
                    if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
                        if self.page == "audio" and i < 2:
                            self.audio.adjust(
                                i,
                                (e.pos[0] - box.x - 10) / (box.width - 20) - self.audio.volumes[i],
                            )
                            self.audio.play("select")
                        else:
                            self.choose()
                    break
            return
        if self.page=="setup" and e.type==pg.KEYDOWN and e.key in (pg.K_PAGEUP,pg.K_PAGEDOWN):
            self.turn_page(1 if e.key==pg.K_PAGEDOWN else -1)
            return
        if e.type in (pg.KEYDOWN, pg.KEYUP):
            action = SCAN.get(getattr(e, "scancode", 0), KEY.get(e.key))
        elif e.type in (pg.MOUSEBUTTONDOWN, pg.MOUSEBUTTONUP) and e.button == 1:
            action = "basic"
        else:
            return
        if not action:
            return
        if self.page != "fight" or (not self.duel and action in ("2left", "2right", "2down", "2up")):
            action = action.removeprefix("2")
        if e.type in (pg.KEYUP, pg.MOUSEBUTTONUP):
            self.held.discard(action)
            return
        if self.page == "fight":
            if self.fight.scene and action in ("enter", "special"):
                self.fight.skip()
                self.held.clear()
                self.actions.clear()
            elif self.fight.result:
                if action == "retry":
                    self.start()
                elif action == "back":
                    self.go("menu")
            elif action == "back":
                self.go("pause")
            elif self.fight.scene:
                return
            else:
                self.held.add(action)
                self.actions.append(action)
        elif action == "back":
            if self.page == "pause":
                self.go("fight")
            elif self.page == "webinfo":
                self.go("setup")
            elif self.page != "menu":
                self.go(self.parent)
        elif self.page == "setup" and action in ("up", "down", "left", "right"):
            rows = ui.setup_rows(self.pick_page)
            if self.sel in (16,17): self.sel=0
            row, col = next((r, row.index(self.sel)) for r,row in enumerate(rows) if self.sel in row)
            if action in ("left", "right"):
                col = (col + (1 if action == "right" else -1)) % len(rows[row])
            else:
                row = (row + (1 if action == "down" else -1)) % 4
            self.sel = rows[row][min(col,len(rows[row])-1)]
            self.audio.play("select")
        elif self.page == "webinfo":
            if action in ("enter", "special"):
                self.go("setup")
        elif action in ("down", "up"):
            self.sel = (self.sel + (1 if action == "down" else -1)) % len(ui.MENU[self.page])
            self.audio.play("select")
        elif action in ("enter", "special"):
            self.choose()
        elif action in ("left", "right") and self.page == "audio" and self.sel < 2:
            self.audio.adjust(self.sel, 0.1 if action == "right" else -0.1)
            self.audio.play("select")

    def read_side(self, side):
        prefix = "" if self.first == side else "2"
        if side not in self.fight.players:
            return 0, []
        axis = int(prefix + "right" in self.held) - int(prefix + "left" in self.held)
        binding = BINDINGS[side]
        actions = [binding[a[len(prefix) :]] for a in self.actions if a.startswith(prefix) and a[len(prefix) :] in binding]
        if prefix + "basic" in self.held and binding["basic"] not in actions:
            actions.append(binding["basic"])
        return axis, actions

    def tick(self):
        self.time += STEP
        if self.page == "lobby":
            import platform
            result = platform.window.heresyPoll()
            if result == -1:
                self.go("setup")
            elif result > 0:
                from netplay import Match
                self.net = Match(self, platform.window, result)
                self.start()
        elif self.net:
            self.net.tick(self)
        elif self.page == "fight":
            self.fight.update(*self.read_side("worm"), *self.read_side("emperor"), *self.read_side("horus"),
                              extras={k:self.read_side(k) for k in self.fight.players if k in PROFILES})
            self.actions.clear()

    def render(self):
        s = self.world
        f = self.fight
        if not f:
            self.desert.draw(s, self.time, 320 + 85 * sin(self.time * 0.25))
            menu_worm(s, self.time)
            king(s, 521, 191, self.time, -1, "menu", 1, False, 1.88)
        else:
            t = f.t + f.cut * STEP
            self.desert.draw(s, t, 320 + 185 * sin(t * 0.71) if f.scene else f.p.x)
            f.draw(s)
            if f.fx.shake > 0:
                x, y = round(sin(t * 131) * f.fx.shake), round(cos(t * 92) * f.fx.shake)
                s.scroll(x, y)
        pg.transform.scale(s, RES, self.out)
        if f:
            f.overlay(self.out)
        if self.net:
            self.net.overlay(self)
        elif self.page in ("setup", "lobby", "webinfo"):
            ui.setup(self.out, self)
        elif self.page != "fight":
            ui.menu(self.out, self.page, self.sel, self.audio)
        pg.display.flip()

    async def browser_loop(self):
        import platform

        page = platform.window
        page.document.getElementById("welcome").style.display = "none"
        page.canvas.focus()
        before = time.perf_counter()
        acc = 0.0
        body = page.document.body
        sample_start, presents = before, 0
        previous_scene = None
        while True:
            now = time.perf_counter()
            acc += min(0.1, now - before)
            before = now
            for event in pg.event.get():
                self.event(event)
            if not self.running:
                page.location.reload()
                return
            # Tolerate small requestAnimationFrame jitter around 16.67 ms.
            # Retain the fractional time so simulation speed never drifts.
            if acc >= STEP - 0.002:
                while acc >= STEP - 0.002:
                    self.tick()
                    acc -= STEP
                self.render()
                presents += 1
                if now - sample_start >= 1:
                    page.heresyFPS(round(presents / (now - sample_start)))
                    sample_start, presents = now, 0
                scene = self.fight.scene or self.fight.winner or "battle" if self.fight else self.page
                if previous_scene != scene:
                    body.dataset.scene = previous_scene = scene
            await asyncio.sleep(0)

    def loop(self):
        clock = pg.time.Clock()
        acc = 0
        while self.running:
            acc += min(clock.tick(FPS) / 1000, 0.1)
            for event in pg.event.get():
                self.event(event)
            while acc >= STEP:
                self.tick()
                acc -= STEP
            self.render()
        pg.quit()


async def run_game():
    GameObj = Game()
    await GameObj.browser_loop()


if __name__ == "__main__":
    if sys.platform == "emscripten":
        asyncio.run(run_game())
    else:
        Game().loop()

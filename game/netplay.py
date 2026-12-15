"""Ordered player input for two peers running the same fixed-step simulation."""
from settings import pg, CYAN, GOLD
import interface as ui

KEYS = ("left", "right", "up", "down", "basic", "special", "skill", "guard", "ultimate", "enter", "retry")
BITS = {name: 1 << idx for idx, name in enumerate(KEYS)}


class Match:
    def __init__(self, game, bridge, code):
        from main import SIDES
        self.bridge = bridge
        self.index = code // 100 - 1
        game.first, game.second = SIDES[code // 10 % 10], SIDES[code % 10]
        game.duel, game.direct = True, False
        self.wait = self.leaving = 0
        self.votes = set()

    def event(self, game, event):
        from main import SCAN, KEY
        if event.type == pg.WINDOWFOCUSLOST:
            game.held.clear()
            game.actions.clear()
            return
        if event.type in (pg.KEYDOWN, pg.KEYUP):
            key = SCAN.get(getattr(event, "scancode", 0), KEY.get(event.key))
        elif event.type in (pg.MOUSEBUTTONDOWN, pg.MOUSEBUTTONUP) and event.button == 1:
            key = "basic"
        else:
            return
        if not key:
            return
        key = key.removeprefix("2")
        if event.type in (pg.KEYUP, pg.MOUSEBUTTONUP):
            game.held.discard(key)
        elif key == "back" and not getattr(event,"repeat",False):
            if self.leaving or game.fight.finished:
                self.bridge.heresyLeave()
                self.close(game,"setup")
            else:
                self.leaving = 150
        elif key in BITS and key not in game.held:
            game.held.add(key)
            game.actions.append(key)

    def close(self, game, destination):
        game.net = None
        game.first = game.fight.local
        game.second = None
        game.duel = False
        game.go("menu")
        game.go(destination)

    def tick(self, game):
        from main import BINDINGS, SIDES
        self.leaving = max(0, self.leaving - 1)
        keys = set(game.actions) | (game.held & {"left", "right", "basic"})
        data = self.bridge.heresyStep(sum(BITS[k] for k in keys))
        if data < 0:
            self.close(game, "lobby")
            return
        if data:
            game.actions.clear()
        if data < 2:
            self.wait += 1
            return
        self.wait = 0
        masks = ((data - 2) % 2048, (data - 2) // 2048)
        f = game.fight
        if f.scene:
            if any(mask & (BITS["enter"] | BITS["special"]) for mask in masks):
                f.skip()
            else:
                f.update()
        elif f.finished:
            self.votes.update(i for i, mask in enumerate(masks) if mask & BITS["retry"])
            if len(self.votes) == 2:
                self.votes.clear()
                game.start()
        else:
            inputs = dict.fromkeys(SIDES, (0, ()))
            for side, mask in zip(f.pair, masks):
                axis = int(bool(mask & BITS["right"])) - int(bool(mask & BITS["left"]))
                actions = [attack for key, attack in BINDINGS[side].items() if mask & BITS[key]]
                inputs[side] = axis, actions
            f.update(*inputs["worm"], *inputs["emperor"], *inputs["horus"])

    def overlay(self, game):
        if self.leaving:
            hint = "Ещё раз Esc — покинуть комнату"
        elif self.wait > 35:
            hint = "Ждём соперника…"
        elif self.votes:
            hint = "Ждём согласия соперника" if self.index in self.votes else "Соперник предлагает реванш • R"
        else:
            return
        ui.frame(game.out, 392, 152, 496, 48, "#241634", GOLD)
        ui.text(game.out, hint, 640, 176, 21, CYAN)

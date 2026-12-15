"""Fixed-step duel with local prediction and bounded rollback."""
from settings import pg, CYAN, GOLD
import interface as ui

KEYS = ("left", "right", "up", "down", "basic", "special", "skill", "guard", "ultimate", "enter", "retry")
BITS = {name: 1 << idx for idx, name in enumerate(KEYS)}


# The bridge packs two 11-bit masks into one JS number. MORE indicates that
# this packet also confirms later simulated frames. Drain these before rendering.
MORE = 1 << 23
CATCH_UP = 1 << 24
HELD = BITS["left"] | BITS["right"] | BITS["basic"]


class Checkpoint:
    """Keep the original object graph (including Horus.mark and King.struck).
    Copy the mutable parts of combat, never textures, mixer channels or the map.
    Particle randomness is cosmetic and has no influence on the combat clock.
    """
    def __init__(self, game, votes):
        f = self.fight = game.fight
        self.votes = votes.copy()
        self.states = []
        for obj in dict.fromkeys((f, f.p, f.b, f.h, f.bot, f.supplies, f.supplies.box, f.fx, *f.roster.values())):
            if obj is None:
                continue
            state = vars(obj).copy()
            if "cool" in state:
                state["cool"] = obj.cool.copy()
            if obj is f.p:
                state["tail"] = [point[:] for point in obj.tail]
            elif obj is f.b:
                state["struck"] = obj.struck.copy()
            elif obj is f.fx:
                state["bits"] = obj.bits.copy()
                state["labels"] = [label[:] for label in obj.labels]
            self.states.append((obj, state))

    def restore(self, game, match):
        game.fight = self.fight
        match.votes = self.votes
        for obj, state in self.states:
            obj.__dict__ = state


class FrameAudio:
    """Replay new cues, but never play the same cue twice for a corrected frame."""
    def __init__(self, audio):
        self.audio = audio
        self.heard = set()

    def play(self, name):
        if name not in self.heard:
            self.heard.add(name)
            self.audio.play(name)

    def stop_effects(self):
        if None not in self.heard:
            self.heard.add(None)
            self.audio.stop_effects()

    def music(self, track):
        self.audio.music(track)

    def radio(self, active):
        self.audio.radio(active)


class Match:
    def __init__(self, game, bridge, code):
        from main import SIDES
        self.bridge = bridge
        # Legacy codes remain useful for saved matches and regression tests.
        radix = 100 if code>=10000 else 10
        self.index = code // (radix*radix) - 1
        game.first, game.second = SIDES[code // radix % radix], SIDES[code % radix]
        game.duel, game.direct = True, False
        self.wait = self.leaving = 0
        self.votes = set()
        self.pending = []
        self.prediction = 0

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
        self.leaving = max(0, self.leaving - 1)
        if self.exchange(game):
            # One extra fixed step, never a second render or a repeated keydown.
            self.exchange(game)

    def exchange(self, game):
        keys = set(game.actions) | (game.held & {"left", "right", "basic"})
        mine = sum(BITS[k] for k in keys)
        data = self.bridge.heresyStep(mine)
        if data < 0:
            self.close(game, "lobby")
            return
        if data == 0:
            self.wait += 1
            return
        game.actions.clear()
        self.wait = 0
        confirmed = []
        while data >= 2:
            packet = (data & (MORE - 1)) - 2
            confirmed.append((packet & 2047, packet >> 11))
            if not data & MORE:
                break
            data = self.bridge.heresyStep(-1)
        self.advance(game, mine, confirmed)
        return bool(data & CATCH_UP)

    def advance(self, game, mine, confirmed):
        # The input just sampled belongs to the newest frame. Acknowledgements
        # belong to the oldest pending frames and may arrive in one batch.
        self.pending.append((mine, None, None, None))
        replay = False
        for i, masks in enumerate(confirmed):
            _, guessed, snapshot, cues = self.pending[i]
            actual = masks[1-self.index]
            self.prediction = actual & HELD
            if guessed is not None and guessed != actual and not replay:
                snapshot.restore(game, self)
                replay = True
            if replay or guessed is None:
                self.simulate(game, masks, cues)
        del self.pending[:len(confirmed)]
        if not self.pending:
            return
        # Rewind at most once per packet. Do not predict a second jump, dodge,
        # scene skip or rematch vote when a single press arrived late.
        start = 0 if replay else len(self.pending)-1
        for i in range(start, len(self.pending)):
            local, _, _, cues = self.pending[i]
            checkpoint = Checkpoint(game, self.votes)
            cues = cues or FrameAudio(game.audio)
            self.pending[i] = local, self.prediction, checkpoint, cues
            pair = (local, self.prediction)
            self.simulate(game, pair if self.index == 0 else pair[::-1], cues)

    def simulate(self, game, masks, cues):
        if cues is None:
            self.apply(game, masks)
            return
        game.fight.fx.audio = cues
        try:
            self.apply(game, masks)
        finally:
            game.fight.fx.audio = game.audio

    def apply(self, game, masks):
        from main import BINDINGS, SIDES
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
            f.update(*inputs["worm"], *inputs["emperor"], *inputs["horus"], extras=inputs)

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

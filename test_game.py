"""Regression tests. All three complete fights use only normal player inputs."""

import os

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
import unittest
from main import Game, pg, RES, STEP
import interface


def battle_input(f):
    p, b = f.p, f.b
    commands = ["bite", "storm"]
    if (b.phase == 2 and b.y < 180 and b.state != "shield") or (
        b.state == "warn" and b.left < 0.2
    ):
        commands.append("jump")
    axis = 0
    if b.state == "warn" and b.active == "wrath":
        axis = 1 if p.x < 320 else -1
    elif abs(p.x - b.x) > 50:
        axis = 1 if p.x < b.x else -1
    if b.phase == 3 and b.hp <= 120 and b.state != "rest":
        commands = ["down"] if b.active != "wrath" else ["up"]
    elif b.state == "rest" and p.buried:
        commands.insert(0, "up")
    return axis, commands


class TestGame(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = Game()

    def setUp(self):
        self.g.first = "worm"
        self.g.duel = False
        self.g.direct = False
        self.g.start(intro=False)
        self.f = self.g.fight
        self.p = self.f.p
        self.b = self.f.b

    def key(self, k, sc=0):
        self.g.event(pg.event.Event(pg.KEYDOWN, key=k, scancode=sc))
        self.g.event(pg.event.Event(pg.KEYUP, key=k, scancode=sc))

    def test_ui(self):
        g = self.g
        g.go("menu")
        g.render()
        self.assertEqual(g.out.get_size(), RES)
        self.key(pg.K_DOWN)
        self.key(pg.K_RETURN)
        self.assertEqual(g.page, "help")
        g.render()
        self.key(pg.K_ESCAPE)
        for i in [2, 0]:
            pos = interface.buttons(g.page)[i].center
            g.event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=pos))
        self.assertEqual(g.page, "audio")
        self.assertAlmostEqual(g.audio.volumes[0], 0.5, places=1)
        g.render()
        self.key(pg.K_ESCAPE)
        self.key(pg.K_RETURN)
        self.assertEqual(g.page, "setup")
        g.render()
        self.key(pg.K_RETURN)
        self.key(pg.K_ESCAPE)
        g.render()
        for i in range(600):
            g.tick()
        self.assertEqual(g.fight.t, 0)
        self.key(pg.K_ESCAPE)
        self.key(pg.K_RETURN)
        self.key(0, 22)
        g.tick()
        self.assertTrue(g.fight.p.buried)
        g.event(pg.event.Event(pg.WINDOWFOCUSLOST))
        self.assertEqual(g.page, "pause")

    def test_collisions(self):
        p, b, fx = self.p, self.b, self.f.fx
        p.act("bite", fx)
        p.attack(b, fx)
        self.assertEqual(b.hp, 1000)
        b.x = p.x + 58
        p.attack(b, fx)
        p.attack(b, fx)
        self.assertEqual(b.hp, 975)
        p.act("jump", fx)
        for i in range(70):
            p.move(0, i * STEP, fx)
            p.attack(b, fx)
        self.assertEqual(b.hp, 925)
        self.assertFalse(p.air)
        b.state = "shield"
        b.hurt(25, fx, "bite")
        self.assertEqual(b.hp, 925)

    def test_dive(self):
        p, fx = self.p, self.f.fx
        p.act("down", fx)
        self.g.render()
        self.assertFalse(p.hurt(52, fx))
        self.assertTrue(p.hurt(80, fx, True))
        self.assertEqual(p.hp, 420)
        for i in range(278):
            p.move(-1, i * STEP, fx)
        self.assertFalse(p.buried)
        self.assertEqual(p.x, 32)
        self.assertLess(p.stamina, 3)
        for i in range(500):
            p.move(1, i * STEP, fx)
        self.assertEqual((p.x, p.stamina), (608, 100))

    def test_timer_reset(self):
        for i in range(65):
            self.f.update()
        self.assertGreater(self.p.last, 1)
        self.p.hurt(44, self.f.fx)
        self.assertEqual(self.p.last, 0)

    def test_storm(self):
        self.f.update(0, ["storm"])
        self.assertGreater(self.p.storm, 3)
        last = self.b.left
        self.f.update()
        self.assertAlmostEqual(last - self.b.left, STEP)
        for i in range(220):
            self.f.update()
        self.assertEqual(self.b.hp, 972)
        self.assertEqual(self.p.storm, 0)
        self.assertGreater(self.p.cool["storm"], 6)

    def test_evasion(self):
        self.b.x = self.p.x + 84
        self.f.update(0, ["jump"])
        for i in range(12):
            self.f.update()
        self.assertGreater(self.b.dodge, 0)

    def test_animation(self):
        self.g.render()
        before = pg.image.tobytes(self.g.out, "RGB")
        for i in range(20):
            self.g.tick()
        self.g.render()
        self.assertNotEqual(before, pg.image.tobytes(self.g.out, "RGB"))
        self.assertTrue(self.g.audio.enabled)
        self.assertEqual(len(self.g.audio.bank), 24)
        self.assertTrue(all(v.get_length() > 0 for v in self.g.audio.bank.values()))

    def finish(self, outcome):
        self.assertEqual(self.f.result, outcome)
        for i in range(400):
            self.g.tick()
            if i % 18 == 0:
                self.g.render()
        self.assertTrue(self.f.finished)
        self.key(pg.K_r)
        self.assertIsNone(self.g.fight.result)
        self.assertEqual(self.g.fight.p.hp, 500)

    def test_win(self):
        seen = set()
        for i in range(4000):
            self.f.update(*battle_input(self.f))
            b = self.b
            seen.add((b.phase, b.active if b.state == "warn" else b.state))
            if i % 27 == 0:
                self.g.render()
            if self.f.result:
                break
        for pair in [
            (1, "slash"),
            (1, "wave"),
            (2, "shield"),
            (2, "beam"),
            (2, "rest"),
            (3, "wrath"),
            (3, "rest"),
        ]:
            self.assertIn(pair, seen)
        self.assertEqual(self.b.hp, 0)
        self.finish("win")

    def test_loss(self):
        for i in range(3000):
            self.g.tick()
            if self.f.result:
                break
        self.assertEqual(self.p.hp, 0)
        self.finish("loss")

    def test_rebellion(self):
        for i in range(3600):
            hide = self.b.state == "hit" or (
                self.b.state == "warn" and self.b.left < 0.23
            )
            self.f.update(0, ["down" if hide else "up"])
            if i < 3599:
                self.assertIsNone(self.f.result)
        self.assertEqual(self.f.t, 60)
        self.assertEqual(self.p.hp, 500)
        self.assertEqual(self.f.scene, "arrival")
        self.assertIsNone(self.f.result)
        for i in range(300):
            self.g.tick()
            if i % 35 == 0:
                self.g.render()
        self.assertEqual(len(self.f.live()), 3)
        self.assertEqual(self.f.frames, 3600)
        self.assertEqual(self.f.h.hp, 600)

    def test_setup_mouse_and_duel(self):
        g = self.g
        g.go("menu")
        self.key(pg.K_RETURN)
        for i in [1, 3, 4]:
            g.event(
                pg.event.Event(
                    pg.MOUSEBUTTONDOWN,
                    button=1,
                    pos=interface.buttons("setup")[i].center,
                )
            )
        f = g.fight
        self.assertTrue(f.duel)
        self.key(pg.K_RETURN)
        self.assertEqual(f.first, "emperor")
        self.assertIsNone(f.bot)
        for i in range(150):
            g.tick()
        self.assertEqual((f.p.x, f.b.x), (134, 513))
        for k in (pg.K_a, pg.K_RIGHT):
            g.event(pg.event.Event(pg.KEYDOWN, key=k))
        for i in range(30):
            g.tick()
        for k in (pg.K_a, pg.K_RIGHT):
            g.event(pg.event.Event(pg.KEYUP, key=k))
        self.assertLess(f.b.x, 460)
        self.assertGreater(f.p.x, 180)
        self.key(pg.K_l)
        self.key(pg.K_q)
        g.tick()
        self.assertGreater(f.p.storm, 3)
        self.assertEqual(f.b.state, "shield")
        g.render()

    def test_duel_swap_and_result(self):
        g = self.g
        g.duel = True
        g.start(intro=False)
        self.key(pg.K_s)
        self.key(pg.K_i)
        g.tick()
        self.assertTrue(g.fight.p.buried)
        self.assertEqual(g.fight.b.active, "wrath")
        for i in range(95):
            g.tick()
        self.assertEqual(g.fight.p.hp, 420)
        self.key(pg.K_w)
        for i in range(2400):
            if g.fight.b.state == "move":
                self.key(pg.K_l)
                self.key(pg.K_i)
            g.tick()
            if g.fight.result:
                break
        self.f = g.fight
        self.finish("loss")
        self.assertTrue(g.fight.duel)
        self.assertEqual(g.fight.first, "worm")

    def test_worm_bot(self):
        g = self.g
        g.first = "emperor"
        g.start(intro=False)
        for i in range(2900):
            g.tick()
            if g.fight.result:
                break
        self.assertEqual(g.fight.result, "win")
        self.assertEqual(g.fight.p.hp, 500)
        g.render()

    def test_pilot(self):
        g = self.g
        g.first = "emperor"
        g.start(intro=False)
        self.f = g.fight
        for i in range(4900):
            self.f.update(0, (), 0, ("wrath", "beam", "shield", "wave", "slash"))
            if i % 45 == 0:
                g.render()
            if self.f.result:
                break
        self.assertEqual(self.f.p.hp, 0)
        self.finish("loss")
        self.assertEqual(g.fight.first, "emperor")

    def test_flight_and_inputs(self):
        g = self.g
        g.first = "emperor"
        g.start(intro=False)
        b = g.fight.b
        self.key(pg.K_w)
        for i in range(28):
            g.tick()
        self.assertLess(b.y, 160)
        self.key(pg.K_s)
        for i in range(35):
            g.tick()
        self.assertEqual(b.y, 232)
        self.key(pg.K_e)
        g.tick()
        self.assertEqual(b.active, "beam")
        self.assertGreater(b.cool["beam"], 3.5)
        self.key(pg.K_ESCAPE)
        pause = b.left
        for i in range(270):
            g.tick()
        self.assertEqual(b.left, pause)
        self.key(pg.K_ESCAPE)

    def test_foodhub_spawn_expiry(self):
        g = self.g
        g.duel = True
        g.start(intro=False)
        boxes = g.fight.supplies
        for i in range(239):
            g.tick()
        self.assertIsNone(boxes.box)
        g.tick()
        self.assertLess(boxes.box.y, 0)
        for i in range(135):
            g.tick()
        g.render()
        self.assertTrue(0 < boxes.box.y < 260)
        for i in range(90):
            g.tick()
        self.assertTrue(boxes.box.landed)
        for i in range(410):
            g.tick()
        self.assertIsNone(boxes.box)
        for i in range(100):
            g.tick()
        self.assertEqual(boxes.count, 2)

    def test_foodhub_pickups(self):
        from supplies import Delivery

        p, b, fx = self.p, self.b, self.f.fx
        box = Delivery(p.x)
        box.y = 266
        box.landed = True
        self.assertTrue(box.tick(p, b, fx))
        p.hp = 400
        p.buried = True
        self.assertTrue(box.tick(p, b, fx))
        p.buried = False
        self.assertFalse(box.tick(p, b, fx))
        self.assertEqual(p.hp, 475)
        box = Delivery(b.x)
        box.y = 161
        b.y = 160
        b.hp = 599
        self.assertFalse(box.tick(p, b, fx))
        self.assertEqual(b.hp, 749)
        b.hp = 990
        box = Delivery(b.x)
        box.y = 166
        self.assertFalse(box.tick(p, b, fx))
        self.assertEqual(b.hp, 1000)

    def test_foodhub_contest(self):
        from supplies import Delivery

        box = Delivery(300)
        box.y = 266
        box.landed = True
        self.p.x, self.b.x = 269, 318
        self.p.hp, self.b.hp = 410, 800
        self.f.supplies.box = box
        self.f.supplies.update(615, self.p, self.b, self.f.fx)
        self.assertEqual((self.p.hp, self.b.hp), (410, 950))
        self.assertIsNone(self.f.supplies.box)

    def test_skip_and_pause(self):
        g = self.g
        g.go("setup")
        g.sel = 5
        g.choose()
        f = g.fight
        self.assertEqual(f.scene, "intro")
        for _ in range(133):
            g.tick()
        self.key(pg.K_ESCAPE)
        for _ in range(100):
            g.tick()
        self.assertEqual(f.cut, 133)
        self.key(pg.K_ESCAPE)
        self.key(pg.K_RETURN)
        self.assertEqual(f.scene, "arrival")
        self.key(pg.K_SPACE)
        self.assertIsNone(f.scene)
        self.assertEqual(f.frames, 0)
        self.assertEqual(len(f.live()), 3)
        g.tick()
        self.assertEqual(f.p.air, 0)

    def test_cinematic_frames(self):
        g = self.g
        g.direct = True
        g.start()
        f = g.fight
        for i in range(720):
            g.tick()
            if i % 20 == 0:
                g.render()
        self.assertEqual(f.t, 0)
        self.assertIsNotNone(f.h)
        for winner in f.roster:
            for victim in f.roster:
                if victim == winner:
                    continue
                f.winner, f.victim = winner, victim
                f.result = "final"
                f.show("finish")
                for i in range(342):
                    g.tick()
                    if i % 29 == 0:
                        g.render()
                self.assertTrue(f.finished)
                g.render()

    def test_office_and_pause(self):
        g = self.g
        g.duel = True
        g.start(intro=False)
        f = g.fight
        for _ in range(539):
            g.tick()
        self.assertEqual(f.slow, 0)
        a, b = f.p.x, f.b.x
        f.update(1, (), -1, ())
        self.assertEqual(f.slow, 240)
        self.assertAlmostEqual(f.p.x - a, 173 * STEP * 0.6)
        self.assertAlmostEqual(b - f.b.x, 165 * STEP * 0.6)
        g.render()
        self.key(pg.K_ESCAPE)
        for _ in range(200):
            g.tick()
        self.assertEqual(f.slow, 240)
        self.key(pg.K_ESCAPE)
        for _ in range(239):
            g.tick()
        self.assertEqual(f.slow, 1)
        a = f.p.x
        f.update(1)
        self.assertEqual(f.slow, 0)
        self.assertAlmostEqual(f.p.x - a, 173 * STEP)

    def test_solo_mobility(self):
        from main import Fight

        for first in ("worm", "emperor"):
            f = Fight(self.g.audio, first, intro=False)
            f.round_frames = 539
            a, b = f.p.x, f.b.x
            f.update(1, (), -1, ())
            if first == "worm":
                self.assertAlmostEqual(f.p.x - a, 173 * STEP * 0.6)
                self.assertAlmostEqual(b - f.b.x, 94 * STEP)
            else:
                self.assertAlmostEqual(f.p.x - a, 173 * STEP)
                self.assertAlmostEqual(b - f.b.x, 165 * STEP * 0.6)

    def test_multi_target(self):
        from main import Fight

        f = Fight(self.g.audio, "worm", True, True, False)
        p, b, h = f.p, f.b, f.h
        p.x, h.x = 110, 170
        b.x = 360
        p.act("storm", f.fx)
        p.attack(h, f.fx, [b])
        self.assertEqual((h.hp, b.hp), (596, 996))
        b.prepare(p, f.fx, "beam")
        h.x = p.x + 50
        for _ in range(3):
            b.impact(p, f.fx)
            b.impact(h, f.fx)
        self.assertEqual((p.hp, h.hp), (445, 541))

    def test_horus_food(self):
        from supplies import Delivery
        from warmaster import Horus

        h = Horus()
        h.hp = 453
        box = Delivery(h.x)
        box.landed = True
        box.y = 266
        self.assertFalse(box.tick(self.p, self.b, self.f.fx, h))
        self.assertEqual(h.hp, 543)

    def test_three_winners(self):
        g = self.g
        for expected in ("worm", "emperor", "horus"):
            g.direct = True
            g.duel = expected == "horus"
            g.first = "emperor" if expected == "emperor" else "worm"
            g.start(intro=False)
            f = g.fight
            seen_two = False
            for i in range(6500):
                if expected == "worm":
                    targets = f.targets("worm")
                    d = 1 if targets and targets[0].x > f.p.x else -1
                    # Dodge telegraphed hits instead of winning by spamming all keys.
                    if any(u.state == "warn" and u.active not in ("slam","wrath") and u.left < .24 for u in targets):
                        f.update(d, ["down"])
                    elif f.p.buried and any(u.state == "hit" for u in targets):
                        f.update(d)
                    else:
                        f.update(d, ["up","bite","storm","jump"])
                elif expected == "emperor":
                    f.update(0, [], 0, ["wrath", "beam", "shield", "wave", "slash"])
                else:
                    g.tick()
                if i % 130 == 0:
                    g.render()
                if len(f.live()) == 2:
                    self.assertIsNone(f.result)
                    seen_two = True
                if f.result:
                    break
            self.assertTrue(seen_two)
            self.assertEqual(f.live(), [expected])
            self.assertEqual(f.winner, expected)
            self.assertEqual(f.scene, "finish")
            self.assertNotEqual(f.winner, f.victim)
            self.key(pg.K_RETURN)
            self.assertTrue(f.finished)
            g.render()

    def test_all_matchups(self):
        from itertools import permutations
        from main import SIDES, Fight
        for a,b in permutations(SIDES,2):
            for duel in (True,False):
                f = Fight(self.g.audio,a,duel,False,True,b)
                self.assertEqual(set(f.live()),{a,b})
                self.assertEqual(f.players,(a,b) if duel else (a,))
                self.g.fight=f
                self.g.render()
                f.skip()
                for _ in range(90):
                    f.update()
                self.g.render()
                self.assertEqual(set(f.live()),{a,b})
                f.roster[b].hp = 0
                f.resolve((a,b))
                self.assertEqual(f.winner,a)
                for frame in (0,150,212,324):
                    f.cut=frame
                    self.g.render()
                f.skip()
                self.g.render()

    def test_horus_moves(self):
        from main import Fight
        for attack in ("claw","rift","slam","dash"):
            f = Fight(self.g.audio,"horus",True,False,False,"worm")
            f.p.x=f.h.x-76
            x=f.h.x
            f.update(0,[],0,[],1,[attack])
            self.assertGreater(f.h.cool[attack],0)
            for _ in range(75):
                f.update()
            if attack == "dash":
                self.assertGreater(f.h.x,x)
            else:
                self.assertLess(f.p.hp,500)
        self.g.first="horus"
        self.g.second="emperor"
        self.g.duel=True
        self.g.start(False)
        self.key(pg.K_SPACE)
        self.key(pg.K_l)
        self.g.tick()
        self.assertEqual(self.g.fight.h.active,"slam")
        self.assertEqual(self.g.fight.b.active,"beam")
        self.g.second=None

    def test_no_interrupted_cast(self):
        b,p,fx=self.b,self.p,self.f.fx
        b.prepare(p,fx,"beam")
        b.hp=702
        b.hurt(4,fx,"storm")
        self.assertEqual((b.phase,b.state,b.active),(2,"warn","beam"))
        p.storm=3
        delay=b.left
        b.update(p,.1,fx)
        self.assertAlmostEqual(b.left,delay-STEP)

    def test_charging_and_underground(self):
        p,b,fx=self.p,self.b,self.f.fx
        p.stamina=20
        p.act("jump",fx)
        self.assertFalse(p.windup)
        p.act("down",fx)
        b.x=p.x
        b.prepare(p,fx,"wave")
        b.impact(p,fx)
        self.assertEqual(p.hp,500)
        p.depth_time=1.5
        b.impact(p,fx)
        self.assertEqual(p.hp,474)

    def test_input_stream(self):
        from main import Game
        from netplay import BITS, Match
        class Bridge:
            data=0
            def heresyStep(self, mask):
                return self.data
        peer=Bridge()
        games=[Game(),Game()]
        for game,code in zip(games,[121,221]):
            game.net=Match(game,peer,code)
            game.start()
        self.assertEqual([g.fight.local for g in games], ["horus","emperor"])
        for i in range(480):
            if i==0:
                peer.data=2+BITS["enter"]
            elif i==1:
                peer.data=0
            else:
                peer.data=2+(BITS["basic"]|BITS["right"])+2048*(BITS["left"]|BITS["basic"])
            for game in games:
                game.tick()
            self.assertEqual([(u.x,u.hp) for u in games[0].fight.roster.values()],
                             [(u.x,u.hp) for u in games[1].fight.roster.values()])
        self.assertLess(games[0].fight.b.hp,1000)
        self.assertLess(games[0].fight.h.hp,760)
        for game in games:
            game.fight.result="loss"
            peer.data=2+BITS["retry"]
            game.tick()
            self.assertTrue(game.fight.finished)
            peer.data=2+2048*BITS["retry"]
            game.tick()
            self.assertEqual(game.fight.scene,"intro")
            peer.data=-1
            game.tick()
            self.assertEqual(game.page,"lobby")
            self.assertIsNone(game.net)

class RollbackTests(unittest.TestCase):
    def make_game(self, code, intro=False):
        from netplay import Match
        g = Game()
        g.net = Match(g, None, code)
        g.start(intro)
        return g

    def state(self, g):
        f = g.fight
        return (f.frames, f.cut, f.scene, f.winner, f.result, f.slow,
                f.supplies.count, vars(f.supplies.box) if f.supplies.box else None,
                [(k, u.hp, u.x, u.y, u.cool, getattr(u, "state", None))
                 for k, u in f.roster.items()], f.p.tail, f.p.stamina, f.p.buried,
                f.p.storm, f.b.phase, f.b.left, g.net.votes)

    def test_move_before_remote_input(self):
        from netplay import BITS
        for index in (0, 1):
            g = self.make_game(101 + index * 100)
            unit = g.fight.roster[g.fight.local]
            start_x = unit.x
            g.net.advance(g, BITS["right" if not index else "left"], [])
            self.assertNotEqual(unit.x, start_x)
            self.assertEqual(g.fight.frames, 1)

    def test_late_inputs_match_reference(self):
        from netplay import BITS
        from random import Random
        for code in (101, 102, 121):
            rng = Random(303)
            base, a, b = [self.make_game(c, True) for c in (code, code, code+100)]
            queues = [[], []]
            for t in range(1200):
                commands = []
                for i in (0, 1):
                    mask = BITS["right" if not i else "left"] if t % 187 < 121 else 0
                    if t % 95 < 50:
                        mask |= BITS["basic"]
                    if rng.random() < 0.1:
                        mask |= 1 << rng.choice([2,3,5,6,7,8])
                    commands.append(mask)
                if t == 4:
                    commands[1] = BITS["enter"]
                base.net.apply(base, commands)
                for i, g in enumerate((a,b)):
                    queues[i].append(commands)
                    flush = t % 60 == 59 or len(queues[i]) == 45 or rng.random() < .05
                    g.net.advance(g, commands[i], queues[i] if flush else [])
                    if flush:
                        queues[i].clear()
                        self.assertEqual(self.state(g), self.state(base), (code, t, i))

    def test_rollback_of_finish_and_rematch(self):
        from netplay import BITS
        base = self.make_game(101)
        g = self.make_game(101)
        for obj in (base,g):
            obj.fight.b.x = obj.fight.p.x + 44
            obj.fight.b.hp = 25
        bite, guard = BITS["basic"], BITS["guard"]
        inputs = [(0,guard), (bite,0)]
        g.net.advance(g,0,[])
        g.net.advance(g,bite,[])
        self.assertEqual(g.fight.scene,"finish")
        for pair in inputs+[(0,0)]:
            base.net.apply(base,pair)
        g.net.advance(g,0,inputs+[(0,0)])
        self.assertEqual(self.state(g),self.state(base))
        self.assertIsNone(g.fight.winner)
        g.fight.result="win"
        retry = BITS["retry"]
        g.net.advance(g, retry, [])
        g.net.advance(g, 0, [(retry,retry),(0,0)])
        self.assertEqual(g.fight.scene, "intro")
        self.assertFalse(g.net.votes)

    def test_slow_client_uses_extra_tick_without_repeating_skill(self):
        from netplay import BITS, CATCH_UP
        g = self.make_game(101)
        sent = []
        class Bridge:
            def heresyStep(self, mask):
                sent.append(mask)
                return (2 + mask) | CATCH_UP
        g.net.bridge = Bridge()
        g.actions.append('skill')
        g.held.add('right')
        g.tick()
        self.assertEqual(sent, [BITS['right'] | BITS['skill'], BITS['right']])
        self.assertEqual(g.fight.frames, 2)



class LegionTests(unittest.TestCase):
    def setUp(self):
        self.g=Game()
        self.g.go("fight")

    def test_paged_fighters(self):
        from main import SIDES
        g=Game()
        g.go("setup")
        seen=set()
        for page, fighters in enumerate(interface.PAGES):
            self.assertEqual(g.pick_page,page)
            g.sel=0
            for key in fighters:
                g.choose()
                self.assertEqual(g.first,key)
                seen.add(g.first)
                g.event(pg.event.Event(pg.KEYDOWN,key=pg.K_RIGHT))
            g.render()
            g.event(pg.event.Event(pg.KEYDOWN,key=pg.K_PAGEDOWN))
        self.assertEqual(seen,set(SIDES))
        self.assertEqual(g.pick_page,0)
        g.sel=12
        g.choose()
        self.assertEqual((g.first,g.second),("curze","worm"))
        g.sel=17
        g.choose()
        g.sel=8
        g.choose()
        self.assertEqual((g.first,g.second),("curze","lion"))

    def test_new_roster_slot(self):
        from main import SIDES
        self.assertEqual(list(map(len, interface.PAGES)), [6,5,5,5])
        self.assertEqual(interface.fighter_count(len(SIDES)), "21 БОЕЦ")
        self.assertEqual(SIDES[20], "leto")
        g = self.g
        g.go("setup")
        for idx,other in [(18,13), (19,15)]:
            rect = interface.buttons("setup",0)[idx]
            self.assertLessEqual(rect.right,1185)
            g.event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=rect.center))
            self.assertEqual(g.first if idx==18 else g.second,"leto")
            g.turn_page(1)
            self.assertEqual(g.sel,other)
            g.turn_page(-1)

    def test_leto(self):
        from main import Fight
        from netplay import Match
        from echoes import ECHO
        for other in ("emperor","worm"):
            self.assertIn(("leto", other), ECHO)
            self.assertIn((other, "leto"), ECHO)
        f = Fight(self.g.audio,"leto",True,True,False,"emperor")
        self.assertEqual(f.live(), ["leto","emperor","horus"])
        u = f.roster["leto"]
        u.x, f.b.x = 200, 320
        u.begin("skill",f.b,f.fx,False)
        for i in range(60):
            u.update([f.b],i/60,f.fx,(0,()),1)
        self.assertEqual(f.b.x,395)
        u.cool["special"] = 3
        u.begin("guard",f.b,f.fx,False)
        for source, expected in (("storm",3),("blade",0),("blade",3)):
            u.hurt(71,f.fx,source)
            self.assertEqual(u.cool["special"],expected)
            self.assertEqual(u.hp,855)
            u.cool["special"] = 3
        for code in (12010,21920):
            g=Game()
            g.net=Match(g,None,code)
            g.start(False)
            self.assertEqual(g.fight.local,"leto")
            self.assertIn("leto",g.fight.pair)

    def test_golden_path(self):
        from main import Fight
        for action, step_aside, hp in (("skill",False,500), ("ultimate",False,434), ("ultimate",True,500)):
            f = Fight(self.g.audio, "leto", True, False, False, "worm")
            f.p.x = 320
            f.p.act("down", f.fx)
            u = f.roster["leto"]
            u.begin(action, f.p, f.fx, False)
            if step_aside:
                f.p.x += 82
            for i in range(72):
                u.update([f.p], i/60, f.fx, (0, ()), 1)
            self.assertTrue(f.p.buried)
            self.assertEqual(f.p.hp, hp)

    def test_story_branches(self):
        from echoes import ECHO
        from main import SIDES, Fight
        self.assertEqual(len(ECHO),118)
        for (a,b),(place,kind,quote,ending) in ECHO.items():
            self.assertIn(a,SIDES)
            self.assertIn(b,SIDES)
            self.assertEqual(ECHO[b,a][:2],(place,kind))
            self.assertNotEqual(ECHO[b,a][2],quote)
            self.assertNotEqual(ECHO[b,a][3],ending)
            self.assertLess(interface.font(29).size(quote)[0],1200)
            self.assertLess(interface.font(28).size(ending)[0],962)
            f=Fight(self.g.audio,a,True,False,False,b)
            self.g.fight=f
            f.roster[b].hp=0
            f.resolve((a,b))
            self.assertEqual((f.winner,f.victim),(a,b))
            for j in (168,201,220,241,269):
                f.cut=j
                self.g.render()

    def test_champion_skills(self):
        from main import Fight
        from legions import BIND, PROFILES, HP
        self.assertEqual(len(PROFILES),18)
        for k in PROFILES:
            for tag in BIND:
                f=Fight(self.g.audio,k,True,False,False,"emperor")
                u=f.roster[k]
                u.x=f.b.x-73
                f.update(extras={k:(0,[tag])})
                self.assertGreater(u.cool[tag],0)
                if tag=="guard":
                    u.hurt(91,f.fx,"beam")
                    self.assertEqual(u.hp,HP[k])
                else:
                    for _ in range(80):
                        f.update()
                    self.assertLess(f.b.hp,1000,(k,tag))
        f=Fight(self.g.audio,"vulkan",True,True,False,"curze")
        self.assertEqual(f.live(),["vulkan","curze","horus"])
        u=f.roster["vulkan"]
        u.hurt(1000,f.fx,"curze")
        self.assertEqual(u.hp,135)
        u.shield=0
        u.hurt(1000,f.fx,"curze")
        self.assertEqual(u.hp,0)

    def test_primarch_netplay(self):
        from netplay import Match, BITS, Checkpoint
        from legions import SIDES, TITLES
        import json, re
        from pathlib import Path
        js=Path("room.js").read_text()
        names=json.loads(re.search(r"const names = (\[.*?\]);",js)[1].replace("'",'"'))
        self.assertEqual(names,[TITLES[k] for k in SIDES])
        g=Game()
        g.net=Match(g,None,21910)
        g.start(False)
        self.assertEqual(g.fight.pair,("alpharius","magnus"))
        self.assertEqual(g.fight.local,"magnus")
        snap=Checkpoint(g,g.net.votes)
        def run():
            for i in range(180):
                g.net.apply(g,(BITS["special"] if i==0 else BITS["basic"],BITS["skill"]))
            return [(unit.x,unit.hp,unit.cool.copy()) for unit in g.fight.roster.values()]
        first=run()
        snap.restore(g,g.net)
        self.assertEqual(first,run())

    def test_bare_crowns(self):
        from math import pi, sin
        from animations import SCALPS, horus_frame
        from panoply import COSTUMES
        from regalia import sprite

        for key in ("angron", "perturabo", "alpharius", "vulkan", "lorgar", "horus"):
            if key in COSTUMES:
                self.assertIsNone(COSTUMES[key][5])
            for phase in (0, 6, 12, 18):
                for pose in ("idle", "wind", "strike"):
                    if key == "horus":
                        frame = horus_frame(phase, False, pose == "wind")
                        x, y = 109, 80
                    else:
                        frame = sprite(key, phase, False, pose)
                        bob = round(1.7 * sin(phase * pi / 12))
                        x = 94 + {"idle": 0, "wind": -3, "strike": 6}[pose]
                        y = 48 + bob + (3 if pose == "strike" else 0)
                        if key == "lorgar":
                            x, y = 96, 51 + bob
                    for dx in range(-3, 4):
                        self.assertIn(frame.get_at((x + dx, y - 10)), [pg.Color(c) for c in SCALPS[key]],
                                      (key, phase, pose, dx))

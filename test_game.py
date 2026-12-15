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
        self.assertAlmostEqual(last - self.b.left, 0.58 * STEP)
        for i in range(220):
            self.f.update()
        self.assertEqual(self.b.hp, 952)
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
        self.assertEqual((h.hp, b.hp), (594, 994))
        b.prepare(p, f.fx, "beam")
        h.x = p.x + 50
        for _ in range(3):
            b.impact(p, f.fx)
            b.impact(h, f.fx)
        self.assertEqual((p.hp, h.hp), (445, 539))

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
                    f.update(d, ["bite", "storm", "jump"])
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

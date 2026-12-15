from pathlib import Path
import math
import pygame as pg

ROOT = Path(__file__).resolve().parent
W, H, G = 640, 360, 279
RES = W * 2, H * 2
FPS = 60
STEP = 1 / FPS
INK = "#180f29"
WHITE = "#fff3ce"
GOLD = "#ffc454"
CYAN = "#68ffef"
RED = "#ff5349"


def clamp(x, lo, hi):
    return min(hi, max(lo, x))


def approach(x, y, speed):
    return x + clamp(y - x, -speed, speed)


def surf(w=W, h=H):
    return pg.Surface((w, h), pg.SRCALPHA)


def poly(s, c, *p):
    pg.draw.polygon(s, c, p)


def line(s, c, a, b, w=1):
    pg.draw.line(s, c, a, b, w)


def dot(s, c, x, y, r=1):
    pg.draw.circle(s, c, (round(x), round(y)), r)


def diamond(s, c, x, y, r, h=None):
    h = h or r
    poly(s, c, (x - r, y), (x, y - h), (x + r, y), (x, y + h))


def middle(s, img, x, y):
    s.blit(img, img.get_rect(center=(round(x), round(y))))

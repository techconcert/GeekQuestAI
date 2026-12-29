"""The things in the rooms: small 3D models (r3.py) in pixels, 16 to a tile, drawn on their real footprint, with details painted on top.

Every function returns a canvas whose origin (ox, oy) is measured from the top left of the footprint."""
import math
from r3 import Mat, Model, render
from art_base import Cv, hx, SHADOW, GLASS, LEAF, mul

GLOWS = set()


def glow(s):
    c = hx(s)[0]
    GLOWS.add(c)
    return c


G_GREEN, G_LIME, G_AMBER, G_RED, G_CYAN, G_VIOLET, G_WHITE, G_BLUE = (glow(s) for s in ("35e07a", "b8ff8a", "ffb52e", "ff3b4e", "4ff0f0", "c07bff", "f4feff", "4aa0ff"))


def em(c):
    return Mat([c] * 6, em=True)


STEEL = Mat("1d2233 3a4259 5f6b87 8f9db5 c3cedd f0f5fb")
DARK = Mat("0b0d18 141829 212840 333d5c 4d5b80 7888ae")
WHITE = Mat("5f6784 8f98b4 bcc4d8 dfe5ef f5f8fc ffffff")
ORANGE = Mat("5a2318 95401f d66a26 f59a3c ffc56e ffe6ae")
YELLOW = Mat("6b4312 a8741a e0a821 f9cf3f ffe782 fff6c4")
CARD = Mat("4f3230 7f5238 b07c4c d6a366 efc88e fbe3b8")
CARDP = Mat("4f3230 7f5238 b07c4c d6a366 efc88e fbe3b8", "plank", .8)
TAPE = Mat("8a5c3c c99a5c f0cf96 fbe6bc fff3d6 ffffff")
WOOD = Mat("3a2230 63392f 935838 c18049 e2a766 f7d39a")
PLANK = Mat("3a2230 63392f 935838 c18049 e2a766 f7d39a", "plank", .8)
RED = Mat("4c1230 8a1f38 cc3340 f05a4e ff9474 ffd0b0")
BLUE = Mat("16204c 25408c 3a6cc8 5c9cec 9cccfa e0f4ff")
TEAL = Mat("0c3440 125a60 1c8c84 38bca4 7ce2c0 d0fbe4")
GREEN = Mat("12382e 1c6040 2e9450 5cc460 a2e678 e6fbb0")
CELL = Mat("0a1038 10205c 1a3a98 2a5ccc 4c8cf0 9cccff")
TERRA = Mat("4c1f2a 86383a c05e48 e88c62 ffbe92 ffe2c4")
CLOTH = Mat("243070 34509c 4a7ccc 78a8ea b4d4fa ffffff")
PILLOW = Mat("8088ac b0b8d4 dce2f0 f4f6fc ffffff ffffff")
CONC = Mat("4c4c60 6c6c80 9090a0 b4b4bc d4d4d6 f2f2ee")
RUBBER = Mat("0c0c16 14141f 1e1e2c 2c2c3c 404054 5c5c70")
COPPER = Mat("4a2024 86402c c06c3c e89c58 ffce8c ffeec4")
PINK = Mat("5a1c4c 9a3470 dc5c94 f890b4 ffc4d4 fff0f4")
LEAFM = Mat("15303b 1d4c40 2c7043 4c9747 85bb4e c6dd6c", "leaf")


def paint(m, w, h, ox, oy, shadow=True, **k):
    """Model -> canvas; ox, oy: where the footprint's origin lies in the canvas."""
    c = Cv(w, h, -ox, -oy)
    c.p = render(m, w, h, ox, oy, shadow=shadow, **k)
    return c


# ------------------------------------------------------------------ racks: 16 px wide, 11 px of it behind the tile
def rack(tier, f):
    """tier 0: open frame, 1 CPU, 2 GPU, 3 liquid cooled, 4 switched off. f: 0..2, the pattern of the lights."""
    D = hx("0b0d18 171b2e 252d48 39456a 566692 8a9cc6")
    c = Cv(22, 28, 0, -12)
    if tier == 0:
        S = hx("39456a 6b7aa0 a4b2cc d8e0ec")
        for x in (0, 13):
            c.rect(x, 8, 3, 18, S[1]); c.rect(x, 8, 1, 18, S[2]); c.rect(x + 2, 8, 1, 18, S[0])
        c.rect(0, 1, 16, 2, S[2]); c.rect(0, 1, 16, 1, S[3]); c.rect(0, 1, 2, 8, S[2]); c.rect(14, 1, 2, 8, S[1]); c.rect(0, 7, 16, 2, S[2]); c.rect(0, 7, 16, 1, S[3])
        c.rect(3, 9, 10, 15, hx("4a5270")[0]); c.rect(3, 9, 10, 2, hx("363d58")[0]); c.rect(2, 3, 12, 4, hx("5c6684")[0])
        for y in range(11, 24, 3):
            c.px(1, y, S[0]); c.px(14, y, S[0])
        c.rect(0, 24, 16, 2, S[1]); c.rect(0, 24, 16, 1, S[2])
        for x in range(4, 12):
            c.px(x, 16 + (x % 2), hx("7c88aa")[0])
    else:
        body = {1: "1a2136 28324e 3e4c72 6478a6", 2: "20183c 33265c 503c88 8468c0", 3: "10283c 184460 266c8c 58a8c4", 4: "1c1e2c 2b2e40 40455c 646c88"}[tier]
        B = hx(body)
        c.rect(0, 1, 16, 7, B[2]); c.rect(0, 1, 16, 1, B[3]); c.rect(0, 1, 1, 7, B[3]); c.rect(15, 1, 1, 7, B[1])      # the top
        for x in (3, 9):
            c.rect(x, 3, 4, 3, D[0]); c.px(x, 3, B[1]); c.px(x + 3, 5, B[1]); c.px(x + 1 + f % 2, 4, B[2])      # fans
        c.rect(0, 8, 16, 18, B[1]); c.rect(0, 8, 16, 1, B[3]); c.rect(0, 9, 1, 16, B[2]); c.rect(15, 9, 1, 17, D[0]); c.rect(0, 25, 16, 1, D[0])
        c.rect(1, 9, 14, 16, D[0])
        rnd = lambda k: (k * 7919 + 13 * f * (k + 3) + tier * 31) % 11
        if tier == 1:
            for r in range(5):
                y = 10 + r * 3
                c.rect(2, y, 12, 2, B[2]); c.rect(2, y, 12, 1, B[3]); c.rect(3, y + 1, 5, 1, D[0])
                for k, x in enumerate((9, 11, 13)):
                    c.px(x, y + 1, (G_GREEN if rnd(r * 3 + k) < 6 else (G_LIME if rnd(r * 3 + k) < 8 else D[2])))
        elif tier == 2:
            for r in range(3):
                y = 10 + r * 5
                c.rect(2, y, 12, 4, B[2]); c.rect(2, y, 12, 1, B[3])
                for x in (3, 7):
                    c.rect(x, y + 1, 3, 3, D[0]); c.px(x + 1, y + 2, G_VIOLET); c.px(x + (0, 1, 2)[f], y + (1, 3, 1)[f], G_VIOLET)
                c.px(11, y + 2, G_AMBER if rnd(r) < 7 else D[2]); c.px(13, y + 2, G_AMBER if rnd(r + 5) < 5 else D[2]); c.px(12, y + 3, G_VIOLET)
        elif tier == 3:
            for x, p in ((2, 0), (8, 1)):
                c.rect(x, 10, 6 - (x == 8) * 0, 14, B[1]); c.rect(x, 10, 6, 1, B[3])
                for y in range(11, 24):
                    q = (y + p * 3 - f * 2) % 6
                    c.px(x + 1, y, G_CYAN if q < 4 else G_WHITE); c.px(x + 2, y, B[2])
                    c.px(x + 4, y, G_BLUE if (y + f * 2) % 6 < 4 else G_CYAN)
            c.rect(1, 16, 14, 1, B[2]); c.rect(1, 16, 14, 1, D[0]); c.px(14, 12, G_WHITE if f else G_CYAN); c.px(14, 20, G_CYAN if f != 1 else G_WHITE)
        else:
            for r in range(5):
                y = 10 + r * 3
                c.rect(2, y, 12, 2, B[2]); c.rect(3, y + 1, 5, 1, D[0]); c.px(11, y + 1, D[1]); c.px(13, y + 1, D[1])
            if f != 1:
                c.px(13, 11, G_RED)
        c.rect(1, 25, 2, 1, D[0]); c.rect(13, 25, 2, 1, D[0])
    c.shadow_poly([(16, 11), (21, 8), (21, 22), (17, 27), (15, 27)])
    for x in range(0, 16):
        if c.p[26][x] is None:
            c.p[26][x] = SHADOW
    return c


def switch(f):
    D = hx("0b0d18 171b2e 252d48 39456a 566692 8a9cc6")
    c = Cv(16, 26, 0, -10)
    c.rect(0, 0, 16, 26, D[2]); c.rect(0, 0, 16, 1, D[4]); c.rect(0, 0, 1, 26, D[3]); c.rect(15, 0, 1, 26, D[0])
    for r in range(4):
        y = 2 + r * 6
        c.rect(1, y, 14, 5, D[1]); c.rect(1, y, 14, 1, D[4])
        for k in range(6):
            q = (k * 5 + r * 3 + f * 4) % 7
            c.px(2 + k * 2, y + 2, (G_GREEN, G_GREEN, G_LIME, D[3], G_AMBER, G_GREEN, D[3])[q])
            c.rect(2 + k * 2, y + 3, 1, 1, D[0]); c.px(3 + k * 2, y + 3, D[4])
    return c


def patch():
    D = hx("171b2e 39456a 566692 8a9cc6 c3cedd")
    c = Cv(16, 14, 0, 3)
    c.rect(0, 0, 16, 13, D[2]); c.rect(0, 0, 16, 1, D[4]); c.rect(0, 12, 16, 1, D[0])
    for y in (3, 8):
        for x in range(1, 16, 4):
            c.rect(x, y, 3, 3, D[0]); c.px(x + 1, y + 1, D[1]); c.px(x, y - 1, D[3])
    return c


# ------------------------------------------------------------------ doors
def door(kind):
    """In the back wall: 22 px wide, 30 high, standing on the wall's foot (the footprint is the wall tile)."""
    F, P = STEEL.r, {"steel": hx("20406c 2f64a4 4a8cd4 84bcf0"), "lift": hx("4c5878 7888a8 a8b6cc dfe8f2")}[kind]
    F = [tuple(int(v) for v in q) for q in F]
    c = Cv(24, 32, -4, -15)
    c.rect(0, 0, 24, 31, F[1]); c.rect(1, 1, 22, 30, F[3]); c.rect(1, 1, 22, 1, F[5]); c.rect(1, 1, 1, 30, F[4]); c.rect(22, 1, 1, 30, F[2])
    c.rect(3, 6, 18, 25, F[0]); c.rect(4, 7, 16, 24, P[1])
    if kind == "steel":
        c.rect(4, 7, 8, 24, lambda x, y: P[2] if x < 6 else P[1]); c.rect(12, 7, 8, 24, lambda x, y: P[1] if x < 18 else P[0]); c.rect(11, 7, 2, 24, P[0])
        c.rect(6, 11, 4, 8, glow("a8ecff")); c.rect(14, 11, 4, 8, glow("7cd0f4")); c.line(6, 17, 9, 12, G_WHITE)
        c.rect(9, 21, 1, 4, F[4]); c.rect(14, 21, 1, 4, F[4])
        c.rect(8, 2, 8, 3, F[0]); c.rect(9, 3, 6, 1, G_GREEN)
    else:
        c.rect(4, 7, 8, 24, lambda x, y: P[3] if x < 6 else P[2]); c.rect(12, 7, 8, 24, lambda x, y: P[2] if x < 18 else P[1]); c.rect(11, 7, 2, 24, F[0])
        c.rect(7, 2, 10, 4, F[0]); c.poly([(9, 5), (10.5, 2.4), (12, 5)], G_AMBER); c.poly([(12.4, 3), (15.4, 3), (14, 5.4)], G_AMBER)
    c.rect(3, 30, 18, 1, F[0])
    return c


def door_south():
    """An opening in the front wall: a lit doormat between two posts."""
    c = Cv(24, 16, -4, 0)
    F = hx("1d2233 3a4259 5f6b87 8f9db5 c3cedd")
    c.rect(0, 0, 24, 16, F[1]); c.rect(3, 0, 18, 16, hx("2f3a5c")[0])
    for y in range(1, 16, 3):
        c.rect(4, y, 16, 1, hx("4a5a8a")[0])
    c.rect(0, 0, 3, 16, F[3]); c.rect(0, 0, 1, 16, F[4]); c.rect(21, 0, 3, 16, F[2]); c.rect(21, 0, 1, 16, F[3]); c.rect(3, 0, 18, 1, G_CYAN)
    return c


def door_side():
    """At the left or right edge of a mission room."""
    c = Cv(16, 28, 0, -10)
    F = hx("1d2233 3a4259 5f6b87 8f9db5 c3cedd")
    c.rect(0, 0, 16, 8, F[2]); c.rect(0, 0, 16, 1, F[4]); c.rect(0, 7, 16, 1, F[0]); c.rect(3, 3, 10, 2, G_CYAN)
    c.rect(0, 8, 16, 18, hx("2f3a5c")[0])
    for x in range(1, 16, 4):
        c.rect(x, 9, 1, 17, hx("4a5a8a")[0])
    c.rect(0, 25, 16, 3, F[2]); c.rect(0, 25, 16, 1, F[4])
    return c


def stairs():
    c = Cv(16, 20, 0, -2)
    S = hx("4c4c60 9090a0 d4d4d6 f2f2ee")
    for k in range(5):
        c.rect(0, k * 4, 16, 2, S[3 if k < 3 else 2]); c.rect(0, k * 4 + 2, 16, 2, S[1 if k < 3 else 0])
    c.rect(0, 0, 1, 20, S[0]); c.rect(15, 0, 1, 20, S[0])
    return c


# ------------------------------------------------------------------ goods
def crate(kind):
    m = Model()
    M = {"srv": CARD, "pan": BLUE, "tow": TEAL}[kind]
    m.box(1, 3, 0, 15, 15, 12, M)
    if kind == "srv":
        m.box(6.5, 2.9, 0, 9.5, 15.2, 12.1, TAPE)
    else:
        for x in (1, 13):
            m.box(x, 2.9, 0, x + 2, 15.3, 12.2, WHITE)
        m.box(1, 15, 5, 15, 15.3, 7, WHITE)
    c = paint(m, 22, 28, 1, 11)
    I = tuple(int(v) for v in M.r[0])
    if kind == "srv":
        for x, y in ((3, 18), (4, 17), (4, 18), (4, 19), (4, 20), (5, 18)):
            c.px(x, y, I)
        c.rect(11, 19, 3, 3, hx("f5f8fc")[0]); c.px(12, 20, I)
    elif kind == "pan":
        c.rect(6, 21, 5, 1, hx("ffe782")[0]); c.rect(8, 18, 1, 2, hx("ffe782")[0]); c.px(7, 20, hx("ffe782")[0])
    else:
        c.px(8, 18, hx("e0f4ff")[0]); c.rect(7, 19, 3, 2, hx("e0f4ff")[0]); c.px(8, 21, hx("e0f4ff")[0])
    return c


def pallet():
    m = Model()
    for y in (2, 7, 12):
        m.box(0, y, 0, 16, y + 2, 3, WOOD)
    for x in (0, 4.4, 8.8, 13.2):
        m.box(x, 1, 3, x + 2.8, 15, 5, WOOD)
    m.box(1, 3, 5, 9, 13, 11, CARD); m.box(9, 5, 5, 15, 13, 9, CARDP); m.box(4, 2.9, 5, 6, 13.2, 11.1, TAPE)
    return paint(m, 22, 26, 1, 10)


def cone():
    m = Model()
    m.box(3, 5, 0, 13, 14, 1.5, ORANGE)
    m.lathe(8, 9.5, [(3.8, 1.5), (2.9, 5)], ORANGE, 14); m.lathe(8, 9.5, [(2.9, 5), (2.2, 8)], WHITE, 14); m.lathe(8, 9.5, [(2.2, 8), (.8, 13)], ORANGE, 14)
    return paint(m, 20, 22, 1, 7)


def barrel():
    m = Model()
    m.lathe(8, 9, [(5.6, 0), (5.6, 4)], BLUE, 18, None, .7); m.lathe(8, 9, [(6, 4), (6, 5)], STEEL, 18, None, .7); m.lathe(8, 9, [(5.6, 5), (5.6, 9)], BLUE, 18, None, .7)
    m.lathe(8, 9, [(6, 9), (6, 10)], STEEL, 18, None, .7); m.lathe(8, 9, [(5.6, 10), (5.6, 14)], BLUE, 18, STEEL, .7)
    return paint(m, 22, 26, 1, 10)


def cooler():
    m = Model()
    m.box(4, 6, 0, 12, 13, 13, WHITE); m.lathe(8, 9.5, [(3.4, 13), (3.6, 14), (3.6, 20), (2, 22)], BLUE, 14, None, .8)
    c = paint(m, 20, 32, 1, 17)
    c.rect(7, 18, 4, 3, hx("3a4259")[0]); c.px(8, 18, G_BLUE); c.px(10, 18, G_RED)
    return c


def spool():
    m = Model()
    m.lathe(8, 9, [(6.6, 0), (6.6, 1.6)], WOOD, 18, None, .7); m.lathe(8, 9, [(4.4, 1.6), (4.8, 5), (4.4, 9)], ORANGE, 18, None, .7); m.lathe(8, 9, [(6.6, 9), (6.6, 10.6)], WOOD, 18, WOOD, .7)
    m.lathe(8, 9, [(1.4, 10.6), (1.4, 10.8)], RUBBER, 10, None, .7)
    return paint(m, 22, 24, 1, 8)


def charger():
    m = Model()
    m.box(3, 4, 0, 13, 13, 2, DARK); m.box(4, 4, 2, 12, 7, 15, STEEL)
    c = paint(m, 20, 26, 1, 12)
    c.rect(6, 6, 6, 4, hx("141829")[0]); c.poly([(9.6, 6), (7, 8.4), (9, 8.4), (8, 10), (11, 7.6), (9, 7.6)], G_LIME); c.rect(5, 12, 8, 1, G_GREEN)
    return c


# ------------------------------------------------------------------ the truck: 52 x 32 on the road, drives to the left
def truck():
    m = Model()
    m.box(18, 6, 5, 54, 27, 30, WHITE); m.box(17.6, 5.6, 5, 54.4, 27.4, 7, BLUE); m.box(17.6, 27, 24, 54.4, 27.4, 26, BLUE)
    m.box(2, 8, 4, 17, 26, 13, ORANGE); m.poly([(2, 26, 13), (6, 26, 23), (17, 26, 23), (17, 26, 13)], ORANGE); m.quad((6, 8, 23), (17, 8, 23), (17, 26, 23), (6, 26, 23), ORANGE)
    m.quad((2, 8, 13), (6, 8, 23), (6, 26, 23), (2, 26, 13), BLUE); m.box(1, 8, 3, 3, 26.4, 6, STEEL)
    for x in (9, 27, 47):
        pts = [(x + 4.6 * math.cos(a * math.pi / 8), 27.6, 4.6 + 4.6 * math.sin(a * math.pi / 8)) for a in range(16)]
        m.poly(pts, RUBBER)
        m.poly([(x + (p[0] - x) * .5, 27.9, 4.6 + (p[2] - 4.6) * .5) for p in pts], STEEL)
    c = paint(m, 66, 54, 2, 26)
    W, B, O = hx("dfe5ef")[0], hx("25408c")[0], hx("ff8a2e")[0]
    # the cab window and the sign on the side
    c.poly([(9, 31), (16, 31), (16, 39), (6, 39)], hx("9cccfa")[0]); c.line(10, 38, 14, 32, hx("e0f4ff")[0])
    for j, r in enumerate(("..#...#..###..###.", ".###..#...#...#.#.", "#####.#...#...##..", ".###..#...#...#.#.", "..#...###.###.#.#.")):
        pass
    c.ascii(27, 32, ["..###...###.", ".#...#...#..", ".#####...#..", ".#...#...#..", ".#...#..###."], {"#": B}); c.poly([(43, 31), (48, 34), (44, 34), (47, 38), (41, 35), (45, 35)], O)
    c.px(3, 45, G_WHITE); c.px(3, 46, G_WHITE); c.px(4, 45, G_AMBER)
    return c


def shutter():
    c = Cv(68, 32, -2, -15)
    S = hx("3a4259 6b7898 98a6c0 c3cedd e4ebf4")
    c.rect(0, 0, 68, 31, S[0]); c.rect(2, 4, 64, 27, lambda x, y: S[(3, 2, 1)[(y - 4) % 3]] if x < 60 else S[(2, 2, 1)[(y - 4) % 3]])
    c.rect(0, 0, 68, 4, lambda x, y: hx("f9cf3f")[0] if (x + y) % 8 < 4 else hx("1c1830")[0]); c.rect(2, 28, 64, 3, S[1]); c.rect(30, 27, 8, 1, S[4])
    c.rect(0, 4, 2, 27, S[2]); c.rect(66, 4, 2, 27, S[1])
    return c


# ------------------------------------------------------------------ water plant
def tower():
    m = Model()
    prof = [(12.6, 4), (11.2, 10), (9.8, 17), (9.2, 24), (9.6, 30), (10.2, 34)]
    for k in range(8):
        a = 2 * math.pi * (k + .5) / 8
        x, y = 15 + 12 * math.cos(a), 18 + 9 * math.sin(a)
        m.box(x - 1, y - 1, 0, x + 1, y + 1, 5, STEEL)
    m.lathe(15, 18, prof[:3], WHITE, 26, None, .75); m.lathe(15, 18, prof[2:4], TEAL, 26, None, .75); m.lathe(15, 18, prof[3:], WHITE, 26, None, .75)
    m.lathe(15, 18, [(8.4, 34.1), (8.4, 34.2)], RUBBER, 26, None, .75)
    m.ladder = None
    c = paint(m, 40, 56, 1, 26)
    for y in range(18, 44, 3):
        c.px(20, y, hx("3a4259")[0]); c.px(22, y, hx("3a4259")[0]); c.px(21, y, hx("8f9db5")[0])
    return c


def steam(k):
    c = Cv(24, 16, 0, 0)
    W = hx("b8c6de dce6f2 fbfdfe")
    for x, y, r in (((9, 10, 4), (14, 9, 5), (12, 5, 4)), ((8, 8, 4), (14, 6, 5), (18, 9, 3)), ((7, 5, 3), (13, 4, 4), (18, 6, 4)))[k]:
        c.ell(x, y, r, r * .75, lambda i, j, x=x, y=y, r=r: W[2] if (i - x) + (j - y) < 0 else W[1])
    return c


def pipe_h():
    m = Model()
    for x0, x1, r in ((0, 16, 3), (6, 10, 4)):
        for a in range(12):
            t, u = 2 * math.pi * a / 12, 2 * math.pi * (a + 1) / 12
            m.quad((x0, 9 + r * math.cos(t), 6 + r * math.sin(t)), (x1, 9 + r * math.cos(t), 6 + r * math.sin(t)), (x1, 9 + r * math.cos(u), 6 + r * math.sin(u)), (x0, 9 + r * math.cos(u), 6 + r * math.sin(u)), TEAL if r == 3 else STEEL)
    m.box(7, 8, 0, 9, 10, 3, STEEL)
    c = paint(m, 16, 22, 0, 6, outline=.42)
    return c


def pipe_v():
    m = Model()
    for y0, y1, r in ((-1, 17, 3), (5, 8, 4)):
        for a in range(12):
            t, u = 2 * math.pi * a / 12, 2 * math.pi * (a + 1) / 12
            m.quad((8 + r * math.cos(t), y0, 3 + r * math.sin(t)), (8 + r * math.cos(t), y1, 3 + r * math.sin(t)), (8 + r * math.cos(u), y1, 3 + r * math.sin(u)), (8 + r * math.cos(u), y0, 3 + r * math.sin(u)), TEAL if r == 3 else STEEL)
    c = paint(m, 20, 22, 1, 4)
    return c


def valve(ok):
    c = pipe_h()
    d = Cv(20, 32, -2, -16)
    for y in range(c.h):
        for x in range(c.w):
            if c.p[y][x]:
                d.p[y + 10][x + 2] = c.p[y][x]
    R = [tuple(int(v) for v in q) for q in (GREEN if ok else RED).r]
    d.rect(9, 7, 2, 9, hx("8f9db5")[0]); d.rect(10, 7, 1, 9, hx("5f6b87")[0])
    d.ell(10, 6, 6.6, 4.6, lambda x, y: R[4] if y < 5 else (R[3] if y < 8 else R[2])); d.ell(10, 6, 4, 2.4, hx("212840")[0])
    d.rect(5, 5, 10, 1, R[3]); d.rect(9, 3, 2, 6, R[3]); d.rect(9, 5, 2, 2, G_WHITE if ok else G_AMBER)
    d.outline()
    return d


def pump(f, ok):
    m = Model()
    m.box(0, 3, 0, 16, 15, 3, CONC); m.box(1, 5, 3, 10, 13, 15, TEAL if ok else RED)
    for x0, x1, r in ((10, 15, 4.4), (15, 16, 2.2)):
        for a in range(14):
            t, u = 2 * math.pi * a / 14, 2 * math.pi * (a + 1) / 14
            m.quad((x0, 9 + r * math.cos(t), 8 + r * math.sin(t)), (x1, 9 + r * math.cos(t), 8 + r * math.sin(t)), (x1, 9 + r * math.cos(u), 8 + r * math.sin(u)), (x0, 9 + r * math.cos(u), 8 + r * math.sin(u)), STEEL)
    m.box(3, 7, 15, 8, 11, 18, STEEL)
    c = paint(m, 24, 34, 1, 17)
    y = 18
    c.ell(6.5, y + 1.5, 3.4, 3.4, hx("f5f8fc")[0]); c.line(6, y + 1, (8, 5)[f] if ok else 4, y - 1 + (not ok) * 3, hx("cc3340")[0])
    c.rect(3, y + 6, 2, 1, G_GREEN if ok else (G_RED if f else hx("4c1230")[0])); c.rect(6, y + 6, 2, 1, G_LIME if ok and f else hx("0c3440" if ok else "4c1230")[0])
    if not ok:
        for x, yy in (((15, 12), (18, 9), (12, 9)), ((16, 9), (19, 13), (13, 6)))[f]:
            c.rect(x, yy, 2, 2, hx("9cccfa")[0]); c.px(x, yy, hx("e0f4ff")[0])
    return c


# ------------------------------------------------------------------ solar farm
def solar(kind):
    m = Model()
    for x in (2, 13):
        m.box(x, 11, 0, x + 1.5, 12.5, 4, STEEL); m.box(x, 3, 0, x + 1.5, 4.5, 12, STEEL)
    if kind == "mount":
        m.quad((0, 2, 13), (16, 2, 13), (16, 3.6, 12), (0, 3.6, 12), STEEL); m.quad((0, 12, 5), (16, 12, 5), (16, 13.6, 4), (0, 13.6, 4), STEEL)
        for x in (1.5, 12.5):
            m.quad((x, 2, 13), (x + 2, 2, 13), (x + 2, 13.6, 4), (x, 13.6, 4), STEEL)
        return paint(m, 20, 26, 0, 11)
    m.quad((0, 1, 14), (16, 1, 14), (16, 14, 4), (0, 14, 4), WHITE); m.quad((0, 14, 4), (16, 14, 4), (16, 14, 2.8), (0, 14, 2.8), STEEL)
    c = paint(m, 20, 28, 0, 13)
    P = hx("10205c 1a3a98 2a5ccc 4c8cf0 9cccff")
    if kind == "dirty":
        P = hx("33323c 565048 7c7058 a2946c c8bc94")
    # the cells: rows 1 .. 22 of the sloped face
    top, bot = 1, 22
    for y in range(top, bot):
        for x in range(1, 15):
            k = (y - top) % 7
            v = 1 if (k == 6 or x in (5, 10)) else 2
            if v == 2 and (x + y) % 13 in (3, 4):
                v = 3
            if v == 1:
                v = 0
            c.px(x, y, P[v])
    c.line(2, 6, 6, 2, P[4]); c.line(3, 6, 7, 2, P[3]); c.px(12, 9, P[4])
    if kind == "dirty":
        for x, y in ((3, 10), (4, 11), (8, 6), (9, 6), (12, 14), (11, 15), (6, 18), (7, 18), (2, 16), (13, 4)):
            c.px(x, y, hx("dcd0a4")[0]); c.px(x + 1, y + 1, hx("4a4438")[0])
        c.rect(9, 11, 3, 2, hx("e8efe4")[0]); c.px(11, 13, hx("c8d0c0")[0])
    if kind == "crack":
        W = hx("e0f4ff")[0]
        for a in ((8, 11, 2, 4), (8, 11, 14, 6), (8, 11, 12, 20), (8, 11, 3, 18), (8, 11, 9, 2), (8, 11, 14, 14)):
            c.line(*a, W)
        for a in ((5, 7, 10, 5), (12, 9, 11, 17), (5, 15, 9, 17), (4, 8, 5, 14)):
            c.line(*a, hx("9cccff")[0])
        c.rect(7, 10, 3, 3, hx("0b0d18")[0])
    return c


def inverter():
    m = Model()
    m.box(1, 4, 0, 15, 14, 16, WHITE); m.box(1, 13.9, 0, 15, 14.3, 2, STEEL)
    c = paint(m, 22, 32, 1, 16)
    c.rect(4, 18, 6, 4, hx("141829")[0]); c.rect(5, 19, 3, 1, G_GREEN); c.rect(5, 20, 4, 1, G_LIME)
    Y = hx("f9cf3f")[0]
    c.poly([(9, 23), (4, 27), (7, 27), (6, 30), (11, 26), (8, 26)], Y)
    c.px(13, 18, G_GREEN); c.rect(12, 24, 2, 1, hx("8f98b4")[0]); c.rect(12, 26, 2, 1, hx("8f98b4")[0])
    return c


def ac(f):
    m = Model()
    m.box(0, 3, 0, 16, 15, 10, STEEL)
    c = paint(m, 24, 26, 1, 9)
    c.ell(9, 8.4, 5.4, 4.4, hx("212840")[0]); c.ell(9, 8.4, 1.4, 1.2, hx("c3cedd")[0])
    for a in range(3):
        t = a * 2.094 + f * 1.05
        c.line(9, 8, 9 + math.cos(t) * 4.2, 8 + math.sin(t) * 3.2, hx("8f9db5")[0])
    for y in range(16, 22, 2):
        c.rect(3, y, 12, 1, hx("3a4259")[0])
    return c


def fence_h():
    c = Cv(16, 18, 0, -2)
    S = hx("5f6b87 8f9db5 c3cedd f0f5fb")
    for y in range(3, 14):
        for x in range(16):
            if (x + y) % 8 == 0 or (x - y) % 8 == 0:
                c.px(x, y, S[1])
    c.rect(0, 2, 16, 1, S[3]); c.rect(0, 13, 16, 1, S[1]); c.rect(7, 0, 2, 16, S[2]); c.rect(8, 0, 1, 16, S[0]); c.rect(7, 0, 2, 1, S[3])
    c.shadow_ell(10, 15.5, 5, 1.6)
    return c


def fence_v():
    c = Cv(8, 24, 6, -8)
    S = hx("5f6b87 8f9db5 c3cedd f0f5fb")
    c.rect(1, 2, 1, 22, S[3]); c.rect(2, 2, 1, 22, S[1]); c.rect(0, 6, 4, 18, None)
    c.rect(0, 5, 3, 17, S[2]); c.rect(0, 5, 1, 17, S[3]); c.rect(2, 5, 1, 17, S[0]); c.rect(0, 4, 3, 1, S[3])
    for y in range(22, 24):
        c.px(1, y, S[1])
    c.shadow_poly([(3, 19), (7, 16), (7, 21), (3, 23)])
    return c


def gate():
    c = Cv(18, 20, -1, -4)
    Y, K = hx("f9cf3f")[0], hx("1c1830")[0]
    c.rect(0, 0, 3, 19, hx("c3cedd")[0]); c.rect(2, 0, 1, 19, hx("5f6b87")[0]); c.rect(15, 0, 3, 19, hx("8f9db5")[0]); c.rect(17, 0, 1, 19, hx("5f6b87")[0])
    c.rect(0, 0, 3, 1, G_GREEN); c.rect(15, 0, 3, 1, G_GREEN)
    c.rect(3, 16, 12, 2, lambda x, y: Y if (x + y) % 6 < 3 else K)
    return c


def flowers(k):
    c = Cv(10, 9, 3, 4)
    P = [(hx("ffffff")[0], hx("ffe782")[0]), (hx("ff9ac0")[0], hx("fff0a0")[0]), (hx("ffe14a")[0], hx("f59a3c")[0])][k]
    for x, y in ((2, 5), (6, 3), (7, 7)):
        c.px(x, y + 1, LEAF[2]); c.px(x + 1, y + 1, LEAF[2]); c.px(x - 1, y, P[0]); c.px(x + 1, y, P[0]); c.px(x, y - 1, P[0]); c.px(x, y, P[1])
    return c


def bush():
    m = Model()
    for x, y, r in ((5, 10, 4.6), (11, 10, 5), (8, 8, 5.4)):
        m.dome(x, y, r, 0, LEAFM, r * 1.5, 14)
    return paint(m, 22, 24, 1, 8)


# ------------------------------------------------------------------ office
def desk(f, laptop=False):
    m = Model()
    m.box(0, 3, 0, 16, 14, 8, WOOD); m.box(0, 2, 8, 16, 15, 9.6, PLANK); m.box(1, 14, 1, 7, 14.2, 7, WOOD)
    if not laptop:
        m.box(7, 6, 9.6, 9, 7, 12, STEEL); m.box(2, 5, 11.6, 14, 6.4, 20, DARK)
    c = paint(m, 22, 34, 1, 17)
    if laptop:
        c.rect(5, 7, 9, 6, hx("212840")[0]); c.rect(6, 8, 7, 4, G_BLUE); c.rect(6, 9, 4 + f, 1, G_WHITE); c.rect(4, 13, 11, 2, hx("8f9db5")[0])
    else:
        c.rect(4, 4, 10, 7, hx("0c3440")[0])
        for x in range(10):
            h = (2, 3, 2, 4, 3, 5, 4, 5, 6, 5)[x] if f == 0 else (3, 2, 4, 3, 5, 4, 5, 6, 5, 6)[x]
            c.rect(4 + x, 11 - h, 1, 1, G_GREEN)
        c.px(4, 4, G_WHITE); c.rect(6, 4, 3, 1, G_CYAN)
        c.rect(5, 13, 7, 2, hx("dfe5ef")[0]); c.rect(5, 14, 7, 1, hx("8f98b4")[0]); c.px(14, 14, hx("dfe5ef")[0])
    return c


def cot():
    m = Model()
    m.box(0, 2, 2, 32, 15, 5, WOOD); m.box(1, 3, 5, 31, 14, 8, PILLOW); m.box(12, 2.6, 4, 31.4, 14.6, 9, CLOTH); m.box(11, 2.6, 5, 13, 14.7, 9.3, PILLOW)
    m.box(2, 4.4, 8, 9, 12.6, 10, PILLOW); m.box(0, 2, 0, 1.6, 15, 12, WOOD); m.box(30.6, 2, 0, 32, 15, 10, WOOD)
    return paint(m, 40, 28, 1, 11)


def coffee(f):
    m = Model()
    m.box(0, 4, 0, 16, 14, 10, WOOD); m.box(0, 3.4, 10, 16, 14.6, 11, WHITE); m.box(3, 5, 11, 12, 11, 22, RED); m.box(4, 10, 11, 11, 12, 12, DARK)
    c = paint(m, 22, 38, 1, 20)
    c.rect(5, 9, 7, 4, hx("141829")[0]); c.rect(7, 11, 3, 3, hx("ffffff")[0]); c.px(8, 9 + f, hx("935838")[0]); c.px(6, 6, G_GREEN if f else G_AMBER); c.px(8, 6, G_WHITE)
    return c


def plant():
    m = Model()
    m.lathe(8, 9, [(3, 0), (4.4, 6), (4.8, 7)], WHITE, 14, WOOD, .8)
    c = paint(m, 22, 34, 1, 18)
    for a, l in ((-80, 11), (-50, 11), (-115, 11), (-20, 9), (-155, 9), (-95, 14), (-65, 14), (-130, 12)):
        for t in range(l):
            x, y = 9 + math.cos(math.radians(a)) * t, 16 + math.sin(math.radians(a)) * t + (t * t) * .03
            w = 1.9 * math.sin(math.pi * (t + 1) / (l + 1)) + .4
            c.ell(x, y, w, w, LEAF[4 if a < -80 else 3])
        c.line(9, 16, 9 + math.cos(math.radians(a)) * l * .8, 16 + math.sin(math.radians(a)) * l * .8, LEAF[2])
    c.outline(.5)
    return c


def window():
    c = Cv(36, 24, -2, -13)
    c.rect(0, 0, 36, 22, hx("5f6784")[0]); c.rect(1, 1, 34, 20, hx("f5f8fc")[0]); c.rect(3, 3, 30, 16, GLASS); c.rect(17, 2, 2, 18, hx("dfe5ef")[0]); c.rect(0, 21, 36, 2, hx("dfe5ef")[0]); c.rect(0, 23, 36, 1, hx("5f6784")[0])
    c.rect(3, 3, 30, 1, hx("8f98b4")[0])
    return c


def board():
    c = Cv(30, 22, 0, -14)
    c.rect(0, 0, 30, 21, hx("5f6784")[0]); c.rect(1, 1, 28, 18, hx("ffffff")[0]); c.rect(1, 19, 28, 2, hx("bcc4d8")[0])
    B, R, G = hx("3a6cc8 cc3340 2e9450")
    c.rect(3, 4, 6, 4, B); c.rect(4, 5, 4, 2, hx("ffffff")[0]); c.line(9, 6, 13, 6, B); c.rect(13, 4, 6, 4, R); c.rect(14, 5, 4, 2, hx("ffffff")[0]); c.line(16, 8, 16, 11, B); c.rect(13, 11, 6, 4, G); c.rect(14, 12, 4, 2, hx("ffffff")[0])
    c.line(22, 15, 27, 5, R); c.line(3, 11, 9, 11, B); c.line(3, 13, 8, 13, B); c.rect(20, 18, 3, 1, R); c.rect(24, 18, 3, 1, B)
    return c


def poster():
    c = Cv(14, 20, 0, -12)
    c.rect(0, 0, 14, 19, hx("16204c")[0]); c.rect(1, 1, 12, 17, hx("25408c")[0]); c.ell(7, 8, 4, 4, hx("ff8a2e")[0]); c.ell(6, 7, 2, 2, hx("ffc56e")[0]); c.line(1, 11, 12, 5, hx("ffe782")[0])
    c.rect(3, 14, 8, 1, hx("ffffff")[0]); c.rect(4, 16, 6, 1, hx("9cccfa")[0])
    return c


# ------------------------------------------------------------------ hardware store
def shelf(k):
    m = Model()
    m.box(0, 7, 0, 16, 14, 23, WOOD)
    c = paint(m, 22, 40, 1, 25)
    c.rect(2, 16, 14, 22, hx("3a2230")[0])
    for r in range(3):
        y = 15 + r * 7 + (r == 2)
        c.rect(2, y + 7, 14, 1, hx("e2a766")[0])
        if k == 0:
            for x in range(4):
                q = hx("cc3340 3a6cc8 f9cf3f 38bca4 ff8a2e dfe5ef")[(x + r * 2) % 6]
                c.rect(2 + x * 3 + (x > 1), y + 2 + (x + r) % 2, 3, 5 - (x + r) % 2, q); c.rect(2 + x * 3 + (x > 1), y + 2 + (x + r) % 2, 1, 5 - (x + r) % 2, mul(q, 1.25)); c.px(4 + x * 3 + (x > 1), y + 5, mul(q, .6))
        else:
            if r == 0:
                for x in (4, 9, 14):
                    c.ell(x, y + 4, 2.6, 2.8, hx("ff8a2e 4a86dc f9cf3f")[(x // 5) % 3]); c.ell(x, y + 4, 1, 1, hx("3a2230")[0])
            elif r == 1:
                c.rect(3, y + 2, 5, 5, hx("5f6b87")[0]); c.rect(3, y + 2, 5, 1, hx("c3cedd")[0]); c.px(4, y + 4, G_GREEN); c.px(6, y + 4, G_AMBER); c.rect(10, y + 3, 5, 4, hx("dfe5ef")[0]); c.rect(11, y + 4, 3, 2, hx("38bca4")[0])
            else:
                c.rect(3, y + 3, 12, 4, hx("b07c4c")[0]); c.rect(3, y + 3, 12, 1, hx("efc88e")[0]); c.rect(8, y + 3, 2, 4, hx("fbe3b8")[0])
    return c


def counter(k):
    m = Model()
    m.box(0, 3, 0, 16, 14, 10, TEAL); m.box(0, 2, 10, 16, 15, 12, PLANK); m.box(0, 13.9, 3, 16, 14.3, 5, WHITE)
    if k:
        m.box(4, 5, 12, 13, 11, 16, STEEL)
    c = paint(m, 22, 34, 1, 17)
    if k:
        c.rect(6, 4, 8, 4, hx("212840")[0]); c.rect(7, 5, 6, 2, G_GREEN); c.rect(6, 10, 8, 2, hx("dfe5ef")[0])
        for x in range(7, 13, 2):
            c.px(x, 10, hx("5f6784")[0]); c.px(x, 11, hx("5f6784")[0])
    return c


def sign():
    c = Cv(28, 14, -6, -15)
    c.rect(0, 0, 28, 13, hx("16204c")[0]); c.rect(1, 1, 26, 11, hx("8a1f38")[0]); c.rect(1, 1, 26, 1, hx("f05a4e")[0])
    c.ascii(3, 3, ["##..#.#.####", "#...#.#.#..#", ".#..###.#..#", "..#.#.#.#..#", "###.#.#.####"], {"#": glow("ffe9a8")})
    c.ascii(17, 3, ["####", "#..#", "####", "#...", "#..."], {"#": glow("ffe9a8")}); c.rect(23, 3, 2, 5, G_AMBER); c.px(23, 9, G_AMBER); c.px(24, 9, G_AMBER)
    return c


# ------------------------------------------------------------------ missions
def jbox(ok):
    m = Model()
    m.box(1, 5, 0, 15, 13, 15, STEEL)
    c = paint(m, 22, 30, 1, 14)
    K = hx("141829")[0]
    c.rect(4, 14, 10, 10, K)
    if ok:
        c.rect(5, 15, 8, 2, G_GREEN); c.rect(5, 18, 8, 1, hx("4a86dc")[0]); c.rect(5, 20, 8, 1, hx("f9cf3f")[0]); c.rect(5, 22, 8, 1, hx("cc3340")[0])
    else:
        c.rect(5, 15, 8, 2, G_RED); c.line(5, 18, 8, 22, hx("4a86dc")[0]); c.line(12, 18, 9, 23, hx("f9cf3f")[0]); c.line(6, 23, 12, 21, hx("cc3340")[0]); c.px(13, 13, G_AMBER)
    return c


def console(ok):
    m = Model()
    m.box(0, 4, 0, 16, 14, 9, DARK); m.quad((0, 5, 20), (16, 5, 20), (16, 8, 9), (0, 8, 9), DARK); m.box(0, 4, 9, 16, 5, 20, DARK)
    c = paint(m, 22, 36, 1, 18)
    c.rect(2, 4, 14, 10, hx("4c1230" if not ok else "0c3440")[0])
    if ok:
        c.line(5, 9, 8, 12, G_GREEN); c.line(8, 12, 13, 6, G_GREEN); c.line(5, 8, 8, 11, G_LIME)
    else:
        c.poly([(9, 4), (14.6, 13), (3.4, 13)], G_RED); c.rect(8, 7, 2, 3, G_WHITE); c.rect(8, 11, 2, 1, G_WHITE)
    for x in range(3, 15, 2):
        c.px(x, 17, (G_AMBER, G_CYAN, G_GREEN)[x % 3])
    return c


# ------------------------------------------------------------------ robots: they face left; the eye colour is the group's "eye"
EYE = glow("5ff4ff")


def cratebot(f):
    m = Model()
    for x in (2, 10):
        m.box(x, 4, 0, x + 4, 13, 3.4, RUBBER)
    m.box(1.6, 4, 3.4, 14.4, 13, 12, YELLOW); m.box(4, 5.4, 12, 12, 11.6, 18, WHITE); m.box(1, 13, 4, 15, 14, 5.4, STEEL)
    c = paint(m, 22, 34, 1, 17)
    c.rect(6, 12, 6, 3, hx("141829")[0]); c.px(7, 13, EYE); c.px(10, 13, EYE); c.rect(8, 2, 1, 3, hx("5f6b87")[0]); c.px(8, 1 + f, G_RED)
    c.rect(4, 18, 10, 1, hx("1c1830")[0]); c.rect(4, 20, 4, 2, hx("1c1830")[0])
    for x in range(3 + f, 7, 2):
        c.px(x, 27, hx("5c5c70")[0]); c.px(x + 8, 27, hx("5c5c70")[0])
    return c


def sweeper(f):
    m = Model()
    m.lathe(8, 8, [(7, 1), (7.4, 3), (6.8, 6), (4, 7.4)], WHITE, 22, TEAL, .78)
    c = paint(m, 24, 22, 2, 7)
    c.rect(5, 12, 6, 2, hx("141829")[0]); c.px(6, 12, EYE); c.px(9, 12, EYE); c.px(10, 5, G_GREEN if f else G_LIME)
    for k in range(4):
        x = (1, 3, 1, 4)[k] + (f if k % 2 else -f) + 1
        c.px(max(0, x - 1), 15 + k % 3, hx("5c9cec")[0]); c.px(18 - x, 16 + k % 2, hx("5c9cec")[0])
    return c


def spider(f):
    c = Cv(24, 20, -4, -4)
    S = hx("141829 333d5c 5f6b87 9fb0cc")
    for k, (x, y) in enumerate(((0, 14), (3, 17), (20, 17), (23, 14), (1, 5), (22, 5))):
        d = (1 if (k + f) % 2 else -1)
        ex, ey = (5, 9 + k) if x < 12 else (18, 9 + k % 3)
        mx = 2 if x < 12 else 21
        c.line(9 if x < 12 else 14, 9 + (y > 8), mx + (1 if x < 12 else -1), 6 + (y > 8) * 3 + d, S[2]); c.line(mx + (1 if x < 12 else -1), 6 + (y > 8) * 3 + d, x, min(18, y + d), S[1])
    c.ell(12, 10, 5.4, 4.8, lambda x, y: S[3] if x + y < 18 else (S[2] if x + y < 24 else S[1])); c.ell(12, 12, 3.4, 2.2, S[0]); c.px(10, 12, EYE); c.px(13, 12, EYE); c.px(12, 11, EYE)
    c.rect(11, 6, 3, 1, G_AMBER); c.outline(.5); c.shadow_ell(12.5, 16.5, 8, 2.6)
    return c


def drone(f):
    c = Cv(26, 26, -5, -14)
    S = hx("141829 333d5c 5f6b87 c3cedd f5f8fc")
    for x in (4, 21):
        c.line(12, 7, x, 5, S[1]); c.rect(x - 1, 3, 2, 3, S[2])
        w = 4 if f else 2
        c.rect(x - w, 2, w * 2 + 1, 1, S[3] if f else S[4])
    c.ell(12.6, 8, 5, 4, lambda x, y: S[4] if x + y < 18 else S[3]); c.ell(12.6, 9.6, 3, 2, S[0]); c.px(11, 9, EYE); c.px(13, 9, EYE); c.rect(9, 12, 7, 1, S[1]); c.px(12, 5, G_RED if f else G_AMBER)
    c.outline(.5); c.shadow_ell(13, 22.5, 6, 2.2)
    return c


def overseer(f):
    m = Model()
    for x in (0, 11):
        m.box(x, 4, 0, x + 6, 13, 6, RUBBER)
    m.box(-1, 3, 6, 18, 13, 20, RED); m.box(3, 5, 20, 14, 12, 28, DARK); m.box(-4, 5, 8, -1, 11, 19, DARK); m.box(18, 5, 8, 21, 11, 19, DARK)
    c = paint(m, 36, 48, 6, 29)
    c.rect(10, 11, 9, 4, hx("0b0d18")[0]); c.rect(11, 12, 3, 2, G_RED); c.rect(15, 12, 3, 2, G_RED); c.rect(9, 25, 11, 3, hx("141829")[0])
    for x in range(10, 19, 2):
        c.px(x, 26, G_AMBER if (x // 2 + f) % 2 else G_RED)
    c.rect(8, 1 + f, 1, 4, hx("5f6b87")[0]); c.rect(20, 1 + f, 1, 4, hx("5f6b87")[0]); c.px(8, f, G_RED); c.px(20, f, G_RED)
    c.rect(2, 28 + f, 4, 3, hx("8f9db5")[0]); c.rect(24, 28 + 1 - f, 4, 3, hx("8f9db5")[0])
    return c


def cleaner(f):
    m = Model()
    m.box(0, 5, 2, 16, 12, 6, WHITE); m.box(3, 6, 6, 13, 11, 8, TEAL)
    m.box(-1, 4, 0, 17, 5, 4, BLUE)
    c = paint(m, 24, 20, 2, 7)
    c.rect(5, 11, 5, 1, hx("141829")[0]); c.px(6, 11, EYE); c.px(8, 11, EYE)
    for x in range(1 + f, 18, 2):
        c.px(x, 15, hx("5c9cec")[0])
    c.px(12, 5, G_GREEN if f else G_LIME)
    return c

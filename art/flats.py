"""Floors, walls and skylines: textures that repeat every 32 pixels (the meadow: 64). Each has its own 16 colours."""
import math
import random
from art_base import Cv, hx, mul
from machines import glow, G_CYAN


def cv(n=32):
    return Cv(n, n)


def noise(n, cells, seed):
    r = random.Random(seed)
    g = [[r.random() * 2 - 1 for _ in range(cells)] for _ in range(cells)]
    s = lambda t: t * t * (3 - 2 * t)

    def f(x, y):
        x, y = x / n * cells, y / n * cells
        i, j = int(x), int(y)
        u, v = s(x - i), s(y - j)
        a = g[j % cells][i % cells] * (1 - u) + g[j % cells][(i + 1) % cells] * u
        b = g[(j + 1) % cells][i % cells] * (1 - u) + g[(j + 1) % cells][(i + 1) % cells] * u
        return a * (1 - v) + b * v
    return f


def tiles(R, seed, speck=.03, var=.5, size=16):
    """Square floor tiles: light upper left edges, dark joints, each tile a shade of its own."""
    c, r = cv(), random.Random(seed)
    k = [[r.random() * var for _ in range(32 // size)] for _ in range(32 // size)]
    for y in range(32):
        for x in range(32):
            i, j = x % size, y % size
            v = 2 if k[y // size][x // size] < var / 2 else 3
            if i == size - 1 or j == size - 1:
                v = 0
            elif i == 0 or j == 0:
                v = 5
            elif i == size - 2 or j == size - 2:
                v = 1
            elif r.random() < speck:
                v += r.choice((-1, 1))
            elif (i + j) in (9, 10) and size > 8 and i < 9:
                v += 1                                # a soft reflection
            c.px(x, y, R[max(0, min(5, v))])
    return c


def vent(R):
    c = tiles(R, 3)
    D = hx("141829 1f6f8c")
    for ty in (0, 16):
        for tx in (0, 16):
            for y in range(3, 13, 3):
                c.rect(tx + 3, ty + y, 10, 2, D[0]); c.rect(tx + 3, ty + y + 1, 10, 1, D[1]); c.px(tx + 5, ty + y + 1, G_CYAN); c.px(tx + 9, ty + y + 1, G_CYAN)
    return c


def concrete(R, seed, joint=True, seams=32):
    c, a, r = cv(), noise(32, 5, seed), random.Random(seed)
    for y in range(32):
        for x in range(32):
            v = 3 + (a(x, y) > .3) - (a(x, y) < -.35)
            if r.random() < .05:
                v += r.choice((-1, 1))
            c.px(x, y, R[max(0, min(5, v))])
    if joint:
        c.rect(0, 31, 32, 1, R[1]); c.rect(31, 0, 1, 32, R[1]); c.rect(0, 0, 32, 1, R[5]); c.rect(0, 0, 1, 31, R[5])
    return c


def gravel(R):
    c, r = cv(), random.Random(5)
    for y in range(32):
        for x in range(32):
            c.px(x, y, R[3 if (x * 5 + y * 3) % 7 else 2])
    for _ in range(90):
        x, y, v = r.randrange(32), r.randrange(32), r.choice((4, 5, 4, 1))
        c.px(x, y, R[v]); c.px((x + 1) % 32, (y + 1) % 32, R[1])
    return c


def planks(R):
    """Floorboards, 8 px wide and longer than the texture shows: one joint per row."""
    c, r = cv(), random.Random(8)
    for row in range(4):
        at, k = (4, 21, 12, 28)[row], (0, 1, 0, 1)[row]
        for y in range(8):
            for x in range(32):
                q = (x - at) % 32
                v = 3 + k * (y not in (0, 7))
                if y == 7:
                    v = 1
                elif q == 0:
                    v = 1
                elif q == 1 or y == 0:
                    v = 4 if y else 4 - (1 - k)
                elif y in (2, 5) and (q * 5 + row * 11 + y) % 23 < 9:
                    v -= 1
                c.px(x, row * 8 + y, R[int(v)])
    return c


def grass(R):
    n = 64
    c, a, b, r = cv(n), noise(n, 5, 7), noise(n, 16, 8), random.Random(4)
    for y in range(n):
        for x in range(n):
            v = a(x, y) * 1.5 + b(x, y) * .5
            c.px(x, y, R[4 if v > .62 else (2 if v < -.55 else 3)])
    for _ in range(46):
        x, y = r.randrange(n), r.randrange(n)
        big = r.random() < .45
        for dx, dy, v in ((0, 0, 1), (1, 0, 0), (2, 0, 1), (0, -1, 5), (2, -1, 5), (1, -1, 2)) + (((-1, -1, 5), (3, -2, 5), (1, -2, 5), (3, -1, 1)) if big else ()):
            c.px((x + dx) % n, (y + dy) % n, R[v])
    for _ in range(40):
        c.px(r.randrange(n), r.randrange(n), R[r.choice((2, 5, 1))])
    return c


def pool(R):
    c, r = cv(), random.Random(5)
    pts = [(r.randrange(32), r.randrange(32)) for _ in range(9)]
    for y in range(32):
        for x in range(32):
            d = sorted(((x - px + 16) % 32 - 16) ** 2 + (((y - py + 16) % 32 - 16) * 1.9) ** 2 for px, py in pts)[:2]
            e = math.sqrt(d[1]) - math.sqrt(d[0])
            c.px(x, y, R[5 if e < .7 else (4 if e < 1.7 else (3 if e < 4 else 2))])
    return c


def duct(R):
    c = cv()
    for y in range(32):
        for x in range(32):
            i, j = x % 16, y % 16
            v = 3 if (x // 16 + y // 16) % 2 else 2
            if j == 15 or i == 15:
                v = 0
            elif j == 0 or i == 0:
                v = 4
            elif (i in (2, 13)) and (j in (2, 13)):
                v = 5
            elif (i + j) % 8 == 0 and 3 < i < 12 and 3 < j < 12:
                v += 1
            c.px(x, y, R[v])
    return c


def wall_hall(accent):
    """32 high: a rail, panels, a strip of light in the colour of the floor, a skirting board."""
    R = hx("0e1226 1b2342 2a3560 3b4a80 5468a8 7f94cc")
    c = cv(); A = glow(accent); A2 = glow("%02x%02x%02x" % mul(A, .55))
    c.rect(0, 0, 32, 32, R[2]); c.rect(0, 0, 32, 2, R[4]); c.rect(0, 2, 32, 1, R[1])
    for x in (0, 16):
        c.rect(x, 3, 1, 23, R[3]); c.rect(x + 15, 3, 1, 23, R[1]); c.px(x + 3, 6, R[4]); c.px(x + 12, 6, R[4]); c.rect(x + 3, 15, 10, 1, R[1]); c.rect(x + 3, 17, 10, 1, R[1]); c.rect(x + 3, 19, 10, 1, R[1])
    c.rect(0, 9, 32, 1, A2); c.rect(0, 10, 32, 2, A); c.rect(0, 12, 32, 1, A2)
    c.rect(0, 26, 32, 4, R[1]); c.rect(0, 26, 32, 1, R[4]); c.rect(0, 30, 32, 2, R[0])
    return c


def wall_office():
    c = cv(); P = hx("c8b8a4 e8dcc4 f8f0de ffffff"); W = hx("0c3440 125a60 1c8c84 38bca4")
    c.rect(0, 0, 32, 32, P[2]); c.rect(0, 0, 32, 2, P[3]); c.rect(0, 2, 32, 1, P[0])
    for y in range(4, 19):
        for x in range(32):
            if (x + (y // 4) * 4) % 8 == 0 and y % 4 == 1:
                c.px(x, y, P[1])
    c.rect(0, 19, 32, 1, P[3]); c.rect(0, 20, 32, 10, W[2]); c.rect(0, 20, 32, 1, W[3])
    for x in range(0, 32, 8):
        c.rect(x, 21, 1, 9, W[1]); c.rect(x + 1, 21, 1, 9, W[3])
    c.rect(0, 29, 32, 1, W[1]); c.rect(0, 30, 32, 2, W[0])
    return c


def wall_store():
    c = cv(); Y = hx("a8541f d9782e ffb04a ffd98c"); W = hx("d8c8ac f6ead0")
    for x in range(32):
        c.rect(x, 0, 1, 32, W[1] if x % 16 < 8 else hx("ffdca0")[0])
    c.rect(0, 0, 32, 5, Y[1]); c.rect(0, 0, 32, 1, Y[3]); c.rect(0, 5, 32, 1, W[0])
    for x in range(0, 32, 8):
        c.poly([(x, 5), (x + 8, 5), (x + 4, 9)], Y[2 if x % 16 else 1])
    c.rect(0, 25, 32, 5, Y[1]); c.rect(0, 25, 32, 1, Y[3]); c.rect(0, 30, 32, 2, hx("4c2418")[0])
    return c


def wall_plant():
    c = cv(); R = hx("0c3440 2c7c88 9cd0d4 d4eeec f6fffc")
    for y in range(32):
        for x in range(32):
            row = y // 8
            q = (x + (row % 2) * 4) % 8
            c.px(x, y, R[2] if y % 8 == 7 or q == 7 else (R[4] if y % 8 == 0 or q == 0 else R[3]))
    c.rect(0, 0, 32, 2, R[1]); c.rect(0, 11, 32, 3, hx("3a6cc8")[0]); c.rect(0, 11, 32, 1, hx("9cccfa")[0]); c.rect(0, 27, 32, 3, R[1]); c.rect(0, 30, 32, 2, R[0])
    return c


def wall_dock():
    c = cv(); r = random.Random(3); B = hx("4c2430 86403c b45c48 d47c5c eca07c")
    for y in range(32):
        for x in range(32):
            row = y // 4; q = (x + (row % 2) * 4) % 8
            h = ((x + (row % 2) * 4) // 8 % 4 * 7 + row * 5) % 9
            c.px(x, y, B[1] if y % 4 == 3 or q == 7 else B[3 if h > 5 else 2])
    c.rect(0, 0, 32, 3, hx("8f9db5")[0]); c.rect(0, 0, 32, 1, hx("c3cedd")[0]); c.rect(0, 3, 32, 1, B[0])
    c.rect(0, 26, 32, 4, lambda x, y: hx("f9cf3f")[0] if (x + y) % 8 < 4 else hx("1c1830")[0]); c.rect(0, 30, 32, 2, hx("241828")[0])
    return c


def wall_duct():
    R = hx("0c0e1c 171b30 262c48 3a4468 56649a")
    c = cv(); c.rect(0, 0, 32, 32, R[1])
    for y in range(0, 32, 8):
        c.rect(0, y, 32, 5, R[2]); c.rect(0, y, 32, 1, R[4]); c.rect(0, y + 4, 32, 1, R[0])
        c.rect(0, y + 2, 32, 1, hx(("3a6cc8", "cc3340", "e0a821", "2e9450")[y // 8])[0])
    c.rect(4, 0, 3, 32, R[3]); c.rect(4, 0, 1, 32, R[4]); c.rect(20, 0, 3, 32, R[3]); c.rect(20, 0, 1, 32, R[4])
    return c


def wall_pipe():
    c = concrete(hx("2c3040 3c4256 4e566c 5c667e 6c7892 8490a8"), 4, False)
    T = hx("125a60 1c8c84 38bca4 7ce2c0")
    for y, h in ((5, 7), (17, 5)):
        c.rect(0, y, 32, h, T[1]); c.rect(0, y + 1, 32, 1, T[3]); c.rect(0, y + 2, 32, 1, T[2]); c.rect(0, y + h - 1, 32, 1, T[0]); c.rect(0, y + h, 32, 1, hx("2c3040")[0])
        c.rect(12, y - 1, 3, h + 2, hx("8f9db5")[0]); c.rect(12, y - 1, 1, h + 2, hx("c3cedd")[0])
    c.rect(0, 29, 32, 3, hx("1d2233")[0])
    return c


def cap(R):
    """The top of a wall, seen from above: the front row and the sides of a room."""
    c = cv()
    for ty in (0, 16):
        c.rect(0, ty, 32, 16, R[2]); c.rect(0, ty, 32, 1, R[4]); c.rect(0, ty + 1, 32, 1, R[3]); c.rect(0, ty + 14, 32, 2, R[1])
        for x in (0, 16):
            c.rect(x, ty + 2, 1, 12, R[1]); c.rect(x + 1, ty + 2, 1, 12, R[3])
    return c


SLATE = hx("5c6890 7e8cb4 94a2c8 a0aed2 b2bee0 ccd6f0")
ALL = {
    "HALL": lambda: tiles(SLATE, 1),
    "VENT": lambda: vent(SLATE),
    "CONC": lambda: concrete(hx("6c6c80 8a8a9c a0a0ae aeaeba bcbcc6 d0d0d6"), 1),
    "GRAVEL": lambda: gravel(hx("7c5c50 a8846c c8a484 d4b492 e4c8a6 f4e0c0")),
    "WOODF": lambda: planks(hx("5a3428 8c5438 b0743f c4884c d49c5c e8b87a")),
    "ASPH": lambda: concrete(hx("1e2032 2a2d42 34384f 3c415a 484e68 5a617c"), 9, False),
    "STOREF": lambda: tiles(hx("b0886c d8b490 ecd0ac f6e0c0 fbead0 fff8e8"), 2, 0, 1.0, 16),
    "DUCTF": lambda: duct(hx("161a2c 232942 2f3756 3a4468 50608c 7488bc")),
    "PLANTF": lambda: tiles(hx("86b4bc a8ced2 c0e0e2 cce8e8 dcf4f2 f0fcfa"), 6, 0, .6, 16),
    "GRASS": lambda: grass(hx("1f6a4a 2c8450 46a856 62c05c 82d266 b0e878")),
    "POOL": lambda: pool(hx("153a86 1a54a8 2474c8 3490dc 64bcf0 c4f0ff")),
    "W_HALL0": lambda: wall_hall("2ff0d0"),
    "W_HALL1": lambda: wall_hall("b07cff"),
    "W_HALL2": lambda: wall_hall("ffb030"),
    "W_HALL3": lambda: wall_hall("7cf04a"),
    "W_OFFICE": wall_office, "W_STORE": wall_store, "W_PLANT": wall_plant, "W_DOCK": wall_dock, "W_DUCT": wall_duct, "W_PIPE": wall_pipe,
    "CAP": lambda: cap(hx("0e1226 1b2342 2a3560 3b4a80 7f94cc")),
    "CAP_WOOD": lambda: cap(hx("2c1810 4c2c1c 744628 965e34 d49c5c")),
    "CAP_WARM": lambda: cap(hx("4c2418 86401c b4602c d47e3c ffc070")),
    "CAP_PLANT": lambda: cap(hx("0c3440 1c5a68 2c7c88 409ca4 9cd0d4")),
    "PIPEF": lambda: concrete(hx("384450 4a5864 586874 647682 728692 8aa0aa"), 1),
}


def skyline():
    """Hills with the town behind them, 120 px wide; it repeats. Lit windows glow."""
    c = Cv(120, 24, 0, -24)
    F, M, N = hx("7ea6c8 5c9a8c 3e8460")
    Wn = glow("ffe49a")
    r = random.Random(12)
    for x, w, h in ((8, 7, 13), (16, 5, 9), (22, 8, 17), (31, 6, 11), (38, 9, 8), (88, 6, 9), (95, 8, 14), (104, 5, 10)):
        c.rect(x, 22 - h, w, h + 2, F); c.rect(x + w - 2, 22 - h, 2, h + 2, mul(F, .86))
        for y in range(24 - h, 18, 3):
            for i in range(x + 1, x + w - 2, 2):
                if r.random() < .55:
                    c.px(i, y, Wn)
    for x in range(120):
        a = 2 * math.pi * x / 120
        y1 = 15 - 4.5 * math.sin(a + 4.0) - 1.6 * math.sin(3 * a)
        y2 = 19 - 2.2 * math.sin(2 * a + 1) - 1.0 * math.sin(5 * a)
        for y in range(24):
            if y >= y2:
                c.px(x, y, N if y > y2 + 1 else mul(N, 1.25))
            elif y >= y1:
                c.px(x, y, M if y > y1 + 1 else mul(M, 1.18))
    return c


def mill(f):
    """A wind turbine on the hills."""
    c = Cv(26, 34, -13, -34)
    W, S = hx("fbfdfe a8bcd0")
    c.rect(12, 13, 2, 21, W); c.rect(13, 13, 1, 21, S)
    for k in range(3):
        a = math.radians(k * 120 + f * 40 + 10)
        c.line(12.5, 12.5, 12.5 + math.cos(a) * 11, 12.5 + math.sin(a) * 11, W)
    c.rect(12, 12, 2, 2, S)
    return c

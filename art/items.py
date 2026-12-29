"""Things he carries, signs over heads, weather icons, sun, moon and clouds."""
import math
from art_base import Cv, hx, ramp, SNOW, BLUE, CREAM, SHADOW
from machines import G_WHITE, G_AMBER, glow

INK = hx("1c1830")[0]
CARDR = hx("4f3230 7f5238 b07c4c d6a366 efc88e fbe3b8")
SG = [glow(s) for s in ("a8622c", "dd9a34", "f8cf55", "fff0a0")]
S = hx("3a4259 5f6b87 8f9db5 c3cedd f0f5fb")
W = glow("ffffff")


def carry(kind):
    c = Cv(18, 15, -1, 0)
    if kind == "crate":
        c.rect(2, 2, 13, 4, CARDR[4]); c.rect(2, 6, 13, 7, CARDR[3]); c.rect(12, 6, 3, 7, CARDR[2]); c.rect(7, 2, 3, 11, CARDR[5]); c.rect(2, 12, 13, 1, CARDR[2])
    elif kind == "server":
        c.rect(1, 3, 15, 4, S[2]); c.rect(1, 3, 15, 1, S[4]); c.rect(1, 7, 15, 5, S[1]); c.rect(2, 8, 7, 1, INK); c.rect(2, 10, 7, 1, INK)
        for x, q in ((11, "35e07a"), (13, "ffb52e")):
            c.px(x, 9, glow(q))
        c.px(13, 10, glow("35e07a"))
    else:
        P = hx("10205c 1a3a98 2a5ccc 4c8cf0 9cccff")
        c.rect(1, 1, 15, 12, S[4]); c.rect(2, 2, 13, 10, lambda x, y: P[1] if x in (6, 11) or y in (5, 9) else P[2]); c.line(3, 5, 6, 2, P[4]); c.line(4, 5, 7, 2, P[3])
    c.outline(.4)
    return c


def bubble(inner):
    """A white speech bubble with a small picture, over his head."""
    c = Cv(17, 18, 0, 0)
    c.rect(2, 1, 13, 13, W); c.rect(1, 2, 15, 11, W); c.poly([(5, 13), (9, 13), (5, 17)], W)
    inner(c)
    o = [r[:] for r in c.p]
    for y in range(18):
        for x in range(17):
            if c.p[y][x] is None and any(c.get(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                o[y][x] = INK
    c.p = o
    return c


def wrench(c):
    c.line(4, 11, 10, 5, S[1]); c.line(5, 11, 11, 5, S[1]); c.line(5, 12, 11, 6, S[0]); c.rect(9, 2, 2, 4, S[1]); c.rect(12, 5, 2, 2, S[1]); c.px(11, 6, S[0]); c.rect(3, 11, 3, 2, hx("cc3340")[0])


def snips(c):
    R = hx("cc3340")[0]
    c.line(5, 3, 9, 8, S[1]); c.line(11, 3, 7, 8, S[1]); c.line(6, 3, 10, 8, S[2]); c.ell(5.5, 10.5, 2, 2, R); c.ell(11, 10.5, 2, 2, R); c.px(5, 10, W); c.px(11, 10, W)


def broom(c):
    c.line(11, 2, 7, 8, CARDR[2]); c.line(12, 2, 8, 8, CARDR[1]); c.poly([(5, 7), (10, 10), (8, 13), (3, 11)], hx("f9cf3f")[0]); c.line(4, 11, 6, 9, hx("a8741a")[0]); c.line(6, 12, 8, 10, hx("a8741a")[0])


def cup(c):
    c.rect(4, 5, 7, 7, hx("cc3340")[0]); c.rect(4, 5, 7, 1, hx("63392f")[0]); c.rect(11, 6, 2, 4, hx("cc3340")[0]); c.px(11, 7, W); c.px(11, 8, W); c.px(6, 3, S[2]); c.px(8, 3, S[2]); c.px(5, 7, hx("ff9474")[0])


def clip(c):
    c.rect(4, 3, 9, 10, hx("935838")[0]); c.rect(5, 4, 7, 8, hx("f0f5fb")[0]); c.rect(6, 2, 5, 2, S[1]); c.rect(6, 6, 5, 1, S[2]); c.rect(6, 8, 4, 1, S[2]); c.rect(6, 10, 5, 1, S[2])


def bolt(c):
    c.poly([(10, 1), (4, 8), (7, 8), (6, 13), (13, 6), (9, 6)], hx("e0a821")[0])


def dots(c):
    for x in (4, 7, 10):
        c.rect(x, 7, 2, 2, S[1])


def alert():
    c = Cv(13, 15)
    R = glow("ff3b4e")
    c.ell(6.5, 7, 6, 6, R); c.rect(6, 3, 2, 5, W); c.rect(6, 9, 2, 2, W); c.outline(.35)
    return c


def zzz():
    c = Cv(14, 12)
    for x, y, s in ((0, 7, 4), (5, 0, 7)):
        for d in (0, 1):
            c.line(x, y + d, x + s - 1, y + d, W) if d == 0 else None
        c.line(x + s - 1, y, x, y + s - 1, W); c.line(x, y + s - 1, x + s - 1, y + s - 1, W)
    c.outline(.35)
    return c


def spark(f):
    c = Cv(18, 18)
    n = 8
    for k in range(n):
        a = 2 * math.pi * (k + f * .5) / n
        r = (8, 5)[(k + f) % 2]
        c.line(9, 9, 9 + math.cos(a) * r, 9 + math.sin(a) * r, SG[2 if k % 2 else 3])
    c.ell(9, 9, 3, 3, W)
    return c


def wx(n):
    c = Cv(16, 15)
    B = [glow(s) for s in ("3a70b8", "589cda", "90caee")]
    A = [glow(s) for s in (("6d86b8", "94aed6", "b9cfea", "d8e6f6", "eef5fc", "ffffff") if n in (1, 5, 6) else ("4a5880", "62739a", "8b9bbc", "acbad2", "ccd6e6", "e4eaf2"))]
    if n == 0:
        c.ell(7.5, 7.5, 4.3, 4.3, SG[2]); c.ell(6.8, 6.8, 2.6, 2.6, SG[3])
        for a in range(0, 360, 45):
            x, y = 7 + math.cos(math.radians(a)) * 6.4, 7 + math.sin(math.radians(a)) * 6.4
            c.px(round(x), round(y), SG[2]); c.px(round(7 + (x - 7) * .85), round(7 + (y - 7) * .85), SG[1])
    elif n == 7:
        c.ell(7, 7.5, 6, 6.2, SG[3])
        for y in range(15):
            for x in range(15):
                if (x + .5 - 10) ** 2 + (y + .5 - 5.6) ** 2 < 27:
                    c.p[y][x] = None
        c.px(11, 4, W); c.px(12, 9, A[5])
    elif n == 4:                                     # fog: bars
        for k, (x, w) in enumerate(((3, 10), (1, 13), (4, 11), (1, 9))):
            c.rect(x, 2 + k * 3, w, 2, A[4 if k % 2 == 0 else 3])
    elif n == 6:                                     # wind
        for x, y, w in ((1, 4, 9), (0, 7, 13), (2, 10, 8)):
            c.rect(x, y, w, 1, A[4]); c.rect(x + 1, y + 1, w - 2, 1, A[1])
        c.rect(10, 2, 2, 1, A[4]); c.px(12, 3, A[4]); c.px(13, 5, A[4]); c.px(14, 6, A[4]); c.px(10, 12, A[4])
    else:
        if n == 1:
            c.ell(10.5, 4.5, 3.6, 3.6, SG[2]); c.ell(10, 4, 2.2, 2.2, SG[3])
        c.ell(4.6, 8, 3.8, 3.2, A[4]); c.ell(8, 6.4, 4, 4, lambda x, y: ramp(A, 5 - (x + y > 15))); c.ell(11.6, 8.2, 3, 2.6, A[3]); c.rect(3, 9, 10, 2, A[3])
        if n in (2, 3):
            for x in (4, 8, 12) if n == 2 else (3, 12):
                c.line(x, 12, x - 1, 14, B[2])
        if n == 3:
            c.line(9, 9, 7, 11, SG[2]); c.line(7, 11, 9, 11, SG[3]); c.line(9, 11, 7, 14, SG[3])
        if n == 5:
            for x, y in ((3, 12), (7, 12), (11, 12), (5, 14), (9, 14)):
                c.px(x, y, W); c.px(x + 1, y, A[4])
    return c


def sun():
    c = Cv(26, 26)
    c.ell(13, 13, 8, 8, SG[2]); c.ell(12, 12, 5.4, 5.4, SG[3])
    for a in range(0, 360, 30):
        r = 11.6 if a % 60 else 12.6
        c.px(13 + math.cos(math.radians(a)) * r, 13 + math.sin(math.radians(a)) * r, SG[2]); c.px(13 + math.cos(math.radians(a)) * (r - 1), 13 + math.sin(math.radians(a)) * (r - 1), SG[3])
    return c


def moon():
    c = Cv(20, 20)
    c.ell(9.5, 9.5, 8, 8, glow("f0f0d8"))
    for y in range(20):
        for x in range(20):
            if (x + .5 - 13.4) ** 2 + (y + .5 - 7) ** 2 < 46:
                c.p[y][x] = None
    c.px(5, 9, glow("c8ccc0")); c.px(6, 14, glow("c8ccc0")); c.px(4, 12, glow("c8ccc0"))
    return c


def cloud(k):
    c = Cv(42, 16)
    A = hx("a8bcd8 cbdaec e8f0f8 fbfdfe")
    for x, y, r in (((9, 10, 6), (18, 7, 7), (28, 9, 6), (35, 11, 4)), ((8, 11, 4), (16, 9, 6), (25, 10, 5)))[k]:
        c.ell(x, y, r, r * .8, lambda i, j, x=x, y=y: A[3] if (i - x) + 2 * (j - y) < 1 else A[2])
    for y in range(16):
        for x in range(42):
            if c.p[y][x] and y >= 12:
                c.p[y][x] = A[1] if y < 14 else None
    return c

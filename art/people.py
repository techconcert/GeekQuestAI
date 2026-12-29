"""The technician, painted by hand (14x21), and his poses."""
from art_base import Cv, hx, SHADOW

INK = hx("1c1830")[0]
C = {"o": INK, "h": hx("a8683a")[0], "H": hx("6e3d2c")[0], "l": hx("cf9152")[0], "s": hx("fbd3a8")[0], "d": hx("dc9c78")[0],
     "v": hx("ff8a2e")[0], "V": hx("d1571f")[0], "y": hx("fff08a")[0], "t": hx("4a86dc")[0], "m": hx("2a4f9c")[0],
     "p": hx("37477c")[0], "P": hx("24305c")[0], "b": hx("4a3340")[0], "g": hx("c3cedd")[0]}

HEAD = {
    "d": ["....oooooo....", "..oohhhhhHoo..", ".ohllhhhhhHHo.", ".ohlhhhhhhHHo.", ".ohhshhsshHHo.", ".ohssssssssHo.", "ogssossssosdgo", "ogssossssosdgo", ".oosssssssdoo.", "..oodsssddoo.."],
    "u": ["....oooooo....", "..oohhhhhHoo..", ".ohllhhhhhHHo.", ".ohlhhhhhhHHo.", ".ohhhhhhhhHHo.", ".ohhhhhhhhHHo.", "oghhhhhhhHHHgo", "oghhhhhhhHHHgo", ".oohhhhhHHHoo.", "..oodHHHHdoo.."],
    "s": ["....oooooo....", "..oohhhhhHoo..", ".ohllhhhhhHHo.", ".ohlhhhhhhHHo.", ".osshhhhhhHHo.", ".ossssshhhHHo.", ".ososssggHHHo.", ".ososssggdHHo.", ".ossssssddoo..", "..oosssddo...."]}
BODY = {
    "d": ["..oovvyyVVoo..", ".otvvvyyvVVmo.", ".otvyyyyyyVmo.", ".ottvvyyvVmmo.", ".osovvyyvVoso.", "..ottttttmmo..", "..oppppppPPo.."],
    "u": ["..oovvvvVVoo..", ".otvyvvvvyVmo.", ".otvvyyyyVVmo.", ".ottvyvvyVmmo.", ".osovvvvvVoso.", "..ottttttmmo..", "..oppppppPPo.."],
    "s": ["...ovvyVVo....", "...ovvyvVVo...", "...otyyyyVo...", "...ottvyVmo...", "...osstvVmo...", "...osstttmo...", "....oppPPo...."]}
LEGS = {
    "d": [["..opppooPPPo..", "..opppo.oPPo..", "..obbbo.obbo..", "...ooo...oo..."], ["..opppoPPPo...", "..opppoobbo...", "..obbbo.oo....", "...ooo........"],
          ["...opppoPPPo..", "...obbooPPPo..", "....oo.obbbo..", "........ooo..."]],
    "s": [["....oppPPo....", "....oppPPo....", "...obbbbbo....", "....ooooo....."], ["...oppooPPPo..", "..oppo..oPPo..", ".obbo...obbo..", "..oo.....oo..."],
          ["....opPPPo....", "....obPPo.....", "....obbbo.....", ".....ooo......"]]}
LEGS["u"] = LEGS["d"]
WORK = {
    "d": ["..oovvyyVVoo..", ".otvvvyyvVVmo.", ".ottyyyyyymmo.", "..otttvvmmmo..", "..ovtssssmVo..", "..otttssmmmo..", "..oppppppPPo.."],
    "u": ["osoovvvvVVooso", "osttyvvvvymmso", ".otttyyyymmmo.", "..ovvyvvyVVo..", "..ovvvvvvVVo..", "..ottttttmmo..", "..oppppppPPo.."],
    "s": ["...ovvyVVo....", ".oootvyvVVo...", "osstttyyyVo...", "osstttvyVmo...", ".oootvvvVmo...", "...ottttmmo...", "....oppPPo...."]}
CHEER = ["osoovvyyVVooso", "ottvvvyyvVVmmo", ".oovyyyyyyVoo.", "..ovvvyyvVVo..", "..ovvvyyvVVo..", "..ottttttmmo..", "..oppppppPPo.."]
HURT = ["....oooooo....", "..oohhhhhHoo..", ".ohllhhhhhHHo.", ".ohhhshhshHHo.", ".ohsssssssdHo.", "ogsososososdgo", "ogssosssossdgo", ".ososososossoo", ".oosssoosssoo.",
        "..oodsssddoo..", ".osovvyyVVoso.", "ostvvyyyyVVmso", ".oovvvyyvVVoo.", "..ottttttmmo..", ".oppppooPPPPo.", "obbppo..oPPbbo", ".oooo....oooo."]


def fig(rows, w=14, dy=0, shadow=True):
    c = Cv(20, 25, 1, 14 - 21 + dy + (21 - len(rows)))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in C:
                c.p[y][x] = C[ch]
    if shadow:
        c.shadow_ell(8, len(rows) - 1.2, 6.4, 2.2)
    return c


def frames():
    """name, canvas"""
    for d in "dus":
        for f in range(3):
            yield f"HERO_{d.upper()}{f}", fig(HEAD[d] + BODY[d] + LEGS[d][f])
    for d in "dus":
        yield f"HERO_W{d.upper()}", fig(HEAD[d] + WORK[d] + LEGS[d][0])
    yield "HERO_CHEER", fig(HEAD["d"][:8] + [".oosoooosdoo.."[:14], HEAD["d"][9]] + CHEER + LEGS["d"][0])
    up = {"d": CHEER, "u": ["osoovvvvVVooso", "ottyvvvvvyVmmo", ".oovyyyyyVoo..", "..ovyvvvyVVo..", "..ovvvvvvVVo..", "..ottttttmmo..", "..oppppppPPo.."],
          "s": ["..ooovyVVooo..", ".osttvyvVttso.", "..oooyyyyooo..", "...ovvyvVVo...", "...ovvvvVVo...", "...ottttmmo...", "....oppPPo...."]}
    for d in "dus":                                       # something held over his head
        for f in range(3):
            yield f"HERO_C{d.upper()}{f}", fig(HEAD[d] + up[d] + LEGS[d][f])
    yield "HERO_HURT", fig(HURT)
    # at the desk, seen from behind, on his chair
    c = fig(HEAD["u"] + BODY["u"][:5])
    c.oy = -3
    G = hx("1d2233 39435f 5f6b87")
    c.rect(3, 13, 8, 6, G[1]); c.rect(3, 13, 8, 1, G[2]); c.rect(2, 14, 1, 4, INK); c.rect(11, 14, 1, 4, INK); c.rect(3, 19, 8, 1, INK)
    c.rect(6, 20, 2, 2, G[0]); c.rect(3, 22, 8, 1, G[0])
    yield "HERO_SIT", c
    # asleep: head on the pillow, the blanket is part of the cot
    c = Cv(16, 14, 3, -4)
    for y, r in enumerate(["...oooooo...", ".oohhhhhhoo.", "ohllhhhhhHHo", "ohhssssshHHo", "osssssssssdo", "ossoosooossd", ".osssssssdo.", "..osddssdo..", "...oooooo..."]):
        for x, ch in enumerate(r):
            if ch in C:
                c.p[y][x] = C[ch]
    yield "HERO_BED", c

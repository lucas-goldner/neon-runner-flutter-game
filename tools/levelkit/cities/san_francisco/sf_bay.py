"""San Francisco: the waterfront, the red bridge and the fog."""
import math
import random

import sf_route as r
from sf_kit import *  # noqa: F401,F403

O = Frame(0, 0, 0, 0)


# ================================================================= the pier
def crab_gate():
    """Pier gate: a neon crab over two lattice masts and a ship's wheel."""
    o, C, W = [], '#C8402A', 9.2
    for s in (-1, 1):
        for dx in (-.6, .6):
            for dz in (-.6, .6):
                o.append(beam((s * W + dx, 0, dz), (s * W + dx * .7, 9.6, dz * .7), .22, C, ORANGE, .8))
        for k in range(4):
            o += [beam((s * W - .6, 2.4 * k, -.6), (s * W + .6, 2.4 * k + 2.4, -.6), .12, C, ORANGE, .8), beam((s * W + .6, 2.4 * k, .6), (s * W - .6, 2.4 * k + 2.4, .6), .12, C, ORANGE, .8)]
        o += [box(s * W, 0, 0, 2.2, .7, 2.2, STONE, WARM, .4), ball(s * W, 10.2, 0, .55, LAMP, LAMP, 2.6, seg=8, rings=5)]
    o += [box(0, 7.3, 0, 17.6, 2.5, .7, '#1C2442', '#3A4A9C', .4), box(0, 7.2, 0, 18.2, .2, .9, MINT, MINT, 1.8), box(0, 9.8, 0, 18.2, .2, .9, MINT, MINT, 1.8)]
    o += text('FOG CITY PIER', 0, 7.75, -.5, 1.5, CREAM, 2.5, gap=.94)
    # the crab
    y, E = 12.6, '#FF5A2C'
    o += [ball(0, y, 0, (3.0, 1.55, .7), '#E0482A', E, .95, seg=16, rings=7), ball(0, y - .15, -.35, (2.2, .9, .5), '#FF8A5A', '#FF8A54', 1.0, seg=12, rings=5)]
    for s in (-1, 1):
        for k, (dx, dy) in enumerate(((3.1, -1.5), (3.6, -.7), (3.7, .2))):
            o += O.poly([(s * 2.3, y - .5 + k * .3, 0), (s * (2.6 + dx * .55), y + .5 + dy * .3 + k * .4, 0), (s * (1.9 + dx), y - 1.3 + dy * .9 + k * .5, 0)], .28, E, E, 1.5)
        o += O.poly([(s * 1.8, y + .8, 0), (s * 3.2, y + 1.9, 0), (s * 2.7, y + 3.2, 0)], .42, E, E, 1.4)
        o += [ball(s * 2.6, y + 3.7, 0, (.75, .95, .4), '#E0482A', E, 1.2, seg=8, rings=5), beam((s * 2.3, y + 4.2, 0), (s * 1.7, y + 5.1, 0), .36, E, E, 1.5), beam((s * 2.9, y + 4.2, 0), (s * 2.9, y + 5.2, 0), .36, E, E, 1.5),
              beam((s * .7, y + 1.3, 0), (s * .8, y + 2.0, 0), .16, E, E, 1.3), ball(s * .8, y + 2.15, 0, .26, WHITE, WHITE, 2.4, seg=6, rings=4)]
    return o


def carousel():
    """Two-deck-high merry-go-round with a striped canopy and lit horses."""
    o, R = [], 8.6
    n = 12
    o += [cyl(0, 0, 0, R + .8, .5, '#7A3A5A', ROSE, .5, seg=24), cyl(0, .5, 0, R + .3, .16, GOLD, GOLD, 1.1, seg=24), cyl(0, .6, 0, 2.3, 5.4, CREAM, LAMP, .75, seg=12)]
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        c, e = (('#E8506A', '#FF6080'), (CREAM, '#FFE8C0'))[i % 2]
        P = lambda q, y, a: (q * math.cos(a), y, q * math.sin(a))
        o.append(loft([[P(R + .9, 5.9, a), P(R * .5, 8.0, a), P(.6, 10.3, a), P(.6, 5.8, a)] for a in (a0, a1)], c, e, .7))
        m = (a0 + a1) / 2
        o += [beam(P(R + .9, 5.8, a0), P(R + .9, 5.8, a1), .8, GOLD if i % 2 else ORANGE, GOLD if i % 2 else ORANGE, 1.1), ball(*P(R + 1.0, 6.4, a0), .22, WHITE, LAMP, 2.6, seg=5, rings=3),
              beam(P(R - .1, .6, a0), P(R - .1, 5.6, a0), .16, GOLD, GOLD, 1.3)]
        for q, da in ((R - 1.7, 0), (R - 4.1, .26)):
            if q < R - 2 and i % 2:
                continue
            x, _, z = P(q, 0, m + da)
            y = 1.9 + .45 * math.sin(i * 2.1)
            f = Frame(x, y, z, -math.degrees(m + da))
            hc = [WHITE, LAV, MINT, ROSE][i % 4]
            o += [f.ball(0, 0, 0, (.34, .4, .85), hc, hc, .8, seg=6, rings=4), f.beam((0, .15, .6), (0, 1.0, 1.1), .32, hc, hc, .85), f.beam((0, .95, .95), (0, .75, 1.55), .24, hc, hc, .85), f.beam((0, .1, -.8), (0, -.5, -1.2), .14, GOLD, GOLD, 1.0),
                  f.beam((0, -1.3, 0), (0, 3.8, 0), .09, GOLD, GOLD, 1.5), f.beam((-.2, -.2, .55), (-.2, -.95, .9), .13, hc, hc, .8), f.beam((.2, -.2, -.55), (.2, -.95, -.9), .13, hc, hc, .8)]
    o += [cyl(0, 10.2, 0, .5, 1.0, GOLD, GOLD, 1.4, seg=8), ball(0, 11.7, 0, .7, WHITE, LAMP, 2.5, seg=8, rings=5)]
    return o


def square_rigger():
    """Three-masted iron ship, sails furled, dressed in bulbs. +z = bow."""
    o = []
    L, B = 39.0, 6.4
    rings = []
    for t, w, k, d in ((-1, .5, .30, 1.5), (-.82, .85, .55, .5), (-.4, 1.0, .72, 0), (.2, 1.0, .72, 0), (.66, .74, .46, .4), (.9, .32, .14, 1.0), (1.02, .05, .03, 1.6)):
        z = t * L
        rings.append([(-B * w, 5.4 + d, z), (-B * w * .98, 3.0 + d * .5, z), (-B * k, -.4, z), (B * k, -.4, z), (B * w * .98, 3.0 + d * .5, z), (B * w, 5.4 + d, z)])
    o.append(loft(rings, '#22243C', '#5A4A8A', .3))
    wl = [[(q[0][0] * 1.015, q[0][1] - 1.2, q[0][2]), (q[0][0] * 1.015, q[0][1] - .2, q[0][2]), (q[5][0] * 1.015, q[5][1] - .2, q[5][2]), (q[5][0] * 1.015, q[5][1] - 1.2, q[5][2])] for q in rings]
    o.append(loft(wl, CREAM, LAMP, .8))
    o += [box(0, 5.4, -24, 7, 2.6, 13, '#E8D8C0', '#FFD0A0', .5), box(0, 5.4, 5, 5, 2.2, 8, '#E8D8C0', '#FFD0A0', .5), box(0, 6.0, -24, 7.1, 1.1, 11, '#FFDCA0', WARM, .9), beam((0, 6.6, 37), (0, 11.5, 55), .7, '#C89060', '#E0A060', .5)]
    tops = []
    for z, h in ((19, 40), (-3, 43), (-24, 36)):
        o += [beam((0, 5, z), (0, h, z - 1.6), .75, '#C89060', '#E0A060', .55)]
        tops.append((0, h, z - 1.6))
        for k, (f, w) in enumerate(((.36, 11), (.52, 9.5), (.67, 7.6), (.81, 5.6))):
            y = h * f
            o += [beam((-w, y, z - .4), (w, y, z - .4), .42, '#C89060', '#E0A060', .5), beam((-w * .9, y + .5, z - .4), (w * .9, y + .5, z - .4), .8, CREAM, '#FFDCB0', .62)]
        for s in (-1, 1):
            o += [beam((s * B, 5.6, z - 3), (0, h * .7, z - 1), .1, CREAM, LAMP, .6), beam((s * B, 5.6, z + 3), (0, h * .7, z - 1), .1, CREAM, LAMP, .6)]
    line = [(0, 11.5, 55), tops[0], tops[1], tops[2], (0, 7.6, -40)]
    for a, b in zip(line, line[1:]):
        P = sag(a, b, 1.0, 6)
        o += [tube(P[::3], .1, CREAM, LAMP, .9, n=3)] + [ball(*q, .34, WHITE, LAMP, 2.6, seg=5, rings=3) for q in P[1:]]
    return o


def ferry_steamer():
    """Walking-beam ferry: white decks, tall black stack, red paddle box."""
    o = [loft([[(-w, 3.0, z), (-w * .8, -.3, z), (w * .8, -.3, z), (w, 3.0, z)] for z, w in ((-36, 2.0), (-30, 7), (30, 7), (36, 2.0))], '#24264A', '#5A5AA0', .3)]
    for y, w, l, h in ((3, 13.6, 64, 4.2), (7.2, 12, 56, 3.6)):
        o += [box(0, y, 0, w, h, l, '#F0E8E4', '#FFD8B8', .42), box(0, y + h, 0, w + 1.4, .4, l + 2, '#D8C8C8', CREAM, .5), rep(box(0, y + h * .34, -l / 2 + 2.4, w + .12, h * .42, 2.2, '#FFDCA0', WARM, 1.0), int(l // 4), 0, 0, 4)]
    o += [box(0, 11.2, 18, 5, 3, 5, '#F0E8E4', '#FFD8B8', .5), box(0, 12.2, 18, 5.1, 1.2, 5.1, '#FFDCA0', WARM, 1.2), box(0, 11.2, -18, 5, 3, 5, '#F0E8E4', '#FFD8B8', .5), cyl(0, 11, -4, 1.5, 12, INK, LAV, .3, seg=12), cyl(0, 21.6, -4, 1.65, .7, ORANGE, ORANGE, 1.4, seg=12)]
    o += [beam((0, 11, 3), (0, 17, 5.5), .5, '#C0C4D8', CREAM, .6), beam((0, 11, 8), (0, 17, 5.5), .5, '#C0C4D8', CREAM, .6), beam((0, 18.5, 0), (0, 15.8, 11), .9, ORANGE, ORANGE, .9)]
    for s in (-1, 1):
        o += [cyl(s * 7.0 - .6, 3.2, 2, 4.6, 1.2, '#C8402A', ORANGE, .6, seg=14, rot=[0, 0, -90])]
    return o


def sea_lion(f, k, rng):
    """A sea lion resting on its flippers, nose in the air."""
    c, e = rng.choice([('#9A6A4C', '#D08A58'), ('#7A5444', '#B87850'), ('#B08058', '#E8A468')])
    up = rng.uniform(.7, 1.0)
    R = lambda y, z, w, h: [(-w, y, z), (-w * .7, y + h, z), (w * .7, y + h, z), (w, y, z)]
    o = [f.loft([R(.0, -1.6, .1, .12), R(0, -.9, .42, .5), R(.05, .0, .58, .85), R(.35, .7, .46, .85 * up), R(1.0 * up, 1.05, .28, .55), R(1.5 * up, 1.45, .16, .3), R(1.62 * up, 1.75, .07, .14)], c, e, .55)]
    for s in (-1, 1):
        o.append(f.beam((s * .4, .35, .5), (s * 1.0, .05, .75), .2, c, e, .5))
    return o


def sea_lion_docks():
    """Floating docks full of sea lions beside the pier."""
    o, rng = [], random.Random(8)
    for t, lat, n in ((5, -33, 5), (19, -20.5, 6), (22, -35, 5), (35, -19.5, 5), (38, -32, 6), (52, -20.5, 5)):
        x, z = r.bridge(t, lat)
        f = Frame(x, .1, z, math.degrees(math.atan2(*r.BU)) + rng.uniform(-6, 6))
        o += [f.box(0, 0, 0, 7.6, .75, 9.0, '#9A7A6A', '#D0906A', .4), f.box(0, .1, 4.55, 7.7, .4, .1, GOLD, GOLD, 1.6), f.box(0, .1, -4.55, 7.7, .4, .1, GOLD, GOLD, 1.6), f.cyl(3.5, .7, 4.2, .12, 3.2, INK, seg=6), f.ball(3.5, 4.1, 4.2, .34, LAMP, LAMP, 2.5, seg=6, rings=4)]
        for i in range(n):
            q = f.p(-2.4 + (i % 3) * 2.3 + rng.uniform(-.3, .3), .75, -2.4 + (i // 3) * 4.4 + rng.uniform(-.5, .5))
            o += sea_lion(Frame(*q, rng.uniform(0, 360)), i, rng)
    return o


def pier_life():
    """Lamps, masts of fishing boats and bulbs along the pier."""
    o, rng = [], random.Random(6)
    k, s = 0, r.S['beach'] + 18
    e1 = r.S['bend'] + 60
    while s < e1:
        y = r.yy(s)
        a, b = r.at(s, -9.4), r.at(s + (7 if k % 2 else -7), 9.4)
        ya = 0 if y < 2 else 0
        for q in (a, b):
            o.append(beam((q[0], ya, q[1]), (q[0], y + 10.4, q[1]), .24, '#7A5A50', '#C08A60', .3))
        P = sag((a[0], y + 10.3, a[1]), (b[0], y + 10.3, b[1]), 1.6, 8)
        o.append(tube([P[0], P[2], P[4], P[6], P[8]], .05, INK, n=3))
        o += [ball(*q, .26, WHITE, [LAMP, MINT, ROSE, LAMP][(i + k) % 4], 2.4, seg=5, rings=3) for i, q in enumerate(P[1:-1])]
        s += 17
        k += 1
    for t, lat, c in ((60, 30, MINT), (110, 34, ROSE), (178, -24, CREAM), (176, 24, ORANGE), (205, -26, LAV), (240, 28, MINT)):
        x, z = r.bridge(t, lat)
        o += boat(Frame(x, 0, z, rng.uniform(0, 360)), c)
    return o


def boat(f, c, s=1.0):
    """Small crab boat with a wheelhouse and a mast light."""
    R = lambda z, w, y: [(-w, y, z), (-w * .7, -.2, z), (w * .7, -.2, z), (w, y, z)]
    return [f.loft([R(-5 * s, 1.5, 1.5), R(-1, 1.9, 1.3), R(3, 1.6, 1.6), R(6 * s, .1, 2.4)], mix(c, '#404060', .35), c, .55), f.box(0, 1.3, 1.4, 2.2, 2.4, 2.6, '#F0E4DC', '#FFD8B8', .5), f.box(0, 2.3, 1.4, 2.3, .9, 2.7, '#FFDCA0', WARM, 1.2),
            f.beam((0, 1.2, -1.2), (0, 7.2, -1.2), .18, '#D8B090', '#E0B080', .5), f.beam((0, 6.4, -1.2), (0, 3.2, -4.6), .12, '#D8B090', '#E0B080', .5), f.ball(0, 7.4, -1.2, .3, WHITE, LAMP, 2.8, seg=6, rings=4)]


# ============================================================ the red bridge
D = r.DECK_Y
TOP = D + 156.0                              # tower tops above the water
DUSK = '#C03A20'                             # the paint where no lamp reaches
CX = 12.2                                    # cables this far from the axis


def tower():
    """Stepped Art Deco tower: two fluted legs that narrow upwards and portal
    struts between them. Origin at the water, track runs along z."""
    o = []
    secs = [(0, D - 6, 9.2, 14.0), (D - 6, D + 34, 8.2, 12.4), (D + 34, D + 72, 7.2, 10.8), (D + 72, D + 108, 6.2, 9.2), (D + 108, D + 138, 5.3, 7.8), (D + 138, TOP, 4.5, 6.6)]
    for s in (-1, 1):
        x = s * CX
        for k, (y0, y1, w, d) in enumerate(secs):
            xx = x + s * (w / 2 - 2.9) if w > 5.8 else x
            g = .72 + .04 * k
            o += [box(xx, y0, 0, w, y1 - y0, d, STEEL, DUSK, g)]
            if k:
                for q in (-.3, 0, .3):       # flutes, lit from below
                    o += [box(xx + q * w, y0, 0, w * .13, y1 - y0 - 1.2, d + .7, '#D8482E', '#FF6A3E', g + .28)]
                for q in (-.28, .28):
                    o += [box(xx, y0, q * d, w + .6, y1 - y0 - 1.2, d * .15, '#D8482E', '#FF6A3E', g + .22)]
                o += [box(xx, y1 - 1.1, 0, w + .9, 1.1, d + .9, '#E05A3A', '#FF8A54', 1.0)]
        o += [box(x, TOP, 0, 5.6, 2.2, 7.6, '#E05A3A', '#FF8A54', 1.1), box(x, TOP + 2.2, 0, 3.4, 2.6, 4.6, STEEL, FLAME, .8), ball(x, TOP + 6.0, 0, 1.0, RED, '#FF3020', 3.0, seg=8, rings=5)]
    # portal struts with stepped chevron panels; lit from the deck
    for k, (y, h, w) in enumerate(((D + 28, 11, 17.4), (D + 65, 10, 18.4), (D + 101, 9, 19.2), (D + 131, 8, 19.8))):
        o += [box(0, y, 0, w, h, 5.2 - k * .5, STEEL, DUSK, .8), box(0, y - .6, 0, w, .7, 6.0 - k * .5, '#E05A3A', '#FF9A60', 1.3), box(0, y + h, 0, w, .7, 6.0 - k * .5, '#E05A3A', '#FF8A54', 1.1)]
        for i in range(5):
            x = (i - 2) * w / 5.4
            o.append(box(x, y + .7 + abs(i - 2) * .9, 0, w * .09, h - 1.4 - abs(i - 2) * .9, 6.0 - k * .5, '#E8623E', '#FF7A48', .95))
        for s in (-1, 1):                    # stepped haunches under the strut
            for j in range(3):
                o.append(box(s * (w / 2 - .8 - j * 1.1), y - .6 - (3 - j) * 1.5, 0, 1.1, (3 - j) * 1.5, 4.2 - k * .4, STEEL, DUSK, .8))
    o += [box(s * CX, D - 12, 0, 12.4, 3, 17, '#A89A98', '#D8806A', .35) for s in (-1, 1)]
    o += [cyl(0, -1, 0, 25, D - 11, '#8A7E8A', '#A86A70', .22, seg=16, stretch=[1, .62])]
    # portal under the deck and the first one over the lanes
    o += [box(0, D + 11.2, 0, 19, 2.6, 4.6, STEEL, DUSK, .9), box(0, D + 10.9, 0, 19, .4, 5.2, '#FFB080', '#FFB070', 1.8)]
    return o


def cable_y(t):
    """Height of the main cable at `t` metres along the bridge line."""
    a, b = r.T1, r.T1 + r.SPAN
    if t < a:                                # back span down to the anchorage
        q, y0 = (a - t) / BACK, deck_y(a - BACK) + 13.6
        return y0 + (TOP + 1 - y0) * (1 - q) ** 1.35
    if t > b:
        q = (t - b) / BACK
        return D + 1.5 + (TOP + 1 - D - 1.5) * max(0, 1 - q) ** 1.25
    q = (t - a) / (b - a) * 2 - 1
    return D + 4.5 + (TOP + 1 - D - 4.5) * q * q


BACK = 268.0


def bridge_steel():
    """Cables, hangers, stiffening trusses, lamps and side spans, written in
    design metres along the bridge line."""
    o = []
    B = r.bridge
    a, b = r.T1, r.T1 + r.SPAN
    P = lambda t, lat, y: (B(t, lat)[0], y, B(t, lat)[1])
    step = 16.0
    ts = [a - BACK + BACK * i / 16 for i in range(17)] + [a + r.SPAN * i / 40 for i in range(1, 41)] + [b + BACK * i / 14 for i in range(1, 15)]
    for s in (-1, 1):
        o.append(tube([P(t, s * CX, cable_y(t)) for t in ts], 1.05, '#D8482E', '#FF6A3E', .85, n=5))
        for t0, t1 in zip(ts, ts[1:]):
            if t1 > a - 60 and int(t1) % 2 == 0 or t1 <= a:
                m = (t0 + t1) / 2
                o.append(ball(*P(m, s * CX, cable_y(m) + .9), .36, WHITE, LAMP, 2.4, seg=5, rings=3))
        for t in ts[1:-1]:
            if min(abs(t - a), abs(t - b)) < 4:
                continue
            y0 = deck_y(t) + .8
            if cable_y(t) - y0 > 1.2:
                o.append(beam(P(t, s * CX, y0), P(t, s * CX, cable_y(t)), .26, '#D8583C', '#FF7A4C', .7))
    # deck: roadway shoulders, orange girders and trusses under both edges
    dts = [44 + (a - BACK - 44) * i / 2 for i in range(2)] + ts
    for i, (t0, t1) in enumerate(zip(dts, dts[1:])):
        ya, yb = deck_y(t0), deck_y(t1)
        far = t0 > b
        for s in (-1, 1):
            q = lambda t, y, l0, l1, h0, h1: [P(t, s * l0, y + h0), P(t, s * l1, y + h0), P(t, s * l1, y + h1), P(t, s * l0, y + h1)]
            o += [loft([q(t0, ya, 7.0, CX + 1.4, -1.1, .12), q(t1, yb, 7.0, CX + 1.4, -1.1, .12)], '#38303F', rough=.6, caps=False),
                  loft([q(t0, ya, CX + 1.35, CX + 1.8, -1.6, .22), q(t1, yb, CX + 1.35, CX + 1.8, -1.6, .22)], STEEL, FLAME, .8, caps=False),
                  beam(P(t0, s * (CX + 1.5), ya + 1.2), P(t1, s * (CX + 1.5), yb + 1.2), .2, STEEL, '#FF6A3E', .95)] + ([beam(P(t0, s * (CX + 1.5), ya), P(t0, s * (CX + 1.5), ya + 1.2), .2, STEEL, FLAME, .8)] if not far else [])
            if t0 < a:                       # truss, only seen from the pier
                if ya > 9:
                    o += [beam(P(t0, s * (CX + 1.5), ya - 7.4), P(t1, s * (CX + 1.5), yb - 7.4), .8, STEEL, FLAME, .6), beam(P(t0, s * (CX + 1.5), ya - 7.4), P(t1, s * (CX + 1.5), yb - 1.2), .34, STEEL, FLAME, .5)]
            elif t0 < b:
                o.append(beam(P(t0, s * (CX + 1.5), ya - 5), P(t1, s * (CX + 1.5), yb - 5), 1.0, STEEL, FLAME, .6))
        if far:
            o.append(loft([[P(t0, -7, ya - 1), P(t0, 7, ya - 1), P(t0, 7, ya), P(t0, -7, ya)], [P(t1, -7, yb - 1), P(t1, 7, yb - 1), P(t1, 7, yb), P(t1, -7, yb)]], '#2C3048', '#5A4A72', .3))
    # the roadway goes on beyond the finish
    f0, f1 = r.FIN_T + 9, b
    o.append(loft([[P(t, -7, D - .7), P(t, 7, D - .7), P(t, 7, D), P(t, -7, D)] for t in (f0, f1)], '#2C3342', rough=.5))
    for i in range(12):
        t = f0 + 8 + (f1 - f0 - 12) * i / 12
        o += [beam(P(t, l, D + .06), P(t + 9, l, D + .06), .2, GOLD, GOLD, 1.2) for l in (-1.8, 1.8)]
    # lamps of the walkway: art-deco posts leaning over the lanes
    n = int((b - 30) / 34)
    for i in range(n):
        t = 34 + i * 34
        if abs(t - a) < 9 or abs(t - r.FIN_T) < 14:
            continue
        y = deck_y(t)
        for s in (-1, 1):
            o += O.poly([P(t, s * 10.2, y), P(t, s * 10.2, y + 7.4), P(t, s * 8.6, y + 8.6)], .3, STEEL, '#FF7A4C', .8) + [box(*P(t, s * 8.4, y + 8.0), 1.0, .5, 1.0, '#FFE0A8', LAMP, 2.4, yaw=round(-math.degrees(r.BH), 1))]
    # approach piers and the anchorage with its deco pylons
    for t in (62, 92, 122, 152, 182, 212, 242, 272, 302):
        y = deck_y(t)
        if y < 3:
            continue
        for s in (-1, 1):
            o += [beam(P(t, s * 11, -.5), P(t, s * 11, y - (7.4 if y > 9 else 1.2)), 2.1, STEEL, FLAME, .45)]
        if y > 12:
            o += [beam(P(t, -11, 1), P(t, 11, y - 7.6), .6, STEEL, FLAME, .5), beam(P(t, 11, 1), P(t, -11, y - 7.6), .6, STEEL, FLAME, .5), beam(P(t, -11, y - 7.6), P(t, 11, y - 7.6), 1.0, STEEL, FLAME, .5)]
    t = a - BACK
    f = Frame(*(lambda q: (q[0], 0, q[1]))(B(t)), round(180 - math.degrees(r.BH), 2))
    y = deck_y(t)
    for s in (-1, 1):
        o += [f.box(s * (CX + .8), 0, 0, 7.4, y + 9, 12, '#C8BCB4', '#E8906A', .4), f.box(s * (CX + .8), y + 9, 0, 6.2, 3.0, 9.6, '#C8BCB4', '#E8906A', .5), f.box(s * (CX + .8), y + 12, 0, 4.8, 2.2, 7.2, '#C8BCB4', '#FFB080', .7),
              f.box(s * (CX + .8), y + 2.2, -6.1, 2.6, 7.0, .3, ORANGE, ORANGE, 1.3), f.box(s * (CX + .8), y + 14.2, 0, 2.2, 1.0, 3.0, LAMP, LAMP, 2.0)]
    return o


def deck_y(t):
    """Height of the roadway along the bridge line."""
    if t >= r.FIN_T:
        return D
    return r.yy(r.S['bend'] + t)


def view_deck():
    """Finish: a ring of steel under the deck and two coin telescopes."""
    o = []
    x, z = r.bridge(r.FIN_T)
    f = Frame(x, D, z, round(180 - math.degrees(r.BH), 2))
    o.append(dict(shape='torus', color=STEEL, emissive=FLAME, glow=.8, pos=R3(f.p(0, -1.3, 0)), r=12.2, tube=.9, axis='y', seg=28, sides=5))
    for s in (-1, 1):
        o += [f.beam((s * 10.6, 0, 5.2), (s * 10.6, 1.4, 5.2), .3, '#8A90A8', LAV, .6), f.beam((s * 10.6, 1.6, 4.4), (s * 10.6, 1.85, 6.0), .5, MINT, MINT, .9), f.ball(s * 10.6, 1.75, 4.9, .4, MINT, MINT, 1.0, seg=8, rings=5)]
    return o


# ================================================== island, headlands and fog
def lighthouse_island():
    """The old prison island: cliffs, the long cell house, the lighthouse and
    its beam. +z = towards the city."""
    o, rng = [], random.Random(3)
    ring = lambda k, y, j: [((118 + 16 * math.sin(3 * a + 1)) * k * math.cos(a) + j * rng.uniform(-3, 3), y, (52 + 7 * math.cos(2 * a)) * k * math.sin(a) + j * rng.uniform(-3, 3)) for a in (2 * math.pi * i / 18 for i in range(18))]
    o += [loft([ring(1.0, -1, 0), ring(.95, 9, 1), ring(.82, 18, 1), ring(.72, 25, 0)], '#5A5068', '#8A5A78', .26), loft([ring(.80, 18, 0), ring(.6, 27, 0)], '#2E5A52', '#3A8A74', .16)]
    C, E = '#D8CEC8', '#FFB890'
    o += [box(-4, 25, 0, 92, 15, 26, C, E, .42), box(-4, 40, 0, 95, 1.2, 28, C, E, .85), box(-4, 41, 0, 60, 3.4, 12, C, E, .5)]
    for y in (28.5, 32.6, 36.4):
        o += [rep(box(-47, y, 13.05, 2.0, 2.2, .3, '#FFD08A', WARM, 1.2), 22, 4.1, 0, 0)]
    for x, w, h, d in ((-72, 18, 12, 14), (62, 15, 9, 13), (80, 20, 14, 12), (-94, 14, 8, 10)):
        o += [box(x, 17, 14, w, h, d, C, E, .38), box(x, 19.5, 21.05, w * .7, 1.8, .3, '#FFD08A', WARM, 1.1), box(x, 24, 21.05, w * .7, 1.8, .3, '#FFD08A', WARM, .9)]
    # water tower
    for a in range(4):
        q = math.pi / 4 + a * math.pi / 2
        o.append(beam((-62 + 5 * math.cos(q), 25, -8 + 5 * math.sin(q)), (-62 + 3.6 * math.cos(q), 46, -8 + 3.6 * math.sin(q)), .9, '#B06A58', '#E07A5A', .5))
    o += [cyl(-62, 46, -8, 5.6, 8, '#B06A58', '#E07A5A', .6, seg=12), cyl(-62, 54, -8, 5.8, 3, '#B06A58', '#E07A5A', .7, top=.3, seg=12)]
    # lighthouse
    x, z = 56, 4
    o += [cyl(x, 25, z, 4.4, 34, '#F0E8E4', '#FFDCC0', .7, top=3.0, seg=10), cyl(x, 59, z, 4.6, 1.2, WHITE, LAMP, 1.6, seg=10), cyl(x, 60, z, 2.7, 5.4, '#FFF2D0', '#FFF2D0', 3.0, seg=10), cyl(x, 65.4, z, 3.4, 3.2, '#C8402A', ORANGE, 1.0, top=.3, seg=10)]
    return o


def beam_of_light(at, yaw, length, r1, a=.10, col='#FFF0C8'):
    """One arm of the lighthouse beam: nested cones, brightest at the lamp."""
    f, o = Frame(*at, yaw), []
    for k, g in ((1.0, 1.0), (.55, 1.4)):
        n = 10
        rg = lambda z, q: [(q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n), z) for i in range(n)]
        o.append(f.loft([rg(2, 1.2 * k), rg(length, r1 * k)], col, col, g, alpha=a, caps=False))
    return o


def headlands():
    """Dark ridges on the far shore where the bridge lands, with a few lights."""
    o, rng = [], random.Random(9)
    end = r.T1 + r.SPAN + BACK
    for t, lat, rx, rz, h in ((end + 190, -190, 330, 190, 190), (end + 150, 110, 260, 170, 120), (end + 260, 420, 300, 160, 150), (end + 90, -520, 300, 170, 140)):
        x, z = r.bridge(t, lat)
        rg = [[(x + rx * math.cos(a) * k * (1 + .12 * math.sin(3 * a + lat)), y * h, z + rz * math.sin(a) * k * (1 + .12 * math.cos(2 * a))) for a in (2 * math.pi * i / 14 for i in range(14))] for k, y in ((1, 0), (.8, .34), (.52, .72), (.24, .95), (.05, 1.0))]
        o.append(loft(rg, '#2E2850', '#4A3A74', .32))
    return o


def fog():
    """A sea of fog under the bridge and a tongue of it behind Russian Hill:
    flat, nested, see-through shells that never reach the lanes."""
    o, rng = [], random.Random(21)
    A, B, C = ('#D8B0C4', '#FFB4A8'), ('#B49CD8', '#B094E0'), ('#E8C8C8', '#FFC8A8')
    yaw = round(180 - math.degrees(r.BH), 1)

    def puff(x, y, z, rx, ry, rz, tone, n=2, a=.42, seg=10, rings=3, g=.36):
        for k in range(n):
            q = 1 - .16 * k
            o.append(ball(x, y, z, (rx * q, ry * (1 - .1 * k), rz * q), *tone, g, seg=seg, rings=rings, half=True, smooth=True, alpha=a, rot=[0, yaw, 0]))
    x, z = r.bridge(900)                     # the sheet that hides the water
    puff(x, 0, z, 560, 13, 590, A, 2, .58, 28, 3, .34)
    for i in range(34):                      # billows riding on it
        t = 380 + 1020 * ((i * .618) % 1)
        lat = (-1 if i % 2 else 1) * rng.choice((95, 150, 215, 290, 380, 470))
        x, z = r.bridge(t + rng.uniform(-30, 30), lat)
        w = rng.uniform(42, 60) if abs(lat) < 120 else rng.uniform(60, 125)
        far = abs(lat) > 250 and (lat < 0 or t < 620)
        puff(x, 0, z, w * (1.35 if far else 1), rng.uniform(34, 56) if far else rng.uniform(19, 26), rng.uniform(80, 150), (A, C, B, C)[i % 4], g=.46)
    for x, z, rx, ry, rz in ((-1640, -1330, 150, 34, 120), (-1760, -1120, 220, 50, 160), (-1720, -1600, 200, 38, 130), (-1900, -1800, 260, 44, 180), (-2000, -1300, 260, 66, 260)):
        puff(x, 0, z, rx, ry, rz, A if x > -1800 else C, 2, .36, 12)
    return o

"""Mexico City: things that move or lie in the lanes. Front of a vehicle = +z."""
import math

from mx_kit import *  # noqa: F401,F403

GLASS, HEAD, TAIL, TYRE = '#141A30', '#FFF2C8', '#FF2A2A', '#0E0C16'


def wheels(x, zs, r=.34, hub='#C8D0DC', w=.24):
    o = []
    for z in zs:
        for e in (-1, 1):
            o += [cyl(e * x + w / 2, r, z, r, w, TYRE, '#2A2438', .5, seg=10, rot=[0, 0, 90]), cyl(e * (x + w / 2 + .02) + (.04 if e > 0 else 0), r, z, r * .55, .04, hub, hub, .9, seg=8, rot=[0, 0, 90])]
    return o


def lamps(w, y, zf, zr, r=.15):
    o = []
    for e in (-1, 1):
        o += [cyl(e * w, y, zf - .02, r, .08, HEAD, HEAD, 3.0, seg=8, rot=[90, 0, 0]), box(e * w, y - r, zr - .04, r * 1.5, r * 2, .08, TAIL, TAIL, 2.6)]
    return o


def loft_x(rows, col, em, g):
    """Skin over cross sections (z, half width bottom, half width top, y0, y1)."""
    ring = lambda z, a, b, y0, y1: [[a, y0, z], [a * 1.02, y0 + (y1 - y0) * .5, z], [b, y1, z], [-b, y1, z], [-a * 1.02, y0 + (y1 - y0) * .5, z], [-a, y0, z]]
    return _loft([ring(*r) for r in rows], col, em, g)


def _loft(rings, col, em, g):
    return dict(shape='loft', color=col, emissive=em, glow=g, rings=[[R3(v) for v in r] for r in rings], caps=True)


def taxi():
    """Pink and white cab with a marigold on the bonnet."""
    P, E = '#FF3D9A', MAGENTA
    o = [loft_x([(-2.2, .82, .78, .42, .95), (-1.9, .9, .86, .3, 1.0), (1.7, .9, .86, .3, .92), (2.2, .8, .74, .4, .8)], WHITE, '#FFE8F2', .62), box(0, .66, 0, 1.86, .3, 4.1, P, E, .95),
         loft_x([(-1.75, .8, .66, .95, 1.1), (-1.15, .82, .66, .95, 1.5), (.45, .82, .66, .92, 1.5), (1.15, .8, .7, .9, .98)], GLASS, '#5A7ACF', .5), box(0, 1.47, -.35, 1.36, .08, 1.7, P, E, 1.0)]
    o += [box(0, 1.55, -.3, .95, .3, .34, '#FFF0C8', GOLD, 2.4), box(0, 1.62, -.11, .7, .12, .03, INK), box(0, .42, 2.2, 1.5, .12, .1, '#C8D0DC', WHITE, .8), box(0, .42, -2.2, 1.5, .12, .1, '#C8D0DC', WHITE, .8)]
    for e in (-1, 1):
        o += [box(e * .68, 1.0, -.35, .08, .5, .09, P, E, .9), *[box(e * .925, .98, -1.5 + .5 * k, .02, .12, .25, INK if k % 2 else WHITE, WHITE, .8 if not k % 2 else .1) for k in range(6)], box(e * 1.0, 1.0, .75, .16, .14, .1, P, E, .9)]
    o += [flower(-.2 + .4 * k, .98, 1.55, .2, (MARI, MAGENTA)[k], 1.4, 6) for k in (0, 1)]
    return o + wheels(.8, (-1.35, 1.4)) + lamps(.62, .72, 2.2, -2.2)


def bocho():
    """Old round two-tone town car, a free design: two domes and four fat
    wings, white over turquoise."""
    A, E = '#14B8AA', TURQ
    o = [ball(0, .74, -.05, (.78, .56, 1.98), A, E, .66, seg=14, rings=8, smooth=True), ball(0, 1.05, -.32, (.72, .62, 1.16), WHITE, '#FFF0DC', .75, seg=14, rings=8, smooth=True), box(0, 1.02, .5, 1.06, .34, .3, GLASS, '#7A8ADF', .6, rot=[-34, 0, 0]),
         box(0, 1.1, -1.18, .8, .26, .2, GLASS, '#7A8ADF', .6, rot=[38, 0, 0]), box(0, .36, 0, 1.7, .14, 2.6, '#D8E0E8', WHITE, .7)]
    for e in (-1, 1):
        o += [ball(e * .68, .52, z, (.3, .42, .62), A, E, .8, seg=9, rings=5, smooth=True) for z in (-1.25, 1.3)]
        o += [box(e * .7, 1.04, -.62, .06, .36, .52, GLASS, '#7A8ADF', .6), box(e * .71, 1.04, .02, .06, .36, .5, GLASS, '#7A8ADF', .6), box(e * .82, .72, -.1, .04, .07, 2.0, GOLD, GOLD, 1.5), ball(e * .56, .8, 1.8, .19, HEAD, HEAD, 3.0, seg=8, rings=5), ball(e * .62, .74, -1.82, .15, TAIL, TAIL, 2.6, seg=7, rings=4)]
    o += [box(0, .4, 2.0, 1.6, .14, .12, '#D8E0E8', WHITE, 1.0), box(0, .4, -2.0, 1.6, .14, .12, '#D8E0E8', WHITE, 1.0), box(0, 1.66, -.3, .9, .08, 1.0, '#8A5A3A', MARI, .5)]
    o += [flower(-.3 + .3 * (k % 3), 1.8, -.62 + .32 * (k // 3), .22, (MARI, MAGENTA, GOLD)[k % 3], 1.35, 5) for k in range(6)]
    return o + wheels(.66, (-1.25, 1.3), .32, WHITE)


def pickup():
    """Farm truck heaped with marigolds."""
    B, E = '#2A4AC8', BLUE
    o = [box(0, .5, 1.55, 1.8, .62, 1.7, B, E, .62, top=.94), box(0, .5, .1, 1.86, 1.0, 1.5, B, E, .6), box(0, 1.5, .02, 1.6, .56, 1.3, B, E, .6, top=.84), box(0, 1.52, .72, 1.4, .46, .1, GLASS, '#8AA0E8', .6, rot=[-16, 0, 0]), box(0, .34, -.1, 1.7, .22, 4.9, '#2A2438', E, .3),
         box(0, .55, -1.65, 1.9, .14, 2.1, OCHRE, WARM, .5), box(0, .55, 2.42, 1.5, .5, .06, '#D8E0E8', WHITE, .9), *[box(-.6 + .3 * k, .58, 2.46, .1, .42, .04, INK) for k in range(5)]]
    for e in (-1, 1):
        o += [rep(box(e * .95, .7 + .3 * k, -1.65, .08, .18, 2.1, '#C87A3A', WARM, .7), 1) for k in range(3)] + [rep(box(e * .96, .6, -2.6, .1, 1.1, .1, '#C87A3A', WARM, .8), 3, 0, 0, .95), box(e * .84, 1.54, .1, .04, .42, .7, GLASS, '#8AA0E8', .6)]
    o += [box(0, .7, -2.68, 1.9, .8, .08, '#C87A3A', WARM, .7), ball(0, 1.35, -1.6, (.9, .75, 1.05), MARI, '#FF7A0A', 1.05, seg=10, rings=5)]
    for i in range(12):
        a = i * 2.4
        r = .28 + .62 * (i / 12)
        o.append(flower(r * math.cos(a) * .95, 2.12 - .75 * (i / 12) ** 1.6, -1.6 + r * math.sin(a) * 1.05, .3, (MARI, GOLD, MARI, MAGENTA)[i % 4], 1.35, 5))
    return o + wheels(.82, (-1.75, 1.6), .38, WHITE) + lamps(.7, .84, 2.44, -2.72, .16)


def pesero():
    """Little green and white city bus with a destination board."""
    G, E = '#2A9A78', '#1FB890'
    o = [box(0, .45, 0, 2.2, 1.0, 6.6, G, E, .6), box(0, 1.45, -.05, 2.16, 1.0, 6.4, GLASS, '#FFD8A0', .75), box(0, 2.45, -.05, 2.2, .42, 6.5, WHITE, '#F0FFF4', .75, top=.94), box(0, .4, 3.35, 2.1, .3, .16, '#D8E0E8', WHITE, .9), box(0, 1.5, 3.17, 1.96, .85, .08, GLASS, '#9AB4E8', .7),
         box(0, 2.42, 3.2, 1.7, .36, .1, INK, MARI, 1.2), box(0, 1.36, 0, 2.24, .12, 6.64, LIME, LIME, 1.5), box(0, .4, -3.35, 2.1, .3, .12, '#D8E0E8', WHITE, .9)]
    for e in (-1, 1):
        o += [rep(box(e * 1.09, 1.45, -2.9, .04, 1.0, .16, WHITE, '#F0FFF4', .8), 6, 0, 0, 1.12), beam((e * 1.12, 2.86, -3.1), (e * 1.12, 2.86, 3.1), .16, MARI, '#FF7A0A', 1.4)]
    o += move(text('CENTRO', 0, 2.47, 3.28, .27, MARI, 2.4), 0)
    o += [ribbon([((-1.0 + .4 * k + .02, 2.4, 3.3), (-1.0 + .4 * k + .02, 2.08, 3.3)), ((-1.0 + .4 * (k + 1) - .02, 2.4, 3.3), (-1.0 + .4 * (k + 1) - .02, 2.08, 3.3))], FEAST[k], FEAST[k], 1.1) for k in range(5)]
    return o + wheels(.95, (-2.1, 2.2), .42, WHITE) + lamps(.82, .86, 3.32, -3.32, .18)


def camote():
    """Sweet-potato cart: a small steam boiler on wheels with a whistle."""
    o = [cyl(0, .95, -.95, .52, 1.9, '#B8683A', '#FF8A3C', .75, seg=12, rot=[90, 0, 0]), torus(0, .95, -.5, .54, .07, GOLD, GOLD, 1.5, seg=12, sides=3), torus(0, .95, .5, .54, .07, GOLD, GOLD, 1.5, seg=12, sides=3), cyl(0, .95, .93, .34, .08, '#FF6A1A', FLAME, 2.6, seg=10, rot=[90, 0, 0]),
         cyl(0, 1.4, .55, .13, 1.5, '#5A4A5A', '#C88A6A', .7, seg=8), lathe(0, 2.9, .55, [[.13, 0], [.3, .22], [.26, .3]], GOLD, GOLD, 1.4, seg=8), box(0, .35, 0, 1.1, .16, 2.2, '#7A2A3C', MAGENTA, .7), box(0, 1.35, -.6, 1.2, .1, .9, OCHRE, WARM, 1.0)]
    o += [ball(-.3 + .3 * k, 1.52, -.6, (.12, .1, .3), '#C84A6A', ROSE, 1.1, seg=6, rings=4) for k in range(3)]
    for i, (dx, r) in enumerate(((.05, .24), (.2, .34), (.45, .46))):       # steam
        o.append(ball(dx, 3.45 + .5 * i, .5 - .25 * i, r, '#C8A8E0', '#C88AD8', .7, seg=7, rings=4, smooth=True))
    for e in (-1, 1):
        o += [beam((e * .55, .45, -1.0), (e * .55, 1.0, -1.75), .09, '#D8E0E8', WHITE, .8), beam((e * .62, 1.4, -1.05), (e * .62, 2.5, -1.05), .06, LIME, LIME, 1.3), beam((e * .62, 1.4, .1), (e * .62, 2.5, .1), .06, LIME, LIME, 1.3)]
    o += [ribbon([((x, y, -1.15), (x, y, .2)) for x, y in ((-.8, 2.45), (-.4, 2.7), (0, 2.45))], MAGENTA, MAGENTA, 1.0), ribbon([((x, y, -1.15), (x, y, .2)) for x, y in ((0, 2.45), (.4, 2.7), (.8, 2.45))], TURQ, TURQ, 1.0)]
    return o + wheels(.55, (-.7, .7), .36, MARI, .12) + lamps(.42, .62, 1.12, -1.12, .1)


def metro(L=14.0, H=3.2):
    """Orange underground car with a flat roof."""
    O, E = '#F26A1B', '#FF6A12'
    o = [box(0, .55, 0, 2.7, 1.0, L, O, E, .62), box(0, 1.55, 0, 2.66, 1.05, L - .1, GLASS, '#FFD9A0', .8), box(0, 2.6, 0, 2.7, .5, L, O, E, .66), box(0, H - .14, 0, 2.7, .14, L, '#5A2A4A', '#8A3A6A', .35), box(0, .3, 0, 2.3, .3, L - .6, '#15121E')]
    for e in (-1, 1):
        o += [box(e * 1.36, H - .2, 0, .08, .14, L, GOLD, GOLD, 1.9), box(e * 1.36, 1.38, 0, .05, .12, L, WHITE, WHITE, 1.1), rep(box(e * 1.345, 1.55, -L / 2 + .6, .06, 1.05, .5, O, E, .66), 6, 0, 0, (L - 1.2) / 5)]
        for z in (-3.9, 0, 3.9):
            o += [box(e * 1.37, .6, z, .05, 1.95, 1.5, '#FF9A4A', '#FF8A3A', .85), box(e * 1.385, 1.5, z, .05, .85, 1.1, WARM, WARM, 1.3)]
        o += [box(e * .8, .1, z, .3, .5, 1.6, '#0E0C16') for z in (-4.8, 4.8)]
        o += [flower(e * 1.4, H - .34, -L / 2 + 1.0 + 2.0 * k, .22, (MARI, MAGENTA)[k % 2], 1.4, 5) for k in range(7)]
        s = e
        z = s * (L / 2 + .02)
        o += [box(0, 1.5, z, 2.3, 1.1, .08, GLASS, '#8AA0E8', .7), box(-.42, 1.5, z + s * .02, .12, 1.1, .08, O, E, .8), box(.42, 1.5, z + s * .02, .12, 1.1, .08, O, E, .8), box(0, 2.66, z, 1.5, .36, .1, INK, MARI, 1.4), *[box(k * .95, .85, z + s * .02, .36, .3, .08, HEAD if s > 0 else TAIL, HEAD if s > 0 else TAIL, 3.0) for k in (-1, 1)]]
        o += [ribbon([((-1.2 + .4 * k + .02, 2.62, z + s * .07), (-1.2 + .4 * k + .02, 2.3 if k % 2 else 2.2, z + s * .07)), ((-1.2 + .4 * (k + 1) - .02, 2.62, z + s * .07), (-1.2 + .4 * (k + 1) - .02, 2.3 if k % 2 else 2.2, z + s * .07))], FEAST[k], FEAST[k], 1.2) for k in range(6)]
    return o


def fiesta_ball(R=1.18):
    """Papier-mache ball painted in folk patterns; rolls round the x axis."""
    o = [ball(0, 0, 0, R * .95, MAGENTA, '#FF1E88', .8, seg=16, rings=10, smooth=True)]
    for x, r, c in ((0, R * .97, GOLD), (.42, R * .885, TURQ), (-.42, R * .885, TURQ), (.82, R * .62, LIME), (-.82, R * .62, LIME)):
        o.append(torus(x, 0, 0, r, .075, c, c, 1.6, axis='x', seg=18, sides=3))
    for i in range(6):                  # big flowers round the equator
        a = math.pi * 2 * i / 6
        n = (math.cos(a), math.sin(a))
        c = (MARI, TURQ, LIME)[i % 3]
        o.append(ball(0, n[0] * R * .98, n[1] * R * .98, .17, WHITE, WHITE, 2.0, seg=6, rings=4))
        for k in range(5):
            b = 2 * math.pi * k / 5
            u, v = .25 * math.cos(b), .25 * math.sin(b)
            o.append(ball(u, n[0] * R * .95 - n[1] * v, n[1] * R * .95 + n[0] * v, .14, c, c, 1.6, seg=5, rings=3))
    for e in (-1, 1):
        o += [ball(e * R * .95, 0, 0, .2, GOLD, GOLD, 1.9, seg=7, rings=4)]
        o += [ball(e * .64, R * .73 * math.cos(a), R * .73 * math.sin(a), .1, WHITE, WHITE, 1.8, seg=5, rings=3) for a in (2 * math.pi * (k + .5) / 8 for k in range(8))]
    return o


def pinata(R=1.42):
    """Seven-pointed star with paper tassels, faces +-z."""
    cols = [MAGENTA, TURQ, MARI, VIOLET, LIME, ROSE, GOLD]
    o = [ball(0, 0, 0, .74, MAGENTA, MAGENTA, .95, seg=12, rings=7), torus(0, 0, 0, .74, .1, GOLD, GOLD, 1.9, seg=14, sides=3), cyl(0, .6, 0, .07, .8, GOLD, GOLD, 1.6, seg=5)]
    for i in range(7):
        a = 360 * i / 7 + 90 + 180 / 7
        t = math.radians(a)
        c = cols[i]
        d = (math.cos(t), math.sin(t))
        base = (d[0] * .5, d[1] * .5, 0)
        o += [cyl(*base, .42, .3, c, c, 1.1, top=.3, seg=7, rot=[0, 0, a - 90]), cyl(d[0] * .8, d[1] * .8, 0, .3, .28, WHITE, c, 1.0, top=.18, seg=7, rot=[0, 0, a - 90]), cyl(d[0] * 1.08, d[1] * 1.08, 0, .18, .34, c, c, 1.3, top=.02, seg=7, rot=[0, 0, a - 90])]
        p = (d[0] * R, d[1] * R)
        for k in (-1, 0, 1):
            f = cols[(i + k + 7) % 7]
            q = (p[0] + d[0] * .18 + k * .1, max(p[1] - .3, -1.72))
            o.append(ribbon([((p[0] - .03, p[1], .02 * k), (p[0] + .03, p[1], .02 * k)), ((q[0] - .05, q[1], .06 * k), (q[0] + .05, q[1], .06 * k))], f, f, 1.6))
    for s in (-1, 1):
        o += [ball(0, 0, s * .66, .24, GOLD, GOLD, 2.0, seg=7, rings=4), *[ball(.42 * math.cos(a), .42 * math.sin(a), s * .58, .11, WHITE, WHITE, 1.8, seg=5, rings=3) for a in (2 * math.pi * k / 7 for k in range(7))]]
    return o


def crates():
    """Two flower crates full of marigolds with candles between them."""
    o = []
    for x in (-.72, .72):
        o += [box(x, 0, 0, 1.36, .5, .92, '#7A3A2A', '#C8582A', .55), *[box(x, .06 + .23 * k, .47, 1.4, .13, .05, '#E8A050', WARM, .9) for k in range(2)], *[box(x + e * .62, 0, .47, .12, .54, .07, '#E8A050', WARM, .9) for e in (-1, 1)]]
        o += [flower(x - .46 + .46 * (k % 3), .58, .24 - .46 * (k // 3), .27, (MARI, '#FF7A0A', GOLD)[(k + (x > 0)) % 3], 1.25, 6) for k in range(6)]
    o += [box(0, .5, .44, 2.82, .1, .1, MAGENTA, MAGENTA, 2.0), box(0, .0, .5, 2.8, .07, .06, TURQ, TURQ, 1.7)]
    o += [q for x, h in ((-1.12, .3), (-.36, .36), (.36, .3), (1.12, .36)) for q in (cyl(x, .62, 0, .11, h, WHITE, WARM, 1.2, seg=6), lathe(x, .62 + h, 0, [[.03, 0], [.08, .06], [.01, .2]], FLAME, FLAME, 2.8, seg=5))]
    return o

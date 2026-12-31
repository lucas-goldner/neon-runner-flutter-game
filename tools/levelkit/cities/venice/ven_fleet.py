"""Boats that glide along the walkway, the water bus, and the hazards."""
import math

from ven_kit import (AMBER, AQUA, COBALT, CORAL, CREAM, DARK, GOLD, LAMP, LIT, OAK, RED, RUBY, TEAL, VIOLET, WHITE as MILK, ball, beam, box, cyl,
                     lathe, line, loft, r3, row, torus)

FOAM = '#7FF5EA'


def hull(secs, color, e=None, g=None, flare=.72):
    """Boat skin over sections (z, half width, keel, gunwale)."""
    return loft([[(-w, t, z), (-w * flare, k, z), (w * flare, k, z), (w, t, z)] for z, w, k, t in secs], color, e, g)


def gunwale(secs, t, color, e, g):
    return [b for sg in (-1, 1) for b in line([(sg * w, h + t * .3, z) for z, w, k, h in secs], t, color, e, g)]


def wake(w, l):
    """Light on the water round the hull."""
    return [box(sg * w / 2, .02, -.2, .12, .07, l, FOAM, AQUA, 1.5) for sg in (-1, 1)] + [box(0, .02, -l / 2, w, .07, .2, FOAM, AQUA, 1.3)]


def gondola():
    s = [(-4.75, .1, 1.0, 1.5), (-3.6, .48, .3, .98), (-1.6, .78, .04, .72), (1.4, .78, .04, .7), (3.4, .46, .3, .95), (4.5, .1, .95, 1.42)]
    P = [hull(s, '#191D28', '#25304A', .5)] + gunwale(s, .08, GOLD, GOLD, 1.5) + wake(1.5, 6.6)
    # the iron: a blade with six teeth and a curved head
    P += [loft([[(x, .95, 4.3), (x, 1.9, 4.72), (x, 2.3, 4.6), (x, 2.28, 4.95), (x, 1.8, 5.0), (x, .9, 4.62)] for x in (-.05, .05)], '#D5E2F4', '#CFE2FF', 1.3)]
    P += [row(box(0, 1.12, 4.85, .06, .09, .42, '#D5E2F4', '#CFE2FF', 1.3), 5, (0, .16, .03))]
    P += [box(0, .72, -.75, 1.05, .34, 1.7, RUBY, RUBY, .8), box(0, 1.05, -1.55, 1.05, .75, .2, RUBY, RUBY, .95), box(0, 1.8, -1.55, 1.1, .1, .24, GOLD, GOLD, 1.4)]
    P += [box(0, .7, 1.0, .9, .16, .8, OAK, OAK, .5), box(.62, .7, -2.6, .12, .7, .16, OAK, OAK, .8), beam((.75, 1.25, -2.9), (1.0, .25, 1.4), .07, OAK, '#E0A468', 1.0)]
    P += [lathe(0, 1.0, 3.0, [[.05, 0], [.2, .1], [.22, .45], [.05, .62]], LAMP, LAMP, 2.6, seg=6), lathe(0, 1.35, -4.2, [[.05, 0], [.18, .1], [.18, .4], [.04, .55]], AMBER, AMBER, 2.4, seg=6)]
    return P


def taxi():
    s = [(-4.1, .92, .06, 1.02), (-2.6, 1.08, .02, 1.02), (1.0, 1.08, .02, 1.12), (2.8, .8, .16, 1.28), (4.1, .1, .62, 1.42)]
    P = [hull(s, '#8E4B22', '#A2571F', .55, .8)] + gunwale(s, .1, MILK, MILK, 1.0) + wake(2.0, 7.2)
    P += [box(0, 1.0, 2.4, 1.3, .1, 2.0, '#B9702F', '#C67A33', .6), box(0, .95, -.9, 1.75, .16, 3.4, MILK, MILK, .6)]
    P += [box(0, 1.1, -.9, 1.7, .72, 3.3, '#3A2418', LIT, 1.25, top=.94), box(0, 1.8, -.9, 1.75, .12, 3.4, MILK, MILK, .8)]
    P += [row(box(0, 1.1, -2.45, 1.78, .74, .1, '#8E4B22', '#A2571F', .7), 4, (0, 0, 1.03))]
    P += [box(0, 1.1, 1.1, 1.5, .55, .08, '#BFE9FF', '#A8E4FF', .9, rot=[-24, 0, 0]), box(0, .95, -3.35, 1.5, .3, .9, CREAM, CREAM, .6)]
    P += [box(0, 1.92, -.9, .5, .16, .9, GOLD, GOLD, 1.6), box(.72, 1.3, 3.0, .12, .12, .12, RUBY, RUBY, 2.6), box(-.72, 1.3, 3.0, .12, .12, .12, '#4DFF9E', '#4DFF9E', 2.6)]
    P += [box(sg * .6, .72, -4.12, .4, .16, .08, RUBY, RUBY, 2.4) for sg in (-1, 1)] + [beam((0, 1.0, -4.0), (0, 2.1, -4.25), .05, MILK, MILK, .8), box(0, 1.65, -4.25, .06, .42, .6, RED, RUBY, .9)]
    return P


def barge():
    """A delivery barge, a 'topo' full of crates."""
    s = [(-4.3, 1.0, .06, .95), (-2.0, 1.2, .02, .85), (1.8, 1.2, .02, .9), (3.4, .9, .16, 1.15), (4.4, .3, .5, 1.45)]
    P = [hull(s, '#1E5C6E', '#23798C', .6, .84)] + gunwale(s, .12, AMBER, AMBER, 1.0) + wake(2.2, 7.4)
    P += [box(0, .5, .1, 2.0, .3, 5.4, OAK, OAK, .35)]
    crate = [(-.55, .8, 1.9, 1.0, .75, .9, '#C98A4A', AMBER), (.55, .8, 1.9, .95, .6, .9, '#B5532F', CORAL), (-.55, .8, .7, 1.0, .95, 1.1, '#4F8C6E', '#58E0A0'),
             (.55, .8, .7, .95, .75, 1.1, '#C98A4A', AMBER), (-.5, .8, -.7, 1.05, .6, 1.2, '#8E3E5C', RUBY), (.56, .8, -.7, .9, 1.0, 1.2, '#C98A4A', AMBER),
             (-.52, 1.4, -.7, .85, .55, .9, '#D8B25A', GOLD), (.5, 1.55, .8, .8, .5, .8, '#B5532F', CORAL)]
    P += [box(x, y, z, w, h, d, c, e, .42) for x, y, z, w, h, d, c, e in crate]
    P += [row(ball(-.85, 1.68, 2.2, .17, '#FF8A2E', '#FF8A2E', .9, seg=5, rings=3), 4, (.2, 0, -.18))]
    P += [box(0, .85, -3.0, 1.3, 1.15, 1.2, CREAM, CREAM, .45), box(0, 1.35, -2.38, 1.1, .5, .06, '#22314A', LIT, 1.4), box(0, 2.0, -3.0, 1.55, .1, 1.5, '#1E5C6E', TEAL, .9)]
    P += [box(0, 1.3, 4.05, .3, .2, .1, MILK, MILK, 2.6)] + [box(sg * .75, .62, -4.32, .4, .16, .08, RUBY, RUBY, 2.4) for sg in (-1, 1)]
    return P


def sandolo():
    """A small rowing boat with a lantern on a pole and a net."""
    s = [(-3.1, .3, .3, .8), (-1.8, .62, .04, .58), (1.2, .66, .04, .56), (2.6, .34, .24, .8), (3.2, .06, .55, 1.02)]
    P = [hull(s, '#2C7F6B', '#33A98C', .55)] + gunwale(s, .09, MILK, MILK, 1.0) + wake(1.2, 4.8)
    P += [box(0, .42, z, 1.05, .08, .3, OAK, OAK, .6) for z in (-1.3, .2, 1.4)] + [box(0, .3, -.6, .8, .22, .9, '#5A6B7C', '#7FA2C0', .4)]
    P += [beam((-.62, .95, .3), (-1.0, .25, 3.0), .07, OAK, '#E0A468', 1.0), beam((.62, .95, -.8), (1.0, .25, -3.2), .07, OAK, '#E0A468', 1.0)]
    P += [beam((0, .4, 2.5), (0, 1.9, 2.9), .07, OAK, OAK, .8), lathe(0, 1.5, 3.0, [[.06, 0], [.24, .12], [.24, .5], [.05, .72]], AMBER, AMBER, 2.6, seg=6)]
    return P


def vaporetto():
    """Water bus, flat roof at 3.2 m, 14 m long."""
    L, H = 14.0, 3.2
    s = [(-7.0, 1.2, .05, 1.05), (-5.4, 1.42, .0, 1.0), (5.0, 1.42, .0, 1.0), (6.3, 1.0, .12, 1.15), (7.0, .5, .3, 1.25)]
    P = [hull(s, '#15313F', '#1C4A5E', .5, .9)]
    P += [box(sg * 1.425, .72, -.2, .05, .16, 10.8, GOLD, GOLD, 1.3) for sg in (-1, 1)]
    P += [box(sg * 1.43, .08, -.4, .08, .1, 12.0, FOAM, AQUA, 1.6) for sg in (-1, 1)]
    P += [box(0, 1.0, -.5, 2.7, .5, 11.4, '#E9E2D2', '#E9DCC2', .5), box(0, 1.5, -.7, 2.6, 1.22, 10.6, '#2A2030', LIT, 1.2)]
    P += [row(box(0, 1.5, -5.9, 2.72, 1.24, .22, '#E9E2D2', '#E9DCC2', .55), 9, (0, 0, 1.3))]
    P += [box(0, 1.5, 4.9, 2.2, 1.24, .9, '#24344A', '#8FD8FF', .8)]
    P += [box(0, H - .5, 0, 2.86, .26, 13.6, '#D9D2C4', '#EADFCB', .55), box(0, H - .24, 0, 2.9, .24, 13.8, '#2F6E78', TEAL, .4)]
    P += [box(sg * 1.44, H - .36, 0, .06, .1, 13.6, AMBER, AMBER, 1.8) for sg in (-1, 1)]
    P += [torus(sg * 1.46, 1.32, z, .3, .09, 'x', '#FF7A2E', '#FF7A2E', 1.2, seg=8, sides=3) for sg in (-1, 1) for z in (-4.6, 0, 4.0)]
    P += [box(sg * .8, 1.15, 6.55, .32, .22, .1, MILK, MILK, 2.6) for sg in (-1, 1)] + [box(sg * .95, 1.0, -7.03, .4, .2, .08, RUBY, RUBY, 2.4) for sg in (-1, 1)]
    P += [box(0, 2.3, 5.4, 1.5, .3, .08, DARK, AMBER, 1.6)] + [beam((sg * 1.1, 1.0, 6.3), (sg * 1.1, 2.8, 6.3), .07, '#D9D2C4', MILK, .6) for sg in (-1, 1)]
    P += [beam((sg * 1.2, 1.0, -6.7), (sg * 1.2, 2.8, -6.7), .07, '#D9D2C4', MILK, .6) for sg in (-1, 1)]
    return P


# ------------------------------------------------------------------- hazards
def bead():
    """A giant glass bead with a thousand flowers melted into it."""
    r = 1.17
    P = [ball(0, 0, 0, [1.12, r, r], '#1B2C8C', '#2237C4', .75, seg=16, rings=9)]
    P += [cyl(-1.18, 0, 0, .34, 2.36, '#050814', '#FFC75A', .9, seg=10, rot=[0, 0, -90], pivot=[-1.18, 0, 0])]
    tones = [(RUBY, MILK, GOLD), (TEAL, MILK, RUBY), (GOLD, RUBY, MILK), (CORAL, MILK, COBALT), (AQUA, COBALT, GOLD), (VIOLET, MILK, GOLD)]
    n = 0
    for lat, k, off in ((0, 8, 0), (.62, 6, .4), (-.62, 6, .1)):
        for i in range(k):
            t = math.tau * (i + off) / k
            x = math.sin(lat) * 1.12
            y, z = math.cos(lat) * r * math.sin(t), math.cos(lat) * r * math.cos(t)
            a, b, c = tones[n % 6]
            n += 1
            m = math.sqrt(x * x + y * y + z * z)
            yaw, pitch = math.degrees(math.atan2(x, z)), -math.degrees(math.asin(y / m))
            q = [r3(v * .97) for v in (x, y, z)]
            rot = [r3(pitch + 90), r3(yaw), 0]
            P += [cyl(*q, .4, .07, a, a, 1.0, seg=8, rot=rot, pivot=q), cyl(*[v * .985 for v in q], .27, .1, b, b, .9, seg=6, rot=rot, pivot=[r3(v * .985) for v in q])]
            if lat == 0:
                P.append(cyl(*q, .13, .15, c, c, 1.3, seg=6, rot=rot, pivot=q))
    return P


def mask():
    """A gilded sun mask, the same from both sides."""
    P = [ball(0, 0, 0, [1.0, 1.08, .42], '#E9A93C', GOLD, .85, seg=14, rings=8)]
    for i in range(12):
        t = math.tau * i / 12
        c, s = math.cos(t), math.sin(t)
        r1 = 1.58 if i % 2 == 0 else 1.42
        w = .2
        P.append(loft([[((.95 * c - w * s), (.98 * s + w * c), z), (r1 * c, r1 * s, z * .4), ((.95 * c + w * s), (.98 * s - w * c), z)] for z in (-.12, .12)],
                      GOLD if i % 2 == 0 else RUBY, AMBER if i % 2 == 0 else RUBY, 1.35))
    for f in (-1, 1):
        P += [ball(sg * .38, .2, f * .34, [.26, .13, .12], '#160A1E', '#3A1038', .5, seg=8, rings=4) for sg in (-1, 1)]
        P += [torus(sg * .38, .2, f * .37, .24, .045, 'z', RUBY, RUBY, 1.5, seg=10, sides=3, ) for sg in (-1, 1)]
        P += [ball(0, -.02, f * .42, [.12, .36, .16], '#F2B84A', GOLD, 1.1, seg=6, rings=4), ball(0, -.48, f * .36, [.3, .11, .1], RUBY, RUBY, 1.1, seg=8, rings=4)]
        P += [ball(0, .72, f * .3, .15, TEAL, AQUA, 1.7, seg=6, rings=4)] + [ball(sg * .55, -.28, f * .3, [.16, .16, .08], CORAL, CORAL, .9, seg=6, rings=3) for sg in (-1, 1)]
    return P


def prow():
    """A gondola moored across the lane between red and white poles."""
    xs = [(-1.18, .7, .98, .1), (-.92, .34, .78, .3), (-.45, .06, .6, .48), (.45, .06, .6, .48), (.92, .34, .78, .3), (1.18, .7, .98, .1)]
    P = [loft([[(x, t, -w), (x, b, -w * .7), (x, b, w * .7), (x, t, w)] for x, b, t, w in xs], '#141824', '#22304E', .6)]
    P += [q for sg in (-1, 1) for q in line([(x, t + .02, sg * w) for x, b, t, w in xs], .1, GOLD, GOLD, 2.0)]
    P += [box(0, .5, 0, .8, .3, .72, RUBY, RUBY, .9), box(-.36, .75, 0, .14, .3, .72, RUBY, RUBY, 1.1)]
    P.append(loft([[(1.08, .8, z), (1.2, 1.12, z), (1.02, 1.17, z), (1.28, 1.17, z), (1.34, .95, z), (1.24, .75, z)] for z in (-.07, .07)], '#D5E2F4', '#CFE2FF', 1.8))
    for sg in (-1, 1):
        P += [cyl(sg * 1.38, i * .21, 0, .11, .22, *((RUBY, RUBY, 1.0) if i % 2 == 0 else (MILK, MILK, 1.1)), seg=8) for i in range(5)]
        P.append(ball(sg * 1.38, 1.09, 0, [.11, .1, .11], GOLD, GOLD, 2.0, seg=6, rings=4))
    P.append(box(0, .02, 0, 2.5, .05, 1.1, FOAM, AQUA, 1.1))
    return P


VEHICLES = [
    dict(type='Gondola', size=[1.7, 2.3, 9.8], weight=4, parts=gondola()),
    dict(type='Motoscafo', size=[2.2, 2.2, 8.4], weight=3, parts=taxi()),
    dict(type='Topo', size=[2.5, 2.2, 8.9], weight=2, parts=barge()),
    dict(type='Sandolo', size=[1.9, 2.3, 6.5], weight=2, parts=sandolo()),
]
CARRIAGE = dict(type='Vaporetto', length=14.0, height=3.2, parts=vaporetto())
ROLLER = dict(name='MILLEFIORI', radius=1.2, parts=bead())
SWINGER = dict(name='MASCHERA D’ORO', radius=1.4, parts=mask())
HURDLE = dict(name='GONDOLA', parts=prow())

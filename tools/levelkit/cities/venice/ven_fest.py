"""Carnival on the water, laundry, shrines, roof terraces, sails.
Masks: +z = the face, standing on a raft at water level."""
import math

from ven_kit import (AMBER, AQUA, CANDLE, COBALT, CORAL, GLASS, GOLD, ISTRIA, LAMP, LILAC, MARBLE, MILK, OAK, ROSEGOLD, RUBY, TEAL, TILE, VIOLET,
                     WHITE, Wall, ball, beam, box, cyl, diamond, disc, lancet, lathe, line, loft, round_top, row, torus)

IVORY, INK = '#F3E9DA', '#0D0F1C'
W0 = Wall(0, 0, 0, 0)


def raft(r=4.2, c=RUBY):
    return [cyl(0, -.3, 0, r, .9, '#3B2620', '#7A4A30', .5, seg=10), cyl(0, .6, 0, r + .15, .18, GOLD, GOLD, 1.3, seg=10)] + \
           [ball(r * math.cos(a) * .94, 1.05, r * math.sin(a) * .94, .3, c, c, 1.8, seg=5, rings=3) for a in (.5, 1.2, 1.94, 2.64)]


def face(y=6.2, rx=3.0, ry=3.9, left=IVORY, right=None, e=.42):
    """Ivory face with a nose, brows, almond eyes and a small red mouth."""
    P = [ball(0, y, 0, [rx, ry, 1.5], left, left, e, seg=12, rings=8, smooth=True)]
    if right:
        P.append(loft([[(x, y + t * ry * math.sqrt(max(0, 1 - (x / rx) ** 2)), 1.56 * math.sqrt(max(0, 1 - (x / rx) ** 2 - (t * math.sqrt(max(0, 1 - (x / rx) ** 2))) ** 2)) + .03)
                        for t in (-1, -.8, -.4, 0, .4, .8, 1)] for x in (0, rx * .35, rx * .7, rx * .93)], right, right, e + .15, caps=False))
    for sg in (-1, 1):
        eye = [(-.95, .05), (-.4, -.32), (.35, -.3), (.95, .28), (.3, .42), (-.4, .38)]
        eye = [(a * sg, b) for a, b in eye]
        P += [W0.pane([(a * 1.35, b * 1.5) for a, b in eye], sg * 1.22, y + .75, .1, GOLD, GOLD, 1.25, n=1.36), W0.pane(eye, sg * 1.22, y + .75, .1, INK, '#24306A', .7, n=1.44)]
        P += line([(sg * .35, y + 1.55, 1.42), (sg * 1.2, y + 2.05, 1.2), (sg * 2.1, y + 1.75, .95)], .2, GOLD, GOLD, 1.3)
        P.append(W0.pane(disc(.42, 7), sg * 1.6, y - .85, .1, CORAL, CORAL, .85, n=1.18))
    P.append(loft([[(-.12, y + 1.0, 1.4), (.12, y + 1.0, 1.4), (0, y + 1.0, 1.55)], [(-.45, y - .55, 1.4), (.45, y - .55, 1.4), (0, y - .45, 2.35)]], left, left, e + .12))
    P.append(W0.pane([(-.8, 0), (0, -.55), (.8, 0), (.3, .28), (0, .14), (-.3, .28)], 0, y - 1.7, .1, RUBY, RUBY, 1.1, n=1.36))
    return P


def jolly(a=RUBY, b=TEAL):
    """The jester: half ivory, half gold, a cap with horns and bells."""
    P = raft(4.2, a) + face(6.4, right=AMBER)
    for ang, c, d in ((-62, a, b), (-24, b, a), (24, a, b), (62, b, a)):
        t = math.radians(ang)
        pts = [(2.2 * math.sin(t) * k, 9.0 + h, w) for k, h, w in ((.55, -.4, 1.35), (1.5, 1.7, 1.15), (2.35, 2.6, .75), (3.0, 1.75, .15))]
        rings = []
        for x, y, w in pts:
            rings.append([(x - w * math.cos(t * .6), y + w * math.sin(t * .6), 0), (x, y, .75 * w), (x + w * math.cos(t * .6), y - w * math.sin(t * .6), 0), (x, y, -.75 * w)])
        P.append(loft(rings, c, c, .65))
        x, y, _ = pts[-1]
        P.append(ball(x, y - .3, 0, .5, GOLD, GOLD, 1.9, seg=6, rings=4))
    P.append(loft([[(x * s, 8.75 - .16 * abs(x), z) for x, z in ((-2.7, .4), (-1.4, 1.3), (0, 1.75), (1.4, 1.3), (2.7, .4), (0, -1.0))] for s in (1,)] + [[(x * .92, 9.7 - .16 * abs(x), z) for x, z in ((-2.7, .4), (-1.4, 1.3), (0, 1.75), (1.4, 1.3), (2.7, .4), (0, -1.0))]], GOLD, GOLD, 1.0))
    # ruff
    P += [loft([[(1.2 * math.cos(q), 2.9, 1.0 * math.sin(q)), (1.2 * math.cos(q + .5), 2.9, 1.0 * math.sin(q + .5)), (3.3 * math.cos(q + .25), 1.5, 2.6 * math.sin(q + .25))]], c, c, .9) for q, c in [(i * math.pi / 6, [a, WHITE, b][i % 3]) for i in range(6)]]
    return P + [cyl(0, .7, 0, 1.1, 2.2, '#3A2A5C', VIOLET, .5, seg=8)]


def sun():
    P = raft(4.2, AMBER) + face(6.6, 2.7, 2.7, left='#FFC760', e=.7)
    for i in range(16):
        t = math.tau * i / 16
        r1 = 5.4 if i % 2 else 4.5
        q = lambda a, r: (r * math.cos(a), 6.6 + r * math.sin(a), 0)
        P.append(loft([[(*q(t - .17, 2.6)[:2], z), (*q(t + .17, 2.6)[:2], z), (*q(t + .05, r1)[:2], 0)] for z in (-.25, .25)], *((CORAL, CORAL, .95) if i % 2 else (GOLD, GOLD, 1.3))))
    return P + [cyl(0, .7, 0, .9, 3.4, '#3A2A5C', VIOLET, .5, seg=8)]


def moon():
    out, inn = [], []
    for i in range(13):
        t = math.radians(-125 + 250 * i / 12)
        out.append((-4.2 * math.cos(t), 6.8 + 4.2 * math.sin(t)))
        k = math.sin(math.pi * i / 12)
        inn.append((-4.2 * math.cos(t) + 2.5 * k ** .8 * 1.0, 6.8 + 4.2 * math.sin(t) * (1 - .22 * k)))
    P = raft(4.2, COBALT) + [loft([[(*o, 0), ((o[0] + n[0]) / 2, (o[1] + n[1]) / 2, 1.0), (*n, 0), ((o[0] + n[0]) / 2, (o[1] + n[1]) / 2, -1.0)] for o, n in zip(out, inn)], '#C9DBFF', '#A9C6FF', .75)]
    P += [W0.pane([(-.7, .05), (0, -.25), (.7, .15), (0, .35)], -2.5, 7.7, .1, INK, '#24306A', .7, n=.95), *line([(-3.2, 8.5, .9), (-2.4, 8.8, .95), (-1.8, 8.4, .8)], .18, GOLD, GOLD, 1.4), W0.pane([(-.5, 0), (.1, -.35), (.7, .1), (.1, .2)], -1.9, 5.6, .1, RUBY, RUBY, 1.1, n=.85)]
    for x, y, s, c in ((1.6, 7.2, 1.2, GOLD), (3.4, 9.2, .8, MILK), (2.8, 5.0, .7, AQUA)):
        P += [W0.pane([(0, 0)] + [((s if i % 2 == 0 else s * .42) * math.sin(math.tau * i / 10), (s if i % 2 == 0 else s * .42) * math.cos(math.tau * i / 10)) for i in range(11)], x, y, .2, c, c, 1.4), beam((x, y + s, 0), (x * .6, 11.4, 0), .06, '#8FA6C8', '#8FA6C8', .7)]
    P += line([(-2.3, 10.4, 0), (.9, 11.4, 0), (2.1, 11.4, 0)], .12, '#8FA6C8', '#8FA6C8', .8)
    return P + [cyl(0, .7, 0, .8, 2.6, '#1E2C6E', COBALT, .6, seg=8)]


def beak():
    """The old doctor's mask with the long beak, round glasses, a wide hat."""
    P = raft(4.2, TEAL) + [ball(0, 5.9, 0, [2.6, 3.2, 1.6], IVORY, IVORY, .45, seg=12, rings=8, smooth=True)]
    P.append(loft([[(-w, y + h, z), (0, y + h * 1.5, z + .1), (w, y + h, z), (w * .8, y - h, z), (0, y - h * 1.3, z), (-w * .8, y - h, z)] for w, h, y, z in ((1.0, 1.0, 5.8, 1.1), (.85, .8, 5.7, 2.3), (.6, .55, 5.2, 3.7), (.3, .3, 4.3, 4.9), (.06, .08, 3.5, 5.5))], '#EAD9BE', '#EAD0A8', .5))
    for sg in (-1, 1):
        P += [torus(sg * 1.25, 6.75, 1.45, .72, .16, 'z', GOLD, GOLD, 1.5, seg=10, sides=4), W0.pane(disc(.62, 8), sg * 1.25, 6.75, .1, '#0E3A3C', AQUA, .9, n=1.45)]
    P += [cyl(0, 8.35, 0, 4.3, .35, '#1B1C2E', '#4A4F8C', .6, seg=14), cyl(0, 8.7, 0, 2.3, 2.3, '#1B1C2E', '#4A4F8C', .6, top=2.0, seg=12), cyl(0, 8.75, 0, 2.38, .55, RUBY, RUBY, 1.1, seg=12), torus(0, 8.5, 0, 4.3, .1, 'y', GOLD, GOLD, 1.4, seg=14, sides=3)]
    P.append(loft([[(-1.2, 3.6, .3), (1.2, 3.6, .3), (1.2, 3.6, -.8), (-1.2, 3.6, -.8)], [(-3.4, .7, 1.2), (3.4, .7, 1.2), (3.2, .7, -1.8), (-3.2, .7, -1.8)]], '#1B1C2E', '#3E4480', .6))
    return P


def colombina():
    """Half mask of lozenges with a fan of feathers."""
    P = raft(4.2, VIOLET)
    out = [(-3.6, 5.4), (-3.9, 6.6), (-2.6, 7.6), (0, 6.9), (2.6, 7.6), (3.9, 6.6), (3.6, 5.4), (1.9, 4.6), (0, 5.4), (-1.9, 4.6)]
    P += [loft([[(0, 6.1, z)] + [(x * (1 if z else .9), y, z - .08 * x * x + .3) for x, y in out[i:i + 2]] for z in (0, .6)], [TEAL, RUBY, AMBER][i % 3], [TEAL, RUBY, AMBER][i % 3], .8) for i in range(9)]
    P.append(loft([[(0, 6.1, z)] + [(x, y, z - .08 * x * x + .3) for x, y in (out[9], out[0])] for z in (0, .6)], RUBY, RUBY, .8))
    for sg in (-1, 1):
        eye = [(-.9, .0), (-.2, -.45), (.75, -.1), (.95, .4), (.1, .45)]
        P += [W0.pane([(sg * a * 1.4, b * 1.5) for a, b in eye], sg * 1.75, 6.1, .1, GOLD, GOLD, 1.5, n=.78), W0.pane([(sg * a, b) for a, b in eye], sg * 1.75, 6.1, .1, INK, '#24306A', .7, n=.86)]
    for i, t in enumerate(range(-70, 71, 20)):
        a = math.radians(t)
        L = 5.2 - abs(t) * .018
        c = [LILAC, AQUA, ROSEGOLD, VIOLET][i % 4]
        q = lambda s, w: (s * L * math.sin(a) + w * math.cos(a), 7.0 + s * L * math.cos(a) - w * math.sin(a), -.2)
        P.append(loft([[q(0, -.15), q(.45, -.55), q(.85, -.6), q(1.0, 0), q(.85, .6), q(.45, .55), q(0, .15)]], c, c, .9))
        P.append(W0.pane(disc(.3, 6), *q(.8, 0)[:2], .1, GOLD, GOLD, 1.8, n=-.15))
    P += [beam((3.4, 5.6, .1), (2.4, .7, .1), .22, GOLD, GOLD, 1.2), ball(0, 7.0, .9, .5, RUBY, RUBY, 1.7, seg=6, rings=4), cyl(0, .7, 0, .5, 4.6, '#3A2A5C', VIOLET, .5, seg=6)]
    return P


MASKS = [jolly, sun, beak, colombina, moon, lambda: jolly(VIOLET, AMBER)]


def flame(x, z, c, k=1.0, y=0.0):
    """Paper lantern on a little float."""
    return [cyl(x, y, z, .32 * k, .85 * k, c, c, 1.5, top=.5 * k, seg=5)]


def garland_gate(deep=6.0):
    """Two votive columns of candles with festoons of light over the way."""
    P = [box(sg * 8.3, -deep, 0, 2.0, deep, 2.0, ISTRIA, '#D9C4AE', .4) for sg in (-1, 1)]
    for sg in (-1, 1):
        P += [lathe(sg * 8.3, 0, 0, [[.9, 0], [.9, .8], [.45, 1.2], [.38, 8.6], [.8, 9.4], [.8, 9.8]], MARBLE, MILK, .6, seg=8), lathe(sg * 8.3, 9.8, 0, [[.5, 0], [.8, .5], [.5, 1.3], [0, 2.4]], CANDLE, AMBER, 2.2, seg=6)]
        P += [beam((sg * 8.3, 1.4 + i * 1.8, .5), (sg * 8.3, 2.3 + i * 1.8, .5), .3, [RUBY, GOLD][i % 2], [RUBY, GOLD][i % 2], 1.1) for i in range(4)]
    for z, d, c in ((0, 1.3, LAMP), (.4, .5, AQUA)):
        pts = [(x, 9.2 - d * (1 - (abs(x) % 4.15 - 2.07) ** 2 / 4.3), z) for x in [i * 1.0375 - 8.3 for i in range(17)]]
        P += line(pts, .1, c, c, 1.7)
        if z == 0:
            P += [box(x, y - .55, z, .3, .45, .3, [RUBY, GOLD, TEAL, MILK][i % 4], [RUBY, GOLD, TEAL, MILK][i % 4], 1.7) for i, (x, y, _) in enumerate(pts[1:-1])]
    return P


# ------------------------------------------------------------ small canals
def washing(a, b, y, k, sag=.7):
    """A line from wall to wall with the week's laundry, points (x, z)."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dz)
    ang = math.degrees(math.atan2(-dz / L, dx / L))
    w = Wall((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2, ang)
    h = lambda u: y - sag * (1 - (2 * u / L) ** 2)
    us = [-L / 2 + L * i / 6 for i in range(7)]
    P = [w.beam((p, h(p), 0), (q, h(q), 0), .06, '#C9D2E4', '#C9D2E4', .8) for p, q in zip(us, us[1:])]
    cols = [WHITE, '#7FB6FF', ROSEGOLD, WHITE, AQUA, '#FFD98A', RUBY, WHITE, LILAC]
    u, i = -L / 2 + 1.7, k
    while u < L / 2 - 1.8:
        c = cols[i % len(cols)]
        t = h(u) - .02
        kind = (i * 7 + k) % 4
        if kind == 0:    # sheet
            P.append(w.pane([(-1.05, 0), (1.05, .05), (1.0, -1.75), (0, -1.9), (-1.0, -1.75)], u, t, .1, c, c, .55))
            u += 2.6
        elif kind == 1:  # shirt
            P += [w.pane([(-.5, 0), (.5, 0), (.46, -1.25), (-.46, -1.25)], u, t, .1, c, c, .6), w.pane([(-.5, 0), (-1.0, -.55), (-.75, -.75), (-.5, -.5)], u, t, .1, c, c, .6), w.pane([(.5, 0), (1.0, -.55), (.75, -.75), (.5, -.5)], u, t, .1, c, c, .6)]
            u += 2.3
        elif kind == 2:  # trousers
            P += [w.pane([(s * .02, 0), (s * .42, 0), (s * .5, -1.45), (s * .14, -1.45)], u, t, .1, c, c, .55) for s in (-1, 1)]
            u += 1.6
        else:            # stockings
            P += [w.pane([(-.1, 0), (.12, 0), (.12, -.62), (.34, -.8), (-.06, -.82)], u + s * .32, t, .1, c, c, .8) for s in (-1, 1)]
            u += 1.5
        i += 1
    return P


def shrine(w, v=2.6):
    """A wall shrine with candles: light, no figure."""
    P = [w.box(0, v, 1.9, 2.7, .35, MARBLE, MILK, .7), w.pane(round_top(1.25, 1.95), 0, v + .35, .1, '#1E3A6E', COBALT, 1.0, n=.35), w.pane([(-1.2, 0), (1.2, 0), (0, .9)], 0, v + 2.7, .5, MARBLE, MILK, .85), w.box(0, v - .2, 2.2, .22, .8, MARBLE, MILK, .8)]
    P += [w.pane(diamond(.5, .7), 0, v + 1.0, .1, GOLD, GOLD, 1.8, n=.4)] + [w.box(u, v + .02, .14, .36, .14, CANDLE, CANDLE, 2.6, n=.5) for u in (-.75, -.35, 0, .35, .75)]
    return P + [w.box(sg * .85, v + 3.0, .3, .45, .3, RUBY, RUBY, 1.9, n=.2) for sg in (-1, 1)]


def altana(x, z, y, yaw, w, d, k):
    """The wooden roof terrace: posts, planks, rail, lamps, pots, a deck chair."""
    a = math.radians(yaw)
    q = lambda lx, ly, lz: (x + lx * math.cos(a) + lz * math.sin(a), y + ly, z - lx * math.sin(a) + lz * math.cos(a))
    P = [beam(q(sx * w / 2, -2.6, sz * d / 2), q(sx * w / 2, 3.1, sz * d / 2), .2, OAK, '#D08A4C', .6) for sx in (-1, 1) for sz in (-1, 1)]
    P.append(box(*q(0, -.2, 0), w + .4, .2, d + .4, OAK, '#D08A4C', .5, yaw=yaw))
    c = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    for (x0, z0), (x1, z1) in zip(c, c[1:] + c[:1]):
        P += [beam(q(x0, 1.0, z0), q(x1, 1.0, z1), .11, OAK, '#D08A4C', .7), beam(q(x0, 3.1, z0), q(x1, 3.1, z1), .13, OAK, '#D08A4C', .7)]
    P += [beam(q(-w / 2 + w * i / 4, 3.15, -d / 2 - .3), q(-w / 2 + w * i / 4, 3.15, d / 2 + .3), .1, OAK, '#D08A4C', .7) for i in range(5)]
    P += line([q(-w / 2 + w * i / 4, 2.9 - .35 * (i % 2), -d / 2 + d * i / 4) for i in range(5)], .05, LAMP, LAMP, 1.4)
    P += [box(*q(-w / 2 + w * i / 4, 2.35 - .35 * (i % 2), -d / 2 + d * i / 4), .3, .42, .3, GLASS[(i + k) % 6], GLASS[(i + k) % 6], 1.8, yaw=yaw) for i in range(5)]
    for i in range(3):
        px, pz = (-w / 2 + .6 + i * 1.0, d / 2 - .45)
        P += [cyl(*q(px, 0, pz), .24, .45, TILE, '#D9764A', .5, top=.32, seg=6), ball(*q(px, .75, pz), [.5, .45, .5], *[(CORAL, CORAL, .8), ('#2C8A74', '#3FBF9A', 1.05), (LILAC, LILAC, .8)][(i + k) % 3], seg=6, rings=3)]
    return P


# ----------------------------------------------------------- on the lagoon
def bragozzo(c=AMBER, d=RUBY, k=1.0):
    """The old fishing boat with painted sails; +z = bow."""
    H = [(-6.6, 1.0, .9, 2.0), (-4, 1.75, .1, 1.35), (1, 1.95, .0, 1.2), (5, 1.3, .2, 1.7), (7.0, .12, 1.2, 2.5)]
    P = [loft([[(-w, t, z), (-w * .55, b, z), (w * .55, b, z), (w, t, z)] for z, w, b, t in H], '#7A3B2C', '#B8583C', .5)]
    for sg in (-1, 1):
        P += line([(sg * w, t + .05, z) for z, w, b, t in H], .16, GOLD, GOLD, 1.1)
    P += [beam((0, 1, .8), (0, 13.5, .5), .22, OAK, '#D08A4C', .7), beam((0, 1, 4.9), (0, 8.5, 5.2), .18, OAK, '#D08A4C', .7)]
    for (x0, z0, z1, y0, y1, h0, h1) in ((.12, .6, -6.2, 2.6, 3.4, 10.5, 13.4), (.1, 5.0, 1.6, 2.4, 2.8, 6.6, 8.6)):
        g = lambda s, t: (.25 * math.sin(math.pi * s), (y0 + (y1 - y0) * s) * (1 - t) + (h0 + (h1 - h0) * s) * t, z0 + (z1 - z0) * s)
        P.append(loft([[g(0, 0), g(.5, 0), g(1, 0), g(1, .5), g(1, 1), g(.5, 1), g(0, 1), g(0, .5)]], c, c, .62))
        m = [g(.5, .22), g(.82, .52), g(.5, .82), g(.18, .52)]
        P += [loft([[(s, y, z) for _, y, z in m]], d, d, 1.0) for s in (.36, -.1)]
        P += line([g(0, 0), g(1, 0), g(1, 1), g(0, 1)], .1, MILK, MILK, .9)
    P += [box(0, 2.3, 6.6, .4, .5, .4, LAMP, LAMP, 2.4), box(0, 13.6, .5, .3, .3, .3, RUBY, RUBY, 2.2), box(0, 1.3, -4.6, 1.8, 1.4, 1.8, '#2C5C78', '#2F86B0', .6)]
    return P


def bricola(x, z, k=0):
    """Three tied poles that mark the deep water, with a lamp on top."""
    P = [beam((x + .85 * math.cos(a), -.4, z + .85 * math.sin(a)), (x + .18 * math.cos(a), 4.4, z + .18 * math.sin(a)), .36, '#5A3C2A', '#9A6440', .55) for a in (0, 2.1, 4.2)]
    return P + [cyl(x, 2.9, z, .52, .3, MILK, MILK, 1.0, seg=6), box(x, 4.3, z, .4, .5, .4, [LAMP, AQUA, RUBY][k % 3], [LAMP, AQUA, RUBY][k % 3], 2.3)]


# ------------------------------------------------------- the great palaces
def quatrefoil(w, u, v, r, n):
    return [w.pane(disc(r, 6), u, v, .1, '#5A2E1C', '#FFB66E', 1.3, n=n)]


def golden_house(w, L, H):
    """Ca' d'Oro: open Gothic lace on the left, a solid wing on the right."""
    P = [w.box(0, -.3, L, H + .3, .4, '#E8C9BC', '#F0B9A8', .4)]
    a, b = -L * .19, L * .33       # middles of the two halves
    wa, wb = L * .56, L * .34
    P += [w.box(a, .2, wa, 4.4, .1, '#5A2E1C', '#FFA85C', 1.0, n=.4)]
    for v, h, n in ((.2, 4.4, 5), (5.6, 4.6, 8), (11.0, 4.3, 8)):
        st = wa / n
        P.append(row(w.box(a - wa / 2, v, .34, h, .5, MARBLE, MILK, .9, n=.4), n + 1, (w.u[0] * st, 0, w.u[1] * st)))
        P += [w.box(a, v + h, wa + .6, .35, .8, MARBLE, MILK, .95, n=.4)]
        for i in range(n):
            u = a - wa / 2 + (i + .5) * st
            if v > 5:
                P += [w.pane(lancet(st - .45, h - 1.0), u, v, .1, '#5A2E1C', '#FFBE78', 1.35, n=.42)] + quatrefoil(w, u, v + h - .55, .42, .44)
            else:
                P.append(w.pane(round_top(st - .5, h - .5), u, v, .1, '#4A2413', '#FFA85C', 1.35, n=.42))
        if v > 5:
            P.append(w.box(a, v, wa, .95, .9, MARBLE, MILK, .7, n=.45))
        for u in ((b - wb * .28, b + wb * .28) if v > 5 else (b,)):
            P += [w.pane(lancet(1.9, h - .5), u, v, .1, MARBLE, MILK, .85, n=.42), w.pane(lancet(1.3, h - 1.1), u, v + .2, .1, '#5A2E1C', '#FFBE78', 1.35, n=.5)]
            P += [w.box(u, v, 2.2, .8, .7, MARBLE, MILK, .7, n=.45)] if v > 5 else []
        P.append(w.pane(diamond(1.1, 1.1), b, v + 1.6, .1, [RUBY, COBALT, TEAL][int(v) % 3], [RUBY, COBALT, TEAL][int(v) % 3], .8, n=.42))
    n = int(L / 1.6)
    P += [row(w.pane([(-.55, 0), (.55, 0), (.4, .8), (0, 2.2), (-.4, .8)], -L / 2 + .8 + j * 1.6, H, .25, GOLD if j else MARBLE, GOLD if j else MILK, 1.0, n=.1), (n + 1 - j) // 2, (w.u[0] * 3.2, 0, w.u[1] * 3.2)) for j in (0, 1)]
    P += [w.box(u, -.3, .5, H + .6, .5, MARBLE, MILK, .85, n=.35) for u in (-L / 2 + .3, a + wa / 2 + .5, L / 2 - .3)]
    return P


def grand_house(w, L, H, k=0, paint='#E6D6C2'):
    """The heavy Baroque and Renaissance kind: pairs of columns, great arches."""
    P = [w.box(0, -.3, L, H + .3, .4, paint, '#EAC8A6', .36)]
    f = [(0, H * .27), (H * .29, H * .33), (H * .64, H * .32)]
    n = max(3, int(L / 5.4)) | 1
    st = L / n
    for j, (v, h) in enumerate(f):
        P.append(w.box(0, v + h, L + .6, .5, 1.0, MARBLE, MILK, .85, n=.2))
        for i in range(n):
            u = (i + .5 - n / 2) * st
            door = j == 0 and i == n // 2
            ww = st * (.5 if j else .34)
            P.append(w.pane(round_top(ww, h - .7), u, v + (.1 if j or door else 1.2), .1, '#5A2E1C', '#FFB66E' if (i * 3 + j * 5 + k) % 7 else '#6F86B8', 1.35 if (i * 3 + j * 5 + k) % 7 else .5, n=.42))
            if j:
                P += [w.box(u, v, st - 1.0, .85, .7, MARBLE, MILK, .7, n=.4), w.pane(disc(.34, 6), u, v + h - .25, .1, GOLD, GOLD, 1.2, n=.9)]
        P += [row(w.box(-L / 2 + o, v, .42, h, .6, MARBLE, MILK, .78, n=.35), n, (w.u[0] * st, 0, w.u[1] * st)) for o in ((.32, st - .32) if j else (.3,))]
    P.append(w.box(0, H, L + 1.0, .7, 1.4, MARBLE, MILK, .95, n=.1))
    return P


def arcaded_house(w, L, H):
    """The oldest kind: an open arcade, a gallery above, a low tower each side."""
    P = [w.box(0, -.3, L, H * .8, .4, '#E9DDCB', '#EAC8A6', .4)]
    tw = L * .17
    for sg in (-1, 1):
        P.append(w.box(sg * (L - tw) / 2, -.3, tw, H + 1.4, .8, '#E9DDCB', '#EAC8A6', .44))
        for v in (1.6, H * .38, H * .8):
            P += [w.pane(round_top(1.3, 3.0), sg * (L - tw) / 2 + o, v, .1, '#5A2E1C', '#FFB66E', 1.25, n=.82) for o in (-tw * .22, tw * .22)]
    m = L - 2 * tw
    for v, h, n in ((0, H * .36, 10), (H * .4, H * .32, 18)):
        st = m / n
        P += [w.pane(round_top(st * .72, h - .5), (i + .5 - n / 2) * st, v + .1, .1, '#5A2E1C', '#FFA85C' if v == 0 else '#FFBE78', 1.3, n=.42) for i in range(n)]
        P += [row(w.box(-m / 2, v, .4, h - .9, .6, MARBLE, MILK, .9, n=.4), n + 1, (w.u[0] * st, 0, w.u[1] * st)), w.box(0, v + h, m, .4, .8, MARBLE, MILK, .9, n=.3)]
    n = int(L / 2.2)
    P.append(row(w.pane([(-.8, 0), (.8, 0), (0, 1.7)], -m / 2 + 1.1, H * .8 - .3, .25, MARBLE, MILK, .85, n=.1), int(m / 2.2), (w.u[0] * 2.2, 0, w.u[1] * 2.2)))
    return P


def market_hall(w, L, H):
    """The fish market: a row of pointed arches with curtains glowing inside."""
    n = max(4, round(L / 4.6))
    st = L / n
    P = [w.box(0, -.3, L, H + .3, .4, '#B4604A', '#D9764A', .4), w.box(0, H - .4, L + .4, .5, .8, MARBLE, MILK, .85)]
    for i in range(n):
        u = (i + .5 - n / 2) * st
        P += [w.pane(lancet(st - .8, 5.9), u, 0, .1, MARBLE, MILK, .75, n=.4), w.pane(lancet(st - 1.6, 5.3), u, 0, .1, '#6B2A1A', CORAL if i % 2 else '#FFB05A', 1.15, n=.5)]
        P += [w.pane(lancet(1.1, 2.6), u + o * st / 4, 7.4, .1, '#5A2E1C', '#FFBE78', 1.2, n=.42) for o in (-1, 1)] if H > 10.5 else []
    P.append(row(w.box(-L / 2, -.3, .6, 6.6, .7, MARBLE, MILK, .85, n=.3), n + 1, (w.u[0] * st, 0, w.u[1] * st)))
    return P


def prison(w, L, H):
    """The dark stone front opposite the palace: grated windows."""
    n = max(2, round(L / 5.0))
    P = [w.box(0, -.3, L, H + .2, .4, '#C9BEAE', '#C9A98E', .34)] + [w.box(0, v, L + .2, .45, .7, MARBLE, MILK, .7) for v in (6.2, H - .5)]
    for i in range(n):
        u = (i + .5 - n / 2) * L / n
        for v, h in ((.6, 4.8), (7.4, 4.4)):
            P += [w.pane(round_top(2.9, h), u, v, .1, MARBLE, MILK, .55, n=.4), w.pane(round_top(2.1, h - .7), u, v + .2, .1, '#4A2413', '#FF9A4A', 1.0, n=.5)]
            P += [w.box(u + o * .55, v + .2, .1, h - .9, .1, '#D9CDBC', MILK, .6, n=.62) for o in (-1, 0, 1)] + [w.box(u, v + h * .45, 2.1, .1, .1, '#D9CDBC', MILK, .6, n=.62)]
    return P

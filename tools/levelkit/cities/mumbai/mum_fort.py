"""East side: the railway terminus and its hall, the municipal building, the
local line over Bora Bazaar, the covered market at Bazaar Gate, the arcades of
Fort and the marigold tunnel."""
import math
import random

from mum_geo import ROUTE, S, Fr, deck, lev, on, put, spot  # noqa: F401
from mum_kit import *  # noqa: F401,F403

BUFF, BE = '#D9B27A', '#FFBE78'


# --------------------------------------------------------- Victorian Gothic
def lancets(x, y, w, h, n, step, e, g=1.3, z=0.0, seg=3, frame=None):
    """Row of pointed windows on a wall facing -z."""
    o = [row(slab([(x + a, y + b) for a, b in ogive(w, h, seg)], z, .16, DARK, e, g), n, [step, 0, 0])]
    if frame:
        o.insert(0, row(slab([(x + a, y - .12 + b) for a, b in ogive(w * 1.38, h * 1.16, seg)], z, .1, BUFF, frame, .9), n, [step, 0, 0]))
    return o


def turret(x, z, r, h, c, e, g=.5, cap=TURQ, seg=8, k=.62):
    """Octagonal stair turret with a lit belfry and a small stone dome."""
    return [cyl(x, 0, z, r, h, c, e, g, seg=seg), cyl(x, h, z, r * 1.22, r * .35, c, e, 1.0, seg=seg), cyl(x, h + r * .35, z, r * .86, r * 1.5, DARK, LIT, 1.6, seg=seg),
            cyl(x, h + r * 1.85, z, r * 1.2, r * .3, c, e, 1.0, seg=seg), *onion(x, h + r * 2.15, z, r, c, cap, k, seg=seg)]


def terminus_front():
    """West front of the terminus. The hero runs in under the great dome.
    Every storey is washed in its own colour, as on festival nights."""
    o = []
    A, B, C = PINK, VIOLET, TURQ   # storey lights, bottom to top
    W = 40.0
    # central block round the portal
    o += [arch(0, 0, 4, W, 27, 12, 15.6, 14.2, BUFF, BE, .5, seg=12), box(0, 27, 4, W + 1.2, .9, 13, BUFF, GOLD, 1.0)]
    for q, (w, h, c, g) in enumerate(((16.6, 15.0, GOLD, 2.4), (18.6, 16.6, PINK, 2.0), (20.4, 18.0, TURQ, 1.8))):
        o += neon_arch(0, 0, -2.15 - .1 * q, w, h, .34 - .06 * q, c, g, 12, point=1.2 + .5 * q)
    # stained-glass fan over the portal
    for i in range(9):
        a0, a1 = math.pi * i / 9, math.pi * (i + 1) / 9
        c = (PINK, GOLD, TURQ, ORANGE, BLUE)[i % 5]
        p = lambda a, r: (r * math.cos(a), 6.9 + r * .92 * math.sin(a))
        o.append(slab([p(a0 + .04, 7.6), p(a0 + .04, 5.4), p(a1 - .04, 5.4), p(a1 - .04, 7.6)][::-1], -1.4, .1, c, c, 1.1))
    for s in (-1, 1):
        x = s * 14.6
        o += lancets(x - 3.4, 1.0, 2.6, 7.0, 3, 3.4, GOLD, 1.3, -2.1, frame=A)
        o += lancets(x - 3.4, 11.2, 2.3, 5.8, 3, 3.4, LIT, 1.4, -2.1, frame=B)
        o += lancets(x - 3.4, 19.4, 2.3, 5.2, 3, 3.4, LIT, 1.4, -2.1, frame=C)
        for y, c in ((9.4, A), (18.2, B), (26.0, C)):
            o.append(box(x, y, -2.4, 11.2, .55, .7, BUFF, c, 1.7))
        o += moved(turret(0, 0, 2.3, 32, BUFF, BE, .55, PINK), s * 20.4, 0, -2)
        o += moved(turret(0, 0, 1.5, 30, BUFF, BE, .55, TURQ), s * 9.4, 0, -2)
    # gable with the clock and the figure of Progress
    o += [slab([(-7.4, 27.4), (7.4, 27.4), (0, 40)], -1.2, 1.4, BUFF, BE, .75), *poly([(-7.8, 27.4, -2.8), (0, 40.6, -2.8), (7.8, 27.4, -2.8)], .3, GOLD, GOLD, 2.0),
          disc(0, 31.6, 2.9, -2.7, .2, BUFF, GOLD, 1.8, n=16), disc(0, 31.6, 2.45, -2.95, .08, CREAM, '#FFF3CE', 1.9, n=16), beam((0, 31.6, -3.1), (0, 33.5, -3.1), .24, INK), beam((0, 31.6, -3.1), (1.3, 31.0, -3.1), .28, INK)]
    # wings: three storeys of arcades, pavilions with pyramid roofs
    for s in (-1, 1):
        x = s * 33.5
        o += [box(x, 0, 6, 26, 22, 10, BUFF, BE, .36), gable(x, 22, 6, 11, 6.5, 27, '#6B3A2E', ORANGE, .45, yaw=90)]
        for y, h, e, c in ((.8, 5.6, ORANGE, A), (8.4, 5.0, LIT, B), (15.6, 4.6, LIT, C)):
            o += lancets(x - 10.4, y, 2.7, h, 6, 4.16, e, 1.3, .95, frame=c) + [box(x, y + h + .75, .7, 26.4, .5, 1.0, BUFF, c, 1.6)]
        p = s * 51
        o += [box(p, 0, 3, 13, 27, 14, BUFF, BE, .42), box(p, 27, 3, 14.2, .8, 15.2, BUFF, GOLD, 1.1), cyl(p, 27.8, 3, 9.2, 11, '#6B3A2E', ORANGE, .5, top=.2, seg=4), bulb(p, 39.4, 3, .5, GOLD, 2.6)]
        for y, h, e, c in ((.8, 6.6, ORANGE, A), (10, 6, LIT, B), (18.8, 5.6, LIT, C)):
            o += lancets(p - 3.6, y, 2.8, h, 3, 3.6, e, 1.3, -4.05, frame=c) + [box(p, y + h + 1.0, -4.3, 13.4, .5, .9, BUFF, c, 1.6)]
        for q in (-6, 6):
            o += spire(p + q, 27.8, -3.2, 1.1, 5.4, BUFF, BE, .9, 6)
    # the great dome: drum, ribs, lantern
    D = 17.0
    z = 13.0
    o += [box(0, 17.4, z, 24, 14, 22, BUFF, BE, .4), cyl(0, 31.4, z, 13.2, 9.5, BUFF, BE, .5, seg=8), ring(slab([(a, 32.4 + b) for a, b in ogive(5.0, 7.0, 3)], .15, .2, DARK, GOLD, 1.5), 8, 12.35, 0, z, 22.5, 382.5),
          cyl(0, 40.9, z, 14.2, .9, BUFF, PINK, 1.6, seg=8)]
    prof = [(12.6, 0), (12.9, 3.2), (12.0, 7.4), (9.8, 11.6), (6.6, 15.0), (3.4, 17.2)]
    o += [lathe(0, 41.8, z, prof, '#7D8E9A', TURQ, .62, seg=16)]
    for i in range(8):
        a = math.radians(22.5 + i * 45)
        q = [(r * 1.02 * math.cos(a), 41.8 + y, z + r * 1.02 * math.sin(a)) for r, y in prof]
        o += poly(q, .5, GOLD, GOLD, 1.5)
        b = math.radians(i * 45)
        o += [cyl(14.4 * math.cos(b), 31.4, z + 14.4 * math.sin(b), 1.0, 10.5, BUFF, BE, .8, seg=5), cyl(14.4 * math.cos(b), 41.9, z + 14.4 * math.sin(b), 1.3, 4.6, BUFF, PINK, 1.0, top=.05, seg=5)]
    o += [cyl(0, 58.8, z, 3.6, .7, BUFF, GOLD, 1.4, seg=8), cyl(0, 59.5, z, 2.7, 4.6, DARK, LIT, 1.8, seg=8), cyl(0, 64.1, z, 3.4, 5.2, '#7D8E9A', TURQ, .9, top=.2, seg=8),
          # Progress with her torch
          cyl(0, 69.0, z, .9, 4.2, CREAM, GOLD, 1.3, top=.4, seg=6), beam((0, 72.2, z), (1.5, 75.2, z), .4, CREAM, GOLD, 1.3), bulb(1.5, 75.8, z, .85, '#FFE9A8', 3.0)]
    return o


def local_train(n, c=(VIOLET, '#F2E9FF'), L=19.0):
    """Suburban train standing at a platform."""
    a, b = c
    o = [row(box(0, .6, 0, 2.9, 3.3, L, b, b, .72), n, [0, 0, L + 1]), row(box(0, 1.1, 0, 3.0, .7, L, a, a, 1.0), n, [0, 0, L + 1]), row(box(0, 2.15, 0, 3.02, 1.05, L - 1.6, DARK, LIT, 1.5), n, [0, 0, L + 1]),
         row(box(0, 3.9, 0, 2.6, .3, L - .6, IRON, COOL, .4), n, [0, 0, L + 1])]
    for d in (-L * .3, 0, L * .3):
        o.append(row(box(0, .9, d, 3.06, 2.7, 1.5, '#2A2030', '#FFF0CF', 1.7), n, [0, 0, L + 1]))
    return o


BOARD = (('1', 'BARISH MAIL', '21.03'), ('2', 'BORA BAZAAR', '21.10'), ('3', 'DADAR', '21.17'))


def terminus_hall(L=92.0):
    """The booking hall stretched over the tracks: pointed ribs, a starry blue
    vault, trains on both sides, the big board overhead. y = 0 is the floor."""
    o = []
    bay = 9.2
    n = int(L // bay)
    z0 = -n * bay / 2
    W, H = 31.0, 14.5
    # vault in seven facets per side, painted night blue with gold stars
    pts = [(W / 2, 7.2)] + [(W / 2 * math.cos(t), 7.2 + H * .62 * math.sin(t) ** .92 * 1.0) for t in (math.pi / 2 * q / 4 for q in range(1, 5))]
    pts = pts + [(-x, y) for x, y in pts[-2::-1]]
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
        c, g = (('#123B8C', .5), ('#1A4FB0', .42))[i % 2]
        o.append(sheet((x0, y0, z0), (x0, y0, -z0), (x1, y1, -z0), (x1, y1, z0), c, c, g, t=.3))
    r = random.Random(3)
    for i in range(46):
        q = r.randrange(1, len(pts) - 2)
        u = r.random()
        x, y = pts[q][0] + (pts[q + 1][0] - pts[q][0]) * u, pts[q][1] + (pts[q + 1][1] - pts[q][1]) * u
        o.append(box(x * .97, y - .32, z0 + 3 + r.random() * (L - 8), .34, .05, .34, GOLD, LEMON, 2.4, yaw=45))
    # ribs and columns
    rib = [(x * .955, y - .25) for x, y in pts]
    for q, c in enumerate((GOLD, PINK, TURQ)):
        m = len(range(q, n + 1, 3))
        z = z0 + q * bay
        o += [row(p, m, [0, 0, bay * 3]) for p in poly([(x, y, z) for x, y in rib], .62, BUFF, c, 1.25)]
    for s in (-1, 1):
        x = s * W / 2 * .955
        o += [row(cyl(x, 0, z0, .62, 6.4, '#C98A5A', BE, .7, seg=8), n + 1, [0, 0, bay]), row(cyl(x, 0, z0, .95, .8, BUFF, GOLD, 1.0, seg=8), n + 1, [0, 0, bay]),
              row(cyl(x, 6.2, z0, .62, 1.1, BUFF, GOLD, 1.2, top=1.15, seg=8), n + 1, [0, 0, bay])]
        # platform edge, trains, outer aisle wall with tall windows
        o += [box(s * 9.1, 0, 0, 1.2, .3, L, STONE, LEMON, .7), box(s * 8.42, 0, 0, .16, .34, L, LEMON, LEMON, 1.9)]
        o += moved(local_train(4, ((LEMON, '#5B2FB8'), (CREAM, '#C2501A'))[s > 0]), s * 11.6, -.2, -30)
        o += [box(s * 19.6, 0, 0, .8, 12.2, L, '#7A4436', PINK, .3), sheet((s * W / 2, 7.6, z0), (s * W / 2, 7.6, -z0), (s * 19.6, 12, -z0), (s * 19.6, 12, z0), '#5A2F3A', PINK, .35, t=.3)]
        for q, c in enumerate((PINK, GOLD, TURQ, ORANGE)):
            m = len(range(q, n, 4))
            z = z0 + bay * (q + .5)
            w = [(s * 19.1, 4.6 + b, z + a) for a, b in ogive(4.4, 6.2, 3)]
            o.append(row(dict(shape='loft', color=c, emissive=c, glow=1.15, rings=[[list(map(r3, v)) for v in w], [[r3(v[0] - s * .1), r3(v[1]), r3(v[2])] for v in w]]), m, [0, 0, bay * 4]))
        # hanging lanterns
        o += [row(beam((s * 6.9, 9.2, z0 + bay / 2), (s * 6.9, 13.4, z0 + bay / 2), .07, IRON, COOL, .3), n, [0, 0, bay]), row(cyl(s * 6.9, 8.2, z0 + bay / 2, .55, 1.1, GOLD, LIT, 2.2, top=.35, seg=6), n, [0, 0, bay])]
    # departure board over the way
    b = -L / 2 + 24
    o += [box(0, 8.0, b, 15.5, 5.0, .7, INK, BLUE, .35), *poly([(-7.8, 8.0, b - .4), (7.8, 8.0, b - .4), (7.8, 13.0, b - .4), (-7.8, 13.0, b - .4)], .2, TURQ, TURQ, 2.2, close=True)]
    for i, (p, t, h) in enumerate(BOARD):
        y = 11.5 - i * 1.45
        o += text(p, 6.6, y, b - .4, 1.0, PINK, 2.2) + text(t, .8, y, b - .4, 1.0, LIT, 2.0, fit=8.6) + text(h, -5.9, y, b - .4, 1.0, TURQ, 2.0)
    # clocks on brackets
    for z in (-6, 24):
        o += [disc(0, 11.6, 1.5, z, .5, BUFF, GOLD, 1.4, n=14), disc(0, 11.6, 1.25, z - .5, .06, CREAM, LIT, 1.9, n=14), beam((0, 11.6, z - .65), (0, 12.6, z - .65), .13, INK), beam((0, 11.6, z - .65), (-.7, 11.2, z - .65), .15, INK), beam((0, 13, z), (0, 15.4, z), .2, GOLD, GOLD, 1.0)]
    # far end: gable with a rose window
    z = L / 2 + .3
    o += [arch(0, 0, z, 41, 17.6, 1.2, 15.6, 11.4, BUFF, BE, .5, seg=12), *neon_arch(0, 0, z - .75, 16.2, 11.8, .3, PINK, 2.2, 12)]
    for i in range(10):
        a0, a1 = math.pi * i / 10, math.pi * (i + 1) / 10
        c = (TURQ, PINK, GOLD, BLUE, ORANGE)[i % 5]
        p = lambda a, r: (r * math.cos(a), 3.9 + r * math.sin(a))
        o.append(slab([p(a0 + .03, 12.4), p(a0 + .03, 9.0), p(a1 - .03, 9.0), p(a1 - .03, 12.4)][::-1], z - .7, .1, c, c, 1.1))
    return o


def municipal():
    """Municipal building across the street: two wings and a 72 m tower with a
    cluster of domes. Front = -z."""
    C, E = '#B99A72', '#FFB46A'
    o = []
    for s in (-1, 1):
        o += [box(s * 20, 0, 12, 34, 24, 13, C, E, .36, yaw=-s * 38), box(s * 20, 24, 12, 34.6, .7, 13.8, C, TURQ, 1.4, yaw=-s * 38)]
        for y, c in ((2, ORANGE), (9.5, LIT), (17, LIT)):
            o.append(box(s * 20, y, 12, 34.2, 4.0, 13.3, DARK, c, .85, yaw=-s * 38))
        a = math.radians(-s * 38)
        for i in range(8):
            u = -14.7 + i * 4.2
            o.append(box(s * 20 + u * math.cos(a) - 6.8 * math.sin(a), 0, 12 - u * math.sin(a) - 6.8 * math.cos(a), 1.3, 25, .8, C, E, .55, yaw=-s * 38))
        o += moved(turret(0, 0, 2.6, 27, C, E, .5, PINK), s * 8.6, 0, -1.5)
        o += moved(turret(0, 0, 3.0, 26, C, E, .5, TURQ), s * 34, 0, 24)
    o += [box(0, 0, 6, 15, 34, 15, C, E, .45), box(0, 34, 6, 16.2, .9, 16.2, C, GOLD, 1.3), box(0, 34.9, 6, 12.6, 13, 12.6, C, E, .5), box(0, 47.9, 6, 13.8, .8, 13.8, C, GOLD, 1.3),
          slab([(a, 3 + b) for a, b in ogive(9, 15, 4)], -1.55, .2, DARK, ORANGE, 1.3), slab([(a, 21 + b) for a, b in ogive(7, 10, 4)], -1.55, .2, DARK, LIT, 1.5), disc(0, 41.4, 3.4, -.45, .2, CREAM, '#FFF3CE', 1.8, n=16)]
    o += [cyl(0, 48.7, 6, 5.6, 5, C, E, .7, seg=8), ring(box(0, 49.3, 0, 1.8, 3.6, .3, DARK, LIT, 1.6), 8, 5.2, 0, 6, 22.5, 382.5), cyl(0, 53.7, 6, 6.6, .6, C, PINK, 1.6, seg=8), *onion(0, 54.3, 6, 5.8, '#7D8E9A', PINK, .75, seg=12)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            o += [cyl(sx * 6.4, 34.9, 6 + sz * 6.4, 1.8, 15.5, C, E, .6, seg=8), *onion(sx * 6.4, 50.4, 6 + sz * 6.4, 1.9, '#7D8E9A', TURQ, .8, seg=8)]
    return o


def post_office():
    """Domed general post office."""
    C, E = '#9E8A74', '#FFB46A'
    o = [box(0, 0, 0, 70, 20, 30, C, E, .32), box(0, 20, 0, 71, .7, 31, C, GOLD, 1.0), box(0, 20.7, 0, 27, 5, 24, C, E, .4), cyl(0, 25.7, 0, 11.4, 5, C, E, .5, seg=16), ring(box(0, 26.4, 0, 1.6, 3.4, .3, DARK, LIT, 1.5), 16, 11.3),
         cyl(0, 30.7, 0, 12.4, .6, C, ORANGE, 1.7, seg=16), *dome(0, 31.3, 0, 11.6, '#7D8E9A', ORANGE, .55, seg=16, rings=5, sq=.92, fin=.4)]
    for s in (-1, 1):
        o += moved(turret(0, 0, 2.8, 25, C, E, .5, GOLD), s * 34, 0, -14)
    for y in (2, 11.5):
        o.append(row(box(-30, y, -15.1, 3.4, 5.6, .3, DARK, (ORANGE, LIT)[y > 5], 1.2), 11, [6, 0, 0]))
        o.append(row(box(-35.1, y, -9, .3, 5.6, 3.2, DARK, (ORANGE, LIT)[y > 5], 1.2), 4, [0, 0, 6]))
    return o


# --------------------------------------------------- the local line and below
def kite(x, y, z, k, c, c2, a=0.0):
    """Paper fighter kite with a tail."""
    ca, sa = math.cos(a), math.sin(a)
    f = lambda u, v: (x + (u * ca - v * sa) * k, y + (u * sa + v * ca) * k)
    o = [slab([f(0, 1.25), f(1, 0), f(0, -1), f(-1, 0)], z, .06, c, c, 1.15), slab([f(0, 1.25), f(.5, .3), f(0, 0), f(-.5, .3)], z - .05, .06, c2, c2, 1.3)]
    p = f(0, -1)
    for i in range(3):
        q = (p[0] + (.35 if i % 2 else -.35) * k, p[1] - .7 * k)
        o.append(beam((*p, z), (*q, z), .14 * k, c2, c2, 1.2))
        p = q
    return o


def line_portal(c):
    """Overhead-wire portal across the elevated track."""
    o = []
    for s in (-1, 1):
        o += [beam((s * 8.3, -1.5, 0), (s * 8.3, 9.0, 0), .34, IRON, c, .7), beam((s * 7.5, -1.2, 0), (s * 7.5, 9.0, 0), .2, IRON, c, .5), row(beam((s * 8.3, 0, 0), (s * 7.5, 2.2, 0), .12, IRON, c, .5), 4, [0, 2.2, 0]),
              beam((s * 3.6, 9.1, 0), (s * 3.6, 8.1, 0), .12, CREAM, COOL, .8), bulb(s * 7.9, 9.7, 0, .26, c, 2.8)]
    return o + [box(0, 9.0, 0, 17.6, .24, .24, IRON, c, 1.3), box(0, 10.0, 0, 17.6, .18, .18, IRON, c, .8), row(beam((-8.4, 9.1, 0), (-7.0, 10.0, 0), .12, IRON, c, .5), 6, [2.8, 0, 0])]


def skywalk(a, b, bay=11.0):
    """Curved monsoon roof over the skywalk: hoops of light and sheets of
    blue and turquoise, open to the storm on both sides."""
    n = int((b - a) // bay)
    P = [(7.7 * math.cos(math.pi * i / 6), 5.0 + 4.6 * math.sin(math.pi * i / 6)) for i in range(7)]
    o = []
    for k in range(n + 1):
        f = on(a + k * bay)
        c = (TURQ, PINK, GOLD)[k % 3]
        o += put(poly([(7.7, -.4, 0)] + [(x, y, 0) for x, y in P] + [(-7.7, -.4, 0)], .3, STEEL, c, 1.7), f)
        if k == n:
            break
        g = on(a + (k + 1) * bay)
        for i, ((x0, y0), (x1, y1)) in enumerate(zip(P, P[1:])):
            if i in (0, 5) or (k + i) % 4 == 3:
                continue
            c = ('#1C5FBF', '#12A8A8', '#2A46C8')[(k + i) % 3]
            o.append(sheet(f.p((x0, y0 + .2, .2)), g.p((x0, y0 + .2, -.2)), g.p((x1, y1 + .2, -.2)), f.p((x1, y1 + .2, .2)), c, c, .5))
        for s in (-1, 1):
            o.append(beam(f.p((s * 7.7, 5.0, 0)), g.p((s * 7.7, 5.0, 0)), .16, STEEL, LIT, 1.2))
    return o


def kites(a, b, n, seed=2):
    """Fighter kites riding the wind over the track."""
    o, r = [], random.Random(seed)
    for i in range(n):
        q = a + (b - a) * (i + .5) / n
        o += put(kite(0, 0, 0, r.uniform(1.3, 2.2), CLOTH[i % 8], CLOTH[(i * 3 + 2) % 8], r.uniform(-.7, .7)), on(q).at((-1) ** i * r.uniform(3, 19), r.uniform(15, 22), 0))
    return o


CLOTH = (PINK, TURQ, GOLD, '#FF5A2A', PARROT, VIOLET, '#FF6FB0', BLUE)


def line_dressing(a, b):
    """Along the viaduct: wires, kites over the roofs, dyed cloth hung to dry,
    and the bazaar's awnings and lamps in the street below."""
    o, r = [], random.Random(11)
    s, k = a, 0
    P = []
    while s <= b:
        o += put(line_portal((TURQ, PINK, GOLD)[k % 3]), on(s))
        P.append(s)
        s, k = s + 36, k + 1
    for q0, q1 in zip(P, P[1:]):  # contact wires follow the track
        f, g = on(q0), on(q1)
        for x in (-3.6, 3.6):
            o.append(beam(f.p((x, 8.1, 0)), g.p((x, 8.1, 0)), .07, IRON, LEMON, .9))
    for i in range(12):
        q = a + 14 + (b - a - 20) * i / 12
        x = (-1) ** i * r.uniform(2.0, 17)
        o += put(kite(0, 0, 0, r.uniform(1.4, 2.1), CLOTH[i % 8], CLOTH[(i * 3 + 2) % 8], r.uniform(-.7, .7)), on(q).at(x, r.uniform(15, 21), 0))
    # cloth lengths over the edges of the roofs, both sides
    i, q = 0, a + 8
    while q < b - 6:
        for side in (-1, 1):
            f = on(q + (4 if side > 0 else 0)).at(side * 10.0, 0, 0)
            c = CLOTH[(i * 5 + (side > 0) * 3) % 8]
            y = r.uniform(2.6, 5.4)
            w = 1.5
            o += put([drape([((0, y, -w), (0, y, w)), ((-side * .35, y - 2.4, -w), (-side * .3, y - 2.4, w)), ((side * .1, y - 5.0, -w * .96), (-side * .2, y - 5.0, w))], c, c, .72, up=(1, 0, 0)),
                      beam((0, y + .05, -2.2), (0, y + .05, 2.2), .12, '#B07A3A', WARM, .7)], f)
        i, q = i + 1, q + 10.4
    # street below: awnings and lamps
    i, q = 0, a + 40
    while q < b - 34:
        for side in (-1, 1):
            c = CLOTH[(i * 3 + (side > 0)) % 8]
            f = on(q, 0, 0).at(side * 8.6, 0, 0)
            o += put([sheet((-1.7 * side, 2.5, -2.6), (-1.7 * side, 2.5, 2.6), (1.3 * side, 3.7, 2.6), (1.3 * side, 3.7, -2.6), c, c, .85), box(.3 * side, .0, 0, 1.7, 1.0, 4.6, WOOD, GOLD, .7), box(1.2 * side, 1.0, 0, .3, 2.2, 5.0, DARK, LIT, 1.2)], f)
        i, q = i + 1, q + 9.6
    return o


# ------------------------------------------------------------- Bazaar Gate
def scalloped(w, h, n=7):
    """Cusped arch outline from left springing to right."""
    o = []
    for i in range(n):
        a0 = math.pi * i / n
        a1 = math.pi * (i + 1) / n
        for t in (0, .5):
            a = a0 + (a1 - a0) * t
            k = .93 if t == 0 else 1.05
            o.append((w / 2 * k * math.cos(a), h * k * math.sin(a)))
    return o + [(-w / 2 * .93, 0)]


def market_gate(word='BAZAAR GATE'):
    """Painted gateway: cusped arch, striped piers, peacocks in neon."""
    C, E = '#8E2A6A', PINK
    o = [arch(0, 0, 0, 24, 13.4, 1.8, 15.6, 9.9, C, E, .34, seg=12), box(0, 13.4, 0, 25, .5, 2.6, GOLD, GOLD, 1.5)]
    pts = [(x, 2.6 + y, -1.05) for x, y in scalloped(16.4, 8.0, 9)]
    o += poly(pts, .32, TURQ, TURQ, 2.2)
    o += text(word, 0, 11.4, -.95, 1.45, LIT, 2.4)
    for s in (-1, 1):
        for i in range(5):
            o.append(box(s * 10, 1.0 + i * 2.5, -.98, 3.6, 1.1, .14, (GOLD, TURQ)[i % 2], (GOLD, TURQ)[i % 2], .95))
        o += onion(s * 10, 13.9, 0, 1.7, TURQ, TURQ, .9, seg=8) + [box(s * 7.9, 0, -.95, .22, 9.6, .22, GOLD, GOLD, 2.0)]
        # peacock: fan of feathers in tubes
        for i in range(6):
            a = math.radians(24 + i * 26)
            c = (TURQ, BLUE, PARROT)[i % 3]
            p = (s * 4.7 + 2.1 * math.cos(a), 14.0 + 2.3 * math.sin(a), -.6)
            o += [beam((s * 4.7, 14.0, -.6), p, .15, c, c, 2.0), bulb(*p, .24, GOLD, 2.6)]
    o += onion(0, 13.9, 0, 2.2, GOLD, ORANGE, 1.0, seg=10)
    return o


def stall(s, i):
    """One market bay on side s; counter at |x| 7.1-8.6, goods by kind."""
    X = lambda u: s * u
    c = CLOTH[(i * 3 + (s > 0)) % 8]
    o = [box(X(8.1), 0, 0, 1.6, 1.0, 5.2, WOOD, GOLD, .55), box(X(7.22), .1, 0, .12, .8, 5.2, c, c, 1.0), box(X(9.6), .2, 0, .3, 5.4, 6.2, *(('#C4561E', '#E86A24'), ('#8E2F6E', '#D0459A'), ('#1F7F86', '#28B0B4'))[(i + (s > 0)) % 3], .72),
         sheet((X(6.75), 3.5, -2.9), (X(6.75), 3.5, 2.9), (X(9.5), 5.0, 2.9), (X(9.5), 5.0, -2.9), c, c, .95), box(X(6.72), 3.1, 0, .1, .45, 5.8, CREAM, CREAM, 1.1)]
    k = i % 5
    if k == 0:    # mangoes and oranges in pyramids
        for z, f in ((-1.7, '#FFB01E'), (0, '#FF7A14'), (1.7, '#FF4A2A')):
            o += [cyl(X(8.0), 1.0, z, .82, 1.25, f, f, 1.05, top=.08, seg=6)]
    elif k == 1:  # bolts of silk
        for q in range(4):
            f = CLOTH[(i + q * 3) % 8]
            o += [cyl(X(8.2), 1.0, -1.9 + q * 1.25, .42, 1.9 - .2 * (q % 2), f, f, .95, seg=6)]
        o += [drape([((X(9.3), 5.0, -1.6), (X(9.3), 5.0, .2)), ((X(8.9), 3.2, -1.6), (X(8.9), 3.2, .2)), ((X(9.2), 1.2, -1.6), (X(9.2), 1.2, .2))], TURQ, TURQ, .8, up=(1, 0, 0))]
    elif k == 2:  # brass pots
        for z in (-1.6, 0, 1.6):
            o.append(lathe(X(8.0), 1.0, z, [(.3, 0), (.6, .4), (.3, .9), (.42, 1.1)], '#D99A2E', GOLD, 1.0, seg=6))
    elif k == 3:  # flower heaps and hanging strings
        for z, f in ((-1.7, MARI[0]), (0, PINK), (1.7, MARI[1])):
            o.append(ball(X(8.0), 1.0, z, [.85, .8, .8], f, f, 1.05, seg=6, rings=2, half=True))
        for z in (-2.2, -1.1, 0, 1.1, 2.2):
            o.append(post(X(6.95), 2.0, z, 1.5, .24, MARI[0], (MARI[0], MARI[1], PINK)[int(z * 10) % 3], 1.15))
    else:         # bangles on rods, umbrellas
        for q, f in enumerate((PINK, TURQ, GOLD, PARROT)):
            o.append(cyl(X(8.0), 1.0, -1.8 + q * 1.2, .34, 1.5, f, f, 1.2, seg=6))
        for z, f in ((-1.5, RED), (1.4, BLUE)):
            o.append(cyl(X(7.9), 3.2, z, 1.05, .55, f, f, 1.05, top=.05, seg=8))
    return o


def market(a, b, bay=7.0):
    """Covered market street: stalls both sides, patchwork tarpaulins on
    bamboo, bulbs and marigold swags, monsoon light between the sheets."""
    o = []
    n = int((b - a) // bay)
    for i in range(n):
        s = a + bay * (i + .5)
        f = on(s, 0, 0)
        for side in (-1, 1):
            o += put(stall(side, i), f)
            o += put([post(side * 6.9, 0, -bay / 2, 8.6, .34, '#C08A48', WARM, .8), post(side * 9.7, 0, -bay / 2, 7.0, .3, '#C08A48', WARM, .6)], f)
        c0, c1, c2 = CLOTH[(i * 5) % 8], CLOTH[(i * 5 + 3) % 8], CLOTH[(i * 7 + 1) % 8]
        d = bay * .47
        o += put([beam((-9.7, 8.0, -bay / 2), (0, 10.2, -bay / 2), .24, '#C08A48', WARM, .8), beam((0, 10.2, -bay / 2), (9.7, 8.0, -bay / 2), .24, '#C08A48', WARM, .8),
                  drape([((9.9, 7.4, -d), (9.9, 7.4, d)), ((5.6, 8.5, -d), (5.6, 8.5, d)), ((3.0, 9.6, -d), (3.0, 9.6, d))], c0, c0, .62),
                  drape([((-9.9, 7.4, -d), (-9.9, 7.4, d)), ((-5.6, 8.5, -d), (-5.6, 8.5, d)), ((-3.0, 9.6, -d), (-3.0, 9.6, d))], c1, c1, .62)], f)
        if i % 3 != 1:
            o += put([drape([((3.0, 9.65, -d), (3.0, 9.65, d)), ((0, 9.5, -d), (0, 9.5, d)), ((-3.0, 9.65, -d), (-3.0, 9.65, d))], c2, c2, .62)], f)
        o += put([bulb(x, 7.5 + .5 * (abs(x) < 4), 0, .26, (LIT, '#FFF0CF', GOLD)[(i + q) % 3], 3.0) for q, x in enumerate(((-5.4, 1.8), (-1.8, 5.4))[i % 2])], f)
        o += put(garland((-6.9, 8.4, -bay / 2), (6.9, 8.4, -bay / 2), 1.1, 6, .3, (MARI[i % 3], (PINK, MARI[1])[i % 2]), 1.15), f)
    return o


# ------------------------------------------------------------ Fort arcades
def arcade_bay(w, c, e, glow, k=0, up=True):
    """One bay of a Fort arcade, front towards -z: round arch, lantern, shop
    light behind, a balustrade and a first floor with fan windows."""
    o = [arch(0, 0, .5, w, 6.6, 1.0, w - 1.7, 5.7, c, e, .4, seg=6), box(0, 0, 2.6, w, 6.2, .3, DARK, glow, .9), box(0, 6.6, .3, w, .45, 1.7, c, e, 1.0)]
    if up:
        o += [box(0, 7.05, 1.2, w, 5.8, 1.0, c, e, .34), box(0, 7.6, .62, w * .46, 3.4, .25, DARK, (LIT, '#FFC47A')[k % 2], 1.25), disc(0, 11.0, w * .23, .72, .25, DARK, (TURQ, PINK, GOLD, ORANGE)[k % 4], 1.2, n=6, a0=0, a1=180),
              box(0, 12.85, .8, w, .5, 1.9, c, e, 1.0), box(0, 7.9, -.42, w * .62, .12, .12, IRON, GOLD, .9)]
    if k % 2 == 0:
        o += [post(w / 2, 4.2, -.4, 1.0, .1, IRON, GOLD, .8), bulb(w / 2, 3.9, -.4, .42, LIT, 2.6)]
    return o


SHADES = (('#C9A070', '#FFB468'), ('#D98A6A', '#FF9A70'), ('#C7B48E', '#FFD08A'), ('#B98A9A', '#FF9AB8'))


def arcades(ranges, w=9.8):
    """Arcades on both sides, set forward from the real fronts; `ranges` =
    [(from, to, side)]."""
    o, i = [], 0
    for a, b, side in ranges:
        n = int((b - a) // w)
        for k in range(n):
            s = a + w * (k + .5)
            c, e = SHADES[(k // 4 + (side > 0)) % 4]
            o += put(arcade_bay(w * 1.02, c, e, (WARM, PINK, LIT, TURQ, ORANGE)[(k * 2 + (side > 0)) % 5], k), on(s, side * 8.9, 0, side * 90))
            i += 1
    return o


def town_hall():
    """The old Town Hall: a white Doric portico on a mountain of steps.
    Front = -z."""
    C, E = '#EDEBE0', '#DDF6EE'
    o = [box(0, 0, 12, 78, 5, 24, C, E, .4), box(0, 5, 14, 76, 12, 18, C, E, .42), box(0, 17, 14, 77.5, 1.2, 19.5, C, GOLD, 1.0), box(0, 18.2, 14, 40, 3, 15, C, E, .55)]
    for i in range(6):
        o.append(box(0, 0, -7 + i * 1.5, 34 - i * .7, .85 * (i + 1), 1.5, C, (E, GOLD)[i == 5], .5 + .05 * i))
    o += [row(cyl(-15.4, 5.1, 1.6, 1.15, 10.6, C, E, .85, top=.92, seg=10), 8, [4.4, 0, 0]), box(0, 15.7, 2.2, 36, 1.9, 5, C, E, .8), slab([(-18.6, 17.6), (18.6, 17.6), (0, 23.6)], 2.4, 3.0, C, E, .85),
          *poly([(-18.8, 17.6, -.8), (0, 23.9, -.8), (18.8, 17.6, -.8)], .24, TURQ, TURQ, 2.0, close=True), disc(0, 19.8, 1.4, -.7, .15, GOLD, GOLD, 1.6, n=10), box(0, 5, 4.9, 32, 10, .4, DARK, ORANGE, .95),
          row(box(-13.2, 5.2, 4.6, 2.2, 7.2, .3, DARK, LIT, 1.5), 7, [4.4, 0, 0])]
    for s in (-1, 1):
        o += [row(cyl(s * 34 - 4.2, 5, 3.2, .9, 9.6, C, E, .8, seg=8), 3, [4.2, 0, 0]), box(s * 34, 14.6, 3.4, 13, 1.6, 4, C, E, .8), row(box(s * 23, 7.4, 4.9, 2.4, 5.2, .3, DARK, LIT, 1.3), 2, [s * 4, 0, 0]),
              cyl(s * 18.5, 0, -6.8, .9, 3.2, C, E, .7, seg=6), bulb(s * 18.5, 4.1, -6.8, .75, LIT, 2.8)]
    return o


# ----------------------------------------------------------- Marigold Lane
def diya(x, y, z, k=1.0):
    """Clay lamp with a flame."""
    return [cyl(x, y, z, .16 * k, .22 * k, '#B5532A', ORANGE, 1.0, top=.42 * k, seg=6), cyl(x, y + .22 * k, z, .15 * k, .55 * k, LEMON, '#FFE48A', 3.0, top=.01, seg=4)]


def lotus(x, y, z, r, c, t=.12):
    """Flower pattern of petals facing the runner."""
    o = []
    for i in range(6):
        a = i * math.pi / 3
        ca, sa = math.cos(a), math.sin(a)
        f = lambda u, v: (x + (u * ca - v * sa) * r, y + (u * sa + v * ca) * r)
        o.append(slab([f(.2, 0), f(.62, .26), f(1.1, 0), f(.62, -.26)], z, t, c, c, 1.2))
    return o + [disc(x, y, r * .3, z - .05, t, LEMON, LEMON, 1.8, n=6)]


def marigold(a, b, bay=7.3):
    """Tunnel of marigold garlands: flower ropes on bamboo hoops, curtains of
    strings down the sides, rows of diyas along both kerbs."""
    o = []
    n = int((b - a) // bay)
    W, H = 8.1, 10.4
    pts = [(W * math.cos(math.pi * i / 8), 3.2 + (H - 3.2) * math.sin(math.pi * i / 8)) for i in range(9)]
    fine = [(W * math.cos(math.pi * i / 10), 3.2 + (H - 3.2) * math.sin(math.pi * i / 10)) for i in range(11)]
    hoop = [(W, 0), (W, 1.6)] + fine + [(-W, 1.6), (-W, 0)]
    for i in range(n):
        s = a + bay * (i + .5)
        f = on(s, 0, 0)
        p = []
        for j, (q, r) in enumerate(zip(hoop, hoop[1:])):  # strung blossoms: a rope of cones
            c = (MARI[0], MARI[1], MARI[2], PINK)[(j + i) % 4 if i % 3 else (j % 2)]
            t = math.degrees(math.atan2(q[0] - r[0], r[1] - q[1]))
            p.append(dict(shape='cylinder', color=c, emissive=c, glow=.95, pos=[r3(q[0]), r3(q[1]), 0], rBottom=.54, rTop=.4, height=r3(math.dist(q, r) + .12), seg=5, rot=[0, 0, r3(t)], pivot=[r3(q[0]), r3(q[1]), 0]))
        # curtains
        for side in (-1, 1):
            for j in range(3):
                z = 1.2 + j * 1.8
                c, d = ((MARI[0], MARI[1]), (MARI[1], MARI[2]), (PINK, MARI[1]), (MARI[2], CREAM))[(i + j) % 4]
                y0 = 2.0 + .5 * ((i + j) % 3)
                p += [cyl(side * 7.75, y0 + 1.6, z, .19, 5.2 - y0, c, c, .95, top=.26, seg=4), cyl(side * 7.72, y0, z, .15, 1.7, d, d, 1.05, top=.28, seg=4)]
            p += diya(side * 7.1, .1, .6, 1.3) + diya(side * 7.1, .1, 3.8, 1.3) + [box(side * 7.1, 0, bay / 2, .7, .1, bay * .96, MARI[i % 2], MARI[i % 2], .8)]
        # strings from the crown, short enough to run under
        for j, x in enumerate((-4.6, -2.3, 0, 2.3, 4.6)):
            y1 = 3.2 + (H - 3.2) * math.sqrt(max(0, 1 - (x / W) ** 2))
            c = (MARI[1], MARI[0], PINK, MARI[2])[(i + j) % 4]
            y0 = max(7.3, y1 - 1.9 - .4 * ((i * 2 + j) % 3))
            p += [post(x, y0, bay / 2, y1 - y0, .4, c, c, 1.0)] + ([bulb(x, y0, bay / 2, .34, LEMON, 2.0)] if j % 2 == 0 else [])
        # ropes along the tunnel
        for x, y in (pts[2], pts[6]):
            p.append(beam((x, y - .1, 0), (x, y - .1, bay), .4, MARI[1], MARI[(i + 1) % 2], .9))
        if i % 4 == 1:
            p += lotus(0, 8.6, -.3, 1.35, PINK)
        o += put(p, f)
    return o


def flower_gate(word='SHUBH YATRA'):
    """Festive gate into the lane (a wish for a good journey)."""
    o = [arch(0, 0, 0, 21, 12.6, 1.6, 15.2, 10.0, '#C2410C', ORANGE, .62, seg=12), box(0, 12.6, 0, 22, .5, 2.2, GOLD, GOLD, 1.6)]
    for q, (w, h, c) in enumerate(((15.8, 10.3, LEMON), (17.4, 11.1, PINK))):
        o += neon_arch(0, 0, -.95, w, h, .3, c, 1.9, 10)
    o += [box(0, 13.1, 0, 14.5, 2.5, .6, INK, PINK, .5), *text(word, 0, 13.6, -.35, 1.5, LEMON, 2.4)]
    for s in (-1, 1):
        o += lotus(s * 9.1, 9.4, -.9, 1.25, PINK) + lotus(s * 9.1, 6.4, -.9, 1.1, MARI[1]) + lotus(s * 9.1, 3.6, -.9, 1.1, PINK)
        o += [lathe(s * 9.1, 0, -1.9, [(.45, 0), (.95, .5), (1.05, 1.1), (.5, 1.7), (.7, 2.0)], '#D99A2E', GOLD, 1.1, seg=8), *onion(s * 9.4, 13.1, 0, 1.3, ORANGE, ORANGE, 1.0, seg=8)]
        o += garland((s * 7.2, 12.4, -1.0), (0, 12.4, -1.0), 1.3, 6, .4, (MARI[0], MARI[1]), 1.1)
    return o

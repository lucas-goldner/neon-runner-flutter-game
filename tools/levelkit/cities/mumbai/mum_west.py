"""West side: Marine Drive in the storm, Art Deco houses, the picture house,
the clock tower on the Oval, and a film set on Cross Maidan."""
import math
import random

from mum_geo import END, ROUTE, S, Fr, deck, lev, on, put, spot  # noqa: F401
from mum_kit import *  # noqa: F401,F403
from mum_kit import _p


# -------------------------------------------------------------- Marine Drive
SHORE = [(-645, -790), (-650, -700), (-660, -600), (-680, -500), (-702, -400), (-722, -330), (-755, -230), (-790, -140), (-850, -10), (-905, 85), (-985, 210),
         (-1060, 300), (-1140, 390), (-1225, 480)]


def shore_x(z):
    for (x0, z0), (x1, z1) in zip(SHORE, SHORE[1:]):
        if z0 <= z <= z1:
            return x0 + (x1 - x0) * (z - z0) / (z1 - z0)
    return SHORE[0][0] if z < SHORE[0][1] else SHORE[-1][0]


def necklace():
    """The Queen's Necklace: lamps on the real shoreline, away round the bay
    to Nariman Point, every one with its long reflection."""
    o, left = [], 0.0
    for (x0, z0), (x1, z1) in zip(SHORE, SHORE[1:]):
        L = math.hypot(x1 - x0, z1 - z0)
        t = left
        while t < L:
            x, z = x0 + (x1 - x0) * t / L, z0 + (z1 - z0) * t / L
            near = z < -330
            far = z > -100
            a, b = lev(x + 6, z)
            if not near:
                r = .62 if far else .5
                o += [_at(post(0, 0, 0, 7.4, .3, IRON, WARM, .5), a, 0, b), _at(bulb(0, 7.8, 0, r, '#FFC46A', 3.0), a, 0, b)]
            t += 21 if far else 19
        left = t - L
    return o


def _at(p, x, y, z):
    return put([p], Fr(x, y, z, 0))[0]


def tetrapod(a, k=1.0):
    """Concrete tetrapod: three legs on the ground and one up."""
    o = [cyl(0, .75 * k, 0, .52 * k, 1.75 * k, '#8FA6A2', COOL, .24, top=.36 * k, seg=5)]
    for i in range(3):
        t = a + i * 2 * math.pi / 3
        o.append(beam((0, .85 * k, 0), (1.45 * k * math.cos(t), .15, 1.45 * k * math.sin(t)), .74 * k, '#7C9492', COOL, .2))
    return o


def splash(h, w, seed):
    """A breaker bursting over the sea wall: a turquoise body that curls
    towards the road, a frothing crest, flying spray."""
    r = random.Random(seed)
    o = []
    n = 6
    crest = []
    for i in range(n):
        u = (i + .5) / n * 2 - 1
        x = u * w / 2
        top = h * (1 - .42 * u * u) * r.uniform(.9, 1.0)
        c = r.uniform(1.6, 3.0)  # how far it curls over
        q = w / n * .58
        rows = [((x * .9 - q, .1, .6), (x * .9 + q, .1, .6)), ((x - q * 1.1, top * .5, .5), (x + q * 1.1, top * .5, .5)), ((x * 1.02 - q, top * .86, -c * .3), (x * 1.02 + q, top * .86, -c * .3)),
                ((x * 1.05 - q * .7, top, -c), (x * 1.05 + q * .7, top, -c))]
        o += [drape(rows[:3], '#2FB8B0', '#3FD8CC', .62, t=.5, up=(0, 0, 1)), drape(rows[2:], '#DFFFFA', '#DFFFFA', .95, t=.6, up=(0, 0, 1))]
        crest.append((x * 1.05, top, -c))
    for x, y, z in crest:
        k = r.uniform(.75, 1.25)
        o.append(ball(x + r.uniform(-.4, .4), y + .1, z, [1.3 * k, .7 * k, .9 * k], '#F2FFFC', '#E4FFFA', .8, seg=7, rings=4))
    for q in (-1, 0, 1):
        o.append(ball(q * w * .36, .1, .2, [w * .24, h * (.2 - .05 * abs(q)), 1.8], '#D5FFF8', '#C9FFF6', .72, seg=7, rings=2, half=True))
    for i in range(12):
        o.append(bulb(r.uniform(-w * .8, w * .8), h * r.uniform(.45, 1.3), -r.uniform(1, 4.2), r.uniform(.07, .17), '#E8FFFB', 1.3))
    return o


def sea_front(a, b):
    """Sea wall, tetrapods, foam and breakers along the runner's right."""
    o, r = [], random.Random(4)
    P = [(s, on(s)) for s in range(int(a), int(b) + 1, 12)]
    for (s, f), (_, g) in zip(P, P[1:]):
        x0, x1 = f.p((-12.6, 0, 0)), g.p((-12.6, 0, 0))
        m = [(x0[0] + x1[0]) / 2, 0, (x0[2] + x1[2]) / 2]
        L, yaw = math.dist(x0, x1), math.degrees(math.atan2(x1[0] - x0[0], x1[2] - x0[2]))
        w = Fr(*m, yaw)
        o += put([box(0, 0, 0, 1.9, 1.0, L + .1, '#A9A08C', FLOOD, .34), box(0, 1.0, 0, 2.2, .16, L + .1, CREAM, LIT, .95), box(.98, .35, 0, .08, .12, L, TURQ, TURQ, 1.6)], w)
        # tetrapods tumbled on the shore
        for k in range(2):
            o += put(tetrapod(r.uniform(0, 2), r.uniform(1.25, 1.75)), w.at(-3.8 - k * 3.4 + r.uniform(-.6, .6), r.uniform(-.2, .25), (k - .5) * 5.4 + r.uniform(-1, 1)))
        o += put([box(-11.4 + r.uniform(-1, 1), .05, 0, r.uniform(2.2, 3.4), .3, L * .98, '#BFFFF2', '#9FF5E6', .75, yaw=r.uniform(-4, 4)),
                  box(-17 + r.uniform(-1, 1), .05, 2, 1.0, .22, L * .8, '#7FE6DA', '#7FE6DA', .5, yaw=r.uniform(-7, 7))], w)
    for i, s in enumerate((44, 96, 150, 204, 256)):
        o += put(splash((9.5, 7.6, 11.0, 8.4, 10.2)[i], (12, 9, 14, 10, 13)[i], i), on(s, -15.8, 0, -90))
    return o


# ------------------------------------------------------------------ Art Deco
ICE = [('#FF8FB0', '#FF9DB8', TURQ), ('#7FE3C4', '#8DEBCB', PINK), ('#FFE08A', '#FFE08A', ORANGE), ('#8FC4FF', '#9ACBFF', GOLD), ('#FFB48A', '#FFB993', TURQ),
       ('#C9A6FF', '#CDB0FF', LEMON)]


def deco(w, floors, ice, name, kind=0, d=9.0):
    """Marine Drive apartment house, front towards the runner (-z): banded
    balconies, a stepped prow with tubes of neon, the name in lights."""
    base, em, neon = ice
    fh = 3.5
    h = floors * fh + 1.2
    G = .4
    o = [box(0, 0, d / 2, w, h, d, base, em, G)]
    # eyebrows and window bands
    half = w / 2
    for s in (-1, 1):
        cx = s * (half * .56)
        ww = half * .74
        o += [row(box(cx, 1.5, -.05, ww, 1.75, .25, '#2A1C18', '#FFC97A', 1.1), floors, [0, fh, 0]),
              row(box(s * (half * .56 + .25), 3.6, -.85, ww + 1.9, .28, 1.9, CREAM, em, .85), floors, [0, fh, 0]),
              row(box(s * (half * .56 + .25), 1.0, -1.55, ww + 1.7, .55, .16, base, em, .62), floors, [0, fh, 0])]
        o.append(row(box(cx - ww / 4, 1.5, -.2, .2, h - 3.4, .2, CREAM, em, .7), 3, [ww / 4, 0, 0]))
        if kind != 2 and s > 0:  # rounded corner balconies, on the seen side
            o.append(row(cyl(s * (half - .1), 3.6, .7, 2.0, .28, CREAM, em, .9, seg=10), floors, [0, fh, 0]))
            o.append(row(cyl(s * (half - .1), 1.0, .7, 1.85, .55, base, em, .62, seg=10), floors, [0, fh, 0]))
    # stepped prow
    pw = w * (.2 if kind == 0 else .26)
    o += [box(0, 0, -.6, pw, h + 2.4, 3.4, CREAM, em, .55), box(0, h + 2.4, -.2, pw * .72, 2.0, 2.6, CREAM, em, .62), box(0, h + 4.4, 0, pw * .42, 1.8, 2.0, CREAM, em, .7),
          box(0, h, d / 2, w * .72, 1.0, d * .8, base, em, .5), box(0, h - .1, d / 2, w + .8, .35, d + .8, CREAM, em, .85)]
    # the flank towards the runner
    o += [row(box(w / 2 + .05, 1.5, d * .58, .2, 1.75, d * .56, '#2A1C18', '#FFC97A', 1.05), floors, [0, fh, 0]), row(box(w / 2 + .3, 3.6, d * .52, .9, .28, d * .9, CREAM, em, .85), floors, [0, fh, 0]),
          row(box(w / 2 + .15, 1.5, d * .44, .2, h - 3.4, .2, CREAM, em, .7), 2, [0, 0, d * .28])]
    for u in (-.34, 0, .34):
        o.append(box(u * pw, 3.8, -2.42, .2, h - 1.8 + (2.2 if u == 0 else 0), .16, neon, neon, 2.3))
    if kind == 1:  # sunburst over the door
        for i in range(7):
            a = math.radians(18 + i * 24)
            o.append(beam((0, h + 2.0, -2.5), (pw * .9 * math.cos(a), h + 2.0 + pw * .9 * math.sin(a), -2.5), .16, neon, neon, 2.0))
    if kind == 2:  # porthole windows
        o.append(row(disc(0, 6, .9, -2.5, .1, DARK, LIT, 1.6, n=8), max(1, floors - 2), [0, fh, 0]))
    o += [box(0, 0, -2.4, 3.0, 3.0, .3, DARK, LIT, 1.5), box(0, 3.1, -2.8, 4.8, .3, 1.8, CREAM, neon, 1.1)]
    o += text(name, 0, h + .75, -1.0 if kind == 2 else -2.55, 1.35, neon, 2.2, fit=w * .86)
    return o


def deco_row():
    """Eight houses across the carriageway, turned to the sea."""
    names = ('MEGH MAHAL', 'SAMUDRA', 'BARSAAT', 'NEEL KAMAL', 'CHANDNI', 'SAGAR DEEP', 'TARANG', 'MOTI')
    o = []
    for i, s in enumerate((22, 60, 98, 136, 174, 212, 250)):
        o += put(deco((31, 28, 32, 29, 31, 28, 30)[i], (6, 5, 7, 6, 5, 7, 6)[i], ICE[(i * 5 + 1) % 6], names[i], i % 3), on(s, 33.0, 0, 68))
    # palms on the strip between the carriageways
    for i, s in enumerate(range(16, 285, 27)):
        o += put(palm(0, 0, 7.6 + (i % 3) * .9, lean=.9 + .3 * (i % 2), a=i * .7, lights=(GOLD, PINK, TURQ)[i % 3], fronds=6), on(s, 11.6, 0))
    return o


def corner_house(n=0):
    """Round-fronted Deco block for a street corner; the prow looks along -z."""
    base, em, neon = ICE[(n * 2 + 1) % 6]
    h, R = 24.0, 9.0
    o = [cyl(0, 0, R, R, h, base, em, .42, seg=18), box(-13, 0, R + 6, 26, h - 2, 12, base, em, .4, yaw=38), box(13, 0, R + 6, 26, h - 2, 12, base, em, .4, yaw=-38)]
    for i in range(6):
        y = 3.6 + i * 3.5
        o += [cyl(0, y, R, R + .9, .3, CREAM, em, .95, seg=18), cyl(0, y - 2.1, R, R + .08, 1.5, DARK, ('#FFC97A', '#FFE0A8')[i % 2], 1.1, seg=18),
              box(-13, y, R + 6, 26.6, .3, 13.4, CREAM, em, .9, yaw=38), box(13, y, R + 6, 26.6, .3, 13.4, CREAM, em, .9, yaw=-38),
              box(-13, y - 2.1, R + 6, 26.2, 1.4, 12.2, DARK, '#FFC97A', .85, yaw=38), box(13, y - 2.1, R + 6, 26.2, 1.4, 12.2, DARK, '#FFC97A', .85, yaw=-38)]
    o += [cyl(0, h, R, R * .8, 2.2, CREAM, em, .6, seg=18), cyl(0, h + 2.2, R, R * .55, 2.2, CREAM, em, .7, seg=18), cyl(0, h + 4.4, R, R * .3, 3.4, CREAM, neon, .9, seg=12),
          torus(0, h + 2.3, R, R * .82, .16, 'y', neon, neon, 2.4, seg=18, sides=3), torus(0, h + 4.5, R, R * .57, .16, 'y', neon, neon, 2.4, seg=18, sides=3), post(0, h + 7.8, R, 6, .3, neon, neon, 2.2)]
    for a in (-24, 0, 24):
        t = math.radians(a)
        o.append(box(math.sin(t) * (R + 1.0), 3, R - math.cos(t) * (R + 1.0), .22, h - 1, .22, neon, neon, 2.2, yaw=-a))
    return o


def picture_house():
    """The Deco cinema where Veer Nariman Road meets the Oval: two wings, a
    round stepped tower, a marquee with chasing bulbs. Front = -z."""
    C, E = '#F2DDB8', '#FFD9A0'
    rs = '#C8553C'
    o = []
    for s in (-1, 1):
        o += [box(s * 14.5, 0, 13, 27, 17, 13, C, E, .42, yaw=-s * 34), box(s * 14.5, 17, 13, 27.6, .5, 13.6, rs, SODIUM, .9, yaw=-s * 34),
              box(s * 14.5, 5.6, 13, 27.3, 1.0, 13.3, rs, SODIUM, .7, yaw=-s * 34), box(s * 14.5, 9.2, 13, 27.3, 2.0, 13.3, DARK, '#FFC97A', 1.0, yaw=-s * 34),
              box(s * 14.5, 13.0, 13, 27.3, 1.7, 13.3, DARK, '#FFC97A', 1.0, yaw=-s * 34), box(s * 14.5, .3, 13, 27.3, 3.6, 13.3, DARK, PINK, .75, yaw=-s * 34)]
    y, R = 0.0, 8.2
    for hh, r, c, e, g in ((18, 8.2, C, E, .45), (4.6, 6.8, rs, SODIUM, .75), (4.0, 5.5, C, E, .6), (3.6, 4.2, rs, SODIUM, .8), (3.0, 2.9, C, E, .75)):
        o += [cyl(0, y, 8.5, r, hh, c, e, g, seg=16), torus(0, y + hh, 8.5, r + .1, .17, 'y', TURQ, TURQ, 2.4, seg=16, sides=3)]
        y += hh
    o += [post(0, y, 8.5, 9, .5, PINK, PINK, 2.4), bulb(0, y + 9, 8.5, .7, PINK, 3.0)]
    for a in (-50, -30, 30, 50):
        t = math.radians(a)
        o.append(box(math.sin(t) * 8.3, 5, 8.5 - math.cos(t) * 8.3, .5, 13, .5, PINK, PINK, 2.0, yaw=-a))
    # blade with the name, marquee
    o += [box(0, 7.5, -1.3, 13.4, 5.6, .9, INK, PINK, .4), *poly([(-6.7, 7.5, -1.8), (6.7, 7.5, -1.8), (6.7, 13.1, -1.8), (-6.7, 13.1, -1.8)], .22, GOLD, GOLD, 2.2, close=True)]
    o += text('PICTURE', 0, 10.5, -1.8, 1.9, PINK, 2.4) + text('HOUSE', 0, 8.1, -1.8, 1.9, TURQ, 2.4)
    o += [cyl(0, 4.4, 4.0, 9.6, .9, INK, GOLD, .5, seg=16), torus(0, 4.4, 4.0, 9.7, .15, 'y', GOLD, GOLD, 2.4, seg=16, sides=3), torus(0, 5.3, 4.0, 9.7, .15, 'y', GOLD, GOLD, 2.4, seg=16, sides=3),
          ring(bulb(0, 4.85, 0, .24, LIT, 3.0), 26, 9.75, 0, 4.0), cyl(0, 0, 6.4, 7.4, 4.4, DARK, LIT, 1.1, seg=14)]
    return o


def footbridge():
    """Station footbridge over the road, all lit windows and clocks."""
    P = '#5C2B4A'
    o = []
    for s in (-1, 1):
        o += [box(s * 9.6, 0, 0, 4.4, 9.2, 5.0, P, PINK, .2), box(s * 9.6, 1.0, 0, 4.5, 2.6, 5.1, DARK, LIT, 1.1), row(box(s * 9.6, 4.6, 0, 4.6, .16, 5.2, TURQ, TURQ, 1.9), 3, [0, 1.5, 0]),
              cyl(s * 9.6, 14.2, 0, 3.4, 1.8, P, PINK, .45, top=.2, seg=4)]
    o += [box(0, 9.0, 0, 38, .7, 4.2, IRON, COOL, .35), box(0, 9.7, 0, 38, 2.9, 3.8, P, PINK, .2), box(0, 10.3, 0, 38.2, 1.5, 3.9, DARK, '#FFD592', 1.15), box(0, 12.6, 0, 39, .5, 5.4, '#C24A2E', SODIUM, .75),
          row(box(-18, 9.7, 0, .3, 2.9, 4.0, P, PINK, .4), 16, [2.4, 0, 0]), box(0, 8.86, -2.2, 38, .18, .18, TURQ, TURQ, 2.3)]
    o += [box(0, 13.1, -.6, 16.5, 2.6, .6, INK, TURQ, .35), *text('CHURCHGATE', 0, 13.55, -.95, 1.6, LIT, 2.4), box(0, 15.7, -.6, 17, .16, .8, GOLD, GOLD, 2.2)]
    for x in (-11.6, 11.6):
        o += [disc(x, 14.6, 1.6, -.5, .5, IRON, GOLD, .9), disc(x, 14.6, 1.35, -1.0, .06, CREAM, LIT, 1.7), beam((x, 14.6, -1.1), (x, 15.6, -1.1), .14, INK), beam((x, 14.6, -1.1), (x - .7, 14.3, -1.1), .14, INK)]
    return o


# ------------------------------------------------------------------ the Oval
def clock_tower():
    """Rajabai Clock Tower, 85 m: porch, tapering Venetian-Gothic shaft, the
    four glowing dials, an octagonal crown and its spire. Front = -z."""
    B, E = '#C9A878', '#FFBE78'
    o = [box(0, 0, 0, 17, 1.2, 17, B, E, .4), box(0, 1.2, 0, 15, 15.5, 15, B, E, .42), box(0, 16.7, 0, 16, .8, 16, B, E, .95)]
    for q in range(4):
        a = q * 90
        f = lambda parts: moved(parts, 0, 0, 0, a)
        # porch arch, lancets up the shaft, clock face
        o += f([slab([(x, 1.2 + y) for x, y in ogive(8.6, 11.5, 4)], -7.55, .25, DARK, SODIUM, 1.0), slab([(x, 1.2 + y) for x, y in ogive(6.4, 9.6, 4)], -7.8, .1, DARK, LIT, 1.5)])
        o += f([gable(0, 16.9, -7.4, 9.4, 4.8, 1.4, B, E, .7)])
        for y, hh in ((21.5, 7.6), (31.5, 7.6)):
            for x in (-3.0, 0, 3.0):
                o += f([slab([(x + u, y + v) for u, v in ogive(1.7, hh, 3)], -5.72, .2, DARK, '#FFCF86', 1.35)])
        o += f([disc(0, 47.6, 4.15, -5.95, .35, B, GOLD, 1.3, n=20), disc(0, 47.6, 3.65, -6.3, .1, CREAM, '#FFF3CE', 1.9, n=20), beam((0, 47.6, -6.5), (0, 50.4, -6.5), .36, INK), beam((0, 47.6, -6.5), (-1.9, 46.4, -6.5), .4, INK)])
        o += f([ring(box(0, 46.9, 0, .22, 1.4, .3, INK), 1, .01)] if False else [])
        o += f([gable(0, 54.2, -4.6, 8.4, 6.0, 1.6, B, E, .8), slab([(u, 54.6 + v) for u, v in ogive(2.6, 3.6, 3)], -5.45, .1, DARK, LIT, 1.7)])
        # corner buttresses and pinnacles
        o += f([box(6.6, 1.2, -6.6, 3.0, 20.5, 3.0, B, E, .5, top=.8), cyl(6.6, 21.7, -6.6, 1.35, 5.4, B, E, .8, top=.05, seg=4),
                box(5.3, 17, -5.3, 2.1, 36.6, 2.1, B, E, .62), cyl(5.3, 53.6, -5.3, 1.5, 8.4, B, E, .9, top=.05, seg=6), bulb(5.3, 62, -5.3, .42, GOLD, 2.4)])
    o += [box(0, 17.5, 0, 11.4, 24, 11.4, B, E, .42), box(0, 41, 0, 12.4, 1.1, 12.4, B, E, .95), box(0, 42.1, 0, 11.6, 11.4, 11.6, B, E, .5), box(0, 53.4, 0, 12.6, .9, 12.6, B, E, 1.0),
          cyl(0, 54.3, 0, 4.9, 12.6, B, E, .55, seg=8), cyl(0, 57.2, 0, 4.96, 6.2, DARK, '#FFD590', 1.5, seg=8), ring(box(0, 56.4, 0, .9, 8.2, .9, B, E, .7), 8, 4.75, a0=22.5, a1=382.5),
          cyl(0, 66.6, 0, 5.4, .8, B, E, 1.0, seg=8), ring(cyl(0, 67.4, 0, .7, 4.0, B, E, .9, top=.04, seg=4), 8, 4.5, a0=22.5, a1=382.5),
          cyl(0, 67.2, 0, 4.1, 17.2, '#A98658', E, .62, top=.12, seg=8), torus(0, 72.5, 0, 2.95, .2, 'y', TURQ, TURQ, 1.8, seg=8, sides=3), torus(0, 77.5, 0, 1.75, .18, 'y', TURQ, TURQ, 1.8, seg=8, sides=3),
          post(0, 84.2, 0, 4.4, .3, GOLD, GOLD, 2.2), bulb(0, 88.6, 0, .6, GOLD, 3.0)]
    # the library beside it: a long arcade under a steep roof
    for s in (-1, 1):
        o += [box(s * 21, 0, 2, 26, 12.5, 12, B, E, .3), gable(s * 21, 12.5, 2, 13.4, 6.2, 27, '#6B4B3A', WARM, .35, yaw=90), box(s * 21, 12.3, 2, 26.6, .5, 12.8, B, E, .9),
              row(slab([(s * 21 - 10.4 + u, .8 + v) for u, v in ogive(2.7, 4.8, 3)], -4.05, .15, DARK, SODIUM, 1.1), 6, [4.16, 0, 0]),
              row(slab([(s * 21 - 10.4 + u, 7.0 + v) for u, v in ogive(2.3, 4.0, 3)], -4.05, .15, DARK, '#FFD590', 1.2), 6, [4.16, 0, 0]),
              cyl(s * 34.5, 0, -3.4, 2.4, 15, B, E, .5, seg=8), cyl(s * 34.5, 15, -3.4, 2.8, 6.5, B, E, .8, top=.05, seg=8)]
    return o


def oval(palms, masts):
    """Palms round the maidan, floodlight masts, a rain-soaked cricket pitch."""
    o = []
    for i, (x, z) in enumerate(palms):
        a, b = lev(x, z)
        o += put(palm(0, 0, 9 + (i * 7 % 4), lean=1.2 + .5 * (i % 3), a=i * 1.3, lights=(GOLD, PINK, TURQ, GOLD)[i % 4]), Fr(a, 0, b, 200 + (i * 37) % 50))
    for x, z, a in masts:
        q = spot(x, z, (math.sin(math.radians(a)), math.cos(math.radians(a))))
        o += put([post(0, 0, 0, 24, .8, STEEL, COOL, .4), box(0, 22.5, .3, 6.4, 4.4, .5, IRON, COOL, .3)] + [row(disc(-2.2 + 1.47 * i, 25.6, .55, 0, .1, CREAM, '#FFF6DC', 2.6, n=6), 3, [0, -1.35, 0]) for i in range(4)], q)
    return o


# ------------------------------------------------------------ Film Set Street
def head(x, y, r, skin, shade, hair, style=0):
    """Abstract painted head: plain planes of colour, no likeness of anybody.
    x to the runner's right, as on a canvas."""
    f = lambda pts, c, g, z: cut([(x + a * r, y + b * r) for a, b in pts], 0, 0, z, .05, c, c, g)
    o = [f([(-.62, -1.5), (.62, -1.5), (.42, -.7), (-.42, -.7)], shade, .8, -.1),
         f([(-.7, .25), (-.52, -.55), (-.12, -1.02), (.22, -1.02), (.6, -.5), (.74, .25), (.5, .95), (-.5, .95)], skin, .9, -.16),
         f([(.08, .95), (.02, -1.02), (.22, -1.02), (.6, -.5), (.74, .25), (.5, .95)], shade, .85, -.22)]
    if style == 0:    # hero: swept hair, dark glasses, moustache
        o += [f([(-.86, .1), (-.62, .62), (-.1, .72), (.5, .5), (.76, .05), (.98, .6), (.72, 1.25), (.1, 1.5), (-.6, 1.3), (-.95, .8)], hair, .7, -.28),
              f([(-.66, .3), (.72, .3), (.68, 0), (.42, -.16), (.14, -.02), (.02, .14), (-.1, -.02), (-.36, -.16), (-.6, 0)], INK, .3, -.34),
              f([(-.36, -.42), (0, -.3), (.42, -.42), (.3, -.56), (0, -.48), (-.26, -.56)], hair, .7, -.34)]
    elif style == 1:  # heroine: long hair, closed eyes, lips, earrings
        o += [f([(-.7, .2), (-.5, .75), (.1, .86), (.6, .55), (.76, .1), (.95, -1.2), (1.45, -1.4), (1.2, .5), (.7, 1.3), (-.1, 1.5), (-.85, 1.1), (-1.15, .1), (-1.3, -1.3), (-.8, -1.1)], hair, .75, -.28),
              f([(-.48, .1), (-.3, .0), (-.1, .1), (-.3, -.1)], INK, .3, -.34), f([(.2, .1), (.4, .0), (.6, .1), (.4, -.1)], INK, .3, -.34),
              f([(-.18, -.52), (.02, -.44), (.24, -.52), (.02, -.72)], RED, 1.3, -.34), f([(-.86, -.5), (-.74, -.36), (-.62, -.5), (-.74, -.9)], GOLD, 1.8, -.34), f([(.72, -.5), (.84, -.36), (.96, -.5), (.84, -.9)], GOLD, 1.8, -.34)]
    else:             # villain: cap of hair, eye patch, pointed beard
        o += [f([(-.78, .3), (-.3, .68), (.3, .5), (.8, .3), (.7, 1.05), (.2, 1.3), (-.5, 1.2)], hair, .7, -.28), f([(-.8, .5), (.84, .22), (.84, .1), (-.8, .38)], INK, .3, -.33),
              f([(.14, .34), (.62, .28), (.52, -.12), (.24, -.08)], INK, .3, -.36), f([(-.5, .16), (-.12, .1), (-.3, -.02)], '#FFF3CE', 1.6, -.34), f([(-.4, -.36), (.46, -.36), (.3, -.95), (.05, -1.45), (-.2, -.95)], hair, .7, -.33)]
    return o


POSTERS = [
    # title, second line (or none), background, rays, moon, letters, heads [(x, y, r, skin, shade, hair, style)]
    ('BARISH', '', '#0B6E7A', '#13A7A0', '#FFD66B', '#FF2E88', [(-1.5, 7.6, 1.75, '#FF9A6A', '#D9527A', '#1B1040', 1), (1.7, 8.2, 1.6, '#FFC07A', '#E0663A', '#15102E', 0)]),
    ('TAXI NO 7', 'TEZ. TEZ. TEZ!', '#B3123A', '#FF5A1E', '#FFC21A', '#FFE04A', [(0, 7.9, 2.15, '#FFB46A', '#C93A2A', '#16102A', 0)]),
    ('NEELA TOOFAN', '', '#1A2A9A', '#2F6BFF', '#8FF0FF', '#FFFFFF', [(0, 7.8, 2.1, '#7FD6FF', '#2B7BE0', '#0B0A2A', 2)]),
    ('MASALA MAIL', '', '#D9480F', '#FFB01E', '#FFF0B0', '#7A0F4A', [(-1.7, 8.0, 1.6, '#FFD09A', '#E06A4A', '#2A1038', 0), (1.6, 7.6, 1.7, '#FFB08A', '#D9486A', '#1B1040', 1)]),
    ('CHAI AUR CHAAND', '', '#3B1A78', '#7A3FE0', '#FFE9A8', '#FFB01E', [(0, 7.7, 2.05, '#F7A6C8', '#A34ACB', '#160B30', 1)]),
    ('RAJA ROCKET', '', '#0E7A4A', '#35E07A', '#FFE04A', '#FF3A2E', [(0, 7.9, 2.1, '#FFC98A', '#D9702A', '#101A2A', 0)]),
    ('DO DIL EK TRAIN', '', '#B01E7A', '#FF5FA8', '#FFD66B', '#FFF0CF', [(-1.6, 7.6, 1.7, '#FFB98A', '#D94A6A', '#200E3A', 1), (1.7, 8.1, 1.65, '#FFCF9A', '#DE7A3A', '#120E2A', 0)]),
    ('BIJLI BOSS', '', '#111733', '#C21E3A', '#FF6A14', '#FFC21A', [(0, 7.8, 2.2, '#FF8A5A', '#A31E3A', '#090814', 2)]),
]


def poster(i, w=9.6, h=13.0):
    """Hand-painted hoarding on a bamboo scaffold, face towards the runner."""
    title, line, bg, ray, moon, ink, heads = POSTERS[i % len(POSTERS)]
    o = [box(0, .8, .3, w, h, .35, bg, bg, .75)]
    c = (0, 7.6)
    for k in range(7):  # sun rays, clipped to the canvas
        a0, a1 = math.radians(k * 51.4 + i * 9), math.radians(k * 51.4 + i * 9 + 23)
        q = []
        for a in (a0, a1):
            dx, dy = math.cos(a), math.sin(a)
            t = min((w / 2 - .1) / abs(dx) if dx else 99, ((h + .7 - c[1]) if dy > 0 else (c[1] - 1.0)) / abs(dy) if dy else 99)
            q.append((dx * t, c[1] + dy * t))
        o.append(cut([c, *q], 0, 0, .1, .04, ray, ray, .8))
    o.append(cut([(3.15 * math.cos(t * math.pi / 7), c[1] + 3.15 * math.sin(t * math.pi / 7)) for t in range(14)], 0, 0, .04, .05, moon, moon, 1.0))
    for hd in heads:
        o += head(*hd)
    o.append(cut([(-w / 2, 1.0), (w / 2, 1.0), (w / 2, 4.6), (-w / 2, 3.7)], 0, 0, -.4, .06, INK, bg, .25))
    o += text(title, 0, 2.35, -.5, 1.9, ink, 1.5, fit=w * .9, tilt=2.4) + [box(0, 1.35, -.45, w * .62, .28, .06, moon, moon, 1.2)]
    if line:
        o += text(line, 0, 4.0, -.52, .8, '#FFF6DC', 1.5, fit=w * .7)
    # frame, scaffold, lamps
    o += [box(0, h + .8, .2, w + .7, .3, .7, GOLD, GOLD, 1.5), box(0, .55, .2, w + .7, .28, .7, GOLD, GOLD, 1.5), box(-w / 2 - .2, .6, .2, .3, h + .4, .6, GOLD, GOLD, 1.3), box(w / 2 + .2, .6, .2, .3, h + .4, .6, GOLD, GOLD, 1.3)]
    o += [post(s * w * .32, 0, 1.4, h + 2.2, .3, '#B07A3A', WARM, .5) for s in (-1, 1)] + [beam((-w / 2, 4 + 5 * j, 1.3), (w / 2, 5 + 5 * j, 1.3), .2, '#B07A3A', WARM, .5) for j in (0, 1)]
    for x in (-w * .26, w * .26):
        o.append(box(x, h + 1.6, -1.3, 1.5, .3, .5, CREAM, '#FFF0CF', 2.6))
    return o


def clapper():
    """The gate to the set: a giant clapperboard, its arm about to fall."""
    W, y = 25, 8.6
    o = [box(0, y, 0, W, 7.4, .9, '#151A22', COOL, .28), box(0, y - .2, -.5, W + .4, .2, .3, TURQ, TURQ, 2.0)]
    for s in (-1, 1):
        o += [box(s * 10.4, 0, 0, 1.3, y + .1, 1.3, '#3A2A20', WARM, .5), box(s * 10.4, .1, -.7, .3, y - .4, .1, GOLD, GOLD, 1.9), box(s * 10.4, 0, 0, 2.6, 1.0, 2.6, '#3A2A20', WARM, .5)]
    for k in range(9):  # striped bar and raised arm (hinge on the left)
        x = W / 2 - W / 9 * (k + .5)
        c, g = ((CREAM, 1.35), (INK, .12))[k % 2]
        q = W / 9 / 2
        o.append(slab([(x - q, y + 7.5), (x + q, y + 7.5), (x + q - 1.0, y + 9.6), (x - q - 1.0, y + 9.6)], -.1, .9, c, c, g))
        a = math.radians(17)
        px, py = W / 2, y + 9.9
        rot = lambda u, v: (px - (u * math.cos(a) - v * math.sin(a)), py + u * math.sin(a) + v * math.cos(a))
        u = W / 9 * (k + .5)
        o.append(slab([rot(u + q, 0), rot(u - q, 0), rot(u - q + 1.0, 2.1), rot(u + q + 1.0, 2.1)], -.1, .9, c, c, g))
    o += [disc(W / 2 - .4, y + 9.6, .8, -1.1, .2, GOLD, GOLD, 1.8, n=8)]
    o += text('BARISH', -4.6, y + 4.0, -.6, 2.5, PINK, 2.2) + text('SCENE 7', 6.8, y + 4.5, -.6, 1.4, CREAM, 1.6) + text('TAKE 3', 6.8, y + 2.0, -.6, 1.4, GOLD, 1.8) + text('BOMBAY RAIN UNIT', -4.4, y + 1.5, -.6, 1.05, TURQ, 1.7)
    o += [beam((2.0, y + .6, -.55), (2.0, y + 6.9, -.55), .1, CREAM, CREAM, 1.0), beam((-W / 2 + .6, y + 3.5, -.55), (W / 2 - .6, y + 3.5, -.55), .1, CREAM, CREAM, 1.0)]
    return o


def reel(x, y, z, r, neon):
    """Film reel standing on edge, facing the runner."""
    o = [torus(x, y, z, r, .28, 'z', STEEL, neon, 1.6, seg=18, sides=4), disc(x, y, r * .3, z - .1, .3, STEEL, COOL, .6, n=8), disc(x, y, r * .96, z + .25, .12, '#2A2238', neon, .28, n=18)]
    for i in range(5):
        a = i * 2 * math.pi / 5 + .3
        o.append(disc(x + r * .6 * math.cos(a), y + r * .6 * math.sin(a), r * .24, z + .02, .12, INK, LIT, 1.2, n=8))
    return o


def filmstrip(neon=GOLD):
    """Two reels with the film running over the street between them."""
    o = []
    for s in (-1, 1):
        o += reel(s * 11.2, 5.2, 0, 3.4, (PINK, TURQ)[s > 0]) + [box(s * 11.2, 0, .3, 1.0, 5, .9, '#3A2A20', WARM, .5), box(s * 11.2, 0, .3, 4.6, .8, 2.4, '#3A2A20', WARM, .5)]
    n = 12
    P = [(11.2 * math.cos(math.pi * i / n) * 1.04, 8.4 + 6.0 * math.sin(math.pi * i / n) ** .8) for i in range(n + 1)]
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(P, P[1:])):
        o.append(sheet((x0, y0, -1.4), (x0, y0, 1.4), (x1, y1, 1.4), (x1, y1, -1.4), INK, neon, .35, t=.12))
        c = BRIGHT[i % 6]
        f = lambda t: (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t - .06)
        a, b = f(.12), f(.88)
        o.append(sheet((a[0], a[1], -.85), (a[0], a[1], .85), (b[0], b[1], .85), (b[0], b[1], -.85), c, c, 1.0, t=.03))
    return o


def studio_lamp(x, z, h, aim, c='#FFF3D0'):
    """Film light on a tripod with barn doors and a beam in the rain."""
    f = [beam((x, h, z), (x + 1.3 * math.cos(t), 0, z + 1.3 * math.sin(t)), .13, IRON, COOL, .5) for t in (.3, 2.4, 4.5)]
    s = 1 if aim > 0 else -1
    f += [box(x, h, z, 1.6, 1.6, 1.4, IRON, GOLD, .4), box(x + s * .85, h + .15, z, .12, 1.3, 1.1, CREAM, c, 3.0), box(x + s * 1.1, h + 1.6, z, .9, .1, 1.5, IRON, GOLD, .7), box(x + s * 1.1, h - .1, z, .9, .1, 1.5, IRON, GOLD, .7)]
    return f


def palace_flat():
    """Painted palace at the end of the set: scalloped gate, jharokha windows,
    plainly a canvas flat with its props showing."""
    W, H = 27, 15.5
    C, E = '#E86AA0', '#FF6FA8'
    o = [arch(0, 0, 0, W, H, .5, 15.2, 11.2, C, E, .85, seg=10)]
    n = 9
    for i in range(n):  # scallops
        a = math.pi * (i + .5) / n
        o.append(disc(8.05 * math.cos(a), 3.6 + 8.05 * math.sin(a), 1.1, -.3, .2, GOLD, GOLD, 1.3, n=8))
        o.append(disc(8.4 * math.cos(a), 3.6 + 8.4 * math.sin(a), .84, -.5, .12, C, E, .9, n=8))
    for s in (-1, 1):
        o += [box(s * 7.75, 0, -.3, .5, 3.8, .5, GOLD, GOLD, 1.4), box(s * 11.3, 0, -.35, .35, H, .2, GOLD, GOLD, 1.2)]
        for y in (2.2, 8.2):
            o += [slab([(s * 10.9 + a - (0), y + b) for a, b in ogive(2.4, 4.0, 3)], -.3, .2, TURQ, TURQ, 1.1), slab([(s * 10.9 + a, y + .3 + b) for a, b in ogive(1.6, 3.1, 3)], -.55, .1, '#3A0F4A', LIT, 1.3)]
        o += onion(s * 11.4, H + .2, 0, 1.9, TURQ, TURQ, .85, seg=8) + [box(s * 11.4, H, 0, 3.6, .5, 1.2, GOLD, GOLD, 1.3), beam((s * 9, 11, .4), (s * 10.5, 0, 6), .3, '#B07A3A', WARM, .6), beam((s * 12.5, 13, .4), (s * 13, 0, 6.5), .3, '#B07A3A', WARM, .6)]
    o += onion(0, H + 1.2, 0, 3.2, LEMON, GOLD, .8, seg=10) + [box(0, H, 0, 7.4, 1.3, 1.4, GOLD, GOLD, 1.3), box(0, H, 0, W + .6, .35, .9, GOLD, GOLD, 1.5)]
    o += text('RANG MAHAL', 0, 12.6, -.35, 1.5, LIT, 2.2)
    return o


def film_street(a, b):
    """Posters, lamps and strings of bulbs down both sides."""
    o = []
    n = 0
    s = a
    while s < b:
        side = 1 if n % 2 else -1
        o += put(poster(n), on(s, side * 13.6, 0, -side * 27))
        if n % 2 == 0:
            o += put(studio_lamp(0, 0, 3.4, -side), on(s + 12, side * -8.6, 0))
        if n % 3 == 1:
            o += put(lights((9.5, 11.5, 0), (-9.5, 11.5, 6), 2.0, 12, (LIT, PINK, TURQ)), on(s + 14, 0, 0))
        n += 1
        s += 28.5
    return o


def camera_crane():
    """Camera on a crane arm, leaning over the edge of the street."""
    o = [box(0, 0, 0, 3.0, .9, 4.4, IRON, GOLD, .5), row(cyl(-1.6, .1, -1.5, .5, .4, INK, COOL, .3, seg=8), 2, [0, 0, 3]), box(0, .9, 0, 1.0, 3.0, 1.0, GOLD, GOLD, .9)]
    o += [beam((0, 3.8, 0), (-3.2, 9.4, -6), .5, GOLD, GOLD, 1.1), beam((0, 3.8, 0), (1.2, 2.2, 2.6), .7, GOLD, GOLD, .9), box(1.4, 1.4, 3.0, 1.6, 1.4, 1.2, IRON, COOL, .5)]
    o += [box(-3.3, 8.9, -6.4, 1.1, 1.2, 2.2, '#20242C', COOL, .6), cyl(-3.3, 10.1, -6.9, .55, .3, STEEL, COOL, .8, seg=8), cyl(-3.3, 10.1, -5.8, .55, .3, STEEL, COOL, .8, seg=8), box(-3.3, 9.2, -7.8, .6, .6, .7, INK, RED, 1.5), bulb(-3.3, 10.8, -5.6, .2, RED, 3.0)]
    return o

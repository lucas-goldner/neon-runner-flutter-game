"""The Sambadrome: stands, four giant floats and the arch at its end.

Floats use the along-track frame: +z running direction, +x to the runner's
left, so everything that is to be read by the runner faces -z.
"""
from rio_base import *

BLUE = '#1E78FF'
LEAF, LEAF_E = '#12A070', '#10B878'


def leaf(x, y, z, L, w, a, tilt=0.0, col=LEAF, e=LEAF_E, g=1.0, rib=SUN, bend=.25):
    """Pointed leaf growing from (x, y, z) in the plane facing the runner; a =
    direction in degrees (0 = +x, 90 = up), tilt = lean towards the runner."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    rings, mid = [], []
    for t, q in ((0, .12), (.25, .8), (.55, 1.0), (.82, .55), (1, .04)):
        u, v = L * t, L * bend * t * t
        px, py, pz = x + c * u + s * v * .4, y + s * u - abs(c) * v, z - tilt * L * t
        rings.append([(px - s * w * q / 2, py + c * w * q / 2, pz), (px, py, pz - .1 * w * q), (px + s * w * q / 2, py - c * w * q / 2, pz), (px, py, pz + .06 * w)])
        mid.append((px, py, pz - .13 * w * q - .02))
    o = [loft(rings, col, e, g, caps=False)]
    if rib:
        o += poly(mid[::2], .09 * w, rib, rib, 1.6)
    return o


def hibiscus(x, y, z, r, col=PINK, core=SUN, n=5, a0=18):
    o = []
    for i in range(n):
        a = math.radians(a0 + 360 * i / n)
        o.append(ball(x + math.cos(a) * r * .56, y + math.sin(a) * r * .56, z, (r * .56, r * .4, r * .16), mix(col, WHITE, .1), col, 1.15, seg=7, rings=3, rot=[0, 0, math.degrees(a)]))
    o += [ball(x, y, z - r * .16, r * .24, RED, RED, 1.3, seg=6, rings=4), beam((x, y, z - r * .2), (x + r * .16, y + r * .22, z - r * .85), r * .1, core, core, 2.2)]
    return o


def plume(x, y, z, L, a, col, curl=1.0, w=1.5, g=1.05, n=5):
    """Ostrich plume: rises in direction a (degrees) and bends over outwards."""
    e = 1 if math.cos(math.radians(a)) >= 0 else -1
    pts, h, px, py = [(x, y, z)], a, x, y
    for i in range(n):
        h -= e * curl * (6 + 9 * i)
        px += math.cos(math.radians(h)) * L / n
        py += math.sin(math.radians(h)) * L / n
        pts.append((px, py, z - .12 * i))
    rings = []
    for i, (px, py, pz) in enumerate(pts):
        a0, a1 = pts[max(0, i - 1)], pts[min(n, i + 1)]
        dx, dy = a1[0] - a0[0], a1[1] - a0[1]
        m = math.hypot(dx, dy)
        q = w * (.22, .7, 1.0, 1.0, .85, .3)[min(5, round(i * 5 / n))] / 2
        nx, ny = -dy / m * q, dx / m * q
        rings.append([(px + nx, py + ny, pz + .1), (px, py, pz - .3 * q), (px - nx, py - ny, pz + .1), (px, py, pz + .3 * q)])
    return [loft(rings, mix(col, WHITE, .12), col, g, caps=False), *poly([(p[0], p[1], p[2] - .2 * w) for p in pts[:-1]][::2], .12, WHITE, mix(col, WHITE, .5), 1.8)]


def chassis(z0, z1, cols, tier=True):
    """Two halves of a float beside the lanes, with skirts and bulbs."""
    o, d, zc = [], z1 - z0, (z0 + z1) / 2
    a, b = cols[:2]
    for e in (-1, 1):
        o += [box(e * 9.9, .25, zc, 6.0, 1.35, d, mix(a, INK, .35), a, .62), box(e * 9.9, 1.6, zc, 6.3, .28, d + .3, b, b, 1.5),
              box(e * 9.9, 0, zc, 5.6, .3, d - .6, INK)]
        if tier:
            o += [box(e * 10.3, 1.88, zc, 4.7, .95, d - 2.4, mix(b, INK, .3), b, .55), box(e * 10.3, 2.83, zc, 4.9, .2, d - 2.2, a, a, 1.6)]
        n = int(d / 1.7)
        o += [rep(box(e * 6.84, .72, z0 + .9, .16, .42, .42, WHITE, WARM, 2.3), n, dz=(d - 1.8) / max(1, n - 1)),
              rep(box(e * 7.3, .72, z0 - .06, .42, .42, .16, WHITE, WARM, 2.3), 5, e * 1.3)]
    return o


def swags(z, cols, y=6.9, x=7.3):
    """Beaded fringe under a crossing piece."""
    o = []
    for i in range(9):
        t = -x + 2 * x * i / 8
        o.append(ball(t, y, z, .3, WHITE, cols[i % len(cols)], 2.0, seg=6, rings=4))
    return o


# -------------------------------------------------------- 1. gate of plumes
def plume_gate():
    o = chassis(-2.6, 2.6, [VIOLET, SUN], tier=False)
    for e in (-1, 1):
        x = e * 8.6
        o += [cyl(x, 1.8, 0, 1.25, 7.2, mix(PINK, INK, .2), PINK, .8, top=.95, seg=10), torus(x, 2.4, 0, 1.45, .28, SUN, SUN, 1.8, axis='y', seg=12), torus(x, 5.4, 0, 1.25, .22, TURQ, TURQ, 1.9, axis='y', seg=12),
              ball(x, 9.4, -.2, (1.7, 1.7, 1.3), TURQ, TURQ, 1.4, seg=8, rings=5), ball(x, 9.4, -1.2, .85, WHITE, WHITE, 2.4, seg=6, rings=4)]
        for i, (a, L, c) in enumerate(((96, 8.6, SUN), (82, 9.8, ORANGE), (67, 10.4, PINK), (52, 10.4, PINK), (37, 9.8, VIOLET), (22, 8.8, VIOLET), (7, 7.6, TURQ), (-8, 6.4, TURQ))):
            o += plume(x, 9.4, .3 + .12 * (i % 2), L, a if e > 0 else 180 - a, c, w=2.5, curl=.8)
        for i, (a, L, c) in enumerate(((88, 5.2, WHITE), (60, 5.6, SUN), (32, 5.4, WHITE), (5, 4.8, SUN))):
            o += plume(x, 9.4, -.5, L, a if e > 0 else 180 - a, c, w=1.5, curl=.9, g=.95, n=4)
    o += [box(0, 7.3, 0, 16.4, .4, 1.1, SUN, SUN, 1.3), box(0, 7.65, .3, 16.4, 2.5, .5, '#2A0F55', VIOLET, .5), box(0, 10.15, 0, 16.8, .4, 1.1, PINK, PINK, 1.6),
          *text('CARNAVAL', 0, 7.85, -.1, 1.95, [SUN, WHITE], 2.4, gap=1.05), *swags(-.3, [PINK, TURQ, SUN], y=7.2, x=6.9)]
    return o


# ------------------------------------------------------------- 2. the toucan
def toucan():
    """A toucan in profile against a setting sun, perched over the avenue."""
    DARK, SHEEN = '#141330', '#2B2C86'
    o = chassis(-6.5, 6.5, [PARROT, PINK])
    # sun disc and rays
    cy = 16.9
    o += [disc(0, cy, 4.2, 9.7, .7, ORANGE, '#FF5A1E', .95, seg=30), disc(0, cy, 3.4, 8.0, .3, SUN, '#FF9A14', 1.05, seg=30), disc(0, cy, 3.0, 5.6, .2, '#FFE27A', SUN, 1.25, seg=24)]
    for i in range(26):
        a = math.radians(360 * i / 26 + 4)
        r1 = 13.8 if i % 2 else 12.2
        p = lambda r: (r * math.cos(a), cy + r * math.sin(a), 4.1)
        if min(abs(p(r1)[0]), abs(p(10.1)[0])) < 7.4 and min(p(r1)[1], p(10.1)[1]) < 8.2:
            continue
        o.append(beam(p(10.1), p(r1), .75 if i % 2 else .5, (PINK, SUN)[i % 2], (PINK, SUN)[i % 2], 1.7))
    # perch, its leaves and flowers
    o += [beam((-13.4, 7.6, 0), (13.4, 7.7, 0), 1.25, '#7A4A2A', '#C8703A', .55)]
    for e in (-1, 1):
        o += [beam((e * 11.4, 2.6, .4), (e * 11.6, 7.6, 0), 1.3, '#7A4A2A', '#C8703A', .55)]
        for a, L, w in ((20, 5.2, 2.0), (62, 6.0, 2.2), (105, 5.0, 1.9), (-28, 4.6, 1.9), (145, 3.4, 1.4)):
            o += leaf(e * 10.4, 7.6, -.9, L, w, a if e > 0 else 180 - a, .25)
        o += hibiscus(e * 9.2, 5.6, -5.2, 2.0, PINK if e > 0 else ORANGE) + hibiscus(e * 11.6, 4.0, -5.8, 1.5, SUN if e > 0 else PINK, RED)
        for a, L in ((40, 4.4), (90, 5.0), (140, 4.2)):
            o += leaf(e * 10.4, 2.9, -4.6, L, 1.7, a, .2, rib=None)
    # bird: beak to the runner's left, tail to the right
    o += [ball(-1.0, 13.1, 0, (4.1, 6.3, 3.4), DARK, SHEEN, .72, seg=14, rings=8, rot=[0, 0, -38]), ball(3.2, 18.4, 0, 3.4, DARK, SHEEN, .8, seg=14, rings=8),
          ball(3.7, 15.5, -.5, (2.9, 3.2, 3.3), WHITE, WHITE, .95, seg=12, rings=7, rot=[0, 0, -20]), ball(2.4, 12.6, -.9, (2.3, 1.0, 2.9), RED, RED, 1.2, seg=10, rings=5, rot=[0, 0, 40]),
          ball(4.1, 19.2, -2.5, (1.65, 1.5, 1.0), ORANGE, ORANGE, 1.5, seg=10, rings=5), ball(4.15, 19.25, -3.2, (1.0, 1.0, .55), BLUE, TURQ, 1.9, seg=10, rings=5),
          ball(4.2, 19.3, -3.65, (.55, .55, .3), INK, INK, .1, seg=8, rings=4), ball(4.45, 19.6, -3.9, .2, WHITE, WHITE, 2.6, seg=6, rings=4)]

    def beak(x, y, ry, rz):
        return [(x, y + ry * math.sin(math.radians(q)), rz * math.cos(math.radians(q))) for q in range(0, 360, 45)]
    B = [beak(5.6, 18.6, 2.3, 1.75), beak(6.5, 18.8, 2.55, 1.7), beak(8.6, 19.0, 2.6, 1.6), beak(10.8, 18.6, 2.3, 1.4), beak(12.8, 17.7, 1.8, 1.05), beak(14.2, 16.6, 1.2, .7), beak(15.2, 15.2, .2, .15)]
    for i, (c, g) in enumerate(((INK, .2), ('#FFA01E', 1.15), ('#FF861A', 1.15), ('#FF6A14', 1.15), ('#FF4A14', 1.1), ('#1A0E18', .3))):
        o.append(loft(B[i:i + 2], c, c if c != INK else SHEEN, g, caps=False))
    o += poly([(6.4, 18.3, -1.75), (9, 18.4, -1.68), (11.6, 17.7, -1.32), (13.6, 16.5, -.8)], .16, '#7A1E0A', '#7A1E0A', .5) + poly([(6.4, 21.4, 0), (8.6, 21.7, 0), (10.8, 21.0, 0), (12.8, 19.6, 0), (14.2, 17.9, 0)], .22, SUN, SUN, 2.0)
    # wing and tail
    o.append(ball(-2.3, 12.3, -2.8, (1.9, 4.9, 1.0), '#1C2470', '#2C48D8', .95, seg=10, rings=6, rot=[0, 0, -42]))
    for k in range(5):
        o.append(beam((-.2 + .5 * k * .5, 14.6 - .9 * k, -3.6), (-5.0 - .1 * k, 9.9 - .15 * k + (4 - k) * .25, -3.1), .3, TURQ, TURQ, 1.7))
    for k, (dx, dy) in enumerate(((-13.6, 4.4), (-13.0, 5.8), (-12.0, 7.0))):
        o += [beam((-4.4, 10.0, .3 * k), (dx, dy, .3 * k), 1.1, DARK, SHEEN, .85), beam((-4.8, 10.1, .3 * k - .65), (dx, dy, .3 * k - .65), .2, (PINK, TURQ, PINK)[k], (PINK, TURQ, PINK)[k], 1.9)]
    o += [ball(-4.4, 9.9, 0, (1.7, 1.2, 2.0), RED, RED, 1.1, seg=8, rings=5), beam((.2, 8.9, -1.6), (1.0, 7.7, -1.5), .5, TURQ, TURQ, 1.4), beam((2.0, 9.2, -1.6), (2.8, 7.8, -1.5), .5, TURQ, TURQ, 1.4)]
    rng = random.Random(3)
    for _ in range(16):                     # sequins
        a, r = rng.uniform(0, 6.28), rng.uniform(.4, 1)
        o.append(box(-1.0 + 2.9 * r * math.cos(a) - .4, 12.8 + 3.6 * r * math.sin(a), -3.5 + 1.0 * r, .24, .24, .12, WHITE, rng.choice([WHITE, TURQ, PINK]), 2.4))
    return o


# ------------------------------------------------------------- 3. the jaguar
def jaguar():
    """A golden jaguar in mid-leap over the lanes, ruffed with plumes."""
    COAT, GLOW, CREAM, SPOT = '#F0A020', '#FF9414', '#FFE9C0', '#1A0C10'
    o = chassis(-11.5, 11.5, [ORANGE, TURQ])

    def tubeloft(pts, rad, col, e, g, n=8):
        rings = []
        for i, p in enumerate(pts):
            a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
            d = [b[k] - a[k] for k in range(3)]
            m = math.sqrt(sum(v * v for v in d))
            d = [v / m for v in d]
            u = (d[1], -d[0], 0) if abs(d[2]) < .9 else (1, 0, 0)
            m = math.sqrt(sum(v * v for v in u)) or 1
            u = [v / m for v in u]
            v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
            rings.append([tuple(p[k] + rad[i] * (math.cos(2 * math.pi * j / n) * u[k] + math.sin(2 * math.pi * j / n) * v[k]) for k in range(3)) for j in range(n)])
        return loft(rings, col, e, g)
    o.append(tubeloft([(0, 13.0, -5.0), (0, 13.4, -2), (0, 13.4, 2), (0, 13.0, 6), (0, 12.6, 9.5)], [3.2, 3.9, 3.5, 3.7, 2.4], COAT, GLOW, .8, 12))
    o.append(tubeloft([(0, 10.4, -3), (0, 10.0, 1), (0, 10.0, 6)], [1.6, 1.6, 1.4], CREAM, WHITE, .7, 8))
    for e in (-1, 1):
        o += [tubeloft([(e * 2.6, 12.6, -4.2), (e * 6.8, 10.8, -6.6), (e * 8.6, 7.4, -7.6), (e * 9.6, 3.4, -9.4)], [2.2, 1.9, 1.35, 1.2], COAT, GLOW, .8),
              tubeloft([(e * 2.4, 12.8, 7.4), (e * 6.9, 11.0, 6.2), (e * 8.9, 7.2, 8.2), (e * 9.5, 3.4, 7.4)], [2.5, 2.1, 1.35, 1.1], COAT, GLOW, .8),
              ball(e * 9.7, 3.7, -10.2, (1.7, 1.0, 1.9), CREAM, GLOW, .95, seg=8, rings=5), ball(e * 9.6, 3.6, 6.8, (1.5, .95, 1.8), CREAM, GLOW, .95, seg=8, rings=5)]
        for k in (-1, 0, 1):
            o.append(beam((e * 9.7 + k * .95, 3.5, -11.6), (e * 9.7 + k * 1.05, 3.0, -12.4), .32, WHITE, WHITE, 1.6))
        # anklets
        o += [torus(e * 9.35, 4.7, -8.9, 1.5, .3, TURQ, TURQ, 1.9, axis='y', seg=10), torus(e * 9.35, 4.7, 7.5, 1.45, .3, PINK, PINK, 1.9, axis='y', seg=10)]
    # headdress of plumes, kept narrow so that it is no mane
    for i in range(11):
        a = 38 + 104 * i / 10
        o += plume(2.0 * math.cos(math.radians(a)), 16.2 + 1.0 * math.sin(math.radians(a)), -5.6 + .15 * (i % 2), 7.6 if i % 2 else 9.4, a, (PINK, TURQ, VIOLET)[i % 3], curl=.35, w=1.7, n=4)
    # head
    Y, Z = 13.8, -8.0
    o += [ball(0, Y, Z, (4.2, 3.9, 3.6), COAT, GLOW, .85, seg=14, rings=8), ball(0, Y - 1.2, Z - 3.0, (2.5, 1.75, 2.1), CREAM, WHITE, .9, seg=12, rings=6), ball(0, Y - .1, Z - 4.8, (.95, .65, .5), PINK, PINK, 1.4, seg=8, rings=4),
          ball(0, Y - 3.0, Z - 2.4, (2.1, 1.7, 1.6), '#7A0A1E', RED, .75, seg=10, rings=5), ball(0, Y - 4.6, Z - 2.0, (2.0, .8, 2.1), CREAM, WHITE, .85, seg=10, rings=5), ball(0, Y - 3.9, Z - 3.1, (1.1, .4, 1.2), PINK, PINK, 1.2, seg=8, rings=4)]
    for e in (-1, 1):
        o += [cyl(e * 1.35, Y - 3.9, Z - 4.2, .06, 1.6, WHITE, WHITE, 1.7, top=.42, seg=6), cyl(e * 1.2, Y - 4.1, Z - 3.5, .36, 1.1, WHITE, WHITE, 1.7, top=.05, seg=6),
              ball(e * 1.95, Y + 1.0, Z - 2.9, (1.05, .72, .6), PARROT, PARROT, 2.1, seg=10, rings=5, rot=[0, 0, e * 18]), ball(e * 1.9, Y + 1.0, Z - 3.45, (.26, .62, .25), INK, INK, .1, seg=6, rings=4),
              beam((e * .8, Y + 1.5, Z - 3.3), (e * 3.1, Y + 2.5, Z - 2.6), .42, SPOT), ball(e * 3.3, Y + 3.4, Z + .4, (1.35, 1.5, .8), COAT, GLOW, .85, seg=8, rings=5), ball(e * 3.3, Y + 3.3, Z - .25, (.8, .95, .5), PINK, PINK, .9, seg=8, rings=4)]
        for k in range(3):
            o.append(beam((e * 1.8, Y - 1.3 - .3 * k, Z - 4.2), (e * 5.6, Y - .4 - .9 * k, Z - 4.6), .1, WHITE, WHITE, 2.0))
    # crown
    o += [torus(0, Y + 3.5, Z, 2.3, .32, SUN, SUN, 2.0, axis='y', seg=12)] + [cyl(2.2 * math.cos(math.radians(q)), Y + 3.6, Z + 2.2 * math.sin(math.radians(q)), .42, 1.7, SUN, SUN, 1.7, top=.04, seg=5) for q in range(0, 360, 45)]
    o.append(ball(0, Y + 3.0, Z - 3.0, .62, RED, PINK, 2.2, seg=6, rings=4))
    # rosettes
    rng = random.Random(8)
    for i in range(24):
        a = math.radians(rng.uniform(-35, 215))
        z = rng.uniform(-4, 9)
        r = 3.75 if z < 7 else 3.0
        o += [ball(r * math.cos(a), 13.2 + r * math.sin(a), z, (.75, .75, .75), SPOT, SPOT, .1, seg=5, rings=3)]
    for e in (-1, 1):
        for x, y, z in ((5.4, 13.2, -5.8), (7.6, 11.9, -7.5), (8.5, 9.8, -8.6), (5.4, 13.4, 5.6), (7.7, 12.4, 5.4), (9.2, 6.6, -9.4), (9.6, 9.6, 6.6)):
            o.append(ball(e * x, y, z, .66, SPOT, SPOT, .1, seg=5, rings=3))
        for x, y, r in ((2.75, 2.3, .5), (1.15, 2.7, .5), (3.55, 1.0, .5), (3.75, -.5, .5), (3.3, -1.8, .42), (.45, 1.9, .34), (2.1, 3.2, .4)):
            o.append(ball(e * x, Y + y, Z - 3.4 * math.sqrt(max(.05, 1 - (x / 4.3) ** 2 - (y / 4.0) ** 2)) - .1, r, SPOT, SPOT, .1, seg=5, rings=3))
    # tail
    T = [(0, 13.0, 9.6), (1.4, 14.6, 12.0), (1.0, 17.4, 13.0), (-1.4, 19.6, 13.0), (-2.2, 22.2, 12.6), (-.6, 23.6, 12.2)]
    o.append(tubeloft(T, [.9, .75, .7, .65, .6, .5], COAT, GLOW, .85, 7))
    o += [ball(*T[k], .85, SPOT, SPOT, .1, seg=7, rings=4) for k in (2, 3, 5)]
    # greenery on the chassis
    for e in (-1, 1):
        for z in (-3.5, 1.0):
            for a, L in ((35, 4.0), (88, 4.8), (142, 4.0)):
                o += leaf(e * 10.8, 2.9, z, L, 1.7, a, .15, rib=None)
        o += hibiscus(e * 10.6, 4.6, -4.6, 1.5, PINK if e > 0 else SUN, SUN if e > 0 else RED)
    return o


# ------------------------------------------------------------ 4. the peacock
def peacock():
    """A fan of eyed feathers that stands across the avenue like a gate."""
    o = chassis(-3.4, 3.4, [TURQ, VIOLET])
    n = 17
    for i in range(n):
        d = 21 + 138 * i / (n - 1)
        a = math.radians(d)
        c, s = math.cos(a), math.sin(a)
        R, z = (19.6, .6) if i % 2 == 0 else (16.4, .1)
        p = lambda r, w=0.0, zz=0.0: (c * r - s * w, .2 + s * r + c * w, z + zz)
        o += [loft([[p(9.7, .4), p(9.7, 0, -.2), p(9.7, -.4)], [p(R - 3.4, 1.25), p(R - 3.4, 0, -.25), p(R - 3.4, -1.25)], [p(R + 1.6, .2), p(R + 1.6, 0, -.1), p(R + 1.6, -.2)]], '#0E8A7A', '#0C9C8C', .85, caps=False),
              beam(p(9.7, 0, -.3), p(R - 1.6, 0, -.35), .24, PARROT, PARROT, 1.8)]
        for rr, zz, col, g in ((1.9, -.4, PARROT, 1.2), (1.32, -.75, SUN, 1.45), (.92, -1.05, TURQ, 1.6), (.5, -1.3, '#3A1ECF', 1.5)):
            q = [(rr * .8 * math.cos(k * math.pi / 4), rr * math.sin(k * math.pi / 4)) for k in range(8)]
            o.append(loft([[p(R - .35 * (1.9 - rr) + v, u, zz + .28) for u, v in q], [p(R - .35 * (1.9 - rr) + v * .9, u * .9, zz) for u, v in q]], col, col, g))
    for i in range(12):                     # inner row
        a = math.radians(24 + 132 * i / 11)
        x, y = 12.4 * math.cos(a), .2 + 12.4 * math.sin(a)
        o += [ball(x, y, -.6, (.95, .95, .2), VIOLET, VIOLET, 1.4, seg=8, rings=4), ball(x, y, -.9, .42, WHITE, SUN, 2.3, seg=6, rings=4)]
    k = 16
    A = [(9.55 * math.cos(math.radians(180 * i / k)), .2 + 9.55 * math.sin(math.radians(180 * i / k)), -.3) for i in range(k + 1)]
    o += poly(A, .6, SUN, SUN, 1.8)
    # the bird above the opening
    N = [(0, 9.0, -2.0, 2.3), (0, 11.2, -2.7, 2.0), (0, 13.2, -3.2, 1.35), (0, 15.2, -3.3, .95), (0, 16.8, -3.5, .85)]
    rings = [[(x + r * math.cos(2 * math.pi * j / 10), y, z + r * math.sin(2 * math.pi * j / 10)) for j in range(10)] for x, y, z, r in N]
    o += [loft(rings, '#1A50E0', '#1E5CFF', 1.05), ball(0, 9.0, -1.6, (2.6, 2.0, 2.4), '#1A50E0', '#1E5CFF', .95, seg=12, rings=6), ball(0, 17.4, -3.8, 1.35, '#1A50E0', '#2A70FF', 1.15, seg=10, rings=6),
          cyl(0, 17.2, -5.0, .45, 1.3, SUN, SUN, 1.8, top=.05, seg=6, rot=[-100, 0, 0])]
    for e in (-1, 1):
        o += [ball(e * .78, 17.7, -4.75, (.42, .32, .25), WHITE, WHITE, 1.8, seg=6, rings=4), ball(e * .8, 17.7, -4.98, .17, INK, INK, .1, seg=6, rings=3)]
        o += poly([(e * 1.0, 14.6, -4.2), (e * 1.5, 12.2, -4.6), (e * 1.2, 10.6, -4.7), (0, 9.8, -4.9)], .22, SUN, SUN, 2.0)
    for q in (-40, -20, 0, 20, 40):
        x, y = 2.6 * math.sin(math.radians(q)), 18.6 + 2.4 * math.cos(math.radians(q))
        o += [beam((0, 18.5, -3.7), (x, y, -3.6), .12, TURQ, TURQ, 1.8), ball(x, y, -3.6, .3, WHITE, TURQ, 2.4, seg=6, rings=4)]
    return o


# ------------------------------------------------------- the arch at the end
def apoteose():
    """The arch that closes the avenue: one slender white parabola, a fan of
    turquoise and violet cables, a carnival star in the middle."""
    P = [(19.0 * math.cos(t) * (1 - .1 * math.sin(t)), 31.0 * math.sin(t) ** .92) for t in (math.pi * i / 16 for i in range(17))]
    P = [(x, max(0, y)) for x, y in P]
    o = []
    R = []
    for i, (x, y) in enumerate(P):
        t = 1.0 + 1.1 * abs(i - 8) / 8
        m = math.hypot(x, y * .6) or 1
        nx, ny = x / m, y * .6 / m
        R.append([(x + nx * t, y + ny * t, -t * .9), (x + nx * t, y + ny * t, t * .9), (x - nx * t * .6, y - ny * t * .6, 0)])
    o.append(loft(R, '#E8E4F4', '#F4ECFF', .72))
    o.append(loft([[(r[0][0] * 1.012, r[0][1] + .1, -1.95 + abs(i - 8) * -.02), (r[0][0] * .965, r[0][1] - .45, -1.9)] for i, r in enumerate(R)], TURQ, TURQ, 1.9, caps=False))
    for i in range(2, 15):                  # cables down to the star
        x, y = P[i]
        c = (TURQ, VIOLET)[i % 2]
        d = math.hypot(x, y - 15.2)
        if y > 8.5:
            o.append(beam((x, y, 0), (x / d * 3.4, 15.2 + (y - 15.2) / d * 3.4, 0), .16, c, c, 1.7))
    for e in (-1, 1):
        o += [box(e * 19.0, 0, 0, 6.0, 1.4, 6, '#C8C4D8', VIOLET, .45), box(e * 19.0, 1.4, 0, 4.8, .25, 5, PINK, PINK, 1.7)]
        o += plume(e * 19.0, 1.6, 1.2, 12, 90 - e * 22, TURQ, w=2.4) + plume(e * 19.0, 1.6, 1.4, 11, 90 - e * 44, VIOLET, w=2.4) + plume(e * 19.0, 1.6, 1.6, 9, 90 - e * 66, PINK, w=2.2)
    # a carnival star hangs in the middle
    for i in range(5):
        a, b, c = (math.radians(90 + 72 * i + q) for q in (0, 36, -36))
        A, B, C = ((3.2 * math.cos(a), 15.2 + 3.2 * math.sin(a), 0), (1.3 * math.cos(b), 15.2 + 1.3 * math.sin(b), 0), (1.3 * math.cos(c), 15.2 + 1.3 * math.sin(c), 0))
        for z, k in ((-.8, 0), (.8, 1)):
            M = (0, 15.2, z)
            o += [loft([[M, M, M], [A, B, (.001, 15.2, 0)]], SUN, (SUN, GOLD)[k], 1.5, caps=False), loft([[M, M, M], [C, A, (.001, 15.2, 0)]], ORANGE, ORANGE, 1.35, caps=False)]
    return o


# ---------------------------------------------------------- stands and crowd
def stands(at, yaw, s0, s1, skip=()):
    """Both rows of stands in working metres; at(s, lateral) -> (x, z)."""
    o, rng = [], random.Random(11)
    L, step = 34.0, 37.0
    n = int((s1 - s0) / step)
    for i in range(n):
        s = s0 + step * (i + .5)
        for e in (-1, 1):
            c0, c1 = PALETTE[(i * 2 + (e > 0)) % 6], PALETTE[(i * 2 + 3 + (e > 0)) % 6]
            q = lambda lat, y, w, h, d, col, em=None, g=None, ds=0.0: box(*(lambda v: (v[0], y, v[1]))(at(s + ds, e * lat)), w, h, d, col, em, g, yaw=yaw)
            o += [q(14.6, 0, .5, 1.5, L, '#4A4068', c0, .5), q(14.3, 1.1, .16, .34, L, c0, c0, 2.0)]
            pr = [(15.05, 0), (15.05, 1.9)]
            for k in range(1, 5):
                pr += [(15.05 + 2.3 * k, .45 + 1.45 * k), (15.05 + 2.3 * k, 1.9 + 1.45 * k)]
            pr += [(27.6, 7.7), (27.6, 12.4), (28.0, 12.4), (28.0, 0)]
            G = [[(*(lambda v: (v[0], y, v[1]))(at(s + d, e * lat)),) for lat, y in pr] for d in (-L / 2, L / 2)]
            o += [loft(G, '#6A628C', '#5A3C9A', .4), q(27.4, 12.4, .5, .3, L, c1, c1, 1.9)]
            for k in range(5):              # the crowd: a mosaic of waving colours
                h, m, st = 1.9 + 1.45 * k, 7, 4.7
                for sub in (0, 1):
                    d0 = -L / 2 + .8 + 2.35 * sub + rng.uniform(0, .7)
                    a, b, f = at(s + d0, e * (15.5 + 2.3 * k)), at(s + d0 + .55, e * (16.7 + 2.3 * k)), at(s + d0 + st, e * (15.5 + 2.3 * k))
                    t, col = h + rng.uniform(.9, 1.5), rng.choice(PALETTE + [WHITE, SUN])
                    o.append(rep(panel((a[0], h, a[1]), (a[0], t, a[1]), (b[0], t, b[1]), (b[0], h, b[1]), col, col, rng.uniform(.8, 1.35)), m, f[0] - a[0], 0, f[1] - a[1]))
            for k in (-1, 1):
                x, z = at(s + k * 11, e * 27.2)
                col = rng.choice(PALETTE)
                o += [beam((x, 12.4, z), (x, 18.6, z), .18, WHITE, WHITE, .7), box(*(lambda v: (v[0], 15.0, v[1]))(at(s + k * 11 + 1.5, e * 27.2)), .12, 3.3, 2.8, col, col, 1.0, yaw=yaw)]
            if i % 2 == (e > 0):
                x, z = at(s + L / 2 + 1.5, e * 14.6)
                o += [beam((x, 0, z), (x, 21, z), .5, '#8A90B0', VIOLET, .3), box(x, 20.4, z, .8, 2.6, 4.4, WHITE, '#FFF2D8', 2.3, yaw=yaw)]
    return o

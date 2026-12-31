"""San Francisco: landmarks of the streets (Chinatown, North Beach, the barn).

Models placed along the track: +z is the running direction, the runner comes
from -z and reads what faces yaw 180.
"""
import math
import random

from sf_kit import *  # noqa: F401,F403

O = Frame(0, 0, 0, 0)


# =============================================================== Dragon Gate
def dragon(x0, y0, z, d, col='#F0B040', n=15):
    """Golden dragon on a ridge, creeping in direction d (+1 = +x)."""
    o, P = [], []
    for i in range(n):
        t = i / (n - 1)
        P.append((x0 + d * t * 4.3, y0 + .55 + .42 * math.sin(t * 9.5) + .5 * t, z))
    for i, (a, b) in enumerate(zip(P, P[1:])):
        o.append(beam(a, b, .3 + .28 * math.sin(math.pi * (i + 1) / n), col, '#FFB030', 1.1))
        if i % 2:
            o.append(beam((a[0], a[1] + .1, z), (a[0] - d * .16, a[1] + .62, z), .13, RED, RED, 1.6))
    h = P[-1]
    o += [box(h[0] + d * .3, h[1] - .18, z, 1.0, .6, .66, col, '#FFC040', 1.3), box(h[0] + d * .95, h[1] - .3, z, .7, .3, .5, col, '#FFC040', 1.3)]
    for s in (-1, 1):
        o += [beam((h[0] + d * .1, h[1] + .3, z + s * .2), (h[0] - d * .6, h[1] + 1.05, z + s * .36), .13, CREAM, CREAM, 1.8), ball(h[0] + d * .55, h[1] + .32, z + s * .3, .15, RED, RED, 2.6, seg=5, rings=3),
              beam((h[0] + d * 1.2, h[1] - .05, z + s * .2), (h[0] + d * 1.7, h[1] + .55, z + s * .55), .07, GOLD, GOLD, 1.8)]
    return o


def lion(x, z, s=1.0):
    """Guardian lion on a plinth, looking at the runner (-z)."""
    c, e = '#D8CEC0', '#FFDCB0'
    return [box(x, 0, z, 1.7 * s, 1.0 * s, 2.0 * s, '#9A8E88', '#C89A80', .25), box(x, 1.0 * s, z, 1.9 * s, .16, 2.2 * s, GOLD, GOLD, 1.0),
            ball(x, 1.75 * s, z + .25 * s, (.62 * s, .75 * s, .85 * s), c, e, .42, seg=7, rings=4), ball(x, 2.6 * s, z - .35 * s, .72 * s, c, e, .5, seg=8, rings=5),
            box(x, 2.25 * s, z - 1.05 * s, .56 * s, .42 * s, .4 * s, c, e, .6), beam((x - .3 * s, 1.1 * s, z - .75 * s), (x - .3 * s, 2.0 * s, z - .4 * s), .34 * s, c, e, .5),
            beam((x + .3 * s, 1.1 * s, z - .75 * s), (x + .3 * s, 2.0 * s, z - .4 * s), .34 * s, c, e, .5)]


def dragon_gate():
    """Three-bay gate of stone and green glazed tiles over Grant Avenue; the
    middle bay is as wide as the track."""
    o, S0, SE = [], '#C9BCB0', '#E8A878'
    TILE = '#1E8E72'
    for s in (-1, 1):
        for x, w, h in ((7.55, 1.5, 8.3), (11.6, 1.3, 6.4)):
            o += [box(s * x, 0, 0, w, h, 1.7, S0, SE, .4), box(s * x, 0, 0, w + .5, 1.1, 2.2, '#A89A94', SE, .32), box(s * x, h - .5, 0, w + .4, .5, 2.1, S0, SE, .6),
                  box(s * x, 1.7, -.9, w * .5, h - 3.1, .1, RED, '#FF4A38', .95), box(s * x, 1.7, .9, w * .5, h - 3.1, .1, RED, '#FF4A38', .95)]
        o += [box(s * 9.6, 4.6, 0, 2.8, .7, 1.1, '#B03028', '#FF5A40', .7), box(s * 9.6, 5.6, 0, 2.8, .5, 1.1, TILE, MINT, .5)]
        o += pagoda_roof(O, s * 10.3, 6.5, 0, 5.4, 3.9, 1.7, TILE, GOLD, .34)
        o += [lion(s * 7.7, -3.1, .92)]
        o[-1:] = o[-1]
        o += lantern(s * 9.6, 4.5, -.2, .62)
    # lintel beams, the name, brackets and the big roof
    o += [box(0, 7.0, 0, 13.8, .85, 1.3, '#B03028', '#FF4A38', .75), box(0, 7.86, 0, 14.6, .2, 1.6, GOLD, GOLD, 1.5), box(0, 8.06, 0, 12.8, 1.75, .8, '#12584C', '#2FA57E', .35),
          box(0, 9.8, 0, 15.2, .3, 1.9, GOLD, GOLD, 1.0)]
    o += text('DRAGON GATE', 0, 8.36, -.5, 1.12, CREAM, 2.4, gap=.98)
    for i in range(9):
        x = -6.4 + 1.6 * i
        o += [box(x, 10.1, 0, .55, .55, 2.6, '#2E6FB0', '#4A8AE0', .7)]
    o += pagoda_roof(O, 0, 10.6, 0, 18.4, 5.4, 2.7, TILE, GOLD, .36, lift=.2, ridge=.5)
    o += dragon(-6.2, 12.9, 0, 1) + dragon(6.2, 12.9, 0, -1)
    o += [ball(0, 15.0, 0, .62, '#FFE8C0', '#FFE6B0', 2.4, seg=8, rings=6), beam((0, 13.2, 0), (0, 14.5, 0), .3, GOLD, GOLD, 1.2)]
    for x in (-4.6, 4.6):
        o += lantern(x * 1.75, 10.5, -2.4, .74)
    return o


# ================================================================= Chinatown
def pagoda_tower(f, h0, w=8.0, tiers=3, col='#B8423A', e='#FF6A4A'):
    """Corner building crowned by a small pagoda; h0 = eaves of the house."""
    o = [f.box(0, 0, 0, w, h0, w, '#C89A78', '#E88A5A', .3)]
    for k in range(int(h0 // 3.6)):
        o.append(f.box(0, 1.2 + k * 3.6, 0, w * .8, 1.7, w + .1, '#FFDCA0', WARM, .7))
        o.append(f.box(0, 1.2 + k * 3.6, 0, w + .1, 1.7, w * .8, '#FFDCA0', WARM, .7))
    y = h0
    for k in range(tiers):
        q = w * (1.0 - .2 * k)
        o += pagoda_roof(f, 0, y, 0, q * 1.42, q * 1.42, 1.7, '#1E8E72', GOLD if k % 2 else ORANGE, .36, lift=.2, ridge=.5)
        y += 1.35
        if k < tiers - 1:
            o += [f.box(0, y, 0, q * .62, 2.7, q * .62, col, e, .7), f.box(0, y + .8, 0, q * .64, 1.2, q * .5, '#FFE0A0', WARM, 1.2), f.box(0, y + .8, 0, q * .5, 1.2, q * .64, '#FFE0A0', WARM, 1.2)]
            y += 2.7
    top = f.p(0, y + .3, 0)
    return o + [beam(top, (top[0], top[1] + 2.6, top[2]), .3, GOLD, GOLD, 1.3), ball(top[0], top[1] + 2.8, top[2], .45, '#FFE8C0', LAMP, 2.4, seg=6, rings=4)]


def shop_front(f, w, k, rng):
    """Awning of glazed tiles, lit window, balcony with rails and lanterns.
    f: on the pavement at the wall, +z towards the street."""
    tile = ['#1E8E72', '#B8362C', '#C98A20'][k % 3]
    e = [MINT, '#FF5A40', GOLD][k % 3]
    o = [f.loft([[(s * w / 2, 4.4 + (.35 if q else 0), .0), (s * w / 2, 5.6, .0), (s * (w / 2 + (.25 if q else 0)), 4.35 + (.45 if q else 0), 1.5)] for s, q in ((-1, 1), (-.8, 0), (.8, 0), (1, 1))], tile, e, .42),
         f.beam((-w / 2 - .2, 4.75, 1.5), (-w * .4, 4.35, 1.5), .14, e, e, 1.7), f.beam((-w * .4, 4.35, 1.5), (w * .4, 4.35, 1.5), .14, e, e, 1.7), f.beam((w * .4, 4.35, 1.5), (w / 2 + .2, 4.75, 1.5), .14, e, e, 1.7),
         *[f.panel(q * w * .225, .85, .05, w * .4, 2.75, .3, '#A8522A', ['#FFB458', '#FF8A4A', '#FFC878'][k % 3], 1.0) for q in (-1, 1)], f.panel(0, .0, .1, w * .9, .7, .4, '#7A2A28', '#C04030', .4)]
    if k % 2 == 0:                           # balcony
        o += [f.box(0, 7.3, .5, w * .8, .2, 1.1, '#8A2A24', '#E04A38', .6), f.box(0, 8.2, 1.0, w * .8, .12, .12, GOLD, GOLD, 1.5)]
        o.append(rep(f.panel(-w * .38, 7.4, 1.0, .1, .85, .1, '#C04030', '#FF5A40', .9), 6, w * .152 * f.c, 0, -w * .152 * f.s))
        o.append(f.panel(0, 7.6, .02, w * .62, 2.0, .2, '#A8522A', '#FFB45C', .85))
    for i in range(2):
        x, y, z = f.p(-w * .28 + i * w * .56, 4.2, 1.0)
        c = [RED, GOLD, ROSE][(k + i) % 3]
        o.append(lathe(x, y - .8, z, [[.2, 0], [.44, .4], [.2, .8]], mix(c, '#803020', .3), c, 1.3, seg=5))
    return o


def pyramid():
    """The Pyramid: a white needle with two wings and a jewel of light."""
    H, B, WALL, E = 262.0, 23.5, '#E9E6F2', '#B8B4E6'
    r = lambda y: B * (1 - y / 300.0)        # half width at height y
    o = []
    # trussed legs at the foot
    for a in range(4):
        f = Frame(0, 0, 0, 90 * a)
        for i in range(5):
            x0 = -B + i * 2 * B / 5
            o += [f.beam((x0, 0, B), (x0 + B / 5, 11, r(11)), 1.3, WALL, E, .6), f.beam((x0 + 2 * B / 5, 0, B), (x0 + B / 5, 11, r(11)), 1.3, WALL, E, .6)]
    o.append(box(0, 0, 0, 30, 11, 30, '#4A4468', WARM, .5))
    n, y0, y1 = 25, 11.0, 212.0
    for i in range(n):
        a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        m = a + (b - a) * .55
        for p, q, c, e, g, k in ((a, m, WALL, E, .50, 1.0), (m, b, '#5A5480', '#FFC27A' if (i * 7) % 5 else '#8A86C8', .5, .985)):
            o.append(box(0, p, 0, 2 * r(p) * k, q - p, 2 * r(p) * k, c, e, g, top=round(r(q) / r(p), 4)))
    # wings, from half height to the crown
    for s in (-1, 1):
        w = [[(s * (r(y) - 1), y, -2.6), (s * (r(y) + (0 if y < 100 else 4.6 * (1 - (y - 118) / 200))), y, -2.6), (s * (r(y) + (0 if y < 100 else 4.6 * (1 - (y - 118) / 200))), y, 2.6), (s * (r(y) - 1), y, 2.6)] for y in (88, 118, 160, 205, 216)]
        o.append(loft(w, WALL, E, .62))
    o.append(box(0, y1, 0, 2 * r(y1), H - y1 - 4, 2 * r(y1), '#D8D4F0', '#FFD9A0', 1.0, top=round(r(H - 4) / r(y1), 4)))
    for k in range(5):
        y = y1 + 4 + k * 9
        o.append(box(0, y, 0, 2 * r(y) + .3, .8, 2 * r(y) + .3, WHITE, WHITE, 2.0))
    o += [ball(0, H + 1, 0, 3.4, WHITE, '#FFF2D0', 3.0, seg=8, rings=6), beam((0, H, 0), (0, H + 16, 0), .6, WHITE, WHITE, 1.8)]
    for x in (-1, 1):
        for z in (-1, 1):
            o.append(beam((x * B, 0, z * B), (x * r(y1), y1, z * r(y1)), .55, WHITE, '#E8E0FF', 1.25))
    return o


# =============================================================== North Beach
def flatiron():
    """Copper Corner: a wedge of white tile and green copper bays. Local +z is
    the sharp corner that looks at the runner."""
    H, o = 25.0, []
    TILE, TE, CU, CE = '#E8DCCB', '#FFC890', '#2E9C8C', '#4AE0C0'
    nose = [(3.0 * math.sin(a), 11.5 + 3.0 * math.cos(a)) for a in (math.radians(q) for q in (75, 45, 15, -15, -45, -75))]
    plan = [(9.4, -13)] + nose + [(-9.4, -13)]
    scale = lambda k: [(x * k, z * k) for x, z in plan]
    o += [prism(plan, 0, 4.6, '#8A5A48', WARM, .55), prism(scale(1.05), 4.6, 5.3, CU, CE, .8), prism(plan, 5.3, H, TILE, TE, .4),
          prism(scale(1.08), H, H + 1.0, CU, CE, .75), prism(scale(1.0), H + 1.0, H + 2.4, CU, CE, .45)]
    for k in range(5):
        o.append(prism(scale(1.012), 6.6 + k * 3.8, 8.8 + k * 3.8, '#FFDDA6', WARM, .78))
    # copper bays up both long sides and round the nose
    for s in (-1, 1):
        a, b = (s * 9.4, -13), (s * 2.9, 12.3)
        L = math.dist(a, b)
        yaw = math.degrees(math.atan2(s * (b[1] - a[1]) / L * 1.0, s * -(b[0] - a[0]) / L))
        for t in (.16, .4, .64, .86):
            x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            f = Frame(x, 0, z, yaw if s > 0 else yaw + 180)
            f = Frame(x, 0, z, math.degrees(math.atan2(s * abs(b[1] - a[1]), abs(b[0] - a[0]) * 1.0)))
            bay = [(-1.7, 0), (-1.0, 1.0), (1.0, 1.0), (1.7, 0)]
            o.append(f.prism(bay, 5.3, H, CU, CE, .42))
            for k in range(5):
                o.append(f.prism([(p * 1.04, q * 1.06) for p, q in bay], 6.7 + k * 3.8, 8.6 + k * 3.8, '#FFE6B8', LAMP, 1.05))
    f = Frame(0, 0, 11.5, 0)
    o += [cyl(0, H + 1, 11.2, 3.5, 3.4, TILE, TE, .5, seg=10), cyl(0, H + 1.8, 11.2, 3.6, 1.5, '#FFE6B8', LAMP, 1.2, seg=10), cyl(0, H + 4.4, 11.2, 4.1, .5, CU, CE, 1.0, seg=10),
          lathe(0, H + 4.9, 11.2, [[3.7, 0], [3.5, 1.3], [2.6, 2.8], [1.1, 4.0], [.7, 5.4], [0, 7.4]], CU, CE, .55, seg=10), ball(0, H + 12.4, 11.2, .4, GOLD, GOLD, 2.4, seg=6, rings=4)]
    o += text('CAFE', 0, 5.6, 15.2, 1.7, ROSE, 2.4, yaw=0)
    return o


def flying_books(n, rx, rz, y0, y1, seed=3):
    """A flock of lit books above the crossing."""
    rng, o = random.Random(seed), []
    for i in range(n):
        x, z, y = rng.uniform(-rx, rx), rng.uniform(-rz, rz), rng.uniform(y0, y1)
        yaw, s, up = rng.uniform(-60, 60), rng.uniform(.95, 1.6), rng.uniform(14, 48)
        c = rng.choice([CREAM, WHITE, '#FFE0C0', '#E6DCFF'])
        for e in (-1, 1):
            f = Frame(x, y, z, yaw)
            o.append(f.loft([[(0, -.05, q * s * .62), (0, .05, q * s * .62), (e * s * .9 * math.cos(math.radians(up)), .05 + s * .9 * math.sin(math.radians(up)), q * s * .62), (e * s * .9 * math.cos(math.radians(up)), -.05 + s * .9 * math.sin(math.radians(up)), q * s * .62)] for q in (-1, 1)],
                            c, c, 1.5))
    return o


def cafe(f, w, k):
    """Striped awning in the Italian colours, lit window, tables with candles."""
    o = [*[f.panel(q * w * .235, .75, .05, w * .42, 2.4, .3, '#A8522A', '#FFB45C', 1.0) for q in (-1, 1)], f.panel(0, 0, .1, w * .94, .6, .4, '#5A2A38', '#B0485A', .4)]
    n = 6
    for i in range(n):
        x0, x1 = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n
        c, e = [('#1E8E5A', '#2FC080'), ('#FFF0DC', '#FFE6C8'), ('#D0342C', '#FF4A3C')][(i + k) % 3]
        o.append(f.loft([[(x, 3.6, 0), (x, 4.5, 0), (x, 3.3, 1.7), (x, 2.95, 1.7)] for x in (x0, x1)], c, e, .62))
    for i in range(1 + k % 2):
        x = -w * .25 + i * w * .5
        o += [f.cyl(x, 0, 1.25, .5, .78, '#4A3040', '#C07060', .4, top=.42, seg=6), f.ball(x, .95, 1.25, .13, '#FFE6B0', LAMP, 2.6, seg=5, rings=3)]
    return o


def twin_spires():
    """The white church on the square: two pierced spires, warm light. +z = front."""
    o, C, E = [], '#EFE4DC', '#FFC896'
    o += [box(0, 0, -20, 20, 17, 46, C, E, .34), gable(0, 17, -20, 20.6, 8, 46.4, '#6A5A78', '#A88AB0', .3), box(0, 0, 3.4, 13, 20, 3, C, E, .5), gable(0, 20, 3.4, 13.4, 6.4, 3.4, C, E, .6)]
    o += [torus(0, 14.6, 5.0, 2.7, .3, WHITE, LAMP, 1.8, seg=16), cyl(0, 14.6, 4.7, 2.5, .3, '#8A6AE0', '#B79BFF', 1.2, seg=16, rot=[90, 0, 0])]
    for i in range(8):
        a = math.pi * i / 8
        o.append(beam((-2.5 * math.cos(a), 14.6 - 2.5 * math.sin(a), 5.1), (2.5 * math.cos(a), 14.6 + 2.5 * math.sin(a), 5.1), .14, WHITE, LAMP, 1.4))
    for x, w, h in ((0, 3.4, 7.4), (-4.4, 2.2, 5.4), (4.4, 2.2, 5.4)):
        o += [arch(x, 0, 5.1, w + 1.1, h + 1.2, .9, w, h, C, E, .75), box(x, 0, 4.98, w, h * .8, .2, '#FFCE86', WARM, 1.0)]
    for s in (-1, 1):
        x = s * 9.6
        o += [box(x, 0, 2, 7.0, 30, 7.4, C, E, .42), box(x, 30, 2, 7.6, .8, 8.0, C, E, .9), box(x, 30.8, 2, 5.8, 9, 6.2, C, E, .5), box(x, 39.8, 2, 6.4, .7, 6.8, C, E, 1.0)]
        for k in range(3):
            o += [box(x, 6 + k * 7.6, 5.75, 1.3, 4.6, .15, '#FFDCA0', WARM, 1.05)]
        for a in (0, 90, 180, 270):
            f = Frame(x, 0, 2, a)
            o += [f.box(0, 32, 3.05, 2.3, 6.2, .3, '#FFDCA0', LAMP, 1.35)]
            o += [cyl(*f.p(2.9, 40.5, 3.0), .7, 5.0, C, E, .7, top=.05, seg=4)]
        o += [cyl(x, 40.5, 2, 2.9, 21, C, E, .52, top=.12, seg=8), ball(x, 62, 2, .45, GOLD, LAMP, 2.6, seg=6, rings=4)]
        for k in range(4):
            y = 44 + k * 4
            o.append(cyl(x, y, 2, 2.9 * (1 - (y - 40.5) / 21) + .1, .5, WHITE, LAMP, 1.5, seg=8))
    o += [rep(box(0, 0, 8.5, 18, .5, 5.0, '#B8A8A8', E, .35), 3, 0, .5, -1.2)]
    return o


def telegraph_hill(seed=11):
    """The green hill over North Beach, its houses, and the fluted white tower."""
    rng, o = random.Random(seed), []
    HH, R = 62.0, 165.0
    prof = lambda q: HH * (math.cos(math.pi * min(1, q)) * .5 + .5)
    rings = []
    for q in (1.0, .82, .64, .46, .28, .12):
        rings.append([(R * q * math.cos(2 * math.pi * i / 16) * (1 + .1 * math.sin(3 * i)), prof(q), R * q * math.sin(2 * math.pi * i / 16) * (1 + .1 * math.cos(2 * i))) for i in range(16)])
    o.append(loft(rings, '#2A3A4A', '#4A3A6A', .22))
    for i in range(38):                      # trees, thickest at the top
        a, q = rng.uniform(0, 2 * math.pi), .1 + .75 * rng.random() ** 1.2
        x, z = R * q * math.cos(a), R * q * math.sin(a)
        rr = rng.uniform(6.5, 11)
        o.append(leaf(x, prof(q) + rr * .5, z, (rr, rr * .85, rr), rng.random(), seg=5, rings=3))
    for i in range(34):                      # houses on the slopes, lit
        a, q = rng.uniform(0, 2 * math.pi), rng.uniform(.42, .95)
        x, z = R * q * math.cos(a), R * q * math.sin(a)
        w, h = rng.uniform(8, 13), rng.uniform(8, 13)
        f = Frame(x, prof(q) - 4, z, rng.choice((-9, 81)))
        o += [f.box(0, 0, 0, w, h + 4, w, rng.choice(['#C89A90', '#B8A0B8', '#D8C0A0', '#9AA8B8']), rng.choice(['#E8906A', '#B08AD0', '#E8B080']), .3), f.panel(0, h - 1.2, 0, w + .1, 1.6, w * .7, '#FFDCA0', WARM, .85), f.panel(0, h - 5, 0, w * .7, 1.6, w + .1, '#FFDCA0', WARM, .85)]
    y = HH - 3
    C, E = '#F2E8E2', '#FFD8B4'
    o += [box(0, y, 0, 21, 7, 21, C, E, .5), cyl(0, y + 7, 0, 5.6, 46, C, E, .55, seg=16)]
    for i in range(12):                      # flutes
        a = 2 * math.pi * i / 12
        o.append(beam((5.6 * math.cos(a), y + 8, 5.6 * math.sin(a)), (5.6 * math.cos(a), y + 50, 5.6 * math.sin(a)), .75, WHITE, '#FFE8CC', 1.0))
    o += [cyl(0, y + 53, 0, 6.2, 1.2, WHITE, LAMP, 1.6, seg=16), cyl(0, y + 54.2, 0, 5.2, 8.5, '#FFDCA8', LAMP, 1.1, seg=12), cyl(0, y + 62.7, 0, 6.0, 1.4, C, E, 1.0, seg=16), cyl(0, y + 64, 0, 4.4, 3.4, C, E, .8, seg=12)]
    o.append(dict(box(5.2, y + 54.2, 0, 1.1, 8.5, 1.3, C, E, .7), around=dict(n=8, r=5.3)))
    o[-1].update(pos=[0, round(y + 58.45, 2), 0])
    return o


# =========================================================== the winding house
def winding_house(L=82.0):
    """Cable Car Winding House over the track: brick arcades, a roof of steel
    and glass, and the great wheels that pull the cables. Origin at the
    middle, hall from -L/2 to L/2."""
    o, B, BE, ST = [], '#9C4A3C', '#E0603C', '#3E6A66'
    X, H = 10.4, 9.6
    n = 8
    bay = L / n
    for s in (-1, 1):
        for i in range(n):                   # arcaded side walls with lit windows
            z = -L / 2 + bay * (i + .5)
            o += [arch(s * X, 0, z, bay, H, 1.0, bay * .66, 7.4, B, BE, .36, yaw=90, seg=6), box(s * (X + .55), 0, z, .2, 7.0, bay * .62, '#FFD090', WARM, .62)]
        o += [box(s * X, H, 0, 1.6, .7, L, '#C9A088', '#FFB080', .55), box(s * 6.9, .02, 0, .12, .1, L, MINT, MINT, 1.6)]
        o.append(rep(box(s * (X - .7), 0, -L / 2 + .3, .5, H, .6, ST, MINT, .35), n + 1, 0, 0, bay * .992))
        # sheaves: pairs of great wheels with the cable running over them
        for k, z in enumerate((-29, -10, 9, 28)):
            r, c = 2.9, (GOLD if k % 2 else ORANGE)
            o += [torus(s * 8.4, 3.5, z, r, .3, c, c, 1.15, axis='x', seg=14, sides=4), cyl(s * 8.4 - .5, 3.5, z, .55, 1.0, '#D8C8B0', CREAM, .9, seg=8, rot=[0, 0, -90])]
            for i in range(4):
                a = math.pi * i / 4 + k * .4
                o.append(beam((s * 8.4, 3.5 - r * math.sin(a), z - r * math.cos(a)), (s * 8.4, 3.5 + r * math.sin(a), z + r * math.cos(a)), .24, c, c, .8))
            o += [box(s * 8.4, 0, z - 1.0, .5, 3.2, .4, ST, MINT, .4), box(s * 8.4, 0, z + 1.0, .5, 3.2, .4, ST, MINT, .4)]
        for y in (6.42, .62):
            o.append(beam((s * 8.4, y, -L / 2 + 2), (s * 8.4, y, L / 2 - 2), .12, CREAM, LAMP, 1.8))
    # roof: trusses, glass lantern in the middle, hanging lamps
    for i in range(n + 1):
        z = -L / 2 + bay * i
        z = max(-L / 2 + .5, min(L / 2 - .5, z))
        o += [beam((-X, H + .4, z), (0, 14.2, z), .4, ST, MINT, .5), beam((X, H + .4, z), (0, 14.2, z), .4, ST, MINT, .5), beam((-X, H + .4, z), (X, H + .4, z), .3, ST, MINT, .5),
              beam((-X * .5, H + .4, z), (-X * .5, 11.9, z), .2, ST, MINT, .5), beam((X * .5, H + .4, z), (X * .5, 11.9, z), .2, ST, MINT, .5), beam((0, H + .4, z), (0, 14.2, z), .2, ST, MINT, .5)]
        if i < n:
            for x in (-3.6, 3.6):
                o += [cyl(x, 8.5, z + bay / 2, .75, .5, INK, WARM, .5, top=.15, seg=8), ball(x, 8.45, z + bay / 2, .3, LAMP, LAMP, 2.6, seg=6, rings=4)]
    for s in (-1, 1):
        o += [loft([[(s * X, H + .6, z), (s * X, H + .9, z), (s * 3.2, 13.1, z), (s * 3.2, 12.8, z)] for z in (-L / 2 - .4, L / 2 + .4)], '#4A3A58', '#7A5A90', .3)]
        o += [box(s * 3.2, 12.8, 0, .3, 1.9, L, '#FFE0B0', LAMP, .85)]
    o.append(gable(0, 14.7, 0, 7.4, 1.6, L + 1, '#4A3A58', '#7A5A90', .35))
    # street fronts: stepped brick gable, round window, name in lights
    for e in (-1, 1):
        z = e * (L / 2 + .7)
        o += [box(s * 9.6, 0, z, 4.6, 9.4, 1.3, B, BE, .42) for s in (-1, 1)]
        o += [box(0, 8.0, z, 23.8, 2.6, 1.3, B, BE, .42), box(0, 10.6, z, 19, 2.0, 1.3, B, BE, .42), box(0, 12.6, z, 13.4, 2.0, 1.3, B, BE, .42), box(0, 14.6, z, 7.6, 2.0, 1.3, B, BE, .42)]
        for y, w in ((10.6, 23.8), (12.6, 19), (14.6, 13.4), (16.6, 7.6)):
            o.append(box(0, y, z, w + .3, .28, 1.7, '#E8D0B8', '#FFD0A0', 1.0))
        for s in (-1, 1):
            o += [box(s * 9.6, 1.2, z + e * .7, 2.0, 5.2, .12, '#FFD090', WARM, 1.0), box(s * 7.35, 0, z, .3, 8.0, 1.5, '#E8D0B8', '#FFD0A0', .9)]
    z = -(L / 2 + 1.42)
    o += text('WINDING HOUSE', 0, 8.5, z, 1.45, GOLD, 2.4, gap=.98)
    o += [torus(0, 13.6, z, 1.75, .22, MINT, MINT, 1.8, seg=18), ball(0, 13.6, z + .1, (1.3, 1.3, .15), '#FFE8C0', LAMP, 1.6, seg=12, rings=4)]
    for i in range(3):
        a = math.pi * i / 3
        o.append(beam((-1.7 * math.cos(a), 13.6 - 1.7 * math.sin(a), z - .1), (1.7 * math.cos(a), 13.6 + 1.7 * math.sin(a), z - .1), .16, MINT, MINT, 1.6))
    # chimney
    o += [cyl(13.6, 0, 12, 2.0, 34, B, BE, .4, top=1.4, seg=10), cyl(13.6, 32, 12, 1.75, 1.4, '#E8D0B8', '#FFD0A0', 1.1, seg=10)]
    return o

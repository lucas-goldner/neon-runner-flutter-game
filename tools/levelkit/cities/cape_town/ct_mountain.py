"""Table Mountain with Devil's Peak, Lion's Head and Signal Hill.

A true-to-angle model at 0.38 of the real size and distance: seen from the
start of the run it stands where, and as high as, the real one does from the
waterfront. The front is an arc round the start, so all of it lies inside the
game's sky dome (2,200 m) from the first step on.
"""
import math

from ct_prims import *  # noqa: F401,F403
from ct_prims import ball, beam, box, gable, loft, mix, poly, rnd

EYE = (32.0, -67.0)          # where the camera is at the start
ROCK = ['#4A4668', '#8A5668', '#C46F5C', '#F08E55', '#FFB26A']


def polar(b, rad):
    """Bearing b (degrees west of south) and distance from the start -> x, z."""
    a = math.radians(b)
    return EYE[0] - rad * math.sin(a), EYE[1] + rad * math.cos(a)


def _noise(x, seed):
    i = math.floor(x)
    f = x - i
    f = f * f * (3 - 2 * f)
    return (rnd(i, seed) * (1 - f) + rnd(i + 1, seed) * f) * 2 - 1


# ------------------------------------------------------------ the table
B0, B1 = -10.5, 23.0         # east and west end of the plateau


def rim(u):
    """Distance of the edge: a little nearer in the east, so that it also looks level from Signal Hill."""
    return 1930 + 235 * u


# height (part of the full height), distance in front of the rim, depth of the gullies
LEVELS = [(0.0, 286, 5), (.07, 238, 8), (.17, 186, 12), (.27, 140, 20), (.365, 92, 40), (.41, 76, 44), (.60, 56, 40), (.615, 42, 37), (.79, 29, 32), (.805, 17, 28), (.955, 4, 21), (1.0, 0, 18)]


def gully(u):
    """-1 deep gully .. +1 buttress, along the front (u in 0..1)."""
    v = .5 * _noise(u * 17, 3) + .34 * _noise(u * 41, 5) + .2 * _noise(u * 83, 9)
    for c, w, d in ((.47, .013, 1.7), (.24, .009, .9), (.74, .010, 1.0), (.88, .008, .7)):   # the big gorges
        v -= d * math.exp(-((u - c) / w) ** 2)
    return v


def rim_height(u):
    """Dead flat, a hair higher in the east, dropping off at both ends."""
    h = 399 - 23 * u + 2.2 * _noise(u * 60, 21) - 26 * math.exp(-((u - .47) / .012) ** 2)
    return h


def table():
    n = 104
    U = [i / (n - 1) for i in range(n)]
    rings = []
    for f, off, g in LEVELS:
        q = []
        for u in U:
            end = min(1.0, min(u, 1 - u) / .055)
            b = B0 + (B1 - B0) * u
            out = off + g * gully(u) - (1 - end) ** 2 * 30
            # the ends sweep back like the bow of a ship
            b += (off / rim(u) * 57.3 * .75) * ((1 - end) if u > .5 else -(1 - end))
            x, z = polar(b, min(2172, rim(u) - out + (1 - end) * 26))
            q.append((x, rim_height(u) * f, z))
        x1, z1 = polar(B1, 2178)
        x0, z0 = polar(B0, 2178)
        q += [(x1, q[-1][1], z1), (x0, q[0][1], z0)]
        rings.append(q)
    o = []
    # the screes are matt paint without a glow: glowing lofts shine like wet glass against the dawn
    look = [(0, 3, '#3B3C72', None, 0), (3, 4, '#50406F', None, 0), (4, 6, '#8A4458', '#5E2C64', .5), (6, 7, '#4A3060', '#38245E', .5),
            (7, 8, '#D8643C', '#A83A4C', .6), (8, 9, '#6E3658', '#50285E', .5), (9, 10, '#FF8238', '#F0522C', .9), (10, 11, '#FFB24E', '#FF8C30', 1.5)]
    for a, b, c, e, g in look:
        o.append(loft(rings[a:b + 1], c, e, g, caps=(b == 11), rough=1.0))
    top = rings[-1][:n]
    o += poly([(x, y + 1.5, z) for x, y, z in top[::2]], 3.4, '#FFD9A0', '#FFA848', 2.3)
    return o


def front(u, y):
    """A point on the face at height part y."""
    b = B0 + (B1 - B0) * u
    lo = max(i for i in range(len(LEVELS)) if LEVELS[i][0] <= y + 1e-6)
    hi = min(len(LEVELS) - 1, lo + 1)
    t = 0 if hi == lo else (y - LEVELS[lo][0]) / (LEVELS[hi][0] - LEVELS[lo][0])
    off = LEVELS[lo][1] * (1 - t) + LEVELS[hi][1] * t
    g = LEVELS[lo][2] * (1 - t) + LEVELS[hi][2] * t
    x, z = polar(b, rim(u) - off - g * gully(u))
    return x, rim_height(u) * y, z


def tablecloth():
    """The cloud that rolls over the edge: a dense roll, a thin veil, tongues in the gorges."""
    o = []
    for k, (alpha, lift, reach, wide, seed, col) in enumerate(((.86, 9, .17, 9, 31, '#FFE6DA'), (.34, 15, .30, 20, 47, '#FFB9A6'))):
        rings = []
        for i in range(59):
            u = -.005 + 1.01 * i / 58
            uu = min(1, max(0, u))
            fade = min(1, max(0, min((u + .005) / .09, (1.005 - u) / .16)))
            tongue = max(0, _noise(u * 13 + k * 7, seed) + .5 * _noise(u * 31, seed + 1) + 1.1 * math.exp(-((u - .47) / .03) ** 2))
            hang = max(.012, reach * fade * (.16 + .84 * min(1.2, tongue)))
            H = rim_height(uu)
            b = B0 + (B1 - B0) * u
            L = lift * (.35 + .65 * fade) * (1 + .35 * _noise(u * 23, seed + 2))
            P = lambda y, d: (lambda q, w: (q[0], w, q[1]))(polar(b, rim(uu) - d), y)
            mid, tip = front(uu, 1 - hang * .55), front(uu, max(.4, 1 - hang))

            def fwd(p, d):
                a = math.radians(b)
                return (p[0] + d * math.sin(a), p[1], p[2] - d * math.cos(a))
            rings.append([P(H - 2, -42), P(H + L * .8, -34), P(H + L, -8), P(H + L * .45, 16 + wide * .4), fwd(mid, wide), fwd(tip, wide * .42), fwd(tip, -3), fwd(mid, -4), P(H - 2, 2)])
        o.append(loft(rings, col, '#FFC2A8', .62 if k == 0 else .5, caps=True, alpha=alpha, rough=.95))
    for i in range(13):
        u = .04 + .9 * i / 12 + .012 * (rnd(i, 3) - .5)
        b = B0 + (B1 - B0) * u
        x, z = polar(b, rim(u) + 6 + 14 * rnd(i, 5))
        s = 30 + 30 * rnd(i, 8)
        o.append(ball(x, rim_height(u) + 7 + 5 * rnd(i, 9), z, [s * 1.5, s * .36, s * .5], '#FFD8C6', '#FFC4AE', .55, seg=8, rings=4, alpha=.6, rough=.95))
    return o


# ------------------------------------------------------- the two shoulders
def peak(cx, cz, high, levels, seed, n=34, lean=(0, 0), cols=ROCK, cut=2172):
    """Stacked contours round a summit: (height part, radius, roughness)."""
    rings = []
    for f, rad, ro in levels:
        q = []
        for i in range(n):
            a = 2 * math.pi * i / n
            w = .55 * _noise(i / n * 9, seed) * (1 if i < n - 4 else (n - i) / 4) + .45 * _noise(i / n * 21, seed + 1) * (1 if i < n - 2 else .5)
            d = rad * (1 + ro * w)
            x, z = cx + lean[0] * f + math.cos(a) * d, cz + lean[1] * f + math.sin(a) * d
            e = math.hypot(x - EYE[0], z - EYE[1])
            if e > cut:
                x, z = EYE[0] + (x - EYE[0]) * cut / e, EYE[1] + (z - EYE[1]) * cut / e
            q.append((x, high * f, z))
        rings.append(q)
    return rings


def bands(rings, look):
    return [loft(rings[a:b + 1], c, e, g, caps=(b == len(rings) - 1), rough=1.0) for a, b, c, e, g in look]


def devils_peak():
    x, z = polar(-20.5, 2085)
    R = peak(x, z, 392, [(0, 400, .10), (.14, 318, .12), (.30, 236, .16), (.45, 172, .2), (.60, 116, .24), (.72, 80, .26), (.84, 48, .24), (.94, 23, .2), (1.0, 6, 0)], 61, n=40, lean=(0, 20))
    o = bands(R, [(0, 2, '#3B3C72', None, 0), (2, 3, '#3C3664', '#2C2862', .5), (3, 5, '#7A4058', '#4E2A62', .5), (5, 7, '#D0603E', '#A03A50', .6), (7, 8, '#FFA04A', '#FF7E32', 1.3)])
    # the saddle that ties it to the table
    a, b = polar(-16.6, 2120), polar(-9.0, 2020)
    rings = []
    for i in range(9):
        t = i / 8
        px, pz = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        h = 205 + 60 * abs(t - .45) * 2 + 8 * _noise(t * 7, 14)
        rings.append([(px - 0, 0, pz + 30), (px, h, pz + 8), (px, h * .96, pz - 12), (px + 6, h * .5, pz - 95), (px + 12, 0, pz - 260)])
    o.append(loft(rings, '#8A5668', '#4A3270', .6))
    return o


LION = polar(43, 1990)


def lions_head():
    R = peak(LION[0], LION[1], 292, [(0, 350, .10), (.16, 262, .10), (.32, 182, .12), (.48, 116, .12), (.60, 74, .12), (.66, 60, .14), (.78, 55, .16), (.90, 42, .16), (.97, 22, .12), (1.0, 6, 0)], 83, n=32)
    return bands(R, [(0, 3, '#22305C', '#1A2258', .45), (3, 5, '#3C3664', '#2C2862', .5), (5, 7, '#A04E50', '#6A3060', .55), (7, 8, '#E87040', '#C04848', .7), (8, 9, '#FFB24E', '#FF8C30', 1.4)])


RIDGE = [(LION[0] + 120, LION[1] - 130, 150, 230, 210), (-1085, 1330, 112, 215, 205), (-1050, 1230, 104, 210, 196), (-1030, 1120, 112, 205, 186), (-1020, 1010, 108, 200, 180), (-1010, 900, 92, 190, 190), (-1000, 780, 66, 170, 200),
         (-985, 670, 34, 140, 180), (-970, 570, 8, 90, 120)]


def signal_hill():
    """The low ridge behind Bo-Kaap: x, z, height, width west, width east."""
    rings = []
    for i, (x, z, h, w, e) in enumerate(RIDGE):
        q = []
        for f, g in ((-1, 0), (-.62, .34), (-.3, .74), (-.08, .97), (.05, 1), (.2, .84), (.42, .52), (.7, .2), (1, 0)):
            j = .06 * h * _noise(i * 1.7 + f * 5, 7) if 0 < g < 1 else 0
            q.append((x + f * (w if f < 0 else e), h * g + j, z + 6 * _noise(i + f * 3, 11)))
        rings.append(q)
    o = [loft(rings, '#3E4C5C', '#2A3160', .55)]
    o += poly([(q[4][0], q[4][1] + .6, q[4][2]) for q in rings], 1.6, '#FFC07A', '#FF9A4E', 1.3)
    return o


# ----------------------------------------------------------- lights, cable
def lights():
    """Houses climbing the lower slopes, and the road that runs round them."""
    o = []
    k = 0
    for i in range(140):
        u, y = rnd(i, 1), rnd(i, 2) ** 1.7 * .17
        x, h, z = front(u, y)
        w = 1.8 + 1.9 * rnd(i, 4)
        if math.hypot(x + 223, z - 1692) < 150:
            continue
        c = [WARM, '#FFC27A', '#FFE9C8', '#FFB45E'][i % 4]
        o.append(gable(x, h, z - 2, w * .9, w * .7, 2, mix(c, '#000000', .5), c, 1.5 + rnd(i, 6)))
        k += 1
    for i in range(34):
        x, h, z = front(i / 33, .255 + .012 * math.sin(i * .5))
        o.append(box(x, h + 1.5, z - 3, 2.6, 2.0, 2, '#FFB45E', '#FFC27A', 2.4))
    for i in range(36):         # Signal Hill's flank
        t = rnd(i, 12) * (len(RIDGE) - 3)
        j, f = int(t), t - int(t)
        a, b = RIDGE[j], RIDGE[j + 1]
        x, z, h, e = (a[m] + (b[m] - a[m]) * f for m in (0, 1, 2, 4))
        g = .5 + .38 * rnd(i, 13)
        y = h * (.52 - (g - .42) * 1.14 if g < .7 else .2 - (g - .7) * .66)
        o.append(box(x + g * e, y + 1, z, 1.2, 1.1, 1.5, '#FFB45E', WARM, 1.6))
    return o


UP = front(.74, 1.0)
LOW = (UP[0] - 40, 118.0, UP[2] - 150)


def cableway():
    o = [box(UP[0], UP[1] - 3, UP[2] - 2, 26, 13, 16, '#F2E2CC', '#FFD9A0', .9), box(UP[0], UP[1] + 1, UP[2] - 11, 22, 5, 2, '#FFE9C8', '#FFE9C8', 2.4),
         ball(UP[0], UP[1] + 15, UP[2], 4, WHITE, '#FFE9C8', 3.0, seg=8, rings=5),
         box(LOW[0], LOW[1] - 14, LOW[2], 24, 22, 18, '#F2E2CC', '#FFD9A0', .7), box(LOW[0], LOW[1] - 6, LOW[2] - 9.6, 20, 5, 1, '#FFE9C8', '#FFE9C8', 2.2)]
    a, b = (LOW[0], LOW[1] + 8, LOW[2]), (UP[0], UP[1] + 6, UP[2] - 10)
    for dx in (-7, 7):
        P = []
        for i in range(9):
            t = i / 8
            P.append((a[0] + (b[0] - a[0]) * t + dx, a[1] + (b[1] - a[1]) * t - 14 * math.sin(math.pi * t), a[2] + (b[2] - a[2]) * t))
        o += poly(P, 1.0, '#FFE9C8', '#FFD9A0', 1.6)
        c = P[3 if dx < 0 else 6]
        o += [ball(c[0], c[1] - 10, c[2], [7, 5.4, 7], '#FFF4DE', '#FFE9C8', 1.6, seg=10, rings=6), beam((c[0], c[1], c[2]), (c[0], c[1] - 6, c[2]), 1.2, '#C8D2E0', '#C8D2E0', .6)]
    return o

"""Seoul: skyway gardens, the Silver Wave, LED roses, Namsan and its tower."""
import math
import random

from seo_kit import (CYAN, GOLD, MINT, PINK, SILVER, VIOLET, WARM, WHITE, Fr, ball, beam, box, crown, cyl, lathe, loft, mix, poly, ramp, rep, spark)
from seo_palace import mountain, slope

FLOW = [MINT, CYAN, VIOLET, PINK, '#FF8FC8']
bump = lambda t: math.sin(math.pi * max(0.0, min(1.0, t))) ** .8


def flat(F, pts):
    """Frame points as plain level points of Fr()."""
    out = []
    for q in pts:
        a = F.p(*q)
        out.append((-a[0], a[1], a[2]))
    return out


# ------------------------------------------------------------------ skyway
def planters(T, s0, s1, step=10.0, seed=5):
    """Round tree pots hung on both sides of the walkway, lit blue-white."""
    rng = random.Random(seed)
    o, s, k = [], s0, 0
    while s < s1:
        for e in (-1, 1):
            F = T.fr(s + (step / 2 if e > 0 else 0))
            r = rng.uniform(1.9, 2.5)
            c = [CYAN, MINT, VIOLET][k % 3]
            o += [cyl(F, e * 8.7, -.9, 0, 1.0, 1.7, '#C9D0E0', c, .45, top=1.45, seg=7), cyl(F, e * 8.7, .72, 0, 1.5, .14, WHITE, c, 1.9, seg=7), beam(F, (e * 6.9, -.8, 0), (e * 8.7, -.6, 0), .4, SILVER, c, .4)]
            if k % 3 == 2:                         # a mound of flowers instead of a tree
                o.append(ball(F, e * 8.7, .9, 0, (1.35, .8, 1.35), '#FF8FC8', PINK, .7, seg=7, rings=4))
            else:
                o += [beam(F, (e * 8.7, .8, 0), (e * 8.9, 3.6, 0), .24, '#4A2C3C', PINK, .14), crown(F, e * 9.2, 4.6 + r * .3, 0, (r, r * .85, r), 7, 4)]
            k += 1
        s += step
    return o


def hoops(T, s0, s1, n):
    """Thin silver bows over the walkway."""
    o = []
    for i in range(n):
        F = T.fr(s0 + (s1 - s0) * i / max(1, n - 1))
        c = ramp(FLOW, i / max(1, n - 1))
        P = [(8.4 * math.cos(math.radians(a)), max(-.4, 9.8 * math.sin(math.radians(a)) ** .8 if 0 < a < 180 else -.4), 0) for a in range(0, 181, 18)]
        o += poly(F, P, .24, SILVER, c, 1.5)
    return o


# ------------------------------------------------------------- Silver Wave
def silver_wave(T, s0, s1, n=14):
    """One seamless silver body that the walkway dives through: it swells low
    and wide on the left, high and steep on the right."""
    o, rings, frames = [], [], []
    NO, NI = 15, 11
    for j in range(n + 1):
        t = j / n
        F = T.fr(s0 + (s1 - s0) * t)
        y = F.o[1]
        G = Fr((F.o[0], 0, F.o[2]), F.f)
        a, hi = 9.0 + 1.6 * bump(t), y + 10.4 + 2.4 * bump(t)
        AL, AR = a + 1.6 + 40 * bump(t ** .75), a + 1.6 + 25 * bump(t ** 1.5)
        B = hi + 1.4 + 11 * bump(t ** 1.15)
        tilt = 9 * bump(t) * math.cos(math.pi * t * 1.1)
        ring = []
        for i in range(NO):                        # outer skin, left foot to right foot
            q = math.pi * i / (NO - 1)
            c, s = math.cos(q), math.sin(q)
            u = -(AL if c > 0 else AR) * abs(c) ** .82 * (1 if c > 0 else -1)
            v = B * s ** (.86 if c > 0 else .62)
            ring.append((u + tilt * s, v, 5 * bump(t) * math.sin(3 * q) * s))
        inner = []
        for i in range(NI):                        # and back through the inside
            q = math.pi * i / (NI - 1)
            c, s = math.cos(q), math.sin(q)
            inner.append((a * c if 0 < i < NI - 1 else a * (1 if c > 0 else -1), 0 if i in (0, NI - 1) else y + 1 + (hi - y - 1) * s ** .7, 0))
        rings.append((ring, inner))
        frames.append(G)
    for j in range(n):
        c = ramp(['#9FB0D2', '#C4CEE2', '#B4AEDC', '#C9D3E6', '#A9BEDA'], j / (n - 1))
        e = ramp(['#7FA0E0', '#A9C4F0', '#A08CF0', '#B4C8F0', '#8FD0E8'], j / (n - 1))
        A, B_ = [flat(G, r[0] + r[1]) for G, r in zip(frames[j:j + 2], rings[j:j + 2])]
        o.append(loft(Fr(), [A, B_], c, e, .48, caps=False, metal=.5, rough=.3))
    # seams of light that follow the flow
    for i, c in ((2, MINT), (4, WHITE), (6, VIOLET), (8, WHITE), (10, PINK), (12, CYAN)):
        P = [flat(G, [(r[0][i][0] * 1.006, r[0][i][1] * 1.008 + .05, r[0][i][2])])[0] for G, r in zip(frames, rings)]
        o += poly(Fr(), P, .34, c, c, 1.6)
    for i in range(1, NI - 1):
        c = ramp(FLOW, (i - 1) / (NI - 3))
        P = [flat(G, [(r[1][i][0] * .965, r[1][i][1] - .22, 0)])[0] for G, r in zip(frames, rings)]
        o += poly(Fr(), P, .26 if i % 2 else .16, c, c, 1.9)
    for G, r, c in ((frames[0], rings[0], MINT), (frames[-1], rings[-1], PINK)):      # glowing lips
        P = flat(G, [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0) for a, b in zip([r[0][k] for k in range(0, NO)], [r[1][NI - 1 - round(k * (NI - 1) / (NO - 1))] for k in range(NO)])])
        o += poly(Fr(), P, .7, WHITE, c, 1.7)
    rng = random.Random(8)                          # pixels of the LED skin
    for _ in range(120):
        j, i = rng.randrange(1, n), rng.randrange(1, NO - 1)
        t, w = rng.random(), rng.random()
        A = [flat(frames[j + d - 1], [rings[j + d - 1][0][i + e]])[0] for d in (0, 1) for e in (0, 1)]
        p = [(A[0][k] * (1 - t) + A[1][k] * t) * (1 - w) + (A[2][k] * (1 - t) + A[3][k] * t) * w for k in range(3)]
        c = rng.choice([WHITE, MINT, PINK, WHITE])
        o.append(spark(Fr(), p[0], p[1] + .3, p[2], .42, c, 2.2))
    return o


def rose_hill(T, s0, s1, side, h, a=9.6, b=28.0, rows=34, cols=11, seed=2, low=.62):
    """Bank of white LED roses right beside the walkway."""
    rng = random.Random(seed)
    o, R = [], []
    n = 7
    lift = lambda t: h * (.25 + .75 * bump(.08 + .84 * t))
    for j in range(n + 1):
        t = j / n
        G = T.fr(s0 + (s1 - s0) * t, y=0)
        H = lift(t)
        R.append(flat(G, [(side * (a - .6), 0, 0), (side * a, H, 0), (side * b, H * low, 0), (side * (b + 9), 0, 0)]))
    o.append(loft(Fr(), R, '#081020', '#123A58', .2, rough=1.0, metal=0.0))
    for j in range(rows):
        t = (j + .5) / rows
        G = T.fr(s0 + (s1 - s0) * t, y=0)
        H = lift(t)
        st = (b - a) / cols
        off = rng.uniform(.1, .9)
        c = ['#F4F0FF', '#F4F0FF', '#FFD9EC', '#F4F0FF', '#D9FFF4'][j % 5]
        slope = H * (low - 1) / (b - a)
        o.append(rep(cyl(G, side * (a + st * off), H + slope * st * off + .25, rng.uniform(-.6, .6), .24, .42, c, WHITE, 1.6, top=.38, seg=4), cols, (side * st, slope * st, 0), G))
    return o


# ------------------------------------------------------------------ Namsan
def namsan(face, seed=6):
    """The hill with its blossom and its tower; built round (0, 0), the
    viewer stands in direction `face` (x, z)."""
    rng = random.Random(seed)
    H = 100.0
    o = [mountain(0, 0, 430, H, 11, col='#232A62', e='#3C3FA0', g=.62, n=22, rows=8, squash=.8, curve=.7)]
    F = Fr()
    skin = slope(430, H, 11, .8, .7)
    a0 = math.atan2(face[1], face[0])
    for i in range(100):                           # blossom trees on the side that is seen
        k = ((i + .5) / 100) ** 1.1 * .96               # spread evenly, height by height
        t = a0 + 3.0 * ((i * .618) % 1 - .5)
        x, y, z = skin(t, k)
        q = rng.uniform(9, 15) * (1.2 - .45 * y / H)
        o.append(crown(F, -x * 1.01, y + q * .25, z * 1.01, (q, q * .72, q), 6, 3))
    P = []                                         # the lit path winds up to the top
    for i in range(46):
        k = i / 45
        x, y, z = skin(a0 + .8 * math.sin(k * 13) * (1 - .55 * k), k)
        P.append((-x * 1.03, y + 4, z * 1.03))
    o += poly(F, P, 1.5, GOLD, WARM, 1.5)
    Y = H - 4
    return o + scaled(tower(Y), Y, 1.22)


def shifted(parts, dx, dz):
    """Parts moved by (dx, dz)."""
    for p in parts:
        if 'pos' in p:
            p['pos'] = [round(p['pos'][0] + dx, 2), p['pos'][1], round(p['pos'][2] + dz, 2)]
        if 'rings' in p and p['shape'] == 'loft':
            p['rings'] = [[[round(q[0] + dx, 2), q[1], round(q[2] + dz, 2)] for q in r] for r in p['rings']]
    return parts


def scaled(parts, y0, k):
    """Parts enlarged about (0, y0, 0)."""
    for p in parts:
        x, y, z = p['pos']
        p['pos'] = [round(x * k, 2), round(y0 + (y - y0) * k, 2), round(z * k, 2)]
        for q in ('r', 'rBottom', 'rTop', 'height', 'tube'):
            if q in p:
                p[q] = round(p[q] * k, 2)
        if 'profile' in p:
            p['profile'] = [[round(a * k, 2), round(b * k, 2)] for a, b in p['profile']]
    return parts


def tower(Y):
    """Needle tower: colour-changing shaft, two-storey pod, red and white mast."""
    F = Fr()
    o = []
    o += [cyl(F, 0, Y, 0, 30, 9, '#8E95AE', WARM, .5, seg=14), cyl(F, 0, Y + 3, 0, 30.6, 2.6, WARM, WARM, 1.5, seg=14), cyl(F, 0, Y + 9, 0, 19, 7, '#A9B2C8', CYAN, .6, seg=12)]
    n, y = 7, Y + 14
    for j in range(n):
        c = ramp([MINT, CYAN, VIOLET, PINK], j / (n - 1))
        r0, r1 = 9.6 - 2.6 * j / n, 9.6 - 2.6 * (j + 1) / n
        o += [cyl(F, 0, y, 0, r0, 11.6, mix(c, SILVER, .35), c, 1.02, top=r1, seg=12), cyl(F, 0, y + 11.2, 0, r1 + .8, .9, WHITE, WHITE, 1.8, seg=12)]
        y += 11.6
    o += [lathe(F, 0, y - 2, 0, [(7, 0), (15, 5), (20.5, 9)], '#C9D3E6', PINK, .85, seg=16), cyl(F, 0, y + 7, 0, 21, 4.6, '#FFF0D8', WARM, 1.7, seg=16), cyl(F, 0, y + 11.6, 0, 22.4, 1.8, WHITE, PINK, 1.9, seg=16),
          cyl(F, 0, y + 13.4, 0, 19.6, 5.0, '#FFF0D8', WARM, 1.5, seg=16), cyl(F, 0, y + 18.4, 0, 21, 1.6, WHITE, VIOLET, 1.9, seg=16), lathe(F, 0, y + 20, 0, [(19, 0), (14, 4.5), (9, 6)], '#C9D3E6', VIOLET, .9, seg=16),
          cyl(F, 0, y + 26, 0, 11, 5, '#A9B2C8', CYAN, .9, seg=12), cyl(F, 0, y + 31, 0, 12.4, 1.2, WHITE, CYAN, 1.9, seg=12)]
    y += 32
    for j in range(8):                             # mast in red and white, with aerials
        r = 5.0 - .52 * j
        c = '#FF3B4E' if j % 2 else WHITE
        o.append(cyl(F, 0, y + j * 7.4, 0, r, 7.4, c, c, 1.15, top=r - .52, seg=8))
        if j < 5:
            o.append(torus_(0, y + j * 7.4 + 3, r + 1.6, .5, SILVER, CYAN if j % 2 else PINK))
    o.append(ball(F, 0, y + 61, 0, 2.4, '#FF2A3A', '#FF2A3A', 2.8, seg=8, rings=5))
    return o


def torus_(x, y, r, t, c, e, z=0, g=1.7):
    return dict(shape='torus', pos=[x, round(y, 2), z], r=round(r, 2), tube=t, axis='y', color=c, emissive=e, glow=g, seg=8, sides=3)


def cable_cars(a, b, n=6):
    """Line of cabins between two points (level coordinates)."""
    F = Fr()
    q = lambda t, d=0: (-(a[0] + (b[0] - a[0]) * t), a[1] + (b[1] - a[1]) * t - 26 * 4 * t * (1 - t) * .5 + d, a[2] + (b[2] - a[2]) * t)
    o = poly(F, [q(i / 6) for i in range(7)], .7, '#8E95AE', CYAN, .9)
    for i in range(n):
        x, y, z = q((i + .6) / n)
        c = [PINK, MINT, GOLD][i % 3]
        o += [beam(F, (x, y - 4.5, z), (x, y, z), .7, SILVER, WHITE, .8), box(F, x, y - 11, z, 8.4, 6.6, 8.4, c, c, .9), box(F, x, y - 9.2, z, 8.8, 3.0, 8.8, '#FFF0D8', WARM, 1.8), box(F, x, y - 4.6, z, 6.0, .8, 6.0, WHITE, c, 1.6)]
    o += [box(F, -a[0], 0, a[2], 14, a[1] + 4, 12, '#39415C', VIOLET, .5), box(F, -a[0], a[1] - 4, a[2], 15, 5, 13, WARM, WARM, 1.4)]
    return o

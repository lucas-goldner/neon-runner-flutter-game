"""Seoul: lantern stream, covered market, neon crossing, blossom tunnel."""
import math
import random

from seo_kit import (CYAN, D_BLUE, D_GREEN, D_OCHRE, D_RED, DARK, FLOOD, GOLD, GRANITE, MINT, PINK, SILVER, VIOLET, WARM, WHITE, Fr, ball, bar, beam, box, crown,
                     cyl, festoon, lathe, loft, mix, pane, paper, poly, ramp, rep, spark, text)

PAPER = [PINK, '#FFE2B0', MINT, VIOLET, '#FF8FC8', GOLD, CYAN]
STONE = '#8E95AE'


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------- stream
class Stream:
    """The sunken bed: s0..s1 with walls that rise and sink at the ends."""

    def __init__(self, T, s0, s1, top=6.3):
        self.T, self.s0, self.s1, self.top = T, s0, s1, top

    def h(self, s):
        return self.top * min(ease((s - self.s0) / 62), ease((self.s1 - s) / 58))

    def water(self):
        a, b = self.s0 + 28, self.s1 - 12
        ss = [a + (b - a) * i / 60 for i in range(61)]
        L = [self.T.fr(s).p(-13.4, 0, 0) for s in ss]
        R = [self.T.fr(s).p(13.4, 0, 0) for s in ss]
        return [(p[0], p[2]) for p in L + R[::-1]]

    def strip(self, side, a, b):
        """Ground plan of a planted strip on top of the bank."""
        ss = [self.s0 + 40 + (self.s1 - self.s0 - 78) * i / 40 for i in range(41)]
        A = [self.T.fr(s).p(side * a, 0, 0) for s in ss]
        B = [self.T.fr(s).p(side * b, 0, 0) for s in ss]
        return [(p[0], p[2]) for p in A + B[::-1]]

    def _skin(self, e, sec, ss, color, em, g, **k):
        """Moulding along the bank: sec(H) gives its cross-section."""
        R = []
        for s in ss:
            F, H = self.T.fr(s), self.h(s)
            R.append([(-F.p(e * u, v)[0], F.p(e * u, v)[1], F.p(e * u, v)[2]) for u, v in sec(H)])
        return loft(Fr(), R, color, em, g, caps=False, **k)

    def walls(self):
        o = []
        a, b = self.s0 + 14, self.s1 - 14
        N = 40
        ss = [a + (b - a) * i / N for i in range(N + 1)]
        HUES = [MINT, CYAN, VIOLET, PINK, GOLD, MINT]
        for e in (-1, 1):
            o += [self._skin(e, lambda H: [(15.1, H + .32), (15.1, H - .05), (16.3, H - .05), (16.3, H + .32)], ss, '#C4C9D8', WARM, .55),
                  self._skin(e, lambda H: [(16.2, H - .02), (24.6, H - .02), (28.5, -.1)], ss, '#0B1122', '#2A2C6A', .1, rough=1.0, metal=0.0),
                  self._skin(e, lambda H: [(13.2, 0), (13.2, .44), (15.4, .44)], ss, '#6B7290', CYAN, .16)]
            k = N // 5
            for j in range(5):                     # the edge of the water glows, hue by hue
                q = ss[j * k:(j + 1) * k + 1]
                c = ramp(HUES, (j + .5) / 5)
                o.append(self._skin(e, lambda H: [(13.16, .16), (13.05, .32), (13.2, .5)], q, c, c, 1.8))
            q = [s for s in ss if self.h(s) > 2.4]
            o.append(self._skin(e, lambda H: [(15.4, H + 1.3), (15.5, H + 1.2), (15.3, H + 1.2)], q, SILVER, WHITE, 1.1))
        s, k = self.s0, 0
        while s < self.s1 - 1:
            d = 8.0 if s < self.s0 + 72 else 14.0
            m = s + d / 2
            H = self.h(m)
            F = self.T.fr(m)
            hue = ramp(HUES, (s - self.s0) / (self.s1 - self.s0))
            for e in (-1, 1):
                L = d * (1 + (.36 if e > 0 else -.34) * (s < self.s0 + 74)) + .3
                if H < .5:
                    continue
                o.append(box(F, e * 15.6, 0, 0, .9, H, L, STONE, mix(hue, FLOOD, .45), .36))
                if H > 2.6:                        # railing on the street above
                    o.append(rep(beam(F, (e * 15.4, H + .3, -L / 2 + 1), (e * 15.4, H + 1.2, -L / 2 + 1), .12, SILVER, WHITE, .5), max(1, int(L // 9)), (0, 0, 9), F))
                    if k % 2 == (e > 0):
                        o += [beam(F, (e * 15.9, H, 2), (e * 15.9, H + 3.3, 2), .16, '#39415C', CYAN, .2), ball(F, e * 15.9, H + 3.5, 2, .42, WHITE, '#FFF0D2', 2.3, seg=6, rings=3)]
                    if k % 3 == 1 and H > 5:       # tile picture of a royal parade: bands of dancheong colours
                        cols = [D_RED, D_OCHRE, D_BLUE, D_GREEN]
                        o += [rep(pane(F, e * 15.08, 1.7 + (j % 2) * 1.0, -L / 2 + 1.1 + j * .8, .62, .8, cols[(j + k) % 4], cols[(j + k) % 4], 1.05, along=True), 4, (0, 0, 2.8), F) for j in range(3)]
            s += d
            k += 1
        return o

    def bridge(self, s, kind=0):
        F = self.T.fr(s, y=0)
        c = [MINT, PINK, GOLD, VIOLET, CYAN][kind % 5]
        H = self.top
        o = [box(F, 0, H + 1.35, 0, 38, .95, 8.4, GRANITE if kind % 2 else '#D4DAE8', mix(c, WHITE, .3), .42)]
        for e in (-1, 1):
            o += [bar(F, [(-19, H + 2.4, e * 4.0), (19, H + 2.4, e * 4.0)], .2, c, c, 2.0), bar(F, [(-19, H + 3.3, e * 4.0), (19, H + 3.3, e * 4.0)], .16, SILVER, WHITE, .9),
                  rep(beam(F, (-18, H + 2.3, e * 4.0), (-18, H + 3.3, e * 4.0), .22, SILVER, WHITE, .55), 8, (5.1, 0, 0), F)]
            for q in (-1, 1):                      # arched ribs springing from the walls
                o += poly(F, [(q * 15.0, 3.2, e * 3.2), (q * 13.0, 5.4, e * 3.2), (q * 10.4, 6.9, e * 3.2), (q * 7.4, 7.72, e * 3.2)], .6, '#A9B2C8', c, .8)
        o.append(rep(pane(F, -13.5, H + 1.5, -4.26, 1.9, .6, c, c, 1.6), 10, (3, 0, 0), F))
        o.append(rep(box(F, -9.6, H + 1.25, 0, .5, .1, 7.4, c, c, 1.8), 9, (2.4, 0, 0), F))
        if kind == 2:                              # the old one: stone posts with lotus heads
            o.append(rep(ball(F, -14.4, H + 3.6, -4.0, (.36, .5, .36), GRANITE, GOLD, 1.2, seg=5, rings=3), 9, (3.6, 0, 0), F))
        return o

    def lanterns(self, skip, step=9.6, n=10, seed=4):
        """Paper lanterns on strings from bank to bank."""
        rng = random.Random(seed)
        o, s, k = [], self.s0 + 58, 0
        while s < self.s1 - 48:
            if all(abs(s - q) > 6.5 for q in skip):
                F, H = self.T.fr(s, y=0), self.h(s)
                dw = rng.uniform(-4.5, 4.5)
                a = (k * 2) % len(PAPER)
                cols = PAPER[a:] + PAPER[:a] if (k // 6) % 2 else [PAPER[(k // 2) % len(PAPER)], '#FFE2B0', PAPER[(k // 2) % len(PAPER)], WHITE]
                top = max(H, 5.6) + 4.7
                o += festoon(F, (-15.9, top, -dw), (15.9, top, dw), 2.2, n, rng.uniform(.5, .64), cols, 1.45, k=2, small=True)
                if k % 2:
                    o += [beam(F, (e * 15.9, H, e * dw), (e * 15.9, top + .3, e * dw), .16, '#39415C', CYAN, .2) for e in (-1, 1)]
            s += step
            k += 1
        return o

    def afloat(self, seed=9):
        rng = random.Random(seed)
        o = []
        s = self.s0 + 48
        while s < self.s1 - 40:                    # lotus candles drifting by
            F = self.T.fr(s, y=0)
            for e in (-1, 1):
                if rng.random() < .8:
                    c = rng.choice([PINK, '#FFB3DA', WHITE, MINT, GOLD])
                    u, w = e * rng.uniform(7.9, 12.3), rng.uniform(-2, 2)
                    o += [cyl(F, u, .05, w, .22, .36, c, c, 1.25, top=.62, seg=5), spark(F, u, .56, w, .2, WARM, 2.6)]
            s += 8
        return o

    def rapids(self, s, side):
        """Curtain of water off the end wall, lit from below."""
        o = []
        for j in range(9):
            F = self.T.fr(s + (j - 4) * 1.9, y=0)
            H = self.h(s + (j - 4) * 1.9) + .2
            c = ramp([CYAN, WHITE, VIOLET, WHITE, CYAN], j / 8)
            o += [box(F, side * 14.9, .3, 0, .3, H, 1.5, '#CFEFFF', c, .95), box(F, side * 14.0, .06, 0, 1.6, .3, 1.8, WHITE, c, 1.1)]
        return o


def dragon(T, s0, side=-1, L=44):
    """Festival lantern: a sea dragon looping through the water."""
    o, pts = [], []
    n = 24
    for i in range(n + 1):
        t = i / n
        F = T.fr(s0 + L * (1 - t), y=0)
        y = .5 + 2.7 * abs(math.sin(t * 3 * math.pi)) ** .8 * (1 - .35 * t) + (3.0 * max(0, 1 - t * 9))
        pts.append(F.p(side * (10.4 + .7 * math.sin(t * 9)), y, 0))
    G = Fr()
    q = [(-p[0], p[1], p[2]) for p in pts]
    cs = [MINT, '#1FD0A0', CYAN, VIOLET, PINK]
    ring = []
    for i, p in enumerate(q):                      # one skin, changing colour along the way
        th = .95 * (1 - .75 * i / n)
        ring.append([(p[0] + th * math.cos(k * math.pi / 3), p[1] + th * math.sin(k * math.pi / 3), p[2]) for k in range(6)])
    for j in range(8):
        a, b = round(n * j / 8), round(n * (j + 1) / 8)
        c = ramp(cs, (j + .5) / 8)
        o.append(loft(G, ring[a:b + 1], c, c, .85, caps=j == 7))
    for i in range(1, n, 2):
        m, th = q[i], .95 * (1 - .75 * i / n)
        o.append(beam(G, (m[0], m[1] + th * .6, m[2]), (m[0], m[1] + th + .8, m[2] - .3), .24, GOLD, GOLD, 1.7))
    F = T.fr(s0 - .8, side * 10.4, y=0)               # the head looks at the runner
    o += [ball(F, 0, 4.4, 0, (1.25, 1.05, 1.6), MINT, MINT, .95, seg=9, rings=6), ball(F, 0, 4.0, -1.5, (.85, .6, 1.0), MINT, '#8FFFE0', .95, seg=8, rings=5), box(F, 0, 3.35, -1.3, 1.2, .16, 1.5, D_RED, PINK, 1.5)]
    for e in (-1, 1):
        o += [ball(F, e * .62, 4.95, -1.0, .32, WHITE, WHITE, 2.4, seg=6, rings=4), ball(F, e * .62, 4.98, -1.28, .15, DARK, seg=5, rings=3)]
        o += poly(F, [(e * .5, 5.3, .1), (e * .95, 6.4, .6), (e * .75, 7.1, 1.4)], .28, GOLD, GOLD, 1.8) + [beam(F, (e * .7, 4.0, -2.1), (e * 1.9, 4.7, -2.9), .12, GOLD, GOLD, 2.0)]
        o += [beam(F, (e * .9, 4.6 - j * .45, .5), (e * 2.0, 4.9 - j * .6, 1.5), .3, PINK, PINK, 1.4) for j in range(3)]
    return o


def carp(T, s, side=1, c=PINK, c2=GOLD):
    """Leaping carp lantern."""
    F = T.fr(s, side * 10.6, y=0)
    n, o = 8, []
    ctr = [(-.2, 1.0, 2.8, .35), (0, 2.3, 2.0, .95), (0, 3.6, .9, 1.25), (0, 4.5, -.5, 1.15), (0, 4.8, -1.9, .85), (0, 4.6, -2.9, .45)]
    rings = [[(x + r * .7 * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n) * .9, z + r * math.sin(2 * math.pi * i / n) * .35) for i in range(n)] for x, y, z, r in ctr]
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        o.append(loft(F, [a, b], c if k % 2 else mix(c, WHITE, .45), c if k % 2 else WARM, 1.0))
    o += [beam(F, (0, 1.0, 2.8), (e * 1.1, -.0, 4.2), .55, c2, c2, 1.4) for e in (-1, 1)] + [beam(F, (e * .7, 3.6, .2), (e * 2.0, 2.9, 1.2), .4, c2, c2, 1.4) for e in (-1, 1)]
    o += [ball(F, e * .55, 5.05, -2.0, .22, WHITE, WHITE, 2.4, seg=6, rings=4) for e in (-1, 1)] + [beam(F, (0, 5.2, .4), (0, 6.0, -.6), .3, c2, c2, 1.4)]
    o += [cyl(F, 0, .05, 2.6, 1.6, .25, WHITE, CYAN, 1.1, top=1.0, seg=8)]
    return o


def moon_rabbit(T, s, side=-1):
    """Crescent moon with the rabbit that pounds rice cakes on it."""
    F = T.fr(s, side * 10.6, y=0)
    o = []
    A = [(2.6 * math.cos(math.radians(d)), 4.3 + 2.6 * math.sin(math.radians(d))) for d in range(-150, 91, 24)]
    for i, (p, q) in enumerate(zip(A, A[1:])):
        o.append(beam(F, (p[0], p[1], 0), (q[0], q[1], 0), .45 + .75 * math.sin(math.pi * (i + .5) / (len(A) - 1)), GOLD, '#FFE08A', 1.5))
    W_, e = '#FFFFFF', (WHITE, .95)
    o += [cyl(F, 0, 0, 0, .8, 1.0, SILVER, CYAN, .5, seg=8), ball(F, -.3, 3.0, 0, (.8, .95, .7), W_, *e, seg=8, rings=5), ball(F, -.5, 4.3, -.1, .6, W_, *e, seg=8, rings=5), box(F, .75, 2.5, 0, .7, .9, .7, '#B07A4A', FLOOD, .8),
          beam(F, (.7, 3.0, 0), (.95, 4.9, 0), .18, '#B07A4A', FLOOD, 1.0), box(F, .95, 4.6, 0, .5, .5, .5, '#B07A4A', FLOOD, 1.0)]
    o += [beam(F, (-.5 + q * .25, 4.7, 0), (-.5 + q * .5, 6.0, .15), .3, W_, PINK, .9) for q in (-1, 1)] + [ball(F, -.5 + q * .25, 4.4, -.65, .09, DARK, seg=4, rings=2) for q in (-1, 1)]
    return o


# ------------------------------------------------------------------- market
FOOD = ['TTEOKBOKKI', 'MANDU', 'GIMBAP', 'HOTTEOK', 'BINDAETTEOK', 'KALGUKSU', 'EOMUK', 'BIBIMBAP', 'SIKHYE', 'JAPCHAE']


def market_gate(T, s):
    F = T.fr(s)
    o = []
    for e in (-1, 1):
        o += [box(F, e * 9.6, 0, 0, 1.6, 9.0, 1.6, '#B8382C', '#FF5A3C', .5), box(F, e * 9.6, 0, 0, 2.2, 1.0, 2.2, GRANITE, FLOOD, .5), box(F, e * 9.6, 8.0, 0, 2.0, .5, 2.0, D_GREEN, D_GREEN, 1.0)]
    o += [box(F, 0, 8.6, 0, 22, 4.2, 1.2, '#1A1440', VIOLET, .3), *poly(F, [(-11, 8.7, -.7), (11, 8.7, -.7), (11, 12.8, -.7), (-11, 12.8, -.7)], .26, PINK, PINK, 2.2, close=True)]
    o += text(F, '광장시장', 0, 10.5, -.85, 2.0, GOLD, 2.4) + text(F, 'GWANGJANG MARKET', 0, 9.2, -.85, .85, WHITE, 2.0, gap=.92)
    return o


def arcade(T, s0, s1, bay=10.0):
    """Translucent vault, neon ribs, shop fronts."""
    sec = [(-12.0, 5.6), (-11.0, 8.6), (-7.4, 11.0), (0, 12.4), (7.4, 11.0), (11.0, 8.6), (12.0, 5.6)]
    ring = lambda F: [(F, u, v) for u, v in sec] + [(F, u * .975, v - .32) for u, v in sec[::-1]]
    G = Fr()
    flat = lambda r: [(-F.p(u, v)[0], F.p(u, v)[1], F.p(u, v)[2]) for F, u, v in r]
    o, n = [], int(round((s1 - s0) / bay))
    cols = [MINT, CYAN, VIOLET, PINK, '#FF8FC8', GOLD]
    for i in range(n):
        a, b = T.fr(s0 + bay * i), T.fr(s0 + bay * (i + 1))
        t = i / n * 3 % 1
        c = ramp(cols + [cols[0]], t)
        o.append(loft(G, [flat(ring(a)), flat(ring(b))], '#26386A', mix(c, '#7F96FF', .6), .34, caps=False))
        rib = [(u * .955, v - .45, 0) for u, v in sec]
        o += poly(a, [(-11.5, 0, 0)] + rib + [(11.5, 0, 0)], .32, mix(c, WHITE, .3), c, 1.5)
        F = T.fr(s0 + bay * (i + .5))
        o += [bar(F, [(u, v, -bay / 2), (u, v, bay / 2)], .22, SILVER, WARM, 1.5) for u, v in ((-8.15, 7.15), (8.15, 7.15))]
        for e in (-1, 1):                          # shop fronts: shutters, bolts of silk, lit shelves
            q = (i * 5 + (e > 0) * 3) % 7
            k = ['#FFC98A', '#FF9AC8', '#9AE8D2', '#FFE0A8', '#B9A4FF', '#FFB070', '#8FD0FF'][q]
            o += [pane(F, e * 11.8, 0, 0, bay + .3, 5.8, '#30304E', k, .22, along=True), pane(F, e * 11.6, .8, 0, bay - 2.2, 2.7, k, k, .85, along=True),
                  pane(F, e * 11.55, 3.9, 0, bay - 1.2, 1.3, mix(k, DARK, .25), k, .95, along=True), pane(F, e * 11.45, 4.35, 0, bay * .5, .4, WHITE, WHITE, 1.3, along=True)]
            o += [rep(pane(F, e * 11.5, .8, -bay / 2 + 2.0, .3, 2.7, '#30304E', k, .2, along=True), 3, (0, 0, 3), F), bar(F, [(e * 11.4, 2.2, -bay / 2 + 1.1), (e * 11.4, 2.2, bay / 2 - 1.1)], .2, '#30304E', k, .3)]
    return o


def stall(fr, W, kind, c, c2):
    """Street kitchen; fr: outward facing side frame at the counter's front."""
    o = [box(fr, 0, 0, .9, W, .95, 1.5, '#C9CEDC', WARM, .32), pane(fr, 0, .35, .11, W - .3, .42, c, c, 1.3)]
    if kind == 0:                                  # pans of red rice cakes
        o += [rep(cyl(fr, -W / 2 + .8, .95, .8, .62, .22, '#2A2A36', FLOOD, .3, seg=5), 3, (1.3, 0, 0), fr), rep(cyl(fr, -W / 2 + .8, 1.12, .8, .5, .1, '#FF4A1E', '#FF4A1E', 1.4, seg=5), 3, (1.3, 0, 0), fr)]
    elif kind == 1:                                # steamers, stacked
        o += [rep(lathe(fr, -W / 2 + .7, .95, .8, [(.55, 0), (.5, .33), (.56, .35), (.5, .68), (.55, .7), (.45, 1.05)], '#D8A868', FLOOD, .8, seg=5), 3, (1.25, 0, 0), fr)]
    elif kind == 2:                                # heaps of fruit
        for j, k in enumerate(('#FF5A3C', '#FFC23D', '#FF8FC8')):
            o += [cyl(fr, -W / 2 + .75 + j * 1.25, .95, .8, .62, .62, k, k, .95, top=.15, seg=6)]
    else:                                          # griddle of pancakes under steam
        o += [cyl(fr, -.5, .95, .8, 1.0, .25, '#2A2A36', FLOOD, .3, seg=8), rep(cyl(fr, -1.0, 1.18, .8, .32, .1, '#F2B04A', '#FFB84A', 1.2, seg=5), 3, (.55, 0, 0), fr)]
    o.append(rep(beam(fr, (-W / 2, 0, 1.6), (-W / 2, 3.0, 1.6), .12, '#5A627C'), 2, (W, 0, 0), fr))
    # striped awning and its bulbs
    n = 4
    for j in range(n):
        x = -W / 2 + W * (j + .5) / n
        k = c if j % 2 else WHITE
        o.append(loft(fr, [[(x - W / n / 2, 2.55, -.15), (x + W / n / 2, 2.55, -.15)], [(x - W / n / 2, 3.1, 1.7), (x + W / n / 2, 3.1, 1.7)]], k, k, .7, caps=False))
    o.append(rep(spark(fr, -W / 2 + .4, 2.3, .1, .18, WARM, 2.6), 4, ((W - .8) / 3, 0, 0), fr))
    return o + [rep(cyl(fr, -W / 2 + .9, 0, -.55, .24, .5, c2, c2, .8, seg=5), 2, (1.7, 0, 0), fr)]


def hang_sign(fr, word, c, v=7.3):
    W = len(word) * .8 + 1.0
    return [box(fr, 0, v, 0, W, 1.35, .24, '#1A1440', c, .25), bar(fr, [(-W / 2, v + 1.4, 0), (W / 2, v + 1.4, 0)], .24, c, c, 2.0), bar(fr, [(-W / 2, v - .05, 0), (W / 2, v - .05, 0)], .24, c, c, 2.0)] + text(fr, word, 0, v + .28, -.2, .8, WHITE if c != WHITE else GOLD, 2.0, gap=.8)


def pennants(fr, v, n=9, span=17):
    """Row of silk flags across the lane."""
    o = [beam(fr, (-span / 2, v + 1.1, 0), (span / 2, v + 1.1, 0), .06, SILVER, WHITE, .4)]
    for j, c in enumerate((D_RED, GOLD, D_GREEN, WHITE, D_BLUE)):
        m = len(range(j, n, 5))
        if m:
            o.append(rep(pane(fr, -span / 2 + span * (j + .5) / n, v, 0, span / n * .6, 1.1, c, c, .85), m, (span * 5 / n, 0, 0), fr))
    return o


# ------------------------------------------------------------- neon crossing
def sign_stack(fr, rng, n=6, word=None):
    """Flag signs, one per floor, on a mast at the edge of the pavement."""
    o = [beam(fr, (0, 0, .4), (0, 3 + n * 1.45, .4), .3, '#39415C', VIOLET, .25)]
    cols = [MINT, PINK, VIOLET, CYAN, GOLD, WHITE, '#FF8FC8']
    for j in range(n):
        c = cols[(rng.randrange(7) + j) % 7]
        y, w = 3.0 + j * 1.45, rng.uniform(1.9, 2.5)
        o += [box(fr, 0, y, .2, .3, 1.15, w, mix(c, DARK, .45), c, .62), pane(fr, 0, y + .1, .2 - w / 2 - .03, .8, .95, c, c, 1.2), *[pane(fr, q * .17, y + .6, .2, w * .72, .24, WHITE, WHITE, 1.7, along=True) for q in (-1, 1)]]
    return o


def screen(fr, w, h, kind, v=3.0, seed=1):
    """LED wall: frame, equaliser bars, waves or rings; seen from -w."""
    rng = random.Random(seed)
    cols = [MINT, CYAN, VIOLET, PINK, '#FF8FC8', GOLD]
    o = [box(fr, 0, v, .4, w, h, .7, '#0E1030', '#2A1F6E', .55)] + poly(fr, [(-w / 2, v, 0), (w / 2, v, 0), (w / 2, v + h, 0), (-w / 2, v + h, 0)], .22, SILVER, WHITE, 1.4, close=True)
    o += [beam(fr, (e * w * .36, 0, .5), (e * w * .36, v, .5), .55, '#39415C', VIOLET, .2) for e in (-1, 1)]
    if kind == 'bars':
        n = 14
        for i in range(n):
            t = (i + .5) / n
            k = .2 + .62 * abs(math.sin(t * 7.3 + seed)) * (.6 + .4 * math.sin(t * 3.1))
            c = ramp(cols, t)
            o += [pane(fr, (t - .5) * w * .9, v + h * .08, -.08, w / n * .55, h * k, c, c, 1.4), pane(fr, (t - .5) * w * .9, v + h * (.11 + k), -.08, w / n * .55, h * .02, WHITE, WHITE, 1.9)]
    elif kind == 'waves':
        for j in range(5):
            c = cols[(j + seed) % 6]
            P = [((i / 9 - .5) * w * .92, v + h * (.18 + .15 * j) + h * .09 * math.sin(i * .9 + j * 1.3), -.05) for i in range(10)]
            o += poly(fr, P, h * .035, c, c, 1.7)
    elif kind == 'rings':
        h_, h = h, min(h, w) * .95
        v += (h_ - h) / 2
        for j, r in enumerate((.42, .3, .18)):
            c = cols[(j * 2 + seed) % 6]
            P = [(h * r * math.cos(2 * math.pi * i / 12), v + h * .5 + h * r * math.sin(2 * math.pi * i / 12), -.05) for i in range(12)]
            o += poly(fr, P, h * .04, c, c, 1.7, close=True)
        for e in (-1, 1):
            o += [rep(pane(fr, e * w * .4, v + h * .12, -.08, w * .08, h * .05, PINK, PINK, 1.5), 9, (0, h * .085, 0), fr)]
    else:                                          # a blossom of five petals
        for j in range(5):
            a = math.radians(90 + 72 * j)
            o.append(ball(fr, h * .22 * math.cos(a), v + h * .52 + h * .22 * math.sin(a), -.1, (h * .15, h * .15, .15), '#FF8FC8', '#FF8FC8', 1.35, seg=8, rings=4))
        o.append(ball(fr, 0, v + h * .52, -.25, (h * .08, h * .08, .2), GOLD, GOLD, 2.0, seg=8, rings=4))
        for j in range(8):
            o.append(ball(fr, rng.uniform(-.42, .42) * w, v + h * rng.uniform(.08, .92), -.1, (h * .025, h * .018, .1), PINK, PINK, 1.6, seg=5, rings=3))
    return o


def pocha(fr, W=6.4, c='#FF7A2E'):
    """Tented street bar: glowing canvas, clear windows."""
    k = (c, .8)
    o = [box(fr, 0, 0, 1.7, W, 1.0, 3.2, c, *k), box(fr, 0, 1.0, 1.7, W - .1, 1.1, 3.1, '#FFE2B0', WARM, 1.15), box(fr, 0, 2.1, 1.7, W, .5, 3.2, c, *k),
         loft(fr, [[(-W / 2 - .2, 2.6, -.1), (W / 2 + .2, 2.6, -.1), (W / 2 + .2, 2.6, 3.5), (-W / 2 - .2, 2.6, 3.5)], [(-W / 2 - .2, 3.5, 1.6), (W / 2 + .2, 3.5, 1.6), (W / 2 + .2, 3.5, 1.8), (-W / 2 - .2, 3.5, 1.8)]], c, c, 1.0)]
    o += [rep(pane(fr, -W / 2 + .1, 1.0, .08, .14, 1.1, c, *k), 5, ((W - .2) / 4, 0, 0), fr), rep(spark(fr, -W / 2 + .6, 2.45, -.15, .19, WARM, 2.4), 6, ((W - 1.2) / 5, 0, 0), fr)]
    return o


# ----------------------------------------------------------- blossom tunnel
def blossom_arch(T, s, rng, lights=True):
    """Two old cherry trees whose branches meet over the lanes."""
    F = T.fr(s)
    o = []
    for e in (-1, 1):
        d = rng.uniform(-1.5, 1.5)
        h = rng.uniform(.9, 1.12)
        o += poly(F, [(e * 9.7, 0, d), (e * 9.1, 4.4, d), (e * 6.6, 9.2, d * .5)], .52, '#4A2C3C', '#8A3A60', .14)
        o += [crown(F, e * 10.2, 7.9 * h, d, (3.5, 2.9, 4.3), 7, 4), crown(F, e * 5.9, 11.0, d * .5 + 1, (3.8, 2.6, 4.4), 7, 4)]
        if lights:                                 # pink floodlight at the foot and a paper lantern
            o += [cyl(F, e * 8.4, .1, d, .34, .24, PINK, PINK, 2.6, seg=5), paper(F, e * 7.1, 6.4, d, .42, rng.choice(['#FFE2B0', '#FFB3DA', WHITE]), 1.6)]
    return o + [crown(F, 0, 12.6, -1, (3.8, 2.1, 4.2), 7, 4)]

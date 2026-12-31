"""Downtown: corrugated-iron houses, snow banks, lights over the street, the
winter market, and the Yule Cat. House frame: front at z = 0, +z = street."""
import math

from rvk_kit import *  # noqa: F403

PAINT = ['#E0342F', '#2B6FE0', '#F0A81C', '#17A58C', '#E8EEF8', '#E2567A', '#3A4562', '#F2D34A', '#6C55D8', '#23A9E0', '#F0713A', '#2FA25F']


def window(x, y, z, w, h, e='#FFBE6E', g=1.0, frame='#F2F6FF'):
    sill = [box(x, y - .26, z + .12, w + .42, .14, .3, *SN)] if y < 5 else []
    return [pane(x, y - .14, z + .05, w + .34, h + .3, mix(frame, '#8FB0EC', .45), .8), pane(x, y, z + .13, w, h, e, g * 1.12), pane(x, y + h * .62, z + .19, w, .09, mix(frame, '#8FB0EC', .45), .8)] + sill


def iron(w, d, y0, y1, c, k=.36, pitch=.95, depth=.26):
    """Walls clad in corrugated iron: a zigzag front, plain sides."""
    n = max(4, round(w / pitch))
    pts = [(-w / 2, -d)] + [(-w / 2 + w * i / (2 * n), 0 if i % 2 == 0 else -depth) for i in range(2 * n + 1)] + [(w / 2, -d)]
    return prism(pts, y0, y1, *paint(c, k))


def house(kind, w, c, seed=0, lights='#CFF3FF', d=9.0, shop=None, side=0):
    """0 = gable to the street, 1 = eaves to the street with a dormer, 2 = a
    taller town house with a cornice. side = +-1: windows in that side wall."""
    o = []
    trim = '#F4F7FF' if c != '#E8EEF8' else '#3B6FD0'
    te = dim(trim, .5)
    u = lambda i: noise(seed, i)
    glow = lambda i: ('#FFBE6E', 1.05) if u(i) > .34 else ('#FF9E4A', .95) if u(i) > .16 else ('#31507F', .5)
    base = .7
    o.append(box(0, 0, -d / 2 + .04, w + .16, base, d + .16, '#59627A', '#8795BE', .4))
    if kind == 0:
        eav, top = 6.1 + .9 * u(1), 4.2 + .8 * u(2)
        o += [iron(w, d, base, eav, c), gable(0, eav - .02, -d / 2 - .04, w - .02, top, d - .1, *paint(c, .4)), roof(0, eav - .32, -d / 2 + .12, w + 1.0, top + .42, d + .9)]
        # painted bargeboards with lights
        for s in (-1, 1):
            a, b = (s * (w / 2 + .5), eav - .28, .58), (0, eav + top + .14, .58)
            o.append(beam(a, b, .3, trim, te, 1))
            o.append(beam((a[0], a[1] - .2, .7), (b[0], b[1] - .24, .7), .1, lights, lights, 2.2))
            for i in range(4):
                t = (i + .5) / 4
                o.append(cyl(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - .95, .7, .015, .75 - .3 * (i % 2), lights, lights, 1.7, top=.08, seg=3))
        cols = (-w * .27, w * .27) if w < 8.6 else (-w * .33, 0, w * .33)
        for i, x in enumerate(cols):
            o += window(x, 3.95, .02, 1.05, 1.5, *glow(i + 3))
        o += window(0, eav + .55, .02, 1.1, 1.45, *glow(9))
        ground = list(cols)
    elif kind == 1:
        eav, top = 5.7 + .8 * u(1), 3.4
        o += [iron(w, d, base, eav, c), roof(0, eav - .1, -d / 2, d + 1.2, top + .1, w + .7, yaw=90)]
        for s in (-1, 1):
            o.append(gable(s * (w / 2 - .1), eav - .04, -d / 2, d, top - .3, .2, *paint(c, .4), yaw=90))
        o += [box(0, eav - .05, .1, w + .3, .22, .4, trim, te, 1), *icicles(-w / 2, w / 2, eav - .02, .34, lights)]
        # dormer
        o += [box(0, eav + .1, -1.7, 2.9, 1.7, 3.2, *paint(c, .4)), gable(0, eav + 1.78, -1.7, 2.88, 1.15, 3.18, *paint(c, .4)), roof(0, eav + 1.62, -1.6, 3.7, 1.4, 3.8, .26), *window(0, eav + .45, -.06, 1.2, 1.15, *glow(8)),
              beam((-1.8, eav + 1.68, .32), (0, eav + 3.02, .32), .16, lights, lights, 1.6), beam((1.8, eav + 1.68, .32), (0, eav + 3.02, .32), .16, lights, lights, 1.6)]
        n = 3 if w < 10.5 else 4
        cols = [w * (-.5 + (i + .5) / n) for i in range(n)]
        for i, x in enumerate(cols):
            o += window(x, 3.75, .02, 1.05, 1.4, *glow(i + 3))
        ground = cols[:1] + cols[-1:]
    else:
        eav = 9.6 + 1.2 * u(1)
        o += [iron(w, d, base, eav, c), box(0, eav, -d / 2 + .2, w + .7, .5, d + .8, trim, te, 1), box(0, eav + .5, -d / 2 + .2, w + .5, .42, d + .5, SNOW), *icicles(-w / 2 - .3, w / 2 + .3, eav + .02, .56, lights)]
        cols = (-w * .3, 0, w * .3)
        for f in range(2):
            for i, x in enumerate(cols):
                o += window(x, 3.9 + 2.75 * f, .02, 1.05, 1.6, *glow(i + 3 * f + 3))
        ground = list(cols[:1]) + list(cols[2:])
    # ground floor: a lit shop front or windows, and a door with a lamp
    if shop:
        o += [pane(0, .55, .06, w * .82, 2.35, '#FFAA58', 1.0), box(0, 2.95, .3, w * .9, .16, .9, *SN), box(0, 2.72, .62, w * .9, .16, .1, shop, shop, 2.1)]
        for i in range(5):
            o.append(pane(w * .205 * (i - 2), .55, .2, .13, 2.35, trim, .85))
        for i in range(6):                     # wares: jumpers, mugs, paper stars
            k = PAINT[(seed + i * 5) % 12]
            o.append(pane(w * (-.36 + .144 * i), .8 + .5 * (i % 2), .13, .75 + .3 * u(i + 20), .8 + .35 * u(i + 30), k, 1.0))
    else:
        for i, x in enumerate(ground):
            o += window(x if w > 8 else x * 1.12, 1.25, .02, 1.0, 1.35, *glow(i + 12))
    o += [pane(0, .1, .24, 1.25, 2.25, dim(c, .42), 1.0), box(0, 2.42, .45, 1.9, .14, 1.0, *SN), box(0, 0, .55, 1.9, .3, .9, *SN),
          box(.95, 1.95, .28, .2, .34, .2, LAMP, LAMP, 2.4)]
    if side:
        for y, zz in ((3.8, -2.4), (3.8, -5.6), (1.25, -2.4), (1.25, -5.6)):
            x = side * (w / 2 + .06)
            e, g = glow(int(y * 3 - zz))
            o += [pane(x, y - .14, zz, 1.4, 1.75, '#C2D4F6', .8, 90), pane(x + side * .09, y, zz, 1.06, 1.45, e, g * 1.12, 90)]
        if kind != 2:
            o += [pane(x, eav + .5, -d / 2, 1.3, 1.4, '#C2D4F6', .8, 90), pane(x + side * .09, eav + .64, -d / 2, .96, 1.1, '#FFBE6E', 1.15, 90)] if kind == 1 else []
    # chimney with a cap of snow
    o += [box(w * .24, eav + 1.2, -d * .55, .8, 2.7, .8, '#6A5560', '#B07A70', .3), box(w * .24, eav + 3.9, -d * .55, 1.0, .25, 1.0, SNOW)]
    return o


def knit(n, rows, w, cols):
    """A strip of Icelandic sweater pattern, n stitches wide, as flat cells in
    the z = 0 plane, y down from 0."""
    k = w / n
    o = []
    for j, r in enumerate(rows):
        m, i = len(r), 0
        while i < n:
            c = r[i % m]
            e = i
            while e + 1 < n and r[(e + 1) % m] == c:
                e += 1
            if c != '.':
                o.append(pane(-w / 2 + k * (i + e + 1) / 2, -k * (j + 1), 0, k * (e - i + 1) * .97, k * .95, cols[c], 1.1))
            i = e + 1
    return o


YOKE = ['aaaaaaaa', 'b..bb..b', '..bbbb..', '.bb..bb.', 'bb.cc.bb', '.bb..bb.', '..bbbb..', 'b..bb..b', 'aaaaaaaa']


def hut(c, seed=0):
    """Winter-market hut, 4.4 m wide, open to +z."""
    e = [GOLD, '#FF7A6E', CYAN][seed % 3]
    o = [box(0, 0, -1.4, 4.2, 1.05, 2.6, '#7A4B34', '#C97C4E', .72), box(0, 1.05, -2.55, 4.2, 1.7, .2, '#6B4130', '#FFB873', .75), box(0, 1.05, -.2, 4.4, .14, .7, '#A06A48', '#FFC98A', .8)]
    for s in (-1, 1):
        o.append(box(s * 2.0, 0, -.2, .2, 2.75, .2, '#7A4B34', '#C97C4E', .72))
    o += [roof(0, 2.55, -1.3, 5.2, 1.6, 3.7, .3), gable(0, 2.62, .3, 4.5, 1.4, .1, *paint(c, .5)), gable(0, 2.62, -2.6, 4.5, 1.4, .1, *paint(c, .4)), box(0, 2.62, .42, 4.7, .12, .12, e, e, 2.3), box(0, 2.35, -1.2, 3.4, .14, .14, LAMP, LAMP, 2.4)]
    for i in range(4):
        k = [e, '#FFF2D8', '#FF5A6E', '#8FE3FF'][(i + seed) % 4]
        o.append(box(-1.4 + i * .95, 1.19, -.35, .6, .34 + .14 * (i % 2), .45, k, k, .95))
    o += [row(cyl(-1.9, 2.12, .5, .015, .45, '#CFF3FF', '#CFF3FF', 1.7, top=.07, seg=3), 7, (.63, 0, 0))]
    return o


def frost_tree(h, seed=0):
    """Birch in hoar frost with fairy lights."""
    o = [cyl(0, 0, 0, .22, h * .5, '#5B5470', '#8D86B8', .4, top=.12, seg=5)]
    for i, (y, rr) in enumerate(((.55, .3), (.74, .26), (.9, .17))):
        a = noise(seed, i) * 6.28
        o.append(ball(math.cos(a) * .25, h * y, math.sin(a) * .25, [h * rr, h * rr * .8, h * rr], '#2FA050', '#2F8048', .3, seg=8, rings=5))
    for i in range(9):
        a, y = i * 2.4, .45 + .055 * i
        q = h * (.31 - .018 * i)
        o.append(bulb(math.cos(a) * q, h * y, math.sin(a) * q, .13, GOLD if i % 2 else '#BFF3FF'))
    return o


def fir(h, lit=True, seed=0):
    """Snow-laden fir."""
    o = [cyl(0, 0, 0, .25, h * .16, '#4A3A40', seg=5)]
    for i in range(4):
        y = h * (.12 + .21 * i)
        rr = h * (.25 - .055 * i)
        o += [cyl(0, y, 0, rr, h * .27, '#1F5A56', '#2F8F88', .35, top=rr * .12, seg=7), cyl(0, y + h * .085, 0, rr * .78, h * .19, *SN, top=rr * .1, seg=7)]
    if lit:
        for i in range(10):
            a, t = i * 2.2, i / 10
            q = h * (.245 - .2 * t)
            o.append(bulb(math.cos(a) * q, h * (.14 + .7 * t), math.sin(a) * q, .13, [GOLD, '#FF5A6E', '#BFF3FF'][i % 3]))
        o.append(bulb(0, h * 1.03, 0, .32, '#FFF0B8', 2.8))
    return o


# --------------------------------------------------------------- the Yule Cat
def yule_cat():
    """The giant cat of Icelandic Christmas folklore, made of fur and fairy
    lights, standing astride the street. The runner comes from -z, where it
    looks; |x| < 6.6 stays clear up to 9 m."""
    F, FE = '#1B2240', '#33458C'
    o, pts = [], []

    def tube(P, R, n=9, flat=1.0, dots=0, g=.42):
        """Skin along a path of centres (x, y, z) in the y-z plane."""
        rings = []
        for i, (c, rr) in enumerate(zip(P, R)):
            a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
            t = [b[k] - a[k] for k in range(3)]
            m = math.hypot(t[1], t[2]) or 1
            ny, nz = t[2] / m, -t[1] / m
            ring = []
            for k in range(n):
                w = 2 * math.pi * k / n
                u, v = math.cos(w) * rr * flat, math.sin(w) * rr
                ring.append((c[0] + u, c[1] + v * ny, c[2] + v * nz))
            rings.append(ring)
            if dots:
                for k in range(0, n, dots):
                    w = 2 * math.pi * (k + .5 * (i % 2)) / n
                    u, v = math.cos(w) * (rr * flat + .12), math.sin(w) * (rr + .12)
                    pts.append((c[0] + u, c[1] + v * ny, c[2] + v * nz))
        o.append(loft(rings, F, FE, g))

    # arched back, from the haunches to the neck
    tube([(0, 13.2, 12.6), (0, 14.6, 11), (0, 16.4, 7.5), (0, 17.6, 3), (0, 17.6, -2), (0, 16.6, -6), (0, 16.2, -9), (0, 16.8, -11)], [2.4, 4.4, 5.2, 5.2, 5.0, 4.8, 4.0, 3.2], 10, 1.42, 1)
    # legs: hips outside the lanes, paws on the pavement
    for s in (-1, 1):
        tube([(s * 6.2, 16, -7), (s * 8.4, 11.5, -8), (s * 9.5, 6.5, -8.4), (s * 9.7, 2.6, -8.8), (s * 9.7, .9, -9.4)], [2.6, 2.3, 1.7, 1.45, 1.7], 8, 1, 2)
        o.append(ball(s * 9.7, .95, -10.6, [1.75, 1.0, 1.9], F, FE, .5, seg=9, rings=4))
        for k in (-1, 0, 1):
            o.append(cyl(s * 9.7 + k * .85, .12, -12.45, .16, .55, '#FFF6DE', '#FFF0C8', 1.8, top=.02, seg=4, rot=[-68, 0, 0]))
        tube([(s * 6.0, 15, 9), (s * 8.7, 11.5, 9.6), (s * 9.9, 7.4, 8.2), (s * 9.6, 4.2, 10.4), (s * 9.7, .9, 9.6)], [3.0, 2.9, 2.0, 1.4, 1.5], 8, 1, 2)
        o.append(ball(s * 9.7, .85, 8.6, [1.6, .9, 1.9], F, FE, .5, seg=9, rings=4))
    # tail: up and curled
    T = [(0, 14.4, 12.6), (.6, 15.4, 16), (1.6, 18.6, 18.4), (2.4, 22.8, 18.6), (2.2, 26.6, 17), (.8, 29.2, 15.8), (-1.6, 29.8, 16.2), (-3, 28.2, 17.2)]
    tube(T, [1.5, 1.35, 1.25, 1.2, 1.15, 1.1, 1.0, .5], 7, 1, 2)
    # head
    hy, hz = 19.4, -13.6
    o += [ball(0, hy, hz, [5.0, 4.3, 4.0], F, FE, .5, seg=14, rings=9), ball(0, hy - 1.5, hz - 3.3, [2.5, 1.7, 1.6], '#2A3560', '#4A60B4', .5, seg=10, rings=6),
          loft([[(-.62, hy - .75, hz - 4.75), (.62, hy - .75, hz - 4.75), (0, hy - 1.5, hz - 4.95)], [(-.4, hy - .7, hz - 4.2), (.4, hy - .7, hz - 4.2), (0, hy - 1.4, hz - 4.2)]], '#FF6E8E', '#FF6E8E', 1.6)]
    for s in (-1, 1):
        ear = lambda k, z, y0: [(s * (2.1 - k), y0, z), (s * (4.4 + k * .2), y0 - 1.1, z), (s * 4.2, y0 + 4.3 - 2.2 * k, z - .3)]
        o += [loft([ear(0, hz - .9, hy + 2.7), ear(0, hz + .7, hy + 2.7)], F, FE, .55), loft([ear(.35, hz - 1.1, hy + 2.95), ear(.35, hz - .85, hy + 2.95)], '#FF7A9C', '#FF5A86', .8)]
        o += poly([(s * 1.95, hy + 3.4, hz - 1.0), (s * 4.2, hy + 7.0, hz - 1.3), (s * 4.55, hy + 1.8, hz - 1.0)], .2, GOLD, GOLD, 2.2)
        # eyes that light the street
        o += [ball(s * 1.95, hy + .55, hz - 3.35, [1.35, 1.05, .6], '#FFE23A', '#FFD21E', 2.3, seg=12, rings=6, rot=[0, s * -14, s * 14]), ball(s * 1.9, hy + .5, hz - 3.95, [.24, .92, .16], '#0A0D18', seg=6, rings=4)]
        for k in (-1, 0, 1):
            o.append(beam((s * 1.7, hy - 1.5 + k * .3, hz - 4.3), (s * 7.4, hy - 1.2 + k * 1.35, hz - 4.0), .09, '#DDF3FF', '#DDF3FF', 1.8))
        o += poly([(0, hy - 1.5, hz - 4.95), (s * .5, hy - 2.15, hz - 4.85), (s * 1.6, hy - 2.05, hz - 4.6)], .14, '#FF9AB0', '#FF9AB0', 1.4)
        o.append(cyl(s * .85, hy - 3.15, hz - 4.65, .02, 1.0, WHITE, '#FFF6E0', 1.8, top=.22, seg=5))
    # a knitted collar with a bell
    k = 0
    for i in range(22):
        a = 2 * math.pi * i / 22
        o.append(box(math.cos(a) * 5.15, 15.1 + math.sin(a) * 3.0, -10.2 - .1 * (i % 2), 1.35, 1.1, 1.3, ['#FF4050', '#F4F8FF'][i % 2], ['#FF4050', '#CFE2FF'][i % 2], .95, rot=[0, 0, math.degrees(a)]))
    o += [ball(0, 11.7, -11.0, 1.15, GOLD, '#FFC23A', 1.5, seg=10, rings=6), box(0, 10.75, -11.05, 1.5, .16, .3, '#5A3A10'), ball(0, 10.75, -11.0, .3, '#5A3A10', seg=6, rings=4)]
    # head lights
    for i in range(30):
        a, b = i * 2.4, -.9 + 1.85 * i / 30
        c = math.sqrt(max(0, 1 - b * b))
        p = (math.cos(a) * c * 5.1, hy + b * 4.4, hz + math.sin(a) * c * 4.1)
        if p[2] < hz - 1.6 and abs(p[0]) < 3.6 and p[1] < hy + 2.2:
            continue
        pts.append(p)
    for i, p in enumerate(pts):
        if abs(p[0]) < 6.5 and p[1] < 9.4 or p[2] > 5 and p[1] < 20 and abs(p[0]) < 8 or hz < p[2] - 1.2 < hz + 4:
            continue
        c = [GOLD, '#FFE9B8', GOLD, '#9FEFFF'][i % 4]
        o.append(bulb(p[0], p[1], p[2], .2, c, 2.5))
    return o

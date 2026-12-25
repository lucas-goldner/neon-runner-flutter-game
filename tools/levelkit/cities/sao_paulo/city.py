"""São Paulo: up onto the Minhocão, past Copan, through the Vale do Anhangabaú
and under the Viaduto Santa Ifigênia to the Estação da Luz.

The route follows the real streets above metro line 3 (Santa Cecília,
República, Anhangabaú), so the parked and oncoming carriages are "metrô" cars.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import balls  # noqa: E402
import citylib  # noqa: E402

PINK, GREEN, MANGO, CYAN, VIOLET, CORAL = '#FF2E88', '#19E68C', '#FFB020', '#22D3EE', '#8A4DFF', '#FF5A36'
WARM, COOL = '#FFD9A0', '#CFE8FF'


# ------------------------------------------------------------ part helpers
def box(x, y, z, w, h, d, color, **k):
    return dict(shape='box', pos=[x, y, z], size=[w, h, d], color=color, **k)


def lit(color, glow=1.0):
    return dict(emissive=color, glow=round(glow, 2))


def tidy(v):
    if isinstance(v, float):
        return round(v, 2)
    if isinstance(v, (list, tuple)):
        return [tidy(q) for q in v]
    return {k: tidy(q) for k, q in v.items()} if isinstance(v, dict) else v


def beam(a, b, t, color, **k):
    return dict(shape='beam', **{'from': list(a), 'to': list(b)}, thick=t, color=color, **k)


def cyl(x, y, z, r, h, color, r2=None, seg=12, **k):
    return dict(shape='cylinder', pos=[x, y, z], rBottom=r, rTop=r if r2 is None else r2, height=h, seg=seg,
                color=color, **k)


def ball(x, y, z, r, color, seg=10, rings=6, **k):
    k['radii' if isinstance(r, (list, tuple)) else 'r'] = r
    return dict(shape='sphere', pos=[x, y, z], seg=seg, rings=rings, color=color, **k)


def facade(w, y0, y1, d, wall, nx, nz, floors, window=WARM, glow=0.55, x=0.0, z=0.0, pier=0.45, sill=0.42):
    """A lit block behind a grid of piers and spandrels: reads as windows."""
    h = y1 - y0
    fl = h / floors
    P = [box(x, (y0 + y1) / 2, z, w, h, d, '#2A2436', **lit(window, glow)),
         box(x, y0 + fl * sill / 2, z, w + .5, fl * sill, d + .5, wall, repeat=dict(n=floors, step=[0, fl, 0])),
         box(x, y1 + .3, z, w + .9, .8, d + .9, wall)]
    if nx:
        px = w / nx
        for s in (-1, 1):
            P.append(box(x - w / 2, (y0 + y1) / 2, z + s * d / 2, px * pier, h, .8, wall,
                         repeat=dict(n=nx + 1, step=[px, 0, 0])))
    if nz:
        pz = d / nz
        for s in (-1, 1):
            P.append(box(x + s * w / 2, (y0 + y1) / 2, z - d / 2, .8, h, pz * pier, wall,
                         repeat=dict(n=nz + 1, step=[0, 0, pz])))
    return P


# ------------------------------------------------- murals on real blank walls
class Mural:
    """Flat street art hung on an 'empena' (windowless side wall). x from the
    left edge's centre, y above street level; `at` layers avoid z-fighting."""

    def __init__(self, w, y0, y1, base):
        self.w, self.y0, self.y1 = w, y0, y1
        self.p = [box(0, (y0 + y1) / 2, .2, w, y1 - y0, .3, base, **lit(base, .55))]

    def rect(self, x, y, w, h, c, at=1, g=.6, **k):
        self.p.append(box(x, y, .2 + at * .24, w, h, .2, c, **lit(c, g), **k))
        return self

    def disc(self, x, y, rx, ry, c, at=1, g=.6, seg=16):
        rings = 4 if seg <= 8 or max(rx, ry) < 1.5 else 8 if max(rx, ry) > 5 else 6
        self.p.append(ball(x, y, .2 + at * .24, [rx, ry, .14], c, min(seg, 12), rings, **lit(c, g)))
        return self

    def bar(self, x0, y0, x1, y1, t, c, at=1, g=.6):
        z = .3 + at * .24 - t / 2
        self.p.append(beam((x0, y0, z), (x1, y1, z), t, c, **lit(c, g)))
        return self

    def tri(self, x, y, w, h, c, at=1, g=.6):
        self.p.append(dict(shape='gable', pos=[x, y, .2 + at * .24], size=[w, h, .2], color=c, **lit(c, g)))
        return self

    def leaf(self, x, y, a, L, c, at=1, g=.55, n=4, fat=.2):
        """Row of discs tapering along direction `a` (degrees): leaf, wing, tail."""
        dx, dy = math.cos(math.radians(a)), math.sin(math.radians(a))
        for i in range(n):
            u = (i + .5) / n
            r = L * fat * (1.15 - abs(u - .4) * 1.5)
            self.disc(x + dx * L * u, y + dy * L * u, max(r, L / n * .62 * abs(dx) + .2),
                      max(r, L / n * .62 * abs(dy) + .2), c, at, g, 8)
        return self

    def lamps(self):
        """Neon outline and floodlights on the roof edge."""
        w, a, b = self.w, self.y0, self.y1
        for s in (-1, 1):
            self.p.append(box(s * w / 2, (a + b) / 2, .5, .22, b - a, .3, WARM, **lit(WARM, 1.3)))
        self.p.append(box(0, b, .5, w, .3, .4, WARM, **lit(WARM, 1.3)))
        return self.p


def tucano(w, y0, y1):
    m = Mural(w, y0, y1, '#0E6E6A')
    h = y1 - y0
    c = y0 + h * .56
    m.disc(0, c + 1, w * .47, w * .47, '#FFB020', 1, .8).disc(0, c + 1, w * .38, w * .38, '#FF7A2E', 2, .8)
    for i, (x, a) in enumerate(((-w * .3, 70), (w * .3, 110), (0, 90), (-w * .4, 45), (w * .4, 135))):
        m.leaf(x, y0 + .5, a, h * .24, ('#19E68C', '#0FA968', '#7CE04A')[i % 3], 2 + i % 2)
    m.bar(-w * .48, c - 8, w * .48, c - 6.6, 1.0, '#5A3420', 3, .4)
    m.leaf(-1.5, c - 6, -100, 8, '#101018', 4, .1).disc(-1, c - 2.5, 3.6, 5.2, '#14141F', 5, .15)
    m.disc(.6, c + 2.6, 3.0, 3.2, '#14141F', 5, .15).disc(.9, c + .6, 2.2, 2.8, '#FFFBEA', 6, .9)
    m.disc(3.5, c + 3.4, 2.7, 1.35, '#FF8A00', 7, 1.0).disc(5.2, c + 2.8, 1.7, 1.1, '#FF5A1F', 7, 1.0)
    m.disc(6.1, c + 2.2, .8, .8, '#14141F', 8, .1)
    m.disc(.8, c + 3.6, 1.15, 1.15, '#22D3EE', 7, 1.1).disc(.8, c + 3.6, .55, .55, '#101018', 8, .1)
    return m.lamps()


def onca(w, y0, y1):
    """Jaguar face staring down the elevado."""
    m = Mural(w, y0, y1, '#4B1C7A')
    c, r = (y0 + y1) / 2 + 4, w * .43
    m.disc(0, y1 - 9, 6.5, 6.5, '#FFE08A', 1, .9).disc(2.4, y1 - 8, 5.6, 5.6, '#4B1C7A', 2, .55)
    for s in (-1, 1):
        m.disc(s * r * .74, c + r * .86, r * .34, r * .36, '#E8901E', 1).disc(s * r * .74, c + r * .84, r * .2, r * .22,
                                                                             '#5B1C3A', 2, .3)
    m.disc(0, c, r, r * 1.08, '#FFAE2B', 3, .75)
    m.disc(0, c - r * .52, r * .62, r * .5, '#FFF1D0', 4, .8)
    for s in (-1, 1):
        m.disc(s * r * .42, c + r * .2, r * .27, r * .17, '#14101C', 5, .05)
        m.disc(s * r * .42, c + r * .2, r * .21, r * .135, '#3DFFD0', 6, 1.5)
        m.disc(s * r * .42, c + r * .2, r * .055, r * .13, '#0A0A12', 7, 0)
        m.bar(s * r * .16, c + r * .1, s * r * .24, c - r * .3, .8, '#14101C', 5, .05)
        for i in range(3):
            m.bar(s * r * .3, c - r * (.42 + i * .1), s * r * 1.05, c - r * (.28 + i * .2), .35, '#FFFFFF', 7, .8)
        for a, q, z in ((62, .78, .11), (30, .86, .1), (4, .86, .11), (-22, .84, .1), (-48, .8, .09), (85, .62, .08)):
            x, y = s * r * q * math.cos(math.radians(a)), c + r * q * math.sin(math.radians(a))
            m.disc(x, y, r * z, r * z * .85, '#2A1420', 5, .05, 10).disc(x, y, r * z * .5, r * z * .4, '#E8761E', 6, .6, 8)
    m.disc(0, c - r * .24, r * .2, r * .12, '#FF5A7A', 6, .9).bar(0, c - r * .3, 0, c - r * .55, .5, '#14101C', 6, 0)
    m.bar(-r * .28, c - r * .66, 0, c - r * .54, .5, '#14101C', 6, 0).bar(r * .28, c - r * .66, 0, c - r * .54, .5,
                                                                        '#14101C', 6, 0)
    for i in range(9):
        x = -w * .46 + w * .92 * i / 8
        m.leaf(x * .74, y0 + 1, 90 + (i - 4) * -7, 16 + (i * 5) % 9, ('#19E68C', '#0B8F5C', '#8BE04A')[i % 3], 7 + i % 3, .6)
    return m.lamps()


def arara(w, y0, y1):
    """Scarlet macaw climbing the wall."""
    m = Mural(w, y0, y1, '#1557A8')
    h = y1 - y0
    c = y0 + h * .6
    for i in range(5):
        m.disc(0, y0 + h * .12 * i, w * .47, h * .1, ('#0B3E86', '#1F7AD0')[i % 2], 1, .5)
    m.leaf(.4, c - 4, -96, h * .42, '#E4183C', 3, .8, 6, .1).leaf(-1.2, c - 4, -103, h * .34, '#22B8FF', 4, .8, 5, .09)
    m.disc(0, c, w * .27, h * .15, '#F01E3E', 5, .8)
    m.leaf(w * .2, c + 4, -78, h * .3, '#FFC21E', 6, .9, 4, .17).leaf(w * .27, c + 1, -82, h * .3, '#1F8BFF', 7, .9, 4, .13)
    m.disc(-w * .02, c + h * .17, w * .23, w * .23, '#F01E3E', 6, .8)
    m.disc(-w * .12, c + h * .175, w * .12, w * .13, '#FFF6E6', 7, .9).disc(-w * .11, c + h * .19, .7, .7, '#101018', 8, 0)
    m.disc(-w * .26, c + h * .17, w * .12, w * .1, '#FFF6E6', 8, .8).disc(-w * .31, c + h * .145, w * .07, w * .11,
                                                                         '#181420', 9, .1)
    m.bar(-w * .48, c - h * .14, w * .48, c - h * .1, 1.0, '#6B3E22', 5, .4)
    for i in range(6):
        m.leaf(-w * .45 + w * .18 * i, y0 + .6, 100 - i * 6, h * .2, ('#19E68C', '#7CE04A', '#0B8F5C')[i % 3], 6 + i % 3)
        m.leaf(-w * .45 + w * .18 * i, y1 - .4, -100 + i * 6, h * .13, ('#0B8F5C', '#19E68C')[i % 2], 4 + i % 3)
    return m.lamps()


def beija_flor(w, y0, y1):
    """Hummingbird and hibiscus."""
    m = Mural(w, y0, y1, '#C2185B')
    h = y1 - y0
    for i in range(6):
        m.rect(0, y0 + h * (.08 + .165 * i), w * .98, h * .085, ('#D81B60', '#AD1457')[i % 2], 1, .5)

    def flor(x, y, r, c, at):
        for k in range(5):
            a = math.radians(90 + 72 * k)
            m.disc(x + math.cos(a) * r * .62, y + math.sin(a) * r * .62, r * .5, r * .5, c, at + k % 2, .85, 12)
        m.disc(x, y, r * .3, r * .3, '#FFE14A', at + 2, 1.2, 10)
    flor(w * .24, y0 + h * .27, w * .24, '#FF6FA5', 3)
    flor(-w * .27, y0 + h * .13, w * .19, '#FF9E2C', 3)
    flor(w * .2, y0 + h * .07, w * .15, '#FFF0F5', 3)
    for x, a in ((-.4, 60), (-.1, 80), (.4, 120), (.05, 105)):
        m.leaf(w * x, y0 + 1, a, h * .2, '#0FA968', 2)
    cx, cy = -w * .12, y0 + h * .66
    for k in range(5):  # wings: fans of feathers
        m.leaf(cx - 1, cy + 1.5, 104 + k * 13, w * (.5 - k * .05), ('#22D3EE', '#7DF0FF')[k % 2], 3 + k % 2, .9, 4, .15)
        m.leaf(cx + 1.2, cy + 1.5, 82 - k * 12, w * (.56 - k * .05), ('#22D3EE', '#7DF0FF')[k % 2], 3 + k % 2, .9, 4, .15)
    m.leaf(cx - 1.6, cy - 5, -118, w * .4, '#5B3FD0', 5, .8, 3, .2).leaf(cx - .2, cy - 5, -100, w * .4, '#5B3FD0', 5, .8, 3, .2)
    m.disc(cx, cy - 1.8, 2.9, 5.0, '#0E9F6E', 6, .8).disc(cx + .7, cy - 2.4, 1.6, 3.4, '#E8FFF2', 7, .8)
    m.disc(cx + 1.4, cy + 4.0, 2.9, 2.7, '#12C98A', 8, .9).disc(cx + 1.7, cy + 1.9, 2.1, 1.3, '#FFB020', 9, 1.2)
    m.bar(cx + 3.8, cy + 3.9, cx + 10.6, cy + .6, .5, '#181420', 9, .1).disc(cx + 2.4, cy + 4.5, .6, .6, '#0A0A12', 10, 0)
    return m.lamps()


def concreto(w, y0, y1, seed=3):
    """Concretist tiles: quarter circles, triangles and the city's sidewalk."""
    m = Mural(w, y0, y1, '#F2EBDD')
    rnd = random.Random(seed)
    n = 2
    t = w / n
    rows = int((y1 - y0) / t)
    C = ['#FF2E88', '#19A5FF', '#FFB020', '#12121C', '#19E68C', '#8A4DFF', '#FF5A36']
    for j in range(rows):
        for i in range(n):
            x, y = -w / 2 + t * (i + .5), y0 + t * (j + .5)
            a, b = rnd.sample(C, 2)
            k = (i + j * 2) % 4
            m.rect(x, y, t * .96, t * .96, a, 1, .65)
            if k == 0:
                m.disc(x, y, t * .42, t * .42, b, 2, .8, 14).disc(x, y, t * .2, t * .2, a, 3, .65, 10)
            elif k == 1:
                m.tri(x, y - t * .48, t * .96, t * .96, b, 2, .8)
            elif k == 2:
                m.rect(x, y, t * .96, t * .3, b, 2, .8).rect(x, y, t * .3, t * .96, b, 2, .8)
            else:
                m.rect(x - t * .24, y + t * .24, t * .48, t * .48, b, 2, .8).rect(x + t * .24, y - t * .24, t * .48,
                                                                                t * .48, b, 2, .8)
    return m.lamps()


def olho(w, y0, y1):
    """A giant eye that watches the curve onto the Consolação."""
    m = Mural(w, y0, y1, '#0B7F86')
    h = y1 - y0
    c = y0 + h * .58
    for k in range(9):
        a = math.radians(30 + 15 * k)
        m.bar(math.cos(a) * w * .36, c + math.sin(a) * w * .3, math.cos(a) * w * .47, c + math.sin(a) * w * .62, .7,
              ('#FF2E88', '#FFB020')[k % 2], 2, 1.0)
    m.disc(0, c, w * .46, w * .31, '#12121C', 3, .05).disc(0, c, w * .42, w * .265, '#FFFFFF', 4, .85)
    for r, col, g in ((.25, '#8A4DFF', .9), (.205, '#FF2E88', 1.0), (.16, '#FFB020', 1.0), (.11, '#0A0A12', 0)):
        m.disc(0, c, w * r, w * r, col, 5 + round((.25 - r) * 22), g)
    m.disc(w * .06, c + w * .07, w * .045, w * .045, '#FFFFFF', 9, 1.6)
    for k in range(7):  # tears turn into the city's drizzle, the 'garoa'
        x = w * (-.36 + .12 * k)
        top = c - w * (.36 + .1 * (k % 3))
        for j in range(2):
            m.bar(x, top - j * 6.5, x, max(y0 + 1, top - j * 6.5 - 4.6), .42, ('#7DF0FF', '#FFFFFF')[(k + j) % 2], 2, 1.0)
    return m.lamps()


def jardim(w, y0, y1, seed=1):
    """Vertical garden: the real Minhocão has these on its empenas."""
    rnd = random.Random(seed)
    h = y1 - y0
    P = [box(0, (y0 + y1) / 2, .3, w, h, .5, '#0E3B26', **lit('#0C5A36', .35))]
    C = ['#1F9A55', '#2FBF6B', '#0F7A4A', '#7CC83E', '#14653C', '#B5E04A']
    ny = int(h / 2.5)
    for j in range(ny):
        for i in range(4):
            c = rnd.choice(C)
            P.append(ball(-w / 2 + w * (i + (.72 if j % 2 else .28)) / 4 + rnd.uniform(-.5, .5), y0 + h * (j + .5) / ny + rnd.uniform(-.7, .7),
                          .6, [w * rnd.uniform(.11, .16), rnd.uniform(1.2, 2.0), rnd.uniform(.5, 1.2)], c, 7, 4,
                          **lit(c, .35)))
    for j in range(ny // 2):  # flowers
        c = rnd.choice([PINK, MANGO, '#FFFFFF', CORAL])
        P.append(ball(rnd.uniform(-w * .42, w * .42), rnd.uniform(y0 + 1, y1 - 1), 1.7, .55, c, 6, 4, **lit(c, 1.1)))
    for s in (-1, 1):
        P.append(box(s * w / 2, (y0 + y1) / 2, .7, .25, h, .4, GREEN, **lit(GREEN, 1.6)))
    return P


# (art, s, lat, lon, yaw, width, y0, y1) -- walls measured from the OSM footprints
EMPENAS = [
    ('Tucano', tucano, -23.537177, -46.649955, -145, 14.4, 4, 37),
    ('Beija-flor', beija_flor, -23.541830, -46.647464, 179, 19, 6, 53),
    ('Onça-pintada', onca, -23.542333, -46.648107, 179, 25, 8, 74),
    ('Jardim vertical', jardim, -23.543038, -46.648005, 179, 13, 7, 53),
    ('Olho', olho, -23.540548, -46.648129, -153, 13.4, 5, 40),
    ('Concreto', concreto, -23.543886, -46.647557, 178, 9.6, 6, 44),
    ('Concreto II', lambda w, a, b: concreto(w, a, b, 11), -23.544448, -46.648019, 179, 8, 11, 57),
    ('Arara', arara, -23.545484, -46.647606, 178, 14.6, 6, 52),
    ('Jardim vertical II', lambda w, a, b: jardim(w, a, b, 5), -23.545476, -46.648149, 180, 27, 8, 69),
    ('Olho II', olho, -23.546850, -46.646605, -99, 14.6, 5, 45),
]


# --------------------------------------------------------------- landmarks
def portal_vao_livre():
    """Tribute to the museum on the avenida Paulista: a glass hall hung from
    two red frames, legs astride the elevado. y=0 is the street."""
    red = dict(color='#E0162B', **lit('#FF1F35', .55))
    L, b, t, d = 19.0, 15.6, 25.4, 7.5   # half span, hall floor, hall roof, half depth
    P = []
    for z in (-d, d):
        for x in (-L, L):
            P.append(dict(shape='box', pos=[x, 14.6, z], size=[2.2, 29.2, 2.6], **red))
        P.append(dict(shape='box', pos=[0, 28.4, z], size=[2 * L + 2.2, 2.5, 2.6], **red))
    P += [box(0, b - .5, 0, 34.6, 1.1, 18, '#C9C4BA', **lit('#FFE9C8', .25)),
          box(0, t + .4, 0, 34.6, .9, 18, '#C9C4BA', **lit('#FFE9C8', .15)),
          box(0, (b + t) / 2, 0, 33.4, t - b, 16.2, '#1A2430', **lit('#FFC98A', .18)),
          box(0, (b + t) / 2, 0, 34.2, .5, 17.4, '#C9C4BA')]
    rnd = random.Random(9)
    for z in (-8.18, 8.18):  # the lit gallery, bay by bay, with a bright ceiling line on both floors
        for k in range(14):
            for y, g in ((b + 2.6, .34), (b + 7.3, .5)):
                P.append(box(-15.6 + 2.4 * k, y, z, 2.3, 4.1, .1, '#20303E',
                             **lit(rnd.choice(['#FFDCA6', '#FFE9C8', '#FFD08C']), g * rnd.uniform(.7, 1.25))))
        P += [box(0, y, z * 1.01, 33.2, .32, .12, '#FFFFFF', **lit('#FFF1D8', 1.5)) for y in (b + 4.4, t - .35)]
    P += [box(s * 16.75, y, 0, .1, 4.1, 15.6, '#20303E', **lit('#FFDCA6', .4)) for s in (-1, 1) for y in (b + 2.6, b + 7.3)]
    for z in (-8.3, 8.3):   # mullions and, behind the glass, paintings
        P.append(box(-16.8, (b + t) / 2, z, .28, t - b, .3, '#23262E', repeat=dict(n=15, step=[2.4, 0, 0])))
        for i, c in enumerate((PINK, CYAN, MANGO, GREEN, VIOLET, CORAL, '#FFFFFF')):
            x = -14.4 + i * 4.8
            y = b + (2.6 if i % 2 else 7.4)
            P.append(box(x, y, z * 1.005, 1.9, 2.6, .3, c, **lit(c, 1.3)))
    for x in (-15, -9, 9, 15, 0):   # soffit light lines over the lanes
        P.append(box(x, b - 1.15, 0, .35, .2, 17, '#FFFFFF', **lit(PINK if x else MANGO, 1.9)))
    for z in (-9.0, 9.0):
        P.append(box(0, b - .5, z, 34.8, .35, .3, '#FFFFFF', **lit('#FF1F35', 2.0)))
    return P


def copan():
    """The S-shaped slab, from the OSM footprint: 32 floors of brise-soleil."""
    north = [(-59.8, 32.8), (-54, 16.5), (-47.9, 1.6), (-42.3, -5.4), (-33.8, -11.5), (-17.9, -15.5), (-4, -14.0),
             (8.7, -11.9), (18.3, -13.3), (27.1, -18.6), (37, -28.5), (46.5, -39.1)]
    south = [(-42.9, 39.1), (-38, 25), (-33.4, 12.9), (-30.5, 8.6), (-26, 4.6), (-16, 2.9), (-3, 4.6),
             (9, 6.3), (22, 4.8), (33.7, -0.6), (45, -11.2), (58.6, -25.5)]

    def dense(p, k=2):
        out = []
        for i in range(len(p) - 1):
            a, b, c, d = p[max(0, i - 1)], p[i], p[i + 1], p[min(len(p) - 1, i + 2)]
            for j in range(k):
                t = j / k
                out.append(tuple(.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t +
                                       (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (0, 1)))
        return out + [p[-1]]
    N, S = dense(north), dense(south)

    def band(i, k):
        """Quad i of the slab, pushed outwards by k metres on both long sides."""
        q = []
        for a, b, s in ((N[i], S[i], 1), (N[i + 1], S[i + 1], 1), (S[i + 1], N[i + 1], 1), (S[i], N[i], 1)):
            m = math.dist(a, b)
            q.append([round(a[0] + (a[0] - b[0]) / m * k, 2), round(a[1] + (a[1] - b[1]) / m * k, 2)])
        return q
    rnd = random.Random(4)
    P = []
    for i in range(len(N) - 1):
        P.append(dict(shape='prism', points=band(i, -1.6), y0=0, y1=8, color='#3A2B2A', **lit('#FFB455', .75)))
        P.append(dict(shape='prism', points=band(i, -.7), y0=8, y1=110, color='#2A2836', **lit('#FFC890', .06)))
        for f in range(32):     # some flats are still up
            if rnd.random() < .42:
                c, g = rnd.choice([(WARM, .75), (WARM, .4), ('#FFB870', .6), ('#FFB870', .3), (COOL, .4), ('#FF9AC8', .2)])
                P.append(dict(shape='prism', points=band(i, -.4), y0=9.2 + f * 3.2, y1=11.3 + f * 3.2, color='#2A2836', **lit(c, g)))
        P.append(dict(shape='prism', points=band(i, .9), y0=8, y1=9.3, color='#D6CFBF', **lit('#FFE2BC', .1),
                      repeat=dict(n=32, step=[0, 3.2, 0])))
        P.append(dict(shape='prism', points=band(i, 1.1), y0=110.6, y1=115.2, color='#D8D0C0', **lit('#FFE2BC', .14)))
        P.append(dict(shape='prism', points=band(i, 1.4), y0=113.6, y1=114.6, color=PINK, **lit(PINK, 1.8)))
        P.append(dict(shape='prism', points=band(i, 1.35), y0=7.2, y1=8, color=PINK, **lit(PINK, 1.5)))
    P += [box(-8, 117, -5, 12, 5, 9, '#B9B2A4', yaw=-8), box(24, 116.6, -8, 9, 4.4, 8, '#B9B2A4', yaw=30),
          box(-46, 116.6, 16, 8, 4.4, 8, '#B9B2A4', yaw=70)]
    return P


def italia():
    """Lens-shaped tower wrapped in vertical fins, terrace alight on top."""
    def lens(k=1.0):
        return [[round(12.2 * k * math.copysign(abs(math.cos(t)) ** .85, math.cos(t)), 2),
                 round(27 * k * math.sin(t), 2)] for t in (2 * math.pi * i / 24 for i in range(24))]
    rnd = random.Random(2)
    P = facade(32, 5.4, 14, 46, '#B7AFA2', 10, 14, 2, '#FFC46B', .8, x=5)
    P += [box(5, 2.6, 0, 30, 5.2, 44, '#3B3342', **lit('#FFB04A', 1.1)), box(5, 5.2, 0, 33.6, .7, 47.6, MANGO, **lit(MANGO, 1.8))]
    y = 15.0
    for i in range(20):
        c, g = rnd.choice([(WARM, .6), (WARM, .35), (COOL, .4), ('#FFC27A', .5)])
        P.append(dict(shape='prism', points=lens(), y0=y, y1=y + 7.1, color='#262636', **lit(c, g)))
        y += 7.1
    P.append(dict(shape='prism', points=lens(1.035), y0=18.0, y1=19.0, color='#8E8A92',
                  repeat=dict(n=39, step=[0, 3.55, 0])))
    P.append(dict(shape='box', pos=[0, 85.5, .25], size=[.45, 139, .8], color='#C9C4C8', **lit('#E9E2FF', .2),
                  around=dict(n=48, r=12.7, rz=27.5)))
    P += [dict(shape='prism', points=lens(1.05), y0=155.4, y1=157.4, color='#C9C4C8', **lit('#FFFFFF', .3)),
          dict(shape='prism', points=lens(.86), y0=157.4, y1=163.6, color='#4A3420', **lit('#FFB84A', 1.7)),
          dict(shape='prism', points=lens(1.0), y0=163.6, y1=165.2, color='#C9C4C8', **lit('#FFFFFF', .3)),
          dict(shape='prism', points=lens(1.09), y0=156.0, y1=156.7, color=GREEN, **lit(GREEN, 2.2)),
          box(0, 167.4, 0, 9, 4.4, 14, '#8E8A92'), cyl(0, 169.6, 0, .35, 15, '#D0D0D8', seg=6),
          ball(0, 185, 0, .9, '#FF2030', 8, 5, **lit('#FF2030', 2.6))]
    return P


def consolacao():
    """Igreja da Consolação: one tall front tower. Local +z = the front (north)."""
    wall, trim = '#C98A5E', '#F0DFC0'
    up = lit('#FF9E5A', .2)
    P = [box(0, 9, -26, 20, 18, 40, wall, **up), dict(shape='gable', pos=[0, 18, -26], size=[21, 8, 41], color='#5C3A34'),
         box(0, 6, -26, 30, 12, 34, wall, **up),
         ball(0, 22, -38, [8, 11, 8], '#4E8F86', 14, 6, half=True, **lit('#3FD0B0', .3)),
         cyl(0, 14, -38, 8.4, 9, wall, seg=14, **up), cyl(0, 32, -38, 1.2, 4, trim, r2=.8, seg=8, **lit(WARM, 1.2)),
         box(0, 17, 0, 11, 34, 11, wall, **up)]
    for s in (-1, 1):
        P += [box(s * 9.4, 7.5, -4.5, 7.4, 15, 4, wall, **up),
              dict(shape='gable', pos=[s * 9.4, 15, -4.5], size=[8, 4.4, 4.4], color=trim, **lit(WARM, .5)),
              ball(s * 9.4, 9.5, -2.4, [1.7, 1.7, .25], '#FFC46B', 12, 6, **lit(MANGO, 1.5)),
              box(s * 9.4, 3, -2.4, 2.4, 5, .4, '#FFC46B', **lit(MANGO, 1.1))]
        for q in (-1, 1):
            P += [box(s * 5.6, 18, q * 5.6, 1.6, 36, 1.6, trim, **lit(WARM, .35)),
                  cyl(s * 5.6, 36, q * 5.6, 1.1, 5, trim, r2=0, seg=6, **lit(WARM, .6))]
    P += [dict(shape='arch', pos=[0, 0, 5.8], size=[8, 11, 1.4], opening=[4.4, 8.4], color=trim, **lit(WARM, .6)),
          box(0, 4, 5.6, 4.2, 7.6, .4, '#FFC46B', **lit(MANGO, 1.4)),
          ball(0, 16.5, 5.6, [2.7, 2.7, .3], '#FFC46B', 14, 6, **lit(MANGO, 1.7)),
          dict(shape='torus', pos=[0, 16.5, 5.8], r=3.0, tube=.35, axis='z', seg=18, sides=4, color=trim, **lit(WARM, .8))]
    for s in (-1, 1):    # aisles and nave: buttresses, lit windows, cornices
        P += [box(s * 15.3, 6.6, -10 - k * 6.4, 1.3, 13.2, 1.3, trim, **lit(WARM, .16)) for k in range(6)]
        P += [box(s * 15.1, 6.4, -13.2 - k * 6.4, .4, 5.4, 2.2, '#FFC46B', **lit(MANGO, 1.1)) for k in range(5)]
        P += [ball(s * 10.1, 14.8, -13.2 - k * 6.4, [.3, 1.2, 1.2], '#FFC46B', 10, 6, **lit(MANGO, 1.1)) for k in range(5)]
        P += [box(s * 15.1, 12.2, -26, .8, .7, 34.6, trim, **lit(WARM, .25)), box(s * 10.1, 18, -26, .9, .7, 41, trim, **lit(WARM, .25))]
    for a in range(4):   # belfry openings on the four faces, clock below
        c, s = round(math.cos(a * math.pi / 2)), round(math.sin(a * math.pi / 2))
        P += [box(s * 5.6 + c * q, 28, c * 5.6 + s * q, 1.5 if c else .4, 7, 1.5 if s else .4, '#FFC46B', **lit(MANGO, 1.5))
              for q in (-2.2, 0, 2.2)]
        P.append(ball(s * 5.7, 21.6, c * 5.7, [1.5 if c else .25, 1.5, 1.5 if s else .25], '#FFFFFF', 12, 6,
                      **lit('#FFFFFF', 1.4)))
        P.append(dict(shape='gable', pos=[s * 5.0, 34, c * 5.0], size=[7, 5, 1.6], yaw=a * 90, color=trim, **lit(WARM, .5)))
    P += [box(0, 34.3, 0, 12.4, .8, 12.4, trim, **lit(WARM, .5)),
          dict(shape='cylinder', pos=[0, 34, 0], rBottom=6.2, rTop=.25, height=24, seg=8, color='#3E7F78', **lit('#3FD0B0', .4)),
          box(0, 60, 0, .4, 4.4, .4, WARM, **lit(WARM, 2.0)), box(0, 60.6, 0, 2.2, .4, .4, WARM, **lit(WARM, 2.0))]
    return P


def theatro():
    """Theatro Municipal. Local +z = the main front on the praça Ramos."""
    st, st2, cop = '#D9B98A', '#F2DFB8', '#3F8F7C'
    up = lit('#FFA64A', .2)
    glass = lit('#FF9A2E', 1.15)
    P = [box(0, 1, 1, 52, 2, 76, st2, **lit(WARM, .15)),
         box(0, 10, -4, 44, 18, 62, st, **up), box(0, 19.5, -4, 46, 1.4, 64, st2, **lit(WARM, .3)),
         box(0, 23, -24, 30, 13, 30, st, **up), dict(shape='gable', pos=[0, 29.5, -24], size=[31, 6, 31], color=cop),
         box(0, 30, -24, 31.5, .5, 31.5, st2, **lit(WARM, .4))]
    # front: rusticated ground floor with arches, giant order, loggia windows
    for x in (-8.4, 0, 8.4):
        P += [dict(shape='arch', pos=[x, 2, 33.4], size=[8.4, 7.6, 3], opening=[5, 6.2], color=st2, **lit('#FFB65A', .3)),
              box(x, 5, 32, 5, 6, .4, '#FFB040', **glass),
              dict(shape='arch', pos=[x, 10.4, 32.6], size=[8.4, 9.6, 1.2], opening=[4.6, 7.8], color=st, **up),
              box(x, 14, 32, 4.6, 7.4, .4, '#FFB040', **glass)]
    P += [cyl(x, 10.4, 34.2, .62, 8.6, st2, r2=.52, seg=10, **lit(WARM, .38))
          for x in (-12.8, -11, -5.1, -3.3, 3.3, 5.1, 11, 12.8)]
    P += [box(0, 9.9, 33.8, 27, 1.0, 3.8, st2, **lit(WARM, .3)), box(0, 19.8, 33.6, 27.6, 1.8, 3.8, st2, **lit(WARM, .35)),
          box(0, 22.2, 33, 20, 3, 2.4, st, **up)]
    for s in (-1, 1):    # corner pavilions with broken pediments and groups of figures
        P += [box(s * 18.2, 10.6, 30, 10.4, 19.2, 10, st, **up), box(s * 18.2, 20.6, 30, 11.6, 1.4, 11.2, st2, **lit(WARM, .35)),
              dict(shape='gable', pos=[s * 18.2, 21.2, 30], size=[11.4, 4.4, 11], color=st2, **lit(WARM, .28)),
              box(s * 18.2, 14, 35.2, 3.6, 7, .4, '#FFB040', **glass), box(s * 18.2, 5.4, 35.2, 3.4, 5.4, .4, '#FFB040', **glass),
              cyl(s * 14.7, 10, 35.4, .55, 8.8, st2, seg=8, **lit(WARM, .38)), cyl(s * 21.7, 10, 35.4, .55, 8.8, st2, seg=8,
                                                                               **lit(WARM, .38)),
              box(s * 18.2, 27.2, 30, 2.2, 3.6, 2.2, '#4E7F70', **lit('#3FD0B0', .4)),
              ball(s * 18.2, 30, 30, 1.5, '#4E7F70', 8, 5, **lit('#3FD0B0', .4))]
        for z in range(-28, 22, 8):   # long sides
            P += [box(s * 22.1, 13.6, z, .4, 7.4, 3.2, '#FFB040', **glass), box(s * 22.1, 5.4, z, .4, 5, 3, '#FFB040', **glass),
                  cyl(s * 22.6, 9.6, z + 4, .5, 9, st2, seg=8, **lit(WARM, .3))]
    # rusticated ground floor, window bars
    P += [box(s * 18.2, y, 35.05, 10.6, .22, .3, '#7A5A38') for s in (-1, 1) for y in (3.4, 5.6, 7.8, 9.6)]
    for x in (-8.4, 0, 8.4):
        P += [box(x, 13.9, 32.4, .22, 7.2, .3, '#6B4422'), box(x, 14.6, 32.4, 4.4, .22, .3, '#6B4422')]
    for s in (-1, 1):
        P += [box(s * 18.2, 14, 35.5, .22, 7, .3, '#6B4422'), box(s * 18.2, 15, 35.5, 3.5, .22, .3, '#6B4422'),
              box(s * 18.2, 5.4, 35.5, .22, 5.4, .3, '#6B4422')]
        P += [box(s * 22.4, 13.6, z, .3, 7.2, .22, '#6B4422') for z in range(-28, 22, 8)]
        P += [box(s * 22.4, 14.4, z, .3, .22, 3.2, '#6B4422') for z in range(-28, 22, 8)]
    # the big square copper cupola over the auditorium
    P += [box(0, 22.6, 12, 26, 6, 26, st, **up), box(0, 26, 12, 27.4, 1, 27.4, st2, **lit(WARM, .4)),
          dict(shape='box', pos=[0, 30.2, 12], size=[25, 7.4, 25], top=.72, color=cop, **lit('#2FD0A0', .35)),
          dict(shape='box', pos=[0, 36.2, 12], size=[18, 4.6, 18], top=.42, color=cop, **lit('#2FD0A0', .35)),
          cyl(0, 38.4, 12, 2.4, 3.6, st2, seg=10, **lit('#FFD890', 1.4)),
          ball(0, 42, 12, [2.8, 2.6, 2.8], cop, 12, 5, half=True, **lit('#2FD0A0', .5)),
          beam((0, 44, 12), (0, 48.5, 12), .3, st2, **lit(WARM, 1.6))]
    for a in range(4):
        c, s = round(math.cos(a * math.pi / 2)), round(math.sin(a * math.pi / 2))
        P.append(ball(s * 11.6, 30.4, 12 + c * 11.6, [2.4 if c else .5, 2.4, 2.4 if s else .5], '#FFD890', 12, 6, **glass))
    return P


def viaduto_cha():
    """Long art-deco concrete viaduct. Local z runs along it, x across."""
    con, L, D = '#C8C2B6', 92, 13.2
    up = lit('#A27BFF', .13)
    P = [box(0, D - .9, 0, 23, 1.8, 2 * L, con, **up), box(0, D + .1, 0, 22, .3, 2 * L, '#3A3F4C')]
    piers = [-L + 6, -34, 34, L - 6]
    for z in piers:
        P += [dict(shape='arch', pos=[0, 0, z], size=[22, D - 1.8, 6], opening=[13, 9.6], seg=10, color=con, **up),
              dict(shape='torus', pos=[0, 3.1, z - 3.1], r=6.9, tube=.22, axis='z', seg=28, sides=4, color=VIOLET,
                   **lit(VIOLET, 2.0)),
              box(-8.9, 1, z, 5.6, 2, 8, con, **up), box(8.9, 1, z, 5.6, 2, 8, con, **up)]
        for s in (-1, 1):
            P += [box(s * 11.4, D + 1.4, z, 2, 5.6, 3.2, con, **up), box(s * 11.4, D + 4.6, z, 1.3, 1, 2.4, WARM, **lit(WARM, 2))]
    for a, b in zip(piers, piers[1:]):   # flattened arches, lit from below
        a, b = a + 3, b - 3
        for x in (-9.2, -3, 3, 9.2):
            pts = [(x, D - 2.2 - 8.4 * (2 * i / 10 - 1) ** 4, a + (b - a) * i / 10) for i in range(11)]
            for p, q in zip(pts, pts[1:]):
                P.append(beam(p, q, 1.3, con, **lit(VIOLET, .75 if abs(x) > 5 else .3)))
    for s in (-1, 1):
        P += [box(s * 11.1, D + 1.6, 0, .25, .3, 2 * L, con, **lit(WARM, .8)),
              box(s * 11.1, D + .75, -L + 1, .3, 1.6, .3, con, repeat=dict(n=46, step=[0, 0, 4])),
              box(s * 11.7, D - .4, 0, .3, .4, 2 * L, VIOLET, **lit(VIOLET, 2.2)),
              cyl(s * 10.3, D, -L + 12, .16, 6.2, '#4A4E5A', seg=6, repeat=dict(n=11, step=[0, 0, 16])),
              ball(s * 10.3, D + 6.6, -L + 12, .62, '#FFF1D0', 8, 5, **lit('#FFE6B0', 2.4), repeat=dict(n=11, step=[0, 0, 16]))]
    return P


def santa_ifigenia():
    """Art-nouveau iron viaduct: three arches of 62 m. Local x runs along it."""
    iron, D, R = '#C98F2A', 15.0, 31.0
    gold = lit('#FF9A1A', .6)
    P = [box(0, D, 0, 236, .9, 9.4, '#5B4632', **lit('#FF9A1A', .15)),
         box(0, D - .8, 4.4, 236, .8, .5, iron, **gold), box(0, D - .8, -4.4, 236, .8, .5, iron, **gold)]
    for c in (-62, 0, 62):
        for z in (-4, 0, 4):
            pt = [(c + R * math.sin(math.radians(a)), 1.2 + 12 * (math.cos(math.radians(a)) - .0) ** 1.35 if abs(a) < 90 else 1.2, z)
                  for a in range(-90, 91, 12)]
            for p, q in zip(pt, pt[1:]):
                P.append(beam(p, q, .95 if z else .6, iron, **lit('#FFA01E', 1.0 if z else .3)))
            if z:
                for p, q in zip(pt, pt[1:]):      # inner chord of the trussed rib
                    if min(p[1], q[1]) > 1.5:
                        P.append(beam((p[0], p[1] - 1.5, z), (q[0], q[1] - 1.5, z), .35, iron, **gold))
                        P.append(beam((p[0], p[1] - 1.5, z), q, .25, iron, **gold))
                for k in range(-12, 13):          # spandrel posts
                    x = k * 2.5
                    y = 1.2 + 12 * max(0.0, 1 - (x / R) ** 2) ** .675
                    if D - .8 - y > .8:
                        P.append(beam((c + x, y, z), (c + x, D - .8, z), .26, iron, **gold))
    for x in (-93, -31, 31, 93):
        P += [box(x, 1.6, 0, 6.4, 3.2, 12, '#B8A58C', **lit('#FF9A1A', .2))]
        for z in (-5.2, 5.2):                     # pylons with globes
            P += [box(x, 9.6, z, 2.2, 15, 1.5, '#B8A58C', **lit('#FF9A1A', .25)), box(x, 17.6, z, 2.8, 1.2, 2.1, iron, **gold),
                  cyl(x, 18.2, z, .2, 4.2, iron, seg=6), ball(x, 23, z, .8, '#FFF1D0', 8, 5, **lit('#FFE6B0', 2.6)),
                  ball(x - 1.3, 21.8, z, .55, '#FFF1D0', 8, 5, **lit('#FFE6B0', 2.4)),
                  ball(x + 1.3, 21.8, z, .55, '#FFF1D0', 8, 5, **lit('#FFE6B0', 2.4))]
    for s in (-1, 1):                             # abutments
        P.append(box(s * 107, 7, 0, 22, 14, 9.4, '#B8A58C', **lit('#FF9A1A', .2)))
    for z in (-4.7, 4.7):                         # railing with whiplash rings
        P += [box(0, D + 1.7, z, 236, .22, .22, iron, **gold),
              box(-117, D + .9, z, .16, 1.7, .16, iron, repeat=dict(n=79, step=[3, 0, 0])),
              dict(shape='torus', pos=[-115.5, D + 1.05, z], r=.62, tube=.1, axis='z', seg=10, sides=3, color=iron,
                   **gold, repeat=dict(n=39, step=[6, 0, 0])),
              box(0, D + .1, z * 1.03, 236, .3, .2, MANGO, **lit(MANGO, 2.0))]
    return P


# floor jets of the renovated valley: pairs 9.6 m left and right of the track
# as it runs under the first arch, in the viaduct's own frame
JATOS = [(-26.9, 68.9), (-10.3, 59.3), (-31.4, 61.2), (-14.9, 51.5), (-36.0, 53.6), (-19.6, 43.6), (-40.7, 46.2),
         (-24.5, 35.9), (-45.4, 39.0), (-29.7, 28.1), (-50.5, 31.8), (-35.0, 20.5), (-55.7, 24.8), (-40.5, 13.1),
         (-61.0, 18.3), (-46.5, 5.6), (-66.6, 12.4), (-53.3, -1.5), (-72.6, 7.3), (-61.0, -8.0), (-79.3, 2.9),
         (-69.3, -13.5), (-86.7, -1.1), (-77.7, -18.1), (-86.2, -22.3), (-94.3, -26.1)]


def jatos():
    P = []
    for i, (x, z) in enumerate(JATOS):
        c = (CYAN, '#BFF4FF', VIOLET, '#BFF4FF')[i // 2 % 4]
        h = 3.4 + i // 2 % 3 * .8
        P += [cyl(x + dx, 0, z + dz, .2, h * k, c, r2=.03, seg=6, alpha=.55, **lit(c, .9))
              for dx, dz, k in ((0, 0, 1), (.55, .2, .66), (-.35, .5, .55), (-.2, -.5, .74))]
        P += [cyl(x, 0, z, .95, .06, '#0E2A3A', seg=10, **lit(c, .8))]
    return P


def martinelli():
    """The pink palazzo-skyscraper: three wings, slate mansards, a villa on top."""
    pink = '#D98C84'
    P = [box(0, 5, 0, 70, 10, 34, '#B8736C', **lit('#FFB07A', .35)), box(0, 10.4, 0, 71.4, 1.2, 35.4, '#F0CDBE', **lit(PINK, .5))]
    P += facade(66, 11, 84, 14, pink, 16, 4, 20, '#FFCB8A', .7)
    for x in (-24, 0, 24):
        P += facade(15, 11, 84, 33, pink, 4, 8, 20, '#FFCB8A', .7, x=x)
        P += [box(x, 85, 0, 17, 1.4, 35, '#F0CDBE', **lit('#FFB07A', .8)),
              dict(shape='box', pos=[x, 90, 0], size=[15.6, 9, 33.4], top=.78, color='#4A4658', **lit('#7A5CFF', .3)),
              box(x, 85.9, 0, 17.3, .5, 35.3, PINK, **lit(PINK, 1.9)),
              box(x, 89, 16.2, 2.2, 3.4, 1.6, '#FFCB8A', **lit('#FFCB8A', 1.3)), box(x - 4.4, 89, 16, 2, 3.2, 1.6, '#FFCB8A', **lit('#FFCB8A', 1.3)),
              box(x + 4.4, 89, 16, 2, 3.2, 1.6, '#FFCB8A', **lit('#FFCB8A', 1.3))]
    P += [box(0, 97, -2, 20, 9, 14, pink, **lit('#FFB07A', .5)), dict(shape='box', pos=[0, 104.4, -2], size=[21, 6, 15], top=.5, color='#4A4658'),
          box(0, 97, 5.2, 14, 4, .4, '#FFCB8A', **lit('#FFCB8A', 1.5)), cyl(0, 107, -2, .25, 9, '#D0D0D8', seg=6),
          box(0, 11.4, 0, 71.8, .5, 35.8, PINK, **lit(PINK, 1.8))]
    return P


def altino():
    """Stepped white tower with lit crown, the old 'Banespão'."""
    w = '#D9DEE6'
    wh = '#F4F7FF'
    P = facade(40, 0, 34, 40, w, 9, 9, 9, WARM, .6)
    P += facade(25, 34, 106, 25, w, 7, 7, 22, WARM, .6)
    for a in ((1, 0), (-1, 0), (0, 1), (0, -1)):         # projecting bays with vertical light
        x, z = a[0] * 13, a[1] * 13
        P.append(box(x, 64, z, 9 if a[1] else 5, 60, 9 if a[0] else 5, w, **lit(wh, .35)))
        for q in (-3.2, 0, 3.2):
            P.append(box(x * 1.2 + (q if a[1] else 0), 64, z * 1.2 + (q if a[0] else 0), 1 if a[1] else .4, 60,
                         1 if a[0] else .4, wh, **lit(COOL, 1.3)))
        P.append(box(x, 95.6, z, 9.8 if a[1] else 5.8, 3, 9.8 if a[0] else 5.8, wh, **lit(wh, .9)))
    P += facade(19, 106, 126, 19, w, 5, 5, 6, COOL, .9)
    P += facade(13, 126, 141, 13, w, 3, 3, 4, COOL, 1.1)
    for y, k in ((34.6, 41.4), (106.8, 26.4), (126.8, 20.2), (141.8, 14.2)):
        P.append(box(0, y, 0, k, 1.3, k, GREEN, **lit(GREEN, 2.3)))
        P.append(box(0, y + .7, 0, k - .6, .3, k - .6, w))
    P += [cyl(0, 141.6, 0, 5, 8, w, seg=12, **lit('#FFFFFF', 1.0)), cyl(0, 149.6, 0, 5.8, 1, wh, seg=12, **lit(GREEN, 1.8)),
          cyl(0, 150.6, 0, 3.8, 5.4, w, r2=3.2, seg=12, **lit('#FFFFFF', 1.7)), cyl(0, 156, 0, 3, 4, wh, r2=.5, seg=10, **lit(wh, 1.0)),
          cyl(0, 160, 0, .3, 16, '#D0D0D8', seg=6), ball(0, 176.4, 0, .9, '#FF2030', 8, 5, **lit('#FF2030', 2.6)),
          box(3.0, 172, 0, 6, 3.6, .15, '#FFFFFF', **lit('#FFFFFF', 1.0)), box(3.0, 172, 0, 6.1, .5, .2, '#14141F'),
          box(1.2, 173, 0, 2.2, 1.6, .25, '#E0162B', **lit('#FF2030', 1.2))]
    return P


def estacao_luz():
    """Finale: brick station, iron-and-glass shed and the clock tower.
    Local +z = the front on the rua Mauá, facing the podium."""
    br, st, roof = '#B4552F', '#F2DDB4', '#3C4658'
    up = lit('#FF6A2C', .32)
    cream = lit('#FFCB86', .55)
    win = lit('#FFB648', 1.3)
    P = []
    # long wings with arched windows
    for s in (-1, 1):
        P += [box(s * 41, 6.6, 0, 46, 13.2, 14, br, **up), box(s * 41, 13.6, 0, 47, 1.0, 15, st, **cream),
              box(s * 41, 7.1, 0, 46.6, .6, 14.6, st, **cream), box(s * 41, .8, 0, 46.8, 1.6, 14.8, st, **lit('#FFD79A', .4)),
              dict(shape='box', pos=[s * 41, 16.4, 0], size=[46, 4.6, 14], top=.86, color=roof)]
        for i in range(8):
            x = s * (22.4 + i * 5.3)
            P += [dict(shape='arch', pos=[x, 1.6, 7.2], size=[4.2, 5.4, .7], opening=[2.4, 4.5], seg=6, color=st, **cream),
                  box(x, 3.7, 7.0, 2.4, 4.2, .3, '#FFC25A', **win), box(x, 10.2, 7.1, 2.0, 4.2, .4, '#FFC25A', **win),
                  box(x, 12.6, 7.2, 3.0, .5, .6, st, **cream)]
        P += [box(s * 41, 17, 7, 3.4, 3.6, 1.6, st, **cream), box(s * 53, 17, 6.4, 2.6, 2.8, 1.6, st, **cream),
              box(s * 29, 17, 6.4, 2.6, 2.8, 1.6, st, **cream)]
        # end pavilions with turrets
        P += [box(s * 70, 9, 0, 13, 18, 17, br, **up), box(s * 70, 18.4, 0, 14, 1.2, 18, st, **cream),
              dict(shape='box', pos=[s * 70, 22.6, 0], size=[12.6, 7.4, 16.4], top=.35, color=roof, **lit(CYAN, .12)),
              dict(shape='arch', pos=[s * 70, 2, 8.7], size=[8, 12, .9], opening=[5, 10], color=st, **cream),
              box(s * 70, 7, 8.4, 5, 9.6, .3, '#FFC25A', **win)]
    # central block: great arched window between twin turrets
    P += [box(0, 10, 0, 36, 20, 18, br, **up), box(0, 20.4, 0, 37.4, 1.2, 19.4, st, **cream),
          dict(shape='arch', pos=[4, 0, 9.4], size=[17, 19, 1.4], opening=[11.6, 16.4], seg=12, color=st, **cream),
          box(4, 5.2, 9.0, 11.6, 10.4, .3, '#FFC25A', **win), ball(4, 10.6, 9.0, [5.8, 5.8, .3], '#FFC25A', 18, 8, **win),
          box(4, 8.2, 9.5, 11.8, .6, .5, br), box(0.2, 8.2, 9.5, .45, 16, .5, br, repeat=dict(n=3, step=[3.8, 0, 0])),
          dict(shape='gable', pos=[4, 20.8, 6], size=[19, 7.4, 8], color=st, **cream),
          ball(4, 23.6, 10.2, [1.7, 1.7, .3], '#FFFFFF', 12, 6, **lit('#FFFFFF', 1.8))]
    for x in (-7.2, 15.2):
        P += [cyl(x, 0, 8.4, 2.3, 24, br, seg=10, **up), cyl(x, 24, 8.4, 2.8, 1, st, seg=10, **cream),
              cyl(x, 25, 8.4, 2.6, 6.4, roof, r2=.1, seg=10, **lit(CYAN, .3)), box(x, 14, 10.7, 1.2, 5, .3, '#FFC25A', **win)]
    # clock tower
    tx = -13.5
    P += [box(tx, 22, 2, 9.6, 44, 9.6, br, **up)]
    for y in (13, 21, 29, 36.4):
        P.append(box(tx, y, 2, 10.6, 1.1, 10.6, st, **cream))
    for sx in (-1, 1):
        for sz in (-1, 1):
            P += [box(tx + sx * 4.6, 22, 2 + sz * 4.6, 1.5, 44, 1.5, st, **lit('#FFD79A', .6)),
                  cyl(tx + sx * 5, 47.6, 2 + sz * 5, .9, 5.2, st, r2=0, seg=6, **cream)]
    P += [box(tx, 46, 2, 12, 3.2, 12, st, **cream), box(tx, 47.9, 2, 13, .7, 13, MANGO, **lit(MANGO, 2.0))]
    for a in range(4):
        c, s = round(math.cos(a * math.pi / 2)), round(math.sin(a * math.pi / 2))
        fx, fz = tx + s * 5.0, 2 + c * 5.0

        def f(u, y, w, h, t, col, k=.0, **kw):
            return box(fx + c * u + s * k, y, fz + s * u + c * k, w if c else t, h, w if s else t, col, **kw)
        P += [ball(fx + s * .3, 40.9, fz + c * .3, [3.5 if c else .3, 3.5, 3.5 if s else .3], '#FFFFFF', 20, 8, **lit('#FFF6DC', 2.2)),
              dict(shape='torus', pos=[fx + s * .5, 40.9, fz + c * .5], r=3.6, tube=.35, axis='z' if c else 'x', seg=24, sides=4,
                   color='#3A2418', **lit(MANGO, .8)),
              f(0, 42.1, .4, 2.7, .3, '#14101C', .75), f(.8, 40.9, 1.9, .4, .3, '#14101C', .75)]
        P += [f(q, 32.6, 1.3, 4.6, .4, '#FFC25A', **win) for q in (-2, 0, 2)]
        P += [f(0, y, 1.5, 4.2, .4, '#FFC25A', **win) for y in (17, 25)]
    P += [dict(shape='box', pos=[tx, 51.6, 2], size=[9.4, 7.4, 9.4], top=.62, color=roof, **lit(CYAN, .3)),
          box(tx, 56.6, 2, 4.8, 2.8, 4.8, st, **lit('#FFE9B0', 1.6)),
          dict(shape='cylinder', pos=[tx, 58, 2], rBottom=3.3, rTop=.1, height=6.4, seg=8, color=roof, **lit(CYAN, .5)),
          beam((tx, 64, 2), (tx, 68, 2), .25, WARM, **lit(WARM, 2.2))]
    # glazed iron shed behind the front: ribs of light
    for i in range(12):
        a, b = math.radians(180 - i * 15), math.radians(165 - i * 15)
        p = (0, 7 + 17 * math.sin(a), -30 + 20 * math.cos(a))
        q = (0, 7 + 17 * math.sin(b), -30 + 20 * math.cos(b))
        P.append(beam((-60, p[1], p[2]), (-60, q[1], q[2]), .7, '#6C7A94', **lit(CYAN, 1.1), repeat=dict(n=11, step=[12, 0, 0])))
        P.append(box(0, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2, 122, .3, 2.6, '#24405C', **lit(CYAN, .28)))
    P += [box(0, .15, 13, 150, .3, 10, '#4A4650'), box(0, .5, 17.6, 150, .4, .4, GREEN, **lit(GREEN, 2.0))]
    # square: street lamps and palms in front
    for s in (-1, 1):
        for x in (26, 44, 62):
            P += [cyl(s * x, 0, 16, .16, 6.6, '#3E4552', seg=6), ball(s * x, 7, 16, .6, '#FFF1D0', 8, 5, **lit('#FFE6B0', 2.4))]
        P += palm(s * 21, 15, 13, 1) + palm(s * 35, 17, 15, 2) + palm(s * 54, 16, 14, 3)
    return P


def palm(x, z, h, seed=0, glow=.4):
    """Imperial palm lit from below: ringed trunk, green neck, arching fronds."""
    P = [cyl(x, 0, z, .52, h * .8, '#B8AFA0', r2=.34, seg=7, **lit('#FFC890', .16)),
         cyl(x, h * .8, z, .42, h * .13, '#4F9A4A', r2=.2, seg=7, **lit(GREEN, .3))]
    for k in range(11):
        a = 2 * math.pi * k / 11 + seed
        c, s = math.cos(a), math.sin(a)
        r, y = h * .36, h * .92
        lift = .1 if k % 2 else .2
        pt = [(x + c * r * u, y + h * (lift * math.sin(u * 2.2) * 1.2 - .2 * u ** 3), z + s * r * u) for u in (0, .38, .72, 1)]
        for p, q, t in zip(pt, pt[1:], (.3, .5, .26)):
            P.append(beam(p, q, t, '#2FAE5A', **lit(GREEN, glow * .8 if k % 2 else glow * .4)))
    return P


def palmeiras():
    """Two rows along the valley; local z = running direction."""
    P = []
    for i in range(7):
        for s in (-1, 1):
            P += palm(s * (14.5 + (i % 2) * 2), -72 + i * 24 + (6 if s > 0 else 0), 13 + (i * 3) % 4, i + s)
    return P


def bandeirinhas():
    """Festa-junina bunting across the calçadão, 24 m apart for 168 m."""
    C = [PINK, MANGO, GREEN, CYAN, '#FFFFFF', VIOLET, CORAL]
    P = []
    step = dict(n=4, step=[0, 0, 48])
    for g, z0 in ((0, -84), (3, -60)):
        n = 16
        pt = [(-9.2 + 18.4 * i / n, 8.4 + 1.5 * (2 * i / n - 1) ** 2, z0) for i in range(n + 1)]
        for p, q in zip(pt[::2], pt[2::2]):
            P.append(beam(p, q, .1, '#FFF1D0', **lit('#FFE6B0', 1.2), repeat=step))
        for i, p in enumerate(pt):
            c = C[(i + g) % len(C)]
            P += [box(p[0], p[1] - .42, z0, .72, .5, .06, c, **lit(c, 1.0), repeat=step)]
            P += [box(p[0] + s * .24, p[1] - .82, z0, .24, .36, .06, c, **lit(c, 1.0), repeat=step) for s in (-1, 1)]
    return P


# ------------------------------------------------- vehicles and metro carriage
def wheels(w, r, zs, t=.3):
    return [ball(s * (w / 2 - t / 2), r, z, [t * .62, r, r], '#15161C', 10, 6) for s in (-1, 1) for z in zs]


def lights(w, y, zf, zb, sz=.34):
    return [box(s * (w / 2 - .3), y, z, sz, .2, .12, c, **lit(c, 2.4)) for s in (-1, 1)
            for z, c in ((zf, '#FFF6D8'), (zb, '#FF2233'))]


def onibus():
    w, L = 2.5, 9.9
    P = [box(0, 1.72, 0, w, 2.5, L, '#EDEFF2', **lit('#FFFFFF', .12)), box(0, .95, 0, w + .04, .8, L + .02, '#1565D8', **lit('#1E88FF', .45)),
         box(0, 1.42, 0, w + .05, .14, L + .03, GREEN, **lit(GREEN, 1.2)), box(0, 2.25, 0, w + .05, .95, L - .7, '#1A2A3A', **lit('#BFE6FF', .55)),
         box(0, 2.2, L / 2, w - .3, 1.2, .08, '#16222E', **lit('#BFE6FF', .3)), box(0, 2.2, -L / 2, w - .5, .9, .08, '#16222E', **lit('#BFE6FF', .3)),
         box(0, 2.98, L / 2 + .02, w - .5, .3, .1, '#241400', **lit('#FF9A1F', 2.2)), box(0, 2.98, -L / 2 - .02, 1.1, .3, .1, '#241400', **lit('#FF9A1F', 1.8)),
         box(0, 3.1, -.6, 1.7, .3, 3.4, '#C9CED6')]
    P += [box(s * (w / 2 + .03), 1.75, z, .06, 2.0, .16, '#EDEFF2') for s in (-1, 1) for z in (-3.4, -1.7, 0, 1.7, 3.4)]
    return P + wheels(w, .5, (-3.1, 3.2)) + lights(w, .75, L / 2 + .03, -L / 2 - .03, .4)


def taxi():
    w, L = 1.86, 4.5
    return [box(0, .66, 0, w, .62, L, '#F4F5F7', **lit('#FFFFFF', .18)), dict(shape='box', pos=[0, 1.24, -.15], size=[1.66, .6, 2.6], top=.78,
            color='#16222E', **lit('#9FD0E8', .22)), box(0, 1.55, -.15, 1.24, .06, 1.7, '#F4F5F7'),
            box(0, .72, 0, w + .02, .12, 3.2, GREEN, **lit(GREEN, 1.1)), box(0, .72, -L / 2, .9, .12, .06, GREEN, **lit(GREEN, 1.1)), box(0, 1.7, -.1, .8, .24, .26, '#FFFFFF', **lit(GREEN, 2.4)),
            box(0, .62, L / 2, 1.0, .18, .06, '#30343C')] + wheels(w, .33, (-1.4, 1.4), .22) + \
        lights(w, .74, L / 2 + .02, -L / 2 - .02)


def perua():
    """Rounded two-tone van, the kind that sells pastel at the feira."""
    w, L = 1.8, 4.4
    P = [box(0, .8, 0, w, .9, L, '#19B7A6', **lit('#19E6C8', .3)), dict(shape='box', pos=[0, 1.58, 0], size=[w - .02, .78, L - .1], top=.9,
         color='#FBF3E0', **lit('#FFF1D0', .3)), box(0, 1.24, 0, w + .04, .07, L + .04, '#FFFFFF', **lit('#FFFFFF', .9)),
         ball(0, 1.95, 0, [.78, .16, 2.0], '#FBF3E0', 12, 4, **lit('#FFF1D0', .3)), box(0, 1.6, L / 2 - .08, 1.4, .46, .08, '#16222E', **lit('#9FD0E8', .4)),
         box(0, 1.6, -L / 2 + .08, 1.3, .44, .08, '#16222E', **lit('#FFD9A0', .5)),
         box(0, .82, L / 2, .7, .16, .08, '#0E4F48'), box(0, .45, L / 2, 1.7, .14, .12, '#E8ECEF')]
    P += [box(s * (w / 2 - .02), 1.6, z, .1, .42, .72, '#16222E', **lit('#FFD9A0', .7)) for s in (-1, 1) for z in (-1.35, -.45, .45, 1.35)]
    P += [ball(s * .62, .82, L / 2, [.18, .18, .08], '#FFF6D8', 10, 4, **lit('#FFF6D8', 2.4)) for s in (-1, 1)]
    return P + wheels(w, .33, (-1.3, 1.35), .22) + [box(s * .72, .85, -L / 2, .16, .34, .1, '#FF2233', **lit('#FF2233', 2.4)) for s in (-1, 1)]


def motoboy():
    """The real king of the corredor: courier bike with a delivery box."""
    red = '#E0162B'
    return [ball(0, .32, z, [.09, .32, .32], '#15161C', 12, 6) for z in (-.68, .7)] + [
        box(0, .62, 0, .26, .34, 1.0, red, **lit('#FF2A3C', .35)), box(0, .84, -.3, .28, .12, .8, '#1A1B22'),
        beam((0, .4, .72), (0, 1.05, .45), .09, '#B8BEC8'), beam((-.36, 1.06, .42), (.36, 1.06, .42), .06, '#23262E'),
        box(0, .92, .62, .22, .2, .12, '#FFF6D8', **lit('#FFF6D8', 2.6)), box(0, .74, -.76, .22, .1, .08, '#FF2233', **lit('#FF2233', 2.6)),
        beam((0, .9, -.22), (0, 1.42, -.02), .4, '#22304A'), beam((-.2, 1.36, 0), (-.34, 1.08, .4), .11, '#22304A'),
        beam((.2, 1.36, 0), (.34, 1.08, .4), .11, '#22304A'), beam((-.16, .92, -.1), (-.2, .45, .16), .15, '#1A1B22'),
        beam((.16, .92, -.1), (.2, .45, .16), .15, '#1A1B22'), ball(0, 1.64, .06, .17, MANGO, 10, 6, **lit(MANGO, .8)),
        box(0, 1.64, .2, .2, .1, .06, '#101018'), box(0, 1.28, -.56, .52, .54, .5, red, **lit('#FF2A3C', .7)),
        box(0, 1.28, -.82, .4, .14, .03, '#FFFFFF', **lit('#FFFFFF', 1.4)), box(0, 1.56, -.56, .54, .05, .52, '#FFFFFF', **lit('#FFFFFF', 1.0))]


def metro():
    """Stainless metro car with the red-line stripe; flat roof at 3.2 m."""
    w, L, H = 2.8, 14.0, 3.2
    P = [box(0, 1.78, 0, w, 2.4, L - .1, '#D3D9E2', metal=.3, rough=.45), box(0, H - .11, 0, w - .16, .22, L, '#8B94A2'),
         box(0, .42, 0, w - .5, .5, L - .6, '#22252E'), box(0, 1.24, 0, w + .04, .3, L - .06, '#E0162B', **lit('#FF1F35', 1.1)),
         box(0, 2.1, 0, w + .03, .86, L - 1.4, '#14202C', **lit('#DDEBFF', .5)),
         box(0, 2.92, 0, w + .02, .1, L - .3, WARM, **lit(WARM, .9))]
    P += [box(s * (w / 2 + .02), 1.72, z, .08, 2.0, 1.36, '#E4E8EE', metal=.3, rough=.45) for s in (-1, 1) for z in (-4.6, 0, 4.6)]
    P += [box(s * (w / 2 + .04), 2.08, z + q, .08, .8, .42, '#14202C', **lit('#DDEBFF', .62)) for s in (-1, 1) for z in (-4.6, 0, 4.6) for q in (-.32, .32)]
    # window posts, handrail light and late-night passengers
    P += [box(s * (w / 2 + .03), 2.1, z, .06, .9, .12, '#E4E8EE') for s in (-1, 1) for z in (-6.1, -3.05, -1.55, 1.55, 3.05, 6.1)]
    P += [box(s * (w / 2 + .025), 2.47, 0, .05, .06, L - 1.5, '#FFFFFF', **lit('#FFFFFF', 1.3)) for s in (-1, 1)]
    for s in (-1, 1):
        for z, c in ((-5.7, '#1E2A44'), (-2.7, '#3A2036'), (-1.9, '#20343A'), (1.15, '#2C2440'), (2.35, '#1E2A44'), (5.65, '#3A2A24')):
            P += [box(s * (w / 2 + .012), 1.84, z, .04, .34, .46, c), box(s * (w / 2 + .012), 2.12, z, .04, .24, .22, c)]
    for z, f in ((L / 2, 1), (-L / 2, -1)):
        P += [box(0, 2.12, z - f * .02, 2.3, 1.0, .1, '#0E1620', **lit('#BFE6FF', .35)), box(0, 1.0, z - f * .02, 2.6, .6, .1, '#E0162B', **lit('#FF1F35', .9 if f > 0 else .25)),
              box(0, 2.82, z - f * .02, 1.4, .26, .12, '#241400', **lit('#FF9A1F', 2.2))]
        c = '#FFF6D8' if f > 0 else '#FF2233'
        P += [box(s * 1.0, 1.02, z, .42, .24, .12, c, **lit(c, 2.6)) for s in (-1, 1)]
    P += [cyl(s * 1.02, 0, z, .36, .3, '#15161C', seg=8) for s in (-1, 1) for z in (-5.2, -3.6, 3.6, 5.2)]
    return P


# -------------------------------------------------------------------- the city
LANDMARKS = [
    dict(id='vao_livre', name='Portal Vão Livre', along=300, parts=portal_vao_livre()),
    dict(id='consolacao', name='Igreja da Consolação', at=(-23.54748, -46.64668), yaw=172, parts=consolacao()),
    dict(id='copan', name='Edifício Copan', at=(-23.546597, -46.644467), yaw=0, parts=copan()),
    dict(id='italia', name='Edifício Itália', at=(-23.545527, -46.643588), yaw=-10.5, parts=italia()),
    dict(id='bandeirinhas', name='Bandeirinhas', along=2100, label=False, keep_buildings=True, parts=bandeirinhas()),
    dict(id='theatro', name='Theatro Municipal', at=(-23.54527, -46.638644), yaw=-36, parts=theatro()),
    dict(id='viaduto_cha', name='Viaduto do Chá', at=(-23.54676, -46.63767), yaw=51, parts=viaduto_cha()),
    dict(id='martinelli', name='Edifício Martinelli', at=(-23.545526, -46.635222), yaw=-28, parts=martinelli()),
    dict(id='altino', name='Edifício Altino Arantes', at=(-23.545771, -46.634128), yaw=-43, parts=altino()),
    dict(id='palmeiras', name='Palmeiras do Vale', along=2640, label=False, keep_buildings=True, parts=palmeiras()),
    dict(id='ifigenia', name='Viaduto Santa Ifigênia', at=(-23.542845, -46.63537), yaw=-47, keep_buildings=True,
         parts=santa_ifigenia() + jatos()),
    dict(id='luz', name='Estação da Luz', at=(-23.53526, -46.63538), yaw=-15.6, parts=estacao_luz()),
]
LANDMARKS += [dict(id=f'mural_{i + 1}', name=f'Mural {n}', at=(la, lo), yaw=yaw, label=False, keep_buildings=True,
                   parts=art(w, a, b)) for i, (n, art, la, lo, yaw, w, a, b) in enumerate(EMPENAS)]
_first = ['copan', 'ifigenia', 'theatro', 'italia', 'luz']   # the five shown on the city card
LANDMARKS.sort(key=lambda q: _first.index(q['id']) if q['id'] in _first else 9)
for _lm in LANDMARKS:
    _lm['parts'] = tidy(_lm['parts'])

CITY = dict(
    roller=balls.ROLLER['sao_paulo'], swinger=balls.SWINGER['sao_paulo'],
    id='sao_paulo', seed=1094, name='São Paulo', country='Brasil',
    subtitle='Minhocão → Anhangabaú → Luz',
    blurb='Mural canyons, a runaway metrô and one last sprint for the station clock.',
    origin=(-23.53670, -46.65034),
    bbox=(-23.5550, -46.6620, -23.5285, -46.6275),
    accent=GREEN, palette=[PINK, GREEN, MANGO, CYAN, VIOLET, CORAL],
    legs=[
        dict(name='Minhocão', local='Avenida São João',
             via=[(-23.53670, -46.65034), (-23.53717, -46.64950), (-23.53731, -46.64930)], mode='line',
             mix=['slide', 'yard', 'rail']),
        dict(name='Santa Cecília', local='Minhocão', height=7, mode='line',
             via=[(-23.53731, -46.64930), (-23.53749, -46.64914), (-23.53769, -46.64902), (-23.54040, -46.64781),
                  (-23.54062, -46.64772), (-23.54084, -46.64766), (-23.54107, -46.64766), (-23.54246, -46.64776)]),
        dict(name='Vila Buarque', local='Rua Amaral Gurgel', height=10, mode='line',
             via=[(-23.54246, -46.64776), (-23.54600, -46.64786), (-23.54640, -46.64775), (-23.54682, -46.64748),
                  (-23.54705, -46.64712), (-23.54712, -46.64665), (-23.54706, -46.64617), (-23.54685, -46.64572)],
             mix=['slide', 'trains', 'combo', 'gauntlet']),
        dict(name='Avenida Ipiranga', mode='line', height=0,
             via=[(-23.54685, -46.64572), (-23.54628, -46.64503), (-23.54549, -46.64412), (-23.54500, -46.64354),
                  (-23.54364, -46.64188)], mix=['slide', 'traffic', 'gauntlet']),
        dict(name='Barão de Itapetininga',
             via=[(-23.54364, -46.64188), (-23.5456, -46.63943)],
             mode='path', prefer=['Rua Barão de Itapetininga'], height=0, mix=['slide', 'yard']),
        dict(name='Vale do Anhangabaú', mode='line', height=0,
             via=[(-23.5456, -46.63943), (-23.54580, -46.63905), (-23.54585, -46.63840), (-23.54560, -46.63762),
                  (-23.54490, -46.63690), (-23.54420, -46.63645), (-23.54340, -46.63605), (-23.54290, -46.63588),
                  (-23.54244, -46.63578), (-23.54190, -46.63597)], mix=['yard', 'rail', 'gauntlet']),
        dict(name='Avenida Cásper Líbero', mode='line', height=8,
             via=[(-23.54190, -46.63597), (-23.54150, -46.63611), (-23.54100, -46.63642), (-23.54040, -46.63645),
                  (-23.53998, -46.63636), (-23.53795, -46.63594), (-23.53714, -46.63577)],
             mix=['gauntlet', 'slide', 'yard']),
        dict(name='Estação da Luz', mode='line', height=14,
             via=[(-23.53714, -46.63577), (-23.53603, -46.63553)]),
    ],
    finale=dict(name='Estação da Luz', short='Luz', callout='A LUZ ACENDEU!', hud_title='SAMPA IGNITED',
                colors=[MANGO, PINK, GREEN, CYAN, VIOLET, CORAL]),
    landmarks=LANDMARKS,
    vehicles=[
        dict(type='Onibus', size=[2.5, 3.25, 9.9], weight=3, parts=onibus()),
        dict(type='Taxi', size=[1.9, 1.8, 4.5], weight=3, parts=taxi()),
        dict(type='Motoboy', size=[.8, 1.8, 2.1], weight=3, parts=motoboy()),
        dict(type='Perua', size=[1.8, 2.1, 4.4], weight=2, parts=perua()),
    ],
    carriage=dict(type='Metro', length=14, height=3.2, parts=metro()),
    signs=['MINHOCÃO', 'PASTEL', 'SAMPA', 'CAFÉ COADO', 'REPÚBLICA', 'PÃO DE QUEIJO', 'ANHANGABAÚ', 'CALDO DE CANA',
           'PADOCA 24H', 'AÇAÍ', 'GAROA', 'STA. CECÍLIA', 'FEIJOADA', 'BORA!', 'É NÓIS', 'SAMBA'],
    road_signs=[
        dict(s=60, title='MINHOCÃO', sub=['↑ Santa Cecília', '→ Centro']),
        dict(s=1640, title='AV. IPIRANGA', sub=['↑ República', '→ Av. São Luís']),
        dict(s=1860, title='REPÚBLICA', sub=['→ Theatro Municipal', '↑ Av. São João']),
        dict(s=2440, title='ANHANGABAÚ', sub=['↑ Santa Ifigênia', '← Paissandu']),
        dict(s=2740, title='CENTRO', sub=['↑ Estação da Luz', '→ São Bento']),
    ],
    # a hall that lies right across the valley route, and the one slab that
    # hides both the Martinelli and the Altino Arantes from the praça Ramos
    skip_buildings=[421319140, 425691779],
    theme=dict(deck='concrete', facade=dict(tower='#A9B2C2', mid='#C9A988', low='#C27A62'), window='#FFD59A',
               tree='#2FBF6B', sign_spacing=11),
)

if __name__ == '__main__':
    citylib.run(CITY, __file__)

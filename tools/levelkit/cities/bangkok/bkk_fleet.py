"""Bangkok: street fleet, the wooden tram, and the moving hazards.
Origin on the ground (vehicles, hurdle) or in the centre (balls), front = +z."""
import math

from bkk_kit import *  # noqa: F401,F403

CHROME, GLASS = '#C8D2DE', '#10151F'


def wheel(x, z, r=.33, w=.2):
    return [cyl(x + w / 2, r, z, r, w, '#14141A', seg=10, rot=[0, 0, 90]), cyl(x + (w / 2 + .02), r, z, r * .55, w + .04, CHROME, '#E8F0FF', .55, seg=8, rot=[0, 0, 90])]


def wheels(w, zs, r=.33):
    return [p for z in zs for e in (-1, 1) for p in wheel(e * (w / 2 - .1), z, r)]


def lamps(w, y, zf, zr):
    o = []
    for e in (-1, 1):
        o += [box(e * (w / 2 - .26), y, zf, .36, .2, .1, '#FFF6E0', '#FFF2D0', 3), box(e * (w / 2 - .22), y, zr, .34, .2, .1, '#FF2A2A', '#FF2A2A', 2.6)]
    return o


def tuktuk(body='#1F5FE0', glow=PINK, trim=GOLD):
    """Three-wheeler: chrome cage, padded roof, far too many lights."""
    k = (mix(body, '#FFFFFF', .1), .5)
    o = [box(0, .32, -.45, 1.5, .5, 1.9, body, *k), box(0, .32, .75, 1.1, .75, .75, body, *k, top=.82), box(0, .8, -1.28, 1.5, .55, .3, body, *k), box(0, .82, -.75, 1.3, .3, .75, '#8A1230', PINK, .45), box(0, 1.05, -1.08, 1.3, .5, .16, '#8A1230', PINK, .45)]
    o += [box(0, 1.92, -.2, 1.62, .14, 2.6, mix(body, '#101018', .3), *k), box(0, 1.86, -.2, 1.66, .06, 2.64, glow, glow, 2.2), box(0, 2.06, -.2, 1.2, .06, 2.0, trim, trim, 1.3)]
    for e in (-1, 1):
        o += [beam((e * .74, .8, -1.38), (e * .74, 1.9, -1.38), .07, CHROME, '#E8F0FF', .8), beam((e * .7, .8, .45), (e * .7, 1.9, .9), .07, CHROME, '#E8F0FF', .8), beam((e * .76, 1.15, -1.38), (e * .76, 1.15, .1), .06, CHROME, '#E8F0FF', .8),
              box(e * .76, .4, -.45, .05, .1, 1.9, glow, glow, 2.4), box(e * .76, .62, -.45, .05, .06, 1.9, trim, trim, 1.8), *wheel(e * .62, -.95, .28)]
        o += [box(e * .5, .66, -1.46, .3, .16, .06, '#FF2A2A', '#FF2A2A', 2.8), box(e * .5, .95, -1.46, .26, .1, .06, '#FFB01E', '#FFB01E', 2.4)]
        o.append(rep(ball(e * .8, 1.78, -1.4, .065, '#FFFFFF', JADE if e > 0 else '#FFE08A', 2.8, seg=5, rings=3), 6, 0, 0, .48))
    o += [box(0, 1.2, .98, 1.2, .62, .05, GLASS, '#7AA8FF', .35, rot=[-14, 0, 0]), box(0, 1.62, .96, 1.3, .16, .1, '#1A0A10', trim, 1.9), cyl(0, .86, 1.14, .17, .14, '#FFF6E0', '#FFF2D0', 3, seg=8, rot=[90, 0, 0]), box(0, .55, 1.14, .7, .08, .06, CHROME, '#E8F0FF', 1.0),
          *wheel(0, 1.12, .27, .16), box(0, .5, 1.16, .4, .22, .34, body, *k), box(0, .34, -1.46, .9, .12, .06, '#FFF6D8', WARM, 1.0)]
    # driver, seen as a shape
    return o + [box(0, .95, .12, .5, .62, .3, '#2A3A5A', '#5A78C8', .3), ball(0, 1.72, .14, .17, '#C98A5A', WARM, .3, seg=7, rings=5), box(0, .8, -.05, .6, .2, .5, '#1A1A22')]


def sedan(col, e, roof=None, re=None):
    """Meter taxi: rounded saloon with a lit roof sign."""
    R, RE = roof or col, re or e
    o = [box(0, .3, 0, 1.84, .58, 4.5, col, e, .5, top=.97), box(0, .88, 1.5, 1.74, .16, 1.45, col, e, .55, top=.93), box(0, .88, -1.75, 1.74, .18, .95, col, e, .55, top=.93), box(0, .88, -.2, 1.7, .56, 2.5, GLASS, '#7AA8FF', .22, top=.78),
         box(0, 1.42, -.2, 1.36, .08, 1.95, R, RE, .6), box(0, .56, 0, 1.88, .1, 4.4, RE, RE, 1.3), box(0, 1.5, -.1, .8, .24, .26, '#FFF6D8', '#FFE08A', 2.8), box(0, 1.5, -.1, .9, .07, .3, GLASS)]
    for q in (-1, 1):
        o += [box(q * .9, .9, .28, .06, .5, .09, col, e, .5), box(q * .9, .9, -.6, .06, .5, .09, col, e, .5), box(q * 1.0, .92, .8, .18, .14, .12, col, e, .6)]
    o += [box(0, .4, 2.26, 1.2, .16, .06, GLASS), box(0, .52, -2.27, .6, .16, .04, '#FFF6D8', WARM, 1.0), box(0, .74, -2.27, 1.3, .06, .05, '#FF2A2A', '#FF2A2A', 2.2)]
    return o + lamps(1.84, .62, 2.25, -2.25) + wheels(1.84, (1.42, -1.42), .32)


def food_cart():
    """Motorbike with a kitchen side by side, parasol and lamps."""
    o = [*wheel(-.55, .85, .3, .12), *wheel(-.55, -.75, .3, .12), box(-.55, .45, 0, .26, .4, 1.1, '#C8281E', RED, .55), box(-.55, .85, -.25, .3, .12, .8, '#1A1A22'), beam((-.55, .5, .85), (-.55, 1.15, .5), .1, CHROME, WARM, .8), beam((-.9, 1.15, .5), (-.2, 1.15, .5), .07, CHROME, WARM, .8),
         ball(-.55, .95, .78, .14, '#FFF6E0', '#FFF2D0', 3, seg=6, rings=4)]
    o += [box(-.55, .95, -.2, .42, .6, .3, '#1F8A6A', JADE, .4), ball(-.55, 1.72, -.18, .19, '#FFB01E', GOLD, .9, seg=7, rings=5)]
    o += [box(.45, .35, 0, 1.25, .6, 1.9, '#D8E0E8', WARM, .4), box(.45, .5, 0, 1.29, .1, 1.94, '#18B890', JADE, 1.8), box(.45, .95, 0, 1.3, .06, 2.0, '#E8EEF4', WARM, .8), box(.45, 1.01, .35, 1.1, .6, 1.0, '#FFE2A8', '#FFC870', 1.5), box(.45, 1.61, .35, 1.2, .06, 1.1, CHROME, WARM, .7),
          cyl(.45, 1.01, -.6, .3, .3, '#5A5A64', FLAME, .6, seg=8), *wheel(1.0, 0, .3, .12)]
    o += [rep(ball(.05, 1.18, .88, .12, c, c, 1.0, seg=5, rings=3), 3, .4) for c in ('#FF8A1E',)] + [beam((.45, 1.0, -.2), (.45, 2.55, -.2), .07, CHROME, WARM, .8)]
    for i in range(4):
        c = (PINK, CREAM)[i % 2]
        o.append(lathe(.45, 2.1 + .14 * i, -.2, [[1.35 - .33 * i, 0], [1.02 - .33 * i if i < 3 else .04, .14]], c, c, .95, seg=10))
    return o + [rep(ball(-.55, 2.02, -.2, .08, '#FFFFFF', '#FFE08A', 2.8, seg=5, rings=3), 5, .5), box(.45, .6, -.99, .5, .14, .05, '#FF2A2A', '#FF2A2A', 2.6)]


def songthaew():
    """Red pickup with two benches under a long roof."""
    C, k = '#D8281E', ('#FF3A26', .5)
    o = [box(0, .36, 1.5, 1.8, .62, 1.9, C, *k), box(0, .98, 1.98, 1.7, .14, .9, C, *k), box(0, .98, .98, 1.68, .72, 1.15, GLASS, '#7AA8FF', .25, top=.86), box(0, 1.7, .95, 1.46, .08, 1.0, C, *k), box(0, .5, -1.0, 1.84, .16, 3.1, C, *k), box(0, .66, -1.0, 1.84, .34, 3.1, C, *k),
         box(0, 2.1, -.85, 1.92, .14, 3.5, C, *k), box(0, 2.04, -.85, 1.96, .07, 3.54, GOLD, GOLD, 2.0), box(0, 1.35, -.95, 1.7, .5, 2.9, '#FFE2A8', WARM, .9), box(0, 1.0, -.95, 1.72, .3, 2.95, '#3A1A1A', RED, .3), box(0, .78, 0, 1.88, .08, 5.0, '#FFE08A', GOLD, 1.5)]
    for e in (-1, 1):
        o += [rep(beam((e * .88, 1.0, -2.4), (e * .88, 2.06, -2.4), .07, CHROME, WARM, .8), 4, 0, 0, .95), box(e * .9, 1.6, -.95, .05, .07, 3.0, CHROME, WARM, .9)]
    o += [box(0, 2.24, .6, 1.3, .3, .12, '#3A0A10', '#FFD060', 2.0), box(0, .36, -2.7, 1.5, .1, .4, CHROME, WARM, .6)]
    return o + lamps(1.8, .72, 2.46, -2.56) + wheels(1.84, (1.6, -1.5), .36)


def tram(L=14.0, H=3.2):
    """Old wooden city tram: ochre over teak, open platforms, flat roof."""
    W, Y, T = 2.7, ('#E8A21E', '#FFB01E', .62), ('#8A2A1A', '#C83A1E', .5)
    o = [box(0, .3, 0, W - .5, .4, L - 1.6, '#16121A'), box(0, .62, 0, W, .95, L - .4, *T), box(0, 1.5, 0, W + .06, .14, L - .4, GOLD, GOLD, 1.6), box(0, .62, 0, W + .06, .1, L - .4, GOLD, GOLD, 1.4), box(0, 2.62, 0, W, .4, L - .4, *Y), box(0, 3.02, 0, W + .16, H - 3.02, L, '#6A3A22', AMBER, .25),
         box(0, 2.96, 0, W + .2, .08, L + .04, GOLD, GOLD, 1.9)]
    for e in (-1, 1):
        o += [box(e * (W / 2 - .05), 1.64, 0, .1, .98, L - 3.0, '#0E0B10', '#FFD9A0', .85), rep(box(e * W / 2, 1.6, -L / 2 + 1.5, .1, 1.04, .16, *Y), 10, 0, 0, (L - 3) / 9), rep(box(e * (W / 2 + .03), .85, -L / 2 + 1.9, .05, .5, .8, *Y), 9, 0, 0, (L - 3.8) / 8)]
        o += [rep(ball(e * (W / 2 + .1), 2.78, -L / 2 + .6, .085, '#FFFFFF', (PINK, JADE)[e > 0], 2.8, seg=5, rings=3), 12, 0, 0, (L - 1.2) / 11), *[cyl(e * .95 + .1, .36, z, .36, .2, '#16121A', '#8A8A9A', .3, seg=10, rot=[0, 0, 90]) for z in (-3.6, -2.4, 2.4, 3.6)]]
    for s in (-1, 1):
        z = s * (L / 2 - .16)
        o += [box(0, .62, z, W - .1, 1.0, .3, *T), box(0, 1.66, z - s * .02, W - .5, .95, .2, '#0E0B10', '#FFD9A0', .7), *[box(e * (W / 2 - .12), 1.5, z, .16, 1.3, .3, *Y) for e in (-1, 0, 1) if e], box(0, 1.6, z, .1, 1.05, .3, *Y), box(0, 2.62, z + s * .06, 1.5, .36, .24, '#2A0A10', '#FFD060', 1.8),
              box(0, .4, z + s * .1, W - .5, .14, .2, CHROME, WARM, .8), cyl(0, 1.12, z, .24, .24, '#FFF6E0' if s > 0 else '#FF2A2A', '#FFF2D0' if s > 0 else '#FF2A2A', 3 if s > 0 else 2.6, seg=10, rot=[90 * s, 0, 0])]
    return o


# ============================================================ moving hazards
def rattan_ball(R=1.2):
    """Woven rattan ball: six bands of cane, each running over the sphere's
    great circles so that twelve five-sided holes stay open."""
    o = [ball(0, 0, 0, R * .8, '#A8501A', FLAME, .85, seg=14, rings=8)]
    p = (1 + 5 ** .5) / 2
    for i, (x, y, z) in enumerate(((0, 1, p), (0, 1, -p), (1, p, 0), (-1, p, 0), (p, 0, 1), (p, 0, -1))):
        n = math.sqrt(x * x + y * y + z * z)
        x, y, z = x / n, y / n, z / n
        rx, ry = math.degrees(math.asin(max(-1, min(1, -y)))), math.degrees(math.atan2(x, z))
        for j in (-1, 0, 1):
            d = .115 * j * R
            r = math.sqrt((R * .93) ** 2 - d * d)
            q = dict(shape='torus', pos=R3((x * d, y * d, z * d)), r=round(r, 3), tube=round(R * .062, 3), axis='z', seg=20, sides=4, color='#FFC860', emissive=(GOLD, '#FFD98A')[j == 0], glow=(1.05, 1.45)[j == 0], rot=[round(rx, 2), round(ry, 2), 0])
            o.append(q)
    return o


def silk_lantern(R=1.35):
    """Big festival lantern: pink silk, gold ribs, tassels."""
    prof = [[.42, -1.0], [.78, -.8], [.98, -.45], [1.0, -.05], [.88, .38], [.62, .7], [.4, .86]]
    o = [lathe(0, 0, 0, [[a * R * .98, b * R * .86] for a, b in prof], '#FF5AA8', PINK, 1.25, seg=16)]
    for i in range(8):
        t = math.pi * 2 * i / 8
        o += poly([(math.cos(t) * a * R, b * R * .86, math.sin(t) * a * R) for a, b in prof], .1, '#FFE08A', GOLD, 1.7)
    o += [cyl(0, R * .72, 0, R * .46, R * .14, '#FFD060', GOLD, 1.7, seg=12), cyl(0, R * .84, 0, R * .2, R * .16, '#FFE9A0', GOLD, 1.9, seg=8), cyl(0, -R * .98, 0, R * .46, R * .13, '#FFD060', GOLD, 1.7, seg=12), torus(0, -.05 * R, 0, R * 1.0, .07, '#FFE08A', JADE, 1.8, axis='y', seg=20)]
    for i in range(6):
        t = math.pi * 2 * i / 6
        o.append(cyl(math.cos(t) * R * .34, -R * 1.22, math.sin(t) * R * .34, .1, R * .26, '#FFD060', AMBER, 1.6, top=.05, seg=5))
    return o


def fruit_cart():
    """Fruit cart front: slatted teak box, heaps of mangosteen, coconut and
    mango, a string of lamps along the top edge."""
    o = [box(0, .1, 0, 2.7, .62, .95, '#9A5228', FLAME, .42), rep(box(-1.24, .12, .49, .2, .58, .05, '#C97A3A', FLAME, .7), 9, .31), box(0, .7, 0, 2.86, .1, 1.1, '#E8B060', AMBER, .8), box(0, .66, .56, 2.9, .12, .08, '#FFE9A0', GOLD, 2.6), box(0, .08, .52, 2.8, .08, .06, '#18B890', JADE, 2.0)]
    o += [cyl(e * 1.12 + .06, .24, .36, .24, .12, '#3A2418', AMBER, .5, seg=10, rot=[0, 0, 90]) for e in (-1, 1)]
    for i in range(3):                       # mangosteen with green caps
        o += [ball(-1.12 + .3 * i, .93, .18, .16, '#7A2A8A', '#A03AB8', .85, seg=8, rings=5), box(-1.12 + .3 * i, 1.06, .18, .16, .05, .16, '#35C870', '#3AE080', .9)]
    o += [ball(-.97 + .3 * i, .92, -.16, .15, '#7A2A8A', '#A03AB8', .75, seg=8, rings=5) for i in range(2)]
    for i, x in enumerate((-.16, .24)):      # young coconuts, tops cut white
        o += [cyl(x, .8, .08, .2, .24, '#2F9E74', '#38D098', .55, top=.17, seg=8), cyl(x, 1.04, .08, .14, .07, '#FFF8E8', '#FFF2D8', 1.3, top=.09, seg=8)]
    o += [ball(.62 + .27 * i, .91, .2 - .06 * (i % 2), (.15, .13, .2), '#FFB81E', '#FFC82E', 1.0, seg=8, rings=5) for i in range(3)] + [ball(.76 + .27 * i, .9, -.18, .15, '#FF6A2A', '#FF7A3A', .9, seg=8, rings=5) for i in range(2)]
    o.append(rep(ball(-1.32, .8, .57, .06, '#FFFFFF', '#FFF0C0', 3, seg=5, rings=3), 9, .33))
    return o


FLEET = [
    dict(type='TukTukBlue', size=[1.7, 2.15, 3.0], weight=4, parts=tuktuk()),
    dict(type='TukTukGreen', size=[1.7, 2.15, 3.0], weight=3, parts=tuktuk('#12A070', '#FFC21E', PINK)),
    dict(type='PinkTaxi', size=[1.9, 1.75, 4.6], weight=3, parts=sedan('#FF4FA0', PINK)),
    dict(type='YellowGreenTaxi', size=[1.9, 1.75, 4.6], weight=3, parts=sedan('#12A060', '#10B870', '#FFC81E', '#FFC81E')),
    dict(type='FoodCart', size=[2.4, 2.65, 2.5], weight=2, parts=food_cart()),
]
SONGTHAEW = dict(type='Songthaew', size=[1.96, 2.55, 5.2], weight=2, parts=songthaew())
TRAM = dict(type='TeakTram', length=14.0, height=3.2, parts=tram())
ROLLER = dict(name='RATTAN BALL', radius=1.2, parts=rattan_ball())
SWINGER = dict(name='SILK LANTERN', radius=1.35, parts=silk_lantern())
HURDLE = dict(name='FRUIT CART', parts=fruit_cart())

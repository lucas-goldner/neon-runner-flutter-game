"""The finish on Apollo Bunder: the Gateway of India, the domed harbour hotel,
launches and dhows on the swell, giant umbrellas along the terrace."""
import math

from mum_geo import Fr, lev, on, put, spot  # noqa: F401
from mum_kit import *  # noqa: F401,F403
from mum_kit import _p

BAS, BE = '#D8A45A', '#FFB85A'


def walled(outline, z0, z1, c, e, g, soffit=None):
    """Wall cut from an outline (it may be concave, e.g. with a pointed
    opening from the ground up): front face at z0, thickness to z1."""
    pts = outline[::-1]
    o = [_p('loft', c, *(soffit or (e, g * .8)), caps=False, rings=[[[r3(-x), r3(y), r3(z)] for x, y in pts] for z in (z0, z1)])]
    return o + [cut(outline, 0, 0, z0, .05, c, e, g)]


def opening(w, h, sq=.5, n=6):
    """Four-centred (Gujarati) arch from right to left foot."""
    y0 = h * sq
    r = [(w / 2, 0), (w / 2, y0)]
    for i in range(1, n + 1):
        a = i / n
        r.append((w / 2 * math.cos(math.pi / 2 * a) ** .75, y0 + (h - y0) * (.8 * math.sin(math.pi / 2 * a) + .2 * a ** 2)))
    return r + [(-x, y) for x, y in r[-2::-1]]


def gate_turret(x, z, h, r=1.5):
    """Many-sided turret: shaft, three bracketed rings, pierced crown, cap."""
    o = [cyl(x, 0, z, r * 1.25, 1.6, BAS, BE, .5, top=r, seg=10), cyl(x, 1.6, z, r, h - 1.6, BAS, BE, .55, seg=10)]
    for y in (.32, .56, .8):
        o += [cyl(x, h * y, z, r, .55, BAS, BE, .9, top=r * 1.28, seg=10), cyl(x, h * y + .55, z, r * 1.28, .3, BAS, LIT, 1.3, seg=10)]
    o += [cyl(x, h, z, r, .8, BAS, BE, 1.0, top=r * 1.45, seg=10), cyl(x, h + .8, z, r * .82, 1.9, DARK, ORANGE, 1.6, seg=8), ring(box(0, h + .8, 0, .26, 1.9, .26, BAS, BE, .9), 8, r * 1.1, x, z),
          cyl(x, h + 2.7, z, r * 1.4, .35, BAS, LIT, 1.4, seg=10), lathe(x, h + 3.05, z, [(r * 1.05, 0), (r * 1.1, .7), (r * .6, 1.5), (r * .14, 2.1), (.03, 3.0)], BAS, BE, 1.0, seg=10), bulb(x, h + 6.1, z, .28, GOLD, 2.8)]
    return o


def gateway():
    """Real proportions (26 m to the top of the turrets); the level scales it."""
    o = []
    H, W, D = 20.6, 20.0, 9.0
    # central block with the great arch right through it
    op = opening(9.6, 15.6, .58)
    o += walled([(-W / 2, 0), (-W / 2, H), (W / 2, H), (W / 2, 0), *op], -D / 2, D / 2, BAS, BE, .62, (ORANGE, .85))
    o += [box(0, H, 0, W + .8, .5, D + .8, BAS, LIT, 1.3), row(box(-W / 2 + .7, H + .5, -D / 2 - .1, .8, 1.1, .45, BAS, BE, .95, top=.6), 12, [1.69, 0, 0]), row(box(-W / 2 + .7, H + .5, D / 2 + .1, .8, 1.1, .45, BAS, BE, .95, top=.6), 12, [1.69, 0, 0])]
    # carved bands and pierced screens round the arch
    for q, (w, h, t, c, g) in enumerate(((10.6, 16.4, .3, GOLD, 1.9), (12.0, 17.4, .2, PINK, 1.8), (13.2, 18.3, .16, TURQ, 1.8))):
        p = [(x, y, -D / 2 - .14 - .06 * q) for x, y in opening(w, h, .57)]
        o += poly(p, t, c, c, g)
    for y in (6.2, 12.6, 18.9):
        for s in (-1, 1):
            o.append(box(s * 8.3, y, -D / 2 - .1, 3.6, .3, .4, BAS, LIT, 1.3))
    for s in (-1, 1):
        for y, h in ((1.6, 4.0), (7.2, 4.6), (13.5, 4.6)):  # niches
            o += [slab([(s * 8.0 + a, y + b) for a, b in ogive(2.0, h, 3)], -D / 2 - .08, .06, DARK, SODIUM, 1.05), slab([(s * 8.0 + a, y + .3 + b) for a, b in ogive(1.1, h * .74, 3)], -D / 2 - .16, .05, BAS, LIT, 1.5)]
    # dome over the hall, hidden from close by
    o += dome(0, H + .4, 0, 6.8, BAS, BE, .6, seg=16, rings=4, sq=.62, fin=.25)
    # wings with side arches and jali
    w, h = 13.0, 14.6
    for s in (-1, 1):
        x = s * (W / 2 + w / 2)
        side = walled([(-w / 2, 0), (-w / 2, h), (w / 2, h), (w / 2, 0), *opening(5.4, 9.4, .55)], -3.4, 3.4, BAS, BE, .5, (ORANGE, .7))
        o += moved(side, x, 0, 0)
        o += [box(x, h, 0, w + .5, .45, 7.4, BAS, LIT, 1.25), row(box(x - w / 2 + .8, h + .45, -3.5, .7, .9, .4, BAS, BE, .95, top=.6), 8, [1.62, 0, 0]), box(x, 10.4, -3.5, w - .6, .28, .35, BAS, LIT, 1.3), box(x, 4.6, -3.5, .01 + w - .6, .01, .3, BAS)]
        o += poly([(x + a, b, -3.52) for a, b in opening(6.2, 10.0, .55)], .2, PINK, PINK, 1.7)
        for u in (-4.7, 4.7):
            o += [slab([(x + u + a, 1.2 + b) for a, b in ogive(2.0, 5.0, 3)], -3.45, .06, DARK, SODIUM, 1.05)]
            for j in range(3):
                o.append(box(x + u, 2.2 + j * 1.1, -3.58, 1.9, .16, .1, BAS, BE, 1.0))
        o.append(row(box(x - 4.6, 11.2, -3.5, 1.0, 2.4, .25, DARK, SODIUM, 1.2), 7, [1.53, 0, 0]))
        o += gate_turret(s * (W / 2 + w - .1), -3.4, 13.8, .9)
    for sx in (-1, 1):
        for sz in (-1, 1):
            o += gate_turret(sx * W / 2, sz * D / 2, 20.9)
    # steps, floodlights, reflections of pink and turquoise
    o += [box(0, 0, 0, 50, .5, 16, '#B99A6A', BE, .5), box(0, 0, -9.5, 26, .25, 4, '#B99A6A', BE, .6)]
    for x in (-21, -14, -7.4, 7.4, 14, 21):
        o += [box(x, .5, -8.4, 1.0, .6, .6, IRON, COOL, .4), box(x, 1.1, -8.2, .9, .12, .5, LIT, '#FFE0A0', 3.0)]
    return o


def hotel():
    """Harbour Palace, an invented house: pink terraces stepping up to a
    fluted turquoise dome between two slim towers, open pavilions on the
    corners. Front = -z."""
    C, E = '#E3A58E', '#FF9E86'
    R, RE = '#2F9C98', TURQ
    o = []
    for s in (-1, 1):
        for w, x, h, d in ((46, 36, 13.5, 20), (33, 29.5, 22.5, 17)):  # two terraces a side
            o += [box(s * x, 0, 10 - d / 2 + 1, w, h, d, C, E, .4), box(s * x, h, 10 - d / 2 + 1, w + .9, .6, d + .9, CREAM, LIT, 1.15)]
        for f, (n, x0, z) in enumerate(((10, 15.3, -9.1), (10, 15.3, -9.1), (10, 15.3, -9.1), (7, 15.3, -6.1), (7, 15.3, -6.1))):
            y = 1.0 + f * 4.35
            o += [row(slab([(s * x0 + a, y + b) for a, b in ogive(2.5, 3.2, 3)], z, .2, DARK, (ORANGE, LIT, '#FFC06A')[f % 3], 1.3), n, [s * 4.5, 0, 0]),
                  box(s * (x0 - 2.2 + n * 2.25), y - .55, z - .6, n * 4.5, .3, 1.3, CREAM, E, .95)]
        p = s * 54  # open pavilion on the end of the terrace
        o += [ring(cyl(0, 14.1, 0, .36, 4.8, CREAM, LIT, 1.0, seg=5), 8, 4.4, p, -3), cyl(p, 18.9, -3, 5.3, .6, CREAM, PINK, 1.5, seg=12), *dome(p, 19.5, -3, 4.6, R, RE, .8, seg=12, rings=3, sq=.8, fin=.5), bulb(p, 16.4, -3, 1.1, LIT, 2.4)]
        t = s * 14.6  # slim towers beside the dome
        o += [cyl(t, 0, -6, 3.5, 41, C, E, .55, top=3.0, seg=8), *[cyl(t, y, -6, 3.9 - y * .012, .6, CREAM, LIT, 1.3, seg=8) for y in (13.5, 24, 33)], ring(cyl(0, 41, 0, .3, 5.2, CREAM, LIT, 1.0, seg=4), 8, 2.7, t, -6), cyl(t, 41, -6, 1.5, 5.2, DARK, ORANGE, 1.8, seg=8),
              cyl(t, 46.2, -6, 3.7, .5, CREAM, PINK, 1.7, seg=8), *onion(t, 46.7, -6, 3.0, R, RE, .9, seg=8, k=1.1)]
    # centre: stepped block and the fluted dome on its ring of columns
    o += [box(0, 0, -1, 23, 26, 21, C, E, .46), box(0, 26, -1, 24, .8, 22, CREAM, LIT, 1.3), box(0, 26.8, 0, 19, 5.5, 17, C, E, .5), box(0, 32.3, 0, 20, .7, 18, CREAM, PINK, 1.5),
          slab([(a, .5 + b) for a, b in ogive(9, 12, 4)], -11.55, .2, DARK, PINK, 1.2), slab([(a, .5 + b) for a, b in ogive(6.4, 9.6, 4)], -11.8, .1, DARK, LIT, 1.8), row(slab([(-7.2 + a, 14 + b) for a, b in ogive(2.6, 7.6, 3)], -11.55, .2, DARK, LIT, 1.5), 4, [4.8, 0, 0])]
    o += [cyl(0, 33, 0, 7.6, 7.5, DARK, '#FFCB7A', 1.5, seg=16), ring(cyl(0, 33, 0, .5, 7.5, CREAM, LIT, .95, seg=5), 16, 9.0), cyl(0, 40.5, 0, 10.4, .9, CREAM, PINK, 1.7, seg=16),
          lathe(0, 41.4, 0, [(9.4, 0), (10.6, 2.6), (10.8, 5.6), (9.2, 9.6), (5.8, 12.8), (2.0, 14.8)], R, RE, .7, seg=16)]
    q = [(9.5, 0), (10.75, 2.6), (10.95, 5.6), (9.35, 9.6), (5.95, 12.8), (2.1, 14.8)]
    for i in range(12):
        a = math.radians(30 * i + 15)
        o += poly([(r * math.cos(a), 41.4 + y, r * math.sin(a)) for r, y in q[1:]], .38, CREAM, LIT, 1.3)
    o += [cyl(0, 56.0, 0, 2.4, 3.6, DARK, LIT, 1.9, seg=8), *onion(0, 59.6, 0, 2.5, R, RE, 1.0, seg=8, k=1.2), post(0, 63, 0, 6, .3, GOLD, GOLD, 2.2), bulb(0, 69.2, 0, .6, GOLD, 3)]
    o += [box(0, 27.2, -9.2, 21, 3.2, .5, INK, PINK, .4), *text('HARBOUR PALACE', 0, 27.9, -9.5, 1.8, LIT, 2.3, fit=19.4)]
    return o


def launch(stripe=TURQ, roof=PINK):
    """Harbour launch with an upper deck and strings of bulbs. Bow = +z."""
    hull = lambda w, a, b: [[-w * .8, -a], [w * .8, -a], [w, -a + 2], [w, b - 6], [0, b], [-w, b - 6], [-w, -a + 2]]
    o = [_p('prism', '#E9F2F2', COOL, .55, points=hull(2.6, 9, 10), y0=.1, y1=1.7), _p('prism', stripe, stripe, 1.4, points=hull(2.7, 9.1, 10.2), y0=1.7, y1=2.1),
         box(0, 2.1, -1.8, 4.4, 1.9, 11, DARK, LIT, 1.3), box(0, 4.0, -1.8, 5.0, .25, 12, WHITE, COOL, .8), row(box(-2.4, 4.2, -7.2, .1, 2.0, .1, WHITE, COOL, .8), 5, [0, 0, 2.7]), row(box(2.4, 4.2, -7.2, .1, 2.0, .1, WHITE, COOL, .8), 5, [0, 0, 2.7]),
         gable(0, 6.2, -1.8, 5.6, 1.1, 12.6, roof, roof, .95), box(0, 2.1, 4.8, 2.6, 2.6, 2.2, WHITE, COOL, .6), box(0, 3.2, 5.95, 2.4, .9, .1, DARK, LIT, 1.8)]
    o += [row(bulb(s * 2.75, 6.1, -7.4, .16, GOLD, 2.8), 9, [0, 0, 1.4]) for s in (-1, 1)]
    return o + [box(0, .06, 0, 7.6, .1, 23, '#9FF5E6', '#9FF5E6', .4), post(0, 7.2, 3, 3.2, .16, WHITE, COOL, .8), bulb(0, 10.6, 3, .3, RED, 3.0)]


def dhow(sail=GOLD, k=1.0):
    """Lateen-rigged dhow, lamps at stem and stern. Bow = +z."""
    H = lambda w, y, a, b: [[0, y + .8, -a], [w, y, -a * .55], [w * 1.05, y - .1, 0], [w * .7, y + .4, b * .6], [0, y + 1.7, b], [-w * .7, y + .4, b * .6], [-w * 1.05, y - .1, 0], [-w, y, -a * .55]]
    o = [_p('loft', '#7A4424', WARM, .55, caps=True, rings=[H(1.3, 0, 7, 8), H(2.5, 2.0, 8.6, 10.5)]), _p('loft', GOLD, GOLD, 1.4, caps=False, rings=[H(2.52, 2.0, 8.65, 10.6), H(2.6, 2.3, 8.8, 10.8)]),
         beam((0, 2, 1.4), (0, 14.6, 2.8), .34, '#8A5A30', WARM, .7), beam((0, 5.0, 9.4), (0, 18.0, -4.6), .24, '#8A5A30', WARM, .9)]
    o.append(_p('loft', sail, sail, .72, caps=False, rings=[[[.0, 5.1, 9.2], [.12, 5.1, 9.2], [.1, 17.8, -4.4], [0, 17.8, -4.4]], [[1.5, 4.6, 4.6], [1.62, 4.6, 4.6], [.9, 11.0, -5.6], [.8, 11.0, -5.6]], [[.9, 4.0, 0], [1.02, 4.0, 0], [.6, 4.6, -7.2], [.5, 4.6, -7.2]]]))
    return o + [bulb(0, 4.6, 10.2, .36, ORANGE, 3.0), bulb(0, 4.2, -8.2, .36, ORANGE, 3.0), box(0, .06, 0, 7, .1, 21, '#9FF5E6', '#9FF5E6', .35)]


def umbrella(c, c2, h=4.6, r=2.1):
    """Giant monsoon umbrella with a bright hem."""
    return [post(0, 0, 0, h + .6, .22, STEEL, COOL, .8), cyl(0, h - .7, 0, r, 1.1, c, c, .95, top=.06, seg=8), cyl(0, h - .84, 0, r * 1.03, .16, c2, c2, 1.9, seg=8), bulb(0, h - 1.1, 0, .24, LIT, 3.0)]


UM = ((PINK, LEMON), (TURQ, PINK), (GOLD, RED), (VIOLET, TURQ), (ORANGE, LEMON), (BLUE, GOLD))


def terrace(a, b):
    """Umbrellas and strings of lamps along both edges of the raised road."""
    o, i, s = [], 0, a
    while s < b:
        for side in (-1, 1):
            o += put(umbrella(*UM[(i * 2 + (side > 0)) % 6], h=4.4 + .5 * (i % 2)), on(s + (6 if side > 0 else 0)).at(side * 8.3, -.6, 0))
        if i % 3 == 0:
            o += put(lights((8.3, 8.2, 0), (-8.3, 8.2, 6), .7, 8, (LIT, TURQ, PINK)), on(s))
        i, s = i + 1, s + 16
    return o


def bunder_gate():
    """Light gate at the foot of the last climb, with a paper boat on top."""
    o = []
    for s in (-1, 1):
        o += [box(s * 8.6, -.6, 0, 1.6, 9.6, 1.6, '#1E4A55', TURQ, .4)] + [box(s * 8.6, .6 + i * 1.5, -.85, 1.7, .22, .12, (PINK, GOLD)[i % 2], (PINK, GOLD)[i % 2], 2.1) for i in range(5)] + [bulb(s * 8.6, 9.8, 0, .8, LIT, 2.8)]
    o += [box(0, 8.8, 0, 18.8, 2.5, .8, INK, TURQ, .4), *text('GATEWAY', 0, 9.3, -.45, 1.55, LIT, 2.4), box(0, 11.3, 0, 19.4, .2, 1.0, PINK, PINK, 2.2), box(0, 8.65, 0, 19.4, .2, 1.0, PINK, PINK, 2.2)]
    b = lambda pts, z, c, g: slab([(x, 11.6 + y) for x, y in pts], z, .1, c, c, g)
    o += [b([(-4.6, 2.2), (-2.6, 0), (2.6, 0), (4.6, 2.2)], -.2, WHITE, 1.0), b([(-2.0, 2.2), (2.0, 2.2), (0, 5.2)], -.1, '#BFEFFF', 1.1), b([(-4.6, 2.2), (-2.6, 0), (-1.6, 2.2)], -.35, '#8FE8FF', 1.2)]
    return o


def sea_lights(pts):
    """Small lamps and foam on the swell."""
    o = []
    for i, (x, z) in enumerate(pts):
        a, b = lev(x, z)
        o.append(box(a, .05, b, 5 + i % 3 * 2, .08, .5, '#8FF3E6', '#8FF3E6', .7, yaw=(i * 23) % 40 - 20))
    return o

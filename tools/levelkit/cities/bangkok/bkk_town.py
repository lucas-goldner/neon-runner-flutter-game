"""Bangkok: Chinatown stalls and signs, the park tunnel, everything afloat,
the flower hall and the lantern skyway."""
import math
import random

from bkk_kit import *  # noqa: F401,F403
from bkk_wat import FLOOD, GREEN_E, GREEN_T, ORANGE_E, ORANGE_T, slab

MANGO, SEA = '#FFC21E', '#12202E'


# ============================================================== Yaowarat Road
def awning(w, d, y, a, b, n=6):
    """Striped awning, high at the back (-z side), low over the pavement."""
    st = w / n
    return [rep(box(-w / 2 + st * (i + .5), y, 0, st, .1, d, c, c, .75, rot=[14, 0, 0]), (n + 1 - i) // 2, 2 * st) for i, c in enumerate((a, b))]


def stall(rng, k):
    """Street kitchen, 4 m wide, looking along +z: counter, wok fire or fruit,
    lamp row, steam."""
    A, B = ((RED, CREAM), ('#0FA37F', CREAM), (PINK, '#FFE08A'), ('#2F6FD8', CREAM))[k % 4]
    o = [box(0, 0, 0, 3.9, 1.0, 1.2, '#8A94A0', '#C8D4E0', .28), box(0, .2, .62, 3.7, .6, .06, A, A, .75), box(0, 1.0, 0, 4.0, .08, 1.3, '#DDE6EE', '#FFE8C0', .7), *awning(4.4, 2.3, 2.55, A, B)]
    o += [box(e * 1.95, 0, -.75, .1, 2.9, .1, '#AAB4C0', WARM, .4) for e in (-1, 1)]
    o.append(rep(dot(-1.5, 2.25, .55, .19, '#FFF6DC', '#FFE6A8', 2.6), 4, 1.0))
    if k % 3 == 0:                      # wok with flames
        o += [cyl(-.9, 1.08, 0, .34, .2, '#3A3036', FLAME, .5, top=.56, seg=8), lathe(-.9, 1.24, 0, [[.42, 0], [.3, .35], [.12, .7], [.02, 1.0]], '#FFB030', FLAME, 1.9, seg=6), box(.9, 1.08, 0, 1.5, .5, .8, '#FFE2A8', WARM, 1.2),
              box(.9, 1.58, 0, 1.2, .24, .4, '#E8453A', RED, .8)]
    elif k % 3 == 1:                    # glass case with roast duck, steamers
        o += [box(-.7, 1.08, 0, 1.9, 1.05, .8, '#FFD9A0', AMBER, .95), rep(cyl(-1.35, 1.45, .42, .15, .5, '#A83A14', FLAME, .7, top=.08, seg=4), 5, .32), rep(cyl(1.1, 1.08, 0, .46, .24, '#D9A860', WARM, .7, seg=7), 3, 0, .3)]
    else:                               # fruit pyramid
        for i, c in enumerate(('#FF9A1E', MANGO, '#7A2F86', '#FF4F6A')):
            o.append(ball(-1.42 + .95 * i, 1.08, .1, (.44, .46, .5), c, c, .85, seg=7, rings=3, half=True))
    return o


def steam(x, y, z, h, u):
    """A soft puff over a kitchen."""
    return [ball(x + .5 * math.sin(3 * i + u), y + h * (.12 + .34 * i), z + .3 * math.cos(2 * i + u), .55 + .5 * i, '#FFE9D0', '#FFD8B0', .32 - .1 * i, seg=10, rings=5, alpha=.09, smooth=True) for i in (.5,)]


def hanging_sign(word, col, h=1.35, frame=GOLD, reach=2.4):
    """Tall shop sign on a bracket: letters stacked on both faces. Centre of
    the panel at the origin's x, bottom at y = 0; faces +-z."""
    n = len(word)
    H, w = n * h * 1.28 + .7, h * 1.35
    bg = mix(col, '#0A0410', .72)
    o = [box(0, 0, 0, w, H, .5, bg, col, .22), box(0, -.12, 0, w + .22, .16, .62, frame, frame, 2.0), box(0, H, 0, w + .22, .16, .62, frame, frame, 2.0)]
    o += [box(e * (w / 2 + .05), 0, 0, .14, H, .6, frame, frame, 1.8) for e in (-1, 1)]
    return o + text(word, 0, .42, -.32, h, mix(col, '#FFFFFF', .35), 2.4, side=-1, down=True)


def sign_bridge(word, col, w=19.0, y=9.0, h=2.3, frame=GOLD):
    """A sign that spans the whole street, framed in bulbs."""
    L = len(word) * h * .95 + 1.6
    o = [box(0, y, 0, L, h + 1.3, .6, '#3A0A10', RED, .34), box(0, y - .1, 0, L + .4, .22, .8, frame, frame, 2.0), box(0, y + h + 1.2, 0, L + .4, .22, .8, frame, frame, 2.0)]
    o += [box(e * (L / 2 + .1), y, 0, .22, h + 1.3, .8, frame, frame, 2.0) for e in (-1, 1)]
    o += [beam((e * L / 2, y + 1, 0), (e * w / 2, y + 1.6, 0), .28, '#6A4A3A', AMBER, .4) for e in (-1, 1)] + [beam((e * L / 2, y + h, 0), (e * w / 2, y + h + 1.8, 0), .2, '#6A4A3A', AMBER, .4) for e in (-1, 1)]
    o += [gable(0, y + h + 1.4, 0, L * .5, 1.5, .5, '#8A1E12', FLAME, .8), rep(dot(-L / 2 + .5, y + h + 1.75, .1, .22, '#FFFFFF', '#FFF0C0', 2.8), int(L), 1.0)]
    return o + text(word, 0, y + .65, -.45, h, '#FFE28A', 2.6)


# ========================================================= the lantern garden
def bamboo_tunnel(at, y, s0, s1, step=8.4):
    """Bamboo hoops over the path, hung with silk lanterns in every colour."""
    o, k = [], 0
    n = int((s1 - s0) // step)
    cols = [(RED, '#FF4A22'), ('#FFB01E', GOLD), ('#FF4F9A', PINK), ('#18B890', JADE), ('#8A4DFF', VIOLET)]
    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / n
        P = []
        for j in range(9):
            t = math.pi * j / 8
            x, z = at(s, -8.4 * math.cos(t))
            P.append((x, 2.2 + 8.2 * math.sin(t) ** .8 if 0 < j < 8 else 0.0, z))
        o += poly(P, .22, '#A8843C', AMBER, .5)
        for j in range(6 if i < n else 0):        # fireflies strung from hoop to hoop
            lat = -7.4 + 14.8 * (j + .5) / 6
            x, z = at(s + (s1 - s0) / n * (.35 + .3 * (j % 2)), lat)
            o.append(dot(x, 9.6 + 1.3 * math.cos(lat / 5.5) - .5 * (j % 2), z, .2, CREAM, (GOLD, CREAM, PINK)[(i + j) % 3], 2.6))
        for lat, yy in ((-5.8, 8.6), (-2.0, 10.0), (2.0, 10.1), (5.8, 8.5)) if i % 2 else ((-4.2, 9.4), (-1.0, 10.2), (2.0, 10.1), (5.0, 9.0)):
            x, z = at(s, lat)
            c = cols[k % 5]
            o += lantern(x, yy, z, .66, *c, 1.35)[:2]
            k += 1
    return o


# ================================================================ on the water
def krathong(x, z, y, r, col, u=0.0):
    """Floating lotus lamp: banana-leaf cup, petals, candle."""
    o = [lathe(x, y - .05, z, [[r * .55, 0], [r, r * .28], [r * .72, r * .3]], '#1E7A50', JADE, .5, seg=8)]
    o.append(_petals(x, y + r * .22, z, r * .82, col))
    return o + [dot(x, y + r * .7, z, r * .24, '#FFF6D8', '#FFE08A', 2.8)]


def _petals(x, y, z, r, col):
    """Open cup with a zigzag rim."""
    n = 6
    lo, hi = [], []
    for i in range(2 * n):
        a = math.pi * i / n
        k = 1.0 if i % 2 == 0 else .7
        lo.append((x + r * .42 * math.cos(a), y, z + r * .42 * math.sin(a)))
        hi.append((x + r * 1.0 * k * math.cos(a), y + r * (.78 if i % 2 == 0 else .3), z + r * 1.0 * k * math.sin(a)))
    return loft([lo, hi], mix(col, '#FFFFFF', .2), col, 1.15)


def lotus_lamp(x, z, y, h=2.6, col=PINK, r=.72):
    """Lotus on a slim post, the street lamp of the causeway."""
    return [beam((x, 0, z), (x, y + h, z), .07 + .16 * r, '#4A2A1C', AMBER, .18), _petals(x, y + h, z, r, col), dot(x, y + h + r * .7, z, .45 * r, '#FFF6D8', '#FFE6A0', 2.8)]


def longtail(L, col, load, rng):
    """Long-tail boat, bow at +z: upswept prow with ribbons, load amidships."""
    ring = lambda z, w, y0, y1: [(-w, y1, z), (-w * .7, y0, z), (w * .7, y0, z), (w, y1, z)]
    H = L / 2
    hull = [ring(-H, .55, .35, 1.0), ring(-H * .6, .95, -.1, .85), ring(0, 1.1, -.2, .8), ring(H * .5, .9, -.1, .95), ring(H * .82, .42, .5, 1.6), ring(H * 1.0, .1, 1.7, 2.6)]
    o = [loft(hull, '#8A4A24', FLAME, .45, caps=True), *poly([(r[0][0] - .02, r[0][1] + .04, r[0][2]) for r in hull], .12, col, col, 1.6), *poly([(r[3][0] + .02, r[3][1] + .04, r[3][2]) for r in hull], .12, col, col, 1.6)]
    for i, c in enumerate((PINK, MANGO, JADE)):    # ribbons round the prow
        o.append(box(0, 1.55 + .24 * i, H * (.87 + .035 * i), .78 - .17 * i, .2, .3, c, c, 1.3))
    if load == 'fruit':
        for i, c in enumerate(('#FF8A1E', '#8A2F86', MANGO, '#52B84A', '#FF4F6A')):
            z = -H * .32 + i * L * .11
            o += [cyl(0, .55, z, .78, .3, '#B8834A', WARM, .5, seg=6), *[ball(dx, .85, z + dz, (.36, .42, .34), c, c, .8, seg=5, rings=2, half=True) for dx, dz in ((-.36, .16), (.36, .16), (0, -.24))]]
    elif load == 'flowers':
        for i, c in enumerate((FLAME, PINK, '#FFF0C8', VIOLET, MANGO)):
            z = -H * .34 + i * L * .115
            o += [ball(0, 1.0, z, (.85, .55, .62), c, c, .85, seg=7, rings=2, half=True), cyl(0, .55, z, .75, .48, '#B8834A', WARM, .5, seg=6)]
    elif load == 'kitchen':
        o += [cyl(0, .6, -H * .1, .5, .5, '#3A3036', FLAME, .5, seg=8), lathe(0, 1.1, -H * .1, [[.36, 0], [.24, .3], [.03, .8]], '#FFB030', FLAME, 1.9, seg=6), box(0, .55, H * .2, 1.4, .5, 1.6, '#FFE2A8', WARM, 1.0)]
    elif load == 'roof':                # passengers' canopy
        o += [box(0, 2.35, -H * .05, 2.1, .14, L * .52, col, col, .75), box(0, 2.2, -H * .05, 2.2, .12, L * .53, CREAM, GOLD, 1.6), *[beam((e * .92, .85, z), (e * .92, 2.3, z), .09, '#D8E0E8', WARM, .7) for e in (-1, 1) for z in (-H * .5, H * .4)],
              rep(box(0, .55, -H * .4, 1.6, .4, .4, '#D8A060', WARM, .7), 5, 0, 0, L * .1)]
    if load != 'roof':                  # parasol and lamp
        o += [beam((.3, .7, -H * .5), (.3, 2.9, -H * .5), .09, '#D8E0E8', WARM, .7), lathe(.3, 2.45, -H * .5, [[1.35, 0], [.7, .38], [.01, .62]], mix(col, '#FFFFFF', .25), col, .85, seg=7), dot(0, 1.75, H * .56, .27, '#FFF6D8', '#FFE08A', 2.8)]
    return o


def stilt_house(w, d, k, rng):
    """Teak house on piles, open front (+z) over the water, steep gable."""
    W1, W2 = (('#A8642E', '#C97A34'), ('#8A4A2A', '#B8602E'), ('#B88A4A', '#D89A4A'), ('#7A5A3A', '#A8703A'))[k % 4]
    roof = ((ORANGE_T, ORANGE_E), ('#A83224', '#D8402A'), ('#157A62', '#14A884'))[k % 3]
    F = 1.9
    o = [box(0, F - .25, 0, w + 1.6, .3, d + 2.6, '#8A5A34', AMBER, .5), box(0, F - .32, d / 2 + 1.3, w + 1.7, .16, .14, GOLD, GOLD, 1.7), box(0, F, -.6, w, 3.2, d - 1.2, W1, W2, .42)]
    o += [rep(cyl(-w / 2, 0, z, .19, F, '#6A4228', AMBER, .4, seg=4), 4, w / 3) for z in (d / 2 + 1,)]
    # lit shop front: shelves of goods or shutters
    o += [box(0, F + .15, d / 2 - 1.2, w * .82, 2.5, .3, '#5A2A10', '#FFB850', 1.15)]
    st = w * .8 / 5
    for i, c in enumerate((FLAME, PINK, JADE, MANGO, VIOLET)):
        o.append(box(-w * .4 + st * (i + .5), F + .15, d / 2 - .9, st * .82, .75, .7, c, c, .7))
    o += [rep(box(-w / 2 + .1, F, d / 2 + .9, .16, 2.9, .16, '#C98A4A', AMBER, .7), 4, (w - .2) / 3), box(0, F + 2.75, d / 2 + .9, w, .18, .18, '#C98A4A', AMBER, .8)]
    # two-step gable roof, gable to the water
    y = F + 3.0
    for e in (-1, 1):
        o += [slab((e * (w * .62), y - .35), (e * w * .3, y + 1.1), .3, d + 2.4, .2, *roof, .55), slab((e * w * .34, y + 1.15), (0, y + 2.3 + w * .22), .3, d + 1.6, .2, *roof, .68)]
        for z in (d / 2 + 1.1,):
            o += [beam((e * w * .36, y + 1.1, z), (0, y + 2.5 + w * .22, z), .2, '#FFE2A0', GOLD, 1.5)]
    o += [gable(0, y + .7, d / 2 + .5, w * .62, 1.5 + w * .22, .3, W1, FLAME, .55), *poly([(0, y + 2.4 + w * .22, d / 2 + 1.1), (0, y + 3.3 + w * .22, d / 2 + 1.5)], .18, '#FFE2A0', GOLD, 1.6)]
    for i in (0, 2):
        o += lantern(-w * .36 + w * .36 * i, F + 2.7, d / 2 + 1.0, .4, *((RED, '#FF4A22') if (i + k) % 2 else ('#FFB01E', GOLD)), 1.5)[:1]
    return o


def teak_bridge(col=RED):
    """High-backed footbridge over the causeway, lanterns under its arch."""
    f = lambda x: 9.0 + 2.6 * math.cos(math.pi * x / 34)
    X = [-17 + 34 * i / 8 for i in range(9)]
    o = [loft([[(x, f(x) - .55, -1.5), (x, f(x), -1.5), (x, f(x), 1.5), (x, f(x) - .55, 1.5)] for x in X], '#9A4A26', FLAME, .5, caps=True)]
    for s in (-1, 1):
        o += poly([(x, f(x) + 1.15, s * 1.45) for x in X], .2, '#FFE2A0', GOLD, 1.5) + poly([(x, f(x) - .1, s * 1.55) for x in X], .14, col, col, 1.8)
        o += [beam((x, f(x), s * 1.45), (x, f(x) + 1.2, s * 1.45), .16, '#C9702E', FLAME, .7) for x in X[::2]]
    for e in (-1, 1):
        for x in (10.4, 14.4):
            o += [beam((e * x, 0, s * 1.2), (e * x, f(x) - .4, s * 1.2), .5, '#9A4A26', FLAME, .5) for s in (-1, 1)]
        o += [beam((e * 10.4, 4.0, -1.2), (e * 14.4, 6.0, -1.2), .24, '#9A4A26', FLAME, .5)]
    for x, r in ((-5.6, .7), (-1.9, .85), (1.9, .85), (5.6, .7)):
        o += lantern(x, f(x) - .55, -1.2, r, RED if abs(x) < 3 else '#FFB01E', '#FF4A22' if abs(x) < 3 else GOLD, 1.5)
    return o


def sala_gate(word=None):
    """Open pavilion built across the causeway: four pairs of red and gold
    posts, a stacked tiled roof high overhead."""
    o, w, d = [], 21.0, 15.0
    y = 8.6
    for e in (-1, 1):
        o += [rep(box(e * 8.4, -1.5, -6.6, .8, y + 1.5, .8, '#A82A1E', '#FF4A2A', .4), 4, 0, 0, 4.4), rep(box(e * 8.4, y - 1.1, -6.6, 1.15, .9, 1.15, '#FFE2A0', GOLD, 1.3), 4, 0, 0, 4.4), rep(box(e * 8.4, .9, -6.6, 1.1, .3, 1.1, '#FFE2A0', GOLD, 1.3), 4, 0, 0, 4.4),
              box(e * 8.4, y - .2, 0, .7, .6, d, '#B8301E', '#FF4A22', .6)]
    for t in range(2):
        L, yy = d + 2.4 - 5.2 * t, y + .3 + 1.1 * t
        for e in (-1, 1):
            o += [slab((e * w * .6, yy - .6), (e * w * .33, yy + 2.1), 0, L, .3, GREEN_T, GREEN_E, .62), slab((e * w * .57, yy - .1), (e * w * .37, yy + 1.95), 0, L - 1.8, .3, ORANGE_T, ORANGE_E, .62),
                  slab((e * w * .35, yy + 2.3), (0, yy + 9.0), 0, L, .3, GREEN_T, GREEN_E, .62), slab((e * w * .32, yy + 3.1), (e * w * .06, yy + 8.1), 0, L - 1.8, .3, ORANGE_T, ORANGE_E, .62)]
            for s in (-1, 1):
                z = s * L / 2
                o += [beam((e * w * .36, yy + 2.3, z), (0, yy + 9.1, z), .4, '#FFE2A0', GOLD, 1.5), beam((e * w * .6, yy - .5, z), (e * w * .33, yy + 2.2, z), .34, '#FFE2A0', GOLD, 1.4)]
        for s in (-1, 1):
            o += [gable(0, yy + 2.1, s * (L / 2 - .4), w * .64, 6.4, .5, '#8A1E12', FLAME, .8), gable(0, yy + 2.5, s * (L / 2 - .1), w * .34, 3.6, .5, '#FFD060', GOLD, 1.2),
                  *poly([(0, yy + 9.0, s * L / 2), (0, yy + 10.4, s * (L / 2 + .9)), (0, yy + 12.0, s * (L / 2 + .7)), (0, yy + 13.4, s * (L / 2 + 1.2))], .3, '#FFE9A0', GOLD, 1.7)]
    if word:
        h = 1.15
        for s in (-1,):
            o += [box(0, y - .55, s * 8.0, len(word) * h * .95 + 1.4, h + .8, .3, '#4A0E10', RED, .5)] + text(word, 0, y - .15, s * 8.25, h, '#FFE28A', 2.6, side=s)
    for z in (-4.4, 0, 4.4):
        for x in (-4.6, 0, 4.6):
            o += lantern(x, y + 2.0 - (.0 if x else -.6), z, .7, *((RED, '#FF4A22') if x else ('#FFB01E', GOLD)), 1.5)[:3]
    return o


# =========================================================== the flower hall
def flower_hall(L=112.0, word='TALAT DOK MAI'):
    """Wrought-iron market hall over the street: marigold garlands on every
    beam, orchids in baskets, walls of blossom left and right."""
    o = []
    n = 7
    st = L / n
    IR, IE = '#1E8A78', '#19B89A'
    X, Y = 10.6, 8.8
    for i in range(n + 1):
        z = -L / 2 + st * i
        o += [box(e * X, 0, z, .55, Y + 1.2, .55, IR, IE, .6) for e in (-1, 1)] + [box(e * X, 0, z, 1.1, .9, 1.1, '#E8D8BC', FLOOD, .6) for e in (-1, 1)]
        P = [(-X * math.cos(math.pi * j / 8), Y + 5.2 * math.sin(math.pi * j / 8), z) for j in range(9)]
        o += poly(P, .34, IR, IE, .8) + [beam((-X, Y + .2, z), (X, Y + .2, z), .3, IR, IE, .8)]
        o += [beam((x, Y + .2, z), (x, Y + 5.2 * math.sqrt(max(0, 1 - (x / X) ** 2)), z), .16, IR, IE, .7) for x in (-5.3, 0, 5.3)]
    # roof: glazed strips glowing between ribs
    for j in range(8):
        a0, a1 = math.pi * j / 8, math.pi * (j + 1) / 8
        p, q = (-X * math.cos(a0), Y + 5.2 * math.sin(a0) + .25), (-X * math.cos(a1), Y + 5.2 * math.sin(a1) + .25)
        c = (('#7A2A5A', PINK, .28), ('#6A3A1A', FLAME, .3), ('#3A2A6A', VIOLET, .3))[min(j, 7 - j) % 3]
        o.append(box((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0, math.dist(p, q), .12, L, *c, rot=[0, 0, round(math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])), 2)]))
    for x, c in ((-6.6, '#FFF0D0'), (6.6, '#FFF0D0')):
        o.append(rep(box(x, Y + .0, -L / 2 + 3, .16, .12, 3.4, c, '#FFEBC0', 2.4), int(L // 7), 0, 0, 7))
    cols = [FLAME, MANGO, PINK, '#FFF2DC', VIOLET, '#FF6FB0', '#E8281E']
    # garlands: swags of marigold and jasmine from beam to beam, tassels
    for i in range(n):
        z0 = -L / 2 + st * i
        for k, x in enumerate((-8.0, -4.8, -1.6, 1.6, 4.8, 8.0)):
            c = cols[(i + k) % 3]
            if abs(x) < 2 and i % 2:
                continue
            lo = Y - (.55 if abs(x) < 6 else 2.4)
            o += poly([(x, Y + .2, z0), (x, lo + .3, z0 + st * .5), (x, Y + .2, z0 + st)], .46, c, c, .95)
            o += [cyl(x, lo - .75 if abs(x) > 6 else lo - .3, z0 + st, .1, 1.3 if abs(x) > 6 else .9, '#FFF2DC', CREAM, 1.1, top=.24, seg=5), ball(x, Y + .1, z0 + st, .46, cols[(i + k + 2) % 5], cols[(i + k + 2) % 5], 1.0, seg=5, rings=3)]
    # blossom banks on both sides: buckets, crates, orchid baskets
    m = int(L // 4.6)
    for e in (-1, 1):
        o += [box(e * 9.0, 0, 0, 1.7, .55, L - 2, '#6A4228', AMBER, .4), box(e * 9.9, 0, 0, 1.0, 1.25, L - 2, '#6A4228', AMBER, .4), box(e * 8.12, .5, 0, .1, .12, L - 2, GOLD, GOLD, 1.7), loft([[(e * 11.3, 0, z), (e * 11.3, 5.4, z), (e * 11.6, 5.4, z), (e * 11.6, 0, z)] for z in (-L / 2, L / 2)], '#3A2040', VIOLET, .13),
              *[box(e * 11.15, yb, 0, .22, .34, L, c, c, .75) for yb, c in ((2.5, '#FFB01E'), (3.7, '#FF5F9A'), (4.9, '#FFF2DC'))]]
        for i in range(m):
            z = -L / 2 + 3 + i * (L - 6) / (m - 1)
            a, b = cols[(i * 2 + (e > 0)) % 7], cols[(i * 3 + 1 + (e > 0)) % 7]
            o += [ball(e * 8.95, .55, z, (.85, .75, 1.6), a, a, .82, seg=7, rings=2, half=True), ball(e * 9.95, 1.25, z + 1.4, (.7, .95, 1.5), b, b, .8, seg=7, rings=2, half=True)]
            if i % 2:
                o += [beam((e * 9.4, 5.6, z), (e * 9.4, Y, z), .06, '#C8A050', GOLD, .8), ball(e * 9.4, 5.3, z, (.75, .5, .75), '#1E8A6A', JADE, .6, seg=6, rings=2), *[dot(e * 9.4 + dx, 4.75 + dy, z + dz, .36, c, c, 1.1) for dx, dy, dz, c in ((.4, .1, .3, VIOLET), (-.4, .0, .2, '#FF6FB0'), (.1, -.35, -.4, VIOLET))]]
    # portals
    for s in (-1, 1):
        z = s * (L / 2 + .5)
        W = len(word) * 1.62 + 1.8
        o += [box(0, 10.0, z, W, 3.2, .7, '#0F4A40', JADE, .4), box(0, 9.8, z, W + .5, .26, .95, '#FFE2A0', GOLD, 1.9), box(0, 13.1, z, W + .5, .26, .95, '#FFE2A0', GOLD, 1.9)] + text(word, 0, 10.75, z + s * .5, 1.7, '#FFE9B0', 2.5, side=s)
        for i in range(9):
            x = -9.6 + 2.4 * i
            o.append(ball(x, 9.4 if abs(x) > 1 else 9.5, z + s * .4, .62, cols[i % 5], cols[i % 5], 1.0, seg=6, rings=3))
        for e in (-1, 1):
            o += [ball(e * 9.9, 1.0 + 1.55 * i, z + s * .3, .85, cols[(i + (e > 0)) % 4], cols[(i + (e > 0)) % 4], .95, seg=6, rings=3) for i in range(6)]
    return o


# ================================================================ far scenery
def cable_bridge(H=150.0, span=300.0):
    """Modern cable bridge up the river: one leaning-legged golden mast, a fan
    of stays to both sides. Deck along x."""
    o = [box(0, 16, 0, span * 1.5, 2.2, 16, '#3A4A68', '#6A7CB8', .5), box(0, 18.3, 0, span * 1.5, .5, 16.4, GOLD, GOLD, 1.5)]
    o += [beam((0, 0, s * 13), (0, H * .62, s * 1.6), 5.4, '#D8B070', GOLD, .75) for s in (-1, 1)] + [beam((0, H * .6, 0), (0, H, 0), 5.0, '#D8B070', GOLD, .9), lathe(0, H, 0, [[3.4, 0], [4.2, 4], [1.6, 9], [.1, 17]], '#FFE9A0', GOLD, 1.8, seg=8)]
    for i in range(10):
        t = (i + 1) / 10
        for e in (-1, 1):
            o.append(beam((0, H * (.62 + .035 * i), 0), (e * span * (.1 + .62 * t), 18.5, 0), 1.0, '#FFE2A0', GOLD, 1.15))
    o += [box(e * span * .55, 0, 0, 7, 16, 12, '#3A4A68', '#6A7CB8', .4) for e in (-1, 1)]
    return o


def tower(x, z, w, d, h, k):
    """Skyline tower with a lit crown."""
    c, e = (('#4A3A78', VIOLET), ('#7A3A6A', PINK), ('#3A4A88', '#6A8CFF'), ('#7A5A3A', AMBER))[k % 4]
    o = [box(x, 0, z, w, h, d, c, e, .22), rep(box(x, 9, z, w * 1.01, 1.0, d * 1.01, '#FFD9A0', WARM, .8), int((h - 14) // 11), 0, 11), box(x, h, z, w * .7, h * .06, d * .7, c, e, .6), box(x, h - 1.2, z, w * 1.04, 1.2, d * 1.04, e, e, 1.6)]
    if k % 2:
        o += [cyl(x, h * 1.06, z, w * .12, h * .16, '#FFE9A0', GOLD, 1.4, top=.1, seg=6)]
    return o


def parasols(at, s0, s1, rng, y=9.4):
    """Oiled-paper parasols hung open over the street."""
    o, k, s = [], 0, s0
    cols = [(PINK, '#FF5FA8'), ('#FFB01E', GOLD), ('#18B890', JADE), ('#FF6A2A', FLAME), ('#9A5CFF', VIOLET), ('#FFE2A8', WARM)]
    while s < s1:
        a, b = at(s, -10.5), at(s, 10.5)
        o.append(beam((a[0], y + 2.5, a[1]), (b[0], y + 2.5, b[1]), .07, '#3A2A2A', AMBER, .4))
        for i in range(4):
            x, z = at(s + rng.uniform(-1, 1), -7.2 + 4.8 * i + (1.2 if k % 2 else -1.2))
            c, e = cols[(k * 2 + i) % 6]
            h = y + rng.uniform(0, .8)
            o += [lathe(x, h, z, [[1.8, 0], [.005, .95]], c, e, .85, seg=9)] + ([dot(x, h - .1, z, .26, '#FFF6D8', '#FFE08A', 2.6)] if (i + k) % 2 else [])
        s += 7.0
        k += 1
    return o


def glints(pts, rng, cols):
    """Light on moving water: flat lozenges [(x, z, length, yaw), ...]."""
    o = []
    for x, z, L, a in pts:
        c, s = math.cos(math.radians(a)) * L / 2, -math.sin(math.radians(a)) * L / 2
        w = .1 + L * .032
        u, v = -s / (L / 2) * w, c / (L / 2) * w
        col, g = rng.choice(cols)
        o.append(loft([[(x - c, .16, z - s), (x + u, .16, z + v)], [(x - u, .16, z - v), (x + c, .16, z + s)]], col, col, round(g * rng.uniform(.7, 1.2), 2)))
    return o

"""Bangkok: temples and gates. Lit scenery beside the track (the hero only
runs through the teak gate, which is a ceremonial swing, not a shrine)."""
import math
import random

from bkk_kit import *  # noqa: F401,F403

PORCELAIN, FLOOD = '#EACB92', '#FFB048'
ORANGE_T, ORANGE_E, GREEN_T, GREEN_E = '#E86A1E', '#FF7418', '#13795A', '#12B884'


def redent(h, k1=.62, k2=.81):
    """Corners cut in steps: the plan of every Thai tower. 20 points."""
    q = [(1, k1), (k2, k1), (k2, k2), (k1, k2), (k1, 1)]
    out = []
    for i in range(4):
        c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[i]
        out += [((a * c - b * s) * h, (a * s + b * c) * h) for a, b in q]
    return out


def red12(h, k=.7):
    q = [(1, k), (k, k), (k, 1)]
    out = []
    for i in range(4):
        c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[i]
        out += [((a * c - b * s) * h, (a * s + b * c) * h) for a, b in q]
    return out


def band(prof, color, e=None, g=None, plan=redent, x=0.0, z=0.0, caps=False):
    """Skin over [(half width, y), ...]."""
    return loft([[(x + a, y, z + b) for a, b in plan(h)] for h, y in prof], color, e, g, caps=caps)


def four(f, sides=(0, 90, 270)):
    """Part lists for the sides the hero sees: f() is written for +z."""
    base = f()
    return [p for a in sides for p in xf(base, yaw=a)]


def studs(h, y, n, size, cols, g=1.0, span=.58):
    """A row of porcelain flowers on each of the four sides."""
    def one():
        o = []
        w = 2 * h * span
        for j, c in enumerate(cols):
            m = n // len(cols)
            st = w / m
            o.append(rep(box(-w / 2 + st * (j + .5) / len(cols), y, h + size * .1, size, size, size * .5, c, c, g), m, st))
        return o
    return four(one)


# ================================================================ Wat Arun
def terrace(h0, h1, y0, y1, n, flo=.55, flowers=True, plan=redent):
    """n mouldings from half width h0 at y0 up to h1 at y1: dark plinth, pale
    wall, ceramic frieze, glowing cornice."""
    o = []
    dy = (y1 - y0) / n
    for i in range(n):
        a = h0 + (h1 - h0) * i / n
        b = h0 + (h1 - h0) * (i + 1) / n
        y = y0 + dy * i
        g = flo * (1.12 - .24 * i / max(1, n - 1))
        o += [band([(a * 1.015, y), (a * 1.0, y + dy * .16)], '#C08B4A', AMBER, g * .8, plan),
              band([(a * .965, y + dy * .16), (a * .95, y + dy * .58)], PORCELAIN, FLOOD, g, plan),
              band([(a * .985, y + dy * .6), (a * .985, y + dy * .74)], ('#1F9A84', '#C8803A', '#B8486A')[i % 3], (JADE, AMBER, PINK)[i % 3], .34, plan),
              band([(a * .95, y + dy * .76), (a * 1.02, y + dy * .86), (a * 1.02, y + dy), (b * .97, y + dy)], '#FFE0A0', '#FFC45A', min(1.25, g * 1.9), plan)]
        if flowers:
            o += studs(a * .958, y + dy * .27, 6 if a < 10 else 8, min(1.1, dy * .24), [CREAM, JADE] if i % 2 else [PINK, CREAM], .7)
    return o


def steps(h0, h1, y0, y1, w, n):
    """Steep stairs up one side (+z), lit along the edges."""
    o = [loft([[(-w / 2, y0, h0), (w / 2, y0, h0), (w / 2, y0, h1 - 2), (-w / 2, y0, h1 - 2)],
               [(-w / 2, y1, h1), (w / 2, y1, h1), (w / 2, y1, h1 - 2), (-w / 2, y1, h1 - 2)]], '#D9BE92', FLOOD, .42)]
    dy, dz = (y1 - y0) / n, (h1 - h0) / n
    o.append(rep(box(0, y0 + dy * .5, h0 + dz * .5 + .1, w * .84, .16, .3, '#FFE9C0', '#FFD890', 1.1), n, 0, dy, dz))
    for e in (-1, 1):
        o.append(beam((e * w / 2, y0 + .9, h0 + .2), (e * w / 2, y1 + .9, h1 + .2), .42, '#FFE9C0', GOLD, 1.35))
    return o


def niche(h, y, w, t, g=1.0):
    """Porch with a pointed gable and a golden glow inside, on the +z side."""
    return [box(0, y, h, w, t, 2.0, PORCELAIN, FLOOD, .6 * g), box(0, y + t * .12, h + .75, w * .5, t * .74, .9, '#5A2A10', '#FFB43A', 1.7), *[box(e * w * .38, y, h + .9, w * .13, t, .7, '#FFE3A8', GOLD, 1.0) for e in (-1, 1)],
            gable(0, y + t, h + .1, w * 1.24, w * .72, 2.3, '#F0C060', GOLD, .95), gable(0, y + t + w * .2, h + .75, w * .8, w * .46, 1.4, '#1F9A84', JADE, .8),
            cyl(0, y + t + w * .68, h, .3, w * .75, '#FFE3A8', GOLD, 1.5, top=.03, seg=6)]


def corncob(r, y0, y1, n, g=.55, x=0.0, z=0.0, plan=redent, belly=1.06):
    """The rounded, ringed shaft of a prang."""
    f = lambda t: r * (1 + (belly - 1) * math.sin(math.pi * min(1, t * 1.6))) * (1 - max(0, t - .3) ** 2.1 / .7 ** 2.1 * .72)
    o = []
    for i in range(n):
        a, b, c = i / n, (i + .66) / n, (i + 1) / n
        y = lambda t: y0 + (y1 - y0) * t
        k = g * (1.1 - .3 * a)
        o += [band([(f(a), y(a)), (f(b), y(b))], PORCELAIN, FLOOD, k, plan, x, z), band([(f(b) * 1.04, y(b)), (f(c) * 1.02, y(c))], ('#E09A30', '#2FA48C')[i % 4 == 2], (GOLD, JADE)[i % 4 == 2], (1.2, .5)[i % 4 == 2], plan, x, z)]
    return o


def trident(x, y, z, h, g=1.8):
    """Gilded finial: lotus bud, prongs, spear."""
    w = h * .2
    o = [lathe(x, y, z, [[h * .1, 0], [h * .15, h * .07], [h * .06, h * .16], [h * .11, h * .24], [h * .03, h * .34]], '#FFD870', GOLD, g, seg=8), cyl(x, y + h * .3, z, h * .035, h * .7, '#FFE9A0', GOLD, g + .4, top=.03, seg=6)]
    for i in range(4):
        c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[i]
        o += poly([(x, y + h * .34, z), (x + c * w, y + h * .42, z + s * w), (x + c * w * 1.05, y + h * .58, z + s * w * 1.05), (x + c * w * .7, y + h * .74, z + s * w * .7)], h * .04, '#FFE9A0', GOLD, g)
    return o


def small_prang(H, g=.6):
    """One of the four towers at the corners. Origin at its foot."""
    r = H * .155
    o = terrace(r, r * .74, 0, H * .25, 3, g, False, red12) + terrace(r * .66, r * .56, H * .25, H * .44, 2, g, False, red12)
    o += four(lambda: [box(0, H * .27, r * .6, r * .5, H * .13, .8, '#5A2A10', '#FFB43A', 1.6), gable(0, H * .4, r * .58, r * .78, H * .06, 1.2, '#F0C060', GOLD, 1.0)])
    o += corncob(r * .52, H * .44, H * .86, 6, g, plan=red12)
    return o + trident(0, H * .85, 0, H * .17)


def mondop(H):
    """Small square pavilion with a tiered spire."""
    r = H * .2
    o = [band([(r * 1.25, 0), (r * 1.25, H * .06), (r * 1.05, H * .06), (r * 1.05, H * .13), (r * .9, H * .13)], PORCELAIN, FLOOD, .6, red12), box(0, H * .13, 0, r * 1.15, H * .3, r * 1.15, '#5A2A10', '#FFB43A', 1.25)]
    o += [box(a * r * .7, H * .13, b * r * .7, r * .26, H * .3, r * .26, '#FFE3A8', FLOOD, .85) for a in (-1, 1) for b in (-1, 1)]
    for i in range(4):
        k = 1 - .23 * i
        o.append(band([(r * 1.08 * k, H * (.43 + .075 * i)), (r * .72 * k, H * (.505 + .075 * i))], ('#C8442A', '#1F9A84')[i % 2], (FLAME, JADE)[i % 2], .7, red12))
        o.append(band([(r * 1.12 * k, H * (.42 + .075 * i)), (r * 1.12 * k, H * (.435 + .075 * i))], '#FFE0A0', GOLD, 1.4, red12))
    return o + [cyl(0, H * .72, 0, r * .2, H * .28, '#FFE9A0', GOLD, 1.7, top=.03, seg=6)]


def wat_arun():
    """Temple of Dawn: the great porcelain prang (82 m), four towers at the
    corners, shrines and stairs. +z looks at the river terrace."""
    o = [box(0, 0, 0, 66, 1.4, 66, '#B99A6C', FLOOD, .34), box(0, 1.0, 0, 66.4, .22, 66.4, '#FFE0A0', GOLD, 1.4)]
    o += terrace(27.5, 26.6, 1.5, 5.0, 1, .5)
    o += terrace(20.6, 17.0, 5.0, 13.2, 3, .56) + terrace(14.4, 11.6, 13.2, 21.4, 3, .56) + terrace(9.9, 8.0, 21.4, 29.0, 3, .58)
    # the body with four porches
    o += terrace(7.0, 6.4, 29.0, 38.0, 2, .6)
    o += four(lambda: niche(6.7, 29.2, 4.8, 5.8))
    o += terrace(5.9, 4.7, 38.0, 45.0, 3, .6)
    # the ringed tower, small prangs at its foot, gilded crown
    o += corncob(4.35, 45.0, 71.5, 13, .62)
    for i in range(4):
        c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[i]
        o += corncob(1.15, 41.0, 52.0, 5, .75, c * 5.7, s * 5.7, red12) + [cyl(c * 5.7, 51.8, s * 5.7, .22, 2.6, '#FFE9A0', GOLD, 1.7, top=.03, seg=5)]
    o += trident(0, 70.8, 0, 13.0)
    # stairs on every side, in three flights
    for y0, y1, h0, h1, n in ((1.5, 5.0, 31.5, 27.5, 5), (5.0, 13.2, 25.0, 19.0, 9), (13.2, 21.4, 17.6, 12.8, 9), (21.4, 29.0, 11.8, 8.4, 8)):
        o += four(lambda: steps(h0, h1, y0, y1, 4.6 if y0 < 20 else 3.6, n))
    # dark niches between the dwarf pillars that seem to carry each level
    for h, y, n, t in ((20.2, 5.3, 12, 1.0), (14.1, 13.5, 8, 1.0), (9.7, 21.7, 6, .9)):
        def pillars():
            w = h * .58
            st = (w - 2.6) / max(1, n // 2 - 1)
            return [rep(box(e * 2.8 if e > 0 else -2.8 - st * (n // 2 - 1), y + 1.5, h + .15, .42, t, .7, '#7A4A22', AMBER, .5, top=1.35), n // 2, st) for e in (-1, 1)]
        o += four(pillars)
    for a in (-1, 1):
        for b in (-1, 1):
            o += xf(small_prang(33.0), a * 26.0, 1.5, b * 26.0)
    for i in (1, 3):
        c, s = ((0, 1), (1, 0), (0, -1), (-1, 0))[i]
        o += xf(mondop(17), c * 27.5, 1.5, s * 27.5)
    # floodlights
    for a in (-1, 1):
        for b in (-1, 1):
            o.append(ball(a * 15, 5.6, b * 24, .55, '#FFF6DC', '#FFF0C8', 2.8, seg=6, rings=3))
    return o


# ================================================================== chedis
def chedi(H, col='#F2B63C', e=GOLD, g=.62, lines=CREAM):
    """Bell-shaped golden stupa on stepped terraces."""
    o = [band([(H * .27, 0), (H * .27, H * .035), (H * .235, H * .035), (H * .235, H * .085), (H * .2, H * .085), (H * .2, H * .14)], col, e, g * .85),
         band([(H * .275, H * .03), (H * .275, H * .04)], lines, e, 1.5), band([(H * .24, H * .08), (H * .24, H * .09)], lines, e, 1.5), band([(H * .205, H * .135), (H * .205, H * .147), (H * .17, H * .147)], lines, e, 1.5)]
    o += [lathe(0, H * .147, 0, [[H * .175, 0], [H * .175, H * .025], [H * .16, H * .03], [H * .165, H * .055], [H * .15, H * .06], [H * .152, H * .085]], col, e, g * .9, seg=14, smooth=True),
          lathe(0, H * .232, 0, [[H * .148, 0], [H * .13, H * .03], [H * .122, H * .09], [H * .112, H * .15], [H * .085, H * .195], [H * .045, H * .212]], col, e, g * 1.15, seg=16, smooth=True),
          band([(H * .058, H * .44), (H * .058, H * .485), (H * .066, H * .485), (H * .066, H * .5), (.05, H * .5)], lines, e, g * 1.6, red12)]
    prof = []
    for i in range(9):
        r = H * (.05 - .0042 * i)
        prof += [[r * .72, H * .038 * i], [r, H * (.038 * i + .014)], [r * .72, H * (.038 * i + .03)]]
    o += [lathe(0, H * .5, 0, prof, col, e, g * 1.35, seg=8), cyl(0, H * .84, 0, H * .012, H * .15, lines, e, 1.9, top=.03, seg=6), ball(0, H * .99, 0, H * .011, '#FFFFFF', CREAM, 2.8, seg=6, rings=4)]
    return o


def maha_chedi(H, col, e, g=.6, plan=redent):
    """Tall redented chedi covered in glazed tiles of one colour."""
    pts = [(.2, 0), (.2, .03), (.18, .035), (.18, .09), (.165, .095), (.165, .15), (.15, .155), (.15, .2)]
    o = [band([(H * a, H * b) for a, b in pts], col, e, g, plan), band([(H * .206, H * .03), (H * .206, H * .04)], CREAM, GOLD, 1.4, plan), band([(H * .172, H * .15), (H * .172, H * .162)], CREAM, GOLD, 1.4, plan),
         band([(H * .125, H * .2), (H * .13, H * .22), (H * .112, H * .3), (H * .098, H * .38), (H * .066, H * .43)], col, e, g * 1.2, plan), band([(H * .155, H * .2), (H * .155, H * .213), (H * .12, H * .213)], CREAM, GOLD, 1.5, plan),
         band([(H * .06, H * .43), (H * .06, H * .47), (H * .07, H * .475), (H * .02, H * .485)], '#FFE0A0', GOLD, 1.3, red12)]
    prof = []
    for i in range(8):
        r = H * (.042 - .0042 * i)
        prof += [[r * .7, H * .04 * i], [r, H * (.04 * i + .016)], [r * .7, H * (.04 * i + .032)]]
    return o + [lathe(0, H * .48, 0, prof, mix(col, '#FFFFFF', .2), e, g * 1.4, seg=8), cyl(0, H * .79, 0, H * .012, H * .21, CREAM, GOLD, 1.9, top=.03, seg=6)]


# ================================================================ halls
def slab(a, b, z, d, t, color, e, g):
    """Roof plane from eave a = (x, y) to ridge b, length d along z."""
    L = math.dist(a, b)
    rz = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    return box((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - t / 2, z, L, t, d, color, e, g, rot=[0, 0, round(rz, 2)])


def horn(x, y, z, s, sz):
    """Chofa: the slender beak on the end of a ridge."""
    return poly([(x, y, z), (x, y + s * .45, z + sz * s * .4), (x, y + s * .95, z + sz * s * .28), (x, y + s * 1.7, z + sz * s * .5)], s * .14, '#FFE9A0', GOLD, 1.7)


def hall(w, d, h, tiers=3, wall='#FFF0D8', orange=(ORANGE_T, ORANGE_E), green=(GREEN_T, GREEN_E), cols=True, both=True, rise=.62, lite=False):
    """Ordination hall: white walls, gilded gables, stacked roofs of glazed
    tiles in orange with a green border. Ridge along z."""
    o = [box(0, 0, 0, w * 1.16, h * .13, d * 1.1, '#CDB592', FLOOD, .4), box(0, h * .13 - .45, 0, w * 1.18, .2, d * 1.115, CREAM, GOLD, 1.4), box(0, h * .13, 0, w * .74, h * .87, d * .86, wall, FLOOD, .5)]
    n = max(3, int(d / (9 if lite else 5.5)))
    st = d * .82 / (n - 1)
    for e in (-1, 1):
        o.append(rep(box(e * w * .375, h * .26, -d * .41 + st / 2, .5, h * .44, st * .32, '#5A2A10', '#FFB43A', 1.35), n - 1, 0, 0, st))
        if not lite:
            o.append(rep(box(e * w * .39, h * .7, -d * .41 + st / 2, .5, h * .08, st * .46, '#FFE3A8', GOLD, 1.3), n - 1, 0, 0, st))
        if cols and not lite:
            o.append(rep(box(e * w * .47, h * .13, -d * .41, .8, h * .87, .8, '#FFF6E4', FLOOD, .72), n, 0, 0, st))
    for s in ((-1, 1) if both else (1,)):
        m = 4 if lite else 6
        o += [rep(box(-w * .47, h * .13, s * d * .47, .9, h * .87, .9, '#FFF6E4', FLOOD, .78), m, w * .94 / (m - 1)), box(0, h * .13, s * d * .435, w * .16, h * .6, .4, '#8A1E12', '#FF8A2A', 1.2)]
    # roofs: every tier shorter and higher, each with a steep plane and a skirt
    for t in range(tiers):
        L = d * (1.06 - .24 * t)
        y = h + 1.15 * t * h / 9
        e0, e1, r0 = w * .6, w * .37, 0.0
        ye, ym, yr = y - h * .06, y + w * .17, y + w * .17 + w * .37 * (rise + .75)
        for e in (-1, 1):
            o += [slab((e * e0, ye), (e * e1, ym - .1), 0, L, .36, *green, .62), slab((e * (e0 * .93 + e1 * .07), ye + .22 + (ym - ye) * .07), (e * (e0 * .2 + e1 * .8), ye + .22 + (ym - ye) * .8), 0, L - w * .11, .3, *orange, .62),
                  slab((e * e1 * 1.04, ym + .15), (0, yr), 0, L, .36, *green, .62), slab((e * e1 * .93, ym + .4 + (yr - ym) * .07), (e * e1 * .16, ym + .4 + (yr - ym) * .84), 0, L - w * .11, .3, *orange, .62)]
        for s in (-1, 1):
            z = s * (L / 2 + .05)
            if both or s > 0 or t == 0:
                o += [gable(0, ym - .2, s * (L / 2 - .35), e1 * 1.86, yr - ym - .4, .5, '#D89A2A', GOLD, .85), gable(0, ym, s * (L / 2 - .1), e1 * 1.1, (yr - ym) * .6, .5, '#8A1E12', '#FF7A2A', .8)]
            for e in (-1, 1):
                o += [beam((e * e1 * 1.06, ym + .1, z), (0, yr + .15, z), w * .024 + .1, '#FFE9A0', GOLD, 1.45), beam((e * e0, ye + .05, z), (e * e1, ym, z), w * .02 + .08, '#FFE9A0', GOLD, 1.3)]
                if not lite and (both or s > 0):
                    o.append(beam((e * e1 * 1.06, ym + .1, z), (e * e1 * 1.27, ym + w * .05, z), w * .016 + .08, '#FFE9A0', GOLD, 1.5))
            if both or s > 0:
                o += [beam((0, yr, z), (0, yr + w * .17, z + s * w * .05), w * .016 + .1, '#FFE9A0', GOLD, 1.7)] if lite else horn(0, yr, z, w * .1, s)
        o.append(box(0, yr - .05, 0, .3, .24, L, '#FFE9A0', GOLD, 1.3))
    return o


def white_wall(pts, h=3.4, lamp=True, roof=False, teeth=True):
    """White temple wall with a gilded coping, uplit; roof=True tiles it."""
    o = []
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        L, yaw = math.dist((x0, z0), (x1, z1)), math.degrees(math.atan2(x1 - x0, z1 - z0))
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        o += [box(cx, 0, cz, .8, h, L, '#FFF4E0', '#FFC98A', .5, yaw=yaw), box(cx, 0, cz, 1.1, .5, L, '#B08A5A', AMBER, .5, yaw=yaw)]
        if roof:
            o += [gable(cx, h, cz, 3.4, 1.5, L + 1, ORANGE_T, ORANGE_E, .6, yaw=yaw), gable(cx, h - .15, cz, 3.8, 1.3, L + 1.4, GREEN_T, GREEN_E, .6, yaw=yaw), box(cx, h + 1.45, cz, .3, .22, L, CREAM, GOLD, 1.4, yaw=yaw)]
        else:
            n = max(2, int(L / 6))
            o += [box(cx, h, cz, 1.1, .3, L, CREAM, GOLD, 1.1, yaw=yaw)]
            if teeth:
                o += [rep(prism([(x0 - .5, z0 - .5), (x0 + .5, z0 - .5), (x0 + .5, z0 + .5), (x0 - .5, z0 + .5)], h + .3, h + 1.5, '#FFF4E0', '#FFC98A', .7, top=.1), n, (x1 - x0) / n, 0, (z1 - z0) / n)]
        if lamp:
            n = max(1, int(L / 12))
            o.append(rep(box(x0 + (x1 - x0) / n / 2, .55, z0 + (z1 - z0) / n / 2, 1.3, .25, .9, '#FFF2C8', '#FFD27A', 2.0, yaw=yaw), n, (x1 - x0) / n, 0, (z1 - z0) / n))
    return o


# ======================================================== the great red swing
def giant_swing():
    """The tall red teak gate: two leaning masts, each with two props, and a
    carved crest 27 m up. The hero runs between the masts."""
    T, E = '#C22A1C', '#FF3A20'
    X0, X1, H = 8.3, 6.0, 27.0
    at = lambda y: X0 + (X1 - X0) * y / 22
    o = []
    for e in (-1, 1):
        for i, (y0, y1, r0, r1) in enumerate(((0, 9, .82, .72), (9, 18, .72, .62), (18, 24.4, .62, .52))):
            o.append(beam((e * at(y0), y0, 0), (e * at(y1), y1, 0), 1.55 * r0 + .1, T, E, .44))
        for s in (-1, 1):                         # props, splayed fore and aft
            o += [beam((e * (X0 + 1.9), 0, s * 3.3), (e * (at(15) + .4), 15.4, s * .7), .82, T, E, .38), ball(e * (X0 + 1.9), .9, s * 3.3, 1.05, '#FFF1D8', FLOOD, .8, seg=8, rings=4)]
        o += [ball(e * at(0), .8, 0, 1.5, '#FFF1D8', FLOOD, .8, seg=10, rings=4), box(e * (X0 + 1.2), 0, 0, 4.4, .5, 9.4, '#E8D8BC', FLOOD, .55), box(e * (X0 + 1.2), .2, 0, 4.7, .16, 9.7, CREAM, GOLD, 1.8)]
        for y in (3.2, 9, 15.4, 18):
            o.append(box(e * at(y), y, 0, 1.7 - .035 * y, .34, 1.7 - .035 * y, '#FFD870', GOLD, 1.5))
    # cross beams and the carved panels between them
    o += [box(0, 17.6, 0, 2 * at(17.6) + 1.2, .9, .8, T, E, .5), box(0, 20.6, 0, 2 * at(20.6) + 3.4, 1.0, 1.0, T, E, .52), box(0, 21.6, 0, 2 * at(20.6) + 3.6, .22, 1.2, '#FFE9A0', GOLD, 1.8), box(0, 18.5, 0, 2 * at(18) + .4, .16, .9, '#FFE9A0', GOLD, 1.6)]
    o += [rep(box(-4.4, 18.6, 0, .5, 2.0, .5, T, E, .5), 5, 2.2)]
    for i in range(4):
        x = -3.3 + 2.2 * i
        o += poly([(x - .8, 18.8, 0), (x, 20.3, 0), (x + .8, 18.8, 0)], .22, '#FFE9A0', GOLD, 1.3)
    # crest: flame-shaped boards rising to the middle
    for e in (-1, 1):
        P = [(e * (at(20) + 2.2), 21.7), (e * (at(20) + 2.9), 23.4), (e * (at(20) + 1.6), 23.0), (e * 5.4, 24.6), (e * 4.2, 24.0), (e * 3.2, 25.8), (e * 2.0, 25.0), (e * .9, 27.2), (0, 28.6)]
        o += poly([(x, y, 0) for x, y in P], .34, '#FFE9A0', GOLD, 1.7)
        for a, b, h1 in ((5.4, 3.8, 2.4), (3.8, 2.0, 3.0), (2.0, 0.0, 4.2)):
            o.append(box(e * (a + b) / 2, 21.7, 0, a - b, h1, .45, T, E, .8))
    o += [cyl(0, 26, 0, .3, 3.6, '#FFE9A0', GOLD, 1.9, top=.03, seg=6)]
    for e in (-1, 1):
        o += [cyl(e * at(24), 24.4, 0, .5, 1.0, '#FFE9A0', GOLD, 1.6, top=.8, seg=8), cyl(e * at(24), 25.4, 0, .8, 2.4, '#FFE9A0', GOLD, 1.6, top=.03, seg=8)]
    return o


def tree(x, z, h, rng, col='#2C8A50', lights=GOLD, trunk='#5A3A2A', drop=True):
    """Rain tree or tamarind with an uplit trunk and hanging lights."""
    r = h * .34
    o = [cyl(x, 0, z, h * .05, h * .6, trunk, AMBER, .5, top=h * .025, seg=5)]
    for i in range(3):
        a = 2 * math.pi * (i + rng.random() * .6) / 3
        rr = r * rng.uniform(.72, .92)
        o.append(ball(x + math.cos(a) * r * .58, h * rng.uniform(.66, .78), z + math.sin(a) * r * .58, (rr, rr * .7, rr), col, seg=7, rings=3))
    o.append(ball(x, h * .86, z, (r * .72, r * .5, r * .72), col, seg=6, rings=3))
    if drop and lights:
        for i in range(3):
            a = rng.uniform(0, 6.28)
            o.append(dot(x + math.cos(a) * r * .9, h * rng.uniform(.38, .46), z + math.sin(a) * r * .9, .36, lights, lights, 2.2))
    return o


def palm(x, z, h, rng, lean=.1):
    """Coconut palm: ringed trunk, seven fronds."""
    a = rng.uniform(0, 6.28)
    tx, tz = x + math.cos(a) * h * lean, z + math.sin(a) * h * lean
    m0 = ((x + tx) / 2 - math.cos(a) * .3, h * .55, (z + tz) / 2)
    o = [beam((x, 0, z), m0, h * .035 + .12, '#8A6A48', AMBER, .5), beam(m0, (tx, h, tz), h * .028 + .1, '#8A6A48', AMBER, .4)]
    for i in range(7):
        b = 2 * math.pi * (i + rng.random() * .5) / 7
        c, s, q = math.cos(b), math.sin(b), h * rng.uniform(.24, .3)
        m = (tx + c * q * .6, h + q * .28, tz + s * q * .6)
        o += [beam((tx, h, tz), m, .36, '#1E9A5E', '#1FA868', .45), beam(m, (tx + c * q * 1.25, h - q * .25, tz + s * q * 1.25), .28, '#1E9A5E', '#1FA868', .36)]
    return o


def mini_chedi(H, col, e, g=.7):
    """Small stupa for rows beside a wall."""
    return [band([(H * .2, 0), (H * .2, H * .1), (H * .16, H * .12), (H * .16, H * .22), (H * .13, H * .22)], col, e, g, red12), band([(H * .205, H * .09), (H * .205, H * .115)], CREAM, GOLD, 1.5, red12),
            lathe(0, H * .22, 0, [[H * .12, 0], [H * .1, H * .1], [H * .07, H * .2], [H * .035, H * .25], [H * .05, H * .3], [H * .025, H * .45], [.03, H * .78]], col, e, g * 1.3, seg=8)]


def lotus_podium(R=11.5, H=19.0, gate=90.0):
    """The finale terrace becomes the heart of a giant golden lotus standing
    in the river: three rows of petals round the round podium of the game.
    `gate`: direction (degrees, 0 = +z) from which the track arrives."""
    o = []

    def petal(a, w, prof, c, e, g):
        s, k = math.sin(math.radians(a)), math.cos(math.radians(a))
        P = lambda r, t, y: (r * s + t * k, y, r * k - t * s)
        o.append(loft([[P(r - .4 * u, -w * u, y), P(r + w * u * .28 + .1 * u, 0, y), P(r - .4 * u, w * u, y)] for r, y, u in prof], c, e, g))
    for n, w, off, prof, c, e, g in (
            (11, 4.3, 0, [(9.6, .1, .55), (13.8, 2.4, 1), (16.6, 5.4, .8), (18.4, 8.8, .02)], '#D8407E', PINK, .62),
            (12, 4.1, 15, [(9.6, 3.0, .6), (13.2, 7.4, 1), (15.2, 11.2, .78), (15.8, 15.2, .02)], '#FFB46A', '#FF9A3A', .85),
            (14, 3.5, 5, [(10.0, 8.5, .7), (12.7, 13.0, 1), (13.8, 16.6, .95), (13.9, 19.0, .62), (13.4, 20.5, .03)], '#FF8FB4', '#FF5C96', .66)):
        for i in range(n):
            a = off + 360 * i / n
            q = prof
            if abs((a - gate + 180) % 360 - 180) < 44 and prof[-1][1] > H - 3:   # stays below the track
                q = [(r, min(y, H - 1.7 - .25 * (3 - j)), u) for j, (r, y, u) in enumerate(prof)]
            petal(a, w, q, c, e, g)
    return o + [lathe(0, .06, 0, [[9, 0], [21, 0], [20.4, .5], [9, .5]], '#176A4A', JADE, .4, seg=18)]

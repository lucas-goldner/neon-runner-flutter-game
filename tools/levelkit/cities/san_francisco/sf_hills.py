"""San Francisco: the hills themselves. The game's ground is flat; these parts
fill the slopes beside the track, send the side streets downhill, and line the
climbs with Victorian houses, flower beds and cable-car rails."""
import math
import random

import sf_route as r
from sf_kit import *  # noqa: F401,F403

at, yy, head, S = r.at, r.yy, r.head, r.S
# crossings: route distance, half width of the side street, sides it exists on
CROSS = [(S['pine'], 6), (S['california'], 8), (S['sacramento'], 6), (S['clay'], 6), (S['washington'], 6), (S['jackson'], 6), (S['pacific'], 6), (S['taylor'], 6), (S['jones'], 6),
         (S['chestnut'], 6), (S['francisco'], 6), (S['bay'], 8), (S['north_point'], 6)]
CREST_VIEW = (S['crest'] - 26, S['crest'] + 26)


def side(s, e, lat, y=None):
    """Frame at the edge of the track facing the lanes; e = 1 right, -1 left."""
    x, z = at(s, e * lat)
    return Frame(x, yy(s) if y is None else y, z, head(s) + 90 * e)


def gap(s, pad=0.0):
    return any(abs(s - c) < w + pad for c, w in CROSS)


def slopes():
    """Pavements at the height of the track and the flanks below them."""
    o = []
    a = 0.0
    while a < r.LENGTH:
        if yy(a) < .05:
            a += 4
            continue
        b = a
        while b < r.LENGTH and yy(b) >= .05:
            b += 4
        if a > S['bend'] - 40:
            b = S['bend'] + 45               # the foot of the bridge ramp
        n = max(2, int((b - a) / 11))
        ss = [max(0, a - 3) + (b + 3 - max(0, a - 3)) * i / n for i in range(n + 1)]
        for e in (-1, 1):
            rings = []
            for s in ss:
                y = yy(s)
                p, q = at(s, e * 6.93), at(s, e * 11.4)
                rings.append([(p[0], y - .02, p[1]), (q[0], y + .14, q[1]), (q[0], -.2, q[1]), (p[0], -.2, p[1])])
            o.append(loft(rings, '#3A3448', rough=.6))
        if a > S['bend'] - 40:
            break
        a = b
    return o


def side_streets():
    """Every crossing sends a street downhill on both sides, lamps and all."""
    o = []
    for i, (s, w) in enumerate(CROSS):
        y = yy(s)
        if y < 2:
            continue
        for e in (-1, 1):
            L = max(26.0, y / .15)
            p = [at(s - w, e * 6.9), at(s + w, e * 6.9)]
            d = at(s, e * (6.9 + 1)), at(s, e * 6.9)
            ux, uz = d[0][0] - d[1][0], d[0][1] - d[1][1]
            q = [(v[0] + ux * L, v[1] + uz * L) for v in p]
            o.append(loft([[(p[0][0], y, p[0][1]), (p[1][0], y, p[1][1]), (p[1][0], -.3, p[1][1]), (p[0][0], -.3, p[0][1])],
                           [(q[0][0], .05, q[0][1]), (q[1][0], .05, q[1][1]), (q[1][0], -.3, q[1][1]), (q[0][0], -.3, q[0][1])]], '#2C3048', '#5A4A72', .2))
            m = at(s, e * 6.9)
            for t in (.16, .55):   # lane dashes and lamps running down
                yb = y * (1 - t) + .12
                a = (m[0] + ux * L * t, yb, m[1] + uz * L * t)
                b = (m[0] + ux * L * (t + .1), y * (1 - t - .1) + .12, m[1] + uz * L * (t + .1))
                o.append(beam(a, b, .16, GOLD, GOLD, 1.1))
                for k in (0, 1):
                    c = (p[k][0] + ux * L * t, p[k][1] + uz * L * t)
                    o += [beam((c[0], yb - .3, c[1]), (c[0], yb + 4.2, c[1]), .14, INK), ball(c[0], yb + 4.5, c[1], .36, LAMP, LAMP, 2.4)]
    return o


# ------------------------------------------------------------- painted ladies
SCHEMES = [('#6FA8B8', '#7FD0E8', '#FFF0DC'), ('#D88A96', '#FF94A8', '#FFF0DC'), ('#9A86C8', '#B29CFF', '#FFE6C0'), ('#7CB89A', '#86ECC0', '#FFF0DC'), ('#E0B060', '#FFC868', '#FFF4E4'),
           ('#C86A58', '#FF7A5E', '#FFE6C0'), ('#E6D2B4', '#FFDCB0', '#C86A58'), ('#5E7EC0', '#7CA2FF', '#FFF0DC')]


def lady(f, w, h, k, rng, style=2):
    """A Victorian row house on a frame at its front wall: painted bay window
    over two floors, stoop, garage door. style 2 = gabled and trimmed, 1 =
    flat cornice, 0 = simple neighbour."""
    col, em, trim = SCHEMES[k % len(SCHEMES)]
    te = mix(trim, WARM, .3)
    skin = lambda pts, y0, y1, *r: f.loft([[(x, v, z) for x, z in pts] for v in (y0, y1)], *r, caps=False)
    col = mix(col, '#2A1E50', .3)
    o = [skin([(-w / 2 + .06, -3.8), (w / 2 - .06, -3.8), (w / 2 - .06, 0), (-w / 2 + .06, 0)], -2.6, h, col, em, .24)]
    bx = (.16 if k % 2 else -.16) * w
    bay = [(bx - w * .3, 0), (bx - w * .17, 1.05), (bx + w * .17, 1.05), (bx + w * .3, 0)]
    big = [(bx + (x - bx) * 1.05, z * 1.09) for x, z in bay]
    b0, x2 = 3.2, -bx * 2.05
    o.append(skin(bay, b0 - .5, h - .25, col, em, .36))
    fl = 2 if h < 11.5 else 3
    fh = (h - b0) / fl
    for i in range(fl):
        lit = rng.random() < .82
        y = b0 + i * fh
        o.append(skin(big, y + .45, y + fh * .78, '#B8642A' if lit else '#3A3460', '#FFB252' if lit else LAV, 1.12 if lit else .28))
        if style:
            o.append(f.prism([(x, z * 1.14) for x, z in big], y + fh * .8, y + fh * .8 + .2, trim, te, .85))
        if style == 2:                       # posts of the bay
            o += [f.beam((bx + q * w * .175, y + .4, 1.12), (bx + q * w * .175, y + fh * .8, 1.12), .16, trim, te, .85) for q in (-1, 1)]
        if style:                            # window beside the bay
            o += [f.panel(x2, y + .7, .02, w * .2, fh * .56, .14, '#B8642A', '#FFB252', .95 if rng.random() < .7 else .25)]
            if style == 2:
                o.append(f.panel(x2, y + .7 + fh * .56, .06, w * .28, .2, .3, trim, te, .85))
    # ground floor: door up a stoop, garage
    o += [f.panel(x2, .9, .04, 1.25, 2.3, .16, '#8A3A30', '#FFB060', .9), f.panel(bx, -.2, .05, 2.4, 2.4, .16, mix(trim, '#6A5A70', .45), te, .4)]
    if style:
        o.append(f.box(x2, -.4, .75, 1.7, .95, 1.5, trim, te, .35))
    if style == 2:
        o += [f.panel(x2, 3.2, .12, 1.8, .24, .5, trim, te, 1.0), f.panel(0, h - .35, .2, w - .05, .4, .8, trim, te, .95), f.gable(0, h, -1.0, w - .1, min(3.1, w * .42), 3.1, col, em, .3),
              f.beam((-w / 2, h + .05, .6), (0, h + min(3.1, w * .42) + .1, .6), .3, trim, te, 1.0), f.beam((w / 2, h + .05, .6), (0, h + min(3.1, w * .42) + .1, .6), .3, trim, te, 1.0),
              f.cyl(0, h + w * .13, .45, .62, .2, '#FFE2A8', LAMP, 1.5, seg=6, rot=[90, round(f.yaw, 1), 0])]
    else:
        o += [f.prism([(-w / 2, -.5), (w / 2, -.5), (w / 2, .75), (-w / 2, .75)], h, h + .9, trim, te, .8)]
    return o


def row(s0, s1, e, k0, w=7.0, style=2, rng=None, hmin=9.6, hmax=12.4, lat=10.1):
    """Houses stepping up or down the slope between two distances."""
    rng = rng or random.Random(k0)
    o, s, k = [], s0, k0
    while s + w <= s1:
        m = s + w / 2
        if not gap(m, w / 2 + 2.0):
            f = side(m, e, lat)
            o += lady(f, w, rng.uniform(hmin, hmax), k, rng, style)
            k += 1
        s += w
    return o


# ------------------------------------------------------------ crooked street
FLOWERS = ['#FF7FB6', '#A98BFF', '#FFD2E6', '#7FA8FF', '#FF9A6A', '#FFF0F4', '#D07BFF']


def crooked():
    """Red brick paving, clipped hedges and terraces of hydrangeas."""
    o, rng = [], random.Random(29)
    a, b = r.CROOK0 - 6, r.CROOK1 + 6
    ss = [v for v in r.deck_sections() if a - 2 < v < b + 2]
    n = len(ss) - 1
    ring = lambda s, l0, l1, y0, y1: [(*at(s, l0)[:1], yy(s) + y0, at(s, l0)[1]), (at(s, l1)[0], yy(s) + y0, at(s, l1)[1]), (at(s, l1)[0], yy(s) + y1, at(s, l1)[1]), (at(s, l0)[0], yy(s) + y1, at(s, l0)[1])]
    # brick bands with darker joints between them
    for i in range(n):
        o.append(loft([ring(ss[i], -6.4, 6.4, -.2, .08), ring(ss[i + 1], -6.4, 6.4, -.2, .08)], '#93402F' if i % 2 else '#7E3428', '#B84A36' if i % 2 else '#A03E30', .2, caps=False))
    ax = r._c0
    ux, uz = r.LU
    axis = lambda x, z: ((x - ax[0]) * ux + (z - ax[1]) * uz, (x - ax[0]) * -uz + (z - ax[1]) * ux)
    for e in (-1, 1):
        o.append(loft([ring(s, e * 7.3, e * 8.1, -.3, .85) for s in ss], '#2A6A58', '#3FA080', .3))
        o.append(loft([ring(s, e * 7.4, e * 7.55, .85, .95) for s in ss], MINT, MINT, 1.0, caps=False))
        # beds: rows of blossom outside the hedge, deepest inside the bends
        s = a + 2
        while s < b - 2:
            y = yy(s)
            for j, lat in enumerate((9.9, 12.1, 14.6, 17.4, 20.6)):
                x, z = at(s + rng.uniform(-.7, .7), e * (lat + rng.uniform(-.3, .3)))
                t, d = axis(x, z)
                if abs(d - 10) > 20.4 or (j > 1 and rng.random() < .2):
                    continue
                rr = rng.uniform(1.2, 1.85)
                if any(math.dist((x, z), at(q)) < 8.15 + rr for q in range(int(max(a, s - 70)), int(min(b, s + 70)), 4)):
                    continue
                c = FLOWERS[int((t / 9 + j * 1.7 + (3 if e > 0 else 0)) % 7)]
                o.append(bush(x, y + .1 + .1 * j, z, rr, c, rng.uniform(.5, .8)))
            s += 5.2
        # soil and lawn under the beds
        o.append(loft([[(*at(s, e * 8.0)[:1], yy(s) + .25, at(s, e * 8.0)[1]), (at(s, e * 15)[0], yy(s) + .4, at(s, e * 15)[1]), (at(s, e * 15)[0], -.1, at(s, e * 15)[1]), (at(s, e * 8.0)[0], -.1, at(s, e * 8.0)[1])] for s in ss[::2]], '#2A5A50', '#2E7A64', .22))
    return o


def terrace():
    """Look-out garden west of the crest: the hill falls away to the bay."""
    o, rng = [], random.Random(14)
    c = S['crest']
    ss = [c - 16 + 8 * i for i in range(15)]
    rings = []
    for s in ss:
        y = yy(s)
        rings.append([(*(q := at(s, -l))[:1], max(.1, h), q[1]) for l, h in ((11.3, y - .1), (30, y - 1.0), (62, y - 9), (112, y - 24))] + [(*(q := at(s, -l))[:1], -.2, q[1]) for l in (112, 11.3)])
    o.append(loft(rings, '#24463E', '#2E6A58', .2))
    top = lambda s, l: yy(s) - .1 - (l - 11.3) * .05 if l < 30 else (yy(s) - 1 - (l - 30) * .25 if l < 62 else yy(s) - 9 - (l - 62) * .3)
    P = [at(s, -24) for s in ss[1:13]]       # path rail with lamps
    o.append(tube([(p[0], top(s, 24) + 1.1, p[1]) for p, s in zip(P, ss[1:])], .16, ORANGE, ORANGE, 1.3, n=3))
    for p, s in zip(P, ss[1:]):
        o.append(beam((p[0], top(s, 24), p[1]), (p[0], top(s, 24) + 1.1, p[1]), .12, STEEL, FLAME, .8))
    for i in range(0, 12, 3):
        s = ss[1 + i]
        x, z = at(s, -17)
        o += [beam((x, top(s, 17), z), (x, top(s, 17) + 4.6, z), .16, INK), ball(x, top(s, 17) + 4.8, z, .4, LAMP, LAMP, 2.4)]
    for i in range(30):                      # beds near the street, trees below
        s, l = c - 10 + rng.random() * 100, rng.choice((12.6, 13.8, 15.2))
        x, z = at(s, -l)
        o.append(bush(x, top(s, l), z, rng.uniform(.7, 1.15), FLOWERS[int(s / 14) % 7], rng.uniform(.5, .8)))
    for i in range(20):
        s, l = c - 12 + rng.random() * 104, rng.uniform(52, 104)
        x, z = at(s, -l)
        q = rng.uniform(3.4, 5.2)
        o.append(leaf(x, top(s, l) + q * .75, z, (q, q * .85, q), rng.random(), seg=5, rings=3))
    return o


def crooked_houses():
    """Simple Victorians along both sides of the flower street."""
    o, rng, k = [], random.Random(77), 0
    ax, (ux, uz) = r._c0, r.LU
    ang = math.degrees(math.atan2(-uz, ux))  # yaw that looks right of the axis
    for e in (-1, 1):
        t, d = -4.0, 10 + 21.4 * e          # the track swings 0..20 m to the right
        while t < 236:
            w = rng.uniform(8.2, 9.6)
            x, z = ax[0] + ux * (t + w / 2) - uz * d, ax[1] + uz * (t + w / 2) + ux * d
            y = yy(r.where(x, z, r.CROOK0 - 60, S['crest'] - 6)) - .4
            back = math.degrees(math.atan2(uz * e, -ux * e))
            o += lady(Frame(x, y, z, back), w, rng.uniform(9.5, 12.5), k * 3 + (1 if e > 0 else 0), rng, 1 if k % 3 == 0 else 0)
            t += w
            k += 1
    return o


def garden_trees():
    o, rng = [], random.Random(4)
    for s in range(int(r.CROOK0), int(r.CROOK1), 22):
        for e in (-1, 1):
            x, z = at(s, e * 9.0)
            d = (x - r._c0[0]) * -r.LU[1] + (z - r._c0[1]) * r.LU[0]
            if abs(d - 10) > 19 or any(math.dist((x, z), at(q)) < 8.4 for q in range(s - 60, s + 60, 4)):
                continue
            y = yy(s)
            o += [beam((x, y, z), (x, y + 3.4, z), .3, '#6A4A3A'), leaf(x, y + 4.6, z, 2.1, rng.random(), rings=3)]
    return o


# ---------------------------------------------------------- the cable-car line
def cable_line(s0, s1):
    """Two tracks in the tarmac; the cable hums with light in its slot."""
    o = []
    ss = [v for v in r.deck_sections() if s0 < v < s1][::2]

    def rib(l, w, col, g):
        rings = []
        for s in ss:
            y, p, q = yy(s), at(s, l - w / 2), at(s, l + w / 2)
            rings.append([(p[0], y + .06, p[1]), (q[0], y + .06, q[1]), ((p[0] + q[0]) / 2, y - .1, (p[1] + q[1]) / 2)])
        o.append(loft(rings, col, col, g, caps=False))
    for m in (-3.6, 3.6):
        rib(m - .62, .11, '#C8CCE0', .55)
        rib(m + .62, .11, '#C8CCE0', .55)
        rib(m, .09, GOLD, 1.5)
    return o


def tilted(parts, deg):
    """Pitches a whole model about its origin (+ = nose down) by turning every
    part; parts that are already turned stay as they are."""
    o, c, k = [], math.cos(math.radians(deg)), math.sin(math.radians(deg))
    for p in parts:
        q = dict(p)
        if 'rot' in q:
            x, y, z = q['pos']
            q['pos'] = [x, round(y * c - z * k, 3), round(y * k + z * c, 3)]
        else:
            q.update(rot=[round(deg, 2), 0, 0], pivot=[0, 0, 0])
            if 'repeat' in q:
                x, y, z = q['repeat']['step']
                q['repeat'] = dict(n=q['repeat']['n'], step=[x, round(y * c - z * k, 3), round(y * k + z * c, 3)])
        o.append(q)
    return o

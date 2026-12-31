"""Long Street, Greenmarket Square, flower sellers, garden, carnival, Bo-Kaap."""
import math

from ct_prims import *  # noqa: F401,F403
from ct_prims import (BEADS, BLUE, CREAM, LIME, ORANGE, PINK, RED, SUN, TURQ, VIOLET, WARM, WHITE, arch, ball, beam, box, cyl, gable, lathe, loft, mix, poly, prism, put, rep,
                      rnd, torus)

HOUSE = ['#A6E22E', '#FF4F98', '#18CFC8', '#FF8A2B', '#FFD23B', '#8E6BFF', '#FF6250', '#3FA2FF', '#F4F0E6', '#35C98A']


# --------------------------------------------------------------- Long Street
def verandas(T, s0, s1):
    """Two-storey Victorian verandas with cast-iron lace over the pavements."""
    o = []
    for e in (-1, 1):
        s, i = s0 + (5 if e > 0 else 0), 0
        while s < s1:
            L = 13.2 + 3.4 * rnd(i, e + 2)
            iron = ['#EADFD2', TURQ, '#EADFD2', PINK, LIME, '#D8E4EA', '#FFC46A', VIOLET][int(rnd(i, e + 4) * 8)]
            glow = mix(iron, ORANGE, .35)
            pale = .42 if iron[1] in 'ED' else .8       # white iron would burn out
            yaw = T.head(s + L / 2)
            P = lambda f, lat: T.at(s + f, e * lat)
            n = 3
            for k in range(n + 1):
                x, z = P(.3 + (L - .6) * k / n, 7.35)
                o.append(box(x, 0, z, .17, 8.3, .17, iron, glow, .7 * pale, yaw=yaw))
            x, z = P(L / 2, 8.75)
            o += [box(x, 3.75, z, 3.0, .26, L - .1, mix(iron, '#403050', .5), glow, .3, yaw=yaw)]
            xf, zf = P(L / 2, 7.3)
            o += [box(xf, 3.72, zf, .2, .3, L - .1, iron, glow, 1.15 * pale, yaw=yaw), box(xf, 4.95, zf, .12, .1, L - .1, iron, glow, 1.2 * pale, yaw=yaw), box(xf, 8.2, zf, .22, .22, L - .1, iron, glow, 1.2 * pale, yaw=yaw)]
            w = (L - .6) / n
            for k in range(n):
                x, z = P(.3 + w * (k + .5), 7.32)      # lace arches above, a lace fringe below, crossed railings
                o.append(arch(x, 7.25, z, w, .95, .07, w * .84, .66, iron, glow, pale, yaw=yaw + 90, seg=2))
                a, b = P(.3 + w * k, 7.32), P(.3 + w * (k + 1), 7.32)
                o.append(beam((a[0], 4.05 + .87 * (k % 2), a[1]), (b[0], 4.92 - .87 * (k % 2), b[1]), .09, iron, glow, pale))
                for q in (.5,):
                    x, z = P(.3 + w * (k + q), 7.32)
                    o.append(gable(x, 3.72, z, w, -.8, .07, iron, glow, pale, yaw=yaw + 90))
            # striped tin roof, sloping to the street
            for k in range(2):
                a, b = P(L * (k + .5) / 2, 7.2), P(L * (k + .5) / 2, 10.3)
                c = (iron if pale > .5 else '#E8553A') if k % 2 else '#F4EADC'
                hx, hz = T.rt.at(s + L / 2)[1]
                q = L / 4
                o.append(loft([[(a[0] - hx * q, 8.4, a[1] - hz * q), (a[0] + hx * q, 8.4, a[1] + hz * q), (a[0] + hx * q, 8.55, a[1] + hz * q), (a[0] - hx * q, 8.55, a[1] - hz * q)],
                               [(b[0] - hx * q, 9.5, b[1] - hz * q), (b[0] + hx * q, 9.5, b[1] + hz * q), (b[0] + hx * q, 9.7, b[1] + hz * q), (b[0] - hx * q, 9.7, b[1] - hz * q)]], c, mix(c, '#FF8A50', .3), .4))
            x, z = P(L / 2, 8.6)
            o.append(box(x, 3.45, z, .5, .2, L * .6, WARM, WARM, 2.0, yaw=yaw))
            s += L + .5
            i += 1
    return o


# --------------------------------------------------------------------- market
def stall(col, k):
    """Market stall, front = +z: striped canopy, table, beadwork or drums."""
    o = []
    for x in (-1.7, 1.7):
        o.append(box(x, 0, 1.0, .12, 2.7, .12, WHITE, WARM, .5))
    for j in range(4):
        o.append(loft([[(-2.1 + 1.05 * j, 2.55, 1.5), (-1.05 + 1.05 * j, 2.55, 1.5), (-1.05 + 1.05 * j, 2.63, 1.5), (-2.1 + 1.05 * j, 2.63, 1.5)],
                       [(-2.1 + 1.05 * j, 3.3, -1.2), (-1.05 + 1.05 * j, 3.3, -1.2), (-1.05 + 1.05 * j, 3.38, -1.2), (-2.1 + 1.05 * j, 3.38, -1.2)]], col if j % 2 else WHITE, col if j % 2 else '#FFE6CC', .8))
    o += [box(0, 0, .1, 3.6, 1.0, 1.5, mix(col, '#2A2040', .6), col, .35), box(0, 1.0, .1, 3.7, .08, 1.6, col, col, 1.3), box(0, 2.45, 0, 2.6, .1, .12, WARM, WARM, 2.6)]
    if k % 3 == 0:
        for j in range(3):
            c = BEADS[(k + j) % 8]
            o.append(torus(-1.1 + 1.1 * j, 1.62, .3, .42, .12, c, c, 1.3, seg=6, sides=3))
    elif k % 3 == 1:
        for j in range(2):
            c = BEADS[(k + j * 3) % 8]
            o += [lathe(-.8 + 1.6 * j, 1.05, .1, [[.3, 0], [.2, .4], [.45, .8], [.46, 1.1]], mix(c, '#7A4630', .4), c, .8, seg=6), torus(-.8 + 1.6 * j, 2.1, .1, .47, .05, CREAM, '#FFE9C8', 1.8, axis='y', seg=6, sides=3)]
    else:
        for j in range(3):
            c = BEADS[(k + j * 3) % 8]
            o.append(cyl(-1.1 + 1.1 * j, 1.08, .1, .26, .5, mix(c, '#5A3A2A', .4), c, .8, top=.46, seg=6))
    return o


def djembe(col, seg=10):
    """Goblet drum, 3 m high at scale 1."""
    return [lathe(0, 0, 0, [[.78, 0], [.6, .5], [.52, 1.0], [.72, 1.45], [1.1, 1.95], [1.22, 2.5], [1.2, 2.9]], '#7A4630', mix(col, '#7A4630', .5), .55, seg=seg), cyl(0, 2.9, 0, 1.2, .1, '#FFE9C8', '#FFDFB0', 1.7, seg=seg),
            torus(0, 2.82, 0, 1.24, .09, col, col, 1.6, axis='y', seg=seg, sides=3), torus(0, 1.75, 0, 1.0, .08, col, col, 1.4, axis='y', seg=seg, sides=3), torus(0, .12, 0, .8, .1, col, col, 1.3, axis='y', seg=seg, sides=3)]


def drum_gate():
    """Two giant drums carry a beam hung with lanterns and calabashes."""
    o = put(djembe(TURQ, 11), 8.9, 0, 0, 0, 1.75) + put(djembe(PINK, 11), -8.9, 0, 0, 0, 1.75)
    for e in (-1, 1):
        o.append(beam((e * 8.9, 5.2, 0), (e * 7.4, 11.4, 0), .5, '#C8834A', ORANGE, .8))
    P = [(-7.4 + 14.8 * i / 8, 11.4 + 1.6 * math.sin(math.pi * i / 8), 0) for i in range(9)]
    o += poly(P, .55, '#C8834A', ORANGE, 1.0)
    for i in range(7):
        x = -5.4 + 1.8 * i
        y = 11.6 + 1.5 * math.sin(math.pi * (i + 1) / 8)
        c = BEADS[i % 8]
        d = 1.2 + .8 * (i % 2)
        o += [beam((x, y, 0), (x, y - d, 0), .06, WHITE, WARM, .9), cyl(x, y - d - 1.25, 0, .42, 1.25, c, c, 1.3, top=.7, seg=7), cyl(x, y - d, 0, .7, .08, CREAM, '#FFE9C8', 1.8, seg=7)]
    for i in range(8):
        o.append(gable(-7 + 2 * i, 11.6 + 1.55 * math.sin(math.pi * (i + .5) / 8), 0, 1.5, 1.4, .25, BEADS[(i * 3) % 8], BEADS[(i * 3) % 8], 1.25))
    return o


def market(T, s0, s1):
    """Rows of stalls on both sides of the cobbled square, bulbs above."""
    o = []
    cols = [ORANGE, TURQ, PINK, LIME, SUN, VIOLET]
    s, i = s0, 0
    while s < s1:
        for e in (-1, 1):
            x, z = T.at(s + (2.3 if e > 0 else 0), e * 8.9)
            o += put(stall(cols[(i * 2 + (e > 0)) % 6], i + (e > 0)), x, 0, z, T.head(s) + (-90 if e < 0 else 90))
        s += 8.8
        i += 1
    k, s = 0, s0 + 4
    while s < s1 - 6:
        a, b = T.at(s, -7.9), T.at(s + (6 if k % 2 else -6), 7.9)
        for q in (a, b):
            o.append(box(q[0], 0, q[1], .14, 9.6, .14, '#40385A', WARM, .3))
        for j in range(9):
            t = (j + .5) / 9
            o.append(box(a[0] + (b[0] - a[0]) * t, 9.5 - 1.5 * math.sin(math.pi * t), a[1] + (b[1] - a[1]) * t, .42, .5, .42, BEADS[(j + k) % 8], BEADS[(j + k) % 8], 2.0))
        o.append(beam((a[0], 9.6, a[1]), (b[0], 9.6, b[1]), .05, '#8A7AA0', WARM, .5))
        s += 16
        k += 1
    return o


# -------------------------------------------------------------------- flowers
def protea(col=PINK, tip='#FFE0EC', heart='#FFF0D8', n=7):
    """King protea lamp, about 2.6 m across at scale 1, on y = 0."""
    o = []

    def petal(a, r0, r1, y0, y1, w, c, em, g):
        cs, sn = math.cos(a), math.sin(a)
        ring = lambda d, y, h: [(cs * d - sn * h, y, sn * d + cs * h), (cs * (d + .06), y - .05, sn * (d + .06)), (cs * d + sn * h, y, sn * d - cs * h)]
        return loft([ring(r0, y0, w * .55), ring((r0 + r1) * .55, y0 + (y1 - y0) * .55, w), ring(r1, y1, .03)], c, em, g, caps=False)
    for k in range(n):
        a = 2 * math.pi * k / n
        o.append(petal(a, .35, 1.42, .15, 1.25, .30, mix(col, tip, .15), col, .95))
        o.append(petal(a + math.pi / n, .30, .98, .3, 1.75, .26, mix(col, tip, .45), mix(col, tip, .4), 1.1))
    o += [ball(0, .85, 0, [.55, .85, .55], heart, heart, 1.5, seg=6, rings=4)]
    return o


def protea_lamp(h, k, col, yaw=0):
    """Giant protea on a leafy stem, `h` metres high."""
    o = [cyl(0, 0, 0, .2 * k, h, '#3E9A8A', '#2F9A7A', .7, top=.14 * k, seg=6)]
    for j in range(3):
        a = j * 2.4
        y = h * (.36 + .18 * j)
        c, s = math.cos(a), math.sin(a)
        o.append(loft([[(c * .1, y, s * .1), (c * .1 + s * .02, y + .05, s * .1), (c * .1, y + .1, s * .1)], [(c * .7 * k - s * .3 * k, y + .5 * k, s * .7 * k + c * .3 * k), (c * .75 * k, y + .55 * k, s * .75 * k), (c * .7 * k + s * .3 * k, y + .5 * k, s * .7 * k - c * .3 * k)],
                       [(c * 1.3 * k, y + 1.1 * k, s * 1.3 * k), (c * 1.31 * k, y + 1.1 * k, s * 1.3 * k), (c * 1.3 * k, y + 1.11 * k, s * 1.31 * k)]], '#3EB08A', '#2FA07A', .8, caps=False))
    return o + put(protea(col), 0, h, 0, yaw, k)


def protea_gate(k=0):
    """Two giant proteas lean over the track and touch above it."""
    o = []
    for e in (-1, 1):
        c = [PINK, ORANGE, SUN, '#FF7FB0'][(k * 2 + (e > 0)) % 4]
        P = [(e * 8.7, -14, 0), (e * 8.9, 2, 0), (e * 8.6, 6, 0), (e * 7.2, 9.4, 0), (e * 5.4, 11.2, 0)]
        o += poly(P, .42, '#3E9A8A', '#2F9A7A', .8)
        o += put([dict(q) for q in protea(c)], e * 4.9, 11.0, 0, 0, 2.5)
        o += [gable(e * 9.2, 3.2, 0, 1.1, 3.6, .2, '#3EB08A', '#2FA07A', .8, rot=[0, 0, -e * 28], pivot=[e * 9, 3.2, 0]), gable(e * 8.2, 6.6, 0, .9, 3.0, .2, '#3EB08A', '#2FA07A', .8, rot=[0, 0, -e * 60], pivot=[e * 8.4, 6.6, 0])]
    return o


def flower_market(T, s0, s1):
    """Flower sellers: tiers of buckets, big sunshades, a tunnel of blooms."""
    o = []
    s, i = s0, 0
    cols = [PINK, SUN, ORANGE, RED, WHITE, VIOLET]
    while s < s1:
        for e in (-1, 1):
            yaw = T.head(s)
            c = cols[(i + (e > 0) * 3) % 6]
            x, z = T.at(s, e * 9.6)
            o += [cyl(x, 0, z, .08, 3.6, WHITE, WARM, .7, seg=4), cyl(x, 3.0, z, 2.7, .95, c, c, .75, top=.05, seg=8)]
            for lv in range(2):
                x, z = T.at(s, e * (7.6 + .95 * lv))
                o.append(box(x, 0, z, .85, .7 + .6 * lv, 5.0, '#5A4468', c, .45, yaw=yaw))
                for j in range(3):
                    x, z = T.at(s - 1.65 + 1.65 * j, e * (7.6 + .95 * lv))
                    q = cols[(i * 3 + j + lv * 2) % 6]
                    o.append(ball(x, .75 + .6 * lv, z, [.74, .75, .74], q, q, 1.05, seg=6, rings=2, half=True))
        s += 7.9
        i += 1
    return o


def flower_arch(k=0):
    """Hoop of blooms over the track."""
    o = []
    cols = [PINK, '#FFE0EC', ORANGE, SUN, PINK, WHITE]
    P = []
    for j in range(15):
        a = math.radians(-20 + 220 * j / 14)
        P.append((8.2 * math.cos(a), 2.9 + 7.6 * math.sin(a), 0))
    o += poly(P, .4, '#3E9A7A', '#2F9A70', .8)
    for j, p in enumerate(P):
        c = cols[(j + k) % 6]
        o.append(ball(p[0], p[1], p[2], [.95, .85, .85] if j % 2 else [.7, .65, .7], c, c, 1.0, seg=6, rings=3))
    return o


# --------------------------------------------------------------------- garden
def oak(h, k):
    """Old oak: thick crooked trunk and a wide crown (green = foliage shader)."""
    o = [cyl(0, 0, 0, .75, h * .42, '#6A5048', '#8A5A48', .35, top=.42, seg=5)]
    for j in range(2):
        a = 2.6 * j + k
        o.append(beam((0, h * .36, 0), (math.cos(a) * h * .26, h * .66, math.sin(a) * h * .26), .42, '#6A5048', '#8A5A48', .35))
    for j in range(3):
        a = 2 * math.pi * j / 3 + k * 1.7
        d = h * .19
        o.append(ball(math.cos(a) * d, h * (.70 + .16 * rnd(k, j)), math.sin(a) * d, [h * .31, h * .22, h * .31], '#2F8A3E', '#1F6A34', .3, seg=8, rings=4))
    return o


def garden(T, s0, s1):
    """Avenue of oaks, small lamps in the grass, white railings, squirrels."""
    o = []
    s, i = s0, 0
    while s < s1:
        for e in (-1, 1):
            x, z = T.at(s + (8 if e > 0 else 0), e * (10.6 + 1.6 * rnd(i, e + 3)))
            o += put(oak(13 + 4 * rnd(i, e + 5), i * 2 + (e > 0)), x, 0, z, 0)
        s += 19
        i += 1
    s, i = s0 - 4, 0
    while s < s1:
        for e in (-1, 1):
            x, z = T.at(s, e * 7.15)
            c = ORANGE if i % 4 else LIME
            o.append(box(x, 0, z, .26, .8, .26, mix(c, WARM, .4), c, 1.2))
            if i % 9 == 2:
                o += put(squirrel(), *_xz(T, s + 1.5, e * 7.6), T.head(s) + e * -90, 1.0)
        s += 6
        i += 1
    return o


def _xz(T, s, lat, y=0.0):
    x, z = T.at(s, lat)
    return x, y, z


def squirrel():
    """Lamp in the shape of a sitting squirrel, 1.1 m high."""
    c, e = '#FFB060', '#FF9A48'
    return [ball(0, .34, 0, [.24, .34, .28], c, e, 1.3, seg=6, rings=4), ball(0, .78, .12, [.18, .17, .22], c, e, 1.4, seg=6, rings=4), ball(0, .5, -.34, [.13, .46, .2], '#FFD09A', '#FFC07A', 1.6, seg=6, rings=4),
            ball(0, .98, -.46, [.13, .18, .22], '#FFD09A', '#FFC07A', 1.7, seg=6, rings=3), box(-.09, .93, .1, .07, .16, .06, c, e, 1.4), box(.09, .93, .1, .07, .16, .06, c, e, 1.4)]


def pergola(T, s0, s1):
    """White rose tunnel through the garden."""
    o = []
    s, i = s0, 0
    while s <= s1:
        x, z = T.at(s)
        yaw = T.head(s)
        o += put([p for p in _hoop(i)], x, 0, z, yaw)
        s += 10.3
        i += 1
    for lat, y in ((-7.9, 5.6), (7.9, 5.6), (-4.4, 9.6), (4.4, 9.6)):
        P = [T.at(s0 + (s1 - s0) * j / 6, lat) for j in range(7)]
        o += poly([(a, y, b) for a, b in P], .16, WHITE, '#FFE6D2', .9)
    return o


def _hoop(k):
    P = [(-8.0, 0, 0), (-8.0, 5.0, 0), (-6.6, 8.3, 0), (-2.8, 10.2, 0), (2.8, 10.2, 0), (6.6, 8.3, 0), (8.0, 5.0, 0), (8.0, 0, 0)]
    o = poly(P, .24, WHITE, '#FFE6D2', 1.0)
    for j, t in enumerate(((-8.1, 1.6), (-8.1, 3.8), (-7.6, 6.5), (-5.0, 9.4), (-1.3, 10.5), (2.1, 10.5), (5.7, 9.0), (7.7, 6.2), (8.1, 3.4), (8.1, 1.2))):
        c = [PINK, '#FF8FB4', WHITE, ORANGE][(j + k) % 4]
        o.append(ball(t[0], t[1], .15 * (-1) ** j, .7 + .25 * ((j + k) % 3 == 0), c, c, 1.0, seg=6, rings=3))
    return o


# ------------------------------------------------------------------- carnival
def carnival(T, s0, s1):
    """New Year carnival: a sky of satin sunshades and pennants."""
    o = []
    cols = [RED, SUN, TURQ, WHITE, VIOLET, ORANGE, LIME, PINK, BLUE]
    s, i = s0, 0
    while s < s1:
        lats = (-6.6, -2.2, 2.2, 6.6) if i % 2 else (-4.4, 0, 4.4)
        for j, lat in enumerate(lats):
            x, z = T.at(s + 1.2 * rnd(i, j), lat)
            y = 8.4 + 1.5 * rnd(i, j, 4)
            c = cols[(i * 2 + j * 3) % 9]
            r0 = 1.55 + .35 * rnd(i, j, 6)
            o.append(cyl(x, y, z, r0, .75, c, c, .95, top=.06, seg=8))
        a, b = T.at(s, -9.6), T.at(s, 9.6)
        o.append(beam((a[0], 10.6, a[1]), (b[0], 10.6, b[1]), .06, '#A89AC0', WARM, .7))
        s += 6.6
        i += 1
    return o


def banjo(col=SUN):
    """Giant carnival banjo of light, 9 m tall, standing."""
    o = [cyl(0, 2.3, -.35, 2.2, .7, '#E8C8A0', '#FFB870', .5, seg=12, rot=[90, 0, 0], pivot=[0, 2.3, 0]), torus(0, 2.3, 0, 2.25, .24, col, col, 1.6, seg=14, sides=3), box(0, 4.4, 0, .62, 4.6, .3, '#8A4A3A', ORANGE, .8), box(0, 9.0, 0, .95, 1.2, .3, col, col, 1.2)]
    for x in (-.18, 0, .18):
        o.append(beam((x, 1.2, .42), (x, 9.6, .3), .05, WHITE, WHITE, 1.8))
    for y in (5.2, 6.0, 6.8, 7.6, 8.4):
        o.append(box(0, y, .17, .64, .08, .08, WHITE, WHITE, 1.4))
    return o


# -------------------------------------------------------------------- Bo-Kaap
def cape_house(w, d, h, base, col, k):
    """Flat-roofed Cape town house, front = +z, on its stone terrace."""
    o = [box(0, h, 0, w, .5, d + .3, '#F2E8E0', '#FFC8A8', .4), box(0, 0, 0, w - .1, h, d, col, col, .42)]
    if base > .2:
        o.append(box(0, -base, 0, w, base, d + .1, '#8A6A62', '#A8604A', .35))
    # stepped or pointed parapet, door up the steps, sash windows
    o.append(gable(0, h + .5, d / 2 - .1, w * .7, 1.0, .3, '#F2E8E0', '#FFC8A8', .4) if k % 3 == 1 else box(0, h + .5, d / 2 - .1, w * (.4 if k % 3 else .74), .6, .3, '#F2E8E0', '#FFC8A8', .4))
    dc = HOUSE[(k * 3 + 4) % len(HOUSE)]
    x0 = (-w * .3, 0, w * .3)[k % 3]
    o += [box(x0, .4, d / 2 + .04, 1.2, 2.6, .12, dc, dc, .9), box(x0, 3.0, d / 2 + .05, 1.4, .7, .12, '#FFD08A', '#FFA040', 1.3), box(x0, 0, d / 2 + .7, 1.9, .4, 1.4, '#C8A89A', '#FFB080', .45)]
    for x in (-w * .3, 0, w * .3):
        if abs(x - x0) > .5:
            o.append(box(x, 1.4, d / 2 + .05, 1.3, 1.8, .14, '#FFD08A', '#FFA040', .95))
    return o


def bokaap_row(T, s0, s1, hill, skip=()):
    """Fronts stepping up the lane on both sides, one colour each."""
    o = []
    for e in (-1, 1):
        s, i = s0 + (3 if e > 0 else 0), int(e > 0) * 4
        while s < s1:
            w = 9.6 + 2.6 * rnd(i, e + 3)
            y = T.y(s)
            up = T.y(min(T.len, s + w))
            if not any(a < s < b and (g == e or g == 0) for a, b, g in skip):
                x, z = T.at(s + w / 2, e * 12.1)
                base = max(y, up) + .1
                h = 5.6 + 1.5 * rnd(i, e + 7) + (2.6 if rnd(i, 9) > .78 else 0)
                c = HOUSE[(i * 3 + (2 if e > 0 else 0)) % len(HOUSE)]
                o += put(cape_house(w, 6.0, h, base, c, i), x, base, z, T.head(s + w / 2) + (-90 if e < 0 else 90))
            s += w + .15
            i += 1
    return o


def steps(T, s0, s1):
    """Lamp posts of coloured glass along the parapets of the climb."""
    o = []
    s, i = s0, 0
    while s < s1:
        for e in (-1, 1):
            x, z = T.at(s, e * 7.35)
            y = T.y(s)
            c = HOUSE[(i * 2 + (e > 0)) % 8]
            o += [box(x, y, z, .12, 2.5, .12, '#5A4A5E', WARM, .5), box(x, y + 2.5, z, .5, .75, .5, c, c, 1.9)]
        s += 25
        i += 1
    return o


def prayer_house():
    """Small white hillside mosque, softly lit, seen from the terrace."""
    o = [box(0, 0, 0, 13, 7, 11, '#EAF4EC', '#FFE6CC', .55), box(0, 7, 0, 13.4, .5, 11.4, '#4FC8A0', '#3FC8A0', 1.2), lathe(0, 7.5, 0, [[3.4, 0], [3.7, 1.1], [3.2, 2.6], [1.7, 4.0], [.15, 5.2]], '#6FE0C0', '#3FC8A0', .8, seg=12),
         cyl(-7.6, 0, 3, 1.05, 15, '#F4F8F2', '#FFE6CC', .7, top=.9, seg=8), cyl(-7.6, 15, 3, 1.7, .5, '#4FC8A0', '#3FC8A0', 1.3, seg=8), cyl(-7.6, 15.5, 3, .8, 2.8, '#F4F8F2', WARM, 1.2, seg=8), cyl(-7.6, 18.3, 3, 1.05, 2.8, '#6FE0C0', '#3FC8A0', 1.0, top=.05, seg=8)]
    for x in (-4, -1.4, 1.4, 4):
        o.append(box(x, 1.8, 5.55, 1.3, 3.4, .1, WARM, WARM, 1.5))
    return o


def pin_oakless(h):
    """Umbrella pine for Signal Hill."""
    return [cyl(0, 0, 0, .3, h * .8, '#6A5048', '#A06048', .4, top=.2, seg=5), ball(0, h * .9, 0, [h * .38, h * .13, h * .38], '#2F8A3E', '#1F6A34', .3, seg=8, rings=4), ball(h * .16, h * .8, h * .1, [h * .24, h * .1, h * .24], '#2F8A3E', '#1F6A34', .3, seg=7, rings=4)]


def terrace(T):
    """Rim of the finish: a beaded necklace, two great proteas, benches."""
    o = []
    s, y, yaw = T.len, T.y(T.len), T.head(T.len)
    for k in range(27):
        a = math.radians(-130 + 260 * k / 26)
        x, z = T.at(s, 9.4 * math.sin(a), 9.4 * math.cos(a) + 1.5)
        c = BEADS[k % 8]
        o.append(ball(x, y - .5, z, .62, mix(c, WHITE, .1), c, 1.3, seg=6, rings=4))
    x, z = T.at(s, 0, 1.5)
    o += [cyl(x, y - 2.4, z, 9.3, 1.5, '#8A6A62', '#A8604A', .4, top=9.7, seg=24), cyl(x, 0, z, 6.0, y - 2.4, '#7A5E5E', '#8A4E4A', .35, top=8.6, seg=14)]
    return o

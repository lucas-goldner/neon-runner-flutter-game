"""Waterfront, container yard, unfinished freeway and the bridge of beads."""
import math

from ct_prims import *  # noqa: F401,F403
from ct_prims import (BEADS, BLUE, CREAM, LIME, ORANGE, PINK, RED, SUN, TURQ, VIOLET, WARM, WHITE, arch, ball, beam, box, cyl, gable, lathe, loft, mix, poly, prism, put, rep,
                      rnd, torus)

BRICK, BRICK_E = '#D2452F', '#C2301C'
STONE, STONE_E = '#F2E6D2', '#FFDFB8'
IRON = '#2B3350'


def clock_tower():
    """Red octagonal Victorian harbour tower, half as big again as the real one."""
    o = [cyl(0, 0, 0, 5.4, 1.2, '#8E8A94', '#FFC890', .25, seg=8), cyl(0, 1.2, 0, 4.7, 7.6, BRICK, BRICK_E, .55, seg=8), cyl(0, 8.8, 0, 5.1, .55, STONE, STONE_E, .6, seg=8),
         cyl(0, 9.35, 0, 4.4, 7.6, BRICK, BRICK_E, .6, seg=8), cyl(0, 16.95, 0, 4.9, .55, STONE, STONE_E, .6, seg=8), cyl(0, 17.5, 0, 4.3, 7.4, BRICK, BRICK_E, .7, seg=8),
         cyl(0, 24.9, 0, 5.2, .7, STONE, STONE_E, .6, seg=8), cyl(0, 25.6, 0, 3.2, 4.0, '#FFDFA8', WARM, 1.5, seg=8), cyl(0, 29.6, 0, 4.3, .5, STONE, STONE_E, .6, seg=8),
         cyl(0, 30.1, 0, 4.0, 8.6, '#5A4A66', '#8A4E7A', .5, top=.25, seg=8), cyl(0, 38.7, 0, .14, 4.2, WHITE, WARM, 1.6, seg=5), ball(0, 39.6, 0, .55, SUN, SUN, 1.8, seg=6, rings=4)]
    for k in range(8):
        a = math.radians(45 * k)
        c, s = math.cos(a), math.sin(a)
        yaw = 90 - 45 * k
        # white corner stones, tall gothic windows, belfry columns, pinnacles
        for y, h, d in ((1.2, 7.6, 4.75), (9.35, 7.6, 4.45), (17.5, 7.4, 4.35)):
            o.append(box(c * d, y, s * d, .5, h, .5, STONE, STONE_E, .5, yaw=yaw))
        b = math.radians(45 * k + 22.5)
        cb, sb, yb = math.cos(b), math.sin(b), 90 - 45 * k - 22.5
        for y, h, d in ((3.4, 3.4, 4.42), (11.2, 3.6, 4.14)):
            o += [box(cb * d, y, sb * d, 1.2, h, .2, WARM, WARM, 1.7, yaw=yb), gable(cb * d, y + h, sb * d, 1.2, 1.0, .2, WARM, WARM, 1.7, yaw=yb)]
        o.append(cyl(c * 4.7, 25.6, s * 4.7, .32, 3.0, STONE, STONE_E, .9, top=.02, seg=5))
        o.append(box(c * 3.6, 25.6, s * 3.6, .4, 4, .4, BRICK, BRICK_E, .7, yaw=yaw))
        if k % 2 == 0:
            o += [cyl(cb * 3.98, 21.2, sb * 3.98, 1.72, .22, '#FFF6E2', '#FFF0D0', 1.7, seg=16, rot=[90, yb, 0]), torus(cb * 4.12, 21.2, sb * 4.12, 1.78, .15, '#3A2A3A', SUN, 1.2, seg=16, sides=4, rot=[0, yb, 0]),
                  box(cb * 4.26, 21.1, sb * 4.26, .16, 1.3, .1, '#1B1626', yaw=yb), box(cb * 4.26, 21.12, sb * 4.26, .9, .16, .1, '#1B1626', yaw=yb)]
    return o


def swing_bridge(L=40):
    """Cable-stayed swing bridge over the Cut: the hero runs through the mast."""
    o = []
    h = L / 2
    for e in (-1, 1):
        o += [box(e * 8.3, -.6, 0, .9, 1.6, L, '#E8ECF4', '#FFD0A8', .45), box(e * 8.3, 1.0, 0, .5, .16, L, TURQ, TURQ, 1.9), box(e * 8.3, -.7, 0, .95, .14, L, ORANGE, ORANGE, 1.5)]
        o.append(rep(cyl(e * 8.3, 1.1, -h + 2, .09, 1.1, WHITE, '#FFE4C8', .8, seg=4), 12, dz=(L - 4) / 11))
        o.append(box(e * 8.3, 2.15, 0, .18, .12, L, WHITE, '#FFE4C8', 1.0))
        # A-shaped mast, red and white like a buoy
        a, b = (e * 9.2, -.4, 3), (e * 1.6, 27, -1.5)
        for k in range(6):
            t0, t1 = k / 6, (k + 1) / 6
            p, q = ([a[i] + (b[i] - a[i]) * t for i in range(3)] for t in (t0, t1))
            red = k % 2 == 0
            o.append(beam(p, q, 1.15 - .1 * k, '#E0452F' if red else '#F6F0E8', '#D8301C' if red else '#FFE4CC', .85))
        for k in range(6):
            z = -h + 1.5 + k * 2.9
            o.append(beam((e * (1.5 + k * .35), 26.4 - k * 1.2, -1.4), (e * 8.3, 1.2, z), .13, WHITE, '#FFD9B0', 1.2))
        for k in range(4):
            o.append(beam((e * (1.5 + k * .4), 26.2 - k * 1.4, -1.2), (e * 8.3, 1.2, h - 1.5 - k * 2.9), .13, WHITE, '#FFD9B0', 1.2))
        o += [box(e * 9.4, -.8, 3, 2.4, 2.2, 5, '#8E8A94', '#FFB980', .3), ball(e * 8.3, 3.0, -h + 1, .42, RED, RED, 2.2, seg=6, rings=4), ball(e * 8.3, 3.0, h - 1, .42, RED, RED, 2.2, seg=6, rings=4)]
    o += [box(0, 11.2, 1.0, 10.6, .8, .9, '#F6F0E8', '#FFE4CC', .9), box(0, 27, -1.5, 3.0, 1.2, 1.4, '#E0452F', '#D8301C', .9), ball(0, 29.4, -1.5, .8, SUN, '#FFE08A', 2.6, seg=8, rings=5),
          torus(0, 13.6, .9, 1.5, .22, '#E0452F', '#FF4F3A', 1.5, seg=14, sides=4)]
    return o


def wheel(R=27.0, n=22):
    """The big white observation wheel (axis along local z)."""
    o = []
    y = R + 6
    for z in (-1.3, 1.3):
        o.append(torus(0, y, z, R, .34, WHITE, '#FFF2E2', 1.15, seg=36, sides=3))
        o.append(torus(0, y, z, R * .62, .18, WHITE, '#FFD2B0', 1.0, seg=22, sides=3))
    for k in range(n):
        a = 2 * math.pi * k / n
        c, s = math.cos(a), math.sin(a)
        o.append(beam((c * 1.6, y + s * 1.6, 0), (c * R, y + s * R, 1.3 if k % 2 else -1.3), .16, '#DDE6F4', '#FFDCC4', .75))
        col = [TURQ, PINK, SUN, ORANGE][k % 4]
        o.append(box(c * (R + 1.0), y + s * (R + 1.0) - 2.3, 0, 2.1, 2.2, 2.6, '#F4F8FF', mix(col, WHITE, .25), 1.2))
    o.append(cyl(0, y, -2.6, 1.9, 5.2, WHITE, SUN, 1.5, seg=10, rot=[90, 0, 0]))
    for e in (-1, 1):
        for z in (-3.4, 3.4):
            o.append(beam((e * 15, 0, z * 1.6), (0, y, z * .8), .95, '#EEF2FA', '#FFCFAE', .6))
        o.append(box(e * 9.4, 13.2, 0, .5, .5, 9.5, '#EEF2FA', '#FFCFAE', .6))
    o += [box(0, 0, 0, 34, 2.2, 13, '#E9E2E6', '#FFC79A', .4), box(0, 2.2, 0, 34.4, .25, 13.4, TURQ, TURQ, 1.6)]
    return o


def lighthouse(H=34.0):
    """Shore light with twisted red and white candy stripes."""
    o = [cyl(0, 0, 0, 6.2, 1.6, '#8E8A94', '#FFB980', .3, seg=12)]
    n, lv = 8, 9
    rad = lambda t: 4.3 - 1.7 * t
    for k in range(n):
        rings = []
        for j in range(lv + 1):
            t = j / lv
            a0 = 2 * math.pi * (k / n + .42 * t)
            q = [(0, 1.6 + H * t, 0)]
            for m in range(3):
                a = a0 + math.pi * m / n
                q.append((math.cos(a) * rad(t), 1.6 + H * t, math.sin(a) * rad(t)))
            rings.append(q)
        red = k % 2 == 0
        o.append(loft(rings, '#E23B2C' if red else '#FFF6EA', '#D92A1E' if red else '#FFE6D2', .85, caps=False))
    y = 1.6 + H
    o += [cyl(0, y, 0, 3.7, .6, WHITE, '#FFE6D2', .9, seg=12), torus(0, y + 1.6, 0, 3.4, .1, WHITE, SUN, 1.4, axis='y', seg=12, sides=3), cyl(0, y + .6, 0, 1.9, 3.4, '#FFF2C0', '#FFE9A0', 2.8, seg=10),
          cyl(0, y + 4, 0, 2.5, 2.4, '#E23B2C', '#D92A1E', 1.0, top=.2, seg=10), ball(0, y + 6.7, 0, .4, SUN, SUN, 2, seg=6, rings=4)]
    for a, el in ((80, .02), (192, .02)):       # the light itself, two long soft fans
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        rings = []
        for d, w in ((2, .9), (60, 5), (125, 10)):
            rings.append([(c * d - s * w, y + 2.3 + d * el + w * .5, s * d + c * w), (c * d + s * w, y + 2.3 + d * el + w * .5, s * d - c * w), (c * d + s * w, y + 2.3 + d * el - w * .5, s * d - c * w),
                          (c * d - s * w, y + 2.3 + d * el - w * .5, s * d + c * w)])
        o += [loft(rings[:2], '#FFE9A0', '#FFE9A0', .55, caps=False, alpha=.22), loft(rings[1:], '#FFE9A0', '#FFE9A0', .4, caps=False, alpha=.10)]
    return o


def quay_crane(col=TURQ, reach=24.0, k=1.0):
    """Old luffing crane on a portal, jib towards local +z."""
    o = []
    for x in (-3, 3):
        for z in (-3, 3):
            o.append(beam((x * 1.25, 0, z * 1.25), (x * .8, 9, z * .8), .55, '#3C4A78', col, .45))
    o += [box(0, 9, 0, 6.4, .9, 6.4, '#3C4A78', col, .5), cyl(0, 9.9, 0, 1.6, 2.2, '#3C4A78', col, .5, seg=8), box(0, 12.1, -.8, 4.4, 4.2, 6.6, '#E8E2E0', '#FFC79A', .5), box(0, 13.4, 2.6, 3.4, 1.6, .2, WARM, WARM, 1.9),
          gable(0, 16.3, -.8, 4.8, 1.4, 7, col, col, .8), box(0, 10.4, -5.4, 3.4, 2.8, 2.6, '#3C4A78', col, .4)]
    tip = (0, 15 + reach * .92, 2.6 + reach * .72)
    for x in (-1.3, 1.3):
        o.append(beam((x, 13, 2.6), (tip[0] + x * .2, tip[1], tip[2]), .34, col, col, .95))
    for i in range(7):
        t0, t1 = i / 7, (i + 1) / 7
        P = lambda t, e: (e * 1.3 * (1 - .8 * t), 13 + (tip[1] - 13) * t, 2.6 + (tip[2] - 2.6) * t)
        o.append(beam(P(t0, 1 if i % 2 else -1), P(t1, -1 if i % 2 else 1), .18, col, col, .8))
    o += [beam((0, 17.6, -2), (0, 24, -1), .4, col, col, .8), beam((0, 24, -1), tip, .14, WHITE, WHITE, .8), beam((0, 24, -1), (0, 12.5, -5.5), .14, WHITE, WHITE, .8),
          beam(tip, (tip[0], 9, tip[2]), .1, WHITE, WHITE, .8), box(tip[0], 7.2, tip[2], 1.1, 1.8, 1.1, SUN, SUN, 1.2), ball(tip[0], tip[1] + .5, tip[2], .5, RED, RED, 2.8, seg=6, rings=4)]
    return o if k == 1 else put(o, 0, 0, 0, 0, k)


def ship_crane(col='#FF7A3C'):
    """Container gantry on the deep-water quay, boom towards local +z."""
    o = []
    for x in (-9, 9):
        for z in (-9, 9):
            o.append(box(x, 0, z, 1.5, 40, 1.5, '#5A3A58', col, .7))
        o += [box(x, 13, 0, 1.2, 1.4, 19, '#5A3A58', col, .7), beam((x, 14, -9), (x, 39, 9), .7, '#5A3A58', col, .6), box(x * .32, 40, 14, 1.0, 2.0, 76, '#5A3A58', col, .8), beam((x * .32, 41, 50), (x * .1, 58, 6), .35, col, col, .9),
              beam((x * .32, 41, -23), (x * .1, 58, 6), .35, col, col, .9)]
    o += [box(0, 38.5, -9, 19, 1.6, 1.6, '#5A3A58', col, .7), box(0, 38.5, 9, 19, 1.6, 1.6, '#5A3A58', col, .7), box(0, 42, 6, 3, 16, 2, '#5A3A58', col, .8), box(0, 41, -14, 7, 5, 11, '#F2E8E0', '#FFD0A0', .6),
          box(0, 36.8, 30, 4, 2.4, 5, '#F2E8E0', WARM, 1.6), beam((0, 37, 30), (0, 21, 30), .3, WHITE, WHITE, .6), box(0, 18.4, 30, 12.2, 2.6, 2.5, TURQ, TURQ, .6)]
    for z in (-22, 2, 26, 50):
        o.append(ball(0, 43.2, z, .8, RED if z in (-22, 50) else WHITE, RED if z in (-22, 50) else WARM, 2.6, seg=6, rings=4))
    return o


def hull(L, w, h, col, em, glow=.5, sheer=.5, seg=8):
    """Boat hull along z, bow at +z, keel a little under water."""
    rings = []
    for i in range(seg + 1):
        t = i / seg
        z = -L / 2 + L * t
        f = (1 - max(0, (t - .55) / .45) ** 2.2) * (.78 + .22 * min(1, t / .2))
        f = max(.03, f)
        top = h * (1 + sheer * (max(0, t - .5) * 2) ** 2 + sheer * .3 * max(0, .25 - t) * 4)
        zz = z + (L * .05 if t > .95 else 0)
        rings.append([(-w / 2 * f, top, zz), (-w / 2 * f * .72, -.4, z), (w / 2 * f * .72, -.4, z), (w / 2 * f, top, zz)])
    return loft(rings, col, em, glow)


def tall_ship(L=44.0, sail='#FFE9DA', sail_e='#FFB08A'):
    """Three-master at the quay, half her sails set, dressed with lamps."""
    o = [hull(L, 9, 4.6, '#3A2A44', '#7A3A56', .5), put([hull(L * .985, 9.25, 4.75, '#FFF2E0', '#FFD9B4', .9)], 0, 0, 0)[0]]
    o[1]['rings'] = [[[p[0], p[1] - (.0 if j in (0, 3) else -3.9), p[2]] for j, p in enumerate(q)] for q in o[1]['rings']]
    o += [box(0, 4.6, -L * .36, 6.4, 2.6, 8, '#8A5A48', '#FFB074', .5), box(0, 5.4, -L * .36, 6.5, .9, 7, WARM, WARM, 1.6), beam((0, 6, L * .5), (0, 10, L * .72), .4, '#C89A6A', '#FFC890', .7)]
    tops = []
    for z, H in ((L * .27, 31), (0, 35), (-L * .27, 28)):
        o.append(cyl(0, 4, z, .42, H, '#C89A6A', '#FFC890', .6, top=.16, seg=5))
        tops.append((0, 4 + H, z))
        for j, (f, hw) in enumerate(((.42, 7.6), (.64, 6.3), (.82, 4.8))):
            y = 4 + H * f
            o.append(beam((-hw, y, z + .4), (hw, y, z + .4), .22, '#C89A6A', '#FFC890', .7))
            if (j + int(z)) % 3 != 1:
                b = 4 + H * (f - .19)
                o.append(loft([[(-hw * .95, y, z + .5), (-hw * .5, y, z + .6), (hw * .5, y, z + .6), (hw * .95, y, z + .5), (0, y, z + .3)],
                               [(-hw, (y + b) / 2, z + 1.5), (-hw * .5, (y + b) / 2, z + 2.2), (hw * .5, (y + b) / 2, z + 2.2), (hw, (y + b) / 2, z + 1.5), (0, (y + b) / 2, z + 1.8)],
                               [(-hw * 1.04, b, z + .8), (-hw * .5, b, z + 1.2), (hw * .5, b, z + 1.2), (hw * 1.04, b, z + .8), (0, b, z + .7)]], sail, sail_e, .62))
        for e in (-1, 1):
            o.append(beam((e * 4.2, 5, z - 2), (0, 4 + H * .82, z), .1, '#E8D8C8', '#FFD9B0', .7))
    line = [(0, 9.6, L * .7)] + tops + [(0, 7, -L * .5)]
    for a, b in zip(line, line[1:]):
        for i in range(6):
            t = i / 6
            o.append(box(a[0], a[1] + (b[1] - a[1]) * t - 2.2 * math.sin(math.pi * t), a[2] + (b[2] - a[2]) * t, .5, .5, .5, WARM, [WARM, ORANGE, PINK][i % 3], 2.2))
    return o


def yacht(H=15.0, col=WHITE, em='#FFD0B0', lamp=TURQ):
    L = H * .62
    o = [hull(L, L * .27, 1.1, '#F4F6FC', em, .6, .35, 5), box(0, 1.1, -L * .08, L * .17, .7, L * .34, '#F4F6FC', WARM, 1.0), cyl(0, 1, L * .06, .11, H, WHITE, em, .8, seg=4)]
    o += [prism([(0, 0), (L * .43, 0), (0, H * .86)], -.05, .05, col, em, .62, rot=[-90, -90, 0], pivot=[0, 0, 0])]
    o[-1]['points'] = [[0, 0], [round(L * .43, 2), 0], [0, round(-H * .86, 2)]]
    sail = o.pop()
    a, b, c = (0, 2.0, L * .02), (0, 2.0, -L * .44), (0, H * .95, L * .05)
    d, e, f = (0, 1.8, L * .1), (0, 1.8, L * .5), (0, H * .8, L * .08)
    for p, q, w, cc in ((a, b, c, col), (d, e, f, mix(col, WHITE, .4))):
        o.append(loft([[(p[0] - .05, p[1], p[2]), (q[0] - .05 + .5, q[1], q[2]), (w[0] - .05, w[1], w[2])], [(p[0] + .05, p[1], p[2]), (q[0] + .55, q[1], q[2]), (w[0] + .05, w[1], w[2])]], cc, em, .7))
    del sail
    o.append(ball(0, H + 1.2, L * .06, .28, lamp, lamp, 2.6, seg=5, rings=3))
    return o


def trawler(col=ORANGE):
    """Stubby harbour fishing boat with a lit wheelhouse."""
    o = [hull(13, 4.4, 1.9, col, col, .55, .7, 6), box(0, 1.8, -1.6, 2.6, 2.6, 3.6, '#F4F0EA', '#FFD9B4', .6), box(0, 3.0, -1.6, 2.7, .9, 3.7, WARM, WARM, 1.6), box(0, 4.4, -1.6, 3.0, .25, 4.2, TURQ, TURQ, 1.3),
         cyl(0, 4.6, -.6, .12, 5.4, WHITE, WARM, .9, seg=4), beam((0, 6, -.4), (0, 8.6, 5), .16, WHITE, WARM, .8), ball(0, 10.1, -.6, .3, RED, RED, 2.4, seg=5, rings=3), box(0, 1.6, 2.6, 2.2, .9, 2.2, BLUE, BLUE, .6)]
    return o


# ------------------------------------------------------------ container yard
BOXES = ['#E8553A', '#1F9FB4', '#F0B02E', '#3E63D8', '#D8407E', '#5FAE3A', '#F2E6DA', '#7A55D0']


def container(x, y, z, yaw, k, L=12.2, h=2.6):
    """One box: ribbed look from a darker door end and lit corner posts."""
    c = BOXES[k % len(BOXES)]
    e = mix(c, '#FF8A50', .22)
    dx, dz = turn_z(yaw)
    o = [box(x, y, z, 2.5, h - .06, L, c, e, .42, yaw=yaw)]
    for s in (-1, 1):
        o.append(box(x + dx * s * (L / 2 - .1), y, z + dz * s * (L / 2 - .1), 2.62, h, .3, mix(c, WHITE, .35), mix(e, WHITE, .3), .95, yaw=yaw))
    return o


def turn_z(yaw):
    a = math.radians(yaw)
    return math.sin(a), math.cos(a)


def yard(T, s0, s1):
    """Stacks of containers close on both sides, lit by tall masts."""
    o = []
    s, i = s0, 0
    while s < s1:
        for e in (-1, 1):
            hgt = 1 + int(rnd(i, e + 2) * 3.99)
            yaw = T.head(s)
            for lv in range(hgt):
                x, z = T.at(s, e * (8.9 + .5 * rnd(i, lv, e + 3)), rnd(i, lv, 7) - .5)
                o += container(x, lv * 2.62, z, yaw, int(rnd(i, lv, e + 5) * 97))
            back = 2 + int(rnd(i, e + 9) * 3.99)
            for lv in range(max(0, hgt - 1), back):
                x, z = T.at(s, e * (12.0 + rnd(i, lv)), 0)
                o += container(x, lv * 2.62, z, yaw, int(rnd(i, lv, e + 11) * 89))
        s += 13.2
        i += 1
    return o


def yard_gate():
    """Two stacks bridged by three containers: the way into the yard."""
    o = []
    for e in (-1, 1):
        for lv in range(3):
            o += container(e * 8.6, lv * 2.62, 0, 0, lv * 3 + (e > 0) * 2 + 1)
    for k, z in enumerate((-4.4, 0, 4.4)):
        o += container(0 if k != 1 else 1.2, 7.9, z, 90, k * 2 + 4, L=21.4)
    o += container(-2.5, 10.52, .6, 78, 3, L=12.2)
    o += [box(0, 7.74, -4.4, 12.4, .12, .4, ORANGE, ORANGE, 1.9), box(0, 7.74, 0, 12.4, .12, .4, PINK, PINK, 1.9), box(0, 7.74, 4.4, 12.4, .12, .4, TURQ, TURQ, 1.9), box(0, 8.4, -5.72, 9, 1.5, .1, '#241A34', SUN, .3)]
    for i in range(9):      # bead zigzag over the door
        o.append(gable(-4 + i, 8.5, -5.8, .9, 1.25, .12, BEADS[i % 8], BEADS[i % 8], 1.7))
    return o


def stacker():
    """Rubber-tyred yard gantry astride the track with a box on the hook."""
    c = SUN
    o = []
    for x in (-9.4, 9.4):
        for z in (-4.4, 4.4):
            o += [box(x, 1.2, z, .8, 15.4, .8, '#7A5A20', c, .85), cyl(x - .5, .8, z, .8, 1.0, '#15131F', seg=10, rot=[0, 0, 90], pivot=[x, .8, z])]
        o += [box(x, 1.0, 0, 1.1, 1.0, 10.6, '#7A5A20', c, .8), box(x, 9, 0, .5, .5, 8.8, '#7A5A20', c, .7)]
    o += [box(0, 16.4, -2.6, 20.4, 1.5, 1.0, '#7A5A20', c, .95), box(0, 16.4, 2.6, 20.4, 1.5, 1.0, '#7A5A20', c, .95), box(-1.4, 17.9, 0, 4, 1.8, 5.8, '#F2E8E0', '#FFD0A0', .7), box(-5.6, 14.2, 0, 2, 2.1, 2.4, '#F2E8E0', WARM, 1.7)]
    for x in (-2.4, 2.4):
        o.append(beam((x - 1, 16.4, 0), (x, 12.2, 0), .12, WHITE, WHITE, .9))
    o += container(0, 9.5, 0, 90, 4)
    for x in (-9.4, 9.4):
        o.append(ball(x, 17.9, 0, .5, RED, RED, 2.6, seg=6, rings=4))
    return o


def mast(H=26):
    """Yard floodlight."""
    return [cyl(0, 0, 0, .4, H, '#5A5A78', '#FFC890', .35, top=.2, seg=6), box(0, H, 0, 3.6, .5, 1.6, WHITE, '#FFF0D8', 2.6)]


# --------------------------------------------------------- unfinished freeway
def pillar(x, z, yaw, H, k):
    """Freeway column painted in beadwork patterns of light."""
    c = [TURQ, ORANGE, PINK, SUN, LIME, VIOLET]
    a, b, d = c[k % 6], c[(k + 2) % 6], c[(k + 3) % 6]
    P = lambda dx, dz: (x + dx * math.cos(math.radians(yaw)) + dz * math.sin(math.radians(yaw)), z - dx * math.sin(math.radians(yaw)) + dz * math.cos(math.radians(yaw)))
    o = [box(x, 0, z, 1.9, H, 1.5, '#4A4460', mix(a, '#3A2A60', .6), .4, yaw=yaw), box(x, H - .9, z, 3.4, .9, 1.9, '#6A5E78', a, .5, yaw=yaw), box(x, 0, z, 2.2, .5, 1.8, b, b, 1.1, yaw=yaw)]
    X, Zz = P(0, -.8)
    for j in range(4):
        y = .9 + j * (H - 2.2) / 4
        q = (a, b, d, a)[j]
        if (k + j) % 2:
            o += [gable(X, y, Zz, 1.7, .85, .14, q, q, 1.7, yaw=yaw), gable(X, y + .85, Zz, 1.0, .5, .16, WHITE, WHITE, 1.5, yaw=yaw)]
        else:
            o += [box(X, y + .1, Zz, .95, .95, .14, q, q, 1.6, rot=[0, yaw, 45]), box(X, y + .38, Zz, .4, .4, .2, WHITE, WHITE, 1.6, rot=[0, yaw, 45])]
    return o


def sound_stage(T, s0, s1):
    """The freeway overhead: a hall of patterned columns, a chevron ceiling and
    an equaliser of light on both sides."""
    o = []
    H = 8.3
    n = int((s1 - s0) / 12)
    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / n
        for e in (-1, 1):
            x, z = T.at(s, e * 8.5)
            o += pillar(x, z, T.head(s), H, i + (e > 0) * 3)
    m = int((s1 - s0) / 6)
    for i in range(m):
        s = s0 + 6 * i + 3
        x, z = T.at(s)
        yaw = T.head(s)
        o += [box(x, H, z, 19.5, 1.5, 6.25, '#1A1630', yaw=yaw)]
        for e in (-1, 1):
            x1, z1 = T.at(s, e * 9.75)
            o += [box(x1, H + 1.5, z1, .35, 1.0, 6.25, '#7A7088', '#FFB080', .4, yaw=yaw), box(x1, H + .5, z1, .42, .18, 6.25, ORANGE, ORANGE, 1.6, yaw=yaw)]
            c = [TURQ, SUN, PINK, ORANGE][i % 4]
            a, b = T.at(s - 2.4, e * 6.3), T.at(s + 1.4, 0)
            o.append(beam((a[0], H - .1, a[1]), (b[0], H - .1, b[1]), .34, c, c, 1.5))
            # equaliser bars behind the columns
            for j in range(3):
                h = 1.2 + 5.6 * abs(math.sin(i * .9 + j * 1.3 + e)) * (.6 + .4 * rnd(i, j, e + 2))
                bx, bz = T.at(s - 2 + j * 2, e * 11.4)
                q = mix(mix(TURQ, VIOLET, min(1, h / 4)), PINK, max(0, (h - 3.4) / 3.6))
                o.append(box(bx, 0, bz, .55, h, .9, q, q, 1.15, yaw=yaw))
    # torn front edge with bent rebar
    for k in range(9):
        lat = -8.4 + 2.1 * k
        a, b = T.at(s0 + .2, lat), T.at(s0 - 1.6 - 1.4 * rnd(k, 3), lat + rnd(k, 5) - .5)
        o.append(beam((a[0], H + .8, a[1]), (b[0], H + .2 - rnd(k, 8) * .7, b[1]), .14, '#FF9A5A', '#FF7A3C', 1.4))
        c, d = T.at(s0 - .5, lat), 1.0 + rnd(k, 2)
        o.append(box(c[0], H + .1, c[1], 1.9, 1.2 * d * .6, 1.0, '#6E667C', '#8A5A7A', .4, yaw=T.head(s0) + 20 * (rnd(k, 1) - .5)))
    for e in (-1, 1):       # speaker towers at the entrance
        x, z = T.at(s0 - 3.5, e * 9.2)
        yaw = T.head(s0)
        for lv in range(3):
            fx, fz = T.at(s0 - 4.72, e * 9.2)
            o += [box(x, lv * 2.3, z, 2.6, 2.2, 2.2, '#1E1A30', VIOLET, .35, yaw=yaw), torus(fx, lv * 2.3 + 1.1, fz, .78, .13, PINK, [PINK, TURQ, SUN][lv], 1.8, seg=12, sides=4, rot=[0, yaw, 0]),
                  cyl(fx, lv * 2.3 + 1.1, fz, .34, .2, SUN, [SUN, PINK, TURQ][lv], 1.6, seg=8, rot=[90, yaw, 0])]
    return o


def freeway_stub(T, s0, s1, lat):
    """The other carriageway: on columns beside the track, ending in mid-air."""
    o = []
    s = s0
    while s < s1:
        x, z = T.at(s + 6, lat)
        yaw = T.head(s + 6)
        y = 9.0
        o.append(box(x, y - 1.5, z, 10.5, 1.5, 12.6, '#5A5468', '#6A4A78', .4, yaw=yaw))
        for e in (-1, 1):
            a = T.at(s + 6, lat + e * 5.1)
            o += [box(a[0], y, a[1], .3, 1.0, 12.6, '#8A8096', '#FFB080', .45, yaw=yaw), box(a[0], y + 1.0, a[1], .34, .12, 12.6, ORANGE, ORANGE, 1.6, yaw=yaw)]
        if int((s - s0) / 12) % 2 == 0:
            o += [box(x, 0, z, 3.0, y - 2.4, 1.8, '#5A5468', '#6A4A78', .4, yaw=yaw), box(x, y - 2.4, z, 8, .9, 2.0, '#6A6478', '#8A5A7A', .4, yaw=yaw), box(x, .4, z, 3.1, .3, 1.9, PINK, PINK, 1.2, yaw=yaw)]
        s += 12
    for k in range(6):
        a, b = T.at(s1 + 1, lat - 4.4 + 1.8 * k), T.at(s1 + 4 + 1.6 * rnd(k, 4), lat - 4.4 + 1.8 * k + rnd(k, 6) - .5)
        o.append(beam((a[0], 8.4, a[1]), (b[0], 7.4 + rnd(k, 9), b[1]), .16, '#FF9A5A', '#FF7A3C', 1.5))
        o.append(box(a[0], 7.6, a[1], 1.6, 1.3, 1.6, '#6E667C', '#8A5A7A', .4, yaw=40 * rnd(k, 1)))
    return o


def totems(T, s0, s1, step=22):
    """Tall bead totems on the parapets: the freeway lamps of this city."""
    o = []
    cols = [TURQ, SUN, PINK, ORANGE, LIME, VIOLET]
    s, i = s0, 0
    while s < s1:
        for e in (-1, 1):
            x, z = T.at(s + (e > 0) * step / 2, e * 8.0)
            y, yaw = T.y(s), T.head(s)
            o.append(box(x, y - 1, z, .22, 8.6, .22, '#E8ECF4', WARM, .8, yaw=yaw))
            for j in range(5):
                c = cols[(i + j * 2 + (e > 0)) % 6]
                if j % 2:
                    o.append(box(x, y + 1.9 + 1.25 * j, z, .95, .95, .34, c, c, 1.5, rot=[0, yaw, 45]))
                else:
                    o.append(gable(x, y + 1.75 + 1.25 * j, z, 1.7 - .12 * j, 1.1, .34, c, c, 1.4, yaw=yaw))
        s += step
        i += 1
    return o


def broken_end(T, s):
    """Where the concrete stops: jagged slabs, rebar, warning lamps, a portal."""
    o = []
    y = T.y(s)
    yaw = T.head(s)
    for e in (-1, 1):
        for k in range(4):
            a = T.at(s - 3.5 + 1.8 * k, e * (7.6 + .5 * rnd(k, e + 2)))
            o.append(box(a[0], y - 1.4, a[1], 1.7, 1.5 + 1.1 * rnd(k, 4 + e), 1.6, '#7A7288', '#A06A80', .5, rot=[14 * rnd(k, 1) - 7, yaw + 30 * rnd(k, 2), 12 * rnd(k, 3) - 6]))
            b, c = T.at(s + 2 + k, e * (6.9 + k * .6)), T.at(s + 5.5 + k, e * (7.6 + k * .8))
            o.append(beam((b[0], y - .9, b[1]), (c[0], y - .2 - .5 * k, c[1]), .15, '#FF9A5A', '#FF7A3C', 1.6))
        p = T.at(s - 6, e * 8.0)
        o += [box(p[0], y - 1, p[1], .9, 11.2, .9, '#5A5468', TURQ, .45, yaw=yaw), ball(p[0], y + 10.6, p[1], .5, RED, RED, 2.8, seg=6, rings=4)]
    x, z = T.at(s - 6)
    o += [box(x, y + 8.0, z, 17, 1.6, .5, '#0F6A54', '#0E8A68', .8, yaw=yaw), box(x, y + 7.9, z, 17.2, .14, .6, WHITE, WHITE, 1.6, yaw=yaw), box(x, y + 9.6, z, 17.2, .14, .6, WHITE, WHITE, 1.6, yaw=yaw)]
    for k in range(7):      # chevrons pointing on, into nothing
        q = T.at(s - 6.35, -6 + 2 * k)
        o += [box(q[0], y + 8.45, q[1], .75, .75, .12, SUN, SUN, 1.9, rot=[0, yaw, 45])]
    return o


def bead_bridge(T, s0, s1):
    """The missing half of the freeway, strung from giant beads of light."""
    o = []
    s, i = s0, 0
    while s < s1:
        y, yaw = T.y(s), T.head(s)
        low = y < 1.2
        for e in (-1, 1):
            c = BEADS[(i // 2 + (e > 0) * 3) % 8]
            x, z = T.at(s, e * 7.25)
            if not low:
                o.append(ball(x, y + .85, z, 1.12, mix(c, WHITE, .1), mix(c, ORANGE, .3) if c == WHITE else c, .5 if c == WHITE else .95, seg=6, rings=3))
                q = BEADS[(i + (e > 0) * 2) % 8]
                x, z = T.at(s, e * 7.5)
                o.append(gable(x, y - 1.7, z, 4.2, -2.3, .2, q, q, 1.0, yaw=yaw + 90))       # fringe of triangles below
        s += 4.2
        i += 1
    n = int((s1 - s0) / 31)
    for k in range(n + 1):      # beaded hoops overhead
        s = s0 + 8 + (s1 - s0 - 12) * k / n
        y = T.y(s)
        if y < .8:
            continue
        c, d = BEADS[(k * 3) % 8], BEADS[(k * 3 + 2) % 8]
        P = []
        for j in range(12):
            a = math.radians(-24 + 228 * j / 11)
            x, z = T.at(s, 8.9 * math.cos(a))
            P.append((x, y + 3.6 + 7.4 * math.sin(a), z))
        o += poly(P, .24, mix(c, WHITE, .3), c, 1.2)
        for j, p in enumerate(P):
            q = (c, WHITE, d)[j % 3]
            o.append(ball(p[0], p[1], p[2], .8, mix(q, WHITE, .1), mix(q, ORANGE, .25) if q == WHITE else q, .6 if q == WHITE else 1.1, seg=6, rings=3))
    return o

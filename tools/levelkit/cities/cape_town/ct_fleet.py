"""Vehicles, the container carriage and the city's own hazards."""
import math

from ct_prims import *  # noqa: F401,F403
from ct_prims import BEADS, BLUE, CREAM, LIME, ORANGE, PINK, RED, SUN, TURQ, VIOLET, WARM, WHITE, ball, beam, box, cyl, gable, lathe, loft, mix, rep, torus

TYRE, GLASS, GLASS_E = '#14121E', '#1C3050', '#7FD0FF'


def wheels(x, zs, rad, w=.28):
    o = []
    for z in zs:
        for e in (-1, 1):
            a = e * x - w / 2
            o += [cyl(a, rad, z, rad, w, TYRE, seg=12, rot=[0, 0, -90], pivot=[a, rad, z]), cyl(e * (x + w / 2 - .02) - .03, rad, z, rad * .5, .06, '#C8CCD8', WARM, .6, seg=8, rot=[0, 0, -90], pivot=[e * (x + w / 2 - .02) - .03, rad, z])]
    return o


def lights(w, y, zf, zr, s=.32):
    o = []
    for e in (-1, 1):
        o += [box(e * w, y, zf, s, .2, .08, WHITE, '#FFF4DC', 2.6), box(e * w, y, zr, s, .22, .08, RED, '#FF2A2A', 2.6)]
    return o


def minibus():
    """White minibus taxi with a stripe of many colours."""
    W, L = 1.86, 5.0
    side = [(-L / 2, .42), (L / 2 - .15, .42), (L / 2, .95), (L / 2 - .25, 1.18), (L / 2 - 1.15, 2.16), (-L / 2 + .12, 2.2), (-L / 2, 1.9)]
    o = [loft([[(x, y, z) for z, y in side] for x in (-W / 2, W / 2)], '#F6F4F2', '#FFE4D2', .55)]
    for e in (-1, 1):
        o.append(loft([[(e * (W / 2 + d), y, z) for z, y in ((-L / 2 + .3, 1.32), (1.15, 1.32), (1.0, 1.98), (-L / 2 + .35, 1.98))] for d in (-.02, .03)], GLASS, GLASS_E, .7))
        for k, c in enumerate(('#1FA86A', SUN, '#1C1A26', '#FF4632', BLUE)):
            o.append(box(e * (W / 2 + .02), .72 + .1 * k, -.1, .05, .1, L - .7, c, c if k != 2 else None, 1.2))
        for z in (-1.4, -.2):
            o.append(box(e * (W / 2 + .04), 1.32, z, .05, .66, .1, '#F6F4F2', '#FFE4D2', .6))
    o += [loft([[(x * .92, 1.2, L / 2 - .24), (x * .92, 1.24, L / 2 - .16), (x * .8, 2.1, L / 2 - 1.06), (x * .8, 2.06, L / 2 - 1.12)] for x in (-1, 1)], GLASS, GLASS_E, .8), box(0, 1.35, -L / 2 - .03, 1.5, .6, .06, GLASS, GLASS_E, .8),
          box(0, 2.18, -.3, 1.2, .3, .34, SUN, SUN, 1.8), box(0, .46, L / 2 - .02, 1.6, .22, .12, '#3A3E4E'), box(0, .16, 0, 1.6, .12, 3.6, TURQ, TURQ, 1.0)]
    for k, c in enumerate(('#1FA86A', SUN, '#FF4632', BLUE)):      # the stripes run on across the back doors
        o.append(box(0, .74 + .13 * k, -L / 2 - .04, 1.72, .12, .06, c, c, 1.2))
    return o + wheels(.86, (-1.55, 1.5), .36) + lights(.68, .82, L / 2 - .02, -L / 2 - .03)


def open_bus():
    """Red open-top double-decker with passengers' sunshades."""
    W, L = 2.5, 9.6
    o = [box(0, .45, 0, W, 2.0, L, '#E03324', '#D02A1A', .6), box(0, 2.45, -.4, W, .95, L - .8, '#E03324', '#D02A1A', .65), box(0, 1.35, 0, W + .04, .8, L - .5, GLASS, WARM, .9), box(0, 2.38, 0, W + .06, .12, L, SUN, SUN, 1.5), box(0, 3.38, -.4, W + .06, .1, L - .75, WHITE, WHITE, 1.4),
         box(0, 1.3, L / 2 + .02, 2.2, 1.0, .06, GLASS, GLASS_E, .9), box(0, 2.6, L / 2 - .7, 2.0, .5, .1, CREAM, SUN, 1.6), box(0, 1.5, -L / 2 - .02, 2.0, .8, .06, GLASS, WARM, 1.1), box(0, 2.55, -L / 2 - .02, 1.7, .5, .06, CREAM, SUN, 1.6)]
    for z in (-3.2, -1.4, .4, 2.2):
        for e in (-1, 1):
            o.append(box(e * .6, 3.0, z, .85, .55, .16, TURQ, TURQ, .8))
    for x, z, c in ((-.6, -2.6, PINK), (.6, -.6, SUN), (-.6, 1.4, LIME)):
        o += [cyl(x, 3.4, z, .04, .95, WHITE, WHITE, .9, seg=4), cyl(x, 4.0, z, .75, .3, c, c, 1.0, top=.04, seg=8)]
    for k in range(6):          # beadwork band along the sides
        for e in (-1, 1):
            o.append(gable(e * (W / 2 + .03), .72, -3.75 + 1.5 * k, 1.2, .5, .06, [SUN, TURQ, WHITE][k % 3], [SUN, TURQ, WHITE][k % 3], 1.3, yaw=90))
    return o + wheels(1.12, (-2.9, 3.0), .48) + lights(.9, .8, L / 2 + .03, -L / 2 - .03, .4)


def pickup():
    """Double-cab pickup with surfboards on the rack."""
    W, L = 1.9, 5.2
    c, e = '#19B8C8', '#0FA0B8'
    o = [box(0, .5, 0, W, .62, L, c, e, .55), loft([[(x, y, z) for z, y in ((-.95, 1.1), (1.5, 1.1), (.85, 1.78), (-.8, 1.82))] for x in (-.86, .86)], c, e, .55),
         box(0, 1.12, -1.75, 1.6, .06, 1.5, '#15131F'), box(0, 1.12, -2.55, W, .25, .12, c, e, .6), box(0, .95, .05, W + .03, .1, L - .3, WHITE, WHITE, 1.1), box(0, .5, L / 2 + .02, 1.8, .22, .1, '#DDE4F0', WHITE, .6)]
    for x in (-1, 1):
        o += [box(x * .92, 1.12, -1.75, .1, .28, 1.7, c, e, .6), loft([[(x * (.87 + d), y, z) for z, y in ((-.75, 1.18), (1.2, 1.18), (.75, 1.68), (-.65, 1.7))] for d in (-.02, .02)], GLASS, GLASS_E, .8), beam((x * .8, 1.1, -2.3), (x * .8, 2.05, -2.0), .08, WHITE, WHITE, .8), beam((x * .8, 1.8, .4), (x * .8, 2.05, .4), .08, WHITE, WHITE, .8)]
    o += [box(0, 2.02, -2.0, 1.8, .08, .1, WHITE, WHITE, .8), box(0, 2.02, .4, 1.8, .08, .1, WHITE, WHITE, .8), box(0, 1.25, -.98, 1.4, .42, .05, GLASS, GLASS_E, .7)]
    for x, col, st in ((-.55, ORANGE, WHITE), (.02, '#FFF2DC', PINK), (.58, SUN, TURQ)):
        o += [ball(x, 2.18, -.7, [.27, .06, 1.75], col, col, 1.1, seg=8, rings=4), box(x, 2.2, -.7, .07, .06, 3.1, st, st, 1.5), gable(x, 2.2, -2.05, .05, .32, .4, st, st, 1.2)]
    return o + wheels(.88, (-1.6, 1.6), .42) + lights(.7, .72, L / 2 + .04, -L / 2 - .03)


def tractor():
    """Small harbour tug pulling a cart of fish crates."""
    o = [box(0, .5, 1.5, 1.5, .8, 2.0, SUN, '#FFB81E', .7), box(0, 1.3, .9, 1.4, .3, .8, SUN, '#FFB81E', .7), box(0, 2.2, .75, 1.6, .1, 1.5, ORANGE, ORANGE, 1.0), box(0, 1.0, 2.54, 1.1, .3, .08, '#1C1A26', WARM, .4)]
    for x in (-.7, .7):
        for z in (.1, 1.4):
            o.append(box(x, 1.25, z, .08, .95, .08, WHITE, WHITE, .7))
    o += [ball(0, 2.45, .75, .16, ORANGE, '#FF9A2A', 3.0, seg=6, rings=4), box(0, 1.35, .25, .8, .5, .2, '#2A2A3A', TURQ, .4), beam((0, .55, .4), (0, .55, -.4), .1, '#8A8A9A'), box(0, .55, -1.7, 1.8, .16, 2.6, '#3A4A78', TURQ, .5), box(0, .5, -1.7, 1.86, .08, 2.66, TURQ, TURQ, 1.4)]
    for k, (x, y, z, c) in enumerate(((-.42, .71, -1.0, BLUE), (.42, .71, -1.0, ORANGE), (-.42, .71, -1.75, LIME), (.42, .71, -1.75, BLUE), (-.42, .71, -2.5, ORANGE), (.42, .71, -2.5, PINK), (0, 1.16, -1.4, SUN), (0, 1.16, -2.2, TURQ))):
        o += [box(x, y, z, .78, .4, .68, c, c, .65), box(x, y + .4, z, .66, .05, .56, WHITE, '#D8F4FF', 1.2)]
    return o + wheels(.72, (2.1, .5), .38) + wheels(.82, (-1.0, -2.4), .28, .2) + lights(.5, 1.0, 2.55, -3.03, .24)


def container_wagon():
    """Container on a flat trailer: ribbed walls, a painted zigzag of beads."""
    L, W, H = 14.0, 2.8, 3.2
    c, e = '#E8553A', '#D8402A'
    o = [box(0, .75, 0, W, 2.33, L - .3, c, e, .5), box(0, 3.0, 0, W, .2, L - .2, '#7A3A3A', '#FFB080', .3), box(0, .5, 0, 2.7, .25, L, '#2A3050', TURQ, .5), box(0, .72, 0, W + .06, .1, L, TURQ, TURQ, 1.7)]
    for x in (-1, 1):
        for z in (-1, 1):
            o.append(box(x * (W / 2 - .06), .75, z * (L / 2 - .2), .2, 2.42, .3, CREAM, WARM, 1.0))
        o.append(box(x * (W / 2 + .01), 3.04, 0, .1, .12, L - .2, SUN, SUN, 1.9))
        for k in range(10):
            q = BEADS[k % 8]
            o += [gable(x * (W / 2 + .03), 1.12, -5.4 + 1.2 * k, 1.08, .78, .07, q, q, 1.15, yaw=90), gable(x * (W / 2 + .04), 2.72, -4.8 + 1.2 * k if k < 9 else -4.8, 1.08, -.78, .06, CREAM, '#FFE9CC', .95, yaw=90)]
        for k in range(5):
            o.append(rep(box(x * (W / 2 + .02), .8, -6.2 + 3.1 * k, .07, 2.2, .09, mix(c, WHITE, .25), e, .8), 1))
    for z in (-1, 1):
        zz = z * (L / 2 - .12)
        o += [box(0, .85, zz, 2.3, 2.1, .1, mix(c, '#2A1030', .3), e, .5), box(0, .85, zz + z * .06, .08, 2.1, .06, CREAM, WARM, 1.2), box(-.55, .95, zz + z * .07, .06, 1.9, .06, CREAM, WARM, 1.0), box(.55, .95, zz + z * .07, .06, 1.9, .06, CREAM, WARM, 1.0)]
        for k in range(5):
            q = [SUN, WHITE, TURQ, WHITE, SUN][k]
            o.append(box(-.96 + .48 * k, 1.75, zz + z * .1, .3, .3, .05, q, q, 1.7, rot=[0, 0, 45]))
        for x in (-1, 1):
            o.append(box(x * 1.05, .52, zz + z * .18, .36, .22, .06, WHITE if z > 0 else RED, '#FFF4DC' if z > 0 else '#FF2A2A', 2.6))
    o += wheels(1.1, (-5.2, -3.9, -2.6, 4.2, 5.5), .42, .34)
    return o


# -------------------------------------------------------------------- hazards
def bead_ball(R=1.2):
    """Beaded ball: rows of geometric patterns in bright beads."""
    o = [ball(0, 0, 0, R * .9, '#2A2038', '#4A2A5A', .5, seg=12, rings=8)]
    rows = [(-1.05, 6, [WHITE, RED]), (-.63, 10, [SUN, TURQ]), (-.21, 12, [WHITE, PINK, '#2F6BFF']), (.21, 12, [ORANGE, WHITE]), (.63, 9, [TURQ, SUN, PINK]), (1.05, 6, [WHITE, RED])]
    for a, n, cols in rows:
        for k in range(n):
            t = 2 * math.pi * (k + .5 * (rows.index((a, n, cols)) % 2)) / n
            c = cols[k % len(cols)]
            o.append(ball(R * .92 * math.sin(a), R * .92 * math.cos(a) * math.cos(t), R * .92 * math.cos(a) * math.sin(t), .25, c, c, 1.15, seg=6, rings=4))
    for x in (-1, 1):
        o.append(ball(x * R * .95, 0, 0, .3, SUN, SUN, 1.5, seg=6, rings=4))
    return o


def buoy(R=1.35):
    """Red and white bell buoy off its mooring, swinging on its chain."""
    o = [lathe(0, 0, 0, [[.25, -1.3], [1.0, -1.05], [1.3, -.62], [1.3, -.3], [1.02, -.02]], '#E8402C', '#E02E1C', .8, seg=12), torus(0, -.45, 0, 1.28, .11, WHITE, WHITE, 1.4, axis='y', seg=14, sides=4), cyl(0, -.04, 0, 1.0, .1, WHITE, '#FFE9D0', 1.0, seg=12)]
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        c, s = math.cos(a), math.sin(a)
        o.append(beam((c * .85, 0, s * .85), (c * .3, 1.08, s * .3), .13, '#E8402C' if k % 2 else WHITE, '#E02E1C' if k % 2 else '#FFE9D0', .95))
    o += [lathe(0, .28, 0, [[.52, 0], [.42, .14], [.32, .45], [.12, .6]], SUN, '#FFB92E', 1.3, seg=10), ball(0, .24, 0, .13, ORANGE, ORANGE, 1.4, seg=6, rings=4), cyl(0, 1.06, 0, .36, .1, WHITE, WHITE, 1.1, seg=8), ball(0, 1.25, 0, .15, RED, '#FF3A2A', 3.0, seg=6, rings=4)]
    return o


def penguins():
    """Three small stone penguins on a lit fishing crate."""
    o = [box(0, .0, 0, 2.7, .42, .95, '#2A6E8E', '#1F6A8E', .6), box(0, .42, 0, 2.76, .07, 1.0, TURQ, TURQ, 2.0)]
    for y in (.08, .25):
        o.append(box(0, y, -.485, 2.6, .07, .05, CREAM, '#FFE0B8', 1.0))
    for x in (-1.3, 1.3):
        o.append(box(x, 0, -.46, .14, .44, .1, ORANGE, ORANGE, 1.4))
    for i, x in enumerate((-.86, 0, .86)):
        k = (.94, 1.0, .9)[i]
        y = .49
        o += [ball(x, y + .29 * k, .02, [.235 * k, .31 * k, .22 * k], '#1E1C38', '#3C3C80', .6, seg=8, rings=6), ball(x, y + .27 * k, -.08, [.17 * k, .25 * k, .16 * k], WHITE, '#FFF2E4', 1.5, seg=7, rings=5), ball(x, y + .585 * k, -.02, [.135 * k, .12 * k, .14 * k], '#1E1C38', '#3C3C80', .6, seg=7, rings=4),
              box(x, y + .54 * k, -.17 * k, .07, .05, .16, ORANGE, ORANGE, 2.0), box(x, y - .02, -.14, .3, .06, .2, ORANGE, ORANGE, 1.6)]
        for e in (-1, 1):
            o.append(box(x + e * .235 * k, y + .14 * k, .0, .05, .34 * k, .16, '#1E1C38', '#46468E', .7, rot=[0, 0, e * 14]))
    return o

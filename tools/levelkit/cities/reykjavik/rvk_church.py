"""Hallgrímskirkja: the stepped basalt-column front, 74 m high, lit like an
organ. Local origin = foot of the tower's front, +z = down Skólavörðustígur."""
import math

from rvk_kit import CYAN, GOLD, LAMP, SNOW, WARM, WHITE, ball, beam, box, cyl, gable, loft, mix, prism, ramp, row

STONE, FLOOD = '#CBD6EA', '#86AEF4'
STEPS = [46.5, 41.6, 37.2, 33.2, 29.6, 26.3, 23.3, 20.6, 18.1, 15.8, 13.7, 11.8, 10.0, 8.4, 6.9, 5.5]
PITCH = 1.42


def pillar(x, z, w, d, y0, y1, g, nose=.62, slope=1.5, tone=STONE, e=FLOOD):
    """Basalt column with a three-sided front and a slanted head."""
    a = w / 2
    base = [(x - a, z - d), (x - a, z), (x - a * .38, z + nose), (x + a * .38, z + nose), (x + a, z), (x + a, z - d)]
    lo = [(p, y0, q) for p, q in base]
    hi = [(p, y1 - slope * (0 if q <= z - d + .01 else (.45 if q <= z else 1)), q) for p, q in base]
    return loft([lo, hi], tone, e, g)


def church():
    o = []
    hues = ['#7FFFE0', CYAN, '#6FA0FF', '#9A7BFF', '#C77BFF']
    # wings: sixteen columns a side, each lower and further back than the last
    for i, h in enumerate(STEPS):
        t = i / (len(STEPS) - 1)
        for s in (-1, 1):
            x, z = s * (6.35 + PITCH * (i + .5)), -.55 * i - .02 * i * i
            hue = mix(FLOOD, ramp(hues, t), .55)
            o.append(pillar(x, z, PITCH * .93, 7.5 if i < 9 else 5, 0, h * .42, .36, e=mix(LAMP, hue, .35)))
            o.append(pillar(x, z - .02, PITCH * .93, 7.5 if i < 9 else 5, h * .42, h, .3 + .08 * t, e=hue))
            # organ light in the joint, brightest where the column ends
            xj = s * (6.35 + PITCH * i)
            c = ramp(hues, t)
            o.append(box(xj, .6, z + .28, .16, h - 1.4, .12, c, c, 1.75))
            o.append(box(x, h - 1.15, z + .45, PITCH * .7, .28, .3, WHITE, mix(c, WHITE, .5), 1.9, rot=[42, 0, 0]))
    # tower shaft: five tall columns in front, setbacks above
    for x, h, z in ((0, 55, 1.5), (-2.35, 57, 1.05), (2.35, 57, 1.05), (-4.7, 52.5, .5), (4.7, 52.5, .5)):
        o.append(pillar(x, z, 2.2, 9, 15.5 if abs(x) < 4 else 0, h * .5, .4, .8, 1.2, e=mix(LAMP, FLOOD, .3)))
        o.append(pillar(x, z - .02, 2.2, 9, h * .5, h, .36, .8, 2.4))
        for e in (-1.17, 1.17):
            if abs(x + e) < 6:
                o.append(box(x + e, 17, z + .35, .15, h - 19, .12, hues[0], '#9BFFE6', 1.7))
    o += [box(0, 0, -5, 12.4, 56, 10, STONE, FLOOD, .5), box(0, 56, -5, 10.6, 3.6, 9.6, STONE, FLOOD, .7)]
    # belfry with glowing louvres
    for x in (-3.6, -1.2, 1.2, 3.6):
        o += [box(x, 57.3, -.35, 1.5, 6.6, .5, '#FFE9BE', LAMP, 1.6), box(x + 1.2 if x < 3 else 4.75, 57, -.2, .75, 8.4, 1.0, STONE, FLOOD, .8)]
    o += [box(-4.75, 57, -.2, .75, 8.4, 1.0, STONE, FLOOD, .8), box(0, 59.6, -5, 9.4, 4.6, 8.8, STONE, FLOOD, .5), box(0, 63.9, -4.4, 8.6, .5, 8.2, WHITE, '#9BFFE6', 1.5)]
    # stepped spire and cross
    for y, w, h in ((64.4, 6.6, 1.9), (66.3, 5.0, 1.8), (68.1, 3.4, 1.7), (69.8, 1.9, 1.5)):
        o += [box(0, y, -4.4, w, h, w, STONE, FLOOD, .72), box(0, y + h - .22, -4.4, w + .18, .24, w + .18, SNOW, '#CFF2FF', 1.5)]
    o += [cyl(0, 71.3, -4.4, .3, 1.2, STONE, FLOOD, .9, top=.12, seg=6), beam((0, 72.2, -4.4), (0, 77, -4.4), .42, WHITE, '#FFF6DC', 2.4), beam((-1.35, 75.3, -4.4), (1.35, 75.3, -4.4), .42, WHITE, '#FFF6DC', 2.4)]
    # portal: a pointed arch full of warm light, a tall window over it
    def lancet(x, y, z, w, h, e, g, d=.3):
        P = [(-w / 2, 0), (w / 2, 0), (w / 2, h * .62), (w * .3, h * .84), (0, h), (-w * .3, h * .84), (-w / 2, h * .62)]
        return loft([[(x + a, y + b, z) for a, b in P], [(x + a, y + b, z + d) for a, b in P]], e, e, g)
    o += [lancet(0, 0, 1.0, 7.6, 15.3, mix(STONE, WHITE, .5), .75, .5), lancet(0, 0, 1.42, 6.2, 13.4, '#4A3A30', .4, .2), lancet(0, 5.2, 1.6, 4.4, 7.4, '#FFD48A', 1.7, .14),
          box(0, 0, 1.5, 3.6, 4.4, .3, '#FFE7B8', LAMP, 1.9), box(0, 0, 1.6, .18, 4.4, .3, '#4A3526'), box(0, 4.4, 1.5, 4.6, .4, .5, WHITE, LAMP, 1.6)]
    for x in (-1.1, 0, 1.1):
        o.append(box(x, 5.4, 1.7, .16, 6.2 if x == 0 else 5.0, .12, STONE, FLOOD, .7))
    # clock over the window
    o += [cyl(0, 41.4, 2.4, 1.75, .25, '#FFF3D4', LAMP, 1.7, seg=16, rot=[90, 0, 0]), box(.35, 41.4, 2.7, .16, 1.3, .1, '#2A2436', yaw=0), box(.45, 41.32, 2.7, .95, .16, .1, '#2A2436')]
    # nave with buttresses and lancet windows, snow on the roof
    o += [box(0, 0, -34, 19, 18, 50, '#B9C6DE', '#6F93D8', .34), gable(0, 18, -34, 20.4, 11.5, 51, SNOW, '#86B4FF', .32)]
    for s in (-1, 1):
        o.append(row(box(s * 10.1, 0, -14, 1.6, 20.5, 1.3, STONE, FLOOD, .5), 8, (0, 0, -6.4)))
        o.append(row(box(s * 9.62, 4, -17.2, .3, 11.5, 2.0, '#FFDDA0', LAMP, 1.35), 7, (0, 0, -6.4)))
        o.append(row(prism([(s * 9.7, -18.2), (s * 9.7, -16.2), (s * 9.5, -17.2)], 15.5, 17.6, '#FFDDA0', LAMP, 1.2, top=.1), 7, (0, 0, -6.4)))
    o += [cyl(0, 0, -59, 9.6, 15, '#B9C6DE', '#6F93D8', .36, seg=14), ball(0, 15, -59, [9.9, 11.5, 9.9], SNOW, '#8FBEFF', .4, half=True, seg=14, rings=4)]
    # forecourt: broad steps and lamps in the snow
    for i in range(3):
        o.append(box(0, 0, 4.5 + i * 1.5, 17 - i * -2.2, .75 - i * .22, 1.6, SNOW, '#9FC6FF', .3))
    for s in (-1, 1):
        for z in (9, 21, 33):
            o += [cyl(s * 11, 0, z, .14, 4.4, '#33405E', seg=6), ball(s * 11, 4.8, z, .55, LAMP, LAMP, 2.3, seg=8, rings=5)]
    return o


def explorer():
    """The bronze explorer in front of the church, on a pedestal like a bow."""
    B, E = '#4F8F84', '#7FE0CC'
    o = [prism([(-2.6, -4), (2.6, -4), (2.2, 1.5), (0, 5.4), (-2.2, 1.5)], 0, 5.2, '#A9A3AE', '#FFC79A', .5, top=.86),
         prism([(-3.2, -4.6), (3.2, -4.6), (2.8, 1.7), (0, 6.6), (-2.8, 1.7)], 0, 1.0, '#8E8A98', '#FFC79A', .42)]
    z = -.6
    o += [cyl(0, 5.2, z, 1.15, 3.0, B, E, .34, top=.62, seg=8), cyl(-.05, 8.0, z, .72, 1.5, B, E, .4, top=.86, seg=8), ball(0, 10.15, z, .46, B, E, .5, seg=8, rings=5),
          loft([[(-1.0, 9.4, z - .3), (1.0, 9.4, z - .3), (1.0, 9.4, z - .6), (-1.0, 9.4, z - .6)], [(-1.6, 5.4, z - .7), (1.6, 5.4, z - .7), (1.6, 5.4, z - 1.3), (-1.6, 5.4, z - 1.3)]], B, E, .28),
          beam((.8, 9.2, z), (1.35, 7.8, z + .5), .34, B, E, .4), beam((1.35, 5.4, z + .55), (1.35, 9.9, z + .55), .14, B, E, .5), beam((-.8, 9.2, z), (-.95, 7.7, z + .6), .34, B, E, .4),
          box(1.35, 9.4, z + .55, .12, .8, .7, B, E, .5)]
    return o

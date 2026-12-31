"""Vehicles, the fish lorry whose roof the hero runs on, and the three local
hazards: snowball, ice crystal, blocks of ice with the catch frozen in."""
import math

from rvk_kit import *  # noqa: F403

BLACK, GLASS, GE = '#0B101C', '#1B2C4C', '#4F86D8'


def wheel(x, y, z, r, w, hub='#9FB2CC'):
    return [cyl(x + w / 2, y, z, r, w, BLACK, '#27324E', .5, seg=12, rot=[0, 0, 90]), cyl(x + (w / 2 + .02 if x > 0 else -w / 2 - .02) + .03, y, z, r * .5, .06, hub, '#7FA0D8', .7, seg=8, rot=[0, 0, 90])]


def lamps(x, y, z, w=.34, h=.22, front=True):
    e = '#FFF3D0' if front else '#FF2A2A'
    return [box(s * x, y, z, w, h, .08, e, e, 2.6) for s in (-1, 1)]


def super_jeep(c='#F0541E'):
    o = []
    for x in (-.86, .86):
        for z in (-1.5, 1.5):
            o += wheel(x, .66, z, .66, .52)
            o.append(box(x, 1.26, z, .62, .14, 1.55, '#1A2236', '#33415F', .5))
    o += [box(0, .75, 0, 1.6, .3, 4.5, '#1A2236', '#33415F', .5), box(0, 1.0, 0, 1.9, .72, 4.7, *paint(c, .5)), box(0, 1.72, -.55, 1.78, .82, 3.0, *paint(c, .4), top=.9), box(0, 1.8, -.55, 1.84, .5, 2.6, GLASS, GE, .75, top=.94),
          box(0, 1.74, .92, 1.5, .62, .16, GLASS, GE, .9, rot=[-24, 0, 0]), box(0, 2.54, -.6, 1.62, .1, 2.7, SNOW, '#9FC0F0', .4), box(0, .78, 2.4, 1.9, .26, .22, '#C9D5E8', '#8FA8D0', .8)]
    o += [row(box(-.6, 2.62, .72, .3, .22, .14, '#FFF6DC', '#FFF0C0', 2.7), 4, (.4, 0, 0)), *lamps(.68, 1.26, 2.37), *lamps(.74, 1.22, -2.38, .22, .3, False), *wheel(.02, 1.55, -2.55, .001, .001)[:0],
          cyl(0, 1.45, -2.62, .55, .34, BLACK, '#27324E', .5, seg=12, rot=[90, 0, 0]), beam((-.92, 1.3, 1.6), (-.92, 2.6, .9), .1, '#1A2236', '#33415F', .5), box(0, 1.38, 2.0, 1.2, .06, .9, WHITE, '#CFE0FF', .8)]
    return o


def plough():
    c = '#FF9A12'
    o = []
    for x in (-.98, .98):
        for z in (-2.2, -1.0, 2.0):
            o += wheel(x, .56, z, .56, .42)
    o += [box(0, .62, -.3, 2.1, .34, 6.2, '#1A2236', '#33415F', .5), box(0, .95, 1.9, 2.4, 1.9, 1.9, *paint(c, .55)), box(0, 1.8, 2.05, 2.46, .8, 1.7, GLASS, GE, .8), box(0, 2.85, 1.9, 2.3, .14, 1.8, SNOW, '#9FC0F0', .4),
          loft([[(-1.0, 1.0, z), (1.0, 1.0, z), (1.22, 2.5, z), (-1.22, 2.5, z)] for z in (-3.3, .8)], *paint(c, .42)), box(0, 2.46, -1.25, 2.2, .3, 3.9, SNOW, '#9FC0F0', .42)]
    # blade with warning stripes, throwing snow
    o.append(loft([[(x, .06, 3.35), (x, .5, 3.2), (x, 1.2, 3.5), (x, 1.2, 3.62), (x, .45, 3.36), (x, .06, 3.5)] for x in (-1.29, 1.29)], '#D8342E', '#C0201C', .8))
    for i in range(5):
        o.append(box(-1.04 + .52 * i, .34, 3.42, .24, .8, .1, WHITE, '#FFF2D8', 1.5, rot=[-12, 0, 18]))
    o += [cyl(s * .75, 2.98, 1.7, .17, .32, '#FF9A12', '#FF8A00', 2.9, seg=8) for s in (-1, 1)] + [box(0, 2.98, 1.7, 1.1, .14, .24, '#FFC04A', '#FFA020', 2.2), *lamps(.85, 1.25, 2.87, .36, .24), *lamps(.95, .8, -3.36, .26, .26, False),
          row(box(-.9, 1.1, -3.33, .26, .9, .06, '#FF3A2A', '#FF3A2A', 1.1), 4, (.6, 0, 0))]
    for i in range(7):
        o.append(ball(-1.15 + .38 * i, .3 + .25 * noise(i, 2), 3.62 + .1 * noise(i), .2 + .1 * noise(i, 3), SNOW, '#CFE4FF', .8, seg=6, rings=4))
    return o


def bus():
    c = '#FFC81E'
    o = []
    for x in (-1.02, 1.02):
        for z in (-2.9, 3.0):
            o += wheel(x, .5, z, .5, .34)
    o += [box(0, .4, 0, 2.46, 1.1, 9.6, *paint(c, .55)), box(0, 1.5, 0, 2.44, 1.05, 9.5, '#2A2010', '#FFDDA0', .8), box(0, 2.5, 0, 2.46, .42, 9.6, *paint(c, .5)), box(0, 2.92, 0, 2.3, .2, 9.3, SNOW, '#9FC0F0', .45)]
    for s in (-1, 1):
        o.append(row(box(s * 1.215, 1.5, -4.6, .06, 1.05, .14, c, dim(c, .5), .8), 7, (0, 0, 1.53)))
        o.append(box(s * 1.24, .95, 0, .03, .1, 9.4, '#1FD8E8', '#1FD8E8', 1.6))
    o += [box(0, 1.2, 4.78, 2.2, 1.25, .1, '#BFE0FF', '#8FC4FF', .95), box(0, 2.54, 4.8, 1.7, .32, .08, '#FFB020', '#FFA010', 2.3), box(0, 1.5, -4.79, 2.0, .9, .08, GLASS, '#FFDDA0', .8), *lamps(.85, .62, 4.82, .4, .24), *lamps(.95, .75, -4.83, .3, .4, False)]
    return o


def snowmobile():
    c = '#18C6B4'
    o = [box(0, .1, -.55, .5, .42, 1.9, BLACK, '#27324E', .5), loft([[(-.42, .35, -1.4), (.42, .35, -1.4), (.36, .85, -1.4), (-.36, .85, -1.4)], [(-.44, .35, .2), (.44, .35, .2), (.38, .85, .2), (-.38, .85, .2)], [(-.5, .35, .7), (.5, .35, .7), (.4, 1.0, .5), (-.4, 1.0, .5)], [(-.22, .4, 1.5), (.22, .4, 1.5), (.14, .62, 1.45), (-.14, .62, 1.45)]], *paint(c, .6)),
         box(0, .85, -.7, .5, .2, 1.3, '#1A2236', '#4A5A84', .6), loft([[(-.34, 1.0, .5), (.34, 1.0, .5), (.24, 1.0, .72), (-.24, 1.0, .72)], [(-.3, 1.42, .25), (.3, 1.42, .25), (.28, 1.42, .3), (-.28, 1.42, .3)]], '#BFF0FF', '#6FD8FF', .9)]
    for s in (-1, 1):
        o += [*poly([(s * .55, .08, .1), (s * .55, .06, 1.35), (s * .55, .3, 1.65)], .14, '#FF5A3A', '#FF4A2A', 1.0), beam((s * .55, .1, .8), (s * .28, .5, .7), .09, '#9FB2CC', '#7FA0D8', .6), box(s * .16, .72, 1.12, .2, .14, .3, '#FFF6DC', '#FFF0C0', 2.7)]
        # rider: jacket, arms, legs
        o += [beam((s * .2, 1.6, -.42), (s * .32, 1.28, .22), .16, '#FF5A3A', '#D83A1E', .8), beam((s * .2, 1.05, -.55), (s * .38, .8, -.05), .2, '#26324E', '#4A5A84', .7), beam((s * .38, .8, -.05), (s * .4, .42, -.2), .16, '#26324E', '#4A5A84', .7)]
    o += [box(0, 1.02, -.62, .5, .72, .34, '#FF5A3A', '#D83A1E', .8, rot=[14, 0, 0]), ball(0, 1.94, -.4, .21, '#F4F7FF', '#BFD4FF', .9, seg=8, rings=6), box(0, 1.88, -.21, .3, .14, .1, '#13203A', '#4FC4FF', .8), box(0, .8, -1.45, .6, .14, .08, '#FF2A2A', '#FF2A2A', 2.6)]
    return o


def fish_lorry():
    """Refrigerated lorry with the day's catch: roof at 3.2 m, 14 m long."""
    W2, WE = '#EAF2FF', '#7FA8DC'
    o = []
    for x in (-1.12, 1.12):
        for z in (-5.6, -4.4, 1.6, 4.9):
            o += wheel(x, .52, z, .52, .36)
    o += [box(0, .55, 0, 2.3, .4, 13.6, '#1A2236', '#33415F', .5), box(0, .95, -1.55, 2.72, 2.1, 10.7, W2, WE, .72), box(0, .8, 5.3, 2.6, 2.25, 3.0, *paint('#1E78E0', .6)), box(0, 1.75, 5.55, 2.66, .8, 2.3, GLASS, GE, .82), box(0, 1.7, 6.8, 2.3, .95, .12, '#BFE0FF', '#8FC4FF', 1.0),
          box(0, 3.05, 0, 2.8, .15, 14, '#E4F0FF', '#8FB8E8', .42), box(0, .95, 3.85, 2.3, 1.9, .2, '#1A2236', '#33415F', .5), *lamps(.95, .95, 6.84, .42, .28), *lamps(1.05, .7, -6.95, .3, .3, False), box(0, .95, -6.93, 2.5, 2.0, .08, W2, WE, .8), box(0, .95, -6.99, .1, 2.0, .06, '#5A6C92', '#7FA0D8', .7)]
    for s in (-1, 1):
        x = s * 1.385
        o += [box(x, 1.02, -1.55, .05, .26, 10.6, '#1FD8E8', '#1FC8E0', 1.6), box(x, 2.9, 0, .06, .12, 14, CYAN, CYAN, 2.0)]
        # cod in one stroke of light
        c = '#FF8A3A'
        F = [(-3.2, 1.95), (-2.1, 2.5), (-.4, 2.68), (1.2, 2.3), (1.9, 1.95), (1.2, 1.62), (-.4, 1.45), (-2.1, 1.6), (-3.2, 1.95), (-4.3, 2.6), (-3.95, 1.95), (-4.3, 1.35), (-3.2, 1.95)]
        o += poly([(x * 1.012, y, z - .6) for z, y in F], .13, c, c, 2.0) + [box(x * 1.015, 2.08, .75, .05, .17, .17, WHITE, WHITE, 2.2)]
        o.append(row(cyl(x * 1.01, 2.42, -6.4, .015, .42, '#DFFBFF', '#BFF3FF', 1.5, top=.075, seg=3), 11, (0, 0, 1.28)))
    return o


# ------------------------------------------------------------------- hazards
def snowball():
    o = [ball(0, 0, 0, 1.17, '#F6FAFF', '#9CC6FF', .8, seg=16, rings=10, smooth=True)]
    n = 22
    for i in range(n):
        a = 2 * math.pi * i / n
        P = lambda x, rr=1.17: (x, math.sin(a) * rr, math.cos(a) * rr)
        deg = -math.degrees(a)
        for x, c in ((0, ['#FF3348', '#FFFFFF'][i % 2]), (-.27, ['#FFFFFF', '#2468E8'][i % 2]), (.27, ['#FFFFFF', '#2468E8'][i % 2])):
            rr = 1.18 if x == 0 else 1.15
            o.append(_cell(P(x, rr), deg, .27, .34, c))
    for i in range(7):                # twigs it has rolled over
        a, x = i * 2.4, (-1) ** i * (.62 + .1 * (i % 3))
        rr = math.sqrt(1.17 ** 2 - x * x)
        p = (x, math.sin(a) * rr, math.cos(a) * rr)
        o.append(beam([v * .95 for v in p], [p[0] * 1.35, p[1] * 1.12, p[2] * 1.12], .07, '#8A5A34', '#B06A34', .8))
    return o


def _cell(p, deg, w, h, c):
    return box(p[0], p[1] - h / 2, p[2], w, h, .1, c, c, 1.05, rot=[deg, 0, 0])


def ice_crystal():
    """A snowflake as big as a door, hung from its top point."""
    c, o = '#DDF8FF', []
    o.append(lathe(0, 0, 0, [(.02, -.62), (.44, -.28), (.44, .28), (.02, .62)], '#BFF2FF', '#4FD0FF', 1.25, seg=6))
    o.append(torus(0, 0, 0, .72, .07, 'z', CYAN, '#7FF0FF', 2.2, seg=6))
    for i in range(6):
        a = math.pi / 2 + i * math.pi / 3
        u, v = math.cos(a), math.sin(a)
        o.append(beam((u * .35, v * .35, 0), (u * 1.45, v * 1.45, 0), .2, c, '#8FEBFF', 1.7))
        o.append(ball(u * 1.46, v * 1.46, 0, .13, WHITE, '#DFFBFF', 2.6, seg=6, rings=4))
        for r0, k in ((.72, .46), (1.06, .34)):
            for s in (-1, 1):
                b = a + s * math.radians(58)
                o.append(beam((u * r0, v * r0, 0), (u * r0 + math.cos(b) * k, v * r0 + math.sin(b) * k, 0), .13, c, CYAN, 1.9))
    return o


def ice_blocks():
    """Low wall of three blocks of ice, a fish frozen into the outer ones."""
    o = [box(0, 0, 0, 2.86, .12, 1.05, SNOW, '#8FB8F0', .5)]
    for i, (w, h) in enumerate(((.92, .86), (.9, .98), (.92, .8))):
        x = (i - 1) * .945
        o += [box(x, .06, 0, w, h, .8, '#3FB4F4', '#1E8CE8', .85, top=.95), box(x, .06 + h, 0, w * .96, .1, .78, SNOW, '#E4FAFF', 1.2)]
        o.append(beam((x - w * .48, .02 + h, .42), (x + w * .48, .02 + h, .42), .075, '#DFFBFF', '#9FF4FF', 2.5))
        for s in (-1, 1):
            o.append(beam((x + s * w * .485, .1, .42), (x + s * w * .465, h, .4), .05, '#DFFBFF', '#7FE8FF', 1.8))
        if i != 1:
            k = 1 if i == 0 else -1
            o += [ball(x, .5, .41, [.27, .13, .05], '#FF8A3A', '#FF7A24', 1.7, seg=8, rings=4), loft([[(x - k * .22, .5, .4), (x - k * .4, .64, .4), (x - k * .4, .36, .4)], [(x - k * .22, .5, .45), (x - k * .4, .64, .45), (x - k * .4, .36, .45)]], '#FF8A3A', '#FF7A24', 1.7), box(x + k * .16, .5, .45, .045, .045, .03, BLACK)]
        else:
            for s in (-1, 1):                 # chevrons: jump
                o.append(beam((x, .7, .43), (x + s * .24, .46, .43), .085, WHITE, '#FFF2C8', 2.4))
                o.append(beam((x, .48, .43), (x + s * .24, .24, .43), .085, WHITE, '#FFF2C8', 2.4))
    return o

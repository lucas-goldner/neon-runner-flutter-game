"""San Francisco: vehicles, the cable car and the city's own obstacles.

Vehicles: origin on the ground at the centre, front = +z."""
import math

from sf_kit import *  # noqa: F401,F403

HEAD, TAIL = '#FFF2D8', '#FF3528'


def wheels(w, z0, z1, r=.34, hub=CREAM):
    o = []
    for s in (-1, 1):
        for z in (z0, z1):
            o += [cyl(s * (w / 2 - .13) - .13 * 1, r, z, r, .26, '#12131E', seg=10, rot=[0, 0, -90]), cyl(s * (w / 2 - .13) + (.14 if s > 0 else -.17), r, z, r * .55, .04, hub, hub, .8, seg=8, rot=[0, 0, -90])]
    return o


def lights(w, y, z0, z1, d=.17):
    o = []
    for s in (-1, 1):
        o += [box(s * w * .36, y, z1, .34, d * 1.5, .1, HEAD, HEAD, 2.6), box(s * w * .38, y, z0, .3, d * 1.3, .1, TAIL, TAIL, 2.4)]
    return o


def yellow_cab():
    """Hill Cab: tall yellow saloon with a mint belt and a lit roof sign."""
    Y, E = '#F0B020', '#FFB52A'
    o = [box(0, .32, 0, 1.86, .62, 4.5, Y, E, .5), box(0, .92, -.1, 1.8, .2, 4.3, MINT, MINT, .8), box(0, 1.1, -.25, 1.66, .56, 2.5, '#1C2036', LAV, .28, top=.86), box(0, 1.62, -.25, 1.42, .1, 2.1, Y, E, .6),
         box(0, 1.72, -.2, .92, .3, .34, WHITE, LAMP, 2.2), box(0, .28, 2.24, 1.8, .24, .16, '#D8D4E0', CREAM, .5), box(0, .28, -2.24, 1.8, .24, .16, '#D8D4E0', CREAM, .5)]
    for s in (-1, 1):
        o += [box(s * .935, .52, -.1, .03, .2, 2.6, INK, INK, .1), rep(box(s * .945, .54, -1.2, .03, .16, .3, CREAM, CREAM, 1.0), 5, 0, 0, .55)]
    return o + wheels(1.9, 1.42, -1.4) + lights(1.86, .62, -2.27, 2.27)


def street_van():
    """Boxy old van painted like a streetcar: mint, cream and orange."""
    M, C = '#4CB8A0', '#F2E2C4'
    o = [box(0, .34, 0, 2.06, .95, 4.9, M, MINT, .5), box(0, 1.29, 0, 2.1, .14, 4.94, ORANGE, ORANGE, 1.1), box(0, 1.43, 0, 2.0, .92, 4.8, C, '#FFDCA8', .5), box(0, 2.35, 0, 1.86, .16, 4.6, M, MINT, .5),
         box(0, 1.52, 2.4, 1.72, .7, .08, '#20263E', LAV, .35), box(0, 1.6, -2.4, 1.3, .56, .08, '#FFD08A', WARM, .8), ball(0, .98, 2.46, (.34, .34, .1), CREAM, LAMP, 2.2, seg=10, rings=4)]
    for s in (-1, 1):
        o += [rep(box(s * 1.01, 1.56, -1.8, .04, .58, .82, '#FFD08A', WARM, .95), 4, 0, 0, 1.12), beam((s * 1.05, .7, -2.3), (s * 1.05, .7, 2.3), .06, CREAM, CREAM, 1.0)]
    o += [box(0, 2.5, -.4, 1.1, .2, 2.4, '#D8A060', '#FFB060', .4), box(0, .3, 2.46, 2.0, .22, .14, CREAM, CREAM, .7)]
    return o + wheels(2.1, 1.5, -1.5, .36) + lights(2.0, .72, -2.48, 2.48)


def convertible():
    """Rose convertible with fins, the roof down for the last of the sun."""
    P, E = '#E0607E', '#FF7090'
    o = [box(0, .3, 0, 1.92, .5, 4.9, P, E, .55), box(0, .8, 1.45, 1.8, .16, 1.9, P, E, .66), box(0, .8, -1.75, 1.8, .16, 1.3, P, E, .66), box(0, .62, -.32, 1.6, .2, 1.8, '#F2E2C4', CREAM, .5),
         box(0, .8, -.72, 1.5, .42, .26, '#F2E2C4', CREAM, .6), box(0, .74, .1, 1.5, .34, .22, '#F2E2C4', CREAM, .6), box(0, .84, .72, 1.56, .5, .05, '#9ACBE8', '#9ADFFF', .7, rot=[-24, 0, 0]), box(0, .5, 0, 1.96, .07, 4.94, WHITE, WHITE, 1.1)]
    for s in (-1, 1):
        o += [loft([[(s * .92, .8, -1.2), (s * .8, .8, -1.2), (s * .8, .84, -1.2), (s * .92, .84, -1.2)], [(s * .95, .8, -2.5), (s * .78, .8, -2.5), (s * .82, 1.18, -2.5), (s * .92, 1.18, -2.5)]], P, E, .8),
              box(s * .86, .86, -2.5, .16, .24, .1, TAIL, TAIL, 2.8)]
    return o + wheels(1.94, 1.5, -1.5, .34, WHITE) + lights(1.9, .56, -2.47, 2.47)


def cargo_bike():
    """Delivery tricycle: a big crate of flowers and bread in front, a lamp."""
    o = [box(0, .45, .55, 1.4, .8, 1.3, '#D88A3C', '#FFA850', .55), box(0, 1.25, .55, 1.5, .1, 1.4, MINT, MINT, 1.3), beam((0, .5, -.1), (0, .62, -1.1), .12, ORANGE, ORANGE, 1.0), beam((0, .55, -.75), (0, 1.12, -.9), .1, ORANGE, ORANGE, 1.0),
         box(0, 1.1, -.9, .26, .1, .42, '#5A3A30', '#A06040', .4), beam((0, .5, -.05), (0, 1.35, -.18), .1, ORANGE, ORANGE, 1.0), beam((-.42, 1.35, -.18), (.42, 1.35, -.18), .1, CREAM, CREAM, 1.0)]
    for i, c in enumerate((ROSE, LAV, CREAM, ORANGE, ROSE)):
        o.append(ball(-.5 + i * .25, 1.45, .4 + (i % 2) * .3, .24, c, c, .95, seg=6, rings=4))
    for s, z, rr in ((-1, .6, .42), (1, .6, .42), (0, -1.15, .42)):
        x = s * .8
        o += [torus(x, rr, z, rr - .04, .06, '#1C2036', CREAM, .7, axis='x', seg=14, sides=4), beam((x, .1, z), (x, .8, z), .05, CREAM, CREAM, .7), beam((x, rr, z - .36), (x, rr, z + .36), .05, CREAM, CREAM, .7)]
    o += [box(0, .8, 1.24, .34, .3, .1, HEAD, HEAD, 2.8), box(0, .85, -1.36, .24, .2, .08, TAIL, TAIL, 2.8), beam((0, 1.1, -1.25), (0, 2.5, -1.35), .05, CREAM, CREAM, .8), prism([(0, -1.4), (0, -1.9), (.03, -1.65)], 2.05, 2.5, ORANGE, ORANGE, 1.6)]
    return o


def pod():
    """Driverless pod: a white bean with a spinning eye and a light belt."""
    o = [loft([[(x * .97, y, z * 1.55) for x, z in ((-.7, -1), (.7, -1), (1, -.55), (1, .55), (.7, 1), (-.7, 1), (-1, .55), (-1, -.55))] if k == 0 else
               [(x * k, y, z * 1.55 * k) for x, z in ((-.7, -1), (.7, -1), (1, -.55), (1, .55), (.7, 1), (-.7, 1), (-1, .55), (-1, -.55))] for y, k in ((.3, .9), (.7, 1.0), (1.0, 1.0))], '#ECE8F4', '#CFC4FF', .5),
         loft([[(x * k, y, z * 1.55 * k) for x, z in ((-.7, -1), (.7, -1), (1, -.55), (1, .55), (.7, 1), (-.7, 1), (-1, .55), (-1, -.55))] for y, k in ((1.0, .97), (1.62, .84))], '#1C2036', LAV, .5),
         loft([[(x * k, y, z * 1.55 * k) for x, z in ((-.7, -1), (.7, -1), (1, -.55), (1, .55), (.7, 1), (-.7, 1), (-1, .55), (-1, -.55))] for y, k in ((1.62, .86), (1.84, .7))], '#ECE8F4', '#CFC4FF', .6),
         loft([[(x * k, y, z * 1.55 * k) for x, z in ((-.7, -1), (.7, -1), (1, -.55), (1, .55), (.7, 1), (-.7, 1), (-1, .55), (-1, -.55))] for y, k in ((.92, 1.02), (1.02, 1.02))], LAV, LAV, 2.0),
         cyl(0, 1.84, 0, .3, .14, INK, seg=10), cyl(0, 1.98, 0, .24, .2, MINT, MINT, 2.2, seg=10), cyl(0, 2.18, 0, .28, .07, WHITE, WHITE, 1.0, seg=10)]
    for s in (-1, 1):
        o += [cyl(s * .92, 1.0, 1.2, .07, .36, MINT, MINT, 1.6, seg=6)]
    return o + wheels(1.9, .95, -.95, .32, LAV) + lights(1.3, .6, -1.5, 1.5)


def cable_car_parts():
    """Hillside cable car: open front with benches and poles, closed cabin
    behind, clerestory lettering; flat roof at 3.2 m."""
    MA, ME, C, CE = '#8E2A38', '#D8404C', '#F0DFC0', '#FFDCA8'
    L, W, H = 12.4, 2.7, 3.2
    o = [box(0, .42, 0, W, .2, L, '#4A2A30', ME, .3), box(0, .2, 0, 1.7, .24, 9.4, '#1A1C2C'), box(0, H - .16, 0, W + .1, .16, L + .2, '#B8A890', CREAM, .18), box(0, H - .5, 0, W - .06, .34, L - .1, C, CE, .62),
         rep(box(0, H - .45, L / 2 - .02, .5, .22, .06, ORANGE, ORANGE, 1.6), 1)]
    # closed cabin in the rear
    o += [box(0, .62, -2.7, W, 1.06, 6.8, MA, ME, .5), box(0, 1.68, -2.7, W + .04, .1, 6.84, GOLD, GOLD, 1.0), box(0, 1.78, -2.7, W - .12, .94, 6.7, '#0E0F18', WARM, .85),
          rep(box(0, 1.76, -6.02, W + .02, 1.0, .16, C, CE, .7), 7, 0, 0, 1.107)]
    # open section: benches facing out, posts, a grip lever and the bell
    for s in (-1, 1):
        o += [box(s * .62, .62, 3.35, .5, .5, 4.4, MA, ME, .5), box(s * .3, 1.1, 3.35, .12, .62, 4.4, '#C88848', '#FFA850', .5), box(s * (W / 2 - .1), .5, 3.35, .5, .12, 4.8, '#C88848', '#FFA850', .55),
              rep(box(s * (W / 2 - .07), .6, 1.15, .1, H - 1.1, .1, CREAM, CREAM, 1.0), 5, 0, 0, 1.2)]
    o += [box(0, .5, 5.95, W, 1.2, .3, MA, ME, .55), box(0, 1.72, 5.95, W + .03, .1, .34, GOLD, GOLD, 1.0), ball(0, 1.12, 6.12, (.38, .38, .12), HEAD, HEAD, 2.8, seg=10, rings=4), box(0, .28, 6.2, 2.2, .3, .3, ORANGE, ORANGE, .8),
          box(0, 2.72, 3.4, .3, .1, 4.2, LAMP, LAMP, 1.8), box(-.95, .75, 6.12, .26, .26, .08, TAIL, HEAD, 2.0), box(.95, .75, 6.12, .26, .26, .08, TAIL, HEAD, 2.0)]
    for s in (-1, 1):
        o += [box(s * .95, .8, -6.12, .3, .3, .08, TAIL, TAIL, 2.6)]
        for z in (-4.2, 3.6):
            for d in (-.75, .75):
                o.append(cyl(s * .72 - .1, .36, z + d, .36, .2, '#2A2C3E', '#8A8CA8', .3, seg=8, rot=[0, 0, -90]))
    return o


def sourdough():
    """A loaf the size of a door, rolling on its crust."""
    R, C, E = 1.15, '#B8702C', '#F09038'
    o = [lathe(0, 0, 0, [[0, -1.02], [.62, -.98], [.95, -.72], [R, -.32], [R, .32], [.95, .72], [.62, .98], [0, 1.02]], C, E, .62, seg=14, rot=[0, 0, 90])]
    for i in range(7):                       # scored crust, floury and glowing
        a = 2 * math.pi * i / 7
        c, s = math.cos(a), math.sin(a)
        o.append(beam((-.55, (R + .01) * c, (R + .01) * s), (.55, (R + .01) * math.cos(a + .28), (R + .01) * math.sin(a + .28)), .2, '#FFF0D0', '#FFE2A8', 1.35))
    for e in (-1, 1):
        o += [torus(e * .86, 0, 0, .74, .09, '#FFF0D0', '#FFE2A8', 1.3, axis='x', seg=14, sides=4)]
        for a in (0, 90):
            q = math.radians(a + 45)
            o.append(beam((e * 1.02, -.5 * math.cos(q), -.5 * math.sin(q)), (e * 1.02, .5 * math.cos(q), .5 * math.sin(q)), .15, '#FFF0D0', '#FFE2A8', 1.5))
    return o


def bell_buoy():
    """An orange channel buoy: float, cage, bell and a white-hot lantern."""
    F, E = '#D8402A', '#FF5A36'
    o = [lathe(0, 0, 0, [[.12, -1.3], [.8, -1.1], [1.25, -.62], [1.25, -.3], [1.02, -.08], [.2, -.02]], F, E, .8, seg=12), lathe(0, 0, 0, [[1.27, -.58], [1.3, -.46], [1.27, -.34]], WHITE, WHITE, 1.7, seg=12),
         lathe(0, .05, 0, [[.5, 0], [.46, .1], [.3, .32], [.16, .46], [0, .5]], GOLD, GOLD, 1.0, seg=10), cyl(0, .72, 0, .36, .09, F, E, 1.0, seg=10), ball(0, .98, 0, .24, WHITE, '#FFF2D0', 3.0, seg=8, rings=6), cyl(0, 1.2, 0, .1, .1, F, E, 1.0, seg=6)]
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        o += [beam((.86 * math.cos(a), -.1, .86 * math.sin(a)), (.3 * math.cos(a), .76, .3 * math.sin(a)), .1, F, E, 1.1)]
    o += [torus(0, .3, 0, .62, .045, WHITE, WHITE, 1.3, axis='y', seg=12, sides=4)]
    return o


def crab_crates():
    """Three crab pots under a string of bulbs, claws out."""
    o = []
    for x, w in ((-.98, .92), (0, .96), (.98, .92)):
        c = '#B87A40' if x else '#4C9A8A'
        o += [box(x, 0, 0, w, .82, .96, c, '#FFA050' if x else MINT, .42), box(x, .26, .02, w + .02, .07, .98, '#3A2430'), box(x, .54, .02, w + .02, .07, .98, '#3A2430')]
        k = ball(x, .9, .14, (.32, .15, .22), '#FF5A2C', '#FF5A2C', 1.3, seg=8, rings=4)
        o += [k] + [beam((x + s * .24, .9, .24), (x + s * .4, 1.0, .5), .1, '#FF5A2C', '#FF6A3C', 1.5) for s in (-1, 1)] + [ball(x + s * .4, 1.02, .52, .09, '#FF7A4C', '#FF6A3C', 1.7, seg=5, rings=3) for s in (-1, 1)]
    o += [box(0, .82, .46, 2.92, .1, .08, GOLD, GOLD, 2.0), box(0, .82, -.46, 2.92, .1, .08, GOLD, GOLD, 2.0)]
    for i in range(7):
        o.append(ball(-1.32 + i * .44, .74, .54, .075, WHITE, [WHITE, MINT, ROSE][i % 3], 2.8, seg=5, rings=3))
    return o

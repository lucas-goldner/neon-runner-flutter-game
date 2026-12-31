"""What moves: taxi, buggy, sound truck, bus, the yellow tram, drum, cable car
cabin and the coconut stall."""
from rio_base import *

GLASS, GLASS_E, TYRE = '#141C2E', '#6AB8FF', '#12131A'


def wheels(xs, zs, r=.34, w=.24, hub='#C8D0DC'):
    o = []
    for z in zs:
        for e in (-1, 1):
            o += [lying(e * xs, r, z, r, w, TYRE, seg=10), lying(e * (xs + .02), r, z, r * .52, w + .02, hub, WHITE, .5, seg=8)]
    return o


def lamps(w, y, zf, zr, h=.17, bw=.36):
    o = []
    for e in (-1, 1):
        o += [box(e * w, y, zf, bw, h, .08, WHITE, '#FFF4D8', 2.6), box(e * w, y + .04, zr, bw, h, .08, RED, RED, 2.4)]
    return o


def body(prof, w, col, e, g, top=1.0):
    """Side profile [[z, y], ...] pulled across the width."""
    a, b = [(-w / 2 * (top if y > .95 else 1), y, z) for z, y in prof], [(w / 2 * (top if y > .95 else 1), y, z) for z, y in prof]
    return loft([a, b], col, e, g)


def taxi():
    """Yellow city taxi with a blue band along the doors."""
    Y = '#FFC21A'
    o = [box(0, .3, 0, 1.84, .56, 4.5, Y, '#FFB010', .85), box(0, .84, .02, 1.74, .16, 4.36, Y, '#FFB010', .9), loft([[(-.84, .98, -1.75), (.84, .98, -1.75), (.84, .98, 1.15), (-.84, .98, 1.15)], [(-.68, 1.48, -1.2), (.68, 1.48, -1.2), (.68, 1.48, .45), (-.68, 1.48, .45)]], GLASS, GLASS_E, .42),
         box(0, 1.46, -.38, 1.38, .09, 1.7, Y, '#FFB010', .9), box(0, .56, 0, 1.88, .24, 3.9, '#1550D8', '#1E6BFF', 1.3), box(0, 1.55, -.3, .74, .22, .3, WHITE, WHITE, 2.3), box(0, .22, 0, 1.9, .14, 4.3, '#20222C')]
    for e in (-1, 1):
        o += [box(e * .8, 1.0, .1, .06, .46, .08, Y, '#FFB010', .8), box(e * .99, .98, .85, .2, .16, .24, Y, '#FFB010', .8)]
    return o + wheels(.84, (-1.4, 1.42)) + lamps(.66, .6, 2.27, -2.27) + [box(0, .42, -2.28, .52, .16, .04, WHITE, WHITE, 1.0)]


def buggy():
    """Open beach buggy with a surfboard on the roll bar."""
    C = '#FF3F8E'
    o = [body([(-1.75, .42), (1.75, .42), (1.85, .62), (1.55, .86), (.75, .98), (.55, .66), (-.75, .66), (-.95, 1.02), (-1.6, .98), (-1.85, .7)], 1.5, C, PINK, .85), box(0, .5, 0, 1.9, .12, 1.9, SUN, SUN, 1.1)]
    for z in (-1.25, 1.25):
        for e in (-1, 1):
            o += [lying(e * .86, .4, z, .4, .4, TYRE, seg=10), lying(e * .88, .4, z, .22, .42, SUN, SUN, 1.0, seg=8), box(e * .84, .82, z, .46, .1, .98, C, PINK, .9)]
    for e in (-1, 1):
        o += [ball(e * .5, .86, 1.62, .2, WHITE, '#FFF4D8', 2.6, seg=8, rings=5), box(e * .6, .72, -1.84, .26, .16, .06, RED, RED, 2.4), box(e * .36, .66, -.3, .5, .55, .16, WHITE, TURQ, .8), box(e * .36, .62, -.05, .5, .12, .5, WHITE, TURQ, .8)]
        o += poly([(e * .68, .9, .72), (e * .66, 1.45, .3)], .07, WHITE, WHITE, 1.0) + poly([(e * .68, .9, -.75), (e * .62, 1.66, -.62), (0, 1.72, -.62)], .1, WHITE, WHITE, 1.1)
    o += [beam((-.66, 1.45, .3), (.66, 1.45, .3), .07, WHITE, WHITE, 1.0), ball(0, 1.86, -.3, (.34, .07, 1.75), TURQ, TURQ, 1.3, seg=10, rings=4), box(0, 1.92, -.3, .07, .03, 3.0, SUN, SUN, 1.8), torus(-.35, 1.08, .42, .17, .035, INK, WHITE, .4, seg=10)]
    return o


def sound_truck():
    """Little samba truck: a wall of loudspeakers and strings of bulbs."""
    B = '#5A1FC0'
    o = [box(0, .45, -.55, 2.2, .3, 5.2, '#20162E', VIOLET, .4), box(0, .5, 2.35, 2.1, 1.5, 1.4, '#FF6A1E', ORANGE, .85), box(0, 1.5, 2.3, 1.96, .72, 1.25, GLASS, GLASS_E, .45), box(0, 2.2, 2.25, 2.0, .1, 1.3, '#FF6A1E', ORANGE, .95),
         box(0, .75, -.75, 2.2, 2.45, 4.4, B, VIOLET, .7), box(0, 3.2, -.75, 2.36, .14, 4.6, SUN, SUN, 1.8), box(0, .8, -.75, 2.36, .14, 4.6, PINK, PINK, 1.8)]
    for e in (-1, 1):                       # speakers on both sides
        for i, z in enumerate((-2.2, -.75, .7)):
            for y, r in ((1.45, .5), (2.55, .34)):
                o += [lying(e * 1.12, y, z, r, .08, INK, INK, .1, seg=10), lying(e * 1.15, y, z, r * .45, .1, WHITE, (TURQ, SUN, PINK)[i], 1.6, seg=8)]
        o += [rep(box(e * 1.18, 3.36, -2.8, .16, .16, .16, WHITE, WARM, 2.5), 9, 0, 0, .52)]
    for x, y, r in ((-.52, 1.5, .46), (.52, 1.5, .46), (-.52, 2.6, .42), (.52, 2.6, .42)):      # and at the back, towards the hero
        o += [disc(x, y, -2.95, r, .06, INK, INK, .1, seg=12), torus(x, y, -3.02, r, .06, TURQ if y > 2 else PINK, TURQ if y > 2 else PINK, 2.0, seg=14), disc(x, y, -3.0, r * .42, .08, WHITE, SUN, 1.6, seg=8)]
    for i, x in enumerate((-.7, 0, .7)):    # horns
        o.append(cyl(x, 3.32, 1.0 - .2 * (i % 2), .12, .8, SUN, GOLD, 1.2, top=.4, seg=8, rot=[60, 0, 0]))
    return o + wheels(.95, (-2.0, 2.2), r=.42, w=.3) + lamps(.76, .82, 3.08, -3.0)


def bus():
    """City bus in carnival stripes."""
    o = [box(0, .4, 0, 2.46, 2.65, 9.8, '#1AB89A', '#10C8A0', .62), box(0, 3.05, 0, 2.36, .16, 9.6, WHITE, WHITE, .8), box(0, 1.6, 0, 2.5, .95, 9.2, GLASS, '#FFD890', .85), box(0, .95, 0, 2.52, .24, 9.82, PINK, PINK, 1.4), box(0, 1.25, 0, 2.52, .16, 9.82, SUN, SUN, 1.5),
         box(0, 1.35, 4.88, 2.2, 1.35, .1, GLASS, GLASS_E, .4), box(0, 2.76, 4.92, 1.7, .26, .06, INK, SUN, 2.2), box(0, 1.55, -4.88, 2.0, 1.0, .1, GLASS, '#FFD890', .7), box(0, 2.72, -4.92, 1.2, .24, .06, INK, SUN, 2.0)]
    for e in (-1, 1):
        o += [rep(box(e * 1.25, 1.6, -3.9, .05, .95, .12, '#1AB89A', '#10C8A0', .7), 7, 0, 0, 1.3), box(e * 1.26, .5, 3.4, .04, 2.0, 1.0, GLASS, WARM, .7)]
        for i in range(4):                  # painted waves
            o.append(box(e * 1.26, .52 + .1 * (i % 2), -3.6 + 1.9 * i, .03, .26, 1.5, WHITE, (SUN, WHITE)[i % 2], 1.0))
    return o + wheels(1.1, (-3.0, 3.1), r=.48, w=.3) + lamps(.95, .62, 4.92, -4.92, h=.2)


def bonde():
    """The open yellow tram: benches, posts, a flat roof 3.2 m up."""
    Y, E, D = '#FFC21A', '#FFAE10', '#143A6A'
    L, z1 = 13.4, 6.7
    o = [box(0, 3.02, 0, 2.9, .18, L, '#C8901A', E, .5), box(0, .42, 0, 2.6, .3, L - .5, '#5A3418', '#C8703A', .5), box(0, .16, 0, 1.9, .28, 9.4, '#1A1C26')]
    for e in (-1, 1):
        o += [box(e * 1.36, .34, 0, .3, .12, L - 1.2, '#3A2A1E', E, .6), box(e * 1.4, 2.78, 0, .1, .28, L, Y, E, 1.0), box(e * 1.45, 2.72, 0, .05, .06, L, WHITE, WARM, 2.2), box(e * 1.28, .72, 0, .08, .34, L - .7, Y, E, .85), box(e * 1.325, .82, 0, .03, .1, L - .8, D, '#1E6BFF', 1.2),
              rep(box(e * 1.3, .72, -5.5, .12, 2.2, .12, Y, E, .8), 9, 0, 0, 1.375)]
        # end panels with a big headlamp
        zz = e * (z1 - .1)
        o += [box(0, .42, zz, 2.56, 1.2, .2, Y, E, .95), box(0, 1.02, zz + e * .11, 2.5, .18, .03, D, '#1E6BFF', 1.3), box(0, 2.72, zz, 2.6, .32, .16, Y, E, 1.0), box(0, 2.78, zz + e * .1, 1.7, .2, .04, INK, WHITE, 1.9),
              cyl(0, .68, zz + (.12 if e > 0 else -.12), .26, .1, WHITE, '#FFF4D8' if e > 0 else RED, 2.6, seg=12, rot=[90 * e, 0, 0])]
        for x in (-1.2, 0, 1.2):
            o.append(box(x, 1.6, zz, .1, 1.2, .14, Y, E, .85))
        for x in (-.95, .95):
            o.append(box(x, .5, zz + e * .12, .3, .16, .06, WHITE, WHITE if e > 0 else RED, 2.2))
    for i in range(7):                      # benches and lamps under the roof
        z = -5.1 + 1.7 * i
        o += [box(0, .72, z, 2.3, .42, .5, '#7A3E1A', '#D87A2A', .6), box(0, 1.1, z - .24, 2.3, .55, .08, '#7A3E1A', '#D87A2A', .75), ball(0, 2.84, z + .6, .12, WHITE, WARM, 2.6, seg=6, rings=4)]
    for z in (-3.1, 3.1):
        for e in (-1, 1):
            o += [lying(e * .78, .36, z - .7, .36, .12, '#2A2C38', WARM, .15, seg=10), lying(e * .78, .36, z + .7, .36, .12, '#2A2C38', WARM, .15, seg=10)]
    return o


def surdo_roller(r=1.2, w=2.5):
    """Bass drum rolling on its rim: skins left and right, axis along x."""
    o = [lying(0, 0, 0, r * .9, w - .3, '#1428A0', '#2446FF', .85, seg=18)]
    for i in range(12):                     # lozenges and tension rods
        a = 2 * math.pi * i / 12
        c, s = math.cos(a), math.sin(a)
        col = (SUN, PINK, TURQ)[i % 3]
        o += [beam((-w / 2 + .1, c * r * .97, s * r * .97), (w / 2 - .1, c * r * .97, s * r * .97), .07, WHITE, WHITE, 1.6), box(0, c * r * .92 - .24, s * r * .92, 1.0, .48, .1, col, col, 1.5, rot=[-math.degrees(a) + 90, 0, 0])]
    for e in (-1, 1):
        x = e * (w / 2 - .12)
        o += [torus(x, 0, 0, r - .08, .1, SUN, SUN, 2.0, axis='x', seg=24), lying(x, 0, 0, r * .86, .1, WHITE, WHITE, 1.05, seg=18), lying(x + e * .04, 0, 0, r * .5, .08, PINK, PINK, 1.6, seg=16), lying(x + e * .07, 0, 0, r * .3, .08, SUN, SUN, 1.7, seg=5)]
    return o


def cabin(far=False, r=1.0):
    """Bubble of the cable car, about 2 r wide, front along z."""
    prof = [(.35, -.82), (.78, -.62), (.95, -.25), (1.0, .1), (.92, .48), (.66, .78), (.3, .9)]
    n = 8 if far else 12
    o = [lathe(0, 0, 0, prof[:3], SUN, '#FFB010', 1.15, seg=n, stretch=[.86, 1.1]), lathe(0, 0, 0, prof[2:5], '#123A5A', TURQ, 1.0, seg=n, stretch=[.86, 1.1]), lathe(0, 0, 0, prof[4:], WHITE, WHITE, 1.1, seg=n, stretch=[.86, 1.1])]
    if not far:
        o += [ring(box(0, -.24, .0, .06, .72, .06, WHITE, WHITE, 1.4), 12, .84, 1.07), torus(0, -.25, 0, .97, .05, PINK, PINK, 2.3, axis='y', seg=18, stretch=None)]
        o[-1].pop('stretch')
    return o


def cabin_swinger(R=1.4):
    o = moved(cabin(), 0, -.06, 0, k=R * .93)
    o += [cyl(0, R * .72, 0, .3, R * .28, '#8A90B0', WHITE, .8, seg=8), box(0, R * .9, 0, .5, .12, 1.2, PINK, PINK, 1.9)]
    for e in (-1, 1):                       # carnival lights front and back
        o += [ball(0, -.55 * R, e * R * .88, .16, WHITE, WHITE, 2.6, seg=7, rings=5), ball(.42 * R, -.5 * R, e * R * .76, .12, RED, RED, 2.4, seg=6, rings=4), ball(-.42 * R, -.5 * R, e * R * .76, .12, RED, RED, 2.4, seg=6, rings=4)]
        for i, x in enumerate((-.44, -.15, .15, .44)):
            o.append(box(x * R, -.02, e * R * (.98 - .35 * abs(x)), .2, .62, .06, WHITE, (TURQ, WARM)[i % 2], 1.7))
    return o


def coconuts():
    """Kiosk counter full of green coconuts, straws and bulbs."""
    o = [box(0, 0, 0, 2.7, .62, .95, '#A8561E', ORANGE, .75), box(0, .1, .49, 2.72, .16, .04, SUN, SUN, 1.5), box(0, .36, .49, 2.72, .16, .04, PINK, PINK, 1.6), box(0, .62, 0, 2.8, .1, 1.1, WHITE, WHITE, 1.4), box(0, .6, .57, 2.8, .1, .06, SUN, SUN, 2.4)]
    for i in range(6):
        x = -1.1 + .44 * i
        o += [ball(x, .9, .22, (.23, .24, .23), '#22C04A', '#2BE05A', 1.0, seg=8, rings=5), cyl(x, 1.08, .22, .1, .05, WHITE, WHITE, 1.3, seg=6)]
        if i % 2:
            o.append(beam((x, 1.08, .22), (x + .06, 1.15, .3), .045, PINK, PINK, 2.2))
        if i < 5:
            o.append(ball(x + .22, .88, -.22, (.23, .24, .23), '#1AA83E', '#22C850', .9, seg=7, rings=4))
    return o

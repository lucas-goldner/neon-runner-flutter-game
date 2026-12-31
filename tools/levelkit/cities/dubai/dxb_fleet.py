"""Dubai: everything on wheels (and one on rotors), and the moving hazards."""
import math

from dxb_base import AMBER, CHROME, DARK, GOLD, INDIGO, MAGENTA, PEARL, SAND, TIMBER, TURQ, TYRE, WARM, ball, beam, box, cyl, lathe, loft, mix, poly, prism, rep, side, torus

C, S = lambda d: math.cos(math.radians(d)), lambda d: math.sin(math.radians(d))
HEAD, TAIL = '#F4FAFF', '#FF2A2A'


def wheel(x, z, r, w=.3, rim=CHROME, e=None):
    """Lying cylinder with a lit rim."""
    return [cyl(x, r - w / 2, z, r, w, TYRE, '#1A1E2A', .2, seg=10, rot=[0, 0, 90], pivot=[x, r, z]),
            cyl(x + math.copysign(w * .52, x), r - .03, z, r * .62, .06, rim, e or rim, .8, seg=8, rot=[0, 0, 90], pivot=[x + math.copysign(w * .52, x), r, z])]


def wheels(half, zf, zb, r, w=.3, rim=CHROME, e=None):
    return [q for x in (-half, half) for z in (zf, zb) for q in wheel(x, z, r, w, rim, e)]


def lights(half, y, zf, zb, w=.5, h=.1, tail=TAIL):
    return [box(e * (half - w / 2 - .05), y, zf, w, h, .08, HEAD, HEAD, 2.4) for e in (-1, 1)] + [box(0, y + .05, zb, half * 1.86, h, .08, tail, tail, 2.2)]


def supercar(body='#FF7A1E', glow=AMBER, line=TURQ):
    """Wedge on wheels."""
    lo = [(-2.2, .28), (2.35, .24), (2.4, .42), (1.0, .78), (-1.9, .92), (-2.28, .8)]
    o = [side(lo, .98, body, glow, .62), side([(1.05, .74), (.05, 1.17), (-.75, 1.19), (-2.0, .9)], .84, '#0C1526', '#2A4A80', .5, inset=.6),
         side([(.05, 1.17), (-.7, 1.2), (-.7, 1.24), (.05, 1.21)], .56, body, glow, .7)]
    o += [box(e * .985, .5, -.2, .04, .07, 3.4, line, line, 2.0) for e in (-1, 1)]
    o += [box(e * .8, .9, -2.0, .08, .34, .4, DARK, '#26304A', .4) for e in (-1, 1)] + [box(0, 1.22, -2.05, 1.94, .07, .46, body, glow, .8), box(0, .22, 2.3, 1.8, .06, .3, line, line, 1.6),
          box(0, .25, -2.24, 1.3, .22, .1, DARK, '#26304A', .4)] + [cyl(e * .28, .42, -2.36, .11, .1, CHROME, '#5FB8FF', 2.0, seg=8, rot=[90, 0, 0]) for e in (-1, 1)]
    return o + wheels(.92, 1.42, -1.38, .37, .32, CHROME, GOLD) + lights(.98, .55, 2.2, -2.3, .5, .07)


def police():
    """Patrol hypercar: white and dark green, blue-red light bar, no livery."""
    o = supercar('#F2F5FA', '#C8D8FF', '#19B87A')
    o += [box(e * .99, .58, .1, .03, .2, 2.3, '#0E7A50', '#17B878', 1.1) for e in (-1, 1)]
    return o + [box(-.32, 1.25, -.35, .58, .13, .26, '#FF2A3A', '#FF2A3A', 2.6), box(.32, 1.25, -.35, .58, .13, .26, '#2A62FF', '#2A62FF', 2.6), box(0, 1.25, -.35, .08, .13, .26, PEARL, PEARL, 2.0)]


def offroader():
    """White desert off-roader with a roof tent, sand boards and a lamp bar."""
    o = [box(0, .62, 0, 1.96, .72, 4.5, '#F0ECE2', '#D8CCB8', .5), box(0, 1.34, -.62, 1.8, .74, 3.1, '#F0ECE2', '#D8CCB8', .5, top=.95), box(0, 1.42, -.62, 1.84, .5, 2.9, '#101C30', '#FFD08A', .42, top=.96),
         box(0, .62, 2.3, 1.7, .5, .12, DARK, '#26304A', .5), box(0, 2.1, -.6, 1.62, .1, 2.8, '#3A3F50', '#5A6480', .5), box(0, 2.2, -1.0, 1.5, .34, 1.7, '#B98A4E', AMBER, .55),
         box(0, 2.22, .72, 1.4, .16, .12, PEARL, '#FFF4D0', 2.6), box(0, .5, 2.42, 1.9, .16, .22, CHROME, '#8FA0C0', .7), box(0, .86, -2.42, .76, .76, .24, TYRE, '#2A3040', .4)]
    o += [box(e * 1.0, .98, 0, .05, .16, 4.2, GOLD, GOLD, 1.3) for e in (-1, 1)] + [box(e * .8, 2.2, .1, .2, .12, 1.3, MAGENTA, MAGENTA, 1.3) for e in (-1, 1)]
    return o + wheels(.92, 1.42, -1.42, .46, .34, '#D8CCB8', WARM) + lights(.98, .98, 2.3, -2.28, .42, .24)


def taxi():
    """Cream saloon with a magenta roof."""
    o = [side([(-2.3, .34), (2.3, .34), (2.38, .72), (1.3, .92), (-2.2, .98), (-2.36, .8)], .94, '#F1E3C2', '#D9B98A', .55), side([(1.25, .9), (.55, 1.42), (-1.2, 1.46), (-1.95, .96)], .84, '#142036', '#FFD08A', .42, inset=.68),
         side([(.55, 1.41), (-1.2, 1.45), (-1.2, 1.55), (.5, 1.52)], .72, MAGENTA, MAGENTA, 1.1), box(0, 1.55, -.3, .74, .24, .3, '#FFF3C4', '#FFE08A', 2.4)]
    o += [box(e * .95, .62, -.05, .03, .15, 4.2, MAGENTA, MAGENTA, 1.2) for e in (-1, 1)] + [box(0, .46, 2.36, 1.1, .2, .06, DARK, '#30384E', .6)]
    return o + wheels(.88, 1.42, -1.42, .35, .28) + lights(.94, .7, 2.32, -2.34, .46, .14)


def sky_taxi():
    """Flying taxi skimming the lane: a glass pod under four lift rings."""
    o = [ball(0, 1.05, .1, (.98, .72, 2.1), '#EAF0FA', '#A9C4F6', .5, seg=12, rings=6), ball(0, 1.32, .85, (.78, .56, 1.25), '#0E1E38', TURQ, .55, seg=10, rings=5), box(0, .28, 0, .5, .1, 2.6, TURQ, TURQ, 2.4),
         beam((0, 1.25, -1.5), (0, 1.85, -2.7), .26, '#D9E2F2', '#A9C4F6', .5), box(0, 1.8, -2.7, 1.5, .08, .5, GOLD, GOLD, 1.4)]
    for e in (-1, 1):
        for z in (1.35, -1.35):
            o += [beam((e * .5, 1.2, z * .8), (e * .82, 1.62, z), .14, '#D9E2F2', '#A9C4F6', .5), torus(e * .72, 1.68, z, .52, .07, PEARL, TURQ, 2.0, axis='y', seg=12, sides=4), cyl(e * .72, 1.64, z, .44, .05, '#3FA0C8', TURQ, .8, seg=8)]
        o.append(ball(e * .5, .5, 0, (.18, .1, .9), TURQ, TURQ, 1.8, seg=6, rings=4))
    return o + [box(e * .45, .86, 2.02, .3, .1, .1, HEAD, HEAD, 2.6) for e in (-1, 1)] + [box(0, 1.0, -1.98, 1.0, .1, .1, TAIL, TAIL, 2.4)]


def metro():
    """Driverless metro car, blue-white, flat roof at 3.2 m."""
    L = 14.0
    o = [box(0, .5, 0, 2.7, 2.46, L - .5, '#E9F0FA', '#A8C6F4', .36), box(0, 2.96, 0, 2.62, .24, L - .4, '#8FA4C8', '#7FA0E0', .35), box(0, .16, 0, 2.3, .36, L - 1.6, '#161C2C', '#2A3450', .4),
         box(0, 1.55, 0, 2.76, .92, L - 1.3, '#0C1526', '#CDE8FF', .85), box(0, .62, 0, 2.76, .42, L - .6, '#1C62D8', '#2F7BFF', 1.0), box(0, 1.1, 0, 2.77, .09, L - .55, TURQ, TURQ, 2.0),
         box(0, 2.62, 0, 2.77, .08, L - .55, PEARL, PEARL, 1.6)]
    for z in (-4.3, 0, 4.3):
        o += [box(0, .7, z + e * .72, 2.8, 2.2, .07, '#D7E4F8', '#BFD8FF', .9) for e in (-1, 1)]
    for s in (-1, 1):                              # raked glass noses: no cab, front seats with a view
        z = s * (L / 2 - .26)
        o += [box(0, 1.3, z, 2.4, 1.5, .5, '#0C1526', TURQ, .5, top=.94), box(0, .55, z, 2.5, .72, .5, '#1C62D8', '#2F7BFF', .9), box(0, 2.72, z, 1.5, .2, .52, DARK, GOLD, 2.0)]
        o += [box(e * .92, .86, z + s * .06, .5, .16, .5, HEAD if s > 0 else TAIL, HEAD if s > 0 else TAIL, 2.6) for e in (-1, 1)]
    return o + [rep(box(-.95, .02, z - .4, .5, .5, .8, TYRE, '#30384E', .4), 2, dx=1.9) for z in (-5, 5)]


def pearl():
    """A giant pearl rolling in a gold cage. The cage turns round x."""
    R = 1.2
    o = [ball(0, 0, 0, .98, '#FBF2FF', '#F3D9F4', .85, seg=14, rings=9, smooth=True)]
    for i in range(3):
        o.append(torus(0, 0, 0, R - .06, .075, '#E0A030', GOLD, 1.5, axis='z', seg=18, sides=4, rot=[0, 60 * i, 0], pivot=[0, 0, 0]))
    o += [torus(x, 0, 0, r, .07, '#E0A030', GOLD, 1.5, axis='x', seg=16, sides=4) for x, r in ((0, R - .06), (.62, .96), (-.62, .96))]
    for i in range(6):
        a = 60 * i
        o.append(ball(0, C(a) * (R - .05), S(a) * (R - .05), .15, TURQ, TURQ, 2.2, seg=6, rings=4))
    return o + [ball(e * 1.14, 0, 0, .17, MAGENTA, MAGENTA, 2.2, seg=6, rings=4) for e in (-1, 1)]


def fanous():
    """Big pierced gold lantern on a chain."""
    R, o = 1.4, []
    prof = [(.34, -1.06), (.8, -.78), (1.04, -.2), (1.0, .3), (.62, .74), (.3, .98)]
    o.append(lathe(0, 0, 0, [(r * .9, y) for r, y in prof], '#FFE9B0', '#FFB43A', 1.5, seg=8))
    for i in range(8):                             # ribs and pierced stars
        a = 45 * i + 22.5
        o += poly([(C(a) * r * 1.0, y, S(a) * r * 1.0) for r, y in prof[::1]], .11, '#7A4A16', GOLD, .8)
    for i in range(8):
        a = 45 * i + 45
        for y, r, q in ((.04, .97, .3), (-.52, .88, .2)):
            c, s = C(a) * r * .97, S(a) * r * .97
            t = (-S(a) * q, C(a) * q)
            col = [TURQ, MAGENTA][i % 2]
            o += [beam((c - t[0], y, s - t[1]), (c + t[0], y, s + t[1]), .1, col, col, 1.9), beam((c, y - q, s), (c, y + q, s), .1, col, col, 1.9)]
    o += [torus(0, y, 0, r, .08, '#B07A20', GOLD, 1.3, axis='y', seg=16, sides=4) for y, r in ((-.2, 1.06), (.32, 1.02), (-.8, .8))]
    o += [lathe(0, .95, 0, [(.42, 0), (.3, .16), (.16, .24), (.12, .45)], '#B07A20', GOLD, 1.0, seg=8), cyl(0, -1.32, 0, .1, .28, '#B07A20', GOLD, 1.4, top=.36, seg=8), ball(0, -1.36, 0, .13, MAGENTA, MAGENTA, 2.2, seg=6, rings=4)]
    return o


def bars():
    """Stacked gold bars on a dark pallet, bright along the top edge."""
    o = [box(0, 0, 0, 2.76, .16, 1.1, '#241A2C', MAGENTA, .4)]
    bar = lambda x, y, w: prism([(x - w / 2, -.5), (x + w / 2, -.5), (x + w / 2, .5), (x - w / 2, .5)], y, y + .27, '#D8921E', '#FFAA1E', .72, top=.86)
    for k, (n, w) in enumerate(((4, .66), (3, .66), (2, .66))):
        o += [bar((i - (n - 1) / 2) * .69, .16 + k * .28, w) for i in range(n)]
    o += [box(0, .995, z, 1.3, .06, .07, PEARL, '#FFE9A0', 2.6) for z in (-.41, .41)]
    for e in (-1, 1):
        o += [box(e * .85, .715, z, .3, .05, .06, PEARL, '#FFE08A', 2.2) for z in (-.41, .41)] + [box(e * 1.19, .435, z, .3, .05, .06, PEARL, '#FFD060', 1.9) for z in (-.41, .41)]
    return o + [box(0, .03, .56, 2.7, .09, .05, TURQ, TURQ, 2.0), box(0, .03, -.56, 2.7, .09, .05, TURQ, TURQ, 2.0)]

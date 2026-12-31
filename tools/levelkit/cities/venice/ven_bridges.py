"""What the hero runs through: the bridges, the harlequin arches, the passage
under a house. Origin = the way at water level, +z = running direction."""
import math

from ven_kit import (AMBER, AQUA, BRICK, CANDLE, COBALT, DARK, GOLD, IRON, ISTRIA, LAMP, LEAD, MARBLE, MILK, OAK, ROSEGOLD, RUBY, SALMON, TEAL, TILE, VIOLET, WHITE, WOOD,
                     Wall, ball, beam, box, disc, gable, lancet, lathe, line, loft, round_top, row, torus)

WARM = '#FFA85C'


def lantern(x, y, z, s=1.0, c=LAMP, g=1.9):
    return lathe(x, y, z, [[.06 * s, 0], [.2 * s, .08 * s], [.28 * s, .62 * s], [.05 * s, .9 * s]], c, c, g, seg=6)


def span(top, under, xs, z0, z1, color, e, g):
    """A bridge body along x: skin between two curves."""
    return loft([[(x, under(x), z0), (x, under(x), z1), (x, top(x), z1), (x, top(x), z0)] for x in xs], color, e, g)


def curve(f, xs, z, t, color, e, g):
    return line([(x, f(x), z) for x in xs], t, color, e, g)


def ripples(under, xs, zs, c=AQUA):
    """Light of the water dancing under an arch."""
    return [q for k, z in enumerate(zs) for q in line([(x, under(x) - .06, z + (.35 if (i + k) % 2 else -.35)) for i, x in enumerate(xs)], .09, c, c, 1.2)]


def scalzi():
    """The single stone arch by the station, 40 m wide."""
    def under(x):
        return max(-.4, 1.4 + 8.7 * (1 - (x / 21.5) ** 2)) if abs(x) < 21.5 else -.4

    def top(x):
        return 11.0 - 6.6 * min(1, abs(x) / 30) ** 1.7
    xs = [-30, -25, -21.5, -20, -16.5, -12.5, -8.4, -4.2, 0, 4.2, 8.4, 12.5, 16.5, 20, 21.5, 25, 30]
    mid = xs[2:-2]
    P = [span(top, under, xs, -3.9, 3.9, ISTRIA, '#D9C4AE', .3)]
    for sg in (-1, 1):
        P.append(loft([[(x, top(x) - .1, sg * 3.6), (x, top(x) - .1, sg * 4.05), (x, top(x) + 1.0, sg * 4.05), (x, top(x) + 1.0, sg * 3.6)] for x in xs[::2]], MARBLE, ISTRIA, .5))
        P += curve(lambda x: top(x) + 1.05, xs[::2], sg * 3.85, .16, LAMP, LAMP, 1.5)
        P += curve(lambda x: under(x) + .3, mid, sg * 3.95, .34, MARBLE, MILK, .75)
        P += [box(x, top(x) + 1.0, sg * 3.85, .28, 1.7, .28, IRON, '#5C7090', .5) for x in (-22, -8, 8, 22)]
        P += [lantern(x, top(x) + 2.6, sg * 3.85, 1.2) for x in (-22, -8, 8, 22)]
        P.append(torus(0, 10.3, sg * 3.95, .75, .16, 'z', GOLD, GOLD, 1.1, seg=10, sides=3))
    P += ripples(under, [-13, -8.4, -4.2, 0, 4.2, 8.4, 13], (-2.2, 0, 2.2))
    return P


def rialto():
    """The famous one: a broad stone arch that carries two rows of shops up to
    a portico. The hero runs along the canal and through the arch."""
    HW, D = 16.0, 11.6

    def under(x):
        if abs(x) >= HW:
            return -.4
        rr = (HW ** 2 + 8.8 ** 2) / (2 * 8.8)
        return 10.4 - (rr - math.sqrt(rr * rr - x * x))

    def top(x):
        return 13.0 - 9.0 * max(0, abs(x) - 3.2) / 27.0
    xs = [-31, -24, -16, -15.2, -13, -10, -6.6, -3.2, 0, 3.2, 6.6, 10, 13, 15.2, 16, 24, 31]
    P = [span(top, under, xs, -D, D, '#DCCFBC', '#C9A98E', .32)]
    for sg in (-1, 1):
        z = sg * (D + .15)
        P += curve(lambda x: under(x) + .45, xs[2:-2], z, .55, MARBLE, MILK, .7)
        P += curve(lambda x: top(x) - .25, [-31, -17, -3.2, 3.2, 17, 31], z, .5, MARBLE, MILK, .6)
        # balustrade with a line of light
        bx = [-31, -17, -3.2, 3.2, 17, 31]
        P.append(loft([[(x, top(x), sg * (D - .5)), (x, top(x), sg * D), (x, top(x) + 1.15, sg * D), (x, top(x) + 1.15, sg * (D - .5))] for x in bx], MARBLE, ISTRIA, .45))
        P += curve(lambda x: top(x) + 1.2, bx, sg * (D - .2), .18, LAMP, LAMP, 1.6)
        w = Wall(0, 0, sg * D, 0 if sg > 0 else 180)
        for s2 in (-1, 1):
            P += [w.pane(disc(1.15, 10), s2 * 18.6, 7.2, .25, '#C9A98E', AMBER, .7), w.pane(disc(.7, 8), s2 * 18.6, 7.2, .4, MARBLE, MILK, .7)]
            P += [w.pane(round_top(2.6, 4.2), s2 * 24.6, .1, .2, DARK, WARM, .9), w.box(s2 * 20.8, -.4, 1.1, top(20.8), .7, MARBLE, ISTRIA, .42)]
        # the arcade of the shops, stepping up to the middle
        a = Wall(0, 0, sg * 7.6, 0 if sg > 0 else 180)
        for k in range(6):
            for s2 in (-1, 1):
                x = 5.75 + k * 3.72
                y = top(x + 1.86) - .1
                h = 5.5 + (top(x - 1.86) - top(x + 1.86)) * .5
                P.append(a.box(s2 * x, y, 3.74, h, 1.0, ISTRIA, '#E3C6A8', .36))
                P.append(a.pane(round_top(2.5, 4.1), s2 * x, y + 1.0, .12, '#5A2E18', [WARM, LAMP, AMBER][k % 3], 1.25, n=1.0))
                P.append(a.box(s2 * x, y + h, 3.9, .4, 1.5, MARBLE, MILK, .62))
        P += [a.box(0, 12.6, 8.0, 7.9, 1.5, ISTRIA, '#EAD0B2', .42), a.pane(round_top(4.4, 6.4), 0, 13.0, .14, '#6B3417', '#FFB765', 1.5, n=1.5)]
        P += [a.box(s2 * 3.35, 12.9, .75, 6.4, .5, MARBLE, MILK, .7, n=1.5) for s2 in (-1, 1)] + [a.box(0, 20.4, 9.0, .6, 2.0, MARBLE, MILK, .7)]
        P.append(a.pane([(-4.5, 0), (4.5, 0), (0, 2.5)], 0, 21.0, 1.6, ISTRIA, '#EAD0B2', .5))
        P.append(a.pane([(-3.3, .35), (3.3, .35), (0, 2.0)], 0, 21.0, .1, '#C98A4A', GOLD, .8, n=1.6))
    # roofs between the two rows
    for s2 in (-1, 1):
        P.append(loft([[(s2 * x, top(x) + h, -7.9), (s2 * x, top(x) + h, 7.9), (s2 * x, top(x) + h + 1.7, 0)] for x, h in ((3.9, 5.6), (27.5, 5.0))], TILE, '#C25F38', .3))
    P.append(gable(0, 21.0, 0, 9.2, 2.4, 18.0, TILE, '#C25F38', .32))
    P += ripples(under, [-14, -10, -6.6, -3.2, 0, 3.2, 6.6, 10, 14], (-8, -4, 0, 4, 8))
    P += [lantern(s2 * 9.2, under(9.2) - 1.3, z, 1.5, '#FFC48A', 1.8) for s2 in (-1, 1) for z in (-7, 0, 7)]
    return P


def little_bridge(col=BRICK, lamp=LAMP, w=2.6, crown=9.5, half=11.0, cat=False):
    """One of four hundred: a brick arch from house to house."""
    def under(x):
        return crown - 2.1 * (abs(x) / 8.6) ** 2.2 if abs(x) < 8.8 else 3.0

    def top(x):
        return crown + .75 - 2.0 * (abs(x) / half) ** 1.5
    xs = [-half, -8.8, -7.4, -5, -2.5, 0, 2.5, 5, 7.4, 8.8, half]
    P = [span(top, under, xs, -w / 2, w / 2, col, '#B06A4C', .34)]
    for sg in (-1, 1):
        P += curve(lambda x: under(x) + .2, xs[1:-1], sg * (w / 2 + .03), .3, MARBLE, MILK, .8)
        P += curve(lambda x: top(x) + .95, xs[::2], sg * w / 2, .1, IRON, '#8FA6C8', .8)
        P += [box(x, top(x), sg * w / 2, .08, .95, .08, IRON, '#8FA6C8', .7) for x in (-9, -6, -3, 0, 3, 6, 9)]
    P += [box(0, crown + .7, -w / 2, .12, 1.7, .12, IRON, '#8FA6C8', .7), lantern(0, crown + 2.3, -w / 2, 1.3, lamp, 2.0)]
    P += ripples(under, [-7, -3.5, 0, 3.5, 7], (0,))
    if cat:
        x, y, z = 3.4, top(3.4) + .98, -w / 2
        P += [ball(x, y + .28, z, [.2, .3, .17], '#0C0E16', '#1D2440', .5, seg=6, rings=4), ball(x, y + .68, z, .17, '#0C0E16', '#1D2440', .5, seg=6, rings=4)]
        P += [box(x + s * .07, y + .68, z - .16, .06, .05, .04, '#D8FF6A', '#D8FF6A', 2.6) for s in (-1, 1)]
        P += [box(x + s * .1, y + .82, z, .07, .13, .06, '#0C0E16', '#1D2440', .5, top=.2) for s in (-1, 1)] + [beam((x + .15, y + .1, z), (x + .75, y - .35, z), .09, '#0C0E16', '#1D2440', .5)]
    return P


def sotoportego(depth=15.0):
    """The canal slips under a house: beams, lanterns, a votive light."""
    P = []
    H = 17.5
    for z, a in ((-depth / 2, 180), (depth / 2, 0)):
        w = Wall(0, 0, z, a)
        for sg in (-1, 1):
            P.append(w.box(sg * 9.0, -.3, 3.6, 8.3, .5, SALMON, '#C9745A', .3))
        P.append(w.pane([(-10.8, 7.7), (10.8, 7.7), (10.8, H), (-10.8, H)], 0, 0, .5, SALMON, '#C9745A', .3))
        P += [w.box(0, 7.55, 14.6, .45, .8, MARBLE, MILK, .75), w.box(0, H, 22.4, .5, 1.1, MARBLE, MILK, .55)]
        P += [w.box(sg * 7.25, -.3, .55, 8.0, .75, MARBLE, MILK, .6) for sg in (-1, 1)]
        P.append(w.box(0, 9.0, 7.4, 4.1, .1, MARBLE, ISTRIA, .5, n=.5))
        P += [w.pane(lancet(1.0, 3.5), (j - 2) * 1.35, 9.2, .1, DARK, WARM, 1.2, n=.6) for j in range(5)]
        P.append(w.box(0, 8.5, 8.2, 1.1, 1.1, MARBLE, MILK, .6, n=.4))
        P += [w.pane(lancet(1.0, 2.6), sg * 7.0, 9.6, .1, DARK, WARM, 1.0, n=.5) for sg in (-1, 1)]
        P += [w.pane(lancet(.9, 2.1), u, 14.0, .1, DARK, WARM if k % 2 else '#4F6596', 1.0, n=.5) for k, u in enumerate((-7, -3.5, 0, 3.5, 7))]
    P += [box(sg * 10.4, -.3, 0, .8, H, depth, SALMON, '#C9745A', .22) for sg in (-1, 1)] + [box(0, 7.9, 0, 21.2, .3, depth, WOOD, '#8A5433', .5)]
    n = int(depth / 1.5)
    P.append(row(box(0, 7.45, -depth / 2 + 1.2, 19, .42, .4, OAK, '#C27A3E', .75), n, (0, 0, (depth - 2.4) / (n - 1))))
    P += [lantern(sg * 7.7, 6.4, z, 1.0, '#FFC48A', 1.7) for z in (-3.4, 3.4) for sg in (-1, 1)]
    for sg in (-1, 1):   # wall lights, the kind that burn day and night
        w = Wall(sg * 10.0, 0, 0, -90 * sg)
        P += [w.box(0, 2.2, 1.5, 2.1, .3, MARBLE, MILK, .7), w.pane(round_top(1.0, 1.5), 0, 2.45, .1, '#1E3A6E', COBALT, .9, n=.3), w.pane([(-.9, 0), (.9, 0), (0, .7)], 0, 4.3, .4, MARBLE, MILK, .8)]
        P += [w.box(u, 2.35, .1, .28, .1, CANDLE, CANDLE, 2.6, n=.45) for u in (-.3, 0, .3)]
    P.append(gable(0, H + .5, 0, 22.6, 2.4, depth + .8, TILE, '#C25F38', .32, yaw=0))
    return P


def bridge_of_sighs():
    """The closed white bridge between the palace and the prison."""
    def under(x):
        return 9.4 - 1.7 * (abs(x) / 8.4) ** 2 if abs(x) < 8.6 else 6.9
    xs = [-10.8, -8.6, -6.6, -3.4, 0, 3.4, 6.6, 8.6, 10.8]

    def roof(x):
        return 17.0 - 2.1 * (abs(x) / 10.8) ** 2
    P = [span(roof, under, xs, -2.6, 2.6, '#EFE8DD', '#DCCBB8', .42)]
    P.append(loft([[(x, roof(x), -3.1), (x, roof(x), 3.1), (x, roof(x) + .45, 3.1), (x, roof(x) + .45, -3.1)] for x in xs], MARBLE, MILK, .7))
    P.append(loft([[(x, roof(x) + .45, -2.2), (x, roof(x) + .45, 2.2), (x, roof(x) + 1.3 + 1.0 * math.cos(x / 10.8 * 1.5), 0)] for x in xs], LEAD, '#8AA0BC', .5))
    for sg in (-1, 1):
        w = Wall(0, 0, sg * 2.6, 0 if sg > 0 else 180)
        z = sg * 2.68
        P += curve(lambda x: under(x) + .25, xs[1:-1], z, .5, MARBLE, MILK, .85)
        P += curve(lambda x: 11.0 - .3 * (x / 10.8) ** 2, xs[::2], z, .3, MARBLE, MILK, .8)
        for u in (-3.9, 3.9):   # two grated windows
            P += [w.pane(round_top(3.3, 3.5), u, 11.5, .12, MARBLE, MILK, .7), w.pane(round_top(2.6, 2.9), u, 11.7, .1, DARK, WARM, 1.15, n=.12)]
            P += [w.box(u + k * .52, 11.7, .1, 2.5, .08, '#EFE8DD', MILK, .75, n=.22) for k in (-2, -1, 0, 1, 2)] + [w.box(u, 11.7 + j * .75, 2.6, .1, .08, '#EFE8DD', MILK, .75, n=.22) for j in (1, 2)]
        P += [w.box(u, 11.0, .55, 5.2, .4, MARBLE, MILK, .62) for u in (-7.4, -1.05, 1.05, 7.4)]
        P += [w.pane(disc(.95, 10), 0, 13.6, .3, MARBLE, MILK, .7), w.pane(disc(.6, 8), 0, 13.6, .2, '#C9A55A', GOLD, 1.0, n=.3)]
        P += [torus(u, 16.3 - .4 * abs(u) / 7, z, .55, .13, 'z', MARBLE, MILK, .85, seg=8, sides=3) for u in (-7, -4, 4, 7)]
        P += [ball(u, under(u) + .75, sg * 2.8, [.32, .42, .26], MARBLE, MILK, .7, seg=6, rings=4) for u in (-7.4, -3.7, 0, 3.7, 7.4)]
    P += ripples(under, [-8, -5, -2.5, 0, 2.5, 5, 8], (-1.3, 1.3))
    return P


def straw_bridge():
    """The white stone bridge at the mouth of the small canal."""
    def under(x):
        return 9.0 - 1.5 * (abs(x) / 8.4) ** 2 if abs(x) < 9 else 3.0

    def top(x):
        return 10.0 - 2.2 * (abs(x) / 15) ** 1.4
    xs = [-15, -9, -7, -3.5, 0, 3.5, 7, 9, 15]
    P = [span(top, under, xs, -4.2, 4.2, ISTRIA, '#D9C4AE', .32)]
    for sg in (-1, 1):
        P.append(loft([[(x, top(x), sg * 3.8), (x, top(x), sg * 4.2), (x, top(x) + 1.05, sg * 4.2), (x, top(x) + 1.05, sg * 3.8)] for x in xs[::2]], MARBLE, ISTRIA, .5))
        P += curve(lambda x: top(x) + 1.1, xs[::2], sg * 4.0, .16, LAMP, LAMP, 1.5) + curve(lambda x: under(x) + .25, xs[1:-1], sg * 4.25, .4, MARBLE, MILK, .75)
        P += [box(x, top(x) + 1.0, sg * 4.0, .22, 1.5, .22, IRON, '#8FA6C8', .7) for x in (-10, 10)] + [lantern(x, top(x) + 2.4, sg * 4.0, 1.2, ROSEGOLD, 2.0) for x in (-10, 10)]
    return P + ripples(under, [-8, -4, 0, 4, 8], (-2, 2))


def harlequin(cols=(RUBY, GOLD, TEAL, WHITE), k=0, r=9.6, face=None):
    """A gate of coloured lozenges, standing in the water on both sides."""
    P, n = [], 16
    pt = lambda a, q, z: (q * math.cos(a), 1.0 + q * 1.02 * math.sin(a), z)
    for i in range(n):
        a, b = math.pi * i / n, math.pi * (i + 1) / n
        c = cols[(i + k) % len(cols)]
        d = cols[(i + k + 2) % len(cols)]
        P.append(loft([[pt(a, r, z), pt(b, r, z), pt(b, r + 2.3, z), pt(a, r + 2.3, z)] for z in (-.8, .8)], c, c, .72))
        m = (a + b) / 2
        for z0, z1 in ((-.95, -.8), (.8, .95)):
            P.append(loft([[pt(m, r + .12, z), pt(b - .02, r + 1.15, z), pt(m, r + 2.18, z), pt(a + .02, r + 1.15, z)] for z in (z0, z1)], d, d, .95))
    for i in range(0, n + 1):
        x, y, _ = pt(math.pi * i / n, r + 2.45, 0)
        P.append(box(x, y, -.75, .34, .34, .34, MILK, '#FFDDA8', 2.3))
    for sg in (-1, 1):
        x = sg * (r + 1.15)
        P += [box(x, -.4, 0, 3.4, 1.5, 3.0, '#3A2A5C', VIOLET, .5), box(x, 1.05, 0, 3.7, .2, 3.3, GOLD, GOLD, 1.3)]
    if face:
        P += face
    return P

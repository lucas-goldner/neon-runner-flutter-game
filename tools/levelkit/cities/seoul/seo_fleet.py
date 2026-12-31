"""Seoul: taxis, buses, scooters, the metro car, and the moving hazards."""
import math

from seo_kit import (CYAN, D_GREEN, D_RED, DARK, GOLD, MINT, PINK, SILVER, VIOLET, WARM, WHITE, Fr, ball, beam, box, cyl, lathe, loft, pane, poly, rep)

F = Fr()
GLASS, COOL = '#0E1622', '#BFE6FF'


def wheels(w, zs, r=.36):
    o = []
    for z in zs:
        for e in (-1, 1):
            o += [cyl(F, e * (w / 2 - .12), r, z, r, .24, '#14161E', seg=10, rot=[0, 0, 90], pivot=[-e * (w / 2 - .12), r, z]),
                  cyl(F, e * (w / 2 - .02), r, z, r * .55, .24, SILVER, WHITE, .5, seg=6, rot=[0, 0, 90], pivot=[-e * (w / 2 - .02), r, z])]
    return o


def lamps(w, y, zf, zr, s=.36):
    o = []
    for e in (-1, 1):
        o += [box(F, e * (w / 2 - s * .75), y, zf, s, s * .62, .1, WHITE, '#FFF6DC', 2.8), box(F, e * (w / 2 - s * .75), y, zr, s, s * .62, .1, '#FF2A2A', '#FF2A2A', 2.8)]
    return o


def taxi():
    """Silver above, orange below, a lit dome on the roof."""
    S, k = '#CBD4E2', ('#B9CBE8', .42)
    O, q = '#FF7A1E', ('#FF7A1E', .75)
    o = [box(F, 0, .3, 0, 1.92, .4, 4.7, O, *q), box(F, 0, .68, 0, 1.9, .3, 4.7, S, *k), box(F, 0, .96, 1.6, 1.78, .12, 1.4, S, *k), box(F, 0, .96, -1.85, 1.78, .14, 1.0, O, *q),
         box(F, 0, .96, -.2, 1.74, .6, 2.8, GLASS, COOL, .14, top=.82), box(F, 0, 1.55, -.2, 1.42, .08, 2.2, S, *k), box(F, 0, .66, 0, 1.95, .07, 4.6, WHITE, WHITE, 1.7),
         ball(F, 0, 1.76, -.1, (.5, .2, .26), '#FFF0C0', GOLD, 2.6, seg=8, rings=5), box(F, 0, 1.6, -.1, 1.1, .08, .4, DARK), box(F, 0, .72, -2.38, .9, .18, .05, WHITE, WHITE, .9)]
    o += [box(F, e * .9, 1.0, -.2, .05, .4, 1.9, GLASS, WARM, .45) for e in (-1, 1)]
    for e in (-1, 1):                              # mirrors, pillars, handles, a dotted band along the doors
        o += [box(F, e * 1.0, 1.02, .95, .2, .16, .12, O, *q), pane(F, e * .925, .96, -.25, .1, .6, S, *k, along=True), pane(F, e * .955, .8, -.55, .22, .06, WHITE, WHITE, .8, along=True),
              pane(F, e * .955, .8, .45, .22, .06, WHITE, WHITE, .8, along=True), rep(pane(F, e * .985, .5, -1.0, .14, .1, WHITE if e > 0 else WHITE, WHITE, 1.3, along=True), 9, (0, 0, .25), F)]
    o += [box(F, 0, .3, z, 1.7, .16, .1, '#2A3142', SILVER, .3) for z in (2.38, -2.38)] + [rep(pane(F, 0, .5 + .0, 2.365, 1.0, .05, SILVER, WHITE, .9), 3, (0, .1, 0), F)]
    return o + lamps(1.9, .66, 2.36, -2.38) + wheels(1.92, (1.5, -1.5))


def bus():
    """Blue city bus with the bellows of the articulated ones."""
    B, k = '#2A6CFF', ('#2A62E8', .58)
    o = [box(F, 0, .35, 0, 2.5, 2.6, 9.8, B, *k), box(F, 0, 2.95, 0, 2.3, .22, 9.4, WHITE, COOL, .6), box(F, 0, 1.45, 0, 2.54, 1.0, 9.1, GLASS, '#FFE2A8', .75), box(F, 0, 1.18, 0, 2.56, .12, 9.8, WHITE, WHITE, 1.5),
         box(F, 0, .72, 0, 2.56, .14, 9.8, MINT, MINT, 1.4), rep(box(F, 0, .5, -.6, 2.62, 2.55, .16, '#1B222E', CYAN, .22), 5, (0, 0, .3), F)]
    for z, e in ((4.92, 1), (-4.92, -1)):
        o += [box(F, 0, 1.3, z, 2.2, 1.2, .06, GLASS, COOL if e > 0 else WARM, .6), box(F, 0, 2.56, z, 1.8, .36, .08, '#201408', '#FFA81E', 2.0)]
    for e in (-1, 1):                              # window posts, doors, a wave along the flank
        o += [rep(pane(F, e * 1.285, 1.45, -4.3, .14, 1.0, B, *k, along=True), 9, (0, 0, 1.08), F), rep(pane(F, e * 1.29, .5, -3.2 + (e > 0) * .4, .9, 1.9, '#0E1A3A', COOL, .8, along=True), 2, (0, 0, 5.6), F),
              *poly(F, [(e * 1.29, .95 + .12 * math.sin(i * 1.3), -4.6 + i * .77) for i in range(13)], .07, WHITE, WHITE, 1.2)]
    o += [box(F, 0, 3.0, z, 1.5, .2, 1.8, SILVER, COOL, .5) for z in (-2.8, 2.6)]
    return o + lamps(2.5, .66, 4.94, -4.94, .44) + wheels(2.5, (3.4, -2.3, -3.6), .48)


def scooter():
    """Delivery scooter: big mint box, parked rider's helmet on the seat."""
    P, k = PINK, (PINK, .75)
    o = [box(F, 0, .5, -.35, .42, .5, 1.0, P, *k), box(F, 0, .38, .3, .44, .16, .8, '#D8DEEA', WHITE, .5), loft(F, [[(-.26, .45, .6), (.26, .45, .6), (.26, .45, .72), (-.26, .45, .72)], [(-.2, 1.15, .42), (.2, 1.15, .42), (.2, 1.15, .56), (-.2, 1.15, .56)]], P, *k),
         box(F, 0, 1.0, -.3, .36, .14, .8, DARK, VIOLET, .2), beam(F, (-.42, 1.28, .42), (.42, 1.28, .42), .08, DARK, SILVER, .5), ball(F, 0, 1.12, .62, .15, WHITE, '#FFF6DC', 2.9, seg=7, rings=4),
         box(F, 0, 1.02, -.95, .95, .92, .85, MINT, '#22C79A', .8), box(F, 0, 1.94, -.95, 1.0, .1, .9, WHITE, WHITE, 1.4), box(F, 0, 1.36, -1.39, .6, .3, .04, WHITE, WHITE, 1.6), box(F, 0, .78, -1.0, .4, .12, .06, '#FF2A2A', '#FF2A2A', 2.8),
         ball(F, 0, 1.36, -.2, (.24, .24, .28), GOLD, GOLD, 1.0, seg=8, rings=5)]
    for z in (.82, -.72):
        o += [cyl(F, 0, .34, z, .34, .16, '#14161E', seg=10, rot=[0, 0, 90], pivot=[0, .34, z]), cyl(F, 0, .34, z, .18, .2, SILVER, WHITE, .7, seg=6, rot=[0, 0, 90], pivot=[0, .34, z])]
    return o


def ev_van():
    """Small electric van, one soft box with a ring of light."""
    W_, k = '#EAF1FA', ('#CFE0F8', .5)
    o = [box(F, 0, .32, -.1, 1.78, .72, 4.0, W_, *k), box(F, 0, 1.04, -.25, 1.74, .86, 3.6, W_, *k, top=.92), box(F, 0, 1.06, 1.42, 1.5, .62, .1, GLASS, COOL, .5), box(F, 0, .9, 0, 1.81, .1, 4.0, MINT, MINT, 1.9),
         box(F, 0, .34, 0, 1.8, .14, 4.1, '#39415C', VIOLET, .4), box(F, 0, 1.1, -2.04, 1.4, .5, .06, GLASS, WARM, .6), box(F, 0, 1.9, -.25, 1.3, .06, 2.8, '#22305A', CYAN, .5)]
    o += [rep(box(F, e * .87, 1.14, -1.3, .05, .46, .95, GLASS, '#FFE2A8', .6), 3, (0, 0, 1.1), F) for e in (-1, 1)]
    return o + lamps(1.76, .62, 1.94, -2.12, .4) + wheels(1.78, (1.25, -1.3), .34)


def food_truck():
    """Night-market truck: striped awning, griddle light, bulbs on the roof."""
    A, k = '#FFB23E', ('#FF9A2E', .55)
    o = [box(F, 0, .36, 1.7, 1.96, 1.2, 1.3, A, *k), box(F, 0, 1.56, 1.62, 1.8, .5, 1.1, GLASS, COOL, .4, top=.86), box(F, 0, .5, -.7, 2.06, .66, 3.5, A, *k), box(F, 0, 1.16, -.7, 1.8, 1.0, 3.2, '#FFE8C0', WARM, 1.25),
         box(F, 0, 2.16, -.7, 2.1, .2, 3.6, PINK, PINK, .8), box(F, 0, .84, -.7, 2.1, .1, 3.5, WHITE, WHITE, 1.6)]
    o += [rep(box(F, e * 1.02, 1.95, -2.2, .34, .16, .42, WHITE if j else PINK, WHITE if j else PINK, 1.1), 4, (0, 0, .88), F) if j else rep(box(F, e * 1.02, 1.95, -1.76, .34, .16, .42, PINK, PINK, 1.1), 4, (0, 0, .88), F) for e in (-1, 1) for j in (0, 1)]
    o += [rep(ball(F, e * .95, 2.46, -2.2, .11, WARM, WHITE, 2.6, seg=4, rings=2), 6, (0, 0, .6), F) for e in (-1, 1)]
    o += [rep(cyl(F, -.6, 1.16, -2.38, .22, .3, '#FF5A2E', '#FF5A2E', 1.1, seg=6), 3, (.6, 0, 0), F), box(F, 0, 1.5, -2.36, 1.5, .5, .06, '#1A1440', PINK, .5), box(F, 0, 1.66, -2.41, 1.1, .16, .05, WHITE, WHITE, 2.0)]
    return o + lamps(1.96, .66, 2.36, -2.48, .38) + wheels(1.96, (1.6, -1.6), .38)


def metro(L=14.0, H=3.2):
    """Metro car: brushed steel with a mint and a pink stripe, flat roof at H."""
    W, C, k = 2.8, '#CDD6E4', ('#C4D6F4', .34)
    o = [box(F, 0, .62, 0, W, 2.36, L - .5, C, *k), box(F, 0, 2.98, 0, W - .1, H - 2.98, L - .2, '#8E9AB4', CYAN, .1), box(F, 0, .2, 0, W - .5, .5, L - 1.2, '#161C28'),
         box(F, 0, 1.2, 0, W + .05, .26, L - .48, '#19D3A2', MINT, 1.3), box(F, 0, .94, 0, W + .05, .14, L - .48, PINK, PINK, 1.7), box(F, 0, 2.82, 0, W + .05, .1, L - .48, MINT, MINT, 2.0)]
    for e in (-1, 1):
        o += [box(F, e * W / 2, 1.68, 0, .08, .92, L - 1.2, '#0B111B', '#E8F0FF', .85), rep(box(F, e * W / 2, .8, -4.1, .12, 1.98, 1.3, '#F4F8FC', WHITE, .5), 3, (0, 0, 4.1), F),
              rep(box(F, e * (W / 2 + .03), 1.62, -4.1, .1, .95, .9, '#0B111B', '#E8F0FF', .85), 3, (0, 0, 4.1), F)]
        o += [box(F, e * .95, .18, z, .3, .5, 2.0, '#0D1119') for z in (-4.4, 4.4)]
        o += [rep(pane(F, e * (W / 2 + .045), 1.68, -5.9, .16, .92, C, *k, along=True), 10, (0, 0, 1.31), F), rep(pane(F, e * (W / 2 + .07), .82, -4.1, .05, 1.94, '#39415C', along=True), 3, (0, 0, 4.1), F),
              rep(pane(F, e * (W / 2 + .06), 2.56, -2.05, 1.5, .16, '#14203A', MINT, 1.0, along=True), 2, (0, 0, 4.1), F)]
    for s in (-1, 1):
        z = s * (L / 2 - .13)
        c = MINT if s > 0 else '#FF2A3A'
        o += [box(F, 0, .5, z, W - .16, 2.5, .3, '#EEF3FA', *k), box(F, 0, 1.32, z + s * .14, W - .5, 1.3, .1, '#0B111B', VIOLET, .55), box(F, 0, 2.5, z + s * .2, 1.5, .28, .06, '#1A1206', GOLD, 2.0), box(F, 0, .5, z + s * .16, W - .3, .2, .1, c, c, 2.2)]
        q = (WHITE, 3) if s > 0 else ('#FF2A2A', 2.8)
        o += [box(F, e * 1.05, .92, z + s * .18, .4, .3, .1, q[0], q[0], q[1]) for e in (-1, 1)]
        o += poly(F, [(-1.25, .75, z + s * .17), (-1.25, 2.75, z + s * .17), (1.25, 2.75, z + s * .17), (1.25, .75, z + s * .17)], .08, c, c, 1.8)
    return o


# ---------------------------------------------------- roller, swinger, hurdle
def festival_drum(R=1.16):
    """Barrel drum lying across the lane: red staves, gold studs, and a swirl
    of three commas on the skins and all round the barrel."""
    lay = dict(rot=[0, 0, 90], pivot=[0, 0, 0])
    o = [lathe(F, 0, 0, 0, [(R * .8, -1.05), (R * .93, -.6), (R * .97, 0), (R * .93, .6), (R * .8, 1.05)], '#C4362C', '#FF4A3C', .55, seg=16, **lay)]
    for y in (-1.05, .93):
        o.append(cyl(F, 0, y, 0, R * .86, .12, GOLD, GOLD, 1.5, seg=16, **lay))
    for x in (-.86, .86):
        o += [ball(F, x, .885 * R * math.cos(a), .885 * R * math.sin(a), .1, GOLD, WHITE, 2.0, seg=4, rings=2) for a in (2 * math.pi * i / 10 for i in range(10))]
    cols = (MINT, PINK, GOLD)
    def swirl(at, r1, g):
        """Disc in three colours that chase each other round the centre."""
        out, n, m = [], 5, 3
        for j in range(3 * m):
            rings = []
            for i in range(n + 1):
                q = i / n
                a0 = 120 * j / m + 150 * q ** 1.3
                rings.append([[round(v, 3) for v in at(r1 * (.03 + .97 * q), math.radians(a0 + 120 * k / m))] for k in (0, 1)])
            out.append(dict(shape='loft', rings=rings, color=cols[j // m], emissive=cols[j // m], glow=g, caps=False))
        return out
    for e in (-1, 1):                              # skins
        o.append(cyl(F, 0, e * 1.06 - (.05 if e > 0 else 0), 0, R * .78, .05, '#FFF3DC', WARM, .95, seg=16, **lay))
        o += swirl(lambda r, a: (e * 1.125, r * math.cos(a), r * math.sin(a)), R * .56, 1.05)
    for q in range(3):                             # the swirl again, painted on the staves
        b0 = math.radians(120 * q)

        def stave(r, a, k=1.0):
            x, b = r * math.cos(a), b0 + r * math.sin(a) / R
            rr = R * (.97 - .05 * (x / .6) ** 2) + .035 * k
            return (x, rr * math.cos(b), rr * math.sin(b))
        o += swirl(stave, .5, 1.05)
        o.append(dict(shape='loft', rings=[[[round(v, 3) for v in stave(r, 2 * math.pi * i / 14)] for i in range(14)] for r in (.5, .6)], color='#FFF3DC', emissive=WHITE, glow=1.3, caps=False))
    return o


def lotus_lantern(R=1.4):
    """Paper lotus: two rows of petals round a glowing heart, silk tassel."""
    o = [cyl(F, 0, R - .12, 0, .22, .14, GOLD, GOLD, 1.8, seg=6), beam(F, (0, .5, 0), (0, R, 0), .1, GOLD, GOLD, 1.0), ball(F, 0, .02, 0, (.62, .6, .62), '#FFE9B0', GOLD, 2.0, seg=9, rings=6)]

    def petal(n, r, y, w, h, tilt, c, e, g, turn=0):
        return dict(shape='loft', color=c, emissive=e, glow=g, rings=[[[-w * .3, y - h * .5, 0], [w * .3, y - h * .5, 0], [0, y - h * .5, -.1]], [[-w, y - h * .05, .3], [w, y - h * .05, .3], [0, y - h * .1, .12]],
                                                                     [[-w * .75, y + h * .28, .42], [w * .75, y + h * .28, .42], [0, y + h * .26, .28]], [[-.03, y + h * .56, .36], [.03, y + h * .56, .36], [0, y + h * .56, .32]]],
                    around={'n': n, 'r': r, 'from': turn, 'to': 360 + turn}, rot=[tilt, 0, 0], pivot=[0, y - h * .5, 0])
    o += [petal(8, .42, .05, .38, 1.35, 6, '#FFC4E0', '#FFB0D8', 1.15), petal(8, .56, -.12, .42, 1.3, 26, '#FF7FBE', PINK, 1.0, 22.5), petal(8, .5, -.42, .34, .9, 62, '#2FD69C', MINT, .95)]
    o += [cyl(F, 0, -.95, 0, .3, .3, D_GREEN, MINT, .9, top=.5, seg=8), cyl(F, 0, -1.55, 0, .12, .6, D_RED, '#FF3B5A', 1.5, top=.2, seg=6), ball(F, 0, -.98, 0, .16, GOLD, GOLD, 2.0, seg=6, rings=4)]
    return o


def onggi():
    """Row of brown soy-sauce jars with a string of bulbs."""
    o = []
    for x, s in ((-.93, .92), (0, 1.0), (.93, .9)):
        prof = [(.24, 0), (.42, .22), (.49, .46), (.45, .68), (.31, .82), (.33, .88)]
        o += [lathe(F, x, 0, 0, [(r * (.98 if s < 1 else 1.02), y * s) for r, y in prof], '#8A3F1C', '#D8682A', .62, seg=10, rough=.25),
              lathe(F, x, .88 * s, 0, [(.4, 0), (.38, .05), (.14, .1), (.1, .14)], '#A8522A', '#FF8A3C', .85, seg=10), cyl(F, x, .56 * s, 0, .485, .06, '#FFB060', GOLD, 1.3, seg=10),
              ball(F, x + .2, .5 * s, -.42, (.07, .16, .05), WHITE, WHITE, 1.4, seg=5, rings=3)]
    o += poly(F, [(-1.38, 1.0, -.3), (-.46, .93, -.42), (.46, .93, -.42), (1.38, 1.0, -.3)], .05, '#39415C', WARM, .9)
    o += [ball(F, x, y, -.4, .085, c, c, 2.6, seg=5, rings=3) for x, y, c in ((-1.3, 1.0, MINT), (-.87, .97, WARM), (-.46, .94, PINK), (0, .94, WARM), (.46, .94, MINT), (.87, .97, WARM), (1.3, 1.0, PINK))]
    o += [beam(F, (e * 1.4, 0, -.3), (e * 1.4, 1.08, -.3), .08, '#6A4430', WARM, .5) for e in (-1, 1)]
    return o

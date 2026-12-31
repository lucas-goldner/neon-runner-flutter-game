"""Everything that moves in Mumbai: taxi, auto rickshaw, red double-decker,
painted goods truck, tiffin cart, suburban train, and the hazards. Origin on
the ground at the centre, front = +z; the runner sees the backs."""
import math

from mum_kit import *  # noqa: F401,F403
from mum_kit import _p

TAIL, HEAD = '#FF1E2E', '#FFF6D8'
YEL = '#FFC400'


def wheels(x, zs, r=.34, w=.24, hub=STEEL):
    """Wheels as discs across x: tyre and hub."""
    o = []
    for z in zs:
        for s in (-1, 1):
            o += [_p('cylinder', '#12131A', '#38404A', .3, pos=[r3(s * x), r, z], r=r, height=w, seg=10, rot=[0, 0, 90 * s], pivot=[r3(s * x), r, z]),
                  box(s * (x + .02), r * .62, z, .05, r * .76, r * .76, hub, hub, .8)]
    return o


def fronts(w, y, z0, z1, s=.3):
    o = []
    for q in (-1, 1):
        o += [box(q * w, y, z1, s, s * .7, .08, HEAD, HEAD, 3.0), box(q * w, y, z0, s, s * .7, .08, TAIL, TAIL, 2.8)]
    return o


def taxi():
    B = '#14151C'
    o = [box(0, .28, 0, 1.76, .52, 4.2, B, COOL, .16), box(0, .8, 0, 1.72, .1, 4.1, YEL, YEL, 1.2), box(0, .88, -.1, 1.6, .5, 2.4, DARK, '#8FE0FF', .55, top=.86), box(0, 1.36, -.12, 1.42, .2, 1.95, YEL, YEL, .95, top=.92),
         box(0, .78, 1.5, 1.6, .1, 1.1, B, COOL, .35), box(0, .78, -1.62, 1.6, .1, .9, B, COOL, .35), box(0, .3, 2.12, 1.8, .14, .12, STEEL, COOL, .9), box(0, .3, -2.12, 1.8, .14, .12, STEEL, COOL, .9),
         box(0, 1.6, .2, .82, .26, .3, INK, YEL, 1.2), *text('TAXI', 0, 1.63, .04, .18, INK, .2, t=.03, color=INK),
         # roof rack with a case and a rolled umbrella
         box(0, 1.6, -.5, 1.24, .05, 1.0, STEEL, COOL, .8), box(-.2, 1.65, -.5, .7, .28, .5, PINK, PINK, .8), beam((.4, 1.74, -.9), (.45, 1.74, .0), .12, TURQ, TURQ, 1.2),
         box(0, .5, -2.13, .52, .16, .04, CREAM, LIT, 1.2)]
    return o + fronts(.68, .52, -2.13, 2.13) + wheels(.82, (-1.3, 1.32), .33)


def auto_rickshaw():
    """Three wheels, canvas hood, a painted back panel."""
    B, Y = '#16201A', YEL
    o = [box(0, .3, -.35, 1.34, .62, 1.9, Y, Y, .85), box(0, .24, -.35, 1.38, .1, 1.95, B, COOL, .4), _p('loft', B, '#2FA36A', .5, rings=[[[-.66, .9, -1.3], [.66, .9, -1.3], [.58, 1.72, -1.16], [-.58, 1.72, -1.16]], [[-.68, .9, -.5], [.68, .9, -.5], [.62, 1.84, -.5], [-.62, 1.84, -.5]]]),
         box(0, 1.76, .0, 1.3, .1, 2.0, Y, Y, 1.0, top=.94), box(0, .95, -.2, 1.1, .8, .4, DARK, '#FF8A3A', .55), box(0, .36, .95, .8, .72, .7, Y, Y, .85, top=.66), box(0, 1.08, .92, 1.06, .68, .06, DARK, '#8FE0FF', .8, top=.9),
         box(0, 1.2, -1.36, .62, .3, .05, DARK, LIT, .9), box(0, .52, -1.32, 1.0, .26, .04, INK, PINK, .5), *text('MASTI', 0, .57, -1.34, .18, LEMON, 1.8, t=.02),
         box(-.62, 1.86, 0, .05, .05, 1.9, TURQ, TURQ, 2.2), box(.62, 1.86, 0, .05, .05, 1.9, PINK, PINK, 2.2), bulb(0, .86, 1.33, .15, HEAD, 3.0)]
    for s in (-1, 1):
        o += [box(s * .54, .62, -1.33, .16, .12, .05, TAIL, TAIL, 2.8), beam((s * .56, .9, .7), (s * .6, 1.76, .5), .06, B, GOLD, .7), box(s * .5, 1.5, -1.36, .1, .36, .04, MARI[0], MARI[0], 1.2)]
    return o + wheels(.58, (-.85,), .25, .16) + [_p('cylinder', '#12131A', '#38404A', .3, pos=[.08, .25, 1.2], r=.25, height=.16, seg=10, rot=[0, 0, 90], pivot=[.08, .25, 1.2])]


def bus():
    """Red double-decker of the city."""
    R, E = '#C4161C', '#FF2A2A'
    o = [box(0, .4, 0, 2.5, 3.72, 9.3, R, E, .62), box(0, 4.12, 0, 2.44, .1, 9.2, CREAM, CREAM, .8), box(0, 2.12, 0, 2.56, .2, 9.36, CREAM, CREAM, 1.0), box(0, .4, 0, 2.54, .22, 9.34, INK, COOL, .2)]
    for y in (1.1, 2.62):
        o += [box(0, y, .1, 2.58, .86, 8.5, DARK, '#FFD88A', 1.35), row(box(0, y, -3.5, 2.62, .88, .14, R, E, .6), 7, [0, 0, 1.2])]
    o += [box(0, 2.6, -4.68, 2.0, .92, .06, DARK, '#FFD88A', 1.4), box(-.5, .62, -4.68, 1.2, 1.4, .06, DARK, LIT, 1.3), box(.72, 1.3, -4.7, .7, .6, .05, INK, GOLD, .9), *text('66', .72, 1.42, -4.72, .36, LEMON, 2.2, t=.03),
          box(0, 2.6, 4.68, 2.1, .92, .06, DARK, '#8FE0FF', .9), box(0, 1.05, 4.68, 2.1, 1.0, .06, DARK, '#8FE0FF', .9), box(0, 3.62, 4.7, 1.7, .36, .05, INK, LEMON, 1.6), box(0, 3.62, -4.7, 1.9, .4, .05, INK, GOLD, .5), *text('MARINE DR', 0, 3.7, -4.73, .24, LEMON, 2.0, t=.03)]
    return o + fronts(1.02, .62, -4.7, 4.7) + wheels(1.16, (-3.0, 3.0), .48, .22)


def truck():
    """Goods carrier: painted tailboard, tassels, mirrors, HORN OK PLEASE."""
    O, G = '#E2571A', '#FF6A14'
    o = [box(0, .55, -1.1, 2.3, .3, 5.2, '#1E2A30', COOL, .4), box(0, .85, -1.2, 2.4, 1.75, 4.9, O, G, .72), box(0, 2.6, -1.2, 2.5, .12, 5.0, LEMON, LEMON, 1.5), box(0, 1.62, -1.2, 2.46, .12, 5.0, TURQ, TURQ, 1.5),
         # sacks under a tarpaulin
         box(0, 2.7, -1.2, 2.1, .7, 4.6, '#1C7F8A', TURQ, .5, top=.72), box(0, .7, 2.3, 2.2, 1.6, 1.6, '#1F6BFF', BLUE, .7), box(0, 2.3, 2.2, 2.2, .75, 1.4, LEMON, GOLD, .9, top=.9), box(0, 1.6, 3.12, 1.9, .7, .06, DARK, '#8FE0FF', .9), box(0, 2.5, 2.98, 1.8, .4, .06, INK, PINK, 1.0)]
    # tailboard: lotus roundels, stripes, lettering
    z = -3.68
    for s in (-1, 1):
        o += [disc(s * .74, 1.94, .4, z, .03, LEMON, LEMON, 1.3, n=10), disc(s * .74, 1.94, .27, z - .03, .03, PINK, PINK, 1.5, n=8), disc(s * .74, 1.94, .12, z - .06, .03, WHITE, WHITE, 1.6, n=6),
              box(s * 1.05, .5, z, .2, .5, .05, INK, GOLD, .5), box(s * .9, .42, z - .02, .44, .2, .06, TAIL, TAIL, 2.8)]
        for i in range(3):
            o.append(box(s * 1.24, .95 + i * .22, -2.6 + i * 1.5, .06, .5, .7, (PINK, LEMON, PARROT)[i], (PINK, LEMON, PARROT)[i], 1.1))
        o.append(post(s * 1.2, .5, -3.6, .55, .16, MARI[0], MARI[0], 1.2))
    o += [slab([(0, 2.42), (.36, 1.94), (0, 1.5), (-.36, 1.94)], z, .03, PARROT, PARROT, 1.2), box(0, .9, z, 2.3, .56, .04, '#12235A', BLUE, .5), *text('HORN OK PLEASE', 0, 1.05, z - .03, .28, LEMON, 2.2, t=.03, fit=2.1)]
    return o + fronts(.86, .9, -3.66, 3.13, .28)[::2] + wheels(1.06, (-2.6, -1.6, 2.2), .46, .26, LEMON)


def dabba(x, y, z, r=.17, h=.5, c=STEEL, b=TURQ):
    """Tiffin tin."""
    return [cyl(x, y, z, r, h, c, '#E8F4F4', .75, seg=7), cyl(x, y + h * .42, z, r * 1.06, h * .13, b, b, 1.5, seg=7), cyl(x, y + h, z, r * .7, .05, c, WHITE, 1.0, seg=7)]


def tiffin_cart():
    """A tiffin carrier in his white cap pushing a long tray of lunch tins."""
    o = [box(0, .78, .5, 1.5, .12, 3.0, WOOD, WARM, .8), box(-.74, .9, .5, .06, .22, 3.0, GOLD, GOLD, 1.3), box(.74, .9, .5, .06, .22, 3.0, GOLD, GOLD, 1.3), beam((-.5, .85, -1.0), (-.5, 1.05, -1.7), .08, WOOD, WARM, .8), beam((.5, .85, -1.0), (.5, 1.05, -1.7), .08, WOOD, WARM, .8)]
    for i in range(5):
        for j in range(3):
            o += dabba(-.46 + j * .46, .9, -.7 + i * .6, .19, .5 + .1 * ((i + j) % 2), STEEL, (TURQ, PINK, GOLD, PARROT)[(i * 2 + j) % 4])
    # the carrier: white cotton, white cap
    o += [box(0, 0, -1.95, .4, .85, .26, '#E9ECE8', '#DFF4F0', .6), box(0, .8, -1.92, .54, .72, .34, '#F4F6F2', '#EAF8F4', .75, top=.86), ball(0, 1.72, -1.9, .17, '#9A5F3C', WARM, .5, seg=6, rings=4), box(0, 1.8, -1.9, .3, .14, .36, WHITE, WHITE, 1.1, top=.8)]
    o += [beam((s * .27, 1.42, -1.9), (s * .5, 1.05, -1.62), .12, '#F4F6F2', '#EAF8F4', .75) for s in (-1, 1)] + [box(0, .95, 2.0, .3, .2, .06, HEAD, HEAD, 2.6), box(0, .8, -1.02, .5, .12, .05, TAIL, TAIL, 2.4)]
    return o + wheels(.7, (.5,), .42, .1, GOLD)


def suburban():
    """Local train car: open doorways, barred windows, flat roof at 3.25 m."""
    B, V, L, H = '#EDE7F2', VIOLET, 14.0, 3.25
    o = [box(0, .55, 0, 2.8, 2.5, L - .1, B, '#DCD0F0', .5), box(0, .3, 0, 2.5, .3, L - 1, INK, COOL, .25), box(0, .55, 0, 2.86, .62, L, V, V, .95), box(0, 1.17, 0, 2.87, .1, L, LEMON, LEMON, 1.7),
         box(0, 1.55, 0, 2.86, .95, L - 1.2, DARK, '#FFD592', .9), box(0, 2.62, 0, 2.87, .14, L, PINK, PINK, 1.6), box(0, H - .25, 0, 2.8, .25, L, '#8E96A6', COOL, .55)]
    for z in (-4.2, 0, 4.2):  # doorways, always open, with a grab pole
        o += [box(0, .62, z, 2.9, 2.0, 1.4, '#20161A', '#FFE2B0', 1.9), box(0, .6, z - .76, 2.94, 2.1, .1, V, V, 1.0), box(0, .6, z + .76, 2.94, 2.1, .1, V, V, 1.0)]
        o += [post(s * 1.42, .62, z, 2.0, .07, STEEL, WHITE, 1.4) for s in (-1, 1)]
    for s in (-1, 1):  # cab fronts, both ends alike
        z = s * L / 2
        o += [box(0, 1.5, z, 2.4, 1.0, .1, DARK, '#8FE0FF', .8), box(0, .6, z, 2.7, .7, .12, LEMON, LEMON, 1.1), row(box(-1.05, .6, z + s * .04, .3, .7, .12, INK, RED, .4), 4, [.7, 0, 0]), box(0, 2.62, z, 1.5, .34, .16, INK, GOLD, 1.5),
              box(-.95, 1.24, z + s * .06, .3, .2, .1, HEAD, HEAD, 3.0), box(.95, 1.24, z + s * .06, .3, .2, .1, HEAD, HEAD, 3.0), box(0, .36, z, 1.0, .2, .2, INK, COOL, .4)]
    for z in (-4.6, 4.6):
        for q in (-.9, .9):
            o.append(_p('cylinder', '#23262E', COOL, .35, pos=[1.2, .42, z + q], r=.42, height=2.4, seg=10, rot=[0, 0, 90], pivot=[1.2, .42, z + q]))
    return o


# ------------------------------------------------------------------ hazards
def tube_x(x0, x1, r, color, e, g, seg=16, r1=None):
    """Drum along x."""
    k = dict(rBottom=r, rTop=r1) if r1 is not None else dict(r=r)
    return _p('cylinder', color, e, g, pos=[r3(x0), 0, 0], height=r3(x1 - x0), seg=seg, rot=[0, 0, -90], pivot=[r3(x0), 0, 0], **k)


def tiffin_drum():
    """A lunch tin the size of a car, on its side: three stacked bowls, domed
    lids, clasps, the carrier's painted code on both ends."""
    R = 1.15
    o = []
    for i, c in enumerate((TURQ, PINK, GOLD)):
        x = -1.24 + i * .82
        o += [tube_x(x + .04, x + .78, R * .95, STEEL, '#D6ECEC', .7, 18), tube_x(x + .27, x + .52, R * .975, c, c, 1.5, 18), tube_x(x - .03, x + .07, R, '#F2FBFB', WHITE, 1.5, 18)]
    o += [tube_x(1.22, 1.3, R, WHITE, WHITE, 1.5, 18), tube_x(-1.4, -1.24, R * .55, STEEL, '#D6ECEC', .8, 14, R * .92), tube_x(1.3, 1.44, R * .92, STEEL, '#D6ECEC', .8, 14, R * .55)]
    for i in range(4):  # clasps
        a = i * math.pi / 2 + .4
        o.append(beam((-1.32, 1.09 * math.cos(a), 1.09 * math.sin(a)), (1.32, 1.09 * math.cos(a), 1.09 * math.sin(a)), .15, GOLD, GOLD, 1.8))
    for s in (-1, 1):  # painted code: ring, cross bar, dots
        x = s * 1.46
        o += [torus(x, 0, 0, .56, .07, 'x', RED, RED, 1.8, seg=12, sides=3), beam((x, -.42, 0), (x, .42, 0), .15, RED, RED, 1.8), beam((x, 0, -.42), (x, 0, .42), .15, BLUE, '#5F9BFF', 1.6), bulb(x, .3, .3, .11, PARROT, 1.8), bulb(x, -.3, -.3, .11, ORANGE, 1.8)]
    return o


def marigold_ball():
    """A huge flower ball of marigolds with brass bells round its waist."""
    R = 1.42
    o = [ball(0, 0, 0, 1.12, MARI[2], MARI[2], .8, seg=12, rings=8)]
    k = 0
    for e, n in ((-62, 6), (-34, 10), (-6, 12), (22, 11), (50, 8), (76, 4)):
        y, r = 1.14 * math.sin(math.radians(e)), 1.14 * math.cos(math.radians(e))
        c = (MARI[1], MARI[0], PINK, MARI[1], MARI[0], LEMON)[k]
        o.append(ring(ball(0, y, 0, .31, c, c, 1.15, seg=5, rings=3), n, r, a0=k * 17, a1=360 + k * 17))
        k += 1
    o += [ring(lathe(0, -.62, 0, [(.2, 0), (.17, .1), (.11, .26), (.03, .34)], '#D99A2E', GOLD, 1.9, seg=6), 8, 1.27), torus(0, -.24, 0, 1.24, .06, 'y', GOLD, GOLD, 2.2, seg=16, sides=3)]
    o += [lathe(0, -1.4, 0, [(.32, 0), (.27, .12), (.2, .3), (.05, .42)], '#D99A2E', GOLD, 1.8, seg=8), bulb(0, -1.36, 0, .1, LIT, 3.0), torus(0, 1.27, 0, .14, .05, 'z', GOLD, GOLD, 2.0, seg=8, sides=3)]
    return o


def mango_crates():
    """Slatted crates of mangoes under a turned-back tarpaulin, a string of
    lamps along the top. Runner comes from -z or +z: both faces alike."""
    o = []
    for i, x in enumerate((-.95, 0, .95)):
        o += [box(x, 0, 0, .9, .74, .95, '#8A5426', '#C9762E', .5)]
        for z in (-.49, .49):
            o += [row(box(x, .06, z, .92, .15, .05, '#E0A050', GOLD, .95), 3, [0, .24, 0])]
        o += [box(x, .72, 0, .8, .1, .84, INK, ORANGE, .3)]
        for j, (u, v) in enumerate(((-.2, -.22), (.2, -.2), (-.18, .2), (.21, .22), (0, 0))):
            c = (GOLD, '#FF8A14', LEMON, '#FF6A1E', GOLD)[(i + j) % 5]
            o.append(ball(x + u, .84 + (.1 if j == 4 else 0), v, [.17, .14, .14], c, c, 1.15, seg=6, rings=3))
    o += [box(0, 0, 0, 2.86, .08, 1.04, INK, COOL, .3)]
    for z in (-.54, .54):  # tarpaulin edge and lamps
        o += [box(0, .74, z, 2.9, .14, .1, TURQ, TURQ, 1.9), row(bulb(-1.3, .97, z, .09, LIT, 3.0), 6, [.52, 0, 0])]
    for s in (-1, 1):
        o += [box(s * 1.42, 0, 0, .12, .92, 1.1, PINK, PINK, 1.5), post(s * 1.42, .9, .5, .16, .08, PINK, PINK, 1.8)]
    return o


VEHICLES = [
    dict(type='KaaliPeeliTaxi', size=[1.8, 1.9, 4.3], weight=4, parts=taxi()),
    dict(type='AutoRickshaw', size=[1.4, 1.95, 2.75], weight=3, parts=auto_rickshaw()),
    dict(type='DoubleDecker', size=[2.55, 4.2, 9.5], weight=1, parts=bus()),
    dict(type='GoodsCarrier', size=[2.5, 3.4, 6.9], weight=2, parts=truck()),
    dict(type='TiffinCart', size=[1.6, 1.9, 4.2], weight=1, parts=tiffin_cart()),
]
CARRIAGE = dict(type='LocalTrain', length=14.0, height=3.25, parts=suburban())
ROLLER = dict(name='TIFFIN DRUM', radius=1.15, parts=tiffin_drum())
SWINGER = dict(name='MARIGOLD BALL', radius=1.42, parts=marigold_ball())
HURDLE = dict(name='MANGO CRATES', parts=mango_crates())

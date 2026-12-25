"""London: Big Ben -> Westminster Bridge -> London Eye -> brick viaducts ->
the Shard -> Hay's Galleria -> HMS Belfast -> into the middle of Tower Bridge.

Every leg follows real geometry from the OSM extract (roads, footways, or the
averaged South Eastern Main Line tracks); only two short ramps are invented,
see the `legs` comments. Street furniture that has to follow the curving
track is laid out in world coordinates by `street_dressing()`.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import balls  # noqa: E402
import citylib  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------- colours
RED, FOG, ROYAL, WHITE, AMBER, VIOLET = '#FF2B47', '#6FB4FF', '#2E4BFF', '#F2F6FF', '#FFC04D', '#9B6BFF'
STONE, GOLD = '#8F7C5C', '#FFB95E'      # flood-lit limestone
WARM = '#FFCB7A'                        # lit windows
SLATE = '#2C3B50'
BRICK, BRICK_GLOW = '#7A4334', '#C2583A'
BUS_RED = '#D0142C'


# ------------------------------------------------------------ part shorthands
def grade(parts, stone=.5, lines=.62):
    """Night grade: the game draws glowing parts unlit, so walls want a dim
    ember, windows a deep amber and only the thin tubes real neon levels."""
    hue = {RED: '#FF1A30', WARM: '#FFAE48', PORT_GLOW: '#F2CF9A'}
    for p in parts:
        g = p.get('glow')
        if g is None:
            continue
        p['emissive'] = hue.get(p['emissive'], p['emissive'])
        p['glow'] = round(g * stone if g <= .6 else g * lines if g <= 1.2 else .75 + (g - 1.2) * .65, 3)
    return parts


def mk(shape, c, e=None, g=0.0, **k):
    p = dict(shape=shape, color=c, **k)
    if e:
        p.update(emissive=e, glow=round(g, 3))
    return p


def box(x, y, z, w, h, d, c, e=None, g=0.0, **k):
    """Box by centre."""
    return mk('box', c, e, g, pos=[x, y, z], size=[w, h, d], **k)


def slab(x, y0, z, w, h, d, c, e=None, g=0.0, **k):
    """Box by base height."""
    return box(x, y0 + h / 2, z, w, h, d, c, e, g, **k)


def cyl(x, y, z, r, h, c, e=None, g=0.0, top=None, seg=12, **k):
    k.update(dict(r=r) if top is None else dict(rBottom=r, rTop=top))
    return mk('cylinder', c, e, g, pos=[x, y, z], height=h, seg=seg, **k)


def ball(x, y, z, r, c, e=None, g=0.0, seg=8, rings=5, **k):
    k.update(dict(radii=list(r)) if isinstance(r, (tuple, list)) else dict(r=r))
    return mk('sphere', c, e, g, pos=[x, y, z], seg=seg, rings=rings, **k)


def beam(a, b, t, c, e=None, g=0.0, **k):
    return mk('beam', c, e, g, **{'from': [round(v, 3) for v in a], 'to': [round(v, 3) for v in b]}, thick=t, **k)


def ring(x, y, z, r, tube, axis, c, e=None, g=0.0, seg=36, sides=5, **k):
    return mk('torus', c, e, g, pos=[x, y, z], r=r, tube=tube, axis=axis, seg=seg, sides=sides, **k)


def rep(p, n, step):
    return dict(p, repeat=dict(n=n, step=step))


# ============================================================= Elizabeth Tower
def elizabeth_tower():
    """96 m clock tower: ribbed shaft, four glowing dials, belfry, iron spire."""
    P = [slab(0, 0, 0, 14.6, 4, 14.6, STONE, GOLD, .22),
         slab(0, 4, 0, 12.2, 46, 12.2, '#6E5E44', GOLD, .16)]
    for i in range(6):                                  # vertical ribs, bright
        u = -5.5 + 2.2 * i
        for s in (-1, 1):
            P += [slab(u, 4, 6.2 * s, .75, 46, .6, STONE, GOLD, .62), slab(6.2 * s, 4, u, .6, 46, .75, STONE, GOLD, .62)]
    for i in range(5):                                  # slit windows
        u = -4.4 + 2.2 * i
        for s in (-1, 1):
            for y in (9, 21, 33):
                P += [slab(u, y, 6.12 * s, .55, 8, .2, '#1A1510', '#FF9A3D', .5),
                      slab(6.12 * s, y, u, .2, 8, .55, '#1A1510', '#FF9A3D', .5)]
    for y in (3.6, 18.6, 30.6, 42.6, 49):
        P.append(slab(0, y, 0, 13.5, .9, 13.5, STONE, GOLD, .75))
    P += [slab(0, 50, 0, 14.4, 13.4, 14.4, STONE, GOLD, .42),
          slab(0, 63.4, 0, 16.2, 1.3, 16.2, STONE, GOLD, .9), slab(0, 49.8, 0, 15.6, .7, 15.6, STONE, GOLD, .9)]
    # dials: a little oversized so the time reads from the bridge
    cy, R = 56.6, 5.0
    for ax, s in (('z', 1), ('z', -1), ('x', 1), ('x', -1)):
        def at(u, v, off, ax=ax, s=s):
            return (u * s, cy + v, (7.2 + off) * s) if ax == 'z' else ((7.2 + off) * s, cy + v, -u * s)

        def plate(w, h, off, th, c, e, g, ax=ax):
            x, y, z = at(0, 0, off)
            return box(x, y, z, *((w, h, th) if ax == 'z' else (th, h, w)), c, e, g)
        x, y, z = at(0, 0, .15)
        P += [plate(11.6, 11.6, .02, .3, '#3A2E1C', '#FFA53A', .55),
              ball(x, y, z, (R, R, .35) if ax == 'z' else (.35, R, R), '#FFF6DC', '#FFF3CC', 2.1, seg=20, rings=6),
              ring(*at(0, 0, .3), R + .1, .32, ax, '#C99A3A', '#FFC14A', 1.3, seg=24, sides=4),
              ring(*at(0, 0, .5), 3.5, .1, ax, '#2A2418', seg=16, sides=3)]
        for i in range(12):
            a = math.pi * i / 6
            P.append(beam(at(3.75 * math.sin(a), 3.75 * math.cos(a), .5), at(4.6 * math.sin(a), 4.6 * math.cos(a), .5),
                          .42 if i % 3 else .62, '#14110C'))
        for ang, ln, t in ((-55, 2.9, .62), (62, 4.4, .42)):   # ten past ten
            a = math.radians(ang)
            P.append(beam(at(-.6 * math.sin(a), -.6 * math.cos(a), .62), at(ln * math.sin(a), ln * math.cos(a), .62),
                          t, '#0C0F18'))
    for sx in (-1, 1):                                  # corner pinnacles
        for sz in (-1, 1):
            P += [slab(7.3 * sx, 50, 7.3 * sz, 1.7, 16, 1.7, STONE, GOLD, .6),
                  slab(7.3 * sx, 66, 7.3 * sz, 1.8, 6, 1.8, '#C99A3A', '#FFC14A', .9, top=.05)]
    P += [slab(0, 64.7, 0, 12.4, 7, 12.4, '#4A3E2C', '#FFB347', .5)]
    for i in range(4):                                  # belfry arcade
        u = -4.5 + 3 * i
        for s in (-1, 1):
            P += [slab(u, 65.4, 6.25 * s, 1.7, 5.4, .25, '#FFE2A0', '#FFD98A', 1.9),
                  slab(6.25 * s, 65.4, u, .25, 5.4, 1.7, '#FFE2A0', '#FFD98A', 1.9)]
    P += [slab(0, 71.7, 0, 14, 1, 14, '#C99A3A', '#FFC14A', .9),
          slab(0, 72.7, 0, 13.2, 9.3, 13.2, '#27384C', '#4C7DB0', .28, top=.58)]
    for s in (-1, 1):
        P += [mk('gable', '#C99A3A', '#FFC14A', .9, pos=[0, 74.2, 5.1 * s], size=[3, 3.4, 2.4]),
              mk('gable', '#C99A3A', '#FFC14A', .9, pos=[5.1 * s, 74.2, 0], size=[3, 3.4, 2.4], yaw=90)]
    P += [slab(0, 82, 0, 7.2, 4.6, 7.2, '#EFFFE8', '#D6FFD9', 2.2),          # the Ayrton light
          slab(0, 86.6, 0, 8.6, .8, 8.6, '#C99A3A', '#FFC14A', 1.1),
          slab(0, 87.4, 0, 8.2, 11, 8.2, '#27384C', '#4C7DB0', .3, top=.05),
          beam((0, 98, 0), (0, 103, 0), .35, '#C99A3A', '#FFC14A', 1.2), ball(0, 101, 0, .8, '#C99A3A', '#FFC14A', 1.4)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            P.append(slab(3.6 * sx, 82, 3.6 * sz, .7, 4.8, .7, '#27384C'))
    return P


# ======================================================== Palace of Westminster
def palace():
    """270 m Gothic river front (local +x = river, +z = south) with the
    Victoria Tower, the octagonal central spire and Westminster Hall."""
    W = '#5B4F3B'
    lit = ('#4B3515', '#FFB347')
    P = [slab(-6, 0, 0, 62, 15, 258, W, GOLD, .08), slab(33, 0, 0, 22, 23, 262, STONE, GOLD, .18),
         mk('gable', SLATE, '#3F6A98', .14, pos=[33, 23, 0], size=[19, 7, 258]),
         mk('gable', SLATE, '#3F6A98', .14, pos=[4, 15, 0], size=[24, 6.5, 254])]
    for y, h in ((3, 4.2), (9.6, 4.2), (16.2, 4.2)):   # window bands facing the Thames
        P.append(rep(slab(44.1, y, -125, .4, h, 5, *lit, 1.15), 24, [0, 0, 10.9]))
    P.append(rep(slab(44.3, 0, -130.6, 2.2, 27, 2.2, STONE, GOLD, .5), 25, [0, 0, 10.9]))
    P.append(rep(slab(44.3, 27, -130.6, 2.2, 6, 2.2, STONE, GOLD, .8, top=.05), 25, [0, 0, 10.9]))
    # north front towards Bridge Street: buttressed bays with lancet windows
    for i in range(12):
        x = -13.6 + 5.2 * i
        top = 15 if x < 22 else 23
        P += [slab(x, 0, -131.4 if x > 22 else -129.6, 1.3, top + 2.5, 1.6, STONE, GOLD, .5),
              slab(x, top + 2.5, -131.4 if x > 22 else -129.6, 1.3, 4, 1.3, STONE, GOLD, .9, top=.05)]
        if i < 11:
            for y, h in ((2, 3.4), (7, 5.6)) + (((15, 5.6),) if x > 21 else ()):
                for dx in (1.7, 3.5):
                    P.append(slab(x + dx, y, -131.2 if x > 21 else -129.2, 1.0, h, .4, *lit, 1.2))
    P += [slab(-5, 14.4, -129.3, 36, .7, .8, STONE, GOLD, 1.0), slab(33, 22.6, -131.2, 23, .7, .8, STONE, GOLD, 1.0)]
    # west side: a long rhythm of buttresses and windows
    P += [rep(slab(-37.4, 0, -44, 1.4, 17.5, 1.4, STONE, GOLD, .5), 13, [0, 0, 11.4]),
          rep(slab(-37.4, 17.5, -44, 1.4, 4.5, 1.4, STONE, GOLD, .9, top=.05), 13, [0, 0, 11.4]),
          rep(slab(-37.1, 3, -40, .3, 3.6, 3, *lit, 1.1), 13, [0, 0, 11.4]), rep(slab(-37.1, 8.6, -40, .3, 4.4, 3, *lit, 1.1), 13, [0, 0, 11.4]),
          slab(-37.3, 14.4, 24, .7, .7, 146, STONE, GOLD, 1.0)]
    # Westminster Hall: steep roof, flying buttresses, twin-towered gable
    P += [slab(-34, 0, -88, 21, 13, 74, W, GOLD, .12), mk('gable', SLATE, '#3F6A98', .2, pos=[-34, 13, -88], size=[22.5, 15, 75]),
          rep(slab(-46, 0, -120, 3.4, 10, 1.5, STONE, GOLD, .42), 8, [0, 0, 9]), rep(slab(-45.6, 10, -120, 1.6, 4.5, 1.5, STONE, GOLD, .7, top=.05), 8, [0, 0, 9]),
          rep(slab(-44.7, 7, -115.5, .3, 4.6, 3.4, *lit, 1.2), 7, [0, 0, 9]), slab(-34, 2.4, -125.4, 8.4, 13, .5, *lit, 1.35),
          slab(-34, 0, -125.6, 4, 4.4, .6, '#1A120A')]
    for d in (-2.1, 0, 2.1):
        P.append(slab(-34 + d, 2.4, -125.8, .35, 13, .3, STONE, GOLD, .4))
    for d in (-8.8, 8.8):
        P += [slab(-34 + d, 0, -126, 5.6, 25, 5.6, STONE, GOLD, .34), slab(-34 + d, 25, -126, 6.2, .8, 6.2, STONE, GOLD, .9),
              slab(-34 + d, 25.8, -126, 5, 6, 5, SLATE, '#3F6A98', .3, top=.08), slab(-34 + d, 14, -128.9, 2, 7, .3, *lit, 1.2),
              slab(-34 + d, 4, -128.9, 2, 6, .3, *lit, 1.0)]
    for z in (-120, 120):
        P += [slab(33, 0, z, 25, 31, 22, STONE, GOLD, .22), slab(33, 31, z, 24, 9, 21, SLATE, '#3F6A98', .2, top=.45)]
    # Victoria Tower (98.5 m)
    x, z = -26, 118
    P += [slab(x, 0, z, 21, 84, 21, STONE, GOLD, .36), slab(x, 84, z, 23, 1.6, 23, STONE, GOLD, .85)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            P += [cyl(x + 10.5 * sx, 0, z + 10.5 * sz, 2.7, 90, STONE, GOLD, .5, seg=8),
                  cyl(x + 10.5 * sx, 90, z + 10.5 * sz, 2.9, 9, '#C99A3A', '#FFC14A', .8, top=.1, seg=8)]
    for i in (-1, 0, 1):
        for y in (24, 52):
            for s in (-1, 1):
                P += [slab(x + 5.4 * i, y, z + 10.6 * s, 2.6, 21, .4, '#4B3515', '#FFB347', 1.1),
                      slab(x + 10.6 * s, y, z + 5.4 * i, .4, 21, 2.6, '#4B3515', '#FFB347', 1.1)]
    P += [beam((x, 85, z), (x, 121, z), .7, '#C99A3A', '#FFC14A', .8), box(x, 116, z + 5, .3, 6, 9, RED, RED, 1.2)]
    # central octagon
    P += [cyl(-4, 17, 6, 9, 28, STONE, GOLD, .34, seg=8), cyl(-4, 45, 6, 6.6, 14, STONE, '#FFD98A', .9, seg=8),
          cyl(-4, 59, 6, 6.4, 32, SLATE, GOLD, .4, top=.1, seg=8)]
    return P


# =================================================================== London Eye
def london_eye():
    """135 m observation wheel. Local z lies in the wheel plane, +x is the
    river side; the A-frame leans over the walk. Placed at its real hub but
    turned 28 degrees so that the runner sees a wheel, not its edge, and
    passes below the southern rim."""
    P, cy, R = [], 72.0, 59.0
    pink, ice = '#FF1F62', '#8CC4FF'
    P += [ring(-1.9, cy, 0, R, .5, 'x', '#D5DEEE', pink, 2.1, seg=72, sides=4),
          ring(1.9, cy, 0, R, .5, 'x', '#D5DEEE', pink, 2.1, seg=72, sides=4),
          ring(0, cy, 0, R - 4.2, .42, 'x', '#D5DEEE', '#7C5BFF', 1.7, seg=72, sides=4)]
    n = 48
    for i in range(n):                                  # triangulated rim
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + .5) / n
        q = (0, cy + (R - 4.2) * math.sin(b), (R - 4.2) * math.cos(b))
        for sx in (-1.9, 1.9):
            for t in (a, 2 * math.pi * (i + 1) / n):
                P.append(beam((sx, cy + R * math.sin(t), R * math.cos(t)), q, .22, '#B9C6DC', pink, .55))
    for i in range(64):                                 # cable spokes
        a = 2 * math.pi * i / 64
        P.append(beam((2.6 if i % 2 else -2.6, cy, 0), (0, cy + (R - 4.4) * math.sin(a), (R - 4.4) * math.cos(a)),
                      .13, '#8FA6C8', ice, .8))
    for i in range(32):                                 # glass capsules
        a = 2 * math.pi * (i + .5) / 32
        P.append(ball(0, cy + (R + 2.9) * math.sin(a), (R + 2.9) * math.cos(a), (3.7, 2.0, 2.0), '#CFE7FF', '#6FBCFF', 1.7, 10, 6))
    P += [beam((-6.5, cy, 0), (6.5, cy, 0), 4.2, '#D5DEEE', ice, 1.0),
          beam((-9.5, cy, 0), (-6.5, cy, 0), 2.4, '#D5DEEE', WHITE, 1.4)]
    for s in (-1, 1):                                   # A-frame and back-stays
        P += [beam((-8.5, cy, 0), (-56, 0, 11 * s), 2.6, '#E6ECF6', ice, .75),
              beam((-8.6, cy + .8, 0), (-56.2, .8, 11 * s), .5, WHITE, pink, 2.0),
              beam((-8.5, cy, 0), (-76, 0, 6 * s), .4, '#8FA6C8', ice, .5),
              slab(-56, 0, 11 * s, 5, 1.6, 5, '#6B7890'), slab(-76, 0, 6 * s, 4, 1.4, 4, '#6B7890')]
    # boarding platform on the water
    P += [slab(3, 0, 17, 9, 1.4, 56, '#2A3850', ice, .15), rep(slab(-1.6, 1.4, -8, .3, 1.2, 4, WHITE, ice, 1.3), 10, [0, 0, 5.6])]
    return P


def south_bank_lion():
    """The Coade stone lion standing guard at the bridge foot (enlarged)."""
    c, e, g = '#C9C3B4', '#FFF0D0', .5
    P = [slab(0, 0, 0, 4.4, 4.6, 8.4, '#6E6A62', '#FFD9A0', .15), slab(0, 4.6, 0, 4.9, .5, 9, c, e, .4),
         ball(0, 8.7, -.4, (1.35, 1.45, 3.1), c, e, g, 12, 8), ball(0, 9.5, 2.5, (1.7, 1.9, 1.6), c, e, g, 12, 8),
         ball(0, 10.1, 3.6, (1.0, 1.05, 1.1), c, e, g, 10, 6), ball(0, 9.7, 4.6, (.6, .5, .5), c, e, g, 8, 5),
         beam((0, 9, -3.3), (0, 6.2, -4), .35, c, e, g), ball(0, 6, -4, .45, c, e, g)]
    for x in (-.8, .8):
        for z in (-2.6, 2.3):
            P += [slab(x, 5.1, z, .75, 3.3, .85, c, e, g), slab(x, 5.1, z + .3, .85, .5, 1.3, c, e, g)]
    return P


# =============================================================== around Waterloo
def cinema_drum():
    """Glass cinema rotunda in the Waterloo roundabout, wrapped in light."""
    P = [cyl(0, 0, 0, 19.5, 25, '#1C2B44', '#274F8A', .3, seg=32), cyl(0, 25, 0, 20.4, .9, '#C8D4E8', WHITE, 1.4, seg=32),
         cyl(0, 3.4, 0, 21.4, .5, '#C8D4E8', FOG, 1.6, seg=32)]
    cols = (RED, ROYAL, AMBER, VIOLET, FOG, '#FF5FA8')
    for i, col in enumerate(cols):
        a = i * 10
        P.append(dict(box(0, 13.6, .3, 3.0, 17 if i % 2 else 12, .5, col, col, 1.5),
                      around=dict(n=6, r=21, **{'from': a, 'to': a + 360})))
    P.append(dict(slab(0, 0, 0, .5, 25, .8, '#A8B8D0', FOG, .5), around=dict(n=36, r=21.3, **{'from': 5, 'to': 365})))
    return P


def waterloo_station():
    """Long glazed train sheds behind the Victory Arch (+z = frontage)."""
    lit = ('#4B3515', WARM)
    P = [slab(0, 0, 70, 118, 17, 16, '#8E826C', GOLD, .2), slab(0, 17, 70, 119, .8, 17, '#8E826C', GOLD, .9),
         slab(0, 0, -34, 117, 9, 186, '#3A3F4A', FOG, .1)]
    for i in range(6):
        x = -49 + 19.6 * i
        P.append(ball(x, 9, -34, (10.2, 9.5, 94), '#23425F', FOG, .5, seg=14, rings=4, half=True))
        for j in range(5):                              # shed ribs, half hoops
            z, k = -98 + 32 * j, math.sqrt(1 - ((-64 + 32 * j) / 94) ** 2)
            q = [(x + 10.3 * k * math.cos(math.pi * a / 8), 9 + 9.7 * k * math.sin(math.pi * a / 8), z) for a in range(9)]
            P += [beam(a, b, .3, '#C8D4E8', WHITE, 1.0) for a, b in zip(q, q[1:])]
    for y, h in ((1.2, 5), (8.4, 6)):
        P += [rep(slab(-55, y, 78.2, 4.4, h, .4, *lit, 1.3), 6, [8, 0, 0]), rep(slab(15, y, 78.2, 4.4, h, .4, *lit, 1.3), 6, [8, 0, 0])]
        for x in (-59.1, 59.1):
            P += [rep(slab(x, y, 64.4, .4, h, 2.6, *lit, 1.0), 4, [0, 0, 4]), slab(x, y + h * .64, 70.4, .7, .22, 14.6, '#4A3420')]
    for y, h in ((1.2, 5), (8.4, 6)):                   # glazing bars
        P += [rep(slab(x, y, 78.3, .22, h, .5, '#4A3420'), 6, [8, 0, 0]) for x in (-55.7, -54.3, 14.3, 15.7)]
        P += [slab(x, y + h * .64, 78.3, 44.4, .22, .5, '#4A3420') for x in (-35, 35)]
    for x in (-59.1, 59.1):
        P += [rep(slab(x, 1.2, 64.4 + d, .6, 13.2, .2, '#4A3420'), 4, [0, 0, 4]) for d in (-.45, .45)]
    for x in (-59.3, 59.3):
        P.append(rep(slab(x, 0, 62.4, .7, 17, .8, '#8E826C', GOLD, .6), 5, [0, 0, 4]))
    P += [rep(slab(-59, 0, 78.4, .9, 17, .7, '#8E826C', GOLD, .6), 7, [8, 0, 0]), rep(slab(11, 0, 78.4, .9, 17, .7, '#8E826C', GOLD, .6), 7, [8, 0, 0]),
          mk('arch', STONE, GOLD, .5, pos=[0, 0, 79], size=[22, 25, 5], opening=[11, 17]), slab(0, .5, 77, 10.6, 15, .4, *lit, 1.5),
          mk('gable', STONE, GOLD, .8, pos=[0, 25, 79], size=[22, 5, 5]), slab(0, 24.2, 79, 23, .9, 6, STONE, GOLD, 1.0)]
    return P


def rail_overpass():
    """Thameslink viaduct crossing Union Street, a lit train standing on it."""
    P = [rep(mk('arch', BRICK, BRICK_GLOW, .16, pos=[s * 15.6, 0, 0], size=[12, 8.6, 11], opening=[8, 6.6]), 4, [12 * s, 0, 0])
         for s in (-1, 1)]
    P += [slab(0, 7.4, 0, 20.4, .9, 11, '#243042')]
    for sg in (-1, 1):
        for zf in (-5.6, 5.6):                          # stone string courses, brick piers, ring arches
            P += [rep(slab(sg * 10, 0, zf, 1.0, 8.6, .35, '#5E3026', BRICK_GLOW, .1), 5, [12 * sg, 0, 0]),
                  slab(sg * 33.6, 7.7, zf, 48, .4, .5, '#A89880', GOLD, .5), rep(slab(sg * 10, 2.6, zf, 1.3, .35, .6, '#A89880', GOLD, .5), 5, [12 * sg, 0, 0])]
            for j in range(9):
                t, u = math.pi * j / 9, math.pi * (j + 1) / 9
                P.append(rep(beam((sg * 15.6 - 4.25 * math.cos(t), 2.6 + 4.25 * math.sin(t), zf), (sg * 15.6 - 4.25 * math.cos(u), 2.6 + 4.25 * math.sin(u), zf),
                                  .5, '#A5644C', BRICK_GLOW, .55), 4, [12 * sg, 0, 0]))
    for z in (-5.6, 5.6):
        P += [slab(0, 7.3, z, 22, 2.4, .45, '#33506E', '#4C86C6', .35),
              slab(0, 7.3, z * 1.05, 22, .25, .3, RED, RED, 2.4), slab(0, 9.6, z * 1.05, 22, .22, .3, FOG, FOG, 2.2),
              rep(slab(-10.4, 7.5, z * 1.05, .3, 2.1, .3, '#5C7FA6', FOG, .5), 9, [2.6, 0, 0]),
              slab(34.5, 8.6, z, 45, 1.1, .5, BRICK, BRICK_GLOW, .3), slab(-34.5, 8.6, z, 45, 1.1, .5, BRICK, BRICK_GLOW, .3)]
    for i in range(5):                                  # train: 5 coaches along local x
        x = -44 + 20.4 * i
        P += [slab(x, 8.9, 1.6, 19.6, 3.5, 2.8, '#D9E2F0', FOG, .25), slab(x, 10.5, 1.6, 18.6, 1.1, 2.9, '#FFE9B8', WARM, 1.9),
              slab(x, 9.0, 1.6, 19.7, .8, 2.92, ROYAL, ROYAL, .8)]
    P += [slab(-54.2, 8.9, 1.6, .5, 3.4, 2.7, '#FFD21F', '#FFD21F', .8)]
    return P


def bankside_chimney():
    """The former Bankside Power Station: 99 m brick chimney, turbine hall and
    the folded-brick extension (local x along the river)."""
    P = [slab(0, 0, 8, 160, 34, 30, BRICK, BRICK_GLOW, .14), slab(0, 0, -14, 150, 25, 20, BRICK, BRICK_GLOW, .12),
         slab(0, 34, 8, 152, 4.5, 22, '#BFE2FF', FOG, 1.5),
         slab(0, 0, -20, 13, 96, 13, '#8A4F3B', BRICK_GLOW, .42), slab(0, 88, -20, 13.6, 9, 13.6, '#D9C8FF', VIOLET, 1.7)]
    for i in (-1, 0, 1):
        for s in (-1, 1):
            P += [slab(3.4 * i, 34, -20 + 6.6 * s, .7, 52, .3, '#3A1E16', '#FF8A5A', .8),
                  slab(6.6 * s, 34, -20 + 3.4 * i, .3, 52, .7, '#3A1E16', '#FF8A5A', .8)]
    P += [rep(slab(-66, 5, 23.2, 4, 26, .4, '#4B3515', WARM, 1.0), 12, [12, 0, 0]),
          mk('prism', '#8A5A44', BRICK_GLOW, .3, points=[[-62, 26], [-18, 24], [-12, 58], [-50, 68], [-70, 48]], y0=0, y1=64, top=.52)]
    for y in range(8, 62, 9):
        k = 1 - .48 * y / 64 + .012
        pts = [[-62, 26], [-18, 24], [-12, 58], [-50, 68], [-70, 48]]
        cx, cz = sum(p[0] for p in pts) / 5, sum(p[1] for p in pts) / 5
        P.append(mk('prism', '#FFE0A8', WARM, 1.2, points=[[round(cx + (a - cx) * k, 2), round(cz + (b - cz) * k, 2)] for a, b in pts],
                    y0=y, y1=y + .9))
    return P


# ============================================================== London Bridge area
def cathedral():
    """Southwark Cathedral (local z along the nave, east = +z)."""
    f = '#7D7464'
    P = [slab(0, 0, -4, 13, 16, 74, f, GOLD, .26), mk('gable', SLATE, '#3F6A98', .2, pos=[0, 16, -4], size=[14, 7.5, 74]),
         slab(0, 0, -4, 25, 8.5, 70, f, GOLD, .2), slab(0, 0, 2, 38, 15, 11, f, GOLD, .24),
         mk('gable', SLATE, '#3F6A98', .2, pos=[0, 15, 2], size=[11, 7, 38], yaw=90),
         slab(0, 0, 2, 11, 37, 11, f, GOLD, .4), slab(0, 36.4, 2, 12, 1.2, 12, f, GOLD, .9)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            P += [slab(5.3 * sx, 0, 2 + 5.3 * sz, 1.8, 41, 1.8, f, GOLD, .55),
                  slab(5.3 * sx, 41, 2 + 5.3 * sz, 1.9, 9, 1.9, f, GOLD, .9, top=.05)]
    for s in (-1, 1):
        P += [rep(slab(6.6 * s, 10, -36, .3, 4.6, 2.2, '#3A2A50', '#B38BFF', 1.2), 9, [0, 0, 7.6])]
        for i in (-1, 1):
            P += [slab(2.2 * i, 23, 2 + 5.6 * s, 1.9, 11, .3, '#4B3515', WARM, 1.5), slab(5.6 * s, 23, 2 + 2.2 * i, .3, 11, 1.9, '#4B3515', WARM, 1.5)]
    P.append(slab(0, 3, -41.2, 5, 12, .4, '#3A2A50', '#B38BFF', 1.5))
    return P


def shard():
    """310 m of leaning glass: tapering octagon, floor light, open splinters."""
    base = [(-27, -15), (-15, -27), (15, -28), (28, -14), (27, 15), (14, 28), (-14, 27), (-28, 14)]
    H = 322.0

    def poly(y, k=1.0):
        f = (1 - y / H) * k
        return [[round(a * f, 2), round(b * f, 2)] for a, b in base]
    P = [mk('prism', '#1E3A5C', '#2F78C8', .36, points=poly(0), y0=0, y1=246, top=round(1 - 246 / H, 3), rough=.15, metal=.4)]
    for i, y in enumerate(range(9, 243, 9)):            # lit floors
        warm = i % 4 == 1
        P.append(mk('prism', '#BFD9F5', WARM if warm else FOG, 1.25 if warm else .7, points=poly(y, 1.01), y0=y, y1=y + (2.6 if warm else .7),
                    top=.992 if warm else 1.0))
    for i, (a, b) in enumerate(base):                   # glowing arrises
        k = 1 - 244 / H
        P.append(beam((a, 0, b), (a * k, 244, b * k), .75, '#DCEBFF', '#D6EAFF', 1.7))
    # the spire: separate shards that never meet
    for ang, r, w, y1, col in ((10, 6.2, 9.5, 309, WHITE), (62, 5.9, 7, 288, FOG), (118, 6.2, 9, 300, WHITE), (170, 6.2, 7, 283, RED),
                               (228, 6.0, 9.5, 304, WHITE), (290, 6.2, 8, 292, ROYAL), (338, 6.4, 6, 279, RED)):
        t = math.radians(ang)
        cx, cz, ux, uz = r * math.cos(t), r * math.sin(t), -math.sin(t), math.cos(t)
        n = 5
        for j in range(n):                              # lean inwards in short lifts
            y0, y2 = 236 + (y1 - 236) * j / n, 236 + (y1 - 236) * (j + 1) / n
            s = 1 - .8 * j / n
            q = 1 - .62 * j / n
            pts = [[cx * s + ux * w / 2 * q * e + math.cos(t) * d, cz * s + uz * w / 2 * q * e + math.sin(t) * d]
                   for e, d in ((-1, -.35), (1, -.35), (1, .35), (-1, .35))]
            P.append(mk('prism', '#BFD9F5', col, 1.5, points=[[round(a, 2), round(b, 2)] for a, b in pts],
                        y0=round(y0, 1), y1=round(y2, 1), top=.86))
    P += [slab(0, 0, 0, 62, 13, 60, '#22364F', FOG, .3), slab(0, 13, 0, 63, .6, 61, '#C8D4E8', WHITE, 1.2)]
    return P


def hms_belfast():
    """Museum cruiser, 187 m, dazzle paint and dressing lights (+z = bow)."""
    hull = [[-3.5, -93], [3.5, -93], [8.6, -82], [10.6, -40], [10.6, 22], [7.8, 58], [3.2, 84], [0, 94], [-3.2, 84], [-7.8, 58],
            [-10.6, 22], [-10.6, -40], [-8.6, -82]]
    fore = [[-9.6, 6], [9.6, 6], [10.4, 24], [7.9, 58], [3.3, 84], [0, 95], [-3.3, 84], [-7.9, 58], [-10.4, 24]]
    G, Gd, e = '#9FB0C2', '#2C4058', '#BCD4EE'
    P = [mk('prism', '#8E1F2B', RED, .6, points=[[a * 1.01, b * 1.002] for a, b in hull], y0=0, y1=.9),
         mk('prism', G, e, 0.41, points=hull, y0=.9, y1=6.8), mk('prism', G, e, 0.41, points=fore, y0=6.8, y1=9.6),
         mk('prism', '#C8D4E8', FOG, 1.3, points=[[a * 1.01, b * 1.002] for a, b in hull], y0=6.1, y1=6.45)]
    for s in (-1, 1):                                   # disruptive camouflage + scuttles
        for z, w, h in ((-66, 15, 4.6), (-28, 20, 5), (8, 13, 6), (34, 12, 5)):
            P.append(slab(10.62 * s if abs(z) < 40 else 9.5 * s, 1.4, z, .3, h, w, Gd))
        P.append(rep(slab(10.75 * s, 4.6, -40, .2, .6, .6, WARM, WARM, 2.0), 16, [0, 0, 4]))
    P += [slab(0, 9.6, 34, 13, 5.5, 26, G, e, 0.37), slab(0, 15.1, 36, 11, 5, 15, G, e, 0.41), slab(0, 20.1, 37, 9, 3.4, 10, G, e, 0.48),
          slab(0, 20.9, 41.8, 8, 1.2, .6, WARM, WARM, 2.2), slab(0, 16.6, 43.4, 9.6, 1.1, .5, WARM, WARM, 1.8),
          cyl(0, 23.5, 36, 2.6, 4.5, G, e, 0.51, seg=12), box(0, 27, 36, 8, 1, 1.4, G, e, 0.51),
          slab(0, 6.8, -5, 14, 5.4, 34, G, e, 0.34), slab(0, 6.8, -40, 12, 6.6, 22, G, e, 0.37), slab(0, 13.4, -38, 8, 4, 10, G, e, 0.41),
          cyl(0, 17.4, -38, 2.2, 3.4, G, e, 0.51)]
    for z in (17, -14):                                 # raked funnels
        P += [cyl(0, 9, z, 3.5, 13, G, e, 0.51, seg=16, stretch=[.78, 1.3]), cyl(0, 22, z, 3.65, 2.2, '#12161E', RED, .35, seg=16, stretch=[.78, 1.3]),
              ring(0, 21.6, z, 3.4, .2, 'y', RED, RED, 2.0, seg=16, sides=4)]
    for z, y, d in ((64, 9.6, 1), (52, 13, 1), (-58, 11, -1), (-71, 7, -1)):   # triple turrets
        P += [cyl(0, y - 4 if y in (13, 11) else y - .6, z, 3.4, 4 if y in (13, 11) else .8, Gd),
              slab(0, y, z, 8.4, 3, 8.2, G, e, 0.58, top=.86)]
        for x in (-2.3, 0, 2.3):
            P.append(beam((x, y + 1.7, z + 3.4 * d), (x, y + 3.3, z + 13 * d), .5, G, e, 0.60))
    for z, top in ((25, 42), (-20, 37)):                # tripod masts
        P += [beam((0, 12, z), (0, top, z), .7, G, e, 0.60), beam((-3, 12, z - 5), (0, top - 9, z), .4, G, e, 0.60),
              beam((3, 12, z - 5), (0, top - 9, z), .4, G, e, 0.60), beam((-5, top - 7, z), (5, top - 7, z), .35, G, e, 0.60),
              ball(0, top, z, .7, RED, RED, 3.0)]
    for a, b, n in (((0, 11, 93), (0, 42, 25), 16), ((0, 42, 25), (0, 37, -20), 9), ((0, 37, -20), (0, 8, -92), 15)):
        for i in range(n + 1):                          # overall dressing lights
            u = i / n
            P.append(ball(0, a[1] + (b[1] - a[1]) * u - 9 * u * (1 - u) * (1 if n > 9 else .4), a[2] + (b[2] - a[2]) * u, .42,
                          (WHITE, RED, FOG)[i % 3], (WHITE, RED, FOG)[i % 3], 2.6, seg=6, rings=4))
    return P


def glass_egg():
    """The old City Hall: a glass globe leaning back from the river (+z)."""
    P, n, H, lean = [], 15, 45.0, 15.0

    def r_at(u):
        return 24.0 * math.sqrt(max(0.0, 1 - ((u - .37) / .68) ** 2)) + .6
    h = H / n
    for i in range(n):
        z, r, up = lean * i / n, r_at(i / n), r_at((i + 1) / n)
        P += [cyl(0, h * i, z, r, h, '#1B3550', FOG, .35, top=up, seg=24, rough=.15),
              cyl(0, h * i + h * .8, z + .3, r * .2 + up * .8 + .2, .4, '#E4F0FF', (FOG, WARM)[i % 4 == 1], 1.5, seg=24)]
    q = []
    for k in range(27):                                 # the helical ramp glowing inside
        u, t = .04 + .9 * k / 26, 2 * math.pi * 1.5 * k / 26
        q.append(((r_at(u) + .5) * math.cos(t), H * u, lean * u + (r_at(u) + .5) * math.sin(t)))
    P += [beam(a, b, 1.3, '#FFE4B0', AMBER, 2.0) for a, b in zip(q, q[1:])]
    P.append(ball(0, H - .3, lean, (r_at(1), 1.6, r_at(1)), '#E4F0FF', WHITE, 1.5, half=True))
    return P


# ================================================================== the City
def gherkin():
    prof = [(0, 24.5), (18, 26.6), (40, 28.0), (64, 28.2), (88, 27.2), (110, 24.6), (130, 20.6), (147, 15.6), (160, 10.6), (170, 5.8), (180, .3)]

    def r_at(y):
        for (y0, r0), (y1, r1) in zip(prof, prof[1:]):
            if y <= y1:
                return r0 + (r1 - r0) * (y - y0) / (y1 - y0)
        return .3
    P = [cyl(0, y0, 0, r0, y1 - y0, '#17324A', '#1F6E9E', .35, top=r1, seg=24, rough=.15) for (y0, r0), (y1, r1) in zip(prof, prof[1:])]
    for k in range(6):                                  # the six twisting light wells
        q = []
        for j in range(17):
            y = 2 + 166 * j / 16
            t = math.radians(60 * k + 150 * j / 16)
            q.append(((r_at(y) + .35) * math.cos(t), y, (r_at(y) + .35) * math.sin(t)))
        P += [beam(a, b, 1.5, '#D6F2FF', '#9FE8FF', 1.7) for a, b in zip(q, q[1:])]
    for y in (22, 46, 70, 94, 116):
        P.append(cyl(0, y, 0, r_at(y) + .25, 1.0, '#FFE4B0', WARM, 1.1, seg=24))
    P += [ring(0, 160, 0, 10.9, .5, 'y', WHITE, WHITE, 2.2, seg=24, sides=4), ball(0, 171, 0, (5.6, 8, 5.6), '#D6F2FF', '#CFF3FF', 1.6)]
    return P


def walkie_talkie():
    """Top-heavy tower with a glowing sky garden (local z = depth)."""
    w, d = 46, 31
    P, n = [], 10
    f = lambda u: 1 + .30 * u ** 1.6                    # noqa: E731  flare
    for i in range(n):
        a, b = f(i / n), f((i + 1) / n)
        P.append(slab(0, 14.4 * i, 0, w * a, 14.4, d * a, '#22384F', '#3C7FC0', .3, top=round(b / a, 4), rough=.2))
        P.append(slab(0, 14.4 * i + 9, 0, w * (a + b) / 2 + .5, 1.6 if i % 3 else 4, d * (a + b) / 2 + .5, '#FFE4B0', WARM if i % 3 else FOG, .9))
    k = f(1)
    P.append(ball(0, 144, 0, (w * k / 2, 10, d * k / 2), '#D6F2FF', '#BFEFFF', 1.5, seg=20, rings=5, half=True))
    for i in range(9):
        u = -1 + 2 * i / 8
        for s in (-1, 1):
            P += [beam((u * w * f(j / 5) / 2, 144 * j / 5, s * (d * f(j / 5) / 2 + .3)),
                       (u * w * f((j + 1) / 5) / 2, 144 * (j + 1) / 5, s * (d * f((j + 1) / 5) / 2 + .3)), .8, '#C8D4E8', FOG, .9) for j in range(5)]
    return P


def cheesegrater():
    """Wedge tower: vertical north core, sloping glass south face (+z)."""
    P, n = [], 14
    for i in range(n):
        d = 46 * (1 - i / n) + 6
        P += [slab(0, 16 * i, -24 + d / 2, 46, 16, d, '#1E3550', '#3C7FC0', .3), slab(0, 16 * i + 14.6, -24 + d / 2, 46.4, 1.2, d + .4, '#FFE4B0', (FOG, WARM)[i % 3 == 0], 1.0)]
    for x in (-23.2, -7.7, 7.7, 23.2):
        P.append(beam((x, 0, 28.6), (x, 224, -17.4), 1.1, '#F0D24A', AMBER, 1.5))
    P.append(slab(0, 0, -27, 40, 226, 6, '#33465E', RED, .25))
    return P


# ============================================================== Tower of London
def tower_of_london():
    """The White Tower with its four caps, inner towers and the river wall.
    Placed at the White Tower; local x = east, z = south."""
    c, e = '#C2B9A6', '#FFE3B0'
    k = 1.3                                             # keep enlarged, it hides behind Tower Bridge
    P = [slab(0, 0, 0, 36 * k, 27 * k, 33 * k, c, e, .44), slab(0, 27 * k, 0, 37 * k, 1.2, 34 * k, c, e, .85)]
    for s in (-1, 1):
        P += [rep(slab(-16 * k, 28 * k, s * 16.5 * k, 2.4, 2, 1.2, c, e, .7), 9, [4 * k, 0, 0]),
              rep(slab(s * 18 * k, 28 * k, -14 * k, 1.2, 2, 2.4, c, e, .7), 8, [0, 0, 4 * k])]
        for i in range(5):
            for y in (8, 17):
                P += [slab((-12 + 6 * i) * k, y * k, s * 16.6 * k, 2.2, 5, .4, '#4B3515', WARM, 1.5),
                      slab(s * 18.1 * k, y * k, (-11 + 5.5 * i) * k, .4, 5, 2.2, '#4B3515', WARM, 1.5)]
        P += [rep(slab((-15 + 6 * 0) * k, 0, s * 16.8 * k, 1.8, 27 * k, .7, c, e, .6), 6, [6 * k, 0, 0])]
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = 17.2 * k * sx, 15.8 * k * sz
            P += [cyl(x, 0, z, 4.2 * k, 33 * k, c, e, .55, seg=10), cyl(x, 33 * k, z, 4.5 * k, 1.2, c, e, .95, seg=10),
                  ball(x, 34 * k, z, (3.9 * k, 4.4 * k, 3.9 * k), '#3E566F', FOG, .7, 10, 5, half=True),
                  cyl(x, 38 * k, z, 1.0, 4.2 * k, '#C99A3A', '#FFC14A', 1.6, top=.1, seg=6),
                  slab(x, 42 * k, z, .2, 2.4, 3, RED, RED, 1.8)]
    P += [beam((0, 28 * k, 0), (0, 50 * k, 0), .6, '#C99A3A', '#FFC14A', .8), box(0, 47 * k, 5, .3, 6, 10, RED, RED, 1.6)]
    # curtain wall and mural towers at their surveyed places (metres from the keep)
    S = 'Byward -128 32 7|St Thomas -62 70 8|Cradle 31 97 6|Well 73 96 5|Develin 92 99 5|Salt 70 72 6|Martin 72 -65 7|Brass Mount 96 -76 11|' \
        'Legge -78 -95 9|Beauchamp -90 -26 7|Bell -106 30 6'
    T = {}
    for q in S.split('|'):
        n, x, z, r = q.rsplit(' ', 3)
        x, z, r = float(x), float(z), float(r)
        T[n] = (x, z)
        h = 15 if n in ('Salt', 'Martin', 'Beauchamp', 'Bell') else 11
        P += [cyl(x, 0, z, r, h, '#8F8674', GOLD, .34, seg=10), cyl(x, h, z, r + .5, 1.4, '#8F8674', GOLD, .85, seg=10)]
    for a, b, h in (('Byward', 'St Thomas', 8), ('St Thomas', 'Cradle', 8), ('Cradle', 'Well', 8), ('Well', 'Develin', 8), ('Develin', 'Brass Mount', 8),
                    ('Bell', 'Beauchamp', 11), ('Martin', 'Salt', 11), ('Legge', 'Brass Mount', 8), ('Byward', 'Legge', 8)):
        (x0, z0), (x1, z1) = T[a], T[b]
        L, yw = math.hypot(x1 - x0, z1 - z0), math.degrees(math.atan2(x1 - x0, z1 - z0))
        P += [slab((x0 + x1) / 2, 0, (z0 + z1) / 2, 3, h, L, '#8F8674', GOLD, .26, yaw=yw),
              slab((x0 + x1) / 2, h, (z0 + z1) / 2, 3.4, .5, L, '#8F8674', GOLD, 1.0, yaw=yw)]
    return P


# ================================================================= Tower Bridge
SPAN = 97.0          # metres between the tower centres (81 in reality)
SIDE = 80.0          # tower centre to abutment gateway
STEEL, STEEL_GLOW = '#7FB9E6', '#58B4FF'
PORT, PORT_GLOW = '#C2BAA8', '#FFDDA0'


END = 24.0           # the track stops this far beyond the south tower


def squash(parts, y0=17.3, k=.74):
    """Lowers everything above `y0`, so that the whole tower fits the frame."""
    f = lambda y: y if y < y0 else y0 + (y - y0) * k    # noqa: E731
    for p in parts:
        if p['shape'] == 'box':
            c, h = p['pos'][1], p['size'][1]
            a, b = f(c - h / 2), f(c + h / 2)
            p['pos'][1], p['size'][1] = round((a + b) / 2, 3), round(b - a, 3)
        elif p['shape'] in ('cylinder', 'gable'):
            c, h = p['pos'][1], p['height'] if p['shape'] == 'cylinder' else p['size'][1]
            p['pos'][1] = round(f(c), 3)
            if p['shape'] == 'cylinder':
                p['height'] = round(f(c + h) - f(c), 3)
            else:
                p['size'][1] = round(f(c + h) - f(c), 3)
        elif p['shape'] == 'sphere':
            p['pos'][1] = round(f(p['pos'][1]), 3)
        elif p['shape'] == 'beam':
            p['from'][1], p['to'][1] = round(f(p['from'][1]), 3), round(f(p['to'][1]), 3)
    return parts


def parapet(x, z0, z1):
    """Cast-iron parapet: dark blue panels, white uprights, one red tube."""
    n = max(2, round((z1 - z0) / 3))
    st, m = (z1 - z0) / n, (z0 + z1) / 2
    return [box(x, .15, m, .22, 1.5, z1 - z0, '#1D3E6E', '#2C62B4', .4), rep(slab(x, -.7, z0 + st / 2, .5, 1.75, .3, '#D8EAFB', '#8CB8E8', .7), n, [0, 0, st]),
            box(x, .98, m, .5, .16, z1 - z0, '#D8EAFB', '#8CB8E8', .9), box(x, 1.16, m, .26, .14, z1 - z0, RED, RED, 2.0),
            box(x, -.75, m, .6, .3, z1 - z0, '#D8EAFB', '#8CB8E8', 1.0)]


def bridge_tower(zc):
    """Gothic tower; the road runs through its arch (y = 0 is the deck)."""
    P = [mk('prism', '#5D6470', FOG, .12, points=[[-20, zc - 10], [20, zc - 10], [28, zc], [20, zc + 10], [-20, zc + 10], [-28, zc]], y0=-10, y1=-1.5),
         mk('prism', FOG, FOG, 1.7, points=[[-20.3, zc - 10.3], [20.3, zc - 10.3], [28.4, zc], [20.3, zc + 10.3], [-20.3, zc + 10.3], [-28.4, zc]], y0=-2.1, y1=-1.7),
         mk('arch', PORT, PORT_GLOW, .42, pos=[0, -1.4, zc], size=[23.6, 19, 16], opening=[14.8, 13.6], seg=12),
         slab(0, 17.6, zc, 21.6, 18.4, 14.6, PORT, PORT_GLOW, .34)]
    for y in (17.3, 26.2, 35.6):
        P.append(slab(0, y, zc, 23.8, .8, 16.6, PORT, PORT_GLOW, 1.0))
    # arch rim picked out in neon
    for s in (-1, 1):
        z = zc + 8.15 * s
        q = [(-7.5, 0)] + [(-7.5 * math.cos(math.pi * i / 12), 4.8 + 7.5 * math.sin(math.pi * i / 12)) for i in range(13)] + [(7.5, 0)]
        P += [beam((a[0], a[1], z), (b[0], b[1], z), .4, RED, RED, 2.3) for a, b in zip(q, q[1:])]
        P += [slab(0, 13.1, z, 3.6, 4.0, .3, WHITE, WHITE, .8), slab(0, 13.1, z + .1 * s, .85, 4.0, .4, RED, RED, 1.5),
              slab(0, 15.0, z + .1 * s, 3.6, .85, .4, RED, RED, 1.5)]
        for x in (-5.2, 0, 5.2):                        # traceried windows
            for y, h in ((19.4, 5.6), (28.2, 6.2)):
                P += [slab(x, y, zc + 7.4 * s, 3.0, h, .3, '#5A3F18', '#FFC35E', 1.55), slab(x, y, zc + 7.6 * s, .35, h, .3, PORT, PORT_GLOW, .5),
                      slab(x, y + h * .55, zc + 7.6 * s, 3.0, .3, .3, PORT, PORT_GLOW, .5)]
        for dz in (-3.4, 3.4):
            for y, h in ((3, 8), (19.4, 5.6), (28.2, 6.2)):
                P.append(slab((10.9 if y > 9 else 11.9) * s, y, zc + dz, .3, h, 2.6, '#5A3F18', '#FFC35E', 1.4))
        # stepped gables against the great roof
        P += [mk('gable', PORT, PORT_GLOW, .55, pos=[0, 36.4, zc + 6.6 * s], size=[9.6, 10, 2.2]),
              slab(0, 37.6, zc + 7.8 * s, 2.4, 4.6, .3, '#5A3F18', '#FFC35E', 1.7),
              mk('gable', PORT, PORT_GLOW, .55, pos=[9.8 * s, 36.4, zc], size=[8, 8, 2.2], yaw=90)]
    P += [slab(0, 36.4, zc, 18.4, 16.6, 12.4, '#2C4460', '#4F9BE0', .34, top=.2),
          slab(0, 52.6, zc, 4.6, .7, 3.4, '#C99A3A', '#FFC14A', 1.4), slab(0, 53.3, zc, 2.6, 4, 2.2, '#FFE9B8', '#FFE0A0', 2.0),
          slab(0, 57.3, zc, 3.2, 6, 2.8, '#C99A3A', '#FFC14A', 1.3, top=.05), ball(0, 63.6, zc, .7, '#C99A3A', '#FFC14A', 2.0)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = 11.2 * sx, zc + 7.6 * sz
            P += [cyl(x, -1.4, z, 2.65, 41.6, PORT, PORT_GLOW, .5, seg=8), cyl(x, 40.2, z, 3.1, 1.2, PORT, PORT_GLOW, 1.1, seg=8),
                  cyl(x, 41.4, z, 2.8, 11.6, '#2C4460', '#4F9BE0', .5, top=.12, seg=8), ball(x, 53.6, z, .6, '#C99A3A', '#FFC14A', 2.2, 6, 4),
                  beam((x + 2.55 * sx, 0, z + 1.1 * sz), (x + 2.55 * sx, 40, z + 1.1 * sz), .22, FOG, '#58C8FF', 2.6)]
            for y in (9, 17.4, 26.4, 35.4):
                P.append(cyl(x, y, z, 2.95, .55, PORT, PORT_GLOW, 1.1, seg=8))
    for s in (-1, 1):                                   # buttress strips give the walls depth
        for x in (-7.9, -2.6, 2.6, 7.9):
            P.append(slab(x, 18, zc + 7.5 * s, .7, 18, .5, PORT, PORT_GLOW, .6))
    return squash(P)


def tower_bridge():
    """Local origin: south tower centre at deck height, +z = north."""
    P = bridge_tower(0) + bridge_tower(SPAN)
    # high level walkways
    z0, z1 = 7.6, SPAN - 7.6
    n = 13
    st = (z1 - z0) / n
    for x in (-7.4, 7.4):
        P += [box(x, 25.8, SPAN / 2, 3.8, .6, z1 - z0, STEEL, STEEL_GLOW, .5), box(x, 30.6, SPAN / 2, 4.2, .6, z1 - z0, STEEL, STEEL_GLOW, .6),
              box(x, 28.2, SPAN / 2, 3.0, 4.2, z1 - z0, '#1C3450', '#3F8FE8', .35),
              rep(box(x, 25.45, z0 + st / 2, 3.6, .2, .35, '#D8EAFB', '#A8D8FF', 1.0), n, [0, 0, st])]
        for dx, col in ((-2.05, RED), (2.05, ROYAL)):
            P += [box(x + dx, 25.4, SPAN / 2, .26, .3, z1 - z0, col, col, 2.6), box(x + dx, 31, SPAN / 2, .26, .3, z1 - z0, WHITE, WHITE, 1.6)]
            for i in range(n):
                a, b = z0 + st * i, z0 + st * (i + 1)
                P += [beam((x + dx, 26, a), (x + dx, 30.4, b), .3, '#D8EAFB', '#A8D8FF', 1.1),
                      beam((x + dx, 30.4, a), (x + dx, 26, b), .3, '#D8EAFB', '#A8D8FF', 1.1),
                      beam((x + dx, 26, a), (x + dx, 30.4, a), .3, '#D8EAFB', '#A8D8FF', .9)]
    # suspended side spans: two stiffened chains each side, both banks
    for zt, d in ((0, -1), (SPAN, 1)):
        a, low, end = 8.2, 55.0, SIDE

        def top(t):
            return 3.4 + 18.6 * ((low - t) / (low - a)) ** 2 if t < low else 3.4 + 9.5 * ((t - low) / (end - low)) ** 1.7

        def bot(t):
            m = math.sin(math.pi * (t - a) / (low - a)) if t < low else math.sin(math.pi * (t - low) / (end - low)) * .5
            return top(t) - .5 - 3.4 * max(0, m) * (1 if t > low else .8)
        ts = [a + (end - a) * i / 16 for i in range(17)]
        for x in (-8.2, 8.2):
            for i, (t, u) in enumerate(zip(ts, ts[1:])):
                P += [beam((x, top(t), zt + d * t), (x, top(u), zt + d * u), .62, '#D8EAFB', '#8CCBFF', 1.35),
                      beam((x, max(.6, bot(t)), zt + d * t), (x, max(.6, bot(u)), zt + d * u), .45, STEEL, STEEL_GLOW, 1.0),
                      beam((x, max(.6, bot(t)), zt + d * t), (x, top(u), zt + d * u), .24, STEEL, STEEL_GLOW, .8)]
                if i % 2 == 0:
                    P.append(beam((x, -.6, zt + d * t), (x, max(.7, bot(t)), zt + d * t), .2, STEEL, STEEL_GLOW, .8))
            m = zt + d * (8.2 + end) / 2
            P += parapet(x * .9, m - (end - 8.2) / 2, m + (end - 8.2) / 2)
        # abutment gateway
        g = zt + d * (end + 2.5)
        P += [mk('arch', PORT, PORT_GLOW, .42, pos=[0, -1.4, g], size=[22.6, 14.6, 7], opening=[14.8, 12.4], seg=10),
              slab(0, 13, g, 23, .8, 7.6, PORT, PORT_GLOW, 1.0), mk('gable', '#2C4460', '#4F9BE0', .4, pos=[0, 13.8, g], size=[7.4, 2.6, 21], yaw=90),
              slab(-10.5, -10, g, 6, 9, 9, '#5D6470', FOG, .12), slab(10.5, -10, g, 6, 9, 9, '#5D6470', FOG, .12)]
        for sx in (-1, 1):
            for sz in (-1, 1):
                P += [cyl(10.6 * sx, -1.4, g + 3.1 * sz, 1.7, 17.4, PORT, PORT_GLOW, .55, seg=8),
                      cyl(10.6 * sx, 16, g + 3.1 * sz, 1.9, 5.4, '#2C4460', '#4F9BE0', .5, top=.1, seg=8)]
    # bascules: curved undersides and (beyond the finish) the road onwards
    for x in (-5.6, 5.6):
        for zt, d in ((0, 1), (SPAN, -1)):
            half = SPAN / 2 - 10
            q = [(9.5 + half * i / 7) for i in range(8)]
            f = lambda t: -7.4 + 5.6 * math.sin(math.pi / 2 * (t - 9.5) / half)  # noqa: E731
            P += [beam((x, f(t), zt + d * t), (x, f(u), zt + d * u), .7, STEEL, STEEL_GLOW, 1.1) for t, u in zip(q, q[1:])]
            P += [beam((x, f(t), zt + d * t), (x, -1, zt + d * t), .3, STEEL, STEEL_GLOW, .7) for t in q[:-1]]
        P += parapet(x * 1.27, 8.2, SPAN - 8.2)
    a, b = END - .5, SPAN + SIDE + 6
    P += [box(0, -.62, (a + b) / 2, 13.4, 1.1, b - a, '#1B2638'), rep(box(0, -.04, a + 4, .3, .08, 3, WHITE, WHITE, .9), 24, [0, 0, 6.2]),
          box(0, -.03, SPAN / 2, 12.8, .1, .5, AMBER, AMBER, 2.2)]
    return P


# ===================================================== street dressing (world frame)
def street_dressing(rt, proj):
    """Things that follow the curving track. Returns ready landmark dicts."""
    def at(s, lat, y=0.0):
        """World point `lat` m right of the track, `y` m above the deck."""
        p, h = rt.at(s)
        return [float(p[0] - h[1] * lat), float(p[1] + y), float(p[2] + h[0] * lat)]

    def yaw(s):
        return round(math.degrees(rt.yaw(s)), 2)

    def S(lat, lon):
        return rt.project(*proj.ll(lat, lon), 0, rt.s[-1])

    def xbox(s, lat, y, w, h, d, c, e=None, g=0.0, dy=0.0, **k):
        """Box aligned with the track, base `y` above the deck."""
        q = at(s, lat, y + h / 2)
        return box(round(q[0], 2), round(q[1], 2), round(q[2], 2), w, h, d, c, e, g, yaw=round(yaw(s) + dy, 2), **k)

    def ln(s0, l0, y0, s1, l1, y1, t, c, e=None, g=0.0):
        return beam(at(s0, l0, y0), at(s1, l1, y1), t, c, e, g)

    def orb(s, lat, y, r, c, e, g, seg=6, rings=3):
        return ball(*[round(v, 2) for v in at(s, lat, y)], r, c, e, g, seg=seg, rings=rings)

    def post(s, lat, y, r, h, c, e=None, g=0.0, top=None, seg=6):
        return cyl(*[round(v, 2) for v in at(s, lat, y)], r, h, c, e, g, top=top, seg=seg)

    def flag(s, lat, y, w, h):
        """Union Flag banner facing the runner."""
        P = [xbox(s, lat, y, w, h, .06, '#0A2A8C', ROYAL, .9)]
        for sg in (-1, 1):
            P += [ln(s, lat - w / 2 * .92, y + h / 2 - sg * h / 2 * .92, s, lat + w / 2 * .92, y + h / 2 + sg * h / 2 * .92, .24, WHITE, WHITE, 1.3),
                  ln(s, lat - w / 2 * .92, y + h / 2 - sg * h / 2 * .92, s, lat + w / 2 * .92, y + h / 2 + sg * h / 2 * .92, .27 if h > 9 else .1, RED, RED, 1.6)]
        P += [xbox(s, lat, y, w * .34, h, .3, WHITE, WHITE, 1.3), xbox(s, lat, y + h / 2 - w * .17, w, w * .34, .3, WHITE, WHITE, 1.3),
              xbox(s, lat, y, w * .2, h, .36, RED, RED, 1.7), xbox(s, lat, y + h / 2 - w * .1, w, w * .2, .36, RED, RED, 1.7)]
        return P

    def kiosk(s, lat, k=1.25):
        """Red telephone kiosk with a warm light inside."""
        P = [xbox(s, lat, 0, 1.0 * k, .22 * k, 1.0 * k, '#5A0A16'), xbox(s, lat, .22 * k, .92 * k, 2.1 * k, .92 * k, BUS_RED, RED, .7),
             xbox(s, lat, .55 * k, .97 * k, 1.35 * k, .6 * k, '#FFE9B8', WARM, 1.5), xbox(s, lat, .55 * k, .6 * k, 1.35 * k, .97 * k, '#FFE9B8', WARM, 1.5),
             xbox(s, lat, 2.02 * k, .98 * k, .2 * k, .7 * k, WHITE, WHITE, 1.8), xbox(s, lat, 2.02 * k, .7 * k, .2 * k, .98 * k, WHITE, WHITE, 1.8),
             xbox(s, lat, 2.32 * k, 1.0 * k, .12 * k, 1.0 * k, BUS_RED, RED, 1.0), xbox(s, lat, 2.44 * k, .92 * k, .24 * k, .92 * k, BUS_RED, RED, .7, top=.6)]
        for y in (.85, 1.2, 1.55):
            P += [xbox(s, lat, y * k, .99 * k, .05 * k, .62 * k, BUS_RED), xbox(s, lat, y * k, .62 * k, .05 * k, .99 * k, BUS_RED)]
        return P

    def pillar_box(s, lat):
        return [post(s, lat, 0, .42, .25, '#14161C', seg=10), post(s, lat, .25, .37, 1.45, BUS_RED, RED, .7, seg=10),
                post(s, lat, 1.7, .46, .16, BUS_RED, RED, 1.0, seg=10), post(s, lat, 1.86, .42, .14, BUS_RED, RED, .7, top=.1, seg=10)]

    def belisha(s, lat):
        """Zebra-crossing beacon: striped pole, amber globe."""
        P = [post(s, lat, .5 * i, .09, .5, '#14161C' if i % 2 else WHITE, None if i % 2 else WHITE, 0 if i % 2 else 1.0) for i in range(6)]
        return P + [orb(s, lat, 3.3, .42, '#FFB020', '#FFA21A', 2.2, 14, 9)]

    def zebra(s):
        P = [xbox(s, -5.4 + 1.8 * i, .02, .9, .03, 4.2, WHITE, WHITE, .55) for i in range(7)]
        return P + belisha(s - 2.8, -7.7) + belisha(s + 2.8, 7.7)

    def festoon(s0, l0, y0, s1, l1, y1, n, sag, cols, r=.17):
        P, q = [], []
        for i in range(n + 1):
            u = i / n
            q.append((s0 + (s1 - s0) * u, l0 + (l1 - l0) * u, y0 + (y1 - y0) * u - 4 * sag * u * (1 - u)))
        for i, (a, b) in enumerate(zip(q, q[1:])):
            P.append(ln(*a, *b, .05, '#2A3448'))
            if i:
                q0 = at(*a)
                P.append(box(round(q0[0], 2), round(q0[1], 2), round(q0[2], 2), 1.7 * r, 1.7 * r, 1.7 * r, cols[i % len(cols)], cols[i % len(cols)], 2.8))
        return P

    def bunting(s, y=9.4):
        P, q = [], [(-9.2 + 18.4 * i / 12, y - 4 * 1.3 * (i / 12) * (1 - i / 12)) for i in range(13)]
        P += [ln(s, a[0], a[1], s, b[0], b[1], .05, WHITE, WHITE, .8) for a, b in zip(q[::2], q[2::2])]
        for i, (l, yy) in enumerate(q[1:-1]):
            c = (RED, WHITE, ROYAL)[i % 3]
            P.append(xbox(s, l, yy - .85, .14, .8, .03, c, c, 1.5, top=6))
        return P

    def globe_lamp(s, lat, hgt=4.6, col='#2B3546'):
        """Embankment lamp: cast-iron standard with an opal globe."""
        return [post(s, lat, 0, .42, .7, col, top=.26, seg=8), post(s, lat, .7, .11, hgt - .7, col), post(s, lat, 1.5, .2, .18, col, seg=8),
                post(s, lat, hgt - .5, .12, .5, col, top=.3, seg=8), post(s, lat, hgt, .3, .1, '#C99A3A', '#FFC14A', 1.0, seg=8),
                orb(s, lat, hgt + .5, .4, '#FFF3D6', '#FFDDA0', 1.9, 10, 7)]

    out = []

    def add(id, name, s, parts, **k):
        """Registers world-frame parts as a landmark anchored (and labelled
        on the map) at the track position `s`."""
        ax, _, az = (round(v, 2) for v in at(s, 0))
        for p in parts:
            for q in (p[key] for key in ('pos', 'from', 'to') if key in p):
                q[0], q[2] = round(q[0] - ax, 2), round(q[2] - az, 2)
        out.append(dict(id=id, name=name, at=(ORIGIN[0] - az / proj.mlat, ORIGIN[1] + ax / proj.mlon), yaw=0, parts=parts,
                        keep_buildings=True, **k))

    # ---- Bridge Street: Union Flags, kiosks and a zebra crossing
    P = []
    for i, s in enumerate(range(22, 104, 16)):
        for side in (-1, 1):
            P += [post(s, 8.7 * side, 0, .13, 8.6, '#C8D4E8', WHITE, .5), orb(s, 8.7 * side, 8.8, .28, AMBER, '#FFC14A', 2.0),
                  ln(s, 8.7 * side, 8.2, s, 7.0 * side, 8.2, .1, '#C8D4E8', WHITE, .5)] + flag(s, 7.75 * side, 4.4, 1.7, 3.5)
    for s in (30, 32.2, 34.4, 62, 64.2):
        P += kiosk(s, -8.6)
    P += pillar_box(66.4, -8.6) + zebra(58)

    # ---- Westminster Bridge: seven iron arches, parapet lights, triple lamps
    # (also here: one long set, so the obstacle generator keeps the span busy)
    a, b = S(51.50092, -0.12345), S(51.50081, -0.12030)
    n, G, Gg = 7, '#2E8F6B', '#2FE0A0'
    L = (b - a) / n
    for i in range(n):
        m = a + L * (i + .5)
        for side in (-1, 1):
            q = at(m, 6.95 * side)
            P.append(mk('arch', G, Gg, .42, pos=[round(q[0], 2), 0, round(q[2], 2)], size=[round(L, 2), 5.5, .7],
                        opening=[round(L - 4.4, 2), 4.4], yaw=round(yaw(m) + 90, 2), seg=10))
            r = [(-1 + 2 * j / 8) for j in range(9)]
            P += [beam(at(m + r[j] * (L / 2 - 2.2), 7.4 * side, -6 + 4.4 * math.sqrt(max(0, 1 - r[j] ** 2))),
                       at(m + r[j + 1] * (L / 2 - 2.2), 7.4 * side, -6 + 4.4 * math.sqrt(max(0, 1 - r[j + 1] ** 2))), .3, Gg, Gg, 1.9) for j in range(8)]
    for i in range(n + 1):
        s = a + L * i
        q = at(s, 0)
        P.append(box(round(q[0], 2), 2.5, round(q[2], 2), 19.5, 5.0, 3.4, '#6A6F78', FOG, .16, yaw=yaw(s)))
        for side in (-1, 1):
            P += [post(s, 7.7 * side, -1, .55, 2.6, '#6A6F78', FOG, .25, seg=8), post(s, 7.7 * side, 1.6, .16, 3.0, G, Gg, .5),
                  orb(s, 7.7 * side, 5.5, .46, '#FFF3D6', '#FFDDA0', 1.9, 10, 6)]
            for ds in (-1, 1):
                P += [ln(s, 7.7 * side, 3.7, s + ds, 7.7 * side, 4.2, .12, G, Gg, .5), orb(s + ds, 7.7 * side, 4.7, .36, '#FFF3D6', '#FFDDA0', 1.9, 10, 6)]
    for i in range(int((b - a) / 10)):
        s = a + 5 + 10 * i
        for side in (-1, 1):
            P += [xbox(s, 6.9 * side, -.6, .3, .35, 10, Gg, Gg, 1.8)]
    add('westminster_bridge', 'Westminster Bridge', (a + b) / 2, P)

    # ---- The Queen's Walk: globe lamps and festoon lights along the river wall
    P = []
    for s0, s1 in ((S(51.50150, -0.11980), S(51.50400, -0.11890)), (S(51.50617, -0.0829), S(51.50515, -0.0788))):
        k = [s0 + 26 * i for i in range(int((s1 - s0) / 26) + 1)]
        for s in k:
            P += globe_lamp(s, -8.4)
        for p, q in zip(k, k[1:]):
            P += festoon(p, -8.4, 4.7, q, -8.4, 4.7, 6, .8, (WHITE, WARM), .18)
    for s in (S(51.5022, -0.1196), S(51.5025, -0.1196)):
        P += kiosk(s, 8.7) + kiosk(s + 2.2, 8.7)
    add('embankment_lamps', 'Embankment lamps', s0, P, label=False)

    # ---- County Hall: Portland-stone river front with its curved colonnade
    P = []
    s0, s1 = S(51.50122, -0.1198), S(51.50305, -0.11945)
    n = 16
    st = (s1 - s0) / n
    for i in range(n):
        m = s0 + st * (i + .5)
        mid = 6 <= i <= 9                               # colonnade recess
        x = 10.3 + (7 if mid else 0)
        P += [xbox(m, x + 13, 0, 26, 25, st + .1, '#A79C86', '#FFE3B0', .2), xbox(m, x + 13, 25, 27, .9, st + .1, '#A79C86', '#FFE3B0', 1.1),
              xbox(m, x + 13, 25.9, 24, 10, st + .1, '#5E3330', BRICK_GLOW, .2, top=.7 if i in (0, n - 1) else 1.0),
              xbox(m, x - .1, 5.6, .5, .5, st + .1, '#A79C86', '#FFE3B0', 1.1)]
        for ds in (-st / 4, st / 4):
            P.append(xbox(m + ds, x - .05, .8, .3, 4.0, 3.2, '#5A3F18', '#FFC97A', 1.5))
            for y, h in ((7.2, 3.6), (12.4, 3.6), (17.4, 3.0), (21.6, 2.2)):
                P.append(xbox(m + ds, x - .05, y, .3, h, 2.3, '#5A3F18', '#FFC97A', 1.1))
            P.append(xbox(m + ds, x + .9, 27, .5, 2.4, 1.8, '#5A3F18', '#FFC97A', 1.1))
        if mid:
            for ds in (-st / 3, 0, st / 3):
                u = (m + ds - s0 - 8 * st) / (2 * st)
                P.append(post(m + ds, 11.2 + 4.6 * (1 - u * u), 6, .75, 17, '#D8CFBC', '#FFE3B0', .8, seg=8))
            P.append(xbox(m, 14, 0, 7.4, 6, st + .1, '#A79C86', '#FFE3B0', .35))
    for s, d in ((s0, -.25), (s1, .25)):                # end elevations
        for j in range(6):
            x = 13 + 4.1 * j
            P.append(xbox(s + d, x, .8, 2.6, 4.0, .4, '#5A3F18', '#FFC97A', 1.4))
            for y, h in ((7.2, 3.6), (12.4, 3.6), (17.4, 3.0), (21.6, 2.2)):
                P.append(xbox(s + d, x, y, 1.9, h, .4, '#5A3F18', '#FFC97A', 1.1))
            P.append(xbox(s + d * 1.6, x + 2.05, 6, .7, 19, .5, '#A79C86', '#FFE3B0', .55))
        P.append(xbox(s + d, 23.3, 5.6, 26, .5, .7, '#A79C86', '#FFE3B0', 1.1))
    m = s0 + 8 * st
    P += [xbox(m, 30, 35.9, 9, 5, 9, '#A79C86', '#FFE3B0', .8), xbox(m, 30, 40.9, 7, 3, 7, '#FFE9B8', WARM, 1.5), xbox(m, 30, 43.9, 7.6, 10, 7.6, '#2C4460', '#4F9BE0', .55, top=.05)]
    add('county_hall', 'County Hall', (s0 + s1) / 2, P)

    # ---- colour-light signal gantries over the two railway viaducts
    P = []
    for a0, b0 in ((S(51.50443, -0.1145) - 40, S(51.50426, -0.1055)), (S(51.50444, -0.0935), S(51.50512, -0.0917)), (S(51.50571, -0.0890), S(51.50571, -0.0868))):
        k = max(1, round((b0 - a0) / 95))
        for i in range(k + 1):
            s = a0 + (b0 - a0) * i / k
            for x in (-7.7, 7.7):
                P += [xbox(s, x, 0, .4, 9.6, .4, '#4A5A72', FOG, .35), xbox(s, x, 0, .9, .8, .9, '#D9B400', AMBER, .8)]
            P += [ln(s, -7.7, y, s, 7.7, y, .26, '#4A5A72', FOG, .55) for y in (8.0, 9.4)]
            P += [ln(s, -7.7 + 2.2 * j, 8.0 if j % 2 else 9.4, s, -5.5 + 2.2 * j, 9.4 if j % 2 else 8.0, .14, '#4A5A72', FOG, .55) for j in range(7)]
            for x in (-3.6, 0, 3.6):
                on = (int(x > 1) + 2 * int(x < -1) + i) % 3
                P.append(xbox(s - .4, x, 7.3, .8, 2.7, .3, '#0C0F16'))
                col = ('#19FF7A', '#FFB020', '#FF1530')[on]
                P.append(orb(s - .62, x, 7.75 + .85 * on, .32, col, col, 3.0, 8, 4))
    add('signals', 'Railway signals', S(*WATERLOO_EAST[4]), P, label=False)

    # ---- the slow lines: a second brick viaduct alongside, a commuter train held at its signal
    P = []
    s0, n = S(51.50389, -0.1105), 25
    for i in range(n):
        m = s0 + 12 * (i + .5)
        q = at(m, 11.4)
        y = q[1]
        P += [mk('arch', BRICK, BRICK_GLOW, .16, pos=[round(q[0], 2), 0, round(q[2], 2)], size=[12.05, round(y - .9, 2), 7.4], opening=[8.4, round(y - 2.2, 2)], yaw=round(yaw(m) + 90, 2)),
              xbox(m, 11.4, -.9, 7.8, .9, 12.05, '#2A3140'), xbox(m, 15.2, 0, .4, 1.0, 12.05, BRICK, BRICK_GLOW, .2)]
        P += [xbox(m, 11.4 + d, 0, .12, .16, 12.05, '#8C97A8', FOG, .3) for d in (-.75, .75)]
    for i in range(12):
        m = s0 + 20 + 20.6 * i
        P += [xbox(m, 11.4, .5, 2.8, 1.0, 20, '#2A57C4', ROYAL, .5), xbox(m, 11.4, 1.5, 2.8, 2.4, 20, '#D9E2F0', FOG, .3), xbox(m, 11.4, 3.9, 2.5, .3, 20, '#6E7B92', FOG, .2)]
        for j in range(7):
            P.append(xbox(m - 8.1 + 2.7 * j, 11.4, 2.05, 2.88, 1.0, 1.7, '#FFE6AE', WARM, 1.5))
        for d in (-4.6, 4.6):
            P.append(xbox(m + d, 11.4, .9, 2.9, 2.6, .9, '#FFC21F', '#FFC21F', .55))
    P += [xbox(s0 + 9.8, 11.4, .5, 2.7, 3.3, .5, '#FFC21F', '#FFC21F', .8), xbox(s0 + 9.5, 11.4, 2.2, 2.2, 1.0, .3, '#1A2433', FOG, .4)]
    P += [orb(s0 + 9.5, 11.4 + d, 1.2, .2, RED, '#FF1530', 2.6, 8, 5) for d in (-.95, .95)]
    add('slow_lines', 'Slow lines', s0 + 150, P, label=False)

    # ---- Union Street: bunting, zebra crossings, kiosks, post boxes
    P = []
    s0, s1 = S(51.50364, -0.1028), S(51.50383, -0.0972)
    for i in range(int((s1 - s0) / 24) + 1):
        P += bunting(s0 + 24 * i)
    for u, side in ((.21, 1), (.36, -1), (.62, 1), (.86, -1)):
        s = s0 + (s1 - s0) * u
        P += kiosk(s, 8.5 * side) + kiosk(s + 2.2, 8.5 * side) + pillar_box(s + 4.4, 8.5 * side)
    P += zebra(s0 + (s1 - s0) * .46) + zebra(s0 + (s1 - s0) * .78)
    add('bunting', 'Union Street bunting', (s0 + s1) / 2, P, label=False)

    # ---- Borough Market: green iron arcade spanning the viaduct, full of bulbs
    P = []
    s0 = S(51.50520, -0.0913)
    ribs = [s0 + 9 * i for i in range(13)]
    iron, ig = '#1F7A5A', '#29D69A'
    prof = [(8.0, 0), (8.0, 6.6)] + [(8.0 * math.cos(math.pi * i / 8), 6.6 + 4.6 * math.sin(math.pi * i / 8)) for i in range(1, 8)] + [(-8.0, 6.6), (-8.0, 0)]
    for i, s in enumerate(ribs):
        P += [ln(s, p[0], p[1], s, q[0], q[1], .42, iron, ig, .75) for p, q in zip(prof, prof[1:])]
        for x in (-8, 8):
            P += [post(s, x, -8, .5, 8, iron, ig, .3, seg=8), post(s, x, 0, .42, .7, '#C99A3A', '#FFC14A', .8, seg=8)]
        P += [orb(s, 0, 10.4, .55, '#FFF3D6', '#FFEBC0', 2.6, 8, 6), ln(s, 0, 11.2, s, 0, 10.6, .08, iron)]
    for s, t in zip(ribs, ribs[1:]):
        for p in prof[1:-1]:
            P.append(ln(s, p[0], p[1], t, p[0], p[1], .2, iron, ig, .9))
        for x in (-6.6, 6.6):
            P += festoon(s, x, 8.3, t, x, 8.3, 5, .5, (WARM, AMBER, WHITE), .2)
        P.append(ln(s, -7.8, 8.6, t, 7.8, 8.6, .07, '#2A3448'))
    add('borough_market', 'Borough Market', s0 + 54, P)

    # ---- Hay's Galleria: brick wharf blocks and the barrel-vaulted glass roof
    P = []
    g0, g1 = S(51.50535, -0.08392), S(51.50605, -0.08345)
    n = max(6, round((g1 - g0) / 6))
    ss = [g0 + (g1 - g0) * i / n for i in range(n + 1)]
    ap = [(9.6 * math.cos(math.pi * i / 10), 13.5 + 7.4 * math.sin(math.pi * i / 10)) for i in range(11)]
    for i, s in enumerate(ss):
        P += [ln(s, p[0], p[1], s, q[0], q[1], .4, '#D8E4F4', FOG, 1.5) for p, q in zip(ap, ap[1:])]
        for x in (-9.3, 9.3):
            P.append(post(s, x, 0, .38, 13.6, '#8E1F2B', RED, .55, seg=8))
    for s, t in zip(ss, ss[1:]):
        m = (s + t) / 2
        for j, p in enumerate(ap):
            P.append(ln(s, p[0], p[1], t, p[0], p[1], .22 if j % 5 else .4, '#D8E4F4', RED if j == 5 else FOG, 2.2 if j == 5 else .9))
        for side in (-1, 1):
            P += [xbox(m, 14.4 * side, 0, 8.6, 21, t - s + .05, '#9C7F5A', '#E0A860', .16), xbox(m, 14.4 * side, 21, 9.4, .7, t - s + .05, '#C8B48C', GOLD, .8)]
            for y in (.6, 6.0, 10.6, 15.2):
                hh = 4.2 if y < 1 else 3.0
                P += [xbox(m, 10.02 * side, y, .25, hh, (t - s) * .56, '#5A3F18', '#FFB65C', 1.0),
                      xbox(m, 9.95 * side, y + hh * .62, .3, .16, (t - s) * .56, '#4A3420'), xbox(m, 10.0 * side, y - .3, .5, .3, (t - s) * .62, '#C8B48C', GOLD, .5)]
            for k in (-.1, .1):
                P.append(xbox(m + (t - s) * k, 9.95 * side, .6, .3, 17.6, .14, '#4A3420'))
            P.append(xbox(m, 10.0 * side, 5.2, .5, .3, t - s, RED, RED, 1.8))
    add('hays_galleria', "Hay's Galleria", (g0 + g1) / 2, P)
    return out


# ==================================================================== vehicles
def wheels(xs, zs, r, w=.17, hub=True):
    P = []
    for x in xs:
        for z in zs:
            P.append(ball(x, r, z, (w, r, r), '#0B0D12', seg=10, rings=4))
            if hub:
                P.append(ball(x * 1.06, r, z, (w * .75, r * .45, r * .45), '#8C97A8', '#B8C6DA', .25, 6, 3))
    return P


def double_decker():
    """Half-cab bus with an open rear platform, seen mostly from behind."""
    R, E = BUS_RED, RED
    P = [slab(0, .42, .55, 2.44, 1.85, 8.2, R, E, .34), slab(0, 2.27, 0, 2.46, .16, 9.7, '#F3E7C8', '#FFF0C8', .8),
         slab(0, 2.43, 0, 2.46, 1.5, 9.8, R, E, .34), slab(0, 3.93, 0, 2.3, .27, 9.6, '#A60F22', E, .2, top=.95),
         slab(0, .3, .2, 2.3, .2, 9.4, '#10131A')]
    for x in (-1.24, 1.24):                             # window bands both sides
        P += [rep(slab(x, 1.32, -2.7, .06, .78, .98, '#FFE6AE', WARM, 1.7), 6, [0, 0, 1.14]),
              rep(slab(x, 2.78, -4.3, .06, .8, 1.02, '#FFE6AE', WARM, 1.7), 8, [0, 0, 1.2]), slab(x, .95, .55, .05, .1, 8.0, AMBER, AMBER, 1.6)]
    P += [slab(-.62, 1.3, 4.68, 1.0, .85, .08, '#9FD0FF', FOG, .9), slab(.62, .5, 4.95, 1.05, 1.15, .7, R, E, .4),        # cab, bonnet
          slab(.62, .55, 5.0 - .02 + .3, .72, .95, .1, '#C8D4E8', WHITE, .5), slab(0, 2.78, 4.92, 2.1, .8, .06, '#FFE6AE', WARM, 1.5),
          slab(0, 2.3, 4.93, 1.5, .36, .08, '#1A1510', AMBER, 1.8), slab(-.62, .5, 4.6, 1.1, .8, .25, R, E, .4)]
    for x in (-.95, .95):
        P += [ball(x, .85, 5.1 if x > 0 else 4.78, (.17, .17, .1), WHITE, '#FFF4D0', 3.0), slab(x * 1.18, .8, -4.92, .16, .34, .08, RED, '#FF1530', 3.0)]
    # rear: open platform, staircase glow, grab pole, upper emergency window
    P += [slab(-.5, .42, -4.3, 1.45, 1.85, 1.2, R, E, .34), slab(.72, .42, -4.25, 1.0, .12, 1.3, '#39455C', WARM, .4),
          slab(.72, .55, -3.62, 1.0, 1.7, .08, '#FFDFA0', WARM, 1.6), cyl(1.16, .5, -4.82, .035, 1.8, WHITE, WHITE, 1.8, seg=6),
          slab(0, 2.8, -4.94, 1.7, .78, .06, '#FFE6AE', WARM, 1.6), slab(-.55, 1.35, -4.94, .8, .62, .06, '#FFE6AE', WARM, 1.3),
          slab(-.55, .62, -4.94, .8, .22, .06, '#FFD21F', '#FFD21F', 1.4), slab(0, 2.36, -4.95, 1.3, .32, .06, '#1A1510', AMBER, 1.8)]
    return dict(type='DoubleDecker', size=[2.5, 4.2, 10], weight=4, parts=P + wheels((-1.08, 1.08), (3.2, -2.6), .5, .2))


def black_cab():
    B, E = '#0D1118', '#3C5F92'
    P = [slab(0, .32, 0, 1.78, .62, 4.5, B, E, .22), slab(0, .94, .35, 1.7, .16, 3.6, B, E, .3), slab(0, .9, -.45, 1.62, .92, 2.7, B, E, .22, top=.86),
         slab(0, 1.1, -.45, 1.66, .5, 2.3, '#FFDFA0', WARM, .75, top=.93), slab(0, 1.06, .72, 1.4, .55, .3, '#7FB2E5', FOG, .7, top=.95),
         slab(0, 1.0, -1.72, 1.3, .55, .16, '#FFDFA0', WARM, .9), slab(0, 1.8, .35, .62, .2, .3, '#FFB020', '#FFA21A', 3.0),
         slab(0, .45, 2.24, .62, .5, .08, '#C8D4E8', WHITE, .6), slab(0, .34, 2.3, 1.7, .14, .1, '#A8B4C6', WHITE, .4),
         slab(0, .34, -2.3, 1.7, .14, .1, '#A8B4C6', WHITE, .4), slab(0, .6, -2.27, .62, .17, .05, '#FFD21F', '#FFD21F', 1.5)]
    for x in (-1, 1):
        P += [ball(.66 * x, .78, 2.22, (.15, .15, .09), WHITE, '#FFF4D0', 3.0), slab(.76 * x, .56, -2.27, .16, .3, .06, RED, '#FF1530', 3.0),
              slab(.9 * x, .62, 0, .03, .05, 4.1, FOG, FOG, 1.7), ball(.72 * x, .62, 1.55, (.24, .34, .62), B, E, .3), ball(.72 * x, .6, -1.5, (.24, .36, .62), B, E, .3)]
    return dict(type='BlackCab', size=[1.85, 2.0, 4.6], weight=5, parts=P + wheels((-.76, .76), (1.5, -1.45), .34))


def tiny_classic():
    """Little sixties hatch with the Union Flag on its roof."""
    R, E = BUS_RED, RED
    P = [slab(0, .26, 0, 1.44, .5, 3.1, R, E, .5), slab(0, .76, -.25, 1.36, .5, 1.9, '#9FD0FF', FOG, .55, top=.84), slab(0, 1.24, -.25, 1.2, .1, 1.66, '#12308F', ROYAL, 1.0),
         slab(0, 1.345, -.25, 1.18, .02, .44, WHITE, WHITE, 1.1), slab(0, 1.345, -.25, .36, .02, 1.62, WHITE, WHITE, 1.1),
         slab(0, 1.365, -.25, 1.18, .02, .24, RED, RED, 1.6), slab(0, 1.365, -.25, .2, .02, 1.62, RED, RED, 1.6),
         slab(0, .4, 1.56, .8, .22, .06, '#C8D4E8', WHITE, .7), slab(0, .46, -1.56, .46, .14, .05, '#FFD21F', '#FFD21F', 1.5),
         slab(0, .2, 1.58, 1.42, .1, .1, '#C8D4E8', WHITE, .5), slab(0, .2, -1.58, 1.42, .1, .1, '#C8D4E8', WHITE, .5)]
    for x in (-1, 1):
        P += [beam((.55 * x, 1.35, .5), (-.55 * x, 1.35, -1.0), .07, WHITE, WHITE, 1.1), ball(.55 * x, .58, 1.52, (.15, .15, .08), WHITE, '#FFF4D0', 3.0),
              slab(.62 * x, .42, -1.57, .13, .24, .05, RED, '#FF1530', 3.0), slab(.24 * x, .765, .95, .13, .02, 1.1, WHITE, WHITE, 1.0)]
    return dict(type='TinyClassic', size=[1.5, 1.4, 3.2], weight=3, parts=P + wheels((-.64, .64), (.98, -.98), .27, .13))


def milk_float():
    """Electric dairy float: flat canopy, crates of glowing pintas."""
    P = [slab(0, .35, 0, 1.75, .3, 4.0, '#1C3F7A', FOG, .4), slab(0, .65, 1.45, 1.7, 1.15, 1.0, '#F2F6FF', WHITE, .35),
         slab(0, 1.2, 1.97, 1.45, .55, .06, '#9FD0FF', FOG, .9), slab(0, 2.0, 0, 1.85, .14, 4.1, '#F2F6FF', FOG, .7), slab(0, 1.92, 0, 1.88, .06, 4.12, FOG, FOG, 2.0),
         slab(0, .5, -2.02, .6, .16, .05, '#FFD21F', '#FFD21F', 1.5)]
    for x in (-.82, .82):
        P += [slab(x, .65, -1.9, .06, 1.35, .06, WHITE, WHITE, .6), slab(x, .65, -.4, .06, 1.35, .06, WHITE, WHITE, .6),
              slab(x * .9, .55, -2.02, .14, .2, .05, RED, '#FF1530', 3.0), ball(x * .75, .72, 1.98, (.13, .13, .07), WHITE, '#FFF4D0', 3.0)]
    for i in range(3):
        for z in (-1.55, -.85, -.15):
            P += [slab(-.55 + .55 * i, .65, z, .48, .3, .6, (BUS_RED, '#1C3F7A', '#2E8F6B')[i], (RED, ROYAL, '#2FE0A0')[i], .5),
                  slab(-.55 + .55 * i, .95, z, .4, .26, .5, WHITE, WHITE, 1.5)]
    return dict(type='MilkFloat', size=[1.9, 2.15, 4.2], weight=1, parts=P + wheels((-.74, .74), (1.35, -1.3), .3, .13))


def police_car():
    W = '#E8EEF8'
    P = [slab(0, .3, 0, 1.8, .6, 4.5, W, WHITE, .3), slab(0, .9, -.3, 1.6, .56, 2.4, '#7FB2E5', FOG, .5, top=.84), slab(0, 1.44, -.3, 1.36, .06, 1.9, W, WHITE, .3),
         slab(0, .5, -2.27, .6, .16, .05, '#FFD21F', '#FFD21F', 1.5), slab(0, .74, -2.27, 1.5, .1, .05, RED, '#FF1530', 1.6)]
    for x in (-1, 1):
        P += [slab(.42 * x, 1.5, -.2, .5, .16, .28, '#2E6BFF', '#1F5BFF', 3.0), ball(.62 * x, .66, 2.24, (.17, .12, .08), WHITE, '#FFF4D0', 3.0),
              slab(.76 * x, .58, -2.27, .18, .24, .06, RED, '#FF1530', 3.0)]
        for i in range(7):
            for j in range(2):
                y = (i + j) % 2
                P.append(slab(.91 * x, .42 + .22 * j, -1.86 + .62 * i, .03, .22, .62, '#F2E21F' if y else '#1A4BC8', '#F2E21F' if y else ROYAL, .9))
    return dict(type='PoliceCar', size=[1.85, 1.7, 4.6], weight=1, parts=P + wheels((-.78, .78), (1.45, -1.4), .33))


def tube_train():
    """1930s-style red tube car with a flat walkable roof at 3.1 m."""
    H, L = 3.1, 14.0
    R, E = '#B3122B', RED
    P = [slab(0, .35, 0, 2.2, .45, L - .8, '#12161E'), slab(0, .75, 0, 2.7, .95, L, R, E, .34), slab(0, 1.7, 0, 2.7, .8, L - .1, '#F3E7C8', '#FFF0C8', .35),
         slab(0, 2.5, 0, 2.7, .22, L, R, E, .4), slab(0, 2.72, 0, 2.5, .2, L - .1, '#566278', FOG, .25), slab(0, 2.92, 0, 2.2, H - 2.92, L - .1, '#6E7B92', FOG, .3)]
    for x in (-1.36, 1.36):
        P += [slab(x, 1.74, z, .05, .7, w, '#FFE6AE', WARM, 1.9) for z, w in ((-5.6, 1.5), (-1.9, 1.3), (0, 1.3), (1.9, 1.3), (5.6, 1.5))]
        for z in (-3.8, 3.8):                           # double doors
            P += [slab(x, .8, z, .06, 1.75, 1.6, '#D8223C', RED, .75), slab(x, 1.65, z - .38, .08, .78, .55, '#FFE6AE', WARM, 1.9),
                  slab(x, 1.65, z + .38, .08, .78, .55, '#FFE6AE', WARM, 1.9), slab(x, .8, z, .08, 1.75, .06, '#3A0A12')]
        P += [slab(x, .74, 0, .05, .08, L, AMBER, AMBER, 1.8), slab(x * .92, 2.93, 0, .08, .1, L, FOG, FOG, 2.0)]
    for d in (-1, 1):                                   # cab ends
        z = d * L / 2
        P += [slab(-.82, 1.55, z, .75, .85, .1, '#7FB2E5', FOG, .8), slab(.82, 1.55, z, .75, .85, .1, '#7FB2E5', FOG, .8), slab(0, .78, z, .72, 1.75, .1, '#D8223C', RED, .7),
              slab(0, 1.6, z, .5, .75, .14, '#FFE6AE', WARM, 1.6), slab(0, 2.5, z, 1.2, .24, .12, '#1A1510', AMBER, 2.2), slab(0, .42, z, 2.0, .3, .16, '#2A3448')]
        for x in (-1.0, 1.0):
            P += [ball(x, 1.12, z, (.17, .17, .1), WHITE if d > 0 else RED, '#FFF4D0' if d > 0 else '#FF1530', 3.0),
                  ball(x * .62, 1.12, z, (.13, .13, .1), WHITE if d > 0 else RED, '#FFF4D0' if d > 0 else '#FF1530', 2.4)]
    return dict(type='TubeTrain', length=L, height=H, parts=P + wheels((-.85, .85), (-5.2, -3.6, 3.6, 5.2), .38, .12, False))


# ======================================================================= route
ORIGIN = (51.50101, -0.12655)
SOUTH_TOWER = (51.50518, -0.07559)
# mean of the four South Eastern Main Line tracks, read off the OSM extract
WATERLOO_EAST = [(51.50443, -0.1145), (51.50414, -0.1135), (51.50394, -0.1125), (51.50388, -0.1115), (51.50389, -0.1105),
                 (51.50402, -0.1095), (51.50418, -0.1085), (51.50431, -0.1075), (51.50432, -0.1065), (51.50426, -0.1055)]
BOROUGH = [(51.50444, -0.0935), (51.50480, -0.0925), (51.50512, -0.0915), (51.50545, -0.0905), (51.50563, -0.0895),
           (51.50577, -0.0885), (51.50577, -0.0875), (51.50556, -0.0865)]

LEGS = [
    dict(name='Bridge Street', mode='line', shield='A302', via=[ORIGIN, (51.50098, -0.12530), (51.50096, -0.12470)]),
    dict(name='Westminster Bridge', mode='line', mix=['gauntlet', 'traffic'], height=6, deck='bridge', ramp=80, shield='A302',
         via=[(51.50096, -0.12470), (51.50092, -0.12370), (51.50080, -0.11985)]),
    dict(name="The Queen's Walk", mode='path', mix=['slide', 'gauntlet'], prefer=["The Queen's Walk"], ramp=88,
         via=[(51.50112, -0.11983), (51.50314, -0.11942), (51.50410, -0.11895)]),
    # invented: 200 m ramp over Jubilee Gardens; then the real Victorian viaduct
    dict(name='Waterloo Viaduct', mode='line', mix=['yard', 'gauntlet', 'trains', 'rail', 'slide'], height=8, deck='brick_arch',
         via=[(51.50425, -0.11880), (51.50466, -0.11785), (51.50486, -0.11665), (51.50474, -0.1155)] + WATERLOO_EAST),
    dict(name='Union Street', mode='road', mix=['traffic', 'yard', 'combo'], prefer=['Union Street'],
         via=[(51.50364, -0.10278), (51.50372, -0.0996), (51.50386, -0.0965)]),
    dict(name='Borough Viaduct', mode='line', mix=['yard', 'slide', 'rail', 'gauntlet'], height=8, deck='brick_arch', via=[(51.50420, -0.0946)] + BOROUGH),
    # Tooley Street, left through Hay's Galleria, right onto the riverside walk
    dict(name="Hay's Wharf", mode='line', mix=['slide', 'yard', 'gauntlet'], shield='A200',
         via=[(51.50565, -0.08575), (51.50535, -0.08488), (51.50515, -0.08436), (51.5053, -0.0840), (51.50615, -0.08335),
              (51.50618, -0.08290), (51.50592, -0.08136), (51.50556, -0.07971), (51.50524, -0.0787)]),
    # invented: 150 m ramp over Potters Fields Park onto the southern approach
    dict(name='Tower Bridge', mode='line', mix=['traffic', 'gauntlet'], height=10, deck='bridge', ramp=130, shield='A100',
         via=[(51.50505, -0.0781), (51.50432, -0.0771), (51.50389, -0.07687), (51.50392, -0.07643), (51.50421, -0.07624),
              (51.50513, -0.07562), (51.50538, -0.07546)]),
]

LANDMARKS = [
    # the first five appear on the city card
    dict(id='elizabeth_tower', name='Big Ben', at=(51.50070, -0.12457), yaw=-6, scale=1.12, parts=elizabeth_tower()),
    dict(id='london_eye', name='London Eye', at=(51.50334, -0.11968), yaw=201, scale=.85, parts=london_eye()),
    dict(id='shard', name='The Shard', at=(51.50445, -0.08640), yaw=37, parts=shard()),
    dict(id='hms_belfast', name='HMS Belfast', at=(51.50657, -0.08131), yaw=253, parts=hms_belfast()),
    dict(id='tower_bridge', name='Tower Bridge', along=SOUTH_TOWER, on_deck=True, parts=tower_bridge()),
    dict(id='parliament', name='Palace of Westminster', at=(51.49940, -0.12461), yaw=-7, parts=palace()),
    dict(id='south_bank_lion', name='South Bank Lion', at=(51.50108, -0.11945), yaw=-95, parts=south_bank_lion()),
    dict(id='cinema_drum', name='Cinema Drum', at=(51.50482, -0.11363), yaw=0, parts=cinema_drum()),
    dict(id='waterloo', name='Waterloo Station', at=(51.50279, -0.11314), yaw=137, parts=waterloo_station(), label=False),
    dict(id='rail_overpass', name='Thameslink Overpass', along=(51.50364, -0.10215), yaw=20, parts=rail_overpass(), label=False),
    dict(id='bankside', name='Bankside Chimney', at=(51.50757, -0.09935), yaw=-5, parts=bankside_chimney()),
    dict(id='cathedral', name='Southwark Cathedral', at=(51.50612, -0.08959), yaw=69, parts=cathedral()),
    dict(id='walkie', name='Sky Garden Tower', at=(51.51129, -0.08353), yaw=15, parts=walkie_talkie(), label=False),
    dict(id='gherkin', name='The Gherkin', at=(51.51448, -0.08033), yaw=0, parts=gherkin()),
    dict(id='cheesegrater', name='Leadenhall Wedge', at=(51.51388, -0.08229), yaw=0, parts=cheesegrater(), label=False),
    dict(id='glass_egg', name='Old City Hall', at=(51.50482, -0.07872), yaw=-15, parts=glass_egg()),
    dict(id='tower_of_london', name='Tower of London', at=(51.50808, -0.07606), yaw=0, parts=tower_of_london()),
]


def far_bank(x, z):
    """River fronts the runner sees across the Thames: the City, Whitehall."""
    return (2330 < x < 3760 and -1130 < z < -745) or (x < 330 and -700 < z < -45)


def height_guess(t, area, u, x, z):
    """Heights for untagged buildings: Victorian streets stay low, the two
    river fronts get tall commercial blocks."""
    if far_bank(x, z) and area > 420:
        return 27 + u * 15
    if t.get('building') in ('train_station', 'transportation') or 'Station' in (t.get('name') or ''):
        return 13 + u * 4
    return (20 + u * 14) if area > 1500 else (15 + u * 11 if area > 300 else 10 + u * 7)


CITY = dict(
    roller=balls.ROLLER['london'], swinger=balls.SWINGER['london'],
    id='london', name='London', country='United Kingdom',
    subtitle='Big Ben → London Eye → Tower Bridge',
    blurb='Drop in at Big Ben, sprint under the Eye, ride the brick viaducts past the Shard and storm Tower Bridge.',
    origin=ORIGIN, bbox=(51.4970, -0.1320, 51.5114, -0.0690),
    accent=RED, palette=[RED, FOG, ROYAL, WHITE, AMBER, VIOLET],
    legs=LEGS, landmarks=LANDMARKS,
    finale=dict(name='Tower Bridge', callout='TOWER BRIDGE IGNITED!', hud_title='LONDON IGNITED',
                colors=[RED, WHITE, ROYAL, RED, WHITE, FOG]),
    vehicles=[double_decker(), black_cab(), tiny_classic(), police_car(), milk_float()], carriage=tube_train(),
    signs=['WESTMINSTER', 'FISH & CHIPS', 'SOUTH BANK', 'CUPPA TEA', 'CHEERIO!', 'BOROUGH', 'PIE & MASH', 'WATERLOO', 'BLIMEY!',
           'SOUTHWARK', 'FULL ENGLISH', 'BANKSIDE', 'JELLIED EELS', 'LAMBETH', 'CRUMPETS', 'ALRIGHT, LOVE?'],
    road_signs=[
        dict(at=(51.50097, -0.12500), title='WESTMINSTER', sub=['↑ South Bank', '← Embankment'], shield='A302'),
        dict(at=(51.50260, -0.11955), title='SOUTH BANK', sub=['↑ London Eye', '→ Waterloo']),
        dict(at=(51.50370, -0.10050), title='SOUTHWARK', sub=['↑ Borough', '← Bankside']),
        dict(at=(51.50385, -0.09730), title='BOROUGH', sub=['↑ London Bridge', '→ Elephant']),
        dict(at=(51.50600, -0.08190), title="HAY'S WHARF", sub=['↑ Tower Bridge', '← The City'], shield='A200'),
    ],
    theme=dict(deck='brick_arch', facade=dict(tower='#8FA9CC', mid='#B99B7C', low='#A9705C'), window='#FFD391', tree='#3F6E54',
               sign_spacing=8, ped_rails=True),
    max_buildings=2000, skyline_min=14, seed=5, default_height=height_guess,
    # Thames relations with members, courtyard buildings, City towers north of the bbox
    extra_queries=['''[out:json][timeout:180];
(
  relation(id:28934,70347);
  relation["building"]["type"="multipolygon"](51.4970,-0.1320,51.5114,-0.0690);
  relation["leisure"~"^(park|garden)$"](51.4970,-0.1320,51.5114,-0.0690);
  way["attraction"="big_wheel"](51.4990,-0.1240,51.5080,-0.1150);
  way["name"="London Eye"](51.4990,-0.1240,51.5080,-0.1150);
  way["building"]["height"~"^(7[5-9]|[89][0-9]|[1-3][0-9][0-9])"](51.5116,-0.0960,51.5165,-0.0720);
);
out geom;'''],
)


def prepare():
    """Traces the route once to dress it, and picks the buildings to leave
    out: those the track cuts through (the kit only tests footprint corners,
    not edges) and distant ones that are neither tall nor on a river front."""
    proj = citylib.Proj(*ORIGIN)
    bl = citylib.bl
    bl.LAT0, bl.LON0, bl.MLAT, bl.MLON = proj.lat, proj.lon, proj.mlat, proj.mlon
    osm = citylib.merge(citylib.fetch(HERE, 'osm', citylib.standard_query(CITY['bbox'])),
                        citylib.fetch(HERE, 'osm_extra0', CITY['extra_queries'][0]))
    wps, _ = citylib.build_route(CITY, osm, proj)
    rt = bl.Route(wps)
    CITY['landmarks'] = LANDMARKS + street_dressing(rt, proj)
    for lm in CITY['landmarks']:
        grade(lm['parts'])
    for v in CITY['vehicles'] + [CITY['carriage']]:
        for p in v['parts']:
            if p.get('emissive') == WARM:               # amber panes, not white ones
                p.update(emissive='#FFAE48', glow=round(p['glow'] * .6, 3))
    grid = bl.Grid([[(w['x'], w['z']) for w in wps]], 40)
    # clear buildings under a landmark's own (turned) outline; the kit would
    # clear the whole axis-aligned box, a big hole around Waterloo
    boxes = []
    for lm in LANDMARKS:
        if 'at' in lm:
            q = [v for _, f in citylib.expand(lm['parts']) for v in f]
            k, yw = lm.get('scale', 1.0), math.radians(lm['yaw'])
            boxes.append((proj.ll(*lm['at']), math.cos(yw), math.sin(yw), k * min(v[0] for v in q) - 3, k * max(v[0] for v in q) + 3,
                          k * min(v[2] for v in q) - 3, k * max(v[2] for v in q) + 3))
            lm['keep_buildings'] = True

    def under(x, z):
        for (px, pz), c, sn, x0, x1, z0, z1 in boxes:
            dx, dz = x - px, z - pz
            if x0 < dx * c - dz * sn < x1 and z0 < dx * sn + dz * c < z1:
                return True
        return False
    skip = set()
    for e in osm:
        t = e.get('tags', {})
        if 'building' not in t:
            continue
        for r in citylib.rings_of(e):
            g = [proj.g(p) for p in r]
            cx, cz = sum(p[0] for p in g) / len(g), sum(p[1] for p in g) / len(g)
            if under(cx, cz) or sum(under(*p) for p in g) > len(g) * .4:
                skip.add(e['id'])
                continue
            if min(grid.dist(*p, 160) for p in g) > 125:
                try:
                    tall = float(str(t.get('height', 0)).split()[0]) >= 60 or float(t.get('building:levels', 0)) >= 18
                except ValueError:
                    tall = False
                if not tall and not (far_bank(cx, cz) and abs(citylib.area2(g)) / 2 > 420):
                    skip.add(e['id'])
                continue
            for (x0, z0), (x1, z1) in zip(g, g[1:]):
                n = max(1, int(math.hypot(x1 - x0, z1 - z0) / 3))
                if any(grid.dist(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n, 30) < citylib.CLEAR for i in range(n)):
                    skip.add(e['id'])
                    break
    CITY['skip_buildings'] = sorted(skip)


if __name__ == '__main__':
    prepare()
    citylib.run(CITY, __file__)

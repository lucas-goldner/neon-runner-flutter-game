"""Vehicles, the tram, the rolling lantern and the swinging dim sum."""
import math

from hk_neon import *  # noqa: F401,F403
from hk_neon import _p

F0 = Fr((0, 0, 0), (0, 1))  # u = -x, v up, w forward
TYRE, GLASS, CHROME = '#0D0F16', '#0A0D14', '#AEB6C6'


def wheels(r, x, zs, w=.26):
    o = []
    for s in (-1, 1):
        for z in zs:
            o += [_p('torus', TYRE, pos=[s * x, r, z], r=r * .66, tube=r * .34, axis='x', seg=10, sides=4),
                  _p('sphere', CHROME, WARM, .35, pos=[s * x, r, z], radii=[.1, r * .45, r * .45], seg=8, rings=4)]
    return o


def lamps(x, y, front, back, w=.42, h=.2):
    o = []
    for s in (-1, 1):
        o += [box(F0, s * x, y, front, w, h, .1, WHITE, '#FFF4D6', 2.6), box(F0, s * x, y, back, w, h * 1.1, .1, RED, RED, 2.5)]
    return o


def taxi():
    R = '#D8141E'
    o = [box(F0, 0, .32, 0, 1.84, .56, 4.56, R, RED, .32), box(F0, 0, .84, .1, 1.78, .14, 4.3, R, RED, .4),
         box(F0, 0, .95, -.25, 1.66, .46, 2.55, GLASS, '#7FB4FF', .24, top=.86), box(F0, 0, 1.38, -.25, 1.44, .12, 2.05, '#D9DEE8', '#C8D4F0', .5),
         box(F0, 0, 1.5, -.1, .82, .2, .26, WHITE, '#FFF0B8', 2.4), box(F0, 0, .3, 2.27, 1.8, .16, .12, CHROME), box(F0, 0, .3, -2.27, 1.8, .16, .12, CHROME),
         box(F0, 0, .5, 2.29, .9, .16, .05, INK, WARM, .5), box(F0, 0, .52, -2.29, .5, .14, .05, GOLD, GOLD, 1.4)]
    for s in (-1, 1):
        o += [box(F0, s * .93, .56, 0, .03, .1, 4.3, WHITE, WHITE, .8), box(F0, s * .8, .95, -.1, .06, .42, .08, R), box(F0, s * 1.0, .95, 1.0, .16, .14, .1, R)]
    return o + lamps(.68, .56, 2.29, -2.29) + wheels(.32, .84, (1.42, -1.42))


def minibus(roof, glow, word):
    C = '#EFE3C4'
    o = [box(F0, 0, .38, 0, 2.06, 1.0, 6.9, C, WARM, .34), box(F0, 0, 1.38, -.05, 2.02, .82, 6.72, GLASS, WARM, .85), box(F0, 0, 2.18, 0, 2.08, .18, 6.86, C, WARM, .5),
         box(F0, 0, 2.36, 0, 2.02, .28, 6.6, roof, glow, .85, top=.93), box(F0, 0, 2.6, 2.74, 2.0, .44, .24, INK, glow, .6),
         box(F0, 0, .32, 3.46, 2.0, .2, .1, '#2A2E3A'), box(F0, 0, .32, -3.46, 2.0, .2, .1, '#2A2E3A'), box(F0, 0, .9, 0, 2.1, .12, 6.92, roof, glow, 1.0)]
    for z in (-3.0, -1.7, -.4, .9, 2.2):
        o.append(box(F0, 0, 1.38, z, 2.08, .82, .12, C, WARM, .34))
    o += text(Fr((0, 0, 0), (0, -1)).at(0, 0, 0), word, 0, 2.69, -2.88, .26, GOLD, 2.6, t=.055, gap=.8)
    return o + lamps(.78, .62, 3.47, -3.47) + wheels(.4, .92, (2.2, -2.1))


def decker():
    R, C = '#B4121C', '#F2E4C8'
    o = [box(F0, 0, .4, 0, 2.46, 1.0, 9.9, R, RED, .3), box(F0, 0, 1.4, 0, 2.4, .78, 9.7, GLASS, WARM, .9), box(F0, 0, 2.18, 0, 2.48, .56, 9.9, C, WARM, .55),
         box(F0, 0, 2.74, 0, 2.42, .86, 9.7, GLASS, '#CFE6FF', .85), box(F0, 0, 3.6, 0, 2.48, .3, 9.9, R, RED, .45), box(F0, 0, 3.9, 0, 2.3, .22, 9.4, '#C8CCD8', '#A8B4D8', .4),
         box(F0, 0, 2.24, 4.97, 1.9, .42, .06, INK, ORANGE, 1.7), box(F0, 0, 2.24, -4.97, 1.5, .4, .06, INK, ORANGE, 1.6), box(F0, 0, .8, 0, 2.5, .14, 9.92, GOLD, GOLD, 1.0)]
    for z in range(-4, 5):
        o += [box(F0, 0, 1.4, z * 1.2, 2.48, .78, .12, R, RED, .3), box(F0, 0, 2.74, z * 1.2, 2.48, .86, .12, C, WARM, .4)]
    for s in (-1, 1):
        for k, e in enumerate((MAGENTA, CYAN, GOLD)):  # advert between the decks
            o.append(box(F0, s * 1.25, 2.24, -2.6 + k * 2.6, .04, .42, 2.4, INK, e, 1.5))
    return o + lamps(.95, .66, 4.98, -4.98, .46, .24) + wheels(.5, 1.06, (3.1, -2.7))


def lorry():
    """Seafood lorry with glowing tanks and a load of bamboo."""
    B = '#1F5FA8'
    o = [box(F0, 0, .5, 0, 1.9, .3, 6.2, '#20242E'), box(F0, 0, .7, 2.3, 2.0, 1.0, 1.7, B, BLUE, .4), box(F0, 0, 1.7, 2.2, 1.9, .7, 1.4, GLASS, '#8FC0FF', .3, top=.88), box(F0, 0, 2.38, 2.15, 1.7, .1, 1.2, B, BLUE, .5)]
    for k, e in enumerate((CYAN, JADE, CYAN)):
        z = .75 - k * 1.45
        o += [box(F0, 0, .82, z, 2.0, 1.1, 1.32, '#0C3A4A', e, .95), box(F0, 0, 1.92, z, 2.06, .12, 1.38, CHROME, e, .5)]
        for s in (-1, 1):
            o += [_p('sphere', ORANGE, ORANGE, 1.6, pos=[s * 1.02, 1.35 + .16 * k * s, z + .2], radii=[.06, .16, .3], seg=7, rings=4), _p('sphere', RED, MAGENTA, 1.5, pos=[s * 1.02, 1.1, z - .3], radii=[.06, .13, .24], seg=7, rings=4)]
    for i in range(5):
        o.append(beam(F0, (-.7 + i * .35, 2.2 + .1 * (i % 2), -3.6), (-.7 + i * .35, 2.45 + .1 * (i % 2), 2.6), .16, BAMBOO, '#E0A648', .6))
    return o + lamps(.74, .8, 3.16, -3.12) + wheels(.42, .84, (2.2, -1.9))


def tram():
    """Single-deck city tram: jade below, cream above, lacquer-red trim."""
    G2, C = '#0B6B48', '#F0E4C4'
    L = 14.0
    o = [box(F0, 0, .18, 0, 2.2, .5, L - 1.6, '#141821'), box(F0, 0, .55, 0, 2.7, 1.1, L - .3, G2, JADE, .5), box(F0, 0, 1.62, 0, 2.74, .1, L - .2, GOLD, GOLD, 1.5),
         box(F0, 0, 1.72, 0, 2.62, .86, L - .5, GLASS, '#FFD9A0', .95), box(F0, 0, 2.56, 0, 2.7, .42, L - .3, C, WARM, .6), box(F0, 0, 2.62, 0, 2.76, .1, L - .24, RED, RED, 1.6),
         box(F0, 0, 2.96, 0, 2.64, .24, L - .3, '#4A6A66', JADE, .1), box(F0, 0, 1.0, 0, 2.74, .1, L - .26, JADE, JADE, 1.5)]
    for i in range(8):
        o.append(box(F0, 0, 1.72, -L / 2 + .9 + i * 1.74, 2.7, .86, .2, C, WARM, .45))
    for d, f in ((1, Fr((0, 0, 0), (0, -1))), (-1, F0)):
        z = -L / 2 + .12
        o += [box(f, 0, 1.6, z, 2.1, .94, .08, GLASS, '#9CC8FF', .5), box(f, 0, 2.6, z - .02, 1.7, .34, .1, INK, ORANGE, .5), box(f, 0, .5, z - .05, 2.3, .2, .16, '#20242E'),
              ball(f, 0, 1.18, z - .04, .24, WHITE, '#FFF4D6', 2.8, seg=9, rings=5)]
        o += text(f, 'GAU LUNG', 0, 2.66, z - .1, .22, GOLD, 2.6, t=.045)
        for s in (-1, 1):
            o += [box(f, s * .98, .78, z - .02, .26, .26, .08, RED if d < 0 else WHITE, RED if d < 0 else '#FFF4D6', 2.5)]
    for s in (-1, 1):
        for k in range(4):  # painted panels along the side
            o.append(box(F0, s * 1.36, 1.14, -4.8 + k * 3.2, .05, .38, 2.5, INK, (MAGENTA, CYAN, GOLD, RED)[k], 1.3))
        for z in (-5, -3.4, 3.4, 5):
            o.append(_p('sphere', '#20242E', pos=[s * 1.05, .4, z], radii=[.12, .4, .4], seg=8, rings=4))
    return o


VEHICLES = [
    dict(type='RedTaxi', size=[1.9, 1.7, 4.6], weight=5, parts=taxi()),
    dict(type='GreenMinibus', size=[2.1, 3.0, 7.0], weight=3, parts=minibus('#0B7A48', JADE, 'MONG KOK')),
    dict(type='RedMinibus', size=[2.1, 3.0, 7.0], weight=1, parts=minibus('#C2161F', RED, 'JORDAN')),
    dict(type='DoubleDecker', size=[2.5, 4.2, 10.0], weight=2, parts=decker()),
    dict(type='SeafoodLorry', size=[2.1, 2.7, 6.4], weight=1, parts=lorry()),
]
TRAM = dict(type='KowloonTram', length=14, height=3.2, parts=tram())


def red_lantern():
    """Paper lantern lying on its side: ribs run between two gold caps."""
    R = 1.14
    o = [_p('sphere', '#D01424', RED, 1.05, pos=[0, 0, 0], radii=[1.12, R * .97, R * .97], seg=16, rings=10)]
    for k in range(10):  # wire ribs, cap to cap
        t = math.pi * 2 * k / 10
        pts = [(1.14 * math.cos(a), R * math.sin(a) * math.cos(t), R * math.sin(a) * math.sin(t)) for a in (math.pi * j / 6 for j in range(1, 6))]
        o += [_p('beam', GOLD, GOLD if k % 5 else WHITE, 2.0, **{'from': [round(v, 2) for v in a], 'to': [round(v, 2) for v in b]}, thick=.085) for a, b in zip(pts, pts[1:])]
    for s in (-1, 1):
        o += [_p('torus', GOLD, GOLD, 2.0, pos=[s * 1.02, 0, 0], r=.5, tube=.1, axis='x', seg=14, sides=4), _p('sphere', '#7A1016', ORANGE, 1.5, pos=[s * 1.04, 0, 0], radii=[.1, .45, .45], seg=10, rings=4),
              _p('beam', JADE, JADE, 2.0, **{'from': [s * 1.1, 0, 0], 'to': [s * 1.5, 0, 0]}, thick=.16)]
    return o


def dim_sum():
    """Bamboo steamer basket on three ropes, buns piled high."""
    f = Fr()
    o = [cyl(f, 0, -1.15, 0, 1.34, .84, '#A86E2A', '#C8701E', .3, seg=16), cyl(f, 0, -1.2, 0, 1.4, .14, '#8A5A22', ORANGE, 1.3, seg=16), cyl(f, 0, -.42, 0, 1.42, .16, '#8A5A22', ORANGE, 1.4, seg=16),
         cyl(f, 0, -.82, 0, 1.4, .1, '#8A5A22', MAGENTA, 2.0, seg=16)]
    for i in range(16):
        t = 2 * math.pi * i / 16
        o.append(beam(f, (1.35 * math.cos(t), -1.12, 1.35 * math.sin(t)), (1.35 * math.cos(t), -.4, 1.35 * math.sin(t)), .1, '#7A4E1C', ORANGE, .4))
    for i, (x, y, z) in enumerate(((.62, -.02, .36), (-.62, -.02, .36), (0, -.02, -.72), (0, .56, .02))):
        o += [ball(f, x, y, z, [.62, .5, .62], '#F2E2C8', '#FFCFA0', .32, seg=12, rings=7), ball(f, x, y + .46, z, [.2, .12, .2], RED, RED, 2.0, seg=8, rings=4)]
        for k in range(5):  # pleats
            t = 2 * math.pi * k / 5
            o.append(beam(f, (x + .12 * math.cos(t), y + .5, z + .12 * math.sin(t)), (x + .5 * math.cos(t), y + .28, z + .5 * math.sin(t)), .09, '#A8743C', '#8A3C10', .3))
    for k in range(3):
        t = math.radians(90 + k * 120)
        o.append(beam(f, (1.36 * math.cos(t), -.34, 1.36 * math.sin(t)), (0, 1.4, 0), .09, GOLD, GOLD, 1.8))
    o.append(_p('torus', GOLD, GOLD, 2.0, pos=[0, 1.3, 0], r=.16, tube=.06, axis='z', seg=8, sides=4))
    return o


LANTERN = dict(name='RED LANTERN', radius=1.15, parts=red_lantern())
DIM_SUM = dict(name='DIM SUM', radius=1.4, parts=dim_sum())

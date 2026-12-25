"""Landmarks of the Hong Kong level. Every function returns parts in a frame
`fr`: u to the runner's right, v up, w along the run (see hk_neon.Fr)."""
import math
import random

from hk_neon import *  # noqa: F401,F403
from hk_neon import _p

BRICK, GRANITE, STEEL, CONCRETE = '#8E3A2C', '#D8D2C6', '#3A3F52', '#5A6274'
TILE, LACQ, PLASTER = '#0E7A58', '#C21E2A', '#E9E2D6'


def on(rt, s):
    p, h = rt.at(s)
    return Fr(tuple(float(v) for v in p), (float(h[0]), float(h[1])))


# ---------------------------------------------------------------- the gates
def tiled_roof(fr, v, su, h, sw, e=JADE, top=.7, ribs=9, lift=1.1, neon=GOLD):
    """Hipped roof with upturned corners, glazed ribs and a lit eave."""
    a, b = su / 2, sw / 2
    o = [box(fr, 0, v, 0, su, h, sw, TILE, e, .32, top=top), box(fr, 0, v - .22, 0, su + .3, .24, sw + .3, LACQ, RED, .5),
         box(fr, 0, v + h, 0, su * top + .5, .45, .55, GOLD, GOLD, 1.1)]
    for sz in (-1, 1):
        o.append(tube(fr, (-a, v + .02, sz * (b + .1)), (a, v + .02, sz * (b + .1)), .17, neon, 2.1))
        for s in (-1, 1):
            o += [beam(fr, (s * a * .97, v + .1, sz * b), (s * (a + lift), v + lift * .95, sz * (b + .45)), .34, TILE, e, .8),
                  tube(fr, (s * a, v + .02, sz * (b + .1)), (s * (a + lift), v + lift * .85, sz * (b + .5)), .15, neon, 2.1)]
    for i in range(ribs):
        x = -a * .94 + a * 1.88 * i / (ribs - 1)
        o.append(beam(fr, (x, v + .08, -b - .02), (x * top, v + h + .02, -b * top - .02), .13, e, e, 1.0))
    for s in (-1, 1):  # ridge fish
        x = s * su * top / 2
        o += [beam(fr, (x, v + h + .3, 0), (x + s * .15, v + h + 1.2, 0), .4, GOLD, GOLD, 1.4),
              beam(fr, (x + s * .15, v + h + 1.2, 0), (x + s * .75, v + h + 1.65, 0), .24, GOLD, GOLD, 1.6)]
    return o


def paifang(fr, chars='廟街', word='TEMPLE STREET'):
    """The pailau over Temple Street: lacquered columns, painted beams and
    three glazed roofs."""
    o = []
    for s in (-1, 1):
        u = s * 7.35
        for sz in (-1, 1):
            w = sz * .95
            o += [cyl(fr, u, 0, w, .85, .8, GRANITE, WARM, .5, seg=10), cyl(fr, u, .8, w, .48, 11.4, LACQ, RED, .75, seg=9),
                  cyl(fr, u, 6.6, w, .56, .5, GOLD, GOLD, 1.3, seg=9), cyl(fr, u, 1.0, w, .56, .3, GOLD, GOLD, 1.3, seg=9)]
        o += [cyl(fr, s * 9.15, 0, 0, .36, 7.4, LACQ, RED, .75, seg=8), cyl(fr, s * 9.15, 0, 0, .6, .6, GRANITE, WARM, .5, seg=8),
              tube(fr, (s * 6.78, .9, -.95), (s * 6.78, 7.1, -.95), .14, GOLD, 2.2),
              box(fr, s * 8.35, 6.5, 0, 2.2, .6, .7, '#1C4FA8', BLUE, .9), box(fr, s * 8.35, 7.1, 0, 1.9, .9, .4, LACQ, GOLD, .9),
              *lantern(fr, s * 8.3, 5.6, -.6, .55, RED, 1.7)]
        sub = tiled_roof(fr.at(s * 8.45, 0, 0), 8.1, 2.6, .8, 3.2, top=.6, ribs=5, lift=.55)
        o += sub
    # painted lintels
    o += [box(fr, 0, 7.15, 0, 15.6, .95, 1.5, '#1C4FA8', '#2A62FF', .8), box(fr, 0, 8.1, 0, 15.6, .16, 1.7, GOLD, GOLD, 1.6),
          box(fr, 0, 7.05, 0, 15.6, .14, 1.7, GOLD, GOLD, 1.6), box(fr, 0, 10.9, 0, 15.8, .8, 1.5, '#0B6B58', JADE, .7),
          box(fr, 0, 11.7, 0, 15.9, .16, 1.8, GOLD, GOLD, 1.6)]
    for i in range(9):  # cloud frets on the lintel
        x = -6.4 + i * 1.6
        o.append(box(fr, x, 7.42, -.78, .75, .4, .08, GOLD, (GOLD, WHITE, RED)[i % 3], 1.8))
    # plaque and carved side panels
    o += [box(fr, 0, 8.3, 0, 6.6, 2.55, 1.1, '#101A4A', '#1A2A8C', .8)] + frame(fr, 0, 9.58, -.6, 6.6, 2.5, .2, GOLD, 2.2)
    o += text(fr, chars, 0, 8.55, -.7, 2.05, GOLD, 2.5, t=.22, gap=1.6)
    for s in (-1, 1):
        o += [box(fr, s * 5.1, 8.35, 0, 2.7, 2.4, .7, LACQ, RED, .7), *frame(fr, s * 5.1, 9.55, -.4, 2.5, 2.1, .12, GOLD, 1.8),
              *ring(fr, s * 5.1, 9.55, -.42, .72, .12, GOLD, 2.0, 8), *lantern(fr, s * 5.1, 9.9, -1.2, .42, RED, 1.9)]
    for i in range(13):  # brackets under the eaves
        o.append(box(fr, -7.2 + i * 1.2, 11.86, 0, .55, .62, 2.6, ('#1C4FA8', TILE, LACQ)[i % 3], (BLUE, JADE, RED)[i % 3], .8))
    o += tiled_roof(fr, 12.6, 17.2, 1.5, 4.4, ribs=17, lift=1.2)
    # raised middle roof
    for s in (-1, 1):
        o.append(cyl(fr, s * 3.6, 13.9, 0, .34, 2.0, LACQ, RED, .8, seg=8))
    o += [box(fr, 0, 14.4, 0, 7.4, 1.5, .7, '#101A4A', '#1A2A8C', .8)] + text(fr, word, 0, 14.75, -.42, .78, WHITE, 2.2, t=.1, gap=.75)
    o += tiled_roof(fr, 16.1, 9.4, 1.4, 3.8, ribs=9, lift=1.1)
    o += [ball(fr, 0, 18.4, 0, .62, RED, RED, 2.4)] + ring(fr, 0, 18.4, 0, .95, .13, GOLD, 2.4, 8)
    return o


def moon_gate(fr, word='YUNG SHU TAU'):
    """A garden moon gate big enough to run through: the round opening goes
    from kerb to kerb and its lower part sinks into the road."""
    R, c = 7.75, 3.45
    o = [_p('arch', PLASTER, VIOLET, .34, pos=fr.p(0, c, 0), size=[18.8, 9.4, 1.5], opening=[2 * R, R], seg=14, **({'yaw': round(fr.yaw, 1)} if fr.yaw else {}))]
    for s in (-1, 1):
        o += [box(fr, s * 8.58, 0, 0, 1.64, c, 1.5, PLASTER, VIOLET, .34), box(fr, s * 8.4, 0, 0, 2.0, .7, 2.0, GRANITE, CYAN, .5)]
    for w, t, r, e in ((-.85, .3, R + .1, MAGENTA), (-1.0, .16, R + .62, CYAN), (.85, .3, R + .1, JADE)):
        a = math.degrees(math.asin(c / r))
        o += ring(fr, 0, c, w, r, t, e, 2.5, 24, -a, 180 + a)
    # dragon-back coping: three waves of glazed tile
    pts = []
    for i in range(37):
        x = -9.7 + 19.4 * i / 36
        pts.append((x, 12.95 + 1.0 * abs(math.sin(math.pi * (x + 9.7) / 6.467)) + (1.2 if abs(x) < 3.3 else 0) * math.cos(x / 3.3 * math.pi / 2), 0))
    for a, b in zip(pts, pts[1:]):
        o += [beam(fr, a, b, 1.25, TILE, JADE, .4), tube(fr, (a[0], a[1] + .1, -.95), (b[0], b[1] + .1, -.95), .16, JADE, 2.1)]
    for s in (-1, 1):  # tail curls
        o += poly(fr, [(s * 9.7, 13.2, 0), (s * 10.4, 14.0, 0), (s * 10.3, 14.9, 0), (s * 9.7, 15.1, 0)], .34, GOLD, 1.6)
        o += lantern(fr, s * 9.1, 10.2, -1.3, .75, RED, 1.7)
    return o + text(fr, word, 0, 11.75, -.95, .82, GOLD, 2.4, t=.12, gap=.8)


def tile_face(fr, kind, u, v, w, su, sv):
    """Engraving on a mahjong tile, centred on (u, v)."""
    if kind in '中東金福':
        c = {'中': RED, '東': '#2A6BFF', '金': '#0BB56C', '福': RED}[kind]
        return glyph(fr, kind, u - su * .33, v - sv * .33, w, su * .66, sv * .66, su * .1, c, 1.9)
    o = []
    if kind == 'o':  # circles
        for i, (a, b) in enumerate(((-.24, .3), (.24, .3), (0, 0), (-.24, -.3), (.24, -.3))):
            e = (RED, '#0BB56C', '#2A6BFF', '#0BB56C', RED)[i]
            o += ring(fr, u + a * su, v + b * sv, w, su * .15, su * .07, e, 1.9, 8)
    elif kind == 'i':  # bamboo
        for i, (a, b) in enumerate(((-.27, .22), (0, .22), (.27, .22), (-.27, -.22), (0, -.22), (.27, -.22))):
            o.append(tube(fr, (u + a * su, v + (b - .15) * sv, w), (u + a * su, v + (b + .15) * sv, w), su * .09, RED if i == 1 else '#0BB56C', 1.9))
    else:  # white dragon
        o += frame(fr, u, v, w, su * .7, sv * .74, su * .09, '#2A6BFF', 1.9)
    return o


def mahjong_tile(fr, u, v, kind, su=3.0, sv=4.0, sw=2.2):
    """Upright tile: ivory front, green back, standing on v."""
    return [box(fr, u, v, -.25, su, sv, sw * .66, '#EDE6D2', '#FFF1D0', .55), box(fr, u, v, sw * .42, su, sv, sw * .36, '#0A7A4E', JADE, .55),
            *tile_face(fr, kind, u, v + sv / 2, -sw * .33 - .3, su, sv)]


def mahjong_gate(fr):
    """Tiles built into a wall with a hole for the runner."""
    o = []
    for s, kinds in ((-1, 'oi'), (1, 'b東')):
        for k, c in enumerate(kinds):
            o += mahjong_tile(fr, s * 8.05, k * 4.05, c)
        o += frame(fr, s * 8.05, 4.05, -1.1, 3.1, 8.2, .16, CYAN if s < 0 else MAGENTA, 2.2)
    o.append(box(fr, 0, 8.12, 0, 19.4, .5, 2.6, '#0A7A4E', JADE, .7))
    for i, c in enumerate('福i中o金'):
        o += mahjong_tile(fr, -6.5 + i * 3.25, 8.65, c)
    o += frame(fr, 0, 10.65, -1.15, 16.6, 4.3, .2, GOLD, 2.3)
    for s in (-1, 1):  # dice
        f = fr.at(s * 9.0, 8.65, 0)
        o.append(box(f, 0, 0, 0, 1.5, 1.5, 1.5, RED, RED, .8, yaw=14 * s))
        for a, b in ((-.35, .4), (.35, .4), (0, .75), (-.35, 1.1), (.35, 1.1)):
            o.append(ball(f, a, b, -.86, .14, WHITE, WHITE, 2.2, seg=6, rings=3))
    return o + text(fr, 'MAHJONG', 0, 13.5, -.3, 2.2, MAGENTA, 2.5, t=.27) + text(fr, 'MAHJONG', .14, 13.36, .15, 2.2, CYAN, 1.6, t=.12) + [box(fr, 0, 12.75, .1, 13, .3, .5, STEEL)]


# ------------------------------------------------------------------- bamboo
def pole(fr, a, b, t=.17):
    return beam(fr, a, b, t, BAMBOO, '#E0A648', .42)


def bamboo_gate(fr, word='HO SIK!', wide=9.3, inner=6.8):
    """Scaffold towers left and right, a lashed bridge above, green netting."""
    o, W = [], (-1.6, 0, 1.6)
    for s in (-1, 1):
        for u in (inner, (inner + wide) / 2, wide):
            for w in W[::2]:
                o.append(pole(fr, (s * u, 0, w), (s * (u + .12), 14.6, w), .2))
        for k in range(6):
            v = .9 + k * 2.3
            for w in W[::2]:
                o.append(pole(fr, (s * (inner - .3), v, w), (s * (wide + .5), v, w)))
        for w in W[::2]:
            for k in range(3):
                a, b = (inner, wide) if k % 2 else (wide, inner)
                o.append(pole(fr, (s * a, .9 + k * 4.6, w * 1.08), (s * b, 5.5 + k * 4.6, w * 1.08), .14))
        o += [_net(fr, s * (wide + .1), 1.2, 0, .06, 12.6, 3.2), *lantern(fr, s * inner, 6.6, -2.0, .6, RED, 1.7)]
        for k in range(5):  # platform boards with work lamps
            o.append(box(fr, s * (inner + wide) / 2, .95 + k * 2.3 + .05, 0, wide - inner, .1, 2.8, '#6E5530', WARM, .25))
        o.append(tube(fr, (s * inner - s * .1, .8, -1.75), (s * inner - s * .1, 8.4, -1.75), .13, JADE, 2.1))
    for v in (8.5, 10.5, 12.5, 14.2):
        for w in W[::2]:
            o.append(pole(fr, (-wide - .4, v, w), (wide + .4, v, w), .2))
    for i in range(8):
        u = -7 + i * 2
        for w in W[::2]:
            o.append(pole(fr, (u, 8.2, w), (u, 14.8, w), .16))
        o.append(pole(fr, (u, 8.5, -1.7), (u + (2 if i % 2 else -2), 12.5, -1.7), .13))
    o += [box(fr, 0, 9.0, -1.9, text_width(word, 2.2) + 1.8, 3.6, .3, INK, MAGENTA, .4)]
    o += frame(fr, 0, 10.8, -2.12, text_width(word, 2.2) + 1.8, 3.6, .2, MAGENTA, 2.3, cut=.7) + text(fr, word, 0, 9.7, -2.15, 2.2, GOLD, 2.5, t=.26)
    return o


def _net(fr, u, v, w, su, sv, sw):
    return box(fr, u, v, w, su, sv, sw, '#0F8A5C', '#0F8A5C', .25, alpha=.34)


def bamboo_skyway(rt, a, b, step=10.0):
    """Scaffold lining the deck on both sides, tied together overhead."""
    o, s, k = [], a, 0
    while s < b:
        f, g = on(rt, s), on(rt, min(s + step, b))
        dg = g.o[1] - f.o[1]
        for d in (-1, 1):
            u = d * 7.35
            o += [pole(f, (u, -f.o[1], 0), (u, 5.4, 0), .2), pole(f, (d * 8.5, -f.o[1], 0), (d * 8.5, 7.6, 0), .2)]
            for v in ((1.9, 4.6) if k % 2 else (4.6,)):
                o.append(_between(f, (u, v, 0), g, (u, v, 0), .17))
            if k % 2 == (d > 0):
                o.append(_between(f, (u, .2, 0), g, (u, 4.6, 0), .13))
            if k % 4 == 1 + (d > 0):
                o.append(_net(on(rt, s + step / 2), d * 8.5, .4, 0, .05, 6.2, step))
            o.append(pole(f, (u - d * .3, 4.6, 0), (d * 8.9, 4.6, 0), .14))
        if k % 4 == 2 and f.o[1] > 4:  # overhead truss with lanterns
            for v in (8.7, 10.3):
                o.append(pole(f, (-8.9, v, 0), (8.9, v, 0), .2))
            for d in (-1, 1):
                o += [pole(f, (d * 8.5, 7.0, 0), (d * 8.5, 11.4, 0), .2), pole(f, (d * 7.35, 5, 0), (d * 7.35, 11.4, 0), .18)]
            for i in range(6):
                u = -7.5 + i * 3
                o.append(pole(f, (u - 1.5, 8.7, 0), (u + (1.5 if i % 2 else 0), 10.3, 0), .13))
            for i in range(5):
                o += lantern(f, -6 + i * 3, 8.35 + .3, -.35, .5, (RED, GOLD)[i % 2] if k % 8 == 2 else (JADE, MAGENTA)[i % 2], 1.7, seg=6)[:2]
        s, k = s + step, k + 1
    return o


def _between(f, a, g, b, t, e='#E0A648', gl=.42, color=BAMBOO):
    return _p('beam', color, e, gl, **{'from': f.p(*a), 'to': g.p(*b)}, thick=t)


# ------------------------------------------------------------------ markets
CANVAS = [('#B3202C', RED), ('#1B4FB0', BLUE), ('#0E7A58', JADE), ('#B8872A', GOLD), ('#8A1F6A', MAGENTA), ('#C8C2B4', WARM)]


def stall(fr, side, i, L=7.2):
    """Canvas-roofed market stall between the kerb and the shop fronts."""
    c, e = CANVAS[i % 6]
    c2, e2 = CANVAS[(i * 5 + 2) % 6]
    u = side * 8.15
    o = [_p('gable', c, e, .62, pos=fr.p(u, 2.75, 0), size=[2.7, .75, L], **({'yaw': round(fr.yaw, 1)})),
         box(fr, side * 6.82, 2.42, 0, .1, .36, L, c2, e2, 1.0), box(fr, side * 8.3, 0, 0, 1.7, .95, L - .5, '#2A1E2C', e, .16),
         tube(fr, (side * 7.5, 2.55, -L * .42), (side * 7.5, 2.55, L * .42), .12, WARM, 2.3),
         box(fr, side * 9.25, .95, 0, .12, 1.6, L - .4, '#3A2433', e2, .55)]
    for w in (-L / 2, L / 2):
        o.append(beam(fr, (side * 6.95, 0, w), (side * 6.95, 2.8, w), .09, '#8A8FA0'))
    for k in range(2):  # goods
        a, b = CANVAS[(i + k * 2 + 1) % 6]
        o.append(box(fr, side * (7.7 + .4 * (k % 2)), .95, -1.4 + 2.6 * k, 1.1, .28 + .16 * ((i + k) % 3), .6, a, b, .95))
    return o


def market(rt, a, b, step=11.0, gaps=()):
    o, s, i = [], a, 0
    while s < b:
        for side in (-1, 1):
            q = s + (0 if side < 0 else step / 2)
            if not any(x < q < y for x, y in gaps) and (i * 7 + side) % 11 != 3:
                o += stall(on(rt, q), side, i + (2 if side > 0 else 0))
        s, i = s + step, i + 1
    return o


def lanterns(rt, a, b, step, half=9.6, v=8.9, sag=2.6, n=5, cols=(RED,), r=.55, wall=None):
    o, s, k = [], a, 0
    while s <= b:
        f = on(rt, s)
        o += lantern_string(f, half, v + .35 * (k % 2), sag, n - k % 2, r, cols[k % len(cols)], 1.6)
        s, k = s + step, k + 1
    return o


# --------------------------------------------------------------- neon beasts
def goldfish(fr, u, v, d, k=1.0, col=ORANGE):
    """Neon goldfish swimming towards d (+1 right)."""
    q = lambda a, b, c=0: (u + d * a * k, v + b * k, c)
    o = [ball(fr, u, v, 0, [2.5 * k, 1.75 * k, 1.05 * k], col, col, .75, seg=12, rings=7),
         ball(fr, u + d * 1.55 * k, v + .15 * k, 0, [1.35 * k, 1.35 * k, .95 * k], '#FF9A3E', '#FFA23A', .95, seg=10, rings=6)]
    o += poly(fr, [q(2.8, .1, -.9), q(2.2, 1.1, -.9), q(.9, 1.8, -.9), q(-.8, 1.6, -.9), q(-2.4, .5, -.6)], .16 * k, GOLD, 2.4)
    o += poly(fr, [q(2.8, .1, -.9), q(2.1, -1.1, -.9), q(.7, -1.8, -.9), q(-.9, -1.5, -.9), q(-2.4, -.3, -.6)], .16 * k, GOLD, 2.4)
    for a in (-.9, -.1, .7):  # scales
        o += poly(fr, [q(a, .95, -1.02), q(a - .45, .3, -1.08), q(a - .45, -.35, -1.08), q(a, -1.0, -1.02)], .12 * k, GOLD, 2.2)
    for sg in (-1, 0, 1):  # veil tail
        o += poly(fr, [q(-2.3, .1), q(-3.6, 1.1 * sg + .5), q(-5.0, 2.2 * sg + .2), q(-5.9, 2.0 * sg - .6)], .22 * k, MAGENTA if sg else col, 2.3)
        o += poly(fr, [q(-2.4, .0), q(-3.7, .7 * sg), q(-5.2, 1.3 * sg - .4)], .14 * k, GOLD, 2.0)
    o += poly(fr, [q(.8, 1.75), q(.1, 3.0), q(-1.0, 3.3), q(-1.5, 2.4), q(-1.2, 1.5)], .2 * k, MAGENTA, 2.3)
    o += poly(fr, [q(.6, -1.6), q(.0, -2.7), q(-1.1, -2.6), q(-.7, -1.6)], .18 * k, MAGENTA, 2.2)
    o += [ball(fr, *q(1.85, .55, -.85), .5 * k, WHITE, WHITE, 1.7, seg=8, rings=5), ball(fr, *q(1.95, .55, -1.25), .24 * k, INK, seg=7, rings=4)]
    for i, (a, b, r) in enumerate(((3.7, 1.0, .34), (4.3, 2.0, .24), (3.9, 2.9, .4))):
        o += ring(fr, *q(a, b, -.3), r * k, .09 * k, CYAN, 2.2, 8)
    return o


def noodle_bowl(fr, v=9.1):
    """Beef-brisket noodles for a giant: bowl, chopsticks, a long pull."""
    o = [cyl(fr, 0, v, 0, 2.1, .5, '#C8D4F0', BLUE, .9, seg=14), cyl(fr, 0, v + .5, 0, 2.2, 3.1, '#D9DDF2', '#6E8CFF', .5, top=4.6, seg=18),
         cyl(fr, 0, v + 3.55, 0, 4.75, .28, BLUE, BLUE, 2.2, seg=18), cyl(fr, 0, v + 3.86, 0, 4.3, .12, '#A8561E', ORANGE, 1.1, seg=18)]
    for i in range(9):  # wave pattern round the bowl
        a = math.pi * (1.08 + .84 * i / 8)
        x, z = math.cos(a), math.sin(a)
        o += [beam(fr, (x * 3.3, v + 1.7, z * 3.3 - .1), (x * 4.1, v + 2.8, z * 4.1 - .1), .16, RED, RED, 2.2)]
    r = random.Random(4)
    for i in range(9):  # noodles pulled up
        x = -1.1 + i * .27
        o += poly(fr, [(x * 2.0, v + 3.9, .2), (x * 1.3 + .3 * math.sin(i), v + 5.4, .1), (x * .9 + .5, v + 7.0, 0), (x * .7 + .9, v + 8.5, 0)], .16, GOLD, 1.5)
    for x, z in ((-2.6, -1.2), (2.7, -1.0), (-1.6, 1.6), (1.6, -2.4)):  # brisket and spring onion
        o.append(ball(fr, x, v + 4.05, z, [1.0, .6, .8], '#8A3A1E', ORANGE, .5, seg=7, rings=4))
    for i in range(8):
        o.append(ball(fr, r.uniform(-3, 3), v + 4.1, r.uniform(-3, 1), .2, JADE, JADE, 2.0, seg=5, rings=3))
    for dv in (0, .75):  # chopsticks
        o.append(beam(fr, (-2.0, v + 7.7 + dv * .5, -.3), (8.2, v + 9.6 + dv, -.6), .3, '#B0231E', RED, 1.4))
    for i, x in enumerate((-3.4, -2.2, 3.2)):  # steam
        o += poly(fr, [(x + .5 * math.sin(k * 1.4 + i), v + 4.6 + k * .85, 0) for k in range(6)], .14, CYAN, 1.9)
    return o


def dragon(rt, a, b, turns=2.75, wide=10.2, up=10.6, low=8.2, mid=1.1, r0=1.3, n=88):
    """Neon dragon coiled round the flyover: over the road, down the flank,
    under the deck and up again. Its head waits for the runner at `a`."""
    def spot(i):
        t = i / n
        s = a + (b - a) * t
        phi = math.pi * .5 - 2 * math.pi * turns * t
        c, q = math.cos(phi), math.sin(phi)
        u = wide * math.copysign(abs(c) ** .62, c)
        v = mid + (up if q > 0 else low) * math.copysign(abs(q) ** .62, q)
        f = on(rt, s)
        nrm = (c, q)
        return f, u, v, nrm, r0 * (1 - .72 * max(0, t - .45) / .55) * (1 if t > .04 else .9)

    o = []
    P = [spot(i) for i in range(n + 1)]
    grad = [JADE, JADE, '#1FE0D0', CYAN, '#1FE0D0', JADE]
    for i in range(n):
        (f, u, v, m, r), (g, u2, v2, m2, r2) = P[i], P[i + 1]
        o.append(_p('beam', '#07402F', '#0A8A5C', .42, **{'from': f.p(u, v), 'to': g.p(u2, v2)}, thick=round(r * 1.75, 2)))
        for sg, e in ((1, GOLD), (-1, GOLD)):  # neon edges on the side that faces the runner
            o.append(_between(f, (u + sg * m[0] * r * .9, v + sg * m[1] * r * .9, -r), g, (u2 + sg * m2[0] * r2 * .9, v2 + sg * m2[1] * r2 * .9, -r2), .17, e, 2.2, e))
        sg = 1 if i % 2 else -1  # scales: a zigzag between the edges
        o.append(_between(f, (u + sg * m[0] * r * .8, v + sg * m[1] * r * .8, -r * 1.02), g, (u2 - sg * m2[0] * r2 * .8, v2 - sg * m2[1] * r2 * .8, -r2 * 1.02),
                          .2, grad[i % 6], 2.3, grad[i % 6]))
        if i % 2 == 0:  # flame ridge on the back
            e = (MAGENTA, ORANGE)[i // 2 % 2]
            o.append(beam(f, (u + m[0] * r, v + m[1] * r, 0), (u + m[0] * (r + 1.1), v + m[1] * (r + 1.1), .9), .34, e, e, 1.9))
    # tail flame
    f, u, v, m, r = P[-1]
    for k in (-1, 0, 1):
        o += poly(f, [(u, v, 0), (u + m[0] * 1.2 + k * 1.0, v + 1.2, 1.5), (u + m[0] * 1.8 + k * 2.0, v + 2.6 - abs(k), 3.2)], .3, MAGENTA, 2.2)
    for t in (.13, .30, .49, .66):  # clawed legs
        f, u, v, m, r = P[int(t * n)]
        d = 1 if u > 0 else -1
        o += poly(f, [(u, v, -r), (u + d * .4, v - 1.6, -r - 1.5), (u - d * .1, v - 2.4, -r - 3.0)], .5, JADE, 1.2)
        for k in (-1, 0, 1):
            o.append(tube(f, (u - d * .1, v - 2.4, -r - 3.0), (u + k * .8, v - 3.0, -r - 4.0), .2, GOLD, 2.3))
    return o + dragon_head(on(rt, a - 2.0), mid + up - .9)


def dragon_head(fr, v):
    """Head seen from the front: antlers, mane, gaping jaws and the pearl."""
    f = fr.at(0, v, 0)
    G2 = '#0C8F68'
    o = [box(f, 0, -1.0, 0, 3.6, 2.6, 3.6, '#0B5B46', G2, .8, top=.8), box(f, 0, -.35, -2.7, 2.7, 1.25, 3.0, '#0B5B46', G2, .9, top=.8),
         ball(f, 0, .95, -4.0, [1.05, .75, .8], '#0C8F68', JADE, 1.2, seg=9, rings=5), box(f, 0, -2.35, -2.1, 2.2, .7, 3.2, '#0B5B46', G2, .8),
         box(f, 0, -1.65, -1.6, 1.9, 1.3, 1.6, '#4A0A18', RED, 1.2), beam(f, (0, -1.55, -1.4), (0, -1.9, -4.7), .5, RED, RED, 2.2)]
    for s in (-1, 1):
        o += [ball(f, s * 1.15, 1.35, -1.55, .72, WHITE, GOLD, 2.2, seg=9, rings=6), ball(f, s * 1.2, 1.35, -2.15, .33, INK, RED, 1.0, seg=7, rings=4),
              *poly(f, [(s * .3, 1.7, -2.3), (s * 1.3, 2.35, -1.8), (s * 2.3, 2.2, -1.0)], .34, MAGENTA, 2.2),  # brows
              ball(f, s * .5, 1.25, -4.5, .26, INK, RED, 1.6, seg=6, rings=4)]
        # antlers
        o += poly(f, [(s * .9, 1.9, .2), (s * 1.5, 3.7, .6), (s * 2.7, 5.0, .8), (s * 2.9, 6.3, 1.0)], .36, GOLD, 2.1)
        o += poly(f, [(s * 1.5, 3.7, .6), (s * .8, 5.2, .7)], .28, GOLD, 2.1) + poly(f, [(s * 2.7, 5.0, .8), (s * 4.0, 5.6, .8)], .26, GOLD, 2.1)
        # whiskers
        o += poly(f, [(s * 1.0, .35, -4.2), (s * 2.6, .9, -4.9), (s * 4.0, .1, -4.6), (s * 5.4, 1.1, -4.2), (s * 6.8, .6, -3.8)], .17, CYAN, 2.4)
        o += poly(f, [(s * .9, -2.3, -3.2), (s * 1.7, -3.1, -3.4), (s * 2.6, -2.6, -3.3)], .16, CYAN, 2.2)
        for k in range(4):  # teeth
            o += [box(f, s * (.35 + .25 * k), -.95 if k else -1.15, -4.05 + k * .55, .22, .6 if k else .85, .22, WHITE, WHITE, 1.9, top=1.6),
                  box(f, s * (.3 + .2 * k), -1.68, -3.6 + k * .5, .2, .45, .2, WHITE, WHITE, 1.9, top=.4)]
        for k in range(6):  # mane
            t = math.radians(-50 + k * 27)
            c, q = math.cos(t), math.sin(t)
            o += poly(f, [(s * c * 1.8, q * 1.6 + .3, .9), (s * c * 3.4, q * 3.0 + .3, 1.6), (s * c * 4.3, q * 3.6 + 1.1, 2.6)], .32, (ORANGE, MAGENTA)[k % 2], 2.0)
        o += poly(f, [(s * 1.75, -.9, -1.7), (s * 1.75, .8, -1.7), (s * 1.3, 1.0, -3.9), (s * 1.3, -.3, -4.1), (s * 1.75, -.9, -1.7)], .15, GOLD, 2.2)
    # the pearl in its flames
    p = f.at(-4.6, -1.3, -6.4)
    o += [ball(p, 0, 0, 0, 1.05, WHITE, '#E8F6FF', 1.7, seg=12, rings=8)] + ring(p, 0, 0, 0, 1.6, .15, CYAN, 2.4, 14)
    for k in range(5):
        t = math.radians(20 + k * 35)
        o += poly(p, [(1.6 * math.cos(t), 1.6 * math.sin(t), .1), (2.3 * math.cos(t + .35), 2.3 * math.sin(t + .35), .2), (3.0 * math.cos(t + .15), 3.0 * math.sin(t + .15), .2)],
                  .18, ORANGE, 2.3)
    return o


def palm(fr, u, w, k=1.0, e=JADE):
    """Royal palm wound with fairy lights."""
    o = [cyl(fr, u, 0, w, .34 * k, 8.2 * k, '#6A5A4C', WARM, .22, top=.2 * k, seg=6)]
    for i in range(4):
        o.append(box(fr, u, (1.2 + i * 1.7) * k, w, .72 * k, .12, .72 * k, GOLD, GOLD, 2.0, yaw=45 * (i % 2)))
    for i in range(6):
        t = i * 2 * math.pi / 6 + u
        c, q = math.cos(t), math.sin(t)
        o += [beam(fr, (u, 8.1 * k, w), (u + 1.5 * k * c, 9.1 * k, w + 1.5 * k * q), .3 * k, '#1F6A44', e, .8),
              beam(fr, (u + 1.5 * k * c, 9.1 * k, w + 1.5 * k * q), (u + 2.9 * k * c, 7.7 * k, w + 2.9 * k * q), .26 * k, '#1F6A44', e, 1.1)]
    return o


def festival(rt, a, b, step, cols=(CYAN, MAGENTA, JADE, GOLD), flowers=(MAGENTA, GOLD, MAGENTA, VIOLET)):
    o, s, k = [], a, 0
    while s <= b:
        o += festoon(on(rt, s), cols[k % 4], flowers[k % 4])
        s, k = s + step, k + 1
    return o


def mural(fr, chars, word, cols, k=1.0):
    """Big sign on the wall straight ahead of a bend."""
    a, b, c = cols
    W = max(text_width(word, 1.9), text_width(chars, 4.6)) + 2.6
    o = [box(fr, 0, 0, 0, W * k, 9.6 * k, .5, INK, a, .3)] + frame(fr, 0, 4.8 * k, -.4, W * k, 9.6 * k, .3, a, 2.3, cut=1.1 * k)
    o += text(fr, chars, 0, 3.9 * k, -.5, 4.6 * k, b, 2.5, t=.42 * k) + text(fr, word, 0, 1.1 * k, -.5, 1.9 * k, c, 2.5, t=.26 * k)
    for s in (-1, 1):
        x = s * (W / 2 + .9) * k
        o += poly(fr, [(x, 1.5 * k, -.3), (x + s * 1.0 * k, 4.8 * k, -.3), (x, 8.1 * k, -.3)], .28 * k, c, 2.3)
    return o


# ---------------------------------------------------------------- buildings
def tin_hau(fr):
    """Yau Ma Tei Tin Hau temple: grey-brick halls in a row, green glazed
    roofs with a crowded ridge. The front looks at the square (-u)."""
    f = Fr(fr.o, (fr.r[0], fr.r[1]))  # f: v up, w away from the square, u along the row
    o = [box(f, 0, 0, 9, 50, .7, 20, GRANITE, WARM, .2)]
    for i, (x, W, H) in enumerate(((0, 13, 7.2), (-12, 9.4, 5.6), (12, 9.4, 5.6), (-21, 7.4, 4.8), (21, 7.4, 4.8))):
        c = f.at(x, .7, 0)
        o += [box(c, 0, 0, 9.0, W, H, 15.5, '#6C6A70', WARM, .22), box(c, 0, .1, 1.0, W * .74, H * .7, .5, '#2A0E12', ORANGE, 1.05),
              box(c, 0, H * .72, 1.0, W * .7, H * .2, .6, LACQ, GOLD, 1.0)]
        for s in (-1, 1):
            o += [cyl(c, s * W * .27, 0, .1, .34, H, LACQ, RED, .8, seg=8), *lantern(c, s * W * .38, H * .86, -.8, .62 if i else .85, RED, 1.8)]
        t = tiled_roof(c.at(0, 0, 8.3), H, W + 1.6, 2.4 if i else 3.2, 18.6, ribs=5 if i else 9, lift=.9, top=.62)
        o += t
        for k in range(5 if i else 9):  # porcelain figures along the ridge
            x2 = (k - (2 if i else 4)) * W * .11
            o.append(box(c, x2, H + (2.8 if i else 3.6), 8.3 - 5.6 * 0, .4, .9 + .4 * (k % 2), .4, GOLD, (JADE, RED, CYAN, GOLD)[k % 4], 1.5, top=.5))
    o += [box(f, 0, 6.3, .6, 6.0, 1.3, .3, '#101A4A', '#1A2A8C', .8), *text(f, 'TIN HAU', 0, 6.5, .4, .85, GOLD, 2.4, t=.11)]
    for s in (-1, 1):  # incense burners and spirals
        o += [cyl(f, s * 3.4, .7, -3.4, .8, 1.0, '#7A5A20', GOLD, .8, seg=8, top=1.05), ball(f, s * 3.4, 1.8, -3.4, .32, ORANGE, ORANGE, 2.4, seg=6, rings=4)]
        for k in range(4):
            o += [_p('torus', RED, ORANGE, 1.7, pos=f.p(s * 3.4, 4.3 + k * .42, .2), r=1.05 - k * .24, tube=.07, axis='y', seg=12, sides=3)]
    return o


def banyan(fr, u, w, k=1.0):
    """Banyan with hanging roots and a red lantern or two."""
    o = [cyl(fr, u, 0, w, .75 * k, 4.2 * k, '#4A382C', WARM, .16, top=.55 * k, seg=7)]
    for a, b, c, r in ((0, 6.2, 0, 3.0), (2.1, 5.4, .8, 2.2), (-2.0, 5.5, -.9, 2.3), (.4, 5.2, -2.1, 2.0), (-.3, 5.3, 2.2, 2.1)):
        o.append(ball(fr, u + a * k, b * k, w + c * k, [r * k, r * .72 * k, r * k], '#1F6A44', '#0F4A38', .3, seg=8, rings=4))
    for i in range(6):
        t = i * 1.05
        o.append(beam(fr, (u + 1.7 * k * math.cos(t), 4.6 * k, w + 1.7 * k * math.sin(t)), (u + 1.5 * k * math.cos(t), 1.2 * k + .4 * (i % 3), w + 1.5 * k * math.sin(t)), .09, '#6E5A48'))
    return o + lantern(fr, u + 1.9 * k, 3.6 * k, w - 1.2, .5, RED, 1.7) + lantern(fr, u - 1.8 * k, 3.4 * k, w + .8, .5, GOLD, 1.7)


def clock_tower():
    """The old Kowloon-Canton railway clock tower, 44 m, red brick and granite."""
    f = Fr()
    q, B = 3.3, '#A63E2C'
    e, g = '#FF6A3C', .34
    o = [box(f, 0, 0, 0, 9.6, 1.2, 9.6, GRANITE, WARM, .4), box(f, 0, 1.2, 0, 8.0, 3.4, 8.0, GRANITE, WARM, .5, top=.95),
         box(f, 0, 4.6, 0, 7.8, .5, 7.8, GRANITE, WARM, .9), box(f, 0, 5.1, 0, 6.6, 16.6, 6.6, B, e, g)]
    for sx in (-1, 1):
        for sz in (-1, 1):  # granite quoins
            o.append(box(f, sx * q * .94, 5.1, sz * q * .94, .85, 16.6, .85, GRANITE, WARM, .75))
    for v in (9.6, 14.6, 19.6):
        o.append(box(f, 0, v, 0, 7.1, .4, 7.1, GRANITE, WARM, .9))
    o += [box(f, 0, 21.7, 0, 8.2, .9, 8.2, GRANITE, WARM, 1.0), box(f, 0, 22.6, 0, 6.9, 6.8, 6.9, B, e, g + .06), box(f, 0, 29.4, 0, 8.4, .9, 8.4, GRANITE, WARM, 1.0)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            o += [box(f, sx * 3.25, 22.6, sz * 3.25, 1.0, 6.8, 1.0, GRANITE, WARM, .8), ball(f, sx * 3.5, 31.0, sz * 3.5, .55, GRANITE, WARM, 1.2, seg=6, rings=4),
                  box(f, sx * 3.5, 30.3, sz * 3.5, .8, .5, .8, GRANITE, WARM, .8)]
    for k in range(4):  # four faces
        a = k * math.pi / 2
        F = Fr((0, 0, 0), (math.sin(a), math.cos(a)))
        z = -3.55
        rad = [2.1, 2.1, .16] if k % 2 == 0 else [.16, 2.1, 2.1]
        o += [_p('sphere', '#FFF6DC', '#FFF0C8', 1.5, pos=F.p(0, 26.0, z), radii=rad, seg=20, rings=6),
              *ring(F, 0, 26.0, z - .12, 2.35, .26, GOLD, 2.2, 12), beam(F, (0, 26.0, z - .28), (0, 27.5, z - .28), .22, INK), beam(F, (0, 26.0, z - .28), (1.05, 25.4, z - .28), .24, INK)]
        for h in range(0, 12, 3):
            t = h * math.pi / 6
            o.append(box(F, 1.72 * math.sin(t), 26.0 + 1.72 * math.cos(t) - .12, z - .24, .16, .24, .08, INK))
        for v, n in ((6.2, 2), (11.2, 2), (16.2, 2)):
            for x in (-1.1, 1.1):
                o.append(box(F, x, v, z + .2, .8, 2.5, .2, INK, GOLD, 1.5))
        o += [box(F, 0, 1.6, -4.05, 2.0, 2.8, .3, INK, GOLD, 1.3)]
        o += poly(F, [(-3.45, 5.2, z), (-3.45, 21.6, z)], .14, MAGENTA if k % 2 else CYAN, 2.0)
    # octagonal belfry, dome and spire
    o += [cyl(f, 0, 30.3, 0, 2.7, .7, GRANITE, WARM, .8, seg=8), cyl(f, 0, 31.0, 0, 1.6, 4.4, INK, ORANGE, 1.4, seg=8)]
    for i in range(8):
        t = math.pi / 8 + i * math.pi / 4
        o.append(cyl(f, 2.2 * math.cos(t), 31.0, 2.2 * math.sin(t), .3, 4.4, GRANITE, WARM, .95, seg=6))
    o += [cyl(f, 0, 35.4, 0, 2.9, .6, GRANITE, WARM, 1.0, seg=8), ball(f, 0, 36.0, 0, [2.5, 2.9, 2.5], '#C7D2C8', '#BFE8D8', .55, seg=12, rings=6, half=True),
          cyl(f, 0, 38.6, 0, .6, 1.5, GRANITE, WARM, 1.0, seg=6), cyl(f, 0, 40.1, 0, .5, 2.0, GRANITE, WARM, 1.0, top=.05, seg=6), beam(f, (0, 41.5, 0), (0, 44.4, 0), .16, GOLD, GOLD, 2.4)]
    return o


def cultural_centre(fr):
    """Two windowless wings sweeping up like ski jumps from a low corner."""
    o = []

    def wing(ax, az, bx, bz, w0, h0, h1, cols, n=11, dep=30):
        L = math.hypot(bx - ax, bz - az)
        f = Fr(fr.p(ax, 0, az), (fr.r[0] * (bx - ax) + fr.f[0] * (bz - az), fr.r[1] * (bx - ax) + fr.f[1] * (bz - az)))
        d = L / n
        H = lambda t: h0 + (h1 - h0) * t ** 1.9
        for i in range(n):
            t = (i + .5) / n
            c = cols[min(len(cols) - 1, int(t * len(cols)))]
            o.append(box(f, 0, 0, d * (i + .5), dep, H(t), d + .05, '#7E6670', c, .14 + .14 * t))
        for s in (-1, 1):
            pts = [(s * (dep / 2 + .1), H(i / n) + .25, d * i) for i in range(n + 1)]
            o.extend(poly(f, pts, .5, (MAGENTA, CYAN)[s > 0], 2.2))
        o.extend(poly(f, [(-dep / 2, H(1) + .2, L), (dep / 2, H(1) + .2, L)], .5, WHITE, 2.0))
        for i in range(1, n, 2):  # raking buttresses of the colonnade
            z = d * i
            o.append(beam(f, (dep / 2 + 6.5, 0, z), (dep / 2, 9.0, z), 1.0, '#B7918A', WARM, .5))
            o.append(beam(f, (-dep / 2 - 5.0, 0, z), (-dep / 2, 9.0, z), 1.0, '#B7918A', WARM, .5))
    wing(0, 0, 0, 82, 0, 13, 37, ['#7A2BFF', '#B02BFF', '#FF2E9A', '#FF4E7A'])
    wing(0, 0, 88, 0, 0, 13, 33, ['#7A2BFF', '#2F6BFF', '#22B6FF', '#22E6FF'])
    return o


def space_dome(fr, r=22):
    """The big egg of the planetarium with Saturn and its ring."""
    o = [cyl(fr, 0, 0, 0, r + 5, 3.4, '#C8C4CC', CYAN, .28, seg=24), ball(fr, 0, 3.0, 0, [r, r * .92, r], '#E6E2EE', '#B9A8FF', .42, seg=22, rings=9, half=True)]
    for k, (h, e) in enumerate(((3.6, CYAN), (9.5, VIOLET), (15.0, MAGENTA))):
        a = math.asin(min(1, (h - 3) / (r * .92)))
        o.append(_p('torus', e, e, 2.2, pos=fr.p(0, h, 0), r=r * math.cos(a) + .15, tube=.22, axis='y', seg=24, sides=3))
    c = 3 + r * .92 + 9
    o += [ball(fr, 0, c, 0, 4.2, ORANGE, '#FFB04A', 1.0, seg=14, rings=9), beam(fr, (0, c - 9, 0), (0, c - 4, 0), .5, STEEL)]
    o += [_p('torus', GOLD, GOLD, 2.0, pos=fr.p(0, c, 0), r=q, tube=t, axis='y', seg=22, sides=3) for q, t in ((6.2, .3), (7.3, .42), (8.3, .2))]
    for i in range(9):
        t = i * 2.4
        o.append(ball(fr, (11 + i % 3 * 3) * math.cos(t), c - 5 + (i * 3.1) % 9, (11 + i % 3 * 3) * math.sin(t), .35 + .15 * (i % 2), WHITE, (CYAN, WHITE, GOLD)[i % 3], 2.4, seg=6, rings=4))
    return o


def mosque(fr):
    """Kowloon Mosque: white marble, four corner minarets and a small dome."""
    W = '#ECE9E2'
    e, g = '#DDFBEA', .42
    a = 15.0
    o = [box(fr, 0, 0, 0, 2 * a, 13.0, 2 * a, W, e, g), box(fr, 0, 13.0, 0, 2 * a + .9, .7, 2 * a + .9, W, e, .9), box(fr, 0, 6.2, 0, 2 * a + .5, .4, 2 * a + .5, W, e, .8)]
    for F in (fr, Fr(fr.o, (fr.r[0], fr.r[1])), Fr(fr.o, (-fr.f[0], -fr.f[1])), Fr(fr.o, (-fr.r[0], -fr.r[1]))):
        for i in range(5):
            x = -10 + i * 5
            o += [_p('arch', INK, JADE, 1.1, pos=F.p(x, 7.2, -a - .1), size=[3.1, 4.7, .3], opening=[2.3, 4.0], seg=6, yaw=round(F.yaw, 1)),
                  box(F, x, 7.2, -a, 2.4, 3.9, .1, INK, GOLD, 1.0)]
        o += [box(F, 0, 0, -a, 5.0, 5.6, .5, INK, GOLD, 1.2)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            m = fr.at(sx * a, 0, sz * a)
            o += [box(m, 0, 0, 0, 3.0, 14.4, 3.0, W, e, .5), cyl(m, 0, 14.4, 0, 1.25, 7.4, W, e, .6, seg=8), cyl(m, 0, 21.8, 0, 1.9, .6, W, JADE, 1.4, seg=8),
                  cyl(m, 0, 22.4, 0, 1.0, 2.6, W, e, .7, seg=8), ball(m, 0, 25.0, 0, [1.35, 1.7, 1.35], W, JADE, .9, seg=8, rings=5, half=True), beam(m, (0, 26.6, 0), (0, 28.6, 0), .16, GOLD, GOLD, 2.2)]
    o += [cyl(fr, 0, 13.7, 0, 4.9, 2.4, W, e, .6, seg=16), ball(fr, 0, 16.1, 0, [4.9, 5.6, 4.9], W, '#9FF5D0', .6, seg=16, rings=8, half=True),
          beam(fr, (0, 21.6, 0), (0, 24.2, 0), .2, GOLD, GOLD, 2.2)]
    return o


def hotel(fr):
    """Colonial harbour hotel: two wings round a fountain court, a balustraded
    front and a tower behind. An invented house on a real corner."""
    C, e = '#E2D3B4', '#FFC98A'
    o = []

    def block(u, w, su, sw, h, floors, tower=False):
        o.append(box(fr, u, 0, w, su, h, sw, C, e, .14))
        for k in range(floors):
            v = 5.6 + k * (h - 7.5) / max(1, floors)
            o.append(box(fr, u, v, w, su + .24, 1.9, sw + .24, '#4A3A30', '#FFD08A', 1.0))
        n = max(2, int(su // 4.4))
        for i in range(n + 1):  # piers break the window bands into bays
            x = u - su / 2 + su * i / n
            o.append(box(fr, x, 4.6, w, 1.7, h - 4.6, sw + .5, C, e, .2))
        n = max(2, int(sw // 4.4))
        for i in range(n + 1):
            o.append(box(fr, u, 4.6, w - sw / 2 + sw * i / n, su + .5, h - 4.6, 1.7, C, e, .2))
        o.append(box(fr, u, h, w, su + 1.2, .9, sw + 1.2, C, e, .6))
        o.extend(frame3(u, h + 1.1, w, su + 1.2, sw + 1.2))

    def frame3(u, v, w, su, sw):
        a, b = su / 2, sw / 2
        return poly(fr, [(u - a, v, w - b), (u + a, v, w - b), (u + a, v, w + b), (u - a, v, w + b)], .24, GOLD, 2.2, close=True)
    block(0, 14, 76, 20, 31, 6)
    for s in (-1, 1):
        block(s * 30, -14, 16, 36, 31, 6)
    block(0, 17, 56, 14, 104, 18)
    o += [box(fr, 0, 0, 1.6, 40, 5.2, 5, C, GOLD, .9), box(fr, 0, 6.4, .6, 26, 2.2, .5, INK, MAGENTA, .4)]
    o += text(fr, 'HARBOUR PALACE', 0, 6.8, .2, 1.4, GOLD, 2.4, t=.16)
    o += [cyl(fr, 0, 0, -16, 6, .8, GRANITE, CYAN, .7, seg=18), cyl(fr, 0, .8, -16, 5.4, .15, CYAN, CYAN, 1.8, seg=18), cyl(fr, 0, .8, -16, 1.3, 2.6, GRANITE, CYAN, .9, seg=8, top=.8)]
    for i in range(10):
        t = i * math.pi / 5
        o += poly(fr, [(0, 3.4, -16), (2.2 * math.cos(t), 5.0, -16 + 2.2 * math.sin(t)), (4.2 * math.cos(t), 1.0, -16 + 4.2 * math.sin(t))], .14, CYAN, 2.0)
    for v in (96, 80, 64):
        o.append(box(fr, 0, v, 9.6, 54, .6, .5, GOLD, GOLD, 1.8))
    return o


def flyover(lines, proj, clear, y=8.3):
    """Real flyover drawn from its OSM centrelines, lit by streams of traffic."""
    o = []
    for k, pts in enumerate(lines):
        acc = 0.0
        for (ax, az), (bx, bz) in zip(pts, pts[1:]):
            L = math.hypot(bx - ax, bz - az)
            if L < .5:
                continue
            f = Fr(((ax + bx) / 2, y, (az + bz) / 2), (bx - ax, bz - az))
            o += [box(f, 0, 0, 0, 8.6, 1.3, L + .6, CONCRETE, CYAN, .12), box(f, 0, -.55, 0, 4.6, .56, L + .3, CONCRETE, MAGENTA, .16)]
            for s in (-1, 1):
                o += [box(f, s * 4.2, 1.3, 0, .24, .95, L + .5, '#707A90', CYAN, .2),
                      tube(f, (s * 4.45, .62, -L / 2 - .2), (s * 4.45, .62, L / 2 + .2), .2, (MAGENTA, CYAN)[(k + (s > 0)) % 2], 2.2)]
            for q, e in ((-1.9, RED), (-1.4, RED), (1.4, WARM), (1.9, WARM)):
                o.append(tube(f, (q, 1.95, -L / 2), (q, 1.95, L / 2), .13, e, 1.7))
            acc += L
            if acc > 26 and clear(*f.o[::2]):
                acc = 0
                o += [cyl(Fr((f.o[0], 0, f.o[2]), f.f), 0, 0, 0, 1.0, y - .5, CONCRETE, WARM, .16, seg=8)]
    return o


# ------------------------------------------------------------- the harbour
def junk(fr, k=1.0, sail=RED):
    """Three-masted junk with batwing sails, sailing towards +u."""
    H = '#4A2618'
    o = [box(fr, 0, .2 * k, 0, 19 * k, 1.8 * k, 5.4 * k, H, ORANGE, .2), box(fr, 0, -.6 * k, 0, 15 * k, 1.0 * k, 4.4 * k, H, ORANGE, .15),
         box(fr, -9.2 * k, 1.6 * k, 0, 5.0 * k, 3.0 * k, 5.0 * k, H, ORANGE, .28, top=1.1), box(fr, 9.4 * k, 1.6 * k, 0, 3.0 * k, 1.5 * k, 3.8 * k, H, ORANGE, .28, top=1.15),
         box(fr, -9.4 * k, 4.6 * k, 0, 6.0 * k, .3 * k, 5.6 * k, GOLD, GOLD, 1.3)]
    for w in (-2.75, 2.75):
        o += [tube(fr, (-11.6 * k, 4.4 * k, w * k), (-6.8 * k, 2.1 * k, w * k), .2 * k, GOLD, 2.0), tube(fr, (-6.8 * k, 2.1 * k, w * k), (8.2 * k, 2.1 * k, w * k), .2 * k, GOLD, 2.0),
              tube(fr, (8.2 * k, 2.1 * k, w * k), (11.4 * k, 3.4 * k, w * k * .7), .2 * k, GOLD, 2.0)]
        for i in range(5):
            o.append(box(fr, (-5 + i * 2.6) * k, .9 * k, w * k, .8 * k, .6 * k, .14, INK, WARM, 2.0))
    for x, h, s in ((-6.6, 11, .62), (.4, 19, 1.0), (7.6, 13, .7)):
        o.append(beam(fr, (x * k, 1.5 * k, .3 * k), (x * k, (h + 3.2) * k, .3 * k), .32 * k, H, ORANGE, .4))
        n, top = 6, (h + 1.8) * k
        y0 = 3.6 * k
        lv = lambda i: (y0 + (top - y0) * i / n)
        # fan-shaped sail: battens swing up towards the leech
        fore = lambda t: (x + 2.1 * s - .3 * t * s) * k
        aft = lambda t: (x - (5.4 + 1.2 * math.sin(t * math.pi) - 3.1 * t ** 2) * s) * k
        rise = lambda t: (1.0 + 3.6 * t) * s * k
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            m = (t0 + t1) / 2
            cx, L = (fore(m) + aft(m)) / 2, fore(m) - aft(m)
            hh = (top - y0) / n
            for j in range(4):  # panel in four steps that follow the slope
                q = (j + .5) / 4
                xx = fore(m) - L * q
                o.append(box(fr, xx, lv(i) + rise(m) * q, 0, L / 4 + .05, hh * .96, .22 * k, '#B01420', sail, .85 + .12 * (i % 2)))
            o.append(tube(fr, (fore(t0), lv(i), -.2 * k), (aft(t0), lv(i) + rise(t0), -.2 * k), .15 * k, GOLD, 1.9))
        o += [tube(fr, (fore(1), lv(n), -.2 * k), (aft(1), lv(n) + rise(1), -.2 * k), .17 * k, GOLD, 2.0)]
    o += lantern(fr, -12.4 * k, 6.2 * k, 0, .8 * k, RED, 2.0) + lantern(fr, 11.6 * k, 4.6 * k, 0, .6 * k, RED, 2.0)
    return o


def ferry(fr, k=1.0):
    """Double-ended harbour ferry, white over green."""
    o = [box(fr, 0, .1, 0, 30 * k, 2.2 * k, 8 * k, '#0C4A34', JADE, .4), box(fr, 0, 2.3 * k, 0, 27 * k, 2.4 * k, 7.6 * k, '#E8E6DA', WARM, .45), box(fr, 0, 4.7 * k, 0, 25 * k, 2.4 * k, 7.2 * k, '#E8E6DA', WARM, .5),
         box(fr, 0, 2.9 * k, 0, 25 * k, 1.1 * k, 7.7 * k, INK, WARM, 1.7), box(fr, 0, 5.3 * k, 0, 23 * k, 1.1 * k, 7.3 * k, INK, WARM, 1.7), box(fr, 0, 7.1 * k, 0, 27 * k, .4 * k, 8 * k, '#0C4A34', JADE, .9),
         cyl(fr, 0, 7.5 * k, 0, 1.3 * k, 3.4 * k, '#0C4A34', JADE, .6, seg=10)]
    for s in (-1, 1):
        o += [box(fr, s * 9 * k, 7.5 * k, 0, 3.4 * k, 2.2 * k, 4 * k, '#E8E6DA', WARM, .8), beam(fr, (s * 11 * k, 7.5 * k, 0), (s * 11 * k, 13 * k, 0), .2, WHITE, WHITE, 1.2),
              tube(fr, (s * 14.8 * k, 2.3 * k, -4 * k), (0, 2.3 * k, -4.1 * k), .2, JADE, 2.0)]
    return o


def skyline(fr, seed=11):
    """Hong Kong Island across the water: a wall of slim towers with invented
    light shows, three show-offs, the wheel, and the Peak behind."""
    r = random.Random(seed)
    o = [box(fr, 0, 0, 215, 1500, 2.6, 440, '#0B1222', BLUE, .06), box(fr, 0, 2.2, -5.6, 1500, .5, .5, GOLD, WARM, 1.6)]
    # the Peak: a dark ridge with the lights of its roads
    ridge = ((-640, 90, 210), (-470, 128, 200), (-300, 150, 190), (-120, 186, 200), (60, 210, 210), (230, 178, 190), (390, 150, 200), (560, 118, 200), (690, 84, 200))
    for x, h, w in ridge:
        o.append(cyl(fr, x, 0, 360, w, h, '#0D2A30', '#123A48', .42, top=w * .2, seg=9, stretch=[1.0, .55]))
    H = lambda x: max(h * max(0, 1 - max(0, abs(x - a) - w * .2) / (w * .8)) for a, h, w in ridge)
    for i in range(28):
        x = -600 + i * 44 + r.uniform(-8, 8)
        o.append(box(fr, x, H(x) * r.choice((.55, .7, .86)), 268 + r.uniform(0, 10), 2.0, 1.5, 1.5, WARM, r.choice((WARM, GOLD, WHITE)), 2.0))
    o += [cyl(fr, 60, 208, 330, 3, 10, '#C8CCD8', WHITE, .7, seg=8), cyl(fr, 60, 216, 330, 6, 7, '#C8CCD8', CYAN, 1.0, top=17, seg=14), box(fr, 60, 222, 330, 36, 1.4, 14, CYAN, CYAN, 2.2)]
    pal = (MAGENTA, CYAN, JADE, VIOLET, GOLD, BLUE, RED, ORANGE)
    body = ('#141C38', '#1A1636', '#10242E', '#1E1A2E', '#16203E')

    def tower(x, w, su, sw, h, kind, a, b):
        c = r.choice(body)
        o.append(box(fr, x, 0, w, su, h, sw, c, r.choice(('#2E3C78', '#4A2E70', '#1E4A5C', '#5A4030')), .34))
        z = w - sw / 2 - .35
        if kind == 'screen':  # colour wave up the facade
            n = 9
            for i in range(n):
                e = (a, a, b, b, VIOLET, VIOLET, b, a, a)[i]
                o.append(box(fr, x, h * (.06 + .1 * i), z, su * .86, h * .075, .4, INK, e, .75 + .5 * (i % 3)))
        elif kind == 'bands':
            n = max(5, int(h // 13))
            o.append(rep(box(fr, x, 6, z, su * .9, 1.7, .4, INK, a, 1.5), n, (0, (h - 14) / n, 0)))
            o.append(rep(box(fr, x - su * .1, 11, z, su * .55, 1.1, .4, INK, WARM, 1.2), n - 1, (0, (h - 14) / n, 0)))
        elif kind == 'ribs':
            m = 4
            o.append(rep(box(fr, x - su * .4, 3, z, .9, h - 4, .5, a, a, 1.9), m, (fr.r[0] * su * .8 / (m - 1), 0, fr.r[1] * su * .8 / (m - 1))))
        else:  # quiet slab: lit rows of windows
            for i in range(int(h // 9)):
                k = r.uniform(.3, .9)
                o.append(box(fr, x + su * (1 - k) * r.uniform(-.45, .45), 5 + i * 8.6, z, su * k * .92, 1.5, .4, INK, r.choice((WARM, WARM, '#BFD4FF', GOLD)), .9))
        o.extend(poly(fr, [(x - su / 2, h + .6, z), (x + su / 2, h + .6, z)], 1.1, b, 2.2))
        for s in (-1, 1):
            if kind != 'slab':
                o.append(tube(fr, (x + s * su / 2, 2, z), (x + s * su / 2, h, z), .8, b, 1.9))
        if r.random() < .5:
            o.append(tube(fr, (x, h, w), (x, h + r.uniform(8, 26), w), .7, r.choice((RED, WHITE)), 1.9))
    x = -600.0
    kinds = ('screen', 'slab', 'bands', 'ribs', 'slab', 'bands', 'screen', 'slab')
    i = 0
    while x < 610:
        su = r.uniform(15, 27)
        near = 1 - min(1, abs(x) / 620)
        h = r.uniform(62, 96) + 78 * near * r.random()
        if not any(abs(x - q) < d for q, d in ((-175, 34), (70, 34), (228, 28), (-330, 0))):
            tower(x, r.uniform(14, 42), su, r.uniform(16, 24), h, kinds[i % 8], pal[i * 3 % 8], pal[(i * 5 + 1) % 8])
        # second row, taller and further back
        if i % 2 == 0:
            tower(x + su * .6, r.uniform(80, 120), r.uniform(18, 26), 22, h * r.uniform(1.12, 1.42), kinds[(i + 3) % 8], pal[(i + 5) % 8], pal[(i * 3 + 2) % 8])
        x, i = x + su + r.uniform(5, 11), i + 1
    # 1: the tallest, a needle with a crown of claws
    f = fr.at(70, 0, 34)
    for k in range(8):
        w = 40 - k * 1.9
        o.append(box(f, 0, k * 29, 0, w, 29.2, w * .86, '#1B2A4E', '#3A5AA8', .42))
        for j in (-.36, -.12, .12, .36):
            o.append(box(f, j * w, k * 29 + 1, -w * .43 - .3, 1.5, 27, .5, WHITE, ('#BFE4FF', CYAN)[k % 2], 1.5))
    for j in range(9):
        q = -12 + j * 3
        o.append(beam(f, (q, 230, -10.5), (q * 1.12, 251 + 4 * (4 - abs(j - 4)) * .4, -8), 1.3, WHITE, WHITE, 2.0))
    o += poly(f, [(-13.5, 231, -11.4), (13.5, 231, -11.4)], 1.2, MAGENTA, 2.4)
    # 2: the faceted blade, crossed by white diagonals
    f = fr.at(-175, 0, 30)
    for k, (h, dx, dz) in enumerate(((122, 9, 9), (156, -9, 9), (184, 9, -9), (206, -9, -9))):
        o.append(box(f, dx, 0, dz, 18, h, 18, '#12233E', '#2A5A9A', .42))
        o.append(_p('prism', '#12233E', CYAN, .7, points=[f.p(dx + a, 0, dz + b)[::2] for a, b in ((-9, -9), (9, -9), (9, 9), (-9, 9))], y0=h, y1=h + 17, top=.06))
    for k in range(5):
        a, b = k * 38 + 4, k * 38 + 42
        for s in (-1, 1):
            o += [tube(f, (s * -18, a, -18.6), (0, b, -18.6), 1.0, WHITE, 2.0), tube(f, (0, a, -18.6), (s * 18, b, -18.6), 1.0, WHITE, 2.0)] if k * 38 < 150 else []
    for q in (-18, 0, 18):
        o.append(tube(f, (q, 2, -18.8), (q, 184 if q else 200, -18.8), 1.0, WHITE, 2.1))
    for s in (-1, 1):
        o.append(tube(f, (s * 5 - 9, 206, -9), (s * 5 - 9, 262, -9), .9, WHITE, 2.2))
    # 3: the pyramid-topped tower that tells the time in colours
    f = fr.at(228, 0, 32)
    o += [cyl(f, 0, 0, 0, 21, 172, '#2A2034', '#7A4A2A', .44, seg=6), cyl(f, 0, 172, 0, 21, 30, '#4A3420', GOLD, 1.0, top=.6, seg=6), tube(f, (0, 200, 0), (0, 244, 0), 1.2, WHITE, 2.2)]
    for k, e in enumerate((MAGENTA, VIOLET, CYAN, JADE)):
        o.append(tube(f, (0, 206 + k * 8, -1), (0, 211 + k * 8, -1), 2.6, e, 2.4))
    for s in (-1, 1):
        o += [tube(f, (s * 10.6, 2, -18.6), (s * 10.6, 172, -18.6), 1.0, GOLD, 2.0), rep(box(f, 0, 12, -18.6, 18, 2.2, .5, INK, MAGENTA if s < 0 else GOLD, 1.5), 10, (0, 16, 0))]
    # the winged convention hall on the shore
    f = fr.at(262, 2.5, -2)
    for k, (a, h) in enumerate(((62, 20), (46, 26), (28, 31))):
        o.append(ball(f, 0, 4, 4, [a, h * .62, 16 + k * 2], '#B8C6DA', (CYAN, '#9AD8FF', WHITE)[k], .5 + .15 * k, seg=16, rings=5, half=True))
        o += poly(f, [(a * math.cos(math.pi * i / 12), 4 + h * .62 * math.sin(math.pi * i / 12), -12.5 - k * 2) for i in range(13)], .9, (MAGENTA, CYAN, WHITE)[k], 2.2)
    o.append(box(f, 0, 0, 2, 118, 4.5, 24, INK, GOLD, 1.3))
    # the wheel
    f = fr.at(-78, 2.5, -1)
    o += ring(f, 0, 31, 0, 27, 1.1, CYAN, 2.3, 28) + ring(f, 0, 31, 0, 23.5, .5, MAGENTA, 2.2, 28)
    for i in range(14):
        t = 2 * math.pi * i / 14
        o += [tube(f, (0, 31, 0), (27 * math.cos(t), 31 + 27 * math.sin(t), 0), .4, (MAGENTA, VIOLET)[i % 2], 1.9),
              box(f, 28.6 * math.cos(t), 29.6 + 28.6 * math.sin(t), 0, 2.4, 2.8, 2.4, WHITE, (GOLD, WHITE)[i % 2], 1.8)]
    for s in (-1, 1):
        o.append(beam(f, (0, 31, 1), (s * 13, 0, 1), 1.3, WHITE, WHITE, 1.0))
    # search lights of the show
    for x, a, e, h in ((-430, -.5, CYAN, 100), (-175, -.28, JADE, 230), (-175, .3, CYAN, 230), (70, -.42, MAGENTA, 252), (70, .1, CYAN, 252), (70, .5, VIOLET, 252), (228, .32, MAGENTA, 236), (420, .55, JADE, 110)):
        o.append(_p('beam', e, e, 1.1, **{'from': fr.p(x, h, 30), 'to': fr.p(x + a * 300, h + 300, 10)}, thick=2.2, alpha=.3))
    return o

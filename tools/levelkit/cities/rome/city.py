"""Rome: Via Flaminia -> Porta del Popolo -> Via del Corso -> up onto a neon
Aqua Virgo -> Altare della Patria -> over the Forum along the Via Sacra ->
Arch of Titus -> Colosseum.

Coordinates marked "OSM" were read from the extract; helpers below work in the
level frame (metres, x = east, z = south, origin = start of the route).
Map data (c) OpenStreetMap contributors, ODbL.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import balls  # noqa: E402
import citylib  # noqa: E402

ORIGIN = (41.91315, 12.47538)
BBOX = (41.8862, 12.4707, 41.9166, 12.4985)
PROJ = citylib.Proj(*ORIGIN)

# ------------------------------------------------------------------ colours
TRAV, MARBLE, BRICK, STONE = '#C9B48E', '#E4E0D6', '#8E4F36', '#8F8272'
TERRA, BRONZE, DARK = '#B5654A', '#5F8F7C', '#2A2430'
GOLD, AMBER, EMBER, CORAL = '#FFC54A', '#FFA62B', '#FF7A2E', '#FF4F64'
PINK, CYAN, VIOLET = '#FF3D9A', '#35E4FF', '#9B6BFF'
VERDE, BIANCO, ROSSO = '#1FE07A', '#FFF6E6', '#FF2F45'
BANDIERA = ('#00C24E', '#FFF1DC', '#FF1426')  # tricolour for big lit areas
FORNICI = ('#FF9A12', '#FF5A0C', '#FF1E4E')  # the three Colosseum storeys
FLOOD, COOL = '#FFB765', '#C9D8FF'
LIT = '#FFD58A'


# ----------------------------------------------------------- part shorthands
def _p(shape, color, e=None, g=None, **k):
    d = dict(shape=shape, color=color, **k)
    if e:
        d.update(emissive=e, glow=1.0 if g is None else g)
    return d


def box(x, y, z, w, h, d, color, e=None, g=None, **k):
    """Box standing on y."""
    return _p('box', color, e, g, pos=[x, round(y + h / 2, 3), z], size=[w, h, d], **k)


def cyl(x, y, z, r, h, color, e=None, g=None, top=None, seg=12, **k):
    if top is not None:
        k.update(rBottom=r, rTop=top)
    else:
        k['r'] = r
    return _p('cylinder', color, e, g, pos=[x, y, z], height=h, seg=seg, **k)


def ball(x, y, z, r, color, e=None, g=None, seg=8, rings=5, **k):
    k.update(dict(radii=list(r)) if isinstance(r, (tuple, list)) else dict(r=r))
    return _p('sphere', color, e, g, pos=[x, y, z], seg=seg, rings=rings, **k)


def beam(a, b, t, color, e=None, g=None, **k):
    return _p('beam', color, e, g, **{'from': [round(v, 3) for v in a], 'to': [round(v, 3) for v in b]}, thick=t, **k)


def gable(x, y, z, w, h, d, color, e=None, g=None, **k):
    return _p('gable', color, e, g, pos=[x, y, z], size=[w, h, d], **k)


def arch(x, y, z, w, h, d, ow, oh, color, e=None, g=None, **k):
    return _p('arch', color, e, g, pos=[x, y, z], size=[w, h, d], opening=[ow, oh], **k)


def poly(pts, t, color, e, g, **k):
    return [beam(a, b, t, color, e, g, **k) for a, b in zip(pts, pts[1:])]


def neon_arch(x, y, z, w, h, t, e, g=2.0, n=8):
    """Neon tube tracing a round-headed opening w x h."""
    r = min(w / 2, h)
    pts = [(x - w / 2, y, z)] + [(x - w / 2 * math.cos(math.pi * i / n), y + h - r + r * math.sin(math.pi * i / n), z)
                                 for i in range(n + 1)] + [(x + w / 2, y, z)]
    return poly(pts, t, e, e, g)


def row(part, n, step):
    part['repeat'] = dict(n=n, step=step)
    return part


GLYPH = {'V': [[(0, 1), (.5, 0), (1, 1)]], 'I': [[(.5, 0), (.5, 1)]], 'N': [[(0, 0), (0, 1), (1, 0), (1, 1)]],
         'E': [[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, .5), (.8, .5)]], 'C': [[(1, 1), (0, 1), (0, 0), (1, 0)]],
         'D': [[(0, 0), (0, 1), (.7, 1), (1, .7), (1, .3), (.7, 0), (0, 0)]],
         'S': [[(1, 1), (0, 1), (0, .5), (1, .5), (1, 0), (0, 0)]],
         'P': [[(0, 0), (0, 1), (1, 1), (1, .5), (0, .5)]],
         'Q': [[(0, 0), (0, 1), (1, 1), (1, 0), (0, 0)], [(.6, .35), (1.15, -.15)]],
         'R': [[(0, 0), (0, 1), (1, 1), (1, .5), (0, .5)], [(.4, .5), (1, 0)]]}


def neon_text(word, x, y, z, h, e, g=2.4):
    """Neon lettering centred on x, read from +z."""
    w, gap, out = h * .55, h * 1.0, []
    for i, c in enumerate(word):
        x0 = x + (i - (len(word) - 1) / 2) * gap - w / 2
        for st in GLYPH[c]:
            out += poly([(x0 + a * w, y + b * h, z) for a, b in st], h * .13, e, e, g)
        if word == 'SPQR' and i < 3:
            out.append(box(x0 + w + (gap - w) / 2, y + h * .42, z, h * .12, h * .12, h * .12, e, e, g))
    return out


# ------------------------------------------------------------- architecture
def temple(w, h, d, n, color=MARBLE, base=1.5, cols='#EFE9DA', inner=AMBER, ped=True, z=0.0, y=0.0, glow=.35):
    """Temple front facing +z: steps, n columns, entablature and pediment."""
    r = h * .055
    o = [box(0, y, z - d / 2, w + 1.6, base, d + 2.2, color, FLOOD, .15),
         row(cyl(-w / 2 + r * 1.4, y + base, z - r * 1.5, r, h, cols, FLOOD, glow, top=r * .85, seg=8), n,
             [(w - 2.8 * r) / (n - 1), 0, 0]),
         box(0, y + base, z - d * .62, w * .92, h, .5, DARK, inner, .9),
         box(0, y + base + h, z - d / 2, w + .8, h * .16, d, color, FLOOD, .3)]
    if ped:
        o.append(gable(0, y + base + h * 1.16, z - d / 2, w + 1.4, h * .3, d + .6, color, FLOOD, .45))
    return o


def dome(x, y, z, r, drum, color='#8FA3B8', e=COOL, body=TRAV, ribs=8, lantern=True, squash=1.05, seg=16, win=AMBER):
    """Drum with lit windows, ribbed dome, lantern and cross."""
    a = lambda n, rr: dict(n=n, r=rr, center=[x, z])
    o = [cyl(x, y, z, r * .97, drum, body, FLOOD, .22, seg=seg),
         _p('box', DARK, win, 1.7, pos=[0, y + drum * .52, 0], size=[r * .2, drum * .5, .3], around=a(ribs, r * .985)),
         cyl(x, y + drum, z, r * 1.08, r * .09, body, FLOOD, .5, seg=seg),
         ball(x, y + drum + r * .09, z, [r, r * squash, r], color, e, .3, seg=seg, rings=6, half=True)]
    prev = None
    for i in range(5):  # neon ribs
        t = math.radians(82 * i / 4)
        q = (0, y + drum + r * .09 + r * squash * math.sin(t) * 1.012, r * math.cos(t) * 1.015 - r)
        if prev:
            o.append(beam(prev, q, r * .035, GOLD, GOLD, 1.4, around=a(ribs, r)))
        prev = q
    if lantern:
        t = y + drum + r * (.05 + squash)
        o += [cyl(x, t, z, r * .17, r * .42, body, LIT, 1.6, seg=8),
              cyl(x, t + r * .42, z, r * .21, r * .3, color, e, .5, top=.05, seg=8),
              box(x, t + r * .72, z, .22, r * .34, .22, GOLD, GOLD, 2),
              box(x, t + r * .9, z, r * .16, .22, .22, GOLD, GOLD, 2)]
    return o


def triumph(w, h, cor, attic, depth, pier, side=None, plinth=0.0, neon=GOLD, color=TRAV, word=None, cols=True):
    """Triumphal arch, front = +z, central opening w x h, cornice at `cor`,
    optional side passages (w, h), optional plinth down to the ground."""
    sw, sh = side or (0, 0)
    half = w / 2 + (pier * 2 + sw if side else pier)
    cw = w + pier if side else w + 2 * pier  # width of the centre arch part
    zf = depth / 2
    o = [arch(0, 0, 0, cw, cor, depth, w, h, color, FLOOD, .22, seg=10)]
    edges = [w / 2 + pier / 2]
    if side:
        x = (cw / 2 + half) / 2
        for s in (-1, 1):
            o.append(arch(s * x, 0, 0, half - cw / 2, cor, depth, sw, sh, color, FLOOD, .22, seg=8))
            for z in (zf + .15, -zf - .15):
                o += neon_arch(s * x, 0, z, sw + .3, sh + .15, .16, neon, 1.6, 6)
                # sculpted panel and roundels above the side passage
                o.append(box(s * x, sh + 1.0, z * 1.0, sw + 1.4, .5, .3, MARBLE, FLOOD, .7))
                for k in (-1, 1):
                    o.append(_p('torus', MARBLE, neon, .9, pos=[s * x + k * sw * .32, sh + (cor - sh) * .58, z], r=sw * .2,
                                tube=.16, axis='z', seg=12, sides=4))
        edges = [w / 2 + pier / 2, half - pier / 2]
    for z in (zf + .15, -zf - .15):
        o += neon_arch(0, 0, z, w + .6, h + .3, .36, neon, 2.4, 10)
        o.append(box(0, h + .1, z, 1.5, 1.7, .7, MARBLE, FLOOD, .9, top=1.25))  # keystone
    o += [box(0, cor, 0, half * 2 + 1.6, .9, depth + 1.6, color, FLOOD, .55),
          box(0, cor + .9, 0, half * 2 - .4, attic, depth - .4, color, FLOOD, .3),
          box(0, cor + .9 + attic, 0, half * 2 + .8, .7, depth + .8, color, FLOOD, .6)]
    if cols:
        for x in edges:
            for s in (-1, 1):
                for zs in (-1, 1):
                    zc = zs * (zf + .75)
                    o += [box(s * x, 0, zc, 1.7, cor * .2, 1.5, color, FLOOD, .3),
                          cyl(s * x, cor * .2, zc, .62, cor * .72, MARBLE, FLOOD, .55, top=.52, seg=8),
                          box(s * x, cor * .92, zc, 1.6, cor * .08, 1.6, MARBLE, FLOOD, .7),
                          box(s * x, cor + .9, zc * .97, 1.1, attic * .72, .9, MARBLE, FLOOD, .5, top=.7)]
    zt = zf + .1
    o.append(box(0, cor + .9 + attic * .14, 0, (w + pier) * .92, attic * .72, depth + .1, '#6E5F4A', FLOOD, .12))
    if word:
        o += neon_text(word[0], 0, cor + .9 + attic * .24, zt + .15, attic * .5, word[1])
    if plinth:
        x = (w / 2 + half) / 2
        for s in (-1, 1):
            o += [box(s * x, -plinth, 0, half - w / 2 + .6, plinth, depth + .8, STONE, FLOOD, .12),
                  box(s * x, -.55, 0, half - w / 2 + 1.0, .55, depth + 1.4, color, FLOOD, .4)]
            for z in (zf + .5, -zf - .5):
                o += neon_arch(s * x, -plinth, z, (half - w / 2) * .55, plinth * .72, .16, EMBER, 1.5, 6)
    return o


def spiral_column(ped, r, shaft, neon, turns=9, statue=GOLD):
    """Trajan / Marcus Aurelius: pedestal, shaft with a neon frieze, statue."""
    n = turns * 9
    pts = [((r + .12) * math.cos(2 * math.pi * i / 9), ped + 1.4 + (shaft - 2) * i / n,
            (r + .12) * math.sin(2 * math.pi * i / 9)) for i in range(n + 1)]
    t = ped + 1.2 + shaft
    return [box(0, 0, 0, r * 4.6, .8, r * 4.6, STONE, FLOOD, .2), box(0, .8, 0, r * 3.4, ped - .8, r * 3.4, TRAV, FLOOD, .35),
            box(0, ped, 0, r * 3.9, .5, r * 3.9, MARBLE, FLOOD, .7), cyl(0, ped + .5, 0, r * 1.35, .7, MARBLE, FLOOD, .6),
            cyl(0, ped + 1.2, 0, r, shaft, MARBLE, FLOOD, .5, top=r * .9, seg=14),
            *poly(pts, .26, neon, neon, 1.9),
            cyl(0, t, 0, r * .95, 1.0, MARBLE, FLOOD, .7, top=r * 1.5), box(0, t + 1, 0, r * 3.1, .7, r * 3.1, MARBLE, FLOOD, .8),
            cyl(0, t + 1.7, 0, r * .75, 2.4, STONE, FLOOD, .4), *figure(0, t + 4.1, 0, 4.6, BRONZE, statue, .9)]


def figure(x, y, z, h, color, e, g=1.0, arm=1):
    """Standing robed statue of height h, facing +z."""
    return [cyl(x, y, z, h * .15, h * .52, color, e, g * .7, top=h * .11, seg=7),
            box(x, y + h * .5, z, h * .27, h * .3, h * .16, color, e, g, top=.85),
            ball(x, y + h * .89, z, h * .075, color, e, g, seg=7, rings=4),
            beam((x + arm * h * .13, y + h * .76, z), (x + arm * h * .33, y + h * .92, z + h * .12), h * .06, color, e, g),
            beam((x - arm * h * .14, y + h * .77, z), (x - arm * h * .2, y + h * .5, z + h * .05), h * .06, color, e, g)]


def horse(x, y, z, s, color, e, g, rider=False, side=False):
    """Trotting horse facing +z (or +x), about 2.4 s long."""
    if side:
        turn = lambda v: [round(x + v[2] - z, 3), v[1], round(z - v[0] + x, 3)]
        return [dict(p, pos=turn(p['pos']), radii=p['radii'][::-1]) if 'pos' in p else dict(p, **{k: turn(p[k]) for k in ('from', 'to')})
                for p in horse(x, y, z, s, color, e, g)]
    o = [ball(x, y + 1.35 * s, z, [.38 * s, .42 * s, 1.0 * s], color, e, g, seg=8, rings=5),
         beam((x, y + 1.5 * s, z + .75 * s), (x, y + 2.25 * s, z + 1.2 * s), .36 * s, color, e, g),
         beam((x, y + 2.3 * s, z + 1.05 * s), (x, y + 1.95 * s, z + 1.65 * s), .26 * s, color, e, g),
         beam((x, y + 1.5 * s, z - .9 * s), (x, y + .8 * s, z - 1.35 * s), .16 * s, color, e, g)]
    for dx, dz, f in ((-.24, .6, .28), (.24, .6, 0), (-.24, -.65, 0), (.24, -.65, -.25)):
        o.append(beam((x + dx * s, y + 1.2 * s, z + dz * s), (x + dx * s, y + (.35 if f > 0 else 0) * s, z + (dz + f) * s),
                      .17 * s, color, e, g))
    if rider:
        o += [box(x, y + 1.75 * s, z, .42 * s, .8 * s, .34 * s, color, e, g, top=1.15),
              ball(x, y + 2.78 * s, z, .19 * s, color, e, g, seg=7, rings=4),
              box(x, y + 2.93 * s, z - .05 * s, .06 * s, .22 * s, .4 * s, color, e, g),  # crest
              beam((x - .23 * s, y + 1.75 * s, z), (x - .4 * s, y + 1.0 * s, z + .2 * s), .15 * s, color, e, g),
              beam((x + .23 * s, y + 1.75 * s, z), (x + .4 * s, y + 1.0 * s, z + .2 * s), .15 * s, color, e, g),
              beam((x + .26 * s, y + 2.4 * s, z), (x + .32 * s, y + 1.95 * s, z + .5 * s), .12 * s, color, e, g)]
    return o


def quadriga(x, y, z, s):
    """Four horses, chariot and a winged Victory in lit bronze."""
    o = []
    for i in range(4):
        o += horse(x + (i - 1.5) * 1.05 * s, y, z + 1.6 * s, s, BRONZE, GOLD, .75)
    o += [box(x, y + .6 * s, z - 1.0 * s, 1.7 * s, 1.0 * s, 1.1 * s, BRONZE, GOLD, .9),
          *figure(x, y + 1.3 * s, z - 1.0 * s, 3.2 * s, BRONZE, GOLD, 1.0)]
    for d in (-1, 1):
        o += [beam((x + d * .2 * s, y + 3.6 * s, z - 1.2 * s), (x + d * 1.7 * s, y + 5.3 * s, z - 1.9 * s), .42 * s, GOLD, GOLD, 1.5),
              beam((x + d * .2 * s, y + 3.2 * s, z - 1.2 * s), (x + d * 1.4 * s, y + 4.2 * s, z - 1.9 * s), .36 * s, GOLD, GOLD, 1.2)]
    return o


# ---------------------------------------------------------------- landmarks
def porta_del_popolo():
    """City gate: three arches, paired columns, attic with the star of the
    Chigi and two apostles."""
    o = triumph(15.4, 12.0, 15.6, 4.6, 7.0, 4.2, (5.2, 7.6), neon=PINK, color='#D8C7A8', cols=False, word=('VENI', CYAN))
    for s in (-1, 1):
        for zs in (-1, 1):
            z = zs * 4.4
            for x in (8.8, 10.7, 19.2):
                o += [box(s * x, 0, z, 1.5, 2.2, 1.5, STONE, FLOOD, .3), cyl(s * x, 2.2, z, .6, 12.2, '#B98A78', FLOOD, .5, top=.5, seg=8),
                      box(s * x, 14.4, z, 1.5, 1.2, 1.5, MARBLE, FLOOD, .7)]
            o += figure(s * 9.8, 4.0, z + zs * .9, 5.2, MARBLE, FLOOD, .8, arm=s)
        o += [beam((s * 8.5, 21.8, 0), (s * 3.6, 25.0, 0), 1.3, MARBLE, FLOOD, .8), row(box(s * 9.4, 21.8, 0, 1.4, 2.2, 3.2, TRAV, FLOOD, .4, top=.7), 4, [s * 3.6, 0, 0])]
    # garlanded crest: hills and an eight-pointed star
    for x, y in ((-1.9, 22.0), (0, 22.0), (1.9, 22.0), (-.95, 23.5), (.95, 23.5), (0, 25.0)):
        o.append(ball(x, y, 0, [1.05, 1.7, .9], MARBLE, FLOOD, .9, seg=8, rings=4, half=True))
    for a in range(4):
        c, s = math.cos(math.pi * a / 4) * 2.1, math.sin(math.pi * a / 4) * 2.1
        o.append(beam((-c, 29 - s, 0), (c, 29 + s, 0), .34, GOLD, GOLD, 2.6))
    return o


def obelisco():
    o = [cyl(0, 0, 0, 7.6, .5, STONE, CYAN, .15, seg=20), cyl(0, .5, 0, 6.6, .5, TRAV, FLOOD, .25, seg=20),
         cyl(0, 1.0, 0, 5.6, .5, TRAV, FLOOD, .3, seg=20),
         box(0, 1.5, 0, 4.6, 5.6, 4.6, TRAV, FLOOD, .4, top=.9), box(0, 7.1, 0, 4.6, .6, 4.6, MARBLE, FLOOD, .7),
         box(0, 7.7, 0, 3.0, 23.0, 3.0, '#D08A6A', '#FF9E6B', .55, top=.64),
         box(0, 30.7, 0, 1.92, 2.0, 1.92, '#D08A6A', GOLD, 1.0, top=.05)]
    # hieroglyph columns glowing on the four faces
    for k, (dx, dz) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        for i in range(9):
            y = 9.5 + i * 2.3
            r = 1.5 - (1.5 - .97) * (y - 7.7) / 23 + .02
            w = (.9, .5, 1.1, .7)[(i + k) % 4]
            o.append(box(dx * r, y, dz * r, .12 if dx else w, (1.5, .9, 1.3)[(i + 2 * k) % 3], .12 if dz else w, PINK, PINK, 1.7))
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * 3.9, sz * 3.9
            o += [cyl(x, 0, z, 2.0, 1.0, STONE, CYAN, 1.2, seg=12), box(x * .86, 1.5, z * .86, 2.6, 1.5, 2.6, TRAV, FLOOD, .4, top=.8, yaw=45),
                  box(x * .86, 3.0, z * .86, 1.1, 1.0, 2.4, MARBLE, FLOOD, .9, yaw=45 * sx * sz),
                  ball(x * 1.0, 4.0, z * 1.0, .62, MARBLE, FLOOD, .9, seg=7, rings=4),
                  beam((x * 1.05, 3.7, z * 1.05), (x * 1.4, 1.0, z * 1.4), .22, CYAN, CYAN, 2.2)]
    o += [box(0, 32.7, 0, .28, 3.2, .28, GOLD, GOLD, 2.4), box(0, 34.4, 0, 1.7, .28, .28, GOLD, GOLD, 2.4)]
    return o


def chiesa_gemella(sides, side):
    """One of the twin churches: porch with pediment, dome, bell tower."""
    o = [box(0, 0, -15, 23, 15, 26, '#C99F7C', FLOOD, .2), box(0, 15, -15, 24, 1.2, 27, TRAV, FLOOD, .55)]
    o += temple(15.5, 10.6, 8, 4, color=TRAV, z=4.2, base=1.4)
    o += [box(0, 1.4, -1.9, 3.2, 7, .4, DARK, LIT, 2.0), row(box(-9.6, 3.5, -1.8, 1.8, 4.2, .4, DARK, AMBER, 1.6), 2, [19.2, 0, 0])]
    o += dome(0, 16.2, -15, 9.4, 7.2, color='#7E8FA6', ribs=sides, squash=.98, seg=16)
    x = side * 9.6  # small campanile on the outer corner
    o += [box(x, 16.2, -25, 4, 8, 4, TRAV, FLOOD, .3), box(x, 18.4, -25, 4.2, 3.4, 1.8, DARK, LIT, 1.6), box(x, 18.4, -25, 1.8, 3.4, 4.2, DARK, LIT, 1.6),
          ball(x, 24.2, -25, [2.0, 2.4, 2.0], '#7E8FA6', COOL, .4, half=True, rings=4), box(x, 26.4, -25, .2, 2, .2, GOLD, GOLD, 2)]
    return o


def san_carlo():
    """San Carlo al Corso: giant order facade and one of Rome's tallest domes."""
    o = [box(0, 0, -34, 24, 27, 68, '#C99F7C', FLOOD, .16), gable(0, 27, -34, 25, 5, 68, TERRA, FLOOD, .1),
         box(0, 0, -62, 46, 25, 22, '#C99F7C', FLOOD, .16)]
    o += temple(23, 21, 3.4, 4, color=TRAV, z=1.0, base=1.6)
    o += [box(0, 1.6, -.9, 3.8, 8.6, .5, DARK, LIT, 2.0), box(0, 13.4, -.9, 4.4, 6.0, .5, DARK, AMBER, 1.8),
          row(box(-8, 1.6, -.9, 2.4, 6, .5, DARK, AMBER, 1.5), 2, [16, 0, 0])]
    return o + dome(0, 25, -62, 11.5, 17, color='#86B3A6', e='#8DF0D0', ribs=12, squash=1.12, seg=20)


def arco_portogallo():
    """The Arco di Portogallo, pulled down in 1662 so the Corso horse races
    could pass: back as a hologram."""
    k = dict(alpha=.24)
    o = [arch(0, 0, 0, 21.4, 14.4, 5, 15.4, 12.2, CYAN, CYAN, .55, seg=10, **k), box(0, 14.4, 0, 21.4, 4.0, 5, VIOLET, VIOLET, .55, **k)]
    for z in (2.6, -2.6):
        o += neon_arch(0, 0, z, 15.6, 12.3, .3, CYAN, 2.6, 12)
        o += poly([(-10.7, 0, z), (-10.7, 18.4, z), (10.7, 18.4, z), (10.7, 0, z)], .24, PINK, PINK, 2.4)
        o += poly([(-10.7, 14.4, z), (10.7, 14.4, z)], .24, PINK, PINK, 2.4)
        for s in (-1, 1):
            o += [cyl(s * 9.3, 0, z * 1.25, .55, 13.4, CYAN, CYAN, .7, seg=8, alpha=.45),
                  *poly([(s * 8.3, 4.2, z), (s * 10.2, 4.2, z), (s * 10.2, 9.4, z), (s * 8.3, 9.4, z), (s * 8.3, 4.2, z)], .12, GOLD, GOLD, 2.0)]
    for x in (-10.7, 10.7):
        for y in (0, 14.4, 18.4):
            o.append(beam((x, max(y, .1), -2.6), (x, max(y, .1), 2.6), .2, PINK, PINK, 2.2))
    return o + [p for x, c in ((-7, CYAN), (0, PINK), (7, GOLD)) for p in horse(x, 18.5, 0, 2.3, c, c, 1.9, side=True)]


def luminarie(n, step):
    """Tricolour light garlands strung across the Corso (hung above the run)."""
    pts = [(-10.4 + 20.8 * i / 12, 10.2 + 4.2 * (abs(i - 6) / 6) ** 2, 0) for i in range(13)]
    o = []
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        c = (ROSSO, BIANCO, VERDE)[i // 4]
        o.append(row(beam(a, b, .16, c, c, 2.2), n, [0, 0, step]))
    for i in range(1, 12):
        c = (ROSSO, BIANCO, VERDE)[min(2, i // 4)]
        o.append(row(box(round(pts[i][0], 2), round(pts[i][1] - .75 - .35 * (i % 2), 2), 0, .36, .5, .36, c, c, 2.2, top=.55, yaw=45), n, [0, 0, step]))
    return [dict(p, pos=[p['pos'][0], p['pos'][1], -(n - 1) * step / 2]) if 'pos' in p else
            dict(p, **{k: [p[k][0], p[k][1], -(n - 1) * step / 2] for k in ('from', 'to')}) for p in o]


def vittoriano():
    """Altare della Patria: stairs, equestrian bronze, colonnade lit in the
    tricolour, two temple wings carrying the quadrigas."""
    W = '#ECEAE4'
    f = lambda g: dict(e='#DDE6FF', g=g)
    o = [box(0, 0, -22, 122, 9, 62, W, **f(.28)), box(0, 9, -26, 112, 12, 52, W, **f(.34)), box(0, 21, -34, 98, 14, 34, W, **f(.4)),
         box(0, 8.6, -22, 123.4, .8, 63.4, W, **f(.75)), box(0, 20.4, -26, 113.4, .9, 53.4, W, **f(.75)), box(0, 34.4, -34, 100, 1, 36, W, **f(.85))]
    for i in range(9):  # great staircase
        o.append(box(0, 0, 9 + 13.5 - i * 1.5 + 1.5, 36 - i * .8, 1.0 + i, 2.2 if i else 3, W, LIT if i % 2 else '#DDE6FF', .55 if i % 2 else .3))
    for s in (-1, 1):  # flanking groups and fountains of the two seas
        o += [box(s * 23, 0, 16, 7, 6.5, 14, W, **f(.4)), *figure(s * 23, 6.5, 20, 6, BRONZE, GOLD, 1.0, arm=s),
              cyl(s * 42, 0, 12, 7.5, 1.6, W, CYAN, .5, seg=16), cyl(s * 42, 1.6, 12, 6.6, .2, CYAN, CYAN, 1.7, seg=16),
              box(s * 20, 21, -3, 3.4, 3, 3.4, W, **f(.5)), ball(s * 20, 24.6, -3, [1.1, 2.0, 1.1], EMBER, EMBER, 2.8, seg=7, rings=5),
              row(box(s * 34, 10.4, .2, 3.4, 6.4, .5, DARK, AMBER, 1.2), 3, [s * 8.4, 0, 0]),
              row(box(s * 34, 23.4, -16.8, 3.0, 7.4, .5, DARK, AMBER, 1.2), 2, [s * 8.4, 0, 0])]
        for k, c in enumerate(BANDIERA):  # flags
            o.append(box(s * 30 + (k - 1) * 3.0, 31.6, 6, 3.0, 6.2, .25, c, c, 1.4))
        o += [cyl(s * 30 - 4.7, 9, 6, .28, 30, MARBLE, FLOOD, .8, seg=6), ball(s * 30 - 4.7, 39.4, 6, .7, GOLD, GOLD, 2, seg=6, rings=4)]
    # altar relief, goddess Roma
    o += [box(0, 9.6, .3, 40, 9.4, .7, '#F4EFE2', LIT, .8), box(0, 10, .8, 5, 8.4, .6, GOLD, GOLD, 1.5, top=.8), *figure(0, 10.4, 1.6, 6.6, MARBLE, BIANCO, 1.4)]
    # Vittorio Emanuele II
    o += [box(0, 21, -8, 8, 12.5, 15, W, **f(.6)), box(0, 33.5, -8, 9, .8, 16, W, **f(.9)), *horse(0, 34.3, -9, 5.0, '#C08B3A', GOLD, 1.05, rider=True)]
    # concave colonnade, tricolour behind the columns
    zc = lambda x: -39 - 5.0 * (1 - (x / 34) ** 2)
    for k, c in enumerate(BANDIERA):
        for j in range(3):
            x = -26.6 + (k * 3 + j) * 6.65
            o.append(box(x, 35.4, zc(x) - 5, 6.8, 16.2, .6, c, c, 1.2))
    for i in range(16):
        x = -33 + i * 4.4
        o += [cyl(x, 35.4, zc(x), 1.05, 15.6, W, '#FFF3DC', .65, top=.9, seg=8), box(x, 51, zc(x), 2.4, 1.2, 2.4, W, **f(.9))]
    for i in range(11):
        x = -30.5 + i * 6.1
        o += [box(x, 52.2, zc(x) - 2.4, 6.6, 3.4, 8.6, W, **f(.55)), box(x, 55.6, zc(x) - 2.4, 6.9, 1, 10, W, **f(.95)),
              box(x, 56.6, zc(x) - 3, 6.4, 5.2, 6.5, W, **f(.45)), *figure(x, 56.6, zc(x) + 1.7, 5.4, W, '#FFF3DC', .7)[:3]]
    for s in (-1, 1):  # propylaea
        o += [box(s * 43, 35.4, -44, 17, 17, 14, W, **f(.4)), box(s * 43, 35.4, -36.6, 12, 14, .5, DARK, BANDIERA[0 if s < 0 else 2], 1.2)]
        o += [dict(p, pos=[p['pos'][0] + s * 43, p['pos'][1], p['pos'][2]]) for p in temple(17.5, 15.6, 13, 4, color=W, cols=W, base=.6, inner=AMBER, z=-30, y=34.8)[1:] if p['shape'] != 'box' or p['size'][1] < 10]
        o += [box(s * 43, 57.6, -40, 15, 5.0, 12, W, **f(.5)), *quadriga(s * 43, 62.6, -39, 2.5)]
    return o


def colosseo():
    """Real layout: the full four-storey ring survives on the north side and
    ends in a sloping brick buttress; the south shows the inner arcades."""
    A0, A1, N = 142.5, 345.0, 45  # outer ring, 4.5 degrees per bay
    RX, RZ = 94.0, 78.0
    o = []
    ao = lambda dr=0.0: dict(n=N, r=RX + dr, rz=RZ + dr, **{'from': A0 + 2.25, 'to': A1 + 2.25})
    y = 0.0
    for h, oh, c, g in ((11.0, 7.6, FORNICI[0], 1.5), (12.0, 7.9, FORNICI[1], 1.5), (11.6, 7.6, FORNICI[2], 1.5)):
        o += [arch(0, y, 0, 7.45, h, 2.6, 4.5, oh, TRAV, FLOOD, .3, seg=6, around=ao()),
              _p('box', TRAV, FLOOD, .55, pos=[3.6, y + h * .46, 1.6], size=[1.0, h * .9, .9], around=ao()),  # half columns
              _p('box', MARBLE, FLOOD, .8, pos=[0, y + h - .45, 1.0], size=[7.6, .9, 2.6], around=ao()),
              _p('box', DARK, c, g, pos=[0, y + h * .46, 0], size=[7.0, h * .86, .4], around=ao(-3.4))]
        y += h
    o += [_p('box', TRAV, FLOOD, .34, pos=[0, y + 6.6, 0], size=[7.45, 13.2, 2.4], around=ao()),  # attic
          _p('box', TRAV, FLOOD, .5, pos=[3.6, y + 6.4, 1.4], size=[.8, 12.6, .5], around=ao()),
          _p('box', MARBLE, FLOOD, .95, pos=[0, y + 13.2, .7], size=[7.6, 1.0, 3.2], around=ao()),
          _p('box', DARK, GOLD, 2.2, pos=[0, y + 5.2, 1.25], size=[1.7, 2.2, .3],
             around=dict(ao(), n=23, **{'to': A0 + 2.25 + 9 * 23}))]
    # brick buttresses closing both broken ends
    for a, d in ((A0, -1), (A1, 1)):
        for i in range(7):
            h = 47 - i * 6.2
            t = a + d * (1.0 + 1.75 * i)
            o.append(_p('box', BRICK, EMBER, .3, pos=[0, h / 2, -.4], size=[3.1, h, 3.6], around=dict(n=1, r=RX, rz=RZ, **{'from': t, 'to': t + 1})))
            o.append(_p('box', TRAV, GOLD, 1.3, pos=[0, h + .2, -.4], size=[3.1, .4, 3.8], around=dict(n=1, r=RX, rz=RZ, **{'from': t, 'to': t + 1})))
    # inner arcades, whole ellipse
    ai = lambda dr=0.0, n=76: dict(n=n, r=80.0 + dr, rz=64.0 + dr)
    for y0, h, oh, c, g in ((0, 11.0, 7.6, FORNICI[0], 1.4), (11.0, 12.0, 8.0, FORNICI[1], 1.4)):
        o += [arch(0, y0, 0, 6.7, h, 2.4, 4.2, oh, TRAV, FLOOD, .3, seg=6, around=ai()),
              _p('box', DARK, c, g, pos=[0, y0 + h * .45, 0], size=[6.0, h * .84, .4], around=ai(-3.0))]
    o.append(_p('box', TRAV, FLOOD, .6, pos=[0, 23.3, .3], size=[6.8, .7, 3.0], around=ai()))
    for t0, n, h in ((20, 9, 6.0), (62, 7, 3.4), (100, 9, 7.0)):  # ragged third storey
        o.append(_p('box', BRICK, FLOOD, .25, pos=[0, 23.6 + h / 2, -.4], size=[5.6, h, 1.8],
                    around=dict(n=n, r=80.0, rz=64.0, **{'from': t0, 'to': t0 + 4.7 * n})))
    o.append(cyl(0, 0, 0, 50, 3.0, '#6B4A35', AMBER, .8, seg=24, stretch=[1.0, .72]))
    return o


def colosso():
    """Nero's bronze Colossus, the statue that gave the Colosseum its name:
    a gold hologram with a crown of sun rays on its real plinth."""
    k = dict(alpha=.5)
    G = GOLD
    o = [box(0, 0, 0, 15, 5, 13, BRICK, EMBER, .3), box(0, 5, 0, 13, .8, 11, TRAV, GOLD, 1.2)]
    for s in (-1, 1):
        o += [_p('cylinder', G, G, .9, pos=[s * 1.6, 5.8, .3 * s], rBottom=.95, rTop=1.35, height=12.4, seg=8, **k)]
    o += [_p('box', G, G, .9, pos=[0, 23.0, 0], size=[6.4, 10.0, 3.4], top=1.18, **k), _p('box', G, G, 1.2, pos=[0, 18.2, 0], size=[6.6, 2.2, 3.7], **k),
          cyl(0, 28.0, 0, .9, 1.6, G, G, 1.0, seg=8, **k), ball(0, 31.0, 0, [1.7, 2.1, 1.8], G, G, 1.1, seg=10, rings=6, **k)]
    o += [beam((3.9, 26.6, 0), (6.4, 20.6, 1.4), 1.5, G, G, .9, **k), beam((6.4, 20.6, 1.4), (6.6, 15.4, 3.6), 1.2, G, G, .9, **k),
          beam((-3.9, 26.6, 0), (-7.2, 22.6, 1.0), 1.5, G, G, .9, **k), beam((-7.2, 22.6, 1.0), (-6.6, 23.0, 5.6), 1.2, G, G, .9, **k),
          ball(-6.6, 24.9, 6.2, 1.5, CYAN, CYAN, 1.8, seg=10, rings=6), box(6.6, 5.8, 3.8, .7, 10.6, .7, EMBER, EMBER, 1.8)]  # globe, rudder
    for i in range(7):
        a = math.radians(-78 + 26 * i)
        o.append(beam((1.9 * math.sin(a), 31.4 + 1.9 * math.cos(a), 0), (5.6 * math.sin(a), 31.4 + 5.6 * math.cos(a), 0), .34, GOLD, GOLD, 2.8))
    return o


def massenzio():
    """Basilica of Maxentius: the three coffered barrel vaults."""
    o = []
    for x in (-25.5, 0, 25.5):
        o += [arch(x, 0, 0, 25.5, 28, 18, 20.4, 24.4, BRICK, EMBER, .22, seg=12), box(x, 0, -9.2, 21, 25, .8, '#6E3B28', EMBER, .75)]
        o += neon_arch(x, 0, 9.2, 20.6, 24.5, .35, AMBER, 1.9, 12)
        for z in (4.5, 0, -4.5):  # coffer bands
            r = 9.7
            o += poly([(x - r * math.cos(math.pi * i / 10), 14.4 + r * math.sin(math.pi * i / 10), z) for i in range(11)], .5, EMBER, EMBER, 1.1)
        for y in (4, 12.5):
            o.append(row(box(x - 6, y, -8.7, 3.0, 5.2, .4, DARK, GOLD, 1.7), 3, [6, 0, 0]))
    return o + [box(0, 28, 0, 77, 1.4, 19, BRICK, EMBER, .2)]


def domus_tiberiana():
    """Substructure arcades on the Palatine slope."""
    o = [box(0, 0, -7, 96, 24, 10, '#7C4630', EMBER, .1), box(0, 24, -9, 97, 1, 13, '#4C6B45', VERDE, .15)]
    for y, h, c in ((0, 12.5, FORNICI[1]), (12.5, 11.5, FORNICI[0])):
        o += [row(arch(-44, y, 0, 8, h, 4, 5.6, h - 2.6, BRICK, EMBER, .22, seg=6), 12, [8, 0, 0]),
              row(box(-44, y, -1.6, 5.8, h - 2.6, .4, DARK, c, 1.15), 12, [8, 0, 0])]
    return o


def rovina(n, dx, h, r, entab=True, base=3.0, c=MARBLE):
    """A few surviving columns with a broken entablature."""
    L = dx * (n - 1)
    o = [box(0, 0, 0, L + 5, base, 5.5, STONE, FLOOD, .2), row(cyl(-L / 2, base, 0, r, h, c, FLOOD, .65, top=r * .86, seg=9), n, [dx, 0, 0]),
         row(box(-L / 2, base + h, 0, r * 2.7, 1.3, r * 2.7, c, FLOOD, .95), n, [dx, 0, 0])]
    if entab:
        o += [box(0, base + h + 1.3, 0, L + r * 3, 2.2, r * 2.7, c, FLOOD, .6), box(-L * .12, base + h + 3.5, 0, L * .7, .7, r * 3.2, c, FLOOD, .8)]
    return o


def saturno():
    o = rovina(6, 4.1, 11.2, .72, base=5.5, c='#CFC2B4')
    for x in (-10.25, 10.25):
        o += [cyl(x, 5.5, -4.2, .72, 11.2, '#CFC2B4', FLOOD, .65, seg=9), box(x, 16.7, -3, 1.9, 3.5, 6, MARBLE, FLOOD, .6)]
    return o + [box(0, 0, -5, 25.5, 5.5, 12, STONE, FLOOD, .2), box(0, 17.4, 1.15, 17, 1.0, .2, GOLD, GOLD, 1.5)]


def curia():
    """The Senate house: plain brick hall with three windows."""
    o = [box(0, 0, 0, 19, 19, 26, BRICK, EMBER, .25), gable(0, 19, 0, 20.4, 5.2, 27, '#B9664A', EMBER, .25), box(0, 0, 0, 21, 1.2, 28, STONE, FLOOD, .3),
         box(0, 1.2, 13.1, 4, 7.4, .4, BRONZE, VERDE, .9), box(0, 9.0, 13.1, 14, .5, .5, TRAV, FLOOD, .7)]
    return o + [row(box(-5, 11.2, 13.1, 2.8, 4.8, .4, DARK, AMBER, 1.8), 3, [5, 0, 0])]


def luca_martina():
    return [box(0, 0, 0, 24, 17, 28, TRAV, FLOOD, .22), box(0, 17, 0, 25, 1.2, 29, TRAV, FLOOD, .6), *dome(0, 18, 0, 8.0, 7.5, color='#9FB2C6', ribs=8, squash=1.12)]


def vesta():
    o = [cyl(0, 0, 0, 7.2, 1.8, STONE, FLOOD, .3, seg=18), cyl(0, 1.8, 0, 3.4, 8.4, MARBLE, AMBER, 1.0, seg=14)]
    o += [_p('cylinder', MARBLE, FLOOD, .7, pos=[0, 1.8, 0], r=.42, height=8.4, seg=7, around=dict(n=9, r=5.6, **{'from': 150, 'to': 390})),
          _p('box', MARBLE, FLOOD, .8, pos=[0, 10.9, 0], size=[3.9, 1.5, 1.1], around=dict(n=9, r=5.6, **{'from': 150, 'to': 390}))]
    return o + [ball(0, 10.8, 0, [1.5, 2.8, 1.5], EMBER, EMBER, 2.8, seg=8, rings=6)]


def chiese_traiane():
    """The two domed churches beside Trajan's Column (local x = along them)."""
    o = []
    for x, c, e in ((-26, '#9FB2C6', COOL), (26, '#86B3A6', '#8DF0D0')):
        o += [box(x, 0, 0, 24, 18, 24, '#B9775A' if x < 0 else TRAV, FLOOD, .22), box(x, 18, 0, 25, 1.2, 25, TRAV, FLOOD, .6),
              row(box(x - 7, 9.5, 12.1, 2.2, 5, .3, DARK, AMBER, 1.6), 3, [7, 0, 0]), box(x, 0, 12.1, 3.2, 7, .4, DARK, LIT, 1.9)]
        o += dome(x, 19.2, 0, 9.2, 6.5, color=c, e=e, ribs=8, squash=1.12)
    return o


def pino(x, z, h, r, u):
    """Umbrella pine: bare leaning trunk, flat wide crown."""
    t = '#4A3324'
    lx, lz = (u - .5) * 1.8, ((u * 7) % 1 - .5) * 1.8
    c = ('#2F7A4C', '#2A6B4A', '#3A8A50')[int(u * 2.99)]
    X, Z = round(x + lx, 1), round(z + lz, 1)
    y = round(h * .74, 1)
    return [beam((x, 0, z), (X, y, Z), .75, t), beam((X, y - 1.5, Z), (X + r * .55, y + 1.0, Z), .3, t), beam((X, y - 1.5, Z), (X - r * .5, y + 1.0, Z + r * .3), .3, t),
            ball(X, y, Z, [r, h * .24, r], c, '#2BFF9A', .16, seg=9, rings=3, half=True), cyl(X, y - .5, Z, r * .8, .55, '#1F5238', VERDE, .1, top=r, seg=9)]


# ----------------------------------------------------------------- vehicles
def wheels(w, zs, r, t=.24):
    o = []
    for z in zs:
        for s in (-1, 1):
            o += [ball(s * (w / 2 - t * .45), r, z, [t * .55, r, r], '#15161C', seg=10, rings=6),
                  ball(s * (w / 2 - t * .1), r, z, [t * .3, r * .5, r * .5], '#C9CED8', COOL, .35, seg=8, rings=4)]
    return o


def lamps(w, y, zf, zr, r=.15, dx=None):
    x = dx or w / 2 - .28
    return [ball(s * x, y, zf, [r, r, .08], '#FFF7DC', '#FFF1C2', 2.6, seg=8, rings=4) for s in (-1, 1)] + \
        [box(s * x, y - .09, zr, .26, .2, .08, ROSSO, ROSSO, 2.4) for s in (-1, 1)]


def utilitaria(body, trim=CYAN):
    """Tiny round 1960s runabout."""
    glass = dict(color='#1B2636', e='#6FB7D8', g=.35)
    o = [box(0, .32, 0, 1.42, .5, 3.0, body, body, .18), box(0, .5, 1.12, 1.28, .34, .85, body, body, .2, top=.86),
         ball(0, .72, 1.12, [.6, .22, .52], body, body, .2, rings=4, half=True), ball(0, .74, -1.02, [.62, .3, .5], body, body, .2, rings=4, half=True),
         box(0, .82, -.12, 1.32, .56, 1.75, **glass, top=.78), box(0, 1.35, -.12, 1.08, .09, 1.44, body, body, .3, top=.9),
         box(0, .3, 1.55, 1.3, .13, .12, '#D9DEE8', COOL, .6), box(0, .3, -1.55, 1.3, .13, .12, '#D9DEE8', COOL, .6),
         box(0, .16, 0, 1.1, .05, 2.6, trim, trim, 2.0)]
    return o + wheels(1.42, (.98, -.98), .27, .2) + lamps(1.42, .72, 1.6, -1.5, .15)


def motorino(body):
    """Scooter with rider, helmet and a pizza box."""
    o = [box(0, .28, -.05, .34, .1, 1.0, body, body, .4), box(0, .3, .5, .52, .75, .12, body, body, .5, top=.75),
         ball(0, .55, -.5, [.27, .3, .5], body, body, .45, rings=5), box(0, .84, -.42, .28, .1, .72, DARK),
         beam((0, .3, .68), (0, 1.12, .44), .1, '#C9CED8'), beam((-.34, 1.12, .42), (.34, 1.12, .42), .07, '#20232B'),
         ball(0, 1.02, .52, [.13, .13, .08], '#FFF7DC', '#FFF1C2', 2.8, seg=8, rings=4), box(0, .72, -.99, .22, .1, .06, ROSSO, ROSSO, 2.6),
         ball(0, .24, .72, [.07, .24, .24], '#15161C', seg=10, rings=6), ball(0, .24, -.62, [.08, .24, .24], '#15161C', seg=10, rings=6),
         box(0, .92, -.32, .42, .6, .28, '#3B4C7A', VIOLET, .3, top=1.15), ball(0, 1.72, -.28, .17, GOLD, GOLD, 1.0, seg=8, rings=6),
         beam((-.2, 1.4, -.28), (-.28, 1.14, .36), .11, '#3B4C7A', VIOLET, .3), beam((.2, 1.4, -.28), (.28, 1.14, .36), .11, '#3B4C7A', VIOLET, .3),
         beam((-.14, .95, -.3), (-.17, .4, .12), .14, '#22283A'), beam((.14, .95, -.3), (.17, .4, .12), .14, '#22283A'),
         box(0, .94, -.86, .5, .42, .46, EMBER, EMBER, .9)]
    return o


def taxi_bianco():
    glass = dict(color='#1B2636', e='#6FB7D8', g=.35)
    W = '#EEF1F5'
    o = [box(0, .36, 0, 1.8, .55, 4.3, W, COOL, .22), box(0, .9, -.2, 1.62, .58, 2.4, **glass, top=.8), box(0, 1.46, -.2, 1.3, .06, 1.9, W, COOL, .3),
         box(0, 1.52, -.1, .74, .24, .28, GOLD, GOLD, 2.6), box(0, .62, 0, 1.83, .1, 3.0, ROSSO, ROSSO, .9),
         box(0, .34, 2.14, 1.6, .2, .1, '#2A2F3A'), box(0, .34, -2.14, 1.6, .2, .1, '#2A2F3A')]
    return o + wheels(1.8, (1.32, -1.32), .33) + lamps(1.8, .72, 2.17, -2.17, .16)


def treruote():
    """Three-wheeled gelato van."""
    o = [box(0, .4, .95, 1.2, 1.15, .95, '#7FD6C2', '#7FFFE0', .3, top=.88), box(0, 1.02, 1.36, 1.0, .46, .16, '#1B2636', '#6FB7D8', .5),
         box(0, .42, -.45, 1.4, .22, 1.95, '#4C5361'), box(0, .64, -.45, 1.4, .82, 1.9, '#F6E7D0', LIT, .4),
         box(.72, .95, -.45, .05, .42, 1.5, PINK, PINK, 1.9), box(-.72, .95, -.45, .05, .42, 1.5, PINK, PINK, 1.9)]
    for x in (-.45, 0, .45):  # striped awning, then a giant neon cone
        o.append(box(x, 1.46, -.45, .24, .08, 2.1, ROSSO, ROSSO, .8))
    o += [cyl(0, 1.5, -.5, .06, .62, '#C98A4A', AMBER, 1.2, top=.27, seg=8), ball(0, 2.2, -.5, .31, PINK, PINK, 1.5, seg=8, rings=5),
          ball(0, 2.5, -.5, .24, VERDE, VERDE, 1.5, seg=8, rings=5), ball(0, 2.72, -.5, .17, BIANCO, BIANCO, 1.6, seg=8, rings=5),
          ball(0, .26, 1.15, [.1, .26, .26], '#15161C', seg=10, rings=6), ball(0, .8, 1.46, [.14, .14, .07], '#FFF7DC', '#FFF1C2', 2.8, seg=8, rings=4)]
    return o + wheels(1.4, (-.75,), .28, .2) + [box(s * .55, .5, -1.44, .22, .16, .06, ROSSO, ROSSO, 2.4) for s in (-1, 1)]


def autobus():
    """City bus in Pompeian red and grey."""
    R = '#B4322F'
    o = [box(0, .38, 0, 2.5, 1.0, 9.6, R, ROSSO, .22), box(0, 1.38, 0, 2.46, 1.22, 9.5, '#1B2636', LIT, .75), box(0, 2.6, 0, 2.5, .42, 9.6, '#C9CED8', COOL, .25),
         box(0, 1.34, 0, 2.54, .09, 9.6, GOLD, GOLD, 1.5), box(0, 2.58, 4.82, 1.9, .34, .06, AMBER, AMBER, 2.4), box(0, 2.58, -4.82, .8, .34, .06, AMBER, AMBER, 2.2),
         box(0, 1.42, 4.8, 2.2, 1.08, .06, '#22344C', '#6FB7D8', .6)]
    for s in (-1, 1):
        o.append(row(box(s * 1.24, 1.38, -3.9, .06, 1.22, .16, R), 7, [0, 0, 1.3]))
    return o + wheels(2.5, (3.1, -2.9), .46, .3) + lamps(2.5, .72, 4.84, -4.84, .17)


def tram():
    """Vintage two-tone green tram, flat roof at 3.2 m."""
    G, L = '#1F6B47', '#BFE3B4'
    nose = lambda w, d, c=.75: [[-w, -d + c], [-w * .72, -d], [w * .72, -d], [w, -d + c], [w, d - c], [w * .72, d], [-w * .72, d], [-w, d - c]]
    pr = lambda w, d, y0, y1, c, e, g: _p('prism', c, e, g, points=nose(w, d), y0=y0, y1=y1)
    o = [pr(1.3, 6.95, .42, 1.42, G, VERDE, .2), pr(1.27, 6.9, 1.42, 2.52, '#3A2E1E', '#FFA83C', .72), pr(1.3, 6.95, 2.52, 2.98, L, LIT, .3),
         pr(1.22, 6.8, 2.98, 3.2, '#5C6B66', COOL, .15), pr(1.325, 7.0, 1.36, 1.46, GOLD, GOLD, 1.3), pr(1.32, 6.98, 2.94, 3.0, VERDE, VERDE, 2.0),
         box(0, .16, 3.6, 1.9, .3, 2.8, '#20232B'), box(0, .16, -3.6, 1.9, .3, 2.8, '#20232B')]
    for s in (-1, 1):
        o.append(row(box(s * 1.27, 1.42, -5.6, .08, 1.1, .2, G, VERDE, .15), 9, [0, 0, 1.4]))
        o.append(row(box(s * 1.27, 1.42, -4.9, .05, 1.1, .07, '#14382A'), 8, [0, 0, 1.4]))
        o.append(box(s * 1.275, 2.16, 0, .05, .07, 12.4, '#14382A'))
        o.append(row(ball(s * 1.262, 1.62, -5.2, [.03, .26, .2], '#3A2415', seg=7, rings=4), 9, [0, 0, 1.31]))  # passengers
        o.append(row(box(s * 1.31, .55, -4.9, .05, 1.8, .95, '#174F35', VERDE, .25), 3, [0, 0, 4.9]))
        for z in (2.7, 4.5, -2.7, -4.5):
            o.append(ball(s * .82, .36, z, [.09, .36, .36], '#8A93A3', COOL, .3, seg=10, rings=6))
        z = s * 6.98
        o += [box(0, 2.55, z, 1.5, .36, .1, AMBER, AMBER, 2.4), ball(0, 1.02, z, [.24, .24, .1], '#FFF7DC', '#FFF1C2' if s > 0 else ROSSO, 2.8, seg=10, rings=5),
              box(0, .42, z, 1.5, .24, .14, ROSSO, ROSSO, .8), box(-.55, 1.46, z - s * .02, .08, 1.02, .1, G), box(.55, 1.46, z - s * .02, .08, 1.02, .1, G)]
    return o


# ------------------------------------------------------------------ geometry
def LL(x, z):
    return ORIGIN[0] - z / PROJ.mlat, ORIGIN[1] + x / PROJ.mlon


def curve(*knots, step=12.0):
    """Smooth curve through (x, z, heading): heading in degrees from east
    towards south. Returns (lat, lon) via points."""
    out = []
    for (x0, z0, a0), (x1, z1, a1) in zip(knots, knots[1:]):
        L = math.hypot(x1 - x0, z1 - z0)
        t0 = [L * math.cos(math.radians(a0)), L * math.sin(math.radians(a0))]
        t1 = [L * math.cos(math.radians(a1)), L * math.sin(math.radians(a1))]
        n = max(1, round(L / step))
        for i in range(n + (knots[-1] == (x1, z1, a1))):
            s = i / n
            h = (2 * s ** 3 - 3 * s ** 2 + 1, s ** 3 - 2 * s ** 2 + s, 3 * s ** 2 - 2 * s ** 3, s ** 3 - s ** 2)
            out.append(LL(h[0] * x0 + h[1] * t0[0] + h[2] * x1 + h[3] * t1[0], h[0] * z0 + h[1] * t0[1] + h[2] * z1 + h[3] * t1[1]))
    return out


def around_obelisk():
    """From the gate to the Corso, swinging about 20 m west of the obelisk that
    stands exactly on the axis."""
    a, b = (57.0, 201.0), (113.0, 378.0)
    L = math.dist(a, b)
    n = 16
    return [LL(a[0] + (b[0] - a[0]) * i / n - 25.0 * math.sin(math.pi * i / n) ** 2 * (b[1] - a[1]) / L,
               a[1] + (b[1] - a[1]) * i / n + 25.0 * math.sin(math.pi * i / n) ** 2 * (b[0] - a[0]) / L) for i in range(n + 1)]


def in_forum(x, z):
    return 765 < x < 1330 and z > max(2232, 2380 + (x - 1250) * .62)


def heights(t, area, u, x, z):
    """Roman roofline: 4-6 storey palazzi, low ruins in the archaeological area."""
    if t.get('historic') in ('archaeological_site', 'ruins') or t['building'] in ('ruins', 'roof'):
        return 5 + 3 * u
    if t['building'] in ('church', 'basilica', 'chapel', 'cathedral'):
        return 20 + 9 * u
    return 20 + 3.8 * u if area > 900 else (17 + 6.8 * u if area > 260 else 13 + 7 * u)


HISTORIC = '''  way["historic"]({b});
  relation["historic"]["type"="multipolygon"]({b});
  node["historic"]["memorial"!="stolperstein"]({b});
  node["man_made"~"obelisk|column|tower"]({b});
  node["natural"="tree"](41.88850,12.48150,41.89750,12.49500);
  way["place"="square"]({b});
);
out geom;'''.replace('{b}', ','.join(f'{v:.5f}' for v in BBOX))
QUERY = citylib.standard_query(BBOX).replace(');\nout geom;', HISTORIC)

CORSO = ['Via del Corso']
CITY = dict(
    roller=balls.ROLLER['rome'], swinger=balls.SWINGER['rome'],
    id='rome', name='Rome', country='Italy',
    subtitle='Porta del Popolo → Via Sacra → Colosseo',
    blurb='Race the Corso, leap onto a neon aqueduct and ride the triumph over the Forum to the Colosseum.',
    origin=ORIGIN, bbox=BBOX, query=QUERY,
    accent='#FFB02E', palette=[AMBER, CORAL, PINK, CYAN, VERDE, VIOLET],
    seed=38, skyline_min=60, default_height=heights,
    legs=[  # `mix`: obstacle blocks per leg (kit option), chosen for density
        dict(name='Via Flaminia', local='Via Flaminia', shield='SS3', mode='line', via=[LL(0, 0), LL(11.8, 43.1), LL(27, 89), LL(51, 180.8), LL(57, 201)], mix=['gauntlet']),
        dict(name='Piazza del Popolo', local='Piazza del Popolo', mode='line', via=around_obelisk(), mix=['slide']),
        dict(name='Via del Corso', local='Via Lata', mode='road', prefer=CORSO, via=[LL(113, 378), (41.9018573, 12.4800639), LL(435, 1403)],
             mix=['yard', 'traffic', 'slide', 'rail', 'slide']),
        dict(name='Aqua Virgo', local='Acquedotto Vergine', mode='road', prefer=CORSO, height=9, deck='stone_arch',
             via=[LL(435, 1403), (41.8966771, 12.4821923)], mix=['slide', 'gauntlet']),
        dict(name='Piazza Venezia', local='Altare della Patria', mode='line', height=13, deck='stone_arch',
             via=curve((564, 1834, 72.6), (588, 1888, 54), (650, 1936, 38), (712, 1986, 47), (745, 2052, 76), (750, 2110, 92), (743, 2165, 98)), mix=['trains', 'slide']),
        dict(name='Via Sacra', local='Foro Romano', mode='line', height=9, deck='stone_arch',
             via=curve((743, 2165, 98), (745, 2222, 70), (775.3, 2261.6, 36), (935, 2382, 38), (1050, 2476, 32), (1093.8, 2502.2, 22.5), (1108, 2508, 20.5)),
             mix=['slide', 'rail', 'slide']),
        dict(name='Colosseo', local='Anfiteatro Flavio', mode='line', height=14, deck='stone_arch', ramp=92,
             via=curve((1108, 2508, 20.5), (1176, 2527.6, 11), (1243, 2537.0, 3.6), step=8.0)),
    ],
    finale=dict(name='Colosseo', callout='COLOSSEUM IGNITED!', hud_title='ROMA IGNITED', colors=[GOLD, AMBER, CORAL, VERDE, BIANCO, ROSSO]),
    # San Carlo al Corso, the two churches at Trajan's Column: replaced by models
    skip_buildings=[3078796, 140031975, 1892863],
    clear_circles=[(LL(1285, 2540), 48)],  # open ground between the last arch and the Colosseum
    landmarks=[
        dict(id='porta', name='Porta del Popolo', along=(41.91153, 12.47599), yaw=180, parts=porta_del_popolo()),
        dict(id='obelisco', name='Obelisco Flaminio', at=(41.91071, 12.47634), yaw=17, parts=obelisco()),
        dict(id='miracoli', name='Santa Maria dei Miracoli', along=LL(110, 368), offset=(26, 0), yaw=180, parts=chiesa_gemella(8, -1)),
        dict(id='montesanto', name='Santa Maria in Montesanto', along=LL(110, 368), offset=(-26, 0), yaw=180, parts=chiesa_gemella(12, 1), label=False),
        dict(id='sancarlo', name='San Carlo al Corso', at=LL(249.6, 869.8), yaw=98, parts=san_carlo()),
        dict(id='portogallo', name='Arco di Portogallo', along=LL(317, 1033), yaw=180, parts=arco_portogallo()),
        dict(id='aurelio', name='Colonna di Marco Aurelio', at=(41.90085, 12.47999), yaw=-28, parts=spiral_column(9.0, 1.9, 29.6, VIOLET, 9)),
        dict(id='vittoriano', name='Altare della Patria', at=(41.89478, 12.48298), yaw=197.4, scale=1.08, parts=vittoriano()),
        dict(id='traiana', name='Colonna Traiana', at=(41.89581, 12.48427), yaw=-28, parts=spiral_column(6.2, 1.9, 29.8, GOLD, 9)),
        dict(id='chiese', name='Santa Maria di Loreto', at=LL(717, 1903), yaw=190, label=False, parts=chiese_traiane()),
        dict(id='severo', name='Arco di Settimio Severo', along=(41.89283, 12.48474), on_deck=True, yaw=180,
             parts=triumph(15.4, 11.6, 14.6, 5.4, 7.6, 3.2, (5.0, 7.4), plinth=9.0, neon=CORAL, word=('VIDI', GOLD))),
        dict(id='curia', name='Curia Iulia', at=(41.89296, 12.48540), yaw=-50, parts=curia()),
        dict(id='martina', name='Santi Luca e Martina', at=(41.89317, 12.48508), yaw=-50, label=False, parts=luca_martina()),
        dict(id='saturno', name='Tempio di Saturno', at=(41.89240, 12.48408), yaw=35, parts=saturno(), keep_buildings=True),
        dict(id='vespasiano', name='Tempio di Vespasiano', at=(41.89273, 12.48392), yaw=60, label=False, parts=rovina(3, 4.6, 14.2, .8), keep_buildings=True),
        dict(id='foca', name='Colonna di Foca', at=(41.89245, 12.48485), label=False, keep_buildings=True,
             parts=[box(0, 0, 0, 6, 3.4, 6, STONE, FLOOD, .3), *rovina(1, 0, 13.6, .75, entab=False, base=4.6)[1:], *figure(0, 19.5, 0, 3.2, GOLD, GOLD, 1.4)]),
        dict(id='castori', name='Tempio dei Castori', at=(41.89168, 12.48563), yaw=110, parts=rovina(3, 4.8, 14.8, .85, base=6.0), keep_buildings=True),
        dict(id='antonino', name='Tempio di Antonino e Faustina', at=LL(925, 2352), yaw=-33, keep_buildings=True, label=False,
             parts=temple(20, 15, 10, 6, base=4.6, ped=False, cols='#B9C7A8', inner=EMBER)),
        dict(id='vesta', name='Tempio di Vesta', at=(41.89169, 12.48620), yaw=-35, parts=vesta(), keep_buildings=True, label=False),
        dict(id='massenzio', name='Basilica di Massenzio', at=LL(1090, 2346), yaw=-31.5, parts=massenzio()),
        dict(id='tiberiana', name='Palatino', at=LL(905, 2470), yaw=155, parts=domus_tiberiana(), keep_buildings=True),
        dict(id='tito', name='Arco di Tito', along=(41.89067, 12.48858), on_deck=True, yaw=180,
             parts=triumph(15.0, 11.4, 14.4, 5.8, 6.4, 5.2, plinth=9.0, neon=PINK, word=('VICI', CORAL))),
        dict(id='colosso', name='Colosso di Nerone', at=(41.89087, 12.49099), yaw=-108, parts=colosso()),
        dict(id='costantino', name='Arco di Costantino', at=(41.88976, 12.49067), yaw=167,
             parts=triumph(6.5, 11.5, 13.0, 6.2, 7.4, 2.4, (3.4, 7.4), neon=AMBER, word=('SPQR', CYAN))),
        dict(id='colosseo', name='Colosseo', at=LL(1405.6, 2547.3), yaw=-19.2, parts=colosseo()),
        *[dict(id=f'luminarie{i}', name='Luminarie', along=s, label=False, keep_buildings=True, parts=luminarie(n, 17.0))
          for i, (s, n) in enumerate(((560, 13), (790, 11), (1190, 13)))],
    ],
    vehicles=[
        dict(type='Utilitaria', size=[1.42, 1.45, 3.1], weight=3, parts=utilitaria('#D9483B')),
        dict(type='UtilitariaCeleste', size=[1.42, 1.45, 3.1], weight=2, parts=utilitaria('#8CC9E8', PINK)),
        dict(type='Motorino', size=[.8, 1.9, 1.9], weight=4, parts=motorino('#E8503A')),
        dict(type='TaxiBianco', size=[1.85, 1.76, 4.35], weight=2, parts=taxi_bianco()),
        dict(type='TreruoteGelato', size=[1.45, 2.9, 3.0], weight=2, parts=treruote()),
        dict(type='Autobus', size=[2.5, 3.0, 9.7], weight=1, parts=autobus()),
    ],
    carriage=dict(type='TramVerde', length=14.0, height=3.2, parts=tram()),
    signs=['GELATO', 'VENI VIDI VIA', 'AMOR ROMA', 'CACIO E PEPE', 'CAFFÈ', 'CARPE VIAM', 'DOLCE VITA', 'S·P·Q·R', 'TRASTEVERE', 'PIÙ VELOCE!',
           'ALEA IACTA EST', 'SUPPLÌ', 'CITTÀ ETERNA', 'AVE, CURSOR!', 'TESTACCIO', 'ANDIAMO!'],
    road_signs=[
        dict(s=95, title='CENTRO', sub=['↑ Porta del Popolo', '→ Tevere'], shield='SS3'),
        dict(s=470, title='VIA DEL CORSO', sub=['↑ Altare della Patria', '← Trinità dei Monti']),
        dict(s=900, title='CORSO', sub=['↑ Piazza Colonna', '← Fontana di Trevi']),
        dict(s=1290, title='AQUA VIRGO', sub=['↑ Acquedotto', '→ Pantheon']),
        dict(s=1420, title='FORO ROMANO', sub=['↑ Via Sacra', '↑ Colosseo']),
    ],
    theme=dict(deck='stone_arch', facade=dict(tower='#C9B090', mid='#D9A878', low='#CF8A60'), window='#FFC98A', tree='#2F7A4C',
               sign_spacing=7, ped_rails=True),
)

# Forum buildings that still stand: (OSM relation, height, wall colour)
HALLS = {1691910: (31, '#D3A172'), 1841086: (30, '#C99A74'), 1841168: (17, '#A8694A'), 1826131: (24, '#A8694A'), 1765420: (18, '#B88A62'),
         1841087: (20, '#C08A66'), 1841089: (13, '#8E4F36')}


def palazzo(pts, h, color, toward):
    """Walls on a real footprint, cornice, lit windows on the sides that face
    one of the points `toward`."""
    o = [_p('prism', color, FLOOD, .2, points=pts, y0=0, y1=h), _p('prism', TRAV, FLOOD, .5, points=pts, y0=h, y1=h + .7)]
    cx, cz = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    for (x0, z0), (x1, z1) in zip(pts, pts[1:] + pts[:1]):
        L = math.hypot(x1 - x0, z1 - z0)
        if L < 7:
            continue
        ux, uz = (x1 - x0) / L, (z1 - z0) / L
        nx, nz = uz, -ux
        if (x0 + ux * L / 2 - cx) * nx + (z0 + uz * L / 2 - cz) * nz < 0:
            nx, nz = -nx, -nz
        if all((q[0] - x0) * nx + (q[1] - z0) * nz < 0 for q in toward):
            continue
        n = int((L - 2) // 4.6)
        g = (L - (n - 1) * 4.6) / 2
        for k in range(int((h - 4) // 5.4)):
            w = box(round(x0 + ux * g + nx * .08, 2), 3.4 + k * 5.4, round(z0 + uz * g + nz * .08, 2), 1.5, 2.6, .3, DARK, AMBER if k % 2 else LIT, .95,
                    yaw=round(math.degrees(math.atan2(-uz, ux)), 1))
            o.append(row(w, n, [round(ux * 4.6, 3), 0, round(uz * 4.6, 3)]))
    return o


# ----------------------------------------------------- hooks into the kit
# The Corso is 11 m wide and the kit drops every building closer than 9.5 m,
# which would leave the street without walls. Once the route is known the
# facades are moved back to 10.3 m instead (OSM footprints, widened street),
# and umbrella pines are planted where OSM maps trees along the Forum.
FACADE = 10.3
_build_route = citylib.build_route


def _route_then_widen(city, osm, proj):
    wps, rng = _build_route(city, osm, proj)
    rt = citylib.bl.Route(wps)
    grid = citylib.bl.Grid([[(w['x'], w['z']) for w in wps]], 40)
    end = rng[3][1]

    A, D = rt.p[:-1, [0, 2]], np.diff(rt.p[:, [0, 2]], axis=0)
    LD = (D ** 2).sum(1)

    def frame(x, z):
        """(s, signed lateral) of the nearest point on the route."""
        q = np.array([x, z]) - A
        u = np.clip((q * D).sum(1) / LD, 0, 1)
        r = q - D * u[:, None]
        i = int((r ** 2).sum(1).argmin())
        lat = math.copysign(math.hypot(*r[i]), q[i, 1] * D[i, 0] - q[i, 0] * D[i, 1])
        return rt.s[i] + u[i] * (rt.s[i + 1] - rt.s[i]), lat

    for e in osm:
        t = e.get('tags', {})
        if 'building' not in t or e['id'] in city['skip_buildings']:
            continue
        pts = [p for g in ([e['geometry']] if e.get('geometry') else [m['geometry'] for m in e.get('members', []) if m.get('geometry')])
               for p in g if p]
        if not pts or min(grid.dist(*proj.g(p), 12) for p in pts) >= FACADE:
            continue
        loc = [frame(*proj.g(p)) for p in pts]
        near = [q for q in loc if 2 < q[0] < end - 2 and abs(q[1]) < 60]
        if not near:
            continue
        mean = sum(q[1] for q in near) / len(near)
        if abs(mean) < 3:  # straddles the street
            continue
        side, wall = (1 if mean > 0 else -1), FACADE + .5 * ((e['id'] * 2654435761) % 97) / 97
        for p, q in zip(pts, loc):
            if 2 < q[0] < end - 2 and q[1] * side < wall:
                w = rt.place(q[0], side * wall, 0)
                p['lat'], p['lon'] = LL(w[0], w[2])

    # umbrella pines, grouped so that each group stays local
    city['landmarks'] = [l for l in city['landmarks'] if not l['id'].startswith('pini')]
    trees = []
    for e in osm:
        if e['type'] == 'node' and e.get('tags', {}).get('natural') == 'tree':
            x, z = proj.g(e)
            s, lat = frame(x, z)
            if 20.5 < abs(lat) < 95 and s < rt.s[-1] - 40:
                trees.append((s, x, z, ((e['id'] * 2654435761) % 1009) / 1009))
    trees.sort()
    picked = []
    for q in trees:
        if all(math.dist(q[1:3], r[1:3]) > 8.5 for r in picked):
            picked.append(q)
    for i in range(0, len(picked), 16):
        g = picked[i:i + 16]
        cx, cz = sum(q[1] for q in g) / len(g), sum(q[2] for q in g) / len(g)
        city['landmarks'].append(dict(id=f'pini{i // 16}', name='Pini di Roma', at=LL(cx, cz), label=False, keep_buildings=True,
                                      parts=[p for _, x, z, u in g for p in pino(round(x - cx, 1), round(z - cz, 1), 17 + 6 * u, 5.2 + 2.2 * u, u)]))
    city['landmarks'] = [l for l in city['landmarks'] if l['id'] not in ('rovine', 'botteghe')] + [
        ruins(city, osm, proj, frame, rt), shops(osm, proj, frame, rt, rng[2][1])]
    return wps, rng


def ruins(city, osm, proj, frame, rt):
    """The excavation: column stubs and broken walls on their OSM footprints."""
    ox, oz = 960.0, 2400.0
    own = {49824161, 23913953, 23590989, 1834818, 1841079, 13357824, 709011412, 1842083, 1841090, 995618426}
    o, gone = [], []
    for e in osm:
        t = e.get('tags', {})
        if 'building' not in t:
            continue
        u = ((e['id'] * 2654435761) % 1013) / 1013
        for i, ring in enumerate(citylib.rings_of(e)):
            pts = [proj.g(p) for p in ring[:-1]]
            x, z = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            hall = HALLS.get(e['id'])
            if not hall and not in_forum(x, z):
                continue
            gone.append(e['id'])
            s, lat = frame(x, z)
            area, d = abs(citylib.area2(pts)) / 2, min(abs(frame(*p)[1]) for p in pts)
            if e['id'] in own or d < 9 or abs(lat) > 150:
                continue
            u = (u + .37 * i) % 1
            fp = [[round(a - ox, 1), round(b - oz, 1)] for a, b in citylib.simplify([tuple(p) for p in pts], .8)]
            if hall and area > 60:
                o += palazzo(fp, hall[0], hall[1], [(c[0] - ox, c[2] - oz) for c in (rt.at(s)[0], rt.at(s - 110)[0])])
            elif area < 8:  # column bases: put the taller shafts back
                h = 6.0 + 16 * (u - .62) if u > .62 else 1.2 + 4 * u
                if u < .3 or (h < 4 and abs(lat) < 45):
                    continue
                r = min(.75, max(.4, math.sqrt(area / math.pi)))
                o.append(cyl(round(x - ox, 1), 0, round(z - oz, 1), round(r, 2), round(h, 1), (MARBLE, TRAV, '#C9A58C')[e['id'] % 3], FLOOD, .4, top=round(r * .86, 2), seg=6))
                if h > 6:
                    o.append(box(round(x - ox, 1), round(h, 1), round(z - oz, 1), round(r * 2.6, 2), .7, round(r * 2.6, 2), MARBLE, FLOOD, .65, yaw=37))
            elif len(fp) >= 3 and area < 2500:
                h = (2.5 + 4 * u) if area < 60 else (4 + 5 * u)
                if d < 14:
                    h = min(h, 6.5)
                o.append(_p('prism', (BRICK, STONE, '#A06A48', TRAV)[e['id'] % 4], FLOOD, .2, points=fp, y0=0, y1=round(h, 1)))
    city['skip_buildings'] = sorted(set(city['skip_buildings']) | set(gone))
    # tower of the Palazzo Senatorio, Romanesque campanile of Santa Francesca Romana
    x, z = 679 - ox, 2249 - oz
    o += [box(x, 31, z, 8, 18, 8, '#D3A172', FLOOD, .3, yaw=-38), box(x, 49, z, 9, .9, 9, TRAV, FLOOD, .6, yaw=-38), box(x, 49.9, z, 6, 7, 6, TRAV, LIT, .8, yaw=-38),
          box(x, 56.9, z, 7, .8, 7, TRAV, FLOOD, .7, yaw=-38), *figure(x, 57.7, z, 5, BRONZE, GOLD, 1.2)]
    x, z = 1126 - ox, 2441 - oz
    o.append(box(x, 0, z, 6.4, 40, 6.4, '#A8573A', FLOOD, .24, yaw=-22))
    for k in range(5):
        y = 15 + k * 5.2
        o += [box(x, y - .6, z, 7.0, .5, 7.0, MARBLE, FLOOD, .6, yaw=-22), box(x, y + .6, z, 6.6, 2.9, 3.2, DARK, AMBER, 1.2, yaw=-22),
              box(x, y + .6, z, 3.2, 2.9, 6.6, DARK, AMBER, 1.2, yaw=-22)]
    o.append(cyl(x, 40, z, 5.0, 3.6, TERRA, FLOOD, .3, top=.1, seg=4))
    return dict(id='rovine', name='Foro Romano', at=LL(ox, oz), label=False, keep_buildings=True, parts=o)


def shops(osm, proj, frame, rt, end):
    """Lit shop fronts, awnings and a string course along the street walls."""
    c0, _ = rt.at(800)
    ox, oz = c0[0], c0[2]
    o = []
    warm = ('#FFA63A', '#FF8E2C', '#FFC062', '#FF9C2E', '#FF7A3C', PINK, '#FFB04A', CYAN)
    tents = (ROSSO, '#E8DCC4', '#1F8A5A', TERRA, '#E8A23C')
    for e in osm:
        if 'building' not in e.get('tags', {}):
            continue
        for ring in citylib.rings_of(e):
            pts = citylib.simplify([proj.g(p) for p in ring], .35)
            for i, (a, b) in enumerate(zip(pts, pts[1:])):
                L = math.dist(a, b)
                if L < 5.5:
                    continue
                (sa, la), (sb, lb) = frame(*a), frame(*b)
                if la * lb < 0 or max(abs(la), abs(lb)) > 11.6 or min(sa, sb) < 4 or max(sa, sb) > end + 30 or abs(sa - sb) < .8 * L:
                    continue
                k = (e['id'] + i) * 2654435761 % 4001
                ux, uz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
                c, h = rt.at((sa + sb) / 2)
                nx, nz = uz, -ux
                if (c[0] - a[0]) * nx + (c[2] - a[1]) * nz < 0:
                    nx, nz = -nx, -nz
                yaw = round(math.degrees(math.atan2(-uz, ux)), 1)
                n = max(1, int((L - 1.5) // 5.4))
                g = (L - (n - 1) * 5.4) / 2
                at = lambda t, out: (round(a[0] + ux * t + nx * out - ox, 2), round(a[1] + uz * t + nz * out - oz, 2))
                step = [round(ux * 5.4, 3), 0, round(uz * 5.4, 3)]
                (x, z), (x2, z2), (xm, zm) = at(g, .05), at(g, .5), at(L / 2, .05)
                (xa, za), (xw, zw) = at(g, .12), at(g, .2)
                o += [row(arch(xa, 0, za, 3.7, 3.35, .5, 2.9, 3.0, TRAV, FLOOD, .26, yaw=yaw, seg=4), n, step),
                      row(box(x, .1, z, 3.0, 2.95, .3, DARK, warm[k % 8], .8, yaw=yaw), n, step),
                      row(box(xw, .1, zw, .14, 2.9, .2, DARK, yaw=yaw), n, step),
                      row(box(xw, .1, zw, 3.0, .75, .22, '#5B3A28', EMBER, .16, yaw=yaw), n, step),
                      row(box(x2, 3.35, z2, 3.7, .2, 1.0, tents[k % 5], tents[k % 5], .5, yaw=yaw), n, step),
                      box(xm, 4.5, zm, round(L, 1), .45, .5, TRAV, FLOOD, .42, yaw=yaw),
                      row(box(x, 5.8, z, 1.9, 3.0, .16, TRAV, FLOOD, .3, yaw=yaw), n, step),
                      row(box(x, 6.0, z, 1.2, 2.5, .3, DARK, ('#FF9C2E', '#FFB64E', '#FF8A3A')[k % 3], .7, yaw=yaw), n, step),
                      row(box(xw, 6.0, zw, .1, 2.5, .12, DARK, yaw=yaw), n, step)]
    return dict(id='botteghe', name='Botteghe del Corso', at=LL(ox, oz), label=False, keep_buildings=True, parts=o)


citylib.build_route = _route_then_widen

if __name__ == '__main__':
    citylib.run(CITY, __file__)

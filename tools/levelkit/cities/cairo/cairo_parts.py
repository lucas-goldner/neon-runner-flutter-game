"""Models for the Cairo / Giza level, all built from kit primitives.

Local frames as in the kit: y up, metres. Things the hero meets head-on have
their front at +z. Pyramids, sphinx and temples use real dimensions unless a
comment says otherwise.
"""
import math

# ------------------------------------------------------------------ colours
SAND, LIME, STONE, OCHRE = '#C9A063', '#DCC79A', '#A88B60', '#B98A4E'
GRAN, BRICK, CEMENT, DARK = '#8E4A3A', '#A9553A', '#8C8478', '#1C1826'
GOLD, AMBER, EMBER = '#FFC247', '#FF9A2E', '#FF6426'
TURQ, CRIM, LAPIS, IVORY = '#18E6CB', '#FF2B50', '#2C6BFF', '#FFE9C2'
GREEN, ROSE = '#2BEA7E', '#FF6E9A'
FLOOD, LIT, COOL = '#FFA94D', '#FFD08A', '#C6DCFF'
TYRE = '#14141A'


# ----------------------------------------------------------- part shorthands
def _r(v):
    return round(float(v), 3)


def _p(shape, color, e=None, g=None, **k):
    d = dict(shape=shape, color=color, **k)
    if e:
        d.update(emissive=e, glow=1.0 if g is None else round(g, 3))
    return d


def box(x, y, z, w, h, d, color, e=None, g=None, **k):
    """Box standing on y."""
    return _p('box', color, e, g, pos=[_r(x), _r(y + h / 2), _r(z)], size=[_r(w), _r(h), _r(d)], **k)


def cyl(x, y, z, r, h, color, e=None, g=None, top=None, seg=10, **k):
    if top is not None:
        k.update(rBottom=_r(r), rTop=_r(top))
    else:
        k['r'] = _r(r)
    return _p('cylinder', color, e, g, pos=[_r(x), _r(y), _r(z)], height=_r(h), seg=seg, **k)


def ball(x, y, z, r, color, e=None, g=None, seg=8, rings=5, **k):
    k.update(dict(radii=[_r(v) for v in r]) if isinstance(r, (tuple, list)) else dict(r=_r(r)))
    return _p('sphere', color, e, g, pos=[_r(x), _r(y), _r(z)], seg=seg, rings=rings, **k)


def beam(a, b, t, color, e=None, g=None, **k):
    return _p('beam', color, e, g, **{'from': [_r(v) for v in a], 'to': [_r(v) for v in b]}, thick=_r(t), **k)


def arch(x, y, z, w, h, d, ow, oh, color, e=None, g=None, **k):
    return _p('arch', color, e, g, pos=[_r(x), _r(y), _r(z)], size=[_r(w), _r(h), _r(d)], opening=[_r(ow), _r(oh)], **k)


def ring(x, y, z, r, t, color, e=None, g=None, axis='z', seg=24, sides=4, **k):
    return _p('torus', color, e, g, pos=[_r(x), _r(y), _r(z)], r=_r(r), tube=_r(t), axis=axis, seg=seg, sides=sides, **k)


def prism(pts, y0, y1, color, e=None, g=None, **k):
    return _p('prism', color, e, g, points=[[_r(a), _r(b)] for a, b in pts], y0=_r(y0), y1=_r(y1), **k)


def poly(pts, t, color, e=None, g=None, **k):
    return [beam(a, b, t, color, e, g, **k) for a, b in zip(pts, pts[1:])]


def row(part, n, step):
    part['repeat'] = dict(n=n, step=[_r(v) for v in step])
    return part


def around(part, n, r, x=0.0, z=0.0, **k):
    part['around'] = dict(n=n, r=_r(r), center=[_r(x), _r(z)], **k)
    return part


def move(parts, dx=0.0, dy=0.0, dz=0.0):
    """Shifts a list of parts (rings of copies included)."""
    out = []
    for p in parts:
        p = dict(p)
        if 'around' in p:
            a = dict(p['around'])
            c = a.get('center', [0, 0])
            a['center'] = [_r(c[0] + dx), _r(c[1] + dz)]
            p['around'] = a
            sx, sz = 0.0, 0.0
        else:
            sx, sz = dx, dz
        for k in ('pos', 'from', 'to'):
            if k in p:
                p[k] = [_r(p[k][0] + sx), _r(p[k][1] + dy), _r(p[k][2] + sz)]
        if 'points' in p:
            p['points'] = [[_r(a + sx), _r(b + sz)] for a, b in p['points']]
            p['y0'], p['y1'] = _r(p['y0'] + dy), _r(p['y1'] + dy)
        out.append(p)
    return out


# --------------------------------------------------------------- hieroglyphs
# strokes on a 1 x 1.2 cell: beams as ((x, y), (x, y)); drawn on a wall facing +z
GLYPHS = [
    # ankh
    [[(.5, 0), (.5, .62)], [(.18, .55), (.82, .55)], [(.5, .62), (.28, .9), (.5, 1.18), (.72, .9), (.5, .62)]],
    # eye of Horus
    [[(0, .7), (.45, .95), (1, .68)], [(.1, .62), (.5, .45), (.95, .62)], [(.5, .45), (.42, .05)], [(.62, .45), (.95, .12), (1.05, .3)]],
    # water
    [[(0, .4), (.17, .62), (.34, .4), (.5, .62), (.67, .4), (.84, .62), (1, .4)], [(0, .1), (.17, .32), (.34, .1), (.5, .32), (.67, .1), (.84, .32), (1, .1)]],
    # feather of Maat
    [[(.35, 0), (.35, 1.1)], [(.35, 1.1), (.75, 1.0), (.8, .6), (.35, .25)]],
    # sun over the horizon (akhet)
    [[(0, .1), (.22, .6), (.5, .28), (.78, .6), (1, .1), (0, .1)], [(.36, .75), (.5, 1.05), (.64, .75), (.36, .75)]],
    # scarab
    [[(.5, .1), (.2, .45), (.5, .95), (.8, .45), (.5, .1)], [(.2, .45), (0, .75)], [(.8, .45), (1, .75)], [(.5, .1), (.5, .95)]],
    # reed / djed pillar
    [[(.5, 0), (.5, 1.1)], [(.2, 1.1), (.8, 1.1)], [(.2, .85), (.8, .85)], [(.25, .6), (.75, .6)]],
    # bird
    [[(.05, .55), (.35, .95), (.55, .75), (.95, .3)], [(.35, .95), (.2, 1.1)], [(.55, .5), (.55, 0)], [(.35, .95), (.25, .45), (.95, .3)]],
]


def glyph(k, x, y, z, s, e, g=2.0, side=None):
    """One hieroglyph, s metres wide, on a wall facing +z (or +-x if `side`)."""
    out = []
    for st in GLYPHS[k % len(GLYPHS)]:
        pts = []
        for a, b in st:
            u = (a - .5) * s
            pts.append((x, y + b * s, z + u) if side else (x + u, y + b * s, z))
        out += poly(pts, s * .13, e, e, g)
    return out


def glyph_column(x, y, z, s, n, e, seed=0, g=2.0, side=None):
    return [q for i in range(n) for q in glyph(seed + i * 3, x, y + i * s * 1.55, z, s, e[i % len(e)] if isinstance(e, (list, tuple)) else e, g, side)]


# ------------------------------------------------------------------ pyramids
def pyramid(b, h, n, stones, flood, edge, cap=None, cut=0.0, d=None, line=1.6, low=.40, high=.13, rings=0, course=None):
    """Stepped pyramid with n courses, floodlit from below, neon arrises.
    cap: 'casing' (Khafre's smooth summit) or 'gold' (glowing pyramidion);
    course: (number of courses, colour) of darker casing at the foot."""
    d = d or b
    o, dh = [], h / n
    top = int(n * (1 - cut))
    ncas = int(n * .76) if cap == 'casing' else top
    for i in range(ncas):
        f = i / n
        c = stones[(i * 7 + i // 3) % len(stones)]
        gl = low + (high - low) * min(1, f * 1.15) ** .7
        if course and i < course[0]:
            c = course[1]
        o.append(box(0, i * dh, 0, b * (1 - f), dh, d * (1 - f), c, flood[0] if f < .5 else flood[1], gl * (1 + .16 * ((i * 5) % 3 - 1))))
    if cap == 'casing':  # what is left of the white Tura limestone, with its overhang
        w = b * (1 - ncas / n)
        o += [box(0, ncas * dh, 0, w * 1.05, h * .235, d * (1 - ncas / n) * 1.05, '#EFE4C8', LIT, .34, top=.03),
              box(0, ncas * dh - .8, 0, w * 1.1, 1.6, d * (1 - ncas / n) * 1.1, LIME, edge, .5)]
        o.append(box(0, h * .955, 0, b * .058, h * .062, d * .058, GOLD, GOLD, 2.2, top=.02))
    k = top / n if cap is None else 1 - cut  # arrises end on the last course that still stands
    for sx in (-1, 1):
        for sz in (-1, 1):
            o.append(beam((sx * b / 2, 0, sz * d / 2), (sx * b / 2 * (1 - k), h * k, sz * d / 2 * (1 - k)), line, edge, edge, 1.7))
    for i in range(rings):
        f = (i + 1) / (rings + 1) * (.72 if cap == 'casing' else .95)
        o.append(box(0, h * f - .3, 0, b * (1 - f) + 1.4, .6, d * (1 - f) + 1.4, edge, edge, .9))
    o += [box(0, 0, 0, b + 5, .9, d + 5, STONE, flood[0], .5)]
    if cap == 'gold':
        y = h * k
        o += [box(0, y, 0, b * cut + 3, 1.2, d * cut + 3, LIME, GOLD, 1.0), box(0, y + 4.0, 0, 15, 10.5, 15, GOLD, GOLD, 2.4, top=.02),
              ring(0, y + 3.2, 0, 11.5, .45, GOLD, GOLD, 2.2, axis='y', seg=28)]
    return o


def khufu():
    """230 m base, 139 m high today; the lost golden pyramidion floats back in."""
    return pyramid(230.3, 146.6, 56, ('#D2AE70', '#C59F62', '#DAB87C', '#BF985C'), (FLOOD, '#E2703A'), GOLD, cap='gold', cut=.054, line=1.9, low=.46, high=.17)


def khafre():
    return pyramid(215.3, 136.4, 52, ('#CDA769', '#BF985B', '#D6B274', '#B98F54'), (FLOOD, '#D8743F'), TURQ, cap='casing', line=1.8, low=.44, high=.16)


def menkaure():
    """The smallest of the three, its foot still cased in red Aswan granite."""
    return pyramid(104.6, 65.0, 30, ('#C99A62', '#BB8C55', '#D0A46C'), ('#FF8A4A', '#D4503E'), CRIM, cut=.03, line=1.4, low=.44, high=.2, course=(8, '#A65440'))


def queens(at, b, h, edge, n=9, ruin=.12):
    """Row of queens' pyramids: at = [(x, z)], eroded tops."""
    o = []
    for i, (x, z) in enumerate(at):
        o += move(pyramid(b, h, n, ('#C59A60', '#B98E56', '#CFA66C'), (FLOOD, '#D8743F'), edge, cut=ruin + .05 * (i % 2), line=.9, low=.4, high=.2), x, 0, z)
    return o


# -------------------------------------------------------------------- sphinx
def sphinx():
    """The Great Sphinx, 73 m long and 20 m high, front = +z (faces east):
    strata of soft and hard limestone, nemes striped in neon."""
    S1, S2, S3 = '#C99C60', '#AF8450', '#D8B074'
    o = [box(0, 0, -1, 24, .9, 82, STONE, FLOOD, .2)]
    # paws, rebuilt in small blocks
    for s in (-1, 1):
        x = s * 6.3
        o += [box(x, .9, 26, 4.6, 3.5, 25, '#D3AF78', FLOOD, .46, top=.94), ball(x, 2.3, 38.4, [2.35, 1.9, 2.4], '#D9B680', FLOOD, .52, seg=10, rings=6)]
        for k in (-1, 0, 1):
            o.append(ball(x + k * 1.35, 1.7, 40.0, [.72, 1.25, 1.3], '#DDBB86', FLOOD, .55, seg=8, rings=5))
        o += [box(x + k * 2.05, 3.6, 27, .3, .22, 22, TURQ, TURQ, 1.5) for k in (-1, 1)]
        # shoulder, haunch and hind paw
        o += [ball(s * 6.6, 6.4, 13, [3.6, 5.6, 6.0], S1, FLOOD, .4, seg=10, rings=6),
              ball(s * 6.9, 6.2, -26, [4.5, 6.6, 9.0], S2, FLOOD, .38, seg=12, rings=7),
              box(s * 9.2, .9, -17, 3.4, 2.9, 15, S3, FLOOD, .42, top=.92), ball(s * 9.2, 2.2, -9.3, [1.7, 1.6, 2.0], S3, FLOOD, .45)]
    # body: weathered layers of different hardness
    for i, (w, h, l, zc, c) in enumerate(((17.5, 2.2, 52, -11, S2), (16.2, 1.3, 51, -11, S3), (17.2, 1.7, 51, -11, S1), (15.4, 1.0, 50, -11, S2), (16.0, 1.6, 49, -10.5, S3),
                                          (14.0, 1.0, 47, -10, S1), (12.6, 1.4, 44, -9, S2), (9.6, 1.1, 40, -8, S3))):
        y = .9 + sum(v for v in (2.2, 1.3, 1.7, 1.0, 1.6, 1.0, 1.4, 1.1)[:i])
        o.append(box(0, y, zc, w, h, l, c, FLOOD, .26 + .05 * (i % 3)))
    # chest and neck
    o += [box(0, .9, 15.5, 10.5, 9.6, 9, S1, FLOOD, .42, top=.8), box(0, 8.0, 15.0, 8.6, 4.4, 7.0, S3, FLOOD, .42, top=.72)]
    # nemes headdress: stripes, narrow at the crown, flaring to the shoulders
    y = 9.6
    for i, (w, d) in enumerate(((11.6, 3.6), (11.7, 3.8), (11.5, 4.2), (11.2, 4.8), (10.8, 5.6), (10.4, 6.4), (10.0, 7.0), (9.6, 7.4), (9.2, 7.6), (8.7, 7.6), (8.1, 7.3), (7.3, 6.7), (6.1, 5.6), (4.2, 3.8))):
        lit = i % 2 == 0
        o.append(box(0, y, 14.0, w, .8, d, GOLD if lit else '#1D4F86', GOLD if lit else LAPIS, .95 if lit else .55))
        y += .8
    # face
    o += [box(0, 11.6, 17.4, 6.0, 7.2, 3.4, '#D9AE74', FLOOD, .66, top=.9), box(0, 11.2, 18.3, 3.6, 1.0, 1.9, '#CFA268', FLOOD, .6),
          box(0, 18.4, 17.6, 6.6, .9, 3.6, GOLD, GOLD, 1.5), box(0, 18.9, 19.4, .8, 1.5, .6, TURQ, TURQ, 2.0),
          box(0, 14.0, 19.2, 1.25, 1.5, .4, '#8A6238', EMBER, .1), box(0, 12.9, 19.1, 2.7, .42, .45, '#7C4B30', EMBER, .12), box(0, 12.5, 19.15, 2.3, .3, .5, '#E0B47C', FLOOD, .6)]
    for s in (-1, 1):
        o += [box(s * 1.55, 15.7, 19.05, 1.7, .72, .3, '#120E16'), box(s * 1.55, 15.8, 19.2, .62, .5, .16, TURQ, TURQ, 2.4),
              beam((s * .6, 16.75, 19.2), (s * 2.6, 16.95, 19.0), .3, TURQ, TURQ, 1.6), beam((s * 2.35, 15.95, 19.1), (s * 3.2, 15.8, 18.6), .24, TURQ, TURQ, 1.6),
              box(s * 3.6, 14.3, 17.4, .8, 2.2, 1.6, '#D3A76C', FLOOD, .6),
              box(s * 4.1, 6.6, 17.6, 2.3, 4.2, 1.5, GOLD, GOLD, .8, top=.86), *[box(s * 4.1, 6.9 + k * 1.05, 18.35, 2.2, .42, .2, LAPIS, LAPIS, .9) for k in range(4)]]
    # Dream Stele and offering altar between the paws
    o += [box(0, .9, 21.5, 2.4, 3.8, .7, GRAN, EMBER, .5, top=.94), box(0, 3.3, 21.9, 1.7, .5, .1, GOLD, GOLD, 2.0), box(0, 1.3, 21.9, 1.6, 1.7, .1, AMBER, AMBER, 1.2),
          box(0, .9, 31, 2.6, 1.2, 2.6, LIME, FLOOD, .5), ball(0, 2.5, 31, [.6, .9, .6], EMBER, AMBER, 2.4, seg=7, rings=4)]
    # tail
    o += poly([(3.5, 6.5, -37.0), (8.6, 2.6, -36.5), (11.0, 1.8, -29), (11.2, 1.8, -20)], 1.1, S3, FLOOD, .45)
    return o


# ------------------------------------------------------------------- temples
def papyrus(x, y, z, h, r, e=TURQ, body=LIME, band=CRIM):
    """Papyrus column with a flaring capital and painted bands."""
    return [cyl(x, y, z, r * 1.35, .5, STONE, FLOOD, .4, seg=10), cyl(x, y + .5, z, r * .92, h * .74, body, FLOOD, .5, top=r * .8, seg=10),
            cyl(x, y + .5 + h * .74, z, r * .84, h * .14, '#2E7F78', e, .8, top=r * 1.55, seg=10), box(x, y + .5 + h * .88, z, r * 1.9, h * .12 - .5, r * 1.9, LIME, FLOOD, .6),
            *[cyl(x, y + h * f, z, r * 1.0, .3, c, c, 1.4, seg=10) for f, c in ((.16, GOLD), (.4, band), (.62, e))]]


def winged_disc(x, y, z, w, front=1, disc=None, g=1.7):
    """Sun disc between two uraei and long feathered wings, w metres across."""
    r = disc or w * .075
    zz = z + front * .25
    o = [cyl_disc(x, y, zz, r, GOLD, EMBER, 2.2), ring(x, y, zz, r * 1.15, r * .12, GOLD, GOLD, 2.4, seg=18)]
    cols = (TURQ, GOLD, CRIM)
    for s in (-1, 1):
        for k, c in enumerate(cols):
            x0, x1 = r * 1.15, w / 2 * (1 - .12 * k)
            o.append(beam((x + s * x0, y + r * (.5 - .55 * k), zz), (x + s * x1, y + r * (.95 - .62 * k), zz), r * .42, c, c, g))
        for i in range(9):  # feathers
            f = .2 + .78 * i / 8
            xx = r * 1.15 + (w / 2 - r * 1.15) * f
            o.append(beam((x + s * xx * .97, y + r * .1, zz), (x + s * (xx + r * .28), y - r * (1.35 - .5 * f), zz), r * .26, cols[i % 3], cols[i % 3], g * .8))
        o.append(beam((x + s * r * .9, y - r * .8, zz + .1), (x + s * r * 1.5, y - r * 1.7, zz + .1), r * .2, GREEN, GREEN, 1.8))
    return o


def cyl_disc(x, y, z, r, color, e, g):
    """A disc standing upright, facing +-z."""
    return ball(x, y, z, [r, r, max(.25, r * .22)], color, e, g, seg=18, rings=8)


def obelisk(x, y, z, h, w, glow=TURQ, seed=0, body='#B06A50', sides=(1,)):
    o = [box(x, y, z, w * 1.75, h * .07, w * 1.75, STONE, FLOOD, .45), box(x, y + h * .07, z, w, h * .85, w, body, '#FF8A5C', .38, top=.66),
         box(x, y + h * .92, z, w * .66, h * .08, w * .66, GOLD, GOLD, 2.4, top=.03)]
    n = max(3, int(h / (w * 1.45)))
    s = w * .56
    for zs in sides:
        for i in range(n):
            yy = y + h * .11 + i * (h * .78 / n)
            k = 1 - .34 * (yy - y) / (h * .92)
            o += glyph(seed + i * 5, x, yy, z + zs * (w / 2 * k + .06), s * k, glow if i % 2 else GOLD, 2.2)
    return o


def pylon_gate():
    """Monumental entrance (invented) in front of Khafre's valley temple. Front
    = +z faces the runner; the passage is 14.4 m wide and 10 m high."""
    B = '#D3AF78'
    o = []
    for s in (-1, 1):
        x = s * 15.2
        o += [box(x, 0, 0, 16.0, 21.0, 9.0, B, FLOOD, .40, top=.86), box(x, 21.0, 0, 14.6, .7, 8.6, GOLD, GOLD, 1.4), box(x, 21.7, 0, 15.4, 2.2, 9.2, '#C9A268', FLOOD, .6, top=1.1),
              box(x, 0, 0, 16.6, 1.6, 9.6, GRAN, EMBER, .35)]
        for sx in (-1, 1):  # torus moulding on the corners
            o.append(beam((x + sx * 8.0, 0, 4.55), (x + sx * 6.95, 21, 3.95), .42, TURQ, TURQ, 2.0))
        # giant relief figures: a king with double crown striding inwards
        for zf in (1, -1):
            z = lambda y: zf * (4.5 - .03 * y + .14)
            c, e = (GOLD, AMBER) if zf > 0 else (TURQ, TURQ)
            for a, b, t in (((0, 9.2), (0, 14.2), 1.7), ((-.5, 9.2), (-1.9, 2.4), .95), ((.5, 9.2), (1.7, 2.4), .95), ((-.2, 13.8), (-3.6, 12.4), .7), ((.2, 13.8), (2.4, 11.0), .7),
                            ((2.4, 11.0), (3.4, 12.6), .7)):
                o.append(beam((x - s * a[0], a[1], z(a[1])), (x - s * b[0], b[1], z(b[1])), t, c, e, 1.0))
            o += [ball(x, 15.4, z(15.4), [1.0, 1.15, .35], c, e, 1.1), box(x + s * .1, 16.1, z(17), 1.7, 1.3, .4, CRIM, CRIM, 1.5), box(x + s * .3, 17.3, z(18), .85, 2.0, .4, IVORY, IVORY, 1.2, top=.55),
                  beam((x - s * 3.6, 15.6, z(12)), (x - s * 3.6, 2.4, z(12)), .28, TURQ if zf > 0 else GOLD, TURQ if zf > 0 else GOLD, 1.9),
                  box(x, 9.0, z(9), 2.4, .5, .5, CRIM, CRIM, 1.6)]
            for k, xx in enumerate((-5.6, 5.4) if zf > 0 else ()):  # hieroglyph columns
                o += glyph_column(x + xx, 4.0, z(8) + zf * .1, 1.25, 6, (TURQ, GOLD, ROSE), seed=k * 2 + (s > 0), g=1.9)
        # flag poles with long pennants
        for xx in (-4.4, 4.6):
            o += [beam((x + xx, 0, 5.2), (x + xx, 30, 4.9), .42, '#7A4A2C', AMBER, .5), ball(x + xx, 30.3, 4.9, .55, GOLD, GOLD, 2.0, seg=7, rings=4)]
            for j, c in enumerate((CRIM, GOLD, TURQ)):
                o.append(box(x + xx + 1.7, 28.2 - j * .95, 4.9, 3.2 - j * .5, .85, .14, c, c, 1.3))
    # lintel, cavetto cornice and the winged sun
    o += [box(0, 10.0, 0, 15.6, 4.4, 8.2, B, FLOOD, .5), box(0, 14.4, 0, 16.2, .6, 8.6, TURQ, TURQ, 1.5), box(0, 15.0, 0, 16.0, 1.8, 8.8, '#C9A268', FLOOD, .65, top=1.08)]
    for f in (1, -1):
        o += winged_disc(0, 12.3, f * 4.25, 15.0, f, 1.7)
        for s in (-1, 1):
            o += [beam((s * 7.3, .2, f * 4.3), (s * 7.3, 10.0, f * 4.3), .42, GOLD, GOLD, 2.2), *glyph_column(s * 7.32, 2.0, f * 3.2, 1.0, 5, (TURQ, ROSE), seed=3, g=1.7, side=True)]
        o.append(beam((-7.3, 9.9, f * 4.3), (7.3, 9.9, f * 4.3), .4, GOLD, GOLD, 2.2))
    # seated colossi and two obelisks
    for s in (-1, 1):
        o += colossus(s * 10.6, 0, 9.4, 9.5)
        o += obelisk(s * 13.2, 0, 21, 25, 2.5, seed=2 if s > 0 else 5)
    return o


def colossus(x, y, z, h, c='#BE8B5A', e=FLOOD, g=.62, n=1):
    """Seated king, hands on knees, front = +z * n."""
    k = h / 10
    b = lambda dx, yy, dz, w, hh, d, col=c, em=e, gl=g, **q: box(x + dx * k, y + yy * k, z + n * dz * k, w * k, hh * k, d * k, col, em, gl, **q)
    o = [b(0, 0, 0, 4.6, 1.0, 6.4, STONE), b(0, 1.0, -.9, 4.0, 3.2, 3.8, '#A8784A'), b(0, 4.2, -2.4, 3.6, 2.6, .9, '#A8784A'),
         b(0, 4.0, -.9, 3.0, 3.1, 1.9, top=1.18), b(0, 7.0, -.8, 1.5, .5, 1.3), b(0, 7.4, -.6, 1.6, 1.7, 1.5, '#D09C68', e, g + .15),
         b(0, 7.0, -1.1, 3.0, 1.1, 1.0, GOLD, GOLD, .9), b(0, 8.1, -1.0, 2.6, 1.0, 1.3, LAPIS, LAPIS, .8), b(0, 9.1, -.9, 2.0, .7, 1.5, GOLD, GOLD, 1.0), b(0, 9.0, -.05, .3, .9, .3, TURQ, TURQ, 2.0)]
    for s in (-1, 1):
        o += [b(s * .85, 4.0, 1.0, 1.25, 1.2, 3.2), b(s * .85, 1.0, 2.2, 1.1, 3.2, 1.1), b(s * .85, 1.0, 2.9, 1.15, .7, 1.6), b(s * 1.95, 4.6, -.5, .8, 2.3, 1.0), b(s * 1.75, 5.2, .9, .7, .7, 2.6),
              b(s * .38, 8.15, .2, .3, .22, .1, TURQ, TURQ, 2.2)]
    return o


def hypostyle(n=6, step=6.4, ledge=8.8):
    """Granite pillar hall behind the gate, open to the sky: T-shaped pillars
    and lintels as in the valley temple (widened), along +-z."""
    o = []
    L = (n - 1) * step
    for s in (-1, 1):
        o += [row(box(s * 8.6, 0, -L / 2, 1.9, 8.0, 1.9, GRAN, '#FF7A52', .42), n, [0, 0, step]), box(s * 8.6, 8.0, 0, 2.1, 1.6, L + 2.4, '#9E5744', '#FF7A52', .5),
              row(box(s * 8.6, .9, -L / 2, 2.05, .35, 2.05, GOLD, GOLD, 1.6), n, [0, 0, step]), row(box(s * 8.6, 7.2, -L / 2, 2.05, .35, 2.05, TURQ, TURQ, 1.6), n, [0, 0, step]),
              box(s * 8.6, 9.6, 0, 2.3, .28, L + 2.8, GOLD, GOLD, 1.5),
              box(s * 13.2, 0, 0, 1.4, 6.6, L + 6, LIME, FLOOD, .3)]
        for i in range(n - 1):  # seated Khafre statues between the pillars
            z = -L / 2 + (i + .5) * step
            o += [box(s * 11.3, 0, z, 1.6, 2.2, 1.5, '#3E4A54', TURQ, .5), box(s * 11.5, 2.2, z, .9, 1.6, 1.2, '#4C5A64', TURQ, .6), ball(s * 11.4, 4.2, z, .52, '#5E6E78', TURQ, .8, seg=7, rings=4)]
    return o


def star_gallery(L=34, down=12.0):
    """A stretch of Khafre's covered causeway: painted walls, a ceiling of
    five-pointed stars and the slit of light that real causeways had."""
    o = []
    for s in (-1, 1):
        o += [box(s * 8.1, -down, 0, 1.5, down + 8.4, L, LIME, FLOOD, .34), box(s * 7.32, .5, 0, .12, .3, L, GOLD, GOLD, 1.8), box(s * 7.32, 6.6, 0, .12, .3, L, TURQ, TURQ, 1.8),
              box(s * 5.0, 8.4, 0, 7.8, 1.3, L, '#1A2A66', LAPIS, .28), box(s * 5.0, 9.7, 0, 8.4, .5, L + .8, LIME, FLOOD, .5)]
        for f in (-1, 1):
            o += [box(s * 8.1, 0, f * (L / 2), 1.9, 8.6, .8, GRAN, '#FF7A52', .5), beam((s * 7.0, 0, f * (L / 2 + .5)), (s * 7.0, 8.4, f * (L / 2 + .5)), .34, GOLD, GOLD, 2.2)]
        for i in range(int(L / 4.2)):
            z = -L / 2 + 2.6 + i * 4.2
            o += glyph(i * 3 + (s > 0), s * 7.3, 3.4, z, 2.0, (GOLD, TURQ, CRIM)[i % 3], 1.8, side=True)
            for j in range(3):  # ceiling stars
                x = s * (2.4 + 2.0 * j)
                zz = z + (j % 2) * 2.0 - .8
                o += [box(x, 8.22, zz, .85, .16, .24, GOLD, GOLD, 2.4), box(x, 8.2, zz, .24, .16, .85, GOLD, GOLD, 2.4)]
        o.append(box(s * 1.0, 8.3, 0, .22, .3, L, IVORY, IVORY, 2.2))
    for f in (-1, 1):
        o += [beam((-7.0, 8.3, f * (L / 2 + .5)), (7.0, 8.3, f * (L / 2 + .5)), .36, GOLD, GOLD, 2.2), box(0, 9.4, f * (L / 2 - .4), 17.8, 2.4, 1.6, '#C9A268', FLOOD, .6, top=1.05)]
        o += winged_disc(0, 10.7, f * (L / 2 + .4), 14.0, f, 1.35)
    return o


def sun_gate(R=11.6):
    """Akhet portal (invented): a ring of light between two hills, carried by
    winged Maat feathers. The hero runs through the sun."""
    cy = 6.0
    o = []
    for z, t, c, e, g in ((0, .75, GOLD, AMBER, 1.7), (.9, .22, IVORY, IVORY, 2.4), (-.9, .22, IVORY, IVORY, 2.4)):
        o.append(ring(0, cy, z, R, t, c, e, g, seg=40, sides=6))
    o.append(ring(0, cy, 0, R + 1.7, .28, CRIM, CRIM, 2.0, seg=40))
    for k in range(20):  # rays
        a = math.radians(-14 + 208 * k / 19)
        r0, r1 = R + 2.3, R + (4.4 if k % 2 else 3.3)
        o.append(beam((r0 * math.cos(a), cy + r0 * math.sin(a), 0), (r1 * math.cos(a), cy + r1 * math.sin(a), 0), .42, (TURQ, GOLD, CRIM)[k % 3], (TURQ, GOLD, CRIM)[k % 3], 2.0))
    for s in (-1, 1):
        # the two hills of the horizon sign
        o += [prism([[s * 7.6, -2.6], [s * 30, -2.6], [s * 30, 2.6], [s * 7.6, 2.6]][:: s], 0, 1.4, STONE, FLOOD, .4),
              box(s * 19.0, 1.4, 0, 17, 9.5, 4.4, '#C08A50', FLOOD, .42, top=.32), box(s * 27.5, 1.4, 0, 10, 5.2, 4.0, '#B07C46', FLOOD, .4, top=.35)]
        for f in (-1, 1):
            o += poly([(s * 10.6, 1.4, f * 2.3), (s * 16.2, 10.9, f * .85), (s * 21.7, 10.9, f * .85), (s * 27.4, 1.5, f * 2.3)], .34, EMBER, EMBER, 2.0)
            o += glyph_column(s * 19, 2.6, f * 2.2, 2.1, 2, (TURQ, GOLD), seed=1 if s > 0 else 4)
        # long wings sweeping out of the ring
        for k, c in enumerate((TURQ, GOLD, CRIM, TURQ)):
            y0 = cy + R * .72 - k * 1.7
            x0 = math.sqrt(max(1, R * R - (y0 - cy) ** 2)) + 1.2
            pts = [(s * x0, y0, 0), (s * (x0 + 7 - k * .6), y0 + 4.2 - k * .4, 0), (s * (x0 + 17 - k * 2.2), y0 + 5.0 - k * 1.1, 0)]
            o += poly(pts, .85, c, c, 1.35)
        for i in range(9):
            x0 = R + 3.0 + i * 1.75
            y1 = cy + R * .72 + 1.2 + min(3.6, i * .9)
            o.append(beam((s * x0, y1, .1), (s * (x0 + 1.5), y1 - 5.6 + i * .32, .1), .5, (GOLD, CRIM, TURQ)[i % 3], (GOLD, CRIM, TURQ)[i % 3], 1.2))
    o += [cyl_disc(0, cy + R + 1.8, 0, 2.0, GOLD, EMBER, 2.4), ring(0, cy + R + 1.8, 0, 2.5, .22, GOLD, GOLD, 2.6, seg=20)]
    return o


def ruin_temple(w, d, seed=1, h=5.5, color='#C29A60', e=FLOOD, columns=5):
    """Roofless megalithic temple w x d (x, z): broken walls and pillar stumps."""
    o = [box(0, 0, 0, w, .8, d, STONE, e, .28)]
    u = lambda k: ((seed * 7919 + k * 2654435761) % 997) / 997
    k = 0
    for s in (-1, 1):
        for L, horiz in ((w, True), (d, False)):
            n = max(2, int(L / 8))
            for i in range(n):
                k += 1
                hh = h * (.45 + .75 * u(k))
                t = -L / 2 + (i + .5) * L / n
                if horiz:
                    o.append(box(t, .8, s * (d / 2 - 1.2), L / n * .98, hh, 2.4, color, e, .3 + .1 * u(k + 50)))
                else:
                    o.append(box(s * (w / 2 - 1.2), .8, t, 2.4, hh, L / n * .98, color, e, .3 + .1 * u(k + 50)))
    for i in range(columns):
        for s in (-1, 1):
            k += 1
            t = -w / 2 + (i + 1) * w / (columns + 1)
            hh = h * (.5 + .9 * u(k))
            o += [box(t, .8, s * d * .2, 1.5, hh, 1.5, GRAN, '#FF7A52', .42), box(t, .8 + hh, s * d * .2, 1.7, .22, 1.7, GOLD, GOLD, 1.2)]
    for s in (-1, 1):
        o.append(box(0, .9, s * d * .2 + s * 2.6, w * .8, .3, .4, TURQ, TURQ, .9))
    return o


def khentkawes():
    """Tomb of Queen Khentkawes: a rock-cut base with a mastaba on top."""
    o = [box(0, 0, 0, 46, 10, 46, '#B98D55', FLOOD, .32, top=.95), box(-1.5, 10, 0, 29, 7.5, 24, '#CBA268', FLOOD, .4, top=.93), box(-1.5, 17.5, 0, 27, .5, 22.5, GOLD, GOLD, 1.3), box(-1.5, 18.0, 0, 26.2, .1, 21.7, '#B98D55', FLOOD, .3)]
    for s in (-1, 1):
        for a, b in (((s * 23, 0, -23), (s * 21.9, 10, -21.9)), ((s * 23, 0, 23), (s * 21.9, 10, 21.9))):
            o.append(beam(a, b, .5, AMBER, AMBER, 1.6))
        o += [beam((s * 21.9, 10.1, -21.9), (s * 21.9, 10.1, 21.9), .4, AMBER, AMBER, 1.3), beam((-21.9, 10.1, s * 21.9), (21.9, 10.1, s * 21.9), .4, AMBER, AMBER, 1.3)]
        # panelled niches with false doors
        o.append(row(box(-17.5, .6, s * 22.9, 2.6, 6.4, .7, DARK, AMBER if s > 0 else EMBER, 1.1), 6, [7, 0, 0]))
        o.append(row(box(-14.0, .6, s * 22.8, 1.0, 7.4, 1.0, '#D0A66C', FLOOD, .5), 5, [7, 0, 0]))
    o += [box(-23.1, 1.0, 0, .6, 6, 4, DARK, TURQ, 1.4), box(23.1, 1.0, 6, .6, 6, 4, DARK, TURQ, 1.4)]
    return o


def solar_barque(L=46.0):
    """Khufu's 43 m cedar ship as the barque of Ra, afloat on light. Lies along
    x with the prow at +x; y = 0 is the keel."""
    WOOD, H = '#8A5530', L / 2
    o = []
    N = 14
    sheer = lambda t: 1.7 + 4.6 * abs(t) ** 2.3 * (1.0 if t > 0 else 1.15)  # deck line
    keel = lambda t: .0 + 3.9 * abs(t) ** 2.6
    half = lambda t: 2.9 * math.sqrt(max(0.0, 1 - abs(t) ** 2.4)) + .22
    ts = [-1 + 2 * i / N for i in range(N + 1)]
    for a, b in zip(ts, ts[1:]):
        m = (a + b) / 2
        x0, x1 = a * H * .92, b * H * .92
        ym0, ym1 = keel(m), sheer(m)
        o.append(box((x0 + x1) / 2, ym0, 0, x1 - x0 + .06, ym1 - ym0, half(m) * 2, WOOD, FLOOD, .55, top=1.12))
        for s in (-1, 1):
            o += [beam((x0, sheer(a), s * half(a) * 1.08), (x1, sheer(b), s * half(b) * 1.08), .36, GOLD, GOLD, 2.0),
                  beam((x0, (sheer(a) + keel(a)) / 2, s * half(a) * 1.08), (x1, (sheer(b) + keel(b)) / 2, s * half(b) * 1.08), .24, TURQ, TURQ, 1.6)]
    # prow: a tall papyrus umbel; stern: curling inward
    e0 = H * .92
    o += poly([(e0 - .4, sheer(1) - 2.6, 0), (e0 + 1.6, sheer(1) + 1.4, 0), (e0 + 1.9, sheer(1) + 5.2, 0)], 1.0, WOOD, AMBER, .8)
    o += [cyl(e0 + 1.9, sheer(1) + 5.2, 0, .6, 1.7, TURQ, TURQ, 1.6, top=1.7, seg=8), cyl(e0 + 1.9, sheer(1) + 6.9, 0, 1.7, .35, GOLD, GOLD, 2.2, seg=8)]
    o += poly([(-e0 + .4, sheer(-1) - 2.8, 0), (-e0 - 1.9, sheer(-1) + 1.4, 0), (-e0 - 1.7, sheer(-1) + 4.6, 0), (-e0 + .8, sheer(-1) + 6.4, 0), (-e0 + 2.6, sheer(-1) + 5.4, 0)], 1.0, WOOD, AMBER, .8)
    o.append(cyl(-e0 + 2.9, sheer(-1) + 4.0, 0, .3, 1.3, TURQ, TURQ, 1.6, top=1.2, seg=8))
    # deckhouse with a golden canopy and Ra's disc
    o += [box(-1.5, 2.0, 0, 11, 3.6, 3.8, '#6E3F24', AMBER, .5), box(-1.5, 5.6, 0, 12, .5, 4.6, GOLD, GOLD, 1.6), row(box(-6.2, 2.4, 2.0, .9, 2.6, .2, DARK, AMBER, 1.8), 6, [1.9, 0, 0]),
          row(box(-6.2, 2.4, -2.0, .9, 2.6, .2, DARK, AMBER, 1.8), 6, [1.9, 0, 0]), row(cyl(7.0, 2.0, 0, .2, 4.0, GOLD, GOLD, 1.4, seg=6), 3, [2.4, 0, 0]), box(9.4, 6.0, 0, 6.6, .3, 3.4, CRIM, CRIM, 1.2)]
    for i in range(5):  # oars
        for s in (-1, 1):
            x = -9 + i * 4.6
            o += [beam((x, 2.6, s * 2.6), (x - 2.4, -2.6, s * 7.0), .24, '#C08A50', AMBER, .8), box(x - 2.6, -3.6, s * 7.4, .8, 1.5, .2, GOLD, GOLD, 1.4)]
    return o


def anubis(x, y, z, h=5.0, c='#20222C', e=GOLD, n=1):
    """Recumbent jackal on a shrine, front = +z * n."""
    k = h / 5
    b = lambda dx, yy, dz, w, hh, d, col=c, em=TURQ, gl=.18, **q: box(x + dx * k, y + yy * k, z + n * dz * k, w * k, hh * k, d * k, col, em, gl, **q)
    return [b(0, 0, 0, 2.6, 1.7, 5.6, '#C79A5C', FLOOD, .5), b(0, 1.7, 0, 2.9, .3, 5.9, e, e, 1.7), b(0, 2.0, -.6, 1.4, 1.2, 3.6), b(-.5, 2.0, 2.0, .45, .5, 1.8), b(.5, 2.0, 2.0, .45, .5, 1.8),
            b(0, 2.6, 1.0, 1.1, 2.0, 1.1, top=.75), b(0, 4.2, 1.2, .95, .8, 1.0), b(0, 4.2, 2.0, .5, .45, 1.1), b(-.32, 4.9, .95, .26, 1.3, .4, c, e, .7, top=.3), b(.32, 4.9, .95, .26, 1.3, .4, c, e, .7, top=.3),
            b(0, 3.5, 1.05, 1.2, .3, 1.2, e, e, 1.9), b(-.28, 4.6, 1.72, .16, .14, .1, CRIM, CRIM, 2.6), b(.28, 4.6, 1.72, .16, .14, .1, CRIM, CRIM, 2.6)]


def camel(x, z, s=1.0, y=0.0, rider=CRIM, c='#B07A45', e=AMBER, g=.45, yaw=None):
    """Camel with a tasselled saddle and rider, walking along +x."""
    P = lambda a, b, d: (x + a * s, y + b * s, z + d * s)
    o = [ball(*P(0, 1.75, 0), [1.05 * s, .55 * s, .45 * s], c, e, g, seg=8, rings=5), ball(*P(0, 2.25, 0), [.5 * s, .45 * s, .34 * s], c, e, g, seg=8, rings=4),
         beam(P(.9, 1.75, 0), P(1.45, 1.55, 0), .34 * s, c, e, g), beam(P(1.45, 1.5, 0), P(1.72, 2.6, 0), .28 * s, c, e, g), beam(P(1.62, 2.62, 0), P(2.2, 2.5, 0), .28 * s, c, e, g),
         box(*P(0, 2.05, 0), 1.3 * s, .3 * s, 1.0 * s, rider, rider, 1.5), box(*P(0, 1.4, 0), .9 * s, .7 * s, 1.06 * s, TURQ, TURQ, .8),
         box(*P(0, 2.6, 0), .5 * s, .8 * s, .45 * s, IVORY, IVORY, .5, top=.8), ball(*P(0, 3.6, 0), .22 * s, '#8A5A3A', AMBER, .5, seg=7, rings=4), box(*P(0, 3.68, 0), .46 * s, .2 * s, .46 * s, IVORY, IVORY, .9)]
    for i, (a, b, d) in enumerate(((.75, .25, .22), (.75, -.2, -.22), (-.75, -.25, .22), (-.75, .22, -.22))):
        o += [beam(P(a, 1.5, d), P(a + b * .4, .8, d), .2 * s, c, e, g), beam(P(a + b * .4, .8, d), P(a + b, 0, d), .15 * s, c, e, g)]
    return o


def tent(x, z, r, h, a, b):
    """Round Bedouin tent in khayamiya colours."""
    o = [cyl(x, 0, z, r, h * .45, a, a, .35, seg=10), cyl(x, h * .45, z, r * 1.12, h * .55, b, b, .5, top=.15, seg=10), cyl(x, h * .43, z, r * 1.13, .22, GOLD, GOLD, 1.6, seg=10),
         ball(x, h * 1.02, z, .3, GOLD, GOLD, 2.4, seg=6, rings=4)]
    o.append(around(box(0, .1, .02, r * .22, h * .36, .1, TURQ, TURQ, .9), 5, r))
    return o


def palm(x, z, h=9.0, lean=.0, y=0.0, n=7):
    """Date palm lit from below."""
    a = lean
    top = (x + math.cos(a) * h * .10, y + h, z + math.sin(a) * h * .10)
    mid = (x + math.cos(a) * h * .03, y + h * .5, z + math.sin(a) * h * .03)
    G = '#3C7A34'
    s = h / 9
    return [beam((x, y, z), mid, .62 * s, '#7A5432', AMBER, .5), beam(mid, top, .5 * s, '#7A5432', AMBER, .28),
            around(beam((0, top[1] - .1, -1.0 * s), (0, top[1] + .95 * s, .7 * s), .34 * s, G, '#4FD06A', .34), n, 1.0 * s, top[0], top[2]),
            around(beam((0, top[1] + .95 * s, -.3 * s), (0, top[1] + .25 * s, 1.7 * s), .4 * s, G, '#3FC070', .28), n, 2.0 * s, top[0], top[2]),
            around(beam((0, top[1] + .25 * s, -.3 * s), (0, top[1] - 1.6 * s, .8 * s), .3 * s, '#2F6A34', '#35A868', .22), n, 4.0 * s, top[0], top[2]),
            around(box(0, top[1] - 1.0 * s, 0, .4 * s, .9 * s, .4 * s, '#8A4A20', EMBER, .9), 3, .6 * s, top[0], top[2])]


# --------------------------------------------------------------------- Cairo
def minaret(x, z, h, r, e=GREEN, y=0.0, body='#D8B884'):
    """Mamluk minaret: square, octagonal and round storeys, two balconies and a
    bulb with a crescent."""
    a, b, c = y + h * .42, y + h * .68, y + h * .84
    o = [box(x, y, z, r * 2, h * .42, r * 2, body, FLOOD, .36), box(x, a - .3, z, r * 2.7, .7, r * 2.7, body, e, .6), cyl(x, a + .4, z, r * .92, h * .26 - .4, '#C9A06C', FLOOD, .4, seg=8),
         cyl(x, b - .8, z, r * .95, .9, body, FLOOD, .6, top=r * 1.45, seg=8), cyl(x, b + .1, z, r * 1.5, .3, e, e, 2.0, seg=8), cyl(x, b + .4, z, r * .62, h * .16 - .4, body, FLOOD, .5, seg=8),
         cyl(x, c - .5, z, r * .65, .6, body, FLOOD, .6, top=r * 1.0, seg=8), cyl(x, c + .1, z, r * 1.05, .25, e, e, 2.0, seg=8),
         ball(x, c + h * .055, z, [r * .62, h * .055, r * .62], '#CFE8D8', e, .9, seg=8, rings=5), cyl(x, c + h * .1, z, .12, h * .06, GOLD, GOLD, 2, seg=4),
         ring(x, c + h * .175, z, r * .4, r * .09, GOLD, GOLD, 2.4, seg=12)]
    for i in range(3):
        yy = y + h * (.08 + .11 * i)
        o += [box(x, yy, z, r * 2.06, h * .06, r * .5, DARK, e, 1.2), box(x, yy, z, r * .5, h * .06, r * 2.06, DARK, e, 1.2)]
    o += [row(box(x, y + h * .035, z, r * 2.05, .35, r * 2.05, CRIM, CRIM, .7), 4, [0, h * .1, 0]), around(box(0, a + h * .07, 0, r * .3, h * .12, .2, DARK, LIT, 1.5), 8, r * .88, x, z)]
    return o


def bab():
    """Twin-minaret gate between city and desert (invented, after the Mamluk
    gates of old Cairo). Opening 14.8 x 10.5 m, front = +z faces the runner."""
    B, C = '#CFA873', '#8C4634'
    o = [arch(0, 0, 0, 17.6, 14.0, 9.0, 14.8, 10.4, B, FLOOD, .4, seg=10)]
    for i in range(5):  # striped ablaq masonry
        o.append(box(0, 11.0 + i * 1.15, 0, 17.8, .55, 9.2, C, EMBER, .5))
    o += [box(0, 16.6, 0, 18.2, .5, 9.6, TURQ, TURQ, 1.6), box(0, 17.1, 0, 17.6, .1, 9.0, B, FLOOD, .3)]
    for s in (-1, 1):
        x = s * 13.4
        o += [cyl(x, 0, 0, 5.0, 17.2, B, FLOOD, .38, seg=14), *[cyl(x, 2.0 + 2.6 * k, 0, 5.06, 1.1, C, EMBER, .42, seg=14) for k in range(6)], cyl(x, 17.2, 0, 5.0, 1.6, B, FLOOD, .6, top=5.8, seg=14),
              cyl(x, 18.8, 0, 5.7, .5, TURQ, TURQ, 1.6, seg=14), box(s * 26, 0, 0, 16, 11.5, 5, B, FLOOD, .3), *move(minaret(0, 0, 27, 1.75, GREEN), x, 18.8, 0)]
        o += [row(box(s * 26 - 6.6, 11.5, 0, 1.6, 1.7, 5, B, FLOOD, .5, top=.6), 5, [3.3, 0, 0])]
        for f in (-1, 1):
            o += [arch(s * 26, 0, f * 2.6, 6.0, 7.6, .5, 3.6, 5.6, '#7C4632', TURQ, .5, seg=6), box(s * 26, .2, f * 2.45, 3.4, 5.0, .3, DARK, AMBER, 1.2)]
            o += fanous(s * 9.0, 9.6, f * 6.3, 1.25, hang=2.4)
    r = 7.4
    for f in (-1, 1):  # neon tracing the arch, medallions, star
        z = f * 4.62
        pts = [(-r, 0, z), (-r, 3.0, z)] + [(-r * math.cos(math.pi * i / 10), 3.0 + r * math.sin(math.pi * i / 10), z) for i in range(1, 10)] + [(r, 3.0, z), (r, 0, z)]
        o += poly(pts, .42, GOLD, GOLD, 2.3)
        for k in (-1, 1):
            o += star8(k * 6.2, 12.6, z + f * .15, 1.15, CRIM if k > 0 else TURQ)
        o += star8(0, 13.2, z + f * .3, 1.9, GOLD)
    return o


def star8(x, y, z, r, e, g=2.0):
    """Eight-pointed star (khatim) of two crossed squares, facing +-z."""
    out = []
    for off in (0, 45):
        q = [(x + r * math.cos(math.radians(a + off)), y + r * math.sin(math.radians(a + off)), z) for a in (45, 135, 225, 315, 405)]
        out += poly(q, r * .16, e, e, g)
    return out


def fanous(x, y, z, r, hang=0.0, tint=(CRIM, TURQ, GOLD)):
    """Ramadan lantern: pierced brass with coloured glass; centre at y."""
    o = [cyl(x, y - r * .95, z, r * .5, r * .22, GOLD, GOLD, 1.2, top=r * .72, seg=6), cyl(x, y - r * .73, z, r * .5, r * .95, tint[0], tint[0], 1.5, top=r * .78, seg=6),
         cyl(x, y + r * .22, z, r * .84, r * .14, GOLD, GOLD, 1.8, seg=6), cyl(x, y + r * .36, z, r * .74, r * .42, tint[1], tint[1], 1.4, top=r * .3, seg=6), ball(x, y + r * .86, z, r * .16, GOLD, GOLD, 2.2, seg=6, rings=4),
         around(box(0, y - r * .7, 0, r * .1, r * .92, r * .1, GOLD, GOLD, 1.6), 6, r * .68, x, z)]
    if hang:
        o.append(beam((x, y + r, z), (x, y + r + hang, z), .08, '#8A6A3A', AMBER, .6))
    return o


def mosque():
    """Neighbourhood mosque (invented): striped walls, carved dome, minaret."""
    B, C = '#D6B27C', '#9A4F38'
    o = [box(0, 0, 0, 26, 11, 24, B, FLOOD, .32), *[box(0, 1.6 + k * 2.4, 0, 26.2, 1.0, 24.2, C, EMBER, .34) for k in range(4)], box(0, 11, 0, 26.8, .45, 24.8, GREEN, GREEN, 1.3), box(0, 11.45, 0, 26.2, .1, 24.2, '#8A7050', FLOOD, .2),
         row(box(-12, 11.5, 12, 1.4, 1.5, .8, B, FLOOD, .5, top=.4), 9, [3, 0, 0]), row(box(-12, 11.5, -12, 1.4, 1.5, .8, B, FLOOD, .5, top=.4), 9, [3, 0, 0]),
         box(-3, 11, -2, 13, 3.6, 13, B, FLOOD, .4), cyl(-3, 14.6, -2, 6.0, 3.4, B, FLOOD, .5, seg=16), around(box(0, 15.0, 0, 1.1, 2.4, .3, DARK, LIT, 1.7), 10, 6.0, -3, -2)]
    for k in range(6):  # ribbed, slightly pointed dome
        a0, a1 = k / 6, (k + 1) / 6
        rr = lambda t: 6.3 * math.cos(t * math.pi / 2) ** .8 + .12
        yy = lambda t: 18.0 + 8.6 * math.sin(t * math.pi / 2)
        o.append(cyl(-3, yy(a0), -2, rr(a0), yy(a1) - yy(a0), '#C8D8C4' if k % 2 else '#A9C8B4', GREEN, .34, top=rr(a1), seg=16))
    o += [cyl(-3, 26.6, -2, .16, 2.4, GOLD, GOLD, 2, seg=4), ring(-3, 29.9, -2, .95, .2, GOLD, GOLD, 2.4, seg=14)]
    for z, f in ((12.1, 1), (-12.1, -1)):
        o += [row(arch(-9.5, .2, z, 3.6, 8.0, .4, 2.2, 6.4, B, FLOOD, .55, seg=6), 4, [6.3, 0, 0]), row(box(-9.5, .2, z - f * .1, 2.2, 5.8, .3, DARK, GREEN, .8), 4, [6.3, 0, 0])]
    return o + minaret(10, -9, 46, 2.3, GREEN)


def felucca(x, z, s=1.0, sail=IVORY, yaw90=False):
    """Little Nile sailing boat with a lateen sail, hull along z."""
    o = [box(x, .1, z, 2.0 * s, .9 * s, 7 * s, '#E8E0D0', TURQ, .5, top=1.12), box(x, .2, z + 4.0 * s, 1.2 * s, .8 * s, 1.6 * s, '#E8E0D0', TURQ, .5, top=.6), box(x, 1.0 * s, z, 2.3 * s, .14, 7.4 * s, CRIM, CRIM, 1.5),
         beam((x, .8 * s, z + .8 * s), (x, 6.2 * s, z + .8 * s), .16 * s, '#8A5A30', AMBER, .5), beam((x, 1.8 * s, z + 3.4 * s), (x, 11 * s, z - 1.6 * s), .14 * s, '#8A5A30', AMBER, .5)]
    for i in range(6):  # lateen sail in strips
        f0, f1 = i / 6, (i + 1) / 6
        y0, y1 = 2.0 + 8.8 * f0, 2.0 + 8.8 * f1
        zl = 3.2 - 4.8 * (f0 + f1) / 2
        w = 5.2 * (1 - (f0 + f1) / 2)
        o.append(box(x, y0 * s, z + (zl - w / 2) * s, .12, (y1 - y0) * s, w * s, sail, sail if i % 2 else AMBER, .75))
    return o


def pigeon_loft(x, y, z, h, a=CRIM, b=GOLD):
    """Gheyya: the tall wooden pigeon tower on Cairo's rooftops."""
    o = [row(box(x, y, z, 2.6, .22, 2.6, '#7A5232', AMBER, .5), max(2, int(h / 2.4)), [0, 2.4, 0])]
    for sx in (-1, 1):
        for sz in (-1, 1):
            o.append(beam((x + sx * 1.3, y, z + sz * 1.3), (x + sx * 1.0, y + h, z + sz * 1.0), .2, '#8A5E38', AMBER, .6))
    return o + [box(x, y + h, z, 3.2, 2.0, 3.2, a, a, .55), box(x, y + h + .5, z, 3.3, .35, 3.3, b, b, 1.5), box(x, y + h + 2.0, z, 3.7, .9, 3.7, '#6A4428', b, .4, top=.2),
                beam((x, y + h + 2.9, z), (x, y + h + 4.8, z), .1, b, b, 1.0), box(x + .75, y + h + 4.1, z, 1.4, .8, .08, CRIM, CRIM, 1.6)]


def dish(x, y, z, r=.8, yaw=0.0):
    """Satellite dish (Cairo's rooftops are covered in them)."""
    c, s = math.cos(yaw), math.sin(yaw)
    return [cyl(x, y, z, .07, r * 1.2, '#9AA3AF', COOL, .2, seg=4), ball(x + s * .1, y + r * 1.5, z + c * .1, [r * (.35 + .65 * abs(c)), r, r * (.35 + .65 * abs(s))], '#C9D2DC', COOL, .3, seg=7, rings=3)]


# ------------------------------------------------------------------ vehicles
def wheels(w, zs, r, t=.24):
    o = []
    for z in zs:
        for s in (-1, 1):
            o += [ball(s * (w / 2 - t * .45), r, z, [t * .55, r, r], TYRE, seg=10, rings=6), ball(s * (w / 2 - t * .08), r, z, [t * .3, r * .52, r * .52], '#C9CED8', COOL, .4, seg=8, rings=4)]
    return o


def lamps(w, y, zf, zr, r=.15):
    x = w / 2 - .28
    return [ball(s * x, y, zf, [r, r, .08], '#FFF7DC', '#FFF1C2', 2.6, seg=8, rings=4) for s in (-1, 1)] + [box(s * x, y - .1, zr, .26, .22, .08, CRIM, CRIM, 2.4) for s in (-1, 1)]


GLASS = dict(color='#1B2636', e='#6FD0D8', g=.35)


def tuktuk(body='#1E6FD8', neon=TURQ):
    """Three-wheeled tuk-tuk with a fringed canopy and too many lights."""
    o = [box(0, .3, -.35, 1.28, .5, 1.75, body, body, .4), box(0, .35, .85, .9, .75, .75, body, body, .4, top=.7), box(0, 1.05, 1.0, 1.0, .75, .08, **GLASS), box(0, .8, -.75, 1.1, .55, .5, '#3A1420', CRIM, .5),
         box(0, 1.82, -.2, 1.42, .16, 2.35, '#22222C', neon, .25, top=.94), box(0, 1.72, -.2, 1.48, .1, 2.42, neon, neon, 2.0), box(0, .24, -.3, 1.34, .08, 1.8, GOLD, GOLD, 1.6),
         box(0, .85, -1.24, 1.26, 1.0, .08, body, body, .5), box(0, 1.2, -1.29, .7, .4, .06, GOLD, GOLD, 1.8),
         ball(0, .28, 1.28, [.11, .28, .28], TYRE, seg=10, rings=6), ball(0, .78, 1.26, [.17, .17, .08], '#FFF7DC', '#FFF1C2', 2.8, seg=8, rings=4),
         box(0, .85, .1, .42, .6, .3, '#3B4C7A', TURQ, .4), ball(0, 1.6, .12, .17, '#8A5A3A', AMBER, .6, seg=7, rings=5)]
    for s in (-1, 1):
        o += [beam((s * .5, 1.05, 1.02), (s * .62, 1.8, .9), .07, '#C9CED8'), beam((s * .64, .8, -1.2), (s * .66, 1.8, -1.3), .07, '#C9CED8'), row(ball(s * .72, 1.62, -1.25, .07, CRIM, CRIM, 2.4, seg=5, rings=3), 6, [0, 0, .42]),
              box(s * .52, .5, -1.27, .2, .16, .06, CRIM, CRIM, 2.4)]
    return o + wheels(1.3, (-.8,), .28, .2)


def microbus():
    """White-and-blue shared microbus with a loaded roof rack."""
    W = '#E9EDF0'
    o = [box(0, .34, 0, 1.75, .78, 4.7, W, COOL, .22), box(0, .62, 0, 1.79, .26, 4.72, '#1D66C8', LAPIS, 1.0), box(0, 1.12, -.15, 1.68, .72, 4.2, **GLASS, top=.94), box(0, 1.84, -.2, 1.62, .14, 4.1, W, COOL, .3),
         box(0, 1.2, 1.98, 1.5, .62, .1, '#22344C', '#6FD0D8', .6), box(0, 1.98, -.3, 1.4, .08, 3.0, '#5A6270', COOL, .3), box(-.2, 2.06, -.9, .8, .42, .9, CRIM, CRIM, .7), box(.25, 2.06, .2, .7, .34, .8, GOLD, GOLD, .8),
         box(-.25, 2.06, .5, .5, .5, .5, TURQ, TURQ, .7), box(0, 1.9, 1.62, .8, .2, .1, AMBER, AMBER, 2.4)]
    for s in (-1, 1):
        o.append(row(box(s * .83, 1.12, -1.95, .06, .72, .12, W, COOL, .3), 5, [0, 0, .95]))
    return o + wheels(1.76, (1.45, -1.45), .33) + lamps(1.76, .74, 2.38, -2.38, .15)


def taxi():
    """Cairo's old black-and-white saloon with a roof rack."""
    K, W = '#0B0B0F', '#F1EFE8'
    o = [box(0, .34, 0, 1.68, .5, 4.2, K, '#1A1A22', .5), box(0, .6, 1.52, 1.66, .22, 1.1, W, IVORY, .5, top=.96), box(0, .6, -1.52, 1.66, .22, 1.1, W, IVORY, .5, top=.96), box(0, .46, 0, 1.72, .12, 3.0, W, IVORY, .7),
         box(0, .84, -.1, 1.5, .56, 2.1, **GLASS, top=.84), box(0, 1.4, -.1, 1.28, .08, 1.7, W, IVORY, .6), box(0, 1.48, .1, .66, .24, .26, AMBER, AMBER, 2.6), box(0, 1.5, -.55, 1.2, .07, .9, '#8C94A0', COOL, .4),
         box(0, .3, 2.12, 1.6, .16, .1, '#C9CED8', COOL, .6), box(0, .3, -2.12, 1.6, .16, .1, '#C9CED8', COOL, .6), box(0, .18, 0, 1.3, .05, 3.6, GOLD, GOLD, 1.6)]
    return o + wheels(1.7, (1.28, -1.28), .31) + lamps(1.7, .62, 2.12, -2.12, .16)


def market_cart():
    """Motor tricycle piled with oranges and watermelons."""
    o = [box(0, .45, -.55, 1.5, .5, 2.0, '#1F8F6A', GREEN, .5), box(0, .9, -.55, 1.56, .1, 2.06, GOLD, GOLD, 1.6), box(0, .4, .95, .5, .5, .9, CRIM, CRIM, .6, top=.8), beam((-.4, 1.15, 1.05), (.4, 1.15, 1.05), .08, '#C9CED8'),
         ball(0, .28, 1.35, [.1, .28, .28], TYRE, seg=10, rings=6), ball(0, .85, 1.42, [.15, .15, .08], '#FFF7DC', '#FFF1C2', 2.8, seg=8, rings=4), box(0, .95, .55, .42, .62, .3, '#E8E0D0', IVORY, .5), ball(0, 1.72, .56, .17, '#8A5A3A', AMBER, .6, seg=7, rings=5),
         box(0, 1.8, .56, .4, .1, .4, IVORY, IVORY, 1.0)]
    for i in range(3):
        for j in range(4):
            o.append(ball(-.45 + i * .45, 1.08, -1.3 + j * .48, .25, '#FF8A1E' if (i + j) % 3 else '#2E9E4A', '#FF8A1E' if (i + j) % 3 else GREEN, 1.0, seg=7, rings=4))
    for i in range(2):
        for j in range(3):
            o.append(ball(-.22 + i * .45, 1.4, -1.05 + j * .48, .24, '#FF9A2A' if i != j else '#2E9E4A', '#FF9A2A' if i != j else GREEN, 1.0, seg=7, rings=4))
    return o + wheels(1.5, (-.85,), .3, .2) + [box(s * .55, .55, -1.58, .2, .16, .06, CRIM, CRIM, 2.4) for s in (-1, 1)]


def tram():
    """Old Cairo tram, cream over turquoise, mashrabiya vents, flat roof 3.2 m."""
    T, C = '#127C78', '#F0DDB4'
    o = [box(0, .42, 0, 2.62, 1.0, 13.7, T, TURQ, .26), box(0, 1.42, 0, 2.54, 1.18, 13.5, '#2A2018', '#FFB04C', .8), box(0, 2.6, 0, 2.66, .42, 13.9, C, IVORY, .42), box(0, 3.02, 0, 2.6, .18, 13.8, '#6A6458', AMBER, .16),
         box(0, 1.36, 0, 2.68, .1, 13.8, GOLD, GOLD, 1.7), box(0, 2.96, 0, 2.72, .08, 13.96, CRIM, CRIM, 1.8), box(0, .36, 0, 2.66, .08, 13.6, TURQ, TURQ, 1.6), box(0, .14, 3.7, 1.9, .3, 2.8, '#20232B'), box(0, .14, -3.7, 1.9, .3, 2.8, '#20232B')]
    for s in (-1, 1):
        o.append(row(box(s * 1.28, 1.42, -6.2, .08, 1.18, .16, T, TURQ, .3), 9, [0, 0, 1.55]))
        o.append(row(box(s * 1.335, 2.68, -5.4, .05, .26, .9, '#7A4A28', AMBER, 1.1), 8, [0, 0, 1.55]))
        o.append(row(box(s * 1.32, .66, -5.4, .05, .5, .9, C, IVORY, .6), 8, [0, 0, 1.55]))
        o.append(row(box(s * 1.345, .82, -5.4, .05, .18, .18, CRIM, CRIM, 1.8), 8, [0, 0, 1.55]))
        for z in (2.8, 4.6, -2.8, -4.6):
            o.append(ball(s * .86, .38, z, [.09, .38, .38], '#8A93A3', COOL, .3, seg=10, rings=6))
        z = s * 6.92
        o += [box(0, 1.5, z, 2.2, 1.0, .08, '#20303A', '#6FD0D8', .7), box(0, 2.62, z + s * .06, 1.5, .34, .08, AMBER, AMBER, 2.4), ball(0, .98, z, [.26, .26, .1], '#FFF7DC', '#FFF1C2' if s > 0 else CRIM, 2.8, seg=10, rings=5),
              box(0, 1.5, z + s * .05, .1, 1.0, .06, T), box(0, .42, z + s * .06, 1.7, .22, .14, CRIM, CRIM, .9)]
        o += star8(-.78, .92, z + s * .06, .24, GOLD) + star8(.78, .92, z + s * .06, .24, GOLD)
    return o


# ------------------------------------------------------------ moving hazards
def column_drum(r=1.14):
    """Fluted temple column drum on its side, turning around x: painted bands
    and hieroglyphs."""
    o = [beam((-1.34, 0, 0), (1.34, 0, 0), r * 1.36, '#C49A60', FLOOD, .5)]
    n = 16
    for i in range(n):
        a = 2 * math.pi * i / n
        c, e, g = (('#E0C28C', FLOOD, .55), ('#C89E64', FLOOD, .42))[i % 2]
        o.append(beam((-1.4, math.cos(a) * r * .83, math.sin(a) * r * .83), (1.4, math.cos(a) * r * .83, math.sin(a) * r * .83), r * .34, c, e, g))
    for x, c, t in ((-1.36, GOLD, .13), (1.36, GOLD, .13), (-.98, TURQ, .1), (.98, TURQ, .1), (-.66, CRIM, .07), (.66, CRIM, .07)):
        o.append(ring(x, 0, 0, r, t, c, c, 1.9, axis='x', seg=20, sides=5))
    for i in range(6):  # painted glyphs on the middle band
        a = 2 * math.pi * i / 6
        y, z = math.cos(a) * r * 1.03, math.sin(a) * r * 1.03
        c = (LAPIS, CRIM, TURQ)[i % 3]
        o += [beam((-.42, y, z), (.42, y, z), .15, c, c, 1.8), ball(0 if i % 2 else .3, y * 1.03, z * 1.03, .2, GOLD, GOLD, 2.0, seg=6, rings=4)]
    for s in (-1, 1):  # end faces: rosette
        o += [ring(s * 1.4, 0, 0, r * .5, .07, TURQ, TURQ, 1.8, axis='x', seg=14, sides=4), ball(s * 1.36, 0, 0, [.12, .24, .24], GOLD, GOLD, 2.2, seg=8, rings=5)]
    return o


def big_fanous():
    """Giant pierced brass lantern, radius 1.45, hung from its top."""
    B = '#C8872E'
    o = [cyl(0, -1.45, 0, .42, .2, B, GOLD, .9, top=.72, seg=8), cyl(0, -1.25, 0, .8, .22, B, GOLD, 1.3, seg=8), cyl(0, -1.03, 0, .74, 1.15, '#7A1830', CRIM, 1.25, top=1.12, seg=8),
         cyl(0, .12, 0, 1.24, .2, B, GOLD, 1.8, seg=8), cyl(0, .32, 0, 1.08, .56, '#0E5A54', TURQ, 1.25, top=.6, seg=8), cyl(0, .88, 0, .68, .13, B, GOLD, 1.8, seg=8), cyl(0, 1.01, 0, .54, .3, B, AMBER, 1.4, top=.14, seg=8),
         ball(0, 1.36, 0, .13, GOLD, GOLD, 2.4, seg=6, rings=4)]
    for i in range(8):  # brass ribs and window stars
        a = 2 * math.pi * i / 8 + math.pi / 8
        c, s = math.cos(a), math.sin(a)
        o += [beam((c * .76, -1.05, s * .76), (c * 1.15, .14, s * 1.15), .11, GOLD, GOLD, 1.7), beam((c * 1.1, .32, s * 1.1), (c * .62, .9, s * .62), .1, GOLD, GOLD, 1.6)]
    o.append(around(box(0, -.62, 0, .3, .42, .1, IVORY, IVORY, 2.2, yaw=0), 8, .95))
    o.append(around(ball(0, -.02, .0, .1, IVORY, IVORY, 2.4, seg=5, rings=3), 8, 1.05))
    return o

"""Paris in primitives: shorthands, monuments, rolling stock and moving hazards.

Local frame of every model: y up, +z forward (or towards the viewer), metres.
"""
import math

# ------------------------------------------------------------------ colours
STONE, PALE, SAND, SOOT = '#D8C7A6', '#EFE6D2', '#B7A07A', '#7D7263'
ZINC, SLATE, IRON, DARK = '#7088AC', '#3B4A66', '#1B2336', '#161B2A'
VERT, JADE, BRONZE = '#1F6B52', '#2FA98A', '#6E8F87'   # BRONZE: green spheres with glow < 1 become foliage in the game
GOLD, AMBER, EMBER, CHAMP = '#FFC24A', '#FFA938', '#FF7A2E', '#FFE6AE'
ROSE, BLEU, CIEL, ROUGE = '#FF4F86', '#3F7BFF', '#7FC8FF', '#F0344A'
FLOOD, COOL, LIT = '#FFB765', '#AFC4FF', '#FFD58A'


# ----------------------------------------------------------- part shorthands
def _p(shape, color, e=None, g=None, **k):
    d = dict(shape=shape, color=color, **k)
    if e:
        d.update(emissive=e, glow=1.0 if g is None else g)
    return d


r3 = lambda v: [round(float(q), 3) for q in v]


def box(x, y, z, w, h, d, color, e=None, g=None, **k):
    """Box standing on y."""
    return _p('box', color, e, g, pos=r3([x, y + h / 2, z]), size=r3([w, h, d]), **k)


def cyl(x, y, z, r, h, color, e=None, g=None, top=None, seg=12, **k):
    if top is not None:
        k.update(rBottom=r, rTop=top)
    else:
        k['r'] = r
    return _p('cylinder', color, e, g, pos=r3([x, y, z]), height=round(h, 3), seg=seg, **k)


def ball(x, y, z, r, color, e=None, g=None, seg=8, rings=5, **k):
    k.update(radii=r3(r)) if isinstance(r, (list, tuple)) else k.update(r=round(r, 3))
    return _p('sphere', color, e, g, pos=r3([x, y, z]), seg=seg, rings=rings, **k)


def beam(a, b, t, color, e=None, g=None, **k):
    return _p('beam', color, e, g, **{'from': r3(a), 'to': r3(b)}, thick=round(t, 3), **k)


def gable(x, y, z, w, h, d, color, e=None, g=None, **k):
    return _p('gable', color, e, g, pos=r3([x, y, z]), size=r3([w, h, d]), **k)


def arch(x, y, z, w, h, d, ow, oh, color, e=None, g=None, **k):
    return _p('arch', color, e, g, pos=r3([x, y, z]), size=r3([w, h, d]), opening=[ow, oh], **k)


def ring(x, y, z, r, t, axis, color, e=None, g=None, seg=16, sides=4, **k):
    return _p('torus', color, e, g, pos=r3([x, y, z]), r=round(r, 3), tube=round(t, 3), axis=axis, seg=seg, sides=sides, **k)


def poly(pts, t, color, e=None, g=None, **k):
    return [beam(a, b, t, color, e, g, **k) for a, b in zip(pts, pts[1:])]


def row(part, n, step):
    return dict(part, repeat=dict(n=n, step=r3(step)))


def spin(part, n=4, center=(0, 0), start=0):
    """n copies turned around the centre; the part is modelled on the +z side."""
    return dict(part, around=dict(n=n, r=.001, center=list(center), **{'from': start, 'to': start + 360}))


def rim(part, n, r, center=(0, 0), start=0, end=360, rz=None):
    """n copies on a circle, local +z outwards, pos relative to the rim."""
    return dict(part, around=dict(n=n, r=r, center=list(center), **({'rz': rz} if rz else {}), **{'from': start, 'to': end}))


def neon_arch(x, y, z, w, h, t, e, g=2.0, n=8):
    """Neon tube tracing a round-headed opening w x h."""
    r = min(w / 2, h)
    pts = [(x - w / 2, y, z)] + [(x - w / 2 * math.cos(math.pi * i / n), y + h - r + r * math.sin(math.pi * i / n), z)
                                 for i in range(n + 1)] + [(x + w / 2, y, z)]
    return poly(pts, t, e, e, g)


def shift(parts, dx=0.0, dy=0.0, dz=0.0):
    """Moves a list of parts (without `around`)."""
    out = []
    for p in parts:
        p = dict(p)
        for k in ('pos', 'from', 'to'):
            if k in p:
                p[k] = r3([p[k][0] + dx, p[k][1] + dy, p[k][2] + dz])
        if 'around' in p:
            a = dict(p['around'])
            c = a.get('center', [0, 0])
            a['center'] = [c[0] + dx, c[1] + dz]
            p['around'] = a
            p['pos' if 'pos' in p else 'from'] = r3([v - w for v, w in zip(p['pos' if 'pos' in p else 'from'], (dx, 0, dz))])
            if 'to' in p:
                p['to'] = r3([p['to'][0] - dx, p['to'][1], p['to'][2] - dz])
        if 'points' in p:
            p['points'] = [[round(a + dx, 2), round(b + dz, 2)] for a, b in p['points']]
            p['y0'], p['y1'] = p['y0'] + dy, p['y1'] + dy
        out.append(p)
    return out


def figure(x, y, z, h, color, e, g=1.0, arm=1):
    """Standing robed statue of height h, facing +z."""
    return [cyl(x, y, z, h * .15, h * .52, color, e, g * .7, top=h * .11, seg=6),
            box(x, y + h * .5, z, h * .27, h * .3, h * .16, color, e, g, top=.85),
            ball(x, y + h * .89, z, h * .075, color, e, g, seg=6, rings=4),
            beam((x + arm * h * .13, y + h * .76, z), (x + arm * h * .33, y + h * .92, z + h * .12), h * .06, color, e, g),
            beam((x - arm * h * .14, y + h * .77, z), (x - arm * h * .2, y + h * .5, z + h * .05), h * .06, color, e, g)]


def horse(x, y, z, s, color, e, g, rider=False):
    """Trotting horse facing +z, about 2.4 s long."""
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
              beam((x - .23 * s, y + 1.75 * s, z), (x - .4 * s, y + 1.0 * s, z + .2 * s), .15 * s, color, e, g),
              beam((x + .23 * s, y + 1.75 * s, z), (x + .4 * s, y + 1.0 * s, z + .2 * s), .15 * s, color, e, g),
              beam((x + .26 * s, y + 2.4 * s, z), (x + .45 * s, y + 3.3 * s, z + .5 * s), .12 * s, color, e, g)]
    return o


def lamp(x, y, z, h=5.0, arms=2):
    """Cast-iron Paris lantern post with warm globes."""
    o = [cyl(x, y, z, .22, .8, IRON, EMBER, .15, top=.12, seg=6), cyl(x, y + .8, z, .1, h - .8, IRON, EMBER, .15, seg=5),
         ball(x, y + h + .35, z, .45, '#FFE9C0', AMBER, 2.2, seg=6, rings=3)]
    if arms == 2:
        o += [beam((x - .9, y + h - .6, z), (x + .9, y + h - .6, z), .1, IRON, EMBER, .2),
              ball(x - .95, y + h - .15, z, .36, '#FFE9C0', AMBER, 2.0, seg=5, rings=3),
              ball(x + .95, y + h - .15, z, .36, '#FFE9C0', AMBER, 2.0, seg=5, rings=3)]
    return o


# ============================================================ Arc de Triomphe
def arc_de_triomphe():
    """45 x 50 x 22 m as built: great arch 14.6 x 29.2 m, side vaults, the four
    sculpture groups, frieze, shields, and the flag that hangs in the vault."""
    F, zf = FLOOD, 11.0
    o = [arch(0, 0, 0, 44.8, 35, 22, 14.7, 29.2, STONE, F, .36, seg=12),
         row(box(-15.2, 0, 0, 15.6, 1.2, 23.4, SAND, F, .3), 2, [30.4, 0, 0]),
         box(0, 35, 0, 46.4, 3.4, 23.6, PALE, F, .62), box(0, 38.4, 0, 48.6, 1.1, 25.8, PALE, F, .85),
         box(0, 39.5, 0, 44.6, 7.6, 21.8, STONE, F, .42), box(0, 47.1, 0, 46.6, 1.1, 23.8, PALE, F, .85),
         box(0, 48.2, 0, 43.5, 1.5, 20.7, STONE, F, .4)]
    for s in (-1, 1):
        z = s * zf
        # great arch: moulded edge, key block, impost band
        o += neon_arch(0, 0, z + s * .15, 15.6, 29.7, .5, GOLD, 1.7, 14)
        o.append(box(0, 28.2, z + s * .3, 2.6, 4.6, 1.3, PALE, F, .95, top=1.25))
        o.append(row(box(-15.0, 19.4, z + s * .15, 15.0, 1.1, .8, PALE, F, .8), 2, [30.0, 0, 0]))
        # frieze of marching figures, 30 shields with the battle names
        o.append(row(box(-21.5, 35.5, z + s * .95, .85, 2.3, .35, '#FFF1D2', F, 1.15), 24, [1.87, 0, 0]))
        o.append(row(box(-20.4, 40.7, z + s * .1, 1.9, 4.9, .5, PALE, GOLD, 1.0, top=.75), 13, [3.4, 0, 0]))
        o.append(row(box(-22.1, 39.9, z + s * .1, .7, 6.8, .6, PALE, F, .7), 14, [3.4, 0, 0]))
        o.append(row(box(-22.3, 48.3, z + s * .8, 1.0, 1.7, .5, PALE, F, .9, top=.4), 24, [1.94, 0, 0]))
        for x in (-15.1, 15.1):
            # relief slab, sculpture group on its pedestal
            o += [box(x, 22.0, z + s * .1, 9.6, 5.6, .7, SAND, F, .5), row(box(x - 3.9, 22.5, z + s * .45, .9, 4.0, .4, PALE, F, 1.0, top=.7), 6, [1.56, 0, 0]),
                  box(x, 0, z + s * 1.3, 8.6, 6.0, 2.8, SAND, F, .42), box(x, 6.0, z + s * 1.3, 9.2, .7, 3.4, PALE, F, .8)]
            for dx, h, a in ((-2.6, 6.2, -1), (-.9, 7.4, 1), (1.0, 6.6, -1), (2.7, 6.0, 1)):
                o += figure(x + dx, 6.7, z + s * 1.6, h, PALE, F, .95, arm=a)
            # the winged genius above them
            o += [*figure(x, 11.6, z + s * 1.2, 6.2, PALE, F, 1.1),
                  beam((x, 15.6, z + s * .9), (x - 3.9, 18.6, z + s * .7), 1.1, PALE, F, 1.1), beam((x, 15.6, z + s * .9), (x + 3.9, 18.6, z + s * .7), 1.1, PALE, F, 1.1)]
            # flying Victories in the spandrels
            k = 1 if x > 0 else -1
            o += [beam((k * 6.9, 28.2, z + s * .2), (k * 3.4, 31.6, z + s * .3), 1.0, PALE, F, 1.1), beam((k * 5.6, 30.0, z + s * .2), (k * 7.6, 33.0, z + s * .3), .9, PALE, F, 1.0)]
        # the side vaults seen from the flanks
        o += [arch(s * 22.6, 0, 0, 13.6, 24, .8, 8.6, 18.8, PALE, F, .55, yaw=90, seg=8), box(s * 22.45, .2, 0, .3, 17.6, 7.6, DARK, AMBER, .95),
              box(s * 22.6, 25.6, 0, .7, 6.4, 13.6, SAND, F, .6)]
    # coffered vault: warm ribs, floor lights
    for z in (-6, 0, 6):
        o += neon_arch(0, 14.6, z, 14.5, 14.5, .4, AMBER, 1.0, 8)[1:-1]
    for s in (-1, 1):
        o.append(row(box(s * 7.2, .1, -8.4, .3, .5, 1.5, CHAMP, CHAMP, 2.2), 5, [0, 0, 4.2]))
    # flag
    for i, c in enumerate(('#1B3CFF', '#FFF3E2', '#FF1F3A')):
        s = 1 - i
        for j in range(3):
            o.append(box(s * 2.7, 12.6 + j * 4.5, (.12, -.08, .1)[j] * (1 if i % 2 else -1), 2.78, 4.58, .3, c, c, .95, yaw=(4, -3, 3)[j]))
    return o + [beam((-4.6, 26.2, 0), (4.6, 26.2, 0), .28, GOLD, GOLD, 1.8)]


# ================================================================ Tour Eiffel
_PROF = [(0, 62.5), (14, 53.5), (28, 46.4), (42, 39.8), (57.6, 33.4), (72, 28.6), (86, 24.9), (100, 21.8), (115.7, 18.8), (135, 15.4),
         (155, 12.8), (178, 10.4), (200, 8.6), (225, 7.0), (250, 5.7), (276, 4.7)]


def _w(y):
    for (a, p), (b, q) in zip(_PROF, _PROF[1:]):
        if y <= b:
            return p + (q - p) * (y - a) / (b - a)
    return _PROF[-1][1]


def _t(y):  # width of one leg
    return 25 - 9.5 * y / 57.6 if y < 57.6 else 15.5 - 6.0 * (y - 57.6) / 58.1


def _mix(y):
    """Lamp colour by height: ember feet, golden waist, champagne top."""
    a, b, k = ((255, 118, 34), (255, 176, 52), y / 110) if y < 110 else ((255, 176, 52), (255, 232, 176), min(1, (y - 110) / 160))
    return '#%02X%02X%02X' % tuple(int(p + (q - p) * k) for p, q in zip(a, b))


def tour_eiffel():
    """Real metres; lattice legs, arches, three decks. The lighting is our own
    invention: ember-to-champagne lattice, rose arrises, blue deck bands."""
    o = []
    R = '#3A2010'

    def br(a, b, t, y, g):
        c = _mix(y)
        o.append(spin(beam(a, b, t, R, c, g)))

    lv = [3, 14, 24.5, 35, 46, 56, 63, 73, 83, 93, 103, 112]
    for i, (y0, y1) in enumerate(zip(lv, lv[1:])):
        if i == 5:
            continue  # first deck
        def P(k, y):
            a, b = _w(y), _w(y) - _t(y)
            return {'a': (a, y, a), 'b': (b, y, a), 'c': (b, y, b), 'd': (a, y, b)}[k]
        m = lambda p, q: tuple((u + v) / 2 for u, v in zip(p, q))
        t = 2.6 - 1.2 * y0 / 115
        for k in 'abcd':
            br(P(k, y0), P(k, y1), t, y0, 1.25)
        for p, q in ('ab', 'ad', 'bc', 'dc'):
            A0, B0, A1, B1 = P(p, y0), P(q, y0), P(p, y1), P(q, y1)
            g = 1.0 if 'a' in (p, q) else .62
            if y0 < 57 and 'a' in (p, q):
                M0, M1 = m(A0, B0), m(A1, B1)
                for u, v in ((A0, M1), (M0, A1), (M0, B1), (B0, M1)):
                    br(u, v, .95, y0, g)
            else:
                br(A0, B1, .9, y0, g)
                br(B0, A1, .9, y0, g)
            br(A1, B1, 1.1, y0, g)
        # glowing core that keeps the leg solid from far away
        c0, c1 = _w(y0) - _t(y0) / 2, _w(y1) - _t(y1) / 2
        o.append(spin(beam((c0, y0, c0), (c1, y1, c1), _t((y0 + y1) / 2) * .66, '#4A2612', '#C4561A', .42)))
        a0, a1 = _w(y0) + 1.0, _w(y1) + 1.0
        o.append(spin(beam((a0, y0, a0), (a1, y1, a1), .9, ROSE, ROSE, 2.2)))
    # masonry feet
    for x in (_w(0) - 3.4, _w(0) - _t(0) + 3.4):
        for z in (_w(0) - 3.4, _w(0) - _t(0) + 3.4):
            o.append(spin(box(x, 0, z, 7.6, 4.2, 7.6, SAND, FLOOD, .55, top=.8)))
    # great arches between the legs
    n = 16
    inner, outer = [], []
    for i in range(n + 1):
        a = math.pi * i / n
        for r, lst in ((36.0, inner), (40.6, outer)):
            y = 5.5 + (r - 2.6) * math.sin(a)
            lst.append((-r * math.cos(a), y, _w(max(0, y)) - .4))
    for i in range(n):
        for p in ((inner[i], inner[i + 1], 1.3, 1.5), (outer[i], outer[i + 1], 1.1, 1.3), (inner[i], outer[i + 1], .6, .9)):
            o.append(spin(beam(p[0], p[1], p[2], R, _mix(p[0][1]), p[3])))
        if i:
            o.append(spin(beam(inner[i], outer[i], .7, R, _mix(30), 1.0)))
    # decks
    def deck(y, half, h, band, rail):
        o.append(spin(box(0, y - h, half - 1.6, half * 2, h, 3.2, '#5A3216', AMBER, .8)))
        o.append(spin(box(0, y, half - .2, half * 2 + 1.4, .9, 1.4, band, band, 2.1)))
        o.append(spin(box(0, y - h - .3, half + .1, half * 2 + .6, .5, .6, CHAMP, CHAMP, 1.7)))
        if rail:
            o.append(spin(box(0, y + 1.0, half - 2.2, half * 2 - 5, 3.4, .5, '#7A4A20', LIT, 1.1)))
    deck(60.5, 36.2, 5.6, BLEU, True)
    deck(117.5, 21.0, 4.4, BLEU, True)
    o += [box(0, 55, 0, 60, .8, 60, '#3A2012', EMBER, .34), box(0, 113.4, 0, 36, .8, 36, '#3A2012', EMBER, .4)]
    o += [spin(box(0, 61.4, 25, 26, 4.6, 7, '#6A2A20', ROSE, .75)), spin(box(0, 118.4, 11.5, 14, 4.2, 5, '#6A4A20', AMBER, .9))]
    # shaft
    ys = [122, 134, 146, 158, 170, 182, 194, 206, 218, 230, 242, 254, 265, 274]
    for y0, y1 in zip(ys, ys[1:]):
        a, b = _w(y0), _w(y1)
        o.append(box(0, y0, 0, 1.34 * a, y1 - y0, 1.34 * a, '#5A2E12', _mix(y0), .4, top=round(b / a, 3)))
        t = 1.7 - .5 * (y0 - 122) / 150
        br((a, y0, a), (b, y1, b), t, y0, 1.4)
        br((a, y0, a), (-b, y1, b), .85, y0, 1.15)
        br((-a, y0, a), (b, y1, b), .85, y0, 1.15)
        br((-b, y1, b), (b, y1, b), .9, y0, 1.15)
        o.append(spin(beam((a + .7, y0, a + .7), (b + .7, y1, b + .7), .75, ROSE, ROSE, 2.2)))
    o.append(box(0, 194.5, 0, 21, 2.2, 21, '#5A3216', AMBER, 1.0))
    # third deck, cabin, campanile, mast
    o += [box(0, 272, 0, 13, 4, 13, '#5A3216', AMBER, .9, top=1.35), box(0, 276, 0, 18.4, 1.1, 18.4, BLEU, BLEU, 2.2), box(0, 277.1, 0, 15.4, 4.6, 15.4, '#7A5424', LIT, 1.3),
          box(0, 281.7, 0, 13, 1.0, 13, CHAMP, CHAMP, 1.8), box(0, 282.7, 0, 9, 6.0, 9, '#7A5424', AMBER, 1.2, top=.8),
          ball(0, 288.5, 0, [4.2, 5.4, 4.2], '#8A6228', CHAMP, 1.2, seg=10, rings=5, half=True), cyl(0, 293.5, 0, 1.5, 16, '#8A6228', AMBER, 1.2, top=1.0, seg=6),
          cyl(0, 309.5, 0, .75, 20, CHAMP, CHAMP, 1.6, top=.4, seg=5), ball(0, 330, 0, 1.6, ROUGE, ROUGE, 3.0, seg=7, rings=5)]
    return o


# =========================================================== bridges, viaduct
def pont_iena(L=172):
    """Dressing for the street-level bridge: lamps, eagles, four horse tamers."""
    o = []
    for s in (-1, 1):
        o += [box(s * 13.4, 0, 0, 2.6, .5, L, SAND, FLOOD, .4), box(s * 14.75, .1, 0, .25, .35, L, GOLD, GOLD, 1.5)]
        for k in range(6):
            o += lamp(s * 13.3, .5, -L / 2 + 12 + k * (L - 24) / 5, 5.2)
        for e in (-1, 1):
            z = e * (L / 2 - 2)
            o += [box(s * 16, 0, z, 5.0, 6.2, 7.0, STONE, FLOOD, .45), box(s * 16, 6.2, z, 5.7, .7, 7.7, PALE, FLOOD, .9),
                  *horse(s * 16, 6.9, z, 2.0, BRONZE, GOLD, .8), *figure(s * 14.4, 6.9, z + .8, 4.6, BRONZE, GOLD, .9, arm=s)]
    return o


def bateau(L=44, neon=ROSE):
    """River boat with a lit glass saloon and floodlights."""
    o = [box(0, .1, 0, 7.4, 1.7, L, '#E8EEF8', COOL, .35), box(0, .1, L / 2 + 2, 4.4, 1.7, 5, '#E8EEF8', COOL, .35, top=.75), box(0, 1.8, 0, 7.8, .28, L + 2, neon, neon, 2.0),
         box(0, 2.0, -1, 6.6, 2.2, L - 6, '#5A4320', AMBER, 1.15), row(box(0, 2.0, -L / 2 + 3, 6.9, 2.3, .3, '#E8EEF8', COOL, .3), int((L - 6) // 4) + 1, [0, 0, 4]),
         box(0, 4.2, -1, 7.0, .35, L - 5, '#F4F7FF', COOL, .55), box(0, 4.5, L / 2 - 8, 3.4, 2.0, 4, '#F4F7FF', LIT, 1.0, top=.8), cyl(0, 6.5, L / 2 - 8, .1, 2.6, CHAMP, CHAMP, 1.6, seg=4)]
    for s in (-1, 1):
        o += [row(box(s * 3.5, .7, -L / 2 + 3, .3, .5, 1.6, CHAMP, CHAMP, 1.9), 10, [0, 0, (L - 6) / 9])]
    return o


def pont_bir_hakeim(L=238, h=12.0):
    """Lower road deck and iron colonnade under the metro deck; y = 0 is the
    river, h the level of the track."""
    n = int(L // 9)
    st = L / n
    G, g = '#3E6E72', '#4FC3B0'
    o = [box(0, .4, 0, 25, 1.5, L, '#4A5560', COOL, .12), box(0, 1.95, 0, 23.5, .1, L, '#232B3A', AMBER, .1)]
    for s in (-1, 1):
        o += [box(s * 12.3, 1.9, 0, .4, 1.0, L, SAND, FLOOD, .5), box(s * 12.6, 1.1, 0, .22, .3, L, GOLD, GOLD, 1.7),
              row(cyl(s * 6.3, 1.9, -L / 2 + st / 2, .32, h - 3.6, G, g, .42, top=.24, seg=6), n, [0, 0, st]),
              row(box(s * 6.3, 1.9, -L / 2 + st / 2, 1.2, 1.0, 1.2, PALE, FLOOD, .6), n, [0, 0, st]),
              row(beam((s * 6.3, h - 3.4, -L / 2 + st / 2), (s * 6.3, h - 1.5, -L / 2 + st * .95), .26, G, g, .5), n, [0, 0, st]),
              row(beam((s * 6.3, h - 3.4, -L / 2 + st / 2), (s * 6.3, h - 1.5, -L / 2 + st * .05), .26, G, g, .5), n, [0, 0, st]),
              row(beam((s * 6.4, h - 3.2, -L / 2 + st / 2), (s * 9.4, h - 1.0, -L / 2 + st / 2), .24, G, g, .5), n, [0, 0, st]),
              box(s * 7.1, h - 1.7, 0, .5, .7, L, G, g, .55), box(s * 7.35, h - 1.1, 0, .18, .22, L, GOLD, GOLD, 1.8),
              row(ball(s * 6.3, h - 4.2, -L / 2, .42, CHAMP, AMBER, 2.1, seg=5, rings=3), n, [0, 0, st]),
              # lanterns that rise beside the track
              row(cyl(s * 8.1, h - 1.4, -L / 2 + st, .12, 6.6, G, g, .5, seg=5), n // 2, [0, 0, st * 2]),
              row(ball(s * 8.1, h + 5.6, -L / 2 + st, .5, CHAMP, AMBER, 2.3, seg=7, rings=4), n // 2, [0, 0, st * 2]),
              row(box(s * 8.1, h + 6.0, -L / 2 + st, .9, .16, .9, G, g, .9, top=.4), n // 2, [0, 0, st * 2])]
    return o


def arche_seine(h=12.0):
    """The masonry arch on the Ile aux Cygnes, grown into a gate for the metro:
    twin pylons with bronze figures, rostral lamps and a clock."""
    F = FLOOD
    o = [arch(0, h, 0, 27, 14.6, 7, 16.4, 11.4, STONE, F, .4, seg=12), box(0, h + 14.6, 0, 29, 1.1, 8.6, PALE, F, .9),
         box(0, h + 15.7, 0, 20, 3.4, 6, STONE, F, .45, top=.92), box(0, h + 19.1, 0, 20.4, .8, 7, PALE, F, .85)]
    for s in (-1, 1):
        o += [box(s * 11.2, 0, 0, 7.6, h, 9.4, SAND, F, .3), box(s * 11.2, h - .8, 0, 8.4, 1.0, 10.2, PALE, F, .8)]
        for z in (3.7, -3.7):
            f = 1 if z > 0 else -1
            o += [box(s * 11, h, z, 4.4, 2.6, 2.4, SAND, F, .4), *figure(s * 11, h + 2.6, z + f * .5, 6.6, BRONZE, '#8FE8C8', .95, arm=s),
                  box(s * 11, h + 10.4, z, 4.8, 2.6, .5, PALE, GOLD, .95)]
        o += [cyl(s * 11.4, h + 15.7, 0, 1.3, 4.4, STONE, F, .6, top=.8, seg=8), ball(s * 11.4, h + 21.0, 0, 1.0, CHAMP, AMBER, 2.4, seg=8, rings=5)]
    for z in (3.6, -3.6):
        f = 1 if z > 0 else -1
        o += neon_arch(0, h, z, 16.8, 11.7, .34, GOLD, 2.0, 12)
        o += [ring(0, h + 17.2, z * .92, 1.7, .22, 'z', GOLD, GOLD, 2.0, seg=16), box(0, h + 15.9, z * .85, 2.5, 2.6, .3, '#FFF6E0', CHAMP, 1.3),
              beam((0, h + 17.2, z * .92 + f * .1), (.55, h + 18.0, z * .92 + f * .1), .16, DARK), beam((0, h + 17.2, z * .92 + f * .1), (-.2, h + 16.1, z * .92 + f * .1), .13, DARK)]
        for s in (-1, 1):
            o.append(beam((s * 2.6, h + 16.0, z * .9), (s * 8.4, h + 17.8, z * .9), .8, PALE, F, 1.0))
    return o


def bouche_metro(h=0.0):
    """A metro entrance of 1900 blown up to track size: two iron stems bending
    over the deck, amber bud lamps, a glazed fan and neon letters."""
    G, g = '#2E7D5C', '#3FE0A0'
    o = []
    for s in (-1, 1):
        pts = [(s * 8.6, h, 0), (s * 9.1, h + 3.5, 0), (s * 8.9, h + 7, 0), (s * 8.0, h + 9.6, 0), (s * 6.2, h + 11.4, .4), (s * 4.4, h + 11.7, 1.0), (s * 3.3, h + 10.9, 1.6)]
        for (a, b), t in zip(zip(pts, pts[1:]), (1.0, .85, .72, .6, .48, .4)):
            o.append(beam(a, b, t, G, g, .55))
        # bud lamp and its sepals
        o += [ball(s * 3.1, h + 10.2, 1.8, [.62, .95, .62], '#FFB55A', '#FF8A1E', 2.4, seg=8, rings=6), ball(s * 3.2, h + 10.8, 1.7, [.7, .45, .7], '#2E7D76', g, .8, seg=8, rings=4, half=True)]
        # tendrils, plinth and railing panels
        o += [beam((s * 8.9, h + 5.2, 0), (s * 11.2, h + 7.6, 0), .34, G, g, .6), beam((s * 11.2, h + 7.6, 0), (s * 11.0, h + 9.4, 0), .26, G, g, .6), ball(s * 11.0, h + 9.7, 0, .42, GOLD, AMBER, 2.2, seg=7, rings=4),
              box(s * 8.7, h, 0, 1.9, .9, 1.9, G, g, .4, top=.7), row(box(s * 8.7, h + .2, -9.0, .3, 2.4, 1.3, '#3E9A74', '#5FFFC0', .55, top=.8), 7, [0, 0, 1.45]), box(s * 8.7, h + 2.6, -4.6, .34, .25, 10.4, G, g, .9)]
    # glazed fan above the name board
    o += [box(0, h + 8.3, -.2, 14.6, 1.9, .5, '#14392C', '#1F7A56', .7), box(0, h + 10.15, -.2, 15.4, .3, .7, G, g, 1.0), box(0, h + 8.1, -.2, 15.4, .3, .7, G, g, 1.0)]
    for i in range(9):
        a = math.pi * (i + .5) / 9
        o.append(beam((-2.4 * math.cos(a) * 1.2, h + 10.4, -.3), (-8.4 * math.cos(a), h + 10.6 + 3.9 * math.sin(a), -2.6), .2, G, g, .8))
        if i < 8:
            b = math.pi * (i + 1.5) / 9
            o.append(beam((-8.4 * math.cos(a), h + 10.6 + 3.9 * math.sin(a), -2.6), (-8.4 * math.cos(b), h + 10.6 + 3.9 * math.sin(b), -2.6), .32, GOLD, GOLD, 1.7))
    o += text('PARIS', 0, h + 8.55, -.56, 1.35, GOLD, 2.2, gap=1.9)
    return o


GLYPH = {'P': [[(0, 0), (0, 1), (1, 1), (1, .5), (0, .5)]], 'A': [[(0, 0), (.5, 1), (1, 0)], [(.22, .38), (.78, .38)]],
         'R': [[(0, 0), (0, 1), (1, 1), (1, .5), (0, .5)], [(.4, .5), (1, 0)]], 'I': [[(.5, 0), (.5, 1)]],
         'S': [[(1, 1), (0, 1), (0, .5), (1, .5), (1, 0), (0, 0)]], 'Y': [[(0, 1), (.5, .5), (1, 1)], [(.5, .5), (.5, 0)]]}


def text(word, x, y, z, h, e, g=2.4, gap=None, flip=False):
    """Neon lettering centred on x. Looking along +z the reader sees +x on the
    left, so that side (the runner's) is the default."""
    w, gap, out = h * .6, gap or h, []
    k = 1 if flip else -1
    for i, c in enumerate(word):
        x0 = (i - (len(word) - 1) / 2) * gap - w / 2
        for st in GLYPH[c]:
            out += poly([(x + k * (x0 + a * w), y + b * h, z) for a, b in st], h * .14, e, e, g)
    return out


def station_passy(L=78):
    """Open iron and glass hall over the platforms; y = 0 is the track."""
    G, g = '#2F6F66', '#46D6B4'
    n = 9
    st = L / n
    arcpt = lambda a: (-13.2 * math.cos(a), 6.9 + 5.4 * math.sin(a))
    o = []
    A = [math.pi * i / 8 for i in range(9)]
    for i in range(8):
        (x0, y0), (x1, y1) = arcpt(A[i]), arcpt(A[i + 1])
        o.append(row(beam((x0, y0, -L / 2), (x1, y1, -L / 2), .34, G, g, .75), n + 1, [0, 0, st]))
        # glazing between the ribs, left open at the crown
        if i not in (3, 4):
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            o.append(beam((mx, my + .1, -L / 2), (mx, my + .1, L / 2), .16, CIEL, CIEL, .9))
    for i in range(1, 8):
        x, y = arcpt(A[i])
        o.append(beam((x, y, -L / 2), (x, y, L / 2), .22, G, g, .8 if i != 4 else 1.4))
    for s in (-1, 1):
        o += [box(s * 10.2, -1.0, 0, 6.2, 2.0, L, '#5A6070', AMBER, .25), box(s * 7.2, .8, 0, .25, .25, L, CHAMP, CHAMP, 1.9),
              row(cyl(s * 12.9, 1.0, -L / 2, .22, 6.0, G, g, .6, top=.16, seg=6), n + 1, [0, 0, st]),
              box(s * 13.2, 1.0, 0, .3, 3.2, L, '#E9E2D0', FLOOD, .55), box(s * 13.0, 2.0, 0, .2, 1.3, L - 6, '#1F3F8F', BLEU, .9),
              row(box(s * 12.95, 3.4, -L / 2 + st, .2, .9, 3.4, '#FFF2D8', CHAMP, 1.5), 7, [0, 0, st]),
              row(ball(s * 9.6, 6.7, -L / 2 + st / 2, .42, CHAMP, AMBER, 2.2, seg=6, rings=4), n, [0, 0, st]),
              row(box(s * 11.6, 1.0, -L / 2 + st, 1.1, .9, 3.0, VERT, JADE, .5), 7, [0, 0, st])]
    for z in (-L / 2 - .3, L / 2 + .3):
        pts = [(*arcpt(math.pi * i / 14), z) for i in range(15)]
        o += poly([(p[0], p[1] + .35, z) for p in pts], .4, GOLD, GOLD, 1.9)
        f = z < 0
        o += [box(0, 9.3, z, 11, 2.0, .3, '#12306F', BLEU, .75), *text('PASSY', 0, 9.6, z + (-.25 if f else .25), 1.35, CHAMP, 2.2, gap=1.9, flip=not f)]
    return o


def rotonde(h=25.0, r=6.0, neon=ROSE):
    """Haussmann corner tower: bow windows, balconies, a zinc dome."""
    o = [cyl(0, 0, 0, r, h, STONE, FLOOD, .34, seg=14), cyl(0, 0, 0, r * 1.05, 4.2, SAND, FLOOD, .45, seg=14)]
    for k in range(int((h - 6) // 3.6)):
        y = 5.4 + k * 3.6
        o.append(rim(box(0, y, 0, 1.25, 2.5, .3, DARK, (AMBER, LIT)[k % 2], 1.1), 10, r * .985))
    o.append(rim(box(0, .6, 0, 2.2, 3.0, .3, DARK, AMBER, 1.5), 9, r * 1.04))
    for y in (4.9, h - 5.8, h):
        o += [cyl(0, y, 0, r * 1.11, .45, PALE, FLOOD, .85, seg=14), ring(0, y + 1.0, 0, r * 1.11, .07, 'y', IRON, AMBER, .5, seg=14, sides=3)]
    o += [ball(0, h + .4, 0, [r * 1.0, r * 1.25, r * 1.0], ZINC, COOL, .42, seg=12, rings=5, half=True), rim(box(0, h + 1.4, 0, 1.3, 2.2, 1.0, PALE, LIT, 1.2), 7, r * .93)]
    prev = None
    for i in range(6):
        a = math.radians(84 * i / 5)
        q = (0, h + .4 + r * 1.27 * math.sin(a), r * 1.02 * math.cos(a) - r)
        if prev:
            o.append(rim(beam(prev, q, .14, neon, neon, 1.7), 7, r, start=360 / 14))
        prev = q
    t = h + r * 1.27
    return o + [cyl(0, t, 0, 1.2, 1.9, PALE, LIT, 1.6, seg=8), cyl(0, t + 1.9, 0, 1.5, 1.7, ZINC, COOL, .6, top=.05, seg=8), cyl(0, t + 3.4, 0, .1, 2.4, GOLD, GOLD, 2.2, seg=4)]


def domes_passy():
    o = []
    for s in (-1, 1):
        o += shift(rotonde(neon=ROSE if s > 0 else CIEL), s * 16.6)
    return o


# =================================================== covered passage (avenue)
def galerie(L=66, w=12.4):
    """A glass-roofed Paris arcade spanning the avenue; the piers stand more
    than 12 m out, so all three lanes stay in play."""
    n = 6
    st = L / n
    F = FLOOD
    o = []
    vault = lambda a, k=1.0: (-(w - .6) * k * math.cos(a), 11.4 + 6.4 * k * math.sin(a))
    for s in (-1, 1):
        x = s * (w + 1.3)
        o += [row(box(x, 0, -L / 2, 2.6, 10.4, 1.5, STONE, F, .45), n + 1, [0, 0, st]), box(x, 10.4, 0, 3.4, 1.1, L + 2, PALE, F, .85),
              row(arch(x, 0, -L / 2 + st / 2, st - 1.5, 10.4, 1.0, 7.0, 8.4, SAND, F, .42, yaw=90, seg=8), n, [0, 0, st]),
              row(box(x + s * .8, .3, -L / 2 + st / 2, .3, 7.8, 6.8, '#4A2A14', AMBER, 1.05), n, [0, 0, st]),
              row(box(x + s * .3, .3, -L / 2 + st / 2, .3, 1.0, 6.8, VERT, JADE, .3), n, [0, 0, st]),
              row(box(x + s * .3, 5.3, -L / 2 + st / 2, .35, .25, 6.8, VERT, JADE, .45), n, [0, 0, st]),
              row(box(x, 8.9, -L / 2 + st / 2, 2.7, .9, 4.6, IRON, GOLD, .8), n, [0, 0, st])]
        # caryatids carry the ribs
        for k in range(n + 1):
            o += [q for q in figure(s * (w - .2), 7.0, -L / 2 + k * st, 3.4, PALE, F, .8, arm=s)[:3]]
    A = [math.pi * i / 10 for i in range(11)]
    for i in range(10):
        (x0, y0), (x1, y1) = vault(A[i]), vault(A[i + 1])
        o.append(row(beam((x0, y0, -L / 2), (x1, y1, -L / 2), .32, '#3E6E72', CIEL, .6), n + 1, [0, 0, st]))
        o.append(beam((x1, y1, -L / 2), (x1, y1, L / 2), .16 if i != 4 else .3, CIEL if i != 4 else GOLD, CIEL if i != 4 else GOLD, .8 if i != 4 else 1.8))
    # glass globes down the middle
    for k in range(n):
        z = -L / 2 + st / 2 + k * st
        o += [beam((0, 17.7, z), (0, 13.8, z), .1, GOLD, GOLD, 1.0), rim(ball(0, 13.2, 0, .5, CHAMP, AMBER, 2.2, seg=6, rings=4), 6, 1.7, (0, z)), ring(0, 13.6, z, 1.7, .1, 'y', GOLD, GOLD, 1.4, seg=10, sides=3)]
    # fronts: glazed fan, clock, pediment line
    for z in (-L / 2 - .4, L / 2 + .4):
        f = 1 if z > 0 else -1
        for i in range(10):
            a, b = vault(A[i], 1.04), vault(A[i + 1], 1.04)
            o.append(beam((*a, z), (*b, z), .55, GOLD, GOLD, 1.7))
            if 0 < i < 10:
                c = vault(A[i], .36)
                o.append(beam((*c, z), (*vault(A[i], 1.0), z), .18, CIEL, CIEL, 1.1))
        o += [beam((-w, 11.5, z), (w, 11.5, z), .5, GOLD, GOLD, 1.3), *poly([(*vault(q, .36), z) for q in A], .3, GOLD, GOLD, 1.5),
              cyl(0, 18.6, z, 2.2, .1, PALE, seg=4), ring(0, 20.4, z, 1.6, .24, 'z', GOLD, GOLD, 2.0, seg=16), box(0, 19.2, z, 2.4, 2.4, .3, '#FFF6E0', CHAMP, 1.4),
              beam((0, 20.4, z + f * .25), (0, 21.5, z + f * .25), .15, DARK), beam((0, 20.4, z + f * .25), (.75, 20.7, z + f * .25), .15, DARK)]
        for s in (-1, 1):
            o += [beam((s * 1.8, 19.0, z), (s * 6.4, 17.6, z), .8, PALE, F, .9), box(s * (w + 1.3), 11.5, z, 3.4, 3.2, 2.0, STONE, F, .6), ball(s * (w + 1.3), 15.6, z, .9, CHAMP, AMBER, 2.3, seg=8, rings=5)]
    return o


def lustre(y, s=1.0, z=0.0, x=0.0, w=12.5, cable=True):
    """Crystal chandelier on a wire across the avenue; lowest point y."""
    o = []
    if cable:
        o += poly([(x - w, y + 7.2 * s, z), (x - w * .4, y + 6.0 * s, z), (x, y + 5.6 * s, z), (x + w * .4, y + 6.0 * s, z), (x + w, y + 7.2 * s, z)], .09, IRON, GOLD, .5)
    c = (x, z)
    o += [cyl(x, y + 1.3 * s, z, .22 * s, 4.3 * s, GOLD, GOLD, 1.0, seg=5), ball(x, y + .55 * s, z, [.5 * s, .75 * s, .5 * s], '#E8F4FF', CIEL, 1.5, seg=7, rings=5)]
    for r, yy, n in ((2.7, 2.2, 8), (1.7, 3.7, 5)):
        o += [ring(x, y + yy * s, z, r * s, .12 * s, 'y', GOLD, GOLD, 1.5, seg=12, sides=3), rim(ball(0, y + (yy + .55) * s, 0, [.27 * s, .36 * s, .27 * s], '#FFF2CC', CHAMP, 2.5, seg=4, rings=2), n, r * s, c),
              rim(cyl(0, y + (yy - 1.0) * s, 0, .03 * s, .95 * s, '#DDF0FF', CIEL, 1.4, top=.2 * s, seg=3), n, r * s, c, start=180 / n, end=360 + 180 / n),
              rim(beam((0, y + (yy + .1) * s, 0), (0, y + (yy + 1.5) * s, -r * s * .92), .07 * s, '#DDF0FF', CIEL, 1.2), n, r * s, c)]
    return o


# ========================================================= squares, monuments
def washington():
    """Equestrian bronze on Place d'Iena."""
    return [cyl(0, 0, 0, 5.4, .5, SAND, FLOOD, .4, seg=16), box(0, .5, 0, 4.2, 5.4, 6.4, STONE, FLOOD, .5, top=.88), box(0, 5.9, 0, 4.4, .6, 6.6, PALE, FLOOD, .9),
            *horse(0, 6.5, 0, 1.9, BRONZE, GOLD, .85, rider=True), rim(box(0, .5, 0, .5, .5, .5, CHAMP, CHAMP, 2.2), 8, 4.8)]


def foch():
    """Mounted marshal in the middle of Place du Trocadero, on a tall plinth."""
    return [box(0, 0, 0, 8, 1.2, 12, SAND, FLOOD, .4), box(0, 1.2, 0, 4.6, 12.6, 8.4, STONE, FLOOD, .5, top=.86), box(0, 13.8, 0, 4.8, .8, 8.2, PALE, FLOOD, .95),
            *horse(0, 14.6, 0, 2.7, BRONZE, GOLD, .9, rider=True), *[box(s * 2.5, 3, 0, .3, 6.5, 5.6, SAND, AMBER, .8, top=.9) for s in (-1, 1)]]


def guimet():
    """The museum's corner rotunda: columns above, dome and lantern."""
    r = 9.4
    o = [cyl(0, 0, 0, r, 17, STONE, FLOOD, .36, seg=18), cyl(0, 0, 0, r * 1.04, 5.4, SAND, FLOOD, .5, seg=18), rim(box(0, .6, 0, 2.2, 4.0, .3, DARK, AMBER, 1.5), 10, r * 1.03),
         cyl(0, 6.4, 0, r * .86, 9.6, '#4A2C16', AMBER, .8, seg=18), rim(cyl(0, 6.4, .3, .5, 9.6, PALE, FLOOD, .85, seg=6), 16, r), cyl(0, 16, 0, r * 1.1, 1.4, PALE, FLOOD, .9, seg=18),
         cyl(0, 17.4, 0, r * .92, 3.6, STONE, FLOOD, .45, seg=18), rim(box(0, 18, 0, 1.3, 2.4, .3, DARK, LIT, 1.4), 12, r * .92), cyl(0, 21, 0, r * 1.0, .7, PALE, FLOOD, .9, seg=18),
         ball(0, 21.7, 0, [r * .93, r * .8, r * .93], ZINC, COOL, .45, seg=16, rings=6, half=True), cyl(0, 28.6, 0, 1.9, 2.8, PALE, LIT, 1.4, seg=8), cyl(0, 31.4, 0, 2.2, 2.0, ZINC, COOL, .7, top=.05, seg=8)]
    prev = None
    for i in range(5):
        a = math.radians(78 * i / 4)
        q = (0, 21.7 + r * .81 * math.sin(a), r * .945 * math.cos(a) - r)
        if prev:
            o.append(rim(beam(prev, q, .16, CIEL, CIEL, 1.5), 10, r))
        prev = q
    return o


def carrousel():
    """The merry-go-round between the bridge and the tower."""
    o = [cyl(0, 0, 0, 7.6, .7, '#8A2A3A', ROSE, .6, seg=20), cyl(0, .7, 0, 2.0, 5.0, '#E9D9B0', GOLD, .9, seg=10), cyl(0, 5.7, 0, 8.4, 1.1, '#FFF0D8', CHAMP, .9, seg=20),
         cyl(0, 6.8, 0, 8.2, 3.8, ROUGE, '#FF3658', .75, top=.6, seg=20), ball(0, 11.2, 0, .8, GOLD, GOLD, 2.4, seg=8, rings=5), cyl(0, 11.8, 0, .08, 2.4, GOLD, GOLD, 2.0, seg=4),
         rim(ball(0, 5.5, .1, .3, CHAMP, CHAMP, 2.4, seg=5, rings=3), 20, 8.3), rim(cyl(0, .7, -1.6, .08, 5.0, GOLD, GOLD, 1.6, seg=4), 10, 7.6)]
    prev = (0, 6.9, 0)
    o.append(rim(beam((0, 6.95, .05), (0, 10.5, -7.6), .3, '#FFF0D8', CHAMP, 1.2), 10, 8.2))
    for k in range(10):
        a = 2 * math.pi * k / 10
        x, z = 6.0 * math.cos(a), 6.0 * math.sin(a)
        c = (PALE, '#FFB6C8', CIEL)[k % 3]
        y = 1.6 + .7 * (k % 2)
        tx, tz = -math.sin(a), math.cos(a)
        o += [box(x, y, z, .5, .7, 1.5, c, c, .8, yaw=round(math.degrees(math.atan2(tx, tz)), 1)), beam((x + tx * .6, y + .5, z + tz * .6), (x + tx * 1.05, y + 1.35, z + tz * 1.05), .32, c, c, .8)]
    return o


def liberte():
    """The Seine's own Statue of Liberty on its island plinth."""
    M, m = '#4F8F7C', '#5FE0B8'
    o = [box(0, 0, 0, 13, 2.2, 13, SAND, FLOOD, .35), box(0, 2.2, 0, 8, 9.5, 8, STONE, FLOOD, .5, top=.82), box(0, 11.7, 0, 7.6, .9, 7.6, PALE, FLOOD, .9),
         cyl(0, 12.6, 0, 2.7, 9.6, M, m, .5, top=1.75, seg=9), box(0, 21, 0, 3.9, 4.6, 2.3, M, m, .6, top=.8), cyl(0, 25.9, .1, .95, 2.2, M, m, .7, top=.8, seg=8),
         beam((1.6, 24.8, 0), (3.0, 29.4, .3), .95, M, m, .65), cyl(3.05, 29.3, .3, .35, 1.3, GOLD, GOLD, 1.4, top=.75, seg=7), ball(3.05, 31.4, .3, [.75, 1.15, .75], '#FFB050', '#FF9A2E', 3.0, seg=8, rings=5),
         beam((-1.7, 24.6, .2), (-2.6, 21.6, 1.1), .9, M, m, .6), box(-2.5, 20.4, 1.5, 1.6, 2.6, .5, M, m, .8, yaw=-20)]
    for i in range(7):
        a = math.radians(20 + 140 * i / 6)
        o.append(beam((-1.0 * math.cos(a), 27.7 + .7 * math.sin(a), 0), (-2.4 * math.cos(a), 27.8 + 2.3 * math.sin(a), 0), .2, GOLD, GOLD, 1.8))
    return o


def invalides():
    """The gilded dome on the far left of the finale."""
    o = [box(0, 0, 0, 56, 30, 50, STONE, FLOOD, .4), box(0, 30, 0, 40, 6, 40, STONE, FLOOD, .5), cyl(0, 36, 0, 15, 17, STONE, FLOOD, .6, seg=16), rim(box(0, 38, 0, 3, 12, 1, DARK, LIT, 1.4), 12, 15),
         cyl(0, 53, 0, 16, 2.4, PALE, FLOOD, .9, seg=16), cyl(0, 55.4, 0, 13, 8, STONE, FLOOD, .7, seg=16), ball(0, 63, 0, [13.6, 17, 13.6], '#E8B23A', '#FFB52E', .95, seg=16, rings=7, half=True),
         cyl(0, 79, 0, 3.2, 7.5, '#E8B23A', GOLD, 1.6, seg=8), cyl(0, 86.5, 0, 2.6, 15, GOLD, GOLD, 1.8, top=.2, seg=6)]
    return o


def montgolfiere(r=11.0):
    """Blue and gold balloon over Passy, where the first manned flight took off
    in 1783. y = 0 is the basket."""
    B = '#1E3FA8'
    y = 15.5 + r
    o = [ball(0, y, 0, [r, r * 1.12, r], B, '#2F62FF', .55, seg=16, rings=10), cyl(0, y - r * 1.36, 0, r * .3, r * .5, B, '#FF9A3C', 1.0, top=r * .72, seg=12), box(0, 0, 0, 3.4, 2.2, 3.4, '#8A5A2A', AMBER, .6, top=1.15),
         ball(0, 4.6, 0, [.8, 1.5, .8], '#FFB050', '#FF9A2E', 3.0, seg=7, rings=5)]
    for k, g in ((.0, 1.5), (.42, 1.3), (-.42, 1.3)):
        o.append(ring(0, y + r * 1.12 * k, 0, r * math.sqrt(1 - k * k) * 1.01, .42, 'y', GOLD, GOLD, g, seg=16, sides=4))
    o += [rim(ball(0, y + r * .23, 0, [1.3, 1.5, .5], GOLD, GOLD, 1.5, seg=6, rings=4), 8, r * .98), rim(beam((0, y - r * .4, -r * .06), (0, y - r * .95, -r * .5), .5, ROSE, ROSE, 1.5), 8, r)]
    for x in (-1.6, 1.6):
        for z in (-1.6, 1.6):
            o.append(beam((x, 2.2, z), (x * 1.8, y - r * 1.33, z * 1.8), .14, '#D9C08A', AMBER, .7))
    return o


def moulin(base=13.0):
    """Rooftop windmill of a make-believe cabaret, sails set with bulbs."""
    B, z = '#27408F', 4.6
    y = base + 13
    o = [box(0, 0, 0, 15, base, 13, STONE, FLOOD, .38), box(0, base, 0, 15.8, .8, 13.8, PALE, FLOOD, .85), row(box(-5, 3.0, 6.6, 2.2, 6.0, .3, DARK, AMBER, 1.2), 3, [5, 0, 0]),
         cyl(0, base + .8, 0, 4.4, 10.5, B, '#3F6BFF', .55, top=2.9, seg=10), cyl(0, base + 11.3, 0, 3.6, .5, GOLD, GOLD, 1.6, seg=10), ball(0, base + 11.8, 0, [3.3, 3.4, 3.3], ROUGE, '#FF3658', .7, seg=10, rings=5, half=True),
         box(0, base + 2.2, 4.1, 1.8, 3.0, .4, DARK, AMBER, 1.6), box(0, base + 7.0, 3.4, 1.4, 1.8, .4, DARK, AMBER, 1.5), beam((0, y, 2.2), (0, y, z + .5), .9, GOLD, GOLD, 1.4)]
    for k in range(4):
        a = math.radians(24 + 90 * k)
        c, s = math.cos(a), math.sin(a)
        q = lambda u, v: (u * c - v * s, y + u * s + v * c, z)
        o += [beam(q(0, 0), q(9.4, 0), .34, '#FFE9C0', CHAMP, 1.4), *poly([q(2, .1), q(2, 2.2), q(9.4, 2.2), q(9.4, 0)], .24, ROUGE, '#FF3658', 2.0)]
        o += [beam(q(u, 0), q(u, 2.2), .16, GOLD, GOLD, 1.7) for u in (3.5, 5, 6.5, 8)]
    return o


# ================================================================ Trocadero
def terrasse(h=12.0, back=96, fwd=14):
    """The Parvis: stone terrace beside the deck, gilded statues, balustrade
    and stairs. z = 0 is the finale, the tower lies ahead."""
    F = FLOOD
    L = back + fwd
    zc = (fwd - back) / 2
    o = []
    for s in (-1, 1):
        o += [box(s * 15.6, 0, zc, 16.4, h - .3, L, STONE, F, .32), box(s * 15.6, h - .3, zc, 16.8, .3, L + .6, '#8C8474', F, .28),
              box(s * 23.6, h, zc, .6, 1.1, L, PALE, F, .75), box(s * 24.0, h - 1.2, zc, .3, .4, L, GOLD, GOLD, 1.7),
              row(arch(s * 23.9, 0, -back + 7, 10, h - 2.4, .5, 6.4, 7.6, SAND, F, .5, yaw=90, seg=6), int(L // 11), [0, 0, 11]),
              row(box(s * 23.75, .2, -back + 7, .3, 7.0, 6.0, DARK, AMBER, .9), int(L // 11), [0, 0, 11])]
        for k in range(6):
            z = -back + 8 + k * 16
            o += [box(s * 11.4, h, z, 2.6, 2.4, 2.6, PALE, F, .6), box(s * 11.4, h + 2.4, z, 3.0, .35, 3.0, PALE, F, .9), *figure(s * 11.4, h + 2.75, z, 5.4, '#D9A02E', '#FFB52E', 1.15, arm=s if k % 2 else -s)]
            if k < 5:
                o += lamp(s * 20.6, h, z + 8, 5.4)
        # monumental stairs down to the fountains
        for k in range(5):
            o.append(box(s * 15.6, 0, fwd + 1.5 + k * 3, 16.4, h - 2.2 - k * 2.2, 3, PALE if k % 2 else STONE, F, .5))
    return o


def fontaine(L=150):
    """The Warsaw fountains, lit blue and rose: z = 0 is the terrace end, the
    basin runs towards +z."""
    o = [box(0, 0, L / 2, 46, .7, L, SAND, FLOOD, .45), box(0, .6, L / 2, 42, .25, L - 4, '#1A4FA0', '#2F7DFF', .65), box(0, 0, -7, 30, 5.5, 8, STONE, FLOOD, .5), box(0, 5.5, -7, 31, .6, 9, PALE, FLOOD, .9)]
    # water cannons: long arcs from the upper basin towards the river
    for i in range(5):
        for s in (-1, 1):
            x, v = 5.5 + i * 2.7, .62 + .095 * i
            pts = [(s * x * (1 + .22 * t), 5.5 + 15 * v * 4 * t * (1 - t) - 5 * t, -4 + 66 * v * t) for t in (0, .12, .28, .5, .72, .88, 1)]
            c = (CIEL, '#F4FAFF', '#FF9CC0')[i % 3]
            o += poly(pts, .4, c, c, 1.2)
    # plumes on both sides, tallest near the river
    for s in (-1, 1):
        for k in range(9):
            z, h = 16 + k * (L - 24) / 8, 7 + 1.2 * k
            o += [cyl(s * 18.5, .8, z, .25, h, '#DDF0FF', (CIEL, ROSE)[k % 2], 1.1, top=1.1, seg=6), ball(s * 18.5, .8 + h, z, [1.5, .9, 1.5], '#F4FAFF', (CIEL, ROSE)[k % 2], 1.3, seg=6, rings=4),
                  ring(s * 18.5, 1.0, z, 2.4, .2, 'y', (CIEL, ROSE)[k % 2], (CIEL, ROSE)[k % 2], 1.8, seg=10, sides=3)]
    return o


# ================================================================== vehicles
def wheels(w, zs, r=.34, t=.24):
    return [ring(s * (w / 2 - t * .4), r, z, r * .68, r * .34, 'x', '#10131C', seg=10, sides=5) for z in zs for s in (-1, 1)] + \
        [box(s * (w / 2 - t * .35), r * .55, z, .12, r * .9, r * .9, '#C9D2E2', yaw=0) for z in zs for s in (-1, 1)]


def lights(w, y, zf, zb, dy=.16):
    return [row(box(-w / 2 + .28, y, zf, .3, dy + .06, .1, '#FFF4D6', '#FFF0C4', 2.4), 2, [w - .56, 0, 0]), row(box(-w / 2 + .2, y, zb, .26, dy, .1, ROUGE, '#FF2038', 2.2), 2, [w - .4, 0, 0])]


def deux_pattes(c, neon=None):
    """A little snail-backed tin car with a canvas roof."""
    o = [box(0, .38, -.1, 1.36, .5, 3.4, c), ball(0, .78, 1.12, [.52, .34, .8], c, seg=10, rings=6), box(0, .8, -.35, 1.3, .42, 2.0, c, top=.94), box(0, 1.18, -.4, 1.2, .42, 1.75, '#2A3042', LIT, .55, top=.8),
         ball(0, 1.42, -.42, [.6, .24, 1.05], '#E8DCC0', seg=10, rings=5), ball(0, .9, -1.35, [.62, .5, .62], c, seg=10, rings=6), box(0, .3, 1.86, 1.4, .14, .12, '#D5DBE8', metal=.8), box(0, .3, -1.86, 1.4, .14, .12, '#D5DBE8', metal=.8),
         box(0, .5, 1.72, .56, .5, .1, '#C9D2E2', metal=.7)]
    for s in (-1, 1):
        o += [ball(s * .7, .5, 1.2, [.2, .36, .5], c, seg=8, rings=5), ball(s * .7, .46, -1.2, [.16, .36, .5], c, seg=8, rings=5), ball(s * .56, .95, 1.62, .17, '#FFF4D6', '#FFEDB8', 2.4, seg=8, rings=5),
              box(s * .52, .66, -1.86, .18, .18, .1, ROUGE, '#FF2038', 2.3)]
    if neon:
        o.append(box(0, .2, 0, 1.1, .06, 2.8, neon, neon, 1.8))
    return o + wheels(1.46, (1.2, -1.2), .32)


def citadine(c):
    """Compact hatchback."""
    return [box(0, .3, 0, 1.72, .56, 3.7, c), box(0, .86, 1.2, 1.6, .16, 1.2, c, top=.9), box(0, .84, -.3, 1.6, .66, 2.5, '#1E2638', LIT, .45, top=.78), box(0, 1.46, -.38, 1.24, .1, 1.75, c),
            box(0, .5, 1.88, 1.0, .22, .06, DARK), *lights(1.72, .64, 1.86, -1.86, .2)] + wheels(1.8, (1.2, -1.2), .33)


def taxi():
    """Night taxi: dark saloon, roof lamp showing green for free."""
    c = '#39435A'
    return [box(0, .32, 0, 1.82, .56, 4.6, c, metal=.5, rough=.35), box(0, .86, -.15, 1.66, .56, 2.6, '#1A2132', LIT, .5, top=.76), box(0, 1.38, -.2, 1.24, .1, 1.7, c), box(0, 1.46, -.1, .8, .26, .3, '#EFFFF4', '#39F08A', 2.3),
            box(0, .5, 2.31, 1.2, .24, .06, '#C9D2E2'), box(0, .58, 0, 1.86, .07, 3.8, '#39F08A', '#39F08A', .9), *lights(1.82, .66, 2.3, -2.3)] + wheels(1.9, (1.45, -1.45), .35)


def autobus():
    """Single-decker city bus, white over jade."""
    W, L, H = 2.48, 9.8, 3.0
    o = [box(0, .35, 0, W, .95, L, JADE, '#3FD0A8', .25), box(0, 1.3, 0, W - .06, 1.25, L - .1, '#141A28', LIT, .6), box(0, 2.5, 0, W, .5, L, '#EDF1F6', COOL, .2), box(0, 1.26, 0, W + .04, .07, L + .04, '#F6FBF7', CHAMP, .9),
         box(0, 1.2, L / 2, W - .2, 1.35, .1, '#141A28', LIT, .5), box(0, 2.56, L / 2 + .03, 1.7, .34, .08, DARK, AMBER, 1.9), box(0, 2.5, -L / 2 - .02, 1.4, .3, .06, DARK, AMBER, 1.4),
         row(box(W / 2, 1.3, -L / 2 + 1.0, .05, 1.2, .12, '#EDF1F6'), 6, [0, 0, 1.55]), row(box(-W / 2, 1.3, -L / 2 + 1.0, .05, 1.2, .12, '#EDF1F6'), 6, [0, 0, 1.55]), box(0, 1.2, -L / 2, W - .5, 1.1, .08, '#141A28', LIT, .55)]
    return o + [row(box(-1.0, .62, L / 2 + .02, .36, .22, .08, '#FFF4D6', '#FFF0C4', 2.4), 2, [2.0, 0, 0]), row(box(-1.05, .7, -L / 2 - .02, .24, .4, .08, ROUGE, '#FF2038', 2.2), 2, [2.1, 0, 0])] + wheels(2.46, (3.1, -2.9), .48, .3)


def camion_boulanger():
    """Ribbed bakery van with its hatch open: lit shelves, loaves on the roof."""
    C, W, L = '#E9C27A', 1.96, 4.7
    o = [box(0, .36, -.35, W, 1.8, 3.9, C, AMBER, .16), box(0, .36, 1.95, W - .1, .92, .85, C, AMBER, .16, top=.93), box(0, 1.24, 1.68, W - .12, .82, .5, '#1E2638', LIT, .5, top=.86), box(0, 2.16, -.4, W + .06, .1, 4.0, '#8A3A2A'),
         box(0, .5, 2.39, .9, .6, .08, '#8A5A2A'), *lights(W, .72, 2.4, -2.32, .22), box(0, .95, -2.32, 1.3, .85, .08, '#4A2A14', AMBER, 1.2)]
    for s in (-1, 1):
        o += [row(box(s * W / 2, .46, -2.1, .06, .5, .1, '#C89A4E'), 8, [0, 0, .5]), box(s * (W / 2 + .01), 1.12, -.5, .06, .78, 2.4, '#4A2A14', AMBER, 1.35), box(s * (W / 2 + .3), 1.96, -.5, .7, .07, 2.6, ROUGE, ROUGE, .5),
              row(ball(s * (W / 2 + .05), 1.28, -1.45, [.1, .13, .26], '#D98A3A', '#E8882A', .5, seg=6, rings=4), 4, [0, 0, .62])]
    for k, (x, y) in enumerate(((-.5, 2.42), (-.05, 2.42), (.42, 2.42), (-.27, 2.72), (.18, 2.72))):  # baguettes
        o += [ball(x, y, -.4, [.21, .2, 1.65], '#D9923E', '#E88A2A', .55, seg=8, rings=6)]
    o += [row(beam((-.62, 2.62, -1.4), (-.32, 2.62, -1.15), .07, '#FFE6B8', CHAMP, .7), 4, [0, 0, .62]), row(beam((.3, 2.62, -1.4), (.58, 2.62, -1.15), .07, '#FFE6B8', CHAMP, .7), 4, [0, 0, .62])]
    return o + wheels(1.98, (1.65, -1.5), .36)


def colonne_morris(neon=ROSE):
    """Green playbill column with a scaled dome."""
    return [cyl(0, 0, 0, 1.0, .6, VERT, JADE, .4, seg=10), cyl(0, .6, 0, .78, 3.0, '#F6E3BE', neon, .85, seg=10), cyl(0, 3.6, 0, 1.15, .35, VERT, JADE, .55, seg=10), ball(0, 3.95, 0, [.95, .95, .95], '#1F6B65', JADE, .5, seg=10, rings=4, half=True),
            cyl(0, 4.85, 0, .14, .9, GOLD, GOLD, 1.8, top=.02, seg=5), ring(0, 3.55, 0, 1.1, .06, 'y', CHAMP, CHAMP, 2.0, seg=10, sides=3)]


def velo_cargo():
    """Three-wheeled ice-cream bicycle with a striped parasol."""
    o = [box(0, .5, .75, 1.1, .75, 1.0, '#F3E7D0', CHAMP, .3), box(0, 1.25, .75, 1.16, .08, 1.06, ROSE, ROSE, .9), beam((0, .7, .2), (0, .75, -.9), .08, VERT), beam((0, .75, -.7), (0, 1.25, -.75), .07, VERT), beam((0, 1.25, .1), (0, .6, .2), .07, VERT),
         cyl(0, 1.3, .75, .04, 1.2, '#D5DBE8', seg=5), cyl(0, 2.3, .75, 1.15, .5, ROUGE, '#FF4A60', .6, top=.06, seg=10), rim(ball(0, 2.3, 0, .07, CHAMP, CHAMP, 2.2, seg=5, rings=3), 10, 1.12, (0, .75)),
         box(0, 1.3, -.72, .42, .6, .26, '#2A4A8A'), box(0, 1.9, -.66, .2, .1, .2, '#E8B98A'), ball(0, 2.05, -.64, .16, '#E8B98A', seg=7, rings=5), cyl(0, 2.14, -.64, .2, .08, '#1C2436', seg=8),
         beam((-.18, 1.75, -.66), (-.32, 1.32, .02), .09, '#2A4A8A'), beam((.18, 1.75, -.66), (.32, 1.32, .02), .09, '#2A4A8A'), beam((-.12, 1.2, -.66), (-.14, .45, -.45), .13, '#1C2436'), beam((.12, 1.2, -.66), (.14, .55, -.8), .13, '#1C2436'),
         box(0, .75, 1.28, .3, .2, .08, '#FFF4D6', '#FFF0C4', 2.3), box(0, .95, -1.0, .2, .14, .08, ROUGE, '#FF2038', 2.3)]
    return o + [ring(s * .62, .36, .8, .3, .05, 'x', '#10131C', seg=12, sides=4) for s in (-1, 1)] + [ring(0, .36, -.85, .3, .05, 'x', '#10131C', seg=12, sides=4)]


def rame():
    """Green and white rubber-tyred metro car; flat roof at 3.2 m."""
    W, L, G = 2.8, 14.0, '#1FA37E'
    o = [box(0, .55, 0, W, .85, L - .3, G, '#27D6A0', .3), box(0, 1.4, 0, W - .02, 1.15, L - .3, '#EAF2EE', COOL, .28), box(0, 2.55, 0, W, .5, L - .3, '#EAF2EE', COOL, .3), box(0, 3.05, 0, W - .1, .15, L - .2, '#BFC9D4', COOL, .2),
         box(0, 1.34, 0, W + .05, .09, L - .25, '#8CFFD8', '#4FFFC2', 1.4), box(0, 2.98, 0, W + .04, .07, L - .25, CHAMP, CHAMP, 1.3), box(0, .2, 0, 2.2, .4, L - 2.4, '#20283A')]
    for s in (-1, 1):
        x = s * (W / 2 + .01)
        o += [row(box(x, 1.55, -5.1, .06, .88, 1.9, '#0E1420', '#FFD99A', .7), 4, [0, 0, 3.4]), row(box(x, .62, -3.4, .08, 2.0, 1.36, '#35C79A', '#2FE0A8', .3), 3, [0, 0, 3.4]),
              row(box(s * (W / 2 + .035), 1.6, -3.7, .06, .8, .46, '#0E1420', '#FFD99A', .75), 3, [0, 0, 3.4]), row(box(s * (W / 2 + .035), 1.6, -3.1, .06, .8, .46, '#0E1420', '#FFD99A', .75), 3, [0, 0, 3.4]),
              *[ring(s * 1.12, .42, z, .3, .13, 'x', '#0C0F18', seg=10, sides=4) for z in (-5.0, -3.8, 3.8, 5.0)]]
    for f in (-1, 1):
        z = f * (L / 2 - .1)
        o += [box(0, .55, z, W - .16, .85, .2, G, '#27D6A0', .45), box(0, 1.4, z, W - .16, 1.6, .2, '#EAF2EE', COOL, .35), box(0, 1.56, z + f * .08, 1.0, 1.0, .1, '#0E1420', '#FFD99A', .4),
              row(box(-.92, 1.56, z + f * .08, .62, 1.0, .1, '#0E1420', '#FFD99A', .35), 2, [1.84, 0, 0]), box(0, 2.66, z + f * .1, 1.3, .28, .08, '#0E1420', AMBER, 1.9), box(0, .3, z + f * .05, 2.0, .3, .3, '#20283A')]
        c, e, g = ('#FFF6DC', '#FFF2C8', 2.5) if f > 0 else (ROUGE, '#FF2038', 2.3)
        o += [row(box(-.98, .82, z + f * .12, .42, .3, .08, c, e, g), 2, [1.96, 0, 0])]
    return o


# ================================================================== hazards
def macaron():
    """A giant raspberry macaron rolling on its rim (axis = x)."""
    P, p2, C = '#FF5C93', '#FF2F78', '#FFF3DC'
    o = []
    for s in (-1, 1):
        o += [ball(s * .36, 0, 0, [.44, 1.1, 1.1], P, p2, .55, seg=20, rings=10), ring(s * .33, 0, 0, 1.01, .12, 'x', '#FF86AE', p2, .7, seg=20, sides=6)]
        # ruffled foot
        o += [ball(s * .31, 1.1 * math.cos(a), 1.1 * math.sin(a), [.12, .1, .13], '#FF9CBC', p2, .6, seg=6, rings=4) for a in (2 * math.pi * k / 22 for k in range(22))]
        # icing zigzag and gold leaf: they show the spin
        q = lambda a, r: (s * (.36 + .44 * math.sqrt(max(0, 1 - (r / 1.1) ** 2)) + .02), r * math.cos(a), r * math.sin(a))
        o += poly([q(a + (.35 if k % 2 else 0), r) for k, (a, r) in enumerate(((0, .92), (.15, .5), (.9, .8), (1.6, .35), (2.9, .3), (3.0, .75), (3.6, .9)))], .1, C, CHAMP, 1.0)
        o += [ball(*q(4.4, .62), [.07, .17, .17], GOLD, GOLD, 1.9, seg=6, rings=4), ball(*q(5.3, .8), [.07, .12, .12], GOLD, GOLD, 1.9, seg=6, rings=4)]
    o += [ring(0, 0, 0, .82, .22, 'x', C, CHAMP, .95, seg=20, sides=6)]
    return o + [ball(0, 1.02 * math.cos(a), 1.02 * math.sin(a), [.2, .12, .12], '#FF2F5E', '#FF1F50', 1.0, seg=6, rings=4) for a in (2 * math.pi * k / 7 for k in range(7))]


def lustre_boule():
    """Crystal chandelier swinging over the track; hook at the top centre."""
    o = [ring(0, 1.42, 0, .12, .04, 'z', GOLD, GOLD, .9, seg=8, sides=4), cyl(0, -.95, 0, .07, 2.3, GOLD, GOLD, .6, seg=6), ball(0, .95, 0, [.26, .2, .26], GOLD, GOLD, .65, seg=8, rings=5), ball(0, -.55, 0, [.3, .36, .3], GOLD, GOLD, .6, seg=8, rings=5),
         ball(0, -1.2, 0, [.24, .32, .24], '#BFE2FF', CIEL, 1.0, seg=8, rings=5)]
    for r, y, n in ((1.35, -.3, 10), (.8, .45, 6)):
        c = dict(start=180 / n, end=360 + 180 / n)
        o += [ring(0, y, 0, r, .07, 'y', GOLD, GOLD, .8, seg=20, sides=4), rim(cyl(0, y + .05, 0, .06, .26, '#FFF6E4', CHAMP, .55, seg=5), n, r), rim(ball(0, y + .42, 0, [.1, .17, .1], '#FFE9A8', '#FFC860', 1.7, seg=6, rings=4), n, r),
              rim(cyl(0, y - .5, 0, .02, .42, '#BFE2FF', CIEL, .9, top=.11, seg=4), n, r, **c), rim(beam((0, y - .02, 0), (0, y + (.55 if n == 6 else -.2), -r + .1), .06, GOLD, GOLD, .55), n, r),
              rim(beam((0, y, 0), (0, y + .72, -r * .85), .04, '#BFE2FF', CIEL, .7), n, r, **c)]
    return o

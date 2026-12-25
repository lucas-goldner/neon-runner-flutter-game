"""Istanbul models: landmarks, vehicles and street dressing, all built from the
kit's primitives. Local frame: y up, +z = front, +x to the LEFT when looking
along +z. Mosques are lit scenery only."""
import math

# ------------------------------------------------------------------ colours
STONE, MARBLE, KUFEKI, BRICK, ROSE = '#B9A184', '#E8E0D2', '#D6C8AE', '#A2583C', '#C8715A'
LEAD, IRON, DARK, WOOD = '#74859E', '#39404F', '#241E30', '#6B4128'
GOLD, AMBER, SAFFRON, LIT = '#FFC54A', '#FFB04A', '#FF9018', '#FFDFA0'
TURK, COBALT, TULIP, MAGENTA, VIOLET, MINT = '#19D3C5', '#2F6BFF', '#FF3450', '#FF3DA5', '#8E5BFF', '#5BE7A9'
CREAM, WHITE = '#FFF1D6', '#F4F7FF'
FLOOD, COOL, WARM = '#FFC078', '#9DB8FF', '#FF9C50'


# ----------------------------------------------------------- part shorthands
def _p(shape, color, e=None, g=None, **k):
    d = dict(shape=shape, color=color, **k)
    if e:
        d.update(emissive=e, glow=1.0 if g is None else g)
    return d


def r3(v):
    return round(v, 3)


def box(x, y, z, w, h, d, color, e=None, g=None, **k):
    """Box standing on y."""
    return _p('box', color, e, g, pos=[r3(x), r3(y + h / 2), r3(z)], size=[r3(w), r3(h), r3(d)], **k)


def cyl(x, y, z, r, h, color, e=None, g=None, top=None, seg=12, **k):
    if top is not None:
        k.update(rBottom=r3(r), rTop=r3(top))
    else:
        k['r'] = r3(r)
    return _p('cylinder', color, e, g, pos=[r3(x), r3(y), r3(z)], height=r3(h), seg=seg, **k)


def ball(x, y, z, r, color, e=None, g=None, seg=8, rings=5, **k):
    if isinstance(r, (list, tuple)):
        k['radii'] = [r3(v) for v in r]
    else:
        k['r'] = r3(r)
    return _p('sphere', color, e, g, pos=[r3(x), r3(y), r3(z)], seg=seg, rings=rings, **k)


def beam(a, b, t, color, e=None, g=None, **k):
    return _p('beam', color, e, g, **{'from': [r3(v) for v in a], 'to': [r3(v) for v in b]}, thick=t, **k)


def gable(x, y, z, w, h, d, color, e=None, g=None, **k):
    return _p('gable', color, e, g, pos=[r3(x), r3(y), r3(z)], size=[r3(w), r3(h), r3(d)], **k)


def arch(x, y, z, w, h, d, ow, oh, color, e=None, g=None, **k):
    return _p('arch', color, e, g, pos=[r3(x), r3(y), r3(z)], size=[r3(w), r3(h), r3(d)], opening=[r3(ow), r3(oh)], **k)


def torus(x, y, z, r, t, axis, color, e=None, g=None, seg=16, sides=4):
    return _p('torus', color, e, g, pos=[r3(x), r3(y), r3(z)], r=r3(r), tube=r3(t), axis=axis, seg=seg, sides=sides)


def poly(pts, t, color, e, g, **k):
    return [beam(a, b, t, color, e, g, **k) for a, b in zip(pts, pts[1:])]


def row(part, n, step):
    return dict(part, repeat=dict(n=n, step=[r3(v) for v in step]))


def ring(part, n, r, x=0, z=0, a0=0, a1=360, rz=None):
    a = dict(n=n, r=r3(r), center=[r3(x), r3(z)], **{'from': a0, 'to': a1})
    if rz:
        a['rz'] = r3(rz)
    return dict(part, around=a)


def neon_arch(x, y, z, w, h, t, e, g=2.0, n=8):
    """Neon tube tracing a round-headed opening w x h."""
    r = min(w / 2, h)
    pts = [(x - w / 2, y, z)] + [(x - w / 2 * math.cos(math.pi * i / n), y + h - r + r * math.sin(math.pi * i / n), z)
                                 for i in range(n + 1)] + [(x + w / 2, y, z)]
    return poly(pts, t, e, e, g)


def lite(parts, far=False):
    """Bulbs, finials and little domes with as few faces as their size on
    screen allows; `far` for models that never come closer than ~300 m."""
    out = []
    for p in parts:
        if p['shape'] == 'sphere' and p.get('rings', 5) < 6:
            r = max(p.get('radii', [p.get('r', 0)]))
            half = p.get('half')
            if r < .46 and not half:
                p = dict(p, seg=4, rings=2)
            elif r < 1 and not half:
                p = dict(p, seg=min(p['seg'], 5), rings=min(p['rings'], 3))
            elif half and r < 4.2:
                p = dict(p, seg=min(p['seg'], 7 if far else 8), rings=2 if far or r < 2.8 else 3)
        elif far and p['shape'] == 'cylinder':
            p = dict(p, seg=min(p['seg'], 14 if max(p.get('r', 0), p.get('rBottom', 0)) > 4 else 6))
        out.append(p)
    return out


# ------------------------------------------------------------------ lettering
FONT = {
    'A': '01110 10001 10001 11111 10001 10001 10001', 'B': '11110 10001 10001 11110 10001 10001 11110',
    'C': '01111 10000 10000 10000 10000 10000 01111', 'D': '11110 10001 10001 10001 10001 10001 11110',
    'E': '11111 10000 10000 11110 10000 10000 11111', 'G': '01111 10000 10000 10011 10001 10001 01111',
    'H': '10001 10001 10001 11111 10001 10001 10001', 'I': '111 010 010 010 010 010 111',
    'K': '10001 10010 10100 11000 10100 10010 10001', 'L': '1000 1000 1000 1000 1000 1000 1111',
    'M': '10001 11011 10101 10101 10001 10001 10001', 'N': '10001 11001 11001 10101 10011 10011 10001',
    'O': '01110 10001 10001 10001 10001 10001 01110', 'P': '11110 10001 10001 11110 10000 10000 10000',
    'R': '11110 10001 10001 11110 10100 10010 10001', 'S': '01111 10000 10000 01110 00001 00001 11110',
    'T': '11111 00100 00100 00100 00100 00100 00100', 'U': '10001 10001 10001 10001 10001 10001 01110',
    'V': '10001 10001 10001 10001 01010 01010 00100', 'Y': '10001 10001 01010 00100 00100 00100 00100',
    'Z': '11111 00001 00010 00100 01000 10000 11111', ' ': '00 00 00 00 00 00 00',
}
MARKS = {'Ç': ('C', 'c'), 'Ş': ('S', 'c'), 'İ': ('I', 'i'), 'Ğ': ('G', 'g'), 'Ö': ('O', 'o'), 'Ü': ('U', 'o')}


def text(word, x, y, z, h, e, g=2.2, dots=False, back=False):
    """Dot-matrix lettering of cap height h, centred on x, read from +z (or
    from -z with `back`). `dots`: single bulbs, as on a mahya."""
    s = h / 7
    sg = -1 if back else 1
    cells, cx = [], 0
    for c in word:
        base, mark = MARKS.get(c, (c, ''))
        rows = FONT[base].split()
        n = len(rows[0])
        for j, r in enumerate(rows):
            i = 0
            while i < n:
                if r[i] == '1':
                    k = i
                    while not dots and k + 1 < n and r[k + 1] == '1':
                        k += 1
                    cells.append((cx + (i + k) / 2, 6 - j, k - i + 1))
                    i = k
                i += 1
        m = (n - 1) / 2
        if mark == 'c':
            cells += [(cx + m, -1.1, 1), (cx + m - .5, -1.9, 1)]
        elif mark == 'i':
            cells.append((cx + m, 8.1, 1))
        elif mark == 'o':
            cells += [(cx + m - 1, 8.1, 1), (cx + m + 1, 8.1, 1)]
        elif mark == 'g':
            cells += [(cx + m, 7.8, 2), (cx + m - 1.4, 8.6, 1), (cx + m + 1.4, 8.6, 1)]
        cx += n + (1.2 if not dots else 1.6)
    w = cx - 1.2
    k = .62 if dots else 1.0
    return [box(x + sg * (a - w / 2 + .5) * s, y + b * s, z, max(.1, (n - 1 + k) * s), k * s, .3 * s + .08, e, e, g) for a, b, n in cells]


# ------------------------------------------------------- Ottoman architecture
def alem(x, y, z, h, g=1.6):
    """Gilded finial."""
    return [cyl(x, y, z, h * .07, h, GOLD, GOLD, g, top=.02, seg=5), ball(x, y + h * .3, z, h * .15, GOLD, GOLD, g, seg=6, rings=4),
            ball(x, y + h * .56, z, h * .1, GOLD, GOLD, g, seg=6, rings=3)]


def kubbe(x, y, z, r, sq=.86, seg=12, rings=4, fin=None, g=.26, color=LEAD, e=COOL):
    """Lead dome springing from y."""
    o = [ball(x, y, z, [r, r * sq, r], color, e, g, seg=seg, rings=rings, half=True)]
    if fin is None:
        fin = r * .42
    return o + (alem(x, y + r * sq * .97, z, fin) if fin > .6 else [])


def kasnak(x, y, z, r, h, n, wall=KUFEKI, seg=16, win=AMBER, g=1.7, wg=.36):
    """Drum with a ring of lit windows."""
    return [cyl(x, y, z, r, h, wall, FLOOD, wg, seg=seg),
            ring(box(0, y + h * .16, 0, max(.35, 2 * math.pi * r / n * .42), h * .62, .3, DARK, win, g), n, r * .992, x, z),
            cyl(x, y + h, z, r * 1.05, r * .07 + .12, wall, FLOOD, .6, seg=seg)]


def minare(x, z, h, r=1.9, seref=3, y=0.0, wall=KUFEKI, cap=LEAD, ringc=LIT, seg=9):
    """Pencil minaret with lit balconies (şerefe) and a lead cone."""
    y0, y1 = y + h * .17, y + h * .81
    o = [box(x, y, z, r * 2.7, h * .15, r * 2.7, wall, FLOOD, .34), cyl(x, y + h * .15, z, r * 1.5, h * .035, wall, FLOOD, .4, top=r, seg=seg),
         cyl(x, y0, z, r, y1 - y0, wall, FLOOD, .42, top=r * .8, seg=seg)]
    for i in range(seref):
        b = y + h * (.43 + .30 * (i + .4) / max(1, seref) if seref > 1 else .62)
        o += [cyl(x, b - r * .9, z, r * .95, r * .9, wall, FLOOD, .75, top=r * 1.75, seg=seg), cyl(x, b, z, r * 1.75, r * .22, ringc, ringc, 2.1, seg=seg),
              cyl(x, b + r * .22, z, r * 1.7, r * .42, wall, FLOOD, .7, seg=seg)]
    o += [cyl(x, y1, z, r * .98, h * .012, wall, FLOOD, .9, seg=seg), cyl(x, y1 + h * .012, z, r * .98, h * .135, cap, COOL, .3, top=.06, seg=seg)]
    return o + alem(x, y + h * .945, z, h * .055, 2.0)


def windows(a, b, y, h, w, n, color=AMBER, g=1.5, sides='nsew', t=.25):
    """A row of n lit windows on each wall of a block 2a x 2b."""
    o = []
    for s in sides:
        if s in 'ns':
            z, st = (b if s == 'n' else -b), 2 * a / n
            o.append(row(box(-a + st / 2, y, z, w, h, t * 2, DARK, color, g), n, [st, 0, 0]))
        else:
            x, st = (a if s == 'e' else -a), 2 * b / n
            o.append(row(box(x, y, -b + st / 2, t * 2, h, w, DARK, color, g), n, [0, 0, st]))
    return o


def selatin(a, R, h1, h2, h3, minarets, court=0.0, wall=KUFEKI, detail=True, trim=None, sides='nsew'):
    """Imperial mosque: hall 2a x 2a under a central dome of radius R carried
    by four half domes, courtyard in front (+z). h1 = outer walls, h2 = half
    dome springing, h3 = springing of the main dome."""
    k = R * 1.1
    o = [box(0, 0, 0, 2 * a, h1, 2 * a, wall, FLOOD, .3), box(0, h1, 0, 2 * a + .9, .7, 2 * a + .9, wall, FLOOD, .75),
         box(0, h1 + .7, 0, 2 * a * .86, h2 - h1 - .7, 2 * a * .86, wall, FLOOD, .36), box(0, h2 - .5, 0, 2 * a * .87, .5, 2 * a * .87, wall, FLOOD, .75),
         box(0, h2, 0, 2 * k, h3 - h2, 2 * k, wall, FLOOD, .4)]
    o += windows(a, a, h1 * .12, h1 * .26, a * .07, 7, sides=sides) + windows(a, a, h1 * .55, h1 * .28, a * .06, 9, LIT, 1.4, sides=sides)
    o += windows(a * .86, a * .86, h1 + (h2 - h1) * .3, (h2 - h1) * .45, a * .05, 9, AMBER, 1.5, sides=sides)
    rh = min(R * .92, a * .86 - k + R * .28)
    for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):  # half domes and their exedrae
        x, z = sx * k * .98, sz * k * .98
        o.append(cyl(x, h2, z, rh * 1.02, (h3 - h2) * .24, wall, FLOOD, .5, seg=16))
        o += kubbe(x, h2 + (h3 - h2) * .24, z, rh, sq=(h3 - h2) * .72 / rh, seg=14, fin=0)
        o.append(ring(box(0, h2 + (h3 - h2) * .03, 0, rh * .16, (h3 - h2) * .17, .3, DARK, AMBER, 1.6), 14, rh * 1.02, x, z))
        if detail:
            for q in (-1, 1) if sides != 'nw' or sx < 0 or sz > 0 else ():
                ex, ez = x + sx * rh * .62 + (q * rh * .72 if sz else 0), z + sz * rh * .62 + (q * rh * .72 if sx else 0)
                o += [cyl(ex, h2 - .4, ez, rh * .4, 1.2, wall, FLOOD, .5, seg=9), *kubbe(ex, h2 + .8, ez, rh * .39, seg=9, rings=3, fin=0)]
    c = a * .86 - R * .36
    for sx in (-1, 1):
        for sz in (-1, 1):
            o += kasnak(sx * c, h2, sz * c, R * .36, 1.7, 8, wall, 8) + kubbe(sx * c, h2 + 2.0, sz * c, R * .36, seg=10, rings=3)
            t = k * 1.0  # weight towers
            o += [cyl(sx * t, h2, sz * t, R * .17, h3 - h2 + R * .1, wall, FLOOD, .5, seg=8),
                  *kubbe(sx * t, h3 + R * .1, sz * t, R * .18, sq=1.1, seg=8, rings=3, fin=R * .14)]
    o += kasnak(0, h3, 0, R * 1.0, R * .28, 24, wall, 24, LIT, 2.0)
    o += kubbe(0, h3 + R * .33, 0, R, sq=.9, seg=22, rings=7, fin=R * .5, g=.3)
    if trim:
        o += [box(0, h1 + .2, 0, 2 * a + 1.1, .22, 2 * a + 1.1, trim, trim, 1.7), cyl(0, h3 + R * .31, 0, R * 1.06, .22, trim, trim, 1.9, seg=22)]
    if court:
        o += avlu(a, a + court, court, h1, wall, detail)
    for (x, z, h, r, n) in minarets:
        o += minare(x, z, h, r, n, wall=wall)
    return o


def avlu(a, zc, c, h1, wall, detail=True):
    """Arcaded forecourt 2a x 2c centred on zc: walls, a dome over every bay."""
    h = h1 * .56
    o = [box(s * (a - 2.6), 0, zc, 5.2, h, 2 * c, wall, FLOOD, .32) for s in (-1, 1)] + [box(0, 0, zc + c - 2.6, 2 * a, h, 5.2, wall, FLOOD, .32),
         box(0, 0, zc - c + 3, 2 * a, h * 1.25, 6, wall, FLOOD, .32)]
    n = max(5, round(2 * a / 6.2))
    st = 2 * a / n
    r = st * .43
    o += [row(ball(-a + st / 2, h * q, z, [r, r * .8, r], LEAD, COOL, .28, seg=8, rings=3, half=True), n, [st, 0, 0]) for z, q in ((zc + c - 2.6, 1), (zc - c + 3, 1.25))]
    m = max(4, round((2 * c - 8) / st))
    sz = (2 * c - 8) / m
    o += [row(ball(s * (a - 2.6), h, zc - c + 6 + sz / 2, [r, r * .8, r], LEAD, COOL, .28, seg=8, rings=3, half=True), m, [0, 0, sz]) for s in (-1, 1)]
    o += [row(box(s * a, h * .3, zc - c + 6 + sz / 2, .5, h * .38, 1.5, DARK, AMBER, 1.3), m, [0, 0, sz]) for s in (-1, 1)]
    o.append(row(box(-a + st / 2, h * .3, zc + c, 1.5, h * .38, .5, DARK, AMBER, 1.3), n, [st, 0, 0]))
    # monumental portal with its own little dome, steps
    o += [box(0, 0, zc + c - 1.6, 9, h * 1.65, 5.4, wall, FLOOD, .5), box(0, h * 1.65, zc + c - 1.6, 9.7, .6, 6.1, wall, FLOOD, .9),
          box(0, .5, zc + c + 1.1, 3.6, h * .95, .4, DARK, LIT, 1.9), *neon_arch(0, .5, zc + c + 1.3, 5.2, h * 1.25, .28, GOLD, 1.6, 6),
          *kubbe(0, h * 1.65 + .6, zc + c - 1.6, 3.0, seg=10, rings=3), box(0, 0, zc + c + 3, 13, .5, 5, MARBLE, FLOOD, .4)]
    if detail:  # ablution fountain
        o += [cyl(0, 0, zc, 4.0, 5.2, MARBLE, AMBER, .6, seg=6), cyl(0, 5.2, zc, 4.6, .5, MARBLE, FLOOD, .8, seg=6), *kubbe(0, 5.7, zc, 3.6, seg=10, rings=3)]
    return o


def tek_kubbe(a, R, h1, minarets, wall=KUFEKI, porch=True):
    """Single-dome mosque: cube, four great arches, windowed drum, dome."""
    o = [box(0, 0, 0, 2 * a, h1, 2 * a, wall, FLOOD, .34), box(0, h1, 0, 2 * a + .8, .6, 2 * a + .8, wall, FLOOD, .8)]
    for i, (sx, sz) in enumerate(((0, 1), (0, -1), (1, 0), (-1, 0))):  # lunettes full of windows
        o += [dict(p, **({'yaw': 90} if sx else {})) if 'yaw' not in p else p for p in
              [arch(sx * a * .98, h1 * .55, sz * a * .98, 2 * a * .96, h1 * .62, 1.2, 2 * a * .78, h1 * .52, wall, FLOOD, .55, seg=10)]]
    o += windows(a, a, h1 * .12, h1 * .22, a * .09, 6) + windows(a + .2, a + .2, h1 * .45, h1 * .2, a * .07, 7, LIT, 1.5)
    for sx in (-1, 1):
        for sz in (-1, 1):
            o += [cyl(sx * a * .86, h1, sz * a * .86, R * .15, h1 * .34, wall, FLOOD, .6, seg=8), *kubbe(sx * a * .86, h1 * 1.34, sz * a * .86, R * .16, sq=1.1, seg=8, rings=3, fin=R * .15)]
    o += kasnak(0, h1 + .6, 0, R, R * .32, 20, wall, 20, LIT, 1.9) + kubbe(0, h1 + .9 + R * .34, 0, R * .98, sq=.88, seg=18, rings=6, fin=R * .45)
    if porch:
        st = 2 * a / 5
        o += [box(0, 0, a + 3, 2 * a, h1 * .42, 6, wall, FLOOD, .34), row(ball(-a + st / 2, h1 * .42, a + 3, [st * .42, st * .36, st * .42], LEAD, COOL, .28, seg=8, rings=3, half=True), 5, [st, 0, 0]),
              row(box(-a + st / 2, .4, a + 6, st * .62, h1 * .3, .4, DARK, AMBER, 1.5), 5, [st, 0, 0])]
    for (x, z, h, r, n) in minarets:
        o += minare(x, z, h, r, n, wall=wall)
    return o


def mahya(word, x0, x1, y, z, h, e=LIT, dots=True):
    """Lights strung between two minarets: an old custom of the city."""
    m = (x0 + x1) / 2
    sag = lambda t, d: y + d + 2.2 * (2 * t - 1) ** 2
    o = []
    for d in (h * 1.45, -h * .42):
        pts = [(x0 + (x1 - x0) * i / 8, sag(i / 8, d), z) for i in range(9)]
        o += poly(pts, .12, GOLD, GOLD, .9)
    return o + text(word, m, y, z, h, e, 2.6, dots=dots)


# ---------------------------------------------------------------- landmarks
def galata_kulesi():
    """62.6 m: Genoese shaft, two arcaded top storeys, balcony, lead cone."""
    S = '#C4A886'
    o = [cyl(0, 0, 0, 9.6, 1.2, STONE, FLOOD, .4, seg=24), cyl(0, 1.2, 0, 8.35, 38.8, S, FLOOD, .36, top=7.85, seg=26)]
    for y, r in ((12, 8.45), (24, 8.3), (33.5, 8.15)):
        o.append(cyl(0, y, 0, r, .55, S, FLOOD, .85, seg=26))
    for i, (y, n) in enumerate(((5, 6), (15, 8), (20, 8), (27.5, 8), (36, 14))):
        rr = 8.35 - .5 * y / 39
        o += [ring(box(0, y, 0, 1.25, 2.6, .5, DARK, AMBER, 1.9), n, rr, a0=i * 11, a1=360 + i * 11),
              ring(box(0, y + 2.6, 0, 1.9, .45, .7, S, FLOOD, 1.0), n, rr, a0=i * 11, a1=360 + i * 11)]
    # uplights washing the shaft
    o.append(ring(beam((0, 1.2, .55), (0, 11.4, .1), .5, SAFFRON, SAFFRON, .85), 14, 8.3))
    # first arcaded storey
    o += [cyl(0, 40, 0, 7.9, 1.0, S, FLOOD, .9, top=8.7, seg=26), cyl(0, 41, 0, 7.0, 5.6, DARK, AMBER, 1.5, seg=26),
          ring(arch(0, 41, 0, 3.85, 5.8, 1.0, 2.5, 4.9, S, FLOOD, .55, seg=6), 14, 8.25), cyl(0, 46.8, 0, 8.7, .7, S, FLOOD, .95, seg=26)]
    # balcony with its iron rail and a turquoise ring of light
    o += [cyl(0, 47.5, 0, 8.4, .5, S, FLOOD, .7, top=9.7, seg=26), torus(0, 48.1, 0, 9.75, .17, 'y', TURK, TURK, 2.4, seg=26, sides=3), torus(0, 49.2, 0, 9.6, .08, 'y', GOLD, GOLD, 1.4, seg=26, sides=3),
          ring(box(0, 48, 0, .09, 1.2, .09, IRON, GOLD, .6), 24, 9.6)]
    # second, recessed storey
    o += [cyl(0, 48, 0, 6.2, 5.0, DARK, LIT, 1.7, seg=26), ring(arch(0, 48, 0, 3.35, 5.2, .8, 2.0, 4.3, S, FLOOD, .6, seg=6), 14, 7.1),
          cyl(0, 53.2, 0, 7.6, .7, S, FLOOD, 1.0, top=8.3, seg=26)]
    # cone, ribs of light, lantern and gilded finial
    o += [cyl(0, 53.9, 0, 8.3, 11.6, '#5F708C', COOL, .34, top=.7, seg=26), torus(0, 54.0, 0, 8.35, .16, 'y', AMBER, AMBER, 2.2, seg=26, sides=3)]
    o.append(ring(beam((0, 53.95, .05), (0, 65.4, -7.55), .14, TURK, TURK, 1.5), 13, 8.3))
    o += [cyl(0, 65.4, 0, .85, 1.6, S, LIT, 1.6, seg=8), cyl(0, 67, 0, 1.0, 1.5, '#5F708C', COOL, .4, top=.1, seg=8), *alem(0, 68.2, 0, 4.4, 2.2)]
    return o


def sur_kapisi():
    """Fragment of the Genoese wall with a gate; the raised run passes through."""
    S = '#A98D6C'
    o = [arch(0, 0, 0, 22, 12.6, 4.4, 15.6, 10.6, S, FLOOD, .3, seg=12)]
    for z in (2.35, -2.35):
        o += neon_arch(0, 0, z, 15.9, 10.75, .24, SAFFRON, 2.0, 12)
    for s in (-1, 1):
        o += [cyl(s * 12.8, -13, 0, 4.2, 29, S, FLOOD, .3, top=3.9, seg=14), cyl(s * 12.8, 16, 0, 4.7, .8, S, FLOOD, .8, seg=14),
              ring(box(0, 16.8, 0, 1.15, 1.5, .8, S, FLOOD, .55), 9, 4.2, s * 12.8, 0), ring(box(0, 7, 0, .5, 2.4, .4, DARK, AMBER, 2.0), 6, 4.05, s * 12.8, 0),
              ring(box(0, 0, 0, .5, 2.4, .4, DARK, AMBER, 2.0), 6, 4.1, s * 12.8, 0, a0=30, a1=390)]
    o.append(row(box(-8.4, 12.6, 0, 1.3, 1.5, 4.4, S, FLOOD, .55), 8, [2.4, 0, 0]))
    return o


def balikci(x, z, s, coat, tip, lean=0.0):
    """Angler at the railing: x = lateral, s = side he faces."""
    return [box(x, 0, z, .42, .85, .5, '#2A3044', COOL, .16), box(x, .85, z, .5, .72, .62, coat, coat, .5, top=.85), ball(x, 1.8, z, .2, '#D9A47C', FLOOD, .7, seg=5, rings=3),
            box(x, 1.9, z, .42, .16, .42, coat, coat, .7), beam((x + s * .3, 1.2, z + .1), (x + s * 4.9, 3.7 + lean, z + .3), .08, '#E8D9B8', LIT, .9),
            box(x + s * 4.9, 3.6 + lean, z + .3, .22, .22, .22, tip, tip, 3.0), beam((x + s * 4.9, 3.7 + lean, z + .3), (x + s * 5.6, -5.8, z + .3), .035, '#CFE4FF', COOL, .8)]


def galata_koprusu(L, H):
    """The bridge under and beside the track; y = 0 is the roadway, the water
    lies at -H. Promenades with anglers, fish restaurants below, the opening
    span with its four towers in the middle."""
    B = '#8FA2B5'
    o = []
    half = L / 2
    for s in (-1, 1):
        o += [box(s * 9.9, -.75, 0, 5.6, .7, L, '#4A5568', COOL, .12), box(s * 12.7, -1.25, 0, .5, 1.2, L, B, TURK, .35), box(s * 12.95, -.62, 0, .14, .2, L, TURK, TURK, 2.3),
              box(s * 12.5, .98, 0, .14, .12, L, '#BFD6E4', TURK, .8), box(s * 12.5, .5, 0, .07, .07, L, '#BFD6E4', COOL, .5),
              row(box(s * 12.5, -.05, -half + 1, .14, 1.05, .14, '#BFD6E4', COOL, .4), int(L // 10), [0, 0, 10])]
        # lamps: twin globes
        n = int(L // 26)
        z0 = -(n - 1) * 13
        o += [row(cyl(s * 12.1, -.05, z0, .1, 6.6, IRON, COOL, .25, seg=5), n, [0, 0, 26]), row(box(s * 12.1, 6.4, z0, 1.7, .1, .1, IRON, COOL, .3), n, [0, 0, 26])]
        for d in (-.8, .8):
            o.append(row(ball(s * 12.1 + d, 6.75, z0, .34, CREAM, LIT, 2.6, seg=6, rings=3), n, [0, 0, 26]))
        # anglers, five kinds repeated along the railing
        kinds = (('#C93A3A', TULIP), ('#E8B53A', MINT), ('#2F7FBF', AMBER))
        for k, (c, t) in enumerate(kinds):
            z = -half + 9 + k * 10.2 + (1.7 if s > 0 else 0) + (k * k % 3) * .7
            m = int((L - 16 - k * 5.1) // 31) + (1 if k == 0 else 0)
            o += [row(p, m, [0, 0, 31]) for p in balikci(s * 11.7, z, s, c, t, (k % 3) * .35)]
            if k:
                o.append(row(cyl(s * 11.0, -.05, z + .8, .22, .42, '#E9EEF5' if k == 1 else '#3E6FD0', COOL, .5, top=.27, seg=7), m, [0, 0, 31]))
        # restaurants on the lower deck
        for a, b in ((-half + 6, -30), (30, half - 6)):
            n = int((b - a) // 8)
            for q, c in enumerate((AMBER, SAFFRON, MAGENTA, AMBER, TURK)):
                m = len(range(q, n, 5))
                if m:
                    o.append(row(box(s * 11.6, -H + 1.0, a + 4 + q * 8, .4, 2.5, 6.8, DARK, c, 1.5), m, [0, 0, 40]))
                    o.append(row(box(s * 12.6, -H + 3.6, a + 4 + q * 8, 1.7, .16, 7.4, (TULIP, CREAM, COBALT, GOLD, TULIP)[q], (TULIP, CREAM, COBALT, GOLD, TULIP)[q], .7), m, [0, 0, 40]))
            o += [box(s * 9, -H + .45, (a + b) / 2, 9.4, .5, b - a, '#5B6478', COOL, .15), row(box(s * 12.0, -H + .6, a, .45, H - 1.5, .5, B, COOL, .35), n + 1, [0, 0, 8]),
                  box(s * 13.6, -H + .95, (a + b) / 2, .1, .14, b - a, GOLD, GOLD, 1.8)]
        # opening span: arched girders and towers
        pts = [(s * 12.2, -1.3 - 3.0 * abs(i / 5) ** 2, i * 5.6) for i in range(-5, 6)]
        o += poly(pts, .6, B, TURK, .5)
        for z in (-31, 31):
            x = s * 15.3
            o += [box(x, -H, z, 5.4, H - .4, 6.4, '#7C8696', COOL, .2), box(x, -.4, z, 4.0, 9.4, 4.4, '#C9CFD8', FLOOD, .28), box(x, 9.0, z, 5.0, .5, 5.4, B, TURK, .8),
                  box(x, 9.5, z, 4.3, 2.6, 4.7, DARK, LIT, 1.5), row(box(x - 2.1, 9.5, z, .25, 2.6, 4.9, '#C9CFD8', FLOOD, .3), 3, [2.1, 0, 0]), box(x, 12.1, z, 5.0, .4, 5.4, B, FLOOD, .7),
                  cyl(x, 12.5, z, 3.4, 2.6, LEAD, COOL, .35, top=.1, seg=4), *alem(x, 15.0, z, 2.6, 2.0), box(x, 1.6, z, 4.1, .2, 4.5, TURK, TURK, 1.8), box(x, 6.4, z, 4.1, .2, 4.5, TURK, TURK, 1.8)]
    o += [row(box(0, -H, -half + 18, 15, H - .8, 2.2, '#59617A', COOL, .14), 4, [0, 0, 42]), row(box(0, -H, half - 18, 15, H - .8, 2.2, '#59617A', COOL, .14), 4, [0, 0, -42])]
    return o


def martilar(pts, s=1.0):
    """Gulls: white bodies and bent wings catching the light."""
    o = []
    for i, (x, y, z) in enumerate(pts):
        a = i * 2.4
        dx, dz = math.cos(a), math.sin(a)
        f = .35 + .5 * ((i * 7) % 5) / 4
        W = dict(color=WHITE, e='#FFE3C8', g=1.1)
        o.append(beam((x - dz * .5 * s, y, z + dx * .5 * s), (x + dz * .5 * s, y + .05, z - dx * .5 * s), .24 * s, **W))
        for q in (-1, 1):
            m = (x + q * dx * .75 * s, y + f * s, z + q * dz * .75 * s)
            o += [beam((x, y + .1, z), m, .13 * s, **W), beam(m, (x + q * dx * 1.6 * s, y + f * .75 * s, z + q * dz * 1.6 * s), .08 * s, **W)]
    return o


def vapur(stripe=TULIP):
    """City-line ferry, 46 m: white upper works, lit saloon windows, yellow
    funnel. Bow = +z."""
    hull = lambda w, l0, l1: [[-w * .75, -l0], [w * .75, -l0], [w, -l0 + 4], [w, l1 - 13], [w * .62, l1 - 5], [0, l1], [-w * .62, l1 - 5], [-w, l1 - 13], [-w, -l0 + 4]]
    pr = lambda w, a, b, y0, y1, c, e, g: _p('prism', c, e, g, points=hull(w, a, b), y0=y0, y1=y1)
    W = '#EEF0F2'
    o = [pr(5.4, 22, 24, 0, 1.7, '#1D2230', COOL, .12), pr(5.45, 22.1, 24.1, 1.7, 2.1, stripe, stripe, 1.4), pr(5.5, 22.2, 24.2, 2.1, 3.0, W, FLOOD, .5),
         pr(5.0, 20, 17, 3.0, 5.4, W, FLOOD, .45), pr(5.6, 21, 19, 5.4, 5.7, W, FLOOD, .8), pr(4.7, 17, 12, 5.7, 8.0, W, FLOOD, .45), pr(5.3, 18.4, 14, 8.0, 8.3, W, FLOOD, .8)]
    for s in (-1, 1):
        o += [row(box(s * 5.02, 3.6, -17.5, .25, 1.15, 1.7, DARK, LIT, 1.9), 9, [0, 0, 2.6]), row(box(s * 4.72, 6.2, -14.6, .25, 1.15, 1.7, DARK, AMBER, 1.9), 8, [0, 0, 2.6]),
              row(ball(s * 5.3, 8.7, -14, .16, CREAM, LIT, 2.4, seg=5, rings=3), 9, [0, 0, 3.1]), torus(s * 5.35, 9.3, -4, .5, .14, 'x', TULIP, TULIP, 1.3, seg=8)]
    o += [box(0, 8.3, 8.4, 6.2, 2.3, 4.4, W, FLOOD, .5), box(0, 9.0, 10.65, 5.8, 1.1, .2, DARK, LIT, 1.7), box(0, 10.6, 8.2, 7.4, .3, 5.4, W, FLOOD, .9),
          cyl(0, 8.3, -2.5, 1.7, 5.2, '#F2B52E', AMBER, .8, top=1.5, seg=12, stretch=[1, 1.35]), cyl(0, 12.6, -2.5, 1.58, .9, '#20242E', COOL, .2, seg=12, stretch=[1, 1.35]),
          cyl(0, 10.9, 7.5, .12, 6.2, W, FLOOD, .7, seg=5), ball(0, 17.2, 7.5, .22, WHITE, LIT, 3, seg=5, rings=3), box(0, .06, -26, 7.0, .07, 10, '#CFE7FF', COOL, .55, top=.7),
          box(0, .06, 23.4, 2.6, .07, 4.4, '#CFE7FF', COOL, .6)]
    return o


def balik_ekmek(neon=TULIP):
    """Ornate little boat grilling fish at the quay: canopy, onion domes,
    strings of bulbs."""
    G = '#B8362C'
    o = [_p('prism', G, neon, .3, points=[[-2.2, -5], [2.2, -5], [2.6, -2], [2.6, 3], [0, 6.6], [-2.6, 3], [-2.6, -2]], y0=.0, y1=1.5),
         _p('prism', GOLD, GOLD, 1.3, points=[[-2.25, -5.1], [2.25, -5.1], [2.7, -2], [2.7, 3], [0, 6.8], [-2.7, 3], [-2.7, -2]], y0=1.5, y1=1.75)]
    for s in (-1, 1):
        o += [row(cyl(s * 2.1, 1.7, -4, .12, 2.6, GOLD, GOLD, 1.0, seg=6), 4, [0, 0, 2.1]), row(ball(s * 2.25, 4.1, -4, .15, CREAM, LIT, 2.8, seg=5, rings=3), 7, [0, 0, 1.05])]
    o += [box(0, 4.3, -.8, 5.2, .35, 8, G, neon, .8), box(0, 1.8, -.8, 3.2, 1.1, 5.4, DARK, SAFFRON, 1.8), box(0, 4.7, -.8, 3.4, 1.0, 5.6, GOLD, AMBER, .9, top=.7)]
    for z in (-3.6, -.8, 2.0):
        o += [ball(0, 5.9, z, [.95, 1.25, .95], GOLD, AMBER, 1.1, seg=8, rings=5), cyl(0, 6.9, z, .12, 1.1, GOLD, GOLD, 2.0, top=.02, seg=4)]
    return o


def kayiklar(pts):
    """Rowing boats with a lantern each."""
    o = []
    for i, (x, z) in enumerate(pts):
        c = (TULIP, TURK, GOLD, COBALT, WHITE)[i % 5]
        a = i * 1.1
        ux, uz = math.sin(a), math.cos(a)
        o += [beam((x - ux * 2.4, .35, z - uz * 2.4), (x + ux * 2.4, .45, z + uz * 2.4), 1.1, c, c, .45), beam((x - ux * 2.6, .95, z - uz * 2.6), (x + ux * 3.0, 1.1, z + uz * 3.0), .3, CREAM, FLOOD, .6),
              cyl(x, .9, z, .05, 1.8, WOOD, FLOOD, .4, seg=4), ball(x, 2.8, z, .3, AMBER, AMBER, 3.0, seg=6, rings=4)]
    return o


def halic_koprusu(L, z1, z2):
    """Cable-stayed metro bridge up the Golden Horn; runs along local z."""
    W = '#DDE4F0'
    o = [box(0, 13, 0, 9, 1.4, L, '#5E6B84', COOL, .25), box(0, 14.4, 0, 9.4, .22, L, TURK, TURK, 1.3), row(cyl(0, 0, -L / 2 + 20, 1.6, 13, '#8792A8', COOL, .2, seg=8), 9, [0, 0, (L - 40) / 8])]
    for z in (z1, z2):
        o += [box(0, 0, z, 4.4, 66, 3.6, W, COOL, .55, top=.3), cyl(0, 65.8, z, .5, 5.5, GOLD, AMBER, 2.2, top=.05, seg=5)]
        for q in (-1, 1):
            for i in range(9):
                o.append(beam((0, 38 + i * 3.0, z), (0, 14.4, z + q * (14 + i * 7.6)), .32, W, '#BFD0FF', .95))
        o += [box(0, 14.4, z, 11, 3.4, 15, '#7C89A2', LIT, .7), box(0, 17.8, z, 12.4, .6, 17, W, COOL, .7)]
    # a metro train on its way across
    o += [row(box(0, 14.6, z1 + 22, 3.0, 3.4, 20, '#E9EDF5', COOL, .5), 4, [0, 0, 20.8]), row(box(0, 15.9, z1 + 22, 3.1, 1.2, 18.6, DARK, LIT, 2.0), 4, [0, 0, 20.8])]
    return o


def tepe(rx, rz, h, n=54, seed=5):
    """Dark hillside sprinkled with lit houses, to stand a mosque on."""
    o = [ball(0, 0, 0, [rx, h * 1.02, rz], '#2C2444', '#6A4A9A', .16, seg=22, rings=6, half=True), cyl(0, h * .8, 0, rx * .5, h * .2, '#3A3152', '#7A5AAA', .2, seg=20, stretch=[1, rz / rx])]
    for i in range(n):
        u, v = (i * .61803) % 1, ((i * seed * .3247) % 1)
        a, f = 2 * math.pi * u, .62 + .36 * v
        x, z = rx * f * math.cos(a), rz * f * math.sin(a)
        y = h * math.sqrt(max(0, 1 - f * f)) - 1.5
        c = ('#7A5A62', '#8A6A58', '#6A5A78')[i % 3]
        o += [box(x, y - 3, z, 9 + 5 * v, 10 + 5 * u, 9, c, WARM, .14, yaw=round(math.degrees(-a) + 90)), box(x, y + 1.6, z, 9.4 + 5 * v, 1.6, 9.4, DARK, (AMBER, LIT, SAFFRON)[i % 3], .8, yaw=round(math.degrees(-a) + 90))]
    return o


def yeni_cami():
    a, z = 23.5, 23.5
    o = selatin(a, 9.6, 14.5, 19.5, 27.5, [(-a + 1, z - .5, 53, 1.75, 3), (a - 1, z - .5, 53, 1.75, 3)], court=17.0, sides='new')
    # tiers of galleries on the flank that faces the water
    for s in (-1, 1):
        o += [row(arch(s * (a + 2.2), 0, -a + 4.2, 4.6, 7.2, 4.4, 3.3, 6.0, KUFEKI, FLOOD, .45, yaw=90, seg=6), 9, [0, 0, 4.7]), box(s * (a + 2.2), 7.2, -2, 5.4, .6, 44, LEAD, COOL, .3),
              row(box(s * (a + .3), .6, -a + 4.2, .5, 5.2, 2.8, DARK, SAFFRON, 1.2), 9, [0, 0, 4.7])]
    return o + mahya('HOŞ GELDİNİZ', -a + 1, a - 1, 35.5, z - .5, 4.1, dots=False)


def sultanahmet():
    """The Blue Mosque: cascade of domes, six minarets, great forecourt.
    Positions of dome, minarets and court walls from OSM."""
    a = 28.0
    M = [(-a, a, 64, 2.1, 3), (a, a, 64, 2.1, 3), (-a, -a, 64, 2.1, 3), (a, -a, 64, 2.1, 3), (-a + .5, a + 62, 54, 1.9, 2), (a - .5, a + 62, 54, 1.9, 2)]
    o = selatin(a, 12.2, 15.5, 22.0, 33.0, M, court=31.0, wall='#D3CDC2', sides='nw')
    # two-storey side galleries towards the garden
    for s in (-1,):
        o += [row(arch(s * (a + 2.4), 0, -a + 4.6, 5.0, 7.0, 4.8, 3.6, 5.8, '#D3CDC2', FLOOD, .42, yaw=90, seg=6), 10, [0, 0, 5.1]), box(s * (a + 2.4), 7.0, -.5, 5.6, .5, 51, LEAD, COOL, .35),
              row(box(s * (a + .3), .6, -a + 4.6, .6, 5.2, 3.0, DARK, AMBER, 1.3), 10, [0, 0, 5.1]), row(box(s * a, 8.4, -a + 4.6, .6, 2.6, 1.7, DARK, '#8FD8FF', 1.3), 10, [0, 0, 5.1])]
    return o + mahya('SEVGİ', -a, a, 41.0, a, 7.4)


def suleymaniye():
    a = 28.0
    M = [(-a - 1, a + 2, 72, 2.2, 3), (a + 1, a + 2, 72, 2.2, 3), (-a - 1, a + 56, 56, 2.0, 2), (a + 1, a + 56, 56, 2.0, 2)]
    return selatin(a, 13.2, 17.0, 24.0, 36.0, M, court=27.0, detail=False, sides='nw')


def ayasofya():
    """Hagia Sophia in its real layout (nave along x, apse at +x): the shallow
    40-window dome between two half domes, the four great buttress towers,
    the window-filled tympanum towards the square, four unequal minarets."""
    R, D = '#C9765C', '#D9A184'
    o = [box(-3, 0, 0, 72, 13.5, 70, R, WARM, .26), box(-3, 13.5, 0, 73, .8, 71, D, FLOOD, .7), box(-2, 14.3, 0, 66, 9.2, 58, R, WARM, .3), box(-2, 23.5, 0, 67, .7, 59, LEAD, COOL, .4),
         box(0, 24, 0, 35, 16.4, 33.5, R, WARM, .32), box(0, 40.2, 0, 36.4, .9, 35, D, FLOOD, .85)]
    for s in (1, -1):  # tympana: great arch, two rows of windows
        z = s * 17
        o += [arch(0, 24.2, s * 17.6, 33.5, 16.2, 2.6, 27.5, 14.6, R, WARM, .42, seg=14), box(0, 24.4, z - s * .2, 27, 14, .5, '#8E4A3C', SAFFRON, .5),
              *neon_arch(0, 24.4, s * 19.0, 27.8, 14.6, .3, GOLD, 1.7, 14), row(box(-10.2, 25.6, z + s * .2, 2.0, 4.0, .4, DARK, LIT, 2.0), 7, [3.4, 0, 0]),
              row(box(-6.8, 31.6, z + s * .2, 2.0, 3.8, .4, DARK, LIT, 2.0), 5, [3.4, 0, 0])]
        for x in (-20.4, 20.4):  # buttress towers
            o += [box(x, 0, s * 26, 8.6, 32, 15.5, R, WARM, .36), box(x, 32, s * 26, 9.4, .7, 16.3, D, FLOOD, .9), box(x, 32.7, s * 23.6, 8.0, 4.6, 10.6, R, WARM, .4, top=.86),
                  gable(x, 37.3, s * 23.6, 7.6, 2.4, 9.4, LEAD, COOL, .4), row(box(x, 8, s * 33.8, 1.5, 3.4, .4, DARK, AMBER, 1.7), 3, [0, 8, 0]),
                  row(box(x + (4.35 if x > 0 else -4.35), 9, s * 26, .3, 3.0, 1.5, DARK, AMBER, 1.5), 3, [0, 8, 0])]
        # aisle walls: arched windows in two storeys, outer buttresses
        o += [row(box(-31, 3.0, s * 35.1, 2.4, 4.6, .4, DARK, AMBER, 1.5), 6, [4.6, 0, 0]), row(box(8, 3.0, s * 35.1, 2.4, 4.6, .4, DARK, AMBER, 1.5), 5, [4.6, 0, 0]),
              row(box(-29, 16.2, s * 29.1, 2.2, 4.4, .4, DARK, SAFFRON, 1.6), 3, [4.2, 0, 0]), row(box(-7.4, 15.8, s * 29.1, 2.4, 5.0, .4, DARK, AMBER, 1.6), 5, [3.7, 0, 0]),
              row(box(-36, 0, s * 37.4, 2.6, 12.5, 5.0, D, WARM, .34, top=.75), 4, [22.0, 0, 0])]
        for x in (-30, 30):  # stair domes at the corners
            o += [cyl(x, 23.5, s * 21, 4.4, 3.0, R, WARM, .5, seg=10), *kubbe(x, 26.5, s * 21, 4.4, sq=.7, seg=10, rings=3, fin=1.4)]
    for s in (1, -1):  # half domes with a crown of windows, exedrae
        x = s * 16.8
        o += [cyl(x, 24, 0, 16.2, 3.6, R, WARM, .45, seg=22), ring(box(0, 24.7, 0, 1.7, 2.4, .4, DARK, LIT, 1.9), 22, 16.1, x, 0), *kubbe(x, 27.6, 0, 15.8, sq=.72, seg=20, rings=5, fin=0)]
        for q in (-1, 1):
            o += [cyl(s * 28.6, 19, q * 12.4, 8.2, 3.2, R, WARM, .45, seg=14), ring(box(0, 19.6, 0, 1.5, 2.0, .4, DARK, AMBER, 1.6), 12, 8.1, s * 28.6, q * 12.4), *kubbe(s * 28.6, 22.2, q * 12.4, 8.0, sq=.66, seg=14, rings=4, fin=0)]
    o += [cyl(35, 0, 0, 7.4, 21, R, WARM, .36, seg=8), ring(box(0, 7, 0, 2.0, 5, .4, DARK, AMBER, 1.7), 8, 7.0, 35, 0), *kubbe(35, 21, 0, 7.2, sq=.66, seg=12, rings=4, fin=2.4)]  # apse
    o += [box(-42, 0, 0, 13, 15, 62, R, WARM, .3), box(-42, 15, 0, 13.8, .7, 63, D, FLOOD, .75), row(gable(-42, 15.7, -24, 6.8, 2.2, 13.4, LEAD, COOL, .35, yaw=90), 7, [0, 0, 8]),
          row(box(-48.6, 6, -24, .4, 5, 3, DARK, AMBER, 1.5), 7, [0, 0, 8])]  # narthex
    # the great dome: forty windows of light, ribs
    o += [cyl(0, 41, 0, 17.0, 1.0, D, FLOOD, .8, seg=40), ring(box(0, 42, 0, 1.25, 3.0, .5, DARK, LIT, 2.4), 40, 16.2), ring(box(0, 42, 0, .8, 3.7, 1.6, D, FLOOD, .6), 40, 16.6, a0=4.5, a1=364.5),
          cyl(0, 45.6, 0, 17.2, .6, D, FLOOD, .9, seg=40), cyl(0, 42, 0, 15.6, 3.6, DARK, AMBER, 1.2, seg=24), ball(0, 46.0, 0, [16.6, 10.6, 16.6], LEAD, COOL, .34, seg=30, rings=7, half=True)]
    prev = None
    for i in range(5):
        t = math.radians(84 * i / 4)
        q = (0, 46.0 + 10.7 * math.sin(t), 16.7 * math.cos(t) - 16.7)
        if prev:
            o.append(ring(beam(prev, q, .26, '#A9B9D2', COOL, .75), 20, 16.7))
        prev = q
    o += alem(0, 56.3, 0, 7.0, 2.4)
    # minarets: brick one at the south-east, slim one, Sinan's stout western pair
    o += minare(-52.6, 33.8, 72, 3.1, 1, wall='#D9CBB4', ringc=LIT, seg=12) + minare(-53.6, -39.2, 72, 3.1, 1, wall='#D9CBB4', ringc=LIT, seg=12)
    o += minare(44.2, 32.3, 70, 2.9, 1, wall='#B9543E', ringc=AMBER, seg=8) + minare(52.5, -41.0, 72, 2.2, 1, wall='#D9CBB4', ringc=LIT, seg=10)
    return o


def turbeler():
    """Domed tombs in the garden, kept low under the view."""
    o = []
    for x, z, r, h in ((-34, 0, 8.2, 8.5), (-9, 6, 6.4, 7.5), (12, 15, 8.0, 8.5)):
        o += [cyl(x, 0, z, r, h, MARBLE, FLOOD, .4, seg=8), ring(box(0, h * .3, 0, 1.5, h * .4, .4, DARK, AMBER, 1.5), 8, r * .93, x, z), cyl(x, h, z, r * 1.05, .5, MARBLE, FLOOD, .8, seg=8),
              *kubbe(x, h + .5, z, r * .9, sq=.6, seg=12, rings=4, fin=1.8)]
    return o


# ------------------------------------------------------------ covered markets
SPICE = ('#FF8A12', '#E0281E', '#FFC21A', '#7FB52E', '#B4501E', '#F4E0A0', '#C2185B')


def lamba(x, y, z, r, c, chain=1.2, seg=6):
    """Little mosaic-glass lantern."""
    o = [ball(x, y, z, [r, r * 1.12, r], c, c, 1.35, seg=seg, rings=4), cyl(x, y + r * .95, z, r * .5, r * .5 + chain * .5, GOLD, GOLD, 1.0, top=.03, seg=4)]
    return o


def tonoz(L, w, h, ow, oh, wall, we, wg, rib, neon, bay=8.0, seg=14):
    """Barrel-vaulted market street of length L, open at both ends."""
    n = int(L // bay)
    z0 = -(n - 1) * bay / 2
    o = [arch(0, 0, 0, w, h, L, ow, oh, wall, we, wg, seg=seg), row(arch(0, 0, z0 - bay / 2, ow + 1.2, oh + .7, .9, ow - .7, oh - .35, rib[0], rib[1], rib[2], seg=seg), n + 1, [0, 0, bay])]
    for z in (z0 - bay / 2 - .52,):
        o += [row(p, n + 1, [0, 0, bay]) for p in neon_arch(0, 0, z, ow - .5, oh - .22, .16, neon, 2.0, 10)[1:-1]]
    return o, n, z0, bay


def dukkanlar(o, n, z0, bay, ow, colors, goods):
    """Lit booths between the ribs of a vault, both sides; everything stays
    outside the three lanes."""
    x = ow / 2
    for s in (-1, 1):
        for q, c in enumerate(colors):
            m = len(range(q, n, len(colors)))
            if not m:
                continue
            st = [0, 0, bay * len(colors)]
            z = z0 + q * bay
            o += [row(box(s * (x - .12), .2, z, .25, 3.5, bay - 1.8, DARK, c, .7), m, st), row(box(s * (x - .75), 0, z, 1.0, 1.05, bay - 1.9, WOOD, WARM, .3), m, st),
                  row(box(s * (x - .5), 3.75, z, 1.0, .18, bay - 1.5, (TULIP, TURK, GOLD, COBALT, MAGENTA)[q % 5], (TULIP, TURK, GOLD, COBALT, MAGENTA)[q % 5], .9), m, st)]
            o += [row(p, m, st) for p in goods(s, x, z, q)]
    return o


def baharat(s, x, z, q):
    """Cones of spice in brass bowls, strings of dried peppers."""
    o = []
    for i in range(4):
        c = SPICE[(i + 2 * q) % 7]
        o.append(cyl(s * (x - .72), 1.05, z - 2.25 + i * 1.5, .62, .8, c, c, .95, top=.04, seg=8))
    for i in range(3):
        c = SPICE[(i + q) % 3]
        o.append(box(s * (x - .4), 2.3, z - 2 + i * 2, .22, 1.3, .22, c, c, .9, top=.5))
    return o


def hediyelik(s, x, z, q):
    """Carpets, copper trays and tea glasses."""
    c = ((TULIP, GOLD), (COBALT, CREAM), (TURK, TULIP), (MAGENTA, GOLD), (SAFFRON, COBALT))[q % 5]
    o = [box(s * (x - .3), .3, z - 1.9, .12, 3.2, 1.9, c[0], c[0], .75), box(s * (x - .37), 1.0, z - 1.9, .1, 1.7, 1.0, c[1], c[1], .85), box(s * (x - .44), 1.5, z - 1.9, .1, .7, .4, c[0], c[0], .9)]
    for i in range(3):
        o.append(cyl(s * (x - .72), 1.05, z + .2 + i * 1.1, .34, .75, ('#E8843C', GOLD, '#E8843C')[i], AMBER, .9, top=.12, seg=7))
    return o


def kapi(z, w, h, ow, oh, wall, neon, words, s=1):
    """Gatehouse in front of a vault; s = side it faces."""
    o = [arch(0, 0, z, w, h, 3.0, ow, oh, wall, FLOOD, .42, seg=14), box(0, h, z, w + 1.2, .8, 4.2, wall, FLOOD, .9)]
    f = z + s * 1.6
    o += neon_arch(0, 0, f, ow + .3, oh + .15, .34, neon, 2.4, 14) + neon_arch(0, 0, f, ow + 1.8, oh + .9, .16, GOLD, 1.6, 14)
    o += text(words, 0, oh + 1.9, f + s * .1, 1.75, LIT, 2.6, back=s < 0)
    e = w / 2
    for q in (-1, 1):
        o += [box(q * (e - .9), 0, f, 1.8, h, .8, MARBLE, FLOOD, .6), box(q * (e - 1.6), h + .8, z, 3.2, 3.2, 3.6, wall, FLOOD, .5), box(q * (e - 1.6), h + 1.4, z, 1.5, 1.9, 3.8, DARK, AMBER, 1.6),
              *kubbe(q * (e - 1.6), h + 4.0, z, 1.9, sq=1.0, seg=9, rings=3, fin=1.6)]
    return o


def misir_carsisi(L=94.0):
    ow, oh = 16.6, 11.4
    o, n, z0, bay = tonoz(L, 30, 12.6, ow, oh, '#B0694A', SAFFRON, .3, ('#D9B48A', FLOOD, .75), SAFFRON)
    dukkanlar(o, n, z0, bay, ow, (AMBER, SAFFRON, '#FFC062', '#FF7A3C', AMBER), baharat)
    for x in (-3.6, 0, 3.6):  # lanterns under the crown
        for q, c in enumerate((GOLD, TULIP, SAFFRON, MAGENTA)):
            m = len(range(q, n, 4))
            if m:
                o += [row(p, m, [0, 0, bay * 4]) for p in lamba(x, 8.6 if x else 9.4, z0 + q * bay + (2 if x else 0), .52, c, .9)]
    o += kapi(-L / 2 - 1.2, 30, 15.4, ow, oh, '#CDAE86', SAFFRON, 'MISIR ÇARŞISI', -1) + [arch(0, 0, L / 2 + 1, 30, 14, 2, ow, oh, '#CDAE86', FLOOD, .4, seg=14)]
    for x in (-10.4, 10.4):  # lead domes along the roof
        o.append(row(ball(x, 12.6, z0, [3.4, 2.7, 3.4], LEAD, COOL, .28, seg=8, rings=3, half=True), n, [0, 0, bay]))
    for s in (-1, 1):  # shop fronts along the outside
        o += [row(box(s * 15.1, .3, z0, .4, 3.4, bay * .72, DARK, AMBER, 1.2), n, [0, 0, bay]), box(s * 16.2, 3.9, 0, 2.6, .2, L - 4, TULIP, TULIP, .6),
              row(box(s * 15.1, 7.4, z0, .4, 2.4, 1.5, DARK, LIT, 1.5), n, [0, 0, bay])]
    return o


def misir_kanadi(L=112.0):
    """The bazaar's second wing."""
    n = int(L // 8)
    z0 = -(n - 1) * 4
    o = [box(0, 0, 0, 32, 10.5, L, '#B0694A', FLOOD, .22), box(0, 10.5, 0, 33, .6, L + 1, '#CDAE86', FLOOD, .7)]
    for x in (-11, 11):
        o.append(row(ball(x, 11.1, z0, [3.3, 2.7, 3.3], LEAD, COOL, .28, seg=9, rings=3, half=True), n, [0, 0, 8]))
    for s in (-1, 1):
        o += [row(box(s * 16.1, .3, z0, .4, 3.4, 5.8, DARK, AMBER, 1.2), n, [0, 0, 8]), row(box(s * 16.1, 6.0, z0, .4, 2.4, 1.6, DARK, LIT, 1.5), n, [0, 0, 8]), box(s * 17.2, 3.9, 0, 2.4, .2, L - 4, TULIP, TULIP, .6)]
    return o


def kapali_carsi(L=108.0):
    """Main street of the Grand Bazaar: painted vault, hundreds of lanterns."""
    ow, oh = 16.6, 12.0
    o, n, z0, bay = tonoz(L, 26, 13.4, ow, oh, '#B07A30', '#D98420', .7, ('#125A78', '#0FA8B8', .5), TURK, bay=9.0)
    dukkanlar(o, n, z0, bay, ow, (LIT, TURK, AMBER, MAGENTA, GOLD), hediyelik)
    # painted medallions and bands on the vault
    for s in (-1, 1):
        for ang, c in ((38, TULIP), (62, COBALT)):
            a = math.radians(ang)
            r = ow / 2 - .1
            x, y = s * r * math.cos(a), oh - ow / 2 + r * math.sin(a)
            o.append(row(beam((x, y, z0 - 2.6), (x, y, z0 + 2.6), .55, c, c, .6), n, [0, 0, bay]))
    lam = (TURK, TULIP, GOLD, COBALT, MAGENTA, SAFFRON, MINT)
    for i, x in enumerate((-5.0, -2.5, 0, 2.5, 5.0)):
        for q in range(3) if i % 2 == 0 else (0, 2):
            m = len(range(q, n, 3))
            z = z0 + q * bay + (i % 2) * 3.4 - 1.7
            o += [row(p, m, [0, 0, bay * 3]) for p in lamba(x, (8.4, 9.3, 8.7, 9.3, 8.4)[i], z, (.62, .5, .74, .5, .62)[i], lam[(i * 2 + q) % 7], (.7, 1.1, 1.8, 1.1, .7)[i])]
    o += kapi(-L / 2 - 1.2, 27, 16.2, ow, oh, '#E3D9C6', TURK, 'KAPALI ÇARŞI', -1) + [arch(0, 0, L / 2 + 1, 27, 15, 2, ow, oh, '#E3D9C6', FLOOD, .4, seg=14)]
    for x in (-8, 8):
        o.append(row(ball(x, 13.4, z0, [3.6, 2.8, 3.6], LEAD, COOL, .28, seg=8, rings=3, half=True), n, [0, 0, bay]))
    return o


def damlar(nx, nz, step=8.0, h=8.5):
    """Bazaar roofscape: a carpet of little lead domes with roof lanterns."""
    W, D = nx * step, nz * step
    o = [box(0, 0, 0, W, h, D, '#A86A4A', WARM, .16), box(0, h, 0, W + .6, .4, D + .6, '#CDAE86', FLOOD, .5)]
    for i in range(nx):
        x = -W / 2 + step * (i + .5)
        o += [row(ball(x, h + .4, -D / 2 + step / 2, [2.9, 2.3, 2.9], ('#9C6A54', LEAD)[i % 2], (WARM, COOL)[i % 2], .22, seg=8, rings=3, half=True), nz, [0, 0, step]),
              row(box(x, h + 2.5, -D / 2 + step / 2, .8, .9, .8, DARK, (AMBER, TURK)[i % 2], 1.6), nz, [0, 0, step])]
    return o


# --------------------------------------------------------- the lost aqueduct
def bozdogan(H, bays=5):
    """Valens' aqueduct reaching across the street: two tiers of arches, the
    run passes under a wide arch of the upper tier. y = 0 is the deck, the
    street lies at -H. Water glows in the channel on top."""
    S, T = '#A98F70', 14.8
    o = [arch(0, 0, 0, 22.4, T, 5.6, 15.8, 11.6, S, FLOOD, .32, seg=14)]
    for z in (2.95, -2.95):
        o += neon_arch(0, 0, z, 16.1, 11.75, .3, TURK, 2.3, 14)
        o += [box(0, 12.2, z, 1.6, 2.0, .5, MARBLE, FLOOD, .8, top=1.25)]
    for s in (-1, 1):
        x = s * 16.1
        st = [s * 9.8, 0, 0]
        o += [row(arch(x, -H, 0, 9.8, H, 5.6, 6.6, H - 2.0, S, FLOOD, .26, seg=8), bays, st), row(arch(x, 0, 0, 9.8, T, 5.0, 6.0, 9.6, S, FLOOD, .32, seg=8), bays, st),
              box(s * 9.4, -H, 0, 3.6, H, 6.6, S, FLOOD, .24), box(s * (11.2 + bays * 4.9), -.5, 0, bays * 9.8, .7, 6.4, S, FLOOD, .7)]
        o += [row(p, bays, st) for p in neon_arch(x, 0, -2.7, 6.2, 9.7, .16, SAFFRON, 1.5, 8)]
                # water spilling from the channel into the street
        for k in (1, 3):
            xs = s * (11.2 + 9.8 * k)
            o += [box(xs, -H + .1, -3.6, 1.5, T + H - .4, .16, '#8FF4FF', TURK, 1.0, alpha=.55), box(xs, -H + .05, -4.5, 4.6, .25, 3.2, '#CFFBFF', TURK, 1.6)]
    w = 22.4 + 2 * bays * 9.8
    o += [box(0, T, 0, w, .7, 6.6, S, FLOOD, .75), box(0, T + .7, 2.6, w, 1.1, .7, S, FLOOD, .4), box(0, T + .7, -2.6, w, 1.1, .7, S, FLOOD, .4), box(0, T + 1.1, 0, w, .3, 4.4, TURK, TURK, 1.7)]
    for z in (3.0, -3.0):
        o.append(box(0, T + 1.75, z, w, .16, .16, TURK, TURK, 2.4))
    return o + text('BOZDOĞAN KEMERİ', 0, T + 2.9, 0, 1.7, LIT, 2.4, back=True)


def cemberlitas():
    """Column of Constantine: scorched porphyry drums held by iron hoops."""
    P = '#8A3440'
    o = [box(0, 0, 0, 9.5, 2.2, 9.5, STONE, FLOOD, .35), box(0, 2.2, 0, 7.6, 4.2, 7.6, STONE, FLOOD, .32, top=.9), box(0, 6.4, 0, 6.2, 4.6, 6.2, '#A08C74', FLOOD, .32, top=.72), cyl(0, 11, 0, 2.3, 1.0, STONE, FLOOD, .7, seg=14)]
    y = 12.0
    for i in range(6):
        o += [cyl(0, y, 0, 1.72, 3.1, P, '#FF6A5A', .42, top=1.66, seg=14), cyl(0, y + 3.1, 0, 1.92, .5, '#D98A6A', FLOOD, .8, seg=14)]
        for d in (.9, 2.2):
            o.append(torus(0, y + d, 0, 1.74, .09, 'y', SAFFRON, SAFFRON, 1.8, seg=10, sides=3))
        y += 3.6
    return o + [box(0, y, 0, 4.2, .8, 4.2, MARBLE, FLOOD, .8), box(0, y + .8, 0, 3.4, 1.6, 3.4, MARBLE, FLOOD, .6), box(0, y + 2.4, 0, 3.9, .5, 3.9, MARBLE, FLOOD, .9)]


def dikilitas():
    """Obelisk of Theodosius on its carved base and four bronze cubes."""
    G = '#D08A72'
    o = [box(0, 0, 0, 8, .8, 8, STONE, FLOOD, .4), box(0, .8, 0, 5.6, 1.6, 5.6, MARBLE, FLOOD, .5), box(0, 2.4, 0, 4.2, 3.4, 4.2, MARBLE, FLOOD, .6)]
    o += [box(sx * 1.1, 5.8, sz * 1.1, .6, .6, .6, '#8A7A4A', GOLD, 1.0) for sx in (-1, 1) for sz in (-1, 1)]
    o += [box(0, 6.4, 0, 3.0, 19.0, 3.0, G, '#FF9A7A', .5, top=.68), box(0, 25.4, 0, 2.04, 2.0, 2.04, G, GOLD, 1.2, top=.04)]
    for k, (dx, dz) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        for i in range(8):
            y = 7.8 + i * 2.1
            r = 1.5 - .48 * (y - 6.4) / 19 + .02
            w = (.9, .5, 1.1, .7)[(i + k) % 4]
            o.append(box(dx * r, y, dz * r, .12 if dx else w, (1.4, .8, 1.2)[(i + 2 * k) % 3], .12 if dz else w, TURK, TURK, 1.5))
    return o


def orme_dikilitas():
    o = [box(0, 0, 0, 7, 1.0, 7, STONE, FLOOD, .4), box(0, 1.0, 0, 4.4, 2.6, 4.4, MARBLE, FLOOD, .45)]
    for i in range(10):
        w = 3.7 - i * .19
        o.append(box(0, 3.6 + i * 2.8, 0, w, 2.75, w, ('#A8937A', '#97826A')[i % 2], FLOOD, .34, top=.95))
    return o + [box(0, 31.6, 0, 1.9, 1.4, 1.9, '#A8937A', GOLD, 1.0, top=.05)]


def yilanli_sutun():
    """Serpent column: three bronze snakes twisted into one."""
    o = [cyl(0, 0, 0, 2.6, .5, STONE, FLOOD, .4, seg=14)]
    for k in range(3):
        pts = [(.42 * math.cos(2 * math.pi * (k / 3 + i / 5)), .5 + i * .5, .42 * math.sin(2 * math.pi * (k / 3 + i / 5))) for i in range(12)]
        o += poly(pts, .5, '#5F8F7C', MINT, .7)
    return o


def alman_cesmesi():
    """The octagonal fountain pavilion with its green dome."""
    o = [cyl(0, 0, 0, 7.6, .6, STONE, FLOOD, .3, seg=8), cyl(0, .6, 0, 6.6, .6, MARBLE, FLOOD, .45, seg=8), cyl(0, 1.2, 0, 3.2, 1.6, MARBLE, TURK, .9, seg=8), ring(cyl(0, 1.2, 0, .38, 5.0, '#4A6A5E', MINT, .5, seg=7), 8, 4.9, a0=22.5, a1=382.5),
         ring(arch(0, 6.0, 0, 3.9, 2.4, .7, 2.9, 1.9, MARBLE, FLOOD, .6, seg=6), 8, 4.75), cyl(0, 8.4, 0, 5.7, .6, MARBLE, GOLD, 1.0, seg=8), cyl(0, 9.0, 0, 4.7, 1.0, MARBLE, FLOOD, .6, seg=16),
         ball(0, 10.0, 0, [4.7, 4.0, 4.7], '#4F8F86', TURK, .35, seg=16, rings=5, half=True), ring(beam((0, 10.0, .05), (0, 13.9, -4.3), .16, GOLD, GOLD, 1.4), 8, 4.72), cyl(0, 13.9, 0, .7, 1.2, GOLD, GOLD, 1.5, seg=8), *alem(0, 15.0, 0, 2.0)]
    return o


def havuz():
    """Park fountain: rings of jets lit from below."""
    o = [cyl(0, 0, 0, 17.5, .7, STONE, FLOOD, .4, seg=28), cyl(0, .7, 0, 16.4, .12, '#1E6E8C', TURK, .9, seg=28)]
    for n, r, h, c in ((16, 14.0, 5.5, TURK), (11, 9.0, 8.5, COBALT), (7, 4.0, 12.0, MAGENTA)):
        o += [ring(beam((0, .7, 0), (0, h, -1.1), .22, '#DFF9FF', c, 1.5), n, r), ring(beam((0, h, -1.1), (0, h * .55, -3.0), .26, '#DFF9FF', c, 1.0), n, r), ring(ball(0, 1.0, 0, .35, c, c, 2.6, seg=5, rings=3), n, r)]
    return o + [cyl(0, .7, 0, .45, 16, '#E8FBFF', '#BFF2FF', 1.3, top=.1, seg=6)]


def hamam():
    """Hürrem Sultan baths: twin domed halls end to end."""
    o = [box(0, 0, 0, 19, 8.5, 74, '#C99A74', WARM, .28), box(0, 8.5, 0, 19.8, .6, 74.8, MARBLE, FLOOD, .7)]
    for z in (-28, 28):
        o += [box(0, 9, z, 16.5, 4.0, 16.5, '#C99A74', WARM, .34), *kasnak(0, 13, z, 7.6, 1.8, 12, '#C99A74', 14), *kubbe(0, 15, z, 7.4, sq=.8, seg=14, rings=4)]
    for z in (-13, -4.5, 4.5, 13):
        o += [*kubbe(-4.6, 9.1, z, 3.7, sq=.75, seg=10, rings=3), *kubbe(4.6, 9.1, z, 3.7, sq=.75, seg=10, rings=3)]
    return o + [row(box(s * 9.6, 2.5, -33, .4, 3.0, 1.5, DARK, AMBER, 1.4), 12, [0, 0, 6]) for s in (-1, 1)]


def yangin_kulesi():
    """Beyazıt fire tower; its lamp tells tomorrow's weather (blue: clear)."""
    o = [cyl(0, 0, 0, 7, 8, MARBLE, FLOOD, .35, seg=12), cyl(0, 8, 0, 5.2, 48, MARBLE, FLOOD, .45, top=3.4, seg=14)]
    for i, (y, r) in enumerate(((56, 5.0), (62.5, 4.4), (69, 3.8), (75, 3.1))):
        o += [cyl(0, y, 0, r + .9, .7, MARBLE, FLOOD, .8, seg=12), cyl(0, y + .7, 0, r, 5.4, DARK, '#6FB4FF' if i > 1 else AMBER, 1.7, seg=12), ring(box(0, y + .7, 0, .7, 5.4, .6, MARBLE, FLOOD, .6), 10, r)]
    return o + [cyl(0, 81, 0, 3.6, 4.0, LEAD, COOL, .4, top=.1, seg=12), ball(0, 86.0, 0, 1.6, '#3F8BFF', '#3F8BFF', 3.0, seg=10, rings=6)]


# ------------------------------------------------------------- Eminönü square
def tezgahlar(n=5, step=11.0):
    """Red carts with striped awnings: simit, roast chestnuts, corn. n on each
    side of the track, well clear of the lanes."""
    o = []
    z0 = -(n - 1) * step / 2
    for s in (-1, 1):
        x = s * 14.5
        o += [row(p, n, [s * 1.2, 0, step]) for p in
              (box(x, 0, z0, 2.0, 1.3, 3.0, '#B8202C', TULIP, .55), box(x, 1.3, z0, 1.7, .9, 2.6, DARK, AMBER, 1.5), box(x, 2.5, z0, 2.8, .22, 3.8, TULIP, TULIP, .8),
               box(x, 2.52, z0, 2.86, .22, .75, CREAM, CREAM, .9), ball(x, 3.1, z0, .4, GOLD, LIT, 1.8, seg=4, rings=2))]
    return o


# --------------------------------------------------------- hung over the street
def nazar(y, r):
    """Evil-eye bead facing the runner."""
    o = []
    for k, c, g in ((1.0, '#1238D8', 1.1), (.68, '#F4F9FF', 1.7), (.46, '#4FC3FF', 1.6), (.22, '#0A1024', .1)):
        o.append(ball(0, y, 0, [r * k, r * k, .10 + (1 - k) * .2], c, c, g, seg=4, rings=8 if k > .4 else 6))
    return o


def shift(parts, dx=0.0, dy=0.0, dz=0.0):
    f = lambda v: [r3(v[0] + dx), r3(v[1] + dy), r3(v[2] + dz)]
    return [dict(p, pos=f(p['pos'])) if 'pos' in p else dict(p, **{'from': f(p['from']), 'to': f(p['to'])}) for p in parts]


def sag(y, d, n=10, w=11.6):
    return [(-w + 2 * w * i / n, y + d * ((2 * i / n - 1) ** 2), 0) for i in range(n + 1)]


def tekrar(parts, n, step):
    """n copies along z, centred."""
    return [row(p, n, [0, 0, step]) for p in shift(parts, dz=-(n - 1) * step / 2)]


def nazar_dizisi(n, step):
    pts = sag(11.6, 3.4)
    o = poly(pts, .1, COBALT, '#7FB4FF', 1.4)
    for i in range(1, 10):
        x, y, _ = pts[i]
        if i in (2, 5, 8):
            r = 1.25 if i == 5 else .9
            o += shift(nazar(y - r - .25, r), dx=x)
        else:
            o.append(ball(x, y - .45, 0, .26, GOLD, GOLD, 2.4, seg=5, rings=3))
    return tekrar(o, n, step)


def semsiyeler(rows, step, k=0):
    """Canopy of coloured umbrellas."""
    cs = (TULIP, GOLD, TURK, MAGENTA, COBALT, SAFFRON, MINT, VIOLET)
    o = []
    for i in range(rows):
        z = (i - (rows - 1) / 2) * step
        for j in range(5):
            x = -8.8 + j * 4.4 + (i % 2) * 2.0 - 1.0
            y = 10.4 + ((i * 3 + j * 5 + k) % 4) * .35 + .07 * abs(x)
            c = cs[(i * 3 + j + k) % 8]
            o.append(cyl(x, y, z, 1.75, .85, c, c, .95, top=.08, seg=8))
        o.append(beam((-11.5, 12.3, z), (11.5, 12.3, z), .06, IRON, COOL, .4))
    return o


def kilimler(n, step, k=0):
    """Kilims and mosaic lanterns strung across the market street."""
    sets = ((TULIP, GOLD, COBALT), (COBALT, CREAM, TULIP), (TURK, SAFFRON, MAGENTA), (MAGENTA, GOLD, TURK))
    o = poly([(-11.6, 13.6, 0), (0, 13.0, 0), (11.6, 13.6, 0)], .1, GOLD, GOLD, .8)
    for j, x in enumerate((-7.2, 0, 7.2)):
        a, b, c = sets[(j + k) % 4]
        w, h = 3.4, 3.7
        o += [box(x, 9.2, 0, w, h, .1, a, a, .62), box(x, 9.5, 0, w - .5, .3, .16, b, b, .9), box(x, 9.2 + h - .6, 0, w - .5, .3, .16, b, b, .9), box(x, 9.2 + h / 2 - .55, 0, 1.1, 1.1, .2, c, c, 1.0, yaw=0),
              box(x - 1.05, 9.2 + h / 2 - .25, 0, .5, .5, .2, b, b, 1.0), box(x + 1.05, 9.2 + h / 2 - .25, 0, .5, .5, .2, b, b, 1.0)]
    for j, x in enumerate((-3.6, 3.6)):
        o += lamba(x, 11.2, 0, .7, (TURK, TULIP, GOLD, MAGENTA)[(j * 2 + k) % 4], 1.2)
    return tekrar(o, n, step)


def fenerler(n, step, k=0):
    """Rows of mosaic lanterns between the houses."""
    pts = sag(11.1, 2.8, 8)
    o = poly(pts, .08, GOLD, GOLD, .9)
    for i in range(1, 8):
        c = (TURK, TULIP, GOLD, COBALT, SAFFRON, MAGENTA)[(i + k) % 6]
        o += lamba(pts[i][0], pts[i][1] - 1.35, 0, .55 if i % 2 else .72, c, .5)
    return tekrar(o, n, step)


# ----------------------------------------------------------------- vehicles
def wheels(w, zs, r, t=.24):
    o = []
    for z in zs:
        for s in (-1, 1):
            o += [ball(s * (w / 2 - t * .45), r, z, [t * .55, r, r], '#15161C', seg=10, rings=6), ball(s * (w / 2 - t * .1), r, z, [t * .3, r * .5, r * .5], '#C9CED8', COOL, .35, seg=8, rings=4)]
    return o


def lamps(w, y, zf, zr, r=.15):
    x = w / 2 - .28
    return [ball(s * x, y, zf, [r, r, .08], '#FFF7DC', '#FFF1C2', 2.6, seg=8, rings=4) for s in (-1, 1)] + [box(s * x, y - .09, zr, .26, .2, .08, TULIP, TULIP, 2.4) for s in (-1, 1)]


GLASS = dict(color='#1B2636', e='#6FB7D8', g=.35)


def taksi():
    Y = '#FFC21A'
    o = [box(0, .34, 0, 1.82, .58, 4.4, Y, '#FFB000', .35), box(0, .92, -.2, 1.62, .56, 2.4, **GLASS, top=.8), box(0, 1.46, -.2, 1.3, .06, 1.9, Y, '#FFB000', .5), box(0, 1.52, -.1, .9, .27, .32, '#FFF1B0', LIT, 2.4),
         box(0, 1.56, .07, .62, .15, .04, '#20232B'), box(0, .3, 2.18, 1.6, .2, .1, '#20232B'), box(0, .3, -2.18, 1.6, .2, .1, '#20232B')]
    for s in (-1, 1):  # chequered band
        o += [row(box(s * .92, .68, -1.8, .03, .1, .2, '#15161C'), 10, [0, 0, .4]), row(box(s * .92, .58, -1.6, .03, .1, .2, '#15161C'), 10, [0, 0, .4])]
    return o + wheels(1.82, (1.35, -1.35), .34) + lamps(1.82, .72, 2.22, -2.22, .16)


def klasik():
    """1950s two-tone cruiser from the old shared-taxi lines."""
    A, C = '#1F9C94', '#F2E6CC'
    o = [box(0, .32, 0, 1.94, .42, 5.1, A, TURK, .3), box(0, .74, .1, 1.9, .24, 4.9, C, FLOOD, .4), box(0, .98, -.35, 1.64, .55, 2.3, **GLASS, top=.78), box(0, 1.51, -.35, 1.36, .08, 1.8, C, FLOOD, .55),
         box(0, .76, 2.1, 1.5, .26, .9, A, TURK, .35, top=.85), box(0, .3, 2.6, 1.9, .16, .14, '#E8EDF5', COOL, .9), box(0, .3, -2.6, 1.9, .16, .14, '#E8EDF5', COOL, .9), row(box(-.6, .5, 2.57, .1, .22, .06, '#E8EDF5', COOL, 1.0), 7, [.2, 0, 0])]
    for s in (-1, 1):
        o += [box(s * .86, .96, -2.0, .16, .34, 1.1, A, TURK, .5, top=.5), box(s * .98, .7, 0, .04, .07, 4.6, '#E8EDF5', COOL, 1.1), ball(s * .86, 1.05, -2.56, [.12, .16, .1], TULIP, TULIP, 2.6, seg=7, rings=4)]
    return o + wheels(1.94, (1.55, -1.5), .34) + lamps(1.94, .78, 2.62, -2.62, .17)


def dolmus():
    """Shared minibus, sky blue and white."""
    A, C = '#3FA7E0', '#F2F5FA'
    o = [box(0, .36, 0, 2.1, .85, 6.2, A, '#4FC3FF', .28), box(0, 1.21, 0, 2.06, .85, 6.1, '#1B2636', LIT, .8), box(0, 2.06, 0, 2.1, .42, 6.2, C, COOL, .3), box(0, 1.16, 0, 2.14, .09, 6.2, C, WHITE, 1.0),
         box(0, 1.25, 3.05, 1.9, .8, .08, '#22344C', '#6FB7D8', .6), box(0, 2.1, 3.12, 1.5, .28, .05, AMBER, AMBER, 2.4), box(0, 2.48, -.4, 1.5, .16, 3.4, C, COOL, .35), box(0, .3, 3.12, 1.9, .2, .1, '#20232B')]
    for s in (-1, 1):
        o.append(row(box(s * 1.04, 1.21, -2.4, .05, .85, .16, A, '#4FC3FF', .3), 5, [0, 0, 1.2]))
    return o + wheels(2.1, (2.05, -2.0), .38, .26) + lamps(2.1, .74, 3.14, -3.14, .16)


def simitci():
    """Red simit cart with its vendor pushing behind."""
    o = [box(0, .5, .1, 1.3, .55, 1.9, '#C8262C', TULIP, .5), box(0, 1.05, .1, 1.2, .75, 1.8, '#2A2018', LIT, .9), box(0, 1.8, .1, 1.36, .08, 2.0, GOLD, GOLD, 1.0), box(0, .98, .1, 1.36, .08, 2.0, GOLD, GOLD, 1.4)]
    for x in (-.45, -.15, .15, .45):
        for s in (-1, 1):
            o.append(torus(x, 1.36, .1 + s * .93, .2, .075, 'z', '#C9762B', SAFFRON, 1.1, seg=9))
    for i, x in enumerate((-.56, -.28, 0, .28, .56)):  # striped awning
        o.append(box(x, 2.32, .1, .28, .1, 2.3, (TULIP, CREAM)[i % 2], (TULIP, CREAM)[i % 2], 1.0))
    o += [cyl(s * .6, 1.86, z, .04, .5, GOLD, GOLD, .8, seg=4) for s in (-1, 1) for z in (-.75, .95)]
    o += [torus(0, 2.9, .1, .36, .13, 'z', '#E08A3A', SAFFRON, 2.0, seg=12, sides=5)]
    o += [box(0, .82, -1.35, .44, .66, .28, '#F2F5FA', COOL, .5, top=1.1), box(0, 0, -1.35, .4, .84, .26, '#22283A', COOL, .15), ball(0, 1.66, -1.35, .18, '#D9A47C', FLOOD, .7, seg=8, rings=5), box(0, 1.76, -1.35, .38, .12, .4, TULIP, TULIP, .9),
          beam((-.22, 1.36, -1.3), (-.4, 1.12, -.85), .1, '#F2F5FA', COOL, .5), beam((.22, 1.36, -1.3), (.4, 1.12, -.85), .1, '#F2F5FA', COOL, .5), box(0, .62, -.88, .5, .1, .06, TULIP, TULIP, 2.2)]
    return o + wheels(1.36, (.7, -.5), .34, .12) + [ball(0, 1.95, 1.1, [.13, .13, .08], CREAM, LIT, 2.8, seg=7, rings=4)]


def otobus():
    R = '#C62F3A'
    o = [box(0, .38, 0, 2.5, 1.0, 9.6, R, TULIP, .22), box(0, 1.38, 0, 2.46, 1.22, 9.5, '#1B2636', LIT, .8), box(0, 2.6, 0, 2.5, .42, 9.6, CREAM, FLOOD, .4), box(0, 1.34, 0, 2.54, .09, 9.6, CREAM, CREAM, 1.2),
         box(0, 2.62, 4.82, 1.9, .34, .06, AMBER, AMBER, 2.4), box(0, 2.62, -4.82, .8, .34, .06, AMBER, AMBER, 2.2), box(0, 1.42, 4.8, 2.2, 1.08, .06, '#22344C', '#6FB7D8', .6)]
    for s in (-1, 1):
        o.append(row(box(s * 1.24, 1.38, -3.9, .06, 1.22, .16, R), 7, [0, 0, 1.3]))
    return o + wheels(2.5, (3.1, -2.9), .46, .3) + lamps(2.5, .72, 4.84, -4.84, .17)


def tramvay():
    """Nostalgic red-and-cream street tram, flat roof at 3.2 m."""
    R, C = '#B3161F', '#F4E6C6'
    nose = lambda w, d, c=.8: [[-w, -d + c], [-w * .68, -d], [w * .68, -d], [w, -d + c], [w, d - c], [w * .68, d], [-w * .68, d], [-w, d - c]]
    pr = lambda w, d, y0, y1, c, e, g: _p('prism', c, e, g, points=nose(w, d), y0=y0, y1=y1)
    o = [pr(1.34, 6.5, .42, 1.4, R, TULIP, .24), pr(1.3, 6.44, 1.4, 2.46, '#3A2414', '#FFB24A', .75), pr(1.34, 6.5, 2.46, 2.98, C, LIT, .42), box(0, 2.98, 0, 2.5, .22, 12.6, '#4E5563', COOL, .12),
         pr(1.36, 6.54, 1.34, 1.46, GOLD, GOLD, 1.3), pr(1.36, 6.54, 2.92, 3.0, GOLD, GOLD, 1.7), pr(1.36, 6.54, .62, .72, C, CREAM, .9), box(0, .14, 2.2, 1.9, .34, 2.4, '#20232B'), box(0, .14, -2.2, 1.9, .34, 2.4, '#20232B')]
    for s in (-1, 1):
        o += [row(box(s * 1.3, 1.4, -5.2, .1, 1.06, .2, C, LIT, .4), 9, [0, 0, 1.3]), row(box(s * 1.31, 1.4, -5.9, .08, 1.6, .16, R, TULIP, .3), 2, [0, 0, 11.8]), box(s * 1.3, 2.12, 0, .07, .07, 11.6, C, LIT, .4),
              row(ball(s * 1.28, 1.62, -4.6, [.03, .26, .2], '#3A2415', seg=7, rings=4), 8, [0, 0, 1.3])]
        for z in (1.5, 2.9, -1.5, -2.9):
            o.append(ball(s * .84, .36, z, [.09, .36, .36], '#8A93A3', COOL, .3, seg=10, rings=6))
        z = s * 6.53
        o += [box(0, 2.52, z, 1.5, .36, .1, DARK, AMBER, 2.4), ball(0, 1.02, z, [.27, .27, .12], '#FFF7DC', '#FFF1C2' if s > 0 else TULIP, 2.9, seg=10, rings=5), torus(0, 1.02, z, .3, .05, 'z', GOLD, GOLD, 1.4, seg=12),
              box(0, .34, z, 1.7, .22, .16, C, CREAM, .7), box(-.5, 1.42, z - s * .02, .09, 1.04, .1, C, LIT, .4), box(.5, 1.42, z - s * .02, .09, 1.04, .1, C, LIT, .4)]
    return o


# -------------------------------------------------------- roller and swinger
def simit(tilt=42.0):
    """Giant sesame ring, a braid of dough. It turns around x and stands
    askew, so it wobbles along and the hole shows from the front."""
    R, t, n = .91, .25, 26
    c, q = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))

    def at(a, f, d):
        rr, x = R + d * math.cos(f), d * math.sin(f)
        y, z = rr * math.cos(a), rr * math.sin(a)
        return x * c + z * q, y, -x * q + z * c

    o = []
    for i in range(n):  # two strands, turning round each other
        a = 2 * math.pi * i / n
        o.append(ball(*at(a, 4 * a + (i % 2) * math.pi, .055), t, ('#D9822B', '#B4581C')[i % 2], ('#FF8A24', '#E8641A')[i % 2], (.62, .42)[i % 2], seg=9, rings=6))
    for i in range(30):  # sesame
        a = 2 * math.pi * (i + .5) / 30
        o.append(ball(*at(a, i * 2.4, t + .012), .055, '#FFF1C8', '#FFE9A8', 1.8, seg=4, rings=2))
    return o


def fener():
    """Mosaic-glass lantern as big as a door."""
    o = [ball(0, -.05, 0, .92, '#E8A23A', '#FFA020', .8, seg=12, rings=8)]
    cs = ((TURK, TULIP), (COBALT, GOLD), (TULIP, TURK), (GOLD, COBALT), (MAGENTA, TURK))
    lat = (-62, -36, -12, 12, 36, 62)
    for k in range(5):
        a, b = math.radians(lat[k] + 3), math.radians(lat[k + 1] - 3)
        p = lambda t: (0, -.05 + 1.0 * math.sin(t), 1.0 * math.cos(t) - 1.0)
        w = (.24, .34, .38, .34, .24)[k]
        for q in (0, 1):
            o.append(ring(beam(p(a), p(b), w, cs[k][q], cs[k][q], .85), 7, 1.0, a0=q * 25.7 + k * 12, a1=360 + q * 25.7 + k * 12))
    o += [cyl(0, .86, 0, .52, .22, GOLD, GOLD, 1.0, top=.4, seg=10), cyl(0, 1.08, 0, .4, .24, GOLD, GOLD, 1.3, top=.05, seg=10), torus(0, -.05, 0, 1.06, .05, 'y', GOLD, GOLD, 1.5, seg=18),
          cyl(0, -1.12, 0, .1, .2, GOLD, GOLD, 1.3, top=.42, seg=10), cyl(0, -1.34, 0, .16, .24, TULIP, TULIP, 1.8, top=.05, seg=8)]
    return o

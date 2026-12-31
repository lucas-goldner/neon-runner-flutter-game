"""Seoul: shorthands, Korean roofs, letters (Latin and hangul strokes), trees.

Everything is written in a local frame Fr: u = to the runner's right, v = up,
w = along the run. `Fr()` alone is the frame of an `along` landmark.
"""
import math

MINT, PINK, VIOLET, CYAN = '#3DFFC8', '#FF4FA3', '#9B5CFF', '#4FD8FF'
GOLD, WARM, WHITE, SILVER = '#FFC94D', '#FFD9A0', '#F6F2FF', '#C9D3E6'
PALETTE = [MINT, PINK, VIOLET, CYAN, GOLD, '#FF8FC8']
# dancheong, the paint of palace eaves
D_GREEN, D_RED, D_BLUE, D_OCHRE = '#1FA784', '#C8402F', '#2B62C4', '#F0A93A'
TILE, TILE_E = '#2B3450', '#43569A'
GRANITE, LIME, WOOD, DARK = '#B9B2AC', '#E9ECF5', '#4A2E26', '#10141F'
FLOOD = '#FFC48A'
BLOSSOM = '#FF9CCB'
LEAF = '#2E8B57'          # green spheres take the city's tree colour: blossom pink


def rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return '#%02X%02X%02X' % tuple(round(x + (y - x) * t) for x, y in zip(rgb(a), rgb(b)))


def ramp(cols, t):
    t = max(0.0, min(0.9999, t)) * (len(cols) - 1)
    return mix(cols[int(t)], cols[int(t) + 1], t - int(t))


class Fr:
    def __init__(self, o=(0, 0, 0), f=(0, 1)):
        n = math.hypot(*f)
        self.o, self.f = o, (f[0] / n, f[1] / n)
        self.r = (-self.f[1], self.f[0])
        self.yaw = math.degrees(math.atan2(self.f[0], self.f[1]))

    def p(self, u, v, w=0.0):
        return [round(self.o[0] + self.r[0] * u + self.f[0] * w, 2), round(self.o[1] + v, 2), round(self.o[2] + self.r[1] * u + self.f[1] * w, 2)]

    def at(self, u, v=0.0, w=0.0, turn=0.0):
        """Moved origin; `turn` degrees clockwise seen from above."""
        a = math.radians(turn)
        f = (self.f[0] * math.cos(a) + self.r[0] * math.sin(a), self.f[1] * math.cos(a) + self.r[1] * math.sin(a))
        return Fr(self.p(u, v, w), f)


def _p(shape, color, e=None, g=None, **k):
    d = dict(shape=shape, color=color, **k)
    if e:
        d.update(emissive=e, glow=1.0 if g is None else round(g, 2))
    return d


def box(fr, u, v, w, su, sv, sw, color, e=None, g=None, yaw=0, **k):
    """Box standing on v."""
    a = round((fr.yaw + yaw) % 360, 1)
    if a:
        k['yaw'] = a
    return _p('box', color, e, g, pos=fr.p(u, v + sv / 2, w), size=[round(su, 2), round(sv, 2), round(sw, 2)], **k)


def _x(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _n(a):
    k = math.sqrt(sum(q * q for q in a)) or 1.0
    return tuple(q / k for q in a)


def bar(fr, pts, t, color, e=None, g=None, close=False, caps=False, **k):
    """Three-sided bar along a line of points: half the faces of square beams,
    with mitred joints."""
    pts = [tuple(map(float, q)) for q in pts]
    n = len(pts)
    rings, r, ref = [], t * .62, None
    for i, p in enumerate(pts):
        a = pts[(i - 1) % n] if close or i else p
        b = pts[(i + 1) % n] if close or i < n - 1 else p
        d = _n([y - x for x, y in zip(a, b)])
        if ref is None:
            ref = (0, 1, 0) if abs(d[1]) < .8 else (0, 0, 1)
        s = _n(_x(d, ref))
        ref = _n(_x(s, d))
        rings.append([[p[j] + r * (ref[j] * math.cos(q) + s[j] * math.sin(q)) for j in range(3)] for q in (0, 2.094, 4.189)])
    if close:
        rings.append(rings[0])
    return loft(fr, rings, color, e, g, caps=caps, **k)


def pane(fr, u, v, w, su, sv, color, e=None, g=None, along=False, **k):
    """Flat upright panel (two faces): across the frame, or `along` it."""
    q = lambda x, y: (u, v + y, w + x) if along else (u + x, v + y, w)
    return loft(fr, [[q(-su / 2, 0), q(su / 2, 0)], [q(-su / 2, sv), q(su / 2, sv)]], color, e, g, caps=False, **k)


def beam(fr, a, b, t, color, e=None, g=None, **k):
    if a[0] == b[0] and a[2] == b[2] and t < .6:        # upright poles as three-sided prisms: 4 faces, not 6
        lo, hi = min(a[1], b[1]), max(a[1], b[1])
        return _p('cylinder', color, e, g, pos=fr.p(a[0], lo, a[2]), height=round(hi - lo, 2), r=round(t * .68, 3), seg=3, **k)
    if t < .45 and not k:
        return bar(fr, (a, b), t, color, e, g)
    return _p('beam', color, e, g, **{'from': fr.p(*a), 'to': fr.p(*b)}, thick=round(t, 2), **k)


def poly(fr, pts, t, color, e=None, g=None, close=False):
    return [bar(fr, pts, t, color, e, g, close, caps=t > .5 and not close)]


def cyl(fr, u, v, w, r, h, color, e=None, g=None, top=None, seg=10, **k):
    k.update(dict(rBottom=r, rTop=top) if top is not None else dict(r=r))
    return _p('cylinder', color, e, g, pos=fr.p(u, v, w), height=round(h, 2), seg=seg, **k)


def ball(fr, u, v, w, r, color, e=None, g=None, seg=8, rings=5, **k):
    k.update(dict(radii=[round(q, 2) for q in r]) if isinstance(r, (tuple, list)) else dict(r=round(r, 2)))
    return _p('sphere', color, e, g, pos=fr.p(u, v, w), seg=seg, rings=rings, **k)


def lathe(fr, u, v, w, prof, color, e=None, g=None, seg=12, **k):
    return _p('lathe', color, e, g, pos=fr.p(u, v, w), profile=[[round(a, 2), round(b, 2)] for a, b in prof], seg=seg, **k)


def loft(fr, rings, color, e=None, g=None, caps=True, **k):
    return _p('loft', color, e, g, rings=[[fr.p(*q) for q in r] for r in rings], caps=caps, **k)


def arch(fr, u, v, w, su, sv, sw, ow, oh, color, e=None, g=None, **k):
    a = round(fr.yaw % 360, 1)
    if a:
        k['yaw'] = a
    return _p('arch', color, e, g, pos=fr.p(u, v, w), size=[su, sv, sw], opening=[ow, oh], **k)


def rep(part, n, step, fr=None):
    """`step` in the frame's own axes (u, v, w)."""
    if fr:
        step = [step[0] * fr.r[0] + step[2] * fr.f[0], step[1], step[0] * fr.r[1] + step[2] * fr.f[1]]
    if n > 1:
        part['repeat'] = dict(n=int(n), step=[round(s, 3) for s in step])
    return part


# ------------------------------------------------------------------- roofs
def _ring(a, b, y, lift, nu, nw, flare=0.0):
    """Closed rectangle ring, 2a x 2b, whose corners rise by `lift`."""
    pts = []
    sides = [((-a, -b), (a, -b), nu), ((a, -b), (a, b), nw), ((a, b), (-a, b), nu), ((-a, b), (-a, -b), nw)]
    for p, q, n in sides:
        for i in range(n):
            t = i / n
            s = abs(2 * t - 1)
            k = s ** 2.6
            f = 1 + flare * (k - 1)
            pts.append(((p[0] + (q[0] - p[0]) * t) * f, y + lift * k, (p[1] + (q[1] - p[1]) * t) * f))
    return pts


def giwa(fr, u, v, w, a, b, h, lift=1.0, ridge=None, gabled=False, nu=6, nw=4, rows=4, tile=TILE, glow=.42, line=LIME, line_g=.95, wall=None,
         soffit=(D_GREEN, .55), edge=(WARM, .9), t=.3, ribs=0, front=True):
    """Tiled Korean roof with curved eaves; eaves 2a (u) x 2b (w), ridge along u.

    wall = (half u, half w, drop): the painted underside down to the wall top.
    """
    F = fr.at(u, v, w)
    ridge = a - b * .8 if ridge is None else ridge
    ridge = max(ridge, .3)
    o, rings = [], []
    prof = lambda q: h * (.42 * q + .58 * q * q)
    for j in range(rows + 1):
        q = j / rows
        if gabled:                       # hipped skirt below, gable above
            aa = a + (ridge - a) * min(1, q / .5)
            bb = b * (1 - q)
        else:
            aa, bb = a + (ridge - a) * q, b * (1 - q)
        rings.append(_ring(aa, max(bb, .12), prof(q), lift * (1 - q) ** 2, nu, nw, .035 * (1 - q)))
    o.append(loft(F, rings, tile, TILE_E, glow))
    if wall:
        o.append(loft(F, [_ring(wall[0], wall[1], -wall[2], 0, nu, nw), [(x * .985, y - .12, z * .985) for x, y, z in rings[0]]], soffit[0], soffit[0], soffit[1], caps=False))
    n = len(rings[0])
    if edge:                             # rows of lit eave tiles
        o += poly(F, rings[0], t * .55, edge[0], edge[0], edge[1], close=True)
    # white lime ridges
    top = rings[-1]
    k = .35 * lift
    pts = [(-ridge, h + k, 0), (-ridge * .4, h + .12, 0), (ridge * .4, h + .12, 0), (ridge, h + k, 0)] if ridge > 1 else [(-ridge, h, 0), (ridge, h, 0)]
    o += poly(F, pts, t * 1.5, line, line, line_g)
    for e in (-1, 1):
        if rows > 2:
            o.append(box(F, e * ridge, h + k - .1, 0, t * 1.3, t * 3.4, t * 2.0, line, line, line_g))
        for s in (-1, 1):
            c = [(e * rings[j][0][0] * -1, rings[j][0][1] + .1, s * rings[j][0][2] * -1) for j in range(0, rows + 1, 2 if rows > 3 else 1)]
            o += poly(F, c, t, line, line, line_g * .8)
    for i in range(ribs):                # tile furrows on the long slopes
        x = -1 + 2 * (i + .5) / ribs
        for s in ((-1, 1) if not front else (-1,)):
            c = []
            for j in (0, rows // 2, rows):
                q = j / rows
                aa = a + (ridge - a) * (min(1, q / .5) if gabled else q)
                c.append((x * aa, prof(q) + lift * (1 - q) ** 2 * abs(x) ** 2.6 + .07, s * b * (1 - q) * (1 if q < 1 else 0)))
            o += poly(F, c, .13, '#5A6AA0', '#7F93D8', .5)
    return o


def brackets(fr, a, b, v, n, size=.5, cols=(D_BLUE, D_RED, D_GREEN, D_OCHRE), sides=(-1, 1)):
    """Rows of painted bracket blocks under the eaves, front and back."""
    o = []
    st = 2 * a / n
    for s in sides:
        for k, c in enumerate(cols):
            m = len(range(k, n, len(cols)))
            if m:
                o.append(rep(pane(fr, -a + st * (k + .5), v, s * (b + size * .55), st * .7, size, c, c, .9), m, (st * len(cols), 0, 0), fr))
    return o


# ------------------------------------------------------------------ letters
GL = {
    'A': '0 1 0 .35 .5 0 1 .35 1 1|0 .6 1 .6', 'B': '0 0 0 1 .8 1 1 .75 .75 .5 0 .5|.75 .5 .95 .25 .75 0 0 0', 'C': '1 1 0 1 0 0 1 0',
    'D': '0 0 0 1 .65 1 1 .7 1 .3 .65 0 0 0', 'E': '1 0 0 0 0 1 1 1|0 .5 .8 .5', 'F': '1 0 0 0 0 1|0 .5 .8 .5', 'G': '1 0 0 0 0 1 1 1 1 .55 .55 .55',
    'H': '0 0 0 1|1 0 1 1|0 .5 1 .5', 'I': '.5 0 .5 1', 'J': '1 0 1 1 .3 1 0 .75', 'K': '0 0 0 1|1 0 0 .5 1 1', 'L': '0 0 0 1 1 1', 'M': '0 1 0 0 .5 .5 1 0 1 1',
    'N': '0 1 0 0 1 1 1 0', 'O': '0 0 1 0 1 1 0 1 0 0', 'P': '0 1 0 0 1 0 1 .5 0 .5', 'Q': '1 1 0 1 0 0 1 0 1 1|.6 .7 1.1 1.15', 'R': '0 1 0 0 1 0 1 .5 0 .5|.4 .5 1 1',
    'S': '1 0 0 0 0 .5 1 .5 1 1 0 1', 'T': '0 0 1 0|.5 0 .5 1', 'U': '0 0 0 1 1 1 1 0', 'V': '0 0 .5 1 1 0', 'W': '0 0 .2 1 .5 .45 .8 1 1 0', 'X': '0 0 1 1|1 0 0 1',
    'Y': '0 0 .5 .5 1 0|.5 .5 .5 1', 'Z': '0 0 1 0 0 1 1 1', '!': '.5 0 .5 .65|.5 .88 .5 1', ' ': '',
    # the gate's name board, stroke by stroke
    '光': '.5 0 .5 .45|.2 .1 .32 .35|.8 .1 .68 .35|.02 .5 .98 .5|.38 .5 .33 .8 .05 1|.62 .5 .62 .92 .95 .95 .97 .78',
    '化': '.3 0 .02 .5|.2 .3 .2 1|.95 .25 .5 .6|.55 0 .55 .92 .95 .95 .97 .78',
    '門': '.02 1 .02 0 .42 0 .42 .45 .02 .45|.02 .22 .42 .22|.98 1 .98 0 .58 0 .58 .45 .98 .45|.58 .22 .98 .22'}
# hangul letters in a unit cell (x right, y down)
_O = '.5 0 .93 .25 .93 .75 .5 1 .07 .75 .07 .25 .5 0'
JAMO = {'ㄱ': '0 0 1 0 1 1', 'ㄲ': '0 0 .42 0 .42 1|.58 0 1 0 1 1', 'ㄴ': '0 0 0 1 1 1', 'ㄷ': '1 0 0 0 0 1 1 1', 'ㄸ': '.42 0 0 0 0 1 .42 1|1 0 .58 0 .58 1 1 1',
        'ㄹ': '0 0 1 0 1 .5 0 .5 0 1 1 1', 'ㅁ': '0 0 1 0 1 1 0 1 0 0', 'ㅂ': '0 0 0 1 1 1 1 0|0 .5 1 .5', 'ㅅ': '.5 0 .5 .35 0 1|.5 .35 1 1', 'ㅇ': _O,
        'ㅈ': '0 0 1 0|.5 0 .5 .35 0 1|.5 .35 1 1', 'ㅊ': '.3 0 .7 0|0 .2 1 .2|.5 .2 .5 .45 0 1|.5 .45 1 1', 'ㅋ': '0 0 1 0 1 1|0 .5 1 .5', 'ㅌ': '1 0 0 0 0 1 1 1|0 .5 1 .5',
        'ㅍ': '0 0 1 0|.25 0 .25 1|.75 0 .75 1|0 1 1 1', 'ㅎ': '.35 0 .65 0|0 .2 1 .2|.5 .4 .9 .55 .9 .85 .5 1 .1 .85 .1 .55 .5 .4'}
VERT = {'ㅏ': '.3 0 .3 1|.3 .5 1 .5', 'ㅑ': '.3 0 .3 1|.3 .35 1 .35|.3 .65 1 .65', 'ㅓ': '.8 0 .8 1|0 .5 .8 .5', 'ㅕ': '.8 0 .8 1|0 .35 .8 .35|0 .65 .8 .65', 'ㅣ': '.6 0 .6 1',
        'ㅐ': '.2 0 .2 1|.9 0 .9 1|.2 .5 .9 .5'}
HORI = {'ㅗ': '0 1 1 1|.5 0 .5 1', 'ㅛ': '0 1 1 1|.3 0 .3 1|.7 0 .7 1', 'ㅜ': '0 0 1 0|.5 0 .5 1', 'ㅠ': '0 0 1 0|.3 0 .3 1|.7 0 .7 1', 'ㅡ': '0 .4 1 .4'}
CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
JUNG = 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
JONG = ' ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ'
MIXED = {'ㅘ': ('ㅗ', 'ㅏ'), 'ㅚ': ('ㅗ', 'ㅣ'), 'ㅝ': ('ㅜ', 'ㅓ'), 'ㅟ': ('ㅜ', 'ㅣ'), 'ㅢ': ('ㅡ', 'ㅣ')}


def _strokes(ch):
    """Strokes of one character in a unit cell, y down."""
    parse = lambda s: [[(float(a), float(b)) for a, b in zip(q.split()[::2], q.split()[1::2])] for q in s.split('|') if q]
    if not '가' <= ch <= '힣':
        return parse(GL[ch])
    n = ord(ch) - 0xAC00
    c, v, j = CHO[n // 588], JUNG[n % 588 // 28], JONG[n % 28].strip()
    end = .6 if j else 1.0
    put = lambda s, x0, y0, x1, y1: [[(x0 + (x1 - x0) * a, y0 + (y1 - y0) * b) for a, b in st] for st in parse(s)]
    if v in VERT:
        o = put(JAMO[c], 0, .04, .56, end * .92) + put(VERT[v], .66, 0, 1, end)
    elif v in HORI:
        o = put(JAMO[c], .16, 0, .84, end * .58) + put(HORI[v], 0, end * .68, 1, end)
    else:
        h, s = MIXED[v]
        o = put(JAMO[c], .06, 0, .6, end * .56) + put(HORI[h], 0, end * .66, .7, end * .96) + put(VERT[s], .76, 0, 1, end)
    return o + (put(JAMO[j], .14, .7, .86, 1) if j else [])


def text(fr, word, u, v, w, h, col, g=2.4, gap=None, t=None, vertical=False, back=False):
    """Neon lettering centred on u, bottom at v, read by the runner coming
    along +w (back=True: read from the other side). vertical: one below the
    other, top at v + h * len."""
    o, sg = [], (-1 if back else 1)
    korean = any(c > '\u3000' for c in word)
    cw = h * (.92 if korean else .58)
    gap = gap or (h * 1.14 if korean else h * .92)
    for i, ch in enumerate(word):
        if vertical:
            u0, v0 = -cw / 2, v + (len(word) - 1 - i) * h * 1.18
        else:
            u0, v0 = (i - (len(word) - 1) / 2) * gap - cw / 2, v
        for st in _strokes(ch):
            pts = [(u + sg * (u0 + a * cw), v0 + (1 - b) * h, w) for a, b in st]
            o += poly(fr, pts, t or h * .12, col, col, g)
    return o


# ------------------------------------------------------------------ dressing
def crown(fr, u, v, w, r, seg=7, rings=5):
    """Clump of blossom, drawn with the game's leaf shader in the city's pink."""
    return ball(fr, u, v, w, r, LEAF, seg=seg, rings=rings, smooth=True)


def cherry(fr, u, w, h=8.0, r=3.0, lean=0.0, v=0.0, cr=3):
    """Blossom tree with a leaning trunk."""
    o = [beam(fr, (u, v, w), (u + lean * .4, v + h * .5, w), .42, '#3A2430', PINK, .1), beam(fr, (u + lean * .4, v + h * .5, w), (u + lean, v + h * .82, w), .3, '#3A2430', PINK, .1)]
    o.append(crown(fr, u + lean, v + h, w, (r, r * .72, r), 7, 4))
    if cr > 1:
        o.append(crown(fr, u + lean * .3 - r * .55, v + h * .8, w + r * .5, (r * .72, r * .55, r * .72), 6, 3))
    if cr > 2:
        o.append(crown(fr, u + lean * 1.4 + r * .5, v + h * .86, w - r * .55, (r * .7, r * .55, r * .7), 6, 4))
    return o


def paper(fr, u, v, w, r, c, g=1.5, seg=5):
    """Small paper lantern; v = its middle."""
    return lathe(fr, u, v, w, [(r * .55, -r * 1.05), (r, 0), (r * .55, r * 1.05)], c, c, g, seg=seg)


def spark(fr, u, v, w, r, c, g=1.9):
    """Tiny light: a three-sided cone, four faces."""
    return cyl(fr, u, v - r, w, r * .75, r * 2, c, c, g, top=r, seg=3)


def festoon(fr, a, b, sag, n, r, cols, g=1.5, wire=True, k=3, small=False):
    """String of paper lanterns between two points of the frame; `small`
    makes every other one a spark."""
    o = []
    P = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t)
    if wire:
        o += poly(fr, [P(i / k) for i in range(k + 1)], .07, '#3A4468', '#5C6AA8', .4)
    for i in range(n):
        x, y, z = P((i + .5) / n)
        c = cols[i % len(cols)]
        o.append(spark(fr, x, y - r, z, r * .5, c, g * 1.3) if small and i % 2 else paper(fr, x, y - r * 1.2, z, r, c, g))
    return o


def silk(fr, u, w, side, h=4.3):
    """Cheongsa-chorong, the red and blue silk lantern, on a wooden pole."""
    x = u - side * .75
    return [beam(fr, (u, 0, w), (u, h, w), .16, '#5A3428', FLOOD, .18), beam(fr, (u + side * .15, h - .15, w), (x - side * .2, h - .15, w), .14, '#5A3428', FLOOD, .2),
            cyl(fr, x, h - .72, w, .3, .42, D_RED, '#FF3B3B', 1.5, seg=5), cyl(fr, x, h - 1.28, w, .34, .56, '#2B62E8', '#2F6BFF', 1.6, seg=5),
            cyl(fr, x, h - 1.44, w, .22, .16, GOLD, GOLD, 1.8, seg=3), cyl(fr, x, h - .3, w, .38, .12, GOLD, GOLD, 1.4, top=.1, seg=5)]

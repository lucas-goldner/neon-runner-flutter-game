"""Bangkok: colours and short hands for the kit's primitives.

Local frame of every model: y up, z forward, x to the LEFT when looking along
+z. `xf` turns, moves and scales a finished model.
"""
import math

# ------------------------------------------------------------------ colours
GOLD, JADE, PINK, VIOLET, FLAME, CREAM = '#FFBE3D', '#1FE0A6', '#FF3D9A', '#9A5CFF', '#FF7A24', '#FFEBC4'
PALETTE = [GOLD, PINK, JADE, VIOLET, FLAME, CREAM]
WARM, RED, LEAF, TEAK, DARK, WOOD = '#FFC878', '#E8281E', '#2FA060', '#7C2A1C', '#171019', '#8A5230'
AMBER = '#FFA028'


def rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return '#%02X%02X%02X' % tuple(round(x + (y - x) * t) for x, y in zip(rgb(a), rgb(b)))


def ramp(cols, t):
    """Colour at t (0..1) of an evenly spaced gradient."""
    t = max(0.0, min(0.9999, t)) * (len(cols) - 1)
    return mix(cols[int(t)], cols[int(t) + 1], t - int(t))


# --------------------------------------------------------- part shorthands
R3 = lambda v: [round(float(q), 3) for q in v]


def _p(shape, color, e=None, g=None, **k):
    d = dict(shape=shape, color=color, **k)
    if e:
        d.update(emissive=e, glow=1.0 if g is None else round(g, 2))
    return d


def box(x, y, z, w, h, d, color, e=None, g=None, **k):
    """Box standing on y."""
    return _p('box', color, e, g, pos=R3((x, y + h / 2, z)), size=R3((w, h, d)), **k)


def cyl(x, y, z, r, h, color, e=None, g=None, top=None, seg=10, **k):
    k.update(dict(rBottom=round(r, 3), rTop=round(top, 3)) if top is not None else dict(r=round(r, 3)))
    return _p('cylinder', color, e, g, pos=R3((x, y, z)), height=round(h, 3), seg=seg, **k)


def ball(x, y, z, r, color, e=None, g=None, seg=8, rings=5, **k):
    k.update(dict(radii=R3(r)) if isinstance(r, (tuple, list)) else dict(r=round(r, 3)))
    return _p('sphere', color, e, g, pos=R3((x, y, z)), seg=seg, rings=rings, **k)


def dot(x, y, z, r, color, e=None, g=2.6, **k):
    """Smallest lamp: six faces."""
    return ball(x, y, z, round(r * 1.12, 3), color, e or color, g, seg=3, rings=2, **k)


def beam(a, b, t, color, e=None, g=None, **k):
    return _p('beam', color, e, g, **{'from': R3(a), 'to': R3(b)}, thick=round(t, 3), **k)


def gable(x, y, z, w, h, d, color, e=None, g=None, **k):
    return _p('gable', color, e, g, pos=R3((x, y, z)), size=R3((w, h, d)), **k)


def arch(x, y, z, w, h, d, ow, oh, color, e=None, g=None, **k):
    return _p('arch', color, e, g, pos=R3((x, y, z)), size=R3((w, h, d)), opening=[ow, oh], **k)


def torus(x, y, z, r, tube, color, e=None, g=None, axis='z', seg=20, sides=4, **k):
    return _p('torus', color, e, g, pos=R3((x, y, z)), r=round(r, 3), tube=round(tube, 3), axis=axis, seg=seg, sides=sides, **k)


def prism(pts, y0, y1, color, e=None, g=None, **k):
    return _p('prism', color, e, g, points=[R3(q) for q in pts], y0=round(y0, 3), y1=round(y1, 3), **k)


def lathe(x, y, z, prof, color, e=None, g=None, seg=10, **k):
    return _p('lathe', color, e, g, pos=R3((x, y, z)), profile=[R3(q) for q in prof], seg=seg, **k)


def loft(rings, color, e=None, g=None, caps=False, **k):
    return _p('loft', color, e, g, rings=[[R3(v) for v in r] for r in rings], caps=caps, **k)


def rep(part, n, dx=0.0, dy=0.0, dz=0.0):
    if n > 1:
        part['repeat'] = dict(n=int(n), step=R3((dx, dy, dz)))
    return part


def poly(pts, t, color, e=None, g=None, **k):
    return [beam(a, b, t, color, e, g, **k) for a, b in zip(pts, pts[1:])]


def xf(parts, x=0.0, y=0.0, z=0.0, yaw=0.0, k=1.0):
    """The parts turned by yaw (degrees), scaled by k, then moved."""
    a = math.radians(yaw)
    c, s = math.cos(a), math.sin(a)
    V = lambda v: R3((v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c))
    P = lambda v: R3((x + (v[0] * c + v[2] * s) * k, y + v[1] * k, z + (-v[0] * s + v[2] * c) * k))
    out = []
    for p in parts:
        q = dict(p)
        sh = q['shape']
        for key in ('pos', 'pivot', 'from', 'to'):
            if key in q:
                q[key] = P(q[key])
        for key in ('r', 'rBottom', 'rTop', 'height', 'thick', 'tube'):
            if key in q:
                q[key] = round(q[key] * k, 3)
        for key in ('size', 'radii', 'opening'):
            if key in q:
                q[key] = R3([v * k for v in q[key]])
        if 'profile' in q:
            q['profile'] = [R3([v * k for v in e]) for e in q['profile']]
        if 'rings' in q and sh == 'loft':
            q['rings'] = [[P(v) for v in r] for r in q['rings']]
        if 'points' in q:
            q['points'] = [[v[0], v[2]] for v in (P((e[0], 0, e[1])) for e in q['points'])]
            q['y0'], q['y1'] = round(y + q['y0'] * k, 3), round(y + q['y1'] * k, 3)
        if 'repeat' in q:
            q['repeat'] = dict(n=q['repeat']['n'], step=R3([v * k for v in V(q['repeat']['step'])]))
        if 'around' in q:
            u = dict(q['around'])
            e = P((*[u.get('center', [0, 0])[0]], 0, u.get('center', [0, 0])[1]))
            u['center'], u['r'] = [e[0], e[2]], round(u['r'] * k, 3)
            u['from'], u['to'] = u.get('from', 0) - yaw, u.get('to', 360) - yaw
            q['around'] = u
            q['pos'] = R3([p['pos'][0] * k, y + p['pos'][1] * k, p['pos'][2] * k])
        elif yaw % 360:
            if 'rot' in q:
                r = q['rot']
                q['rot'] = [r[0], round(r[1] + yaw, 2), r[2]]
            elif sh in ('box', 'gable', 'arch'):
                q['yaw'] = round(q.get('yaw', 0) + yaw, 2)
            elif (sh == 'torus' and q.get('axis', 'z') != 'y') or (sh == 'sphere' and 'radii' in q) or 'stretch' in q:
                q['rot'] = [0, round(yaw, 2), 0]
        out.append(q)
    return out


# ------------------------------------------------------------ stroke letters
GL = {
    'A': '0 1 0 .35 .5 0 1 .35 1 1|0 .6 1 .6', 'B': '0 0 0 1 .8 1 1 .75 .75 .5 0 .5|.75 .5 .95 .25 .75 0 0 0', 'C': '1 1 0 1 0 0 1 0',
    'D': '0 0 0 1 .65 1 1 .7 1 .3 .65 0 0 0', 'E': '1 0 0 0 0 1 1 1|0 .5 .8 .5', 'F': '1 0 0 0 0 1|0 .5 .8 .5', 'G': '1 .1 1 0 0 0 0 1 1 1 1 .55 .55 .55',
    'H': '0 0 0 1|1 0 1 1|0 .5 1 .5', 'I': '.5 0 .5 1', 'J': '1 0 1 1 .3 1 0 .75', 'K': '0 0 0 1|1 0 0 .5 1 1', 'L': '0 0 0 1 1 1', 'M': '0 1 0 0 .5 .5 1 0 1 1',
    'N': '0 1 0 0 1 1 1 0', 'O': '0 0 1 0 1 1 0 1 0 0', 'P': '0 1 0 0 1 0 1 .5 0 .5', 'R': '0 1 0 0 1 0 1 .5 0 .5|.4 .5 1 1',
    'S': '1 0 0 0 0 .5 1 .5 1 1 0 1', 'T': '0 0 1 0|.5 0 .5 1', 'U': '0 0 0 1 1 1 1 0', 'V': '0 0 .5 1 1 0', 'W': '0 0 .2 1 .5 .45 .8 1 1 0', 'X': '0 0 1 1|1 0 0 1',
    'Y': '0 0 .5 .5 1 0|.5 .5 .5 1', 'Z': '0 0 1 0 0 1 1 1', ' ': ''}


def text(word, x, y, z, h, col, g=2.4, side=-1, yaw=None, gap=.95, down=False):
    """Neon lettering centred on (x, z), bottom at y. side = -1: read by the
    runner coming along +z; side = 1: read from +z; yaw (degrees) turns it to
    face (sin yaw, cos yaw) instead. down=True stacks the letters."""
    w, out = h * .58, []
    c, s = (side, 0.0) if yaw is None else (math.cos(math.radians(yaw)), -math.sin(math.radians(yaw)))
    n = len(word)
    for i, ch in enumerate(word):
        u0 = -w / 2 if down else (i - (n - 1) / 2) * h * gap - w / 2
        y0 = y + (n - 1 - i) * h * 1.28 if down else y
        for st in GL[ch].split('|'):
            v = [float(q) for q in st.split()]
            pts = [(u0 + a * w, y0 + (1 - b) * h) for a, b in zip(v[::2], v[1::2])]
            out += poly([(x + u * c, yy, z + u * s) for u, yy in pts], h * .13, col, col, g)
    return out


def festoon(a, b, sag, cols, n, r=.26, g=2.4, wire='#2A2030'):
    """A sagging wire with bulbs between two points."""
    P = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t)
    o = poly([P(i / 3) for i in range(4)], .07, wire, FLAME, .3)
    for i in range(n):
        q = P((i + .5) / n)
        c = cols[i % len(cols)]
        o.append(dot(q[0], q[1] - r, q[2], r, c, c, g))
    return o


def lantern(x, y, z, r, col=RED, e='#FF4A22', g=1.25):
    """Round silk lantern hanging from y (its top)."""
    return [lathe(x, y - 1.75 * r, z, [[.36 * r, 0], [.98 * r, .52 * r], [.98 * r, 1.12 * r], [.36 * r, 1.62 * r]], col, e, g, seg=6),
            cyl(x, y - .16 * r, z, .4 * r, .16 * r, GOLD, GOLD, 1.7, seg=5), cyl(x, y - 1.87 * r, z, .4 * r, .14 * r, GOLD, GOLD, 1.7, seg=5),
            beam((x, y - 1.85 * r, z), (x, y - 2.7 * r, z), .2 * r, GOLD, AMBER, 1.3)]


def sky_lantern(x, y, z, r, u=0.0, seg=5):
    """A paper lantern in flight: bright at the flame, dimmer paper above."""
    a, b = ramp(['#FFC44A', '#FF9A2C', '#FFB040', '#FF7E30'], u), ramp(['#FF8A2A', '#F2642C', '#FF7A40', '#F05A50'], u)
    ring = lambda k, h: [(x + math.cos(6.2832 * (i + .5 + u) / seg) * k * r, y - r + h * r, z + math.sin(6.2832 * (i + .5 + u) / seg) * k * r) for i in range(seg)]
    return [loft([ring(.62, 0), ring(.86, .8)], '#FFC060', a, 1.5), loft([ring(.86, .8), ring(.96, 1.75), ring(.5, 2.4)], '#FF9A44', b, .95)]


def slim(parts, limit=.7):
    """Thin bars as open four-sided tubes: their end faces are never seen."""
    out = []
    for p in parts:
        t = p.get('thick', 9) / 2
        if p['shape'] != 'beam' or t * 2 > limit:
            out.append(p)
            continue
        a, b = p['from'], p['to']
        d = [b[i] - a[i] for i in range(3)]
        n = math.sqrt(sum(v * v for v in d)) or 1
        d = [v / n for v in d]
        cr = lambda u, v: (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        u = cr(d, (0, 1, 0) if abs(d[1]) < .95 else (1, 0, 0))
        m = math.sqrt(sum(v * v for v in u))
        u = [v / m for v in u]
        w = cr(d, u)
        q = {k: v for k, v in p.items() if k not in ('from', 'to', 'thick')}
        q['shape'], q['caps'] = 'loft', False
        q['rings'] = [[R3([e[i] + (s1 * u[i] + s2 * w[i]) * t for i in range(3)]) for s1, s2 in ((1, 1), (1, -1), (-1, -1), (-1, 1))] for e in (a, b)]
        out.append(q)
    return out

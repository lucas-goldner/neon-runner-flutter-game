"""Shorthands for the kit's primitives, and the colours of the polar night.
Local frame: y up, +z = front, +x to the left when looking along +z."""
import math

# ------------------------------------------------------------------ colours
SNOW, ICE, FROST = '#F4F8FF', '#BFE9FF', '#DDF1FF'
CYAN, TEAL, GREEN, VIOLET = '#38D6FF', '#19C9B8', '#3DFFB0', '#8A5BFF'
BLUE, DEEP, MAGENTA = '#2F7BFF', '#1448B8', '#FF4FA8'
LAVA, EMBER, GOLD, WARM, LAMP = '#FF5A1F', '#FFB02E', '#FFC65C', '#FFC98A', '#FFDFA8'
RED, BASALT, ROCK, STEEL, DARK = '#FF3B3B', '#2A3147', '#39435C', '#8FA3BC', '#161C2C'
WHITE = '#FFFFFF'


def r3(v):
    return round(float(v), 3)


def rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def mix(a, b, t):
    return '#' + ''.join(f'{round(x + (y - x) * t):02X}' for x, y in zip(rgb(a), rgb(b)))


def ramp(cols, t):
    t = min(max(t, 0), .9999) * (len(cols) - 1)
    return mix(cols[int(t)], cols[int(t) + 1], t - int(t))


def _p(shape, color, e=None, g=None, **k):
    d = dict(shape=shape, color=color, **k)
    if e:
        d.update(emissive=e, glow=1.0 if g is None else g)
    return d


def box(x, y, z, w, h, d, color, e=None, g=None, **k):
    """Box standing on y."""
    return _p('box', color, e, g, pos=[r3(x), r3(y + h / 2), r3(z)], size=[r3(w), r3(h), r3(d)], **k)


def cyl(x, y, z, r, h, color, e=None, g=None, top=None, seg=8, **k):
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
    return _p('beam', color, e, g, **{'from': [r3(v) for v in a], 'to': [r3(v) for v in b]}, thick=r3(t), **k)


def poly(pts, t, color, e=None, g=None):
    return [beam(a, b, t, color, e, g) for a, b in zip(pts, pts[1:])]


def gable(x, y, z, w, h, d, color, e=None, g=None, **k):
    return _p('gable', color, e, g, pos=[r3(x), r3(y), r3(z)], size=[r3(w), r3(h), r3(d)], **k)


def prism(pts, y0, y1, color, e=None, g=None, **k):
    return _p('prism', color, e, g, points=[[r3(a), r3(b)] for a, b in pts], y0=r3(y0), y1=r3(y1), **k)


def torus(x, y, z, r, t, axis, color, e=None, g=None, seg=16, sides=4, **k):
    return _p('torus', color, e, g, pos=[r3(x), r3(y), r3(z)], r=r3(r), tube=r3(t), axis=axis, seg=seg, sides=sides, **k)


def lathe(x, y, z, prof, color, e=None, g=None, seg=12, **k):
    return _p('lathe', color, e, g, pos=[r3(x), r3(y), r3(z)], profile=[[r3(a), r3(b)] for a, b in prof], seg=seg, **k)


def loft(rings, color, e=None, g=None, **k):
    return _p('loft', color, e, g, rings=[[[r3(v) for v in p] for p in q] for q in rings], **k)


def row(part, n, step):
    return dict(part, repeat=dict(n=n, step=[r3(v) for v in step]))


def around(part, n, r, **k):
    return dict(part, around=dict(n=n, r=r3(r), **k))


def noise(*k):
    """Stable random number 0..1 from any numbers."""
    v = math.sin(sum(a * b for a, b in zip(k, (12.9898, 78.233, 37.719, 4.581))) + 1.7) * 43758.5453
    return v - math.floor(v)


def faces(p):
    """How many polygons a part costs."""
    s = p['shape']
    if s == 'box' or s == 'beam':
        n = 6
    elif s == 'gable':
        n = 4
    elif s == 'cylinder':
        n = p.get('seg', 16) + 1
    elif s == 'sphere':
        n = p.get('seg', 16) * p.get('rings', 8)
    elif s == 'prism':
        n = len(p['points']) + 1
    elif s == 'torus':
        n = p.get('seg', 36) * p.get('sides', 6)
    elif s == 'lathe':
        n = p.get('seg', 16) * (len(p['profile']) - 1) + 1
    elif s == 'loft':
        n = len(p['rings'][0]) * (len(p['rings']) - 1) + 2 * bool(p.get('caps', True))
    else:
        n = 34
    return n * (p.get('repeat') or p.get('around') or {'n': 1})['n']


def _lin(v):
    v /= 255
    return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4


def _srgb(v):
    v = min(max(v, 0), 1)
    return round(255 * (v * 12.92 if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055))


def dim(c, k):
    """The colour c with k times its light."""
    return '#' + ''.join(f'{_srgb(_lin(v) * k):02X}' for v in rgb(c))


def paint(c, k=.36):
    """(colour, emissive, glow) of a painted wall that gives off k times its
    own colour. Glow stays above 0.7: below, warm walls turn into masonry."""
    return c, dim(c, min(1, k / .74)), .74


def place(parts, x, z, yaw=0.0, y=0.0, k=1.0):
    """Moves parts from a local frame (+z = yaw) into the design frame."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    P = lambda v: [r3(x + (v[0] * c + v[2] * s) * k), r3(y + v[1] * k), r3(z + (v[2] * c - v[0] * s) * k)]
    out = []
    for p in parts:
        p = dict(p)
        sh = p['shape']
        if 'repeat' in p:
            q = p['repeat']['step']
            p['repeat'] = dict(p['repeat'], step=[r3((q[0] * c + q[2] * s) * k), r3(q[1] * k), r3((q[2] * c - q[0] * s) * k)])
        for key in ('size', 'radii'):
            if key in p:
                p[key] = [r3(v * k) for v in p[key]]
        for key in ('r', 'rBottom', 'rTop', 'height', 'tube', 'thick'):
            if key in p:
                p[key] = r3(p[key] * k)
        if sh == 'prism':
            p['points'] = [[a, b] for a, _, b in (P((u, 0, v)) for u, v in p['points'])]
            p['y0'], p['y1'] = r3(y + p['y0'] * k), r3(y + p['y1'] * k)
        elif sh == 'loft':
            p['rings'] = [[P(v) for v in q] for q in p['rings']]
        elif sh == 'beam':
            p['from'], p['to'] = P(p['from']), P(p['to'])
        else:
            p['pos'] = P(p['pos'])
            if sh == 'lathe':
                p['profile'] = [[r3(a * k), r3(b * k)] for a, b in p['profile']]
            if 'pivot' in p:
                p['pivot'] = P(p['pivot'])
            if 'rot' in p:
                p['rot'] = [p['rot'][0], r3(p['rot'][1] + yaw), p['rot'][2]]
            elif sh in ('box', 'gable', 'arch'):
                p['yaw'] = r3(p.get('yaw', 0) + yaw)
            elif sh == 'torus' and p['axis'] != 'y' or 'radii' in p or 'stretch' in p:
                p['rot'] = [0, r3(yaw), 0]
        out.append(p)
    return out


def bulb(x, y, z, r, e, g=2.4):
    return ball(x, y, z, r, e, e, g, seg=4, rings=2)


def festoon(a, b, sag, cols, n, r=.17):
    """A string of bulbs between two points."""
    f = lambda t: tuple(p + (q - p) * t for p, q in zip(a, b))
    P = [(lambda q, t: (q[0], q[1] - sag * 4 * t * (1 - t), q[2]))(f(i / 5), i / 5) for i in range(6)]
    o = [ribbon(P, .09, '#2A3A58', .5, (b[2] - a[2], a[0] - b[0]))]
    for i in range(n):
        t = (i + .5) / n
        q = f(t)
        o.append(bulb(q[0], q[1] - sag * 4 * t * (1 - t) - .22, q[2], r, cols[i % len(cols)]))
    return o


def icicles(x0, x1, y, z, e='#CFF3FF', g=1.7, pitch=.8, long=.95):
    """A curtain of lit icicles below an edge that runs along x."""
    n = max(2, int((x1 - x0) / pitch / 2))
    st = (x1 - x0) / n
    c = lambda x, h, r: cyl(x, y - h, z, .015, h, e, e, g, top=r, seg=3)
    return [box((x0 + x1) / 2, y - .04, z, x1 - x0, .1, .1, e, e, g + .5), row(c(x0 + st * .25, long, .09), n, (st, 0, 0)), row(c(x0 + st * .75, long * .52, .07), n, (st, 0, 0))]


# snow that keeps its brightness on the side away from the moon
SN = ('#EEF5FF', '#7FA9E4', .3)


def skin(pairs, c, e, g, hint=(0, -1, 0), t=.3):
    """Strip of terrain or wall over pairs of points: 3 faces a step. A closed
    ring of two points would make two coincident faces that fight, so a third
    point hides behind the skin, on the side `hint` (vector, or one per pair)."""
    R, n = [], len(pairs)
    for i, (p, q) in enumerate(pairs):
        a, b = pairs[max(0, i - 1)][0], pairs[min(n - 1, i + 1)][0]
        u, v = [q[k] - p[k] for k in range(3)], [b[k] - a[k] for k in range(3)]
        m = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
        h = hint[i] if isinstance(hint[0], (tuple, list)) else hint
        w = math.hypot(*m) * (1 if sum(x * y for x, y in zip(m, h)) >= 0 else -1) or 1
        R.append([p, q, tuple((p[k] + q[k]) / 2 + m[k] / w * t for k in range(3))])
    return loft(R, c, e, g, caps=False)


def sheet(rows, k, c, e, g, hint=(0, -1, 0), t=.3):
    """Skin between the points k and k + 1 of successive rows."""
    return skin([(q[k], q[k + 1]) for q in rows], c, e, g, hint, t)


def ribbon(P, w, e, g, d=(1, 0)):
    """Flat strip of light w wide through the points P; d = its width
    direction (x, z). Black below the light: both its faces look the same."""
    k = w / 2 / (math.hypot(*d) or 1)
    return loft([[(x - d[0] * k, y, z - d[1] * k), (x + d[0] * k, y, z + d[1] * k)] for x, y, z in P], '#000000', e, g, caps=False)


def pane(x, y, z, w, h, e, g, yaw=0.0):
    """Flat glowing sheet facing +z (turned by yaw round its centre): 2 faces."""
    k, s = math.cos(math.radians(yaw)) * w / 2, math.sin(math.radians(yaw)) * w / 2
    return loft([[(x - k, q, z + s), (x + k, q, z - s)] for q in (y, y + h)], '#000000', e, g, caps=False)


def roof(x, y, z, w, h, d, t=.34, c=SN[0], e=SN[1], g=SN[2], yaw=0):
    """Pitched roof as a folded slab (ridge along z, or along x with yaw=90):
    the gable below stays open."""
    k = t * math.hypot(w / 2, h) / (w / 2)
    A = [(0, h + k), (w / 2, k), (w / 2, 0), (0, h), (-w / 2, 0), (-w / 2, k)]
    if yaw:
        return loft([[(x + q, y + b, z + a) for a, b in A] for q in (d / 2, -d / 2)], c, e, g)
    return loft([[(x + a, y + b, z + q) for a, b in A] for q in (-d / 2, d / 2)], c, e, g)

"""Dubai: colours, part shorthands and stroke lettering.

Local frame of every model: y up, z forward, x to the LEFT when looking along
+z. Things that follow the track are written straight in world metres.
"""
import math

GOLD, TURQ, PEARL, MAGENTA, AMBER, INDIGO = '#FFC24A', '#1FE5D6', '#FFF3D6', '#FF3D9A', '#FF8A34', '#6F7BFF'
PALETTE = [GOLD, TURQ, PEARL, MAGENTA, AMBER, INDIGO]
SAND, CLAY, TIMBER, DARK, NIGHT = '#D9B88A', '#B98A5C', '#8A5530', '#0E1020', '#060814'
GLASS, STEEL, WARM = '#33507E', '#7C8AA6', '#FFCF85'
TYRE, CHROME = '#0A0C14', '#AEB9CC'


def rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return '#%02X%02X%02X' % tuple(round(x + (y - x) * t) for x, y in zip(rgb(a), rgb(b)))


def ramp(cols, t):
    """Colour at t (0..1) of an evenly spaced gradient."""
    t = max(0.0, min(0.9999, t)) * (len(cols) - 1)
    return mix(cols[int(t)], cols[int(t) + 1], t - int(t))


V = lambda v: [round(float(q), 3) for q in v]


def _p(shape, color, e=None, g=None, **k):
    d = dict(shape=shape, color=color, **k)
    if e:
        d.update(emissive=e, glow=1.0 if g is None else round(g, 2))
    return d


def box(x, y, z, w, h, d, color, e=None, g=None, **k):
    """Box standing on y."""
    return _p('box', color, e, g, pos=V((x, y + h / 2, z)), size=V((w, h, d)), **k)


def cyl(x, y, z, r, h, color, e=None, g=None, top=None, seg=12, **k):
    k.update(dict(rBottom=r, rTop=top) if top is not None else dict(r=r))
    return _p('cylinder', color, e, g, pos=V((x, y, z)), height=round(h, 3), seg=seg, **k)


def ball(x, y, z, r, color, e=None, g=None, seg=10, rings=6, **k):
    k.update(dict(radii=V(r)) if isinstance(r, (tuple, list)) else dict(r=r))
    return _p('sphere', color, e, g, pos=V((x, y, z)), seg=seg, rings=rings, **k)


def beam(a, b, t, color, e=None, g=None, **k):
    return _p('beam', color, e, g, **{'from': V(a), 'to': V(b)}, thick=round(t, 3), **k)


def gable(x, y, z, w, h, d, color, e=None, g=None, **k):
    return _p('gable', color, e, g, pos=V((x, y, z)), size=V((w, h, d)), **k)


def arch(x, y, z, w, h, d, ow, oh, color, e=None, g=None, **k):
    return _p('arch', color, e, g, pos=V((x, y, z)), size=V((w, h, d)), opening=[ow, oh], **k)


def torus(x, y, z, r, tube, color, e=None, g=None, axis='z', seg=24, sides=4, **k):
    return _p('torus', color, e, g, pos=V((x, y, z)), r=r, tube=tube, axis=axis, seg=seg, sides=sides, **k)


def prism(pts, y0, y1, color, e=None, g=None, **k):
    return _p('prism', color, e, g, points=[V(q) for q in pts], y0=round(y0, 3), y1=round(y1, 3), **k)


def lathe(x, y, z, profile, color, e=None, g=None, seg=12, **k):
    return _p('lathe', color, e, g, pos=V((x, y, z)), profile=[V(q) for q in profile], seg=seg, **k)


def loft(rings, color, e=None, g=None, caps=True, **k):
    return _p('loft', color, e, g, rings=[[V(q) for q in r] for r in rings], caps=caps, **k)


def rep(part, n, dx=0.0, dy=0.0, dz=0.0):
    if n > 1:
        part['repeat'] = dict(n=int(n), step=V((dx, dy, dz)))
    return part


def poly(pts, t, color, e=None, g=None, **k):
    return [beam(a, b, t, color, e, g, **k) for a, b in zip(pts, pts[1:])]


def side(profile, half, color, e=None, g=None, inset=None, **k):
    """A side view [(z, y), ...] stretched across x: car bodies, bonnets.
    `inset` = half width of the upper edge line (points above the middle)."""
    ys = [y for _, y in profile]
    mid = (min(ys) + max(ys)) / 2
    w = lambda y: half if inset is None or y < mid else inset
    return loft([[(-w(y), y, z) for z, y in profile], [(w(y), y, z) for z, y in profile]], color, e, g, **k)


def turn(parts, x, y, z, yaw=0.0, k=1.0):
    """Copies parts to (x, y, z), turned by yaw degrees and scaled by k."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def pt(v):
        return V((x + (v[0] * c + v[2] * s) * k, y + v[1] * k, z + (-v[0] * s + v[2] * c) * k))
    out = []
    for p in parts:
        q = dict(p)
        for key in ('pos', 'from', 'to', 'pivot'):
            if key in q:
                q[key] = pt(q[key])
        if 'rings' in q and q['shape'] == 'loft':
            q['rings'] = [[pt(v) for v in r] for r in q['rings']]
        if 'points' in q:
            q['points'] = [[pt((a, 0, b))[0], pt((a, 0, b))[2]] for a, b in q['points']]
            q['y0'], q['y1'] = round(y + q['y0'] * k, 3), round(y + q['y1'] * k, 3)
        if q['shape'] in ('box', 'gable', 'arch') and yaw:
            q['yaw'] = round(q.get('yaw', 0) + yaw, 2)
        if yaw and q['shape'] in ('sphere', 'cylinder', 'torus', 'lathe') and (q.get('radii') or q.get('stretch') or q.get('axis') in ('x', 'z')) and 'rot' not in q:
            q['rot'] = [0, round(yaw, 2), 0]
        elif yaw and 'rot' in q:
            q['rot'] = [q['rot'][0], round(q['rot'][1] + yaw, 2), q['rot'][2]]
            q.pop('yaw', None) if q['shape'] in ('box', 'gable', 'arch') else None
        for key in ('r', 'rBottom', 'rTop', 'height', 'tube', 'thick'):
            if key in q:
                q[key] = round(q[key] * k, 3)
        for key in ('size', 'radii', 'opening'):
            if key in q:
                q[key] = V([v * k for v in q[key]])
        if 'profile' in q:
            q['profile'] = [V([a * k for a in v]) for v in q['profile']]
        if 'repeat' in q:
            a = q['repeat']['step']
            q['repeat'] = dict(n=q['repeat']['n'], step=V(((a[0] * c + a[2] * s) * k, a[1] * k, (-a[0] * s + a[2] * c) * k)))
        if 'around' in q:
            raise ValueError('turn() cannot move `around` copies')
        out.append(q)
    return out


# ------------------------------------------------------------ stroke letters
GL = {
    'A': '0 1 0 .35 .5 0 1 .35 1 1|0 .6 1 .6', 'B': '0 0 0 1 .8 1 1 .75 .75 .5 0 .5|.75 .5 .95 .25 .75 0 0 0', 'C': '1 1 0 1 0 0 1 0',
    'D': '0 0 0 1 .65 1 1 .7 1 .3 .65 0 0 0', 'E': '1 0 0 0 0 1 1 1|0 .5 .8 .5', 'F': '1 0 0 0 0 1|0 .5 .8 .5', 'G': '1 .1 1 0 0 0 0 1 1 1 1 .55 .55 .55',
    'H': '0 0 0 1|1 0 1 1|0 .5 1 .5', 'I': '.5 0 .5 1', 'J': '1 0 1 1 .3 1 0 .75', 'K': '0 0 0 1|1 0 0 .5 1 1', 'L': '0 0 0 1 1 1', 'M': '0 1 0 0 .5 .5 1 0 1 1',
    'N': '0 1 0 0 1 1 1 0', 'O': '0 0 1 0 1 1 0 1 0 0', 'P': '0 1 0 0 1 0 1 .5 0 .5', 'Q': '1 1 0 1 0 0 1 0 1 1|.6 .7 1.1 1.15', 'R': '0 1 0 0 1 0 1 .5 0 .5|.4 .5 1 1',
    'S': '1 0 0 0 0 .5 1 .5 1 1 0 1', 'T': '0 0 1 0|.5 0 .5 1', 'U': '0 0 0 1 1 1 1 0', 'V': '0 0 .5 1 1 0', 'W': '0 0 .2 1 .5 .45 .8 1 1 0', 'X': '0 0 1 1|1 0 0 1',
    'Y': '0 0 .5 .5 1 0|.5 .5 .5 1', 'Z': '0 0 1 0 0 1 1 1', '1': '.2 .2 .5 0 .5 1', '2': '0 0 1 0 1 .5 0 .5 0 1 1 1', '3': '0 0 1 0 1 1 0 1|.2 .5 1 .5', ' ': ''}


def text(word, x, y, z, h, col, g=2.2, yaw=180.0, gap=.95, t=.13):
    """Neon lettering centred on (x, z), bottom at y, read by someone who
    stands in the direction (sin yaw, cos yaw) from it; 180 = read by the
    runner coming along +z."""
    w, out = h * .58, []
    c, s = math.cos(math.radians(yaw)), -math.sin(math.radians(yaw))
    for i, ch in enumerate(word):
        u0 = (i - (len(word) - 1) / 2) * h * gap * .92 - w / 2
        for st in GL[ch].split('|'):
            v = [float(q) for q in st.split()]
            pts = [(u0 + a * w, y + (1 - b) * h) for a, b in zip(v[::2], v[1::2])]
            out += poly([(x + u * c, yy, z + u * s) for u, yy in pts], h * t, col, col, g)
    return out

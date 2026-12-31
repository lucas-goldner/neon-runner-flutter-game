"""Rio de Janeiro: colours and shorthands for the kit's primitives.

Local frame of every model: y up, z forward, x to the LEFT when looking along
+z. "World" models are written straight in working metres (x east, z south).
"""
import math
import random

# ------------------------------------------------------------------ colours
PINK, SUN, PARROT, TURQ, ORANGE, VIOLET = '#FF2A86', '#FFC81C', '#12E08A', '#10D2E6', '#FF7414', '#8B3CFF'
WHITE, WARM, RED, GOLD, INK = '#FFF6E8', '#FFC878', '#FF3426', '#FFB21E', '#0B0A14'
PALETTE = [PINK, SUN, PARROT, TURQ, ORANGE, VIOLET]
TILE = ['#FF2A20', '#FF2A20', SUN, '#1E78FF', '#FF2A20', PARROT, SUN, WHITE]


def rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return '#%02X%02X%02X' % tuple(round(x + (y - x) * t) for x, y in zip(rgb(a), rgb(b)))


def ramp(cols, t):
    """Colour at t (0..1) of an evenly spaced gradient."""
    t = max(0.0, min(0.9999, t)) * (len(cols) - 1)
    return mix(cols[int(t)], cols[int(t) + 1], t - int(t))


def R3(v):
    return [round(float(q), 3) for q in v]


# --------------------------------------------------------- part shorthands
def part(shape, color, e=None, g=None, **k):
    d = dict(shape=shape, color=color, **k)
    if e:
        d.update(emissive=e, glow=1.0 if g is None else round(g, 2))
    return d


def box(x, y, z, w, h, d, color, e=None, g=None, **k):
    """Box standing on y."""
    return part('box', color, e, g, pos=R3((x, y + h / 2, z)), size=R3((w, h, d)), **k)


def cyl(x, y, z, r, h, color, e=None, g=None, top=None, seg=10, **k):
    k.update(dict(rBottom=round(r, 3), rTop=round(top, 3)) if top is not None else dict(r=round(r, 3)))
    return part('cylinder', color, e, g, pos=R3((x, y, z)), height=round(h, 3), seg=seg, **k)


def lying(x, y, z, r, w, color, e=None, g=None, seg=12, **k):
    """Cylinder of width w lying along x, centred on (x, y, z)."""
    return cyl(x - w / 2, y, z, r, w, color, e, g, seg=seg, rot=[0, 0, -90], **k)


def disc(x, y, z, r, d, color, e=None, g=None, seg=12, top=None, **k):
    """Round plate of depth d facing -z, its back on z."""
    return cyl(x, y, z, r, d, color, e, g, seg=seg, top=top, rot=[-90, 0, 0], **k)


def ball(x, y, z, r, color, e=None, g=None, seg=8, rings=5, **k):
    k.update(dict(radii=R3(r)) if isinstance(r, (tuple, list)) else dict(r=round(r, 3)))
    return part('sphere', color, e, g, pos=R3((x, y, z)), seg=seg, rings=rings, **k)


def beam(a, b, t, color, e=None, g=None, **k):
    return part('beam', color, e, g, **{'from': R3(a), 'to': R3(b)}, thick=round(t, 3), **k)


def gable(x, y, z, w, h, d, color, e=None, g=None, **k):
    return part('gable', color, e, g, pos=R3((x, y, z)), size=R3((w, h, d)), **k)


def arch(x, y, z, w, h, d, ow, oh, color, e=None, g=None, **k):
    return part('arch', color, e, g, pos=R3((x, y, z)), size=R3((w, h, d)), opening=[ow, oh], **k)


def torus(x, y, z, r, tube, color, e=None, g=None, axis='z', seg=20, sides=4, **k):
    return part('torus', color, e, g, pos=R3((x, y, z)), r=r, tube=tube, axis=axis, seg=seg, sides=sides, **k)


def prism(pts, y0, y1, color, e=None, g=None, **k):
    return part('prism', color, e, g, points=[R3(q) for q in pts], y0=round(y0, 3), y1=round(y1, 3), **k)


def lathe(x, y, z, profile, color, e=None, g=None, seg=12, **k):
    return part('lathe', color, e, g, pos=R3((x, y, z)), profile=[R3(q) for q in profile], seg=seg, **k)


def loft(rings, color, e=None, g=None, caps=True, **k):
    return part('loft', color, e, g, rings=[[R3(q) for q in r] for r in rings], caps=caps, **k)


def panel(a, b, c, d, color, e=None, g=None):
    """Thin sheet a-b-c-d seen from both sides: only two faces."""
    return loft([[a, b], [d, c]], color, e, g, caps=False)


def pane(x, y, z, w, h, color, e=None, g=None, top=None):
    """Upright sheet facing -z, standing on y; `top` = width at the top."""
    t = w if top is None else top
    return panel((x - w / 2, y, z), (x - t / 2, y + h, z), (x + t / 2, y + h, z), (x + w / 2, y, z), color, e, g)


def rep(part, n, dx=0.0, dy=0.0, dz=0.0):
    if n > 1:
        part['repeat'] = dict(n=int(n), step=R3((dx, dy, dz)))
    return part


def ring(part, n, r, rz=None, a0=0, a1=360, center=(0, 0)):
    part['around'] = dict(n=int(n), r=r, rz=rz or r, center=list(center), **{'from': a0, 'to': a1})
    return part


def poly(pts, t, color, e=None, g=None, **k):
    return [beam(a, b, t, color, e, g, **k) for a, b in zip(pts, pts[1:])]


def moved(parts, dx=0.0, dy=0.0, dz=0.0, yaw=0.0, k=1.0):
    """Copies of parts turned by yaw (degrees), scaled and shifted; parts with
    `around` keep their own centre and must not be turned."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def pt(v):
        return R3((dx + (v[0] * c + v[2] * s) * k, dy + v[1] * k, dz + (-v[0] * s + v[2] * c) * k))

    out = []
    for p in parts:
        q = dict(p)
        for key in ('pos', 'from', 'to', 'pivot'):
            if key in q:
                q[key] = pt(q[key])
        for key in ('size', 'radii'):
            if key in q:
                q[key] = R3([v * k for v in q[key]])
        for key in ('r', 'rBottom', 'rTop', 'height', 'thick', 'tube'):
            if key in q:
                q[key] = round(q[key] * k, 3)
        if 'opening' in q:
            q['opening'] = R3([v * k for v in q['opening']])
        if 'profile' in q:
            q['profile'] = [R3([v * k for v in r]) for r in q['profile']]
        if 'rings' in q and q['shape'] == 'loft':
            q['rings'] = [[pt(v) for v in r] for r in q['rings']]
        if 'points' in q:
            q['points'] = [[pt((a, 0, b))[0], pt((a, 0, b))[2]] for a, b in q['points']]
            q['y0'], q['y1'] = round(dy + q['y0'] * k, 3), round(dy + q['y1'] * k, 3)
        if 'repeat' in q:
            st = q['repeat']['step']
            q['repeat'] = dict(n=q['repeat']['n'], step=R3(((st[0] * c + st[2] * s) * k, st[1] * k, (-st[0] * s + st[2] * c) * k)))
        if 'around' in q:
            a = dict(q['around'])
            a['r'], a['rz'] = round(a['r'] * k, 3), round(a['rz'] * k, 3)
            cc = pt((a['center'][0], 0, a['center'][1]))
            a['center'] = [cc[0], cc[2]]
            q['around'] = a
            q['pos'] = R3([v * k for v in p['pos']])
            q['pos'][1] = round(q['pos'][1] + dy, 3)
        if yaw and 'around' not in q:
            if q.get('rot'):
                r = list(q['rot'])
                r[1] = round(r[1] + yaw, 2)
                q['rot'] = r
            elif q['shape'] in ('box', 'gable', 'arch'):
                q['yaw'] = round(q.get('yaw', 0) + yaw, 2)
            elif q['shape'] == 'torus' or 'radii' in q or 'stretch' in q:
                q['rot'] = [0, round(yaw, 2), 0]
        out.append(q)
    return out


# ------------------------------------------------------------ stroke letters
# x 0..1 left to right, y 0..1 bottom to top; strokes split by |
GLYPH = {
    'A': '0 0 .5 1 1 0|.2 .38 .8 .38', 'B': '0 0 0 1 .75 1 .9 .75 .7 .52 0 .52|.7 .52 1 .26 .8 0 0 0', 'C': '1 .85 .65 1 .2 .95 0 .5 .2 .05 .65 0 1 .15',
    'D': '0 0 0 1 .6 1 1 .5 .6 0 0 0', 'E': '1 1 0 1 0 0 1 0|0 .52 .8 .52', 'I': '.5 0 .5 1', 'L': '0 1 0 0 1 0', 'M': '0 0 0 1 .5 .45 1 1 1 0',
    'N': '0 0 0 1 1 0 1 1', 'O': '.5 0 .05 .25 .05 .75 .5 1 .95 .75 .95 .25 .5 0', 'P': '0 0 0 1 .8 1 1 .77 .8 .5 0 .5', 'R': '0 0 0 1 .8 1 1 .77 .8 .52 0 .52|.45 .52 1 0',
    'S': '1 .85 .6 1 .15 .95 .05 .72 .9 .35 .85 .08 .4 0 0 .12', 'T': '0 1 1 1|.5 1 .5 0', 'V': '0 1 .5 0 1 1', 'G': '1 .85 .6 1 .15 .92 0 .5 .15 .08 .6 0 1 .15 1 .5 .6 .5', ' ': '', 'F': '1 1 0 1 0 0|0 .52 .8 .52',
}


def text(word, x, y, z, h, col, g=2.2, t=.13, gap=.98, back=None):
    """Neon lettering for the runner coming along +z, bottom at y."""
    out, w = [], h * .6
    n = len(word)
    for i, ch in enumerate(word):
        u0 = (i - (n - 1) / 2) * h * gap * .86 - w / 2
        c = col[i % len(col)] if isinstance(col, list) else col
        for st in GLYPH[ch].split('|'):
            v = [float(q) for q in st.split()]
            pts = [(x - (u0 + a * w), y + b * h, z) for a, b in zip(v[::2], v[1::2])]
            out += poly(pts, h * t, mix(c, WHITE, .2), c, g)
    if back:
        out.append(box(x, y - h * .22, z + h * .14, n * h * gap * .86 + h * .35, h * 1.44, h * .1, back, back, .25))
    return out


# --------------------------------------------------------------- vegetation
def palm(x, y, z, h, rng, n=8, lean=.12, col='#1E9E6A', e='#159A62', g=.55, trunk='#8A6A4A', k=1.0):
    """Coconut palm of about 13 n + 20 faces."""
    a, d = rng.uniform(0, 6.28), h * rng.uniform(0, lean)
    tx, tz = x + d * math.cos(a), z + d * math.sin(a)
    mx, mz = x + d * .3 * math.cos(a), z + d * .3 * math.sin(a)
    o = [beam((x, y, z), (mx, y + h * .5, mz), .5 * k, trunk, WARM, .22), beam((mx, y + h * .5, mz), (tx, y + h, tz), .38 * k, trunk, WARM, .16)]
    a0 = rng.uniform(0, 6.28)
    for i in range(n):
        t = a0 + 2 * math.pi * i / n + rng.uniform(-.2, .2)
        L = h * rng.uniform(.34, .42) * k
        up, c, s = rng.uniform(.12, .5), math.cos(t), math.sin(t)
        w = .82 * k
        pts = [(0, 0, .16), (.45, up * .42, 1.0), (.8, up * .25 - .12, .8), (1.0, -.38 + up * .3, .05)]
        rings, r = [], .4 if i % 2 else -.4
        for u, v, q in pts:
            px, py, pz = tx + c * u * L, y + h + v * L, tz + s * u * L
            rings.append([(px - s * w * q, py - r * w * q, pz + c * w * q), (px + s * w * q, py + r * w * q, pz - c * w * q)])
        o.append(loft(rings, col, mix(e, SUN, .25 * rng.random()), g, caps=False))
    return o


# ---------------------------------------------------------------- mountains
def hill(x, z, h, a, b, col='#123026', e='#1C4A3A', g=.3, seg=16, rings=7, rough=.12, seed=1, yaw=0.0, power=.72, lean=(0, 0), shape=None, base=0.0):
    """Rock or wooded hill: horizontal rings, radius shrinking to the top.
    `shape(t)` = radius (0..1) at height t (0..1)."""
    rng = random.Random(seed)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    f = shape or (lambda t: max(.0, 1 - t ** (1 / power)) ** power)
    bump = [(rng.uniform(0, 6.28), rng.uniform(.4, 1.0) / k) for k in (1, 2, 3, 4, 5)]
    R = []
    for j in range(rings + 1):
        t = j / rings
        t = t if t < 1 else .995
        r = f(t)
        q = []
        for i in range(seg):
            w = 2 * math.pi * i / seg
            n = 1 + rough * sum(m * math.sin((k + 1) * w + p + 2.2 * t * k) for k, (p, m) in enumerate(bump))
            u, v = a * r * n * math.cos(w), b * r * n * math.sin(w)
            q.append((x + u * c + v * s + lean[0] * t, base + h * t, z - u * s + v * c + lean[1] * t))
        R.append(q)
    return loft(R, col, e, g)


def on_hill(x, z, h, a, b, t, w, yaw=0.0, power=.72, lean=(0, 0)):
    """A point on a hill() at height fraction t in direction w (radians)."""
    r = max(.0, 1 - t ** (1 / power)) ** power
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    u, v = a * r * math.cos(w), b * r * math.sin(w)
    return x + u * c + v * s + lean[0] * t, h * t, z - u * s + v * c + lean[1] * t


def lights(x, z, h, a, b, n, rng, size=2.6, w0=0.0, w1=6.283, t0=.04, t1=.5, cols=(WARM, WARM, WARM, '#FFE9C0', SUN), g=1.9, **k):
    """Windows of the houses on a hill: small warm sheets that face outwards."""
    o = []
    for _ in range(n):
        t, w = t0 + (t1 - t0) * rng.random() ** 1.5, rng.uniform(w0, w1)
        px, py, pz = on_hill(x, z, h, a, b, t, w, **k)
        q = size * rng.uniform(.6, 1.25)
        c, d = math.cos(w), math.sin(w)
        px, pz, u, v = px + c * q * .9, pz + d * q * .9, -d * q * .55, c * q * .55
        o.append(panel((px - u, py, pz - v), (px - u, py + q * .9, pz - v), (px + u, py + q * .9, pz + v), (px + u, py, pz + v), rng.choice(cols), rng.choice(cols), g * rng.uniform(.6, 1.2)))
    return o

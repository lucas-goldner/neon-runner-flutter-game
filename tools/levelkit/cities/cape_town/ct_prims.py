"""Short names for the kit's part shapes, colours and small helpers."""
import math

ORANGE, PINK, LIME, TURQ, SUN, VIOLET = '#FF8A3C', '#FF4F8B', '#9BE23A', '#1FD6C4', '#FFC83D', '#8F6BFF'
WHITE, WARM, RED, BLUE, CREAM = '#FFFFFF', '#FFD9A0', '#FF3B3B', '#2F8BFF', '#FFF0D6'
BEADS = ['#FF4F5E', '#FFC83D', '#1FD6C4', '#FFFFFF', '#FF8A3C', '#4F8BFF', '#FF4F8B', '#9BE23A']


def _p(shape, color, em, glow, k):
    o = dict(shape=shape, color=color, **k)
    if em:
        o.update(emissive=em, glow=glow)
    return o


def box(x, y, z, w, h, d, color, em=None, glow=1.0, **k):
    """Box standing on y."""
    return _p('box', color, em, glow, dict(pos=[r(x), r(y + h / 2), r(z)], size=[r(w), r(h), r(d)], **k))


def cyl(x, y, z, rad, h, color, em=None, glow=1.0, top=None, seg=10, **k):
    s = dict(r=r(rad)) if top is None else dict(rBottom=r(rad), rTop=r(top))
    return _p('cylinder', color, em, glow, dict(pos=[r(x), r(y), r(z)], height=r(h), seg=seg, **s, **k))


def ball(x, y, z, rad, color, em=None, glow=1.0, seg=8, rings=5, **k):
    s = dict(radii=[r(v) for v in rad]) if isinstance(rad, (list, tuple)) else dict(r=r(rad))
    return _p('sphere', color, em, glow, dict(pos=[r(x), r(y), r(z)], seg=seg, rings=rings, **s, **k))


def beam(a, b, thick, color, em=None, glow=1.0, **k):
    return _p('beam', color, em, glow, {'from': [r(v) for v in a], 'to': [r(v) for v in b], 'thick': thick, **k})


def gable(x, y, z, w, h, d, color, em=None, glow=1.0, **k):
    return _p('gable', color, em, glow, dict(pos=[r(x), r(y), r(z)], size=[r(w), r(h), r(d)], **k))


def arch(x, y, z, w, h, d, ow, oh, color, em=None, glow=1.0, **k):
    return _p('arch', color, em, glow, dict(pos=[r(x), r(y), r(z)], size=[r(w), r(h), r(d)], opening=[r(ow), r(oh)], **k))


def torus(x, y, z, rad, tube, color, em=None, glow=1.0, axis='z', seg=20, sides=5, **k):
    return _p('torus', color, em, glow, dict(pos=[r(x), r(y), r(z)], r=r(rad), tube=tube, axis=axis, seg=seg, sides=sides, **k))


def lathe(x, y, z, profile, color, em=None, glow=1.0, seg=12, **k):
    return _p('lathe', color, em, glow, dict(pos=[r(x), r(y), r(z)], profile=[[r(a), r(b)] for a, b in profile], seg=seg, **k))


def loft(rings, color, em=None, glow=1.0, caps=True, **k):
    return _p('loft', color, em, glow, dict(rings=[[[r(v) for v in p] for p in q] for q in rings], caps=caps, **k))


def prism(points, y0, y1, color, em=None, glow=1.0, **k):
    return _p('prism', color, em, glow, dict(points=[[r(a), r(b)] for a, b in points], y0=r(y0), y1=r(y1), **k))


def r(v):
    return round(float(v), 2)


def poly(pts, thick, color, em=None, glow=1.0, **k):
    return [beam(a, b, thick, color, em, glow, **k) for a, b in zip(pts, pts[1:])]


def mix(a, b, t):
    p, q = (tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in (a, b))
    return '#%02X%02X%02X' % tuple(round(u + (v - u) * t) for u, v in zip(p, q))


def rnd(*k):
    """Stable pseudo-random number 0..1."""
    v = math.sin(sum((i + 1) * 12.9898 * float(q) for i, q in enumerate(k)) + 4.1) * 43758.5453
    return v - math.floor(v)


def turn(x, z, yaw):
    """Rotates a local offset by a yaw in degrees (kit convention)."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return x * c + z * s, -x * s + z * c


def put(parts, x, y, z, yaw=0.0, k=1.0):
    """Copies of parts moved to (x, y, z), turned by yaw degrees and scaled."""
    out = []

    def t(p):
        a, b = turn(p[0] * k, p[2] * k, yaw)
        return [r(x + a), r(y + p[1] * k), r(z + b)]
    for q in parts:
        o = dict(q)
        sh = q['shape']
        if sh == 'beam':
            o.update({'from': t(q['from']), 'to': t(q['to']), 'thick': round(q['thick'] * k, 3)})
        elif sh == 'loft':
            o['rings'] = [[t(p) for p in g] for g in q['rings']]
        elif sh == 'prism':
            o['points'] = [t([a, 0, b])[::2] for a, b in q['points']]
            o['y0'], o['y1'] = r(y + q['y0'] * k), r(y + q['y1'] * k)
        else:
            o['pos'] = t(q['pos'])
            if sh in ('box', 'gable', 'arch'):
                o['size'] = [r(v * k) for v in q['size']]
                if 'rot' not in q:
                    o['yaw'] = r(q.get('yaw', 0) + yaw)
            for n in ('r', 'rBottom', 'rTop', 'height', 'tube'):
                if n in q:
                    o[n] = round(q[n] * k, 3)
            if 'opening' in q:
                o['opening'] = [r(v * k) for v in q['opening']]
            if 'radii' in q:
                a = q['radii']
                o['radii'] = [r(v * k) for v in a]
            if 'profile' in q:
                o['profile'] = [[r(a * k), r(b * k)] for a, b in q['profile']]
        if 'rot' in q:
            o['rot'] = [q['rot'][0], r(q['rot'][1] + yaw), q['rot'][2]]
            if 'pivot' in q:
                o['pivot'] = t(q['pivot'])
        elif yaw and (sh == 'sphere' and 'radii' in q and q['radii'][0] != q['radii'][2] or sh in ('cylinder', 'lathe') and 'stretch' in q
                      or sh == 'torus' and q.get('axis', 'z') != 'y'):
            o['rot'] = [0, r(yaw), 0]
        if 'repeat' in q:
            a = q['repeat']
            dx, dz = turn(a['step'][0] * k, a['step'][2] * k, yaw)
            o['repeat'] = dict(n=a['n'], step=[r(dx), r(a['step'][1] * k), r(dz)])
        assert 'around' not in q, 'put() cannot move around-copies'
        out.append(o)
    return out


def rep(part, n, dx=0, dy=0, dz=0):
    return dict(part, repeat=dict(n=n, step=[r(dx), r(dy), r(dz)]))

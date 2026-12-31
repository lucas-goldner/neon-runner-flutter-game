"""San Francisco: colours and shorthands for the kit's primitives.

Every helper returns one part (or a list of parts). `Frame` places parts in a
turned local frame: x right-handed, y up, z towards whoever looks at it.
"""
import math

# ------------------------------------------------------------------ colours
ORANGE, MINT, CREAM, LAV, ROSE, GOLD = '#FF5A36', '#6FF0CC', '#FFE6C0', '#A98BFF', '#FF86B0', '#FFC04A'
PALETTE = [ORANGE, MINT, CREAM, LAV, ROSE, GOLD]
STEEL, FLAME = '#C23A26', '#FF4A24'          # the bridge: paint, and its floodlight
WARM, LAMP, WHITE, RED, JADE = '#FFCB80', '#FFE2B0', '#FFF4E4', '#FF3B30', '#2FA57E'
DARK, INK, STONE, BRICK = '#171A2C', '#232743', '#B9A8A0', '#A9503C'


def rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return '#%02X%02X%02X' % tuple(round(x + (y - x) * t) for x, y in zip(rgb(a), rgb(b)))


R3 = lambda v: [round(float(q), 2) for q in v]


def _p(shape, color, e=None, g=None, **k):
    d = dict(shape=shape, color=color, **k)
    if e:
        d.update(emissive=e, glow=1.0 if g is None else round(g, 2))
    return d


def box(x, y, z, w, h, d, color, e=None, g=None, **k):
    """Box standing on y."""
    return _p('box', color, e, g, pos=R3((x, y + h / 2, z)), size=R3((w, h, d)), **k)


def cyl(x, y, z, r, h, color, e=None, g=None, top=None, seg=10, **k):
    k.update(dict(rBottom=round(r, 2), rTop=round(top, 2)) if top is not None else dict(r=round(r, 2)))
    return _p('cylinder', color, e, g, pos=R3((x, y, z)), height=round(h, 2), seg=seg, **k)


def ball(x, y, z, r, color, e=None, g=None, seg=8, rings=5, **k):
    if not isinstance(r, (tuple, list)) and not k.get('half') and 'around' not in k:
        if r <= .36:                         # bulbs: a small diamond is enough
            seg, rings = 4, 2
        elif r <= .7:
            seg, rings = min(seg, 6), min(rings, 3)
    k.update(dict(radii=R3(r)) if isinstance(r, (tuple, list)) else dict(r=round(r, 2)))
    return _p('sphere', color, e, g, pos=R3((x, y, z)), seg=seg, rings=rings, **k)


def tube(pts, t, color, e=None, g=None, n=4, **k):
    """A bar or cable through many points as one skin, open at the ends."""
    rings = []
    for i, p in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        d = [b[j] - a[j] for j in range(3)]
        m = math.sqrt(sum(v * v for v in d)) + 1e-9
        d = [v / m for v in d]
        q = (0, 1, 0) if abs(d[1]) < .95 else (1, 0, 0)
        u = (d[1] * q[2] - d[2] * q[1], d[2] * q[0] - d[0] * q[2], d[0] * q[1] - d[1] * q[0])
        m = math.sqrt(sum(v * v for v in u))
        u = [v / m for v in u]
        v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
        f = t * (.6 if n == 3 else .7)
        rings.append([tuple(p[j] + f * (u[j] * math.cos(w) + v[j] * math.sin(w)) for j in range(3)) for w in (2 * math.pi * (h + .5) / n for h in range(n))])
    return loft(rings, color, e, g, caps=False, **k)


def beam(a, b, t, color, e=None, g=None, **k):
    if t <= .34 and not k:                   # thin bars: three faces do
        return tube([a, b], t, color, e, g, n=3)
    if not k:
        return tube([a, b], t, color, e, g, n=4)
    return bar(a, b, t, color, e, g, **k)


def bar(a, b, t, color, e=None, g=None, **k):
    return _p('beam', color, e, g, **{'from': R3(a), 'to': R3(b)}, thick=round(t, 3), **k)


def gable(x, y, z, w, h, d, color, e=None, g=None, **k):
    return _p('gable', color, e, g, pos=R3((x, y, z)), size=R3((w, h, d)), **k)


def arch(x, y, z, w, h, d, ow, oh, color, e=None, g=None, **k):
    return _p('arch', color, e, g, pos=R3((x, y, z)), size=R3((w, h, d)), opening=[ow, oh], **k)


def torus(x, y, z, r, tube, color, e=None, g=None, axis='z', seg=20, sides=4, **k):
    return _p('torus', color, e, g, pos=R3((x, y, z)), r=r, tube=tube, axis=axis, seg=seg, sides=sides, **k)


def prism(pts, y0, y1, color, e=None, g=None, **k):
    return _p('prism', color, e, g, points=[R3(q) for q in pts], y0=round(y0, 2), y1=round(y1, 2), **k)


def lathe(x, y, z, prof, color, e=None, g=None, seg=10, **k):
    return _p('lathe', color, e, g, pos=R3((x, y, z)), profile=[R3(q) for q in prof], seg=seg, **k)


def loft(rings, color, e=None, g=None, **k):
    return _p('loft', color, e, g, rings=[[R3(v) for v in q] for q in rings], **k)


def rep(part, n, dx=0.0, dy=0.0, dz=0.0):
    if n > 1:
        part['repeat'] = dict(n=int(n), step=[round(dx, 3), round(dy, 3), round(dz, 3)])
    return part


def poly(pts, t, color, e=None, g=None, **k):
    return [beam(a, b, t, color, e, g, **k) for a, b in zip(pts, pts[1:])]


def sag(a, b, dip, n):
    """Points of a hanging line from a to b."""
    return [tuple(a[k] + (b[k] - a[k]) * i / n - (dip * 4 * (i / n) * (1 - i / n) if k == 1 else 0) for k in range(3)) for i in range(n + 1)]


def panel(x, y, z, w, h, d, color, e=None, g=None):
    """Flat box without top and bottom: windows, doors, boards on a wall."""
    w, d = w / 2, d / 2
    return loft([[(x - w, v, z - d), (x + w, v, z - d), (x + w, v, z + d), (x - w, v, z + d)] for v in (y, y + h)], color, e, g, caps=False)


def shell(pts, y0, y1, *r):
    """Prism without top and bottom (and never with block texture)."""
    return loft([[(x, y, z) for x, z in pts] for y in (y0, y1)], *r, caps=False)


class Frame:
    """Turned local frame: parts in, parts in world position out."""

    def __init__(self, x, y, z, yaw):
        self.o, self.yaw = (x, y, z), yaw
        self.c, self.s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def p(self, x, y, z):
        return (self.o[0] + x * self.c + z * self.s, self.o[1] + y, self.o[2] - x * self.s + z * self.c)

    def box(self, x, y, z, w, h, d, color, e=None, g=None, yaw=0.0, **k):
        a, b, c = self.p(x, y, z)
        return box(a, b, c, w, h, d, color, e, g, yaw=round(self.yaw + yaw, 2), **k)

    def gable(self, x, y, z, w, h, d, color, e=None, g=None, yaw=0.0, **k):
        a, b, c = self.p(x, y, z)
        return gable(a, b, c, w, h, d, color, e, g, yaw=round(self.yaw + yaw, 2), **k)

    def arch(self, x, y, z, w, h, d, ow, oh, color, e=None, g=None, yaw=0.0, **k):
        a, b, c = self.p(x, y, z)
        return arch(a, b, c, w, h, d, ow, oh, color, e, g, yaw=round(self.yaw + yaw, 2), **k)

    def ball(self, x, y, z, *a, **k):
        return ball(*self.p(x, y, z), *a, **k)

    def cyl(self, x, y, z, *a, **k):
        return cyl(*self.p(x, y, z), *a, **k)

    def lathe(self, x, y, z, *a, **k):
        return lathe(*self.p(x, y, z), *a, **k)

    def beam(self, a, b, *r, **k):
        return beam(self.p(*a), self.p(*b), *r, **k)

    def poly(self, pts, *r, **k):
        return [self.beam(a, b, *r, **k) for a, b in zip(pts, pts[1:])]

    def prism(self, pts, y0, y1, *r, **k):
        q = [self.p(x, 0, z) for x, z in pts]
        return prism([(a[0], a[2]) for a in q], self.o[1] + y0, self.o[1] + y1, *r, **k)

    def panel(self, x, y, z, w, h, d, *r):
        w, d = w / 2, d / 2
        return self.loft([[(x - w, v, z - d), (x + w, v, z - d), (x + w, v, z + d), (x - w, v, z + d)] for v in (y, y + h)], *r, caps=False)

    def loft(self, rings, *r, **k):
        return loft([[self.p(*v) for v in q] for q in rings], *r, **k)


# ------------------------------------------------------------- stroke letters
GL = {
    'A': '0 1 .5 0 1 1|.2 .62 .8 .62', 'B': '0 0 0 1 .8 1 1 .75 .75 .5 0 .5|.75 .5 .95 .25 .75 0 0 0', 'C': '1 .1 .8 0 .2 0 0 .2 0 .8 .2 1 .8 1 1 .9',
    'D': '0 0 0 1 .65 1 1 .7 1 .3 .65 0 0 0', 'E': '1 0 0 0 0 1 1 1|0 .5 .8 .5', 'F': '1 0 0 0 0 1|0 .5 .8 .5', 'G': '1 .1 .8 0 .2 0 0 .2 0 .8 .2 1 1 1 1 .55 .55 .55',
    'H': '0 0 0 1|1 0 1 1|0 .5 1 .5', 'I': '.5 0 .5 1', 'J': '1 0 1 .8 .8 1 .2 1 0 .75', 'K': '0 0 0 1|1 0 0 .5 1 1', 'L': '0 0 0 1 1 1', 'M': '0 1 0 0 .5 .5 1 0 1 1',
    'N': '0 1 0 0 1 1 1 0', 'O': '.2 0 .8 0 1 .2 1 .8 .8 1 .2 1 0 .8 0 .2 .2 0', 'P': '0 1 0 0 1 0 1 .5 0 .5', 'R': '0 1 0 0 1 0 1 .5 0 .5|.4 .5 1 1',
    'S': '1 0 0 0 0 .5 1 .5 1 1 0 1', 'T': '0 0 1 0|.5 0 .5 1', 'U': '0 0 0 .8 .2 1 .8 1 1 .8 1 0', 'V': '0 0 .5 1 1 0', 'W': '0 0 .2 1 .5 .45 .8 1 1 0', 'X': '0 0 1 1|1 0 0 1',
    'Y': '0 0 .5 .5 1 0|.5 .5 .5 1', 'Z': '0 0 1 0 0 1 1 1', "'": '.5 0 .5 .3', ' ': '', '-': '.2 .5 .8 .5', '&': '1 1 .2 .25 .5 0 .75 .25 0 .75 .3 1 1 .6'}


def text(word, x, y, z, h, col, g=2.2, yaw=180.0, gap=.92, body=None):
    """Neon lettering centred on (x, z), bottom at y, facing `yaw`. In a
    landmark placed along the track yaw 180 faces the runner."""
    w, out, f = h * .58, [], Frame(x, y, z, yaw)
    for i, ch in enumerate(word):
        u0 = (i - (len(word) - 1) / 2) * h * gap - w / 2
        for st in GL[ch].split('|'):
            v = [float(q) for q in st.split()]
            pts = [(u0 + a * w, (1 - b) * h, 0) for a, b in zip(v[::2], v[1::2])]
            out += f.poly(pts, h * .13, body or col, col, g)
    return out


# ------------------------------------------------------------- shared shapes
def pagoda_roof(f, x, y, z, w, d, h, col, edge, g=.4, lift=.16, ridge=.45, under=None):
    """Curved hip roof with upturned corners on a frame; 3 rings of 8 points."""
    rings = []
    for k, yy, up in ((1.0, 0, 1), (.74, .32, .35), (.5, .72, .0)):
        W, D = w / 2 * (ridge + (1 - ridge) * (k - .5) * 2 if k < 1 else 1), d / 2 * k * (1 if k > .6 else .7)
        L = h * lift * 6 * up * .3
        rings.append([(x - W, y + yy * h + L, z - D), (x, y + yy * h, z - D), (x + W, y + yy * h + L, z - D), (x + W, y + yy * h, z),
                      (x + W, y + yy * h + L, z + D), (x, y + yy * h, z + D), (x - W, y + yy * h + L, z + D), (x - W, y + yy * h, z)])
    W = w / 2 * ridge
    rings.append([(x - W, y + h, z - .1), (x, y + h, z - .1), (x + W, y + h, z - .1), (x + W, y + h, z), (x + W, y + h, z + .1), (x, y + h, z + .1), (x - W, y + h, z + .1), (x - W, y + h, z)])
    o = [f.loft(rings, col, mix(col, WHITE, .1), g)]
    r0 = rings[0]
    for i in range(8):                       # lit eaves
        o.append(f.beam(r0[i], r0[(i + 1) % 8], .16, edge, edge, 1.6))
    o.append(f.beam((x - W * 1.08, y + h + .05, z), (x + W * 1.08, y + h + .05, z), .34, edge, edge, .9))
    return o


def lantern(x, y, z, r, col=RED, g=1.15, seg=5, tail=True):
    """Paper lantern hanging from y."""
    o = [lathe(x, y - r * 1.9, z, [[r * .45, 0], [r, r * .55], [r, r * 1.15], [r * .45, r * 1.7]], mix(col, '#803020', .3), col, g, seg=seg)]
    if tail:
        o.append(beam((x, y - r * 1.9, z), (x, y - r * 2.7, z), r * .22, GOLD, GOLD, 1.4))
    return o


def leaf(x, y, z, r, tone=0.0, seg=6, rings=4):
    """A tree crown (green spheres become foliage in the game)."""
    r = r if isinstance(r, (tuple, list)) else (r, r * .9, r)
    return ball(x, y, z, r, mix('#2E7A4C', '#4A9A54', tone), seg=seg, rings=rings)


def bush(x, y, z, r, col, g=.75):
    return ball(x, y, z, (r, r * .85, r), mix(col, '#5A3A6A', .25), col, g, seg=6, rings=2, half=True)

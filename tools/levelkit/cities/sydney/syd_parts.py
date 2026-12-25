"""Sydney: models built from the kit's primitives.

Local frame of every model: y up, z forward, x to the LEFT when looking along
+z. Models of the harbour dressing are written straight in design metres.
"""
import math
import random

# ------------------------------------------------------------------ colours
AQUA, CORAL, BLUE, WHITE, PINK, GOLD = '#2BE4FF', '#FF6F61', '#3D7BFF', '#FFF4E6', '#FF4F9A', '#FFC45A'
PALETTE = [AQUA, CORAL, BLUE, WHITE, PINK, GOLD]
STEEL, GRANITE, SANDSTONE, DARK = '#76889A', '#C2AE92', '#D8AE78', '#141B28'
CREAM, FERRY = '#F3E7C8', '#1F6B45'
WARM, FLOOD, COOL = '#FFD08A', '#FFBE86', '#BFE6FF'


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


def cyl(x, y, z, r, h, color, e=None, g=None, top=None, seg=12, **k):
    k.update(dict(rBottom=r, rTop=top) if top is not None else dict(r=r))
    return _p('cylinder', color, e, g, pos=R3((x, y, z)), height=round(h, 3), seg=seg, **k)


def ball(x, y, z, r, color, e=None, g=None, seg=10, rings=6, **k):
    k.update(dict(radii=R3(r)) if isinstance(r, (tuple, list)) else dict(r=r))
    return _p('sphere', color, e, g, pos=R3((x, y, z)), seg=seg, rings=rings, **k)


def beam(a, b, t, color, e=None, g=None, **k):
    return _p('beam', color, e, g, **{'from': R3(a), 'to': R3(b)}, thick=round(t, 3), **k)


def gable(x, y, z, w, h, d, color, e=None, g=None, **k):
    return _p('gable', color, e, g, pos=R3((x, y, z)), size=R3((w, h, d)), **k)


def arch(x, y, z, w, h, d, ow, oh, color, e=None, g=None, **k):
    return _p('arch', color, e, g, pos=R3((x, y, z)), size=R3((w, h, d)), opening=[ow, oh], **k)


def torus(x, y, z, r, tube, color, e=None, g=None, axis='z', seg=24, sides=4, **k):
    return _p('torus', color, e, g, pos=R3((x, y, z)), r=r, tube=tube, axis=axis, seg=seg, sides=sides, **k)


def prism(pts, y0, y1, color, e=None, g=None, **k):
    return _p('prism', color, e, g, points=[R3(q) for q in pts], y0=round(y0, 3), y1=round(y1, 3), **k)


def rep(part, n, dx=0.0, dy=0.0, dz=0.0):
    if n > 1:
        part['repeat'] = dict(n=int(n), step=R3((dx, dy, dz)))
    return part


def poly(pts, t, color, e=None, g=None, **k):
    return [beam(a, b, t, color, e, g, **k) for a, b in zip(pts, pts[1:])]


def tube_arch(x, y, z, w, h, t, col, g=2.0, n=10):
    """Glowing tube round a round-headed opening w x h (w <= 2 h)."""
    r = min(w / 2, h)
    pts = [(x - w / 2, y, z)] + [(x - w / 2 * math.cos(math.pi * i / n), y + h - r + r * math.sin(math.pi * i / n), z)
                                 for i in range(n + 1)] + [(x + w / 2, y, z)]
    if h - r < .05:
        pts = pts[1:-1]
    return poly(pts, t, mix(col, '#808890', .5), col, g)


# ------------------------------------------------------------ stroke letters
GL = {
    'A': '01 0.35 .5 0 1 .35 1 1|0 .6 1 .6', 'B': '0 0 0 1 .8 1 1 .75 .75 .5 0 .5|.75 .5 .95 .25 .75 0 0 0', 'C': '1 1 0 1 0 0 1 0',
    'D': '0 0 0 1 .65 1 1 .7 1 .3 .65 0 0 0', 'E': '1 0 0 0 0 1 1 1|0 .5 .8 .5', 'F': '1 0 0 0 0 1|0 .5 .8 .5', 'G': '1 .1 1 0 0 0 0 1 1 1 1 .55 .55 .55',
    'H': '0 0 0 1|1 0 1 1|0 .5 1 .5', 'I': '.5 0 .5 1', 'J': '1 0 1 1 .3 1 0 .75', 'K': '0 0 0 1|1 0 0 .5 1 1', 'L': '0 0 0 1 1 1', 'M': '0 1 0 0 .5 .5 1 0 1 1',
    'N': '0 1 0 0 1 1 1 0', 'O': '0 0 1 0 1 1 0 1 0 0', 'P': '0 1 0 0 1 0 1 .5 0 .5', 'Q': '1 1 0 1 0 0 1 0 1 1|.6 .7 1.1 1.15', 'R': '0 1 0 0 1 0 1 .5 0 .5|.4 .5 1 1',
    'S': '1 0 0 0 0 .5 1 .5 1 1 0 1', 'T': '0 0 1 0|.5 0 .5 1', 'U': '0 0 0 1 1 1 1 0', 'V': '0 0 .5 1 1 0', 'W': '0 0 .2 1 .5 .45 .8 1 1 0', 'X': '0 0 1 1|1 0 0 1',
    'Y': '0 0 .5 .5 1 0|.5 .5 .5 1', 'Z': '0 0 1 0 0 1 1 1', "'": '.5 0 .5 .3', '1': '.2 .2 .5 0 .5 1', '2': '0 0 1 0 1 .5 0 .5 0 1 1 1', '3': '0 0 1 0 1 1 0 1|.2 .5 1 .5',
    '4': '0 0 0 .5 1 .5|1 0 1 1', '5': '1 0 0 0 0 .5 1 .5 1 1 0 1', '6': '1 0 0 0 0 1 1 1 1 .5 0 .5', ' ': ''}


def text(word, x, y, z, h, col, g=2.4, side=-1, yaw=None, gap=.95):
    """Neon lettering centred on (x, z), bottom at y. side = -1: read by the
    runner coming along +z; side = 1: read from +z; yaw (degrees) turns it to
    face (sin yaw, cos yaw) instead."""
    w, out = h * .58, []
    c, s = (side, 0.0) if yaw is None else (math.cos(math.radians(yaw)), -math.sin(math.radians(yaw)))
    for i, ch in enumerate(word):
        u0 = (i - (len(word) - 1) / 2) * h * gap - w / 2
        for st in GL[ch].replace('01 0.35', '0 1 0 .35').split('|'):
            v = [float(q) for q in st.split()]
            pts = [(u0 + a * w, y + (1 - b) * h) for a, b in zip(v[::2], v[1::2])]
            out += poly([(x + u * c, yy, z + u * s) for u, yy in pts], h * .13, col, col, g)
    return out


# ============================================================ the funfair face
def face_gate():
    """A laughing sun between two jazz-age towers; the hero runs out through
    the grin, so it laughs on both sides."""
    SKIN, EDGE, LIP = '#FFC861', '#FF9A3C', '#FF2B55'
    X, U = 9.6, 14.6                             # corner of the mouth, base of the skull
    lip = lambda x: 9.5 + 3.4 * (abs(x) / X) ** 1.8   # upper lip, corners turned up
    o = [ball(0, U, 0, (14.2, 14.4, 3.0), SKIN, EDGE, .7, seg=22, rings=8, half=True), box(0, U - 2.2, 0, 26.6, 2.2, 4.7, SKIN, EDGE, .66)]
    for e in (-1, 1):                            # jaw: narrower towards the chin
        o += [box(e * 11.6, 7.6, 0, 4.4, 5.2, 4.7, SKIN, EDGE, .62), box(e * 10.9, 3.6, 0, 4.8, 4.2, 4.65, SKIN, EDGE, .58), box(e * 10.2, 0, 0, 5.0, 3.8, 4.6, SKIN, EDGE, .54)]
    for i in range(10):
        x = -8.64 + 1.92 * i
        o.append(box(x, lip(x) + .5, 0, 1.94, U - 2.1 - lip(x) - .5, 4.6, SKIN, EDGE, .62))
    for s in (-1, 1):
        z = s * 2.55
        up = [(x, lip(x) + .55, z) for x in (-X, -7.8, -5.8, -3.6, -1.2, 1.2, 3.6, 5.8, 7.8, X)]
        o += poly(up, 1.75, LIP, LIP, 1.35)
        for e in (-1, 1):
            o += poly([(e * X, lip(X) + .9, z), (e * 9.5, 8.4, z), (e * 8.9, 4.6, z), (e * 7.9, 1.6, z), (e * 7.3, .2, z)], 1.5, LIP, LIP, 1.35)
            o.append(ball(e * (X + .5), lip(X) + 1.1, z, 1.25, LIP, LIP, 1.35, seg=10, rings=6))
            # laugh line and cheek
            o += poly([(e * 11.2, 11.6, z), (e * 12.4, 10.2, z), (e * 12.5, 8.0, z)], .55, '#E8742A', CORAL, 1.2)
            o += [ball(e * 11.3, 14.6, z * .7, (3.4, 2.9, 1.9), '#FF8A7A', CORAL, 1.0, seg=14, rings=7),
                  ball(e * 5.0, 19.6, z * .92, (3.1, 3.7, 1.0), '#FFFFFF', '#FFFFFF', 1.15, seg=16, rings=6),
                  ball(e * 4.6, 19.2, z * 1.22, (1.75, 2.1, .7), BLUE, '#1E8BFF', 1.5, seg=14, rings=6),
                  ball(e * 4.5, 19.0, z * 1.46, (.9, 1.1, .4), '#05060C', '#05060C', .1, seg=10, rings=4),
                  ball(e * 4.5 + .7, 20.1, z * 1.56, .42, '#FFFFFF', '#FFFFFF', 2.2, seg=6, rings=4)]
            arcs = lambda r, ds: [(e * (5.0 + r * .98 * math.cos(math.radians(d))), 20.6 + r * math.sin(math.radians(d)), z * .95) for d in ds]
            o += poly(arcs(4.6, (15, 48, 80, 112, 145)), .8, '#0E7FA8', AQUA, 1.7)
            o += poly([(e * 2.2, 16.9, z * 1.2), (e * 5.0, 17.5, z * 1.25), (e * 7.9, 16.9, z * 1.1)], .8, SKIN, EDGE, .9)   # laughing lower lid
            for a0, a1 in zip(arcs(4.9, (28, 58, 88, 118)), arcs(6.5, (28, 58, 88, 118))):
                o.append(beam(a0, a1, .4, BLUE, '#1E8BFF', 1.6))
        o += [box(x, lip(abs(x) - .5) - 1.95, s * 1.7, 1.78, 2.3, .9, '#FFFFFF', '#FFFFFF', 1.25) for x in (-7.4, -5.55, -3.7, -1.85, 0, 1.85, 3.7, 5.55, 7.4)]
        o += [ball(0, 15.6, z * 1.25, (1.9, 1.7, 1.5), CORAL, '#FF4A4A', 1.1, seg=14, rings=7),
              *[ball(1.15 * k, 26.3, z * .62, .5, WHITE, GOLD, 2.2, seg=6, rings=4) for k in (-2, -1, 0, 1, 2)]]
    # crown of rays
    n = 13
    for i in range(n):
        a = math.radians(14 + 152 * i / (n - 1))
        c, s, long = math.cos(a), math.sin(a), i % 2 == 0
        r1, col = (21.5 if long else 18.4), (CORAL, GOLD, AQUA, GOLD)[i % 4]
        p = lambda r: (c * r, U + s * r, 0)
        o += [beam(p(14.0), p(r1 * .86), 1.9 if long else 1.4, col, col, 1.25), beam(p(r1 * .86), p(r1), .9, col, col, 1.7),
              ball(*p(r1 + .7), .8, WHITE, WHITE, 2.4, seg=7, rings=4)]
    # towers
    for e in (-1, 1):
        x = e * 20.6
        o += [box(x, 0, 0, 7.4, 15, 7.0, '#1E6F9A', '#1C5C9C', .5), box(x, 15, 0, 6.0, 9, 5.6, '#2487AE', '#2272B4', .55), box(x, 24, 0, 4.4, 6, 4.2, '#2FA0C0', '#2A8AC8', .6),
              box(x, 30, 0, 2.6, 4, 2.6, WHITE, GOLD, .9), cyl(x, 34, 0, 1.1, 6.5, GOLD, GOLD, 1.5, top=.1, seg=8), ball(x, 41, 0, .95, WHITE, WHITE, 2.6, seg=8, rings=5),
              box(x, 14.6, 0, 8.0, .8, 7.6, WHITE, WHITE, 1.3), box(x, 23.6, 0, 6.6, .7, 6.2, WHITE, WHITE, 1.3), box(x, 29.6, 0, 5.0, .6, 4.8, WHITE, WHITE, 1.3)]
        for s in (-1, 1):
            o += [rep(box(x - 2.4, 1.2, s * 3.55, .32, 12.6, .3, CORAL, CORAL, 1.9), 4, 1.6), rep(box(x - 1.6, 16.6, s * 2.85, .3, 6.4, .3, AQUA, AQUA, 1.9), 3, 1.6),
                  rep(box(x - .9, 25, s * 2.15, .28, 4.2, .28, PINK, PINK, 1.9), 3, .9)]
    return o


# ================================================================ funfair
def big_wheel(R=23.0, H=28.5):
    """Observation wheel, disc in the x-y plane."""
    o = []
    hue = lambda t: ramp([AQUA, BLUE, PINK, CORAL, GOLD, AQUA], t % 1)
    for z in (-1.6, 1.6):
        o += [torus(0, H, z, R, .34, '#DDE8F5', WHITE, 1.0, seg=36), torus(0, H, z, R * .72, .16, AQUA, AQUA, 1.7, seg=30)]
    o += [torus(0, H, 0, R * .42, .26, CORAL, CORAL, 1.9, seg=24), ball(0, H, 0, (2.6, 2.6, 2.2), WHITE, GOLD, 1.8, seg=12, rings=6)]
    n = 18
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s, col = math.cos(a), math.sin(a), hue(i / n)
        for k in range(3):
            r0, r1 = 2 + (R - 2) * k / 3, 2 + (R - 2) * (k + 1) / 3
            o.append(beam((c * r0, H + s * r0, 0), (c * r1, H + s * r1, 0), .3, col, mix(col, WHITE, .5 - .25 * k), 1.5 + .3 * k))
        o.append(beam((c * R, H + s * R, -1.6), (c * R, H + s * R, 1.6), .22, STEEL, WHITE, .8))
        g = hue(i / n + .5)     # gondola hangs from the rim
        x, y = c * (R + .4), H + s * (R + .4) - 1.9
        o += [cyl(x, y - 1.0, 0, 1.25, 1.1, g, g, .85, seg=8), box(x, y + .1, 0, 1.9, .9, 1.9, '#FFF0C8', WARM, 1.3), cyl(x, y + 1.0, 0, 1.6, .75, g, g, 1.3, top=.2, seg=8)]
    for z in (-4.2, 4.2):
        for e in (-1, 1):
            o.append(beam((e * 11, 0, z * 1.5), (0, H, z * .5), .95, '#E8EEF6', COOL, .7))
        o += [beam((-5.6, 14, z * .98), (5.6, 14, z * .98), .5, '#E8EEF6', COOL, .7)]
    o += [box(0, 0, 0, 20, 1.2, 9, '#22304A', BLUE, .3), rep(box(-9, 1.2, 4.4, .5, .5, .3, GOLD, GOLD, 2.2), 10, 2.0), rep(box(-9, 1.2, -4.4, .5, .5, .3, GOLD, GOLD, 2.2), 10, 2.0)]
    return o


def helter_skelter(h=22.0):
    """Lighthouse slide with a neon spiral."""
    o = []
    for k in range(6):
        c = WHITE if k % 2 else CORAL
        r0, r1 = 4.2 - .32 * k, 4.2 - .32 * (k + 1)
        o.append(cyl(0, h * k / 6, 0, r0, h / 6, c, c, .62, top=r1, seg=16))
    n = 54
    pts = []
    for i in range(n + 1):
        t = i / n
        a, r = 2 * math.pi * 4.2 * t, 6.4 - 2.6 * t
        pts.append((r * math.cos(a), .8 + (h - 2.4) * t, r * math.sin(a)))
    o += poly(pts, 1.0, '#1F6C9C', BLUE, .7)
    o += poly([(x * 1.09, y + .75, z * 1.09) for x, y, z in pts], .28, AQUA, AQUA, 2.3)
    o += [cyl(0, h, 0, 3.1, .5, WHITE, WHITE, 1.2, seg=16), cyl(0, h + .5, 0, 2.1, 2.2, WARM, WARM, 1.6, seg=12), cyl(0, h + 2.7, 0, 3.0, 3.2, CORAL, CORAL, 1.0, top=.1, seg=16),
          ball(0, h + 6.3, 0, .6, GOLD, GOLD, 2.4, seg=8, rings=5)]
    return o


def carousel(r=8.5):
    o = [cyl(0, 0, 0, r, .8, '#7A2E4E', PINK, .5, seg=20), cyl(0, .8, 0, 2.2, 6.0, WHITE, GOLD, 1.0, seg=12), cyl(0, 6.4, 0, r + .4, 1.0, WHITE, GOLD, 1.3, seg=20)]
    for k in range(10):
        a = 2 * math.pi * k / 10
        col = (CORAL, WHITE)[k % 2]
        o.append(prism([(0, 0), ((r + .3) * math.cos(a), (r + .3) * math.sin(a)), ((r + .3) * math.cos(a + math.pi / 5), (r + .3) * math.sin(a + math.pi / 5))], 7.4, 7.45, col))
    o += [cyl(0, 7.4, 0, r + .4, 1.6, CORAL, CORAL, .8, top=r * .62, seg=20), cyl(0, 9.0, 0, r * .62, 2.4, WHITE, WHITE, .8, top=.4, seg=20), ball(0, 12, 0, .8, GOLD, GOLD, 2.4, seg=8, rings=5)]
    ar = lambda n, rr: dict(n=n, r=rr)
    o += [_p('box', GOLD, GOLD, 2.4, pos=[0, 6.9, .3], size=[.42, .42, .42], around=ar(24, r + .4)), _p('box', GOLD, GOLD, 1.4, pos=[0, 3.6, 0], size=[.16, 5.6, .16], around=ar(12, r - 1.6))]
    for k in range(12):
        a = 2 * math.pi * k / 12
        x, z, y = (r - 1.6) * math.cos(a), (r - 1.6) * math.sin(a), 2.4 + .7 * math.sin(k * 2.1)
        c = (WHITE, AQUA, CORAL)[k % 3]
        tx, tz = -math.sin(a), math.cos(a)
        o += [beam((x - tx * .9, y, z - tz * .9), (x + tx * .8, y, z + tz * .8), .75, c, c, .9), beam((x + tx * .7, y + .1, z + tz * .7), (x + tx * 1.2, y + 1.1, z + tz * 1.2), .42, c, c, .9),
              beam((x - tx * .7, y, z - tz * .7), (x - tx * 1.0, y - 1.1, z - tz * 1.0), .2, c, c, .9), beam((x + tx * .5, y, z + tz * .5), (x + tx * 1.0, y - 1.0, z + tz * 1.0), .2, c, c, .9)]
    return o


def coaster(at, s0, s1):
    """Wooden roller coaster beside the midway: two passes at lat -15 and -27
    with hills, a train of lit cars and bulbs on every bent. World frame."""
    import numpy as np
    pts = []
    n = 34
    for i in range(n + 1):
        t = i / n
        pts.append((s0 + (s1 - s0) * t, -17.5 - 3.0 * math.sin(t * 9), 9.5 + 5.5 * math.sin(t * 13 + .8) + 4 * math.sin(t * 5)))
    m = 8
    for i in range(1, m):
        a = math.pi * i / m
        pts.append((s1 + 9 * math.sin(a), -24 + 6.5 * math.cos(a) - 0, pts[n][2] + (17 - pts[n][2]) * i / m))
    for i in range(n + 1):
        t = 1 - i / n
        pts.append((s0 + (s1 - s0) * t, -31.5 - 2 * math.sin(t * 7), 15 + 6 * math.sin(t * 11 + 1.5)))
    w = [(*at(s, lat), y) for s, lat, y in pts]
    P = [(x, y, z) for x, z, y in w]
    o = []
    for i, (a, b) in enumerate(zip(P, P[1:])):
        d = np.array([b[0] - a[0], 0, b[2] - a[2]])
        d = d / (np.linalg.norm(d) + 1e-9)
        q = (d[2] * .75, -d[0] * .75)
        hue = ramp([AQUA, BLUE, PINK, CORAL, GOLD], i / len(P))
        for e in (-1, 1):
            o.append(beam((a[0] + q[0] * e, a[1], a[2] + q[1] * e), (b[0] + q[0] * e, b[1], b[2] + q[1] * e), .24, WHITE, hue, 2.0))
        o.append(beam((a[0], a[1] - .5, a[2]), (b[0], b[1] - .5, b[2]), .5, '#8A5A3C', CORAL, .28))
        if i % 2 == 0:       # trestle bent
            for e in (-1, 1):
                o.append(beam((a[0] + q[0] * 2.6 * e, 0, a[2] + q[1] * 2.6 * e), (a[0] + q[0] * e, a[1] - .5, a[2] + q[1] * e), .3, WHITE, '#FFE6D0', .42))
            for y in range(4, int(a[1]) - 1, 5):
                f = 2.6 - 1.6 * y / a[1]
                o.append(beam((a[0] - q[0] * f, y, a[2] - q[1] * f), (a[0] + q[0] * f, y, a[2] + q[1] * f), .22, WHITE, '#FFE6D0', .42))
            o.append(ball(a[0], a[1] + .1, a[2], .34, GOLD, GOLD, 2.4, seg=6, rings=3))
            if i + 2 < len(P):
                b2 = P[i + 2]
                if abs(b2[1] - a[1]) < 12:
                    o.append(beam((a[0], 1, a[2]), (b2[0], b2[1] - 1, b2[2]), .2, WHITE, '#FFE6D0', .35))
    for k in range(5):         # the train
        a, b = P[9 + k], P[10 + k]
        u = .25
        c = (CORAL, GOLD, AQUA, PINK, WHITE)[k]
        m0 = [a[j] + (b[j] - a[j]) * u for j in range(3)]
        m1 = [a[j] + (b[j] - a[j]) * (u + .62) for j in range(3)]
        m0[1] += .9
        m1[1] += .9
        o += [beam(m0, m1, 1.4, c, c, 1.1)]
        o += [ball(m0[0] + (m1[0] - m0[0]) * f, m0[1] + 1.1, m0[2] + (m1[2] - m0[2]) * f, .32, '#FFD9B8', WARM, .8, seg=6, rings=4) for f in (.3, .75)]
    return o


def stall(x, z, yaw, c, word=None):
    """Side-show booth: striped awning, bulbs, glowing counter. Local +z faces
    the midway."""
    s, k = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    q = lambda lx, lz: (x + lx * k + lz * s, z - lx * s + lz * k)
    o = [box(*(lambda v: (v[0], 0, v[1]))(q(0, -1.5)), 6.0, 3.4, 2.4, '#33263F', c, .28, yaw=yaw), box(*(lambda v: (v[0], .9, v[1]))(q(0, -.25)), 5.4, 1.7, .3, '#FFE0B0', WARM, 1.15, yaw=yaw),
         box(*(lambda v: (v[0], 0, v[1]))(q(0, .1)), 6.0, 1.0, .7, c, c, .55, yaw=yaw)]
    for i in range(6):
        v = q(-2.6 + 1.04 * i, .35)
        o.append(box(v[0], 3.0, v[1], 1.04, .5, 2.2, WHITE if i % 2 else c, WHITE if i % 2 else c, .75, yaw=yaw))
    a, b = q(-3, 1.45), q(3, 1.45)
    o.append(beam((a[0], 3.0, a[1]), (b[0], 3.0, b[1]), .16, GOLD, GOLD, 2.3))
    for i in range(5):           # prizes on the shelf
        v = q(-2.1 + 1.05 * i, 0)
        o.append(box(v[0], 1.4, v[1], .55, .6, .4, PALETTE[(i + int(x)) % 6], PALETTE[(i + int(x)) % 6], 1.0, yaw=yaw))
    v = q(0, .1)
    if word:
        o += text(word, v[0], 4.0, v[1], 1.25, c, 2.3, yaw=yaw)
    return o


def festoon(a, b, sag, cols, n=9, wire='#33405A'):
    """Bulbs on a sagging wire between two points."""
    pts = [tuple(a[j] + (b[j] - a[j]) * i / n - (sag * (1 - (2 * i / n - 1) ** 2) if j == 1 else 0) for j in range(3)) for i in range(n + 1)]
    return poly(pts, .07, wire) + [box(p[0], p[1] - .42, p[2], .38, .42, .38, cols[i % len(cols)], cols[i % len(cols)], 2.3) for i, p in enumerate(pts[1:-1])]


# ========================================================== Harbour Bridge
def bridge_steel(span, D, seed=3):
    """The arch between the pylons, wide deck and hangers. z = 0 at mid-span,
    y = 0 on the water, the track runs along the middle at y = D."""
    rng = random.Random(seed)
    half, X, n = span / 2 - 13.0, 14.6, 28
    LED = [AQUA, BLUE, '#7A6BFF', PINK, CORAL, GOLD, CORAL, PINK, '#7A6BFF', BLUE, AQUA]
    zs = [-half + 2 * half * i / n for i in range(n + 1)]
    f = lambda z: 1 - (z / half) ** 2
    lo = lambda z: 7.0 + 74.0 * f(z)
    up = lambda z: 43.0 + 57.0 * f(z) ** .92
    T, TE = '#7F92A8', '#7FA6D8'
    o = []
    for i in range(n + 1):
        z, col = zs[i], ramp(LED, i / n)
        for x in (-X, X):
            o.append(beam((x, lo(z), z), (x, up(z), z), 1.0, T, TE, .3))
            if i < n:
                b = zs[i + 1]
                o += [beam((x, lo(z), z), (x, lo(b), b), 2.1, T, TE, .34), beam((x, up(z), z), (x, up(b), b), 2.3, T, TE, .36)]
                # diagonals fall towards the middle
                o.append(beam((x, up(z), z), (x, lo(b), b), .85, T, TE, .28) if z < 0 else beam((x, lo(z), z), (x, up(b), b), .85, T, TE, .28))
                c2 = ramp(LED, (i + .5) / n)
                o.append(beam((x, up(z) + 1.35, z), (x, up(b) + 1.35, b), .62, c2, c2, 2.1))
                if lo(z) > D + 1 or lo(b) > D + 1:
                    o.append(beam((x, lo(z) - 1.3, z), (x, lo(b) - 1.3, b), .62, c2, c2, 2.3))
            if lo(z) > D + 3:        # hangers with a lamp at the foot
                o += [beam((x, D, z), (x, lo(z) - 1, z), .42, '#A9B9CC', COOL, .42), ball(x, D + 3.2, z, .5, WHITE, col, 2.4, seg=6, rings=4)]
        if lo(z) > D + 9.5:          # wind bracing overhead, one light bar per panel
            o += [beam((-X, lo(z), z), (X, lo(z), z), 1.0, T, TE, .3), beam((-X + 1.4, lo(z) - .75, z), (X - 1.4, lo(z) - .75, z), .42, col, col, 2.2)]
            if i < n and lo(zs[i + 1]) > D + 9.5:
                b = zs[i + 1]
                o += [beam((-X, lo(z), z), (X, lo(b), b), .5, T, TE, .25), beam((X, lo(z), z), (-X, lo(b), b), .5, T, TE, .25)]
        o.append(beam((-X, up(z), z), (X, up(z), z), .9, T, TE, .28))
        if i < n and i % 2 == 0:
            b = zs[i + 1]
            o += [beam((-X, up(z), z), (X, up(b), b), .5, T, TE, .22), beam((X, up(z), z), (-X, up(b), b), .5, T, TE, .22)]
    # wide deck: road lanes on the left (east), railway on the right (west)
    L = span + 24
    for x, w in ((15.8, 17.4), (-15.8, 17.4)):
        o += [box(x, D - 1.5, 0, w, 1.2, L, '#2A3346'), box(x * 1.545, D - 2.6, 0, .8, 3.4, L, T, TE, .3)]
    o += [rep(box(0, D - 3.4, zs[0], 49, 1.6, .7, T, TE, .18), n + 1, 0, 0, zs[1] - zs[0]),
          box(24.7, D + .8, 0, .2, .16, L, AQUA, AQUA, 1.7), box(-24.7, D + .8, 0, .2, .16, L, AQUA, AQUA, 1.7)]
    nl = int(L // 16)
    o += [rep(box(x, D - .28, -L / 2 + 6, .16, .05, 5, '#FFFFFF', WHITE, .7), nl, 0, 0, 16) for x in (10.8, 18.6)]
    # long-exposure light trails and a few cars on the road side
    for x, c, g in ((8.6, '#FF3B3B', 1.5), (9.9, '#FF3B3B', 1.5), (20.0, '#FFE9C0', 1.6), (21.3, '#FFE9C0', 1.6)):
        for k in range(9):
            z = -L / 2 + 20 + k * 63 + rng.uniform(0, 25)
            o.append(box(x, D + .35, z, .11, .1, rng.uniform(22, 40), c, c, g))
    for k in range(9):
        z, x = -L / 2 + 30 + k * 62 + rng.uniform(-10, 10), (9.2, 20.6)[k % 2]
        c = (WHITE, CORAL, '#C8D2DE', '#2F6FA8')[k % 4]
        s = 1 if x < 15 else -1
        o += [box(x, D - .1, z, 1.9, .75, 4.5, c, c, .25), box(x, D + .65, z - .2 * s, 1.6, .55, 2.3, DARK), box(x, D + .3, z + 2.3 * s, 1.6, .2, .1, WHITE, WHITE, 3),
              box(x, D + .3, z - 2.3 * s, 1.7, .2, .1, '#FF2A2A', '#FF2A2A', 2.4)]
    # railway with a passing train
    o += [box(x, D - .3, 0, .14, .16, L, '#AAB6C4', COOL, .5) for x in (-17.6, -19.2, -21.4, -23.0)]
    for k in range(5):
        z = -118 + k * 20.6
        o += [box(-18.4, D + .3, z, 2.9, 3.4, 20, '#D9E0E8', COOL, .3), box(-18.4, D + 1.7, z, 3.0, 1.1, 18.6, '#FFE9B8', WARM, 1.35), box(-18.4, D + .9, z, 3.02, .3, 20, GOLD, GOLD, 1.0)]
        o += [rep(box(-18.4, D + 1.7, z - 8.2, 3.06, 1.1, .5, '#4A5566'), 7, 0, 0, 2.7)]
    # climbers with head torches on the upper chord, two flags and beacons
    for k in range(9):
        z = -44 + k * 4.2
        y = up(z) + 1.1
        o += [box(X, y, z, .5, 1.5, .4, '#33506E', BLUE, .5), ball(X, y + 1.8, z, .3, WHITE, WHITE, 2.6, seg=6, rings=4)]
    for x, c in ((-6, BLUE), (6, CORAL)):
        y = up(0)
        o += [beam((x, y, 0), (x, y + 15, 0), .35, WHITE, WHITE, .9), box(x - 3.6, y + 10.6, 0, 7, 4.2, .15, c, c, .9)]
    o += [ball(0, up(0) + 1.6, 0, .9, '#FF4040', '#FF3030', 2.6, seg=8, rings=5)]
    return o


def pylon_pair(D, side):
    """Two granite towers either side of the deck. side = -1: the arch starts
    behind them (+z), +1: it ends in front."""
    H, G, F = 64.0, GRANITE, FLOOD
    o = [box(0, 0, 0, 35, D - 1.7, 20, '#8D8272', F, .16), arch(0, 0, -side * 10.6, 30, D - 3, 1.6, 17, 17, '#A5967F', F, .24, seg=10)]
    for e in (-1, 1):
        x = e * 23.4
        o += [box(x, 0, 0, 14.6, 9, 25, G, F, .3, top=.96), box(x, 9, 0, 13.6, D - 5, 23, G, F, .34, top=.97), box(x, D + 4, 0, 13.9, 1.1, 23.4, '#DCCBAE', F, .6),
              box(x, D + 5.1, 0, 12.6, H - D - 14.1, 21, G, F, .42, top=.93), box(x, H - 9, 0, 13.6, 1.3, 21.6, '#E6D6BA', F, .75), box(x, H - 7.7, 0, 11.4, 3.4, 18.6, G, F, .5),
              box(x, H - 4.3, 0, 9.4, 2.6, 15.4, G, F, .6, top=.94), box(x, H - 1.7, 0, 7.4, 1.7, 12, '#E6D6BA', F, .8)]
        for s in (-1, 1):
            z = s * 10.7
            o += [box(x, D + 9, z, 2.6, 12.0, .5, DARK, WARM, 1.5), box(x, D + 21, z, 3.6, .7, .8, '#E6D6BA', F, .9), box(x, 12, s * 11.9, 2.2, 9, .5, DARK, WARM, 1.0),
                  *[box(x + d, D + 6, s * 10.8, .28, 20, .3, AQUA, AQUA, 1.9) for d in (-4.4, 4.4)]]
            # doorway beside the footpath
            o.append(box(x - e * 6.4, D + .2, s * 5.4, .5, 5.4, 2.4, DARK, WARM, 1.1))
        for s in (-1, 1):
            o += [rep(box(x + s * 6.5, D + 10, -5.6, .4, 9.5, 1.4, DARK, WARM, 1.2), 3, 0, 0, 5.6)]
        o += [cyl(x, H, 0, 1.4, 1.6, WHITE, AQUA, 2.2, seg=10), cyl(x, H + 1.6, 0, .8, 110, AQUA, AQUA, .35, top=3.2, seg=8, alpha=.07)]
    # cornice bridge behind the towers is left out: the track passes between them
    return o


# ============================================================ Circular Quay
def ferry(x, z, yaw, L=46.0, name=True):
    """Green and cream double-ended harbour ferry."""
    s, k = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    q = lambda u, v: (x + v * s + u * k, z + v * k - u * s)
    hull = lambda w, l: [q(u, v) for u, v in ((0, l / 2), (w * .3, l * .44), (w / 2, l * .3), (w / 2, -l * .3), (w * .3, -l * .44), (0, -l / 2), (-w * .3, -l * .44), (-w / 2, -l * .3),
                                              (-w / 2, l * .3), (-w * .3, l * .44))]
    b = lambda u, y, v, w, h, d, c, e=None, g=None: box(*(lambda p: (p[0], y, p[1]))(q(u, v)), w, h, d, c, e, g, yaw=yaw)
    G = '#23905A'
    o = [prism(hull(10.2, L), 0, 2.3, FERRY, '#1C7A4A', .55), prism(hull(10.7, L * 1.01), 2.3, 2.75, WHITE, WHITE, .9),
         b(0, 2.75, 0, 9.4, 2.7, L * .8, CREAM, WARM, .5), b(0, 3.5, 0, 9.55, 1.15, L * .76, '#FFE9B0', WARM, 1.4), prism(hull(10.6, L * .92), 5.45, 5.8, G, '#2FC07A', .8),
         b(0, 5.8, 0, 8.2, 2.5, L * .56, CREAM, WARM, .5), b(0, 6.4, 0, 8.35, 1.05, L * .52, '#FFE9B0', WARM, 1.4), b(0, 8.3, 0, 9.2, .35, L * .62, G, '#2FC07A', .8)]
    for e in (-1, 1):
        o += [b(0, 8.6, e * L * .24, 3.4, 2.3, 3.4, CREAM, WARM, .55), b(0, 9.4, e * L * .24, 3.6, .95, 3.6, DARK, COOL, .8), b(0, 10.9, e * L * .24, 4.2, .3, 4.2, G, '#2FC07A', .9)]
        p = q(0, e * L * .24)
        o += [beam((p[0], 11, p[1]), (p[0], 14.5, p[1]), .18, WHITE, WHITE, .8), ball(p[0], 14.7, p[1], .32, WHITE, WHITE, 2.6, seg=6, rings=4)]
    f = q(0, 0)
    o += [cyl(f[0], 8.6, f[1], 1.5, 4.2, FERRY, '#1C7A4A', .6, seg=10), cyl(f[0], 11.4, f[1], 1.58, .8, GOLD, GOLD, 1.4, seg=10)]
    for v in range(-3, 4):   # window mullions
        o += [b(0, 3.5, v * L * .1, 9.6, 1.15, .35, CREAM), b(0, 6.4, v * L * .07, 8.4, 1.05, .3, CREAM)]
    a, c = q(0, L * .24), q(0, -L * .24)
    o += festoon((a[0], 14.6, a[1]), (c[0], 14.6, c[1]), 1.6, [WHITE, GOLD], 8)
    return o


def wharf(x, z0, z1, num, col, yaw=6.0):
    """Finger wharf with a green-roofed shed and its number in neon."""
    L, zc = z1 - z0, (z0 + z1) / 2
    t = -math.tan(math.radians(yaw))
    X = lambda z: x + (z - zc) * t
    o = [box(x, 0, zc, 15, .9, L, '#3A4256', yaw=-yaw), box(x, .9, zc + 4, 10, 4.2, L * .78, CREAM, WARM, .4, yaw=-yaw), box(x, 1.9, zc + 4, 10.2, 1.9, L * .74, '#FFE4A8', WARM, 1.15, yaw=-yaw),
         gable(x, 5.1, zc + 4, 13.5, 2.6, L * .84, FERRY, '#2FC07A', .4, yaw=-yaw), box(X(zc + 4), 7.6, zc + 4, .3, .22, L * .84, AQUA, AQUA, 2.0, yaw=-yaw)]
    for e in (-1, 1):
        o.append(rep(box(X(z0 + 4) + e * 7, .9, z0 + 4, .22, 2.6, .22, '#D8E2EC', WHITE, 1.2), int(L // 9), t * 9, 0, 9))
    zf = z1 - L * .02
    o += [box(X(zf), 5.2, zf, 9, 3.6, .6, '#173A58', BLUE, .5, yaw=-yaw), torus(X(zf), 10.6, zf, 2.2, .24, col, col, 2.2, seg=18), cyl(X(zf), 8.3, zf - .4, .3, .4, STEEL)]
    o += text(str(num), X(zf), 9.5, zf + .1, 2.2, col, 2.6, yaw=-yaw) + text('WHARF', X(zf + .42), 6.1, zf + .42, 1.5, WHITE, 1.6, yaw=-yaw)
    return o


def station_hall(L=26.0):
    """The elevated station: a glazed vault over the track, on the deck."""
    o = []
    n = 5
    for i in range(n):
        z = -L / 2 + L * i / (n - 1)
        o += tube_arch(0, 0, z, 18.6, 12.4, .7, ramp([AQUA, WHITE, CORAL], i / (n - 1)), 1.7, 12)
        o += [box(e * 9.3, 0, z, 1.1, 1.6, 1.1, SANDSTONE, FLOOD, .6) for e in (-1, 1)]
    for a in (22, 45, 68, 90, 112, 135, 158):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        o.append(box(9.3 * c, 3.1 + 9.3 * s - .15, 0, .3, .3, L, '#C9D6E4', COOL, .7))
    for z, side in ((-L / 2 - .6, -1), (L / 2 + .6, 1)):
        o += [box(0, 13.3, z, 25, 3.0, .7, '#123A66', BLUE, .6), box(0, 13.1, z, 25.6, .24, .9, WHITE, WHITE, 1.8), box(0, 16.3, z, 25.6, .24, .9, WHITE, WHITE, 1.8)]
        o += text('CIRCULAR QUAY', 0, 13.9, z + side * .5, 1.75, WHITE, 2.3, side=side)
        o += [cyl(0, 16.5, z, .5, 1.0, STEEL), ball(0, 18.9, z, (1.9, 1.9, .6), '#FFFDF2', '#FFF6DC', 1.5, seg=16, rings=6), torus(0, 18.9, z, 2.0, .24, GOLD, GOLD, 1.9, seg=20),
              beam((0, 18.9, z + side * .7), (0, 20.2, z + side * .7), .2, DARK), beam((0, 18.9, z + side * .7), (side * .9, 18.3, z + side * .7), .22, DARK)]
    return o


def liner(x, z, yaw, L=230.0):
    """Cruise liner alongside: navy hull, white decks, coral funnel."""
    s, k = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    q = lambda u, v: (x + v * s + u * k, z + v * k - u * s)
    b = lambda u, y, v, w, h, d, c, e=None, g=None, **kw: box(*(lambda p: (p[0], y, p[1]))(q(u, v)), w, h, d, c, e, g, yaw=yaw, **kw)
    H = L / 2
    hull = lambda w, f: [q(u, v) for u, v in ((0, H * f), (w * .28, H * .84), (w / 2, H * .6), (w / 2, -H * .92), (w * .36, -H), (-w * .36, -H), (-w / 2, -H * .92), (-w / 2, H * .6), (-w * .28, H * .84))]
    o = [prism(hull(26, .96), 0, 6, '#16305E', '#1B4A9A', .5), prism(hull(28, 1.0), 6, 12, '#16305E', '#1B4A9A', .5), prism(hull(28.4, 1.005), 12, 12.8, WHITE, WHITE, 1.1)]
    y = 12.8
    for i in range(7):
        l, w = L * (.80 - .035 * i), 26 - .5 * i
        o += [b(0, y, -6, w, 2.9, l, '#E9EEF5', COOL, .34), b(0, y + .75, -6, w + .25, 1.15, l * .97, '#FFE3A6', WARM, 1.1 if i % 2 else 1.35)]
        m = int(l // 7)
        st = l * .95 / m
        p = q(0, -6 - l * .475)
        o.append(rep(box(p[0], y + .75, p[1], w + .4, 1.15, 1.2, '#E9EEF5', COOL, .25, yaw=yaw), m + 1, st * s, 0, st * k))
        y += 2.9
    o += [b(0, y, L * .2, 24, 3.2, 14, '#E9EEF5', COOL, .5), b(0, y + 1, L * .2 + .3, 24.4, 1.3, 14, DARK, COOL, 1.0), b(0, y, -L * .2, 9, 10, 15, CORAL, CORAL, .8, top=.8),
          b(0, y + 7, -L * .2, 8.2, 1.2, 14, WHITE, WHITE, 1.4), b(0, y, -L * .02, 14, .6, 34, AQUA, AQUA, 1.3)]
    m, bow, st = q(0, L * .2), q(0, H * .97), q(0, -H * .97)
    o += [beam((m[0], y, m[1]), (m[0], y + 17, m[1]), .6, WHITE, WHITE, .9)]
    f = q(0, -L * .2)
    o += festoon((bow[0], 13, bow[1]), (m[0], y + 17, m[1]), 5, [WHITE, GOLD, WHITE, AQUA], 14) + festoon((m[0], y + 17, m[1]), (f[0], y + 10, f[1]), 6, [WHITE, GOLD, WHITE, AQUA], 14) + \
        festoon((f[0], y + 10, f[1]), (st[0], 13, st[1]), 5, [WHITE, GOLD, WHITE, AQUA], 12)
    return o


def sailboat(x, z, yaw, h, col):
    s, k = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    q = lambda u: (x + u * s, z + u * k)
    a, b, m, f = q(-h * .3), q(h * .34), q(-h * .1), q(h * .14)
    return [beam((a[0], .5, a[1]), (b[0], .8, b[1]), h * .11, '#EDF2F8', WHITE, .8), beam((q(.02 * h)[0], .5, q(.02 * h)[1]), (q(.02 * h)[0], h * 1.03, q(.02 * h)[1]), h * .018, WHITE, WHITE, .9),
            gable(m[0], h * .12, m[1], h * .3, h * .86, .14, col, col, .85, yaw=yaw + 90), gable(f[0], h * .12, f[1], h * .22, h * .62, .14, WHITE, WHITE, .8, yaw=yaw + 90),
            ball(q(.02 * h)[0], h * 1.05, q(.02 * h)[1], .3, WHITE, WHITE, 2.8, seg=6, rings=3)]


def jelly(x, z, y, r, col, n=7):
    """Floating jellyfish lantern."""
    o = [ball(x, y, z, (r, r * .95, r), col, col, .95, seg=12, rings=4, half=True), torus(x, y, z, r, r * .12, WHITE, mix(col, WHITE, .55), 2.0, axis='y', seg=12)]
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        l = y * (.75 + .25 * math.sin(i * 2.4))
        o += poly([(x + c * r * .8, y, z + s * r * .8), (x + c * r * 1.0, y - l * .45, z + s * r * .95), (x + c * r * .65, y - l, z + s * r * .7)], r * .09, col, mix(col, WHITE, .3), 1.5)
    return o


# ============================================================== The Rocks
def light_tunnel(at, y, s0, s1, step=8.5):
    """Tunnel of light along the street: hoops in slowly shifting colours."""
    o = []
    n = int((s1 - s0) // step)
    cols = [AQUA, BLUE, '#8A6BFF', PINK, CORAL, GOLD, CORAL, PINK, BLUE, AQUA]
    prev = None
    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / n
        col, w, h, m = ramp(cols, i / n), 8.6, 10.6, 12
        ring = [(-w, 0.0), (-w, h - w * .8)] + [(-w * math.cos(math.pi * j / m), h - w * .8 + w * .8 * math.sin(math.pi * j / m)) for j in range(1, m)] + [(w, h - w * .8), (w, 0.0)]
        P = [(lambda v: (v[0], y(s) + q, v[1]))(at(s, u)) for u, q in ring]
        o += poly(P, .34, mix(col, WHITE, .3), col, 2.3)
        if prev:
            for j in range(2, len(P) - 2):
                if j % 2 == 0:
                    a, b = prev[j], P[j]
                    for f in (.25, .5, .75):
                        o.append(box(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f, .24, .24, .24, WHITE, mix(col, WHITE, .5), 2.4))
        prev = P
    return o


def fig(x, z, h, u):
    """Moreton Bay fig: buttressed trunk, wide crown, uplight."""
    r = h * .1
    o = [cyl(x, 0, z, r * 1.2, h * .5, '#7A6250', CORAL, .25, top=r * .7, seg=8)]
    for i in range(7):
        a = 2 * math.pi * (i + u) / 7
        c, s = math.cos(a), math.sin(a)
        o += [beam((x + c * r * 2.5, 0, z + s * r * 2.5), (x + c * r * .5, h * .24, z + s * r * .5), r * .42, '#7A6250', CORAL, .3),
              beam((x + c * r * .3, h * .4, z + s * r * .3), (x + c * h * .34, h * .68, z + s * h * .34), r * .45, '#6A5444', CORAL, .2)]
        rr = h * (.27 + .05 * math.sin(i * 2.3 + u * 6))
        o.append(ball(x + c * h * .36, h * (.74 + .06 * math.sin(i * 1.7)), z + s * h * .36, (rr, rr * .66, rr), '#2E8A56', seg=7, rings=4))
        if i % 2 == 0:           # roosting bats
            o += [ball(x + c * h * (.44 + .05 * j), h * .5, z + s * h * (.44 + .05 * j), (.24, .62, .24), '#0B0A12', '#2A1838', .3, seg=5, rings=4) for j in range(2)]
    o += [ball(x, h * .9, z, (h * .34, h * .22, h * .34), '#37A066', seg=9, rings=5), cyl(x, .1, z, r * 3.4, .12, AQUA, AQUA, .9, seg=12)]
    return o


def bat(x, y, z, yaw, s, flap=.35):
    """Fruit bat silhouette, wings spread across its flight direction."""
    si, co = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    q = lambda u, v, w=0.0: (x + u * s * co + w * s * si, y + v * s, z - u * s * si + w * s * co)
    C, E, G = '#05060E', '#0A0E22', .5
    o = [ball(x, y, z, (.34 * s, .42 * s, .34 * s), C, E, G, seg=6, rings=4), ball(*q(0, .42, .25), .22 * s, C, E, G, seg=5, rings=3),
         beam(q(-.12, .55, .25), q(-.2, .86, .25), .1 * s, C, E, G), beam(q(.12, .55, .25), q(.2, .86, .25), .1 * s, C, E, G)]
    for e in (-1, 1):
        a, b, c = q(e * .2, .2), q(e * 1.3, .2 + 1.6 * flap), q(e * 2.9, .1 + .3 * flap)
        o += [beam(a, b, .34 * s, C, E, G), beam(b, c, .24 * s, C, E, G), beam(q(e * .3, -.05), q(e * 1.4, .75 * flap), .44 * s, C, E, G),
              beam(q(e * 1.2, .25 + flap), q(e * 1.75, -.35), .3 * s, C, E, G), beam(q(e * 1.8, .1 + flap), q(e * 2.35, -.25), .26 * s, C, E, G)]
    return o


# ============================================================ Sydney needle
def needle():
    """Observation tower: slim shaft in a net of cables, golden turret."""
    o = [cyl(0, 0, 0, 9, 34, '#8A93A6', COOL, .25, seg=12), cyl(0, 34, 0, 3.2, 192, '#E8DCC0', WARM, .75, seg=12)]
    rb, rt, y0, y1, n = 10.5, 7.5, 34, 219, 14
    for k in range(n):
        a = 2 * math.pi * k / n
        for d in (-1, 1):
            b = a + d * 1.9
            pts = [((rb + (rt - rb) * t) * math.cos(a + (b - a) * t), y0 + (y1 - y0) * t, (rb + (rt - rb) * t) * math.sin(a + (b - a) * t)) for t in (0, .33, .67, 1)]
            o += poly([(p[0] * (1 if i in (0, 3) else .8), p[1], p[2] * (1 if i in (0, 3) else .8)) for i, p in enumerate(pts)], .42, '#CFE0F5', AQUA, .9)
    T = [(219, 7.5, 13.5, 9, '#C98A2E', GOLD, .9), (228, 14.6, 15.4, 3.2, '#FFE9A8', '#FFE08A', 2.0), (231.2, 15.6, 15.6, 5.2, '#D89A34', '#FFB43C', 1.05), (236.4, 15.2, 14.8, 3.0, '#FFE9A8', '#FFE08A', 2.0),
         (239.4, 14.9, 12.6, 5.0, '#D89A34', '#FFB43C', 1.05), (244.4, 9.6, 9.0, 3.4, '#FFE9A8', '#FFE08A', 1.9), (247.8, 9.2, 6.2, 5.6, '#D89A34', '#FFB43C', 1.0), (253.4, 4.2, 3.4, 9, '#E8EEF6', COOL, .9)]
    o += [cyl(0, y, 0, a, h, c, e, g, top=b, seg=18) for y, a, b, h, c, e, g in T]
    o += [torus(0, 227.8, 0, 15.2, .5, CORAL, CORAL, 2.2, axis='y', seg=24), torus(0, 244.4, 0, 13.0, .45, CORAL, CORAL, 2.2, axis='y', seg=24),
          cyl(0, 262, 0, 1.5, 28, '#E8EEF6', COOL, 1.0, top=.9, seg=8), cyl(0, 290, 0, .8, 19, '#E8EEF6', COOL, 1.0, top=.2, seg=6),
          ball(0, 309, 0, 1.6, '#FF4040', '#FF3030', 2.8, seg=8, rings=5), ball(0, 276, 0, 1.9, '#FF4040', '#FF3030', 2.4, seg=8, rings=5)]
    return o


# ============================================================= Opera House
def _shell(cx, cz, y0, head, H, hue, w=.43, back=.72, rise=.20, tip=.46, R=1.34, n=18, m=6, glass=GOLD, tilt=0.0):
    """One sail: two spherical triangles that meet in a pointed ridge. Ribs fan
    from the foot of each half to the ridge, as in the real concrete vault.
    head = direction the mouth faces (degrees, 0 = north), H = height."""
    a = math.radians(head)
    f, l = (math.sin(a), -math.cos(a)), (-math.cos(a), -math.sin(a))
    P = lambda u, v, y: (cx + (f[0] * u + l[0] * v) * H, y0 + y * H, cz + (f[1] * u + l[1] * v) * H)
    T, B = (tip, 1.0), (-back, rise)
    mx, my = (T[0] + B[0]) / 2, (T[1] + B[1]) / 2
    dx, dy = T[0] - B[0], T[1] - B[1]
    c = math.hypot(dx, dy) / 2
    nx, ny = dy / (2 * c), -dx / (2 * c)

    def solve(r):
        q = math.sqrt(max(0, r * r - c * c))
        cu, cy, cv = mx + nx * q, my + ny * q, -math.sqrt(max(0, R * R - r * r))
        return cu, cy, cv, cu ** 2 + (w - cv) ** 2 + cy ** 2 - R * R
    lo, hi = c * 1.0001, R * .99999
    flo = solve(lo)[3]
    if flo * solve(hi)[3] > 0:
        raise ValueError(f'no sphere for shell H={H}')
    for _ in range(60):
        r = (lo + hi) / 2
        if solve(r)[3] * flo > 0:
            lo = r
        else:
            hi = r
    cu, cy, cv, _ = solve(r)
    C = (cu, cv, cy)
    a0, a1 = math.atan2(T[1] - cy, T[0] - cu), math.atan2(B[1] - cy, B[0] - cu)
    if a1 < a0:
        a1 += 2 * math.pi
    foot = (0 - C[0], w - C[1], 0 - C[2])

    def rib(k, t):
        g = a0 + (a1 - a0) * k
        q = (r * math.cos(g), -cv, r * math.sin(g))
        om = math.acos(max(-1, min(1, sum(i * j for i, j in zip(foot, q)) / (R * R))))
        s0, s1 = math.sin((1 - t) * om) / math.sin(om), math.sin(t * om) / math.sin(om)
        return tuple(C[i] + s0 * foot[i] + s1 * q[i] for i in range(3))
    o = []
    for sd in (1, -1):
        for i in range(n + 1):
            k = i / n
            for j in range(m):
                t0, t1 = j / m, (j + 1) / m
                p, q, p2 = rib(k, t0), rib(k, t1), rib(k + (1 / n if k < 1 else -1 / n), t1)
                th = max(.018, math.dist(q, p2) * 1.12) * H
                e = hue(k, (t0 + t1) / 2)
                o.append(beam(P(p[0], sd * p[1], p[2]), P(q[0], sd * q[1], q[2]), th, '#F4F1EA', e, .93))
        rim = [rib(0, j / 8) for j in range(9)]
        o += poly([P(p[0] + .008, sd * p[1], p[2]) for p in rim], .02 * H, WHITE, WHITE, 1.9)
    ridge = [(cu + (r + .012) * math.cos(a0 + (a1 - a0) * i / 10), 0, cy + (r + .012) * math.sin(a0 + (a1 - a0) * i / 10)) for i in range(11)]
    o += poly([P(*p) for p in ridge], .018 * H, WHITE, WHITE, 1.7)
    # glass walls in the mouth and a louvred wall at the back
    for k, du, col, g, nb in ((0, -.07, glass, 1.0, 9), (1, .05, '#C9A27A', .5, 5)):
        ys = max(rib(k, 1)[2], .05)
        for b in range(nb):
            y = ys * (b + .5) / nb * .94
            t0, t1 = 0.0, 1.0
            for _ in range(24):
                t = (t0 + t1) / 2
                if rib(k, t)[2] < y:
                    t0 = t
                else:
                    t1 = t
            p = rib(k, t0)
            if p[1] > .03:
                o.append(beam(P(p[0] + du, p[1] * .97, y), P(p[0] + du, -p[1] * .97, y), ys / nb * .9 * H, '#5A3C20', mix(col, CORAL, b / nb * .5), g * (1 - .4 * b / nb)))
    return o


def opera_house(poly_xz, steps):
    """Podium on the OSM outline and ten sails in light-festival colours.
    Frame: metres east (x) / south (z) of the building's centre."""
    PINKG = '#D9A48E'
    c = (sum(p[0] for p in poly_xz) / len(poly_xz), sum(p[1] for p in poly_xz) / len(poly_xz))
    sc = lambda k: [(c[0] + (x - c[0]) * k, c[1] + (z - c[1]) * k) for x, z in poly_xz]
    o = [prism(sc(1.06), 0, 2.2, '#A98474', CORAL, .22), prism(sc(1.0), 2.2, 9.2, PINKG, CORAL, .3), prism(sc(1.004), 4.6, 6.0, '#FFE1A8', WARM, 1.15), prism(sc(1.012), 9.2, 9.9, '#F3D8C4', FLOOD, .8),
         prism(sc(.93), 9.9, 11.6, PINKG, CORAL, .32), prism(sc(1.013), 8.7, 9.0, AQUA, AQUA, 1.5)]
    # monumental steps down to the forecourt
    (ax, az), (bx, bz) = steps
    L = math.hypot(bx - ax, bz - az)
    t = ((bx - ax) / L, (bz - az) / L)
    out = (-t[1], t[0])
    yaw = math.degrees(math.atan2(-t[1], t[0]))
    mx, mz = (ax + bx) / 2, (az + bz) / 2
    for i in range(9):
        d = 1.4 + i * 2.6
        o.append(box(mx + out[0] * d, 0, mz + out[1] * d, L * .94, 8.6 - i * .95, 2.7, PINKG, CORAL, .26 + .02 * i, yaw=yaw))
        o.append(box(mx + out[0] * (d + 1.36), 8.5 - i * .95, mz + out[1] * (d + 1.36), L * .94, .12, .14, GOLD, GOLD, 1.3, yaw=yaw))
    Y = 11.0
    # light show: white sails washed with a different colour each
    def wash(a, b, cc):
        def hue(k, t):
            v = .5 + .5 * math.sin(k * 5.2 + t * 3.4)
            edge = max(0.0, (t - .15)) * .9
            base = mix(a, b, .15 + .85 * k)
            return mix(mix(base, cc, v * .35), '#FFFFFF', .10 + .26 * edge + .10 * v)
        return hue
    c1, c2 = (-47, 72), 9.5            # concert hall: south end of the axis, heading
    o1, o2 = (2, 70), 19.0             # opera theatre
    q = lambda b, h, a: (b[0] + math.sin(math.radians(h)) * a, b[1] - math.cos(math.radians(h)) * a)
    I = dict(coral=wash('#FF7F6E', '#FF4F8E', '#FFD2A0'), aqua=wash('#33E0FF', '#2F8CFF', '#C8FFF4'), blue=wash('#5A8BFF', '#8A5CFF', '#38E2FF'), rose=wash('#FF9A86', '#FF5F7A', '#FFE0C0'))
    for b, h, k, hs in ((c1, c2, 1.0, ('rose', 'aqua', 'blue', 'coral')), (o1, o2, .84, ('coral', 'blue', 'rose', 'aqua'))):
        for a, H, d, name in ((26, 37, 180, hs[0]), (63, 55, 0, hs[1]), (93, 42, 0, hs[2]), (116, 28, 0, hs[3])):
            o += _shell(*q(b, h, a * k), Y, h + d, H * k, I[name], n=17 if H > 40 else (14 if H > 30 else 11), m=5 if H > 30 else 4)
    r0 = (-55, 68)                     # restaurant
    o += _shell(*q(r0, 12, 0), 9.9, 192, 17, I['aqua'], n=9, m=4) + _shell(*q(r0, 12, 12), 9.9, 12, 14, I['rose'], n=9, m=4)
    return o


# ================================================================ vehicles
def wheels(w, zs, r=.36):
    o = []
    for z in zs:
        for e in (-1, 1):
            o += [torus(e * (w / 2 - .1), r, z, r * .72, r * .34, '#10131A', axis='x', seg=10, sides=4), ball(e * (w / 2 - .06), r, z, (.1, r * .5, r * .5), '#C6D0DC', seg=8, rings=4)]
    return o


def lamps(w, y, zf, zr, s=.36):
    o = []
    for e in (-1, 1):
        o += [box(e * (w / 2 - .32), y, zf, s, .2, .08, WHITE, '#FFF4DA', 3), box(e * (w / 2 - .3), y + .04, zr, s, .2, .08, '#FF2A2A', '#FF2A2A', 2.8)]
    return o


def taxi():
    C, k = '#F2F5F8', ('#CFE0F5', .32)
    o = [box(0, .32, 0, 1.9, .62, 4.8, C, *k), box(0, .92, 1.55, 1.8, .16, 1.6, C, *k), box(0, .92, -1.85, 1.8, .16, 1.1, C, *k), box(0, .98, -.25, 1.72, .58, 2.7, DARK, COOL, .1, top=.84),
         box(0, 1.54, -.25, 1.46, .08, 2.2, C, *k), box(0, .5, 0, 1.94, .16, 4.5, '#FF8A1E', '#FF8A1E', 1.3), box(0, 1.62, -.2, 1.0, .3, .34, '#FFF0B0', '#FFD24A', 2.8), box(0, 1.62, -.2, 1.12, .12, .26, DARK),
         box(0, .7, -2.42, .95, .2, .05, '#FFF6D8', WHITE, .9)]
    return o + lamps(1.9, .66, 2.4, -2.42) + wheels(1.9, (1.5, -1.5))


def bus():
    """The back half of a bendy bus: blue and white, bellows in the middle."""
    B, k = '#1E8FD8', ('#1C7FD0', .5)
    o = [box(0, .35, 0, 2.5, 2.75, 9.9, B, *k), box(0, 3.1, 0, 2.3, .2, 9.6, WHITE, COOL, .5), box(0, 1.5, 0, 2.54, 1.05, 9.3, '#0E1622', '#FFE2A8', .75), box(0, 1.2, 0, 2.56, .14, 9.9, WHITE, WHITE, 1.3),
         box(0, .8, 0, 2.56, .16, 9.9, CORAL, CORAL, 1.4)]
    o += [rep(box(0, .5, .5, 2.62, 2.7, .16, '#1B222E', '#3A4658', .25), 5, 0, 0, .3)]
    for z, e in ((4.98, 1), (-4.98, -1)):
        o += [box(0, 1.35, z, 2.2, 1.2, .06, '#0E1622', COOL if e > 0 else WARM, .6), box(0, 2.62, z, 1.9, .4, .08, '#201408', '#FFA81E', 1.9)]
    return o + lamps(2.5, .7, 4.99, -4.99, .44) + wheels(2.5, (3.4, -2.4, -3.6), .48)


def board(x, y, z, l, c):
    return [ball(x, y, z, (.29, .07, l / 2), c, c, .8, seg=10, rings=4), box(x, y + .06, z, .05, .03, l * .9, WHITE, WHITE, 1.4), box(x, y - .24, z - l * .4, .04, .2, .22, DARK)]


def surf_van():
    A, B2 = '#FF6F61', '#FFF1DA'
    o = [box(0, .35, 0, 1.96, .85, 4.5, A, A, .42, top=.98), box(0, 1.2, -.1, 1.9, .82, 4.2, B2, WARM, .42, top=.9), box(0, 1.98, -.1, 1.66, .1, 3.7, B2, WARM, .5),
         box(0, 1.16, 0, 1.98, .08, 4.5, WHITE, WHITE, 1.5)]
    for e in (-1, 1):
        o.append(rep(box(e * .93, 1.32, -1.6, .06, .5, .82, '#0E1622', '#FFE2A8', .75), 4, 0, 0, 1.02))
        o += [ball(e * .66, .84, 2.25, (.2, .2, .08), WHITE, '#FFF4DA', 2.8, seg=10, rings=4), box(e * .8, .62, -2.27, .26, .36, .06, '#FF2A2A', '#FF2A2A', 2.8)]
    o += [box(0, 1.3, 2.0, 1.6, .56, .1, '#0E1622', COOL, .5), box(0, 1.32, -2.16, 1.5, .5, .1, '#0E1622', '#FFE2A8', .75), box(0, .42, -2.3, 1.9, .16, .14, '#DDE5EE', COOL, .5),
          box(0, .42, 2.28, 1.9, .16, .14, '#DDE5EE', COOL, .5)]
    o += [rep(box(0, 2.08, -1.4, 1.7, .08, .08, STEEL), 2, 0, 0, 2.6)]
    o += board(-.52, 2.28, -.05, 3.7, AQUA) + board(0, 2.42, .1, 3.9, GOLD) + board(.52, 2.28, -.1, 3.5, PINK)
    return o + wheels(1.96, (1.4, -1.4), .36)


def ute():
    """Ute with an esky, a kelpie and party lights in the tray."""
    A, k = '#19B8C9', ('#12A5BE', .45)
    o = [box(0, .4, 0, 1.92, .6, 5.0, A, *k), box(0, 1.0, 1.75, 1.8, .14, 1.4, A, *k), box(0, 1.0, .35, 1.74, .68, 1.7, '#0E1622', COOL, .15, top=.86), box(0, 1.66, .35, 1.5, .08, 1.4, A, *k),
         box(0, .98, -1.55, 1.6, .08, 1.8, DARK), box(.42, 1.05, -1.2, .7, .46, .5, CORAL, CORAL, .8), box(.42, 1.5, -1.2, .74, .1, .54, WHITE, WHITE, 1.0)]
    o += [box(e * .92, .98, -1.6, .1, .34, 1.9, A, *k) for e in (-1, 1)] + [box(0, .98, -2.46, 1.9, .3, .08, A, *k)]
    o += [ball(-.35, 1.32, -1.5, (.17, .26, .3), '#A8562E', CORAL, .4, seg=7, rings=4), ball(-.35, 1.68, -1.66, .17, '#A8562E', CORAL, .5, seg=7, rings=4), box(-.45, 1.8, -1.62, .07, .16, .07, '#4A2414'),
          box(-.25, 1.8, -1.62, .07, .16, .07, '#4A2414'), beam((-.35, 1.62, -1.8), (-.35, 1.58, -1.95), .1, DARK)]
    o += [beam((e * .8, 1.3, -.6), (e * .8, 2.0, -.5), .08, STEEL) for e in (-1, 1)] + [beam((-.8, 2.0, -.5), (.8, 2.0, -.5), .1, STEEL), rep(box(-.6, 2.02, -.5, .22, .18, .14, WHITE, GOLD, 2.6), 4, .4)]
    return o + lamps(1.92, .72, 2.5, -2.52) + wheels(1.92, (1.6, -1.55), .4)


def metro(L=14.0, H=3.2):
    """Driverless-looking metro car, flat roof exactly at H."""
    W, C, k = 2.8, '#DCE6F0', (COOL, .3)
    o = [box(0, .62, 0, W, 2.36, L - .5, C, *k), box(0, 2.98, 0, W - .1, H - 2.98, L - .2, '#8FA0B4', COOL, .1), box(0, .2, 0, W - .5, .5, L - 1.2, '#161C28'),
         box(0, 1.16, 0, W + .05, .3, L - .48, '#12B5C9', AQUA, 1.1), box(0, .72, 0, W + .05, .12, L - .48, CORAL, CORAL, 1.5), box(0, 2.84, 0, W + .05, .1, L - .48, AQUA, AQUA, 2.0)]
    for e in (-1, 1):
        o += [box(e * W / 2, 1.68, 0, .08, .92, L - 1.2, '#0B111B', '#CFEAFF', .85), rep(box(e * W / 2, .8, -4.1, .12, 1.98, 1.3, '#F4F8FC', WHITE, .5), 3, 0, 0, 4.1),
              rep(box(e * (W / 2 + .03), 1.62, -4.1, .1, .95, .9, '#0B111B', '#CFEAFF', .85), 3, 0, 0, 4.1)]
        o += [box(e * .95, .18, z, .3, .5, 2.0, '#0D1119') for z in (-4.4, 4.4)]
    for s in (-1, 1):
        z = s * (L / 2 - .13)
        o += [box(0, .5, z, W - .16, 2.5, .3, '#F2F6FA', *k), box(0, 1.35, z + s * .14, W - .5, 1.35, .1, '#0B111B', BLUE, .5), box(0, 2.52, z + s * .2, 1.5, .26, .06, '#1A1206', GOLD, 1.9),
              box(0, .5, z + s * .16, W - .3, .2, .1, AQUA if s > 0 else '#FF2A2A', AQUA if s > 0 else '#FF2A2A', 2.2)]
        c = (WHITE, 3) if s > 0 else ('#FF2A2A', 2.8)
        o += [box(e * 1.05, .92, z + s * .18, .4, .3, .1, c[0], c[0], c[1]) for e in (-1, 1)]
    return o


# ======================================================== roller and swinger
def beach_ball(R=1.2):
    """Striped beach ball: white with coral, aqua and yellow gores."""
    o = [ball(0, 0, 0, R * .925, '#FFFFFF', '#FFF6EA', .85, seg=18, rings=10)]
    n, m0, d = 6, 3, 22.0                      # segments, strips and strip width (degrees)
    st = 150.0 / n
    for g, col in enumerate((CORAL, '#18C8F0', '#FFC21E')):
        for j in range(m0):
            lo = math.radians(120 * g + (j - (m0 - 1) / 2) * d)
            for i in range(n):
                l0, l1 = math.radians(-75 + st * i), math.radians(-75 + st * (i + 1))
                w = 2 * R * math.sin(math.radians(d / 2)) * max(.42, math.cos((l0 + l1) / 2)) * 1.16
                rr = R - w / 2                 # outer face flush with the ball
                a, b = [(rr * math.cos(v), rr * math.sin(v)) for v in (l0, l1)]
                k = R / rr                     # stretch so that the outer edges meet
                c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                a, b = [(c[0] + (q[0] - c[0]) * k, c[1] + (q[1] - c[1]) * k) for q in (a, b)]
                o.append(beam((a[0] * math.cos(lo), a[1], a[0] * math.sin(lo)), (b[0] * math.cos(lo), b[1], b[0] * math.sin(lo)), w, col, col, 1.05))
    return o + [ball(0, e * R * .9, 0, (.42, .15, .42), BLUE, BLUE, 1.3, seg=12, rings=4) for e in (-1, 1)]


def bluebottle(R=1.35):
    """Bluebottle: electric-blue float with a pink crest and curling stingers."""
    A, V = '#2F7BFF', '#7A5CFF'
    o = [ball(0, .42, 0, (1.0, .8, 1.25), '#2E9BFF', '#1F86FF', 1.0, seg=14, rings=8), ball(0, .62, .1, (.62, .5, .8), '#BFEFFF', '#8FE6FF', 1.7, seg=10, rings=6),
         cyl(0, 1.08, 0, .16, .26, GOLD, GOLD, 1.6, seg=8), torus(0, 0, 0, .86, .16, AQUA, AQUA, 2.2, axis='y', seg=18, sides=5)]
    for i in range(9):          # sail-like crest
        z = -1.12 + .28 * i
        y = .42 + .8 * math.sqrt(max(0, 1 - (z / 1.25) ** 2))
        o.append(box(0, y - .12, z, .16, .34 - .03 * abs(i - 4), .24, PINK, PINK, 2.0))
    n = 8
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        l, col = (1.45, 1.1, 1.3)[i % 3], (A, V, AQUA)[i % 3]
        pts = [(c * .7, -.02, s * .7), (c * .9, -l * .4, s * .9), (c * .55, -l * .72, s * .55), (c * .75, -l, s * .75)]
        o += poly(pts, .13, col, col, 1.8) + [ball(*pts[-1], .13, WHITE, col, 2.4, seg=6, rings=4)]
    return o

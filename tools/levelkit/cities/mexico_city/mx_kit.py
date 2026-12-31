"""Mexico City: colours, part shorthands and the small things of the feast:
candles, marigolds, cut paper, butterflies, sugar skulls, neon lettering.

Local frame: y up, z forward, x to the LEFT when looking along +z.
"""
import math
import random

MARI, MAGENTA, TURQ, VIOLET, LIME, GOLD = '#FF9A1F', '#FF2E93', '#1FE0D0', '#9B4DFF', '#B8F23A', '#FFC845'
PALETTE = [MARI, MAGENTA, TURQ, VIOLET, LIME, GOLD]
ROSE, RED, BLUE, BONE, WHITE, WARM, FLAME = '#FF6FB5', '#FF3B4E', '#2F7BFF', '#F6E9D6', '#FFF6E6', '#FFC070', '#FFB03A'
INK, TEZ, TEZL, OCHRE, CANTERA = '#1A0B24', '#6E2F2A', '#C4503C', '#D8A050', '#C9B79C'
FEAST = [MARI, MAGENTA, TURQ, VIOLET, LIME, ROSE]


def rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return '#%02X%02X%02X' % tuple(round(x + (y - x) * t) for x, y in zip(rgb(a), rgb(b)))


def ramp(cols, t):
    t = max(0.0, min(0.9999, t)) * (len(cols) - 1)
    return mix(cols[int(t)], cols[int(t) + 1], t - int(t))


# --------------------------------------------------------------- primitives
R3 = lambda v: [round(float(q), 2) for q in v]


def _p(shape, color, e=None, g=None, **k):
    d = dict(shape=shape, color=color, **k)
    if e:
        d.update(emissive=e, glow=1.0 if g is None else round(g, 2))
    return d


def box(x, y, z, w, h, d, color, e=None, g=None, **k):
    """Box standing on y."""
    return _p('box', color, e, g, pos=[round(x, 3), round(y + h / 2, 3), round(z, 3)], size=[round(w, 3), round(h, 3), round(d, 3)], **k)


def cyl(x, y, z, r, h, color, e=None, g=None, top=None, seg=12, **k):
    k.update(dict(rBottom=r, rTop=top) if top is not None else dict(r=r))
    return _p('cylinder', color, e, g, pos=R3((x, y, z)), height=round(h, 3), seg=seg, **k)


def ball(x, y, z, r, color, e=None, g=None, seg=10, rings=6, **k):
    k.update(dict(radii=[round(v, 3) for v in r]) if isinstance(r, (tuple, list)) else dict(r=round(r, 3)))
    return _p('sphere', color, e, g, pos=[round(x, 3), round(y, 3), round(z, 3)], seg=seg, rings=rings, **k)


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


def lathe(x, y, z, prof, color, e=None, g=None, seg=12, **k):
    return _p('lathe', color, e, g, pos=R3((x, y, z)), profile=[[round(r, 3), round(h, 3)] for r, h in prof], seg=seg, **k)


def ribbon(rows, color, e=None, g=None):
    """Two-sided strip through pairs of points: cloth, paper, wings, feathers."""
    return _p('loft', color, e, g, rings=[[R3(a), R3(b)] for a, b in rows], caps=False)


def tube(pts, rad, color, e=None, g=None, sides=6, up=(0, 1, 0), caps=True):
    """Round tube through points; rad is a number or one per point."""
    n = len(pts)
    rad = [rad] * n if isinstance(rad, (int, float)) else rad
    sub = lambda a, b: [a[i] - b[i] for i in range(3)]
    cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]

    def unit(v):
        m = math.sqrt(sum(q * q for q in v)) or 1e-9
        return [q / m for q in v]
    rings = []
    for i, p in enumerate(pts):
        d = unit(sub(pts[min(n - 1, i + 1)], pts[max(0, i - 1)]))
        u = unit(cross(d, up)) if abs(sum(a * b for a, b in zip(d, up))) < .97 else unit(cross(d, (1, 0, 0)))
        v = cross(u, d)
        r = rad[i]
        rings.append([[p[j] + r * (math.cos(t) * u[j] + math.sin(t) * v[j]) for j in range(3)] for t in (2 * math.pi * (k + .5) / sides for k in range(sides))])
    return _p('loft', color, e, g, rings=[[R3(q) for q in r] for r in rings], caps=caps)


def rep(part, n, dx=0.0, dy=0.0, dz=0.0):
    if n > 1:
        part['repeat'] = dict(n=int(n), step=[round(dx, 4), round(dy, 4), round(dz, 4)])
    return part


def around(part, n, r, a0=0.0, a1=360.0, c=(0, 0), rz=None):
    part['around'] = dict(n=int(n), r=round(r, 3), center=R3(c), **{'from': a0, 'to': a1}, **({'rz': rz} if rz else {}))
    return part


def poly(pts, t, color, e=None, g=None, **k):
    return [beam(a, b, t, color, e, g, **k) for a, b in zip(pts, pts[1:])]


def arc_pts(x, y, z, rx, ry, a0, a1, n):
    return [(x + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)), z) for i in range(n + 1)]


def arch_line(x, y, z, w, h, n=10):
    """Points round a round-headed opening w x h."""
    r = min(w / 2, h)
    return ([(x + w / 2, y, z)] if h - r > .05 else []) + arc_pts(x, y + h - r, z, w / 2, r, 0, 180, n) + ([(x - w / 2, y, z)] if h - r > .05 else [])


# ----------------------------------------------------------- neon lettering
GL = {
    'A': '0 1 0 .35 .5 0 1 .35 1 1|0 .6 1 .6', 'B': '0 0 0 1 .8 1 1 .75 .75 .5 0 .5|.75 .5 .95 .25 .75 0 0 0', 'C': '1 1 0 1 0 0 1 0', 'D': '0 0 0 1 .65 1 1 .7 1 .3 .65 0 0 0',
    'E': '1 0 0 0 0 1 1 1|0 .5 .8 .5', 'F': '1 0 0 0 0 1|0 .5 .8 .5', 'G': '1 .1 1 0 0 0 0 1 1 1 1 .55 .55 .55', 'H': '0 0 0 1|1 0 1 1|0 .5 1 .5', 'I': '.5 0 .5 1',
    'J': '1 0 1 1 .3 1 0 .75', 'L': '0 0 0 1 1 1', 'M': '0 1 0 0 .5 .5 1 0 1 1', 'N': '0 1 0 0 1 1 1 0', 'O': '0 0 1 0 1 1 0 1 0 0', 'P': '0 1 0 0 1 0 1 .5 0 .5',
    'Q': '1 1 0 1 0 0 1 0 1 1|.6 .7 1.1 1.15', 'R': '0 1 0 0 1 0 1 .5 0 .5|.4 .5 1 1', 'S': '1 0 0 0 0 .5 1 .5 1 1 0 1', 'T': '0 0 1 0|.5 0 .5 1', 'U': '0 0 0 1 1 1 1 0',
    'V': '0 0 .5 1 1 0', 'X': '0 0 1 1|1 0 0 1', 'Y': '0 0 .5 .5 1 0|.5 .5 .5 1', 'Z': '0 0 1 0 0 1 1 1', ' ': '', '!': '.5 0 .5 .65|.5 .9 .5 1',
    'Ó': '0 0 1 0 1 1 0 1 0 0|.4 -.12 .7 -.35', 'Í': '.5 0 .5 1|.4 -.12 .7 -.35', 'É': '1 0 0 0 0 1 1 1|0 .5 .8 .5|.4 -.12 .7 -.35', 'Á': '0 1 0 .35 .5 0 1 .35 1 1|0 .6 1 .6|.4 -.12 .7 -.35',
    'Ñ': '0 1 0 0 1 1 1 0|.1 -.15 .4 -.3 .6 -.15 .9 -.3'}


def text(word, x, y, z, h, col, g=2.4, gap=.95, thick=.13):
    """Neon letters centred on x, bottom at y, read by somebody at +z who
    looks along -z (their right hand is at +x)."""
    w, out = h * .58, []
    for i, ch in enumerate(word):
        u0 = (i - (len(word) - 1) / 2) * h * gap - w / 2
        for st in GL[ch].split('|'):
            v = [float(q) for q in st.split()]
            pts = [(x + u0 + a * w, y + (1 - b) * h, z) for a, b in zip(v[::2], v[1::2])]
            out += poly(pts, h * thick, col, col, g)
    return out


# ------------------------------------------------------ candles and flowers
def candle(x, y, z, h=.9, r=.17, col=WHITE, flame=FLAME):
    """Fat altar candle: lit wax and a flame."""
    return [cyl(x, y, z, r, h, col, WARM, .85, seg=5), lathe(x, y + h + .04, z, [[.02, 0], [r * .62, h * .16], [.01, h * .55 + .1]], flame, flame, 2.7, seg=4)]


def light(x, y, z, h=.5, r=.14, col='#FFB648', g=2.5):
    """One candle far away: a single glowing splinter."""
    return cyl(x, y, z, r, h, col, col, g, top=r * .35, seg=3)


def vela(x, y, z, h=.7, r=.13):
    """Kerbside candle seen from close by, for few faces: wax and flame."""
    return [cyl(x, y, z, r, h, '#FFE9C8', '#FF9A4A', .8, seg=4), cyl(x, y + h, z, r * .62, .34, '#FFD050', '#FFB030', 2.8, top=.01, seg=3)]


def flower(x, y, z, r, col=MARI, g=1.15, seg=7):
    """Marigold head seen from anywhere."""
    return ball(x, y, z, (r, r * .72, r), col, mix(col, '#FF5A00', .35) if col == MARI else col, g, seg=seg, rings=2 if seg < 6 else 3)


def garland(a, b, sag, t=.42, n=8, col=MARI, g=1.15, knots=None):
    """Thick rope of marigolds with a sag, darker blossoms at the knots."""
    pts = [tuple(a[j] + (b[j] - a[j]) * i / n - (sag * (1 - (2 * i / n - 1) ** 2) if j == 1 else 0) for j in range(3)) for i in range(n + 1)]
    o = [beam(p, q, t, col, '#FF6A0A' if i % 2 else MARI, g) for i, (p, q) in enumerate(zip(pts, pts[1:]))]
    for p in (pts[1:-1:2] if knots else []):
        o.append(flower(*p, t * 1.1, knots, 1.3, 6))
    return o


# ---------------------------------------------------------------- cut paper
def paper(p, q, z0, y, h, col, kind=0, g=1.0):
    """One sheet of papel picado between the points p and q = (x, z) on the
    string at height y: a frame, a cut-out figure and a fringe."""
    f = lambda u, dy: (p[0] + (q[0] - p[0]) * u, y + z0 * 0 - dy * h, p[1] + (q[1] - p[1]) * u)
    s = lambda *rows: ribbon([(f(*a), f(*b)) for a, b in rows], col, col, g)
    o = [s(((0, 0), (0, .16)), ((1, 0), (1, .16))), s(((0, .16), (.14, .16)), ((0, .7), (.14, .7))), s(((.86, .16), (1, .16)), ((.86, .7), (1, .7)))]
    if kind % 3 == 0:                    # skull: two eyes left open
        o += [s(((.3, .22), (.7, .22)), ((.2, .36), (.8, .36))), s(((.44, .36), (.56, .36)), ((.42, .5), (.58, .5))), s(((.24, .5), (.76, .5)), ((.36, .66), (.64, .66)))]
    elif kind % 3 == 1:                  # flower
        o += [s(((.5, .2), (.5, .2)), ((.3, .42), (.7, .42)), ((.5, .64), (.5, .64))), s(((.2, .3), (.2, .3)), ((.34, .2), (.42, .4))), s(((.8, .3), (.8, .3)), ((.66, .2), (.58, .4)))]
    else:                                # star lattice
        o += [s(((.14, .42), (.14, .42)), ((.5, .3), (.5, .54)), ((.86, .42), (.86, .42))), s(((.42, .16), (.58, .16)), ((.42, .7), (.58, .7)))]
    n = 3
    o.append(s(*[((i / n, .7), (i / n, 1.0 if i % 2 else .82)) for i in range(n + 1)]))
    return o


def picado(a, b, sag=1.0, w=2.5, h=2.2, cols=FEAST, shift=0, g=1.0, gap=.22):
    """A string of cut-paper sheets from a to b = (x, y, z)."""
    L = math.dist((a[0], a[2]), (b[0], b[2]))
    n = max(1, int((L - 1.0) // (w + gap)))
    pt = lambda u: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - sag * (1 - (2 * u - 1) ** 2), a[2] + (b[2] - a[2]) * u)
    o = [ribbon([(pt(i / 6), (pt(i / 6)[0], pt(i / 6)[1] + .09, pt(i / 6)[2])) for i in range(7)], '#C88BD8', '#C88BD8', .8)]
    for i in range(n):
        m = (i + .5 - n / 2) * (w + gap) / L + .5
        p, q = pt(m - w / 2 / L), pt(m + w / 2 / L)
        o += paper((p[0], p[2]), (q[0], q[2]), 0, pt(m)[1], h, cols[(i + shift) % len(cols)], i + shift, g)
    return o


def fringe(x0, x1, y, z, h, cols, w=2.0, shift=0, g=.95):
    """Cheap paper fringe along x: one zigzag sheet per colour."""
    n = max(1, round((x1 - x0) / w))
    w = (x1 - x0) / n
    return [ribbon([((x0 + w * (i + k / 4) + .06, y, z), (x0 + w * (i + k / 4) + .06, y - h * (1 if k else .72), z)) for k in range(0, 4, 2)] + [((x0 + w * (i + 1) - .06, y, z), (x0 + w * (i + 1) - .06, y - h * .72, z))],
                   cols[(i + shift) % len(cols)], cols[(i + shift) % len(cols)], g) for i in range(n)]


# -------------------------------------------------------------- butterflies
def butterfly(x, y, z, yaw, span, flap, col='#FF8A14', edge='#3A1230'):
    """Monarch: two wings, bright inside and dark at the hem."""
    s, c = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    q = lambda u, h, v: (x + u * c + v * s, y + h, z - u * s + v * c)
    o = []
    for e in (-1, 1):
        w = lambda r, v: q(e * r * span * math.cos(flap), r * span * math.sin(flap), v * span)
        o += [ribbon([(w(.02, .12), w(.02, -.22)), (w(.40, .40), w(.34, -.40))], col, col, 1.45), ribbon([(w(.40, .40), w(.34, -.40)), (w(.55, .42), w(.42, -.34))], edge, GOLD, .28)]
    return o


# --------------------------------------------------------------- sugar skull
def skull(x, y, z, r, c1=MAGENTA, c2=TURQ, c3=MARI, detail=2, bone=BONE):
    """Sugar skull that smiles towards +z. detail 0..2."""
    B, G = '#F0C9B4', .6
    P = lambda u, v, w: (x + u * r, y + v * r, z + w * r)
    n = (9, 10, 14)[detail]
    o = [ball(*P(0, .18, 0), (r, r * .92, r * .96), bone, B, G, seg=n, rings=(5, 6, 8)[detail], smooth=True),
         ball(*P(0, -.42, .16), (r * .68, r * .5, r * .7), bone, B, G, seg=n - 2, rings=4, smooth=True),
         box(*P(0, -1.0, .2), r * .92, r * .5, r * .84, bone, B, G)]
    for e in (-1, 1):
        o += [ball(*P(e * .38, .08, .82), (r * .27, r * .29, r * .16), INK, seg=7, rings=3), torus(*P(e * .38, .08, .9), r * .33, r * .075, c1, c1, 1.9, seg=10, sides=3),
              box(*P(e * .07, -.36, .93), r * .1, r * .22, r * .1, INK, rot=[0, 0, -e * 16])]
        if detail:
            o += [ball(*P(e * .38, .08, .97), r * .09, c3, c3, 2.4, seg=4, rings=2), torus(*P(e * .66, -.3, .62), r * .13, r * .045, c2, c2, 1.8, seg=7, sides=3, rot=[0, e * 38, 0])]
    smile = [P(u, -.66 + .3 * abs(u) ** 1.7, .9 - .42 * abs(u) ** 2) for u in (-.56, -.3, 0, .3, .56)]
    o += poly(smile, r * .055, INK)
    if detail:
        o += [beam((p[0], p[1] - r * .1, p[2] + .01), (p[0], p[1] + r * .1, p[2] + .01), r * .045, INK) for p in smile[::2]]
    # flower on the forehead, dots along the brow
    k = 6
    for i in range(k):
        a = 2 * math.pi * i / k + .3
        o.append(ball(*P(.15 * math.cos(a), .62 + .15 * math.sin(a), .84), r * .11, c3, c3, 1.7, seg=4, rings=2))
    o.append(ball(*P(0, .62, .9), r * .1, c2, c2, 2.2, seg=4, rings=2))
    if detail > 1:
        o += [ball(*P(u, .44 + .16 * (1 - abs(u)), .98 - .55 * u * u), r * .045, c2, c2, 2.0, seg=4, rings=2) for u in (-.62, -.45, -.27, .27, .45, .62)]
    return o


def plume(x, y, z, L, w, bend, cols, tilt=0.0, g=1.2, n=5):
    """One feather in the x-y plane that arches over by `bend` degrees."""
    a, px, py, rows = math.radians(90 - tilt), x, y, []
    for i in range(n + 1):
        t = i / n
        ww = w * (.35 + 1.3 * t * (1.25 - t)) if i < n else .02
        nx, ny = -math.sin(a), math.cos(a)
        rows.append((((px - nx * ww / 2, py - ny * ww / 2, z), (px + nx * ww / 2, py + ny * ww / 2, z)), t))
        px, py = px + math.cos(a) * L / n, py + math.sin(a) * L / n
        a -= math.radians(bend) / n
    return [ribbon([p[0], q[0]], ramp(cols, (p[1] + q[1]) / 2), ramp(cols, (p[1] + q[1]) / 2), g) for p, q in zip(rows, rows[1:])]


def move(parts, dx=0.0, dy=0.0, dz=0.0, yaw=0.0, k=1.0):
    """Turns (degrees, about y), scales and shifts a list of parts."""
    s, c = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    f = lambda v: [round((v[0] * c + v[2] * s) * k + dx, 3), round(v[1] * k + dy, 3), round((-v[0] * s + v[2] * c) * k + dz, 3)]
    out = []
    for p in parts:
        p = dict(p)
        sh = p['shape']
        for key in ('pos', 'from', 'to', 'pivot'):
            if key in p:
                p[key] = f(p[key])
        if sh in ('box', 'gable', 'arch'):
            p['size'] = [round(v * k, 3) for v in p['size']]
            if 'rot' in p:
                p['rot'] = [p['rot'][0], p['rot'][1] + yaw, p['rot'][2]]
            elif yaw:
                p['yaw'] = round(p.get('yaw', 0) + yaw, 2)
            if 'opening' in p:
                p['opening'] = [round(v * k, 3) for v in p['opening']]
        elif sh == 'loft':
            p['rings'] = [[f(v) for v in r] for r in p['rings']]
        elif sh == 'beam':
            p['thick'] = round(p['thick'] * k, 3)
        else:
            if yaw and sh in ('torus', 'sphere', 'cylinder', 'lathe', 'prism'):
                r = p.get('rot', [0, 0, 0])
                p['rot'] = [r[0], round(r[1] + yaw, 2), r[2]]
            for key in ('r', 'rBottom', 'rTop', 'height', 'tube'):
                if key in p:
                    p[key] = round(p[key] * k, 3)
            if 'radii' in p:
                p['radii'] = [round(v * k, 3) for v in p['radii']]
            if 'profile' in p:
                p['profile'] = [[round(a * k, 3), round(b * k, 3)] for a, b in p['profile']]
        if 'repeat' in p:
            st = p['repeat']['step']
            p['repeat'] = dict(n=p['repeat']['n'], step=[round((st[0] * c + st[2] * s) * k, 4), round(st[1] * k, 4), round((-st[0] * s + st[2] * c) * k, 4)])
        assert 'around' not in p or (not yaw and k == 1 and not dx and not dz), 'around cannot be moved'
        assert sh != 'prism' or (not yaw and k == 1), 'prism cannot be turned'
        if sh == 'prism' and (dx or dz or dy):
            p['points'] = [[round(a + dx, 3), round(b + dz, 3)] for a, b in p['points']]
            p['y0'], p['y1'] = p['y0'] + dy, p['y1'] + dy
        out.append(p)
    return out

"""Shapes for the Mumbai level: colours, primitive shorthands, poster cut-outs
and block letters. Local frame as in the kit: x to the LEFT of the runner,
y up, z along the run; things read by the runner face -z."""
import math

# ------------------------------------------------------------------ colours
PINK, TURQ, GOLD, ORANGE = '#FF2E88', '#14D8C8', '#FFB01E', '#FF6A14'
LEMON, PARROT, BLUE, VIOLET, RED = '#FFE04A', '#35E07A', '#1F6BFF', '#9A4DFF', '#FF2B2B'
CREAM, WHITE, LIT, WARM, COOL = '#FFF0CF', '#F6FAFF', '#FFD890', '#FF9A48', '#8FE8E0'
SODIUM, FLOOD = '#FF8A2A', '#FFB868'
DARK, INK, IRON, WOOD = '#17131C', '#0B0A12', '#2C3A3E', '#6B3F22'
SAND, BASALT, STONE, STEEL = '#C9A070', '#D2A05C', '#BCA88C', '#B9C6CE'
MARI = ('#FF8A0A', '#FFC21A', '#FF6A00')
BRIGHT = (PINK, TURQ, GOLD, PARROT, ORANGE, BLUE)


def r3(v):
    return round(v, 3)


def _p(shape, color, e=None, g=None, **k):
    d = dict(shape=shape, color=color, **k)
    if e:
        d.update(emissive=e, glow=round(1.0 if g is None else g, 2))
    return d


def box(x, y, z, w, h, d, color, e=None, g=None, **k):
    """Box standing on y."""
    return _p('box', color, e, g, pos=[r3(x), r3(y + h / 2), r3(z)], size=[r3(w), r3(h), r3(d)], **k)


def cyl(x, y, z, r, h, color, e=None, g=None, top=None, seg=10, **k):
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


def bulb(x, y, z, r, e, g=2.6):
    """A lamp as an octahedron: eight faces."""
    return ball(x, y, z, r, e, e, g, seg=4, rings=2)


def lathe(x, y, z, prof, color, e=None, g=None, seg=10, **k):
    return _p('lathe', color, e, g, pos=[r3(x), r3(y), r3(z)], profile=[[r3(a), r3(b)] for a, b in prof], seg=seg, **k)


def beam(a, b, t, color, e=None, g=None, **k):
    return _p('beam', color, e, g, **{'from': [r3(v) for v in a], 'to': [r3(v) for v in b]}, thick=round(t, 3), **k)


def post(x, y, z, h, t, color, e=None, g=None, seg=3):
    """Slim upright pole: four faces."""
    return cyl(x, y, z, t * .62, h, color, e, g, seg=seg)


def gable(x, y, z, w, h, d, color, e=None, g=None, **k):
    return _p('gable', color, e, g, pos=[r3(x), r3(y), r3(z)], size=[r3(w), r3(h), r3(d)], **k)


def arch(x, y, z, w, h, d, ow, oh, color, e=None, g=None, **k):
    return _p('arch', color, e, g, pos=[r3(x), r3(y), r3(z)], size=[r3(w), r3(h), r3(d)], opening=[r3(ow), r3(oh)], **k)


def torus(x, y, z, r, t, axis, color, e=None, g=None, seg=16, sides=4):
    return _p('torus', color, e, g, pos=[r3(x), r3(y), r3(z)], r=r3(r), tube=r3(t), axis=axis, seg=seg, sides=sides)


def poly(pts, t, color, e=None, g=None, close=False, **k):
    pts = list(pts) + ([pts[0]] if close else [])
    return [beam(a, b, t, color, e or color, g, **k) for a, b in zip(pts, pts[1:])]


def row(part, n, step):
    return dict(part, repeat=dict(n=int(n), step=[r3(v) for v in step]))


def ring(part, n, r, x=0, z=0, a0=0, a1=360):
    return dict(part, around=dict(n=n, r=r3(r), center=[r3(x), r3(z)], **{'from': a0, 'to': a1}))


def sheet(a0, a1, b1, b0, color, e=None, g=None, t=.07, up=(0, 1, 0)):
    """Thin cloth between four corners: four faces."""
    q = [[a0, a1], [b0, b1]]
    return _p('loft', color, e, g, caps=False,
              rings=[[[r3(v) for v in a], [r3(v) for v in b], [r3(b[i] + up[i] * t) for i in range(3)], [r3(a[i] + up[i] * t) for i in range(3)]] for a, b in q])


def drape(rows, color, e=None, g=None, t=.07, up=(0, 1, 0)):
    """Cloth through several pairs of points (sagging awnings, banners)."""
    return _p('loft', color, e, g, caps=False,
              rings=[[[r3(v) for v in a], [r3(v) for v in b], [r3(b[i] + up[i] * t) for i in range(3)], [r3(a[i] + up[i] * t) for i in range(3)]] for a, b in rows])


def slab(pts, z, t, color, e=None, g=None):
    """Convex cut-out in the x-y plane, `t` thick, towards the runner."""
    return _p('loft', color, e, g, rings=[[[r3(x), r3(y), r3(z)] for x, y in pts], [[r3(x), r3(y), r3(z - t)] for x, y in pts]])


def cut(pts, x, y, z, t, color, e=None, g=None, k=1.0, tilt=0.0):
    """Any outline [(right, up)] standing upright at (x, y, z), facing the
    runner (-z): a flat prism turned up about its pivot."""
    P = [r3(x), r3(y), r3(z)]
    if tilt:
        c, q = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        pts = [(a * c - b * q, a * q + b * c) for a, b in pts]
    return _p('prism', color, e, g, points=[[r3(P[0] + a * k), r3(P[2] - b * k)] for a, b in pts], y0=r3(P[1] - .01), y1=r3(P[1] + t),
              rot=[90, 180, 0], pivot=P)


def disc(x, y, r, z, t, color, e=None, g=None, n=12, a0=0.0, a1=360.0, ry=None):
    m = n if a1 - a0 >= 360 else n + 1
    return slab([(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y + (ry or r) * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(m)],
                z, t, color, e, g)


def neon_arch(x, y, z, w, h, t, e, g=2.0, n=8, point=0.0):
    """Tube tracing a round-headed (or pointed) opening w x h."""
    r = min(w / 2, h)
    pts = [(x - w / 2, y, z)]
    for i in range(n + 1):
        a = math.pi * i / n
        pts.append((x - w / 2 * math.cos(a), y + h - r + r * math.sin(a) + point * (1 - abs(math.cos(a))) ** 2, z))
    return poly(pts + [(x + w / 2, y, z)], t, e, e, g)


def ogive(w, h, n=5):
    """Outline points of a pointed arch, from the left springing over the tip."""
    o = []
    for i in range(n + 1):
        a = i / n
        o.append((w / 2 * (1 - a ** 1.7), h * math.sin(math.pi / 2 * a) ** .9))
    return o + [(-x, y) for x, y in o[-2::-1]]


# ------------------------------------------------------------------ lettering
# one outline per letter in a 5 x 7 cell; counters open through a hair slit
GL = {
    'A': (5, [(0, 0), (1.4, 0), (1.4, 2), (3.6, 2), (3.6, 0), (5, 0), (5, 5.6), (3.8, 7), (2.5, 7), (2.5, 5.7), (3.6, 5.7), (3.6, 3.3), (1.4, 3.3), (1.4, 5.7), (2.49, 5.7), (2.49, 7), (1.2, 7), (0, 5.6)]),
    'B': (5, [(0, 0), (4, 0), (5, 1), (5, 3), (4.4, 3.6), (5, 4.2), (5, 6), (4, 7), (0, 7)]),
    'C': (5, [(0, 1), (1, 0), (5, 0), (5, 1.5), (1.6, 1.5), (1.6, 5.5), (5, 5.5), (5, 7), (1, 7), (0, 6)]),
    'D': (5, [(0, 0), (3.6, 0), (5, 1.4), (5, 5.6), (3.6, 7), (2, 7), (2, 5.5), (3.4, 5.5), (3.4, 1.5), (1.5, 1.5), (1.5, 5.5), (1.99, 5.5), (1.99, 7), (0, 7)]),
    'E': (4.6, [(0, 0), (4.6, 0), (4.6, 1.5), (1.6, 1.5), (1.6, 2.8), (4, 2.8), (4, 4.2), (1.6, 4.2), (1.6, 5.5), (4.6, 5.5), (4.6, 7), (0, 7)]),
    'F': (4.6, [(0, 0), (1.6, 0), (1.6, 2.6), (4, 2.6), (4, 4.1), (1.6, 4.1), (1.6, 5.5), (4.6, 5.5), (4.6, 7), (0, 7)]),
    'G': (5, [(0, 1), (1, 0), (5, 0), (5, 3.8), (2.6, 3.8), (2.6, 2.5), (3.5, 2.5), (3.5, 1.5), (1.6, 1.5), (1.6, 5.5), (5, 5.5), (5, 7), (1, 7), (0, 6)]),
    'H': (5, [(0, 0), (1.6, 0), (1.6, 2.8), (3.4, 2.8), (3.4, 0), (5, 0), (5, 7), (3.4, 7), (3.4, 4.3), (1.6, 4.3), (1.6, 7), (0, 7)]),
    'I': (1.7, [(0, 0), (1.7, 0), (1.7, 7), (0, 7)]),
    'J': (4.6, [(0, 1), (1, 0), (3.6, 0), (4.6, 1), (4.6, 7), (3, 7), (3, 1.5), (1.6, 1.5), (1.6, 2.6), (0, 2.6)]),
    'K': (5, [(0, 0), (1.6, 0), (1.6, 2.4), (3.2, 0), (5, 0), (2.9, 3.6), (5, 7), (3.2, 7), (1.6, 4.6), (1.6, 7), (0, 7)]),
    'L': (4.4, [(0, 0), (4.4, 0), (4.4, 1.5), (1.6, 1.5), (1.6, 7), (0, 7)]),
    'M': (6, [(0, 0), (1.5, 0), (1.5, 4.2), (3, 1.8), (4.5, 4.2), (4.5, 0), (6, 0), (6, 7), (4.6, 7), (3, 4.4), (1.4, 7), (0, 7)]),
    'N': (5, [(0, 0), (1.5, 0), (1.5, 4), (3.5, 0), (5, 0), (5, 7), (3.5, 7), (3.5, 3), (1.5, 7), (0, 7)]),
    'O': (5, [(0, 1), (1, 0), (4, 0), (5, 1), (5, 6), (4, 7), (2.5, 7), (2.5, 5.5), (3.4, 5.5), (3.4, 1.5), (1.6, 1.5), (1.6, 5.5), (2.49, 5.5), (2.49, 7), (1, 7), (0, 6)]),
    'P': (5, [(0, 0), (1.6, 0), (1.6, 2.3), (4, 2.3), (5, 3.3), (5, 6), (4, 7), (2.4, 7), (2.4, 5.6), (3.4, 5.6), (3.4, 3.7), (1.6, 3.7), (1.6, 5.6), (2.39, 5.6), (2.39, 7), (0, 7)]),
    'R': (5, [(0, 0), (1.6, 0), (1.6, 2.4), (3.3, 0), (5, 0), (3.6, 2.5), (5, 3.4), (5, 6), (4, 7), (2.4, 7), (2.4, 5.6), (3.4, 5.6), (3.4, 3.8), (1.6, 3.8), (1.6, 5.6), (2.39, 5.6), (2.39, 7), (0, 7)]),
    'S': (5, [(0, 0), (4, 0), (5, 1), (5, 3.3), (4, 4.2), (1.6, 4.2), (1.6, 5.5), (5, 5.5), (5, 7), (1, 7), (0, 6), (0, 3.7), (1, 2.8), (3.4, 2.8), (3.4, 1.5), (0, 1.5)]),
    'T': (5, [(1.7, 0), (3.3, 0), (3.3, 5.5), (5, 5.5), (5, 7), (0, 7), (0, 5.5), (1.7, 5.5)]),
    'U': (5, [(0, 1), (1, 0), (4, 0), (5, 1), (5, 7), (3.4, 7), (3.4, 1.5), (1.6, 1.5), (1.6, 7), (0, 7)]),
    'V': (5, [(1.7, 0), (3.3, 0), (5, 7), (3.4, 7), (2.5, 2.6), (1.6, 7), (0, 7)]),
    'W': (6.6, [(1, 0), (2.4, 0), (3.3, 3.2), (4.2, 0), (5.6, 0), (6.6, 7), (5.1, 7), (4.7, 3), (3.9, 5.6), (2.7, 5.6), (1.9, 3), (1.5, 7), (0, 7)]),
    'X': (5, [(0, 0), (1.7, 0), (2.5, 2), (3.3, 0), (5, 0), (3.4, 3.5), (5, 7), (3.3, 7), (2.5, 5), (1.7, 7), (0, 7), (1.6, 3.5)]),
    'Y': (5, [(1.7, 0), (3.3, 0), (3.3, 2.8), (5, 7), (3.4, 7), (2.5, 4.4), (1.6, 7), (0, 7), (1.7, 2.8)]),
    'Z': (5, [(0, 0), (5, 0), (5, 1.5), (2, 1.5), (5, 5.6), (5, 7), (0, 7), (0, 5.5), (3, 5.5), (0, 1.4)]),
    '1': (3, [(1, 0), (2.7, 0), (2.7, 7), (1.4, 7), (0, 5.8), (0, 4.4), (1, 5)]),
    '2': (5, [(0, 0), (5, 0), (5, 1.5), (2.2, 1.5), (5, 4), (5, 6), (4, 7), (0, 7), (0, 5.5), (3.4, 5.5), (3.4, 4.6), (0, 1.4)]),
    '3': (5, [(0, 0), (4, 0), (5, 1), (5, 3), (4.4, 3.5), (5, 4), (5, 6), (4, 7), (0, 7), (0, 5.5), (3.3, 5.5), (3.3, 4.3), (1.4, 4.3), (1.4, 2.8), (3.3, 2.8), (3.3, 1.5), (0, 1.5)]),
    '6': (5, [(0, 1), (1, 0), (4, 0), (5, 1), (5, 3.4), (4, 4.3), (1.6, 4.3), (1.6, 5.5), (5, 5.5), (5, 7), (1, 7), (0, 6)]),
    '0': (5, [(0, 1), (1, 0), (4, 0), (5, 1), (5, 6), (4, 7), (2.5, 7), (2.5, 5.5), (3.4, 5.5), (3.4, 1.5), (1.6, 1.5), (1.6, 5.5), (2.49, 5.5), (2.49, 7), (1, 7), (0, 6)]),
    '7': (5, [(1, 0), (2.7, 0), (5, 5.4), (5, 7), (0, 7), (0, 5.5), (3.2, 5.5)]),
    '!': (1.7, [(0, 2.2), (1.7, 2.2), (1.7, 7), (0, 7)]),
    '-': (3, [(0, 2.8), (3, 2.8), (3, 4.2), (0, 4.2)]),
    '.': (1.5, [(0, 0), (1.5, 0), (1.5, 1.5), (0, 1.5)]),
    ' ': (2.4, None),
}


def width(word, h):
    return sum(GL[c][0] + 1.0 for c in word) * h / 7 - h / 7


def text(word, x, y, z, h, e, g=1.6, t=.12, color=None, tilt=0.0, fit=None):
    """Block capitals of cap height h centred on x, read by the runner."""
    if fit and width(word, h) > fit:
        h *= fit / width(word, h)
    s, o = h / 7, []
    u = -width(word, h) / 2
    for c in word:
        w, pts = GL[c]
        if pts:
            o.append(cut([(u + a * s, b * s) for a, b in pts], x, y, z, t, color or e, e, g, tilt=tilt))
        u += (w + 1) * s
    return o


def turned(parts, yaw=180):
    """Local parts turned round the origin."""
    from mum_geo import Fr, put
    return put(parts, Fr(0, 0, 0, yaw))


def moved(parts, x, y, z, yaw=0):
    from mum_geo import Fr, put
    return put(parts, Fr(x, y, z, yaw))


# ------------------------------------------------------------- small things
def onion(x, y, z, r, color, e, g=.5, seg=10, tip=GOLD, k=1.0):
    """Ribbed bulbous dome with its finial."""
    return [lathe(x, y, z, [(r * .92, 0), (r * 1.04, r * .28 * k), (r * .93, r * .66 * k), (r * .55, r * 1.05 * k), (r * .16, r * 1.32 * k), (.02, r * 1.6 * k)], color, e, g, seg=seg),
            post(x, y + r * 1.45 * k, z, r * .75, r * .1, tip, tip, 2.0)]


def dome(x, y, z, r, color, e, g=.5, seg=16, rings=5, sq=1.0, tip=GOLD, fin=.5):
    o = [ball(x, y, z, [r, r * sq, r], color, e, g, seg=seg, rings=rings, half=True)]
    if fin:
        o += [cyl(x, y + r * sq * .97, z, r * .13, r * fin, tip, tip, 1.8, top=.02, seg=5), bulb(x, y + r * sq + r * fin * .45, z, r * .11, tip, 2.0)]
    return o


def spire(x, y, z, r, h, color, e, g=.5, seg=8, tip=GOLD):
    return [cyl(x, y, z, r, h, color, e, g, top=.05, seg=seg), bulb(x, y + h, z, max(.16, r * .16), tip, 2.4)]


def palm(x, z, h=8.5, e=PARROT, lights=GOLD, lean=.4, a=0.0, fronds=7, y=0.0):
    """Coconut palm bent by the storm, with a spiral of fairy lights."""
    o = [beam((x, y, z), (x + lean * .4, y + h * .55, z), .5, '#5A4636', WARM, .28), beam((x + lean * .4, y + h * .54, z), (x + lean, y + h, z), .38, '#5A4636', WARM, .28)]
    for i in range(3):
        o.append(box(x + lean * .25 * i, y + h * (.2 + .24 * i), z, .62, .14, .62, lights, lights, 1.9, yaw=45 * (i % 2)))
    X = x + lean
    for i in range(fronds):
        t = a + i * 2 * math.pi / fronds
        c, q = math.cos(t), math.sin(t)
        k = .85 + .3 * ((i * 5) % 3) / 2
        w = .42
        A, B, C = (X, y + h, z), (X + 1.7 * k * c, y + h + .75, z + 1.7 * k * q), (X + 3.5 * k * c, y + h - .9 * k, z + 3.5 * k * q)
        nx, nz = -q * w, c * w
        o.append(drape([((A[0] - nx * .3, A[1], A[2] - nz * .3), (A[0] + nx * .3, A[1], A[2] + nz * .3)), ((B[0] - nx, B[1], B[2] - nz), (B[0] + nx, B[1], B[2] + nz)),
                        ((C[0] - nx * .15, C[1], C[2] - nz * .15), (C[0] + nx * .15, C[1], C[2] + nz * .15))], '#0F5A38', e, .42))
    return o


def garland(a, b, sag, n=6, t=.2, cols=MARI[:2], g=1.1):
    """Marigold swag in two alternating colours."""
    p = [tuple(a[j] + (b[j] - a[j]) * i / n - (sag * 4 * (i / n) * (1 - i / n) if j == 1 else 0) for j in range(3)) for i in range(n + 1)]
    return [beam(q, r, t, cols[i % len(cols)], cols[i % len(cols)], g) for i, (q, r) in enumerate(zip(p, p[1:]))]


def lights(a, b, sag, n, cols, wire=IRON, r=.16, g=2.6):
    """String of bulbs."""
    f = lambda u: tuple(a[j] + (b[j] - a[j]) * u - (sag * 4 * u * (1 - u) if j == 1 else 0) for j in range(3))
    m = max(2, n // 3)
    o = [beam(f(i / m), f((i + 1) / m), .05, wire, COOL, .2) for i in range(m)]
    return o + [bulb(*(v - (.16 if j == 1 else 0) for j, v in enumerate(f((i + .5) / n))), r, cols[i % len(cols)], g) for i in range(n)]

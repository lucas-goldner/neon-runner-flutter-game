"""Shapes for the Singapore level: shorthands and landmark models.

Local frame of every model: y up, z forward (+z = front), origin on the ground.
"""
import math

# ------------------------------------------------------------------ colours
PEARL, CREAM, STONE, STEEL, DARK, NIGHT = '#E4EEF2', '#E9DCC2', '#8C8A94', '#9FB0C4', '#1A1826', '#0E0D1A'
EMERALD, LIME, TEAL, CYAN = '#16F29B', '#A8FF3E', '#17D9C4', '#38E8FF'
VIOLET, PURPLE, MAGENTA, PINK = '#8E4BFF', '#B03CFF', '#FF2FB3', '#FF5FA8'
ORANGE, HOT, AMBER, GOLD, RED = '#FF7A1F', '#FF4A17', '#FFB03A', '#FFD257', '#FF2A2F'
WARM, COOL, FLOOD = '#FFDDA0', '#CFE6FF', '#FFC98A'
LEAF, LEAF2, LEAF3 = '#2C7A4A', '#1F6A45', '#3C8F48'  # green spheres become tree crowns


# --------------------------------------------------------------- shorthands
def _p(shape, color, e=None, g=None, **k):
    d = dict(shape=shape, color=color, **k)
    if e:
        d.update(emissive=e, glow=1.0 if g is None else g)
    return d


def r(v, n=2):
    return round(float(v), n)


def box(x, y, z, w, h, d, color, e=None, g=None, **k):
    """Box standing on y."""
    return _p('box', color, e, g, pos=[r(x), r(y + h / 2, 3), r(z)], size=[r(w), r(h), r(d)], **k)


def cyl(x, y, z, rad, h, color, e=None, g=None, top=None, seg=12, **k):
    if top is not None:
        k.update(rBottom=r(rad), rTop=r(top))
    else:
        k['r'] = r(rad)
    return _p('cylinder', color, e, g, pos=[r(x), r(y), r(z)], height=r(h), seg=seg, **k)


def ball(x, y, z, rad, color, e=None, g=None, seg=8, rings=5, **k):
    if isinstance(rad, (list, tuple)):
        k['radii'] = [r(v) for v in rad]
    else:
        k['r'] = r(rad)
    return _p('sphere', color, e, g, pos=[r(x), r(y), r(z)], seg=seg, rings=rings, **k)


def beam(a, b, t, color, e=None, g=None, **k):
    return _p('beam', color, e, g, **{'from': [r(v) for v in a], 'to': [r(v) for v in b]}, thick=r(t), **k)


def tube(a, b, t, e, g=2.0, **k):
    """Neon tube."""
    return beam(a, b, t, e, e, g, **k)


def gable(x, y, z, w, h, d, color, e=None, g=None, **k):
    return _p('gable', color, e, g, pos=[r(x), r(y), r(z)], size=[r(w), r(h), r(d)], **k)


def arch(x, y, z, w, h, d, ow, oh, color, e=None, g=None, **k):
    return _p('arch', color, e, g, pos=[r(x), r(y), r(z)], size=[r(w), r(h), r(d)], opening=[r(ow), r(oh)], **k)


def torus(x, y, z, rad, t, color, e=None, g=None, axis='z', seg=20, sides=4):
    return _p('torus', color, e, g, pos=[r(x), r(y), r(z)], r=r(rad), tube=r(t), axis=axis, seg=seg, sides=sides)


def poly(pts, t, color, e=None, g=None, **k):
    return [beam(a, b, t, color, e, g, **k) for a, b in zip(pts, pts[1:])]


def row(part, n, step):
    part['repeat'] = dict(n=int(n), step=[r(v, 3) for v in step])
    return part


def ring(part, n, rad, center=(0, 0), rz=None, a0=0, a1=360):
    part['around'] = dict(n=int(n), r=r(rad), center=[r(center[0]), r(center[1])], **{'from': a0, 'to': a1})
    if rz:
        part['around']['rz'] = r(rz)
    return part


def mix(a, b, t):
    A, B = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b))
    return '#' + ''.join(f'{round(p + (q - p) * t):02X}' for p, q in zip(A, B))


def grad(cols, t):
    t = min(max(t, 0), .9999) * (len(cols) - 1)
    return mix(cols[int(t)], cols[int(t) + 1], t - int(t))


def moved(parts, dx=0, dy=0, dz=0):
    """Shifted copies; `around` parts move with their circle."""
    out = []
    for p in parts:
        q = dict(p)
        if 'around' in q:
            c = q['around']['center']
            q['around'] = dict(q['around'], center=[r(c[0] + dx), r(c[1] + dz)])
            for k in ('pos', 'from', 'to'):
                if k in q:
                    q[k] = [q[k][0], r(q[k][1] + dy, 3), q[k][2]]
            out.append(q)
            continue
        for k in ('pos', 'from', 'to'):
            if k in q:
                q[k] = [r(q[k][0] + dx), r(q[k][1] + dy, 3), r(q[k][2] + dz)]
        out.append(q)
    return out


GLYPH = {'H': [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, .5), (1, .5)]], 'U': [[(0, 1), (0, 0), (1, 0), (1, 1)]],
         'A': [[(0, 0), (.5, 1), (1, 0)], [(.22, .4), (.78, .4)]], 'T': [[(0, 1), (1, 1)], [(.5, 1), (.5, 0)]],
         'S': [[(1, 1), (0, 1), (0, .5), (1, .5), (1, 0), (0, 0)]], 'G': [[(1, 1), (0, 1), (0, 0), (1, 0), (1, .5), (.5, .5)]],
         'K': [[(0, 0), (0, 1)], [(1, 1), (0, .45), (1, 0)]], 'I': [[(.5, 0), (.5, 1)]], 'O': [[(0, 0), (0, 1), (1, 1), (1, 0), (0, 0)]],
         'M': [[(0, 0), (0, 1), (.5, .4), (1, 1), (1, 0)]], 'N': [[(0, 0), (0, 1), (1, 0), (1, 1)]], 'L': [[(0, 1), (0, 0), (1, 0)]]}


def neon_text(word, x, y, z, h, e, g=2.4, face=1):
    """Neon lettering centred on x, read from +z (face=-1: read from -z)."""
    w, gap, out = h * .6, h * .95, []
    for i, c in enumerate(word):
        x0 = (i - (len(word) - 1) / 2) * gap - w / 2
        for st in GLYPH.get(c, []):
            out += poly([(x + face * (x0 + a * w), y + b * h, z) for a, b in st], h * .13, e, e, g)
    return out


# ------------------------------------------------------------ street pieces
SHOP = [('#E8A08C', '#1F8F86'), ('#8FC7B5', '#C2452F'), ('#EFC873', '#2B6E8F'), ('#9DB4DC', '#E07A35'), ('#E7B4C6', '#3C7F5A'),
        ('#B9A3DC', '#E8C35A'), ('#F0E3C4', '#B23A48'), ('#7FC0CF', '#A63F6B'), ('#F2A65A', '#245F6A'), ('#C8D78A', '#7A3F8F')]


def shophouse(w, h, k, depth=9.0):
    """One narrow shophouse, front face at z = 0, body behind it: five-foot
    way with a lit shop, shuttered windows, stucco cornice and tiled roof."""
    wall, shut = SHOP[k % len(SHOP)]
    lamp = (AMBER, WARM, '#FF9A4A', GOLD)[k % 4]
    pale = mix(wall, '#FFFFFF', .45)
    o = [box(0, 3.5, -.2, w, h - 3.5, .5, wall, wall, .34), box(0, 0, -.5, w, 3.6, .12, DARK, lamp, .85),
         box(-w / 2, 0, .02, .62, 3.5, .7, pale, wall, .45), box(0, 3.35, .15, w, .5, .8, pale, wall, .6), box(0, h - .45, .1, w, .5, .8, pale, wall, .62),
         gable(0, h, -depth / 2 + .3, depth + .8, 2.1, w, '#9A4A34', HOT, .14, yaw=90)]
    for y, hh in (((4.35, 2.05), (7.2, 2.05)) if h > 9.6 else ((4.5, min(2.6, h - 5.6)),)):
        o += [box(0, y, .1, w * .88, hh, .16, shut, shut, .5), row(box(-w * .29, y + .12, .16, w * .13, hh - .24, .16, DARK, lamp, 1.1), 3, [w * .29, 0, 0])]
    if k % 3 == 0:   # canvas awning over the kerb
        o.append(box(0, 2.95, 1.05, w * .9, .16, 1.7, (RED, '#1F8F6A', ORANGE)[k % 9 // 3], (RED, EMERALD, ORANGE)[k % 9 // 3], .55))
    return o


def lantern(x, y, z, s, e=RED, g=1.7):
    return [ball(x, y, z, [s, s * .82, s], e, e, g, seg=7, rings=4), cyl(x, y + s * .74, z, s * .42, s * .2, GOLD, GOLD, 1.4, seg=6), box(x, y - s * 1.75, z, s * .16, s * .85, s * .16, GOLD, GOLD, 1.5)]


def swallow_roof(x, y, z, w, h, d, tiles='#1F7F6A', e=EMERALD, ridge=GOLD, g=.3):
    """Hokkien temple roof, ridge along x, with upswept swallowtail ends."""
    o = [gable(x, y, z, d, h, w, tiles, e, g, yaw=90)]
    for zz in (-1, 1):  # eave tubes
        o.append(tube((x - w / 2, y + .05, z + zz * d / 2), (x + w / 2, y + .05, z + zz * d / 2), .3, ridge, 1.5))
    pts = [(-.62, 1.0), (-.5, .42), (-.34, .12), (0, 0), (.34, .12), (.5, .42), (.62, 1.0)]
    o += poly([(x + a * w, y + h + .15 + b * h * .75, z) for a, b in pts], .5, ridge, ridge, 1.5)
    n = max(5, int(w / 3))  # tile ribs down the front slope
    for zz in (-1, 1):
        o.append(row(beam((x - w / 2 + .6, y + h, z), (x - w / 2 + .6, y + .1, z + zz * d / 2), .22, mix(tiles, '#FFFFFF', .2), e, g + .25), n, [(w - 1.2) / (n - 1), 0, 0]))
    return o


def paifang(word):
    """Festive street gate; clear opening 15.4 x 9."""
    o = []
    for s in (-1, 1):
        o += [box(s * 8.6, 0, 0, 1.9, 1.5, 2.6, STONE, FLOOD, .4), cyl(s * 8.6, 1.5, 0, .7, 9.6, '#B4202A', RED, .75, seg=10),
              cyl(s * 8.6, 3.2, 0, .8, .4, GOLD, GOLD, 1.5, seg=10), cyl(s * 8.6, 8.2, 0, .8, .4, GOLD, GOLD, 1.5, seg=10)]
        for i in range(12):  # little dragon curling up the column
            a, b = i * .9, (i + 1) * .9
            o.append(tube((s * 8.6 + .95 * math.cos(a), 1.8 + i * .5, .95 * math.sin(a)), (s * 8.6 + .95 * math.cos(b), 2.3 + i * .5, .95 * math.sin(b)), .28, EMERALD, 1.5))
    o += [box(0, 9.3, 0, 21.4, 1.0, 1.7, '#A81E28', RED, .6), box(0, 10.3, 0, 21.8, .3, 2.0, GOLD, GOLD, 1.3),
          box(0, 10.6, 0, 13.2, 3.2, 1.2, '#7A1420', RED, .3)]
    for z, f in ((.75, 1), (-.75, -1)):
        o += neon_text(word, 0, 11.1, z, 2.1, GOLD, 2.5, face=f)
        o.append(row(box(-9.2, 9.55, z * 1.2, 1.2, .5, .16, GOLD, GOLD, 1.3), 10, [2.044, 0, 0]))
    o += swallow_roof(0, 13.9, 0, 15.4, 2.0, 5.0)
    for s in (-1, 1):
        o += swallow_roof(s * 9.0, 10.7, 0, 5.4, 1.5, 4.2)
    return o


def palm(x, z, h, k, y=0.0):
    """Sea-side palm."""
    lean = .8 * math.cos(k)
    o = [beam((x, y, z), (x + lean, y + h, z + lean * .5), .42, '#6B5A48', FLOOD, .22)]
    cx, cz = x + lean, z + lean * .5
    o += [ring(beam((0, y + h, -2.9), (0, y + h + .9, -1.3), .6, '#2F9E5A', EMERALD, .3), 6, 3.0, (cx, cz), a0=k * 40, a1=k * 40 + 360),
          ring(beam((0, y + h + .9, -1.3), (0, y + h - .6, .7), .4, '#2F9E5A', EMERALD, .42), 6, 3.0, (cx, cz), a0=k * 40, a1=k * 40 + 360)]
    return o


def raintree(x, z, h, k, y=0.0, e=None):
    """Umbrella-shaped rain tree, up-lit from the trunk."""
    w = h * .55
    o = [cyl(x, y, z, .55, h * .55, '#5B4636', e or FLOOD, .35, top=.35, seg=6)]
    for i in range(2):
        a = k + i * 2.9
        q = (x + w * .5 * math.cos(a), z + w * .5 * math.sin(a))
        o += [beam((x, y + h * .5, z), (q[0], y + h * .78, q[1]), .3, '#5B4636', e or FLOOD, .3),
              ball(q[0], y + h * (.82 + .05 * (i % 2)), q[1], [w * .78, h * .17, w * .7], (LEAF, LEAF2, LEAF3)[i], seg=8, rings=4)]
    o.append(ball(x, y + h * .93, z, [w * .72, h * .15, w * .72], LEAF3, seg=8, rings=4))
    return o


# ------------------------------------------------------------ old Chinatown
def temple_hokkien():
    """Thian Hock Keng: three swallowtail halls behind a columned porch, stone
    lions, and the little octagonal pagoda beside it."""
    o = [box(0, 0, -11, 33, 1.0, 26, STONE, FLOOD, .35), box(0, 1.0, -13, 31, 6.2, 20, '#B5503C', HOT, .22),
         box(0, 1.0, -2.6, 29, 5.4, .5, DARK, AMBER, .9)]
    o += [row(box(-9.6, 1.0, -2.2, 3.6, 4.6, .4, '#8E1B22', RED, .8), 3, [9.6, 0, 0]),
          row(box(-9.6, 1.0, -1.95, .18, 4.6, .3, GOLD, GOLD, 1.3), 3, [9.6, 0, 0]),
          row(cyl(-14.2, 1.0, .6, .48, 6.0, '#D9D2C4', FLOOD, .6, seg=8), 8, [4.057, 0, 0])]
    for i in range(4):  # green dragons round the four centre columns
        x = -14.2 + 4.057 * (i + 2)
        o += [tube((x + .6 * math.cos(j * 1.3), 1.4 + j * .62, .6 + .6 * math.sin(j * 1.3)),
                   (x + .6 * math.cos(j * 1.3 + 1.3), 2.0 + j * .62, .6 + .6 * math.sin(j * 1.3 + 1.3)), .24, EMERALD, 1.4) for j in range(8)]
    o += [box(0, 6.9, .2, 31.5, .8, 2.2, '#A81E28', RED, .7), box(0, 7.7, .2, 31.8, .25, 2.5, GOLD, GOLD, 1.4)]
    o += swallow_roof(0, 8.0, -2.4, 21, 3.4, 9, tiles='#B4552F', e=HOT)
    for s in (-1, 1):
        o += swallow_roof(s * 13.2, 7.6, -2.4, 9.4, 2.7, 8, tiles='#B4552F', e=HOT)
    o += [box(0, 7.0, -15, 23, 4.6, 11, '#B5503C', HOT, .25)]
    o += swallow_roof(0, 11.6, -15, 27, 4.4, 14, tiles='#B4552F', e=HOT)
    o += [ball(0, 17.4, -15, 1.0, GOLD, HOT, 2.2, seg=8, rings=6)]
    for s in (-1, 1):  # twin ridge dragons facing the flaming pearl
        c = [(s * (10.5 - i * 1.25), 16.9 + .75 * math.sin(i * 1.25), -15) for i in range(8)]
        o += poly(c, .75, EMERALD, EMERALD, 1.1) + [ball(c[-1][0] - s * .4, c[-1][1] + .3, -15, [.9, .7, .6], EMERALD, LIME, 1.4, seg=7, rings=4)]
    o += [p for i in range(6) for p in lantern(-12.2 + 4.88 * i, 5.4, 1.9, .72)]
    for s in (-1, 1):  # stone lions
        o += [box(s * 5.0, 0, 3.6, 1.5, 1.3, 1.9, STONE, FLOOD, .5), ball(s * 5.0, 2.0, 3.6, [.6, .8, .8], PEARL, FLOOD, .7, seg=7, rings=4),
              ball(s * 5.0, 3.0, 4.1, .62, PEARL, FLOOD, .8, seg=7, rings=4)]
    # Chung Wen style pagoda, three octagonal storeys
    x, z, y = -23.5, -9.5, 0
    for i, (rr, hh, c, e) in enumerate(((5.2, 6.4, '#E5B36A', AMBER), (4.2, 5.2, '#6FC3B0', TEAL), (3.2, 4.4, '#E58FA6', PINK))):
        o += [cyl(x, y, z, rr, hh, c, e, .5, seg=8), ring(box(0, y + hh * .22, .05, rr * .3, hh * .5, .3, DARK, WARM, 1.5), 8, rr * .925, (x, z), a0=0),
              cyl(x, y + hh, z, rr * 1.5, 1.2, '#B4552F', HOT, .4, top=rr * .8, seg=8),
              ring(tube((0, y + hh + .1, .1), (0, y + hh + .9, 1.1), .22, GOLD, 1.6), 8, rr * 1.42, (x, z), a0=22.5, a1=382.5)]
        y += hh + 1.0
    o += [cyl(x, y, z, 2.6, 3.0, '#1F7F6A', EMERALD, .6, top=.2, seg=8), ball(x, y + 3.3, z, .55, GOLD, GOLD, 2, seg=6, rings=4)]
    return o


def shrine_minarets():
    """Nagore Dargah: white and green shrine, stacked corner minarets."""
    o = [box(0, 0, -7, 15.4, 8.0, 13, '#EFE8D8', CREAM, .5), box(0, 8.0, -7, 16, .6, 13.6, EMERALD, EMERALD, 1.0),
         row(arch(-4.9, 0, .1, 4.4, 5.6, .8, 2.7, 4.6, '#F5F0E2', CREAM, .75, seg=6), 3, [4.9, 0, 0]),
         row(box(-4.9, 0, -.3, 2.6, 4.4, .3, DARK, AMBER, 1.0), 3, [4.9, 0, 0]),
         row(box(-6.6, 6.0, .1, .5, 1.5, .4, TEAL, TEAL, 1.2), 12, [1.2, 0, 0]),
         row(box(-7.0, 8.6, -.4, .7, 1.1, .4, '#F5F0E2', CREAM, .8), 11, [1.4, 0, 0]),
         ball(0, 8.6, -7.5, [3.4, 3.2, 3.4], '#EFE8D8', EMERALD, .55, seg=12, rings=5, half=True), box(0, 11.7, -7.5, .25, 1.8, .25, GOLD, GOLD, 2)]
    for sx in (-1, 1):
        for z, hh in ((.6, 17), (-12.6, 14)):
            x = sx * 7.6
            for i in range(7):
                y = i * hh / 7
                w = 2.0 - i * .17
                o += [box(x, y, z, w, hh / 7 * .8, w, '#F5F0E2', CREAM, .7), box(x, y + hh / 7 * .8, z, w + .45, hh / 7 * .2, w + .45, EMERALD, EMERALD, 1.3)]
            o += [ball(x, hh + .5, z, [.8, 1.0, .8], '#F5F0E2', CREAM, 1.0, seg=7, rings=4), box(x, hh + 1.4, z, .18, 1.3, .18, GOLD, GOLD, 2)]
    return o


# ------------------------------------------------------------ Marina Bay
def sea_lion(jet_len=46.0):
    """Our own fountain spirit: a lion's head with a glowing mane on an upright
    fish, tail curled high behind, spouting a long arc of water along +z."""
    o = [cyl(0, 0, 0, 10.5, 1.4, STONE, CYAN, .25, seg=18), cyl(0, 1.4, 0, 8.4, 1.0, '#B8C4CC', CYAN, .4, seg=18),
         ring(ball(0, 2.0, 0, [1.7, 2.6, 1.1], '#7FE3F2', CYAN, .85, seg=6, rings=3, half=True), 12, 8.0),
         ring(ball(0, 2.2, 0, [1.3, 3.6, .9], PEARL, '#9FF3FF', .9, seg=6, rings=3, half=True), 10, 5.6, a0=12, a1=372),
         ring(tube((-2.3, 1.45, 0), (2.3, 1.45, 0), .3, CYAN, 2.4), 14, 10.3)]
    # body: stacked, swelling at the chest, leaning slightly forward
    prof = [(2.2, 3.9, -.9), (4.6, 4.3, -.75), (7.0, 4.25, -.5), (9.4, 3.95, -.2), (11.8, 3.6, .1), (14.2, 3.5, .4)]
    for i, ((y, a, z), (y2, b, _)) in enumerate(zip(prof, prof[1:])):
        o.append(cyl(0, y, z, a, y2 - y + .2, PEARL, '#BFEFFF', .42, top=b, seg=14))
    for i in range(6):  # rows of fish scales
        y = 3.2 + i * 1.75
        k = y / 2.4 - .9
        rr = 4.35 - .08 * i
        o.append(ring(ball(0, y, .05, [1.0, 1.25, .42], grad((TEAL, CYAN, '#C9F7FF'), i / 5), grad((EMERALD, TEAL, CYAN), i / 5), .95, seg=5, rings=3, half=True),
                      11, rr, (0, -.85 + .2 * i), a0=16.4 * (i % 2), a1=360 + 16.4 * (i % 2)))
    # side fins
    for s in (-1, 1):
        for j in range(4):
            o.append(beam((s * 3.6, 7.6 - j * .5, .5), (s * (7.4 - j * .5), 10.6 - j * 1.9, 1.3 - j * .8), .75, TEAL, EMERALD, 1.0))
    # tail curling up behind, with a wide fluke
    tail = [(0, 2.6, -3.4), (0, 2.5, -7.2), (0, 4.4, -10.4), (0, 8.0, -11.9), (0, 11.8, -11.2), (0, 14.4, -9.4)]
    for i, (a, b) in enumerate(zip(tail, tail[1:])):
        o += [beam(a, b, 3.9 - i * .58, PEARL, '#BFEFFF', .45), beam((0, a[1] + .3, a[2] - 1.7 + .24 * i), (0, b[1] + .3, b[2] - 1.7 + .24 * i), .5, EMERALD, EMERALD, 1.8)]
    for s in (-1, 1):
        for j, (dx, dy, dz) in enumerate(((5.6, 5.0, 1.2), (4.2, 6.6, .6), (2.0, 7.0, .2), (6.0, 2.6, 1.6))):
            o.append(beam((0, 14.0, -9.6), (s * dx, 14.0 + dy, -9.6 + dz), 1.15 - .12 * j, (TEAL, VIOLET, PURPLE, TEAL)[j], (TEAL, VIOLET, PURPLE, EMERALD)[j], 1.2))
    # head
    hy, hz = 18.4, 1.6
    o += [ball(0, hy, hz, [3.7, 3.7, 3.6], PEARL, '#E8F6FF', .6, seg=14, rings=8), ball(0, hy - 1.1, hz + 3.0, [2.05, 1.5, 2.0], PEARL, '#E8F6FF', .7, seg=10, rings=6),
          ball(0, hy - 2.95, hz + 2.3, [1.55, .75, 1.7], PEARL, '#E8F6FF', .6, seg=10, rings=4), ball(0, hy - 2.1, hz + 3.4, [1.35, .75, 1.6], '#062C3A', CYAN, 1.6, seg=8, rings=4),
          ball(0, hy - .25, hz + 4.75, [.85, .55, .5], '#3A2A3A', HOT, .5, seg=7, rings=4)]
    for s in (-1, 1):
        o += [ball(s * 1.6, hy + .75, hz + 3.0, [.75, .62, .5], DARK, seg=8, rings=4), ball(s * 1.62, hy + .78, hz + 3.35, .46, ORANGE, ORANGE, 2.8, seg=7, rings=4),
              beam((s * .7, hy + 1.35, hz + 3.35), (s * 2.6, hy + 2.05, hz + 2.6), .62, PEARL, '#E8F6FF', .8),
              ball(s * 2.9, hy + 3.2, hz + .4, [1.1, 1.3, .7], PEARL, '#E8F6FF', .7, seg=8, rings=5), ball(s * 2.9, hy + 3.1, hz + .85, [.6, .8, .5], HOT, HOT, 1.0, seg=6, rings=4),
              box(s * .55, hy - 2.75, hz + 4.4, .3, .8, .3, PEARL, PEARL, 1.2)]
    # mane: three rings of flame locks, gold to hot orange
    for q, (n, rr, zz, ln, c) in enumerate(((13, 3.7, hz + .9, 2.4, GOLD), (15, 4.1, hz - .7, 3.2, AMBER), (14, 3.6, hz - 2.2, 3.4, ORANGE))):
        for i in range(n):
            a = 2 * math.pi * (i + .5 * (q % 2)) / n + math.pi / 2
            c1, s1 = math.cos(a), math.sin(a)
            wide = 1.0 + .25 * max(0, -s1)
            o += [beam((rr * c1, hy + rr * s1, zz), ((rr + ln * .55 * wide) * c1, hy + (rr + ln * .55 * wide) * s1, zz - .8), 1.45 - .1 * q, c, c, 1.0),
                  beam(((rr + ln * .5 * wide) * c1, hy + (rr + ln * .5 * wide) * s1, zz - .75), ((rr + ln * wide) * c1, hy + (rr + ln * wide) * s1 - .3, zz - 1.9), .8, c, mix(c, '#FFFFFF', .3), 1.5)]
    # the jet: y = y0 + m u - k u^2
    y0, z0 = hy - 2.1, hz + 4.6
    k = (y0 + 9.5) / (jet_len - z0) ** 2
    m = 9.5 / (jet_len - z0)
    f = lambda u: (0, y0 + m * u - k * u * u, z0 + u)
    n = 16
    us = [(jet_len - z0) * i / n for i in range(n + 1)]
    o += [beam(f(a), f(b), .95 + 1.0 * i / n, '#D9FBFF', '#BFF8FF', 1.5) for i, (a, b) in enumerate(zip(us, us[1:]))]
    for s in (-1, 1):
        o += [tube((s * (.55 + .06 * i), f(a)[1] + .25, f(a)[2]), (s * (.61 + .06 * i), f(b)[1] + .25, f(b)[2]), .24, CYAN, 2.6) for i, (a, b) in enumerate(zip(us, us[1:]))]
    o += [ring(tube((0, .1, -.6), (0, 3.6, 1.6), .42, '#CFFBFF', 1.8), 9, 2.0, (0, jet_len)), torus(0, .25, jet_len, 4.2, .2, CYAN, CYAN, 1.8, axis='y', seg=18),
          torus(0, .2, jet_len, 7.2, .16, CYAN, CYAN, 1.2, axis='y', seg=22)]
    return o


def durian_dome(rx, ry, rz, e=AMBER, rows=9, n=30):
    """Glass shell under a coat of pointed sun-shades: the 'durian' theatres."""
    o = [ball(0, 2.2, 0, [rx, ry, rz], '#3B2E1C', e, .7, seg=22, rings=6, half=True), cyl(0, 0, 0, rx * 1.05, 2.4, STONE, WARM, .5, seg=24, stretch=[1, r(rz / rx, 3)]),
         ring(box(0, .4, .2, 2.4, 1.7, .3, DARK, WARM, 1.8), 20, rx * 1.05, rz=rz * 1.05)]
    for j in range(rows):
        t = math.radians(1 + 84 * j / rows)
        c, s = math.cos(t), math.sin(t)
        m = max(6, int(round(n * (.22 + .78 * c))))
        y = 2.2 + ry * s
        col = grad((HOT, ORANGE, AMBER, GOLD, '#FFF0B8'), j / (rows - 1))
        a = 180 / m * (j % 2)
        k = dict(rz=rz * c, a0=a, a1=a + 360)
        w = 4.3 * (.6 + .4 * c)
        o += [ring(cyl(0, y - 2.2, .6 * c, w, 7.6 * (.65 + .35 * c), '#B99A66', col, .62 if j % 2 else .9, top=0, seg=4), m, rx * c, **k),
              ring(cyl(0, y + 2.0, .95 * c, w * .32, 4.4 * (.65 + .35 * c), col, col, 2.0, top=0, seg=4), m, rx * c, **k)]
    return o


def wheel(R=75.0, hub=88.0, n=28):
    """Giant observation wheel, axle along z."""
    o = []
    cols = (EMERALD, TEAL, CYAN, VIOLET, MAGENTA, HOT, ORANGE, GOLD, LIME, EMERALD)
    P = lambda a, rr, z: (rr * math.cos(a), hub + rr * math.sin(a), z)
    m = n * 2
    for z in (-2.4, 2.4):
        o += [beam(P(2 * math.pi * i / m, R, z), P(2 * math.pi * (i + 1) / m, R, z), 1.35, STEEL, grad(cols, i / m), 1.9) for i in range(m)]
    o += [beam(P(2 * math.pi * i / n, R - 3.8, 0), P(2 * math.pi * (i + 1) / n, R - 3.8, 0), .6, STEEL, COOL, 1.0) for i in range(n)]
    for i in range(n):
        a = 2 * math.pi * i / n
        o += [beam(P(a, 3, -4 if i % 2 else 4), P(a, R - 1, 0), .34, STEEL, grad(cols, i / n), .9), beam(P(a, R, -2.4), P(a, R, 2.4), .7, STEEL, COOL, .8)]
        q = P(a, R + 4.2, 0)
        o += [ball(*q, [2.3, 2.1, 3.9], '#DDE8F2', mix(COOL, grad(cols, i / n), .45), 1.3, seg=7, rings=4)]
    o += [cyl(0, hub - 3.0, 0, 3.0, 6.0, STEEL, COOL, .8, seg=10), beam((0, hub, -11), (0, hub, 11), 3.4, STEEL, COOL, .7), torus(0, hub, 5.6, 4.6, .5, VIOLET, VIOLET, 2.4, seg=14),
          torus(0, hub, -5.6, 4.6, .5, VIOLET, VIOLET, 2.4, seg=14)]
    for z in (-1, 1):
        for s in (-1, 1):
            o += [beam((s * 30, 0, z * 21), (0, hub, z * 10), 2.8, '#C7D3E0', COOL, .5), tube((s * 30, 0, z * 22.6), (0, hub, z * 11.6), .4, TEAL, 1.8)]
    o += [cyl(0, 0, 0, 44, 9, '#5C6880', COOL, .22, seg=26, stretch=[1, .72]), cyl(0, 9, 0, 45, 1, STEEL, TEAL, 1.2, seg=26, stretch=[1, .72]),
          ring(box(0, 2, .1, 6.5, 4.6, .3, DARK, WARM, 1.0), 26, 44, rz=31.7)]
    return o


def lotus_museum():
    """Ten-fingered lotus over a lily pond."""
    o = [cyl(0, 0, 0, 40, .25, '#0B3A44', TEAL, .35, seg=28), torus(0, .4, 0, 40, .35, EMERALD, EMERALD, 1.8, axis='y', seg=36),
         cyl(0, 0, 0, 7, 9, STEEL, VIOLET, .8, seg=12), ring(beam((0, 0, 3), (0, 8, -2), .8, STEEL, COOL, .7), 10, 8)]
    size = (1.0, .82, .7, .62, .6, .66, .78, .92, 1.08, 1.16)
    prof = [(4, 7.0), (12, 6.2), (19.5, 7.8), (26, 12), (30.8, 18.2), (33.8, 25.6), (35.2, 33), (35.5, 40), (35, 46.5)]
    thick = (9.4, 9.9, 10.1, 10.0, 9.6, 9.0, 8.3, 7.5)
    for i, k in enumerate(size):
        a = 2 * math.pi * i / 10 + .2
        c, s = math.cos(a), math.sin(a)
        reach = .8 + .2 * k
        P = [(q * reach * c, 6.5 + (y - 6.2) * k, q * reach * s) for q, y in prof]
        glow = grad((MAGENTA, PURPLE, CYAN, VIOLET, MAGENTA), i / 10)
        for j, (u, v) in enumerate(zip(P, P[1:])):
            t = thick[j] * (.82 + .18 * k)
            d = [v[q] - u[q] for q in range(3)]
            v2 = [v[q] + d[q] * .1 for q in range(3)]
            o.append(beam(u, v2, t, '#F2F0F6', mix('#FFFFFF', glow, .45), .62))
            # glowing seam along the back of the finger
            out = t * .5 + .1
            o.append(beam((u[0] + out * c * .75, u[1] - out * .7, u[2] + out * s * .75), (v[0] + out * c * .95, v[1] - out * .4 * (1 - j / 8), v[2] + out * s * .95), .4, glow, glow, 1.9))
        o.append(beam(P[-1], (P[-1][0], P[-1][1] + 1.6, P[-1][2]), thick[-1] * (.8 + .18 * k) * .82, '#FFFFFF', glow, 2.0))
    for i in range(14):  # lily lights in the pond
        a, q = i * 2.4, 20 + (i * 7) % 17
        o.append(ball(q * math.cos(a), .5, q * math.sin(a), [1.1, .5, 1.1], PINK, (PINK, WARM, CYAN)[i % 3], 1.6, seg=7, rings=3, half=True))
    return o


def tower_leaning(L, wbase, H=193.0, gap=8.2, inner=10.2, edge=EMERALD, street=True):
    """One of the three hotel towers seen along its length (z): an upright slab
    at -x and a curved one at +x that leans on it. The street runs between."""
    T = 11.0
    n = max(3, int(round(L / T)))
    tz = L / n
    o = []
    west = [(-gap - T / 2, -.5), (-gap - T / 2 + 1.0, 92), (-gap - T / 2 + 2.5, H)]
    top = -gap + T / 2 + 2.6
    e0 = inner + T / 2 + (wbase - 33) * .22
    east = [(e0, -.5), (e0 - 1.2, 16), (e0 - 4.8, 36), (e0 - 9.4, 58), (top + 2.2, 88), (top + .4, 120), (top, H)]
    for prof, col, em in ((west, '#5B7896', '#7FB4E8'), (east, '#5E8E86', '#8FE0C0')):
        for (x0, y0), (x1, y1) in zip(prof, prof[1:]):
            for j in range(n):
                z = -L / 2 + tz * (j + .5)
                o.append(beam((x0, y0, z), (x1, y1 + .3, z), T, col, em, .16))
    # lit floors; the outer faces carry the city-side windows
    X = lambda prof, y: next(a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in zip(prof, prof[1:]) if y <= b[1])
    for i in range(27):
        y = 8 + i * 6.8
        xw, xe = X(west, y), X(east, y)
        k = (i * 2654435761 % 97) / 97
        c = (AMBER, WARM, '#FFC27A', WARM, COOL)[i % 5]
        o.append(box(xw - T / 2 - .12, y, 0, .3, 1.9, L - 1.4, '#2A3444', c, .62 + .5 * k))
        if y < 90 and street:
            o.append(box(xw + T / 2 + .12, y, 0, .3, 1.2, L - 1.4, '#2A3444', c, .5 + .3 * k))
            o.append(box(xe - T / 2 - .16, y, 0, .3, 1.2, L - 1.4, '#2A3444', TEAL, .5 + .3 * k))
        o.append(box(xe + T / 2 + .14, y, 0, .3, 1.6, L - 1.4, '#22403A', (EMERALD, WARM, LIME)[i % 3], .4 + .4 * k))
        for zz in (-1, 1) if i % 2 else ():  # slab ends
            o += [box(xw, y, zz * (L / 2 + .1), T * .62, 2.6, .3, '#2A3444', c, .55 + .4 * k), box(xe, y, zz * (L / 2 + .1), T * .62, 2.6, .3, '#22403A', c, .5 + .4 * k)]
    nb = max(5, int(L / 6.5))  # vertical fins chop the floors into rooms
    for j in range(nb + 1):
        z = -L / 2 + .7 + (L - 1.4) * j / nb
        o += [beam((a[0] - T / 2 - .3, a[1], z), (b[0] - T / 2 - .3, b[1], z), .75, '#3C5068', '#7FB4E8', .12) for a, b in zip(west, west[1:])]
    for zz in (-1, 1):  # neon outline of the leaning silhouette
        z = zz * (L / 2 + .3)
        for prof, s in ((west, -1), (west, 1), (east, -1), (east, 1)):
            if prof is west and s > 0 or prof is east and s < 0:
                pts = [(x + s * T / 2, y, z) for x, y in prof if y <= 92]
            else:
                pts = [(x + s * T / 2, y, z) for x, y in prof]
            o += poly(pts, .85, edge, edge, 1.9)
    # light ribs over the street inside the atrium
    m = max(3, int(L / 12))
    for j in range(m + 1) if street else ():
        z = -L / 2 + 2 + (L - 4) * j / m
        y = 19.5
        c = grad((EMERALD, VIOLET, MAGENTA), j / m)
        o += [tube((X(west, 2) + T / 2 + .3, 1, z), (X(west, y) + T / 2 + .3, y, z), .42, c, 2.2), tube((X(east, 2) - T / 2 - .3, 1, z), (X(east, y) - T / 2 - .3, y, z), .42, c, 2.2),
              tube((X(west, y) + T / 2 + .3, y, z), (X(east, y) - T / 2 - .3, y, z), .42, c, 2.2)]
    return o


def sky_ship(poly_xz, y=194.0):
    """The boat-shaped park across the tower tops (outline in local x, z)."""
    P = [[r(a, 1), r(b, 1)] for a, b in poly_xz]
    o = [_p('prism', '#8FA2B8', '#D8E6FF', .42, points=P, y0=y, y1=y + 7, top=1.07), _p('prism', '#C9D6E6', '#F4F7FF', .75, points=P, y0=y + 7, y1=y + 10, top=1.0)]
    edge = P + P[:1]
    n = len(P)
    cx, cz = sum(p[0] for p in P) / n, sum(p[1] for p in P) / n
    k = 1.07
    e2 = [(cx + (a - cx) * k, y + 7, cz + (b - cz) * k) for a, b in edge]
    for i, (a, b) in enumerate(zip(e2, e2[1:])):
        if math.dist(a, b) > .5:
            o += [tube(a, b, 1.5, CYAN if i % 2 else TEAL, 2.0), tube((a[0], y + 10.6, a[2]), (b[0], y + 10.6, b[2]), .7, VIOLET, 2.0)]
    return o


def supertree(x, z, h, R, tr=2.0, cols=(EMERALD, VIOLET), n=14, y=0.0, trunk='#5A2A58', glow=.55, bare=False):
    """Steel supertree: planted trunk, rods flaring into a wire canopy."""
    c0, c1 = cols
    C = (x, z)
    fork, lip = y + h * .68, y + h
    # glow >= .7 keeps the renderer from laying its stone courses on a trunk
    dim = lambda c, k: mix(c, '#0A0618', k)
    o = [cyl(x, y, z, tr * 1.45, h * .3, trunk, dim(c1, .6), .75, top=tr * 1.08, seg=10), cyl(x, y + h * .3, z, tr * 1.08, h * .42, trunk, dim(c1, .45), .75, top=tr * .95, seg=10),
         cyl(x, y + h * .72, z, tr * .95, h * .2, '#3A2346', dim(c0, .35), max(.75, glow), top=tr * 1.7, seg=10)]
    if not bare:
        o += [ring(box(0, y + h * .06, .05, tr * .6, h * .5, .3, LEAF2, EMERALD, .5), 5, tr * 1.28, C), ring(box(0, y + h * .2, .05, tr * .5, h * .46, .3, '#8E2F6B', MAGENTA, .75), 5, tr * 1.14, C, a0=36, a1=396)]
    A = lambda part, rr, off=0: ring(part, n, rr, C, a0=off, a1=360 + off)
    t = .16 + R * .022
    # rods: (radius, height) from the ground up into the crown
    q = [(tr * 1.75, y), (tr * 1.3, y + h * .42), (tr * 1.35, fork), (R * .4, y + h * .855), (R * .72, y + h * .945), (R, lip)]
    for i, ((a, ya), (b, yb)) in enumerate(zip(q, q[1:])):
        c = grad((c1, mix(c1, c0, .5), c0), i / 4)
        if i < 3 or i == 3:
            if i or n > 11:
                o.append(A(beam((0, ya, a - b), (0, yb, 0), t * (1.3 if i < 2 else 1.1), c, c, (.8, 1.0, 1.4, 1.7)[i]), b))
    # the last stretch forks into a Y, giving the filigree edge
    w1, w2 = math.pi * q[4][0] / n, math.pi * R / n
    for s in (-1, 1):
        o.append(A(beam((0, q[4][1], q[4][0] - R), (s * w2 * .98, lip, 0), t * .85, c0, c0, 2.0), R))
        if n > 13:
            o.append(A(beam((s * w1, q[4][1], q[4][0] - R), (0, lip, 0), t * .7, c1, c1, 1.7), R))
    for rr, yy, c, k in ((q[3][0], q[3][1], c1, 1.6), (q[4][0], q[4][1], c1, 1.8), (R, lip, c0, 2.4))[n < 12:]:
        w = 2 * math.pi * rr / n
        o.append(A(tube((-w / 2, yy, 0), (w / 2, yy, 0), t * (1.35 if rr == R else .9), c, k), rr))
    o.append(ball(x, y + h * .93, z, [tr * 1.5, tr * .8, tr * 1.5], c0, c0, 1.8, seg=7, rings=3))
    return o


def glass_dome(rx, ry, rz, ribs=13, e=TEAL, rib=PEARL, glow=1.3, skew=0.0):
    """Ribbed conservatory shell, long axis x, with a lit jungle inside."""
    o = [ball(0, 0, 0, [rx, ry, rz], '#7FD9D0', e, .16, seg=22, rings=7, half=True, alpha=.24, rough=.1), cyl(0, 0, 0, rx * 1.01, 1.6, STONE, e, .9, seg=30, stretch=[1, r(rz / rx, 3)])]
    m = 8
    k1 = 1.014
    for i in range(ribs):
        u = -1 + 2 * (i + .5) / ribs
        k = math.sqrt(1 - u * u)
        pts = [(rx * u + skew * k * math.sin(math.pi * j / m) * 6, k1 * ry * k * math.sin(math.pi * j / m) + .1, k1 * rz * k * math.cos(math.pi * j / m)) for j in range(m + 1)]
        o += poly(pts, .62, rib, mix(rib, e, .3), glow)
    for v in (30, 62, 118, 150):  # purlins
        a = math.radians(v)
        pts = [(rx * math.sin(b), ry * math.cos(b) * math.sin(a), rz * math.cos(b) * math.cos(a)) for b in (math.radians(-80 + 160 * j / 9) for j in range(10))]
        o += poly(pts, .34, e, e, 1.2)
    return o

"""Small building blocks for the Venice models. Local frame: y up, +z = front,
+x to the LEFT when looking along +z."""
import math

# ------------------------------------------------------------------ colours
ISTRIA, MARBLE, BRICK, ROSE, OCHRE, RED, CREAM, SALMON = '#E4DACA', '#EFE6DA', '#A9573F', '#D98C80', '#CB8B42', '#A63A2C', '#D9BE94', '#E0A183'
TILE, LEAD, COPPER, IRON, DARK, WOOD, OAK, TAR = '#B4532F', '#7F90A6', '#4F9C93', '#39465A', '#1B2030', '#7A4A2B', '#9A6A3C', '#14161F'
GOLD, AMBER, LAMP, MILK, LIT, CANDLE = '#FFC75A', '#FFAE3C', '#FFB48A', '#FFF1DE', '#FFC98A', '#FF9C3E'
TEAL, AQUA, RUBY, CORAL, COBALT, VIOLET, LILAC, ROSEGOLD = '#12B8B0', '#4FF0E0', '#FF2E57', '#FF6F5E', '#2A62FF', '#9A4DFF', '#C79BFF', '#FF9E86'
WHITE = '#FFF4E4'  # paint and cloth; MILK is the lit stone
GLASS = [TEAL, RUBY, AMBER, COBALT, VIOLET, CORAL]


def r3(v):
    return round(float(v), 3)


def shade(c, k):
    return '#' + ''.join(f'{max(0, min(255, round(int(c[i:i + 2], 16) * k))):02X}' for i in (1, 3, 5))


# Tuned in the game: white trim must stay stone and windows amber, both burn
# out to flat white with a pale emissive.
LAMPLIT = {LIT, '#FFA85C', '#FFB66E', '#FFBE78', '#FFBE80', '#FFB56B', '#FFB066', '#FFAE6B', '#FFA868', '#FFB765', '#FFC06A', '#FFB05A', '#FFB040'}


def _p(shape, color, e=None, g=None, **k):
    g = 1.0 if g is None else g
    if e == MILK and .45 <= g <= 1.12:
        e, g = '#E2B88C', g * .52
        color = '#D8CBBA' if color == MARBLE else color
    elif e in LAMPLIT and g > .55:
        e, g = '#FF9236', g * .8
    elif e == LAMP and g > 1.8:
        g *= .72
    d = dict(shape=shape, color=color, **k)
    if e:
        d.update(emissive=e, glow=r3(g))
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
    return _p('beam', color, e, g, **{'from': [r3(v) for v in a], 'to': [r3(v) for v in b]}, thick=t, **k)


def line(pts, t, color, e=None, g=None, **k):
    return [beam(a, b, t, color, e, g, **k) for a, b in zip(pts, pts[1:])]


def gable(x, y, z, w, h, d, color, e=None, g=None, **k):
    return _p('gable', color, e, g, pos=[r3(x), r3(y), r3(z)], size=[r3(w), r3(h), r3(d)], **k)


def torus(x, y, z, r, t, axis, color, e=None, g=None, seg=14, sides=4, **k):
    return _p('torus', color, e, g, pos=[r3(x), r3(y), r3(z)], r=r3(r), tube=r3(t), axis=axis, seg=seg, sides=sides, **k)


def lathe(x, y, z, prof, color, e=None, g=None, seg=10, **k):
    return _p('lathe', color, e, g, pos=[r3(x), r3(y), r3(z)], profile=[[r3(a), r3(b)] for a, b in prof], seg=seg, **k)


def loft(rings, color, e=None, g=None, **k):
    return _p('loft', color, e, g, rings=[[[r3(v) for v in q] for q in r] for r in rings], **k)


def prism(pts, y0, y1, color, e=None, g=None, **k):
    return _p('prism', color, e, g, points=[[r3(a), r3(b)] for a, b in pts], y0=r3(y0), y1=r3(y1), **k)


def row(part, n, step):
    return dict(part, repeat=dict(n=n, step=[r3(v) for v in step])) if n > 1 else part


def ring(part, n, r, x=0, z=0, a0=0, a1=360, rz=None):
    a = dict(n=n, r=r3(r), center=[r3(x), r3(z)], **{'from': a0, 'to': a1})
    if rz:
        a['rz'] = r3(rz)
    return dict(part, around=a)


# ------------------------------------------------------ things on upright walls
class Wall:
    """An upright plane: u along it, v up, n out of it. (ox, oz) = foot of
    u = 0; [ang] = direction of the outward normal, 0 = +z, 90 = +x."""

    def __init__(self, ox=0.0, oy=0.0, oz=0.0, ang=0.0):
        self.o, a = (ox, oy, oz), math.radians(ang)
        self.n, self.u, self.ang = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a)), ang

    def p(self, u, v, n=0.0):
        return self.o[0] + self.u[0] * u + self.n[0] * n, self.o[1] + v, self.o[2] + self.u[1] * u + self.n[1] * n

    def box(self, u, v, w, h, d, color, e=None, g=None, n=0.0, **k):
        """Box on the wall: centred on u, from v upwards, standing out by d."""
        x, y, z = self.p(u, v, n + d / 2)
        return box(x, y, z, w, h, d, color, e, g, yaw=r3(self.ang), **k)

    def pane(self, shape, u, v, d, color, e=None, g=None, n=0.0, **k):
        """Flat plate with the outline [(u, v), ...], standing out by d. Thin
        ones are a single skin (2 faces instead of 9). The game draws a plate
        as a fan around its first corner: start concave outlines accordingly."""
        if d <= .16:
            return loft([[self.p(u + a, v + b, n + d) for a, b in shape]], color, e, g, **k)
        return loft([[self.p(u + a, v + b, m) for a, b in shape] for m in (n, n + d)], color, e, g, **k)

    def beam(self, a, b, t, color, e=None, g=None):
        return beam(self.p(*a), self.p(*b), t, color, e, g)


def lancet(w, h):
    """Venetian pointed window, a hint of the ogee."""
    s = h - w * .95
    return [(-w / 2, 0), (w / 2, 0), (w / 2, s), (w * .26, s + w * .5), (0, h), (-w * .26, s + w * .5), (-w / 2, s)]


def round_top(w, h):
    s = h - w / 2
    return [(-w / 2, 0), (w / 2, 0), (w / 2, s), (w * .35, s + w * .36), (0, h), (-w * .35, s + w * .36), (-w / 2, s)]


def diamond(w, h):
    return [(0, 0), (w / 2, h / 2), (0, h), (-w / 2, h / 2)]


def disc(r, n=8):
    return [(r * math.cos(math.tau * (i + .5) / n), r * math.sin(math.tau * (i + .5) / n)) for i in range(n)]


def quarter(a, b, r, h, n):
    """Points of an arc in the x/y plane between two feet a < b, rise h."""
    return [(a + (b - a) * i / n, r + h * math.sin(math.pi * i / n)) for i in range(n + 1)]

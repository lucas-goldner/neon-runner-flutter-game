"""Shapes for the Hong Kong level: frames, primitive shorthands, neon glyphs."""
import math

MAGENTA, CYAN, JADE, GOLD = '#FF2E9A', '#22E6FF', '#16F29A', '#FFC23D'
RED, VIOLET, ORANGE, WARM, WHITE = '#FF2436', '#A35BFF', '#FF7A1E', '#FFD9A0', '#F4F0FF'
BLUE, LIME = '#2F6BFF', '#B6FF3D'
DARK, INK = '#12101E', '#0A0B14'
BAMBOO = '#C99E52'


class Fr:
    """Local frame: u to the runner's right, v up, w along the run."""

    def __init__(self, o=(0, 0, 0), f=(0, 1)):
        n = math.hypot(*f)
        self.o, self.f = o, (f[0] / n, f[1] / n)
        self.r = (-self.f[1], self.f[0])
        self.yaw = math.degrees(math.atan2(self.f[0], self.f[1]))

    def p(self, u, v, w=0.0):
        return [round(self.o[0] + self.r[0] * u + self.f[0] * w, 2), round(self.o[1] + v, 2),
                round(self.o[2] + self.r[1] * u + self.f[1] * w, 2)]

    def at(self, u, v, w=0.0):
        """Same axes, moved origin."""
        return Fr(self.p(u, v, w), self.f)


def _p(shape, color, e=None, g=None, **k):
    d = dict(shape=shape, color=color, **k)
    if e:
        d.update(emissive=e, glow=1.0 if g is None else round(g, 2))
    return d


def box(fr, u, v, w, su, sv, sw, color, e=None, g=None, yaw=0, **k):
    """Box standing on v."""
    a = round(fr.yaw + yaw, 1)
    if a:
        k['yaw'] = a
    return _p('box', color, e, g, pos=fr.p(u, v + sv / 2, w), size=[round(su, 2), round(sv, 2), round(sw, 2)], **k)


def beam(fr, a, b, t, color, e=None, g=None, **k):
    if a[0] == b[0] and a[2] == b[2] and t < .6 and 'alpha' not in k:
        # upright tubes and poles as three-sided prisms: 4 faces, not 6
        lo, hi = min(a[1], b[1]), max(a[1], b[1])
        return _p('cylinder', color, e, g, pos=fr.p(a[0], lo, a[2]), height=round(hi - lo, 2), r=round(t * .68, 3), seg=3, **k)
    return _p('beam', color, e, g, **{'from': fr.p(*a), 'to': fr.p(*b)}, thick=round(t, 2), **k)


def tube(fr, a, b, t, e, g=2.2):
    return beam(fr, a, b, t, e, e, g)


def poly(fr, pts, t, e, g=2.2, close=False):
    pts = list(pts) + ([pts[0]] if close else [])
    return [tube(fr, a, b, t, e, g) for a, b in zip(pts, pts[1:])]


def cyl(fr, u, v, w, r, h, color, e=None, g=None, top=None, seg=10, **k):
    if top is not None:
        k.update(rBottom=r, rTop=top)
    else:
        k['r'] = r
    return _p('cylinder', color, e, g, pos=fr.p(u, v, w), height=h, seg=seg, **k)


def ball(fr, u, v, w, r, color, e=None, g=None, seg=8, rings=5, **k):
    k.update(dict(radii=list(r)) if isinstance(r, (tuple, list)) else dict(r=r))
    return _p('sphere', color, e, g, pos=fr.p(u, v, w), seg=seg, rings=rings, **k)


def ring(fr, u, v, w, r, t, e, g=2.2, n=12, a0=0.0, a1=360.0, rv=None):
    """Neon circle (or arc) facing the runner."""
    rv = rv or r
    pts = [(u + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), v + rv * math.sin(math.radians(a0 + (a1 - a0) * i / n)), w)
           for i in range(n + 1)]
    return poly(fr, pts, t, e, g)


def rep(part, n, step):
    part['repeat'] = dict(n=n, step=[round(s, 3) for s in step])
    return part


# ------------------------------------------------------------------- glyphs
# strokes in a unit cell, (0, 0) bottom left
G = {
    'A': [[(0, 0), (.5, 1), (1, 0)], [(.22, .38), (.78, .38)]],
    'B': [[(0, 0), (0, 1), (.8, .92), (.8, .58), (0, .52)], [(.8, .58), (1, .3), (.85, .02), (0, 0)]],
    'C': [[(1, .85), (.7, 1), (.2, 1), (0, .75), (0, .25), (.2, 0), (.7, 0), (1, .15)]],
    'D': [[(0, 0), (0, 1), (.6, 1), (1, .7), (1, .3), (.6, 0), (0, 0)]],
    'E': [[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, .5), (.8, .5)]],
    'F': [[(1, 1), (0, 1), (0, 0)], [(0, .5), (.8, .5)]],
    'G': [[(1, .85), (.7, 1), (.2, 1), (0, .75), (0, .25), (.2, 0), (1, 0), (1, .45), (.6, .45)]],
    'H': [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, .5), (1, .5)]],
    'I': [[(.5, 0), (.5, 1)]],
    'J': [[(1, 1), (1, .25), (.7, 0), (.25, 0), (0, .25)]],
    'K': [[(0, 0), (0, 1)], [(1, 1), (0, .45), (1, 0)]],
    'L': [[(0, 1), (0, 0), (1, 0)]],
    'M': [[(0, 0), (0, 1), (.5, .4), (1, 1), (1, 0)]],
    'N': [[(0, 0), (0, 1), (1, 0), (1, 1)]],
    'O': [[(.2, 0), (0, .25), (0, .75), (.2, 1), (.8, 1), (1, .75), (1, .25), (.8, 0), (.2, 0)]],
    'P': [[(0, 0), (0, 1), (1, 1), (1, .5), (0, .5)]],
    'R': [[(0, 0), (0, 1), (1, 1), (1, .5), (0, .5)], [(.4, .5), (1, 0)]],
    'S': [[(1, .9), (.8, 1), (.15, 1), (0, .75), (.15, .52), (.85, .48), (1, .25), (.85, 0), (0, .05)]],
    'T': [[(0, 1), (1, 1)], [(.5, 1), (.5, 0)]],
    'U': [[(0, 1), (0, .2), (.2, 0), (.8, 0), (1, .2), (1, 1)]],
    'V': [[(0, 1), (.5, 0), (1, 1)]],
    'W': [[(0, 1), (.25, 0), (.5, .65), (.75, 0), (1, 1)]],
    'Y': [[(0, 1), (.5, .5), (1, 1)], [(.5, .5), (.5, 0)]],
    'Z': [[(0, 1), (1, 1), (0, 0), (1, 0)]],
    '4': [[(.75, 0), (.75, 1), (0, .3), (1, .3)]],
    '2': [[(0, .8), (.25, 1), (.8, 1), (1, .75), (0, 0), (1, 0)]],
    '!': [[(.5, 1), (.5, .3)], [(.5, .1), (.5, 0)]],
    # Chinese neon, stroke by stroke
    '大': [[(0, .65), (1, .65)], [(.5, 1), (.5, .65), (.08, 0)], [(.5, .6), (.95, 0)]],
    '中': [[(.08, .75), (.92, .75), (.92, .35), (.08, .35), (.08, .75)], [(.5, 1), (.5, 0)]],
    '金': [[(.02, .62), (.5, 1), (.98, .62)], [(.28, .64), (.72, .64)], [(.12, .4), (.88, .4)], [(.5, .64), (.5, .03)],
          [(.24, .3), (.33, .12)], [(.76, .3), (.67, .12)], [(.03, .02), (.97, .02)]],
    '茶': [[(.05, .88), (.95, .88)], [(.3, 1), (.3, .76)], [(.7, 1), (.7, .76)], [(.04, .42), (.5, .76), (.96, .42)],
          [(.2, .38), (.8, .38)], [(.5, .55), (.5, 0)], [(.34, .28), (.15, .06)], [(.66, .28), (.85, .06)]],
    '酒': [[(.08, .95), (.2, .82)], [(.02, .65), (.15, .53)], [(.02, .05), (.2, .38)], [(.3, .95), (1, .95)],
          [(.38, .7), (.92, .7), (.92, 0), (.38, 0), (.38, .7)], [(.55, .95), (.55, .5), (.42, .4)],
          [(.75, .95), (.75, .44), (.9, .44)], [(.38, .22), (.92, .22)]],
    '押': [[(.02, .75), (.4, .75)], [(.22, 1), (.22, .02), (.1, .1)], [(0, .32), (.4, .5)],
          [(.5, .95), (1, .95), (1, .4), (.5, .4), (.5, .95)], [(.5, .68), (1, .68)], [(.75, .95), (.75, 0)]],
    '福': [[(.12, 1), (.2, .88)], [(.02, .76), (.36, .76), (.05, .35)], [(.2, .56), (.2, 0)], [(.46, .97), (1, .97)],
          [(.54, .84), (.92, .84), (.92, .62), (.54, .62), (.54, .84)], [(.48, .48), (.98, .48), (.98, 0), (.48, 0), (.48, .48)],
          [(.73, .48), (.73, 0)], [(.48, .24), (.98, .24)]],
    '吉': [[(.05, .82), (.95, .82)], [(.5, 1), (.5, .58)], [(.18, .58), (.82, .58)], [(.2, .38), (.8, .38), (.8, 0), (.2, 0), (.2, .38)]],
    '廟': [[(.5, 1), (.5, .9)], [(1, .88), (.1, .88), (.08, .4), (0, 0)], [(.2, .74), (.54, .74)], [(.37, .83), (.37, .6)],
          [(.24, .6), (.5, .6), (.5, .34), (.24, .34), (.24, .6)], [(.24, .47), (.5, .47)], [(.18, .19), (.56, .19)], [(.37, .34), (.37, 0)],
          [(.58, 0), (.65, .3), (.65, .78), (.96, .78), (.96, 0)], [(.65, .54), (.96, .54)], [(.65, .3), (.96, .3)]],
    '街': [[(.2, 1), (.02, .78)], [(.22, .74), (.02, .5)], [(.14, .58), (.14, 0)], [(.32, .85), (.64, .85)], [(.48, 1), (.48, .62)],
          [(.3, .62), (.66, .62)], [(.32, .38), (.64, .38)], [(.48, .52), (.48, .1)], [(.3, .1), (.66, .1)], [(.72, .88), (.97, .88)],
          [(.7, .6), (1, .6)], [(.86, .6), (.86, 0), (.75, .06)]],
    '旺': [[(.02, .85), (.32, .85), (.32, .1), (.02, .1), (.02, .85)], [(.02, .48), (.32, .48)], [(.45, .88), (.98, .88)],
          [(.48, .5), (.95, .5)], [(.42, .06), (1, .06)], [(.72, .88), (.72, .06)]],
    '角': [[(.4, 1), (.12, .72)], [(.35, .92), (.7, .92), (.58, .74)], [(.05, 0), (.2, .3), (.2, .74), (.85, .74), (.85, 0), (.74, .06)],
          [(.2, .5), (.85, .5)], [(.2, .27), (.85, .27)], [(.52, .74), (.52, .06)]],
    '東': [[(.1, .88), (.9, .88)], [(.5, 1), (.5, 0)], [(.2, .72), (.8, .72), (.8, .34), (.2, .34), (.2, .72)], [(.2, .53), (.8, .53)],
          [(.48, .34), (.05, .04)], [(.52, .34), (.95, .04)]],
    '天': [[(.12, .93), (.88, .93)], [(.02, .58), (.98, .58)], [(.5, .93), (.5, .58), (.06, 0)], [(.5, .55), (.96, 0)]],
    '米': [[(.5, 1), (.5, 0)], [(.02, .55), (.98, .55)], [(.18, .92), (.34, .68)], [(.82, .92), (.66, .68)], [(.46, .52), (.05, .08)], [(.54, .52), (.95, .08)]],
    '粥': [[(.02, .95), (.24, .95), (.24, .66), (.04, .66), (.02, .38), (.24, .38), (.22, .02), (.1, .06)],
          [(.76, .95), (.98, .95), (.98, .66), (.78, .66), (.76, .38), (.98, .38), (.96, .02), (.84, .06)],
          [(.5, .96), (.5, .06)], [(.32, .56), (.68, .56)], [(.36, .86), (.42, .68)], [(.64, .86), (.58, .68)], [(.47, .5), (.32, .16)], [(.53, .5), (.68, .16)]],
    '火': [[(.5, 1), (.46, .5), (.08, 0)], [(.5, .5), (.95, 0)], [(.16, .74), (.26, .46)], [(.86, .76), (.7, .5)]],
    '冰': [[(.04, .85), (.18, .72)], [(.02, .08), (.2, .42)], [(.6, 1), (.6, .04), (.5, .1)], [(.28, .66), (.5, .66), (.26, .14)],
          [(.92, .78), (.66, .52)], [(.64, .56), (.98, .1)]],
}


def glyph(fr, c, u, v, w, su, sv, t, e, g=2.3):
    """One character with its lower left corner at (u, v)."""
    o = []
    for st in G.get(c, []):
        o += poly(fr, [(u + a * su, v + b * sv, w) for a, b in st], t, e, g)
    return o


def text(fr, s, u, v, w, h, e, g=2.3, t=None, gap=1.0):
    """Neon lettering centred on u, read by the approaching runner."""
    cjk = ord(s[0]) > 255
    a = h * (1.0 if cjk else .62)
    step = a + h * .28 * gap
    wide = [(.35 if c in 'I! ' else 1) for c in s]
    total = sum(k * step for k in wide) - h * .28 * gap
    x, o = u - total / 2, []
    for c, k in zip(s, wide):
        if k < 1:  # narrow letter
            o += glyph(fr, c, x + step * k / 2 - a / 2 - h * .06, v, w, a, h, t or h * .11, e, g)
        else:
            o += glyph(fr, c, x, v, w, a, h, t or h * .11, e, g)
        x += step * k
    return o


def text_width(s, h):
    a = h * (1.0 if ord(s[0]) > 255 else .62)
    return sum((.35 if c in 'I! ' else 1) for c in s) * (a + h * .28) - h * .28


# --------------------------------------------------------------- neon signs
def frame(fr, u, v, w, su, sv, t, e, g=2.0, cut=0.0):
    """Tube border of a panel, optionally with cut corners."""
    a, b = su / 2, sv / 2
    if cut:
        c = cut
        pts = [(u - a + c, v - b, w), (u + a - c, v - b, w), (u + a, v - b + c, w), (u + a, v + b - c, w), (u + a - c, v + b, w),
               (u - a + c, v + b, w), (u - a, v + b - c, w), (u - a, v - b + c, w)]
    else:
        pts = [(u - a, v - b, w), (u + a, v - b, w), (u + a, v + b, w), (u - a, v + b, w)]
    return poly(fr, pts, t, e, g, close=True)


def panel(fr, u, v, su, sv, back, bg=.35, d=.5, color=INK):
    return box(fr, u, v - sv / 2, 0, su, sv, d, color, back, bg)


def arms(fr, u, v, su, sv, wall):
    """Steel outriggers and stays from the facade to the sign."""
    s = 1 if wall > 0 else -1
    inner, outer = u - s * su * .3, wall
    return [beam(fr, (inner, v + sv * .5 + .1, .1), (outer, v + sv * .5 + .1, .1), .16, '#3A3F52'),
            beam(fr, (u, v + sv * .5, .1), (outer, v + sv * .5 + 3.2, .1), .08, '#3A3F52')]


def blade(fr, side, wall, v, chars, cols, size=2.1, reach=0.0, w=0.0):
    """Tall sign with Chinese characters, hanging `reach` m over the street."""
    fr = fr.at(0, 0, w)
    a, b, c = cols
    su, sv = size + 1.0, len(chars) * (size + .55) + .7
    u = side * (wall - reach - su / 2 - .35)
    o = [panel(fr, u, v, su, sv, a, .3)] + frame(fr, u, v, -.32, su, sv, .15, a) + arms(fr, u, v, su, sv, side * wall)
    for i, ch in enumerate(chars):
        o += glyph(fr, ch, u - size / 2, v + sv / 2 - .55 - (i + 1) * size - i * .55, -.36, size, size, .2, b if i % 2 else c)
    return o


def board(fr, side, wall, v, word, cols, h=1.5, reach=0.0, w=0.0, second=None, cut=.5):
    """Wide sign with a romanised word, its inner edge `reach` m further in."""
    fr = fr.at(0, 0, w)
    a, b, c = cols
    su, sv = text_width(word, h) + 1.5, h + 1.3 + (1.5 if second else 0)
    u = side * (wall - reach - su / 2 - .35)
    o = [panel(fr, u, v, su, sv, a, .3)] + frame(fr, u, v, -.32, su, sv, .16, a, cut=cut) + arms(fr, u, v, su, sv, side * wall)
    y = v - sv / 2 + .65
    if second:
        o += text(fr, second, u, y, -.36, 1.0, c)
        y += 1.6
    return o + text(fr, word, u, y, -.36, h, b)


def pawn(fr, side, wall, v, k=1.0, reach=0.0, w=0.0):
    """The bat holding a coin: Hong Kong's pawnshop sign."""
    fr = fr.at(0, 0, w)
    u = side * (wall - reach - 2.6 * k)
    bat = [(0, 2.2), (.55, 2.55), (1.5, 2.6), (2.4, 2.1), (2.55, 1.2), (1.9, .75), (1.1, .95), (.75, .3), (0, .1)]
    o = [box(fr, u, v + .1 * k, 0, 4.6 * k, 2.3 * k, .4, INK, JADE, .3), cyl(fr, u, v - 3.2 * k, 0, 1.6 * k, .3, INK)]
    o.pop()
    for s in (-1, 1):
        o += poly(fr, [(u + s * a * k, v + b * k, -.3) for a, b in bat], .2 * k, JADE, 2.3)
    o += [box(fr, u, v - 3.1 * k, 0, 2.6 * k, 2.8 * k, .4, INK, RED, .35)]
    o += ring(fr, u, v - 1.7 * k, -.3, 1.75 * k, .22 * k, RED, 2.4, 14) + ring(fr, u, v - 1.7 * k, -.3, 1.4 * k, .1 * k, GOLD, 2.2, 12)
    o += glyph(fr, '押', u - .75 * k, v - 2.45 * k, -.36, 1.5 * k, 1.5 * k, .18 * k, GOLD, 2.4)
    o += [beam(fr, (u, v + 2.5 * k, 0), (side * wall, v + 2.5 * k, 0), .18, '#3A3F52'), beam(fr, (u, v + 2.4 * k, 0), (side * wall, v + 5 * k, 0), .08, '#3A3F52')]
    return o


def lantern(fr, u, v, w, r=.55, e=RED, g=1.5, seg=7):
    return [ball(fr, u, v, w, [r, r * .82, r], e, e, g, seg=seg, rings=4 if r > .56 else 3), box(fr, u, v + r * .72, w, r * .8, r * .22, r * .8, GOLD, GOLD, 1.8),
            box(fr, u, v - r * 1.75, w, r * .16, r * .95, r * .16, GOLD, GOLD, 1.8)]


def lantern_string(fr, half, v, sag, n, r=.55, e=RED, g=1.5):
    """Lanterns on a wire from wall to wall; `v` is the lowest point."""
    y = lambda u: v + sag * (u / half) ** 2
    pts = [(-half + 2 * half * i / 8, y(-half + 2 * half * i / 8), 0) for i in range(9)][::2]
    o = [beam(fr, a, b, .07, '#2A2230') for a, b in zip(pts, pts[1:])]
    for i in range(n):
        u = (i - (n - 1) / 2) * (2 * half * .84 / (n - 1))
        o += lantern(fr, u, y(u) - r * .95, 0, r, e if i % 3 != 1 or e != RED else '#FF5A1E', g, 6)[:2]
    return o


def lightbox(fr, side, wall, v, h, cols, size=1.3, reach=0.0, w=0.0):
    """Cheap filler between the big signs: a lit acrylic blade with blocks
    of contrasting light where the lettering would be."""
    a, b = cols
    u = side * (wall - reach - size / 2 - .3)
    f = fr.at(0, 0, w)
    o = [box(f, u, v, 0, size, h, .4, a, a, .8), box(f, u + side * (size / 2 + .6), v + h * .8, .1, 1.3 + 2 * reach, .1, .1, '#3A3F52')]
    k = max(2, round(h / (size * 1.15)))
    st = h / k
    o.append(rep(box(f, u, v + st * .28, -.22, size * .62, st * .5, .06, b, b, 2.1), k, (0, st, 0)))
    return o


def festoon(fr, col, flower, half=8.3, top=9.4, n=9):
    """Festival light arch over the road with a bauhinia at its crown."""
    pts = [(-half, 0, 0)] + [(-half * math.cos(math.pi * i / n), 3.2 + (top - 3.2) * math.sin(math.pi * i / n) ** .8, 0) for i in range(n + 1)] + [(half, 0, 0)]
    o = poly(fr, pts, .24, col, 2.2)
    for s in (-1, 1):
        o += [box(fr, s * half, 0, 0, 1.0, .7, 1.0, '#D8D2C6', WARM, .5), tube(fr, (s * (half + .6), .7, 0), (s * (half + .6), 5.2, 0), .16, WHITE, 1.9)]
    c = top + 1.75
    for k in range(5):
        t = math.radians(90 + 72 * k)
        q = lambda r, d: (r * math.cos(t + d), c + r * math.sin(t + d), -.2)
        o += poly(fr, [q(.35, 0), q(1.25, -.42), q(2.05, -.16), q(2.05, .16), q(1.25, .42), q(.35, 0)], .17, flower, 2.3)
    return o + [ball(fr, 0, c, -.25, .36, GOLD, GOLD, 2.3, seg=6, rings=4)]

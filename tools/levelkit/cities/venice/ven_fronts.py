"""Everything that follows the real map: palace fronts on the canal walls,
pitched roofs, chimneys, mooring poles, gondolas, lanterns along the pontoon."""
import math

import numpy as np
from shapely import STRtree
from shapely.geometry import LineString, Polygon

import citylib
import ven_kit as K
from ven_kit import AMBER, DARK, GOLD, ISTRIA, LAMP, LIT, RUBY, TILE, box, cyl, lancet, lathe, loft, round_top

SQUARE, TALL = [(-.5, 0), (.5, 0), (.5, 1.35), (-.5, 1.35)], [(-.5, 0), (.5, 0), (.5, 1.8), (-.5, 1.8)]
PAINT = ['#C2655A', '#8E2F26', '#BC7630', '#CDA36A', '#CB7A54', '#A84E36', '#D2A86E', '#B5566A']


def plaster(col, R, g=.24):
    """Paint for a wall. The game lays stone blocks over large faces with a weak
    glow: some fronts keep that as bare brick, the others get smooth plaster."""
    return (col, col, g) if R(8) < .3 else (col, K.shade(col, .36), .74)


def rnd(i, k=0):
    """Stable random 0..1 for a building id."""
    return ((int(i) * 2654435761 + k * 40503 * 7919 + k * k * 9973) % 100003) / 100003


# ------------------------------------------------------------------ gondolas
def gondola(x, z, yaw, y=0.0, lamp=LAMP, seat=RUBY, k=1.0, covered=False):
    """A moored gondola, bow towards [yaw]: 12 parts."""
    a = math.radians(yaw)
    s, c = math.sin(a), math.cos(a)

    def q(lx, ly, lz):
        return x + (lx * c + lz * s) * k, y + ly * k, z + (-lx * s + lz * c) * k
    sec = [(-5.4, .06, 1.25, 1.5), (-4.0, .42, .42, .95), (-1.6, .72, .05, .62), (1.8, .72, .05, .6), (4.0, .4, .4, .95), (5.3, .06, 1.2, 1.5)]
    rings = [[q(-w, t, l), q(-w * .6, b, l), q(w * .6, b, l), q(w, t, l)] for l, w, b, t in sec]
    P = [loft(rings, '#20242F', '#2B3A55', .5)]
    P += K.line([q(sg * w, t + .03, l) for sg in (1,) for l, w, b, t in sec], .07, GOLD, GOLD, 1.1)
    P.append(loft([[q(-.05, 1.2, 5.25), q(-.05, 2.15, 5.55), q(-.05, 2.2, 5.2), q(-.05, 1.3, 4.95)],
                   [q(.05, 1.2, 5.25), q(.05, 2.15, 5.55), q(.05, 2.2, 5.2), q(.05, 1.3, 4.95)]], '#C9D6E8', '#BFD4F2', .9))
    if covered:
        P.append(loft([[q(-.55, .5, -1.7), q(-.55, 1.5, -1.6), q(0, 1.85, -1.6), q(.55, 1.5, -1.6), q(.55, .5, -1.7)],
                       [q(-.55, .5, .5), q(-.55, 1.5, .4), q(0, 1.85, .4), q(.55, 1.5, .4), q(.55, .5, .5)]], '#2C5C78', '#2F86B0', .5))
    else:
        P.append(box(*q(0, .45, -.9), .95 * k, .5 * k, 1.5 * k, seat, seat, .55, yaw=yaw))
    P.append(box(*q(0, 1.0, 3.2), .3 * k, .42 * k, .3 * k, lamp, lamp, 2.4, yaw=yaw))
    return P


def palina(x, z, col=RUBY, h=4.2, cap=GOLD, y=-.2):
    """Striped mooring pole."""
    n = 4
    P = [cyl(x, y + h * i / n, z, .15, h / n + .01, *((col, col, .5) if i % 2 else (K.WHITE, K.WHITE, .55)), seg=5) for i in range(n)]
    P.append(lathe(x, y + h, z, [[.2, 0], [.24, .2], [0, .55]], cap, cap, 1.3, seg=5))
    return P


# --------------------------------------------------------------- palace fronts
def front(w, L, H, i, rich=True, gothic=None, paint=None):
    """One painted front, L wide and H high, on Wall [w] (u = 0 in the middle)."""
    P, R = [], lambda k: rnd(i, k)
    gothic = R(1) < .62 if gothic is None else gothic
    top = lancet if gothic else round_top
    col = paint or PAINT[int(R(2) * len(PAINT)) % len(PAINT)]
    warm = [LIT, '#FF8A4A', AMBER, LIT, '#FFA24E'][int(R(3) * 5)]
    P.append(w.box(0, -.3, L - .1, H + .2, .35, *plaster(col, R)))
    P.append(w.box(0, H - .5, L + .25, .5, .7, ISTRIA, ISTRIA, .5))
    n = 3 if H > 13.5 else 2
    g0 = 4.3 if H > 12 else 3.6
    fh = (H - .6 - g0) / (n - 1)
    # the water gate and the small windows beside it
    dw = 2.5 if L > 11 else 1.8
    P.append(w.pane(top(dw + .7, g0 - .35), 0, -.1, .12, ISTRIA, ISTRIA, .45, n=.35))
    P.append(w.pane(top(dw, g0 - .75), 0, -.1, .1, '#3A2418', warm, 1.15, n=.47))
    if L > 9:
        P += [w.pane(SQUARE, sg * L * .33, 1.6, .1, DARK, warm, .9, n=.35) for sg in (-1, 1)]
    for f in range(1, n):
        y = g0 + (f - 1) * fh + .35
        noble = f == 1
        k = (max(3, min(7, int(L / 3.0))) if noble else max(2, min(5, int(L / 3.6))))
        ww = .92 if noble else .85
        wh = min(fh - .75, 3.3 if noble else 2.5)
        step = ww + .34
        span = step * k + .3
        P.append(w.box(0, y - .3, L, .22, .5, ISTRIA, ISTRIA, .45))
        if span > L * .72:
            k = max(1, int((L * .72 - .3) / step))
            span = step * k + .3
        P.append(w.box(0, y - .02, span, wh + .3, .12, ISTRIA, ISTRIA, .38, n=.35))
        for j in range(k):
            lit = R(20 + f * 9 + j) < .86
            P.append(w.pane(top(ww, wh), (j - (k - 1) / 2) * step, y, .1, DARK, warm if lit else '#5C6C9C', 1.45 if lit else .4, n=.47))
        if rich and noble:
            P.append(w.box(0, y - .3, span + .7, 1.05, 1.0, ISTRIA, ISTRIA, .42, n=.3))
        side = (L - span) / 2
        if side > 1.5:
            for sg in (-1, 1):
                lit = R(60 + f * 5 + sg) < .7
                P.append(w.pane(top(ww, wh * .9), sg * (span / 2 + side / 2), y, .1, DARK, warm if lit else '#5C6C9C', 1.35 if lit else .4, n=.35))
    return P


def simple_front(w, L, H, i):
    """A narrow house on a small canal: green shutters, a lit window here and there."""
    R = lambda k: rnd(i, k)
    col = PAINT[int(R(2) * len(PAINT)) % len(PAINT)]
    P = [w.box(0, -.3, L - .1, H + .1, .3, *plaster(col, R)), w.box(0, H - .4, L + .2, .4, .6, ISTRIA, ISTRIA, .4)]
    n = max(1, int(L / 3.6))
    for f in range(max(1, int((H - 2.2) / 3.2))):
        for j in range(n):
            lit = R(10 + f * 7 + j) < .62
            u, v = (j - (n - 1) / 2) * L / n, 2.0 + f * 3.2
            P.append(w.pane(TALL, u, v, .1, DARK, LIT if lit else '#46587E', 1.4 if lit else .35, n=.3))
            if (j + f) % 2 == 0:
                P.append(w.box(u, v - .12, 2.3, .16, .3, ISTRIA, ISTRIA, .45, n=.3))
    return P


def chimney(x, y, z, h=2.6):
    """Venetian chimney pot, a cone upside down."""
    return [lathe(x, y, z, [[.42, 0], [.42, h * .62], [.95, h], [.5, h + .15]], TILE, '#D9764A', .35, seg=6)]


# ------------------------------------------------------------ reading the map
class Town:
    """The houses exactly as the kit will build them, and the way past them."""

    def __init__(self, city, osm, proj, rt, half, height, boxes=()):
        track = np.array([rt.at(s)[0] for s in np.arange(0, rt.s[-1] + .1, 4.0)])[:, [0, 2]]
        lane = citylib.geo.corridor(track, half)
        self.rt, self.track, self.houses = rt, track, []
        skip = set(city.get('skip_buildings', []))
        for e in osm:
            t = e.get('tags', {})
            if 'building' not in t or t['building'] in ('no', 'roof', 'bridge') or e['id'] in skip:
                continue
            for ring in citylib.rings_of(e):
                p = [proj.g(q) for q in ring]
                cx, cz = sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)
                d0 = float(np.sqrt(((track - (cx, cz)) ** 2).sum(1).min()))
                if d0 > 900 or any(b[0] - 3 < cx < b[1] + 3 and b[2] - 3 < cz < b[3] + 3 for b in boxes):
                    continue
                area = abs(citylib.area2(p)) / 2
                t['height'] = str(height(t, area, e['id'], cx, cz, d0))
                if d0 > 150:
                    continue
                for k, q in enumerate(citylib.geo.cut_back(p, lane) if citylib._reaches(p, track, 14) else [p]):
                    a = abs(citylib.area2(q)) / 2
                    if a < 45:
                        continue
                    f = citylib.simplify([(citylib.r1(x), citylib.r1(z)) for x, z in q], 0.6)
                    if len(f) > 3 and f[0] == f[-1]:
                        f = f[:-1]
                    if len(f) >= 3:
                        self.houses.append(dict(id=e['id'], key=e['id'] * 10 + k, fp=f, h=float(t['height']), area=a, name=t.get('name', ''), d=d0, tags=t))
        self.shapes = [Polygon(h['fp']).buffer(0) for h in self.houses]
        self.tree = STRtree(self.shapes)

    def near(self, x, z):
        i = int(((self.track - (x, z)) ** 2).sum(1).argmin())
        return i * 4.0, self.track[i]

    def free(self, a, b):
        """No house between two points."""
        q = LineString([a, b])
        return not any(self.shapes[i].intersection(q).length > .4 for i in self.tree.query(q))

    def fronts(self, far=52, least=6.0):
        """Walls that face the track with nothing in between."""
        out = []
        for h in self.houses:
            fp = h['fp']
            sgn = 1 if citylib.area2(fp) > 0 else -1
            got = []
            for (x0, z0), (x1, z1) in zip(fp, fp[1:] + fp[:1]):
                L = math.hypot(x1 - x0, z1 - z0)
                if L < least:
                    continue
                nx, nz = (z1 - z0) / L * sgn, -(x1 - x0) / L * sgn
                mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
                s, t = self.near(mx, mz)
                d = math.hypot(t[0] - mx, t[1] - mz)
                if d > far or d < 7:
                    continue
                face = ((t[0] - mx) * nx + (t[1] - mz) * nz) / d
                if face < .62 or not self.free((mx + nx * .8, mz + nz * .8), (t[0], t[1])):
                    continue
                got.append(dict(h, L=L, x=mx, z=mz, ang=math.degrees(math.atan2(nx, nz)), s=s, dist=d, score=L * face))
            out += sorted(got, key=lambda q: -q['score'])[:2]
        return out

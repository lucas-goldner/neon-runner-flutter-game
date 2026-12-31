"""Seoul: the route, the frame everything is measured in, and the map clean-up.

Design frame: metres east / south of REF (x = east, z = south), read from the
OpenStreetMap extract (ODbL). Two strips of ordinary blocks are folded away
(see FOLDS) so that the palace, the stream, the market, the old gate and the
design hall fit into one run; everything on either side keeps its real shape.
"""
import math
import os
import sys

import numpy as np

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', '..'))
import citylib  # noqa: E402
import geo  # noqa: E402
from shapely.geometry import LineString, Point, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

bl = citylib.bl
REF = (37.5733, 126.9769)
BBOX = (37.5585, 126.9712, 37.5805, 127.0150)
_M = 111320.0
_K = _M * math.cos(math.radians(REF[0]))
RAW = citylib.Proj(*REF)


def W(x, z):
    """Design metres -> (lat, lon)."""
    return (REF[0] - z / _M, REF[1] + x / _K)


# (from x, to x, southward shift that keeps Jong-ro and the stream unbroken)
FOLDS = ((1080.0, 1380.0, 20.0), (2250.0, 2680.0, 8.0))


def fold(x, z):
    """Real metres -> design metres: a monotone map that closes the strips."""
    dx = dz = 0.0
    for a, b, s in FOLDS:
        t = min(max(x - a, 0.0), b - a)
        dx += t
        dz += s * t / (b - a)
    return (x - dx, z + dz)


def fold_osm(osm):
    """Moves every node of an extract into the design frame, in place. Ways
    that lie wholly inside a closed strip go; doubled points are dropped."""
    def go(pts):
        out = []
        for p in pts:
            if p:
                p['lat'], p['lon'] = W(*fold(*RAW.g(p)))
                if out and math.dist(RAW.g(out[-1]), RAW.g(p)) < .4:
                    continue
            out.append(p)
        return out

    def lost(pts):
        xs = [RAW.g(p)[0] for p in pts if p]
        return bool(xs) and any(a - 1 < min(xs) and max(xs) < b + 1 for a, b, _ in FOLDS)
    keep = []
    for e in osm:
        if e['type'] == 'node':
            if lost([e]):
                continue
            go([e])
        elif e.get('geometry'):
            if lost(e['geometry']):
                continue
            e['geometry'] = go(e['geometry'])
            if len(e['geometry']) < 2:
                continue
        for m in e.get('members', []):
            if m.get('geometry'):
                m['geometry'] = go(m['geometry'])
        keep.append(e)
    osm[:] = keep
    return osm


START = (-8.0, -22.0)                      # Gwanghwamun Square, on the palace axis
ORIGIN = W(*START)
PROJ = citylib.Proj(*ORIGIN)

# --------------------------------------------------------- fixed points (OSM)
GATE = (-8.0, -294.0)                      # Gwanghwamun
EAST_GATE = (203.0, -356.0)                # palace wall on Samcheong-ro
HEUNG = (2172.0, 268.0)                    # Heunginjimun
STREAM = [fold(*p) for p in ((1000, 575), (1050, 577), (1130, 575.5), (1240, 566), (1380, 556), (1480, 547), (1600, 534), (1700, 523), (1745, 516))]
HV = 213.0                                 # last heading: towards Namsan (0 = north, clockwise)
VIEW = (math.sin(math.radians(HV)), -math.cos(math.radians(HV)))


def hv(deg):
    return (math.sin(math.radians(deg)), -math.cos(math.radians(deg)))


def arc(c, r, h0, h1, n=12):
    """Circle round c from heading h0 to h1 (degrees); right turns have h1 > h0."""
    out, sg = [], 1 if h1 > h0 else -1
    for i in range(n + 1):
        h = hv(h0 + (h1 - h0) * i / n)
        out.append((c[0] + h[1] * r * sg, c[1] - h[0] * r * sg))
    return out


def run(p, deg, d):
    h = hv(deg)
    return (p[0] + h[0] * d, p[1] + h[1] * d)


T1 = arc((34, -314), 42, 0, 90)                               # palace court
T2 = arc((998, 533), 42, 180, 90)                             # down into the stream
T3 = arc((2207, 318), 50, 90, 200)                            # round the old gate
_a = run(T3[-1], 200, 285)
T4 = arc((_a[0] + hv(290)[0] * 300, _a[1] + hv(290)[1] * 300), 300, 200, HV, n=6)
FIN = run(T4[-1], HV, 88)
NAMSAN = (FIN[0] + VIEW[0] * 830, FIN[1] + VIEW[1] * 830)


def L(*p):
    return [W(*q) for q in p]


INSA = [(577, -221), (608, -176), (632, -147), (661, -118), (707, -77), (746, -43), (787, -9), (810, 15), (833, 48), (850, 79), (868, 118), (893, 180)]
MARKET = [(1585, 374), (1630, 361), (1700, 354), (1800, 347), (1905, 340)]

LEGS = [
    dict(name='Gwanghwamun Square', local='Sejong-daero', mode='line', via=L(START, (-8, -120), (-8, -220), GATE), mix=['slide']),
    dict(name='Palace Court', local='Gyeongbokgung', mode='line', via=L(GATE, *T1, (120, -356), EAST_GATE), mix=['gauntlet', 'slide']),
    dict(name='Songhyeon Blossoms', local='Songhyeon-dong', mode='line',
         via=L(EAST_GATE, (250, -354), (320, -343), (400, -323), (465, -299), (520, -266), INSA[0]), mix=['slide', 'gauntlet', 'traffic']),
    dict(name='Insadong-gil', local='Hanok Lane', mode='line', via=L(*INSA), mix=['gauntlet', 'slide', 'traffic', 'combo']),
    dict(name='Jong-ro Crossing', local='Samil-daero', mode='line', shield='30',
         via=L(INSA[-1], (914, 224), (936, 272), (950, 330), (954, 400), (956, 470), T2[0]), mix=['traffic', 'gauntlet', 'slide']),
    dict(name='Cheonggyecheon', local='Lantern Stream', mode='line', height=0.6, ramp=95, deck='bridge',
         via=L(*T2, *STREAM[1:]), mix=['slide', 'combo', 'yard']),
    dict(name='Gwangjang Market', local='Food Hall', mode='line', height=0, ramp=90, deck='bridge',
         via=L(STREAM[-1], (1500, 480), (1548, 415), *MARKET), mix=['slide', 'gauntlet']),
    dict(name='Heunginjimun', local='Jong-ro', mode='line', via=L(MARKET[-1], (1950, 335), (2003, 314), (2055, 288), (2110, 272), HEUNG, T3[0]), mix=['gauntlet', 'traffic', 'slide']),
    dict(name='Garden Skyway', local='Treetop Walk', mode='line', height=15, ramp=205, deck='steel', via=L(*T3, run(T3[-1], 200, 175)), mix=['slide', 'yard']),
    dict(name='Rose Terrace', local='Silver Wave', mode='line', height=17, ramp=120, deck='steel', via=L(run(T3[-1], 200, 175), *T4, FIN), mix=['slide']),
]

# ------------------------------------------------------------- OSM clean-up
SKIP = {10647068, 754311137, 754311138, 320783808, 170199440, 1583598361, 170199428, 279958876, 301276763, 301276781, 301276765}
SKIP_AREAS = [(-75, 240, -640, -270), (2010, 2300, 560, 880)]     # the palace and the design plaza are rebuilt
_build_route = citylib.build_route
SYN = [91_000_000_000]


def way(pts, **tags):
    """A made-up OSM way (design metres)."""
    SYN[0] += 1
    g = [dict(zip(('lat', 'lon'), W(*p))) for p in list(pts) + [pts[0]]]
    return dict(type='way', id=SYN[0], geometry=g, tags=tags)


def _bare(ring):
    pts = [RAW.g(q) for q in ring if q]
    if len(pts) < 4:
        return False
    p = Polygon(pts).buffer(0)
    return p.intersects(LineString(STREAM).buffer(12)) or (p.area > 0 and p.intersection(Polygon([(2010, 520), (2330, 520), (2330, 900), (2010, 900)])).area > .3 * p.area)


def prepare(widths, extra=(), drop=()):
    """Returns the kit's build_route, wrapped: folds the map, cuts house fronts
    back to a lane of its own width ([widths] = (from s, to s, half width)),
    clears the last view and adds [extra] ways."""
    def wrapped(city, osm, proj):
        fold_osm(osm)
        wps, r2 = _build_route(city, osm, proj)
        xy = np.array([[w['x'] + START[0], w['z'] + START[1]] for w in wps])
        s = np.array([w['s'] for w in wps])
        lane = unary_union([LineString(xy[(s >= a - 9) & (s <= b + 9)]).buffer(h, quad_segs=6) for a, b, h in widths])
        wide = lane.buffer(3)
        a = np.array(FIN)
        cone = Polygon([tuple(a), run(a, HV - 27, 900), run(a, HV + 27, 900)])
        out = []
        for e in osm:
            t = e.get('tags', {})
            if t.get('natural') == 'water' and e['type'] == 'way':
                p = Polygon([RAW.g(q) for q in e['geometry']]).buffer(0) if len(e['geometry']) > 3 else Point(0, 0)
                if p.distance(LineString(STREAM)) < 14 or p.distance(Point(*HEUNG)) < 420:
                    continue                       # the stream is redrawn, wider
            if (t.get('leisure') or t.get('landuse') or t.get('natural')) and 'building' not in t and any(_bare(q) for q in citylib.rings_of(e)):
                continue                           # no trees in the stream bed or among the roses
            if 'building' not in t:
                out.append(e)
                continue
            if e['id'] in SKIP or e['id'] in drop:
                continue
            for ring in citylib.rings_of(e):
                pts = [RAW.g(q) for q in ring]
                cx, cz = sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts)
                if any(x0 < cx < x1 and z0 < cz < z1 for x0, x1, z0, z1 in SKIP_AREAS):
                    continue
                p = Polygon(pts).buffer(0)
                fps = geo.cut_back(pts, lane) if p.intersects(wide) else [pts]
                for q in fps:
                    n = way(q, **t)
                    n['id'] = e['id'] if len(fps) == 1 and e['type'] == 'way' else n['id']
                    if cone.intersects(Polygon(q).buffer(0)) or Point(*FIN).distance(Polygon(q)) < 190:   # low roofs between the terrace and Namsan
                        n['tags'] = dict(t, height=str(9 + e['id'] % 7))
                    out.append(n)
        osm[:] = out + list(extra)
        return wps, r2
    return wrapped

"""Mexico City: the frame, the route and what is done to the map extract.

Working frame: metres, x = east, z = south, origin 200 m west of the
Monumento a la Revolución. Street and building positions were read from the
OpenStreetMap extract. Map data (c) OpenStreetMap contributors, ODbL.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..'))
import citylib  # noqa: E402

bl = citylib.bl
LAT0, LON0 = 19.4362, -99.1565
MLAT, MLON = 111320.0, 111320.0 * math.cos(math.radians(LAT0))
BBOX = (19.4228, -99.1606, 19.4436, -99.1242)


def LL(x, z):
    return LAT0 - z / MLAT, LON0 + x / MLON


EXTRA = '''  way["historic"]({b});
  relation["historic"]["type"="multipolygon"]({b});
  node["historic"]({b});
  way["building:part"](19.4290,-99.1560,19.4375,-99.1285);
  way["place"="square"]({b});
  way["highway"="pedestrian"]["area"="yes"]({b});
  way["amenity"="fountain"]({b});
  node["amenity"="fountain"]({b});
  way["man_made"]({b});
  node["man_made"~"flagpole|obelisk|column|tower"]({b});
);
out geom;'''.replace('{b}', ','.join(f'{v:.5f}' for v in BBOX))
QUERY = citylib.standard_query(BBOX).replace(');\nout geom;', EXTRA)

# --------------------------------------------------- fixed points (from OSM)
MONUMENT = (197.0, 3.0)
GLORIETA = (735.0, 67.0)
OPERA = (1597.0, 81.0)          # the marble palace, axis 2 degrees off north
FOUNTAIN = (1317.0, 53.0)
TOWER = (1667.9, 259.8)
CATHEDRAL = (2452.9, 201.1)
SAGRARIO = (2507.8, 252.7)
RUINS = (2625.0, 141.4)
GRID = 7.6                      # the old town's streets run this much south of east


def fillet(knots, step=7.0):
    """Points along straight lines whose corners are rounded: knots are
    (x, z[, radius]); returns the list of (x, z)."""
    out = [np.array(knots[0][:2], float)]
    for i in range(1, len(knots) - 1):
        a, b, c = (np.array(knots[k][:2], float) for k in (i - 1, i, i + 1))
        r = knots[i][2]
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        half = math.acos(max(-1, min(1, float(u @ v)))) / 2
        t = r / math.tan(half)
        w = (u + v) / np.linalg.norm(u + v)
        o = b + w * (r / math.sin(half))
        p, q = b + u * t - o, b + v * t - o
        sweep = math.pi - 2 * half
        n = max(2, int(sweep * r / step))
        sg = 1 if p[0] * q[1] - p[1] * q[0] > 0 else -1
        for k in range(n + 1):
            f = sg * sweep * k / n
            out.append(o + np.array([p[0] * math.cos(f) - p[1] * math.sin(f), p[0] * math.sin(f) + p[1] * math.cos(f)]))
    out.append(np.array(knots[-1][:2], float))
    return [(float(x), float(z)) for x, z in out]


START, END = (12.0, -22.0), (3372.0, 378.0)
PATH = fillet([START, MONUMENT, ][:1] + [(197, 3, 400), (372, 29, 400), (700, 81, 300), (770, 92, 300), (962, 104, 300), (1096, 124, 120),
              (1190, 90, 110), (1318, 73, 110), (1398, 86, 90), (1556, 200, 110), (1648, 231.5, 200), (2358, 340.5, 900), (2547, 369.5, 55), (2577.5, 144, 45),
              (2800, 173, 130), (3000, 292, 150), (3205, 321, 170), END])
_A = np.array(PATH)
_S = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(_A, axis=0).T))])


def _cut(x, z):
    d = np.diff(_A, axis=0)
    q = np.array([x, z]) - _A[:-1]
    u = np.clip((q * d).sum(1) / (d ** 2).sum(1), 0, 1)
    r = q - d * u[:, None]
    i = int((r ** 2).sum(1).argmin())
    return float(_S[i] + u[i] * (_S[i + 1] - _S[i]))


def _part(a, b):
    f = lambda s: (float(np.interp(s, _S, _A[:, 0])), float(np.interp(s, _S, _A[:, 1])))
    mid = [tuple(p) for p, s in zip(_A, _S) if a + 2 < s < b - 2]
    return [LL(*q) for q in [f(a), *mid, f(b)]]


_K = [0.0, _cut(384, 31), _cut(1108, 118), _cut(1600, 215), _cut(2262, 326), _cut(2566, 235), _cut(2752, 167), _cut(3172, 316), float(_S[-1])]
DECK, TERRACE = 6.0, 14.0
LEGS = [
    dict(name='Plaza de la República', local='Monumento a la Revolución', mode='line', via=_part(*_K[0:2]), mix=['gauntlet', 'slide']),
    dict(name='Paseo de la Reforma', local='El Gran Desfile', mode='line', via=_part(*_K[1:3]), mix=['traffic', 'yard', 'gauntlet', 'slide']),
    dict(name='Alameda Central', local='Los Alebrijes', mode='line', via=_part(*_K[2:4]), mix=['slide', 'combo', 'gauntlet']),
    dict(name='Calle Madero', local='Papel Picado', mode='line', via=_part(*_K[3:5]), mix=['yard', 'slide', 'gauntlet', 'trains']),
    dict(name='Zócalo', local='Plaza de la Constitución', mode='line', height=DECK, deck='stone_arch', ramp=152, via=_part(*_K[4:6]), mix=['slide', 'gauntlet']),
    dict(name='Templo Mayor', local='Tenochtitlan', mode='line', height=DECK, deck='stone_arch', via=_part(*_K[5:7]), mix=['gauntlet', 'slide']),
    dict(name='Calzada del Lago', local='Lago de Texcoco', mode='line', height=DECK, deck='stone_arch', via=_part(*_K[6:8]), mix=['yard', 'slide', 'trains', 'rail']),
    dict(name='Gran Templo', local='Huey Teocalli', mode='line', height=TERRACE, deck='stone_arch', ramp=172, via=_part(*_K[7:9]), mix=['slide', 'gauntlet']),
]
ORIGIN = LL(*START)
PROJ = citylib.Proj(*ORIGIN)
_WPS, RNG = citylib.build_route(dict(legs=LEGS, theme={}), [], PROJ)
RT = bl.Route(_WPS)
LEN = _WPS[-1]['s']


# ------------------------------------------------------------ track helpers
def at(s, lat=0.0, fwd=0.0):
    """(x, z) at route distance s, `lat` metres to the right of the track."""
    p, h = RT.at(s)
    return (float(p[0] + START[0] - h[1] * lat + h[0] * fwd), float(p[2] + START[1] + h[0] * lat + h[1] * fwd))


def yy(s):
    return float(RT.at(s)[0][1])


def head(s):
    """Heading as a landmark yaw (degrees, 0 = south, 90 = east)."""
    h = RT.at(s)[1]
    return math.degrees(math.atan2(h[0], h[1]))


def where(x, z):
    return float(RT.project(x - START[0], z - START[1], 0, LEN))


def ahead(dist, right=0.0):
    """Point beyond the finish, seen along the last heading."""
    return at(LEN, right, dist)


# ---------------------------------------------------------------- the lake
SHORE = [(2806, -700), (2790, -420), (2812, -200), (2768, -60), (2758, 40), (2762, 120), (2756, 200), (2776, 262), (2828, 330), (2836, 450), (2850, 540), (2800, 640),
         (2832, 780), (2800, 950), (2830, 1200)]
LAKE = SHORE + [(4400, 1200), (4400, -700)]


def _in_lake(x, z):
    return x > np.interp(z, [p[1] for p in SHORE], [p[0] for p in SHORE])


HEIGHTS = {158032444: 15, 158032446: 17, 158032448: 21, 862420735: 21, 6191295: 19, 157051087: 25, 217392303: 118}
SYN = 91_000_000_000


def _box_way(i, c, w, d, yaw, h):
    a = math.radians(yaw)
    q = [(c[0] + u * w * math.cos(a) - v * d * math.sin(a), c[1] + u * w * math.sin(a) + v * d * math.cos(a)) for u, v in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5), (-.5, -.5))]
    return dict(type='way', id=SYN + i, tags=dict(building='commercial', height=str(h)), geometry=[dict(zip(('lat', 'lon'), LL(*p))) for p in q])


def prepare(osm):
    """Fills in heights, lets the old lake back in and thins out basins."""
    out = []
    P = citylib.Proj(LAT0, LON0)
    for e in osm:
        t = e.get('tags', {})
        if t.get('natural') == 'water' or t.get('waterway') or e['id'] in (862873648, 1095452896, 1423783282, 1421957023):
            continue
        if e['type'] == 'node':
            if _in_lake(*P.g(e)):
                continue
        elif 'building' in t or t.get('leisure') or t.get('landuse'):
            g = [P.g(p) for r in ([e['geometry']] if e.get('geometry') else [m['geometry'] for m in e.get('members', []) if m.get('geometry')]) for p in r if p]
            if not g or max(x for x, _ in g) > 2738 and any(_in_lake(x + 12, z) for x, z in g):
                continue
            if e['id'] in HEIGHTS:
                t['height'] = str(HEIGHTS[e['id']])
        elif e.get('geometry'):
            g = [p for p in e['geometry'] if p and not _in_lake(P.g(p)[0] + 6, P.g(p)[1])]
            if len(g) < 2:
                continue
            e['geometry'] = g
        out.append(e)
    out.append(_box_way(1, TOWER, 33, 38, GRID, 46))
    out.append(_box_way(2, (TOWER[0] + 2, TOWER[1] + 3), 24, 24, GRID, 141))
    ring = [dict(zip(('lat', 'lon'), LL(*p))) for p in LAKE + LAKE[:1]]
    out.append(dict(type='way', id=SYN + 9, tags=dict(natural='water', name='Lago de Texcoco'), geometry=ring))
    osm[:] = out


if __name__ == '__main__':
    print(f'{LEN:.0f} m')
    for l, (a, b) in zip(LEGS, RNG):
        print(f"  {l['name']:24s} {a:6.0f} {b:6.0f}  y {yy(a):.1f}..{yy(b):.1f}  from {tuple(round(v) for v in at(a))} heading {head(a) - 90:.0f} S of E")

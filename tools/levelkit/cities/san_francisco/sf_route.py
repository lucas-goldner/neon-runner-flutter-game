"""San Francisco: the frame, the line of the track and the hills.

Design frame: metres east / south of REF (x = east, z = south). Street centre
lines were read from the OpenStreetMap extract (ODbL). The game's ground is
flat, so the hills are made here: the track climbs and dives over them, every
house near it is raised by the height of its hill (see `raise_houses`), and
sf_hills.py fills the slopes in between.
"""
import math
import os
import sys

import numpy as np

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', '..'))
import citylib  # noqa: E402

bl = citylib.bl
REF = (37.7905, -122.4055)
BBOX = (37.7850, -122.4275, 37.8175, -122.3955)
_M = 111320.0
_K = _M * math.cos(math.radians(REF[0]))


def W(x, z):
    """Design metres -> (lat, lon)."""
    return (REF[0] - z / _M, REF[1] + x / _K)


START = (2.0, 66.0)                       # Grant Avenue, south of Bush Street
ORIGIN = W(*START)
PROJ = citylib.Proj(*ORIGIN)


# ------------------------------------------------------------ line of the track
def serpent(a, b, half, swing, r):
    """Points of a serpentine made of circular arcs between a and b: `half`
    half-bends that swing `swing` degrees to either side of the axis."""
    L = math.dist(a, b)
    ux, uz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    px, pz = -uz, ux                      # right of the axis
    out, t, q, n = [], 0.0, 0.0, 14
    th, w = 0.0, math.radians(swing)
    seq = [(0, w)] + [(w, -w) if i % 2 == 0 else (-w, w) for i in range(half)]
    seq.append((seq[-1][1], 0.0))
    for h0, h1 in seq:                    # integrate the heading along each arc
        arc = abs(h1 - h0) * r
        m = max(4, int(n * abs(h1 - h0) / (2 * w)))
        for i in range(m):
            th = h0 + (h1 - h0) * (i + .5) / m
            out.append((t, q))
            t += math.cos(th) * arc / m
            q += math.sin(th) * arc / m
    out.append((t, q))
    k = (L - t) / 2                       # centre it between a and b
    drift = q
    res = [(a[0] + ux * (k + t1) + px * (q1 - drift * t1 / t), a[1] + uz * (k + t1) + pz * (q1 - drift * t1 / t)) for t1, q1 in out]
    return res, t


LOMB0, LOMB1 = (-808.9, -1349.4), (-1243.1, -1279.6)   # Taylor St, Hyde St
LU = ((LOMB1[0] - LOMB0[0]) / math.dist(LOMB0, LOMB1), (LOMB1[1] - LOMB0[1]) / math.dist(LOMB0, LOMB1))
HYDE = lambda z: (-1243.1 + (z + 1279.6) * (-1344.1 + 1243.1) / (-1902.1 + 1279.6), z)
_c0 = (LOMB1[0] - LU[0] * 262, LOMB1[1] - LU[1] * 262)
_c1 = (LOMB1[0] - LU[0] * 40, LOMB1[1] - LU[1] * 40)
CROOKED, CROOK_LEN = serpent(_c0, _c1, 5, 57, 21.8)

# the pier's own heading (Hyde Street Pier runs north-west); the bridge goes on
# in the same line
SHORE = HYDE(-1985)
BH = math.radians(-29.5)                  # compass heading of the bridge
BU = (math.sin(BH), -math.cos(BH))        # unit vector along the bridge
BR = (-BU[1], BU[0])                      # to its right
BEND = HYDE(-2010)


def bridge(t, right=0.0):
    """`t` metres along the bridge line from the bend on the pier."""
    return (BEND[0] + BU[0] * t + BR[0] * right, BEND[1] + BU[1] * t + BR[1] * right)


T1, SPAN = 345.0, 640.0                   # first tower, distance to the second
FIN_T = T1 + 268.0

# (point, fillet radius) of the whole centre line
LINE = [
    (START, 0), ((-8.7, -7.8), 400), ((-22.8, -111.8), 400), ((-56.3, -321.3), 400), ((-103.1, -615.5), 400), ((-143.5, -868), 62),
    ((-308, -1000.4), 300), ((-518.5, -1183), 300), ((-719, -1363.4), 52),
    *[(p, None) for p in CROOKED],
    (LOMB1, 27), (BEND, 120), (bridge(FIN_T), 0),
]


def polyline():
    """The centre line with every corner rounded to a true arc."""
    pts = [p for p, _ in LINE]
    out = [np.array(pts[0], float)]
    for i in range(1, len(LINE) - 1):
        p, r = LINE[i]
        a, q, b = (np.array(v, float) for v in (pts[i - 1], p, pts[i + 1]))
        if r is None:
            out.append(q)
            continue
        u, v = (a - q) / np.linalg.norm(a - q), (b - q) / np.linalg.norm(b - q)
        ang = math.acos(max(-1, min(1, float(u @ v))))
        turn = math.pi - ang
        if turn < 0.004:
            out.append(q)
            continue
        d = r * math.tan(turn / 2)
        d = min(d, np.linalg.norm(a - q) * .72, np.linalg.norm(b - q) * .72)
        r = d / math.tan(turn / 2)
        p0, p1 = q + u * d, q + v * d
        mid = (u + v) / np.linalg.norm(u + v)
        c = q + mid * (r / math.sin(ang / 2))
        n = max(2, int(r * turn / 3))
        a0, a1 = math.atan2(*(p0 - c)[::-1]), math.atan2(*(p1 - c)[::-1])
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        out += [c + r * np.array([math.cos(a0 + da * k / n), math.sin(a0 + da * k / n)]) for k in range(n + 1)]
    out.append(np.array(pts[-1], float))
    return np.array(out)


XY = polyline()
_cs = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(XY, axis=0), axis=1))])
LENGTH = float(_cs[-1])


def xz(s):
    return float(np.interp(s, _cs, XY[:, 0])), float(np.interp(s, _cs, XY[:, 1]))


def where(x, z, lo=0.0, hi=1e9):
    """Route distance of the track point nearest to a design position."""
    s = np.arange(lo, min(hi, LENGTH), 1.0)
    d = np.hypot(np.interp(s, _cs, XY[:, 0]) - x, np.interp(s, _cs, XY[:, 1]) - z)
    return float(s[d.argmin()])


# ------------------------------------------------------------------- the hills
S = dict(
    bush=where(-8.7, -7.8), pine=where(-22.8, -111.8), california=where(-39.9, -218), sacramento=where(-56.3, -321.3), clay=where(-71.9, -419.3),
    washington=where(-87.5, -517.4), jackson=where(-103.1, -615.5), pacific=where(-118.7, -713.4), broadway=where(-134.9, -815.3),
    columbus=where(-150.6, -860.3), green=where(-308, -1000.4), union=where(-415, -1093), filbert=where(-518.5, -1183), greenwich=where(-620, -1273),
    lombard=where(-723, -1364), taylor=where(-808.9, -1349.4), jones=where(-953.4, -1326.9), leavenworth=where(-1100.3, -1304.5, 1900, 2300),
    crest=where(-1243.1, -1279.6), chestnut=where(-1259.7, -1383.8), francisco=where(-1276.5, -1490.2), bay=where(-1292.7, -1592),
    north_point=where(-1309.3, -1695.1), beach=where(-1325.2, -1799.6), jefferson=where(-1344.1, -1902.1), bend=where(*BEND))
CROOK0, CROOK1 = where(*CROOKED[0]), where(*CROOKED[-1])
TOWER = where(*bridge(T1))
CREST_Y, DECK_Y = 32.0, 28.0

# (distance, height): level at the crossings, steep in between, like the real grid
KNOTS = [
    (0, 0), (S['bush'] + 22, 0), (S['pine'] - 12, 9.5), (S['pine'] + 16, 9.5), (S['california'] - 13, 17), (S['sacramento'] - 62, 17),
    (S['sacramento'] + 6, 8), (S['sacramento'] + 36, 8), (S['clay'] + 22, 16), (S['washington'] - 6, 16), (S['jackson'] - 14, 5), (S['jackson'] + 18, 5),
    (S['pacific'] - 6, 9.5), (S['pacific'] + 16, 9.5), (S['broadway'] - 6, 0), (S['lombard'] + 32, 0),
    (S['taylor'] + 8, 3.6), (S['taylor'] + 34, 3.6), (S['jones'] - 14, 14), (S['jones'] + 14, 14), (CROOK0 - 4, 16.5), (CROOK0 + 14, 16.5),
    (CROOK1 - 4, 30.6), (CROOK1 + 22, CREST_Y), (S['crest'] + 28, CREST_Y),
    (S['chestnut'] + 2, 21.6), (S['chestnut'] + 28, 21.6), (S['francisco'] - 2, 10.5), (S['francisco'] + 24, 10.5), (S['bay'] - 32, 16), (S['bay'] + 12, 16),
    (S['north_point'] - 6, 3.6), (S['north_point'] + 24, 3.6), (S['beach'] - 40, 0),
    (S['bend'] + 24, 0), (S['bend'] + 24 + 232, DECK_Y), (LENGTH + 50, DECK_Y),
]
_ss = np.arange(0, LENGTH + 1, 1.0)
_raw = np.interp(_ss, [k[0] for k in KNOTS], [k[1] for k in KNOTS])
_g = np.exp(-.5 * (np.arange(-24, 25) / 7.5) ** 2)
_Y = np.convolve(np.pad(_raw, 24, mode='edge'), _g / _g.sum(), 'valid')
_Y[_Y < .05] = 0.0


def y_at(s):
    return float(np.interp(s, _ss, _Y))


# ------------------------------------------------------------------------ legs
L_ = lambda *p: [W(*q) for q in p]
LEGS = [
    dict(name='Dragon Gate', local='Grant Avenue', to=S['pine'] - 2, mix=['gauntlet'], deck='bridge'),
    dict(name='Chinatown', local='Grant Avenue', to=S['broadway'] - 8, mix=['slide', 'gauntlet', 'slide'], deck='bridge'),
    dict(name='North Beach', local='Columbus Avenue', to=S['lombard'] + 22, mix=['traffic', 'yard', 'rail', 'slide', 'trains']),
    dict(name='Painted Row', local='Lombard Street', to=CROOK0 - 6, mix=['slide', 'gauntlet'], deck='bridge'),
    dict(name='Crooked Street', local='Lombard Street', to=S['crest'] - 6, mix=['slide'], deck='bridge'),
    dict(name='Hyde Street Line', local='Hyde Street', to=S['beach'] - 30, mix=['gauntlet', 'slide'], deck='bridge'),
    dict(name='The Old Pier', local='Hyde Street Pier', to=S['bend'] + 20, mix=['yard', 'slide']),
    dict(name='The Red Bridge', local='Golden Bay', to=LENGTH, mix=['slide', 'combo', 'yard'], deck='bridge', shield='101'),
]
_a = 0.0
for _l in LEGS:
    _l['from'], _l['via'] = _a, L_(xz(_a), xz(_l['to']))
    _a = _l['to']
    _l['mode'], _l['height'] = 'line', max(y_at(q) for q in np.arange(_l['from'], _l['to'], 5))


def build_route(city, osm, proj):
    """Stands in for citylib.build_route: an exact line, and heights that
    follow the hills instead of one height per leg."""
    n = int(round(LENGTH / 8.0))
    s = np.linspace(0, LENGTH, n + 1)
    wps, rng = [], []
    for v in s:
        x, z = xz(v)
        leg = next((l for l in LEGS if v < l['to']), LEGS[-1])
        y = y_at(v)
        up = y > .05
        wps.append({'s': citylib.r2(v), 'x': citylib.r2(x - START[0]), 'y': citylib.r2(y if up else 0), 'z': citylib.r2(z - START[1]), 'tx': 0, 'ty': 0, 'tz': 0,
                    'width': 13.6, 'surface': 'skyramp' if up else 'street', 'deck': leg.get('deck', 'bridge') if up else None})
    for i, w in enumerate(wps):
        a, b = wps[max(0, i - 1)], wps[min(n, i + 1)]
        d = np.array([b[k] - a[k] for k in 'xyz'], float)
        d /= np.linalg.norm(d) + 1e-9
        w['tx'], w['ty'], w['tz'] = (round(float(q), 4) for q in d)
    for l in LEGS:
        rng.append((float(s[np.argmin(abs(s - l['from']))]), float(s[np.argmin(abs(s - l['to']))])))
    if osm:
        raise_houses(osm, proj)
    return wps, rng


RT = bl.Route(build_route(None, None, PROJ)[0])


def deck_sections():
    """Route distances at which the game lays the sections of the raised deck
    between Columbus Avenue and the pier (see track_props.dart)."""
    w = build_route(None, None, PROJ)[0]
    i = next(k for k, v in enumerate(w) if v['s'] > CROOK0 and v['surface'] == 'skyramp')
    j = i
    while w[i - 1]['surface'] == 'skyramp':
        i -= 1
    while w[j + 1]['surface'] == 'skyramp':
        j += 1
    s0, s1 = w[i - 1]['s'], w[j + 1]['s']
    n = max(1, math.ceil((s1 - s0) / 4))
    return [s0 + (s1 - s0) * k / n for k in range(n + 1)]


def at(s, right=0.0, fwd=0.0):
    """Design position beside the track, `right` metres to the right."""
    p, h = RT.at(min(max(s, 0), RT.s[-1]))
    return (float(p[0] + START[0] - h[1] * right + h[0] * fwd), float(p[2] + START[1] + h[0] * right + h[1] * fwd))


def yy(s):
    return float(RT.at(min(max(s, 0), RT.s[-1]))[0][1])


def head(s):
    """Heading of the track as a landmark yaw (degrees, 0 = south, 90 = east)."""
    h = RT.at(s)[1]
    return math.degrees(math.atan2(h[0], h[1]))


_grid = np.array([[*xz(v), y_at(v)] for v in np.arange(0, LENGTH, 6.0)])


def hill(x, z):
    """Height of the ground at a design position, and its distance to the track."""
    d = np.hypot(_grid[:, 0] - x, _grid[:, 1] - z)
    i = int(d.argmin())
    w = np.exp(-(d - d[i]) / 9.0)
    y = float((w * _grid[:, 2]).sum() / w.sum())
    return y * float(np.interp(d[i], [0, 45, 160], [1, 1, .6])), float(d[i])


HEIGHTS = {}                              # OSM id -> metres, set by city.py
_seen = set()


def raise_houses(osm, proj):
    """Lifts every mapped house near the track by the height of its hill."""
    for e in osm:
        t = e.get('tags', {})
        if 'building' not in t or e['id'] in _seen:
            continue
        ring = citylib.rings_of(e)
        if not ring:
            continue
        g = [proj.g(p) for p in ring[0]]
        x, z = sum(p[0] for p in g) / len(g) + START[0], sum(p[1] for p in g) / len(g) + START[1]
        up, d = hill(x, z)
        if d > 260:
            continue
        _seen.add(e['id'])
        try:
            h = float(str(t.get('height', '')).replace('m', '').split(';')[0])
        except ValueError:
            h = 0.0
        if h < 3:
            u = ((int(e['id']) * 2654435761) % 1000) / 1000.0
            h = 9 + u * 6
        h = HEIGHTS.get(e['id'], h)
        if z < -1100 and x < -700:        # Russian Hill stays low: the bay must show
            h = min(h, 13.5 if d < 60 else 17.0)
        h += up
        e0 = HYDE(z)[0] - x
        if e0 > 30 and -1960 < z < -1190:   # west of Hyde Street nothing hides the bay
            h = max(4.5, min(h, 32.0 - .04 * math.dist((x, z), LOMB1)))
        t['height'] = str(round(h, 1))


if __name__ == '__main__':
    print('length %.0f' % LENGTH, 'crooked', round(CROOK_LEN), 'of', round(math.dist(_c0, _c1)))
    for k, v in S.items():
        print(f'  {k:12s} {v:6.0f}  y {y_at(v):5.1f}')
    for l in LEGS:
        print(f"  {l['name']:18s} {l['from']:6.0f} {l['to']:6.0f}  h {l['height']:.1f}")
    print('tower', TOWER, 'slope max', max(abs(np.diff(_Y[::8]))) / 8)
    k = np.diff(np.unwrap(np.arctan2(*np.diff(np.array([xz(v) for v in np.arange(0, LENGTH, 8)]), axis=0).T)))
    print('min radius', 8 / abs(k).max(), 'at', abs(k).argmax() * 8)

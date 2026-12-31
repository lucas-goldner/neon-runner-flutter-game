"""City level kit: turns a compact `city.py` + OpenStreetMap into a level JSON.

See README.md in this folder for the `CITY` format.
Map data (c) OpenStreetMap contributors, ODbL.
"""
import copy
import gzip
import json
import math
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'shinjuku_extension'))
import build_level as bl  # noqa: E402  (geometry / graph helpers)
import geo  # noqa: E402
import obstacles as ob  # noqa: E402
import walls as wall_fix  # noqa: E402

MIRRORS = ['https://overpass.kumi.systems/api/interpreter',
           'https://overpass.private.coffee/api/interpreter',
           'https://maps.mail.ru/osm/tools/overpass/api/interpreter']
HALF = 6.8        # lane corridor half width kept clear of buildings
CLEAR = 9.5       # building footprints closer than this to the route are dropped


def r1(v):
    return round(float(v), 1)


def r2(v):
    return round(float(v), 2)


# ---------------------------------------------------------------- projection
class Proj:
    def __init__(self, lat, lon):
        self.lat, self.lon = lat, lon
        self.mlat, self.mlon = 111320.0, 111320.0 * math.cos(math.radians(lat))

    def ll(self, lat, lon):
        """(lat, lon) -> (x east, z south) in metres."""
        return ((lon - self.lon) * self.mlon, -(lat - self.lat) * self.mlat)

    def g(self, p):
        return self.ll(p['lat'], p['lon'])


# --------------------------------------------------------------------- fetch
def fetch(city_dir, name, query, tries=8):
    """Runs an Overpass query once and caches it as <name>.json.gz."""
    out = os.path.join(city_dir, name + '.json.gz')
    if os.path.exists(out):
        return json.load(gzip.open(out))['elements']
    q = os.path.join(city_dir, '.query.txt')
    open(q, 'w').write(query)
    for i in range(tries):
        url = MIRRORS[i % len(MIRRORS)]
        r = subprocess.run(['curl', '-s', '-m', '300', '-A', 'level-builder/1.0', '--data-urlencode',
                            f'data@{q}', url], capture_output=True)
        if r.stdout[:1] == b'{':
            d = json.loads(r.stdout)
            if d.get('elements'):
                json.dump({'elements': d['elements']}, gzip.open(out, 'wt'), separators=(',', ':'))
                os.remove(q)
                print(f'fetched {name}: {len(d["elements"])} elements from {url}', file=sys.stderr)
                return d['elements']
        print(f'  overpass busy ({url}), retrying ...', file=sys.stderr)
        time.sleep(12 + 6 * i)
    raise SystemExit(f'Overpass query {name} failed; re-run later')


def standard_query(bbox):
    b = ','.join(f'{v:.5f}' for v in bbox)
    return f'''[out:json][timeout:240];
(
  way["building"]({b});
  relation["building"]["type"="multipolygon"]({b});
  way["highway"~"^(motorway|trunk|primary|secondary|tertiary|unclassified|residential|pedestrian|living_street|motorway_link|trunk_link|primary_link|secondary_link|tertiary_link|footway|cycleway|path)$"]["area"!="yes"]({b});
  way["railway"~"^(rail|subway|light_rail|tram|narrow_gauge|disused|abandoned)$"]({b});
  way["leisure"~"^(park|garden)$"]({b});
  relation["leisure"~"^(park|garden)$"]({b});
  way["landuse"~"^(forest|grass)$"]({b});
  way["natural"~"^(water|wood)$"]({b});
  relation["natural"="water"]({b});
  way["waterway"="riverbank"]({b});
  way["man_made"~"^(bridge|pier|breakwater)$"]({b});
  way["natural"="coastline"]({b});
  node["railway"="station"]({b});
);
out geom;'''


def relation_query(bbox):
    b = ','.join(f'{v:.5f}' for v in bbox)
    return f'''[out:json][timeout:240];
(
  relation["building"]["type"="multipolygon"]({b});
  relation["leisure"~"^(park|garden)$"]({b});
  relation["natural"="water"]({b});
);
out geom;'''


def merge(*lists):
    """Concatenates extracts, one entry per element, preferring entries that
    carry geometry."""
    out = {}
    for e in (x for l in lists for x in l):
        k = (e['type'], e['id'])
        if k not in out or (not out[k].get('members') and e.get('members')):
            out[k] = e
    return list(out.values())


# ------------------------------------------------------------------- polygons
def rings_of(e):
    """Outer rings (lists of lat/lon dicts) of a way or multipolygon."""
    if e['type'] == 'way':
        return [e['geometry']] if len(e.get('geometry', [])) >= 4 else []
    segs = [[p for p in m['geometry'] if p] for m in e.get('members', [])
            if m.get('role') in ('outer', '') and m.get('geometry')]
    out = []
    key = lambda p: (round(p['lat'], 7), round(p['lon'], 7))
    while segs:
        ring = list(segs.pop(0))
        grew = True
        while grew and key(ring[0]) != key(ring[-1]):
            grew = False
            for i, s in enumerate(segs):
                if key(s[0]) == key(ring[-1]):
                    ring += s[1:]
                elif key(s[-1]) == key(ring[-1]):
                    ring += s[::-1][1:]
                elif key(s[-1]) == key(ring[0]):
                    ring = s[:-1] + ring
                elif key(s[0]) == key(ring[0]):
                    ring = s[::-1][:-1] + ring
                else:
                    continue
                segs.pop(i)
                grew = True
                break
        if len(ring) >= 4:
            out.append(ring)
    return out


def clip_rect(poly, x0, x1, z0, z1):
    """Sutherland-Hodgman clip of [(x, z)] to a rectangle."""
    def cut(pts, inside, inter):
        out = []
        for i in range(len(pts)):
            a, b = pts[i - 1], pts[i]
            ia, ib = inside(a), inside(b)
            if ib:
                if not ia:
                    out.append(inter(a, b))
                out.append(b)
            elif ia:
                out.append(inter(a, b))
        return out

    def ix(v):
        return lambda a, b: (v, a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0]))

    def iz(v):
        return lambda a, b: (a[0] + (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1]), v)

    for ins, it in ((lambda p: p[0] >= x0, ix(x0)), (lambda p: p[0] <= x1, ix(x1)),
                    (lambda p: p[1] >= z0, iz(z0)), (lambda p: p[1] <= z1, iz(z1))):
        poly = cut(poly, ins, it)
        if len(poly) < 3:
            return []
    return poly


def simplify(pts, eps):
    """Douglas-Peucker."""
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    st = [(0, len(pts) - 1)]
    while st:
        a, b = st.pop()
        m, mi = 0.0, -1
        for i in range(a + 1, b):
            d = bl.seg_dist(*pts[i], *pts[a], *pts[b])
            if d > m:
                m, mi = d, i
        if m > eps:
            keep[mi] = True
            st += [(a, mi), (mi, b)]
    return [p for p, k in zip(pts, keep) if k]


def area2(p):
    return sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))


# ---------------------------------------------------------------- route build
ROADS = ('motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'pedestrian',
         'living_street', 'motorway_link', 'trunk_link', 'primary_link', 'secondary_link', 'tertiary_link')
PATHS = ROADS + ('footway', 'cycleway', 'path')


def trace_leg(osm, proj, leg):
    via = [proj.ll(*v) for v in leg['via']]
    mode = leg.get('mode', 'road')
    if mode == 'line':  # straight / smooth line through the via points
        return bl.resample(np.array(via, float), 3.0)
    prefer = leg.get('prefer', [])
    prefer = [prefer] if isinstance(prefer, str) else prefer
    if mode == 'rail':
        pred = lambda t: 'railway' in t
    elif mode == 'path':
        pred = lambda t: t.get('highway') in PATHS
    else:
        pred = lambda t: t.get('highway') in ROADS

    def cost(t):
        n = (t.get('name') or '') + '|' + (t.get('name:en') or '') + '|' + (t.get('ref') or '')
        if any(p in n for p in prefer):
            return 1.0
        return 4.0 if prefer else {'footway': 1.6, 'path': 1.6, 'cycleway': 1.4}.get(t.get('highway'), 1.0)

    nodes, adj = bl.graph(osm, pred, cost)
    pts = []
    for a, b in zip(via, via[1:]):
        for v in (a, b):
            n = nodes[bl.nearest(nodes, v)]
            if math.dist(n, v) > 60:
                print(f'WARNING via point {v} is {math.dist(n, v):.0f} m from the {mode} network', file=sys.stderr)
        try:
            p = bl.dijkstra(nodes, adj, a, b)
        except KeyError:
            raise SystemExit(f'no {mode} path between via points {a} and {b} (leg {leg.get("name")})')
        pts += p if not pts else p[1:]
    out = np.array(pts, float)
    if leg.get('center', True) and prefer and mode in ('road', 'rail'):
        segs = bl.segments_named(osm, lambda t: pred(t) and any(
            p in ((t.get('name') or '') + '|' + (t.get('ref') or '')) for p in prefer))
        if segs:
            out = bl.centerline(out, segs, 16 if mode == 'road' else 9)
    return out


def heading_changes(pts):
    d = np.diff(pts, axis=0)
    a = np.unwrap(np.arctan2(d[:, 0], d[:, 1]))
    return np.diff(a)


def build_route(city, osm, proj):
    def trim(p, a, b):
        """Drops `a` m from the start and `b` m from the end of a polyline."""
        c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        if c[-1] < 4 * max(a, b):
            return p
        m = (c >= a) & (c <= c[-1] - b)
        return p[m]

    parts, meta = [], []
    legs = city['legs']
    for i, leg in enumerate(legs):
        # legs traced separately meet on different carriageways: cut 22 m on
        # both sides of every joint and let the smoother bridge the gap
        p = trim(bl.resample(trace_leg(osm, proj, leg), 3.0), 22 if i else 0, 22 if i < len(legs) - 1 else 0)
        parts.append(p)
        meta += [i] * len(p)
    xy = np.concatenate(parts)
    # drop near-duplicate points, resample to 3 m, carrying the leg index
    keep = [0]
    for i in range(1, len(xy)):
        if np.linalg.norm(xy[i] - xy[keep[-1]]) > 0.5:
            keep.append(i)
    xy, meta = xy[keep], np.array(meta, float)[keep]
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))])
    n = int(d[-1] // 3) + 1
    t = np.linspace(0, d[-1], n)
    pts = np.stack([np.interp(t, d, xy[:, 0]), np.interp(t, d, xy[:, 1])], 1)
    legi = np.array([int(meta[min(len(meta) - 1, np.searchsorted(d, v))]) for v in t])
    # smooth until the tightest corner has a >= 24 m radius
    pts = bl.smooth(pts, 5.0, keep_ends=5)
    for _ in range(90):
        k = np.abs(heading_changes(pts)) / 3.0
        bad = np.where(k > 1 / 26)[0]
        if not len(bad):
            break
        sm = bl.smooth(pts, 4.0, keep_ends=5)
        idx = np.arange(len(pts))
        w = np.exp(-0.5 * (np.abs(idx[:, None] - (bad + 1)[None, :]).min(1) / 9.0) ** 2)[:, None]
        pts = pts * (1 - w) + sm * w
        pts = bl.resample(pts, 3.0) if _ % 6 == 5 else pts
        if len(pts) != len(legi):
            legi = legi[np.linspace(0, len(legi) - 1, len(pts)).round().astype(int)]
    # heights: every leg has a deck height; changes ease over leg['ramp'] m
    cs = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    h = np.array([float(city['legs'][i].get('height', 0.0)) for i in legi])
    y = h.copy()
    for i in range(1, len(h)):
        if h[i] != h[i - 1]:
            L = float(city['legs'][legi[i]].get('ramp', max(90.0, abs(h[i] - h[i - 1]) * 13)))
            a = cs[i]
            m = (cs >= a) & (cs <= a + L)
            e = (cs[m] - a) / L
            base = y[i - 1]
            y[m] = base + (h[i] - base) * (e ** 3 * (e * (e * 6 - 15) + 10))
    step = 8.0
    n = int(round(cs[-1] / step))
    s = np.linspace(0, cs[-1], n + 1)
    X, Z, Y = np.interp(s, cs, pts[:, 0]), np.interp(s, cs, pts[:, 1]), np.interp(s, cs, y)
    L = legi[np.minimum(len(legi) - 1, np.searchsorted(cs, s))]
    wps = []
    for i in range(n + 1):
        leg = city['legs'][L[i]]
        up = Y[i] > 0.05
        wps.append({'s': r2(s[i]), 'x': r2(X[i]), 'y': r2(Y[i]), 'z': r2(Z[i]), 'tx': 0, 'ty': 0, 'tz': 0,
                    'width': float(leg.get('width', 13.6)), 'surface': 'skyramp' if up else 'street',
                    'deck': leg.get('deck', city['theme'].get('deck', 'concrete')) if up else None})
    for i, w in enumerate(wps):
        a, b = wps[max(0, i - 1)], wps[min(n, i + 1)]
        dx, dy, dz = b['x'] - a['x'], b['y'] - a['y'], b['z'] - a['z']
        m = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
        w['tx'], w['ty'], w['tz'] = round(dx / m, 4), round(dy / m, 4), round(dz / m, 4)
    # leg s-ranges
    rng = []
    for i in range(len(city['legs'])):
        idx = np.where(L == i)[0]
        rng.append((float(s[idx[0]]), float(s[min(n, idx[-1] + 1)])) if len(idx) else (0.0, 0.0))
    return wps, rng


# ------------------------------------------------------------------ landmarks
def part_faces(p):
    """Tessellates one landmark part -> list of polygons [(x, y, z) ...].
    Mirrors lib/game/landmarks.dart; used for previews and clearance checks."""
    sh = p['shape']
    F = []

    def boxf(cx, cy, cz, w, h, d, yaw=0.0, top=1.0):
        c, s = math.cos(yaw), math.sin(yaw)

        def q(lx, ly, lz):
            k = top if ly > 0 else 1.0
            lx, lz = lx * k, lz * k
            return (cx + lx * c + lz * s, cy + ly, cz - lx * s + lz * c)
        v = [q(x * w / 2, y * h / 2, z * d / 2) for y in (-1, 1) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        return [[v[0], v[1], v[2], v[3]], [v[4], v[5], v[6], v[7]]] + \
            [[v[i], v[(i + 1) % 4], v[(i + 1) % 4 + 4], v[i + 4]] for i in range(4)]

    if sh == 'box':
        F = boxf(*p['pos'], *p['size'], math.radians(p.get('yaw', 0)), p.get('top', 1.0))
    elif sh == 'cylinder':
        x, y, z = p['pos']
        n = int(p.get('seg', 16))
        rb = p.get('r', p.get('rBottom', 1.0))
        rt = p.get('rTop', rb)
        h = p['height']
        sx, sz = p.get('stretch', [1, 1])
        a = [(math.cos(2 * math.pi * i / n + math.pi / n), math.sin(2 * math.pi * i / n + math.pi / n)) for i in range(n)]
        lo = [(x + c * rb * sx, y, z + s * rb * sz) for c, s in a]
        hi = [(x + c * rt * sx, y + h, z + s * rt * sz) for c, s in a]
        F = [[lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]] for i in range(n)] + [hi]
    elif sh == 'sphere':
        x, y, z = p['pos']
        r = p.get('radii') or [p['r']] * 3
        n, m = int(p.get('seg', 16)), int(p.get('rings', 8))
        lo = 0.0 if p.get('half') else -math.pi / 2
        g = [[(x + r[0] * math.cos(e) * math.cos(t), y + r[1] * math.sin(e), z + r[2] * math.cos(e) * math.sin(t))
              for t in (2 * math.pi * i / n for i in range(n))]
             for e in (lo + (math.pi / 2 - lo) * j / m for j in range(m + 1))]
        F = [[g[j][i], g[j][(i + 1) % n], g[j + 1][(i + 1) % n], g[j + 1][i]] for j in range(m) for i in range(n)]
    elif sh == 'prism':
        pts, y0, y1, k = p['points'], p['y0'], p['y1'], p.get('top', 1.0)
        cx, cz = sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts)
        lo = [(a, y0, b) for a, b in pts]
        hi = [(cx + (a - cx) * k, y1, cz + (b - cz) * k) for a, b in pts]
        n = len(pts)
        F = [[lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]] for i in range(n)] + [hi]
    elif sh == 'gable':  # triangular roof, ridge along local z
        x, y, z = p['pos']
        w, h, d = p['size']
        c, s = math.cos(math.radians(p.get('yaw', 0))), math.sin(math.radians(p.get('yaw', 0)))
        q = lambda lx, ly, lz: (x + lx * c + lz * s, y + ly, z - lx * s + lz * c)
        a, b, t = q(-w / 2, 0, -d / 2), q(w / 2, 0, -d / 2), q(0, h, -d / 2)
        a2, b2, t2 = q(-w / 2, 0, d / 2), q(w / 2, 0, d / 2), q(0, h, d / 2)
        F = [[a, b, t], [b2, a2, t2], [a, t, t2, a2], [b, b2, t2, t]]
    elif sh == 'arch':  # wall w x h x d with a round-headed opening
        x, y, z = p['pos']
        w, h, d = p['size']
        ow, oh = p['opening']
        c, s = math.cos(math.radians(p.get('yaw', 0))), math.sin(math.radians(p.get('yaw', 0)))
        q = lambda lx, ly, lz: (x + lx * c + lz * s, y + ly, z - lx * s + lz * c)
        r = min(ow / 2, oh)
        n = int(p.get('seg', 8))
        cur = [(-ow / 2, 0.0)] + [(-ow / 2 * math.cos(math.pi * i / n), oh - r + r * math.sin(math.pi * i / n))
                                  for i in range(n + 1)] + [(ow / 2, 0.0)]
        for zz in (-d / 2, d / 2):
            F.append([q(-w / 2, 0, zz), q(-ow / 2, 0, zz), q(-ow / 2, h, zz), q(-w / 2, h, zz)])
            F.append([q(ow / 2, 0, zz), q(w / 2, 0, zz), q(w / 2, h, zz), q(ow / 2, h, zz)])
            for (ax, ay), (bx, by) in zip(cur, cur[1:]):
                if bx > ax:
                    F.append([q(ax, ay, zz), q(bx, by, zz), q(bx, h, zz), q(ax, h, zz)])
        for (ax, ay), (bx, by) in zip(cur, cur[1:]):
            F.append([q(ax, ay, -d / 2), q(bx, by, -d / 2), q(bx, by, d / 2), q(ax, ay, d / 2)])
        for sx in (-w / 2, w / 2):
            F.append([q(sx, 0, -d / 2), q(sx, 0, d / 2), q(sx, h, d / 2), q(sx, h, -d / 2)])
        F.append([q(-w / 2, h, -d / 2), q(w / 2, h, -d / 2), q(w / 2, h, d / 2), q(-w / 2, h, d / 2)])
    elif sh == 'beam':  # square bar between two points
        a, b, t = np.array(p['from'], float), np.array(p['to'], float), p.get('thick', 0.4) / 2
        d = b - a
        d /= np.linalg.norm(d) + 1e-9
        u = np.cross(d, [0, 1, 0]) if abs(d[1]) < 0.95 else np.cross(d, [1, 0, 0])
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        o = [u + v, u - v, -u - v, -u + v]
        lo, hi = [tuple(a + k * t) for k in o], [tuple(b + k * t) for k in o]
        F = [[lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]] for i in range(4)] + [lo, hi]
    elif sh == 'torus':
        x, y, z = p['pos']
        R, r, ax = p['r'], p['tube'], p.get('axis', 'z')
        n, m = int(p.get('seg', 36)), int(p.get('sides', 6))

        def q(i, j):
            t, f = 2 * math.pi * i / n, 2 * math.pi * j / m
            a, b, c = (R + r * math.cos(f)) * math.cos(t), (R + r * math.cos(f)) * math.sin(t), r * math.sin(f)
            return {'z': (x + a, y + b, z + c), 'x': (x + c, y + b, z + a), 'y': (x + a, y + c, z + b)}[ax]
        F = [[q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)] for i in range(n) for j in range(m)]
    elif sh == 'lathe':  # a profile [[r, y], ...] turned around the y axis
        x, y, z = p['pos']
        n = int(p.get('seg', 16))
        sx, sz = p.get('stretch', [1, 1])
        a = [2 * math.pi * (i + 0.5) / n for i in range(n)]
        R = [[(x + math.cos(t) * r * sx, y + h, z + math.sin(t) * r * sz) for t in a] for r, h in p['profile']]
        F = [[A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]] for A, B in zip(R, R[1:]) for i in range(n)]
        if p['profile'][-1][0] > 0.01:
            F.append(R[-1])
    elif sh == 'loft':  # skin over rings of 3D points, all with the same count
        R = [[tuple(map(float, v)) for v in q] for q in p['rings']]
        n = len(R[0])
        if any(len(q) != n for q in R):
            raise SystemExit('loft: every ring needs the same number of points')
        F = [[A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]] for A, B in zip(R, R[1:]) for i in range(n)]
        if p.get('caps', True):
            F += [R[0], R[-1]]
    else:
        raise SystemExit(f'unknown part shape {sh!r}')
    if p.get('rot'):  # degrees around z, then x, then y, about `pivot` or `pos`
        rx, ry, rz = (math.radians(v) for v in p['rot'])
        ox, oy, oz = p.get('pivot') or p.get('pos') or (0, 0, 0)

        def turn(v):
            x, y, z = v[0] - ox, v[1] - oy, v[2] - oz
            x, y = x * math.cos(rz) - y * math.sin(rz), x * math.sin(rz) + y * math.cos(rz)
            y, z = y * math.cos(rx) - z * math.sin(rx), y * math.sin(rx) + z * math.cos(rx)
            x, z = x * math.cos(ry) + z * math.sin(ry), -x * math.sin(ry) + z * math.cos(ry)
            return x + ox, y + oy, z + oz
        F = [[turn(v) for v in q] for q in F]
    return F


def expand(parts):
    """Applies `repeat` (linear) and `around` (circular / elliptic) copies."""
    out = []
    for p in parts:
        rp, ar = p.get('repeat'), p.get('around')
        F = part_faces(p)
        xf = [lambda v: v]
        if rp:
            dx, dy, dz = rp['step']
            xf = [(lambda k: lambda v: (v[0] + dx * k, v[1] + dy * k, v[2] + dz * k))(k) for k in range(rp['n'])]
        if ar:
            n, rx, rz = ar['n'], ar['r'], ar.get('rz', ar['r'])
            a0, a1 = math.radians(ar.get('from', 0)), math.radians(ar.get('to', 360))
            cx, cz = ar.get('center', [0, 0])

            def mk(k):
                t = a0 + (a1 - a0) * k / n
                yaw = math.atan2(math.cos(t) / rx, math.sin(t) / rz)
                c, s = math.cos(yaw), math.sin(yaw)
                return lambda v: (cx + rx * math.cos(t) + v[0] * c + v[2] * s, v[1],
                                  cz + rz * math.sin(t) - v[0] * s + v[2] * c)
            xf = [mk(k) for k in range(n)]
        for f in xf:
            out += [(p, [f(v) for v in poly]) for poly in F]
    return out


def place_landmark(lm, route, proj):
    """Resolves lat/lon or along-route placement to pos / yaw (radians)."""
    o = {k: v for k, v in lm.items() if k not in ('at', 'along', 'yaw', 'offset')}
    if 'along' in lm:  # snapped to the route centreline: gates, bridges
        a = lm['along']
        if isinstance(a, (tuple, list)):
            x, z = proj.ll(*a)
            s = route.project(x, z, 0, route.s[-1])
        else:
            s = float(a) if a >= 0 else route.s[-1] + a
        p, h = route.at(s)
        lat, fwd = lm.get('offset', (0, 0))
        q = route.place(s, lat, 0)
        y = p[1] if lm.get('on_deck') else 0.0
        o['pos'] = [r2(q[0] + h[0] * fwd), r2(y), r2(q[2] + h[1] * fwd)]
        o['yaw'] = round(math.atan2(h[0], h[1]) + math.radians(lm.get('yaw', 0)), 4)
        o['s'] = r2(s)
    else:
        x, z = proj.ll(*lm['at'])
        o['pos'] = [r2(x), r2(lm.get('y', 0)), r2(z)]
        o['yaw'] = round(math.radians(lm.get('yaw', 0)), 4)
    return o


def world_faces(lm):
    c, s = math.cos(lm['yaw']), math.sin(lm['yaw'])
    k = lm.get('scale', 1.0)
    x, y, z = lm['pos']
    return [(p, [(x + (v[0] * c + v[2] * s) * k, y + v[1] * k, z + (-v[0] * s + v[2] * c) * k) for v in f])
            for p, f in expand(lm['parts'])]


def edge_cloud(faces, step=0.9):
    """Points along the edges of polygons, for clearance checks."""
    out = [np.zeros((0, 3))]
    for f in faces:
        v = np.array(f, float)
        for a, b in zip(v, np.roll(v, -1, axis=0)):
            n = int(min(400, np.linalg.norm(b - a) / step)) + 1
            out.append(a + (b - a) * (np.arange(n) / n)[:, None])
    return np.concatenate(out)


# ------------------------------------------------------------------- preview
def hexrgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def draw_faces(faces, path, size=(900, 700), azim=35, elev=18, label='', person=True):
    """Painter's-algorithm orthographic render of [(part, polygon)]."""
    from PIL import Image, ImageDraw
    a, e = math.radians(azim), math.radians(elev)
    f = (-math.sin(a) * math.cos(e), -math.sin(e), -math.cos(a) * math.cos(e))
    r = (math.cos(a), 0, -math.sin(a))
    u = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0])
    if u[1] < 0:
        u = tuple(-v for v in u)
    dot = lambda p, q: p[0] * q[0] + p[1] * q[1] + p[2] * q[2]
    if not faces:
        return
    xs = [dot(v, r) for _, g in faces for v in g]
    ys = [dot(v, u) for _, g in faces for v in g]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    k = min((size[0] - 60) / max(1e-3, x1 - x0), (size[1] - 60) / max(1e-3, y1 - y0))
    im = Image.new('RGB', size, (18, 24, 38))
    d = ImageDraw.Draw(im)
    P = lambda v: (30 + (dot(v, r) - x0) * k, size[1] - 30 - (dot(v, u) - y0) * k)
    order = sorted(faces, key=lambda t: -sum(dot(v, f) for v in t[1]) / len(t[1]))
    for p, g in reversed(sorted(order, key=lambda t: sum(dot(v, f) for v in t[1]) / len(t[1]))):
        ax, ay, az = (g[1][i] - g[0][i] for i in range(3))
        bx, by, bz = (g[2][i] - g[0][i] for i in range(3))
        n = (ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx)
        m = math.sqrt(dot(n, n)) + 1e-9
        lit = 0.35 + 0.65 * abs(dot(n, (0.45, 0.75, 0.48))) / m
        c = hexrgb(p.get('color', '#8899AA'))
        col = [v * lit for v in c]
        if p.get('emissive'):
            g2 = min(1.0, p.get('glow', 1.0) * 0.7)
            col = [v * (1 - g2) + w * g2 for v, w in zip(col, hexrgb(p['emissive']))]
        if len(g) >= 3:
            d.polygon([P(v) for v in g], fill=tuple(int(min(255, v)) for v in col))
    if label:
        d.text((12, 8), f'{label}   {x1 - x0:.0f} m wide', fill=(230, 236, 245))
    im.save(path)


def draw_map(lvl, path, W=1100):
    from PIL import Image, ImageDraw
    R = lvl['route']
    b = lvl['meta']['worldBounds']
    S = W / (b['maxX'] - b['minX'])
    S = min(S, 1500 / (b['maxZ'] - b['minZ']))
    im = Image.new('RGB', (int((b['maxX'] - b['minX']) * S), int((b['maxZ'] - b['minZ']) * S)), (12, 16, 24))
    d = ImageDraw.Draw(im)
    P = lambda x, z: ((x - b['minX']) * S, (z - b['minZ']) * S)
    for w in lvl['meta']['water']:
        if len(w) > 2:
            d.polygon([P(*p) for p in w], fill=(20, 48, 84))
    for p in lvl['overview']['parks']:
        d.polygon([P(*q) for q in p['points']], fill=(18, 52, 38))
    for w in lvl['streets']['ways']:
        d.line([P(*p) for p in w['points']], fill=(50, 60, 80), width=1)
    for q in lvl['buildings']:
        d.polygon([P(*p) for p in q['footprint']], fill=(62, 74, 100) if q['height'] < 58 else (110, 104, 80))
    for q in R['platforms']:
        pass
    wp = R['waypoints']
    for a, c in zip(wp, wp[1:]):
        d.line([P(a['x'], a['z']), P(c['x'], c['z'])], fill=(255, 120, 40) if a['y'] < 0.05 else (90, 220, 140), width=3)
    for l in lvl['meta']['landmarks']:
        x, _, z = l['pos']
        q = P(x, z)
        d.ellipse([q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5], outline=(255, 220, 80), width=2)
        d.text((q[0] + 7, q[1] - 6), l['name'], fill=(255, 230, 150))
    for g in R['streetSegments']:
        p = min(wp, key=lambda w: abs(w['s'] - (g['sStart'] + g['sEnd']) / 2))
        q = P(p['x'], p['z'])
        d.text((q[0] + 8, q[1] + 4), g['en'], fill=(255, 255, 255))
    im.save(path)


def _reaches(fp, track, r):
    """Whether a footprint comes within [r] of the track (generous near its corners)."""
    p = np.array(fp, float)
    lo, hi = p.min(0) - r, p.max(0) + r
    return bool(((track > lo) & (track < hi)).all(1).any())


# --------------------------------------------------------------------- build
def build(city, city_dir):
    proj = Proj(*city['origin'])
    bl.LAT0, bl.LON0, bl.MLAT, bl.MLON = proj.lat, proj.lon, proj.mlat, proj.mlon
    osm = fetch(city_dir, 'osm', city.get('query') or standard_query(city['bbox']))
    extra = [fetch(city_dir, f'osm_extra{i}', q) for i, q in enumerate(city.get('extra_queries', []))]
    osm = merge(osm, *extra)
    rel = [e for e in osm if e['type'] == 'relation']
    if rel and sum(1 for e in rel if e.get('members')) < len(rel) * 0.5:
        # extracts cached by the first kit version came without relation members
        osm = merge(osm, fetch(city_dir, 'osm_relations', relation_query(city['bbox'])))
    rng = np.random.default_rng(city.get('seed', 7))
    theme = city['theme']
    # most cities are masonry below the towers; override per city
    theme.setdefault('facade_style', {'low': 'classic', 'mid': 'classic', 'tower': 'modern'})
    pal = city['palette']
    errors, warns = [], []

    wps, leg_rng = build_route(city, osm, proj)
    rt = bl.Route(wps)
    length = wps[-1]['s']

    # ---- landmarks
    lms = [place_landmark(l, rt, proj) for l in city.get('landmarks', [])]
    lm_faces = {l['id']: world_faces(l) for l in lms}
    avoid = []
    poly = [(w['x'], w['z']) for w in wps]
    grid = bl.Grid([poly], 40)
    prev = os.path.join(city_dir, 'preview')
    os.makedirs(prev, exist_ok=True)
    samples = [(s,) + tuple(rt.at(s)) for s in np.arange(0, length + 0.1, 2.0)]
    SP = np.array([[q[1][0], q[1][1], q[1][2], q[2][0], q[2][1]] for q in samples])

    def nearest_sample(Q):
        """Distance to, and index of, the closest 2 m track sample."""
        D, I = [], []
        for i in range(0, len(Q), 4000):
            d = ((Q[i:i + 4000, None, :] - SP[None, :, [0, 2]]) ** 2).sum(2)
            I.append(d.argmin(1))
            D.append(np.sqrt(d.min(1)))
        return np.concatenate(D), np.concatenate(I)

    for l in lms:
        hit = None
        # sample every face edge densely enough to notice posts in the lanes
        own, pts = [], []
        lo, hi = SP[:, [0, 2]].min(0) - 14, SP[:, [0, 2]].max(0) + 14
        for k, (p, f) in enumerate(lm_faces[l['id']]):
            V = np.array(f)
            if (V[:, 0].max() < lo[0] or V[:, 0].min() > hi[0] or V[:, 2].max() < lo[1] or V[:, 2].min() > hi[1]):
                continue
            E = np.roll(V, 1, axis=0) - V
            m = np.maximum(1, (np.sqrt((E ** 2).sum(1)) / 1.5).astype(int))
            for i in range(len(V)):
                pts.append(V[i] + E[i] * (np.arange(m[i]) / m[i])[:, None])
                own.append(np.full(m[i], k))
        near = []
        if pts:
            Q, own = np.concatenate(pts), np.concatenate(own)
            d, idx = nearest_sample(Q[:, [0, 2]])
            m = d < 12
            Q, own, S = Q[m], own[m], SP[idx[m]]
            sv = idx[m] * 2.0
            dy = Q[:, 1] - S[:, 1]
            lat = np.abs((Q[:, 0] - S[:, 0]) * -S[:, 4] + (Q[:, 2] - S[:, 2]) * S[:, 3])
            near = list(sv[(dy > -1) & (dy < 8.5)])  # geometry far overhead leaves the lanes playable
            bad = np.where((lat < 6.2) & (dy > 0.35) & (dy < 6.7))[0]
            if len(bad):
                q = bad[0]
                hit = (lm_faces[l['id']][own[q]][0], sv[q], lat[q], dy[q])
        if hit:
            errors.append(f'landmark {l["id"]}: part {hit[0].get("name", hit[0]["shape"])} blocks the lanes at '
                          f's={hit[1]:.0f} (lateral {hit[2]:.1f} m, {hit[3]:.1f} m above the track); keep '
                          f'|lateral| >= 6.4 m or >= 6.8 m above the track')
        if near:
            avoid.append((min(near) - 8, max(near) + 8))
    # merge avoid ranges but leave long bridges playable
    avoid = [a for a in avoid if a[1] - a[0] < 90]

    # ---- buildings
    dfl = city.get('default_height')

    def height_of(t, area, wid, x, z):
        for k in ('height', 'building:height'):
            try:
                v = float(str(t[k]).replace('m', '').split(';')[0].strip())
                if v > 2:
                    return v
            except (KeyError, ValueError):
                pass
        try:
            return float(str(t['building:levels']).split(';')[0]) * 3.4 + 1.5
        except (KeyError, ValueError):
            pass
        u = ((int(wid) * 2654435761) % 1000) / 1000.0
        if dfl:
            return float(dfl(t, area, u, x, z))
        return (24 + u * 26) if area > 1500 else (14 + u * 14 if area > 300 else 8 + u * 9)

    skip = set(city.get('skip_buildings', []))
    skip_r = [(proj.ll(*c), r) for c, r in city.get('clear_circles', [])]
    lm_box = []
    for l in lms:
        v = [q for _, f in lm_faces[l['id']] for q in f]
        if v and not l.get('keep_buildings'):
            lm_box.append((min(q[0] for q in v), max(q[0] for q in v), min(q[2] for q in v), max(q[2] for q in v)))
    cands, tall = [], []
    track = np.array([[q[1][0], q[1][2]] for q in samples[::2]])  # every 4 m
    skyline_min = city.get('skyline_min', 75)
    lane = geo.corridor(track, city.get('street_half', 10.2)) if city.get('street_walls') else None
    for e in osm:
        t = e.get('tags', {})
        if 'building' not in t or t['building'] in ('no', 'roof', 'bridge') or e['id'] in skip:
            continue
        fps = [[proj.g(p) for p in ring] for ring in rings_of(e)]
        if lane:  # narrow streets keep their fronts, moved back to the edge of the track
            fps = [q for p in fps for q in (geo.cut_back(p, lane) if _reaches(p, track, 14) else [p])]
        for k, pts in enumerate(fps):
            cx, cz = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            if ((track - (cx, cz)) ** 2).sum(1).min() > 810000:
                continue
            area = abs(area2(pts)) / 2
            if area < 45:
                continue
            h = max(5.0, min(245.0, height_of(t, area, e['id'], cx, cz)))
            # walls sampled every 4 m: long ones can cross the track between corners
            P = np.array(pts + pts[:1])
            seg = np.diff(P, axis=0)
            nseg = np.maximum(1, (np.hypot(seg[:, 0], seg[:, 1]) / 4).astype(int))
            Q = np.concatenate([P[i] + seg[i] * (np.arange(m) / m)[:, None] for i, m in enumerate(nseg)])
            dmin = float(np.sqrt(((Q[:, None, :] - track[None, :, :]) ** 2).sum(2).min()))
            is_tall = h >= skyline_min
            if dmin < CLEAR or (dmin > 125 and not is_tall):
                continue
            if any(math.dist((cx, cz), c) < r for c, r in skip_r):
                continue
            if any(cx > b[0] - 3 and cx < b[1] + 3 and cz > b[2] - 3 and cz < b[3] + 3 for b in lm_box):
                continue
            fp = simplify([(r1(x), r1(z)) for x, z in pts], 0.6)
            if len(fp) < 4:
                continue
            b = {'way_id': float(e['id']) + 0.01 * k, 'footprint': [list(p) for p in fp], 'center': [r1(cx), r1(cz)],
                 'area': r1(area), 'height': r1(h),
                 'archStyle': 'modern_glass_tower' if h >= 58 else ('commercial_midrise' if h >= 24 else 'urban_block'),
                 'isHeroSkyscraper': h >= 150, 'signAccent': pal[int(e['id']) % len(pal)], 'facingYaw': 0.0}
            (tall if dmin > 125 else cands).append((dmin, b))
    cands.sort(key=lambda q: q[0])
    tall.sort(key=lambda q: -q[1]['height'])
    buildings = [b for _, b in cands[:city.get('max_buildings', 2000)]] + [b for _, b in tall[:160]]

    # ---- obstacles
    names = [(leg_rng[i], leg) for i, leg in enumerate(city['legs'])]

    def leg_at(s):
        return next((l for (a, b), l in names if a <= s < b), city['legs'][-1])

    pop = ob.Populator(rt, rng, pal, city['id'], avoid, city.get('carriage'),
                       tuple(city.get('arch_text', ('NEON', 'NeonArch_CrestEN'))))
    end = length - 95  # clear run-in to the finale
    # one layout per leg; legs too short for a block join their neighbour
    marks = [70.0]
    for (a, _), _ in names[1:]:
        if a - marks[-1] >= 115 and end - a >= 115:
            marks.append(a)
    marks.append(end)
    for a, b in zip(marks, marks[1:]):
        leg = leg_at((a + b) / 2)
        # skip the climb itself: rows only once the deck is level
        mixes = leg.get('mix') or (ob.DECK_MIX if leg.get('height', 0) > 0.3 else ob.STREET_MIX)
        label = leg['name'].upper()
        pop.layout(a, b, mixes, lambda s, label=label: label, (a / length), (b / length))
    ob.polish(pop, 70.0, end)
    wall_fix.separate(buildings)
    # cars that dash across start 9 m from the centre line, and a swinging
    # weight hangs from a gantry 10 m high: neither may cut through a wall,
    # and crates need open sky to fall from
    corners = np.array([p for b in buildings for p in b['footprint']] or [[1e6, 1e6]], float)
    cloud = edge_cloud([f for l in lms for _, f in lm_faces[l['id']]])

    def near(s, reach):
        """Landmark points within [reach] of the cross-section at s: ahead, to the right, above the road."""
        p, h = rt.at(s)
        d = cloud - np.array(p)
        fwd = d[:, 0] * h[0] + d[:, 2] * h[1]
        d = d[np.abs(fwd) < reach]
        return d[:, 0] * h[0] + d[:, 2] * h[1], -d[:, 0] * h[1] + d[:, 2] * h[0], d[:, 1]

    def allow(kind, s):
        if kind not in ('cross', 'swing', 'drop'):
            return True
        fwd, side, up = near(s, 2.2)
        side = np.abs(side)
        if kind == 'drop':
            return not ((side < 5.4) & (up > 2.5) & (up < 14)).any()
        if kind == 'swing':
            return not ((np.abs(fwd) < 1.2) & (side < 7.6) & (up > 0.4) & (up < 10.6)).any()
        if ((side > 6.4) & (side < 11.5) & (up > 0.15) & (up < 2.4)).any():
            return False
        return all(np.hypot(corners[:, 0] - q[0], corners[:, 1] - q[2]).min() > 5.5
                   for q in (rt.place(s, -10.5, 0), rt.place(s, 10.5, 0)))

    ob.animate(pop, 95.0, end, allow)
    out = pop.out

    # street lamps (every 27 m, see lib/game/street_lamps.dart) stay out of
    # halls and landmark walls
    def hall(s):
        _, side, up = near(s, 1.7)
        return ((np.abs(side) < 2.5) & (up > 5) & (up < 18)).any() and all(
            ((side * q > 4) & (side * q < 12) & (up > 2.5) & (up < 12)).any() for q in (-1, 1))

    def lamp_ok(s):
        _, side, up = near(s, 0.8)
        side = np.abs(side)
        if ((side > 5) & (side < 8.4) & (up > 0.8) & (up < 7.4)).any():
            return False
        return not all(hall(s + q) for q in (-8, -4, 0, 4, 8))

    no_lamps = [float(s) for s in np.arange(16, length - 12, 27) if not lamp_ok(s)]
    out['sparks'] += [[r2(length - 88 + i * 3.2), 0.0, 0.95] for i in range(20)]
    if sum(len(out[k]) for k in ('streetBarriers', 'lowBars', 'slidePortals', 'movers')) < length / 26:
        warns.append('low obstacle density')
    for k, sk in (('pinGates', 's'), ('boostRings', 's'), ('streetBarriers', 's'), ('slidePortals', 's'),
                  ('lowBars', 's'), ('movers', 's'), ('platforms', 's0'), ('grindRails', 'startS'), ('wallRuns', 'startS'),
                  ('wallToRailTransfers', 'launchS')):
        out[k].sort(key=lambda e: e[sk])
        for i, e in enumerate(out[k]):
            if 'index' in e:
                e['index'] = float(i)

    # ---- street props (transplanted from the Shibuya templates)
    base = json.load(open(os.path.join(ROOT, 'tools', 'shinjuku_extension', 'base_level.json')))
    old = bl.Route(base['route']['waypoints'])
    P0 = base['route']['streetProps']
    props = {k: [] for k in P0}
    cnt = {}

    def prop(kind, t, s, **over):
        o = bl.transplant(t, old, rt, t['s'], s)
        if any(a <= s <= b for a, b in avoid) or any(
                m['kind'] in ('cross', 'swing') and abs(m['s'] - s) < 5 for m in out['movers']):
            return
        cnt[kind] = cnt.get(kind, 0) + 1
        o['id'] = f'{city["id"]}_{kind}_{cnt[kind]}'
        o.update(over)
        props[kind].append(o)

    pick = lambda k, side: [e for e in P0[k] if e['side'] * side > 0][2]
    s = 24.0
    while s < length - 60:
        if rt.at(s)[0][1] < 0.05:
            prop('streetLamps', pick('streetLamps', -1), s)
            prop('streetLamps', pick('streetLamps', 1), s + 13)
            if theme.get('ped_rails', True):
                prop('pedestrianRails', pick('pedestrianRails', 1 if int(s) % 2 else -1), s + 6)
        s += 28
    # signal arms and road signs hang ~6 m over the lanes: find a spot without a
    # carriage roof (jumping runner), gate, ring, rail or other sign
    overhead = []

    def hang_spot(s):
        def free(q):
            return (all(not e['s0'] - 9 < q < e['s1'] + 6 for e in out['platforms']) and
                    all(not e['startS'] - 6 < q < e['endS'] + 6 for e in out['grindRails'] + out['wallRuns']) and
                    all(abs(e['s'] - q) > 5 for k in ('pinGates', 'boostRings', 'slidePortals', 'movers') for e in out[k]) and
                    all(abs(o - q) > 18 for o in overhead) and not any(a <= q <= b for a, b in avoid))
        s = next((q for d in range(0, 80, 2) for q in (s + d, s - d) if 5 < q < length - 40 and free(q)), s)
        overhead.append(s)
        return s

    gt = [e for e in P0['trafficGantries'] if e['id'] == 'gantry_4'][0]
    rs = [e for e in P0['roadSigns'] if e['id'] == 'road_sign_4'][0]
    segs = []
    for (a, b), leg in names:
        nm = leg['name']
        segs.append({'id': f'seg_{len(segs)}', 'sStart': r2(a), 'sEnd': r2(b), 'ja': leg.get('local', nm), 'en': nm,
                     'shortEn': nm.upper(), 'shield': leg.get('shield'), 'wayId': 0.0,
                     'isRail': leg.get('mode') == 'rail'})
        if rt.at(a + 30)[0][1] < 0.05 and b - a > 120:
            prop('trafficGantries', gt, hang_spot(a + 45), plaqueJa='', plaqueEn=nm.upper(), label=nm,
                 routeShield=leg.get('shield'), segmentId=segs[-1]['id'])
    for q in city.get('road_signs', []):
        sg = q['s'] if 's' in q else rt.project(*proj.ll(*q['at']), 0, length)
        sg = hang_spot(sg)
        if rt.at(sg)[0][1] < 0.05:
            prop('roadSigns', rs, sg, mainJa='', mainEn=q['title'], subDirections=q.get('sub', []),
                 routeShield=q.get('shield'), segmentId='seg_0')
    # neon blades and billboards on facades that face the track
    walls = []
    for b in buildings:
        fp = b['footprint'] + [b['footprint'][0]]
        for (x0, z0), (x1, z1) in zip(fp, fp[1:]):
            L = math.hypot(x1 - x0, z1 - z0)
            if L >= 5:
                walls.append(((x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / L, (z1 - z0) / L, L, b['height']))
    W = np.array([[w[0], w[1]] for w in walls]) if walls else np.zeros((0, 2))
    used, nb = [], 0
    wide = [e for e in P0['wallBillboards'] if e['nodeName'] == 'NeonBillboardWide'][0]
    tallb = [e for e in P0['wallBillboards'] if e['nodeName'] == 'NeonBillboardTall'][0]
    texts = city['signs']
    s = 14.0
    k = 0
    while s < length - 20:
        p, h = rt.at(s)
        side = 1 if k % 2 else -1
        k += 1
        n0 = (-(-h[1]) * side, -h[0] * side)  # from the wall towards the track
        best = None
        for i in np.where((np.abs(W - np.array([p[0], p[2]])) < 32).all(1))[0] if len(W) else []:
            mx, mz, ux, uz, L, bh = walls[i]
            lat = (mx - p[0]) * -h[1] + (mz - p[2]) * h[0]
            al = (mx - p[0]) * h[0] + (mz - p[2]) * h[1]
            if abs(al) > 9 or not 8.5 < lat * side < 30 or bh < p[1] + 7:
                continue
            nx, nz = uz, -ux
            if nx * n0[0] + nz * n0[1] < 0:
                nx, nz = -nx, -nz
            if nx * n0[0] + nz * n0[1] < 0.75:
                continue
            if best is None or lat * side < best[0]:
                best = (lat * side, mx, mz, nx, nz, bh)
        s += theme.get('sign_spacing', 11.0)
        if not best or any(math.hypot(best[1] - u[0], best[2] - u[1]) < 10 for u in used):
            continue
        _, mx, mz, nx, nz, bh = best
        used.append((mx, mz))
        nb += 1
        y = r2(min(max(bh - 4.5, p[1] + 6.5), p[1] + 15.0, bh - 3.4))
        c = {'text': texts[nb % len(texts)], 'accent': pal[nb % len(pal)],
             'wallNormal': [round(nx, 3), 0.0, round(nz, 3)], 'wallContactDist': 0.0,
             'yaw': round(math.atan2(nx, nz), 3), 's': r2(s), 'routeS': r2(s), 'hostType': 'osm', 'hostId': None,
             'hostHeight': bh, 'wallPoint': [r2(mx), y, r2(mz)], 'pos': [r2(mx + nx * .77), y, r2(mz + nz * .77)]}
        if nb % 4 == 0 and bh > p[1] + 14:
            o = copy.deepcopy(tallb if nb % 8 == 0 else wide)
            o.update(c, id=f'{city["id"]}_billboard_{nb}', width=4.0 if nb % 8 == 0 else 9.0,
                     height=9.0 if nb % 8 == 0 else 4.2)
            props['wallBillboards'].append(o)
        else:
            o = copy.deepcopy(P0['bladeSigns'][4])
            o.update(c, id=f'{city["id"]}_blade_{nb}', height=min(6.4, max(4.2, bh - 3)))
            props['bladeSigns'].append(o)

    # ---- streets, rails, parks, water, bounds
    xs, zs = [w['x'] for w in wps], [w['z'] for w in wps]
    M = 420.0
    bnd = (min(xs) - M, max(xs) + M, min(zs) - M, max(zs) + M)
    ways, over = [], {k: [] for k in ('expressway', 'arterial', 'secondary', 'local', 'pedestrian')}
    rails = {'yamanote': [], 'metro': [], 'tram': []}
    cls = {'motorway': 'expressway', 'trunk': 'expressway', 'primary': 'arterial', 'secondary': 'secondary',
           'tertiary': 'local', 'unclassified': 'local', 'residential': 'local', 'pedestrian': 'pedestrian',
           'living_street': 'pedestrian'}
    width = {'motorway': 15, 'trunk': 15, 'primary': 13.5, 'secondary': 11, 'tertiary': 9}
    stations, parks = [], []
    wet = geo.water(osm, proj, rings_of, bnd)
    water, water_far = geo.tiles(wet), geo.beyond(wet, bnd)
    for e in osm:
        t = e.get('tags', {})
        if e['type'] == 'node':
            if t.get('railway') == 'station':
                stations.append((t.get('name:en') or t.get('name') or '', proj.g(e)))
            continue
        if t.get('leisure') in ('park', 'garden') or t.get('landuse') in ('forest', 'grass') or t.get('natural') == 'wood':
            for ring in rings_of(e):
                pts = clip_rect([proj.g(p) for p in ring], *bnd)
                if len(pts) > 2 and abs(area2(pts)) / 2 > 1500:
                    parks.append({'name': t.get('name:en') or t.get('name') or 'park',
                                  'points': [[r1(x), r1(z)] for x, z in simplify(pts, 1.5)]})
            continue
        if e['type'] != 'way':
            continue
        hw, rw = t.get('highway'), t.get('railway')
        if hw not in cls and rw not in ('rail', 'subway', 'light_rail', 'tram'):
            continue
        g = [proj.g(p) for p in e['geometry']]
        g = [p for p in g if bnd[0] <= p[0] <= bnd[1] and bnd[2] <= p[1] <= bnd[3]]
        if len(g) < 2:
            continue
        g = [[r1(x), r1(z)] for x, z in simplify(g, 0.8)]
        if hw in cls:
            over[cls[hw]].append(g)
            if hw not in ('pedestrian', 'living_street') and np.sqrt(((np.array(g)[:, None, :] - track[None, ::2, :]) ** 2).sum(2).min()) < 120:
                ways.append({'way_id': float(e['id']), 'name': t.get('name') or '', 'highway': hw,
                             'width': float(width.get(hw, 6.5)), 'points': g,
                             'lanes': 2 if hw in width else 1, 'radiatesFromScramble': False})
        elif t.get('tunnel') != 'yes' or rw == 'subway':
            rails[{'rail': 'yamanote', 'light_rail': 'yamanote', 'subway': 'metro', 'tram': 'tram'}[rw]].append(g)
    wb = {'minX': r1(bnd[0]), 'maxX': r1(bnd[1]), 'minZ': r1(bnd[2]), 'maxZ': r1(bnd[3])}

    # ---- labels
    labels = []
    def lab(kind, name, x, z, color, pr, short=None):
        labels.append({'id': f'{kind}_{len(labels)}', 'label': name, 'shortLabel': (short or name).upper(),
                       'kind': kind, 'x': r1(x), 'z': r1(z), 'angleRad': 0.0, 'shield': None, 'wayId': 0.0,
                       'color': color, 'priority': float(pr)})
    for l in lms:
        if l.get('label', True):
            lab('landmark', l['name'], l['pos'][0], l['pos'][2], pal[0], 1)
    for g in segs:
        p = rt.at((g['sStart'] + g['sEnd']) / 2)[0]
        lab('street', g['en'], p[0], p[2], '#8AB4F8', 3)
    done = set()
    for nme, (x, z) in stations:
        if nme and nme not in done and ((track - (x, z)) ** 2).sum(1).min() < 67600:
            done.add(nme)
            lab('station', nme, x, z, '#E2E8F0', 4)

    # ---- keep trees off landmarks and out of the line of sight to them
    # capsules [x0, z0, x1, z1, r]
    tree_clear = [[*map(r1, proj.ll(*c)), *map(r1, proj.ll(*c)), float(r)] for c, r in city.get('tree_clear', [])]
    for l in lms:
        v = np.array([q for _, f in lm_faces[l['id']] for q in f])
        lo, hi = v[:, [0, 2]].min(0), v[:, [0, 2]].max(0)
        c, rad = (lo + hi) / 2, float((hi - lo).max() / 2)
        if rad > 140 or l.get('label') is False or 's' in l:
            continue
        tree_clear.append([r1(c[0]), r1(c[1]), r1(c[0]), r1(c[1]), r1(rad + 6)])
        d, i = nearest_sample(c[None, :])
        if d[0] < 320:  # view from ~100 m before the closest approach
            w = SP[max(0, int(i[0]) - 50)]
            tree_clear.append([r1(c[0]), r1(c[1]), r1(w[0]), r1(w[2]), r1(min(rad, 40) + 12)])

    # the made-up towers on the horizon keep off landmarks
    far_clear = [[*map(r1, proj.ll(*c)), float(r)] for c, r in city.get('far_clear', [])]
    for l in lms:
        v = np.array([q for _, f in lm_faces[l['id']] for q in f])
        lo, hi = v[:, [0, 2]].min(0), v[:, [0, 2]].max(0)
        far_clear.append([r1((lo[0] + hi[0]) / 2), r1((lo[1] + hi[1]) / 2), r1(np.hypot(*(hi - lo)) / 2 + 25)])

    # ---- finale
    fin = city['finale']
    pe, he = rt.at(length)
    face = math.atan2(-he[0], -he[1])
    lights = fin.get('colors', (pal * 6)[:6])
    finale = {'name': fin['name'], 'short': fin.get('short', fin['name']).upper(),
              'callout': fin.get('callout', f'{fin["name"].upper()} IGNITED!'),
              'hudTitle': fin.get('hud_title', f'{city["name"].upper()} IGNITED'),
              'pos': [r2(pe[0]), r2(pe[1]), r2(pe[2])], 'facingYaw': round(face, 4),
              'lightPos': [r2(pe[0] + he[0] * 14), r2(pe[1] + 9), r2(pe[2] + he[1] * 14)], 'colors': lights}
    if pe[1] < 3:
        warns.append('finale is at street level; an elevated finish (6-22 m) reads better')

    # ---- checkpoints
    cps = [{'name': g['en'], 's': r2(g['sStart'] + (40 if g['sStart'] < 1 else 6)), 'way_id': 0.0,
            'pos': rt.place(g['sStart'] + 6, 0, 0)} for g in segs]
    cps.append({'name': fin['name'], 's': r2(length), 'way_id': 0.0, 'pos': rt.place(length, 0, 0)})

    lvl = {
        'route': {
            'noLamps': no_lamps,
            'id': city['id'], 'name': f'NEON SCRAMBLE · {city["name"]}', 'subtitle': city['subtitle'],
            'accent': city['accent'], 'length': length, 'targetSpeedMps': 32.0, 'maxSpeedMps': 44.0,
            'estimatedSec': round(length / 31), 'laneOffsets': [-3.6, 0.0, 3.6], 'laneWidth': 3.6,
            'clearRoadWidthMin': 11.4, 'way_ids': [], 'waypoints': wps, 'checkpoints': cps,
            'streetSegments': segs, **out, 'taxiLanes': [],
            'hazards': sorted(out['streetBarriers'] + out['slidePortals'], key=lambda e: e['s']),
            'streetProps': props,
            'heroGoogleLaunch': {'triggerS': r2(length - 90), 'igniteStartS': r2(length - 80),
                                 'igniteEndS': r2(length - 12), 'signCenter': finale['lightPos']},
            'finalBeacon': {'name': fin['name'], 's': length, 'pos': finale['pos'], 'yaw': finale['facingYaw'],
                            'radius': 5.5},
        },
        'buildings': buildings,
        'overview': {'bounds': wb, 'stats': {}, 'roads': over, 'crosswalks': [], 'rails': rails, 'parks': parks,
                     'stations': [], 'river': None, 'buildings': [], 'labels': labels},
        'minimap': {'bounds': wb, 'landmarks': labels},
        'streets': {'ways': ways, 'scramblePolygon': [], 'crosswalks': city.get('crosswalks', [])},
        'meta': {
            'version': 1, 'city': city['id'], 'title': f'Neon Scramble: {city["name"]}',
            'card': {'id': city['id'], 'name': city['name'], 'country': city['country'], 'subtitle': city['subtitle'],
                     'blurb': city.get('blurb', ''), 'accent': city['accent'], 'palette': pal,
                     'lengthM': round(length), 'landmarks': [l['name'] for l in lms if l.get('label', True)][:5]},
            'origin': {'lat': proj.lat, 'lon': proj.lon, 'label': city['subtitle']},
            'source': 'OpenStreetMap via Overpass API (ODbL)', 'worldBounds': wb, 'mapLabels': labels,
            'finale': finale, 'theme': theme, 'landmarks': lms, 'water': water, 'waterFar': water_far, 'farClear': far_clear, 'treeClear': tree_clear,
            'vehicles': city.get('vehicles', []), 'carriage': city.get('carriage'),
            'roller': city.get('roller'), 'swinger': city.get('swinger'), 'hurdle': city.get('hurdle'),
        },
        'attribution': 'Map data © OpenStreetMap contributors, ODbL',
    }

    # ---- validation
    k = np.abs(heading_changes(np.array(poly))) / 8.0
    if k.max() > 1 / 18:
        i = int(k.argmax())
        errors.append(f'turn radius {1 / k.max():.0f} m at s={wps[i]["s"]:.0f} (need >= 18 m)')
    slope = max(abs(b['y'] - a['y']) / 8 for a, b in zip(wps, wps[1:]))
    if slope > 0.17:
        errors.append(f'slope {slope:.0%} (max 17%); lengthen leg["ramp"]')
    for i in range(0, len(wps), 1):
        for j in range(i + 12, len(wps), 1):
            if abs(poly[i][0] - poly[j][0]) < 13 and math.dist(poly[i], poly[j]) < 13 and \
                    abs(wps[i]['y'] - wps[j]['y']) < 6.5:
                errors.append(f'route overlaps itself at s={wps[i]["s"]:.0f} and s={wps[j]["s"]:.0f}')
                break
        else:
            continue
        break
    if not 2200 <= length <= 4200:
        errors.append(f'route length {length:.0f} m (want 2200-4200)')
    if leg_rng[0][1] < 90 or wps[0]['y'] > 0.05:
        errors.append('the first leg must be at street level and >= 90 m (the sky drop lands there)')
    if len(buildings) < 250:
        warns.append(f'only {len(buildings)} buildings near the route')
    if len(lms) < 4:
        warns.append('fewer than 4 landmarks')
    nf = sum(len(f) for f in lm_faces.values())
    if nf > 60000:
        errors.append(f'landmarks use {nf} faces (max 60000)')
    need = {'legs', 'signs', 'finale', 'theme', 'palette', 'vehicles', 'carriage'}
    if need - set(city):
        errors.append(f'missing keys {sorted(need - set(city))}')

    check_look(theme.get('look', {}), errors)
    for key, lo, hi in (('roller', 1.0, 1.3), ('swinger', 1.0, 1.6)):
        if city.get(key):
            check_ball(key, city[key], lo, hi, errors)
    if city.get('hurdle'):
        check_hurdle(city['hurdle'], errors)

    dst = os.path.join(ROOT, 'assets', 'data', 'levels', city['id'] + '.json')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    json.dump(lvl, open(dst, 'w'), ensure_ascii=False, separators=(',', ':'))
    draw_map(lvl, os.path.join(prev, 'map.png'))
    for l in lms:
        draw_faces(expand(l['parts']), os.path.join(prev, f'landmark_{l["id"]}.png'), label=l['name'])
    for v in city.get('vehicles', []) + ([city['carriage']] if city.get('carriage') else []):
        draw_faces(expand(v['parts']), os.path.join(prev, f'vehicle_{v["type"]}.png'), (600, 420), 40, 22, v['type'])
    for key in ('roller', 'swinger', 'hurdle'):
        if city.get(key):
            draw_faces(expand(city[key]['parts']), os.path.join(prev, f'{key}.png'), (420, 420), 40, 22, city[key]['name'])
    print(f'{city["name"]}: {length:.0f} m, {len(buildings)} buildings, {len(water)} water, {len(parks)} parks, '
          f'{len(lms)} landmarks ({nf} faces), {nb} signs, {os.path.getsize(dst) / 1e6:.2f} MB')
    print('  legs: ' + '; '.join(f'{l["name"]} {a:.0f}-{b:.0f}' for (a, b), l in names))
    print('  obstacles: ' + pop.report())
    for w in warns:
        print('  WARN  ' + w)
    for e in errors:
        print('  ERROR ' + e)
    print('  OK' if not errors else f'  {len(errors)} error(s)')
    return not errors


LOOK_KEYS = {
    'zenith': str, 'middle': str, 'horizon': str, 'glow': str, 'orb': str, 'cloud_lit': str, 'cloud_dark': str,
    'key': str, 'lamp': str, 'glow_power': (0, 1.5), 'orb_size': (0.01, 0.1), 'orb_height': (0.08, 0.9),
    'stars': (0, 1), 'clouds': (0, 1), 'key_power': (0.4, 2), 'wetness': (0, 1), 'haze': (0, 2),
    'saturation': (0.8, 1.2), 'trim': (0, 1), 'media': (0, 1), 'ambient': list, 'neon': list,
    'weather': ('rain', 'clear', 'dust', 'snow', 'confetti', 'petals', 'embers'),
    'fall_color': str, 'water': str, 'aurora': (0, 1.5), 'aurora_low': str, 'aurora_high': str, 'ground': str, 'street': str, 'pavement': str, 'roof': str,
}


def check_look(look, errors):
    hexa = lambda v: isinstance(v, str) and len(v) == 7 and v[0] == '#'
    for k, v in look.items():
        rule = LOOK_KEYS.get(k)
        if rule is None:
            errors.append(f'theme.look: unknown key {k!r}')
        elif rule is str and not hexa(v):
            errors.append(f'theme.look.{k}: want #RRGGBB, got {v!r}')
        elif rule is list and (len(v) != 3 or (k == 'neon' and not all(map(hexa, v)))):
            errors.append(f'theme.look.{k}: want three values')
        elif k == 'weather' and v not in rule:
            errors.append(f'theme.look.weather: one of {rule}')
        elif isinstance(rule, tuple) and k != 'weather' and not rule[0] <= v <= rule[1]:
            errors.append(f'theme.look.{k}: {v} is outside {rule}')


def check_ball(key, d, lo, hi, errors):
    if not {'name', 'radius', 'parts'} <= set(d):
        return errors.append(f'{key}: needs name, radius and parts')
    if not lo <= d['radius'] <= hi:
        errors.append(f'{key}.radius {d["radius"]} is outside {lo}-{hi}')
    pts = np.array([p for f in expand(d['parts']) for p in f[1]], float)
    far = np.abs(pts).max(axis=0)
    if max(far[1], far[2]) > d['radius'] * 1.25 or far[0] > 1.6:
        errors.append(f'{key}: parts reach {far.round(2).tolist()}; keep them round the origin, inside the radius')


def check_hurdle(d, errors):
    if not {'name', 'parts'} <= set(d):
        return errors.append('hurdle: needs name and parts')
    pts = np.array([p for f in expand(d['parts']) for p in f[1]], float)
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    if lo[0] < -1.5 or hi[0] > 1.5 or hi[0] - lo[0] < 2.4:
        errors.append(f'hurdle: {lo[0]:.2f}..{hi[0]:.2f} m wide; fill the lane, 2.4-3.0 m centred on x = 0')
    if not 0.85 <= hi[1] <= 1.2 or lo[1] < -0.05:
        errors.append(f'hurdle: {hi[1]:.2f} m high; the hero jumps 0.85-1.2 m')
    if lo[2] < -0.65 or hi[2] > 0.65:
        errors.append(f'hurdle: {hi[2] - lo[2]:.2f} m deep; keep within +-0.65 m')
    if not any(p.get('emissive') and p.get('glow', 1) >= 0.8 for p in d['parts']):
        errors.append('hurdle: give it a bright emissive part (glow >= 0.8) so it is seen at night')


def run(city, file):
    ok = build(city, os.path.dirname(os.path.abspath(file)))
    sys.exit(0 if ok else 1)

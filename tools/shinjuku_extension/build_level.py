#!/usr/bin/env python3
"""Extends the Shibuya level north to Shinjuku using OpenStreetMap data.

New section (spliced into the original route between the Miyashita ramp and
the Yamanote viaduct):

  Meiji-dori north from Miyashita Park through Harajuku/Jingumae, Kitasando
  and Shinjuku 3-chome -> west along Yasukuni-dori past Kabukicho -> a
  curving sky ramp up onto the Yamanote Line at Shinjuku -> the Yamanote
  viaduct south through Yoyogi and Harajuku back into Shibuya, where it joins
  the original viaduct and the rest of the run (Google Stream finale).

Inputs (in this folder):
  base_level.json          the original level (route, props, buildings ...)
  osm_corridor.json.gz     Overpass extract: buildings/roads/rails/parks
  osm_tall.json.gz         Overpass extract: tall buildings (skyline)

Output: assets/data/shibuya_level.json

Run:  python3 -I tools/shinjuku_extension/build_level.py
Map data (c) OpenStreetMap contributors, ODbL.
"""
import copy
import gzip
import heapq
import json
import math
import os
import sys
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'assets', 'data', 'shibuya_level.json')

LAT0, LON0 = 35.6595, 139.7004
MLAT, MLON = 111320.0, 90447.03

# Original route splice: keep waypoints with s <= CUT_A (Meiji-dori, heading
# north), drop the Miyashita U-turn ramp, rejoin the original viaduct at
# s = JOIN_OLD (heading south on the Yamanote).
CUT_A = 271.8
KEEP_ELEMS_UNTIL = 279.8
JOIN_OLD = 391.7
DECK_Y = 7.5


def xz(g):
    return ((g['lon'] - LON0) * MLON, -(g['lat'] - LAT0) * MLAT)


def r1(v):
    return round(float(v), 2)


def load():
    base = json.load(open(os.path.join(HERE, 'base_level.json')))
    osm = json.load(gzip.open(os.path.join(HERE, 'osm_corridor.json.gz')))['elements']
    tall = json.load(gzip.open(os.path.join(HERE, 'osm_tall.json.gz')))['elements']
    return base, osm, tall


# --------------------------------------------------------------- geometry
def resample(pts, step):
    """Polyline (N x k, k>=2, first two are x,z) resampled every `step` m in xz."""
    pts = np.asarray(pts, float)
    d = np.sqrt(((pts[1:, :2] - pts[:-1, :2]) ** 2).sum(1))
    s = np.concatenate([[0], np.cumsum(d)])
    n = max(2, int(s[-1] // step) + 1)
    t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, pts[:, k]) for k in range(pts.shape[1])], 1)


def smooth(pts, sigma_pts, keep_ends=4):
    pts = np.asarray(pts, float)
    out = pts.copy()
    r = int(sigma_pts * 3)
    w = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma_pts) ** 2)
    n = len(pts)
    for i in range(n):
        a, b = max(0, i - r), min(n, i + r + 1)
        ww = w[a - i + r:b - i + r]
        out[i] = (pts[a:b] * ww[:, None]).sum(0) / ww.sum()
    # pin the ends (blend back over keep_ends samples)
    for i in range(min(keep_ends, n)):
        t = i / keep_ends
        out[i] = pts[i] * (1 - t) + out[i] * t
        out[n - 1 - i] = pts[n - 1 - i] * (1 - t) + out[n - 1 - i] * t
    return out


def seg_dist(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    l = dx * dx + dz * dz
    u = 0.0 if l < 1e-9 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l))
    ex, ez = px - (ax + u * dx), pz - (az + u * dz)
    return math.sqrt(ex * ex + ez * ez)


class Grid:
    """Spatial hash of polyline segments for fast distance queries."""

    def __init__(self, polys, cell=40.0):
        self.cell = cell
        self.g = defaultdict(list)
        for poly in polys:
            for i in range(len(poly) - 1):
                a, b = poly[i], poly[i + 1]
                x0, x1 = sorted([a[0], b[0]])
                z0, z1 = sorted([a[1], b[1]])
                for cx in range(int(math.floor(x0 / cell)), int(math.floor(x1 / cell)) + 1):
                    for cz in range(int(math.floor(z0 / cell)), int(math.floor(z1 / cell)) + 1):
                        self.g[(cx, cz)].append((a[0], a[1], b[0], b[1]))

    def dist(self, x, z, maxd=200.0):
        best = maxd
        c = self.cell
        r = int(math.ceil(maxd / c))
        cx, cz = int(math.floor(x / c)), int(math.floor(z / c))
        for i in range(cx - r, cx + r + 1):
            for j in range(cz - r, cz + r + 1):
                for s in self.g.get((i, j), ()):
                    d = seg_dist(x, z, *s)
                    if d < best:
                        best = d
        return best


# ------------------------------------------------------------ OSM graphs
def graph(osm, pred, cost):
    """Node graph keyed by rounded lat/lon from ways matching pred(tags)."""
    nodes, adj = {}, defaultdict(list)
    for e in osm:
        if e['type'] != 'way':
            continue
        t = e.get('tags', {})
        if not pred(t):
            continue
        g = e['geometry']
        k = cost(t)
        for a, b in zip(g, g[1:]):
            ka = (round(a['lat'], 7), round(a['lon'], 7))
            kb = (round(b['lat'], 7), round(b['lon'], 7))
            nodes[ka], nodes[kb] = xz(a), xz(b)
            d = math.dist(nodes[ka], nodes[kb]) * k
            adj[ka].append((kb, d))
            adj[kb].append((ka, d))
    return nodes, adj


def nearest(nodes, p):
    return min(nodes, key=lambda k: (nodes[k][0] - p[0]) ** 2 + (nodes[k][1] - p[1]) ** 2)


def dijkstra(nodes, adj, a, b):
    src, dst = nearest(nodes, a), nearest(nodes, b)
    dist, prev = {src: 0.0}, {}
    q = [(0.0, src)]
    while q:
        d, u = heapq.heappop(q)
        if u == dst:
            break
        if d > dist.get(u, 1e18):
            continue
        for v, w in adj[u]:
            nd = d + w
            if nd < dist.get(v, 1e18):
                dist[v] = nd
                prev[v] = u
                heapq.heappush(q, (nd, v))
    path = [dst]
    while path[-1] != src:
        path.append(prev[path[-1]])
    return [nodes[k] for k in reversed(path)]


def segments_named(osm, pred):
    segs = []
    for e in osm:
        if e['type'] == 'way' and pred(e.get('tags', {})):
            g = [xz(p) for p in e['geometry']]
            segs += list(zip(g, g[1:]))
    return segs


def centerline(path, segs, half, step=6.0):
    """Moves each sample to the middle of all same-road carriageways crossing
    its normal within +-half metres (dual carriageways / paired tracks)."""
    pts = resample(path, step)
    out = []
    n = len(pts)
    for i in range(n):
        p = pts[i]
        q = pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]
        q = q / (np.linalg.norm(q) + 1e-9)
        nx, nz = -q[1], q[0]
        offs = []
        for (a, b) in segs:
            # intersect the normal line p + t*n with segment a-b
            ax, az = a[0] - p[0], a[1] - p[1]
            bx, bz = b[0] - p[0], b[1] - p[1]
            da = ax * q[0] + az * q[1]
            db = bx * q[0] + bz * q[1]
            if da * db > 0 or da == db:
                continue
            u = da / (da - db)
            ix, iz = ax + (bx - ax) * u, az + (bz - az) * u
            t = ix * nx + iz * nz
            if abs(t) <= half:
                offs.append(t)
        if offs:
            c = (min(offs) + max(offs)) * 0.5
            out.append([p[0] + nx * c, p[1] + nz * c])
        else:
            out.append([p[0], p[1]])
    return np.array(out)


def hermite(p0, t0, p1, t1, n):
    p0, t0, p1, t1 = map(np.asarray, (p0, t0, p1, t1))
    out = []
    for i in range(n + 1):
        s = i / n
        h00 = 2 * s ** 3 - 3 * s ** 2 + 1
        h10 = s ** 3 - 2 * s ** 2 + s
        h01 = -2 * s ** 3 + 3 * s ** 2
        h11 = s ** 3 - s ** 2
        out.append(h00 * p0 + h10 * t0 + h01 * p1 + h11 * t1)
    return np.array(out)


# --------------------------------------------------------- route frames
class Route:
    def __init__(self, wps):
        self.w = wps
        self.s = np.array([w['s'] for w in wps])
        self.p = np.array([[w['x'], w['y'], w['z']] for w in wps])

    def at(self, s):
        s = min(max(s, self.s[0]), self.s[-1])
        i = int(np.searchsorted(self.s, s, side='right') - 1)
        i = min(max(i, 0), len(self.s) - 2)
        t = (s - self.s[i]) / max(1e-9, self.s[i + 1] - self.s[i])
        p = self.p[i] * (1 - t) + self.p[i + 1] * t
        d = self.p[i + 1] - self.p[i]
        h = np.array([d[0], d[2]])
        h /= np.linalg.norm(h) + 1e-9
        return p, h  # position, unit heading (x, z)

    def yaw(self, s):
        _, h = self.at(s)
        return math.atan2(h[0], h[1])

    def project(self, x, z, s0, s1):
        best, bs = 1e18, s0
        for s in np.arange(s0, s1 + 0.01, 0.5):
            p, _ = self.at(s)
            d = (p[0] - x) ** 2 + (p[2] - z) ** 2
            if d < best:
                best, bs = d, s
        return bs

    def frame(self, x, y, z, s_hint, win=40.0):
        s = self.project(x, z, s_hint - win, s_hint + win)
        p, h = self.at(s)
        right = np.array([-h[1], h[0]])  # +lateral side
        lat = (x - p[0]) * right[0] + (z - p[2]) * right[1]
        return s, lat, y - p[1]

    def place(self, s, lat, dy):
        p, h = self.at(s)
        right = np.array([-h[1], h[0]])
        return [r1(p[0] + right[0] * lat), r1(p[1] + dy), r1(p[2] + right[1] * lat)]


def rot_vec(v, dyaw):
    a = math.atan2(v[0], v[2]) + dyaw
    m = math.hypot(v[0], v[2])
    return [round(math.sin(a) * m, 3), v[1], round(math.cos(a) * m, 3)]


ABS_Y_KEYS = ('groundY', 'bottomY', 'ringCenterY')
S_KEYS = ('s', 'endS', 'startS', 'launchS', 'landS', 'routeS', 'sStart', 'sEnd', 'triggerS',
          'igniteStartS', 'igniteEndS')


def transplant(obj, old, new, s_old, s_new, dlat=0.0):
    """Re-places a template element authored at s_old on the original route at
    s_new on the extended route, keeping every point's route-local frame
    (along / lateral / height above the deck)."""
    ds = s_new - s_old
    o = copy.deepcopy(obj)
    dyaw = new.yaw(s_new) - old.yaw(s_old)
    y_old = old.at(s_old)[0][1]
    y_new = new.at(s_new)[0][1]

    def pt3(p):
        s, lat, dy = old.frame(p[0], p[1], p[2], s_old)
        return new.place(s + ds, lat + dlat, dy)

    def pt2(x, z, y):
        q = pt3([x, y, z])
        return q[0], q[2]

    for k in ('pos', 'launchPos', 'apexPos', 'landPos', 'wallPoint'):
        if k in o and isinstance(o[k], list) and len(o[k]) == 3:
            o[k] = pt3(o[k])
    if 'points' in o:
        o['points'] = [pt3(p) for p in o['points']]
    if 'posts' in o:
        for q in o['posts']:
            yt = q.get('yTop', 0)
            q['x'], q['z'] = pt2(q['x'], q['z'], yt)
            q['railX'], q['railZ'] = pt2(q['railX'], q['railZ'], yt)
            for k in ('yBase', 'yTop'):
                if k in q:
                    q[k] = r1(q[k] - y_old + y_new)
    if 'pierX' in o:
        o['pierX'], o['pierZ'] = pt2(o['pierX'], o['pierZ'], obj.get('groundY', 0))
    for k in ABS_Y_KEYS:
        if k in o:
            o[k] = r1(o[k] - y_old + y_new)
    for k in ('normal', 'wallNormal'):
        if k in o:
            o[k] = rot_vec(o[k], dyaw)
    if 'yaw' in o:
        o['yaw'] = round(math.atan2(math.sin(o['yaw'] + dyaw), math.cos(o['yaw'] + dyaw)), 3)
    for k in S_KEYS:
        if k in o and isinstance(o[k], (int, float)):
            o[k] = r1(o[k] + ds)
    if dlat:
        for k in ('lateral', 'lateralFrom', 'lateralTo', 'pierLateral'):
            if k in o and isinstance(o[k], (int, float)):
                o[k] = r1(o[k] + dlat)
        if 'laneIndex' in o and 'lateral' in o:
            o['laneIndex'] = float(round(o['lateral'] / 3.6))
    return o


# ------------------------------------------------------------------ main
def main():
    base, osm, tall = load()
    lvl = copy.deepcopy(base)
    R = lvl['route']
    old = Route(base['route']['waypoints'])

    # ---- 1. street leg: Meiji-dori north, then Yasukuni-dori west
    def road_cost(name_pref):
        def c(t):
            n = t.get('name') or ''
            if n == name_pref:
                return 1.0
            hw = t.get('highway')
            return 3.0 if hw in ('primary', 'trunk', 'secondary') else 8.0
        return c

    is_road = lambda t: t.get('highway') in (
        'motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential',
        'primary_link', 'secondary_link', 'trunk_link')
    n1, a1 = graph(osm, is_road, road_cost('明治通り'))
    meiji = dijkstra(n1, a1, (38.6, -230.0), (488.0, -3668.0))
    n2, a2 = graph(osm, is_road, road_cost('靖国通り'))
    yasu = dijkstra(n2, a2, (488.0, -3668.0), (112.0, -3790.0))
    meiji_c = centerline(meiji, segments_named(osm, lambda t: t.get('name') == '明治通り'), 16)
    yasu_c = centerline(yasu, segments_named(osm, lambda t: t.get('name') == '靖国通り'), 16)
    street = np.concatenate([meiji_c, yasu_c[1:]])
    # start exactly on the original route (continue from the s=CUT_A sample)
    keep = [w for w in base['route']['waypoints'] if w['s'] <= CUT_A + 1e-6]
    k0 = np.array([keep[-1]['x'], keep[-1]['z']])
    i0 = int(np.argmin(((street - k0) ** 2).sum(1)))
    street = street[i0:]
    street = np.concatenate([[k0], street[1:]]) if np.linalg.norm(street[0] - k0) < 12 else np.concatenate([[k0], street])
    street = resample(street, 3.0)
    # round the right-angle turn at Meiji x Yasukuni with a wide smoothing pass
    street = smooth(street, 6.0, keep_ends=6)
    street = smooth(street, 4.0, keep_ends=6)

    # ---- 2. Yamanote leg (south-bound centreline between the paired tracks)
    is_yama = lambda t: t.get('railway') == 'rail' and '山手線' in (t.get('name') or '')
    n3, a3 = graph(osm, is_yama, lambda t: 1.0)
    yama_raw = dijkstra(n3, a3, (-45.0, -3600.0), (87.0, -300.0))
    yama = centerline(yama_raw, segments_named(osm, is_yama), 9)
    yama = smooth(resample(yama, 3.0), 5.0, keep_ends=3)

    # ---- 3. sky ramp: Yasukuni-dori (heading west) -> Yamanote (heading south)
    p0 = street[-1]
    h0 = street[-1] - street[-4]
    h0 /= np.linalg.norm(h0)
    # land on the Yamanote ~300 m south of the Yasukuni crossing
    ylen = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(yama, axis=0), axis=1))])
    j = int(np.argmin(np.abs(yama[:, 1] - (p0[1] + 250.0))))
    p1 = yama[j]
    h1 = yama[min(j + 3, len(yama) - 1)] - yama[j]
    h1 /= np.linalg.norm(h1)
    chord = np.linalg.norm(p1 - p0)
    ramp = hermite(p0, h0 * chord * 1.15, p1, h1 * chord * 1.15, 120)
    yama = yama[j:]

    # ---- 4. join the original viaduct at s = JOIN_OLD
    join_wps = [w for w in base['route']['waypoints'] if w['s'] >= JOIN_OLD - 1e-6]
    jx, jz = join_wps[0]['x'], join_wps[0]['z']
    # stop the Yamanote path 40 m before the join and blend laterally
    k = int(np.argmin((yama[:, 0] - jx) ** 2 + (yama[:, 1] - jz) ** 2))
    yama = yama[:k + 1]
    # cut the last 40 m and bridge with a hermite into the old waypoint
    yl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(yama, axis=0), axis=1))])
    kb = int(np.searchsorted(yl, yl[-1] - 60.0))
    th = np.array([join_wps[1]['x'] - jx, join_wps[1]['z'] - jz])
    th /= np.linalg.norm(th)
    hb = yama[kb] - yama[kb - 2]
    hb /= np.linalg.norm(hb)
    gap = np.linalg.norm(np.array([jx, jz]) - yama[kb])
    bridge = hermite(yama[kb], hb * gap, [jx, jz], th * gap, 30)
    yama = np.concatenate([yama[:kb], bridge[:-1]])

    # ---- 4b. Miyashita underpass: the street leg ducks under the Yamanote
    # viaduct. The viaduct bay GLB stands on one central pier per 24 m span
    # (pier centres on the original bay grid), so slide the crossing so all
    # three lanes pass mid-span between two piers.
    obays = base['meta']['heroArchSlots']['yamanoteViaductBays']
    viaduct_line = [list(map(float, q)) for q in yama] + \
        [[b['pos'][0], b['pos'][2]] for b in sorted(obays, key=lambda b: b['pos'][2])]
    vgrid = Grid([viaduct_line[:len(yama)], viaduct_line[len(yama):]], 40)
    cross = [i for i, q in enumerate(street) if q[1] > -700 and vgrid.dist(q[0], q[1], 60) < 8]
    if cross:
        c = street[cross[len(cross) // 2]]
        b1 = min(obays, key=lambda b: (b['pos'][0] - c[0]) ** 2 + (b['pos'][2] - c[1]) ** 2)
        pz = b1['pos'][2]
        # mid-span target: half a bay (12 m) north or south of the nearest pier
        target = pz - 12.0 if c[1] < pz else pz + 12.0
        dz = target - c[1]
        for i, q in enumerate(street):
            d = vgrid.dist(q[0], q[1], 60)
            if d < 45 and q[1] > -700:
                w = 0.5 * (1 + math.cos(math.pi * d / 45))
                street[i] = [q[0], q[1] + dz * w]
        print(f'underpass at z {c[1]:.1f} -> {target:.1f} (pier {pz:.1f})', file=sys.stderr)

    # ---- 5. assemble the new section polyline with heights / surfaces
    sec = []  # x, y, z, surface, width
    for p in street:
        sec.append((p[0], 0.0, p[1], 'street', 13.6))
    rl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ramp, axis=0), axis=1))])
    for i, p in enumerate(ramp[1:], 1):
        t = rl[i] / rl[-1]
        e = t * t * t * (t * (t * 6 - 15) + 10)
        sec.append((p[0], DECK_Y * e, p[1], 'skyramp', 11.4))
    for p in yama[1:]:
        sec.append((p[0], DECK_Y, p[1], 'viaduct', 11.4))
    arr = np.array([[q[0], q[1], q[2]] for q in sec])
    # resample the whole section at 8 m like the original export
    d = np.sqrt(((arr[1:, [0, 2]] - arr[:-1, [0, 2]]) ** 2).sum(1))
    cs = np.concatenate([[0], np.cumsum(d)])
    L = cs[-1]
    n = int(round(L / 8.0))
    ts = np.linspace(0, L, n + 1)
    surf_idx = lambda t: min(len(sec) - 1, int(np.searchsorted(cs, t)))
    s_start = keep[-1]['s']
    new_wps = []
    for t in ts[1:]:
        x = float(np.interp(t, cs, arr[:, 0]))
        y = float(np.interp(t, cs, arr[:, 1]))
        z = float(np.interp(t, cs, arr[:, 2]))
        q = sec[surf_idx(t)]
        new_wps.append({'s': r1(s_start + t), 'x': r1(x), 'y': r1(y), 'z': r1(z),
                        'tx': 0, 'ty': 0, 'tz': 0, 'width': q[4], 'surface': q[3]})
    # the last new sample coincides with the old join waypoint: drop it there
    new_wps = new_wps[:-1]
    s_join_new = s_start + L
    DS = s_join_new - JOIN_OLD
    tail = []
    for w in join_wps:
        w = dict(w)
        w['s'] = r1(w['s'] + DS)
        tail.append(w)
    wps = keep + new_wps + tail
    # tangents
    for i, w in enumerate(wps):
        a, b = wps[max(0, i - 1)], wps[min(len(wps) - 1, i + 1)]
        dx, dy, dz = b['x'] - a['x'], b['y'] - a['y'], b['z'] - a['z']
        m = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
        w['tx'], w['ty'], w['tz'] = round(dx / m, 3), round(dy / m, 3), round(dz / m, 3)
    R['waypoints'] = wps
    new = Route(wps)
    sec_a, sec_b = KEEP_ELEMS_UNTIL, s_join_new
    s_ramp0 = s_start + rl[0] + len(street) * 0  # placeholder, recomputed below
    surf = [(w['s'], w['surface']) for w in new_wps]
    s_ramp0 = min(s for s, k in surf if k == 'skyramp')
    s_ramp1 = max(s for s, k in surf if k == 'skyramp')
    print(f'new section {sec_a:.0f}..{sec_b:.0f} m (+{DS:.0f} m), ramp {s_ramp0:.0f}..{s_ramp1:.0f}',
          file=sys.stderr)

    under = []  # s ranges where the street runs beneath the viaduct
    for w in new_wps:
        if w['surface'] == 'street' and vgrid.dist(w['x'], w['z'], 60) < 12:
            under.append(w['s'])
    under_rng = (min(under) - 45, max(under) + 45) if under else (-1, -1)
    print(f'underpass s {under_rng}', file=sys.stderr)

    def clear_of_underpass(a, b):
        return b < under_rng[0] or a > under_rng[1]

    def shift_s(v):
        if v is None:
            return v
        return r1(v + DS) if v >= JOIN_OLD - 0.5 else v

    def in_cut(v):
        return KEEP_ELEMS_UNTIL < v < JOIN_OLD - 0.5

    # ---- 6. existing gameplay elements: drop the cut range, shift the tail
    def fix_list(lst, skey='s'):
        out = []
        for e in lst:
            s = e.get(skey)
            if s is not None and in_cut(s):
                continue
            e = dict(e)
            for k in S_KEYS:
                if k in e and isinstance(e[k], (int, float)):
                    e[k] = shift_s(e[k])
            out.append(e)
        return out

    for key, skey in [('pinGates', 's'), ('boostRings', 's'), ('streetBarriers', 's'),
                      ('taxiLanes', 's'), ('slidePortals', 's'), ('checkpoints', 's'),
                      ('grindRails', 'startS'), ('wallRuns', 'startS'),
                      ('wallToRailTransfers', 'launchS')]:
        R[key] = fix_list(R[key], skey)
    for k in ('heroGoogleLaunch', 'finalBeacon'):
        for kk in S_KEYS:
            if kk in R[k]:
                R[k][kk] = shift_s(R[k][kk])
    for seg in R['streetSegments']:
        seg['sStart'], seg['sEnd'] = shift_s(seg['sStart']), shift_s(seg['sEnd'])

    # props: shift / re-project (they stay where they are physically)
    for key, lst in R['streetProps'].items():
        out = []
        for e in lst:
            e = dict(e)
            s = e.get('s', 0)
            if in_cut(s):
                p = e['pos']
                ns = new.project(p[0], p[2], KEEP_ELEMS_UNTIL - 40, KEEP_ELEMS_UNTIL + 400)
                e['s'] = r1(ns)
                if 'routeS' in e:
                    e['routeS'] = r1(ns)
            else:
                for kk in ('s', 'routeS'):
                    if kk in e:
                        e[kk] = shift_s(e[kk])
            out.append(e)
        R['streetProps'][key] = out
    for b in lvl['meta']['heroArchSlots'].get('shopfrontBlocks', []):
        b['s'] = shift_s(b['s'])

    # ---- 7. new gameplay elements along the section (templates transplanted)
    T = {e['id']: e for k in ('pinGates', 'boostRings', 'streetBarriers', 'taxiLanes',
                              'slidePortals', 'grindRails', 'wallRuns', 'wallToRailTransfers')
         for e in base['route'][k]}
    tid = lambda n: 'scramble_stream_' + n
    add = defaultdict(list)
    counter = defaultdict(int)

    def put(kind, tmpl_id, s_new, dlat=0.0, **over):
        t = T[tid(tmpl_id)]
        s_old = t.get('s', t.get('startS', t.get('launchS')))
        span = (t.get('endS', s_old) - s_old)
        elevated = kind in ('grindRails', 'wallRuns') or t.get('elevatedOverTraffic') or kind == 'slidePortals'
        if elevated and not clear_of_underpass(s_new - 5, s_new + span + 5):
            return None
        o = transplant(t, old, new, s_old, s_new, dlat)
        counter[kind] += 1
        o['id'] = f'shinjuku_{kind}_{counter[kind]}'
        o.update(over)
        add[kind].append(o)
        return o

    def combo_wall(s_new, wall='wall_1', tr='transfer_1', rail='rail_2', label=None):
        w, t, r = T[tid(wall)], T[tid(tr)], T[tid(rail)]
        s0 = w['startS']
        ds = s_new - s0
        if not clear_of_underpass(s_new - 5, r['endS'] + ds + 5):
            return s_new
        wo = transplant(w, old, new, s0, s_new)
        to = transplant(t, old, new, t['launchS'], t['launchS'] + ds)
        ro = transplant(r, old, new, r['startS'], r['startS'] + ds)
        counter['combo'] += 1
        c = counter['combo']
        wo['id'], to['id'], ro['id'] = f'shinjuku_wall_{c}', f'shinjuku_transfer_{c}', f'shinjuku_rail_x{c}'
        wo['transfersToRailId'] = ro['id']
        to['wallRunId'], to['railId'] = wo['id'], ro['id']
        if label:
            to['label'] = label
        add['wallRuns'].append(wo)
        add['wallToRailTransfers'].append(to)
        add['grindRails'].append(ro)
        return ro['endS']

    palette = ['#FF4F00', '#4285F4', '#EA4335', '#FBBC05', '#34A853', '#38BDF8']
    # named stretches for pin-gate / ring labels, by along-route position
    def place_name(s):
        p, _ = new.at(s)
        x, z = p[0], p[2]
        if s > s_ramp1:
            if z < -3200: return 'SHINJUKU YARD'
            if z < -2500: return 'YOYOGI SKYWAY'
            if z < -1500: return 'MEIJI JINGU WOODS'
            if z < -900: return 'HARAJUKU TRESTLE'
            return 'YAMANOTE EXPRESS'
        if s >= s_ramp0:
            return 'OGADO SKY RAMP'
        if z < -3600: return 'KABUKICHO' if x < 420 else 'YASUKUNI-DORI'
        if z < -3300: return 'SHINJUKU 3-CHOME'
        if z < -2300: return 'KITASANDO'
        if z < -1300: return 'SENDAGAYA'
        if z < -900: return 'HARAJUKU JINGUMAE'
        return 'MEIJI-DORI NORTH'

    # ---- dense Subway-Surfers-style block layout -------------------------
    # The section is cut into ~230 m blocks. Every block opens with a pin
    # gate + boost ring; its body is one of:
    #   gauntlet  barrier rows every 24-34 m (one / two lanes, or a full-width
    #             jump wall), a ground boost ring in a gap
    #   traffic   live cars respawned ahead of Pegman (route.trafficBlocks)
    #   trains    oncoming Yamanote trains on the viaduct (route.trainBlocks)
    #   slide     slide arches with barrier rows between them
    #   rail      a grind rail with the other two lanes walled off below it
    #   combo     wall run -> aerial transfer -> rail (+ rows after it)
    rng = np.random.default_rng(20261225)
    traffic_blocks, train_blocks = [], []
    rows_n = defaultdict(int)

    def lane_lat(l):
        return 3.6 * l

    def barrier(s, lane, viaduct):
        tmpl = 'barrier_5' if viaduct else 'barrier_2'
        t = T[tid(tmpl)]
        return put('streetBarriers', tmpl, s, dlat=lane_lat(lane) - t['lateral'])

    def row(s, viaduct, kind=None):
        """One barrier row; always leaves a free lane except full jump walls."""
        r = rng.random() if kind is None else kind
        if r < 0.42:
            lanes = [int(rng.integers(-1, 2))]
        elif r < 0.84:
            free = int(rng.integers(-1, 2))
            lanes = [l for l in (-1, 0, 1) if l != free]
        else:
            lanes = [-1, 0, 1]  # jump wall
        for l in lanes:
            barrier(s, l, viaduct)
        rows_n['rows'] += 1

    def gauntlet(a, b, viaduct, ring=True):
        s = a
        placed_ring = not ring
        while s < b:
            if not placed_ring and rng.random() < 0.3 and s + 30 < b:
                put('boostRings', 'boost_5' if viaduct else 'boost_1', s, color=palette[int(s) % 6],
                    label='GAP RING')
                placed_ring = True
                s += 22
                continue
            row(s, viaduct)
            s += float(rng.uniform(22, 30))

    def block(kind, a, b, viaduct):
        print(f"  block {kind:9s} {a:7.0f}..{b:7.0f}", file=sys.stderr)
        name = place_name(a)
        put('pinGates', 'pin_5' if viaduct else 'pin_2', a + 6, color=palette[int(a) % 6], label=name)
        put('boostRings', 'boost_5' if viaduct else 'boost_2', a + 34, color=palette[(int(a) + 2) % 6],
            label=f'{name} OVERDRIVE')
        body = a + 60
        if kind == 'gauntlet':
            gauntlet(body, b - 12, viaduct)
        elif kind == 'traffic':
            traffic_blocks.append([r1(a + 20), r1(b)])
            row(b - 18, viaduct, 0.5)
        elif kind == 'trains':
            # trains run in the outer lanes; the centre lane gets jump walls
            train_blocks.append([r1(a + 20), r1(b)])
            s = body + 10
            while s < b - 20:
                if rng.random() < 0.6:
                    barrier(s, 0, viaduct)
                s += float(rng.uniform(30, 44))
        elif kind == 'slide':
            s = body
            n = 0
            while s < b - 20:
                if n % 2 == 0:
                    put('slidePortals', 'slide_2', s, label='ネオン', crestLabel='ネオン',
                        streetLabel=name.title())
                    s += 30
                else:
                    row(s, viaduct, 0.1)
                    s += 26
                n += 1
        elif kind == 'rail':
            r = put('grindRails', 'rail_4' if viaduct else 'rail_1', body + 6)
            if r:
                rl_lane = int(round(r['lateral'] / 3.6))
                s = r['startS'] + 10
                while s < r['endS'] - 4:
                    for l in (-1, 0, 1):
                        if l != rl_lane:
                            barrier(s, l, viaduct)
                    s += 20
                gauntlet(r['endS'] + 26, b - 12, viaduct, ring=False)
            else:
                gauntlet(body, b - 12, viaduct)
        elif kind == 'combo':
            if viaduct:
                w, t, r = T[tid('wall_2')], T[tid('transfer_2')], T[tid('rail_4')]
                ds = body - w['startS']
                wo = transplant(w, old, new, w['startS'], body)
                to = transplant(t, old, new, t['launchS'], t['launchS'] + ds)
                ro = transplant(r, old, new, r['startS'], r['startS'] + ds)
                counter['vcombo'] += 1
                c = counter['vcombo']
                wo['id'], to['id'], ro['id'] = f'yamanote_wall_{c}', f'yamanote_transfer_{c}', f'yamanote_rail_{c}'
                wo['transfersToRailId'] = ro['id']
                to['wallRunId'], to['railId'] = wo['id'], ro['id']
                to['label'] = f'{name} AERIAL TRANSFER'
                add['wallRuns'].append(wo)
                add['wallToRailTransfers'].append(to)
                add['grindRails'].append(ro)
                e = ro['endS']
            else:
                e = combo_wall(body, label=f'{name} AERIAL TRANSFER')
            gauntlet(e + 26, b - 12, viaduct, ring=False)

    def layout(a, b, kinds, viaduct):
        s = a
        k = 0
        while s + 160 < b:
            kind = kinds[k % len(kinds)]
            L = float(rng.uniform(235, 270) if kind in ('rail', 'combo') else rng.uniform(195, 240))
            e = min(b, s + L)
            if b - e < 160:
                e = b
            if not clear_of_underpass(s, e):
                kind = 'traffic' if not viaduct else 'gauntlet'
                if not clear_of_underpass(s, s + 1):  # block starts in the underpass
                    s = under_rng[1] + 5
                    continue
                e = min(e, under_rng[0] - 5) if s < under_rng[0] else e
                if e - s < 120:
                    s = under_rng[1] + 5
                    continue
            if (kind == 'combo' and e - s < 230) or (kind == 'rail' and e - s < 180):
                kind = 'gauntlet'
            block(kind, s, e, viaduct)
            s = e
            k += 1

    layout(sec_a + 25, s_ramp0 - 25,
           ['gauntlet', 'traffic', 'slide', 'rail', 'gauntlet', 'traffic', 'combo'], False)
    # the sky ramp gets a big ring at its crest
    put('boostRings', 'boost_1', (s_ramp0 + s_ramp1) * 0.5, color='#38BDF8', label='OGADO LAUNCH')
    layout(s_ramp1 + 40, sec_b - 40,
           ['gauntlet', 'trains', 'rail', 'slide', 'trains', 'combo', 'gauntlet', 'trains'], True)
    R['trafficBlocks'] = traffic_blocks
    R['trainBlocks'] = train_blocks
    print(f'blocks: {rows_n["rows"]} barrier rows, {len(traffic_blocks)} traffic, '
          f'{len(train_blocks)} train blocks', file=sys.stderr)

    # merge + sort + reindex
    for key in ('pinGates', 'boostRings', 'streetBarriers', 'taxiLanes', 'slidePortals',
                'grindRails', 'wallRuns', 'wallToRailTransfers'):
        skey = {'grindRails': 'startS', 'wallRuns': 'startS', 'wallToRailTransfers': 'launchS'}.get(key, 's')
        R[key] = sorted(R[key] + add[key], key=lambda e: e[skey])
        for i, e in enumerate(R[key]):
            if 'index' in e:
                e['index'] = float(i)
    R['hazards'] = sorted(R['streetBarriers'] + R['taxiLanes'] + R['slidePortals'],
                          key=lambda e: e['s'])

    # ---- 8. checkpoints + street segments + HUD names
    def cp(name, s):
        p, _ = new.at(s)
        return {'name': name, 's': r1(s), 'pos': [r1(p[0]), r1(p[1]), r1(p[2])], 'way_id': 0.0}

    def s_at_z(z, lo, hi):
        best, bs = 1e18, lo
        for ss in np.arange(lo, hi, 2.0):
            p, _ = new.at(ss)
            if abs(p[2] - z) < best:
                best, bs = abs(p[2] - z), ss
        return bs

    s_harajuku_n = s_at_z(-1000, sec_a, s_ramp0)
    s_kitasando = s_at_z(-2150, sec_a, s_ramp0)
    s_3chome = s_at_z(-3480, sec_a, s_ramp0)
    s_yasu = s_at_z(-3700, sec_a, s_ramp0) + 60
    s_yoyogi = s_at_z(-2700, s_ramp1, sec_b)
    s_harajuku_s = s_at_z(-1190, s_ramp1, sec_b)
    new_cps = [cp('Meiji-dori North', sec_a + 60), cp('Harajuku Jingumae', s_harajuku_n),
               cp('Kitasando', s_kitasando), cp('Shinjuku 3-chome', s_3chome),
               cp('Kabukicho Yasukuni-dori', s_yasu), cp('Ogado Sky Ramp', s_ramp0 + 40),
               cp('Yoyogi Skyway', s_yoyogi), cp('Harajuku Station Trestle', s_harajuku_s)]
    R['checkpoints'] = sorted(R['checkpoints'] + new_cps, key=lambda c: c['s'])
    segs = [s for s in R['streetSegments'] if not (KEEP_ELEMS_UNTIL < s['sStart'] < JOIN_OLD + DS - 1)]
    # extend the Miyashita segment to the cut and add the new stretches
    for sg in segs:
        if sg['sEnd'] > KEEP_ELEMS_UNTIL and sg['sStart'] <= KEEP_ELEMS_UNTIL:
            sg['sEnd'] = r1(sec_a)
    def seg(id_, a, b, ja, en, shield=None, rail=False):
        return {'id': id_, 'sStart': r1(a), 'sEnd': r1(b), 'ja': ja, 'en': en,
                'shortEn': en.upper(), 'shield': shield, 'wayId': 0.0, 'isRail': rail}
    segs += [seg('seg_meiji_north', sec_a, s_harajuku_n - 80, '明治通り', 'Meiji-dori', '305'),
             seg('seg_harajuku', s_harajuku_n - 80, s_harajuku_n + 160, '神宮前', 'Jingumae', '305'),
             seg('seg_sendagaya', s_harajuku_n + 160, s_kitasando - 60, '明治通り', 'Meiji-dori', '305'),
             seg('seg_kitasando', s_kitasando - 60, s_3chome - 200, '北参道', 'Kitasando', '305'),
             seg('seg_shinjuku3', s_3chome - 200, s_yasu - 60, '新宿三丁目', 'Shinjuku 3-chome', '305'),
             seg('seg_yasukuni', s_yasu - 60, s_ramp0, '靖国通り', 'Yasukuni-dori', '302'),
             seg('seg_ogado', s_ramp0, s_ramp1, '新宿大ガード', 'Shinjuku Ogado'),
             seg('seg_yamanote_n', s_ramp1, s_yoyogi + 150, '山手線', 'Yamanote Line', 'JY', True),
             seg('seg_yoyogi', s_yoyogi + 150, s_harajuku_s - 150, '代々木', 'Yoyogi', 'JY', True),
             seg('seg_harajuku_sta', s_harajuku_s - 150, s_harajuku_s + 200, '原宿', 'Harajuku', 'JY', True),
             seg('seg_yamanote_s', s_harajuku_s + 200, sec_b, '山手線', 'Yamanote Line', 'JY', True)]
    segs = sorted(segs, key=lambda s: s['sStart'])
    for a, b in zip(segs, segs[1:]):  # close gaps left by the dropped U-turn
        if b['sStart'] > a['sEnd']:
            a['sEnd'] = b['sStart']
    R['streetSegments'] = segs
    R['length'] = wps[-1]['s']
    R['estimatedSec'] = round(R['length'] / R['targetSpeedMps'])

    # ---- 9. street props along the new street leg
    P = R['streetProps']
    tp = {e['id']: e for k in P for e in base['route']['streetProps'][k]}
    pc = defaultdict(int)

    def prop(kind, tmpl, s_new, **over):
        t = tp[tmpl]
        o = transplant(t, old, new, t['s'], s_new)
        if vgrid.dist(o['pos'][0], o['pos'][2], 40) < 10 and o['pos'][1] < 1:
            return None
        pc[kind] += 1
        o['id'] = f'shinjuku_{kind}_{pc[kind]}'
        o.update(over)
        P[kind].append(o)
        return o

    lamp_l = [e for e in base['route']['streetProps']['streetLamps'] if e['side'] < 0][2]['id']
    lamp_r = [e for e in base['route']['streetProps']['streetLamps'] if e['side'] > 0][2]['id']
    ped = base['route']['streetProps']['pedestrianRails']
    ped_l = [e for e in ped if e['side'] < 0][3]['id']
    ped_r = [e for e in ped if e['side'] > 0][3]['id']
    s = sec_a + 12
    while s < s_ramp0 - 10:
        prop('streetLamps', lamp_l, s)
        prop('streetLamps', lamp_r, s + 11)
        s += 26
    s = sec_a + 8
    while s < s_ramp0 - 10:
        prop('pedestrianRails', ped_l if int(s) % 2 else ped_r, s)
        s += 13
    gtmp = 'gantry_4'
    for i, sg in enumerate([x for x in R['streetSegments'] if x['id'].startswith('seg_') and
                            sec_a <= x['sStart'] < s_ramp0]):
        prop('trafficGantries', gtmp, sg['sStart'] + 20, label=f"{sg['en']} Signal",
             plaqueJa=sg['ja'], plaqueEn=sg['shortEn'], routeShield=sg['shield'], segmentId=sg['id'])
    signs = [
        (sec_a + 40, '原宿', 'HARAJUKU', ['↑ 新宿 Shinjuku 3.6km', '← 表参道 Omotesando']),
        (s_harajuku_n - 120, '神宮前', 'JINGUMAE', ['↑ 新宿 Shinjuku', '→ 表参道 Omotesando']),
        (s_kitasando - 150, '北参道', 'KITASANDO', ['↑ 新宿三丁目 Shinjuku 3', '← 代々木 Yoyogi']),
        (s_3chome - 150, '新宿', 'SHINJUKU', ['↑ 新宿三丁目 Shinjuku 3', '← 新宿駅 Shinjuku Sta.']),
        (s_yasu - 40, '歌舞伎町', 'KABUKICHO', ['← 新宿大ガード Ogado', '↑ 靖国通り Yasukuni-dori']),
    ]
    for (ss, ja, en, sub) in signs:
        prop('roadSigns', 'road_sign_4', ss, mainJa=ja, mainEn=en, subDirections=sub,
             segmentId='seg_meiji_north')
    vsigns = [(s_ramp1 + 60, '代々木', 'YOYOGI', ['↓ 原宿 Harajuku', '↓ 渋谷 Shibuya']),
              (s_harajuku_s - 260, '原宿', 'HARAJUKU', ['↓ 渋谷 Shibuya 1.4km', '← 明治神宮 Meiji Jingu']),
              (sec_b - 260, '渋谷', 'SHIBUYA', ['↓ 渋谷駅 Shibuya Sta.', '→ 宮下公園 Miyashita Park'])]
    vtmp = [e for e in base['route']['streetProps']['roadSigns'] if e.get('onViaduct')][0]['id']
    for (ss, ja, en, sub) in vsigns:
        prop('roadSigns', vtmp, ss, mainJa=ja, mainEn=en, subDirections=sub, segmentId='seg_yamanote_n')
    for kk in P:
        P[kk].sort(key=lambda e: e['s'])
        for i, e in enumerate(P[kk]):
            if 'index' in e:
                e['index'] = float(i)

    # ---- 10. buildings
    route_poly = [[(w['x'], w['z']) for w in wps if KEEP_ELEMS_UNTIL - 60 <= w['s'] <= sec_b + 20]]
    rgrid = Grid(route_poly, 40)
    old_bbox = base['meta']['bbox']
    existing = [b['way_id'] for b in base['buildings']]
    new_b = []
    tall_ids = set()

    def height_of(t, area, wid):
        for kk in ('height', 'building:height'):
            v = t.get(kk)
            if v:
                try:
                    return float(str(v).replace('m', '').split(';')[0]), 'osm_height'
                except ValueError:
                    pass
        lv = t.get('building:levels')
        if lv:
            try:
                return float(str(lv).split(';')[0]) * 3.5 + 2, 'osm_levels'
            except ValueError:
                pass
        hsh = ((int(wid) * 2654435761) % 1000) / 1000.0
        if area > 1500:
            return 24 + hsh * 30, 'estimate'
        if area > 400:
            return 14 + hsh * 22, 'estimate'
        return 8 + hsh * 12, 'estimate'

    def footprint_ok(fp):
        return len(fp) >= 4

    def mk_building(e, district, keep_far=False):
        t = e.get('tags', {})
        fp = [list(map(r1, xz(g))) for g in e['geometry']]
        if not footprint_ok(fp):
            return None
        a = 0.0
        for (x0, z0), (x1, z1) in zip(fp, fp[1:]):
            a += x0 * z1 - x1 * z0
        area = abs(a) * 0.5
        if area < 35:
            return None
        cx = sum(p[0] for p in fp[:-1]) / (len(fp) - 1)
        cz = sum(p[1] for p in fp[:-1]) / (len(fp) - 1)
        h, src = height_of(t, area, e['id'])
        h = max(6.0, min(h, 245.0))
        style = 'modern_glass_tower' if h >= 58 else ('commercial_midrise' if h >= 26 else 'urban_block')
        return {'way_id': float(e['id']), 'footprint': fp, 'center': [r1(cx), r1(cz)],
                'area': r1(area), 'height': r1(h), 'heightSource': src,
                'levels': float(t.get('building:levels', 0) or 0) if str(t.get('building:levels', '0')).replace('.', '').isdigit() else 0.0,
                'archStyle': style, 'isHeroSkyscraper': h >= 150, 'district': district,
                'sign': 'NEON', 'signAccent': palette[e['id'] % 6], 'facingYaw': 0.0,
                'isGoogleHero': False, 'replacedByHeroArch': False, 'replacedBy': None,
                'name': t.get('name') or t.get('name:en')}

    def district_of(z, x):
        if z < -3550: return 'kabukicho'
        if z < -3100: return 'shinjuku'
        if z < -2300: return 'yoyogi'
        if z < -1300: return 'sendagaya'
        if z < -800: return 'harajuku'
        return 'miyashita_north'

    def in_old(cx, cz):
        return (old_bbox['minX'] <= cx <= old_bbox['maxX'] and old_bbox['minZ'] <= cz <= old_bbox['maxZ'])

    seen = set(existing)
    for e in osm:
        if e['type'] != 'way' or 'building' not in e.get('tags', {}):
            continue
        if e['id'] in seen:
            continue
        g = e['geometry']
        cx = sum(xz(p)[0] for p in g) / len(g)
        cz = sum(xz(p)[1] for p in g) / len(g)
        if in_old(cx, cz) or cz > -180:
            continue
        dmin = min(rgrid.dist(*xz(p), maxd=160) for p in g)
        if dmin < 10.5 or dmin > 115:
            continue
        b = mk_building(e, district_of(cz, cx))
        if b:
            seen.add(e['id'])
            new_b.append(b)
    # skyline: tall towers anywhere in the wider box (not too close to the route)
    for e in tall:
        if e['type'] != 'way' or e['id'] in seen:
            continue
        t = e.get('tags', {})
        h, _ = height_of(t, 1000, e['id'])
        if h < 90:
            continue
        g = e['geometry']
        cx = sum(xz(p)[0] for p in g) / len(g)
        cz = sum(xz(p)[1] for p in g) / len(g)
        if in_old(cx, cz) or cz > -150:
            continue
        dmin = min(rgrid.dist(*xz(p), maxd=400) for p in g)
        if dmin < 10.5:
            continue
        b = mk_building(e, 'skyline')
        if b:
            seen.add(e['id'])
            new_b.append(b)
    lvl['buildings'] = base['buildings'] + new_b
    print(f'buildings +{len(new_b)}', file=sys.stderr)

    # ---- 11. neon blade signs / billboards on OSM walls facing the new street leg
    bl = P['bladeSigns']
    bb = P['wallBillboards']
    bladet = base['route']['streetProps']['bladeSigns'][4]
    billt = [e for e in base['route']['streetProps']['wallBillboards'] if e.get('nodeName') == 'NeonBillboardWide'][0]
    tallt = [e for e in base['route']['streetProps']['wallBillboards'] if e.get('nodeName') == 'NeonBillboardTall'][0]
    texts_street = ['新宿', 'SHINJUKU', '原宿', 'HARAJUKU', 'ネオン', 'NEON', '歌舞伎町', 'ネオン新宿',
                    'NEON SCRAMBLE', '代々木', '明治通り', 'TOKYO']
    walls = []
    for b in new_b:
        if b['district'] == 'skyline':
            continue
        fp = b['footprint']
        for (x0, z0), (x1, z1) in zip(fp, fp[1:]):
            L2 = math.hypot(x1 - x0, z1 - z0)
            if L2 < 6:
                continue
            walls.append((x0, z0, x1, z1, L2, b))
    used = []
    nb = 0
    by_district = {
        'miyashita_north': ['原宿', 'HARAJUKU', 'ネオン', 'NEON', '明治通り'],
        'harajuku': ['原宿', 'HARAJUKU', 'ネオン', 'NEON SCRAMBLE', '明治通り', 'TOKYO'],
        'sendagaya': ['代々木', 'ネオン', 'NEON', 'TOKYO', '明治通り'],
        'yoyogi': ['代々木', 'ネオン', 'TOKYO', 'NEON', '新宿'],
        'shinjuku': ['新宿', 'SHINJUKU', 'ネオン新宿', 'NEON', 'TOKYO', 'ネオン'],
        'kabukicho': ['歌舞伎町', '新宿', 'ネオン新宿', 'SHINJUKU', 'NEON SCRAMBLE', '歌舞伎町'],
    }
    sample_s = []
    s = sec_a + 20
    while s < s_ramp0 - 10:
        sample_s.append(s)
        z = new.at(s)[0][2]
        s += 9.0 if z < -3100 else 17.0   # denser neon in Shinjuku / Kabukicho
    for si, s in enumerate(sample_s):
        p, h = new.at(s)
        right = np.array([-h[1], h[0]])
        side = 1 if si % 2 else -1
        best = None
        for (x0, z0, x1, z1, L2, b) in walls:
            mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
            lat = (mx - p[0]) * right[0] + (mz - p[2]) * right[1]
            al = (mx - p[0]) * h[0] + (mz - p[2]) * h[1]
            if abs(al) > 9 or not (9 < lat * side < 24):
                continue
            wx, wz = (x1 - x0) / L2, (z1 - z0) / L2
            nx, nz = wz, -wx  # one of the normals
            if (nx * -right[0] * side + nz * -right[1] * side) < 0:
                nx, nz = -nx, -nz
            facing = nx * -right[0] * side + nz * -right[1] * side
            if facing < 0.8:
                continue
            if best is None or abs(lat) < best[0]:
                best = (abs(lat), mx, mz, nx, nz, b)
        if not best:
            continue
        _, mx, mz, nx, nz, b = best
        if any(math.hypot(mx - u[0], mz - u[1]) < 14 for u in used):
            continue
        used.append((mx, mz))
        nb += 1
        y = r1(min(max(b['height'] - 4.5, 8.0), 22.0))
        pool = by_district.get(b['district'], texts_street)
        text = pool[nb % len(pool)]
        yaw = round(math.atan2(nx, nz), 3)
        if b['height'] >= 20 and nb % 3 == 0:
            tmpl = tallt if nb % 2 else billt
            o = copy.deepcopy(tmpl)
            o.update({'id': f'shinjuku_billboard_{nb}', 'text': text, 'accent': palette[nb % 6],
                      'wallPoint': [r1(mx), y, r1(mz)], 'wallNormal': [round(nx, 3), 0.0, round(nz, 3)],
                      'wallContactDist': 0.0, 'pos': [r1(mx + nx * 0.25), y, r1(mz + nz * 0.25)],
                      'yaw': yaw, 's': r1(s), 'routeS': r1(s), 'hostType': 'osm', 'hostId': None,
                      'hostHeight': b['height']})
            if o['nodeName'] == 'NeonBillboardTall':
                o['height'] = min(10.6, b['height'] - 6)
                o['wallPoint'][1] = o['pos'][1] = r1(max(9.0, min(b['height'] - 2, 24.0)))
            bb.append(o)
        else:
            o = copy.deepcopy(bladet)
            o.update({'id': f'shinjuku_blade_{nb}', 'text': text, 'accent': palette[nb % 6],
                      'wallPoint': [r1(mx), y, r1(mz)], 'wallNormal': [round(nx, 3), 0.0, round(nz, 3)],
                      'wallContactDist': 0.0, 'pos': [r1(mx + nx * 0.77), y, r1(mz + nz * 0.77)],
                      'yaw': yaw, 's': r1(s), 'routeS': r1(s), 'hostType': 'osm', 'hostId': None,
                      'hostHeight': b['height']})
            bl.append(o)
    bl.sort(key=lambda e: e['s'])
    bb.sort(key=lambda e: e['s'])
    print(f'signs {nb}', file=sys.stderr)

    # ---- 12. Yamanote viaduct bays along the new deck
    bays = lvl['meta']['heroArchSlots']['yamanoteViaductBays']
    # continue the original 24 m bay grid north from the northernmost bay
    nb0 = min(bays, key=lambda b: b['pos'][2])
    s = new.project(nb0['pos'][0], nb0['pos'][2], sec_b - 400, sec_b + 200) - 24.0
    i = len(bays)
    while s > s_ramp1 + 6:
        p, h = new.at(s)
        bays.append({'id': f'yamanote_bay_{i + 1}', 'nodeName': 'YamanoteViaductBay',
                     'index': float(i), 'pos': [r1(p[0]), 0.0, r1(p[2])], 'deckY': DECK_Y,
                     'yaw': round(math.atan2(h[0], h[1]), 3), 'spanLength': 24.0, 'width': 13.0,
                     'onRoute': True, 'way_id': 0.0})
        i += 1
        s -= 24.0

    # ---- 13. side streets near the new section (rendered as damp OSM roads)
    ways = lvl['streets']['ways']
    have = {w.get('way_id') for w in ways}
    for e in osm:
        if e['type'] != 'way':
            continue
        t = e.get('tags', {})
        hw = t.get('highway')
        if hw not in ('primary', 'secondary', 'tertiary', 'trunk', 'unclassified', 'residential'):
            continue
        g = [xz(p) for p in e['geometry']]
        if all(z > -190 for _, z in g):
            continue
        if min(rgrid.dist(x, z, maxd=150) for x, z in g) > 120:
            continue
        lanes = t.get('lanes')
        try:
            lanes = int(str(lanes).split(';')[0])
        except (TypeError, ValueError):
            lanes = 2 if hw in ('primary', 'secondary', 'trunk') else 1
        width = {'trunk': 15.0, 'primary': 13.5, 'secondary': 11.0, 'tertiary': 9.0}.get(hw, 6.5)
        ways.append({'way_id': float(e['id']), 'name': t.get('name:en') or t.get('name') or '',
                     'highway': hw, 'width': width, 'points': [[r1(x), r1(z)] for x, z in g],
                     'lanes': lanes, 'radiatesFromScramble': False})

    # ---- 14. minimap (normalised to its bounds) + map labels
    mm = lvl['minimap']
    ob = mm['bounds']
    allx = [w['x'] for w in wps] + [b['center'][0] for b in new_b if b['district'] != 'skyline']
    allz = [w['z'] for w in wps] + [b['center'][1] for b in new_b if b['district'] != 'skyline']
    nbnd = {'minX': float(min(ob['minX'], min(allx) - 220)), 'maxX': float(max(ob['maxX'], max(allx) + 220)),
            'minZ': float(min(ob['minZ'], min(allz) - 220)), 'maxZ': ob['maxZ']}

    def renorm(lines):
        out = []
        for l in lines:
            pts = []
            for u, v in l:
                x = ob['minX'] + u * (ob['maxX'] - ob['minX'])
                z = ob['minZ'] + v * (ob['maxZ'] - ob['minZ'])
                pts.append([round((x - nbnd['minX']) / (nbnd['maxX'] - nbnd['minX']), 5),
                            round((z - nbnd['minZ']) / (nbnd['maxZ'] - nbnd['minZ']), 5)])
            out.append(pts)
        return out

    def norm(pts):
        return [[round((x - nbnd['minX']) / (nbnd['maxX'] - nbnd['minX']), 5),
                 round((z - nbnd['minZ']) / (nbnd['maxZ'] - nbnd['minZ']), 5)] for x, z in pts]

    for key in ('roads', 'rails', 'river'):
        v = mm.get(key)
        if isinstance(v, list) and v and isinstance(v[0], list) and v[0] and isinstance(v[0][0], (int, float)):
            mm[key] = renorm([v])[0]
        elif isinstance(v, list):
            mm[key] = renorm(v)
    for e in osm:
        if e['type'] != 'way':
            continue
        t = e.get('tags', {})
        g = [xz(p) for p in e['geometry']]
        if all(z > -190 for _, z in g):
            continue
        if t.get('highway') in ('primary', 'secondary', 'trunk', 'tertiary', 'unclassified', 'residential'):
            if min(rgrid.dist(x, z, maxd=400) for x, z in g[::max(1, len(g) // 4)]) < 380:
                mm['roads'].append(norm(g))
        elif t.get('railway') == 'rail':
            mm['rails'].append(norm(g))
    mm['bounds'] = nbnd
    # parks (Meiji Jingu forest, Yoyogi park, Shinjuku Gyoen) for map + minimap
    parks = lvl['overview']['parks']
    for e in osm:
        if e['type'] != 'way':
            continue
        t = e.get('tags', {})
        if t.get('leisure') == 'park' or t.get('landuse') == 'forest':
            g = [list(map(r1, xz(p))) for p in e['geometry']]
            a = 0.0
            for (x0, z0), (x1, z1) in zip(g, g[1:]):
                a += x0 * z1 - x1 * z0
            if abs(a) * 0.5 < 6000 or all(z > -190 for _, z in g):
                continue
            parks.append({'name': t.get('name:en') or t.get('name') or 'park', 'points': g})
    labels = lvl['meta']['mapLabels']
    def lab(id_, label, short, kind, x, z, color, ang=0.0, shield=None):
        labels.append({'id': id_, 'label': label, 'shortLabel': short, 'kind': kind, 'x': r1(x),
                       'z': r1(z), 'angleRad': ang, 'shield': shield, 'wayId': 0.0, 'color': color,
                       'priority': 9.0})
    lab('tr_harajuku', 'Harajuku Station', 'HARAJUKU', 'station', 183, -1193, '#E2E8F0')
    lab('tr_yoyogi', 'Yoyogi Station', 'YOYOGI', 'station', 130, -2700, '#E2E8F0')
    lab('tr_shinjuku', 'Shinjuku Station', 'SHINJUKU', 'station', -40, -3450, '#E2E8F0')
    lab('lm_kabukicho', 'Kabukicho', 'KABUKICHO', 'landmark', 180, -3870, '#EA4335')
    lab('pk_meiji_jingu', 'Meiji Jingu', 'MEIJI JINGU', 'park', -250, -1700, '#34A853')
    lab('pk_gyoen', 'Shinjuku Gyoen', 'GYOEN', 'park', 850, -3150, '#34A853')
    lab('st_omotesando', 'Omotesando', 'OMOTESANDO', 'street', 560, -820, '#8AB4F8', -0.6)
    lab('st_yasukuni', 'Yasukuni-dori', 'YASUKUNI-DORI', 'street', 330, -3735, '#8AB4F8', -0.3, '302')
    lab('lm_docomo', 'Docomo Yoyogi Tower', 'DOCOMO TOWER', 'landmark', 262, -2790, '#FBBC05')

    # ---- 15. meta
    m = lvl['meta']
    m['title'] = 'Neon Scramble: Shibuya to Shinjuku'
    m['shinjukuExtension'] = {
        'source': 'OpenStreetMap via Overpass API (ODbL)', 'sectionStartS': r1(sec_a),
        'sectionEndS': r1(sec_b), 'rampStartS': r1(s_ramp0), 'rampEndS': r1(s_ramp1),
        'addedLengthM': r1(DS), 'addedBuildings': len(new_b),
        'bbox': {'minX': r1(min(allx)), 'maxX': r1(max(allx)), 'minZ': r1(min(allz)), 'maxZ': r1(max(allz))},
    }
    m['signageAllowlist'] = sorted(set(m['signageAllowlist'] + texts_street))
    m['bladeSignAllowlist'] = sorted(set(m['bladeSignAllowlist'] + texts_street))
    lvl['attribution'] = base['attribution']

    json.dump(lvl, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(f'wrote {OUT}: route {R["length"]:.0f} m, {len(wps)} waypoints, '
          f'{os.path.getsize(OUT) / 1e6:.1f} MB', file=sys.stderr)


if __name__ == '__main__':
    main()

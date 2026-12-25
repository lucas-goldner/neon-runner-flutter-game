"""Map preparation for the Hong Kong level: the harbour as a water polygon and
the canyon of facades along Kowloon's narrow streets.

* OpenStreetMap maps the sea by its coastline, not as `natural=water`. The
  Kowloon shore is stitched together here and closed far out in the harbour.
* The kit drops buildings that stand closer than 9.5 m to the track. Portland
  Street and Temple Street are only 12-15 m from wall to wall, so both sides
  would vanish: those fronts are pushed back to the kerb instead.

Map data (c) OpenStreetMap contributors, ODbL.
"""
import math

import numpy as np

import citylib
import build_level as bl


def harbour(places, proj, south):
    """Sea south of Kowloon as one `natural=water` way, west to east."""
    segs = [[(p['lat'], p['lon']) for p in e['geometry']] for e in places
            if e.get('tags', {}).get('natural') == 'coastline' and e['geometry'][0]['lat'] > 22.29
            and e['geometry'][0] != e['geometry'][-1]]
    key = lambda p: (round(p[0], 6), round(p[1], 6))
    line = next(s for s in segs if key(s[0]) == (22.299195, 114.167388))  # Ocean Terminal, northern end
    used = [line]
    while True:
        nxt = next((s for s in segs if s not in used and key(s[0]) == key(line[-1])), None)
        if nxt is None:
            break
        used.append(nxt)
        line = line + nxt[1:]
    lats = [p[0] for p in line]
    ring = line + [(lats[-1], 114.1950), (south, 114.1950), (south, 114.1500), (lats[0], 114.1500), line[0]]
    return {'type': 'way', 'id': 990001, 'tags': {'natural': 'water', 'name:en': 'Victoria Harbour'},
            'geometry': [dict(lat=a, lon=b) for a, b in ring]}


def route_of(city, osm, proj):
    bl.LAT0, bl.LON0, bl.MLAT, bl.MLON = proj.lat, proj.lon, proj.mlat, proj.mlon
    wps, rng = citylib.build_route(city, osm, proj)
    return bl.Route(wps), rng


def _area(q):
    return abs(sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q)))) / 2


def widen(osm, route, proj, keep=9.75):
    """Pushes the walls that stand in the running corridor back to its edge."""
    s = np.arange(0, route.s[-1] + .1, 2.0)
    T = np.array([[p[0], p[2], h[0], h[1]] for p, h in map(route.at, s)])
    out, moved, gone = [], 0, 0
    for e in osm:
        t = e.get('tags', {})
        if 'building' not in t or t['building'] in ('no', 'roof', 'bridge'):
            out.append(e)
            continue
        for k, ring in enumerate(citylib.rings_of(e)):
            P = np.array([proj.g(p) for p in ring])
            d = np.sqrt(((P[:, None] - T[None, :, :2]) ** 2).sum(2)).min(1)
            if d.min() > 45:
                near = False
            else:
                E = np.diff(P, axis=0)
                n = np.maximum(1, np.ceil(np.hypot(E[:, 0], E[:, 1]) / 2).astype(int))
                P = np.concatenate([P[i] + E[i] * (np.arange(m) / m)[:, None] for i, m in enumerate(n)] + [P[-1:]])
                near = np.sqrt(((P[:, None] - T[None, :, :2]) ** 2).sum(2)).min() < keep + .05
            if not near:
                if e['type'] == 'way':
                    out.append(e)
                else:
                    out.append(dict(type='way', id=e['id'] * 10 + k, tags=t, geometry=ring))
                continue
            a0 = _area(P)
            C = P[:-1].mean(0)
            i = ((T[:, :2] - C) ** 2).sum(1).argmin()
            lat = (C[0] - T[i, 0]) * -T[i, 3] + (C[1] - T[i, 1]) * T[i, 2]
            if abs(lat) < 2.5:  # stands right on the track
                gone += 1
                continue
            side = 1 if lat > 0 else -1
            # towers step back a little more than the podium they stand on, so
            # that flush walls of overlapping outlines never share a plane
            try:
                lv = float(str(t.get('building:levels', 8)).split(';')[0])
            except ValueError:
                lv = 8.0
            r = keep + (e['id'] % 7) * .09 + min(1.4, lv * .045)
            for _ in range(6):
                D = P[:, None] - T[None, :, :2]
                i = (D ** 2).sum(2).argmin(1)
                nx, nz = -T[i, 3] * side, T[i, 2] * side
                v = P - T[i, :2]
                l = v[:, 0] * nx + v[:, 1] * nz
                m = (l < r) & (np.abs(v[:, 0] * T[i, 2] + v[:, 1] * T[i, 3]) < 12)
                if not m.any():
                    break
                P[m] += (np.stack([nx, nz], 1) * (r + .02 - l)[:, None])[m]
            q = [tuple(p) for p in P[:-1]]
            q = citylib.simplify(q + q[:1], .35)
            if len(q) < 4 or _area(q) < max(50, a0 * .22):
                gone += 1
                continue
            moved += 1
            out.append(dict(type='way', id=e['id'] * 10 + k, tags=t, geometry=[
                dict(lat=proj.lat - z / proj.mlat, lon=proj.lon + x / proj.mlon) for x, z in q]))
    print(f'map: {moved} street fronts set back, {gone} dropped')
    return out


def height(t, area, u):
    """Kowloon without mapped storeys: walk-ups of 6-9 floors with pencil
    towers between them."""
    if area < 140:
        return 19 + 16 * u if u < .72 else 44 + 60 * (u - .72)
    if area < 420:
        return 22 + 26 * u if u < .6 else 46 + 80 * (u - .6)
    return 26 + 34 * u


LOW = {205701348: 9, 205701383: 9, 205701353: 9}  # two-storey arcades along Kowloon Park


def retag(osm):
    """Heights the extract does not carry."""
    for e in osm:
        if e['id'] in LOW:
            e['tags']['height'] = str(LOW[e['id']])
    return osm


def storeys(t, area, wid):
    """Same order as the kit: height tag, storeys, then the default."""
    try:
        v = float(str(t['height']).replace('m', '').split(';')[0])
        if v > 2:
            return v
    except (KeyError, ValueError):
        pass
    try:
        return float(str(t['building:levels']).split(';')[0]) * 3.4 + 1.5
    except (KeyError, ValueError):
        return height(t, area, ((int(wid) * 2654435761) % 1000) / 1000.0)


class Walls:
    """Facades as segments, to hang signs from real walls."""

    def __init__(self, osm, proj, route):
        a, b, h = [], [], []
        T = route.p[:, [0, 2]]
        for e in osm:
            t = e.get('tags', {})
            if 'building' not in t or t['building'] in ('no', 'roof', 'bridge'):
                continue
            for ring in citylib.rings_of(e):
                P = np.array([proj.g(p) for p in ring])
                if np.sqrt(((P[:, None] - T[None]) ** 2).sum(2)).min() > 60 or _area(P) < 45:
                    continue
                a.append(P[:-1])
                b.append(P[1:])
                h += [storeys(t, _area(P), e['id'])] * (len(P) - 1)
        self.a, self.b, self.h, self.rt = np.concatenate(a), np.concatenate(b), np.array(h), route

    def at(self, s, side, y=0.0, far=32.0):
        """(lateral distance, building height) of the first wall on a side."""
        p, h = self.rt.at(s)
        d = np.array([-h[1], h[0]]) * side
        A, E = self.a - np.array([p[0], p[2]]), self.b - self.a
        den = d[0] * E[:, 1] - d[1] * E[:, 0]
        ok = np.abs(den) > 1e-6
        den = np.where(ok, den, 1)
        t = (A[:, 0] * E[:, 1] - A[:, 1] * E[:, 0]) / den
        k = (A[:, 0] * d[1] - A[:, 1] * d[0]) / den
        m = ok & (t > 5) & (t < far) & (k >= 0) & (k <= 1) & (self.h > p[1] + y)
        if not m.any():
            return None
        i = np.where(m)[0][t[m].argmin()]
        return float(t[i]), float(self.h[i])


    def ahead(self, s, far=90.0):
        """Distance to the wall straight ahead of the track at s."""
        p, h = self.rt.at(s)
        d = np.array([h[0], h[1]])
        A, E = self.a - np.array([p[0], p[2]]), self.b - self.a
        den = d[0] * E[:, 1] - d[1] * E[:, 0]
        ok = np.abs(den) > 1e-6
        den = np.where(ok, den, 1)
        t, k = (A[:, 0] * E[:, 1] - A[:, 1] * E[:, 0]) / den, (A[:, 0] * d[1] - A[:, 1] * d[0]) / den
        m = ok & (t > 12) & (t < far) & (k >= 0) & (k <= 1)
        if not m.any():
            return None
        i = np.where(m)[0][t[m].argmin()]
        return float(t[i]), float(self.h[i])


def drop_under(osm, lines, proj, gap=6.0, low=7.0):
    """Leaves out buildings that would poke through a flyover."""
    pts = []
    for l in lines:
        for (ax, az), (bx, bz) in zip(l, l[1:]):
            n = max(1, int(math.hypot(bx - ax, bz - az) / 3))
            pts += [(ax + (bx - ax) * i / n, az + (bz - az) * i / n) for i in range(n + 1)]
    D = np.array(pts)
    out = []
    for e in osm:
        t = e.get('tags', {})
        if 'building' in t and t['building'] not in ('no', 'roof', 'bridge'):
            hit = False
            for ring in citylib.rings_of(e):
                P = np.array([proj.g(p) for p in ring])
                if np.abs(P.mean(0) - D.mean(0)).max() > 260:
                    continue
                E = np.diff(P, axis=0)
                n = np.maximum(1, np.ceil(np.hypot(E[:, 0], E[:, 1]) / 3).astype(int))
                Q = np.concatenate([P[i] + E[i] * (np.arange(m) / m)[:, None] for i, m in enumerate(n)])
                hit |= np.sqrt(((Q[:, None] - D[None]) ** 2).sum(2)).min() < gap
            if hit:
                continue
        out.append(e)
    return out


def named_lines(osm, proj, name, box):
    """Centrelines of one road inside a (south, west, north, east) box."""
    out = []
    for e in osm:
        t = e.get('tags', {})
        if 'highway' in t and name in ((t.get('name:en') or '') + (t.get('name') or '')):
            g = [p for p in e['geometry'] if box[0] <= p['lat'] <= box[2] and box[1] <= p['lon'] <= box[3]]
            if len(g) > 1:
                out.append(citylib.simplify([proj.g(p) for p in g], .8))
    return out

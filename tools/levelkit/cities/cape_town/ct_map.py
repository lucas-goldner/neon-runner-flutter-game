"""Cape Town: extract, working frame, route legs and placing helpers.

Working frame: metres, x = east, z = SOUTH, origin at the harbour clock tower.
Everything is read from OpenStreetMap; one thing is edited: the 600 m of port
roads and railway land between the waterfront and the Foreshore (z 350..950)
are folded into 100 m, so harbour, Long Street and mountain fit one run.
`Z(z)` gives the folded z of a real one.
Map data (c) OpenStreetMap contributors, ODbL.
"""
import copy
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..'))
import citylib  # noqa: E402

LAT0, LON0 = -33.9063, 18.4213
MLAT, MLON = 111320.0, 111320.0 * math.cos(math.radians(LAT0))
FOLD = (350.0, 950.0, 100.0)     # real z from, to -> metres left of it
CUT = FOLD[1] - FOLD[0] - FOLD[2]

BBOX = (-33.9335, 18.4040, -33.9005, 18.4365)
EXTRA = '''  way["man_made"]({b});
  node["man_made"]({b});
  node["historic"]({b});
  way["historic"]({b});
  way["place"="square"]({b});
  node["tourism"]({b});
  way["tourism"]({b});
  way["highway"="steps"]({b});
  way["highway"~"^(construction|proposed)$"]({b});
  way["highway"="pedestrian"]["area"="yes"]({b});
  way["leisure"="marina"]({b});
  way["waterway"]({b});
  node["natural"~"^(tree|peak)$"]({b});
);
out geom;'''.replace('{b}', ','.join(f'{v:.5f}' for v in BBOX))
QUERY = citylib.standard_query(BBOX).replace(');\nout geom;', EXTRA)
_fetch = citylib.fetch


def Z(z):
    a, b, left = FOLD
    return z if z <= a else (z - CUT if z >= b else a + (z - a) * left / (b - a))


def W(x, z):
    """Folded working frame -> (lat, lon)."""
    return LAT0 - z / MLAT, LON0 + x / MLON


def _points(e):
    if e.get('geometry'):
        return e['geometry']
    return [p for m in e.get('members', []) for p in (m.get('geometry') or []) if p]


def load():
    """The extract, folded; what lies wholly inside the fold is left out."""
    out = []
    for e in copy.deepcopy(_fetch(HERE, 'osm', QUERY)):
        pts = [e] if e['type'] == 'node' else [p for p in _points(e) if p]
        zs = [-(p['lat'] - LAT0) * MLAT for p in pts if 'lat' in p]
        if not zs:
            continue
        t = e.get('tags', {})
        inside = [FOLD[0] < z < FOLD[1] for z in zs]
        if any(inside) and ('building' in t or t.get('man_made') or t.get('natural') == 'water') or all(inside):
            continue
        for p in pts:
            if 'lat' in p:
                p['lat'] = LAT0 - Z(-(p['lat'] - LAT0) * MLAT) / MLAT
        out.append(e)
    return out


START = (36, -58)


def jetty():
    """Invented: a jetty under the first strides, just off the mapped quay."""
    dx, dz = .428, .904
    pts = [(START[0] + dx * f - dz * n, START[1] + dz * f + dx * n) for f, n in ((-30, -15), (-30, 15), (26, 15), (26, -15), (-30, -15))]
    return dict(type='way', id=9000001, tags={'man_made': 'pier'}, geometry=[dict(zip(('lat', 'lon'), W(*p))) for p in pts])


OSM = load() + [jetty()]
citylib.fetch = lambda d, name, q, tries=8: OSM

ORIGIN = W(*START)


def leg(name, local, pts, **k):
    return dict(name=name, local=local, mode='line', via=[W(*p) for p in pts], **k)


LEGS = [
    leg('Alfred Basin', 'Swing Bridge', [(36, -58), (54, -20), (65, 14), (79, 62), (87, 120), (95, 165), (104, 215), (113, 265), (127, 310), (138, 345)], mix=['gauntlet', 'slide']),
    leg('Container Yard', 'Duncan Dock', [(138, 345), (160, 420), (205, 480), (262, 528)], mix=['yard', 'gauntlet']),
    leg('Unfinished Freeway', 'Foreshore', [(262, 528), (318, 580), (348, 650), (325, 728), (279, 781)], height=9, deck='concrete', ramp=130, mix=['gauntlet', 'slide']),
    leg('Bead Bridge', 'The missing half', [(279, 781), (223, 838), (165, 900)], height=9, deck='bridge', mix=['slide', 'rail']),
    leg('Long Street', 'Langstraat', [(165, 900), (122, 945), (54, 1020), (-12, 1093), (-98, 1188), (-154, 1249)], deck='bridge', ramp=132, mix=['traffic', 'gauntlet', 'combo']),
    leg('Greenmarket Square', 'Groentemarkplein', [(-154, 1249), (-93, 1303), (-31, 1359), (23, 1407)], mix=['slide', 'gauntlet']),
    leg('Adderley Street', 'Heerengracht', [(23, 1407), (-45, 1487), (-113, 1568)], mix=['gauntlet', 'traffic']),
    leg("Company's Garden", 'Kompanjiestuin', [(-113, 1568), (-160, 1619), (-223, 1692), (-290, 1632), (-354, 1573)], mix=['slide', 'gauntlet']),
    leg('Leeuwen Street', 'Carnival Mile', [(-354, 1573), (-406, 1526), (-466, 1473), (-533, 1412), (-593, 1359)], mix=['yard', 'gauntlet']),
    leg('Bo-Kaap', 'Upper Leeuwen Street', [(-593, 1359), (-682, 1278), (-721, 1242), (-775, 1180), (-800, 1110), (-802, 1020)], height=12, deck='stone_arch', ramp=330, mix=['gauntlet', 'slide']),
    leg('Signal Hill', 'Seinheuwel', [(-802, 1020), (-790, 940), (-750, 885), (-700, 868), (-662, 896), (-645, 950), (-626, 1003)], height=20, deck='stone_arch', ramp=215, mix=['gauntlet', 'slide']),
]


def route(theme):
    """Waypoints, leg ranges and a sampler for the finished track."""
    wps, rng = citylib.build_route(dict(legs=LEGS, theme=theme), OSM, citylib.Proj(*ORIGIN))
    return Track(wps, rng)


class Track:
    """Places things along the track, in the folded working frame."""

    def __init__(self, wps, rng):
        self.rt = citylib.bl.Route(wps)
        self.rng, self.len = rng, wps[-1]['s']
        k = MLON / citylib.Proj(*ORIGIN).mlon
        self.k = k

    def at(self, s, lat=0.0, fwd=0.0):
        """(x, z) at distance s, `lat` metres to the right, `fwd` ahead."""
        p, h = self.rt.at(s)
        return (float(p[0] - h[1] * lat + h[0] * fwd) * self.k + START[0], float(p[2] + h[0] * lat + h[1] * fwd) + START[1])

    def y(self, s):
        return float(self.rt.at(s)[0][1])

    def head(self, s):
        """Running direction as a yaw in degrees (0 = south, 90 = east)."""
        h = self.rt.at(s)[1]
        return math.degrees(math.atan2(h[0], h[1]))

    def where(self, x, z, s0=0, s1=None):
        """Distance along the track nearest to (x, z)."""
        return float(self.rt.project((x - START[0]) / self.k, z - START[1], s0, s1 or self.len))

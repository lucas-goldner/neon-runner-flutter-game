"""DUBAI: gold souk under timber lattice -> golden ramp between glass towers ->
metro viaduct through the Ring of Tomorrow, a golden shell station and the
Mirror Gate -> glass sky bridge between twin towers -> palm boulevard -> over
the mall roof with its vertiport and gardens -> terrace above the fountain
lake, facing the tallest tower in the world.

Files: dxb_route.py (frame, legs), dxb_base.py (part helpers), dxb_places.py
(landmarks), dxb_fleet.py (vehicles, hazards), city.py (placing, look).
Map data (c) OpenStreetMap contributors, ODbL.
"""
import math
import os
import random
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, DIR)
import dxb_fleet as f  # noqa: E402
import dxb_places as p  # noqa: E402
import dxb_route as r  # noqa: E402
from dxb_base import AMBER, DARK, GOLD, INDIGO, MAGENTA, PALETTE, PEARL, SAND, TURQ, WARM, beam, box, poly, ramp, text, turn  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402

citylib, bl, W = r.citylib, r.bl, r.W
OSM = citylib.fetch(DIR, 'osm', citylib.standard_query(r.BBOX))
THEME = dict(
    deck='concrete', facade=dict(tower='#8FA9DC', mid='#A9A2B4', low='#D6B78C'), facade_style=dict(low='modern', mid='modern', tower='modern'),
    window='#FFDFA6', tree='#5E7A46', sign_spacing=10, ped_rails=False,
    look=dict(zenith='#0B0A33', middle='#2A1A66', horizon='#D2603A', glow='#FF4F8A', glow_power=.7, orb='#E8743A', orb_size=.085, orb_height=.17, stars=.8, clouds=.14,
              cloud_lit='#C8587E', cloud_dark='#1B1244', key='#FFD9B8', key_power=1.15, ambient=[1.08, .96, 1.08], neon=['#FFE0A0', TURQ, MAGENTA], lamp='#FFD8A0', trim=.62, media=.42,
              wetness=.32, haze=.22, saturation=1.12, weather='dust', fall_color='#FFD9A0', ground='#8A6E54', street='#26283A', pavement='#7A6858', roof='#5E4E66'))

WPS, RNG = citylib.build_route(dict(legs=r.LEGS, theme=THEME), OSM, r.PROJ)
RT = bl.Route(WPS)
LEN = WPS[-1]['s']
SX, SZ = r.START


def at(s, lat=0.0, fwd=0.0):
    """Design position at route distance s, `lat` metres to the right."""
    q, h = RT.at(s)
    return (float(q[0] + SX - h[1] * lat + h[0] * fwd), float(q[2] + SZ + h[0] * lat + h[1] * fwd))


def yy(s):
    return float(RT.at(s)[0][1])


def head(s):
    """Route heading as a landmark yaw (degrees, 0 = south, 90 = east)."""
    h = RT.at(s)[1]
    return math.degrees(math.atan2(h[0], h[1]))


def where(x, z):
    return float(RT.project(x - SX, z - SZ, 0, LEN))


compass = lambda h: math.degrees(math.atan2(h[0], h[1]))

# ------------------------------------------------------------- OSM clean-up
MALL = 18195959
# office blocks between Al Sukook Street and the great tower are left
# out, a hotel is lowered: the tower stays in sight from the first metre
SKIP = {257454669, 182071958, 257454664, MALL, 47515674, 906557185, 1330380402, 1330380403, 1330380425, 1330380432, 723557999}
HEIGHTS = {14521174: 20, 47516516: 18, 382072008: 14, 382072013: 16, 126601134: 18, 1715611: 15}
TALL = {}                                      # OSM height by building, for the crowns
TWIN_XZ = r.GAP
LAKE_EAST = [(286, 132), (318, 150), (352, 150), (392, 158), (432, 186), (462, 226), (474, 262), (462, 300), (428, 322), (392, 300), (352, 262), (320, 232), (290, 196)]
# the souk promenade south of the terrace becomes open water
LAKE_SOUTH = [(136, 246), (226, 196), (292, 232), (342, 242), (432, 316), (462, 296), (476, 322), (440, 346), (372, 326), (318, 318), (278, 292), (196, 326), (150, 330)]
SEA = [(-828, -1050), (-792, -1050), (-792, 330), (-828, 330)]
_build_route = citylib.build_route
_id = [91_000_000_000]


def way(pts, **tags):
    _id[0] += 1
    ring = [dict(zip(('lat', 'lon'), W(x, z))) for x, z in pts]
    return dict(type='way', id=_id[0], tags=tags, geometry=ring + ring[:1])


def _prepare(city, osm, proj):
    """Kit hook: the mall as one low roof with the lake let into it, desert
    instead of motorway lawns, the sea at the western edge."""
    ref = citylib.Proj(*r.REF)
    for e in osm:
        t = e.get('tags', {})
        green = t.get('leisure') in ('park', 'garden') or t.get('landuse') in ('forest', 'grass') or t.get('natural') == 'wood'
        if green and e.get('geometry'):
            q = [ref.g(v) for v in e['geometry'] if v]
            if t.get('landuse') in ('grass', 'forest') or sum(v[0] for v in q) / len(q) < 330 and sum(v[1] for v in q) / len(q) < -280:
                for key in ('leisure', 'landuse', 'natural'):
                    t.pop(key, None)
        if 'name' in t and not t['name'].isascii():  # the game fonts are Latin only
            t['name'] = t.get('name:en', '')
        if e['id'] in HEIGHTS:
            t['height'] = str(HEIGHTS[e['id']])
        if e['id'] == MALL and e['type'] == 'relation':
            big = max((Polygon([ref.g(q) for q in ring]).buffer(0) for ring in citylib.rings_of(e)), key=lambda g: g.area)
            g = big.simplify(2.5).difference(Polygon(LAKE_EAST).buffer(7))
            for q in getattr(g, 'geoms', [g]):
                if q.area > 300:
                    osm.append(way(list(q.exterior.coords)[:-1], building='retail', height=str(r.ROOF - 1.7)))
    osm += [way(LAKE_EAST, natural='water'), way(LAKE_SOUTH, natural='water'), way(SEA, natural='water')]
    osm += infill(osm, ref)
    return _build_route(city, osm, proj)


def infill(osm, ref):
    """Invented mid-rise blocks on empty plots along the line, clear of roads,
    water, real buildings and the sight line to the great tower."""
    from shapely.geometry import LineString, MultiPolygon, Point
    from shapely.ops import unary_union
    from shapely.strtree import STRtree
    used = []
    for e in osm:
        t = e.get('tags', {})
        if 'building' in t and e['id'] not in SKIP or t.get('natural') == 'water' or t.get('leisure') == 'park':
            used += [Polygon([ref.g(v) for v in ring]).buffer(9) for ring in citylib.rings_of(e) if len(ring) >= 4]
        elif t.get('highway') in ('motorway', 'motorway_link', 'trunk', 'primary', 'secondary', 'tertiary', 'residential', 'trunk_link', 'primary_link') and e.get('geometry'):
            used.append(LineString([ref.g(v) for v in e['geometry']]).buffer(15 if 'motorway' in t['highway'] else 10))
    track = LineString([at(s) for s in range(0, int(LEN), 10)])
    used += [track.buffer(15), Point(*r.SPIRE).buffer(150), Point(TWIN_XZ).buffer(75), Polygon([(-420, -640), (-240, -900), (30, -140), (-150, -120)]),
             Polygon([(520, -1920), (470, -1960), (-90, -60), (60, -20)]), Polygon([(130, 60), (330, 100), (500, 300), (300, 330), (130, 340)])]
    tree, new, q = STRtree(used), [], random.Random(5)
    spots = [(s, e * d) for s in range(20, int(LEN) - 160, 13) for e in (-1, 1) for d in (30, 46, 62, 80, 98, 114, 150, 190)]
    q.shuffle(spots)
    for s, lat in spots:
        if len(new) >= 46:
            break
        x, z = at(s, lat)
        w, d, a = q.uniform(17, 26), q.uniform(17, 30), math.radians(head(s))
        P = [(x + math.cos(a) * i * w / 2 + math.sin(a) * j * d / 2, z - math.sin(a) * i * w / 2 + math.cos(a) * j * d / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        g = Polygon(P)
        if any(used[i].intersects(g) for i in tree.query(g)) or any(math.dist((x, z), c) < 36 for c, _ in new):
            continue
        h = q.choice([78, 92, 110, 135] if abs(lat) > 118 else [26, 34, 42, 58, 74, 96] if abs(lat) > 40 else [18, 24, 32, 44])
        new.append(((x, z), way(P, building='yes', height=str(h))))
    return [w for _, w in new]


def default_height(tags, area, u, x, z):
    x, z = x + SX, z + SZ
    if area < 420:
        return 7 + u * 5
    if z > 300 and x > 60:                      # Old Town stays low
        return 16 + u * 12
    if abs(x) < 260 and -140 < z < 200:         # pavilions at the foot of the tower
        return 8
    return 34 + u * 74 if area < 2600 else 22 + u * 34


# ------------------------------------------------------------------ dressing
S0, S1 = 92.0, 324.0                            # the souk
RING_S = 838.0
SHELL_S = 984.0
GATE_S = where(-190, -1002)
TWIN_S = where(*r.GAP)
PORT_S = 2632.0
OASIS_S = 2822.0
rng = random.Random(8)


def street():
    """Wind towers and palms where the souk opens, then blades of light up the ramp."""
    o = []
    for s, lat, h in ((62, 17, 17), (346, -15.5, 17), (372, 15, 14), (398, -16.5, 15), (430, 16, 18), (442, -15, 14), (120, 17.5, 19), (160, -17.5, 18), (210, 17.5, 20), (262, -17.5, 19), (300, 17.5, 18)):
        x, z = at(s, lat)
        o += p.wind_tower(x, z, h, round(head(s) + 90, 1), [TURQ, MAGENTA, GOLD][int(s) % 3])
    for i, s in enumerate((14, 34, 56, 78, 340, 356, 374, 392, 410, 428, 446)):
        for e in (-1, 1):
            if e < 0 and s < 80:                 # the great tower stands here, 18 degrees to the left
                continue
            x, z = at(s, 10.6 * e)
            o += p.palm(x, 0, z, 9.0 + (i % 3) * .9, (i * .31 + (e > 0) * .17) % 1)
    s = 474.0
    while s < RING_S - 34:
        for e in (-1, 1):
            x, z = at(s, 8.6 * e)
            o += p.falcon_fin(x, yy(s) - .3, z, head(s) + (180 if e < 0 else 0), 6.6, ramp([GOLD, AMBER, MAGENTA, TURQ], (s - 474) / 330))
        s += 17
    return o


def highway():
    """Streaks of traffic on Sheikh Zayed Road, the rest of the metro line."""
    o = []
    line = [(-190, -1002), (-134, -1118), (-1, -1344), (109, -1525), (330, -1878)]
    n = r.unit(line[0], line[-1])
    side = (n[1], -n[0])                         # towards the north-west
    side = side if side[0] < 0 else (-side[0], -side[1])
    P = [(-560, -470), (-420, -676), (-300, -860)] + [(-190, -1040), (-1, -1344), (109, -1525), (330, -1878)]
    lanes = [(33, PEARL, '#FFF0CC'), (37.5, PEARL, '#FFE2A6'), (42, PEARL, '#FFF0CC'), (70, '#FF5A3A', '#FF2A1E'), (74.5, '#FF5A3A', '#FF3A1E'), (79, '#FF5A3A', '#FF2A1E')]
    for d, c, g in lanes:
        Q = [(x + side[0] * d, z + side[1] * d) for x, z in P]
        for a, b in zip(Q, Q[1:]):
            L = math.dist(a, b)
            k = max(1, int(L // 95))
            for i in range(k):
                t0, t1 = (i + rng.uniform(0, .25)) / k, (i + rng.uniform(.6, 1)) / k
                h = rng.choice([.6, .8, 1.1])
                o.append(beam((a[0] + (b[0] - a[0]) * t0, h, a[1] + (b[1] - a[1]) * t0), (a[0] + (b[0] - a[0]) * t1, h, a[1] + (b[1] - a[1]) * t1), .3, c, g, 2.0))
    o += p.deck_run([(520, -2182), (315, -1855), (109, -1525), (84, -1486)])
    o += p.deck_run([(-392, -588), (-451, -514), (-525, -424), (-593, -345), (-681, -213), (-760, -95)])
    for i, (x, z, a) in enumerate(((210, -1686, compass(r.unit(r.LINE[0], (330, -1878)))), (-560, -385, compass(r.unit((-525, -424), (-593, -345)))))):
        for c in range(3):
            q = (x + math.sin(math.radians(a)) * 14.6 * c, z + math.cos(math.radians(a)) * 14.6 * c)
            o += turn([b for b in f.metro() if 'repeat' not in b], q[0], 11.3, q[1], round(a, 1))
    return o


def skyline():
    """Crowns on real towers along the viaduct (shapes invented)."""
    o = []
    for x, z, h, kind, w, t, c, yaw in ((-109, -1436, 245, 'needle', 26, 88, TURQ, 32), (99, -1413, 231, 'hoop', 26, 30, GOLD, 32), (80, -1368, 221, 'pyramid', 24, 34, AMBER, 32), (57, -1330, 221, 'pyramid', 24, 34, AMBER, 32),
                                        (-241, -1209, 200, 'fins', 34, 34, MAGENTA, 32), (-183, -1314, 205, 'dome', 26, 34, GOLD, 32), (168, -1526, 245, 'needle', 26, 60, PEARL, 32), (-3, -1607, 198, 'hoop', 26, 34, TURQ, 32),
                                        (224, -1613, 245, 'needle', 24, 88, GOLD, 32), (277, -1689, 245, 'pyramid', 26, 96, GOLD, 32), (-163, -1349, 82, 'dome', 24, 24, TURQ, 32), (-309, -180, 245, 'fins', 30, 26, TURQ, 20),
                                        (-333, -1083, 148, 'fins', 30, 26, GOLD, 32), (-210, -1281, 125, 'hoop', 24, 24, MAGENTA, 32)):
        o += turn(p.topper(kind, w, t, c), x, h, z, yaw)
    return o


def boulevard():
    """Date palms strung with light, coffee stalls."""
    o = []
    a, b = TWIN_S + 78, RNG[5][0] + 96
    s, i = a, 0
    while s < b:
        y = yy(s)
        for e in (-1, 1):
            x, z = at(s, 10.8 * e)
            o += p.palm(x, 0, z, max(9.6, y + 8.6) + (i % 3) * .7, (i * .29 + (e > 0) * .43) % 1)
        s += 17
        i += 1
    for k, (s, e, name, c) in enumerate(((2098, 1, 'KARAK', AMBER), (2126, -1, 'QAHWA', TURQ), (2168, 1, 'TAMR', GOLD), (2214, -1, 'LUQAIMAT', MAGENTA))):
        x, z = at(s, 11.4 * e)
        q = [box(0, 0, 0, 5.2, 2.9, 2.6, '#3A2A44', c, .4), box(0, 1.1, 1.33, 4.6, 1.3, .1, '#FFE6B0', WARM, 1.3), box(0, 2.9, .5, 5.8, .22, 3.8, PEARL, c, 1.4), box(0, .85, 1.7, 4.8, .14, .7, SAND, GOLD, .9),
             box(0, 3.2, 1.2, 5.2, 1.5, .2, DARK, '#2A2050', .5)] + text(name, 0, 3.45, 1.45, .95 if len(name) < 7 else .72, PEARL, 2.4, yaw=0)
        o += turn(q, x, 0, z, round(head(s) + (-90 if e > 0 else 90), 1))
    return o


def rooftop():
    """Skylight domes, garden beds and lanterns on the mall roof."""
    o = []
    y0 = r.ROOF - 1.7
    for s, lat, q, c in ((2540, 30, 8, TURQ), (2560, -26, 9, GOLD), (2708, -27, 10, MAGENTA), (2722, 29, 9, TURQ), (2762, -44, 13, GOLD), (2776, 46, 12, AMBER), (2892, -30, 11, TURQ), (2900, 30, 9, GOLD), (2950, -46, 14, MAGENTA), (2962, 34, 10, TURQ),
                         (3030, -28, 10, GOLD), (3092, -26, 9, TURQ), (3150, 40, 14, AMBER)):
        x, z = at(s, lat)
        o += p.skylight(x, y0, z, q, c)
    s, i = 2866.0, 0
    while s < 3395:
        for e in (-1, 1):
            if e > 0 and s > 3180:               # inner side of the bend: open view of the tower
                continue
            x, z = at(s, 10.9 * e)
            o += p.palm(x, y0, z, 8.8 + (i % 3) * .8, (i * .37 + (e > 0) * .23) % 1)
        for e in (-1, 1):
            x, z = at(s + 10, 8.6 * e)
            o.append(box(x, y0, z, 1.6, 2.4, 11, SAND, [TURQ, MAGENTA, GOLD][i % 3], .5, yaw=round(head(s + 10), 1)))
        s += 20
        i += 1
    for k, s in enumerate(range(2480, 3400, 46)):  # light rails laid out on the roof
        for e in (-1, 1):
            for m, c in enumerate((TURQ, MAGENTA)):
                x, z = at(s, e * (17 + 7 * m))
                if 2590 < s < 2680 or e > 0 and s > 3180 and m:
                    continue
                o.append(box(x, y0, z, .5, .35, 30, PEARL, c, 1.7, yaw=round(head(s), 1)))
    for s in (3205, 3250, 3295, 3340):           # low lamps instead of palms
        x, z = at(s, 10.5)
        o += p.lantern(x, y0 + 2.6, z, 1.5, [GOLD, TURQ, AMBER, MAGENTA][int(s) % 4], 1.6)
    return o


def lagoon():
    """A film of turquoise light on the lake (the game tints water with the
    horizon, and an amber horizon makes it look like mud)."""
    from shapely.ops import unary_union
    ref = citylib.Proj(*r.REF)
    real = [Polygon([ref.g(q) for q in ring]).buffer(0) for e in OSM if e['id'] == 175110538 for ring in citylib.rings_of(e)]
    g = unary_union([q.buffer(.5) for q in real + [Polygon(LAKE_EAST), Polygon(LAKE_SOUTH)]])
    g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area).simplify(3.0)
    pts = [(round(x, 1), round(z, 1)) for x, z in list(g.exterior.coords)[:-1]]
    return [dict(p.prism(pts, .1, .2, '#0B5680', '#10AEC4', .25), alpha=.5)]


def lake():
    """The fountain: crowns and cups in the basin, waves of jets either side
    of the view, boats."""
    fx, fz = r.FIN
    V, N = r.VIEW, (-r.VIEW[1], r.VIEW[0])
    P = lambda d, q: (fx + V[0] * d + N[0] * q, fz + V[1] * d + N[1] * q)
    items = []
    for d, q, k, rr, n, h, c in ((128, -44, 'crown', 11, 14, 26, GOLD), (128, 40, 'crown', 11, 14, 26, TURQ), (206, -62, 'crown', 14, 16, 44, MAGENTA), (196, 52, 'crown', 14, 16, 44, AMBER), (70, -34, 'cup', 9, 12, 13, TURQ), (74, 30, 'cup', 9, 12, 13, GOLD),
                                 (268, -34, 'crown', 15, 14, 60, PEARL)):
        x, z = P(d, q)
        items.append((k, x, z, rr, n, h, c))
    o = lagoon() + p.fountains(items)
    for e in (-1, 1):
        o += p.wave_line([P(26 + 9 * i, e * (17 + 1.3 * i)) for i in range(14)], 17, [AMBER, GOLD, PEARL, TURQ], .2 + (e > 0) * .5)
        o += p.wave_line([P(150 + 7 * i * .6, e * (8 + 7 * i)) for i in range(8)], 34, [PEARL, TURQ, INDIGO], .3, .8)
    for d, q, a, c in ((44, -52, 40, AMBER), (100, 72, 200, TURQ), (160, -96, 100, MAGENTA), (40, 60, 300, GOLD)):
        x, z = P(d, q)
        o += p.abra(x, z, a, c)
    return o


# ---------------------------------------------------------------- landmarks
world = dict(at=W(0, 0), label=False, keep_buildings=True)
VY = compass(r.VIEW)
LANDMARKS = [
    dict(id='spire', name='The Spire', at=W(*r.SPIRE), parts=p.spire()),
    dict(id='ring', name='Ring of Tomorrow', along=RING_S, parts=p.ring()),
    dict(id='shell', name='Golden Shell', along=SHELL_S, on_deck=True, parts=p.shell(46, 'FINANCIAL CENTRE')),
    dict(id='mirror', name='Mirror Gate', along=GATE_S, on_deck=True, parts=p.mirror_gate()),
    dict(id='twins', name='Sky Twins', at=W(*r.GAP), y=r.SKY, yaw=compass(r.THROUGH), parts=p.twins()),
    dict(id='port', name='Vertiport One', along=PORT_S, on_deck=True, keep_buildings=True, parts=p.vertiport()),
    dict(id='sail', name='The Sail', at=W(-1214, -224), yaw=20, parts=p.sail()),
    dict(id='oasis', name='The Oasis', along=OASIS_S, on_deck=True, keep_buildings=True, parts=p.oasis()),
    dict(id='gate_a', name='Gold Souk', along=S0, parts=p.souk_gate('SOUK AL DHAHAB')),
    dict(id='gate_b', name='Souk gate', label=False, along=S1, parts=p.souk_gate('MARHABA')),
    dict(id='twist_a', name='Twisted Tower', label=False, at=W(-590, -699), yaw=20, parts=p.twisted(302, 26, 95, [AMBER, MAGENTA, INDIGO, TURQ])),
    dict(id='twist_b', name='Ribbon Tower', label=False, at=W(-756, -414), yaw=0, parts=p.twisted(323, 27, -120, [GOLD, AMBER, MAGENTA, PEARL], sides=3)),
    dict(id='twist_c', name='Dune Tower', label=False, at=W(-250, 108), yaw=10, parts=p.twisted(290, 24, 110, [TURQ, INDIGO, MAGENTA, GOLD])),
    dict(id='station', name='Lake Station', label=False, at=W(*r.STATION), y=r.DECK - .8, yaw=compass(r.unit((-450, -514), (-525, -424))), parts=p.shell(46)),
    dict(id='souk', name='Souk', parts=p.souk(at, head, S0 + 1.6, S1 - 1.6), **world),
    dict(id='street', name='Street', parts=street(), **world),
    dict(id='highway', name='Highway', parts=highway(), **world),
    dict(id='skyline', name='Crowns', parts=skyline(), **world),
    dict(id='tube', name='Glass bridge', parts=p.glass_tube(at, yy, TWIN_S - 112, TWIN_S + 36), **world),
    dict(id='boulevard', name='Boulevard', parts=boulevard(), **world),
    dict(id='rooftop', name='Roof', parts=rooftop(), **world),
    dict(id='lake', name='Fountains', parts=lake(), **world),
]
for _i, (_s, _a, _b) in enumerate(((2072, GOLD, TURQ), (2142, MAGENTA, GOLD), (2200, TURQ, PEARL), (2262, GOLD, MAGENTA))):
    LANDMARKS.append(dict(id=f'light_{_i}', name='Light arch', label=False, along=_s, parts=p.boulevard_arch(_a, _b)))

CITY = dict(
    id='dubai', name='Dubai', country='United Arab Emirates', subtitle='Gold Souk → Sheikh Zayed Road → Fountain Lake',
    blurb='Under gold lanterns, through a ring of glowing script and over the metro line, all the way to a tower that climbs out of the picture.',
    origin=r.ORIGIN, bbox=r.BBOX, accent=GOLD, palette=PALETTE, legs=r.LEGS,
    finale=dict(name='The Spire', callout='THE SPIRE IGNITED!', hud_title='DUBAI IGNITED', colors=[GOLD, TURQ, MAGENTA, PEARL, AMBER, INDIGO]),
    landmarks=LANDMARKS,
    vehicles=[
        dict(type='CreamTaxi', size=[1.9, 1.8, 4.8], weight=4, parts=f.taxi()),
        dict(type='WedgeSupercar', size=[1.98, 1.3, 4.8], weight=3, parts=f.supercar()),
        dict(type='DesertOffroader', size=[2.06, 2.55, 5.0], weight=3, parts=f.offroader()),
        dict(type='PatrolHypercar', size=[1.98, 1.4, 4.8], weight=1.5, parts=f.police()),
        dict(type='SkyTaxi', size=[2.5, 2.1, 5.2], weight=2.5, parts=f.sky_taxi()),
    ],
    carriage=dict(type='DriverlessMetro', length=14.0, height=3.2, parts=f.metro()),
    roller=dict(name='GIANT PEARL', radius=1.2, parts=f.pearl()),
    swinger=dict(name='GOLD LANTERN', radius=1.4, parts=f.fanous()),
    hurdle=dict(name='GOLD BARS', parts=f.bars()),
    signs=['MARHABA', 'KARAK CHAI', 'QAHWA', 'SOUK AL DHAHAB', 'LUQAIMAT', 'SHAWARMA', 'YALLA YALLA', 'OUD & AMBER', 'HABIBI CAFE', 'DATES 24H', 'MACHBOOS', 'LEVEL 163', 'SKY MAJLIS', 'GOLD RATE UP', 'PEARL DIVERS',
           'AHLAN'],
    road_signs=[
        dict(s=64, title='SOUK AL DHAHAB', sub=['↑ Gold & more gold', '→ Sheikh Zayed Rd']),
        dict(s=420, title='SHEIKH ZAYED RD', sub=['↑ Tomorrow', '← Yesterday'], shield='E11'),
        dict(s=2090, title='DOWNTOWN', sub=['↑ Fountain Lake', '→ The Spire']),
    ],
    theme=THEME, skip_buildings=sorted(SKIP), default_height=default_height, street_walls=True, max_buildings=1500, skyline_min=70, seed=971,
    tree_clear=[(W(380, 250), 130), (W(90, 150), 150)],
)
citylib.build_route = _prepare

if __name__ == '__main__':
    citylib.run(CITY, __file__)

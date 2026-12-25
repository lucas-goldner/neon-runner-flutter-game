"""SYDNEY: funfair midway -> out through the laughing face -> corkscrew round
the north-east pylon -> Harbour Bridge under the steel arch -> down into The
Rocks -> viaduct over the ferries at Circular Quay -> light jetty in Sydney
Cove -> terrace facing the Opera House.

Files: syd_route.py (frame, legs), syd_parts.py (models), city.py (placing).
Street, pylon, wharf and podium positions come from the OpenStreetMap extract.
Map data (c) OpenStreetMap contributors, ODbL.
"""
import math
import os
import random
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, DIR)
import syd_parts as m  # noqa: E402
import syd_route as r  # noqa: E402
from syd_parts import AQUA, BLUE, CORAL, GOLD, PINK, WHITE, WARM, ball, beam, box, cyl, ramp, rep  # noqa: E402

citylib, bl, W = r.citylib, r.bl, r.W
OSM = citylib.fetch(DIR, 'osm', citylib.standard_query(r.BBOX))
THEME = dict(
    deck='steel', facade=dict(tower='#86A3CC', mid='#C9A189', low='#DDB383'), facade_style=dict(low='classic', mid='modern', tower='modern'),
    window='#FFD9A0', tree='#2E7A58', sign_spacing=8, ped_rails=True,
    look=dict(zenith='#050F3C', middle='#1A4A9E', horizon='#DB6868', glow='#FF7E5E', glow_power=.55, orb='#FFF6E4', orb_size=.034, orb_height=.42, stars=.55, clouds=.2,
              cloud_lit='#D8788C', cloud_dark='#16245C', key='#CFE2FF', key_power=1.2, ambient=[.95, 1.0, 1.14], neon=[AQUA, CORAL, BLUE], lamp='#FFD8A6', trim=.4, media=.12,
              wetness=.2, haze=.32, saturation=1.1, weather='clear'))

WPS, RNG = citylib.build_route(dict(legs=r.LEGS, theme=THEME), OSM, r.PROJ)
RT = bl.Route(WPS)
LEN = WPS[-1]['s']
SX, SZ = r.START


def at(s, lat=0.0, fwd=0.0):
    """Design position at route distance s, `lat` metres to the right."""
    p, h = RT.at(s)
    return (float(p[0] + SX - h[1] * lat + h[0] * fwd), float(p[2] + SZ + h[0] * lat + h[1] * fwd))


def yy(s):
    return float(RT.at(s)[0][1])


def head(s):
    """Route heading as a landmark yaw (degrees, 0 = south, 90 = east)."""
    h = RT.at(s)[1]
    return math.degrees(math.atan2(h[0], h[1]))


def where(x, z):
    return float(RT.project(x - SX, z - SZ, 0, LEN))


def compass(h):
    return math.degrees(math.atan2(h[0], h[1]))


# ------------------------------------------------------------- OSM clean-up
# show halls beside the midway give way to the rides
RIDES = {117759130, 117759126, 117759128, 117759132, 117759134, 117759135, 117759136, 1272183852, 19079962, 1383490225, 1383490191, 1192861895, 1281873035, 47573827,
         156584774, 382401361}
HEIGHTS = {312373859: 216, 544269333: 205, 387782063: 18, 335687130: 92, 328169331: 138, 335697864: 142}
FACADE = 10.2
_build_route = citylib.build_route


def _prepare(city, osm, proj):
    """Kit hook: real tower heights, and narrow streets of The Rocks opened to
    the width the track needs (walls moved, not removed)."""
    wps, rng = _build_route(city, osm, proj)
    s0, s1 = rng[4][0] + 190, rng[5][1] - 30
    for e in osm:
        t = e.get('tags', {})
        if 'building' not in t:
            continue
        if e['id'] in HEIGHTS:
            t['height'] = str(HEIGHTS[e['id']])
        geo = [e['geometry']] if e.get('geometry') else [g['geometry'] for g in e.get('members', []) if g.get('geometry')]
        pts = [p for g in geo for p in g if p]
        if not pts or min(math.dist(proj.g(p), q) for p in pts for q in PROBE) > 60:
            continue
        loc = []
        for p in pts:
            x, z = proj.g(p)
            s = RT.project(x, z, s0 - 30, s1 + 30)
            c, h = RT.at(s)
            loc.append((s, -(x - c[0]) * h[1] + (z - c[2]) * h[0]))
        near = [q for q in loc if s0 < q[0] < s1 and abs(q[1]) < 45]
        if not near:
            continue
        mean = sum(q[1] for q in near) / len(near)
        if abs(mean) < 4.5:
            continue
        side = 1 if mean > 0 else -1
        for p, (s, lat) in zip(pts, loc):
            if s0 < s < s1 and lat * side < FACADE:
                w = RT.place(s, side * FACADE, 0)
                p['lat'], p['lon'] = W(w[0] + SX, w[2] + SZ)
    return wps, rng


PROBE = [(float(RT.at(s)[0][0]), float(RT.at(s)[0][2])) for s in range(int(RNG[4][0]) + 180, int(RNG[5][1]), 25)]


def default_height(tags, area, u, x, z):
    z += SZ
    if z > 1625:
        return 62 + u * 75 if area > 1500 else (30 + u * 46 if area > 300 else 14 + u * 16)
    if z > 700:                         # The Rocks and the wharves stay low
        return 11 + u * 7 if area > 500 else 8 + u * 6
    return 24 + u * 22 if area > 900 else (12 + u * 10 if area > 250 else 7 + u * 5)


# ------------------------------------------------------------------ dressing
GATE_S = where(*r.GATE)


def midway():
    """Stalls, bulbs, trains in the sidings and figs along the funfair."""
    o = []
    cols = [CORAL, AQUA, GOLD, PINK, BLUE]
    names = {1: 'HOT CHIPS', 4: 'PRIZES', 6: "G'DAY", 9: 'ICE CREAM', 12: 'DUCKS'}
    s, i = 92.0, 0
    while s < GATE_S - 26:
        side = 1 if i % 2 else -1
        x, z = at(s, side * 10.6)
        o += m.stall(x, z, head(s) + (90 if side > 0 else -90), cols[i % 5], names.get(i))
        s += 21
        i += 1
    # facing the midway means looking back across the lanes
    k, s = 0, 40.0
    while s < GATE_S - 14:
        a, b = at(s, -9.2), at(s + (9 if k % 2 else -9), 9.2)
        for q in (a, b):
            o.append(beam((q[0], 0, q[1]), (q[0], 10.6, q[1]), .2, '#40506E'))
        o += m.festoon((a[0], 10.6, a[1]), (b[0], 10.6, b[1]), 1.5, [GOLD, CORAL, WHITE, AQUA], 7)
        s += 24
        k += 1
    for j, x in enumerate((-116.5, -103.5, -91.5)):       # stabled trains
        for c in range(4):
            z = -158 + j * 14 + c * 20.4
            o += [box(x, .3, z, 2.9, 3.5, 19.8, '#CBD5E0', '#BFE6FF', .25), box(x, 1.8, z, 3.0, 1.0, 18, '#FFE9B8', WARM, 1.1), box(x, 1.0, z, 3.02, .3, 19.8, GOLD, GOLD, 1.0)]
    for x, z, h, u in ((-128, -128, 12, .2), (-127, -96, 13, .6), (-128, -62, 11, .9)):
        o += m.fig(x, z, h, u)
    return o


def corkscrew():
    """Neon hoops and bulbs that turn the climb into a coaster."""
    o = []
    a, b = RNG[2][0] + 95, RNG[3][0] - 8
    n = 12
    for i in range(n):
        s = a + (b - a) * i / (n - 1)
        y, col = yy(s), ramp([CORAL, PINK, '#8A6BFF', BLUE, AQUA], i / (n - 1))
        P = []
        for k in range(15):
            t = math.radians(-40 + 260 * k / 14)
            x, z = at(s, 9.6 * math.cos(t))
            P.append((x, y + 3.4 + 7.2 * math.sin(t), z))
        o += m.poly(P, .42, m.mix(col, WHITE, .1), col, 1.5)
        for e in (-1, 1):
            x, z = at(s, 7.4 * e)
            o.append(beam((x, y - .4, z), P[1 if e > 0 else 13], .3, m.STEEL))
    return o


def harbour():
    """Everything afloat: ferries, yachts, the liner, jellyfish lanterns."""
    o = []
    rng = random.Random(12)
    o += m.ferry(20, 560, 100, 50) + m.ferry(-175, 640, 62, 46) + m.ferry(255, 700, 35, 46) + m.ferry(60, 1230, 12, 44)
    o += m.ferry(-70, 1536, -7, 46) + m.ferry(22, 1546, 174, 46) + m.ferry(70, 1549, -6, 42)
    for i, (x, n) in enumerate(((-95, 2), (-46, 3), (-2, 4), (46, 5), (93, 6))):
        o += m.wharf(x, 1486 + i * 4, 1561 + i * 6 - (10 if i == 4 else 0), n, [AQUA, CORAL, GOLD, PINK, AQUA][i])
    o += m.liner(-27, 1214, 172, 224)
    for x, z in ((-90, 430), (-150, 560), (-60, 700), (150, 480), (210, 560), (120, 660), (300, 640), (60, 800), (180, 860), (-30, 900), (260, 930), (110, 1010), (330, 520), (-230, 480),
                 (-250, 620), (-190, 300), (-215, 180), (-190, 40), (-230, -80)):
        o += m.sailboat(x + rng.uniform(-10, 10), z, rng.uniform(0, 360), rng.uniform(13, 21), rng.choice([WHITE, CORAL, AQUA, PINK, WHITE]))
    for x, z, rr, c in ((118, 1470, 2.6, PINK), (104, 1420, 3.4, BLUE), (122, 1362, 2.4, AQUA), (96, 1330, 3.8, CORAL), (124, 1290, 2.8, '#8A6BFF'), (120, 1226, 3.6, AQUA),
                        (150, 1186, 2.6, PINK), (182, 1158, 3.2, BLUE), (214, 1140, 2.6, CORAL), (186, 1240, 2.6, GOLD), (222, 1222, 2.2, AQUA)):
        o += m.jelly(x, z, rr * 1.9, rr, c)
    return o


def rocks():
    """Bulbs over George Street and Hickson Road, pub lanterns, bats."""
    o = []
    a, b = where(-190, 1112), where(-199, 1354)
    k, s = 0, a
    while s < b:
        y = yy(s)
        p, q = at(s, -10.4), at(s + (7 if k % 2 else -7), 10.4)
        o += m.festoon((p[0], y + 11.4, p[1]), (q[0], y + 12.6, q[1]), 2.0, [GOLD, WHITE, GOLD, CORAL], 7)
        for e in (-1, 1):
            if y < 2:
                x, z = at(s + 9, 9.5 * e)
                o += [beam((x, 0, z), (x, 4.6, z), .2, '#22304A'), box(x, 4.6, z, .62, .95, .62, '#FFE2A8', WARM, 2.0), cyl(x, 5.55, z, .52, .5, '#22304A', top=.08, seg=6)]
        s += 19
        k += 1
    rng = random.Random(5)
    for _ in range(14):         # fruit bats leaving the figs
        s = rng.uniform(b - 120, RNG[6][0] + 150)
        x, z = at(s, rng.uniform(-26, 24))
        o += m.bat(x, yy(s) + rng.uniform(15, 30), z, head(s) + rng.uniform(-30, 30), rng.uniform(1.0, 1.7), rng.uniform(.05, .6))
    for x, z, h, u in ((-164, 1512, 15, .1), (-147, 1543, 14, .5), (-150, 1500, 13, .8), (-231, 1560, 13, .3)):
        o += m.fig(x, z, h, u)
    return o


def quay():
    """Platforms, waiting trains and canopies on the viaduct; bulbs and rails
    along the light jetty."""
    o = []
    a, b = where(-120, 1573), where(56, 1594)
    s = a
    while s < b:
        y, h = yy(s), head(s)
        for e in (1,):
            x, z = at(s + 6, 10.8 * e)
            o += [box(x, y - .5, z, 7.0, 1.4, 12.1, '#5B6478', yaw=h), box(*(lambda v: (v[0], y + .9, v[1]))(at(s + 6, 7.45 * e)), .22, .1, 12.1, GOLD, GOLD, 1.8, yaw=h),
                  box(*(lambda v: (v[0], y + 5.0, v[1]))(at(s + 6, 11.0 * e)), 7.0, .35, 12.1, '#E6EDF5', '#BFE6FF', .5, yaw=h),
                  box(*(lambda v: (v[0], y + 4.85, v[1]))(at(s + 6, 9.4 * e)), .5, .14, 10, WHITE, WHITE, 2.2, yaw=h),
                  box(*(lambda v: (v[0], y + .9, v[1]))(at(s + 1, 11.4 * e)), .4, 4.1, .4, '#8FA0B4', yaw=h)]
            tx = at(s + 6, 15.8)
            o += [box(tx[0], y - .3, tx[1], 2.9, 3.6, 12.1, '#D6E0EA', '#BFE6FF', .3, yaw=h), box(tx[0], y + 1.2, tx[1], 3.0, 1.1, 11, '#FFE9B8', WARM, 1.2, yaw=h),
                  box(tx[0], y + .4, tx[1], 3.02, .3, 12.1, AQUA, AQUA, 1.2, yaw=h)]
        s += 12
    a = where(147, 1540)
    k, s = 0, a
    e1 = RNG[8][0] - 4                  # the ramp up to the terrace keeps a free view
    while s < e1:
        y, col = yy(s), ramp([AQUA, BLUE, PINK, CORAL, GOLD], (s - a) / (e1 - a))
        for e in (-1, 1):
            x, z = at(s, 8.6 * e)
            x2, z2 = at(s, 7.9 * e)
            o += m.poly([(x, 0, z), (x, y + 4.2, z), (x2, y + 6.4, z2)], .26, m.mix(col, WHITE, .15), col, 1.5) + [ball(x2, y + 6.9, z2, .5, WHITE, m.mix(col, WHITE, .4), 2.4, seg=8, rings=5)]
        s += 15
        k += 1
    return o


def approaches():
    """Railway spans of the bridge that carry on beyond the pylons."""
    o = []
    T, TE = '#7F92A8', '#7FA6D8'
    D = r.DECK
    for t0, t1 in ((r.SPAN + 12, r.SPAN + 330), (-12, -118)):
        (x0, z0), (x1, z1) = r.axis(t0, 15.8), r.axis(t1, 15.8)
        L, yaw = abs(t1 - t0), compass(r.AX)
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        o += [box(cx, D - 1.5, cz, 17.4, 1.2, L, '#2A3346', yaw=yaw)]
        for lat in (7.6, 24.2):
            p, q = r.axis((t0 + t1) / 2, lat), None
            o += [box(p[0], D - 6.6, p[1], .7, .9, L, T, TE, .34, yaw=yaw), box(p[0], D - 1.7, p[1], .8, 1.5, L, T, TE, .34, yaw=yaw), box(p[0], D + .8, p[1], .2, .16, L, AQUA, AQUA, 1.7, yaw=yaw)]
        n = int(L // 10)
        for i in range(n):
            a, b = t0 + (t1 - t0) * i / n, t0 + (t1 - t0) * (i + 1) / n
            for lat in (7.6, 24.2):
                p, q = r.axis(a, lat), r.axis(b, lat)
                o.append(beam((p[0], D - (6 if i % 2 else 1), p[1]), (q[0], D - (1 if i % 2 else 6), q[1]), .5, T, TE, .3))
        for i in range(1, int(L // 52) + 1):
            for lat in (9.5, 22.2):
                p = r.axis(t0 + (t1 - t0) * min(1, i * 53 / L), lat)
                o += [box(p[0], 0, p[1], 4.4, D - 7, 6.2, m.GRANITE, m.FLOOD, .32, yaw=yaw, top=.86), box(p[0], D - 7.6, p[1], 5.0, .9, 6.8, '#E6D6BA', m.FLOOD, .7, yaw=yaw)]
        for k in range(int(L // 21)):
            p = r.axis(t0 + (t1 - t0) * (k + .5) * 20.6 / L, 18.4)
            if t0 > 0 and k > 6:
                break
            o += [box(p[0], D + .3, p[1], 2.9, 3.4, 20, '#D9E0E8', '#BFE6FF', .3, yaw=yaw), box(p[0], D + 1.7, p[1], 3.0, 1.1, 18.6, '#FFE9B8', WARM, 1.3, yaw=yaw),
                  box(p[0], D + .9, p[1], 3.02, .3, 20, GOLD, GOLD, 1.0, yaw=yaw)]
    return o


# ---------------------------------------------------------------- landmarks
def opera():
    ring = next(citylib.rings_of(e)[0] for e in OSM if e['type'] == 'relation' and e['id'] == 9596872)
    P = citylib.Proj(*r.REF)
    pts = citylib.simplify([P.g(p) for p in ring[:-1]], 3.0)
    pts = [(x - r.OPERA[0], z - r.OPERA[1]) for x, z in pts]
    return m.opera_house(pts, ((317 - r.OPERA[0], 1197 - r.OPERA[1]), (401 - r.OPERA[0], 1217 - r.OPERA[1])))


BY = compass(r.AX)
MID = r.axis(r.SPAN / 2)
T0, T1 = where(-206.5, 1380), where(-218.5, 1488)
WHEEL_S = 232.0
HALL_S = where(-30, 1584)
world = dict(at=W(0, 0), label=False, keep_buildings=True)
LANDMARKS = [
    dict(id='face', name='The Laughing Gate', along=GATE_S, parts=m.face_gate()),
    dict(id='bridge', name='Harbour Bridge', at=W(*MID), yaw=BY, keep_buildings=True, parts=m.bridge_steel(r.SPAN, r.DECK)),
    dict(id='opera', name='Opera House', at=W(*r.OPERA), parts=opera()),
    dict(id='wheel', name='Harbour Wheel', at=W(*at(WHEEL_S, 32)), yaw=round(head(WHEEL_S - 60), 1), parts=m.big_wheel()),
    dict(id='needle', name='Observation Tower', at=W(-196, 1950), parts=m.needle()),
    dict(id='station', name='Circular Quay', label=False, along=HALL_S, on_deck=True, parts=m.station_hall()),
    dict(id='tunnel', name='Tunnel of Light', label=False, keep_buildings=True, at=W(0, 0), parts=m.light_tunnel(at, yy, T0, T1)),
    dict(id='pylons_n', name='North Pylons', label=False, at=W(*r.N), yaw=BY, parts=m.pylon_pair(r.DECK, -1)),
    dict(id='pylons_s', name='South Pylons', label=False, at=W(*r.S), yaw=BY, parts=m.pylon_pair(r.DECK, 1)),
    dict(id='slide', name='Helter Skelter', label=False, at=W(*at(158, -24)), parts=m.helter_skelter()),
    dict(id='carousel', name='Carousel', label=False, at=W(*at(318, 22)), parts=m.carousel()),
    dict(id='coaster', name='Harbour Coaster', label=False, keep_buildings=True, at=W(0, 0), parts=m.coaster(at, 196, 366)),
    dict(id='midway', name='Midway', parts=midway(), **world),
    dict(id='corkscrew', name='Corkscrew', parts=corkscrew(), **world),
    dict(id='approaches', name='Bridge approaches', parts=approaches(), **world),
    dict(id='harbour', name='Harbour', parts=harbour(), **world),
    dict(id='rocks', name='The Rocks', parts=rocks(), **world),
    dict(id='quay', name='Quay', parts=quay(), **world),
]

CITY = dict(
    id='sydney', name='Sydney', country='Australia', subtitle='Milsons Point → Harbour Bridge → Opera House',
    blurb='Out through a laughing face, up over the harbour under a thousand tonnes of neon steel, and down to the glowing sails.',
    origin=r.ORIGIN, bbox=r.BBOX, accent=AQUA, palette=m.PALETTE, legs=r.LEGS,
    finale=dict(name='Opera House', callout='OPERA HOUSE IGNITED!', hud_title='SYDNEY IGNITED', colors=[AQUA, CORAL, BLUE, '#FFFFFF', PINK, GOLD]),
    landmarks=LANDMARKS,
    vehicles=[
        dict(type='HarbourTaxi', size=[1.94, 1.95, 4.9], weight=4, parts=m.taxi()),
        dict(type='SurfVan', size=[2.0, 2.6, 4.7], weight=3, parts=m.surf_van()),
        dict(type='Ute', size=[1.96, 2.2, 5.1], weight=3, parts=m.ute()),
        dict(type='BendyBus', size=[2.56, 3.3, 10.0], weight=1.4, parts=m.bus()),
    ],
    carriage=dict(type='HarbourMetro', length=14.0, height=3.2, parts=m.metro()),
    roller=dict(name='BEACH BALL', radius=1.2, parts=m.beach_ball()),
    swinger=dict(name='BLUEBOTTLE', radius=1.35, parts=m.bluebottle()),
    signs=["G'DAY", 'ARVO SPECIAL', 'FERRY WHARF 4', 'SUNNY SIDE', 'NO WORRIES', 'FLAT WHITE', 'MEAT PIES', 'THE ROCKS', "SURF'S UP", 'FAIR DINKUM', 'HOT CHIPS', 'TOO EASY MATE',
           'LAMINGTONS', 'MIND THE GULLS', 'BLUE HOUR BAR', 'BONDI BOUND'],
    road_signs=[
        dict(s=70, title='SUNNY SIDE', sub=['↑ Funfair', '→ Lavender Bay']),
        dict(s=450, title='HARBOUR BR', sub=['↑ Hang on, mate', '← Kirribilli'], shield='M1'),
        dict(s=2010, title='THE ROCKS', sub=['↑ Circular Quay', '← Ferry wharves']),
        dict(s=2700, title='BENNELONG PT', sub=['↑ Opera House', '→ Botanic Garden']),
    ],
    theme=THEME, skip_buildings=sorted(RIDES), default_height=default_height, max_buildings=1500, skyline_min=70, seed=61,
    clear_circles=[(W(-196, 1950), 20)],
)
citylib.build_route = _prepare

if __name__ == '__main__':
    citylib.run(CITY, __file__)

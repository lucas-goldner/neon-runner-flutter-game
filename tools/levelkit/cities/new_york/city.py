"""NEW YORK: Broadway -> through the Municipal Building -> over the Brooklyn
Bridge (through both towers) -> DUMBO, finale facing the Manhattan Bridge.

All coordinates below were read from the fetched OpenStreetMap extract
(footprints of bridge towers, churches, City Hall ...). The helper frame is
metres east / south of ORIGIN, i.e. the same frame as the level itself.
Map data (c) OpenStreetMap contributors, ODbL.
"""
import math
import os
import random
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(DIR, '..', '..'))
sys.path.insert(0, DIR)
import balls  # noqa: E402
import citylib  # noqa: E402
import ny_parts as ny  # noqa: E402

ORIGIN = (40.7056, -74.0134)                    # Broadway at Bowling Green
BBOX = (40.6970, -74.0184, 40.7178, -73.9846)
PROJ = citylib.Proj(*ORIGIN)
bl = citylib.bl
bl.LAT0, bl.LON0, bl.MLAT, bl.MLON = PROJ.lat, PROJ.lon, PROJ.mlat, PROJ.mlon
_b = ','.join(f'{v:.5f}' for v in BBOX)
EXTRA = f'''[out:json][timeout:240];
(
  way["natural"="coastline"]({_b});
  relation["natural"="water"]({_b});
  nwr["bridge:support"]({_b});
  nwr["man_made"~"^(tower|water_tower|pier|bridge)$"]({_b});
  way["building:part"]["height"]({_b});
  relation["building"]["type"="multipolygon"]({_b});
);
out geom;'''
OSM = citylib.merge(citylib.fetch(DIR, 'osm', citylib.standard_query(BBOX)), citylib.fetch(DIR, 'osm_extra0', EXTRA))


def W(x, z):
    """metres east / south of ORIGIN -> (lat, lon)"""
    return (ORIGIN[0] - z / PROJ.mlat, ORIGIN[1] + x / PROJ.mlon)


def deg(hx, hz):
    return math.degrees(math.atan2(hx, hz))


# ------------------------------------------------------------------ geometry
# Brooklyn Bridge: centres of the two granite towers (OSM bridge:support=pylon)
T1, T2 = (1271.5, -186.0), (1607.0, 167.5)
SPAN = math.dist(T1, T2)
U = ((T2[0] - T1[0]) / SPAN, (T2[1] - T1[1]) / SPAN)    # Manhattan -> Brooklyn
R = (-U[1], U[0])                                       # right-hand side
SIDE1, SIDE2, LANE_OFF, DECK = 313.0, 323.0, 9.0, 28.0


def bridge(t, right=0.0):
    """Point `t` metres after the Manhattan tower, `right` of the axis."""
    return (T1[0] + U[0] * t + R[0] * right, T1[1] + U[1] * t + R[1] * right)


# DUMBO loop: 45 m left-hand sweep from the bridge line onto Washington Street
LR, WASH_X = 45.0, 2001.0
_a0 = math.atan2(U[1], U[0])
_ta = (WASH_X - LR - LR * U[1] - bridge(0, LANE_OFF)[0]) / U[0]
A = bridge(_ta, LANE_OFF)
C = (A[0] + LR * U[1], A[1] - LR * U[0])


def loop(a, b, n):
    """Points on the loop; 0 = leaves the bridge line, 1 = heading north."""
    s0 = math.atan2(A[1] - C[1], A[0] - C[0])
    tot = -(_a0 + math.pi / 2)
    return [(C[0] + LR * math.cos(s0 + tot * u), C[1] + LR * math.sin(s0 + tot * u))
            for u in (a + (b - a) * i / n for i in range(n + 1))]


def h_default(tags, area, u, x, z):
    """Untagged buildings: office blocks downtown, warehouses in Brooklyn."""
    if x > 1400:
        return 20 + u * 18 if area > 1500 else (13 + u * 12 if area > 300 else 9 + u * 6)
    return 55 + u * 60 if area > 1500 else (26 + u * 34 if area > 300 else 14 + u * 14)


def height_of(t, area, wid, x, z):          # same rules as the kit
    for k, f, o in (('height', 1, 0), ('building:height', 1, 0), ('building:levels', 3.4, 1.5)):
        try:
            v = float(str(t[k]).replace('m', '').split(';')[0].strip()) * f + o
            if v > 2:
                return v
        except (KeyError, ValueError):
            pass
    return h_default(t, area, ((int(wid) * 2654435761) % 1000) / 1000.0, x, z)


def centred(prefer, a, b):
    """OSM centreline of a street from a to b, nudged to run midway between
    the real facades, so that the canyon walls stay up on both sides."""
    pts = citylib.trace_leg(OSM, PROJ, dict(via=line(a, b), mode='road', prefer=[prefer]))
    pts = bl.resample(pts, 10.0)
    x0, x1, z0, z1 = pts[:, 0].min() - 40, pts[:, 0].max() + 40, pts[:, 1].min() - 40, pts[:, 1].max() + 40
    segs = []
    for e in OSM:
        if 'building' in e.get('tags', {}):
            for ring in citylib.rings_of(e):
                p = [PROJ.g(q) for q in ring]
                if abs(citylib.area2(p)) / 2 > 150:
                    segs += [(*q, *r) for q, r in zip(p, p[1:]) if x0 < q[0] < x1 and z0 < q[1] < z1]
    grid = bl.Grid([[s[:2], s[2:]] for s in segs], 40)
    off = []
    for i, p in enumerate(pts):
        d = pts[min(len(pts) - 1, i + 1)] - pts[max(0, i - 1)]
        d = d / math.hypot(*d)
        off.append(max((min(12.5, grid.dist(p[0] - d[1] * o, p[1] + d[0] * o, 14)) - .12 * abs(o), o, -d[1], d[0]) for o in (k / 2 for k in range(-11, 12))))
    o = bl.smooth(bl.np.array([[q[1], 0] for q in off]), 3.0, keep_ends=1)[:, 0]
    return [W(p[0] + q[2] * v, p[1] + q[3] * v) for p, q, v in zip(pts, off, o)]


def line(*pts):
    return [W(*p) for p in pts]


DOWN = 35.0      # the descent starts this far after the Brooklyn tower
LEGS = [
    dict(name='Broadway', local='Wall Street', via=centred('Broadway', (4, -23), (400, -645)), mode='line', shield='BWAY',
         mix=['slide', 'traffic', 'yard']),
    dict(name='Broadway El', local='City Hall', via=centred('Broadway', (400, -645), (599, -954)), mode='line',
         height=8, deck='steel', shield='EL', mix=['slide', 'trains']),
    dict(name='Chambers St', local='The Arch', via=line((599, -954), (724, -877), (794, -837), (826, -818.5), (876, -789)),
         mode='line', height=8, deck='steel', shield='EL', mix=['slide']),
    dict(name='Bridge Ramp', local='Park Row', via=line((876, -789), (922, -662), bridge(-SIDE1 - 62, LANE_OFF), bridge(-SIDE1, LANE_OFF)),
         mode='line', height=DECK, ramp=262, deck='stone_arch', shield='BKLN', mix=['slide']),
    dict(name='Brooklyn Bridge', local='River', via=line(bridge(-SIDE1, LANE_OFF), bridge(SPAN + DOWN, LANE_OFF)),
         mode='line', height=DECK, deck='bridge', shield='BKLN',
         mix=['rail', 'slide', 'combo', 'yard']),
    dict(name='Brooklyn Side', local='Fulton', via=line(bridge(SPAN + DOWN, LANE_OFF), bridge(SPAN + SIDE2, LANE_OFF)),
         mode='line', height=6.5, ramp=272, deck='bridge', shield='BKLN', mix=['slide']),
    dict(name='DUMBO Loop', local='Prospect', via=line(bridge(SPAN + SIDE2, LANE_OFF), A, *loop(0, 1, 13)[1:]),
         mode='line', height=0, ramp=92, deck='brick_arch', mix=['slide']),
    # one long launch ramp between the warehouses, up to a rooftop that looks over the park trees
    dict(name='Washington St', local='DUMBO', via=line((WASH_X, 482), (2002, 442), (2004, 387), (2005.5, 352), (2010, 267), (2011.3, 246)),
         mode='line', height=20, ramp=226, deck='steel', mix=['slide', 'gauntlet']),
]
THEME = dict(deck='steel', facade=dict(tower='#9FB2C9', mid='#D9A273', low='#C9654A'), window='#FFCB85', tree='#3F7A55',
             sign_spacing=6.5, ped_rails=True)

WPS, RNG = citylib.build_route(dict(legs=LEGS, theme=THEME), OSM, PROJ)
RT = bl.Route(WPS)
LEN = WPS[-1]['s']
_s0 = RT.project(*bridge(0, LANE_OFF), 0, LEN)


def deck_y(t):
    return float(RT.at(_s0 + t)[0][1])


def at(s, lat, fwd=0.0):
    """World (x, z) at route distance s, `lat` to the right."""
    p, h = RT.at(s)
    return (p[0] - h[1] * lat + h[0] * fwd, p[2] + h[0] * lat + h[1] * fwd)


# ----------------------------------------------------------- OSM buildings
def inside(p, poly):
    c = False
    for (x0, z0), (x1, z1) in zip(poly, poly[1:] + poly[:1]):
        if (z0 > p[1]) != (z1 > p[1]) and p[0] < (x1 - x0) * (p[1] - z0) / (z1 - z0) + x0:
            c = not c
    return c


def edge_dist(p, poly):
    return min(bl.seg_dist(*p, *a, *b) for a, b in zip(poly, poly[1:] + poly[:1]))


GRID = bl.Grid([[(w['x'], w['z']) for w in WPS]], 40)
HOUSES = []        # (id, polygon, height, distance to the route)
SKIP = {317352033, 317352708, 1255353996, 1255363983,                       # bridge towers (rebuilt as landmarks)
        888759002, 888759008, 1017507380, 1255353998, 1255363984, 1255692942, 1255692947,   # anchorages, approach walls
        1227645641, 1227645642}
for e in OSM:
    t = e.get('tags', {})
    if 'building' not in t or t['building'] in ('no', 'roof', 'bridge') or e['id'] in SKIP:
        continue
    for ring in citylib.rings_of(e):
        poly = [PROJ.g(p) for p in ring][:-1]
        c = (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))
        area = abs(citylib.area2(poly)) / 2
        bh = height_of(t, area, e['id'], *c)
        # anything standing where the wide Brooklyn Bridge deck passes
        for q in poly + [c]:
            u = (q[0] - T1[0]) * U[0] + (q[1] - T1[1]) * U[1]
            v = (q[0] - T1[0]) * R[0] + (q[1] - T1[1]) * R[1]
            if -SIDE1 - 10 < u < SPAN + SIDE2 + 20 and abs(v) < 20 and bh > 0.55 * deck_y(u) - 2:
                SKIP.add(e['id'])
        d = min(GRID.dist(*p, 130) for p in poly)
        if e['id'] not in SKIP and 9.5 <= d < 125 and area >= 45:        # what the kit will keep
            HOUSES.append((e['id'], poly, bh, d))


# ----------------------------------------------------------- street dressing
def water_towers(n=28):
    """Tanks on real roofs, set back 4 m from the edge that faces the track."""
    rng = random.Random(11)
    P, put = [], []
    for bid, poly, h, d in sorted(HOUSES, key=lambda b: b[3]):
        area = abs(citylib.area2(poly)) / 2
        if not 12 < h < 75 or area < 170 or d < 9.5 or bid in SKIP:
            continue
        x0, x1 = min(p[0] for p in poly), max(p[0] for p in poly)
        z0, z1 = min(p[1] for p in poly), max(p[1] for p in poly)
        best = None
        for i in range(1, 9):
            for j in range(1, 9):
                q = (x0 + (x1 - x0) * i / 9, z0 + (z1 - z0) * j / 9)
                if inside(q, poly) and edge_dist(q, poly) > 3.6:
                    k = GRID.dist(*q, 130)
                    if best is None or k < best[0]:
                        best = (k, q)
        if not best or best[0] < 15.5 or any(math.dist(best[1], q) < 24 for q in put):
            continue
        put.append(best[1])
        P += ny.water_tower(best[1][0], h, best[1][1], rng.uniform(1.8, 2.7), rng.uniform(3.8, 5.0), rng.choice(['#FF9A4A', '#FF8A3A', '#FFB060']))
        if len(put) >= n:
            break
    return P


def fire_escapes(n=32):
    P, put = [], []
    pal = CITY_PALETTE
    for bid, poly, h, d in sorted(HOUSES, key=lambda b: b[3]):
        if h < 12 or h > 62 or d > 26 or d < 9.5:
            continue
        for a, b in zip(poly, poly[1:] + poly[:1]):
            L = math.dist(a, b)
            if L < 9:
                continue
            tx, tz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
            nx, nz = tz, -tx
            f = .5 if L < 13 else .24
            m = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
            if inside((m[0] + nx * .5, m[1] + nz * .5), poly):
                nx, nz = -nx, -nz
            s = RT.project(*m, 0, LEN)
            p, hd = RT.at(s)
            v = (p[0] - m[0], p[2] - m[1])
            dd = math.hypot(*v)
            y = float(p[1])
            if not 9.4 < dd < 24 or (v[0] * nx + v[1] * nz) / dd < .9 or y > 12 or any(math.dist(m, q) < 15 for q in put):
                continue
            if h < y + 9:
                continue
            put.append(m)
            y0 = 4.6 if y < 4 else y + 1.2
            P += ny.fire_escape(m, (nx, nz), max(2, min(5, int((h - y0 - 1) // 3.5))), y0, 3.5, pal[len(put) % len(pal)])
            break
        if len(put) >= n:
            break
    return P


def sidewalks():
    """Steam chimneys, subway stairs with green globes, hot dog carts."""
    P = []
    for s, lat in ((118, 7.9), (246, -7.9), (374, 7.9), (505, -7.9), (640, 7.9), (3036, 7.9), (3150, 7.9)):
        if deck_y(s - _s0) < .1:
            P += ny.steam_stack(*at(s, lat))
    for s, lat in ((88, -8.4), (205, 8.4), (330, -8.4), (455, 8.4), (592, -8.4)):
        h = RT.at(s)[1]
        P += ny.subway_entrance(lambda u, v, s=s, lat=lat: at(s, lat + u, v), round(deg(*h), 1))
    for s, lat in ((160, 8.2), (300, -8.2), (430, -8.2), (560, 8.2)):
        h = RT.at(s)[1]
        P += ny.hot_dog_cart(lambda u, v, s=s, lat=lat: at(s, lat + u, v), round(deg(*h), 1))
    return P


def canyon():
    """Ticker-tape parade over lower Broadway: festoons, streamers, flags."""
    rng = random.Random(21)
    P = []
    s = 74.0
    k = 0
    while s < 600:
        a, b = at(s, -11.4), at(s + 10 * (1 if k % 2 else -1), 11.4)
        y, col = 15.5 + 2.5 * (k % 3), CITY_PALETTE[k % 6]
        pts = [(a[0] + (b[0] - a[0]) * u, y - 4.2 * (1 - (2 * u - 1) ** 2), a[1] + (b[1] - a[1]) * u) for u in (i / 8 for i in range(9))]
        P += [ny.beam(p, q, .07, '#C9D6E6') for p, q in zip(pts, pts[1:])]
        P += [ny.box((p[0], p[1] - .3, p[2]), (.4, .5, .4), col, **ny.lit(col, 2.8)) for p in pts[1:-1]]
        P += [ny.box(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - .25, (p[2] + q[2]) / 2), (.28, .36, .28), ny.WARM, **ny.lit(ny.WARM, 2.6))
              for p, q in zip(pts, pts[1:])]
        # ticker tape hanging from the string
        for _ in range(7):
            i = rng.randint(1, 7)
            L = rng.uniform(1.2, 3.6)
            j = rng.uniform(-.8, .8)
            c = rng.choice(['#FFFFFF', '#FFFFFF', '#FFE9B8', col])
            P.append(ny.beam((pts[i][0] + j, pts[i][1], pts[i][2]), (pts[i][0] + j + rng.uniform(-.5, .5), max(7.6, pts[i][1] - L), pts[i][2] + rng.uniform(-.4, .4)),
                             .12, c, **ny.lit(c, .9)))
        s += 44
        k += 1
    for _ in range(140):        # confetti hanging in the night air
        s = rng.uniform(40, 640)
        lat = rng.uniform(-10.5, 10.5)
        x, z = at(s, lat)
        c = rng.choice(['#FFFFFF', '#FFFFFF', *CITY_PALETTE])
        P.append(ny.box((x, rng.uniform(8.2, 34), z), (rng.uniform(.18, .4), .05, rng.uniform(.18, .5)), c, yaw=rng.randint(0, 90), **ny.lit(c, 1.1)))
    # flags on the facades of the canyon
    for i, s in enumerate((96, 142, 188, 262, 286, 352, 398, 440, 486, 532, 578)):
        side = 1 if i % 2 else -1
        x, z = at(s, side * 11.6)
        h = RT.at(s)[1]
        inward = (h[1] * side, -h[0] * side)      # unit vector from the wall towards the street
        yaw = math.degrees(math.atan2(-inward[1], inward[0]))
        P += ny.us_flag(x, 11.5, z, 3.6, 2.1, yaw=round(yaw, 1), pole_h=0)
        P.append(ny.beam((x, 13.7, z), (x + inward[0] * 3.9, 13.7, z + inward[1] * 3.9), .12, '#D9DEE6'))
    return P


def street_walls(s0, s1, reach=25):
    """Facades that really face the track between s0 and s1 (nothing in the
    way): dicts with wall ends a, b, outward normal, height, s, side, gap."""
    near = [(poly, h) for _, poly, h, d in HOUSES if d < reach + 5]
    out = []
    for poly, h in near:
        for a, b in zip(poly, poly[1:] + poly[:1]):
            L = math.dist(a, b)
            if L < 6 or h < 9:
                continue
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if GRID.dist(*m, 40) > reach:
                continue
            nx, nz = (b[1] - a[1]) / L, -(b[0] - a[0]) / L
            if inside((m[0] + nx * .5, m[1] + nz * .5), poly):
                nx, nz = -nx, -nz
            s = RT.project(*m, max(0, s0 - 60), min(LEN, s1 + 60))
            p, hd = RT.at(s)
            v = (p[0] - m[0], p[2] - m[1])
            gap = math.hypot(*v)
            if not s0 <= s <= s1 or not 9.4 < gap < reach or (v[0] * nx + v[1] * nz) / gap < .88:
                continue
            if any(inside((m[0] + v[0] * k / 8, m[1] + v[1] * k / 8), q) for q, _ in near for k in range(1, 7)):
                continue
            out.append(dict(a=a, b=b, m=m, L=L, n=(nx, nz), h=h, s=s, gap=gap, y=float(p[1]), side=1 if v[0] * -hd[1] + v[1] * hd[0] < 0 else -1))
    return sorted(out, key=lambda w: w['s'])


def canyon_of_light():
    """Neon frontage: shop windows, fascia tubes, corner tubes, roof lines and
    vertical marquees on the real facades of Broadway and DUMBO."""
    rng = random.Random(33)
    P = []
    shop = ['#FF9A33', '#FF8E2E', '#E8327A', '#FFA13A', '#1C9BE0', '#FF9A33', '#FFB04A', '#1FB884']
    walls = street_walls(6, 1120) + street_walls(2990, LEN - 6)
    for i, w in enumerate(walls):
        (ax, az), L, (nx, nz) = w['a'], w['L'], w['n']
        t = ((w['b'][0] - ax) / L, (w['b'][1] - az) / L)
        yaw = round(math.degrees(math.atan2(nx, nz)), 1)
        col, y = CITY_PALETTE[i % 6], w['y']

        def q(u, o, yy):
            return ax + t[0] * u + nx * o, yy, az + t[1] * u + nz * o
        if y < 5:            # street level: a run of glowing shop windows
            n = max(1, int((L - .8) // 5.2))
            st = L / n
            c = rng.choice(shop)
            P += [ny.beam(q(.3, .34, yy), q(L - .3, .34, yy), th, '#0E131D') for yy, th in ((.3, .6), (2.45, .16))]      # plinth, transom
            P.append(ny.box(q(st / 2, .16, 1.95), (st * .82, 2.9, .25), c, yaw=yaw, **ny.lit(c, round(rng.uniform(.4, .65), 2)),
                            **(ny.rep(n, t[0] * st, 0, t[1] * st) if n > 1 else {})))
        base = 4.4 if y < 5 else y + 2.2
        if L > 7:
            P.append(ny.beam(q(.4, .3, base), q(L - .4, .3, base), .15, col, **ny.lit(col, 2.0)))
        top = min(w['h'] - .6, y + 52)
        if L > 10 and top > base + 8:
            P.append(ny.beam(q(.35, .3, base + .8), q(.35, .3, top), .17, col, **ny.lit(col, 1.7)))
            c2 = CITY_PALETTE[(i + 2) % 6]
            P.append(ny.beam(q(.35, .3, top), q(L - .35, .3, top), .2, c2, **ny.lit(c2, 1.7)))
    spots = [(112, 1, 'BROADWAY'), (170, -1, 'JAZZ'), (315, 1, 'HOTEL'), (372, -1, 'DINER'), (438, 1, 'PIZZA'), (505, -1, 'BAGELS'), (575, 1, 'DELI'),
             (650, -1, 'BLUES'), (1005, -1, 'HOTEL'), (3300, 1, 'DUMBO')]
    for i, (s, side, text) in enumerate(spots):
        c = [w for w in walls if w['side'] == side and w['L'] > 7 and abs(w['s'] - s) < 45 + w['L'] / 2 and w['h'] > w['y'] + 14]
        if not c:
            print('no wall for marquee', text, file=sys.stderr)
            continue
        w = min(c, key=lambda w: abs(w['s'] - s) - w['L'] / 2)
        s = min(max(s, w['s'] - w['L'] / 2 + 3), w['s'] + w['L'] / 2 - 3)
        lat = side * (w['gap'] - 1.75)
        h = RT.at(s)[1]
        P += ny.marquee(lambda u, s=s, lat=lat: at(s, lat + u), round(deg(-h[0], -h[1]), 1), w['y'] + 7.4, text,
                        CITY_PALETTE[(i * 2 + 1) % 6], CITY_PALETTE[(i * 2 + 4) % 6])
    return P


CITY_PALETTE = ['#FFC629', '#FF3D81', '#27D3FF', '#FF7A1A', '#39FF9C', '#8C5BFF']
rng = random.Random(5)
# Manhattan Bridge: towers from OSM; local +z towards Manhattan
MB, MM, MA = (2022.5, 53.5), (1849.0, -358.0), (2119.5, 285.0)
MLEN = math.dist(MB, MM)
MYAW = deg((MM[0] - MB[0]) / MLEN, (MM[1] - MB[1]) / MLEN)
BYAW = deg(*U)
# Midtown seen through the arch of the bridge, as from Washington Street in
# reality: true bearing of the photo spot, forced perspective.
CAM = (2009.5, 262.0)
_d = math.dist(CAM, MB)
SPIRE = (CAM[0] + (MB[0] - CAM[0]) / _d * 830, CAM[1] + (MB[1] - CAM[1]) / _d * 830)
STATION_S = RT.project(530, -844, 0, LEN)

LANDMARKS = [
    dict(id='trinity_church', name='Trinity Church', at=W(128.6, -254.2), yaw=59, parts=ny.trinity()),
    dict(id='commerce', name='Cathedral of Commerce', at=W(452, -748.3), yaw=59, parts=ny.cathedral_of_commerce(rng)),
    dict(id='municipal', name='Municipal Building', along=W(822.5, -821), parts=ny.municipal(rng)),
    dict(id='brooklyn_bridge', name='Brooklyn Bridge', at=W(*bridge(SPAN / 2)), yaw=BYAW, keep_buildings=True,
         parts=ny.bb_spans(deck_y, SIDE1, SPAN, SIDE2, DECK, SPAN + DOWN - 6)),
    dict(id='manhattan_bridge', name='Manhattan Bridge', at=W(*MB), yaw=MYAW, keep_buildings=True, parts=ny.mb_tower()),
    dict(id='bb_tower_manhattan', name='Manhattan Tower', at=W(*T1), yaw=BYAW, keep_buildings=True, parts=ny.bb_tower(DECK, -1)),
    dict(id='bb_tower_brooklyn', name='Brooklyn Tower', at=W(*T2), yaw=BYAW, keep_buildings=True, parts=ny.bb_tower(DECK, 1)),
    dict(id='st_pauls', name="St Paul's Chapel", at=W(366, -630.5), yaw=59, parts=ny.st_pauls()),
    dict(id='el_station', name='City Hall El', along=STATION_S, on_deck=True, keep_buildings=True, parts=ny.el_station()),
    dict(id='city_hall', name='City Hall', at=W(623, -794), yaw=-32, parts=ny.city_hall(rng)),
    dict(id='clock_tower', name='Clock Tower', at=W(1957, 228), yaw=2.5, parts=ny.clock_tower(rng)),
    dict(id='carousel', name='Carousel', at=W(1771.5, 130), yaw=0, parts=ny.carousel()),
    dict(id='brooklyn_sign', name='Brooklyn Sign', at=W(A[0] + U[0] * 72, A[1] + U[1] * 72), yaw=BYAW, parts=ny.neon_sign('BROOKLYN', CITY_PALETTE)),
    dict(id='ball_court', name='Ball Court', label=False, at=W(C[0] - 4, C[1] - 4), yaw=20, parts=ny.ball_court()),
    dict(id='mb_spans', name='Manhattan Bridge deck', label=False, at=W(*MB), yaw=MYAW, keep_buildings=True,
         parts=ny.mb_spans(math.dist(MB, MA) - 20, MLEN)),
    dict(id='mb_tower_far', name='Manhattan Bridge west tower', label=False, at=W(*MM), yaw=MYAW, keep_buildings=True, parts=ny.mb_tower((0,))),
    dict(id='mb_anchorage', name='Anchorage Arch', label=False, at=W(*MA), yaw=MYAW, parts=ny.mb_anchorage()),
    dict(id='downtown_spire', name='Downtown Spire', label=False, at=W(18, -823), yaw=30, parts=ny.downtown_spire()),
    dict(id='midtown_spire', name='Midtown Spire', label=False, at=W(*SPIRE), yaw=-29, scale=0.165, parts=ny.midtown_spire(1.5)),
    # world-frame dressing: standing at the origin, parts carry level coordinates
    dict(id='canyon', name='Ticker Tape', label=False, at=ORIGIN, keep_buildings=True, parts=canyon()),
    dict(id='frontage', name='Canyon of light', label=False, at=ORIGIN, keep_buildings=True, parts=canyon_of_light()),
    dict(id='sidewalks', name='Sidewalks', label=False, at=ORIGIN, keep_buildings=True, parts=sidewalks()),
    dict(id='water_towers', name='Water towers', label=False, at=ORIGIN, keep_buildings=True, parts=water_towers()),
    dict(id='fire_escapes', name='Fire escapes', label=False, at=ORIGIN, keep_buildings=True, parts=fire_escapes()),
    dict(id='harbour', name='Harbour', label=False, at=ORIGIN, keep_buildings=True,
         parts=ny.ferry(1560, -60, 60) + ny.ferry(1330, 60, 38, '#3C8BFF') + ny.ferry(1760, -120, 75, '#F2F2F2')),
]

CITY = dict(
    roller=balls.ROLLER['new_york'], swinger=balls.SWINGER['new_york'],
    id='new_york', name='New York', country='USA',
    subtitle='Broadway → Brooklyn Bridge → DUMBO',
    blurb='Ticker tape, a runaway El and a sprint through the stone arches over the East River.',
    origin=ORIGIN, bbox=BBOX, extra_queries=[EXTRA],
    accent='#FFC629', palette=CITY_PALETTE,
    legs=LEGS,
    finale=dict(name='Manhattan Bridge', short='Manhattan Br', callout='MANHATTAN BRIDGE IGNITED!', hud_title='NEW YORK IGNITED',
                colors=['#27D3FF', '#FFC629', '#FF3D81', '#8C5BFF', '#39FF9C', '#FF7A1A']),
    landmarks=LANDMARKS,
    vehicles=[
        dict(type='YellowCab', size=[1.9, 1.8, 4.8], weight=5, parts=ny.cab()),
        dict(type='CityBus', size=[2.5, 3.3, 10.0], weight=1.2, parts=ny.city_bus()),
        dict(type='BlackCar', size=[1.9, 1.6, 4.8], weight=2, parts=ny.cab('#232B38', False)),
        dict(type='FireTruck', size=[2.5, 3.1, 9.6], weight=1, parts=ny.fire_truck()),
        dict(type='HotDogTruck', size=[2.4, 3.6, 7.0], weight=1.2, parts=ny.food_truck()),
    ],
    carriage=dict(type='SubwayCar', length=14.0, height=3.2, parts=ny.subway_car()),
    signs=['BROADWAY', 'PIZZA SLICE', 'BAGELS', 'DINER 24H', 'JAZZ CLUB', 'FUHGEDDABOUDIT', 'HOT DOGS', 'BIG APPLE',
           'PASTRAMI', 'DUMBO', 'DOWNTOWN', 'CHEESECAKE', 'BODEGA', 'ROOFTOP BAR', 'BROOKLYN', 'EGG CREAM'],
    road_signs=[
        dict(s=150, title='WALL STREET', sub=['→ Exchange', '← Trinity'], shield='BWAY'),
        dict(s=400, title='CITY HALL', sub=['↑ Brooklyn Br', '→ Fulton St'], shield='BWAY'),
        dict(s=620, title='BROOKLYN BR', sub=['↑ Take the El', '← Tribeca'], shield='EL'),
        dict(s=3062, title='BROOKLYN', sub=['How sweet it is!', '↑ Waterfront'], shield='BKLN'),
    ],
    theme=THEME, skip_buildings=sorted(SKIP), skyline_min=78, default_height=h_default, max_buildings=1400, seed=59,
)

if __name__ == '__main__':
    citylib.run(CITY, __file__)

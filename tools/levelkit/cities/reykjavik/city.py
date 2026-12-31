"""REYKJAVÍK, polar night: Laugavegur -> under the glacier -> between the paws
of the Yule Cat -> along the trawlers -> over the ice floes under a leaping
whale -> through the Crystal Hall -> shore and Dream Boat -> up a ridge of
lava, ice cave and basalt -> terrace facing Hallgrímskirkja.

Files: rvk_route.py (frame, legs), rvk_kit.py (shorthands), rvk_street.py,
rvk_harbour.py, rvk_ridge.py, rvk_church.py, rvk_far.py, rvk_fleet.py
(models), city.py (placing). Streets, quays and shores come from the
OpenStreetMap extract. Map data (c) OpenStreetMap contributors, ODbL.
"""
import math
import os
import random
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, DIR)
import rvk_church as C  # noqa: E402
import rvk_far as F  # noqa: E402
import rvk_fleet as V  # noqa: E402
import rvk_harbour as H  # noqa: E402
import rvk_ridge as G  # noqa: E402
import rvk_route as r  # noqa: E402
import rvk_street as S  # noqa: E402
from rvk_kit import *  # noqa: E402,F403
from shapely.geometry import LineString, Point, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

citylib, bl, W = r.citylib, r.bl, r.W
OSM = citylib.fetch(DIR, 'osm', citylib.standard_query(r.BBOX))
THEME = dict(
    deck='bridge', facade=dict(tower='#8FA6C8', mid='#C8C4C4', low='#E6CDA8'), facade_style=dict(low='classic', mid='classic', tower='modern'),
    window='#FFC98A', tree='#C4DCF4', sign_spacing=9, ped_rails=False, far_city=0,
    look=dict(zenith='#01030F', middle='#04203E', horizon='#1B6E7C', glow='#2FA8A0', glow_power=.35, orb='#EAF4FF', orb_size=.02, orb_height=.5, stars=1, clouds=.16,
              cloud_lit='#1E5A6E', cloud_dark='#04101F', key='#CDEBFF', key_power=1.5, ambient=[.9, 1.06, 1.18], neon=['#38D6FF', '#FFB547', '#FF5A6E'], lamp='#FFC07A', trim=.25, media=0,
              wetness=.3, haze=.3, saturation=1.1, weather='snow', aurora=1.2, aurora_low='#2BFF9A', aurora_high='#8A3DFF',
              ground='#F2F7FF', street='#A0B2C2', pavement='#E2ECF8', roof='#F4F8FF'))

WPS, RNG = citylib.build_route(dict(legs=r.LEGS, theme=THEME), OSM, r.PROJ)
RT = bl.Route(WPS)
LEN = WPS[-1]['s']
SX, SZ = r.START


def at(s, lat=0.0, fwd=0.0):
    """Design position at route distance s, `lat` metres to the right."""
    p, h = RT.at(max(0, min(LEN, s)))
    return (float(p[0] + SX - h[1] * lat + h[0] * fwd), float(p[2] + SZ + h[0] * lat + h[1] * fwd))


def yy(s):
    return float(RT.at(max(0, min(LEN, s)))[0][1])


def head(s):
    """Route heading as a yaw (degrees, 0 = south, 90 = east)."""
    h = RT.at(max(0, min(LEN, s)))[1]
    return math.degrees(math.atan2(h[0], h[1]))


def where(p, a=0, b=LEN):
    return float(RT.project(p[0] - SX, p[1] - SZ, a, b))


def facing(s, lat, parts, fwd=0.0, turn=0.0, y=0.0, k=1.0):
    """Puts a model beside the track with its front (+z) towards it."""
    x, z = at(s, lat, fwd)
    return place(parts, x, z, head(s) + (90 if lat > 0 else -90) + turn, y, k)


def along(s, lat, parts, turn=0.0, y=0.0, k=1.0):
    x, z = at(s, lat)
    return place(parts, x, z, head(s) + turn, y, k)


# ------------------------------------------------------------- stations
LEG = {l['name']: q for l, q in zip(r.LEGS, RNG)}
_line = lambda a, b: LineString([at(s) for s in range(int(a), int(b), 2)])
X = _line(200, 560).intersection(_line(LEG['Glacier Climb'][0] + 100, LEG['Basalt Canyon'][1])).coords[0]
UNDER = where(X, 0, 700)                         # Laugavegur below the glacier
OVER = where(X, LEG['Glacier Climb'][0], LEN)    # and the ridge above it
CAT = where((-288, -69), 600, 1100)
Q0, Q1 = where(r.QUAY0, 900, 1500), where(r.QUAY1, 900, 1600)
HALL = where(r.HALL, 1400, 2200)
BEACH = where(r.S1, 1800, 2500)
CLIMB = LEG['Glacier Climb'][0]
CAVE0, CAVE1 = OVER - 60, OVER + 40
CANYON = where(r.R2, OVER, LEN)
STRAIGHT = where(r.F0, OVER, LEN)
_wet = [Polygon(w) for w in citylib.geo.tiles(citylib.geo.water(OSM, r.PROJ, citylib.rings_of, (-1500, 900, -1500, 900)))]
WATER = unary_union([p.buffer(0) for p in _wet])


def wet(s, lat=0.0):
    x, z = at(s, lat)
    return WATER.contains(Point(x - SX, z - SZ))


SEA0 = next(s for s in range(int(Q1) - 40, int(HALL)) if wet(s))
SEA1 = next(s for s in range(int(HALL) - 20, int(Q1), -1) if wet(s))

# ------------------------------------------------------------- houses
PLOTS = []          # footprints of own houses: OSM fronts make room for them


def plot(s, lat, w, d):
    a = [at(s, lat, -w / 2), at(s, lat, w / 2), at(s, lat + math.copysign(d, lat), w / 2), at(s, lat + math.copysign(d, lat), -w / 2)]
    PLOTS.append(Polygon([(x - SX, z - SZ) for x, z in a]).buffer(.5))


def houses():
    o = []
    rng = random.Random(11)
    shops = [GOLD, CYAN, '#FF5A6E', '#7FFFD0', '#FF8AC0']
    last = None
    for sd in (-1, 1):
        s, i = (62.0 if sd < 0 else 76.0), 0
        while s < CAT - 34:
            run = rng.choice((3, 4)) if s < 300 else rng.choice((2, 3))
            for nr in range(run):
                kind = rng.choice((0, 0, 1, 1, 2))
                w = {0: 7.6, 1: 10.6, 2: 8.4}[kind] + rng.uniform(-.4, .8)
                c = rng.choice([q for q in S.PAINT if q != last])
                last = c
                m = s + w / 2
                if abs(m - UNDER) < 33 or s + w > CAT - 26:
                    s += w
                    continue
                o += facing(m, sd * 10.5, S.house(kind, w, c, i * 7 + (3 if sd > 0 else 0), rng.choice(('#CFF3FF', '#CFF3FF', '#FFE2A0', '#9FF0FF')), 8.5, rng.choice(shops) if i % 2 else None, 0 if nr else sd))
                plot(m, sd * 10.5, w, 8.6)
                s += w + rng.uniform(.5, 1.0)
                i += 1
            s += rng.uniform(30, 52) * (1 if s < 330 else 1.35)              # real fronts in between
    # turquoise fishermen's sheds along the quay
    s, i = Q0 + 6, 0
    while s < Q1 - 10:
        o += facing(s, -11.5, S.house(0, 8.2, ['#17B8A6', '#17B8A6', '#F0F4FF', '#17B8A6', '#E0342F'][i % 5], 40 + i, ['#FFE2A0', '#CFF3FF'][i % 2], 10, GOLD if i % 2 else CYAN))
        plot(s, -11.5, 8.2, 10)
        s += 9.0 if i % 3 != 2 else 17
        i += 1
    return o


def banks():
    """Snow pushed to the kerb by the plough."""
    o = []

    def bank(a, b, sd, hi=.62, lat=7.05):
        n = max(2, round((b - a) / 5))
        R = []
        for i in range(n + 1):
            s = a + (b - a) * i / n
            h = hi * (.55 + .55 * noise(s, sd)) * (1 if 0 < i < n else .15)
            y = yy(s)
            R.append([(lambda q, v: (q[0], y + v, q[1]))(at(s, sd * l), v) for l, v in ((lat, .0), (lat + .8, h), (lat + 2.3, .0))])
        o.append(loft(R, *SN))
    for sd in (-1, 1):
        s = 18.0
        while s < CAT - 24:
            e = min(s + 24 + 26 * noise(s, sd, 5), CAT - 20)
            if not (s < UNDER + 24 and e > UNDER - 24):
                bank(s, e, sd)
            s = e + 9 + 4 * noise(s, sd, 6)
        s = HALL + 66
        while s < CLIMB - 6:
            bank(s, min(s + 42, CLIMB), sd, .75)
            s += 52
    return o


def lights():
    """Bulbs over the street, sweater patterns, firs."""
    o = []
    cols = [GOLD, '#FF5A6E', '#CFF3FF', '#7FFFC0']
    s, k = 34.0, 0
    while s < CAT - 40:
        if abs(s - UNDER) > 40 and k % 4 != 2:
            a, b = at(s, -10.3), at(s + (7 if k % 2 else -7), 10.3)
            o += festoon((a[0], 9.0, a[1]), (b[0], 9.4, b[1]), .75, cols if k % 2 else [GOLD, '#FFE9C0'], 7)
        s += 28
        k += 1
    for s, c in ((150, dict(a='#FF3348', b='#F4F8FF', c='#2FD6FF')), (UNDER + 120, dict(a='#2FB4FF', b='#F4F8FF', c='#FF5A6E')), (700, dict(a='#FFC03A', b='#F4F8FF', c='#FF3348'))):
        x, z = at(s, 0)
        o += place(S.knit(48, S.YOKE, 17.2, c), x, z, head(s) + 180, 11.2)
        for sd in (-1, 1):
            x2, z2 = at(s, sd * 8.75)
            o.append(cyl(x2, 0, z2, .14, 11.4, '#33405E', '#4A5F90', .5, seg=6))
        p, q = at(s, -8.75), at(s, 8.75)
        o.append(beam((p[0], 11.3, p[1]), (q[0], 11.3, q[1]), .14, '#FFE9C0', '#FFE9C0', 2.0))
    for s, lat, h in ((108, 9.6, 8), (UNDER - 44, -10, 9), (UNDER + 40, 10, 8), (CAT - 30, 13, 12), (CAT + 30, -15, 11), (CAT + 26, 14, 9)):
        x, z = at(s, lat)
        o += place(S.fir(h, True, int(s)), x, z)
    return o


def market():
    o = []
    s, i = 640.0, 0
    while s < CAT - 44:
        for sd in (-1, 1):
            if noise(i, sd, 3) > .2:
                o += facing(s + (2.4 if sd > 0 else 0), sd * 9.6, S.hut(S.PAINT[(i * 5 + (2 if sd > 0 else 0)) % len(S.PAINT)], i))
        s += 17
        i += 1
    return o


# ------------------------------------------------------------- the harbour
def harbour():
    o = []
    cs = ['#E0342F', '#2468E0', '#18A088', '#F08A1C', '#D83A6A']
    n = 4
    for i in range(n):
        s = Q0 + 24 + 43 * i
        o += along(s, 21.4, H.trawler(cs[i], i), 180 if i % 2 else 0)
    # one coming in, one at the pier
    x, z = at(SEA0 + 120, -78)
    o += place(H.trawler(cs[4], 2, 30), x, z, 118)
    x, z = at(HALL - 120, 60)
    o += place(H.trawler(cs[1], 1, 30), x, z, 250)
    for s, lat, h in ((SEA0 + 8, -19, 12), (HALL - 92, -13.5, 11), (BEACH - 20, -20, 13), (BEACH + 72, -19, 9)):
        x, z = at(s, lat)
        o += place(H.pier_light(h), x, z)
    return o


def floes(a, b, half, seed=0, glow='#18B4F0'):
    """Plates of ice over the roadway with light in the cracks. Kept between
    the road (0.04) and the game's own marks on the ground (0.06)."""
    n = round((b - a) / 7)
    L = lambda s, l, v: (lambda q: (q[0], yy(s) + v, q[1]))(at(s, l))
    S_ = [a + (b - a) * i / n for i in range(n + 1)]
    o = [loft([[L(s, -half, .045), L(s, half, .045)] for s in S_], '#000000', glow, 1.0, caps=False)]
    m = round((b - a) / 6.2)
    k = 5 if half > 8 else 3
    lats = [half * (-1 + 2 * j / k) for j in range(k + 1)]
    node = lambda i, j: (a + (b - a) * i / m + (2.6 * (noise(i, j, 71 + seed) - .5) if 0 < i < m else 0), lats[j] + (2.4 * (noise(i, j, 72 + seed) - .5) if 0 < j < k else 0))
    for i in range(m):
        for j in range(k):
            q = [node(i, j), node(i, j + 1), node(i + 1, j), node(i + 1, j + 1)]
            cs, cl = sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4
            f = .945 - .045 * noise(i, j, 73)
            q = [L(cs + (s - cs) * f, cl + (l - cl) * f, .053) for s, l in q]
            c = [('#D8EAF8', '#5FA0E0', .26), ('#C4E0F6', '#4C98E0', .3), ('#E8F3FF', '#6FA8E8', .26)][int(3 * noise(i, j, 74))]
            o.append(skin([q[:2], q[2:]], *c, t=.005))
    return o


def snow_deck(a, b):
    """Trodden snow on the ridge road, one track per lane."""
    n = round((b - a) / 6)
    L = lambda s, l: (lambda q: (q[0], yy(s) + .052, q[1]))(at(s, l))
    S_ = [a + (b - a) * i / n for i in range(n + 1)]
    return [skin([(L(s, u), L(s, v)) for s in S_], c, e, .27, t=.006) for u, v, c, e in ((-5.8, -1.82, '#DCEAF8', '#6AA0DC'), (-1.58, 1.58, '#CFE2F4', '#5C96DA'), (1.82, 5.8, '#DCEAF8', '#6AA0DC'))]


def deck():
    return snow_deck(CLIMB + 6, CAVE0 - 1) + floes(CAVE0 - 1, CAVE1 + 2, 5.8, 9) + snow_deck(CANYON - 8, LEN - 6)


def ice():
    """Floes the hero runs on, drift ice and bergs around, seals and puffins."""
    o = []
    a, b = SEA0 - 6, SEA1 + 6
    o += floes(a, b, 11.5)
    # the parapets of the causeway become a low wall of broken ice
    n = round((b - a) / 7)
    for sd in (-1, 1):
        R = []
        for i in range(n + 1):
            s, h = a + (b - a) * i / n, 1.14 + .5 * noise(i, sd, 77) * (0 < i < n)
            R.append([(lambda q, v: (q[0], v, q[1]))(at(s, sd * l), v) for l, v in ((11.62, 0), (11.7, h), (12.3, h), (12.5, 0))])
        o.append(loft(R, '#BFE4FF', '#3F9CEC', .62))
        o.append(loft([[p[1], (p[1][0], p[1][1] - .16, p[1][2])] for p in [[(v[0] + (at(a + (b - a) * i / n, 0)[0] - v[0]) * .006, v[1], v[2] + (at(a + (b - a) * i / n, 0)[1] - v[2]) * .006) for v in q] for i, q in enumerate(R)]], '#000000', '#6FE8FF', 1.9, caps=False))
    rng = random.Random(4)
    # drift ice
    for i in range(74):
        s = rng.uniform(Q0 + 10, SEA1 + 10)
        lat = rng.choice((-1, 1)) * rng.uniform(15, 95)
        x, z = at(s, lat)
        if not WATER.buffer(-4).contains(Point(x - SX, z - SZ)) or min(abs(lat), 99) < 14 or min(math.dist((x, z), at(q, 0)) for q in range(int(Q1) - 60, int(SEA1), 12)) < 16:
            continue
        rr = rng.uniform(2.2, 6.0)
        q = [(x + math.cos(t) * rr * rng.uniform(.7, 1.1) * 1.2, z + math.sin(t) * rr * rng.uniform(.7, 1.1)) for t in (math.pi / 3 * w for w in range(6))]
        o.append(prism(q, .04, .3 + rng.uniform(0, .35), '#E4F1FF', '#4FA4E8', .34, top=.96))
        if i % 7 == 0:
            o += place(H.berg(rng.uniform(3, 7), rr * .75, i), x, z, 0, .2)
        elif i % 9 == 1:
            o += place(H.seal(1.5), x, z, rng.uniform(0, 360), .4)
    # small audience along the parapet
    for i, s in enumerate((SEA0 + 62, SEA0 + 64.6, SEA0 + 67, SEA0 + 178, SEA0 + 205)):
        if wet(s):
            sd = -1 if i < 3 else 1
            o += facing(s, sd * 11.9, H.puffin(1.15), y=1.35, turn=-25 + 20 * (i % 3))
    for s, lat in ((SEA0 + 96, 9.4), (SEA0 + 100, 9.9), (SEA0 + 226, -9.5)):
        if wet(s):
            o += facing(s, lat, H.seal(1.25), y=.2, turn=70)
    return o


def shore():
    """Turf farmhouses, steaming hot pots, frosted trees and boulders."""
    o = []
    o += facing(BEACH - 58, 17, H.turf_house(3))
    o += facing(BEACH + 40, 17, H.turf_house(4, '#FFE9C8'))
    for s, lat, rr in ((BEACH - 20, 15, 3.6), (BEACH + 2, 17, 4.6), (BEACH + 78, 15, 3.8)):
        x, z = at(s, lat)
        o += [cyl(x, 0, z, rr + .7, .7, '#5A6480', '#8FA8E0', .45, seg=12), cyl(x, .7, z, rr, .08, '#2FF0E0', '#1FD8D8', 1.7, seg=12)] + place(G.steam(6, 1.5), x, z, 0, .6)
        for i in range(3):
            a = 2.1 * i + s
            o += [ball(x + math.cos(a) * rr * .72, 1.0, z + math.sin(a) * rr * .72, .3, '#F0C09A', '#E8A070', .7, seg=6, rings=4), ball(x + math.cos(a) * rr * .72, 1.24, z + math.sin(a) * rr * .72, .29, ['#FF3348', '#2F8BFF', '#FFC03A'][i], ['#E0202C', '#1F6BE0', '#F0A020'][i], .9, half=True, seg=6, rings=2)]
    for i in range(16):
        s = BEACH - 104 + 13.5 * i + 3 * noise(i, 81)
        if s < CLIMB - 4:
            x, z = at(s, -(11.2 + 2.6 * noise(i, 82)))
            o.append(ball(x, .1, z, [1.3 + noise(i, 83), .9 + .5 * noise(i, 84), 1.2 + noise(i, 85)], '#3A4560', '#5F78B4', .45, seg=6, rings=4))
    for i, (s, lat) in enumerate(((BEACH - 90, 16), (BEACH - 34, 19), (BEACH + 92, 15), (HALL + 74, 15), (HALL + 150, 21), (HALL + 192, 17))):
        x, z = at(s, lat)
        o += place(S.frost_tree(8 + 2 * noise(i, 86), i), x, z)
    # between the hall and the farms: fish racks, waymarks, a herd of horses
    for i, s in enumerate((HALL + 98, HALL + 122, HALL + 214)):
        o += facing(s, 17.5 + 3 * (i % 2), H.fish_rack(15, i), turn=6 - 9 * i)
    for i in range(6):
        x, z = at(HALL + 84 + 40 * i, -12.6 if i % 2 else -14.2)
        o += place(H.cairn(i), x, z, 40 * i)
    coats = ['#B0683A', '#E8D8C0', '#5A3A34', '#C8904E', '#8A8CA4', '#D8B890', '#7A4432']
    for i, (s, lat, t, g) in enumerate(((130, -17, 60, 0), (134, -20.5, 100, 1), (139, -16.4, 150, 0), (171, 15.5, -40, 1), (176, 18.8, 20, 0), (181, 14.6, -80, 0), (208, -16.5, 20, 1))):
        x, z = at(HALL + s, lat)
        o += place(H.horse(coats[i], ['#E0342F', '#2468E0', '#18A088', '#F0A81C'][i % 4], g, i), x, z, head(HALL + s) + t, 0, 1.45)
    return o


# --------------------------------------------------------------- the ridge
def fire():
    o = G.lava_field(at, yy, CLIMB + 46, CAVE0 - 3)
    for s, lat, h, k in ((CLIMB + 84, 15.5, 17, 1), (CLIMB + 122, -16, 21, -1), (CLIMB + 156, 16, 15, 1)):
        x, z = at(s, lat)
        o += place(G.geyser(h, 2.3), x, z, 0, yy(s) * .82 + .6)
    for s, lat in ((CLIMB + 66, -12), (CLIMB + 104, 12.5), (CLIMB + 140, -12.5), (CLIMB + 172, 12)):
        x, z = at(s, lat)
        o += place(G.steam(5, 1.2), x, z, 0, yy(s) + .6)
    return o


def pipes():
    def hgt(s, sd):
        if s < CAVE1 + 8:
            return 2.5
        u = (s - CAVE1 - 8) / (CANYON - 6 - CAVE1 - 8)
        if u < 1:
            return 4 + 11 * math.sin(math.pi * min(1, .12 + .8 * u)) ** .8
        v = (s - CANYON + 6) / (STRAIGHT + 34 - CANYON)
        return max(0, (4.6 if sd > 0 else 1.7) * (1 - .55 * v))
    o = G.basalt(at, yy, CAVE1 + 6, STRAIGHT + 30, hgt)
    o += G.hanging_bridge(at, yy, CAVE1 + 52, 2)
    for s, sd, h in ((CAVE1 + 34, -1, 10), (CAVE1 + 78, 1, 11), (CAVE1 + 101, -1, 9)):
        o += facing(s, sd * 8.6, G.lava_fall(h), y=yy(s))
    return o


def terrace():
    """Low organ pipes with lanterns round the finish; the view of the church
    and the camera's place behind the hero stay free."""
    o = []
    y = yy(LEN)
    for i in range(24):
        a = 15.0 * i
        rel = abs((a - r.AXIS + 180) % 360 - 180)
        if 48 < rel < 112:
            cx, cz = r.go(r.FIN, a, 12.8)
            o += [cyl(cx, 0, cz, 1.1, y + .7, '#262C42', '#36426E', .55, seg=6), cyl(cx, y + .7, cz, 1.12, .22, *SN, seg=6), ball(cx, y + 1.3, cz, .4, LAMP, LAMP, 2.4, seg=8, rings=5)]
    return o


ax = r.hv(r.AXIS)
yaw_to = lambda dx, dz: round(math.degrees(math.atan2(dx, dz)), 2)
world = dict(at=W(0, 0), label=False, keep_buildings=True)
LANDMARKS = [
    dict(id='church', name='Hallgrímskirkja', at=W(*r.TOWER), yaw=yaw_to(-ax[0], -ax[1]), parts=C.church()),
    dict(id='hall', name='Crystal Hall', along=HALL, parts=H.crystal_hall()),
    dict(id='cat', name='Yule Cat', along=CAT, parts=S.yule_cat()),
    dict(id='whale', name='Ice Whale', along=SEA0 + 150, keep_buildings=True, parts=H.whale()),
    dict(id='boat', name='Dream Boat', at=W(*r.BOAT), yaw=yaw_to(*r.hv(-62)), parts=place(H.dream_boat(), 0, 0, k=1.18)),
    dict(id='volcano', name='Eldfjall', at=W(-1130, -640), yaw=yaw_to(1, .42), parts=F.volcano(), keep_buildings=True),
    dict(id='cave', name='Ice Cave', parts=G.ice_cave(at, yy, CAVE0, CAVE1), at=W(0, 0), keep_buildings=True, label=False),
    dict(id='glacier', name='Glacier', parts=G.glacier(at, yy, CAVE0, CAVE1, lambda x, z, g=_line(UNDER - 90, UNDER + 90): g.distance(Point(x, z))), **world),
    dict(id='arch', name='Ice Gate', parts=G.street_arch(at, UNDER - 19, UNDER + 19), **world),
    dict(id='fire', name='Lava field', parts=fire(), **world),
    dict(id='pipes', name='Basalt Canyon', parts=pipes(), **world),
    dict(id='terrace', name='Terrace', parts=terrace(), **world),
    dict(id='houses', name='Houses', parts=houses(), **world),
    dict(id='banks', name='Snow banks', parts=banks(), **world),
    dict(id='lights', name='Lights', parts=lights(), **world),
    dict(id='market', name='Winter market', parts=market(), **world),
    dict(id='harbour', name='Harbour', parts=harbour(), **world),
    dict(id='deck', name='Snow on the ridge', parts=deck(), **world),
    dict(id='ice', name='Drift ice', parts=ice(), **world),
    dict(id='shore', name='Shore', parts=shore(), **world),
    dict(id='explorer', name='The Explorer', at=W(*r.go(r.TOWER, r.AXIS, -44)), yaw=yaw_to(-ax[0], -ax[1]), parts=C.explorer(), label=False, keep_buildings=True),
    dict(id='mountain', name='Table mountain', parts=F.table_mountain(-620, 1330, -1430, 250), **world),
    dict(id='hills', name='Snowy hills', parts=F.ridge(F.alps(-1000, 1400, 1330, 1240, 30, 300, 3)), **world),
]

CITY = dict(
    id='reykjavik', name='Reykjavík', country='Iceland', subtitle='Laugavegur → Crystal Hall → Hallgrímskirkja',
    blurb='Polar night: between the paws of the Yule Cat, under a leaping whale of ice, through the glacier and up to the organ of stone.',
    origin=r.ORIGIN, bbox=r.BBOX, accent='#3DFFC0', palette=['#3DFFC0', '#38D6FF', '#8A5BFF', '#FF5A6E', '#FFC65C', '#FF4FA8'], legs=r.LEGS,
    finale=dict(name='Hallgrímskirkja', short='KIRKJAN', callout='HALLGRÍMSKIRKJA IGNITED!', hud_title='REYKJAVÍK IGNITED', colors=['#3DFFC0', '#38D6FF', '#8A5BFF', '#FFFFFF', '#FFC65C', '#C77BFF']),
    landmarks=LANDMARKS,
    vehicles=[
        dict(type='SuperJeep', size=[2.3, 2.8, 5.2], weight=4, parts=V.super_jeep()),
        dict(type='SuperJeepBlue', size=[2.3, 2.8, 5.2], weight=2, parts=V.super_jeep('#1F7AF0')),
        dict(type='SnowPlough', size=[2.6, 3.3, 7.4], weight=2, parts=V.plough()),
        dict(type='CityBus', size=[2.5, 3.1, 9.7], weight=1.5, parts=V.bus()),
        dict(type='Snowmobile', size=[1.3, 2.2, 3.2], weight=3, parts=V.snowmobile()),
    ],
    carriage=dict(type='FishLorry', length=14.0, height=3.2, parts=V.fish_lorry()),
    roller=dict(name='SNJÓBOLTI', radius=1.2, parts=V.snowball()),
    swinger=dict(name='ÍSKRISTALL', radius=1.55, parts=V.ice_crystal()),
    hurdle=dict(name='KLAKI', parts=V.ice_blocks()),
    signs=['NORÐURLJÓS', 'HÖFN', 'KAFFI', 'ELDUR & ÍS', 'PYLSUR', 'GÓÐA NÓTT', 'LOPAPEYSA', 'JÓLAKÖTTUR', 'HEITT KAKÓ', 'SKÁL!', 'SNJÓR', 'ÞETTA REDDAST', 'FISKUR', 'HEITIR POTTAR', 'ÆVINTÝRI', 'VETUR'],
    road_signs=[
        dict(s=80, title='MIÐBÆR', sub=['↑ Höfnin', '→ Eldfjall'], shield='1'),
        dict(s=520, title='BANKASTRÆTI', sub=['↑ Jólaköttur', '← Tjörnin']),
        dict(s=1080, title='HÖFNIN', sub=['↑ Hvalir', '→ Trillur']),
        dict(s=2080, title='SÆBRAUT', sub=['↑ Jökull', '↑ Kirkjan'], shield='41'),
    ],
    street_walls=True, max_buildings=1500, skyline_min=200, seed=17,
    default_height=lambda t, area, u, x, z: 9.5 + 4 * u if area < 500 else 11 + 6 * u,
    theme=THEME,
)

# ------------------------------------------------------------- kit hooks
# street_walls cuts house fronts back to the corridor of the track; the same
# cut makes room for the own houses, the cat and the foot of the ridge.
_corridor, _reach = citylib.geo.corridor, citylib._reaches


def _room(track, half):
    line = lambda a, b, w: LineString([(q[0] - SX, q[1] - SZ) for q in (at(s) for s in range(int(a), int(b), 4))]).buffer(w)
    return unary_union([_corridor(track, half), *PLOTS, line(CAT - 24, CAT + 26, 17), line(CLIMB + 40, CAVE0, 34), line(CAVE0 - 4, CAVE1 + 4, 28), line(CAVE1, STRAIGHT + 30, 15), Point(r.FIN[0] - SX, r.FIN[1] - SZ).buffer(16)])


citylib.geo.corridor = _room
citylib._reaches = lambda fp, track, rr: _reach(fp, track, 36)

# nothing crosses, falls or swings inside the hall, the cave, the canyon, the
# ice gate, or below the cat and the whale; lasers stay off the climb
_animate = citylib.ob.animate
COVERED = [(UNDER, 26), (CAT, 16), (SEA0 + 150, 18), (HALL, 64), ((CAVE0 + CAVE1) / 2, (CAVE1 - CAVE0) / 2 + 8), (CAVE1 + 54, 60)]


def _careful(pop, a, b, allow=lambda kind, s: True, **k):
    def ok(kind, s):
        if kind in ('cross', 'drop', 'swing') and any(abs(s - c) < w + 12 for c, w in COVERED):
            return False
        # a trench would lie under the plates of ice and the snow
        if kind == 'pit' and any(u - 14 < s < v + 14 for u, v in ((SEA0, SEA1), (CLIMB, CAVE1), (CANYON - 8, LEN))):
            return False
        if kind == 'laser' and pop.y(s + 8) - pop.y(s - 8) > .8:
            return False
        return allow(kind, s)
    return _animate(pop, a, b, ok, **k)


citylib.ob.animate = _careful

if __name__ == '__main__':
    print({k: round(v) for k, v in dict(UNDER=UNDER, OVER=OVER, CAT=CAT, Q0=Q0, Q1=Q1, SEA0=SEA0, WHALE=SEA0 + 150, HALL=HALL, SEA1=SEA1, BEACH=BEACH, CLIMB=CLIMB, CAVE0=CAVE0, CAVE1=CAVE1, CANYON=CANYON, STRAIGHT=STRAIGHT, LEN=LEN).items()})
    print({l['id']: sum(faces(p) for p in l['parts']) for l in LANDMARKS})
    citylib.run(CITY, __file__)

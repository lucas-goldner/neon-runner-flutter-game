"""BANGKOK: Yaowarat's food stalls -> the old moat -> a park of bamboo and
lanterns -> through the great red swing -> west to the golden spires -> a teak
causeway down a lotus canal -> floating market -> flower hall -> a skyway of
paper lanterns over the Chao Phraya -> terrace facing Wat Arun.

Files: bkk_map.py (frame, legs), bkk_kit.py (short hands), bkk_wat.py (temples
and gates), bkk_town.py (streets, canal, market, lanterns), bkk_fleet.py
(vehicles, hazards), city.py (placing). All positions are design metres east /
south of bkk_map.REF, read from the OpenStreetMap extract.
Map data (c) OpenStreetMap contributors, ODbL.
"""
import math
import os
import random
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, DIR)
import bkk_fleet as f  # noqa: E402
import bkk_map as r  # noqa: E402
import bkk_town as t  # noqa: E402
import bkk_wat as w  # noqa: E402
from bkk_kit import *  # noqa: E402,F401,F403
from shapely.geometry import LineString, Point, Polygon  # noqa: E402

citylib, bl, W = r.citylib, r.bl, r.W
OSM = citylib.fetch(DIR, 'osm', r.QUERY)
THEME = dict(
    deck='bridge', facade=dict(tower='#8E7CC0', mid='#86B8A4', low='#E8D0A4'), facade_style=dict(low='classic', mid='modern', tower='modern'),
    window='#FFC878', tree='#26744A', sign_spacing=9, ped_rails=False, far_city=.8,
    look=dict(water='#5A46B4', zenith='#130A3C', middle='#5C1E74', horizon='#A83A48', glow='#FF8A2A', glow_power=.7, orb='#FFA45A', orb_size=.044, orb_height=.18, stars=.3, clouds=.66, cloud_lit='#D8527A', cloud_dark='#2A1048',
              key='#FFCFB4', key_power=1.15, ambient=[1.16, .96, 1.06], neon=[GOLD, PINK, JADE], lamp='#FFC070', trim=.3, media=.05, wetness=.6, haze=.5, saturation=1.1,
              weather='embers', fall_color='#FFA63C', ground='#2C2433', street='#26202E', pavement='#57484C', roof='#5A2E28'))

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


def face(s, side):
    """Yaw of something beside the track that looks at it."""
    return head(s) + (90 if side > 0 else -90)


# --------------------------------------------- the canal widened to a basin
BASIN = LineString(r.CANAL).buffer(34, join_style='mitre').intersection(Polygon([(-400, -402), (100, -402), (100, 296), (-400, 296)]))
ARUN = Polygon([(-1130, 215), (-850, 215), (-838, 330), (-800, 420), (-850, 492), (-1130, 492)])   # temple precinct
RIVER = Polygon([(-240, 720), (-300, 640), (-380, 590), (-480, 520), (-560, 420), (-620, 300), (-700, 150), (-820, 200), (-832, 372), (-800, 480), (-700, 590), (-560, 700), (-400, 800), (-250, 830)])
SUTHAT = Polygon([(300, -515), (445, -515), (445, -330), (300, -330)])
SPIRES = Polygon([(-640, -590), (-425, -590), (-405, -400), (-455, -330), (-640, -330)])
_build_route = citylib.build_route
HEIGHTS = {}


def _prepare(city, osm, proj):
    """Kit hook: the basin takes the place of the lanes along the canal; the
    temple precincts are rebuilt as models."""
    wps, rng = _build_route(city, osm, proj)
    P = citylib.Proj(*r.REF)
    new = []
    for e in osm:
        g = e.get('tags', {})
        if e['type'] == 'way' and 'highway' in g and len(e.get('geometry', [])) > 1:
            L = LineString([P.g(p) for p in e['geometry']])
            if L.intersects(BASIN):
                rest = L.difference(BASIN)
                e['geometry'] = []
                for k, q in enumerate(getattr(rest, 'geoms', [rest])):
                    if q.length > 8:
                        new.append(dict(e, id=92_000_000_000 + len(new), geometry=[dict(zip(('lat', 'lon'), W(*c))) for c in q.coords]))
        elif 'building' in g:
            rings = [Polygon([P.g(p) for p in q]).buffer(0) for q in citylib.rings_of(e)]
            if any(q.intersection(z).area > .12 * q.area for q in rings if q.area for z in (BASIN, ARUN, SUTHAT, SPIRES)):
                e['tags'] = {}
    osm[:] = [e for e in osm if not (e['type'] == 'way' and e.get('geometry') == [])] + new
    osm.append(dict(type='way', id=91_000_000_001, tags={'natural': 'water', 'name': 'Khlong Lot'}, geometry=[dict(zip(('lat', 'lon'), W(*c))) for c in BASIN.exterior.coords]))
    return wps, rng


def default_height(tags, area, u, x, z):
    x, z = x + SX, z + SZ
    if x > 480 and z > -20:                       # Chinatown shophouses
        return 16 + u * 19 if area < 900 else 22 + u * 14
    if x < -560:                                  # west bank
        return 6 + u * 4
    return 8 + u * 5 if area < 900 else 10 + u * 4   # old city stays low


# ================================================================== dressing
TOP_S, GATE_S = where(690, 280), where(*r.SWING)
PARK0, PARK1 = where(598, -160), where(520, -268)
CAN0, CAN1 = RNG[5][0] + 34, RNG[6][1] + 6
SALA_S, HALL_S = where(-132, 70), where(-181, 561)


def yaowarat():
    """Stalls, stacked signs, sign bridges and rows of silk lanterns."""
    o, rng = [], random.Random(5)
    end = RNG[1][0] - 6
    for i in range(13):
        s, side = 30 + i * 20.5, 1 if i % 2 else -1
        if s > end:
            break
        x, z = at(s, side * 9.0)
        o += xf(t.stall(rng, i), x, 0, z, face(s, side))
        if i % 3 != 2:
            o += t.steam(x, 1.9, z, 3.6, i * 1.7)
    words = [('SAWASDEE', PINK), ('PAD THAI', FLAME), ('SOM TAM', JADE), ('CHA YEN', FLAME), ('BAMEE', RED), ('ROTI', VIOLET), ('TOM YUM', RED), ('SANUK', PINK), ('MOO PING', JADE), ('JOK', GOLD), ('TALAT', JADE)]
    for i, (word, col) in enumerate(words):
        s, side = 19 + i * 25.0, -1 if i % 2 else 1
        x, z = at(s, side * 9.1)
        h = 1.15 if len(word) > 5 else 1.4
        o += xf(t.hanging_sign(word, col, h), x, 5.6 + (i * 7 % 3) * .8, z, head(s))
    for i in range(7):                            # lantern rows over the street
        s = 44 + i * 36.0
        a, b = at(s, -10.2), at(s + 4, 10.2)
        o += poly([(a[0], 12.6, a[1]), (*(lambda q: (q[0], 11.0, q[1]))(at(s + 2, 0)),), (b[0], 12.6, b[1])], .08, '#3A2A2A', AMBER, .4)
        for j in range(5):
            u = (j + .5) / 5
            x, z = at(s + 4 * u, -10.2 + 20.4 * u)
            o += lantern(x, 12.6 - 1.6 * (1 - abs(2 * u - 1)), z, .78, *((RED, '#FF4A22') if j % 2 == 0 else ('#FFB01E', GOLD)), 1.4)[:2]
    return o


def moat():
    """Maha Chai Road: bulb strings from side to side, parked carts."""
    o, rng = [], random.Random(8)
    a, b, k = RNG[1][0] + 40, PARK0 - 40, 0
    s = a
    while s < b:
        p, q = at(s, -9.8), at(s + (12 if k % 2 else -12), 9.8)
        o += festoon((p[0], 9.6, p[1]), (q[0], 9.6, q[1]), 1.5, [GOLD, CREAM, PINK, CREAM, JADE], 7, r=.24)
        if k % 2 == 0:
            side = 1 if k % 4 else -1
            x, z = at(s + 8, side * 9.0)
            o += xf(t.stall(rng, k // 2 + 1), x, 0, z, face(s, side))
        s += 26
        k += 1
    return o


def park():
    """Rain trees around the bamboo tunnel, lotus pond lamps."""
    o, rng = [], random.Random(3)
    a, b = PARK0 - 46, PARK1 + 66
    for i in range(16):
        s, side = a + (b - a) * i / 15, 1 if i % 2 else -1
        x, z = at(s, side * rng.uniform(15, 24))
        o += w.tree(x, z, rng.uniform(11, 15), rng, lights=(GOLD, PINK, JADE)[i % 3]) if i % 4 else w.palm(x, z, rng.uniform(11, 14), rng)
    return o


def square():
    """Lamps and parasols on the open square of the swing."""
    o = []
    for i, s in enumerate((GATE_S - 62, GATE_S - 34, GATE_S + 34, GATE_S + 62)):
        for e in (-1, 1):
            x, z = at(s, e * 9.6)
            o += t.lotus_lamp(x, z, 0, 5.2, (PINK, GOLD)[i % 2])
    return o


def old_city():
    """Bamrung Mueang Road: lotus lamps, zigzag bulbs, a street sign."""
    o, k = [], 0
    s = GATE_S + 96
    while s < RNG[4][1] - 40:
        for e in (-1, 1):
            x, z = at(s, e * 8.7)
            o += t.lotus_lamp(x, z, 0, 5.4, (GOLD, PINK)[k % 2])
        if k % 2:
            p, q = at(s + 14, -10), at(s + 26, 10)
            o += festoon((p[0], 8.9, p[1]), (q[0], 8.9, q[1]), 1.1, [GOLD, CREAM], 7, r=.24)
        s += 36
        k += 1
    return o + t.parasols(at, 1432, 1552, random.Random(9))


def causeway():
    """Planks, piles, lotus lamps and floating lamps along the basin."""
    o, rng = [], random.Random(17)
    s, k = CAN0 - 18, 0
    TEAK_F = [('#6E3C22', '#8A4A24'), ('#5E3420', '#784022'), ('#7A4628', '#945226')]
    while s < CAN1 + 10:
        x, z = at(s)
        if yy(s) > .12:
            c, e_ = TEAK_F[k % 3]
            y = yy(s) + .02                       # a board: top and two edges, no ends (loft: no stone texture)
            ends = [[(*at(s, e * 6.75, d), h) for d, h in ((-1.43, y), (1.43, y), (0, y - .3))] for e in (-1, 1)]
            o.append(loft([[(a, h, b) for a, b, h in q] for q in ends], c, e_, .22))
        s += 3.0
        k += 1
    s, k = CAN0, 0
    while s < CAN1:
        for e in (-1, 1):
            x, z = at(s, e * 7.35)
            y = yy(s)
            if k % 3 == 0:
                o += t.lotus_lamp(x, z, y, 2.7, (PINK, '#FFD27A', VIOLET, '#FF8FC8')[(k // 3 + (e > 0)) % 4])
            else:
                o += [cyl(x, -.3, z, .22, y + 1.55, '#8A5230', AMBER, .5, seg=5), box(x, y + 1.25, z, .4, .13, .4, GOLD, GOLD, 1.8)]
        s += 10.0
        k += 1
    for i in range(54):                           # floating lamps
        s = CAN0 + (CAN1 - CAN0) * (i + rng.random()) / 54
        side = 1 if i % 2 else -1
        x, z = at(s, side * rng.uniform(9.5, 27))
        o += t.krathong(x, z, .12, rng.uniform(.75, 1.25), rng.choice([PINK, '#FFB04A', '#FF8FC8', VIOLET, '#FFE0A0']))[1:]
    return o


def market():
    """Stilt houses on both sides, boats between them and the causeway."""
    o, rng = [], random.Random(23)
    a, b = RNG[6][0] + 8, RNG[6][1] - 4
    n = 6
    for i in range(n):
        for side in (-1, 1):
            s = a + (b - a) * (i + (.25 if side > 0 else .7)) / n
            wd, d = rng.uniform(8.5, 11), rng.uniform(7, 8.5)
            x, z = at(s, side * (18.6 + d / 2))
            o += xf(t.stilt_house(wd, d, i + (side > 0), rng), x, 0, z, face(s, side))
    loads = ['fruit', 'flowers', 'kitchen', 'fruit', 'roof', 'flowers']
    for i in range(12):
        side = 1 if i % 2 else -1
        s = a + (b - a) * (i + .5) / 12
        x, z = at(s, side * rng.uniform(10.6, 13.0))
        o += xf(t.longtail(rng.uniform(8.5, 10.5), (PINK, JADE, GOLD, FLAME, VIOLET)[i % 5], loads[i % 6], rng), x, .1, z, head(s) + (180 if i % 3 else 0) + rng.uniform(-9, 9))
    return o


def lotus_banks():
    """The quiet half of the canal: palms, boats and small golden stupas."""
    o, rng = [], random.Random(31)
    a, b = CAN0 + 10, RNG[6][0] - 6
    for i in range(12):
        side = 1 if i % 2 else -1
        s = a + (b - a) * i / 11
        x, z = at(s, side * rng.uniform(37, 41))
        o += w.palm(x, z, rng.uniform(11, 15), rng) if i % 3 else w.tree(x, z, rng.uniform(11, 14), rng, lights=(GOLD, PINK)[i % 2])
    for i, (s, lat, y, load) in enumerate(((a + 44, 15, 12, 'roof'), (a + 120, -14, -8, 'flowers'), (a + 190, 17, 170, 'fruit'), (a + 262, -16, 6, 'roof'))):
        x, z = at(s, lat)
        o += xf(t.longtail(10, (JADE, PINK, GOLD, VIOLET)[i], load, rng), x, .1, z, head(s) + y)
    return o


def skyway():
    """Hundreds of paper lanterns: tied to the rails, in hoops, and adrift."""
    o, rng = [], random.Random(41)
    a, b = RNG[8][0] + 30, LEN - 22
    s, k = a, 0
    while s < LEN - 150:                          # the ones that hold it up
        for e in (-1, 1):
            q = s + (5 if e > 0 else 0)
            x, z = at(q, e * 7.1)
            x2, z2 = at(q + rng.uniform(-1.5, 1.5), e * rng.uniform(8.3, 9.4))
            y = yy(q)
            top = y + rng.uniform(3.6, 6.4)
            o += [beam((x, y, z), (x2, top, z2), .045, '#6A4A2C', AMBER, .5), *sky_lantern(x2, top + 1.1, z2, rng.uniform(1.0, 1.3), rng.random())]
        s += 11.5
        k += 1
    while s < LEN - 14:                           # free view of the temple: low lotus lamps
        for e in (-1, 1):
            x, z = at(s, e * 7.3)
            o += t.lotus_lamp(x, z, yy(s), 1.25, (GOLD, PINK)[k % 2], r=.5)
        s += 9
        k += 1
    for h in range(4):                            # hoops over the track
        s = a + 210 + h * 105
        for i in range(11):
            g = math.radians(-18 + 216 * i / 10)
            x, z = at(s, 9.8 * math.cos(g))
            o += sky_lantern(x, yy(s) + 4.6 + 8.2 * math.sin(g), z, 1.05, (i % 4) / 4)
    for i in range(125):                          # adrift
        s = a + (b + 60 - a) * (i + rng.random()) / 125
        q = min(s, LEN - 1)
        lat = rng.choice((-1, 1)) * (11 + 62 * rng.random() ** 1.5)
        if s > LEN - 150 and abs(lat) < 34:       # free view of the temple
            lat = math.copysign(rng.uniform(34, 62), lat)
        x, z = at(q, lat, s - q)
        y = max(5.0, yy(q) - 9 + 40 * rng.random() ** 1.3 + abs(lat) * .12)
        o += sky_lantern(x, y, z, rng.uniform(.8, 1.5), rng.random())
    for i in range(26):                           # high above the lanes
        s = a + 40 + (b - 170 - a) * (i + rng.random()) / 26
        x, z = at(s, rng.uniform(-7, 7))
        o += sky_lantern(x, yy(s) + rng.uniform(14, 34), z, rng.uniform(.9, 1.4), rng.random())
    return o


def river_boat(L, col):
    """Express boat: long low hull, lit cabin, flat roof."""
    ring = lambda z, k, y0, y1: [(-k, y1, z), (-k * .8, y0, z), (k * .8, y0, z), (k, y1, z)]
    H = L / 2
    o = [loft([ring(-H, 1.7, .1, 1.5), ring(-H * .5, 2.2, -.2, 1.4), ring(H * .5, 2.1, -.2, 1.5), ring(H, .3, 1.2, 2.9)], '#8A3A1E', FLAME, .5, caps=True), box(0, 1.4, -H * .1, 4.0, 1.9, L * .72, '#F4E2C0', WARM, .5), box(0, 1.9, -H * .1, 4.1, 1.0, L * .69, '#FFE2A8', WARM, 1.3), box(0, 3.3, -H * .1, 4.6, .3, L * .78, col, col, .9),
         box(0, 3.2, -H * .1, 4.7, .12, L * .79, CREAM, GOLD, 1.7), box(0, 1.35, 0, 4.5, .16, L * .8, col, col, 1.6), rep(box(0, 1.8, -H * .78, 4.2, 1.1, .3, '#8A3A1E', FLAME, .4), 9, 0, 0, L * .085)]
    return o + [ball(0, 3.4, H * .92, .34, '#FFF6D8', '#FFE08A', 2.8, seg=6, rings=3)]


def river():
    """Ferries, long-tails and floating lamps on the Chao Phraya."""
    o, rng = [], random.Random(53)
    for x, z, y, L, c in ((-420, 610, 140, 26, FLAME), (-560, 640, -40, 30, '#2E7BE8'), (-690, 520, 150, 24, GOLD), (-650, 330, 160, 26, PINK), (-330, 800, 110, 30, JADE), (-760, 190, 145, 26, VIOLET)):
        o += xf(river_boat(L, c), x, 0, z, y)
    for x, z, y, c in ((-480, 690, 130, JADE), (-600, 455, 120, PINK), (-720, 430, -30, GOLD), (-380, 660, 100, VIOLET), (-745, 300, 160, FLAME)):
        o += xf(t.longtail(11, c, 'roof', rng), x, .1, z, y)
    G, pts = [('#FFB03A', .95), ('#FF8A34', .85), ('#F2605A', .65), ('#E8508A', .65), ('#FFC46A', .9)], []
    for i in range(210):                          # the river of gold: along the skyway ...
        s = RNG[8][0] + 60 + (LEN - 70 - RNG[8][0]) * (i + rng.random()) / 210
        lat = rng.choice((-1, 1)) * (16 + 100 * rng.random() ** 1.3)
        x, z = at(s, lat)
        pts.append((x, z, rng.uniform(3, 11), 90 - head(s) + 90 + rng.uniform(-12, 12)))
    for i in range(80):                           # ... and in front of the temple
        u = rng.random() ** 1.3
        pts.append((-838 + 300 * u, 372 + 150 * u + rng.gauss(0, 7 + 20 * u), rng.uniform(4, 13), 90 + 27 * u + rng.uniform(-10, 10)))
    keep = [q for q in pts if not -845 > q[0] and RIVER.contains(Point(q[0], q[1]))]
    return o + t.glints(keep, rng, G)


def west_bank():
    """Quay, salas and trees at the foot of Wat Arun."""
    o, rng = [], random.Random(61)
    Q = [(-812, 214), (-822, 262), (-833, 318), (-832, 372), (-820, 430), (-806, 470)]
    o += w.white_wall(Q, 1.9, lamp=False)
    pad = lambda x0, z0, x1, z1, y, c, e, g: loft([[(x0, y, z0), (x1, y, z0)], [(x0, y, z1), (x1, y, z1)]], c, e, g)
    o += [pad(-985, 292, -836, 446, .12, '#3E2C22', FLOOD_, .07), pad(-896, 360, -836, 376, .2, '#B88A52', FLOOD_, .36)]
    for a, b in ((300, 352), (384, 438)):         # lawns with a gold edge
        o += [pad(-890, a, -846, b, .2, '#1C5A2C', '#2FA848', .16), *poly([(-890, .3, a), (-846, .3, a), (-846, .3, b), (-890, .3, b), (-890, .3, a)], .4, '#FFE2A0', GOLD, 1.2)]
    for i in range(6):                            # the lit way from the quay to the stairs
        for z in (358.5, 377.5):
            o += t.lotus_lamp(-841 - 10.5 * i, z, 0, 2.6, (GOLD, PINK)[i % 2], r=1.1)
    for i, (x, z) in enumerate(((-846, 300), (-843, 440))):   # riverside salas
        o += xf(w.hall(9, 11, 4.2, 2, lite=True), x, 0, z, 90)
    for x, z in ((-862, 262), (-872, 236), (-858, 474), (-880, 492), (-893, 250), (-905, 500), (-852, 336), (-850, 404), (-1000, 236), (-1012, 480)):
        o += w.tree(x, z, rng.uniform(10, 14), rng, lights=GOLD) if rng.random() < .6 else w.palm(x, z, rng.uniform(12, 16), rng)
    return o


def spires():
    """The walled city of golden spires, straight ahead of Kanlayanamaitri
    Road: bell stupa, tiered library spire, jade prang, tiled halls."""
    o = xf(w.chedi(60), -548, 0, -420) + xf(w.mondop(58), -520, 0, -476) + xf(w.small_prang(54), -500, 0, -392) + xf(w.hall(20, 40, 12, 3, lite=True), -470, 0, -500, 90) + xf(w.hall(16, 30, 9, 2, lite=True), -470, 0, -412, 96)
    return o


def suthat():
    """The cloister and great hall south of the swing."""
    a = 7.0
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    q = lambda u, v: (390 + u * c - v * s, -454 + u * s + v * c)
    ring = [q(-47, -50), q(47, -50), q(47, 50), q(-47, 50), q(-47, -50)]
    o = w.white_wall(ring, 5.0, roof=True) + xf(w.hall(28, 44, 14, 3), 390, 2.0, -454, -a) + [box(390, 0, -454, 44, 2.0, 60, '#D8C4A0', FLOOD_, .45, yaw=-a)]
    return o + xf(w.hall(20, 62, 11, 3, lite=True), 378, 0, -368, 90 - a)


FLOOD_ = w.FLOOD


def ratchabophit():
    """Golden bell stupa in its round cloister, small stupas by the canal."""
    o = xf(w.chedi(50), -20, 4, -246) + [lathe(-20, 0, -246, [[27, 0], [27, 4.6], [24, 7.4], [20, 5.2]], ORANGE_, '#FF7418', .55, seg=22), cyl(-20, 0, -246, 27.4, 4.4, '#FFF4E0', '#FFC98A', .55, seg=22), lathe(-20, 0, -246, [[27.9, 4.4], [27.9, 4.75], [27, 4.75]], CREAM, GOLD, 1.4, seg=22)]
    o += xf(w.hall(15, 22, 9, 2, lite=True), -20, 0, -282, 180)
    for i, (x, z, h) in enumerate(((-80, -272, 15), (-81, -249, 13), (-82, -226, 16), (-82, -203, 13), (-81, -181, 15))):
        o += xf(w.mini_chedi(h, *(('#FFF0D0', '#FFD49A'), ('#F2B63C', GOLD))[i % 2]), x, 0, z)
    return o + w.white_wall([(-91, -300), (-93, -172)], 2.6)


ORANGE_ = w.ORANGE_T


def ratchapradit():
    o = xf(w.maha_chedi(30, '#1F9A84', JADE, plan=w.red12), -214, 0, -292) + xf(w.hall(12, 20, 8, 3, lite=True), -196, 0, -262, 90)
    return o + w.white_wall([(-172, -312), (-172, -240)], 2.8)


def wat_pho():
    o = []
    for x, z, c in ((-558, 65, ('#1F9A84', JADE)), (-571, 91, ('#3A6AD8', '#5A8CFF')), (-551, 84, ('#F2B63C', GOLD)), (-540, 108, ('#FFF0D0', '#FFD49A'))):
        o += xf(w.maha_chedi(46, *c, plan=w.red12), x, 0, z)
    return o + xf(w.hall(24, 40, 11, 3, lite=True), -455, 0, 55, 100)


def landmark(i, name, parts, **k):
    return dict(id=i, name=name, at=W(0, 0), parts=parts, label=False, keep_buildings=True, **k)


def own(i, name, parts, at, label=True, **k):
    """A model written in design metres, moved to its own origin so that the
    map label and the sight lines know where it stands."""
    return dict(id=i, name=name, at=W(*at), parts=xf(parts, -at[0], 0, -at[1]), label=label, **k)


def over(s, parts):
    x, z = at(s)
    return xf(parts, x, 0, z, head(s))


LANDMARKS = [
    dict(id='arun', name='Wat Arun', at=W(*r.PRANG), yaw=90, keep_buildings=True, parts=w.wat_arun()),
    dict(id='lotus', name='Lotus terrace', at=W(*r.FIN), label=False, keep_buildings=True, parts=w.lotus_podium()),
    dict(id='swing', name='Giant Swing', along=GATE_S, parts=w.giant_swing()),
    own('suthat', 'Wat Suthat', suthat(), (390, -430), keep_buildings=True),
    own('spires', 'Golden Spires', spires(), (-520, -440), keep_buildings=True, scale=1.6),
    own('ratchabophit', 'Wat Ratchabophit', ratchabophit(), (-20, -246)),
    own('ratchapradit', 'Jade Stupa', ratchapradit(), (-205, -280), label=False),
    own('pho', 'Wat Pho', wat_pho(), (-545, 85)),
    dict(id='sala', name='Floating Market', along=SALA_S, on_deck=True, parts=t.sala_gate('TALAT NAM')),
    dict(id='hall', name='Flower Market', along=HALL_S, parts=t.flower_hall()),
    # high over the track, so placed in the world: `along` would clear the hazards under them
    landmark('sign1', 'Yaowarat sign', over(112, t.sign_bridge('YAOWARAT', RED))),
    landmark('sign2', 'Night market sign', over(RNG[4][0] + 34, t.sign_bridge('PHRA NAKHON', RED, h=1.9))),
    landmark('bridge1', 'Teak bridge', over(where(-124.5, -290), t.teak_bridge(PINK))),
    landmark('bridge2', 'Teak bridge', over(where(-130, 175), t.teak_bridge(JADE))),
    dict(id='cables', name='Cable bridge', at=W(-1010, -760), yaw=-12, label=False, keep_buildings=True, parts=t.cable_bridge()),
    landmark('tunnel', 'Bamboo tunnel', t.bamboo_tunnel(at, yy, PARK0, PARK1)),
    landmark('yaowarat', 'Yaowarat', yaowarat()),
    landmark('moat', 'Maha Chai', moat()),
    landmark('park', 'Park', park()),
    landmark('square', 'Square', square()),
    landmark('oldcity', 'Old city', old_city()),
    landmark('causeway', 'Causeway', causeway()),
    landmark('banks', 'Lotus banks', lotus_banks()),
    landmark('market', 'Market', market()),
    landmark('skyway', 'Skyway', skyway()),
    landmark('river', 'River', river()),
    landmark('westbank', 'West bank', west_bank()),
]
for lm in LANDMARKS:
    lm['parts'] = slim(lm['parts'])

CITY = dict(
    id='bangkok', name='Bangkok', country='Thailand', subtitle='Yaowarat → Floating Market → Wat Arun',
    blurb='Out of the steam of Chinatown, through the great red swing, down a canal of lotus lamps and up a skyway of paper lanterns to the Temple of Dawn.',
    origin=r.ORIGIN, bbox=r.BBOX, accent='#FFB42E', palette=PALETTE, legs=r.LEGS,
    finale=dict(name='Wat Arun', short='Temple of Dawn', callout='TEMPLE OF DAWN AGLOW!', hud_title='BANGKOK AGLOW', colors=[GOLD, PINK, JADE, CREAM, VIOLET, FLAME]),
    landmarks=LANDMARKS,
    vehicles=[*(v for v in f.FLEET if v['type'] != 'TukTukGreen'), f.SONGTHAEW], carriage=f.TRAM, roller=f.ROLLER, swinger=f.SWINGER, hurdle=f.HURDLE,
    signs=['YAOWARAT', 'SAWASDEE', 'PAD THAI', 'SOM TAM', 'TALAT NAM', 'NAM KHAENG SAI', 'CHA YEN', 'MOO PING', 'TOM YUM', 'SANUK', 'ROTI KLUAY', 'KHAO MAN GAI', 'DOK MAI', 'MAI PEN RAI', 'TUK TUK', 'KHANOM BUEANG'],
    road_signs=[
        dict(s=60, title='YAOWARAT', sub=['↑ Old City', '→ Talat Noi'], shield='1'),
        dict(s=830, title='SAO CHINGCHA', sub=['↑ Giant Swing', '← Lantern Garden']),
        dict(s=1420, title='PHRA NAKHON', sub=['↑ Golden Spires', '← Talat Nam']),
        dict(s=2600, title='PAK KHLONG', sub=['↑ Flower Market', '→ Chao Phraya']),
    ],
    theme=THEME, default_height=default_height, street_walls=True, max_buildings=1700, skyline_min=70, seed=37, query=r.QUERY,
    far_clear=[(W(-1700, 340), 620)], tree_clear=[(W(-860, 369), 48)],
)
citylib.build_route = _prepare

if __name__ == '__main__':
    n = 0
    for lm in LANDMARKS:
        k = len(citylib.expand(lm['parts']))
        n += k
        print(f'{lm["id"]} {k}', end=', ')
    print('total', n)
    citylib.run(CITY, __file__)

"""SAN FRANCISCO: through the Dragon Gate and over the lantern hills of
Chinatown -> Columbus Avenue in North Beach and through the cable-car winding
house -> up past the painted ladies and the crooked flower street -> the crest
of Russian Hill with the whole bay ahead -> down the Hyde Street cable line to
the old ships -> up onto the red bridge, through its first tower, to a balcony
over a sea of fog.

Files: sf_route.py (frame, line, hills), sf_hills.py (slopes, houses,
flowers), sf_places.py / sf_bay.py (landmarks), sf_fleet.py (vehicles and
obstacles), sf_kit.py (shorthands), city.py (placing).
Map data (c) OpenStreetMap contributors, ODbL.
"""
import math
import os
import random
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, DIR)
from shapely.geometry import Polygon  # noqa: E402

import sf_bay as bay  # noqa: E402
import sf_fleet as fleet  # noqa: E402
import sf_hills as hills  # noqa: E402
import sf_places as pl  # noqa: E402
import sf_route as r  # noqa: E402
from sf_kit import *  # noqa: E402,F401,F403

citylib, W, S, at, yy, head = r.citylib, r.W, r.S, r.at, r.yy, r.head
side = hills.side


def flat(o):
    return [q for p in o for q in (flat(p) if isinstance(p, list) else [p])]


# ------------------------------------------------------------------ dressing
def chinatown():
    """Strings of lanterns, tiled awnings and balconies over the climbs."""
    o, rng = [], random.Random(5)
    s, k = S['bush'] + 24, 0
    while s < S['broadway'] - 8:
        y = yy(s)
        a, b = at(s, -9.9), at(s + (5 if k % 2 else -5), 9.9)
        P = sag((a[0], y + 11.2, a[1]), (b[0], y + 11.2, b[1]), 1.5, 6)
        o.append(tube(P[::2], .06, GOLD, GOLD, .9, n=3))
        for i, q in enumerate(P[1:-1]):
            c = [RED, RED, GOLD, RED, '#FF6A3C'][(i + k) % 5]
            o.append(lantern(*q, .64, c, 1.2, tail=i % 2 == 0))
        s += 22
        k += 1
    for e in (-1, 1):
        s, k = S['bush'] + 30 + (6 if e > 0 else 0), 0 if e > 0 else 1
        while s < S['broadway'] - 16:
            w = rng.uniform(8.5, 11)
            if not hills.gap(s + w / 2, w / 2 + 2.5):
                o.append(pl.shop_front(side(s + w / 2, e, 10.15), w, k, rng))
                k += 1
                s += w + rng.uniform(8, 15)
            else:
                s += 4
    return o


def north_beach():
    """Cafes under striped awnings, bands of green, white and red on the lamp
    posts, bulbs over the avenue."""
    o, rng = [], random.Random(12)
    a, b = S['columbus'] + 34, BARN - 52
    for e in (-1, 1):
        s, k = a, 0
        while s < b:
            park = e > 0 and S['union'] - 12 < s < S['filbert'] + 4
            if park:
                s += 8
                continue
            w = rng.uniform(8, 12)
            o.append(pl.cafe(side(s, e, 10.1), w, k))
            s += w + rng.uniform(10, 18)
            k += 1
    s, k = a - 10, 0
    while s < b + 20:
        p, q = at(s, -9.3), at(s + (9 if k % 2 else -9), 9.3)
        for m in (p, q):
            o += [beam((m[0], 0, m[1]), (m[0], 10.4, m[1]), .2, INK), beam((m[0], 1.6, m[1]), (m[0], 1.6 + .5, m[1]), .34, '#1E8E5A', '#2FC080', 1.2), beam((m[0], 2.1, m[1]), (m[0], 2.1 + .5, m[1]), .34, WHITE, WHITE, 1.2), beam((m[0], 2.6, m[1]), (m[0], 2.6 + .5, m[1]), .34, '#D0342C', '#FF4A3C', 1.2)]
        P = sag((p[0], 10.3, p[1]), (q[0], 10.3, q[1]), 1.5, 7)
        o += [ball(*v, .26, WHITE, [LAMP, LAMP, MINT, LAMP, ROSE][(i + k) % 5], 2.4, seg=5, rings=3) for i, v in enumerate(P[1:-1])]
        o.append(tube([P[0], P[3], P[4], P[7]], .05, INK, n=3))
        s += 29
        k += 1
    return o


def russian_hill():
    """Painted ladies up Lombard Street, plainer cousins down Hyde Street."""
    o = []
    a, b = S['lombard'] + 44, r.CROOK0 - 8
    o.append(hills.row(a, b, 1, 1, 7.6))
    o.append(hills.row(a, b, -1, 4, 7.6))
    rng = random.Random(31)
    for e, k in ((1, 2), (-1, 6)):
        o.append(hills.row(S['crest'] + (40 if e > 0 else 102), S['francisco'] - 4, e, k, 8.4, 1, rng, 8.6, 10.2))
        o.append(hills.row(S['francisco'] + 10, S['north_point'], e, k + 3, 10.0, 0, rng, 7.6, 9.4))
    o.append(hills.crooked_houses())
    return o


def wharf_roofs():
    """Lit sheds of the waterfront east of Hyde Street: from the crest they
    fill the shore between the hill and the bay."""
    o, n = [], 0
    for e in OSM:
        if 'building' not in e.get('tags', {}) or e['type'] != 'way':
            continue
        g = [((p['lon'] - r.REF[1]) * r._K, -(p['lat'] - r.REF[0]) * r._M) for p in e['geometry']]
        x, z = sum(p[0] for p in g) / len(g), sum(p[1] for p in g) / len(g)
        if not (-1185 < x < -560 and -2330 < z < -1440):
            continue
        ar = abs(citylib.area2(g)) / 2
        if ar < 650 or min(math.dist((x, z), at(s)) for s in range(1700, 3100, 20)) < 128:
            continue
        g = citylib.simplify(g, 5.0)[:-1]
        if not 3 < len(g) + 1 < 12:
            continue
        h = 8 + (e['id'] % 7)
        c, m = [('#8A6A7A', '#B06A6A'), ('#6A6A92', '#7A70B0'), ('#A08070', '#D08A60')][e['id'] % 3]
        o += [prism(g, 0, h * .45, c, m, .3), prism(g, h * .45, h * .66, '#FFD8A0', WARM, .6), prism(g, h * .66, h, c, m, .3)]
        n += 1
    return o


BARN = S['greenwich'] + 60
HP = 200                                      # houses of the barn give way
OSM = citylib.fetch(DIR, 'osm', citylib.standard_query(r.BBOX))

# ---------------------------------------------------------------- landmarks
PYR = at(S['washington'] + 14, 84)
FLAT = (-171.0, -925.0)
world = dict(at=W(0, 0), label=False, keep_buildings=True)
bridge_yaw = round(180 - math.degrees(r.BH), 2)


def tilted_car(s, e, facing, name):
    """A cable car standing on the slope at the kerb."""
    dy = (yy(s + 5) - yy(s - 5)) / 10
    x, z = at(s, e * 8.45)
    return dict(id=name, name='Cable car', label=False, keep_buildings=True, at=W(x, z), y=round(yy(s) + .15, 2), yaw=round(head(s) + (0 if facing > 0 else 180), 2),
                parts=hills.tilted(fleet.cable_car_parts(), -math.degrees(math.atan(dy)) * facing))


ISLAND = (-1540.0, -3090.0)
LANDMARKS = [
    dict(id='gate', name='Dragon Gate', along=S['bush'], parts=flat(pl.dragon_gate())),
    dict(id='pyramid', name='The Pyramid', at=W(*PYR), yaw=round(head(400), 1), parts=flat(pl.pyramid())),
    dict(id='flatiron', name='Copper Corner', at=W(*FLAT), yaw=152, parts=flat(pl.flatiron())),
    dict(id='church', name='Twin Spires', at=W(-463, -1246), yaw=-9, parts=flat(pl.twin_spires())),
    dict(id='telegraph', name='Telegraph Hill', at=W(-104, -1318), yaw=0, parts=flat(pl.telegraph_hill())),
    dict(id='barn', name='Winding House', along=BARN, parts=flat(pl.winding_house(82.0))),
    dict(id='crooked', name='Crooked Street', at=W(0, 0), keep_buildings=True, label=False, parts=flat(hills.crooked())),
    dict(id='pier_gate', name='Fog City Pier', along=S['beach'] + 26, parts=flat(bay.crab_gate())),
    dict(id='carousel', name='Carousel', label=False, at=W(*at(S['jefferson'] - 6, -27)), parts=flat(bay.carousel())),
    dict(id='ship', name='Square-rigger', at=W(*r.bridge(114, -31)), yaw=bridge_yaw, parts=flat(bay.square_rigger())),
    dict(id='steamer', name='Steam Ferry', label=False, at=W(*r.bridge(205, 40)), yaw=bridge_yaw + 6, parts=flat(bay.ferry_steamer())),
    dict(id='tower1', name='The Red Bridge', at=W(*r.bridge(r.T1)), yaw=bridge_yaw, keep_buildings=True, parts=flat(bay.tower())),
    dict(id='tower2', name='North Tower', at=W(*r.bridge(r.T1 + r.SPAN)), yaw=bridge_yaw, label=False, keep_buildings=True, parts=flat(bay.tower())),
    dict(id='island', name='Lighthouse Island', at=W(*ISLAND), yaw=-8, parts=flat(bay.lighthouse_island())),
    tilted_car(S['chestnut'] - 34, 1, -1, 'car1'), tilted_car(S['francisco'] - 38, -1, 1, 'car2'),
    dict(id='pagodas', name='Pagodas', parts=flat([pl.pagoda_tower(Frame(*(lambda q: (q[0], yy(s) - 1, q[1]))(at(s, l)), head(s)), h, w) for s, l, h, w in
                                                  ((S['california'] + 14.5, -15.5, 13, 9), (S['california'] + 14.5, 15.5, 11, 8), (S['washington'] + 12.5, -14.5, 9, 8))]), **world),
    dict(id='slopes', name='Hills', parts=flat(hills.slopes() + hills.side_streets()), **world),
    dict(id='chinatown', name='Lanterns', parts=flat(chinatown()), **world),
    dict(id='beach', name='North Beach', parts=flat(north_beach()), **world),
    dict(id='ladies', name='Painted Row', parts=flat(russian_hill() + hills.terrace() + hills.garden_trees()), **world),
    dict(id='cable', name='Cable line', parts=flat(hills.cable_line(S['crest'] + 26, S['beach'] - 8)), **world),
    dict(id='wharf', name='Wharf', parts=flat(wharf_roofs()), **world),
    dict(id='docks', name='Sea lions', parts=flat(bay.sea_lion_docks() + bay.pier_life()), **world),
    dict(id='steel', name='Bridge steel', parts=flat(bay.bridge_steel() + bay.view_deck()), **world),
    dict(id='headlands', name='Headlands', parts=flat(bay.headlands()), **world),
    dict(id='fog', name='Fog', parts=flat(bay.fog()), **world),
    dict(id='beam', name='Beam', parts=flat(bay.beam_of_light((ISLAND[0] + 56, 62.5, ISLAND[1] + 4), 243, 1350, 60) + bay.beam_of_light((ISLAND[0] + 56, 62.5, ISLAND[1] + 4), 63, 900, 42)), **world),
]
LANDMARKS = [l for l in LANDMARKS if l['parts']]
_bx, _bz = at(S['broadway'] + 14, 4)
LANDMARKS.append(dict(id='books', name='Flying books', label=False, keep_buildings=True, at=W(_bx, _bz), y=12, yaw=round(head(S['broadway'])), parts=flat(pl.flying_books(26, 11, 30, 0, 9))))

THEME = dict(
    deck='bridge', facade=dict(tower='#9A9CC8', mid='#C99A8E', low='#D8AC90'), facade_style=dict(low='classic', mid='classic', tower='modern'),
    window='#FFD29A', tree='#2F7A5C', sign_spacing=9, ped_rails=True, far_city=.55,
    look=dict(zenith='#121238', middle='#43397E', horizon='#D9784E', glow='#FF8A48', glow_power=.6, orb='#FFF4E0', orb_size=.012, orb_height=.3, stars=.5, clouds=.36,
              cloud_lit='#E08A7E', cloud_dark='#2A2456', key='#D8CCFF', key_power=1.15, ambient=[1.05, .98, 1.08], neon=[ORANGE, MINT, LAV], lamp='#FFCE90', trim=.3, media=.05,
              wetness=.35, haze=.5, saturation=1.08, weather='clear', street='#2A2840', pavement='#544C62', ground='#2C2A44', roof='#2E2A44'))

CITY = dict(
    id='san_francisco', name='San Francisco', country='United States', subtitle='Dragon Gate → Russian Hill → The Red Bridge',
    blurb='Hang on tight: lantern hills, a street of flowers, a cable car to the sea, and a red bridge over the fog.',
    origin=r.ORIGIN, bbox=r.BBOX, accent=ORANGE, palette=PALETTE, legs=r.LEGS,
    finale=dict(name='The Red Bridge', callout='THE RED BRIDGE IGNITED!', hud_title='FOG CITY IGNITED', colors=[ORANGE, GOLD, ROSE, CREAM, LAV, MINT]),
    landmarks=LANDMARKS,
    vehicles=[
        dict(type='HillCab', size=[1.94, 2.02, 4.6], weight=4, parts=flat(fleet.yellow_cab())),
        dict(type='StreetcarVan', size=[2.16, 2.7, 5.0], weight=3, parts=flat(fleet.street_van())),
        dict(type='RoseConvertible', size=[1.98, 1.35, 5.0], weight=3, parts=flat(fleet.convertible())),
        dict(type='BreadTricycle', size=[1.7, 1.7, 2.9], weight=2, parts=flat(fleet.cargo_bike())),
        dict(type='DriverlessPod', size=[2.04, 2.25, 3.3], weight=3, parts=flat(fleet.pod())),
    ],
    carriage=dict(type='CableCar', length=12.6, height=3.2, parts=flat(fleet.cable_car_parts())),
    roller=dict(name='SOURDOUGH', radius=1.15, parts=flat(fleet.sourdough())),
    swinger=dict(name='BELL BUOY', radius=1.3, parts=flat(fleet.bell_buoy())),
    hurdle=dict(name='CRAB CRATES', parts=flat(fleet.crab_crates())),
    signs=['DIM SUM', 'NORTH BEACH', 'FOG CITY', 'CHOW FUN', 'HOLD THE RAIL', 'BAO & BUN', 'GELATO', 'UPHILL CLUB', 'CIOPPINO', 'STEEP GRADE', 'LUCKY TEA', 'ESPRESSO', 'CRAB SHACK', 'SOURDOUGH', 'MISTY BAR', 'MAHJONG'],
    road_signs=[
        dict(s=40, title='CHINATOWN', sub=['↑ Grant Avenue', '→ Financial Dist']),
        dict(s=1010, title='NORTH BEACH', sub=['↑ Columbus Ave', '→ Telegraph Hill']),
        dict(s=1470, title='RUSSIAN HILL', sub=['↑ Lombard Street', '← Steep grade']),
        dict(s=2830, title='HYDE ST PIER', sub=['↑ The Red Bridge', '→ Sea lions'], shield='101'),
    ],
    theme=THEME, max_buildings=1500, skyline_min=70, seed=47, street_walls=True, street_half=10.2,
    skip_buildings=[24222973, 165579428, 28824850, 29902626],
)

# ------------------------------------------------------------- kit hooks
citylib.build_route = r.build_route
_corridor = citylib.geo.corridor


def corridor(track, half):
    """House fronts stand further back where this level brings its own."""
    lane = _corridor(track, half)
    wide = [(S['lombard'] + 40, r.CROOK0 - 2, 14.2), (S['crest'] + 34, S['north_point'] + 4, 14.2), (r.CROOK0 - 2, S['crest'] - 16, 26.0), (BARN - 43, BARN + 43, 12.6)]
    for a, b, w in wide:
        pts = [(at(s)[0] - r.START[0], at(s)[1] - r.START[1]) for s in range(int(a), int(b), 4)]
        lane = lane.union(_corridor(pts, w))
    # the look-out garden west of the crest
    c = S['crest']
    ring = [at(c - 20, -7)] + [at(c - 20 + 15 * i, -118) for i in range(9)] + [at(c + 100, -7)]
    return lane.union(Polygon([(x - r.START[0], z - r.START[1]) for x, z in ring]).buffer(0))


citylib.geo.corridor = corridor

if __name__ == '__main__':
    citylib.run(CITY, __file__)

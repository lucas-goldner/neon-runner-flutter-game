"""Hong Kong: Ladies' Market -> Dundas Street -> a bamboo skyway over Portland
Street -> Temple Street night market -> Jordan Road -> a flyover through the
neon canyon of Nathan Road -> Tsim Sha Tsui -> the old railway clock tower ->
a terrace on Victoria Harbour, facing the lights of Hong Kong Island.

hk_map.py prepares the OpenStreetMap extract (harbour, street fronts),
hk_neon.py holds frames and neon lettering, hk_places.py the landmarks and
hk_fleet.py everything that moves.
Map data (c) OpenStreetMap contributors, ODbL.
"""
import gzip
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import citylib  # noqa: E402
import hk_fleet as fleet  # noqa: E402
import hk_map  # noqa: E402
import hk_places as hk  # noqa: E402
from hk_neon import (BLUE, CYAN, Fr, GOLD, JADE, LIME, MAGENTA, ORANGE, RED, VIOLET, WARM, WHITE,  # noqa: E402
                     blade, board, lightbox, pawn, text_width)

ORIGIN = (22.31870, 114.17070)
BBOX = (22.2865, 114.1610, 22.3240, 114.1795)
PROJ = citylib.Proj(*ORIGIN)
QUAY = 3290.0  # z of the island shore in the level, about 390 m from the finale

# Street centrelines read from the extract (OSM). Portland Street and Temple
# Street are cut up by one-way junctions, so every leg follows its own points.
LEGS = [
    dict(name="Ladies' Market", local='Tung Choi Street', mode='line', mix=['gauntlet', 'traffic'],
         via=[(22.31870, 114.17070), (22.318, 114.17084), (22.317, 114.17105), (22.316, 114.17125), (22.31555, 114.17134)]),
    dict(name='Dundas Street', mode='line', via=[(22.31555, 114.17130), (22.31534, 114.1700), (22.31523, 114.16956)]),
    dict(name='Bamboo Skyway', local='Portland Street', mode='line', height=7.2, deck='steel',
         via=[(22.3152, 114.16955), (22.314, 114.1698), (22.313, 114.1700), (22.312, 114.17022)]),
    dict(name='Temple Street', mode='line', via=[(22.3119, 114.17010), (22.311, 114.17026), (22.3102, 114.17041)]),
    dict(name='Banyan Square', local='Yung Shu Tau', mode='line',
         via=[(22.3102, 114.17041), (22.3093, 114.17048), (22.3083, 114.17045)]),
    dict(name='Night Market', local='Temple Street', mode='line', mix=['yard', 'gauntlet'],
         via=[(22.3083, 114.17045), (22.308, 114.17038), (22.307, 114.17012), (22.306, 114.16986), (22.3053, 114.16968)]),
    dict(name='Jordan Road', mode='line', via=[(22.30535, 114.1697), (22.30527, 114.1705), (22.30529, 114.1716)]),
    dict(name='Golden Mile', local='Nathan Road', mode='line', height=9.0, deck='concrete',
         via=[(22.3053, 114.17163), (22.304, 114.17173), (22.303, 114.17179), (22.302, 114.17186), (22.3013, 114.17191)]),
    dict(name='Park Lane Skyway', local='Nathan Road', mode='line', height=12.0, deck='concrete',
         via=[(22.3013, 114.17191), (22.300, 114.1720), (22.299, 114.172075), (22.2980, 114.17214)]),
    dict(name='Tsim Sha Tsui', local='Nathan Road', mode='line',
         via=[(22.2980, 114.17214), (22.297, 114.172215), (22.296, 114.172285), (22.29468, 114.17238)]),
    dict(name='Salisbury Road', mode='line',
         via=[(22.29470, 114.1724), (22.29464, 114.1710), (22.2946, 114.1705), (22.29452, 114.1700), (22.29445, 114.16945)]),
    dict(name='Harbour Terrace', mode='line', height=11, ramp=132, deck='bridge',
         via=[(22.2945, 114.16942), (22.2942, 114.16943), (22.29354, 114.16970), (22.29262, 114.16998)]),
]
PALETTE = [MAGENTA, CYAN, JADE, GOLD, RED, VIOLET]

# ---------------------------------------------------------------- the map
OSM = hk_map.retag(citylib.fetch(HERE, 'osm', citylib.standard_query(BBOX)))
_BOX = ','.join(f'{v:.5f}' for v in BBOX)
# shoreline, piers and sights, which the standard extract leaves out
PLACES = citylib.fetch(HERE, 'osm_places', f'''[out:json][timeout:240];
(
  way["natural"="coastline"]({_BOX});
  way["man_made"="pier"]({_BOX});
  relation["man_made"="pier"]({_BOX});
  nwr["tourism"~"^(attraction|museum|viewpoint|artwork)$"]({_BOX});
  nwr["historic"]({_BOX});
  nwr["amenity"~"^(place_of_worship|marketplace|theatre|arts_centre)$"]({_BOX});
  way["building:part"]["height"]({_BOX});
  way["highway"]["bridge"="yes"]({_BOX});
);
out geom;''')
ROUTE, RNG = hk_map.route_of(dict(legs=LEGS, theme={}), OSM, PROJ)
S = {leg['name']: r for leg, r in zip(LEGS, RNG)}
SEA = hk_map.harbour(PLACES, PROJ, 22.2880)
VIADUCT = hk_map.named_lines(OSM, PROJ, 'Gascoigne Road Flyover', (22.3086, 114.1689, 22.3096, 114.1716))
CITYMAP = hk_map.widen(hk_map.drop_under(OSM, VIADUCT, PROJ), ROUTE, PROJ) + [SEA]
WALLS = hk_map.Walls(CITYMAP, PROJ, ROUTE)
_fetch = citylib.fetch
citylib.fetch = lambda d, name, q, tries=8: CITYMAP if name == 'osm' else _fetch(d, name, q, tries)


def ll(x, z):
    return (PROJ.lat - z / PROJ.mlat, PROJ.lon + x / PROJ.mlon)


def s_at(lat, lon):
    x, z = PROJ.ll(lat, lon)
    return ROUTE.project(x, z, 0, ROUTE.s[-1])


def move(parts, dx, dz):
    out = []
    for p in parts:
        p = dict(p)
        for k in ('pos', 'from', 'to'):
            if k in p:
                p[k] = [round(p[k][0] - dx, 2), p[k][1], round(p[k][2] - dz, 2)]
        if 'points' in p:
            p['points'] = [[round(a - dx, 2), round(b - dz, 2)] for a, b in p['points']]
        out.append(p)
    return out


def world(id, name, parts, at=None, **k):
    """Landmark whose parts are given in level coordinates."""
    x, z = at or (0.0, 0.0)
    k.setdefault('keep_buildings', True)
    return dict(id=id, name=name, at=ll(x, z), parts=move(parts, x, z), label=bool(at), **k)


def deck(s):
    return hk.on(ROUTE, s)


# ---------------------------------------------------------------- the signs
CJK = ['茶大吉', '金福', '酒天', '旺角', '粥火', '福吉大', '冰茶', '米中', '天福', '酒金吉']
WORDS = ['DIM SUM', 'NGA YIN', 'NAI CHA', 'YUM CHA', 'SIU MAI', 'JUK', 'BAAK FAAN', 'HAR GOW', 'MAHJONG', 'GAU LUNG',
         'YE SI', 'HO SIK!', 'CHA SIU', 'BING SUT', 'DAAN TAAT', 'GUM', 'YU DAAN', 'LAAI CHA', 'SAUNA', 'TAILOR']
TRIOS = [(MAGENTA, GOLD, WHITE), (JADE, RED, GOLD), (CYAN, MAGENTA, GOLD), (RED, GOLD, WHITE), (GOLD, RED, CYAN), (VIOLET, CYAN, WHITE),
         (ORANGE, WHITE, GOLD), (BLUE, MAGENTA, GOLD)]


def canyon(ranges, seed=5):
    """Neon hung out over the street from the real facades, in layers."""
    r = random.Random(seed)
    o, i, w = [], r.randrange(20), 0
    for a, b, step in ranges:
        s, side = a, 1
        last = {1: None, -1: None}
        while s < b:
            q = s + r.uniform(-1.5, 1.5)
            f = deck(q)
            hit = WALLS.at(q, side, 14)
            s += step
            side = -side
            if hit is None or hit[0] > 21:
                continue
            wall, top = hit[0], hit[1] - f.o[1]
            i += 1
            trio = TRIOS[(i * 3 + r.randrange(2)) % len(TRIOS)]
            k = r.random()
            room = wall - 6.9  # what fits beside the lanes
            low = 9.0 + r.uniform(0, 1.2) + (2.6 if last[side] and last[side] < 10.5 else 0)
            if k < .4:
                size = 1.45 if room < 3.6 else r.uniform(1.8, 2.3)
                chars = CJK[i % len(CJK)]
                sv = len(chars) * (size + .55) + .7
                beside = size + 1.35 < room
                v0 = r.uniform(4.4, 6.5) if beside and r.random() < .6 else low
                if v0 + sv > top + 3:
                    chars, sv = chars[:2], 2 * (size + .55) + .7
                o += blade(f, side, wall, v0 + sv / 2, chars, trio, size, 0 if v0 < 8 else r.uniform(0, min(3.2, wall - 5)))
                last[side] = v0
            elif k < .53:
                o += pawn(f, side, wall, low + 3.4, .95, r.uniform(0, max(.1, wall - 8.0)))
                last[side] = low
            else:
                word = WORDS[w % len(WORDS)]
                w += 1
                h = r.uniform(1.25, 1.75)
                su = text_width(word, h) + 1.5
                reach = r.uniform(0, max(.1, min(4.5, wall - su * .55)))
                second = CJK[(i + 3) % len(CJK)][:2] if r.random() < .3 else None
                o += board(f, side, wall, low + (h + 1.3 + (1.5 if second else 0)) / 2, word, trio, h, reach, second=second, cut=r.choice((0, .5, .8)))
                last[side] = low
    return o


GLOWS = [(MAGENTA, GOLD), (CYAN, WHITE), (JADE, GOLD), (RED, GOLD), (GOLD, RED), (VIOLET, CYAN), (ORANGE, WHITE), (BLUE, WHITE), ('#FF6AB8', WHITE)]


def glow(ranges, seed=3):
    """Hundreds of small lit blades that fill the street between the signs."""
    r = random.Random(seed)
    o, i = [], 0
    for a, b, step in ranges:
        for side in (1, -1):
            s = a + (step / 2 if side < 0 else 0)
            while s < b:
                q = s + r.uniform(-2, 2)
                s += step
                f = deck(q)
                hit = WALLS.at(q, side, 9)
                if hit is None or hit[0] > 24:
                    continue
                i += 1
                size = r.uniform(1.0, 1.6) if hit[0] < 11 else r.uniform(1.3, 2.3)
                if hit[0] - size - .35 < 6.8:
                    size = hit[0] - 7.2
                h = r.uniform(3.0, 6.5)
                v = r.choice((3.6, 5.2, 7.5, 11, 14.5)) + r.uniform(-.6, .8)
                if v + h > hit[1] - f.o[1] + 1:
                    v = max(3.4, hit[1] - f.o[1] - h)
                reach = min(max(0, hit[0] - 6.9 - size - .35), r.uniform(0, 3.5)) if v < 8.5 else r.uniform(0, 2.5)
                o += lightbox(f, side, hit[0], v, h, GLOWS[(i * 4 + r.randrange(3)) % 9], size, reach)
    return o


def headon(s, chars, word, cols, k=1.0, v=6.5):
    """Mural on the wall straight ahead of the runner before a bend."""
    f = deck(s)
    hit = WALLS.ahead(s, 150)
    turn = max((p[0] - f.o[0]) * f.f[0] + (p[2] - f.o[2]) * f.f[1] for p in (ROUTE.at(s + i * 4)[0] for i in range(40)))
    d = hit[0] - .6 if hit and hit[0] < turn + 45 else turn + 14
    return hk.mural(Fr(f.p(0, v - f.o[1], d), f.f), chars, word, cols, k)


# ------------------------------------------------------------- the landmarks
END = ROUTE.s[-1]
FIN = deck(END)
SHORE = Fr((FIN.o[0] + FIN.f[0] / FIN.f[1] * (QUAY - FIN.o[2]), 0, QUAY), (0, 1))
A_LM, A_DU, A_BA, A_TE, A_SQ, A_NM, A_JO, A_GM, A_PL, A_TS, A_SA, A_HT = (S[l['name']][0] for l in LEGS)
S_PAI = s_at(22.3058, 114.1698)  # just before the real gateway (22.30552, 114.16973) and its bend
S_MOON = s_at(22.31015, 114.17042)
S_CROSS = s_at(22.3092, 114.17048)
DRAGON = (A_GM + 172, A_GM + 312)


def spot(lat, lon, f=(0, 1), y=0.0):
    x, z = PROJ.ll(lat, lon)
    return Fr((x, y, z), f)


def clear_of_track(x, z, d=13.0):
    s = ROUTE.project(x, z, 0, END)
    p = ROUTE.at(s)[0]
    return math.hypot(p[0] - x, p[2] - z) > d


def at_centre(id, name, fr, parts, **k):
    return world(id, name, parts, at=(fr.o[0], fr.o[2]), **k)


temple = spot(22.30992, 114.17070, (0.13, 1))
mosque = spot(22.29872, 114.17170, (0.05, 1))
hotel = spot(22.29527, 114.17170, (-.07, -1))
dome = spot(22.29425, 114.17206)
arts = spot(22.29412, 114.17062)
fish = deck(178)
bowl = deck(A_GM + 385)

LANDMARKS = [
    dict(id='paifang', name='Temple Street Gate', along=S_PAI, parts=hk.paifang(Fr())),
    dict(id='moon_gate', name='Moon Gate', along=S_MOON, parts=hk.moon_gate(Fr())),
    dict(id='mahjong', name='Mahjong Gate', along=(A_JO + A_GM) / 2 - 4, parts=hk.mahjong_gate(Fr())),
    dict(id='bamboo_gate', name='Bamboo Gate', along=(A_DU + A_BA) / 2 + 2, parts=hk.bamboo_gate(Fr())),
    world('dragon', 'Neon Dragon', hk.dragon(ROUTE, *DRAGON), at=tuple(deck(sum(DRAGON) / 2).o[::2])),
    dict(id='clock', name='Clock Tower', at=(22.29359, 114.16954), yaw=41, parts=hk.clock_tower()),
    world('island', 'Hong Kong Island', hk.skyline(SHORE), at=(SHORE.o[0], SHORE.o[2])),
    at_centre('tin_hau', 'Tin Hau Temple', temple, hk.tin_hau(temple), keep_buildings=False),
    at_centre('mosque', 'Kowloon Mosque', mosque, hk.mosque(mosque), keep_buildings=False),
    at_centre('hotel', 'Harbour Palace', hotel, hk.hotel(hotel), keep_buildings=False),
    at_centre('space', 'Space Museum', dome, hk.space_dome(dome), keep_buildings=False),
    at_centre('arts', 'Cultural Centre', arts, hk.cultural_centre(arts), keep_buildings=False),
    world('flyover', 'Gascoigne Flyover', hk.flyover(VIADUCT, PROJ, clear_of_track), at=tuple(deck(S_CROSS).o[::2])),
    world('goldfish', 'Neon Goldfish', hk.goldfish(fish, -4.2, 11.6, 1, .95) + hk.goldfish(fish.at(0, 0, 7), 4.4, 12.8, -1, .85, MAGENTA),
          at=(fish.o[0], fish.o[2])),
    world('bowl', 'Giant Noodle Bowl', hk.noodle_bowl(bowl), at=(bowl.o[0], bowl.o[2])),
    # scenery without a label on the map
    world('skyway', 'Bamboo Skyway', hk.bamboo_skyway(ROUTE, A_BA + 26, A_TE + 60)),
    world('market_n', "Ladies' Market", hk.market(ROUTE, 34, A_DU - 34)),
    world('market_s', 'Night Market', hk.market(ROUTE, A_NM + 14, A_JO - 52, gaps=[(S_PAI - 9, S_PAI + 9)])),
    world('lanterns_s', 'Lanterns', hk.lanterns(ROUTE, A_NM + 8, S_PAI - 14, 24) + hk.lanterns(ROUTE, A_TE + 96, S_MOON - 12, 24, cols=(GOLD, RED))),
    world('banyans', 'Banyans', [p for q, u, k in ((S_MOON + 20, 11.0, 1.0), (S_MOON + 44, 12.2, 1.15), (S_MOON + 70, 10.8, .95), (S_CROSS + 30, -11.0, 1.0))
                                 for p in hk.banyan(deck(q), u, 0, k)]),
    world('murals', 'Corner Signs', headon(A_DU - 40, '旺角', 'MONG KOK', (MAGENTA, GOLD, CYAN)) + headon(A_BA - 40, '金福', 'NGA YIN', (JADE, GOLD, RED), .9)
          + headon(A_JO - 40, '酒天', 'SIU YE', (CYAN, MAGENTA, GOLD), .9) + headon(A_GM - 40, '大吉', 'GAU LUNG', (GOLD, RED, JADE)) + headon(A_HT - 40, '茶', 'YUM CHA', (JADE, GOLD, MAGENTA), .9)),
    world('festival', 'Festival Lights', hk.festival(ROUTE, A_SA + 48, A_HT - 40, 34)),
    world('palms', 'Palms', [p for i in range(8) for sd in (-1, 1) for p in hk.palm(deck(A_SA + 60 + i * 24), sd * 9.4, 0, 1.0, (JADE, CYAN)[i % 2])]),
    world('glow', 'Neon', glow([(40, A_DU - 24, 20), (A_DU + 26, A_BA - 20, 18), (A_BA + 30, S_MOON - 14, 20), (A_NM + 10, A_JO - 40, 20), (A_JO + 24, A_GM - 26, 18),
                                (A_GM + 20, A_PL, 16), (A_PL, A_SA - 40, 18)])),
    world('neon_1', 'Neon', canyon([(44, A_DU - 30, 26), (A_DU + 34, A_BA - 26, 27), (A_BA + 40, A_TE + 40, 28), (A_TE + 70, S_MOON - 16, 28)], 5)),
    world('neon_2', 'Neon', canyon([(A_NM + 20, S_PAI - 16, 29), (A_JO + 30, A_GM - 34, 25), (A_GM + 24, DRAGON[0] - 14, 18), (DRAGON[1] + 10, A_PL - 10, 19), (A_PL, A_TS, 23),
                                    (A_TS + 10, A_SA - 40, 23)], 8)),
]


def harbour_boats():
    f, o = FIN, []
    for u, w, y, k, c, d in ((-52, 66, 78, .95, RED, 1), (58, 96, 100, 1.05, RED, -1), (-150, 190, 70, 1.1, ORANGE, 1)):
        q = f.p(u, 0, w)
        h = (f.f[0] * math.cos(math.radians(y - 90)) - f.f[1] * math.sin(math.radians(y - 90)), f.f[0] * math.sin(math.radians(y - 90)) + f.f[1] * math.cos(math.radians(y - 90)))
        o.append((q, hk.junk(Fr((q[0], 0, q[2]), h if d > 0 else (-h[0], -h[1])), k, c)))
    return o


for n, (q, parts) in enumerate(harbour_boats()):
    LANDMARKS.append(world(f'junk_{n + 1}', 'Red-sail Junk', parts, at=(q[0], q[2])) | (dict(label=False) if n else {}))
_f = FIN.p(112, 0, 176)
LANDMARKS.append(world('ferry', 'Harbour Ferry', hk.ferry(Fr((_f[0], 0, _f[2]), (.2, 1)), 1.1), at=(_f[0], _f[2])) | dict(label=False))

CITY = dict(
    id='hong_kong', name='Hong Kong', country='China',
    subtitle='Mong Kok → Temple Street → Victoria Harbour',
    blurb='Neon in every puddle: from the night markets through a dragon to the harbour.',
    origin=ORIGIN, bbox=BBOX, accent=MAGENTA, palette=PALETTE, legs=LEGS,
    finale=dict(name='Victoria Harbour', short='HARBOUR', callout='VICTORIA HARBOUR IGNITED!', hud_title='HONG KONG IGNITED',
                colors=[MAGENTA, CYAN, JADE, GOLD, RED, VIOLET]),
    landmarks=LANDMARKS, vehicles=fleet.VEHICLES, carriage=fleet.TRAM, roller=fleet.LANTERN, swinger=fleet.DIM_SUM,
    signs=['DIM SUM', 'NGAU LAM MIN', 'NGA YIN', 'YUM CHA', 'MONG KOK', 'NAI CHA', 'BO LO BAO', 'TEMPLE STREET', 'SIU MAI', 'GAI DAAN JAI',
           'YAU MA TEI', 'HAR GOW', 'GA YAU!', 'MAHJONG', 'TSIM SHA TSUI', 'NEI HOU'],
    road_signs=[
        dict(s=120, title='MONG KOK', sub=['↑ Yau Ma Tei', '→ Dundas St']),
        dict(s=round(A_TE + 130), title='YAU MA TEI', sub=['↑ Temple Street', '← Nathan Rd']),
        dict(s=round(A_JO + 60), title='JORDAN', sub=['→ Tsim Sha Tsui', '↑ Hung Hom'], shield='1'),
        dict(s=round(A_TS + 190), title='TSIM SHA TSUI', sub=['↑ Harbour', '→ Clock Tower'], shield='1'),
        dict(s=round(A_SA + 100), title='SALISBURY RD', sub=['← Ferry Pier']),
    ],
    theme=dict(
        deck='concrete', facade=dict(tower='#7F88B4', mid='#A79AB8', low='#B59A92'), facade_style=dict(low='classic', mid='modern', tower='modern'),
        window='#FFE0B0', tree='#1F6A4C', sign_spacing=5.5, ped_rails=True,
        look=dict(zenith='#0A0820', middle='#24114A', horizon='#6A2066', glow='#FF3FA0', glow_power=.7, orb='#FFD9F0', orb_size=.03, orb_height=.5,
                  stars=0, clouds=.97, cloud_lit='#82327C', cloud_dark='#120C30', key='#B8C8FF', key_power=.95, ambient=[1.08, .98, 1.18],
                  neon=[CYAN, MAGENTA, JADE], lamp='#FFB4D8', trim=.85, media=.42, wetness=.95, haze=1.0, saturation=1.16, weather='rain')),
    max_buildings=1500, skyline_min=78, seed=8,
    default_height=lambda t, area, u, x, z: hk_map.height(t, area, u),
)

if __name__ == '__main__':
    citylib.run(CITY, __file__)

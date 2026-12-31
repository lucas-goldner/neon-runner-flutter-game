"""Mumbai, the monsoon night: Marine Drive with waves breaking over the
tetrapods -> Churchgate -> the clock tower on the Oval -> a film set on Cross
Maidan -> a skywalk over Azad Maidan -> through the great terminus -> on the
local line over Bora Bazaar -> through the covered market at Bazaar Gate ->
the arcades of Fort -> a tunnel of marigolds -> a terrace before the Gateway
of India.

mum_geo.py holds the route and the frames, mum_kit.py primitives and lettering,
mum_west.py / mum_fort.py / mum_harbour.py the places, mum_fleet.py what moves.
Map data (c) OpenStreetMap contributors, ODbL.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mum_geo as G  # noqa: E402
import mum_fleet as fleet  # noqa: E402
import mum_fort as F  # noqa: E402
import mum_harbour as H  # noqa: E402
import mum_west as A  # noqa: E402
from mum_geo import S, W, citylib, on, put, s_of, spot, world  # noqa: E402
from mum_kit import GOLD, LEMON, ORANGE, PINK, TURQ, VIOLET, PARROT, moved  # noqa: E402

a_md, a_ch, a_ov, a_fs, a_sw, a_te, a_ll, a_bg, a_fa, a_ml, a_ab = (S[l['name']][0] for l in G.LEGS)
END = G.END

# ---------------------------------------------------------------- key places
S_FRONT = s_of(503, -1072)               # the portal of the terminus
HALL = 73.6
S_HALL = S_FRONT + 13 + HALL / 2
MARKET = (a_bg + 128, a_fa - 14)
LANE = (a_ml + 44, a_ml + 184)
S_TOWN = s_of(596, -204)
SPANS = [(S_HALL - 6, HALL / 2 + 14), (sum(MARKET) / 2, (MARKET[1] - MARKET[0]) / 2 + 8), (sum(LANE) / 2, (LANE[1] - LANE[0]) / 2 + 8)]


def at(id, name, x, z, parts, face=(0, 1), **k):
    """Landmark at a design point with +z turned towards `face`."""
    f = spot(x, z, face)
    k.setdefault('label', True)
    return dict(id=id, name=name, at=W(x, z), yaw=round(f.yaw, 2), parts=parts, **k)


def heights(t, area, u, x, z):
    """Deco blocks of five or six floors in the west, tall offices on Nariman
    Point, three- and four-storey houses in Fort."""
    x, z = x + G.START[0], z + G.START[1]
    if x < -420 and z > 130:
        return 62 + 58 * u
    if x < -110 and z < 420:
        return 24.5 + 5 * u if area < 900 else 20 + 8 * u
    if x > 330 and z > 470:       # low roofs before the harbour: the finish stays in view
        return 8 + 3 * u
    if x > 520 and z > 60:
        return 10 + 6 * u
    return 14 + 7 * u if area < 900 else 17 + 7 * u


PALMS = [(-188, -258 + i * 30) for i in range(10)] + [(-34, -190 + i * 38) for i in range(7)] + [(-160, -292), (-128, -300), (-58, -286), (-206, -300)]
PALMS = [p for p in PALMS if min(math.dist(p, G.design(s)) for s in range(int(a_ch), int(a_fs) + 200, 4)) > 13]
MASTS = [(-176, 40, 100), (-44, -90, 250), (-150, 150, 60)]
BOATS = [('launch', 562, 905, (.9, .4), (TURQ, PINK)), ('launch', 596, 985, (-1, .5), (PINK, GOLD)), ('launch', 690, 930, (.3, 1), (TURQ, ORANGE)),
         ('dhow', 530, 1040, (1, .1), GOLD), ('dhow', 640, 1090, (-.9, .5), '#FF5A2A'), ('dhow', 420, 1050, (.9, -.4), TURQ), ('dhow', 740, 1040, (-1, .1), PINK)]

LANDMARKS = [
    # Marine Drive and Churchgate
    world('necklace', "Queen's Necklace", A.necklace(), label=False),
    world('sea', 'Marine Drive', A.sea_front(0, S['Marine Drive'][1] - 62), at=on(150, -13).o[::2]),
    world('deco', 'Art Deco Row', A.deco_row(), at=on(140, 34).o[::2]),
    at('eckhaus1', 'Art Deco', -604, -426, A.corner_house(0), (.72, -.7), label=False),
    at('eckhaus2', 'Art Deco', -634, -372, A.corner_house(1), (.35, .94), label=False),
    dict(id='footbridge', name='Churchgate', along=W(-352, -364), parts=A.footbridge()),
    at('picture', 'Picture House', -268, -302, A.picture_house(), (.45, .9)),
    # the Oval and the film set
    at('tower', 'Rajabai Clock Tower', *G.TOWER, A.clock_tower(), (1, .12), scale=1.4),
    world('oval', 'Oval Maidan', A.oval(PALMS, MASTS), label=False),
    dict(id='clapper', name='Film Set', along=a_fs + 30, parts=A.clapper()),
    world('posters', 'Film Posters', A.film_street(a_fs + 58, a_sw - 24), at=on(a_fs + 150).o[::2], label=False),
    dict(id='film', name='Film Reels', along=a_fs + 192, parts=A.filmstrip(), label=False),
    dict(id='palace', name='Rang Mahal Set', along=a_fs + 330, parts=A.palace_flat()),
    world('crane', 'Camera Crane', put(A.camera_crane(), on(a_fs + 298, 10.4, 0)), label=False),
    # Azad Maidan and the terminus
    world('skywalk', 'Monsoon Skywalk', F.skywalk(a_sw + 92, a_sw + 214), at=on(a_sw + 150).o[::2]),
    world('kites', 'Kites', F.kites(a_sw + 225, a_te + 60, 14), label=False),
    dict(id='terminus', name='CSMT', along=S_FRONT, parts=F.terminus_front()),
    dict(id='hall', name='Terminus Hall', along=S_HALL, parts=F.terminus_hall(HALL), label=False),
    at('municipal', 'Municipal Building', 446, -1168, F.municipal(), (-.62, -.78)),
    at('post', 'General Post Office', *G.POST_OFFICE, F.post_office(), (.27, -.96)),
    # the bazaar and Fort
    world('line', 'Bora Bazaar', F.line_dressing(a_ll + 110, a_bg + 20), label=False),
    dict(id='market_gate', name='Bazaar Gate', along=MARKET[0] - 6, parts=F.market_gate()),
    world('market', 'Covered Market', F.market(*MARKET), label=False),
    at('town_hall', 'Town Hall', 630, -204, F.town_hall(), (1, .16)),
    world('arcades', 'Fort Arcades', F.arcades([(a_fa + 6, a_ml + 18, -1), (S_TOWN + 58, a_ml + 18, 1)]), at=on((a_fa + a_ml) / 2 + 60).o[::2]),
    dict(id='flower_gate', name='Marigold Lane', along=LANE[0] - 9, parts=F.flower_gate()),
    world('marigold', 'Marigold Tunnel', F.marigold(*LANE), label=False),
    # the finish
    dict(id='bunder', name='Apollo Bunder', along=a_ab + 14, parts=H.bunder_gate(), label=False),
    world('terrace', 'Umbrellas', H.terrace(a_ab + 196, END - 52), label=False),
    at('gateway', 'Gateway of India', *G.GATEWAY, H.gateway(), (.32, .95), scale=2.1),
    at('hotel', 'Harbour Palace', *G.HOTEL, H.hotel(), (-.62, .78)),
    world('foam', 'Swell', H.sea_lights([(520 + (i * 53) % 260, 920 + (i * 47) % 210) for i in range(14)] + [(400 + i * 16, 960 + (i * 37) % 120) for i in range(9)]), label=False),
]
for _i, (_k, _x, _z, _f, _c) in enumerate(BOATS):
    LANDMARKS.append(at(f'boat{_i}', 'Launch' if _k == 'launch' else 'Dhow', _x, _z, H.launch(*_c) if _k == 'launch' else H.dhow(_c), _f, label=False, keep_buildings=True,
                        scale=1.25 if _k == 'launch' else 1.4))


def _ground(id, name, ring):
    """Open lawns that the extract maps as pitches (synthetic elements)."""
    g = [dict(zip(('lat', 'lon'), W(*q))) for q in ring + ring[:1]]
    return dict(type='way', id=91_000_000_000 + id, tags={'leisure': 'park', 'name': name}, geometry=g)


for _e in (_ground(1, 'Oval Maidan', [(-182, -262), (-60, -262), (-34, -60), (-34, 160), (-182, 160)]),
           _ground(2, 'Azad Maidan', [(40, -600), (92, -640), (190, -900), (150, -960), (20, -970), (-30, -960), (30, -700)])):
    if not any(e['id'] == _e['id'] for e in G.ELEMENTS):
        G.ELEMENTS.append(_e)
_fetch = citylib.fetch
citylib.fetch = lambda d, name, q, tries=8: G.ELEMENTS if name == 'osm' else _fetch(d, name, q, tries)

CITY = dict(
    id='mumbai', name='Mumbai', country='India',
    subtitle='Marine Drive → CSMT → Gateway of India',
    blurb='Monsoon night: dodge the waves on Marine Drive, race through the great terminus and a tunnel of marigolds to the Gateway.',
    origin=G.ORIGIN, bbox=G.BBOX, accent='#FF9A1F', palette=[PINK, TURQ, GOLD, ORANGE, PARROT, VIOLET],
    legs=G.LEGS, seed=26, street_walls=True, skip_buildings=[206649286, 18045768], skyline_min=60, default_height=heights,
    finale=dict(name='Gateway of India', short='GATEWAY', callout='GATEWAY OF INDIA IGNITED!', hud_title='MUMBAI IGNITED', colors=[GOLD, PINK, TURQ, ORANGE, LEMON, VIOLET]),
    landmarks=LANDMARKS,
    tree_clear=[(W(-108, 20), 150), (W(-108, -130), 120)] + [(W(*G.design(s)), 25) for s in range(int(a_ov), int(a_te), 24)],
    vehicles=fleet.VEHICLES, carriage=fleet.CARRIAGE, roller=fleet.ROLLER, swinger=fleet.SWINGER, hurdle=fleet.HURDLE,
    signs=['CUTTING CHAI', 'VADA PAV', 'BARISH', 'BOMBAY MEHFIL', 'PICTURE HOUSE', 'FALOODA', 'PAAN SHAAN', 'CHALO CHALO!', 'MASALA DOSA', 'CHURCHGATE',
           'BHEL PURI', 'KULFI', 'IRANI CAFE', 'SAPNE', 'ZARA HATKE', 'EK CHAI DO!'],
    road_signs=[
        dict(s=150, title='CHURCHGATE', sub=['← Veer Nariman Rd', '↑ Nariman Point']),
        dict(s=round(a_ch + 190), title='OVAL MAIDAN', sub=['↑ Fort', '→ Clock Tower']),
        dict(s=round(S_FRONT - 95), title='CSMT', sub=['↑ Platforms 1-7', '→ Fort']),
        dict(s=round(a_fa + 60), title='FORT', sub=['↑ Apollo Bunder', '← Town Hall']),
        dict(s=round(a_ab - 40), title='GATEWAY', sub=['↑ Apollo Bunder', '→ Colaba']),
    ],
    theme=dict(
        deck='steel', facade=dict(tower='#6FA8A0', mid='#E59A9C', low='#C98F5E'), facade_style=dict(low='classic', mid='classic', tower='modern'),
        window='#FFC87A', tree='#1F7A4E', sign_spacing=8, ped_rails=True, far_city=.8,
        look=dict(water='#2A9C92', zenith='#02110F', middle='#0A4038', horizon='#B5611F', glow='#FF8420', glow_power=.95, orb='#4E9C86', orb_size=.01, orb_height=.8,
                  stars=0, clouds=.94, cloud_lit='#2F8F78', cloud_dark='#03201C', key='#BFF0DC', key_power=.95, ambient=[1.0, 1.06, .98],
                  neon=[PINK, TURQ, GOLD], lamp='#FF9C3C', trim=.5, media=.06, wetness=.95, haze=.95, saturation=1.16, weather='rain')),
)

# Nothing falls, swings or drives through walls, vaults and garlands.
_animate = citylib.ob.animate


def _with_care(pop, a, b, allow=lambda kind, s: True, **k):
    def ok(kind, s):
        if kind in ('cross', 'drop', 'swing') and any(abs(s - c) < r for c, r in SPANS):
            return False
        if kind == 'laser' and pop.y(s + 8) - pop.y(s - 8) > .8:
            return False
        return allow(kind, s)
    return _animate(pop, a, b, ok, **k)


citylib.ob.animate = _with_care


def tidy():
    """No lamps, railings, gantries or signs inside the hall, the market and
    the tunnel."""
    path = os.path.join(citylib.ROOT, 'assets', 'data', 'levels', CITY['id'] + '.json')
    lvl = json.load(open(path))
    pr = lvl['route']['streetProps']
    n = 0
    for k, v in pr.items():
        keep = [o for o in v if not any(abs(o.get('s', o.get('routeS', -999)) - c) < r - 4 for c, r in SPANS)]
        n += len(v) - len(keep)
        pr[k] = keep
    json.dump(lvl, open(path, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(f'  {n} street props removed under roofs')


if __name__ == '__main__':
    ok = citylib.build(CITY, HERE)
    tidy()
    print('  faces:', ', '.join(f'{l["id"]} {len(citylib.expand(l["parts"]))}' for l in LANDMARKS))
    sys.exit(0 if ok else 1)

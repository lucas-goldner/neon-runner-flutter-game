"""CAPE TOWN, the only morning in the game: from the swing bridge at the
harbour clock tower through a container yard, along the unfinished freeway and
the bridge of beads that completes it, down Long Street, across Greenmarket
Square, past the flower sellers into the Company's Garden, under the carnival
sunshades and up through Bo-Kaap to a terrace on Signal Hill, with Table
Mountain ahead for most of the way.

Files: ct_map.py (extract, folded frame, legs), ct_prims.py (shapes),
ct_mountain.py, ct_harbour.py, ct_streets.py, ct_fleet.py (models).
Map data (c) OpenStreetMap contributors, ODbL.
"""
import math
import os
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, DIR)
import ct_fleet as fl  # noqa: E402
import ct_harbour as hb  # noqa: E402
import ct_map as m  # noqa: E402
import ct_mountain as mt  # noqa: E402
import ct_streets as st  # noqa: E402
from ct_prims import BEADS, LIME, ORANGE, PINK, SUN, TURQ, VIOLET, WARM, WHITE, ball, box, mix, prism, put, rnd  # noqa: E402

citylib, W = m.citylib, m.W
THEME = dict(
    deck='stone_arch', facade=dict(tower='#7F70B4', mid='#C08A78', low='#E0B48C'), facade_style=dict(low='classic', mid='classic', tower='modern'),
    window='#FFBE70', tree='#3E7F5A', sign_spacing=9, ped_rails=True, far_city=.3,
    look=dict(zenith='#0A2E8C', middle='#6A50B4', horizon='#FF8A58', glow='#FFA24A', glow_power=.7, orb='#FFF0D0', orb_size=.012, orb_height=.08, stars=.3, clouds=.3,
              cloud_lit='#FF9E8A', cloud_dark='#4A3C86', key='#FFC79A', key_power=1.45, ambient=[1.12, 1.0, 1.1], neon=[TURQ, ORANGE, PINK], lamp='#FFD0A0', trim=.3, media=.06,
              wetness=.2, haze=.08, saturation=1.1, weather='clear', ground='#4A3F4E', street='#2F2C3E', pavement='#6E5D62', roof='#5E3A3C'))
T = m.route(THEME)
RNG = dict((l['name'], r) for l, r in zip(m.LEGS, T.rng))
LEN = T.len


# ------------------------------------------------------------- OSM clean-up
def centre(e):
    p = [q for q in m._points(e) if q]
    return (sum(q['lon'] for q in p) / len(p) - m.LON0) * m.MLON, -(sum(q['lat'] for q in p) / len(p) - m.LAT0) * m.MLAT


FIN = T.at(LEN)
SKIP, COLOUR = [], []
for _e in m.OSM:
    if 'building' not in _e.get('tags', {}) or _e['type'] == 'node':
        continue
    _x, _z = centre(_e)
    if _z < 350 and (_x < 100 and _z > 28 or _x < 60 and _z > -75 and _x > -60):     # quays: open to the mountain
        SKIP.append(_e['id'])
    elif 100 < _x < 330 and 440 < _z < 660:                                         # room for the yard and the freeway
        SKIP.append(_e['id'])
    elif _x < -500 and 840 < _z < 1420:
        SKIP.append(_e['id'])
        COLOUR.append(_e)


def default_height(tags, area, u, x, z):
    x, z = x + m.START[0], z + m.START[1]
    if z < 350:
        return 8 + 5 * u
    if x < -470:
        return 7 + 4 * u if area < 500 else 11 + 6 * u
    if z > 1530:
        return 11 + 8 * u if area < 900 else 14 + 10 * u
    if z < 1010:
        return 30 + 34 * u if area > 700 else 16 + 14 * u
    return 24 + 22 * u if area > 900 else (14 + 9 * u if area > 260 else 11 + 5 * u)


# ----------------------------------------------------------------- Bo-Kaap
def hill(x, z):
    """Ground of the quarter, rising to the west."""
    t = min(1, max(0, (-505 - x) / 300))
    return 12.5 * t * t * (3 - 2 * t)


def quarter():
    """The mapped houses of Bo-Kaap in their paint, each on its own terrace."""
    P = citylib.Proj(*W(0, 0))
    lane = citylib.geo.corridor([((x - 0), z) for x, z in (T.at(s) for s in range(int(RNG['Leeuwen Street'][1]) - 40, int(LEN) + 1, 4))], 16.6)
    front = [T.at(LEN, 0, d) for d in (12, 30, 50)]
    LOOP = [T.at(s) for s in range(int(RNG['Bo-Kaap'][0]), int(LEN) + 1, 8)] + front
    o = []
    for k, e in enumerate(COLOUR):
        for ring in citylib.rings_of(e)[:1]:
            for fp in citylib.geo.cut_back([P.g(p) for p in ring], lane):
                fp = citylib.simplify(fp, 1.2)
                area = abs(citylib.area2(fp)) / 2
                if len(fp) < 3 or area < 40 or len(fp) > 9:
                    continue
                x, z = sum(p[0] for p in fp) / len(fp), sum(p[1] for p in fp) / len(fp)
                if min(math.dist((x, z), q) for q in front) < 17:
                    continue
                base = hill(x, z)
                h = (5.4 + 1.8 * rnd(k, 3)) if area < 420 else 9 + 2 * rnd(k, 3)
                c = st.HOUSE[int(rnd(k, 5) * len(st.HOUSE))]
                if min(math.dist((x, z), q) for q in LOOP) > 50:
                    continue
                o += [prism(fp, 0, base + h, c, c, .34), prism(fp, base + h, base + h + .45, '#F2E8E0', '#FFC8A8', .4)]
                # lit windows on the longest wall
                sides = sorted(zip(fp, fp[1:] + fp[:1]), key=lambda q: -math.dist(*q))[:1]
                for a, b in sides:
                    L = math.dist(a, b)
                    n = max(1, min(3, int(L // 4)))
                    yaw = math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0]))
                    for j in range(n):
                        t = (j + .5) / n
                        if rnd(k, j, 7) < .42:
                            continue
                        o.append(box(a[0] + (b[0] - a[0]) * t, base + h - 3.4, a[1] + (b[1] - a[1]) * t, 1.3, 1.9, .3, '#FFD08A', '#FFA040', 1.0, yaw=yaw))
    return o


# --------------------------------------------------------------- waterfront
def afloat():
    """Ships, yachts and cranes round the first bridge."""
    o = put(hb.tall_ship(), 0, 0, 226, 118) + put(hb.tall_ship(38, '#FFF3E6', '#FFC09A'), 178, 0, 22, 32)
    for x, z, yaw, h, c, l in ((-20, 24, 200, 15, WHITE, TURQ), (-6, 118, 150, 13, '#FFE0D0', PINK), (-52, 66, 340, 16, WHITE, ORANGE), (-92, 104, 30, 14, '#FFE9DA', TURQ), (-128, 62, 200, 15, WHITE, PINK), (78, -70, 30, 13, WHITE, TURQ),
                               (170, -20, 210, 17, WHITE, SUN), (230, 60, 300, 15, '#FFE0D0', TURQ), (-160, 260, 40, 13, WHITE, SUN)):
        o += put(hb.yacht(h, c, lamp=l), x, 0, z, yaw)
    for x, z, yaw, c in ((22, 26, 330, ORANGE), (32, 42, 60, TURQ), (14, 160, 330, PINK), (38, 246, 330, SUN), (88, -28, 60, '#3FA2FF')):
        o += put(hb.trawler(c), x, 0, z, yaw)
    for x, z, yaw, c in ((8, 108, 200, TURQ), (38, 170, 235, ORANGE), (150, 66, 60, PINK)):
        o += put(hb.quay_crane(c), x, 0, z, yaw)
    for x, z in ((420, 340), (520, 375), (640, 400)):
        o += put(hb.ship_crane([ORANGE, TURQ, '#FF5A7A'][int(x) % 3]), x, 0, z, 135)
    # a freighter under the gantries
    o += put([hb.hull(150, 24, 11, '#3A3260', '#5A3A78', .55, .3, 8), box(0, 10, -52, 20, 20, 14, '#F2E8E0', '#FFD0A8', .6), box(0, 24, -44.6, 18, 2, .5, WARM, WARM, 2.0)], 470, 0, 292, 135)
    for i in range(34):
        a, b, lv = i % 12, i % 2, int(rnd(i, 3) * 3)
        x, z = 470 + 0 * a, 292
        dx, dz = -30 + 8.2 * a, (b * 2 - 1) * 5.4
        c = hb.BOXES[i % 8]
        s, k = math.sin(math.radians(135)), math.cos(math.radians(135))
        o.append(box(x + s * dx + k * dz, 11, z + k * dx - s * dz, 10, 5.2 * (1 + lv), 7.6, c, mix(c, '#FF8A50', .3), .45, yaw=135))
    return o


def quayside():
    """Arcades, bollards, flags and lamps along the first leg."""
    o = []
    s, i = 96.0, 0
    cols = [ORANGE, TURQ, PINK, SUN, LIME]
    while s < 330:
        for e in (-1, 1):
            c = cols[(i + (e > 0) * 2) % 5]
            x, z = T.at(s, e * 7.7)
            y = T.head(s)
            if i % 3 == 0:                  # pennant masts
                o += [box(x, 0, z, .2, 9.5, .2, '#E8ECF4', '#FFD9B0', .6), box(*_o(T.at(s + .9, e * 7.7), 5.2), .12, 4.0, 1.5, c, c, 1.0, yaw=y), ball(x, 9.7, z, .3, WARM, WARM, 2.2, seg=6, rings=4)]
            else:                           # bollards with a glowing collar
                o += [st.cyl(x, 0, z, .42, .9, '#3A3654', c, .35, top=.34, seg=6), st.cyl(x, .9, z, .55, .28, c, c, 1.5, seg=6)]
        s += 14
        i += 1
    s, i = 128.0, 0
    while s < 380:                          # crates, nets and little food stalls behind them
        for e in (-1, 1):
            if rnd(i, e + 2) < .4:
                x, z = T.at(s, e * 11.4)
                o += put(st.stall(cols[(i + (e > 0)) % 5], i * 3 + 2), x, 0, z, T.head(s) + (-90 if e < 0 else 90))
            else:
                for j in range(4):
                    x, z = T.at(s + 1.5 * (j % 2), e * (10.3 + 1.6 * (j // 2)))
                    c = st.HOUSE[(i + j) % 8]
                    o.append(box(x, 0, z, 1.3, .9 + .8 * (j % 3), 1.3, mix(c, '#6A4A3A', .4), c, .5, yaw=T.head(s)))
        s += 17
        i += 1
    return o


def _o(p, y):
    return p[0], y, p[1]


# ---------------------------------------------------------------- landmarks
S_BRIDGE = T.where(61, 1, 0, 120)
S_YARD = RNG['Container Yard'][0]
STAGE = (S_YARD + 128, S_YARD + 218)
S_FREE = RNG['Unfinished Freeway']
S_BREAK = RNG['Bead Bridge'][0] + 6
S_BEADS = (S_BREAK + 8, RNG['Long Street'][0] + 118)
S_LONG = RNG['Long Street']
S_MARKET = RNG['Greenmarket Square']
S_ADD = RNG['Adderley Street']
S_GARDEN = RNG["Company's Garden"]
S_LEEU = RNG['Leeuwen Street']
S_BOK = RNG['Bo-Kaap']
S_SIG = RNG['Signal Hill']

world = dict(at=W(0, 0), label=False, keep_buildings=True)


def astride(parts, s):
    """Parts of a gate set over the track at s (without the kit's clearing of obstacles)."""
    x, z = T.at(s)
    return put(parts, x, T.y(s), z, T.head(s))


def proteas():
    o = []
    for s, lat, h, k, c in ((S_ADD[0] + 14, 11.5, 4.5, 1.9, PINK), (S_GARDEN[0] - 6, -10.6, 5.0, 2.0, ORANGE), (S_GARDEN[0] - 6, 10.6, 5.0, 2.0, PINK), (S_LEEU[0] - 6, -10.8, 4.6, 1.8, PINK)):
        x, z = T.at(s, lat)
        o += put(st.protea_lamp(h, k, c), x, 0, z, T.head(s))
    for k, s in enumerate((S_SIG[0] + 52, S_SIG[0] + 112, S_SIG[0] + 172)):
        o += astride(st.protea_gate(k), s)
    a = S_SIG[0] + 200
    i = 0
    while a < LEN - 30:
        for e in (-1, 1):
            if (i + (e > 0)) % 2:
                x, z = T.at(a, e * 9.6)
                o += put(st.protea_lamp(T.y(a) + 1.8 + rnd(i, 3), 1.45, [PINK, ORANGE, '#FF7FB0', SUN][i % 4]), x, 0, z, 40 * i)
        a += 33
        i += 1
    for e in (-1, 1):                       # a pair beside the finish
        x, z = T.at(LEN, e * 13.2, 5)
        o += put(st.protea_lamp(T.y(LEN) - 2, 2.3, PINK if e < 0 else ORANGE), x, 0, z, 30)
    return o


def hillside():
    o = []
    for x, z, h in ((-838, 1010, 11), (-850, 960, 12), (-842, 1080, 10), (-820, 905, 12), (-778, 858, 11), (-735, 838, 12), (-690, 842, 10), (-862, 1130, 12), (-640, 868, 10)):
        o += put(st.pin_oakless(h + 6), x, min(16, max(0, (-800 - x) * .22)) + 2, z)
    o += put(st.prayer_house(), -560, hill(-560, 1120) + 1.5, 1118, 200)
    return o


def carnival():
    a, b = S_LEEU[0] + 40, S_LEEU[1] - 12
    o = st.carnival(T, a, b)
    for i, s in enumerate((a + 12, a + 74, a + 136, a + 198)):
        for e in (-1, 1):
            x, z = T.at(s + (16 if e > 0 else 0), e * 9.4)
            o += put(st.banjo([SUN, TURQ, PINK, LIME][(i + (e > 0)) % 4]), x, 0, z, T.head(s) + 180 + e * 24)
    return o


def placed(id, name, parts, x, z):
    """Parts given in the working frame as a landmark whose map label sits at (x, z)."""
    return dict(id=id, name=name, at=W(x, z), keep_buildings=True, parts=put(parts, -x, 0, -z))


LANDMARKS = [
    placed('table', 'Table Mountain', mt.table() + mt.tablecloth() + mt.lights(), *mt.polar(7, 1990)),
    placed('cable', 'Cableway', mt.cableway(), mt.UP[0], mt.UP[2]),
    dict(id='clock', name='Clock Tower', at=W(86, 24), parts=hb.clock_tower()),
    dict(id='swing', name='Swing Bridge', along=S_BRIDGE, parts=hb.swing_bridge()),
    dict(id='wheel', name='Harbour Wheel', at=W(-100, 330), yaw=150, parts=hb.wheel()),
    dict(id='light', name='Candy Lighthouse', at=W(-16, 150), parts=hb.lighthouse()),
    dict(id='stage', name='Sound Stage', parts=hb.sound_stage(T, *STAGE), **world),
    dict(id='freeway', name='Unfinished Freeway', parts=hb.freeway_stub(T, S_FREE[0] + 92, S_FREE[0] + 176, 21) + hb.totems(T, S_FREE[0] + 60, S_BREAK - 22) + hb.broken_end(T, S_BREAK), **world),
    dict(id='beads', name='Bead Bridge', parts=hb.bead_bridge(T, *S_BEADS), **world),
    dict(id='yard', name='Yard', parts=hb.yard(T, S_YARD + 34, STAGE[0] - 8) + astride(hb.yard_gate(), S_YARD + 22) + astride(hb.stacker(), S_YARD + 92), **world),
    dict(id='afloat', name='Harbour', parts=afloat() + quayside(), **world),
    dict(id='longstreet', name='Long Street', parts=st.verandas(T, S_LONG[0] + 138, S_LONG[1] - 26), **world),
    dict(id='market', name='Greenmarket', parts=st.market(T, S_MARKET[0] + 46, S_MARKET[1] - 24) + astride(st.drum_gate(), S_MARKET[0] + 40), **world),
    dict(id='flowers', name='Flower sellers', parts=st.flower_market(T, S_ADD[0] + 26, S_ADD[1] - 20) + astride(st.flower_arch(0), S_ADD[0] + 64) + astride(st.flower_arch(2), S_ADD[0] + 128), **world),
    dict(id='garden', name="Company's Garden", parts=st.garden(T, S_GARDEN[0] + 12, S_GARDEN[1] - 22), **world),
    dict(id='pergola', name='Rose Tunnel', parts=st.pergola(T, S_GARDEN[0] + 190, S_GARDEN[0] + 262), **world),
    dict(id='carnival', name='Carnival', parts=carnival(), **world),
    dict(id='bokaap', name='Bo-Kaap', parts=quarter() + st.bokaap_row(T, S_BOK[0] + 14, S_SIG[0] + 40, hill) + st.steps(T, S_BOK[0] + 30, LEN - 20), **world),
    dict(id='shoulders', name="Devil's Peak", parts=mt.devils_peak() + mt.lions_head() + mt.signal_hill(), **world),
    dict(id='proteas', name='Proteas', parts=proteas() + hillside() + st.terrace(T), **world),
]

CITY = dict(
    id='cape_town', name='Cape Town', country='South Africa', subtitle='Swing Bridge → Long Street → Signal Hill',
    blurb='The first light of day: race it from the harbour over a bridge of beads and up through Bo-Kaap, before Table Mountain catches fire.',
    origin=m.ORIGIN, bbox=m.BBOX, accent=ORANGE, palette=[ORANGE, TURQ, PINK, SUN, LIME, VIOLET], legs=m.LEGS,
    finale=dict(name='Table Mountain', callout='TABLE MOUNTAIN IGNITED!', hud_title='KAAPSTAD IGNITED', colors=[ORANGE, PINK, SUN, TURQ, WHITE, VIOLET]),
    landmarks=LANDMARKS,
    vehicles=[
        dict(type='MinibusTaxi', size=[1.9, 2.5, 5.0], weight=4, parts=fl.minibus()),
        dict(type='OpenTopBus', size=[2.55, 4.3, 9.6], weight=1.6, parts=fl.open_bus()),
        dict(type='SurfPickup', size=[1.95, 2.3, 5.2], weight=3, parts=fl.pickup()),
        dict(type='HarbourTractor', size=[1.9, 2.6, 5.7], weight=2, parts=fl.tractor()),
    ],
    carriage=dict(type='ContainerWagon', length=14.0, height=3.2, parts=fl.container_wagon()),
    roller=dict(name='BEAD BALL', radius=1.2, parts=fl.bead_ball()),
    swinger=dict(name='BELL BUOY', radius=1.35, parts=fl.buoy()),
    hurdle=dict(name='PENGUIN PARADE', parts=fl.penguins()),
    signs=['MOLWENI', 'LEKKER', 'BRAAI', 'ROOIBOS', 'KAAPSTAD', 'IKAPA', 'GOEIE MÔRE', 'KOESISTERS', 'BUNNY CHOW', 'SUNRISE CAFÉ', 'JAZZ KITCHEN', 'ENKOSI', 'LANGSTRAAT', 'BEADS & DRUMS', 'SURF CHECK', 'MOTHER CITY'],
    road_signs=[
        dict(s=150, title='WATERFRONT', sub=['↑ Container Yard', '→ Harbour Wheel']),
        dict(s=1300, title='LONG STREET', sub=['↑ Table Mountain', '← Greenmarket']),
        dict(s=1850, title='THE GARDEN', sub=['↑ Old Oaks', '→ Carnival Mile']),
        dict(s=2560, title='BO-KAAP', sub=['↑ Signal Hill', '← Cableway']),
    ],
    theme=THEME, street_walls=True, skip_buildings=SKIP, default_height=default_height, max_buildings=1500, skyline_min=72, seed=23,
    tree_clear=[(W(*T.at(s)), 46) for s in range(int(S_YARD) + 10, int(S_FREE[0]) + 60, 40)],
    clear_circles=[(W(*FIN), 30), (W(-100, 330), 34), (W(-16, 150), 20)],
)

if __name__ == '__main__':
    citylib.run(CITY, __file__)

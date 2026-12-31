"""MEXICO CITY, the Night of the Dead: through the copper dome of the Monumento
a la Revolución -> the parade of giant puppets on Reforma -> alebrijes in the
Alameda -> Madero under cut paper -> up a flower bridge over the Zócalo and
through the great ofrenda -> over the ruins of the Templo Mayor -> out on the
old lake, where the great temple stands again before the volcano.

Files: mx_map.py (frame, route, map clean-up), mx_kit.py (shorthands),
mx_fiesta.py (figures), mx_places.py (buildings), mx_fleet.py (vehicles, lane
props), city.py (placing). Streets, squares and the plans of the monuments come
from the OpenStreetMap extract; the lake leg is invented.
Map data (c) OpenStreetMap contributors, ODbL.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import mx_fiesta as F  # noqa: E402
import mx_fleet as V  # noqa: E402
import mx_map as M  # noqa: E402
import mx_places as P  # noqa: E402
from mx_kit import *  # noqa: E402,F401,F403
from mx_map import DECK, END, GRID, LEN, LL, RNG, TERRACE, at, head, where, yy  # noqa: E402

citylib = M.citylib
LEG = {l['name']: r for l, r in zip(M.LEGS, RNG)}
WORLD = dict(at=LL(0, 0), label=False, keep_buildings=True)


def on(s, lat, y=0.0):
    x, z = at(s, lat)
    return (x, yy(s) + y, z)


# ------------------------------------------------------------------ dressing
def verge(s0, s1, step=18.0, lat=8.15, skip=()):
    """Marigold petals and candles along both sides of a street."""
    o, n = [], int((s1 - s0) // 13)
    for e in (-1, 1):
        for i in range(n):
            a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n
            if any(p < (a + b) / 2 < q for p, q in skip):
                continue
            c = '#FF8410' if i % 2 else '#F05E00'
            o.append(ribbon([(on(a, e * (lat - .5), .25), on(a, e * (lat + .5), .25)), (on(b, e * (lat - .5), .25), on(b, e * (lat + .5), .25))], c, c, .5))
        for i in range(int((s1 - s0) // step)):
            s = s0 + step * (i + .5)
            if not any(p < s < q for p, q in skip):
                x, y, z = on(s, e * (lat + (.25 if i % 2 else -.25)), .2)
                o += vela(x, y, z, (.95, .6, .78)[i % 3], .15)
    return o


def parapets(s0, s1, step=5.25):
    """Ropes of marigolds and candles on the walls of the causeway."""
    o, n = [], int((s1 - s0) // step)
    w = lambda a, i, e: (on(a, e * (7.36 if i % 2 else 7.24), 1.42 if i % 2 else 1.28), on(a, e * (7.0 if i % 2 else 7.06), 1.1 if i % 2 else 1.14))
    for e in (-1, 1):
        for i in range(n):
            a, b = s0 + step * i, s0 + step * (i + 1)
            c = ('#F06400', '#FF8A10')[i % 2]
            o.append(ribbon([w(a, i, e), w(b, i + 1, e)], c, c, .56))
            if (i + 2 * (e > 0)) % 4 == 0:
                o += vela(*on(a + step / 2, e * 7.2, 1.15), (.75, .55)[i // 4 % 2], .15)
    return o


def plaza():
    o = []
    for i, s in enumerate((62, 96, 130)):
        a, b = on(s, -10.5, 12.6), on(s + 3, 10.5, 12.6)
        for q in (a, b):
            o.append(beam((q[0], 0, q[2]), (q[0], 13.2, q[2]), .32, VIOLET, MAGENTA, .9))
        o += picado(a, b, 1.2, 2.6, 2.3, shift=i * 2)
    return o


def swarm(s0, s1, n, seed, lo=9.0, hi=20.0, side=17.0, span=(1.7, 3.0)):
    """Monarch butterflies: people here say the souls come home with them."""
    rng = random.Random(seed)
    o = []
    for i in range(n):
        s, lat = rng.uniform(s0, s1), rng.uniform(-side, side)
        y = rng.uniform(lo, hi) if abs(lat) < 8 else rng.uniform(3.0, hi)
        x, yb, z = on(s, lat, y)
        o += F.butterfly(x, yb, z, head(s) + rng.uniform(-60, 60), rng.uniform(*span), rng.uniform(.15, .95), rng.choice(['#FF8A14', '#FF9A1F', '#FFB030']))
    return o


def alameda():
    """A bower of marigold hoops, drums and paper lanterns in the park."""
    o = []
    a, b = LEG['Alameda Central']
    for k in range(6):
        s = a + 322 + 17 * k
        x, _, z = on(s, 0)
        c, c2 = ((MARI, MAGENTA), (MAGENTA, GOLD))[k % 2]
        pts = arch_line(0, 0, 0, 17.6, 11.2, 9)
        hoop = [beam(p, q, .95, c if j % 2 else mix(c, '#FF5A00', .35), c if j % 2 else mix(c, '#FF5A00', .45), 1.25) for j, (p, q) in enumerate(zip(pts, pts[1:]))]
        hoop += [flower(p[0], p[1], -.4, .7, c2, 1.5, 5) for p in pts[2:-2:2]]
        o += move(hoop, x, 0, z, head(s))
    rng = random.Random(8)
    for k in range(17):                 # round paper lanterns on poles
        s = a + 34 + 29 * k
        e = -1 if k % 2 else 1
        x, _, z = on(s, e * 10.4)
        c = FEAST[k % 6]
        h = rng.uniform(5.2, 7.0)
        o += [beam((x, 0, z), (x, h, z), .16, '#4A2A5A', c, .5), ball(x, h + .9, z, (1.05, 1.0, 1.05), c, c, 1.25, seg=8, rings=4), cyl(x, h - .2, z, .4, .2, GOLD, GOLD, 1.6, seg=6)]
    return o


def madero():
    """Forty strings of cut paper over the street, lit from below."""
    o = []
    a, b = LEG['Calle Madero'][0] + 96, LEG['Zócalo'][0] + 62
    n = int((b - a) // 16.5)
    for i in range(n):
        s = a + 16.5 * i
        d = (3.5, -3.5, 0)[i % 3]
        o += picado(on(s - d, -10.1, 13.6), on(s + d, 10.1, 13.6), 1.3, 3.0, 2.5, shift=i, g=.95)
    for i in range(9):                  # little altars at the shop fronts
        s = a + 22 + 62.0 * i
        e = 1 if i % 2 else -1
        x, _, z = on(s, e * 9.45)
        y = head(s) + (90 if e < 0 else -90)
        c = FEAST[i % 6]
        o += move([box(0, 0, 0, 3.4, .8, 1.1, c, c, .55), box(0, .8, -.2, 2.2, .7, .7, WHITE, '#FFD9B8', .7), flower(-1.2, 1.1, .1, .42), flower(1.2, 1.1, .1, .42), light(-.7, 1.5, -.2, .7, .16), light(.7, 1.5, -.2, .7, .16), ball(0, 1.85, -.2, (.38, .36, .34), BONE, '#F0C9B4', .8, seg=7, rings=5), box(-.13, 1.82, .1, .12, .14, .08, INK), box(.13, 1.82, .1, .12, .14, .08, INK)], x, 0, z, y)
    return o


def zocalo():
    """Thousands of petals and candles laid out as a great flower on the
    square below the bridge."""
    o = []
    cx, cz = 2447.0, 424.0
    for k, (r, w, c) in enumerate(((8, 3.0, MARI), (15.5, 2.4, MAGENTA), (22.5, 3.0, MARI), (30, 2.4, VIOLET), (37.5, 3.0, '#FF7A0A'))):
        n = 16 + 4 * k
        q = lambda rr, i: (cx + rr * math.cos(2 * math.pi * i / n), .1, cz + rr * math.sin(2 * math.pi * i / n))
        o.append(ribbon([(q(r, i), q(r + w, i)) for i in range(n + 1)], c, c, .75))
        m = int(2 * math.pi * r / 4.0)
        o.append(around(light(0, .05, 0, .95, .24), m, r - .6, c=(cx, cz)))
    for i in range(12):                 # petals
        a = 2 * math.pi * i / 12
        d, nn = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        f = lambda r, w: ((cx + d[0] * r - nn[0] * w, .16, cz + d[1] * r - nn[1] * w), (cx + d[0] * r + nn[0] * w, .16, cz + d[1] * r + nn[1] * w))
        o.append(ribbon([f(11.5, .1), f(17, 2.0), f(29, .1)], (TURQ, LIME)[i % 2], (TURQ, LIME)[i % 2], .8))
    o += [ball(cx, 1.4, cz, (4.6, 2.2, 4.6), MARI, '#FF7A0A', 1.0, seg=14, rings=5, half=True), *candle(cx, 3.2, cz, 5.0, .8)]
    # candle rows from the cathedral to the altar
    for x0, z0, x1, z1 in ((2434, 276, 2446, 322), (2454, 279, 2466, 324)):
        o.append(rep(light(x0, .05, z0, .95, .24), 16, (x1 - x0) / 15, 0, (z1 - z0) / 15))
    return o


def shore():
    """Lanterns along the water's edge and reeds."""
    o = []
    pts = [p for p in M.SHORE if -230 < p[1] < 660]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        n = max(2, int(math.dist((x0, z0), (x1, z1)) // 11))
        o.append(rep(light(x0 - 1.2, 0, z0, 1.5, .34), n, (x1 - x0) / n, 0, (z1 - z0) / n))
        o.append(ribbon([((x0 - 1.4, .1, z0), (x0 + .4, .1, z0)), ((x1 - 1.4, .1, z1), (x1 + .4, .1, z1))], '#8A5A4A', '#C87A5A', .5))
    return o


def terrace():
    """Landing in front of the temple: piers, fire bowls, flower steps."""
    o = []
    for e in (-1, 1):
        for s, k in ((LEN - 1.5, 1.0), (LEN - 34, .8)):
            x, z = at(s, e * 10.2)
            y = yy(s)
            o += [box(x, 0, z, 5.0, y - .4, 5.0, STONE, UP, .5, top=.86, yaw=head(s)), box(x, y - .4, z, 5.2, .7, 5.2, '#C8A890', '#FFA878', .9, yaw=head(s))] + P.fire(x, y + .3, z, 1.5 * k)
    x, z = at(LEN, 0, 3.2)
    o += [box(x, 0, z, 17.5, TERRACE - 1.6, 6, STONE, UP, .45, yaw=head(LEN)), box(x, TERRACE - 1.6, z, 18.2, 1.1, 6.4, MARI, '#FF7A0A', .9, yaw=head(LEN))]
    return o


# ---------------------------------------------------------------- placements
STONE, UP = P.STONE, P.UP


def figure(i, model, s, lat, k=1.2, turn=0.0):
    """Stands beside the avenue and looks at whoever comes along."""
    x, z = at(s, lat)
    return dict(id=f'desfile{i}', name='Gran Desfile', at=LL(x, z), yaw=round(head(s) + 180 + turn, 1), scale=k, parts=model, label=False, keep_buildings=True)


def afloat(i, model, s, lat, yaw, k=1.0, name='Trajinera'):
    x, z = at(s, lat)
    return dict(id=f'lago{i}', name=name, at=LL(x, z), yaw=round(yaw, 1), scale=k, parts=model, label=False, keep_buildings=True)


H0, H1 = head(where(3000, 200)), head(LEN)
S_RUIN, S_GATE = where(2663, 155), where(2741, 165)
S_ALTAR = where(2461, 357)
S_JAG = 462.0
bear = lambda deg, d: (END[0] + d * math.sin(math.radians(deg)), END[1] - d * math.cos(math.radians(deg)))
VOLC, SLEEP = bear(131, 1560), bear(116, 1690)
face_end = lambda p: math.degrees(math.atan2(END[0] - p[0], END[1] - p[1]))

LANDMARKS = [
    dict(id='monumento', name='Monumento a la Revolución', along=LL(*M.MONUMENT), parts=P.monument()),
    dict(id='opera', name='Palacio de Mármol', at=LL(1597, 104), yaw=-5.5, parts=P.opera()),
    dict(id='catedral', name='Catedral', at=LL(*M.CATHEDRAL), yaw=-GRID, parts=P.cathedral()),
    dict(id='ofrenda', name='La Gran Ofrenda', along=S_ALTAR, parts=P.ofrenda(DECK)),
    dict(id='gran_templo', name='Gran Templo', at=LL(*M.ahead(66)), yaw=round(H1 + 180, 1), y=1.3, parts=P.great_temple()),
    dict(id='columna', name='Columna Alada', at=LL(*M.GLORIETA), yaw=-90, scale=1.08, parts=P.winged_column()),
    dict(id='templo', name='Templo Mayor', along=S_RUIN, parts=P.ruins(DECK)),
    dict(id='jaguar', name='Alebrije Jaguar', along=S_JAG, yaw=180, parts=F.jaguar_gate()),
    dict(id='torre', name='Torre Mirador', at=LL(M.TOWER[0] + 2, M.TOWER[1] + 3), yaw=-GRID, parts=P.tower_crown(), keep_buildings=True),
    dict(id='palacio', name='Palacio Nacional', at=LL(2567.2, 396.5), yaw=-96.2, parts=P.palace_front(), keep_buildings=True),
    dict(id='sagrario', name='Sagrario', at=LL(2504.5, 277.5), yaw=-GRID, parts=P.sagrario(), label=False),
    dict(id='azulejos', name='Casa de Azulejos', at=LL(*at(where(1715, 243), -10.0)), yaw=round(head(where(1715, 243)) - 90, 1), parts=P.tile_house(22.0), keep_buildings=True, label=False),
    dict(id='hemiciclo', name='Hemiciclo', at=LL(1301.7, 130), yaw=-GRID, parts=P.hemicycle(), label=False),
    dict(id='fuente', name='Fuente Central', at=LL(*M.FOUNTAIN), parts=P.fountain(), label=False, keep_buildings=True),
    dict(id='arco', name='Alameda', along=LEG['Alameda Central'][0] + 12, parts=P.flower_arch('ALAMEDA'), label=False, keep_buildings=True),
    dict(id='puerta', name='Puerta de Tenochtitlan', along=where(2612, 250), on_deck=True, parts=P.flower_arch('TENOCHTITLAN', c=TURQ, c2=MARI, size=1.6) + [box(e * 8.7, -DECK, 0, 2.8, DECK, 2.8, STONE, UP, .5) for e in (-1, 1)], label=False, keep_buildings=True),
    dict(id='luz', name='Templo de luz', along=S_RUIN, parts=P.ghost_temple(DECK), label=False),
    dict(id='serpientes', name='Puerta de las Serpientes', along=S_GATE, on_deck=True, parts=P.serpent_gate(DECK), label=False),
    dict(id='volcan', name='Popocatépetl', at=LL(*VOLC), yaw=-131, parts=P.volcano(), label=False, keep_buildings=True),
    dict(id='sierra', name='Iztaccíhuatl', at=LL(*SLEEP), yaw=round(face_end(SLEEP), 1), parts=P.sleeping_mountain(), label=False, keep_buildings=True),
    dict(id='cerros', name='Sierra', at=LL(*END), parts=P.foothills(1640, -96, 128), label=False, keep_buildings=True),
    dict(id='isla', name='Isla', at=LL(*M.ahead(62)), yaw=round(H1 + 180, 1), parts=P.island(58, 56), label=False, keep_buildings=True),
    # the parade
    figure(1, F.catrina(), 268, -15.5, 1.2, -8), figure(2, F.charro(up=-1), 276, 15.5, 1.2, 8),
    figure(3, F.dancer(), 372, 18, 1.15, 10), figure(4, F.charro('#7A1E5E', MARI, LIME), 566, -15.5, 1.2, -8),
    figure(5, F.catrina(TURQ, '#2A4AC8', MAGENTA, -1), 632, 15.5, 1.2, 8), figure(6, F.dancer((TURQ, VIOLET, LIME, WHITE, MAGENTA)), 838, 17, 1.15, 10),
    figure(7, F.catrina(MARI, RED, TURQ), 962, -14.5, 1.2, -8), figure(8, F.charro('#14645A', MAGENTA, GOLD, -1), 1016, 15, 1.2, 8),
    # dream animals in the park
    figure(9, F.owl(), 1178, 16, 1.15, 25), figure(10, F.owl(MAGENTA, LIME, TURQ), 1392, -17, 1.1, -25),
    *[dict(id=f'colibri{i}', name='Colibrí', at=LL(*at(s, lat)), y=y, yaw=round(head(s) + 180 + t, 1), scale=1.25, parts=F.colibri(*c), label=False, keep_buildings=True) for i, (s, lat, y, t, c) in enumerate((
        (1236, -8, 17, 30, (TURQ, MAGENTA, MARI)), (1300, 9, 18.5, -28, (LIME, VIOLET, MARI)), (1512, -6, 17, 20, (VIOLET, MARI, TURQ))))],
    # on the lake
    dict(id='serpiente', name='Serpiente Emplumada', parts=F.serpent(at, DECK, 3076, 3, 72.0), **WORLD),
    afloat(1, F.serpent_head(), 3014, -25, H0 + 180 + 28, 1.25, 'Serpiente Emplumada'),
    afloat(2, F.axolotl(), 3318, 36, head(3318) + 180 + 34, 1.15, 'Ajolote'),
    afloat(3, F.trajinera('LUPITA'), 3040, 24, H0 + 168), afloat(4, F.trajinera('ROSITA', TURQ, MARI, 2), 3108, -36, H0 + 150), afloat(5, F.trajinera('MARGARITA', VIOLET, LIME, 1), 3150, 28, H0 + 200),
    afloat(6, F.trajinera('XÓCHITL', RED, GOLD, 3), 3236, -24, H0 + 176), afloat(8, F.trajinera('CARMEN', MAGENTA, GOLD, 2), 3410, 26, H1 + 172),
    afloat(9, F.trajinera('SOL', MARI, TURQ, 1), 3440, -27, H1 + 190),
    *[afloat(20 + i, F.chinampa(w, d, i, c), s, lat, head(s) + t, 1.0, 'Chinampa') for i, (s, lat, w, d, t, c) in enumerate((
        (3070, 62, 20, 44, 8, MARI), (3150, -70, 24, 48, -6, MARI), (3220, 66, 22, 40, 0, MAGENTA), (3040, -74, 18, 36, 12, MARI), (3370, -76, 24, 50, 4, MARI), (3420, 74, 22, 46, -8, MARI)))],
    # long dressings
    dict(id='flores', name='Flores', parts=verge(24, LEG['Zócalo'][0] - 6, skip=((160, 232), (S_JAG - 16, S_JAG + 20), (700, 770))), **WORLD),
    dict(id='plaza', name='Plaza', parts=plaza(), **WORLD),
    dict(id='alameda', name='Alameda', parts=alameda() + swarm(1240, 1580, 46, 3), **WORLD),
    dict(id='madero', name='Papel picado', parts=madero(), **WORLD),
    dict(id='zocalo', name='Zócalo', parts=zocalo(), **WORLD),
    dict(id='pretil', name='Pretiles', parts=parapets(LEG['Zócalo'][0] + 20, LEN - 6), **WORLD),
    dict(id='orilla', name='Orilla', parts=shore(), **WORLD),
    dict(id='mariposas', name='Mariposas', parts=swarm(2960, 3480, 74, 11, 8.5, 24, 34, (1.8, 3.6)), **WORLD),
    dict(id='terraza', name='Terraza', parts=terrace(), **WORLD),
]


def default_height(t, area, u, x, z):
    x += M.START[0]
    if t['building'] in ('church', 'cathedral'):
        return 16 + 5 * u
    if x < 380:
        return 11 + 14 * u if area < 700 else 20 + 22 * u
    if x < 1090:
        return 12 + 16 * u if area < 500 else 26 + 40 * u
    if x < 1680:
        return 14 + 12 * u if area < 500 else 22 + 26 * u
    if x > 2480:                         # keep the view to the temple open
        return 7 + 5 * u
    h = 12 + 6 * u if area < 500 else 15 + 7 * u
    return h if u < .55 else 26.2 + 6 * (u - .55)


CITY = dict(
    id='mexico_city', name='Mexico City', country='Mexico', subtitle='Monumento → Alameda → Zócalo → Gran Templo',
    blurb='Dance with giant sugar-skull puppets, burst through a pyramid of candles and chase the feathered serpent over the lost lake.',
    origin=M.ORIGIN, bbox=M.BBOX, query=M.QUERY, accent=MARI, palette=PALETTE, seed=11, skyline_min=60, max_buildings=1700, legs=M.LEGS, street_walls=True, default_height=default_height,
    finale=dict(name='Gran Templo', callout='GRAN TEMPLO IGNITED!', hud_title='MÉXICO IGNITED', colors=[MARI, TURQ, MAGENTA, GOLD, VIOLET, LIME]),
    landmarks=LANDMARKS,
    tree_clear=[(LL(*M.GLORIETA), 30), (LL(1560, 160), 60), (LL(1470, 120), 30)],
    far_clear=[(LL(3900, 300), 1500)],
    vehicles=[
        dict(type='TaxiRosa', size=[1.96, 1.85, 4.5], weight=4, parts=V.taxi()),
        dict(type='Bochito', size=[2.0, 2.0, 4.1], weight=3, parts=V.bocho()),
        dict(type='CamionetaFlores', size=[2.0, 2.4, 5.4], weight=3, parts=V.pickup()),
        dict(type='Pesero', size=[2.3, 3.0, 6.9], weight=2, parts=V.pesero()),
        dict(type='CarritoCamotes', size=[1.7, 3.4, 3.0], weight=2, parts=V.camote()),
    ],
    carriage=dict(type='MetroNaranja', length=14.0, height=3.2, parts=V.metro()),
    roller=dict(name='BOLA DE FERIA', radius=1.18, parts=V.fiesta_ball()),
    swinger=dict(name='PIÑATA', radius=1.5, parts=V.pinata(1.3)),
    hurdle=dict(name='CEMPASÚCHIL', parts=V.crates()),
    signs=['TACOS AL PASTOR', 'PAN DE MUERTO', 'LUCHA', 'CEMPASÚCHIL', 'MARIACHI', 'OFRENDA', 'CHURROS', 'CAFÉ DE OLLA', 'PAPEL PICADO', 'LA CATRINA', 'ALEBRIJES', 'ELOTES', 'CHOCOLATE', '¡ÓRALE!', 'AGUAS FRESCAS', 'VIVA LA NOCHE'],
    road_signs=[
        dict(s=120, title='REFORMA', sub=['↑ Alameda', '→ Bosque'], shield='R1'),
        dict(s=800, title='CENTRO', sub=['↑ Alameda', '← Mercado de flores']),
        dict(s=1650, title='MADERO', sub=['↑ Zócalo', '← Palacio de Mármol']),
        dict(s=2170, title='ZÓCALO', sub=['↑ La Gran Ofrenda', '↑ Templo Mayor']),
    ],
    theme=dict(
        deck='stone_arch', facade=dict(tower='#7E86B8', mid='#E0A050', low='#C8564A'), facade_style=dict(low='classic', mid='classic', tower='modern'), window='#FFC878', tree='#2C6A4A', sign_spacing=9, ped_rails=False, far_city=.55,
        look=dict(zenith='#0D0430', middle='#3C1272', horizon='#C22F7E', glow='#FF7A1F', glow_power=.8, orb='#FFF0CC', orb_size=.082, orb_height=.40, stars=1, clouds=.22, cloud_lit='#B8448E', cloud_dark='#1A0A3E',
                  key='#DCC8FF', key_power=1.15, ambient=[1.12, .92, 1.12], neon=[MARI, MAGENTA, TURQ], lamp='#FFB054', trim=.34, media=.02, wetness=.25, haze=.26, saturation=1.12, weather='petals', fall_color='#FF9A1F',
                  ground='#2C2430', street='#26202E', pavement='#584450', roof='#3A2430')),
)

# ------------------------------------------------------- hooks into the kit
_build_route = citylib.build_route


def _with_lake(city, osm, proj):
    M.prepare(osm)
    return _build_route(city, osm, proj)


citylib.build_route = _with_lake

if __name__ == '__main__':
    if '--faces' in sys.argv:
        for l in LANDMARKS:
            print(l['id'], len(citylib.expand(l['parts'])))
        print('total', sum(len(citylib.expand(l['parts'])) for l in LANDMARKS))
    else:
        citylib.run(CITY, __file__)

"""Rio de Janeiro: down the Sambadrome through the floats -> the samba tunnel ->
a tambourine on Praça da Cruz Vermelha -> painted Lapa -> up onto the white
aqueduct along the yellow tram -> round the hill of Santa Teresa and down the
tiled steps -> Praça Paris -> marina -> tropical garden -> Flamengo beach and a
cable-car terrace in the bay, facing the Sugarloaf.

rio_route.py  frame, extract, legs        rio_parade.py  stands and floats
rio_lapa.py   tunnel to staircase         rio_bay.py     gardens, bay, mountains
rio_fleet.py  vehicles, tram, hazards     rio_base.py    colours, primitives
Map data (c) OpenStreetMap contributors, ODbL.
"""
import math
import os
import random
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, DIR)
import rio_bay as bay  # noqa: E402
import rio_fleet as fleet  # noqa: E402
import rio_lapa as lapa  # noqa: E402
import rio_parade as parade  # noqa: E402
import rio_route as r  # noqa: E402
from rio_base import INK, ORANGE, PALETTE, PARROT, PINK, RED, SUN, TURQ, VIOLET, WARM, WHITE, beam, box, hill, lights, moved, palm, panel, part  # noqa: E402

citylib, bl, W = r.citylib, r.citylib.bl, r.W
THEME = dict(
    deck='bridge', facade=dict(tower='#9A8FD0', mid='#E2A070', low='#F08A6A'), facade_style=dict(low='classic', mid='classic', tower='modern'),
    window='#FFD48A', tree='#1F8A5C', sign_spacing=8, ped_rails=True, far_city=.35,
    look=dict(zenith='#1A0850', middle='#5C1688', horizon='#F2405A', glow='#FF8A2E', glow_power=.8, orb='#FFA650', orb_size=.055, orb_height=.24, stars=.45, clouds=.34,
              cloud_lit='#FF6A9A', cloud_dark='#3A1268', key='#FFC890', key_power=1.3, ambient=[1.12, .96, 1.08], neon=[PINK, TURQ, SUN], lamp='#FFC070', trim=.34, media=.06,
              wetness=.3, haze=.32, saturation=1.12, weather='confetti', ground='#26313A', street='#2A2636', pavement='#5A5266', roof='#3A2A3A'))

OSM = citylib.fetch(DIR, 'osm', r.QUERY)
PROJ = citylib.Proj(*r.ORIGIN)
bl.LAT0, bl.LON0, bl.MLAT, bl.MLON = PROJ.lat, PROJ.lon, PROJ.mlat, PROJ.mlon
WPS, RNG = citylib.build_route(dict(legs=r.LEGS, theme=THEME), OSM, PROJ)
RT = bl.Route(WPS)
LEN = WPS[-1]['s']
SX, SZ = r.START
LEG = {l['name']: q for l, q in zip(r.LEGS, RNG)}


def track(s, lat=0.0, lift=0.0):
    """Working position at s, `lat` metres to the right, `lift` above the lanes."""
    t = max(0.0, min(LEN, s))
    p, h = RT.at(t)
    d = s - t
    return float(p[0] + SX - h[1] * lat + h[0] * d), float(p[1] + lift), float(p[2] + SZ + h[0] * lat + h[1] * d)


def at(s, lat=0.0):
    q = track(s, lat)
    return q[0], q[2]


def yy(s):
    return track(s)[1]


def head(s):
    h = RT.at(max(0.0, min(LEN, s)))[1]
    return math.degrees(math.atan2(h[0], h[1]))


track.head = head


def where(x, z, a=0.0, b=None):
    return float(RT.project(x - SX, z - SZ, a, b or LEN))


def yaw_to(dx, dz):
    return round(math.degrees(math.atan2(dx, dz)), 2)


# ---------------------------------------------------------------- key places
S_IN, S_OUT = where(-189, 293), where(129, 211)          # tunnel mouths
S_CRUZ = where(483, 74)
S_FORK = where(870, 149)                                 # the ramp leaves Mem de Sá
A0, A1 = (1377.0, 43.0), (1299.0, 338.0)                 # ends of the aqueduct (OSM)
S_ARCH0, S_ARCH1 = where(1350, 146), where(*A1, a=2000, b=2400)
S_STEP0, S_STEP1 = LEG['Escadaria'][0] - 6, LEG['Escadaria'][0] + 152
TUBE = S_OUT - S_IN - 4
FIN = track(LEN)
SUGAR = (FIN[0] + .50 * 1120, FIN[2] + .866 * 1120)
URCA = (FIN[0] + .10 * 1010, FIN[2] + .995 * 1010)
world = dict(at=W(0, 0), label=False, keep_buildings=True)
rng = random.Random(21)


# ----------------------------------------------------------------- dressing
def lapa_nights():
    """Painted houses, flags and ribbons between the tunnel and the ramp."""
    a, b = S_OUT + 34, S_CRUZ - 62
    c, d = S_CRUZ + 58, S_FORK + 70
    spans = [(a, a + 80, 1), (a + 30, a + 110, -1), (b - 80, b, 1)]
    spans += [(c, c + 70, -1), (c + 16, c + 96, 1), (c + 110, c + 190, -1), (c + 140, c + 212, 1), (d - 90, d - 20, -1), (d - 60, d, 1)]
    o = lapa.house_row(at, head, spans)
    o += lapa.bunting(at, yy, head, a + 6, b - 10, 19) + lapa.bunting(at, yy, head, c + 6, c + 90, 19)
    return o + lapa.ribbons(at, yy, head, [c + 118, c + 142, c + 166])


def tram_line():
    s1 = S_STEP0 - 4
    o = lapa.tramway(track, S_FORK + 74, s1, .02)
    o += lapa.under(track, yy, S_ARCH1 + 1, S_STEP0 + 2)
    o += lapa.hillside(track, yy, [(S_ARCH1 + 14, S_STEP0 - 6, 1, 13, 20, -3), (S_ARCH1 + 18, S_STEP0 - 30, 1, 27, 38, 0), (S_ARCH1 + 6, S_ARCH1 + 60, -1, 14, 20, -7)])
    return o


def steps():
    o = lapa.staircase(track, yy, head, S_STEP0, S_STEP1)
    o += lapa.under(track, yy, S_STEP0, S_STEP1, col='#5A1414', e='#C8281E', g=.45)
    o += lapa.hillside(track, yy, [(S_STEP0 + 6, S_STEP1 - 30, 1, 15.5, 18, -5), (S_STEP0 + 10, S_STEP1 - 40, -1, 15.5, 18, -6)], seed=4)
    return o


def seafront():
    """Wave promenades, palms and yachts from Praça Paris to the beach."""
    o = []
    a, b = LEG['Marina da Glória'][0] + 14, LEG['Jardim Tropical'][0] + 12
    o += bay.waves(track, a, b, -6.5, 6.5, 4, lam=17, step=2.85, base=False)
    for e in (-1, 1):
        o += bay.waves(track, a + 112, b, *sorted((e * 7.4, e * 13.4)), 2, lam=17, step=3.0)
    p0, p1 = LEG['Praça Paris'][0], LEG['Praça Paris'][1]
    for e in (-1, 1):                       # the French garden of Praça Paris
        o += bay.balustrade(track, p0 + 62, p1 - 136, e * 8.2)
        for i in range(8):
            x, z = at(p0 + 70 + 17 * i, e * 11.6)
            o += moved(bay.topiary(4.2 + (i % 2)), x, 0, z)
    o += bay.waves(track, p0 + 8, p0 + 58, -6.5, 6.5, 4, lam=17, step=2.85, base=False)
    s = p0 + 205
    k = 0
    while s < LEN - 70:
        g = LEG['Jardim Tropical']
        if not (g[0] + 10 < s < g[1] - 90) and not (LEG['Praça Paris'][1] - 130 < s < LEG['Praça Paris'][1] - 40):
            for e in (-1, 1):
                up = yy(s) > 2
                x, z = at(s + (8 if e > 0 else 0), e * rng.uniform(17.5, 20) if up else e * rng.uniform(13.5, 16))
                o += palm(x, 0, z, rng.uniform(12, 16) + (3 if up else 0), rng, n=6)
        s += 38
        k += 1
    for x, z, L, y, c in ((2128, 800, 13, 30, PINK), (2150, 852, 12, 60, SUN), (2180, 892, 14, 48, TURQ), (2222, 918, 12, 70, WHITE), (2262, 926, 13, 95, ORANGE), (2196, 836, 15, 20, PARROT), (2240, 872, 13, 55, PINK),
                          (2150, 760, 14, 10, TURQ), (2290, 890, 14, 80, SUN), (2215, 790, 13, 40, RED), (2275, 840, 12, 15, WHITE), (2120, 730, 12, 65, ORANGE), (2320, 850, 13, 120, PINK), (2185, 730, 14, 100, SUN)):
        o += bay.sailboat(x, z, y, L * 1.25, c, rng)
    for s, lat, h, y, k, up, c in ((LEG['Marina da Glória'][0] + 60, 12, 17, 20, 1.5, 1.4, (RED, SUN, TURQ)), (LEG['Marina da Glória'][0] + 84, 19, 21, 28, 1.4, .4, ('#1E78FF', SUN, TURQ)), (LEG['Marina da Glória'][0] + 210, -13, 18, -25, 1.5, 1.6, ('#1E78FF', SUN, SUN)),
                                   (LEG['Marina da Glória'][0] + 232, -21, 23, -15, 1.3, .8, (RED, SUN, '#1E78FF')), (LEG['Praia do Flamengo'][0] + 70, 14, 21, 12, 1.5, 1.2, (RED, SUN, TURQ))):
        x, z = at(s, lat)
        o += bay.macaw(x, h, z, head(s) + y, k, up, c)
    g, q = LEG['Passarela da Glória'], random.Random(14)
    for i in range(14):                     # paper kites over the park
        s, e = g[0] - 20 + 17 * i, 1 if i % 2 else -1
        x, z = at(s, e * q.uniform(11, 24))
        o += bay.pipa(x, yy(s) + q.uniform(10, 19), z, head(s) + q.uniform(-25, 25), q.uniform(1.2, 1.9), PALETTE[i % 6], PALETTE[(i + 2) % 6])
    return o


def beach():
    """Sand, parasols, kiosks and nets at the north end of Praia do Flamengo."""
    C = [(2592, 1238), (2520, 1340), (2478, 1425), (2420, 1570), (2375, 1680), (2332, 1792)]
    o, R = [], []
    for i, (x, z) in enumerate(C):
        a, b = C[max(0, i - 1)], C[min(len(C) - 1, i + 1)]
        m = math.dist(a, b)
        nx, nz = -(b[1] - a[1]) / m, (b[0] - a[0]) / m
        R.append([(x - nx * 4, .035, z - nz * 4), (x + nx * 62, .035, z + nz * 62), (x + nx * 30, -.4, z + nz * 30)])
    o.append(part('loft', '#E8C48A', '#FFC07A', .5, rings=[[[round(v, 2) for v in q] for q in g] for g in R], caps=False))
    o += [beam((*[C[i][0] + 3, .05, C[i][1] + 1],), (C[i + 1][0] + 3, .05, C[i + 1][1] + 1), .7, WHITE, WHITE, .9) for i in range(len(C) - 1)]
    q = random.Random(6)
    for _ in range(26):
        t = q.uniform(.12, .75)
        i = min(len(C) - 2, int(t * (len(C) - 1)))
        f = t * (len(C) - 1) - i
        x, z = C[i][0] + (C[i + 1][0] - C[i][0]) * f, C[i][1] + (C[i + 1][1] - C[i][1]) * f
        x, z = x - q.uniform(8, 48), z - 4
        if abs(where(x, z) - LEN) > 1 and math.dist((x, z), at(where(x, z))) < 11:
            continue
        o += bay.parasol(x, z, q.choice(PALETTE), q.choice([SUN, TURQ, PINK, WHITE]), q)
    s0 = LEN - 170
    for ds, lat, i in ((0, 15, 0), (34, -15, 1), (62, 16, 1)):
        x, z = at(s0 + ds, lat)
        o += moved(bay.kiosk((PINK, TURQ, SUN)[i % 3], i), x, 0, z)
    for ds, lat in ((30, 32), (72, 38)):
        x, z = at(s0 + ds, lat)
        o += bay.net(x, z, head(s0) + 20)
    return o


def hills():
    """Green-black ridges round the city, their lower slopes full of windows."""
    o, q = [], random.Random(31)
    for x, z, h, a, b, n, w0, w1, seed in (
            (300, 700, 96, 330, 210, 40, 3.4, 6.2, 41), (860, 760, 122, 330, 230, 44, 3.4, 6.2, 42), (1330, 900, 84, 230, 200, 26, 3.6, 6.2, 43), (-760, 640, 108, 260, 230, 34, 3.6, 7.2, 44),
            (-150, 1010, 130, 330, 240, 40, 3.4, 6.2, 45), (640, 1330, 215, 520, 330, 26, 3.4, 6.2, 46), (-560, -1150, 104, 330, 220, 24, 0, 3.1, 47)):
        o += [hill(x, z, h, a, b, '#10302C', '#1C5444', .32, seg=16, rings=6, rough=.12, seed=seed)] + lights(x, z, h, a, b, n, q, 3.4, w0, w1, .05, .55)
    return o


def ridges():
    o = []
    for x, z, h, a, b, y, seed in ((-1420, 760, 210, 560, 300, 60, 51), (-1080, 1330, 290, 620, 360, 40, 52), (430, 1960, 270, 640, 330, -10, 53), (1220, 1760, 190, 520, 300, 10, 54)):
        o.append(hill(x, z, h, a, b, '#10302C', '#1C5444', .3, seg=18, rings=7, rough=.15, seed=seed, yaw=y))
    return o


def niteroi():
    """Hills across the bay with a string of shore lights."""
    o, q = [], random.Random(8)
    for x, z, h, a, b, y, seed in ((3950, 520, 130, 420, 170, 80, 61), (4010, 1180, 190, 520, 210, 95, 62), (4030, 1890, 150, 460, 190, 100, 63), (3960, 2500, 210, 420, 200, 70, 64)):
        o.append(hill(x, z, h, a, b, '#1A2A3A', '#2C4A5E', .34, seg=16, rings=6, rough=.16, seed=seed, yaw=y))
    for _ in range(46):
        z = q.uniform(300, 2650)
        x, y = 3790 + q.uniform(-14, 14), q.uniform(3, 26)
        o.append(panel((x, y, z), (x, y + 5, z), (x, y + 5, z + 6), (x, y, z + 6), WARM, q.choice([WARM, SUN, WHITE]), 2.2))
    return o


# ---------------------------------------------------------------- landmarks
sugar, sugar_top = bay.sugarloaf(*SUGAR)
urca, urca_top = bay.urca(*URCA)
AY = yaw_to(A1[0] - A0[0], A1[1] - A0[1])
AL = math.dist(A0, A1)
AM = ((A0[0] + A1[0]) / 2, (A0[1] + A1[1]) / 2)
JOIN = (S_ARCH0 + 16 - S_ARCH1) + AL / 2                 # where the parapets start, along the aqueduct
GARDEN = LEG['Jardim Tropical'][0] + 34
gr = random.Random(12)
LANDMARKS = [
    dict(id='toucan', name='Tucano', along=122.0, parts=parade.toucan()),
    dict(id='apoteose', name='Apoteose', along=322.0, parts=parade.apoteose()),
    dict(id='arcos', name='Arcos da Lapa', label=False, at=W(*AM), yaw=AY, parts=lapa.arcos(AL, r.DECK, JOIN, AL / 2 - 27)),
    dict(id='bondinho', name='Pão de Açúcar', at=W(*SUGAR), keep_buildings=True, parts=moved(sugar, -SUGAR[0], 0, -SUGAR[1])),
    dict(id='corcovado', name='Corcovado', at=W(-235, 1770), keep_buildings=True, parts=bay.corcovado(0, 0, 400, 3.5, 180 - 6)),
    dict(id='gate', name='Portal das Plumas', along=56.0, label=False, parts=parade.plume_gate()),
    dict(id='jaguar', name='Onça', along=196.0, parts=parade.jaguar()),
    dict(id='peacock', name='Pavão', along=264.0, parts=parade.peacock()),
    dict(id='stands', name='Arquibancadas', parts=parade.stands(at, head(150), -28, 320), **world),
    dict(id='tunnel', name='Túnel do Samba', along=(S_IN + S_OUT) / 2, parts=lapa.tunnel(TUBE)),
    dict(id='morro', name='Morro de Paula Matos', along=(S_IN + S_OUT) / 2, label=False, parts=lapa.tunnel_hill(TUBE)),
    dict(id='mouth', name='Túnel do Samba', along=S_IN, label=False, parts=lapa.portal('SAMBA', PINK)),
    dict(id='mouth2', name='Túnel do Samba', along=S_OUT, yaw=180, label=False, parts=lapa.portal('', SUN)),
    dict(id='pandeiro', name='Roda de Samba', along=S_CRUZ, parts=lapa.samba_circle()),
    dict(id='lapa', name='Noites da Lapa', parts=lapa_nights(), **world),
    dict(id='caipirinha', name='Caipirinha', at=W(*at(S_FORK - 40, -13)), y=15.5, scale=1.45, yaw=round(head(S_FORK - 40) + 12, 1), label=False, keep_buildings=True, parts=lapa.caipirinha()),
    dict(id='lapagate', name='Lapa', along=S_FORK + 66, on_deck=True, label=False, keep_buildings=True, parts=lapa.lapa_gate()),
    dict(id='catedral', name='Catedral', at=W(1264, -57), parts=lapa.catedral()),
    dict(id='bonde', name='Bonde', parts=tram_line(), **world),
    dict(id='escadaria', name='Escadaria', parts=steps(), **world),
    dict(id='lampadario', name='Lampadário da Lapa', at=W(*at(LEG['Praça Paris'][0] + 34, -14)), label=False, parts=lapa.lampadario()),
    dict(id='fonte', name='Chafariz', at=W(*at(LEG['Praça Paris'][1] - 118, 27)), parts=bay.fountain()),
    dict(id='igreja', name='Igreja da Glória', at=W(1805, 1138), y=48, yaw=12, scale=1.6, keep_buildings=True, parts=bay.igreja()),
    dict(id='outeiro', name='Outeiro da Glória', at=W(1805, 1145), label=False, keep_buildings=True, parts=[hill(0, 0, 47, 165, 140, '#10302C', '#1C5444', .36, seg=16, rings=6, rough=.1, seed=71, shape=lambda t: .25 + .75 * (1 - t) ** .8)] + lights(0, 0, 47, 165, 140, 22, gr, 2.8, 2.6, 6.8, .05, .5)),
    dict(id='orla', name='Marina da Glória', parts=seafront(), **world),
    dict(id='praia', name='Praia do Flamengo', parts=beach(), **world),
    dict(id='terraco', name='Mirante da Baía', parts=bay.terrace((FIN[0], FIN[2], FIN[1]), head(LEN), None, urca_top, sugar_top), **world),
    dict(id='urca', name='Morro da Urca', parts=urca, **world),
    dict(id='morros', name='Santa Teresa', parts=hills(), **world),
    dict(id='serra', name='Serra da Carioca', parts=ridges(), **world),
    dict(id='niteroi', name='Niterói', parts=niteroi(), **world),
]
LANDMARKS += [dict(id=f'caramanchao{i}', name='Caramanchão', along=LEG['Praça Paris'][1] - 122 + 15 * i, label=False, keep_buildings=True, parts=bay.pergola([PINK, '#FF5AB0', (ORANGE, VIOLET)[i % 2]], i)) for i in range(4)]
LANDMARKS += [dict(id=f'jardim{i}', name='Jardim Tropical', along=GARDEN + 13.0 * i, label=False, keep_buildings=True, parts=bay.garden_arch(i, gr)) for i in range(7)]


def heights(t, area, u, x, z):
    """Low painted Lapa, towers of the Centro, apartment blocks in Glória."""
    x, z = x + SX, z + SZ
    if x > 2050 and z > 500:
        return 7
    if 1150 < x < 1480 and 60 < z < 420:   # the aqueduct stays in view
        return 6 + u * 2
    if x < 1250 and z > -60:
        return 9 + u * 6 if area < 420 else 13 + u * 14
    if z < 330:
        return 38 + u * 62 if area > 700 else 20 + u * 26
    if z > 560:
        return 26 + u * 16
    return 10 + u * 7 if area < 420 else 18 + u * 18


SETORES = [e['id'] for e in OSM if e.get('tags', {}).get('name', '').startswith('Setor')]
GREEN = [(at(s), 46) for s in range(int(LEG['Praça Paris'][1]) - 150, int(LEN), 55)]
GREEN += [(at(s, -80), 62) for s in range(int(LEG['Praça Paris'][1]) - 100, int(LEN), 60)] + [(at(s, 70), 38) for s in range(int(LEG['Praça Paris'][1]) - 40, int(LEG['Marina da Glória'][0]) + 200, 50)]
CITY = dict(
    id='rio', name='Rio de Janeiro', country='Brazil', subtitle='Sambódromo → Arcos da Lapa → Pão de Açúcar',
    blurb='Crash the carnival parade, ride the yellow tram over the white arches and tumble down a tiled stairway to the bay.',
    origin=r.ORIGIN, bbox=r.BBOX, query=r.QUERY, accent=PINK, palette=PALETTE, legs=r.LEGS, street_walls=True,
    finale=dict(name='Pão de Açúcar', callout='SUGARLOAF IGNITED!', hud_title='RIO IGNITED', colors=[PINK, SUN, PARROT, TURQ, ORANGE, VIOLET]),
    landmarks=LANDMARKS,
    vehicles=[
        dict(type='TaxiCarioca', size=[1.92, 1.72, 4.6], weight=4, parts=fleet.taxi()),
        dict(type='BugreDePraia', size=[2.05, 1.95, 3.9], weight=3, parts=fleet.buggy()),
        dict(type='CaminhaoDeSom', size=[2.4, 3.9, 6.2], weight=2, parts=fleet.sound_truck()),
        dict(type='Onibus', size=[2.52, 3.2, 9.9], weight=1.4, parts=fleet.bus()),
    ],
    carriage=dict(type='Bonde', length=14.0, height=3.2, parts=fleet.bonde()),
    roller=dict(name='SURDO', radius=1.2, parts=fleet.surdo_roller()),
    swinger=dict(name='BONDINHO', radius=1.4, parts=fleet.cabin_swinger()),
    hurdle=dict(name='ÁGUA DE COCO', parts=fleet.coconuts()),
    signs=['SAMBA', 'CARNAVAL', 'LAPA', 'ÁGUA DE COCO', 'FOLIA', 'BONDE', 'ALEGRIA', 'CAIPIRINHA', 'BATUCADA', 'PÃO DE QUEIJO', 'AÇAÍ', 'GLÓRIA', 'BLOCO NA RUA', 'CHORINHO', 'SAÚDE!', 'BOA NOITE'],
    road_signs=[
        dict(s=28, title='SAMBÓDROMO', sub=['↑ Apoteose', '← Centro']),
        dict(s=S_OUT + 60, title='LAPA', sub=['↑ Arcos da Lapa', '→ Santa Teresa']),
        dict(s=LEG['Praça Paris'][0] + 70, title='GLÓRIA', sub=['↑ Marina', '← Aeroporto']),
        dict(s=LEG['Marina da Glória'][0] + 170, title='FLAMENGO', sub=['↑ Praia', '→ Catete']),
    ],
    theme=THEME, skip_buildings=SETORES + [22472877], default_height=heights, max_buildings=1500, skyline_min=62, seed=17,
    tree_clear=[(W(*q), rad) for q, rad in GREEN] + [(W(FIN[0], FIN[2]), 190), (W(*at(S_CRUZ)), 44), (W(*at(S_IN - 40)), 40)],
)

if __name__ == '__main__':
    citylib.run(CITY, __file__)

"""SEOUL: lantern square -> through Gwanghwamun -> palace court -> cherry
blossom tunnel -> hanok lane -> neon crossing -> down into the lantern stream
-> through the covered market -> through the old east gate -> treetop skyway ->
through the Silver Wave -> terrace facing Namsan and its tower.

Files: seo_route.py (frame, legs, map clean-up), seo_kit.py (shorthands, tiled
roofs, letters), seo_palace.py (gates, halls, hanok, mountains), seo_stream.py
(stream, market, crossing, blossom), seo_silver.py (skyway, design hall,
Namsan), seo_fleet.py (vehicles and hazards), city.py (placing).
Map data (c) OpenStreetMap contributors, ODbL.
"""
import math
import os
import random
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, DIR)
import seo_fleet as fl  # noqa: E402
import seo_palace as pa  # noqa: E402
import seo_route as r  # noqa: E402
import seo_silver as sv  # noqa: E402
import seo_stream as st  # noqa: E402
from seo_kit import (CYAN, D_RED, FLOOD, GOLD, GRANITE, MINT, PALETTE, PINK, SILVER, VIOLET, WARM, WHITE, Fr, ball, beam, box, cherry, crown, cyl, festoon, poly,  # noqa: E402
                     rep, silk, text)

citylib, bl, W = r.citylib, r.bl, r.W
OSM = citylib.fetch(DIR, 'osm', citylib.standard_query(r.BBOX))
THEME = dict(
    deck='steel', facade=dict(tower='#9FB4D8', mid='#A9A3C9', low='#C9B8C4'), facade_style=dict(low='classic', mid='modern', tower='modern'),
    window='#FFE3B8', tree='#FF93C6', sign_spacing=9,
    look=dict(zenith='#0A0A33', middle='#2B1E6E', horizon='#2E8FB0', glow='#7A5CFF', glow_power=.45, orb='#F4F0FF', orb_size=.062, orb_height=.4, stars=1.0, clouds=.12,
              cloud_lit='#8E7AD8', cloud_dark='#141040', key='#DCE2FF', key_power=1.25, ambient=[1.0, .98, 1.16], neon=[MINT, PINK, VIOLET], lamp='#FFE6C4', trim=.45, media=.3,
              wetness=.35, haze=.3, saturation=1.12, weather='petals'))

WPS, RNG = citylib.build_route(dict(legs=r.LEGS, theme=THEME), OSM, r.PROJ)
RT = bl.Route(WPS)
LEN = WPS[-1]['s']
SX, SZ = r.START


class Track:
    """Frames on the route: u right, v up, w ahead."""

    def __init__(self, ground=False):
        self.ground = ground

    def fr(self, s, lat=0.0, y=None):
        p, h = RT.at(s)
        p = (p[0] + h[0] * max(0, s - LEN), p[1], p[2] + h[1] * max(0, s - LEN))     # beyond the terrace: straight on
        y = y if y is not None else (0.0 if self.ground else float(p[1]))
        return Fr((float(p[0]) + SX, y, float(p[2]) + SZ), (float(h[0]), float(h[1]))).at(lat)

    def side(self, s, lat, y=None):
        """Frame on the edge of the lane, looking away from it."""
        return self.fr(s, lat, y).at(0, 0, 0, 90 if lat > 0 else -90)


T, G = Track(), Track(True)


def where(x, z, a=0.0, b=None):
    return float(RT.project(x - SX, z - SZ, a, LEN if b is None else b))


GATE_S = where(*r.GATE, 200, 330)
EAST_S = where(*r.EAST_GATE, 380, 600)
HEUNG_S = where(*r.HEUNG, 2800, 3200)
S_IN, S_OUT = RNG[5][0] + 8, RNG[6][0] + 62                        # the stream bed
M_IN, M_OUT = where(*r.MARKET[0], 2300, 2700) - 6, 0
M_OUT = M_IN + 330
WAVE_IN, WAVE_OUT = LEN - 238, LEN - 110


# ----------------------------------------------------------------- dressing
def plaza():
    """Silk lanterns, stone guardians, a ring sphere and media walls."""
    o = []
    s, k = 16.0, 0
    while s < GATE_S - 20:
        for e in (-1, 1):
            o += silk(T.fr(s), e * 8.7, 0, e, 4.6)
        s += 15
        k += 1
    for e in (-1, 1):
        o += pa.haetae(T.fr(GATE_S - 27, e * 12.6))
    # celestial globe: golden rings on a stone base
    F = T.fr(134, 19)
    o += [cyl(F, 0, 0, 0, 3.4, 1.2, GRANITE, FLOOD, .5, seg=10), cyl(F, 0, 1.2, 0, 3.0, .2, GOLD, GOLD, 1.5, seg=10), ball(F, 0, 5.6, 0, 1.0, '#7FD8FF', CYAN, 1.6, seg=8, rings=5)]
    for a in range(3):
        P = [(3.3 * math.cos(t) * math.cos(a * 1.05), 5.6 + 3.3 * math.sin(t), 3.3 * math.cos(t) * math.sin(a * 1.05)) for t in (2 * math.pi * i / 14 for i in range(14))]
        o += poly(F, P, .22, GOLD, GOLD, 1.3, close=True)
    o += poly(F, [(3.5 * math.cos(t), 5.6 + .9 * math.sin(t), 3.5 * math.sin(t)) for t in (2 * math.pi * i / 14 for i in range(14))], .3, GOLD, WARM, 1.6, close=True)
    for s, lat, turn, w, h, kind, seed in ((66, -24, -24, 17, 21, 'bars', 1), (108, -26, -20, 18, 24, 'waves', 3), (172, 25, 22, 16, 23, 'petal', 2), (216, 28, 18, 16, 20, 'rings', 4)):
        o += st.screen(T.fr(s, lat).at(0, 0, 0, turn), w, h, kind, 4.0, seed)
    return o


def court():
    """The bend between the walls: lanterns and blossom."""
    o = []
    s, k = GATE_S + 24, 0
    while s < EAST_S - 18:
        for e in (-1, 1):
            if (k + (e > 0)) % 2:
                o += silk(T.fr(s), e * 8.7, 0, e, 4.4)
            else:
                o += cherry(T.fr(s), e * 10.8, 0, 8.2, 3.1, -e * 1.2, cr=2)
        s += 17
        k += 1
    return o


def blossoms():
    rng = random.Random(3)
    o, s = [], EAST_S + 46
    while s < RNG[3][0] - 34:
        o += st.blossom_arch(T, s, rng)
        s += 16
    return o


def lane():
    """Hanok fronts and courtyard walls on both sides of Insadong-gil."""
    rng = random.Random(11)
    o = []
    a, b = RNG[3][0] + 10, RNG[4][0] - 12
    for e in (-1, 1):
        s, k = a + (4 if e > 0 else 0), int(e > 0)
        while s < b:
            wd = rng.uniform(15.5, 18.5) if k % 2 == 0 else rng.uniform(14.5, 17)
            F = T.side(s + wd / 2, e * 9.8)
            o += pa.hanok(F, wd - .4, rng, k % 3) if k % 2 == 0 else pa.garden_wall(F, wd - .2, rng)
            s += wd
            k += 1
    s, k = a + 20, 0
    while s < b - 10:                                              # strings of lanterns over the lane
        F = T.fr(s)
        c = [[WARM, PINK], [WARM, MINT], [D_RED, GOLD, '#4F8BFF']][k % 3]
        o += festoon(F, (-10, 9.6, 3), (10, 9.6, -3), 1.7, 7, .44, c, 1.5, small=True)
        s += 24
        k += 1
    names = ['CHATJIP', '찻집', 'HANJI', '한지', 'BINGSU', '떡', 'GALLERY', '차']
    for i, n in enumerate(names):
        s, e = a + 34 + i * 56, 1 if i % 2 else -1
        F = T.fr(s, e * 9.2)
        w = max(1, len(n)) * .78 + .6
        o += [beam(F, (e * .9, 0, .2), (e * .9, 5.6, .2), .2, '#5A3428', FLOOD, .3), box(F, -e * .1 + e * (w / 2 - .6), 4.2, 0, w, 1.25, .2, '#1A1440', VIOLET, .35)]
        o += text(F, n, -e * .1 + e * (w / 2 - .6), 4.45, -.18, .78, [MINT, PINK, GOLD][i % 3], 2.2, gap=.78)
    return o


def crossing():
    """Neon street down to the stream: sign ladders, LED walls, tent bars."""
    rng = random.Random(17)
    o = []
    a, b = RNG[4][0] + 8, S_IN - 36
    s, k = a, 0
    while s < b:
        for e in (-1, 1):
            if (k + (e > 0)) % 4 == 3:
                o += st.pocha(T.side(s, e * 9.4), 6.6, [('#FF7A2E'), PINK, D_RED][k % 3])
            else:
                o += st.sign_stack(T.fr(s, e * 10.6), rng, rng.randint(4, 7))
        s += 19
        k += 1
    for s, e, kind, seed, n in ((a + 60, -1, 'bars', 5, 0), (a + 128, 1, 'rings', 6, 0), (a + 200, -1, 'waves', 7, 0), (a + 262, 1, 'bars', 8, 0)):
        o += st.screen(T.fr(s, e * 17).at(0, 0, 0, e * 14), 11, 15, kind, 11, seed)
    for s, w, c in ((a + 40, '노래방', PINK), (a + 108, '서울', MINT), (a + 178, '별빛', VIOLET), (a + 244, '포차', GOLD)):
        F = T.fr(s)                                                # letters hung across the street
        n = len(w)
        o += [beam(F, (-12, 12.6, 0), (12, 12.6, 0), .16, SILVER, c, .8), beam(F, (-12, 8.6, 0), (12, 8.6, 0), .16, SILVER, c, .8)] + text(F, w, 0, 9.1, -.1, 3.0, c, 2.3, gap=3.7)
        o += [beam(F, (q * 12, 0, 0), (q * 12, 13, 0), .3, '#39415C', c, .3) for q in (-1, 1)]
    return o


def market():
    rng = random.Random(23)
    o = st.arcade(T, M_IN, M_OUT, 12)
    s, k = M_IN + 9, 0
    while s < M_OUT - 6:
        for e in (-1, 1):
            F = T.side(s + (5 if e > 0 else 0), e * 8.2)
            o += st.stall(F, 4.4, (k + (e > 0) * 2) % 4, [PINK, MINT, GOLD, CYAN, '#FF7A2E'][(k + (e > 0)) % 5], [VIOLET, PINK, MINT][k % 3])
        s += 19
        k += 1
    for i, n in enumerate(st.FOOD):
        F = T.fr(M_IN + 20 + i * 31)
        o += st.hang_sign(F, n, [PINK, MINT, GOLD, VIOLET, CYAN][i % 5], 7.5)
        o += st.pennants(T.fr(M_IN + 35 + i * 31), 8.1, 9, 15) if i < 9 else []
    return o


def stream():
    B = st.Stream(G, S_IN, S_OUT)
    L = S_OUT - S_IN
    at = [S_IN + L * f for f in (.17, .31, .46, .60, .74, .87)]
    o = B.walls() + B.afloat()
    for e, s in ((-1, 20), (-1, 30), (-1, 41), (-1, 53), (1, 26), (1, 40), (1, 54)):     # blossom over the ends of the banks
        o.append(crown(G.fr(S_IN + s), e * 20, B.h(S_IN + s) + 1.8, 0, (4.4, 3.2, 5.6), 7, 4))
    for i, s in enumerate(at):
        o += B.bridge(s, i)
    o += B.lanterns(at)
    o += st.dragon(G, S_IN + L * .20, -1, 44) + st.carp(G, S_IN + L * .37, 1, PINK, GOLD) + st.carp(G, S_IN + L * .40, 1, MINT, PINK) + st.moon_rabbit(G, S_IN + L * .52, -1)
    o += st.dragon(G, S_IN + L * .64, 1, 40) + st.carp(G, S_IN + L * .80, -1, VIOLET, MINT) + B.rapids(S_IN + L * .27, 1) + B.rapids(S_IN + L * .68, -1)
    return o


def garden():
    a, b = RNG[8][0] + 52, WAVE_IN - 6
    return sv.planters(T, a, b, 13) + sv.hoops(T, a + 18, b - 14, 7)


def fields():
    """LED roses round the terrace and before the silver hall."""
    o = []
    y = T.fr(LEN - 50).o[1]
    for e in (-1, 1):
        o += sv.rose_hill(T, WAVE_IN - 84, WAVE_IN - 8, e, y - 4.5, seed=3 + e, rows=13, cols=10)
        o += sv.rose_hill(T, WAVE_OUT + 8, LEN + 24, e, y - 1.6, b=38, seed=8 + e, rows=24, cols=11)
    F = T.fr(LEN + 16, y=0)                                        # and down the slope in front
    R = [[(-F.p(u, v, w)[0], F.p(u, v, w)[1], F.p(u, v, w)[2]) for u, v in ((-44, 0), (-16, h * .9), (0, h), (16, h * .9), (44, 0))] for w, h in ((0, y - 1.7), (30, y - 6), (75, 2), (78, .3))]
    o.append(sv.loft(Fr(), R, '#081020', '#123A58', .2, caps=False, rough=1.0, metal=0.0))
    for j in range(12):
        w = 2 + 6 * j
        h = (y - 1.7 - 4.3 * w / 30) if w < 30 else y - 6 - (y - 8) * (w - 30) / 45
        for e in (-1, 1):
            o.append(rep(cyl(F, e * (1.5 + (j % 3)), h - .1 * h * (1 + j % 3) / 16 + .1, w, .3, .5, '#F4F0FF', WHITE, 1.6, top=.46, seg=4), 5, (e * 3.1, -.1 * h * 3.1 / 16, 0), F))
            o.append(rep(cyl(F, e * (18 + (j % 3)), h * (.9 - .9 * (2 + j % 3) / 28) + .1, w, .3, .5, '#F4F0FF', WHITE, 1.6, top=.46, seg=4), 3, (e * 7, -.9 * h * 7 / 28, 0), F))
    return o


def hills():
    """The mountain behind the palace with the old city wall over its ridge."""
    o = [pa.mountain(-150, -1560, 760, 350, 4, col='#121A40', e='#232C7A', g=.5, n=26, rows=8, squash=.7, curve=1.05),
         pa.mountain(-1150, -1000, 520, 230, 9, col='#10163A', e='#1F2768', g=.45, n=18, rows=6, squash=.9, curve=1.0),
         pa.mountain(620, -1500, 560, 190, 14, col='#10163A', e='#1F2768', g=.45, n=18, rows=6, squash=.7, curve=1.0)]
    return o


def avenue():
    """From the stream to the market, and on to the old gate."""
    rng = random.Random(31)
    o, k = [], 0
    s = S_OUT + 14
    while s < M_IN - 24:
        for e in (-1, 1):
            o += st.pocha(T.side(s, e * 9.6), 6.4, ['#FF7A2E', PINK, D_RED][k % 3]) if (k + (e > 0)) % 2 else st.sign_stack(T.fr(s, e * 10.8), rng, 5)
        s += 19
        k += 1
    s, k = M_OUT + 16, 0
    while s < HEUNG_S - 24:
        for e in (-1, 1):
            o += silk(T.fr(s), e * 8.7, 0, e, 4.6) if (k + (e > 0)) % 2 or s > HEUNG_S - 90 else cherry(T.fr(s), e * 10.4, 0, 8.4, 3.0, -e * .8, cr=1)
        s += 17
        k += 1
    return o


def naksan():
    """Low hill north of the old gate; the lit fortress wall climbs it."""
    o = [pa.mountain(2262, -60, 230, 58, 21, col='#1B2350', e='#2F3A8A', g=.5, n=16, rows=5, squash=1.0, curve=.8)]
    P = [(2176, 9, 214), (2188, 12, 176), (2205, 20, 128), (2226, 38, 70), (2246, 56, 6), (2262, 62, -56)]
    o += pa.ridge_lights(P, 11, WARM, 1.9, 3.0)
    rng = random.Random(5)
    for _ in range(15):
        t, q = rng.uniform(.2, 2.9), rng.uniform(.25, .95)
        rr = 230 * q
        o.append(crown(Fr(), -(2262 + rr * math.cos(t)), 58 * (1 - q ** 1.25) + 3, -60 + rr * math.sin(t), (rng.uniform(5, 9),) * 3, 6, 3))
    return o


# ---------------------------------------------------------------- landmarks
NX, NZ = r.NAMSAN
FACE = (-r.VIEW[0], -r.VIEW[1])
RIGHT = (-r.VIEW[1], r.VIEW[0])
CAB_A = (r.FIN[0] + r.VIEW[0] * 330 + RIGHT[0] * 190, 14, r.FIN[1] + r.VIEW[1] * 330 + RIGHT[1] * 190)
CAB_B = (NX - r.VIEW[0] * 70 + RIGHT[0] * 34, 95, NZ - r.VIEW[1] * 70 + RIGHT[1] * 34)
WAVE = T.fr((WAVE_IN + WAVE_OUT) / 2).o[::2]
world = dict(at=W(0, 0), label=False, keep_buildings=True)
LANDMARKS = [
    dict(id='gwanghwamun', name='Gwanghwamun', along=GATE_S, parts=pa.gwanghwamun()),
    dict(id='palace', name='Palace Halls', parts=pa.palace(), **world),
    dict(id='heunginjimun', name='Heunginjimun', along=HEUNG_S, parts=pa.heunginjimun()),
    dict(id='wave', name='Silver Wave', at=W(*WAVE), keep_buildings=True, parts=sv.shifted(sv.silver_wave(T, WAVE_IN, WAVE_OUT), -WAVE[0], -WAVE[1])),
    dict(id='namsan', name='Namsan Tower', at=W(NX, NZ), parts=sv.namsan(FACE)),
    dict(id='market_gate', name='Covered Market', along=M_IN - 8, parts=st.market_gate(type('L', (), {'fr': staticmethod(lambda s: Fr())}), 0)),
    dict(id='east_gate', name='Palace East Gate', label=False, along=EAST_S, parts=pa.east_gate()),
    dict(id='market', name='Market Arcade', parts=market(), **world),
    dict(id='stream', name='Cheonggyecheon', parts=stream(), **world),
    dict(id='plaza', name='Square', parts=plaza(), **world),
    dict(id='court', name='Court', parts=court(), **world),
    dict(id='blossoms', name='Blossom Tunnel', parts=blossoms(), **world),
    dict(id='lane', name='Hanok Lane', parts=lane(), **world),
    dict(id='crossing', name='Neon Crossing', parts=crossing(), **world),
    dict(id='avenue', name='Avenue', parts=avenue(), **world),
    dict(id='garden', name='Skyway Garden', parts=garden(), **world),
    dict(id='roses', name='LED Roses', parts=fields(), **world),
    dict(id='naksan', name='Fortress Wall', parts=naksan(), **world),
    dict(id='hills', name='Mountains', parts=hills(), **world),
    dict(id='cable', name='Cable Cars', parts=sv.cable_cars(CAB_A, CAB_B), **world),
]


# ------------------------------------------------------------ made-up ground
def band(s0, s1, side, a, b, n=30):
    """Ground strip beside the track, in design metres."""
    P = lambda s, d: (lambda p: (p[0], p[2]))(G.fr(s).p(side * d, 0, 0))
    ss = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
    return [P(s, a) for s in ss] + [P(s, b) for s in ss[::-1]]


_B = st.Stream(G, S_IN, S_OUT)
EXTRA = [r.way(_B.water(), natural='water')]
EXTRA += [r.way(band(a, b, e, 14.5, 26), leisure='park') for a, b, e in ((118, GATE_S - 36, -1), (6, 112, 1))]
EXTRA += [r.way(_B.strip(e, 19, 27), leisure='park') for e in (-1, 1)]
EXTRA += [r.way(band(EAST_S + 40, RNG[3][0] - 20, e, 14, 40), leisure='park') for e in (-1, 1)]
EXTRA += [r.way([T.fr(LEN + w).p(u, 0, 0)[::2] for u, w in ((-125, 92), (125, 92), (105, 178), (-105, 178))], leisure='park')]    # blossom below the terrace
EXTRA += [r.way(band(HEUNG_S + 70, WAVE_IN - 90, e, 13, 40), leisure='park') for e in (-1, 1)]
WIDTHS = [(0, GATE_S, 27), (GATE_S, EAST_S, 16), (EAST_S, RNG[3][0] - 10, 32), (RNG[3][0] - 10, RNG[4][0], 16), (RNG[4][0], S_IN - 5, 12.4), (S_IN - 5, S_OUT, 26), (S_OUT, M_IN, 14),
          (M_IN, M_OUT, 14), (M_OUT, HEUNG_S + 60, 14), (HEUNG_S + 60, WAVE_IN - 90, 36), (WAVE_IN - 90, LEN, 56)]


def default_height(tags, area, u, x, z):
    x, z = x + SX, z + SZ
    if z < -40 and x > 240:                                        # Bukchon and Insadong stay low
        return 8 + u * 6 if area < 400 else 12 + u * 9
    if 540 < x < 900 and z < 190:
        return 9 + u * 8 if area < 500 else 14 + u * 12
    if x < 240:                                                    # offices round the square
        return 34 + u * 40 if area > 900 else 20 + u * 18
    if x < 1450:                                                   # Jong-ro and the banks of the stream
        return 40 + u * 55 if area > 1200 else (24 + u * 26 if area > 300 else 14 + u * 12)
    return 26 + u * 26 if area > 900 else (15 + u * 13 if area > 250 else 10 + u * 8)


CITY = dict(
    id='seoul', name='Seoul', country='South Korea', subtitle='Gwanghwamun → Cheonggyecheon → Namsan',
    blurb='Blossom and pixels: through the palace gate, down a stream of a thousand lanterns, inside the Silver Wave and out to the tower on the hill.',
    origin=r.ORIGIN, bbox=r.BBOX, accent=PINK, palette=PALETTE, legs=r.LEGS,
    finale=dict(name='Namsan Tower', callout='NAMSAN TOWER IGNITED!', hud_title='SEOUL IGNITED', colors=[PINK, MINT, VIOLET, WHITE, CYAN, GOLD]),
    landmarks=LANDMARKS,
    vehicles=[
        dict(type='SilverTaxi', size=[1.94, 1.95, 4.8], weight=4, parts=fl.taxi()),
        dict(type='BoxScooter', size=[1.0, 2.05, 2.4], weight=2, parts=fl.scooter()),
        dict(type='CityVan', size=[1.82, 1.98, 4.1], weight=3, parts=fl.ev_van()),
        dict(type='SnackTruck', size=[2.4, 2.6, 4.9], weight=2.4, parts=fl.food_truck()),
        dict(type='BlueBus', size=[2.62, 3.2, 10.0], weight=1.5, parts=fl.bus()),
    ],
    carriage=dict(type='BlossomMetro', length=14.0, height=3.2, parts=fl.metro()),
    roller=dict(name='FESTIVAL DRUM', radius=1.16, parts=fl.festival_drum()),
    swinger=dict(name='LOTUS LANTERN', radius=1.45, parts=fl.lotus_lantern()),
    hurdle=dict(name='ONGGI JARS', parts=fl.onggi()),
    signs=['HWAITING', 'NORAEBANG', 'TTEOKBOKKI', 'BOM', 'HANGANG', 'SOJU BANG', 'BINGSU', 'PC BANG', 'JJIMJILBANG', 'MANHWA CAFE', 'HOTTEOK', 'DALBIT', 'K-NIGHT', 'BYEOL', 'POCHA', 'ANNYEONG'],
    road_signs=[
        dict(s=60, title='GWANGHWAMUN', sub=['↑ Palace', '→ Jong-ro']),
        dict(s=RNG[3][0] - 26, title='INSADONG', sub=['↑ Hanok Lane', '← Bukchon']),
        dict(s=RNG[4][0] + 150, title='JONG-RO', sub=['↑ Cheonggyecheon', '→ City Hall'], shield='30'),
        dict(s=M_OUT + 40, title='HEUNGINJIMUN', sub=['↑ East Gate', '→ Silver Wave']),
    ],
    theme=THEME, default_height=default_height, max_buildings=1500, skyline_min=44, street_walls=True, seed=77,
)
citylib.build_route = r.prepare(WIDTHS, EXTRA)

if __name__ == '__main__':
    citylib.run(CITY, __file__)

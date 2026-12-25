"""Istanbul: İstiklal -> round the Galata Tower on the old Genoese walls ->
Karaköy -> over the Golden Horn on the Galata Bridge -> through the Spice
Bazaar -> up Mahmutpaşa -> through the Grand Bazaar -> along Divan Yolu on a
lost arm of Valens' aqueduct -> between the Blue Mosque and Hagia Sophia.

Streets, shores, buildings and the plans of the mosques were read from the OSM
extract; the working frame (metres, x = east, z = south) starts at Tünel.
Map data (c) OpenStreetMap contributors, ODbL.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..'))
import citylib  # noqa: E402
import parts as P  # noqa: E402

# ---------------------------------------------------------------- geometry
LAT0, LON0 = 41.0284, 28.9743
MLAT, MLON = 111320.0, 111320.0 * math.cos(math.radians(LAT0))


def LL(x, z):
    return LAT0 - z / MLAT, LON0 + x / MLON


ORIGIN = LL(99, -190)
BBOX = (41.0010, 28.9600, 41.0330, 28.9860)


def curve(*knots, step=12.0):
    """Smooth curve through (x, z, heading), heading in degrees from east
    towards south, as (lat, lon) via points."""
    out = []
    for (x0, z0, a0), (x1, z1, a1) in zip(knots, knots[1:]):
        L = math.hypot(x1 - x0, z1 - z0)
        t0 = [L * math.cos(math.radians(a0)), L * math.sin(math.radians(a0))]
        t1 = [L * math.cos(math.radians(a1)), L * math.sin(math.radians(a1))]
        n = max(1, round(L / step))
        for i in range(n + (knots[-1] == (x1, z1, a1))):
            s = i / n
            h = (2 * s ** 3 - 3 * s ** 2 + 1, s ** 3 - 2 * s ** 2 + s, 3 * s ** 2 - 2 * s ** 3, s ** 3 - s ** 2)
            out.append(LL(h[0] * x0 + h[1] * t0[0] + h[2] * x1 + h[3] * t1[0], h[0] * z0 + h[1] * t0[1] + h[2] * z1 + h[3] * t1[1]))
    return out


def yaw_to(dx, dz):
    """Yaw that turns local +z to the direction (dx, dz)."""
    return round(math.degrees(math.atan2(dx, dz)), 2)


# Climbs stay under ~7.5 %: on steeper ones the rising deck eats the jump and a
# 1.15 m barrier cannot be cleared any more (v 10.8, g 27, 31 m/s).
DECK_H, BRIDGE_H = 10.0, 6.0


def heights(t, area, u, x, z):
    """Beyoğlu apartment houses, low hans and shops in the old town."""
    x, z = x + 99, z - 190  # level frame -> working frame
    if t['building'] in ('mosque', 'church'):
        return 11 + 4 * u
    if z < 760:
        return 15 + 8 * u if area > 160 else 12 + 8 * u
    if z < 1900:
        return 11 + 6 * u if area > 220 else 9 + 6 * u
    return 8.5 + 5 * u if area < 700 else 10 + 4 * u


EXTRA = '''  way["natural"="coastline"]({b});
  relation["natural"~"^(bay|strait)$"]({b});
  way["historic"]({b});
  relation["historic"]["type"="multipolygon"]({b});
  node["historic"]({b});
  way["amenity"="place_of_worship"]({b});
  node["man_made"~"obelisk|column|tower|minaret"]({b});
  way["man_made"~"obelisk|column|tower|minaret|pier"]({b});
  way["place"="square"]({b});
  way["highway"="steps"]({b});
  way["highway"]["area"="yes"]({b});
  way["building:part"](41.0246,28.9730,41.0266,28.9755);
  way["building:part"](41.0158,28.9705,41.0182,28.9735);
  way["building:part"](41.0035,28.9735,41.0098,28.9820);
  way["building:part"](41.0145,28.9615,41.0180,28.9660);
  way["building:part"](41.0190,28.9660,41.0250,28.9760);
  way["amenity"="fountain"]({b});
  node["natural"="tree"](41.0040,28.9735,41.0098,28.9820);
);
out geom;'''.replace('{b}', ','.join(f'{v:.5f}' for v in BBOX))
QUERY = citylib.standard_query(BBOX).replace(');\nout geom;', EXTRA)


# ------------------------------------------------------------------ dressing
def hang(kind, name, spots, **k):
    """Things strung over the street, high enough to leave the lanes alone."""
    return [dict(id=f'{kind}{i}', name=name, along=LL(*q), on_deck=True, yaw=180, label=False, keep_buildings=True, parts=f)
            for i, (q, f) in enumerate(spots)]


GULLS = [(-34 + (i * 37) % 71, 9 + (i * 13) % 17, -150 + i * 17) for i in range(19)]

CITY = dict(
    id='istanbul', name='Istanbul', country='Türkiye',
    subtitle='Galata Kulesi → Kapalıçarşı → Ayasofya',
    blurb='Swing round the Galata Tower, race the ferries over the Golden Horn and burst through two bazaars to Hagia Sophia.',
    origin=ORIGIN, bbox=BBOX, query=QUERY,
    accent='#19D3C5', palette=[P.TURK, P.TULIP, P.GOLD, P.COBALT, P.MAGENTA, P.SAFFRON],
    seed=34, skyline_min=60, default_height=heights,
    legs=[
        dict(name='İstiklal Caddesi', local='Grande Rue de Péra', mode='line', mix=['yard', 'gauntlet'],
             via=[LL(*q) for q in ((99, -190), (67, -89), (16, -4))] + curve((14, 12, 104), (4, 72, 90), (7, 118, 87))[1:]),
        dict(name='Galata Kulesi', local='Ceneviz Surları', mode='line', height=9, deck='stone_arch', ramp=226, mix=['slide', 'gauntlet'],
             via=curve((7, 118, 87), (10, 220, 84), (16, 308, 84), (48, 420, 72))),
        dict(name='Karaköy', local='Yüksek Kaldırım', mode='line', ramp=128, mix=['traffic', 'slide'],
             via=curve((48, 420, 72), (67, 500, 78), (66, 575, 94), (64, 598, 97))),
        dict(name='Galata Köprüsü', local='Haliç', mode='line', height=BRIDGE_H, deck='bridge', ramp=152, mix=['slide', 'yard', 'trains'],
             via=curve((64, 598, 97), (57, 650, 106), (18, 729, 118.5)) + [LL(-199, 1129)]),
        dict(name='Mısır Çarşısı', local='Eminönü', mode='line', ramp=96, mix=['slide', 'gauntlet'],
             via=curve((-199, 1129, 118.5), (-262, 1241, 122), (-319, 1326, 123.7), (-352, 1400, 100), (-347, 1490, 85), (-354, 1575, 92))),
        dict(name='Mahmutpaşa Yokuşu', local='Mahmutpaşa', mode='line', mix=['traffic', 'gauntlet'],
             via=curve((-354, 1575, 92), (-332, 1655, 80), (-316, 1760, 88), (-320, 1838, 106), (-366, 1893, 116), (-391, 1935, 77.4))),
        dict(name='Kapalıçarşı', local='Kapalı Çarşı', mode='line', mix=['slide'], via=[LL(-391, 1935), LL(-357, 2087)]),
        dict(name='Bozdoğan Kemeri', local='Divan Yolu', mode='line', height=DECK_H, deck='stone_arch', ramp=254, mix=['slide', 'trains', 'rail'],
             via=curve((-357, 2087, 77.4), (-319, 2163, 52), (-255, 2221, 22), (-190, 2234, 7), (60, 2262, 7))),
        dict(name='Sultanahmet', local='Ayasofya Meydanı', mode='line', height=15, deck='stone_arch', ramp=134, mix=['rail', 'slide', 'gauntlet'],
             via=curve((60, 2262, 7), (135, 2320, 70), (165, 2405, 68), (235, 2462, 0), (320, 2420, -50), (409, 2312, -54), step=8.0)),
    ],
    finale=dict(name='Ayasofya', callout='HAGIA SOPHIA IGNITED!', hud_title='İSTANBUL IGNITED', colors=[P.GOLD, P.TURK, P.SAFFRON, P.COBALT, P.TULIP, P.CREAM]),
    # replaced by models, or in the way of the last view
    skip_buildings=[7574356, 18055570, 1564032, 18161438, 109862851, 132277802, 24234971, 23236783, 103953128],
    clear_circles=[(LL(440, 2262), 62), (LL(235, 2425), 60), (LL(200, 2577), 75)],
    landmarks=[
        dict(id='galata', name='Galata Kulesi', at=LL(-7.3, 307.9), parts=P.galata_kulesi()),
        dict(id='sur', name='Ceneviz Surları', along=LL(34, 372), on_deck=True, yaw=180, parts=P.sur_kapisi(), label=False),
        dict(id='kopru', name='Galata Köprüsü', along=LL(-90, 929), on_deck=True, yaw=0, parts=P.galata_koprusu(384, BRIDGE_H)),
        dict(id='halic', name='Haliç Metro Köprüsü', at=LL(-770, 810), yaw=yaw_to(-247, 335), parts=P.halic_koprusu(560, -85, 95), keep_buildings=True),
        dict(id='tepe', name='Süleymaniye Tepesi', at=LL(-880, 1360), parts=P.tepe(200, 175, 34), label=False, keep_buildings=True),
        dict(id='suleymaniye', name='Süleymaniye Camii', at=LL(-862, 1376), y=33.5, yaw=yaw_to(-37, -43), parts=P.suleymaniye(), keep_buildings=True),
        dict(id='vapur1', name='Vapur', at=LL(60, 1000), yaw=62, parts=P.vapur(), label=False, keep_buildings=True),
        dict(id='vapur2', name='Vapur', at=LL(170, 820), yaw=-112, parts=P.vapur(P.GOLD), label=False, keep_buildings=True),
        dict(id='vapur3', name='Vapur', at=LL(-255, 905), yaw=-35, parts=P.vapur(P.TURK), label=False, keep_buildings=True),
        dict(id='balik1', name='Balık Ekmek', at=LL(-262, 1092), yaw=118, parts=P.balik_ekmek(), label=False, keep_buildings=True),
        dict(id='balik2', name='Balık Ekmek', at=LL(-290, 1078), yaw=118, parts=P.balik_ekmek(P.COBALT), label=False, keep_buildings=True),
        dict(id='balik3', name='Balık Ekmek', at=LL(-128, 1122), yaw=70, parts=P.balik_ekmek(P.MAGENTA), label=False, keep_buildings=True),
        dict(id='kayik', name='Kayıklar', at=LL(0, 0), label=False, keep_buildings=True,
             parts=P.kayiklar([(-70, 1010), (15, 905), (-160, 865), (-205, 1000), (40, 800), (-115, 780), (-55, 1075), (-250, 1010)])),
        dict(id='marti', name='Martılar', along=LL(-90, 929), on_deck=True, yaw=180, label=False, keep_buildings=True, parts=P.martilar(GULLS, 1.15)),
        dict(id='yeni', name='Yeni Cami', at=LL(-178.5, 1284.3), yaw=yaw_to(-26.5, -27), parts=P.yeni_cami()),
        dict(id='tezgah', name='Tezgâhlar', along=LL(-240, 1202), yaw=0, parts=P.tezgahlar(), label=False, keep_buildings=True),
        dict(id='misir', name='Mısır Çarşısı', along=LL(-292, 1286), yaw=0, parts=P.misir_carsisi(94.0)),
        dict(id='kanat', name='Mısır Çarşısı', at=LL(-259, 1371), yaw=yaw_to(115, 78), parts=P.misir_kanadi(108.0), label=False),
        dict(id='nuruosmaniye', name='Nuruosmaniye Camii', at=LL(-330, 2003), yaw=yaw_to(-.7, -.72),
             parts=P.tek_kubbe(16.5, 12.8, 20.0, [(-18, 20, 58, 1.8, 2), (18, 20, 58, 1.8, 2)], wall='#DCD3C2', porch=False)),
        dict(id='kapali', name='Kapalıçarşı', along=LL(-372.6, 2018), yaw=0, parts=P.kapali_carsi(99.0)),
        dict(id='dam', name='Kapalıçarşı', at=LL(-407, 2023), yaw=yaw_to(28, 125), parts=P.damlar(4, 9), label=False),
        dict(id='yangin', name='Beyazıt Kulesi', at=LL(-790, 1737), y=16, parts=P.yangin_kulesi(), keep_buildings=True),
        dict(id='cemberlitas', name='Çemberlitaş', at=LL(-251.5, 2207.5), yaw=6, parts=P.cemberlitas(), keep_buildings=True),
        dict(id='bozdogan', name='Bozdoğan Kemeri', along=LL(-120, 2242), on_deck=True, yaw=0, parts=P.bozdogan(DECK_H, 5)),
        dict(id='firuzaga', name='Firuz Ağa Camii', at=LL(157, 2291), yaw=yaw_to(-.55, -.83),
             parts=P.tek_kubbe(8.6, 6.8, 11.0, [(-10.5, 6, 30, 1.0, 1)])),
        dict(id='alman', name='Alman Çeşmesi', at=LL(199.7, 2372), parts=P.alman_cesmesi(), keep_buildings=True),
        dict(id='dikilitas', name='Dikilitaş', at=LL(92.4, 2501.5), yaw=38, scale=1.15, parts=P.dikilitas(), keep_buildings=True),
        dict(id='yilanli', name='Yılanlı Sütun', at=LL(68, 2531), label=False, parts=P.yilanli_sutun(), keep_buildings=True),
        dict(id='orme', name='Örme Dikilitaş', at=LL(45.5, 2559.5), yaw=38, parts=P.orme_dikilitas(), keep_buildings=True),
        dict(id='sultanahmet', name='Sultanahmet Camii', at=LL(217.4, 2578.6), yaw=yaw_to(-.756, -.654), parts=P.sultanahmet()),
        dict(id='havuz', name='Sultanahmet Parkı', at=LL(333, 2358), parts=P.havuz(), label=False),
        dict(id='hamam', name='Hürrem Sultan Hamamı', at=LL(386, 2391), yaw=yaw_to(-40, 74), parts=P.hamam()),
        dict(id='turbe', name='Türbeler', at=LL(464, 2282), yaw=yaw_to(-.56, .828), parts=P.turbeler(), label=False),
        dict(id='ayasofya', name='Ayasofya', at=LL(482.5, 2212.5), yaw=yaw_to(-.56, .828), parts=P.ayasofya()),
        *hang('nazar', 'Nazar boncuğu', [((60, -76), P.nazar_dizisi(2, 17)), ((24, -20), P.nazar_dizisi(2, 17)), ((5, 48), P.nazar_dizisi(2, 17))]),
        *hang('semsiye', 'Şemsiyeler', [((57, 455), P.semsiyeler(7, 4.2)), ((66, 500), P.semsiyeler(7, 4.2, 3))]),
        *hang('fener', 'Fenerler', [((-345, 1382), P.fenerler(2, 15)), ((-349, 1430), P.fenerler(3, 15, 2)), ((-347, 1500), P.fenerler(3, 15, 4)), ((-318, 1812), P.fenerler(2, 15, 1))]),
        *hang('kilim', 'Kilimler', [((-344, 1610), P.kilimler(3, 14)), ((-328, 1680), P.kilimler(3, 14, 1)), ((-317, 1748), P.kilimler(3, 14, 2))]),
    ],
    vehicles=[
        dict(type='Taksi', size=[1.85, 1.82, 4.45], weight=4, parts=P.taksi()),
        dict(type='KlasikDolmus', size=[1.98, 1.62, 5.3], weight=2, parts=P.klasik()),
        dict(type='Dolmus', size=[2.15, 2.66, 6.35], weight=2, parts=P.dolmus()),
        dict(type='SimitArabasi', size=[1.45, 3.3, 3.0], weight=2, parts=P.simitci()),
        dict(type='Otobus', size=[2.55, 3.04, 9.75], weight=1, parts=P.otobus()),
    ],
    carriage=dict(type='NostaljikTramvay', length=13.2, height=3.2, parts=P.tramvay()),
    roller=dict(name='DEV SİMİT', radius=1.15, parts=P.simit()),
    swinger=dict(name='FENER', radius=1.32, parts=P.fener()),
    signs=['ÇAY', 'SİMİT', 'HOŞ GELDİNİZ', 'BALIK EKMEK', 'GALATA', 'LOKUM', 'TÜRK KAHVESİ', 'KARAKÖY', 'BAKLAVA', 'HAYDİ KOŞ!', 'EMİNÖNÜ',
           'BAHARAT', 'YAĞMUR YOK', 'KESTANE', 'İSTİKLAL', 'DİVAN YOLU'],
    road_signs=[
        dict(s=110, title='GALATA', sub=['↑ Galata Kulesi', '↑ Karaköy'], shield='D100'),
        dict(at=LL(66, 560), title='EMİNÖNÜ', sub=['↑ Galata Köprüsü', '← Kabataş']),
        dict(at=LL(-235, 1200), title='TARİHİ YARIMADA', sub=['↑ Mısır Çarşısı', '← Sirkeci']),
        dict(at=LL(-350, 1545), title='MAHMUTPAŞA', sub=['↑ Kapalıçarşı', '→ Beyazıt']),
    ],
    theme=dict(
        deck='stone_arch', facade=dict(tower='#B9A48C', mid='#C99B78', low='#C08468'), window='#FFC27A', tree='#2E6B52', sign_spacing=8, ped_rails=True,
        look=dict(zenith='#110D38', middle='#4B2584', horizon='#E2512F', glow='#FF8A2A', glow_power=.95, orb='#FFB25C', orb_size=.062, orb_height=.17,
                  stars=.45, clouds=.36, cloud_lit='#D9566A', cloud_dark='#251546', key='#FFC09A', key_power=1.3, ambient=[1.14, .96, 1.06],
                  neon=[P.TURK, P.TULIP, P.SAFFRON], lamp='#FFB867', trim=.28, media=.04, wetness=.52, haze=.5, saturation=1.1, weather='clear')),
)

FAR = ('suleymaniye', 'tepe', 'yangin', 'halic', 'kanat', 'dam')
for _l in CITY['landmarks']:
    _l['parts'] = P.lite(_l['parts'], _l['id'] in FAR)


# ----------------------------------------------------------- hooks into the kit
# 1. OSM maps the sea as coastline, which the kit does not know: the shores are
#    joined into water polygons.
# 2. The real streets are 6-10 m wide and the kit drops every building closer
#    than 9.5 m: walls along the street legs are moved back to 10.4 m instead.
# 3. Covered markets have no street lamps, railings or gantries inside.
SHORE_N = [131406019, 558597609, 203934120, 203934124, 557993418, 557993414, 558597595]            # west to east
SHORE_S = [532261760, 131406017, 532261754, 261191388, 261191383, 207618245, 261191381, 532261746, 532261733, 261191360, 1075178578, 185138720]  # east to west
MARMARA = [532261756, 532261751, 643857960, 532261748, 532261740, 4501099, 240795561]
FACADE = 10.4
SPANS = {}
_build_route = citylib.build_route


def chain(osm, ids):
    by = {e['id']: e for e in osm if e.get('tags', {}).get('natural') == 'coastline'}
    out = []
    for i in ids:
        g = by[i]['geometry']
        if out and (g[0]['lat'], g[0]['lon']) != (out[-1]['lat'], out[-1]['lon']) and (g[-1]['lat'], g[-1]['lon']) == (out[-1]['lat'], out[-1]['lon']):
            g = g[::-1]
        out += g if not out else g[1:]
    return out


def sea(osm):
    pt = lambda x, z: dict(zip(('lat', 'lon'), LL(x, z)))
    n, s = chain(osm, SHORE_N), chain(osm, SHORE_S)
    horn = n + [pt(1161, -300), pt(2600, -300), pt(2600, 1219)] + s
    return [dict(type='way', id=-1, tags={'natural': 'water', 'name': 'Haliç'}, geometry=horn + horn[:1])]


def _route_then_dress(city, osm, proj):
    if not any(e['id'] == -1 for e in osm):
        osm += sea(osm)
    wps, rng = _build_route(city, osm, proj)
    rt = citylib.bl.Route(wps)
    grid = citylib.bl.Grid([[(w['x'], w['z']) for w in wps]], 40)
    A, D = rt.p[:-1, [0, 2]], np.diff(rt.p[:, [0, 2]], axis=0)
    LD = (D ** 2).sum(1)

    def frame(x, z):
        """(s, signed lateral) of the nearest point on the route."""
        q = np.array([x, z]) - A
        u = np.clip((q * D).sum(1) / LD, 0, 1)
        r = q - D * u[:, None]
        i = int((r ** 2).sum(1).argmin())
        lat = math.copysign(math.hypot(*r[i]), q[i, 1] * D[i, 0] - q[i, 0] * D[i, 1])
        return rt.s[i] + u[i] * (rt.s[i + 1] - rt.s[i]), lat

    leg = {l['name']: r for l, r in zip(city['legs'], rng)}
    inside = lambda s: 2 < s < leg['Karaköy'][0] + 230 or leg['Mısır Çarşısı'][0] + 215 < s < leg['Kapalıçarşı'][1] + 40 or leg['Bozdoğan Kemeri'][0] < s < leg['Sultanahmet'][0]
    for e in osm:
        t = e.get('tags', {})
        if 'building' not in t or e['id'] in city['skip_buildings']:
            continue
        pts = [p for g in ([e['geometry']] if e.get('geometry') else [m['geometry'] for m in e.get('members', []) if m.get('geometry')]) for p in g if p]
        if not pts or min(grid.dist(*proj.g(p), 12) for p in pts) >= FACADE:
            continue
        loc = [frame(*proj.g(p)) for p in pts]
        near = [q for q in loc if inside(q[0]) and abs(q[1]) < 60]
        if not near:
            continue
        mean = sum(q[1] for q in near) / len(near)
        side, wall = (1 if mean > 0 else -1), FACADE + .5 * ((e['id'] * 2654435761) % 97) / 97
        if max(q[1] * side for q in near) < wall + 4:  # nothing would be left of it
            if abs(mean) < 4:
                continue
        for p, q in zip(pts, loc):
            if inside(q[0]) and q[1] * side < wall:
                w = rt.place(q[0], side * wall, 0)
                p['lat'], p['lon'] = proj.lat - w[2] / proj.mlat, proj.lon + w[0] / proj.mlon
    # shallow lots would vanish: give them a house of 9 m depth
    for i, l in enumerate(city['landmarks']):
        if l['id'] in ('misir', 'kapali'):
            x, z = proj.ll(*l['along'])
            SPANS[l['id']] = (rt.project(x, z, 0, rt.s[-1]), 56)
    return wps, rng


citylib.build_route = _route_then_dress


# 4. Under the vaults nothing may cross, fall or swing through walls and roof;
#    and no laser hops on a steep climb, where the rising deck eats the jump.
_animate = citylib.ob.animate


def _animate_with_care(pop, a, b, allow=lambda kind, s: True, **k):
    def ok(kind, s):
        if kind in ('cross', 'drop', 'swing') and any(abs(s - c) < r + 14 for c, r in SPANS.values()):
            return False
        if kind == 'laser' and pop.y(s + 8) - pop.y(s - 8) > .8:
            return False
        return allow(kind, s)
    return _animate(pop, a, b, ok, **k)


citylib.ob.animate = _animate_with_care


def tidy():
    """No lamps, railings, gantries or signs inside the covered markets."""
    path = os.path.join(citylib.ROOT, 'assets', 'data', 'levels', CITY['id'] + '.json')
    lvl = json.load(open(path))
    pr = lvl['route']['streetProps']
    n = 0
    for k, v in pr.items():
        keep = [o for o in v if not any(abs(o.get('s', o.get('routeS', -999)) - c) < r for c, r in SPANS.values())]
        n += len(v) - len(keep)
        pr[k] = keep
    json.dump(lvl, open(path, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(f'  {n} street props removed inside the bazaars')


if __name__ == '__main__':
    ok = citylib.build(CITY, HERE)
    tidy()
    sys.exit(0 if ok else 1)

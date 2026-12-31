"""Where everything stands. Monuments sit on their OSM plans (frame of
ven_route: x east, z south); the rest follows the way."""
import math

import numpy as np
from shapely.geometry import Point

import ven_bridges as B
import ven_fest as C
import ven_marco as M
import ven_route as R
from ven_fronts import gondola, rnd
from ven_kit import COBALT, GLASS, GOLD, IRON, LAMP, ROSEGOLD, RUBY, TEAL, VIOLET, AMBER, WHITE, Wall, beam, box, cyl, lathe, loft

# plans that are modelled here instead of being raised by the kit
SKIP = [138803915, 138800932, 252637693, 410344943, 206333242, 138801509, 2317795, 138804537, 138841179, 138843633, 430963095, 431003750]
# palaces with a front of their own: id -> (height, builder)
OWN = {
    835241186: (19.5, lambda w, L, H: C.grand_house(w, L, H, 1)),
    2375803: (14.5, C.arcaded_house),
    2382783: (21.0, lambda w, L, H: C.grand_house(w, L, H, 3, '#EDE4D6')),
    2382771: (19.0, lambda w, L, H: C.grand_house(w, L, H, 5, '#E3CDB4')),
    162227289: (17.0, C.golden_house),
    489951057: (12.0, C.market_hall),
    129298088: (12.5, C.arcaded_house),
    138800761: (17.0, lambda w, L, H: C.grand_house(w, L, H, 2, '#EDE4D6')),
    138803475: (18.0, lambda w, L, H: C.grand_house(w, L, H, 4, '#DDB9A0')),
    2080520: (15.5, C.prison),
}
OWN_FRONTS, HEIGHTS = set(OWN), {k: v[0] for k, v in OWN.items()}
NO_ROOF = set()
SALUTE, SGIORGIO, TIP = (1033, 1157), (1664, 1278.5), (1206, 1122)


def yaw_of(nx, nz):
    return round(math.degrees(math.atan2(nx, nz)), 2)


def monuments():
    L = lambda i, name, p, yaw, parts, **k: dict(id=i, name=name, at=R.LL(*p), yaw=yaw, parts=parts, **k)
    A = lambda i, name, p, parts, **k: dict(id=i, name=name, along=R.LL(*p) if isinstance(p, tuple) else p, keep_buildings=True, parts=parts, **k)
    o = (1446, 760)
    loc = lambda *q: [(x - o[0], z - o[1]) for x, z in q]
    return [
        A('scalzi', 'Ponte degli Scalzi', (96, -16), B.scalzi()),
        A('rialto', 'Ponte di Rialto', R.RIALTO, B.rialto()),
        A('sospiri', 'Ponte dei Sospiri', R.SOSPIRI, B.bridge_of_sighs()),
        A('paglia', 'Ponte della Paglia', R.PONTE_PAGLIA, B.straw_bridge()),
        L('simeone', 'San Simeon Piccolo', (72, 78), 223, M.green_dome(), scale=1.12),
        L('scalzifront', 'Chiesa degli Scalzi', (53, -32), 43, M.baroque_front(), scale=1.05, keep_buildings=True, label=False),
        L('geremia', 'San Geremia', (307, -190), 25, M.domed_church(), scale=1.1),
        L('stae', 'San Stae', (724, -66), 200, M.baroque_front(), scale=.85, keep_buildings=True, label=False),
        L('campanile', 'Campanile di San Marco', (1370, 775), 18.4, M.campanile(), scale=.86),
        L('basilica', 'Basilica di San Marco', (1413.6, 721.6), yaw_of(-.96, .275), M.basilica()),
        L('ducale', 'Palazzo Ducale', o, 0, M.palace(*loc((1446, 835), (1425, 760), (1512.3, 816.2), (1493.6, 740)), wing=loc((1474, 716), (1486.6, 712), (1493.6, 740), (1480, 744)))),
        L('orologio', "Torre dell'Orologio", (1362, 695), 28.7, M.clock_tower()),
        L('libreria', 'Libreria Marciana', (1412, 866), 0, M.library(*[(x - 1412, z - 866) for x, z in ((1366, 887), (1412, 866), (1382, 788), (1336, 809))])),
        L('leone', 'Colonna di San Marco', (1438, 852), -12, M.lion_column(1), scale=1.1, label=False),
        L('todaro', 'Colonna di San Todaro', (1418, 859), -12, M.lion_column(0), scale=1.1, label=False),
        L('salute', 'Santa Maria della Salute', SALUTE, 172, M.salute(), scale=1.3),
        L('dogana', 'Punta della Dogana', TIP, 0, M.customs_point([(-104, -15), (0, 0), (-88, 60)])),
        L('sangiorgio', 'San Giorgio Maggiore', SGIORGIO, yaw_of(-.94, -.34), M.san_giorgio(), scale=1.5),
        L('formosa', 'Santa Maria Formosa', (1505, 427), 12, M.brick_tower(32), label=False),
        L('bortolomio', 'San Bartolomeo', (1205, 392), 40, M.brick_tower(33, '#8E7FA8'), label=False),
        L('greci', 'San Giorgio dei Greci', (1828, 623), 8, M.brick_tower(36), label=False),
    ]


# -------------------------------------------------------- along the way
def along_the_way(town, rt, leg, at, wet, spread):
    out = []
    yaw = lambda s: math.degrees(math.atan2(*rt.at(s)[1]))
    end = rt.s[-1]
    gate = lambda i, name, s, parts, **k: dict(id=i, name=name, along=round(float(s), 1), keep_buildings=True, label=False, parts=parts, **k)
    inside = lambda x, z: any(town.shapes[i].contains(Point(x, z)) for i in town.tree.query(Point(x, z)))

    # ---- the palaces everybody knows
    best = {}
    for f in town.fronts(far=66, least=9):
        if f['id'] in OWN and (f['id'] not in best or f['score'] > best[f['id']]['score']):
            best[f['id']] = f
    fronts = []
    for i, f in best.items():
        fronts += OWN[i][1](Wall(f['x'], 0, f['z'], f['ang']), f['L'], f['h'])
    print('  own fronts', len(best), 'of', len(OWN), 'missing', [i for i in OWN if i not in best])
    out.append(spread('palazzi_noti', fronts))

    # ---- carnival: masks on rafts, lozenge gates, paper lanterns
    a, b = leg['Carnevale']
    fest = []
    for k, s in enumerate(np.linspace(a + 22, b - 18, 8)):
        sg = -1 if k % 2 else 1
        lat = next((q for q in (17.5, 16, 14.8) if wet(*at(s, sg * q)[::2], 4.0)), 14.8)
        x, _, z = at(s, sg * lat)
        out.append(dict(id=f'maschera{k}', name='Maschera', at=town_ll(x, z), yaw=round(yaw(s) + 180 + sg * 24, 1), scale=1.12, label=False, keep_buildings=True, parts=C.MASKS[k % 6]()))
    for k, (f, cols) in enumerate(((.14, (RUBY, GOLD, TEAL, WHITE)), (.5, (VIOLET, AMBER, TEAL, ROSEGOLD)), (.86, (TEAL, WHITE, RUBY, GOLD)))):
        out.append(gate(f'arlecchino{k}', 'Arco di Arlecchino', a + (b - a) * f, B.harlequin(cols, k)))
    c, d = leg["Ca' d'Oro"]
    for k, s in enumerate(np.arange(a - 30, d + 40, 7.5)):
        for sg in (-1, 1):
            if rnd(k, 5 + sg) < .82:
                x, _, z = at(s + 5 * rnd(k, 8 + sg), sg * (10.6 + 15 * rnd(k, 11 + sg) ** 1.5))
                if wet(x, z, .8):
                    fest += C.flame(x, z, [LAMP, RUBY, AMBER, TEAL, ROSEGOLD, VIOLET][int(rnd(k, 14 + sg) * 6)], 1.0 + .5 * rnd(k, 17), 0.0)
    out.append(spread('lumini', fest))

    # ---- the votive bridge
    for k, f in enumerate((.36, .7)):
        out.append(gate(f'festone{k}', 'Ponte Votivo', c + (d - c) * f, C.garland_gate(), on_deck=True))

    party = []    # posts with paper lanterns between them on both parapets
    posts = np.arange(c + 34, d - 34, 14.0)
    for k, s in enumerate(posts):
        for sg in (-1, 1):
            up = lambda q, h: at(q, sg * 8.0, h)
            x, y, z = up(s, -.6)
            party += [box(x, y, z, .14, 4.0, .14, '#5A3C2A', '#B8743E', .6), cyl(*up(s, 3.4), .17, .5, AMBER, AMBER, 1.7, top=.27, seg=5)]
            if k + 1 < len(posts):
                pts = [up(s, 3.3), up(s + 4.7, 2.6), up(s + 9.3, 2.6), up(s + 14, 3.3)]
                party += [beam(p, q, .06, LAMP, LAMP, 1.2) for p, q in zip(pts, pts[1:])]
                party += [cyl(p[0], p[1] - .62, p[2], .17, .55, q, q, 1.6, top=.27, seg=5) for p, q in zip(pts[1:3], (GLASS[(k + sg) % 6], GLASS[(k + sg + 3) % 6]))]
    out.append(spread('festoni', party))

    # ---- small canals: laundry, shrines, little bridges, a passage
    a, b = leg['Rio de San Salvador']
    near = lambda p: rt.project(*R_kit(*p), 0, end)
    lovo, balote = near((1119, 498)), near((1183, 565))
    soto = a + 62
    out += [gate('lovo', 'Ponte del Lovo', lovo, B.little_bridge(cat=True)), gate('balote', 'Ponte de le Balote', balote, B.little_bridge('#C98A70', ROSEGOLD)),
            gate('sotoportego', 'Sotoportego', soto, B.sotoportego())]
    busy = [(lovo, 9), (balote, 9), (soto, 14)]
    wash = []
    for k, s in enumerate(np.arange(a - 6, b + 26, 13.0)):
        if any(abs(s - p) < r for p, r in busy) or not all(inside(*at(s, sg * 10.9)[::2]) for sg in (-1, 1)):
            continue
        y = 9.6 + 2.6 * rnd(k, 3) + max(0, rt.at(s)[0][1] - .5)
        p, q = at(s - 2.5 + 5 * rnd(k, 4), -10.2), at(s - 2.5 + 5 * rnd(k, 5), 10.2)
        if y < 12.5:
            wash += C.washing(p[::2], q[::2], y, k)
    light = []
    lanes = [f for f in town.fronts() if f['id'] not in OWN and (a - 20 < f['s'] < b + 10 or f['s'] > R.S_SIGHS - 90 and f['s'] < R.S_SIGHS)]
    for k, f in enumerate(lanes):
        w = Wall(f['x'], 0, f['z'], f['ang'])
        if f['L'] > 7 and k % 2 == 0 and rt.at(f['s'])[0][1] < 1.5:
            light += C.shrine(w, 2.7)
        elif f['L'] > 6.5:
            u = f['L'] * .3
            x, y, z = w.p(u, 4.6, .9)
            light += [beam(w.p(u, 5.6, .2), w.p(u, 5.6, .95), .09, IRON, '#8FA6C8', .8), lathe(x, 4.5, z, [[.08, 0], [.26, .1], [.34, .75], [.06, 1.05]], LAMP, LAMP, 2.0, seg=5)]
    out += [spread('bucato', wash), spread('capitelli', light)]
    print('  laundry', len(wash), 'lights', len(light))

    # ---- altane: terraces on the roofs left and right of the way
    a, b = leg['Altane']
    n, decks, used = 0, [], []
    for h in sorted(town.houses, key=lambda q: q['id']):
        x, z = np.mean(h['fp'], axis=0)
        s = rt.project(x, z, 0, end)
        q, f = rt.at(s)
        lat = (z - q[2]) * f[0] - (x - q[0]) * f[1]
        if not (a + 40 < s < b + 20 and 14.5 < abs(lat) < 34 and h['area'] > 70 and n < 14) or any(abs(s - t) < 19 and lat * l > 0 for t, l in used):
            continue
        used.append((s, lat))
        decks += C.altana(x, z, h['h'] + 3.0, yaw(s), 4.6 + 1.6 * rnd(h['id'], 2), 4.2, n)
        n += 1
        if n % 2 == 0:
            x1, _, z1 = at(s + 8, lat)
            decks += C.washing((x, z), (x1, z1), h['h'] + 5.9, n, .4)
    out.append(spread('altane', decks))
    print('  altane', n, [(round(s), round(l)) for s, l in used])

    # ---- the Bacino: sails, moored gondolas, deep-water poles, rose lamps
    for k, (x, z, y, c, d) in enumerate(((1506, 938, 200, AMBER, RUBY), (1612, 948, 20, '#D9553F', GOLD), (1652, 1075, 150, TEAL, WHITE), (1548, 1092, 80, '#E8A04A', COBALT), (1398, 1012, 300, ROSEGOLD, VIOLET), (1602, 868, 190, '#C8453A', AMBER))):
        out.append(dict(id=f'bragozzo{k}', name='Bragozzo', at=R.LL(x, z), yaw=y, scale=1.15, label=False, keep_buildings=True, parts=C.bragozzo(c, d)))
    molo = []
    for x, z, m in ((1453, 853, 13), (1371, 893, 7)):
        g = R_kit(x, z)
        molo += [dict(p, repeat=dict(n=m, step=[4.6, 0, -1.32 if m > 9 else -2.0])) for p in gondola(g[0], g[1], 14 if m > 9 else 24, .02, seat=TEAL if m > 9 else RUBY)]
    s0 = R_s(rt, R.PONTE_PAGLIA)
    for k, s in enumerate(np.arange(s0 + 34, end - 24, 31.0)):
        for sg in (-1, 1):
            x, _, z = at(s + (9 if sg > 0 else 0), sg * (15 + 5 * rnd(k, 3)))
            molo += C.bricola(x, z, k)
    for x, z in ((1417, 772), (1424, 797), (1431, 822), (1400, 800), (1407, 822), (1414, 843)):   # three-armed lamps of rose glass
        gx, gz = R_kit(x, z)
        molo += [lathe(gx, 0, gz, [[.7, 0], [.5, .8], [.14, 1.4], [.12, 5.0]], '#5A4A66', ROSEGOLD, .55, seg=6), beam((gx - 1.1, 4.4, gz), (gx + 1.1, 4.4, gz), .12, '#5A4A66', ROSEGOLD, .7)]
        molo += [lathe(gx + o, y, gz, [[.1, 0], [.36, .2], [.46, .8], [.08, 1.15]], '#FF9EB0', '#FF9EB0', 2.0, seg=6) for o, y in ((-1.1, 4.5), (0, 5.0), (1.1, 4.5))]
    for k, (x, z) in enumerate(((1370, 712), (1375.5, 731), (1381, 750))):   # three flagpoles before the basilica
        gx, gz = R_kit(x, z)
        molo += [lathe(gx, 0, gz, [[1.6, 0], [1.6, .6], [.9, 1.2], [.7, 3.6], [1.0, 4.0]], '#6B5A3C', GOLD, .7, seg=8), cyl(gx, 4.0, gz, .2, 21, '#B4473A', RUBY, .7, top=.1, seg=5), box(gx, 25, gz, .5, .5, .5, GOLD, GOLD, 2.0)]
        molo.append(loft([[(gx, 24 - 5 * t, gz), (gx - 1.8, 23.6 - 5 * t, gz + 1.0), (gx - 4.0, 24.2 - 5 * t, gz + .6), (gx - 6.2, 23.4 - 4.6 * t, gz + 1.6)] if t == 0 else [(gx, 24 - 5 * t, gz), (gx - 1.8, 23.4 - 5 * t, gz + 1.0), (gx - 4.0, 23.8 - 5 * t, gz + .6), (gx - 6.0, 23.4 - 4.6 * t, gz + 1.6)] for t in (0, 1)], RUBY, RUBY, .6))
    out.append(spread('molo', molo))
    return out


_A0 = R._proj.ll(R.LAT0, R.LON0)


def R_kit(x, z):
    """This folder's frame -> kit metres."""
    return x + _A0[0], z + _A0[1]


def town_ll(x, z):
    """Kit metres -> lat, lon."""
    return R.LL(x - _A0[0], z - _A0[1])


def R_s(rt, p):
    return rt.project(*R_kit(*p), 0, rt.s[-1])

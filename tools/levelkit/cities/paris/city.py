"""Paris at blue hour: under the Arc de Triomphe, down the Avenue d'Iena, over
the Seine, between the legs of the Eiffel Tower, up onto the metro viaduct of
Pont de Bir-Hakeim, through Passy and round Place du Trocadero to the terrace
that faces the tower.

The route circles the tower: under it at half time, face to face at the end.
Positions come from the OSM extract (level frame in metres, x = east,
z = south, origin = Arc de Triomphe). Map data (c) OpenStreetMap contributors,
ODbL.
"""
import math
import os
import sys

import numpy as np

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'), os.path.dirname(os.path.abspath(__file__))]
import citylib  # noqa: E402
import parts as P  # noqa: E402
from parts import (AMBER, BLEU, BRONZE, CHAMP, CIEL, COOL, DARK, EMBER, FLOOD, GOLD, IRON, JADE, LIT, PALE, ROSE, ROUGE, SAND,  # noqa: E402
                   STONE, VERT, ZINC, _p, ball, box, cyl, rim, ring, row)

ORIGIN = (48.8738, 2.2950)
BBOX = (48.8490, 2.2770, 48.8785, 2.3040)
PROJ = citylib.Proj(*ORIGIN)


def LL(x, z):
    """Level metres -> (lat, lon)."""
    return (PROJ.lat - z / PROJ.mlat, PROJ.lon + x / PROJ.mlon)


# ------------------------------------------------------------------- route
def arc(p, h, r, turn, step=9.0):
    """Points of a right-hand bend that starts at p with heading h."""
    c = (p[0] - h[1] * r, p[1] + h[0] * r)
    n = max(2, int(r * turn / step) + 1)
    out = []
    for i in range(n + 1):
        t = turn * i / n
        g = (h[0] * math.cos(t) - h[1] * math.sin(t), h[0] * math.sin(t) + h[1] * math.cos(t))
        out.append((c[0] + g[1] * r, c[1] - g[0] * r))
    return out


def curve(p0, h0, r0, p1, h1, r1):
    """Right arc, straight, right arc from pose (p0, h0) to pose (p1, h1)
    (x east, z south; headings are unit vectors)."""
    right = lambda h: (-h[1], h[0])
    n0, n1 = right(h0), right(h1)
    c0 = (p0[0] + n0[0] * r0, p0[1] + n0[1] * r0)
    c1 = (p1[0] + n1[0] * r1, p1[1] + n1[1] * r1)
    d = math.dist(c0, c1)
    u = ((c1[0] - c0[0]) / d, (c1[1] - c0[1]) / d)
    # heading h of the common tangent: right(h) . u = (r0 - r1) / d
    k = (r0 - r1) / d
    m = math.sqrt(1 - k * k)
    h = (u[0] * m + u[1] * k, u[1] * m - u[0] * k)
    ang = lambda a, b: math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1]) % (2 * math.pi)

    q = right(h)
    return arc(p0, h0, r0, ang(h0, h)) + arc((c1[0] - q[0] * r1, c1[1] - q[1] * r1), h, r1, ang(h, h1))


unit = lambda a, b: ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b))
go = lambda p, h, d: (p[0] + h[0] * d, p[1] + h[1] * d)

ARC, ARC_H = (2.4, 2.2), (.901, .435)           # OSM footprint: centre, passage axis
TOUR, AXE = (-36.6, 1730.0), (.716, .698)       # OSM footprint; axis Trocadero -> Champ de Mars
M6A, M6B = (-442.0, 2176.0), (-660.0, 1835.0)   # line 6, southern bank and Passy
M6 = unit(M6A, M6B)
K = .76                                         # scale of the tower, so that it fits the finale

etoile = [go(ARC, ARC_H, -100), ARC] + arc(go(ARC, ARC_H, 24), ARC_H, 42, math.radians(71)) + [(33, 190)]
under = [tuple(p) for p in citylib.bl.resample(np.array(curve(go(TOUR, AXE, -40), AXE, 45, M6A, M6, 60)), 9.0)]
i = next(k for k, p in enumerate(under) if math.dist(p, TOUR) > 105)
sous_tour, passerelle = under[:i + 1], under[i:]
FIN = go(TOUR, AXE, -560)                       # edge of the Parvis
parvis = curve((-611, 1330), (.0, -1.0), 40, go(TOUR, AXE, -700), AXE, 40)

LEGS = [
    dict(name="Place de l'Étoile", via=[LL(*p) for p in etoile], mode='line', mix=['traffic', 'gauntlet', 'slide']),
    dict(name="Avenue d'Iéna", via=[LL(33, 190), LL(-222, 1215), LL(-262, 1400)], mode='road', prefer=['Iéna']),
    dict(name="Pont d'Iéna", via=[LL(*go(TOUR, AXE, -330)), LL(*go(TOUR, AXE, -40))], mode='line', mix=['gauntlet', 'traffic', 'yard']),
    dict(name='Tour Eiffel', local='Champ-de-Mars', via=[LL(*p) for p in sous_tour], mode='line', mix=['gauntlet']),
    dict(name='Passerelle de Suffren', via=[LL(*p) for p in passerelle], mode='line', height=12, deck='steel'),
    dict(name='Viaduc de Passy', local='Pont de Bir-Hakeim', via=[LL(*M6A), LL(*M6B), LL(-697, 1779)], mode='line', height=12, deck='steel', shield='M6'),
    dict(name='Rue Benjamin Franklin', local='Passy', via=[LL(-705, 1768), LL(-755, 1690), LL(-690, 1550), LL(-618, 1370)], mode='road',
         prefer=['Franklin', 'Alboni', 'Costa Rica'], height=0, deck='steel'),
    dict(name='Terrasse de Chaillot', local='Trocadéro', via=[LL(*p) for p in parvis] + [LL(*FIN)], mode='line', height=12, deck='stone_arch'),
]

YAW = math.degrees(math.atan2(*AXE))            # local +z = Trocadero -> tower


def haussmann(tags, area, u, x, z):
    """Untagged buildings: cornice line of the boulevards, lower in the yards."""
    return 19.5 + u * 6 if area > 110 else 8 + u * 9


CITY = dict(
    id='paris', name='Paris', country='France',
    subtitle='Arc de Triomphe → Tour Eiffel → Trocadéro',
    blurb='Loop the Eiffel Tower at blue hour: under her arches, over the Seine by metro viaduct, then face to face.',
    origin=ORIGIN, bbox=BBOX, max_buildings=1500, skyline_min=60, default_height=haussmann,
    accent='#FFB4C6', palette=[GOLD, ROSE, BLEU, CIEL, JADE, EMBER],
    legs=LEGS,
    finale=dict(name='Trocadéro', short='TROCADÉRO', callout='TROCADÉRO IGNITED!', hud_title='PARIS IGNITED',
                colors=['#FFC24A', '#FF4F86', '#3F7BFF', '#FFE6AE', '#7FC8FF', '#FF7A2E']),
    landmarks=[
        dict(id='arc', name='Arc de Triomphe', along=LL(*ARC), parts=P.arc_de_triomphe()),
        dict(id='galerie', name='Galerie des Étoiles', along=LL(52, 566), parts=P.galerie(), keep_buildings=True),
        dict(id='guimet', name='Musée Guimet', at=LL(-97, 965), parts=P.guimet(), keep_buildings=True),
        dict(id='washington', name="Place d'Iéna", at=LL(-84, 1006), yaw=20, parts=P.washington(), keep_buildings=True),
        dict(id='pont_iena', name="Pont d'Iéna", along=LL(-196, 1575), parts=P.pont_iena(134), keep_buildings=True),
        dict(id='carrousel', name='Carrousel', at=(48.85903, 2.29266), parts=P.carrousel(), keep_buildings=True),
        dict(id='tour', name='Tour Eiffel', at=LL(*TOUR), yaw=YAW, scale=K, parts=P.tour_eiffel()),
        dict(id='bouche', name='Bouche de métro 1900', along=LL(-190, 1953), on_deck=True, label=False, parts=P.bouche_metro(), keep_buildings=True),
        dict(id='moulin', name='Moulin de Minuit', at=LL(-318, 2090), yaw=60, parts=P.moulin()),
        dict(id='bir_hakeim', name='Pont de Bir-Hakeim', along=LL(-543, 2020), parts=P.pont_bir_hakeim(226), keep_buildings=True),
        dict(id='arche', name='Arche de la Seine', along=LL(-543, 2020), label=False, parts=P.arche_seine(), keep_buildings=True),
        dict(id='liberte', name='Statue de la Liberté', at=LL(-583, 2060), yaw=135, scale=1.25, parts=P.liberte(), keep_buildings=True),
        dict(id='passy', name='Station Passy', along=LL(-649, 1853), on_deck=True, parts=P.station_passy(), keep_buildings=True),
        dict(id='domes', name='Dômes de Passy', along=LL(-716, 1750), label=False, parts=P.domes_passy(), keep_buildings=True),
        dict(id='ballon', name='Montgolfière', at=LL(-836, 1560), y=52, label=False, parts=P.montgolfiere(), keep_buildings=True),
        dict(id='terrasse', name='Parvis', at=LL(*FIN), yaw=YAW, label=False, parts=P.terrasse()),
        dict(id='fontaine', name='Fontaine de Varsovie', at=LL(*go(FIN, AXE, 46)), yaw=YAW, parts=P.fontaine(146), keep_buildings=True),
        dict(id='foch', name='Place du Trocadéro', at=LL(-593, 1196), yaw=200, parts=P.foch(), keep_buildings=True),
        dict(id='invalides', name='Dôme des Invalides', at=(48.85507, 2.31254), scale=1.3, label=False, parts=P.invalides(), keep_buildings=True),
        *[dict(id=f'bateau{i}', name='Bateau', at=LL(x, z), yaw=y, label=False, parts=P.bateau(L, c), keep_buildings=True)
          for i, (x, z, y, L, c) in enumerate(((-128, 1500, 135, 44, ROSE), (-318, 1660, -45, 38, CIEL), (-648, 2010, 137, 40, GOLD), (-548, 1915, -42, 34, ROSE)))],
        *[dict(id=f'lustre{i}', name='Lustre', along=LL(x, z), label=False, parts=P.lustre(9.2), keep_buildings=True)
          for i, (x, z) in enumerate(((36, 300), (44, 390), (52, 470), (36, 715), (6, 792), (-25, 872), (-150, 1112), (-190, 1168)))],
    ],
    vehicles=[
        dict(type='DeuxPattes', size=[1.5, 1.65, 3.9], weight=3, parts=P.deux_pattes('#7FB6D9', CIEL)),
        dict(type='DeuxPattesRouge', size=[1.5, 1.65, 3.9], weight=2, parts=P.deux_pattes('#C8323E', ROSE)),
        dict(type='Citadine', size=[1.8, 1.56, 3.8], weight=2, parts=P.citadine('#E8C23A')),
        dict(type='TaxiDeNuit', size=[1.9, 1.72, 4.6], weight=2, parts=P.taxi()),
        dict(type='CamionBoulanger', size=[2.3, 2.95, 4.8], weight=2, parts=P.camion_boulanger()),
        dict(type='Triporteur', size=[1.3, 2.8, 2.6], weight=2, parts=P.velo_cargo()),
        dict(type='Autobus', size=[2.5, 3.0, 9.9], weight=1, parts=P.autobus()),
    ],
    carriage=dict(type='RameVerte', length=14.0, height=3.2, parts=P.rame()),
    roller=dict(name='MACARON', radius=1.15, parts=P.macaron()),
    swinger=dict(name='LUSTRE', radius=1.5, parts=P.lustre_boule()),
    signs=['CAFÉ', 'BOULANGERIE', 'OH LÀ LÀ !', 'CRÊPES', 'BONSOIR PARIS', 'FROMAGERIE', 'VITE, VITE !', 'THÉÂTRE', 'CROISSANTS', 'PASSY',
           'BISTROT', "C'EST PARTI !", 'GRENELLE', 'CINÉMA', 'VOILÀ !', 'CHOCOLAT'],
    road_signs=[
        dict(s=215, title="AVENUE D'IÉNA", sub=['↑ Tour Eiffel', '← Champs-Élysées']),
        dict(s=820, title="PLACE D'IÉNA", sub=['↑ La Seine', '→ Trocadéro']),
        dict(s=1420, title='RIVE GAUCHE', sub=["↑ Pont d'Iéna", '← Alma']),
        dict(s=3330, title='PASSY', sub=['↑ Trocadéro', '→ La Seine']),
    ],
    # the gardens' trees stay off the axis from the palace to the river, so the finale sees fountains and tower
    tree_clear=[(LL(*go(TOUR, AXE, -d)), 40) for d in range(220, 721, 25)],
    theme=dict(
        deck='steel', facade=dict(tower='#8E9DBA', mid='#D9C6A2', low='#D3BE98'), window='#FFC98C', tree='#2F6B4E', sign_spacing=9, ped_rails=True,
        look=dict(zenith='#050B30', middle='#17398F', horizon='#8878B4', glow='#FFA882', glow_power=.5, orb='#FFF0D2', orb_size=.075, orb_height=.3,
                  stars=.85, clouds=.3, cloud_lit='#6C7CC4', cloud_dark='#0B1440', key='#C6D2FF', key_power=1.15, ambient=[1.04, .98, 1.08],
                  neon=['#FFC24A', '#FF4F86', '#3F7BFF'], lamp='#FFC266', trim=.1, media=0, wetness=.74, haze=.42, saturation=1.1, weather='clear')),
)


# ----------------------------------------------------- hooks into the kit
# Once the route is known, the real OSM buildings beside it get what makes a
# Paris street: zinc mansards with dormers and chimneys, balcony lines, lit
# shop fronts under awnings; the avenue gets its plane trees.
_build_route = citylib.build_route
hash1 = lambda n: ((int(n) * 2654435761) % 4093) / 4093


def height(t, area, wid, x, z):
    """Same rule as the kit's."""
    for k in ('height', 'building:height'):
        try:
            v = float(str(t[k]).replace('m', '').split(';')[0].strip())
            if v > 2:
                return v
        except (KeyError, ValueError):
            pass
    try:
        return float(str(t['building:levels']).split(';')[0]) * 3.4 + 1.5
    except (KeyError, ValueError):
        return haussmann(t, area, ((int(wid) * 2654435761) % 1000) / 1000.0, x, z)


def inside(p, poly):
    c = False
    for (x0, z0), (x1, z1) in zip(poly, poly[1:] + poly[:1]):
        if (z0 > p[1]) != (z1 > p[1]) and p[0] < (x1 - x0) * (p[1] - z0) / (z1 - z0) + x0:
            c = not c
    return c


def _route_and_streets(city, osm, proj):
    wps, rng = _build_route(city, osm, proj)
    rt = citylib.bl.Route(wps)
    S = np.arange(0, rt.s[-1], 4.0)
    T = np.array([rt.at(s)[0] for s in S])

    def near(x, z):
        d = np.hypot(T[:, 0] - x, T[:, 2] - z)
        i = int(d.argmin())
        return S[i], float(d[i]), T[i]

    static = [citylib.place_landmark(l, rt, proj) for l in city['landmarks']]
    boxes = []
    for l in static:
        if not l.get('keep_buildings'):
            v = np.array([q for _, f in citylib.world_faces(l) for q in f])
            boxes.append((v[:, 0].min() - 3, v[:, 0].max() + 3, v[:, 2].min() - 3, v[:, 2].max() + 3))
    # buildings the kit will keep near the track
    B = []
    for e in osm:
        t = e.get('tags', {})
        if 'building' not in t or t['building'] in ('no', 'roof', 'bridge') or e['id'] in city.get('skip_buildings', []):
            continue
        for ring_ in citylib.rings_of(e):
            pts = [proj.g(p) for p in ring_]
            cx, cz = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            if any(b[0] < cx < b[1] and b[2] < cz < b[3] for b in boxes):
                continue
            area = abs(citylib.area2(pts)) / 2
            q = np.array([(a[0] + (b[0] - a[0]) * k / 4, a[1] + (b[1] - a[1]) * k / 4) for a, b in zip(pts, pts[1:]) for k in range(4)])
            d = np.sqrt(((q[:, None] - T[None, :, [0, 2]]) ** 2).sum(2).min())
            if area < 45 or not 9.5 <= d < 85:
                continue
            fp = citylib.simplify([(round(x, 1), round(z, 1)) for x, z in pts], .8)[:-1]
            if len(fp) < 3:
                continue
            if citylib.area2(fp) < 0:
                fp = fp[::-1]
            B.append(dict(id=e['id'], fp=fp, h=max(5.0, min(245.0, height(t, area, e['id'], cx, cz))), area=area, c=(cx, cz), d=d))
    city['landmarks'] = [l for l in city['landmarks'] if not l['id'].startswith('rues')] + streets(B, near, rt) + [chaillot(osm, proj)]
    return wps, rng


def streets(B, near, rt):
    """Roofs, balconies and shop fronts, grouped in chunks along the route."""
    chunks = {}
    warm = ('#FFB04A', '#FF9C3A', '#FFC466', '#FF8E3A', ROSE, '#FFD08A', '#FFA53E')
    tent = (ROUGE, '#1F5FB0', VERT, '#E8DCC0', '#7A2440', '#D99A2E')
    for b in B:
        s, d, _ = near(*b['c'])
        k = int(s // 400)
        ox, oz = [round(float(v)) for v in rt.at(min(rt.s[-1], k * 400 + 200))[0][[0, 2]]]
        o = chunks.setdefault((k, ox, oz), [])
        h, fp, u = b['h'], b['fp'], hash1(b['id'])
        loc = [[round(x - ox, 1), round(z - oz, 1)] for x, z in fp]
        xs, zs = [p[0] for p in loc], [p[1] for p in loc]
        cx, cz = sum(xs) / len(xs), sum(zs) / len(zs)
        haus = 14 < h < 34 and b['area'] < 2600
        mans = 4.6 if h > 17 else 3.2
        if haus and b['d'] < 60 and len(loc) <= 14:
            w = min(max(xs) - min(xs), max(zs) - min(zs), 2 * b['area'] / max(1, max(max(xs) - min(xs), max(zs) - min(zs))))
            o.append(_p('prism', ZINC, '#4C68A8', .34, points=loc, y0=round(h, 1), y1=round(h + mans, 1), top=round(min(.9, max(.6, 1 - 3.6 / max(w, 5))), 2)))
            if inside((cx, cz), loc) and b['area'] > 120:  # party-wall chimney with its row of pots
                yaw = round(180 * u)
                o += [box(cx, h + mans - .6, cz, 6.4, 3.0, .9, '#C9B492', FLOOD, .22, yaw=yaw), box(cx, h + mans + 2.4, cz, 5.4, .9, .45, '#C4623E', EMBER, .4, yaw=yaw)]
        for i, (p, q) in enumerate(zip(fp, fp[1:] + fp[:1])):
            L = math.dist(p, q)
            if L < 6.5:
                continue
            m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            s, d, t = near(*m)
            if d > 34:
                continue
            ux, uz = (q[0] - p[0]) / L, (q[1] - p[1]) / L
            nx, nz = uz, -ux
            if inside((m[0] + nx * .6, m[1] + nz * .6), fp):
                nx, nz = -nx, -nz
            if (t[0] - m[0]) * nx + (t[2] - m[1]) * nz < .5 * d or any(c is not b and inside((m[0] + nx * 2.5, m[1] + nz * 2.5), c['fp']) for c in B):
                continue
            yaw = round(math.degrees(math.atan2(-uz, ux)), 1)
            at = lambda v, out: (round(p[0] + ux * v + nx * out - ox, 2), round(p[1] + uz * v + nz * out - oz, 2))
            deck, j = t[1], int(hash1(b['id'] + i) * 1000)
            x, z = at(L / 2, .3)
            if haus:
                # cornice, running balconies on the second and fifth floors
                o.append(box(x, h - .5, z, L, .6, .8, PALE, FLOOD, .55, yaw=yaw))
                for y in (8.6, h - 5.2):
                    if y > deck - 4 and h > 15:
                        o.append(box(x, y, z, L - .8, .95, .75, IRON, '#8A5A2A', .22, yaw=yaw))
                n = max(1, int((L - 1.5) // 4.2))
                g = (L - (n - 1) * 4.2) / 2
                xx, zz = at(g, -.9)
                o.append(row(box(xx, h + .5, zz, 1.5, 2.1, 1.4, '#B9C4D6', (LIT, AMBER)[j % 2], (1.0, .75, .5)[j % 3], yaw=yaw), n, [ux * 4.2, 0, uz * 4.2]))
            if deck < 3 and d < 26 and L > 7:
                n = max(1, int((L - 1.0) // 4.6))
                g = (L - (n - 1) * 4.6) / 2
                st = [ux * 4.6, 0, uz * 4.6]
                (xx, zz), (x2, z2), (x3, z3) = at(g, .05), at(g, .75), at(L / 2, .15)
                c = tent[j % 6]
                o += [box(x3, 0, z3, L, 4.5, .4, ('#22503F', '#3A2230', '#23365E', '#5A3A22')[j % 4], AMBER, .14, yaw=yaw), row(box(xx, .55, zz, 3.5, 2.7, .75, DARK, warm[j % 7], 1.0, yaw=yaw), n, st), box(x, 4.5, z, L, .4, .9, PALE, FLOOD, .55, yaw=yaw)]
                if j % 5:
                    o.append(row(box(x2, 3.2, z2, 3.9, .5, 1.5, c, c, .42, yaw=yaw), n, st))
    # plane trees with garlands, playbill columns, benches of book boxes
    tr = []
    for k, s in enumerate(np.arange(236, 1290, 23.0)):
        for sd in (-1, 1):
            if abs(s - 690) < 48 or 1105 < s < 1200:
                continue
            q = rt.place(s + (6 if sd > 0 else 0), sd * 11.6, 0)
            if any(inside((q[0], q[2]), c['fp']) or min(math.dist((q[0], q[2]), v) for v in c['fp']) < 2.2 for c in B):
                continue
            tr.append((s, q[0], q[2], k))
    for s, x, z, k in tr:
        key = int(s // 400)
        ox, oz = [round(float(v)) for v in rt.at(key * 400 + 200)[0][[0, 2]]]
        o = chunks.setdefault((key, ox, oz), [])
        x, z = round(x - ox, 1), round(z - oz, 1)
        o += [cyl(x, 0, z, .26, 4.6, '#6E6152', AMBER, .3, top=.18, seg=5), ball(x, 6.7, z, [2.5, 2.9, 2.5], '#2F6B4E', seg=7, rings=4), rim(box(0, 5.4 + .9 * (k % 2), 0, .24, .24, .24, CHAMP, CHAMP, 2.4), 7, 2.45, (x, z))]
    # candelabra and trees around the two big squares
    key, (ox, oz) = 0, [round(float(v)) for v in rt.at(200)[0][[0, 2]]]
    o = chunks.setdefault((key, ox, oz), [])
    for (cx, cz), r, n in ((ARC, 58, 16), (ARC, 112, 24)):
        for k in range(n):
            a = 2 * math.pi * (k + .5) / n
            x, z = cx + r * math.cos(a), cz + r * math.sin(a)
            if near(x, z)[1] < 17 or any(inside((x, z), c['fp']) for c in B):
                continue
            x, z = round(x - ox, 1), round(z - oz, 1)
            if r < 60:
                o += P.lamp(x, 0, z, 6.5)
            else:
                o += [cyl(x, 0, z, .26, 4.6, '#6E6152', AMBER, .3, top=.18, seg=5), ball(x, 6.9, z, [2.9, 3.2, 2.9], '#2F6B4E', seg=7, rings=4), rim(box(0, 6, 0, .26, .26, .26, CHAMP, CHAMP, 2.4), 6, 2.8, (x, z))]
    key = int(3700 // 400)
    ox, oz = [round(float(v)) for v in rt.at(min(rt.s[-1], key * 400 + 200))[0][[0, 2]]]
    o = chunks.setdefault((key, ox, oz), [])
    for k in range(18):
        a = 2 * math.pi * k / 18
        x, z = -582 + 74 * math.cos(a), 1212 + 74 * math.sin(a)
        if near(x, z)[1] < 13 or x > -555 and z > 1215:
            continue
        x, z = round(x - ox, 1), round(z - oz, 1)
        o += [cyl(x, 0, z, .3, 7, '#6E6152', AMBER, .3, top=.2, seg=5), ball(x, 11, z, [4.2, 5.2, 4.2], '#2F6B4E', seg=7, rings=4), rim(box(0, 9 + (k % 3) * 1.6, 0, .34, .34, .34, CHAMP, CHAMP, 2.4), 7, 4.0, (x, z))]
    for s, sd, c in ((262, 1, ROSE), (512, -1, CIEL), (842, 1, GOLD), (1002, -1, ROSE), (1262, 1, CIEL), (3420, -1, ROSE), (3505, 1, GOLD)):
        q = rt.place(s, sd * 9.4, 0)
        key = int(s // 400)
        ox, oz = [round(float(v)) for v in rt.at(key * 400 + 200)[0][[0, 2]]]
        chunks.setdefault((key, ox, oz), []).extend(P.shift(P.colonne_morris(c), round(q[0] - ox, 1), 0, round(q[2] - oz, 1)))
    return [dict(id=f'rues{k}', name='Rues', at=LL(ox, oz), label=False, keep_buildings=True, parts=o) for (k, ox, oz), o in sorted(chunks.items()) if o]


def chaillot(osm, proj):
    """Palais de Chaillot on its OSM footprint: two curved wings with giant
    pilasters, raised head pavilions beside the terrace."""
    e = next(q for q in osm if q['id'] == 6826569)
    ox, oz = go(TOUR, AXE, -600)
    o = []
    for ring_ in citylib.rings_of(e):
        fp = citylib.simplify([proj.g(p) for p in ring_], 2.2)[:-1]
        if len(fp) < 8:
            continue
        loc = [[round(x - ox, 1), round(z - oz, 1)] for x, z in fp]
        o += [_p('prism', STONE, FLOOD, .36, points=loc, y0=0, y1=27), _p('prism', PALE, FLOOD, .8, points=loc, y0=27, y1=28.2)]
        for p, q in zip(loc, loc[1:] + loc[:1]):
            L = math.dist(p, q)
            if L < 7:
                continue
            ux, uz = (q[0] - p[0]) / L, (q[1] - p[1]) / L
            nx, nz = uz, -ux
            if inside(((p[0] + q[0]) / 2 + nx * .6, (p[1] + q[1]) / 2 + nz * .6), loc):
                nx, nz = -nx, -nz
            n = max(1, int((L - 2) // 6))
            g = (L - (n - 1) * 6) / 2
            yaw = round(math.degrees(math.atan2(-uz, ux)), 1)
            o += [row(box(p[0] + ux * g + nx * .1, 4, p[1] + uz * g + nz * .1, 3.0, 19, .4, DARK, AMBER, 1.0, yaw=yaw), n, [ux * 6, 0, uz * 6]),
                  row(box(p[0] + ux * (g - 3) + nx * .4, 2, p[1] + uz * (g - 3) + nz * .4, 1.5, 24, 1.2, PALE, FLOOD, .62, yaw=yaw), n + 1, [ux * 6, 0, uz * 6])]
        # head pavilion: the end of the wing next to the axis
        near = sorted(loc, key=lambda p: abs(p[0] * AXE[1] - p[1] * AXE[0]) + .3 * abs(p[0] * AXE[0] + p[1] * AXE[1]))[:6]
        sd = 1 if sum(p[0] * AXE[1] - p[1] * AXE[0] for p in near) > 0 else -1
        lat = min(abs(p[0] * AXE[1] - p[1] * AXE[0]) for p in loc)
        fwd = sum(p[0] * AXE[0] + p[1] * AXE[1] for p in near) / 6
        x, z = [fwd * a + sd * (lat + 16) * b for a, b in zip(AXE, (AXE[1], -AXE[0]))]
        o += [box(x, 27, z, 27, 7, 34, STONE, FLOOD, .42, yaw=YAW), box(x, 34, z, 28.4, 1.2, 35.4, PALE, FLOOD, .9, yaw=YAW), box(x, 30, z, 27.4, .5, 34.4, GOLD, GOLD, 1.6, yaw=YAW)]
    return dict(id='chaillot', name='Palais de Chaillot', at=LL(ox, oz), parts=o)


citylib.build_route = _route_and_streets

if __name__ == '__main__':
    citylib.run(CITY, __file__)

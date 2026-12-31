"""Venice, a run without streets: from the station down the Canal Grande on a
floating walkway, through a carnival on the water, under the Rialto, into the
small canals, over the roofs, below the Bridge of Sighs and out into the
Bacino, to a terrace that faces the drowned Piazzetta.

Route, canals, houses and the plans of the monuments come from the OSM
extract. Map data (c) OpenStreetMap contributors, ODbL.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..'))
import numpy as np  # noqa: E402
from shapely.geometry import LineString, Polygon, box as rect  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import citylib  # noqa: E402
import ven_fronts as F  # noqa: E402
import ven_kit as K  # noqa: E402
import ven_route as R  # noqa: E402
import ven_scene as S  # noqa: E402

HALF = 9.9  # house walls stand this far from the middle of the way

CITY = dict(
    id='venice', name='Venice', country='Italy',
    subtitle='Canal Grande → Rialto → San Marco',
    blurb='No streets, only water: sprint down the Grand Canal at acqua alta, through carnival and the Rialto arch, to a drowned San Marco.',
    origin=R.ORIGIN, bbox=R.BBOX, accent='#FF9E86', palette=[K.TEAL, K.RUBY, K.GOLD, K.COBALT, K.VIOLET, K.CORAL],
    legs=R.legs(), seed=11, street_walls=True, street_half=HALF, skyline_min=15.5, max_buildings=1500,
    finale=dict(name='San Marco', callout='SAN MARCO IGNITED!', hud_title='VENEZIA IGNITED',
                colors=[K.ROSEGOLD, K.TEAL, K.GOLD, K.RUBY, K.LILAC, K.MILK]),
    skip_buildings=S.SKIP,
    landmarks=S.landmarks(),
    vehicles=S.VEHICLES, carriage=S.CARRIAGE, roller=S.ROLLER, swinger=S.SWINGER, hurdle=S.HURDLE,
    signs=['CICCHETTI', 'SPRITZ', 'TRAGHETTO', 'ACQUA ALTA', 'SESTIERE', 'BACARO', 'OMBRE DE VIN', 'RIALTO', 'SQUERO', 'CANALASSO', 'CARNEVALE', 'VETRO & FUOCO',
           'BAÌCOLI', 'CIAO, VECIO!', 'FRITOLE', 'SERENISSIMA'],
    road_signs=[dict(s=60, title='CANAL GRANDE', sub=['↑ Rialto', '→ San Polo'], shield='ACQUA')],
    theme=dict(
        deck='bridge', facade=dict(tower='#B07A62', mid='#C98A66', low='#BE7C62'), facade_style=dict(low='classic', mid='classic', tower='classic'),
        window='#FFC890', tree='#2E6B5C', sign_spacing=13, ped_rails=False, far_city=0,
        look=dict(zenith='#030C1E', middle='#0A3550', horizon='#D07F78', glow='#FFA777', glow_power=.6, orb='#FFEFD8', orb_size=.082, orb_height=.2,
                  stars=.7, clouds=.3, cloud_lit='#B06F86', cloud_dark='#0A1B34', key='#BCD6F2', key_power=1.15, ambient=[.96, 1.02, 1.12],
                  neon=[K.TEAL, K.CORAL, K.GOLD], lamp='#FFB48A', trim=.03, media=0, wetness=1.0, haze=.8, saturation=1.1, weather='clear',
                  ground='#1B2B3A', street='#1D2C3C', pavement='#5A5560', roof='#7E3E2A')),
)

# ----------------------------------------------------------- hooks into the kit
_build_route = citylib.build_route
SYN = 91_000_000_000


def emit(osm, geom, **tags):
    """Adds polygons to the extract as closed ways, cut so that none has a hole."""
    todo = citylib.geo.polys(geom)
    while todo:
        p = todo.pop()
        if p.area < 20:
            continue
        if p.interiors:
            x0, z0, x1, z1 = p.bounds
            c = Polygon(max(p.interiors, key=lambda h: Polygon(h).area)).centroid
            a, b = (rect(x0, z0, c.x, z1), rect(c.x, z0, x1, z1)) if x1 - x0 > z1 - z0 else (rect(x0, z0, x1, c.y), rect(x0, c.y, x1, z1))
            todo += [q for h in (a, b) for q in citylib.geo.polys(p.intersection(h))]
            continue
        ll = [dict(zip(('lat', 'lon'), R.LL(x, z))) for x, z in p.exterior.coords]
        osm.append(dict(type='way', id=SYN + len(osm), tags=tags, geometry=ll))


def flood(osm, wps, proj):
    """Lagoon, small canals and the drowned square; a dry quay for the start."""
    g = lambda e: [Polygon([R.g(p) for p in q]).buffer(0) for q in citylib.rings_of(e) if len(q) > 3]
    osm[:] = [e for e in osm if not (e['id'] == 3049430 or e.get('tags', {}).get('man_made') in ('pier', 'breakwater', 'quay'))]
    land = unary_union([p for e in osm if e.get('tags', {}).get('place') in ('island', 'islet') for p in g(e)])
    houses = unary_union([p for e in osm if e.get('tags', {}).get('building') not in (None, 'no', 'roof', 'bridge') for p in g(e)
                          if p.intersects(rect(1150, 600, 1650, 950))])
    lagoon = rect(980, 760, 2100, 1700).difference(land)
    x0, z0 = proj.ll(R.LAT0, R.LON0)
    way = LineString([(w['x'] - x0, w['z'] - z0) for w in wps])
    part = lambda a, b: LineString([(w['x'] - x0, w['z'] - z0) for w in wps if a <= w['s'] <= b])
    rii = part(R.S_RIALTO + 70, R.S_SIGHS + 90).buffer(HALF + .4, cap_style='flat')
    square = Polygon([(1206, 770), (1375, 672), (1436, 690), (1436, 740), (1520, 800), (1560, 806), (1565, 830), (1380, 905), (1240, 870)])
    square = square.difference(houses.buffer(.2))
    emit(osm, unary_union([lagoon, rii, square]).simplify(.4), natural='water')
    # the landing stage of the first leg: water starts beside its pavement
    first = [w for w in wps if w['y'] <= .05]
    quay = LineString([(w['x'] - x0, w['z'] - z0) for w in first]).buffer(11.7, cap_style='flat')
    emit(osm, quay, man_made='pier')
    return way


def _route_then_dress(city, osm, proj):
    wps, rng = _build_route(city, osm, proj)
    flood(osm, wps, proj)
    rt = citylib.bl.Route(wps)
    # houses that stand where a monument is built will be gone: no fronts there
    boxes = []
    for l in city['landmarks']:
        if not l.get('keep_buildings'):
            v = np.array([q for _, f in citylib.world_faces(citylib.place_landmark(l, rt, proj)) for q in f])
            boxes.append((v[:, 0].min(), v[:, 0].max(), v[:, 2].min(), v[:, 2].max()))
    town = F.Town(city, osm, proj, rt, HALF, S.height, boxes)
    city['landmarks'] += S.dress(town, rt, rng, proj, citylib.geo.water(osm, proj, citylib.rings_of, (-700, 2200, -900, 1500)))
    if '-v' in sys.argv:
        print({l['id']: len(citylib.expand(l['parts'])) for l in city['landmarks']})
    return wps, rng


citylib.build_route = _route_then_dress

if __name__ == '__main__':
    citylib.run(CITY, __file__)

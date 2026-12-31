"""Seas, lakes with islands, and house fronts cut back to the track.

Needs shapely (`pip install shapely`). Coordinates are the kit's: x east,
z south, metres.
"""
import numpy as np
from shapely import STRtree
from shapely.geometry import GeometryCollection, LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import polygonize, unary_union


def polys(g):
    """The polygons inside any geometry."""
    if g.is_empty:
        return []
    if isinstance(g, Polygon):
        return [g]
    if isinstance(g, (MultiPolygon, GeometryCollection)):
        return [p for q in g.geoms for p in polys(q)]
    return []


def _ring(pts):
    return Polygon(pts).buffer(0) if len(pts) >= 3 else Polygon()


def sea(coast, frame):
    """The water side of OSM coastlines (land lies on their left) inside [frame]."""
    lines = [LineString(c).intersection(frame) for c in coast if len(c) > 1]
    lines = [q for q in lines if not q.is_empty]
    if not lines:
        return Polygon()
    faces = list(polygonize(unary_union(lines + [frame.boundary])))
    tree, votes = STRtree(faces), [0.0] * len(faces)
    for c in coast:
        p = np.array(c, float)
        for a, b in zip(p, p[1:]):
            d = b - a
            n = float(np.hypot(*d))
            if n < 0.5:
                continue
            m, r = (a + b) / 2, np.array([-d[1], d[0]]) / n * 0.25
            for q, w in ((m + r, n), (m - r, -n)):
                for i in tree.query(Point(q), predicate='within'):
                    votes[i] += w
    return unary_union([f for f, v in zip(faces, votes) if v > 0])


def water(osm, proj, rings_of, bounds):
    """All water inside [bounds] = (x0, x1, z0, z1) as one geometry."""
    x0, x1, z0, z1 = bounds
    frame = box(x0, z0, x1, z1)
    g = lambda ps: [proj.g(p) for p in ps if p]
    wet, dry, coast = [], [], []
    for e in osm:
        t = e.get('tags', {})
        if t.get('natural') == 'coastline' and e['type'] == 'way':
            coast.append(g(e['geometry']))
        elif t.get('natural') == 'water' or t.get('waterway') == 'riverbank':
            outer = unary_union([_ring(g(r)) for r in rings_of(e)])
            if e['type'] == 'relation':
                inner = rings_of({'type': 'relation', 'members': [dict(m, role='outer') for m in e.get('members', [])
                                                                  if m.get('role') == 'inner']})
                outer = outer.difference(unary_union([_ring(g(r)) for r in inner]))
            wet.append(outer.intersection(frame))
        elif t.get('man_made') in ('pier', 'breakwater', 'quay') and e['type'] == 'way':
            p = g(e['geometry'])
            closed = len(p) > 3 and p[0] == p[-1]
            dry.append(_ring(p) if closed else LineString(p).buffer(2.5, cap_style='flat') if len(p) > 1 else Polygon())
    return unary_union(wet + [sea(coast, frame)]).difference(unary_union(dry))


def tiles(g, tol=1.5, most=110):
    """Splits water into simple rings without holes, short enough for the game's ear clipping."""
    out = []

    def cut(p, depth=0):
        if p.area < 60:
            return
        holes = [h for h in p.interiors if Polygon(h).area > 120]
        if len(holes) < len(p.interiors):
            p = Polygon(p.exterior, holes)
        if not holes and len(p.exterior.coords) <= most or depth > 14:
            out.append([[round(x, 1), round(z, 1)] for x, z in p.exterior.coords[:-1]])
            return
        x0, z0, x1, z1 = p.bounds
        if holes:
            c = max((Polygon(h) for h in holes), key=lambda h: h.area).centroid
            mx, mz = c.x, c.y
        else:
            mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
        a, b = ((box(x0, z0, mx, z1), box(mx, z0, x1, z1)) if x1 - x0 > z1 - z0 else
                (box(x0, z0, x1, mz), box(x0, mz, x1, z1)))
        for half in (a, b):
            for q in polys(p.intersection(half)):
                cut(q, depth + 1)

    for p in polys(g.simplify(tol).buffer(0)):
        cut(p)
    return out


def beyond(g, bounds, reach=1300.0):
    """Water that touches the edge of the map runs on to the horizon."""
    x0, x1, z0, z1 = bounds
    out = []
    for line, dx, dz in ((((x0, z0), (x0, z1)), -1, 0), (((x1, z0), (x1, z1)), 1, 0),
                         (((x0, z0), (x1, z0)), 0, -1), (((x0, z1), (x1, z1)), 0, 1)):
        hit = g.buffer(0.5).intersection(LineString(line))
        for q in getattr(hit, 'geoms', [hit]):
            if q.length < 6:
                continue
            a, b, c, d = q.bounds
            out.append((min(a, a + dx * reach), min(b, b + dz * reach), max(c, c + dx * reach), max(d, d + dz * reach)))
    for x, dx in ((x0, -1), (x1, 1)):
        for z, dz in ((z0, -1), (z1, 1)):
            if g.buffer(2).contains(Point(x, z)):
                out.append((min(x, x + dx * reach), min(z, z + dz * reach), max(x, x + dx * reach), max(z, z + dz * reach)))
    return [[round(v, 1) for v in q] for q in out]


def corridor(track, half):
    return LineString([tuple(p) for p in track]).buffer(half, quad_segs=6)


def cut_back(footprint, lane):
    """What is left of a house once the track's corridor [lane] is taken out."""
    out = []
    for p in polys(_ring(footprint).difference(lane)):
        p = p.simplify(0.5)
        if p.area < 40 or p.buffer(-1.6).is_empty or not isinstance(p, Polygon):
            continue
        out.append([(float(x), float(z)) for x, z in p.exterior.coords[:-1]])
    return out

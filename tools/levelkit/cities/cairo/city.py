"""Cairo / Giza: canal street -> Bab -> an imagined aqueduct over the brick
roofs of Nazlet El-Semman -> the Great Sphinx -> through Khafre's valley temple
-> up his real causeway -> round the central field of tombs -> a terrace where
the sun goes down between the pyramids of Khafre and Khufu: the Akhet, the
"horizon" sign that the ancient Egyptians saw from this spot at midsummer.

Coordinates are metres in a survey frame around the Sphinx (x = east, z =
south), read from the OSM extract; `S(x, z)` turns them into (lat, lon).
OSM maps the streets of Nazlet El-Semman and every tomb on the plateau, but
hardly any houses, so the brick blocks are infill fitted to the real streets.
Map data (c) OpenStreetMap contributors, ODbL.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', '..')]
import citylib  # noqa: E402
from cairo_parts import *  # noqa: E402,F403
import cairo_parts as cp  # noqa: E402

SURVEY = citylib.Proj(29.9753, 31.1376)  # the Great Sphinx


def S(x, z):
    return SURVEY.lat - z / SURVEY.mlat, SURVEY.lon + x / SURVEY.mlon


def hash01(k):
    return ((int(k) * 2654435761) % 100003) / 100003


# -------------------------------------------------------------------- route
def fillet(knots, step=3.0):
    """Polyline with rounded corners from [(x, z, radius)]."""
    out = [knots[0][:2]]
    for (ax, az, _), (bx, bz, r), (cx, cz, _) in zip(knots, knots[1:], knots[2:]):
        ux, uz, vx, vz = bx - ax, bz - az, cx - bx, cz - bz
        lu, lv = math.hypot(ux, uz), math.hypot(vx, vz)
        ux, uz, vx, vz = ux / lu, uz / lu, vx / lv, vz / lv
        turn = math.atan2(ux * vz - uz * vx, ux * vx + uz * vz)
        t = r * math.tan(abs(turn) / 2)
        n = max(2, int(abs(turn) * r / step))
        sg = 1 if turn > 0 else -1
        px, pz = bx - ux * t, bz - uz * t
        ox, oz = px - uz * r * sg, pz + ux * r * sg
        for i in range(n + 1):
            a = turn * i / n
            dx, dz = px - ox, pz - oz
            out.append((ox + dx * math.cos(a) - dz * math.sin(a), oz + dx * math.sin(a) + dz * math.cos(a)))
    out.append(knots[-1][:2])
    return citylib.bl.resample(np.array(out, float), step)


AKHET = 311.4  # compass bearing half way between Khafre and Khufu, seen from the terrace
_d = (math.sin(math.radians(AKHET)), -math.cos(math.radians(AKHET)))
APEX = (88.0, 262.0)  # corner of the last turn
TERRACE = (APEX[0] + _d[0] * 348, APEX[1] + _d[1] * 348)

PATH = fillet([
    (1667, 501, 0), (1654, 398, 300), (1636, 305, 300), (1599, 208, 200), (1585, 150, 120),  # Masraf Abou Moslem Street
    (1586, 36, 88), (1461, -37, 190), (1300, -66, 260),  # Abd Al Aziz Al Basel Street
    (1130, -47, 400), (860, -47, 700), (294, -20, 130),  # over the roofs of Nazlet El-Semman
    (128, 75.1, 100), (-405, -58.5, 72),  # Sphinx plaza, axis of Khafre's causeway
    (-400, 262, 92), (*APEX, 75), (*TERRACE, 0)])  # round the central field, up to the terrace
_CUM = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(PATH, axis=0).T))])


def at_path(x, z):
    return int(((PATH - np.array([x, z])) ** 2).sum(1).argmin())


JOINTS = [0] + [at_path(*p) for p in ((1560, 21), (1172, -52), (505, -30), (34, 51.5), (-404, 46), (-318, 262), (-118, 262))] + [len(PATH) - 1]


def leg(i, name, local, **k):
    pts = PATH[JOINTS[i]:JOINTS[i + 1] + 1][::2]
    end = PATH[JOINTS[i + 1]]
    return dict(name=name, local=local, mode='line', via=[S(*p) for p in pts] + [S(*end)], **k)


LEGS = [
    leg(0, 'Nazlet El-Batran', 'Masraf Abu Moslem', mix=['traffic', 'yard']),
    leg(1, 'Sharia El-Basel', 'Sharia Abd El-Aziz El-Basel', mix=['yard', 'traffic']),
    leg(2, 'Qanater El-Ahram', 'Qanater El-Ahram', height=12, ramp=165, deck='stone_arch', mix=['slide', 'rail', 'trains']),
    leg(3, 'Midan Abu El-Hol', 'Nazlet El-Semman', height=0, ramp=170, deck='stone_arch', mix=['slide', 'yard', 'gauntlet']),
    leg(4, 'Tariq Khafre', 'Causeway of Khafre', height=12, ramp=165, deck='stone_arch', mix=['slide', 'rail', 'gauntlet']),
    leg(5, 'Darb El-Gemal', 'Camel Trail', height=0, ramp=190, deck='stone_arch', mix=['slide']),
    leg(6, 'Wadi El-Malikat', 'Khentkawes', height=0, mix=['gauntlet', 'slide']),
    leg(7, 'Akhet', 'Horizon of Khufu', height=16, ramp=196, deck='stone_arch', mix=['slide', 'gauntlet']),
]
ORIGIN, BBOX = S(*PATH[0]), (29.9640, 31.1235, 29.9955, 31.1600)
TERRACE_Y, PLATEAU = 5.0, 12.0  # two rock steps up from the Sphinx (the real plateau rises ~45 m)

b = ','.join(f'{v:.5f}' for v in BBOX)
QUERY = citylib.standard_query(BBOX).replace(');\nout geom;', f'''  way["historic"]({b});
  relation["historic"]({b});
  node["historic"]({b});
  node["tourism"]({b});
  way["tourism"]({b});
  way["natural"]({b});
  way["waterway"]({b});
  way["highway"~"^(service|track|steps|footway)$"]({b});
  way["amenity"="place_of_worship"]({b});
  way["place"]({b});
  node["place"]({b});
);
out geom;''')


# --------------------------------------------------------------- city infill
class Frame:
    """Route in survey coordinates with fast nearest-point queries."""

    def __init__(self, wps, proj):
        self.rt = citylib.bl.Route(wps)
        ox, oz = SURVEY.ll(proj.lat, proj.lon)
        self.o = np.array([ox, oz])
        self.kx = SURVEY.mlon / proj.mlon
        p = self.rt.p
        self.A, self.D = p[:-1, [0, 2]], np.diff(p[:, [0, 2]], axis=0)
        self.LD = (self.D ** 2).sum(1)
        self.len = self.rt.s[-1]

    def near(self, x, z):
        """(s, signed lateral, track height) of the nearest route point."""
        q = np.array([x, z]) - self.o - self.A
        u = np.clip((q * self.D).sum(1) / self.LD, 0, 1)
        r = q - self.D * u[:, None]
        i = int((r ** 2).sum(1).argmin())
        lat = math.copysign(math.hypot(*r[i]), q[i, 1] * self.D[i, 0] - q[i, 0] * self.D[i, 1])
        p = self.rt.p
        return self.rt.s[i] + u[i] * (self.rt.s[i + 1] - self.rt.s[i]), lat, p[i, 1] + u[i] * (p[i + 1, 1] - p[i, 1])

    def at(self, s, lat=0.0, dy=0.0):
        p, h = self.rt.at(s)
        return p[0] - h[1] * lat + self.o[0], p[1] + dy, p[2] + h[0] * lat + self.o[1]

    def heading(self, s):
        return self.rt.at(s)[1]


class Lots:
    """1 m occupancy grid of the district; plots are taken greedily."""
    X0, Z0, X1, Z1 = 300, -330, 1830, 660

    def __init__(self):
        from PIL import Image, ImageDraw
        self.Image, self.ImageDraw = Image, ImageDraw
        self.im = Image.new('L', (self.X1 - self.X0, self.Z1 - self.Z0), 0)
        self.d = ImageDraw.Draw(self.im)

    def px(self, pts):
        return [(x - self.X0, z - self.Z0) for x, z in pts]

    def line(self, pts, w):
        q = self.px(pts)
        self.d.line(q, fill=255, width=int(round(w)), joint='curve')

    def fill(self, pts):
        self.d.polygon(self.px(pts), fill=255)

    def disc(self, x, z, r):
        x, z = x - self.X0, z - self.Z0
        self.d.ellipse([x - r, z - r, x + r, z + r], fill=255)

    def take(self, pts, slack=.03, commit=True):
        q = self.px(pts)
        x0, z0 = int(min(p[0] for p in q)) - 1, int(min(p[1] for p in q)) - 1
        x1, z1 = int(max(p[0] for p in q)) + 2, int(max(p[1] for p in q)) + 2
        if x0 < 0 or z0 < 0 or x1 > self.im.width or z1 > self.im.height:
            return False
        m = self.Image.new('L', (x1 - x0, z1 - z0), 0)
        self.ImageDraw.Draw(m).polygon([(a - x0, c - z0) for a, c in q], fill=1)
        M = np.asarray(m, bool)
        if (np.asarray(self.im.crop((x0, z0, x1, z1)))[M] > 0).mean() > slack:
            return False
        if commit:
            self.fill(pts)
        return True


STREETS = {'residential': 6.5, 'living_street': 6.5, 'service': 4, 'path': 3.5, 'footway': 3.5, 'unclassified': 11, 'tertiary': 11, 'secondary': 13, 'primary': 15}
CANALS = (246189129, 29546829, 29546858, 223184768)


def infill(osm, fr, s_bab):
    """Brick apartment blocks on the free plots along the real streets.
    Returns (OSM-like building ways, plots that front the track)."""
    g = SURVEY.g
    lots, ways = Lots(), []
    for e in osm:
        t = e.get('tags', {})
        if e['type'] != 'way' or not e.get('geometry'):
            continue
        q = [g(p) for p in e['geometry']]
        if not any(lots.X0 < x < lots.X1 and lots.Z0 < z < lots.Z1 for x, z in q):
            continue
        if any(n in t.get('name:en', '') for n in ('Aziz Al Basel', 'Masraf Abou')):
            continue  # the street the track itself runs on
        if t.get('highway') in STREETS:
            lots.line(q, STREETS[t['highway']])
            if t['highway'] in ('residential', 'living_street', 'unclassified', 'tertiary', 'secondary'):
                ways.append((e['id'], STREETS[t['highway']], q))
        elif e['id'] in CANALS:
            lots.line(q, 16)
        elif 'building' in t or t.get('leisure') == 'park':
            lots.fill(q)
    for x, z, r in ((905, 6, 27), (640, -100, 6)):  # mosque, second minaret
        lots.disc(x, z, r)
    s_plaza = fr.near(352, -24)[0]
    # corridor of the track itself
    ss = np.arange(0, s_plaza, 3.0)
    lots.line([fr.at(s)[0::2] for s in ss], 20)
    lots.line([fr.at(s)[0::2] for s in ss if s < s_bab - 6], 20.6)
    (bx, _, bz), bh = fr.at(s_bab), fr.heading(s_bab)
    w = lambda a, c: (bx + bh[0] * a - bh[1] * c, bz + bh[1] * a + bh[0] * c)
    lots.fill([w(-8, -36), w(8, -36), w(8, 36), w(-8, 36)])

    out, front, nid = [], [], [9_000_000_000]

    def add(pts, h, info=None):
        nid[0] += 1
        out.append(dict(type='way', id=nid[0], tags={'building': 'yes', 'height': f'{h:.1f}'},
                        geometry=[dict(zip(('lat', 'lon'), S(*p))) for p in list(pts) + [pts[0]]]))
        if info:
            front.append(dict(info, h=round(h, 1), id=nid[0]))

    def height(x, z, u, d=None):
        s, lat, y = fr.near(x, z)
        if s < s_bab - 4:
            return 13 + 14 * u if abs(lat) > 30 else 14 + 11 * u
        # the aqueduct looks north-west to the pyramids: low roofs on that side
        near_plaza = min(1, max(0, (x - 380) / 260))
        if lat > 0:  # north
            return (6.5 + 3 * u) if abs(lat) < 60 else (7.5 + 5 * u)
        return (7 + 3 * u) + near_plaza * ((3 + 5 * u) if abs(lat) > 26 else 1.5 * u) + (9 * u if abs(lat) > 70 and u > .8 else 0)

    # plots that front the street the hero runs on
    for side in (-1, 1):
        s, k = 3.0, 0
        while s < s_bab - 10:
            k += 1
            u, v = hash01(k * 17 + side), hash01(k * 31 + side * 7)
            wd, dp = 9.5 + 5.5 * u, 11 + 4 * v
            lat = side * (10.5 + .5 * v)
            done = False
            for dpt in (dp, 8.5):
                P = [fr.at(s, lat)[0::2], fr.at(s + wd, lat)[0::2], fr.at(s + wd, lat + side * dpt)[0::2], fr.at(s, lat + side * dpt)[0::2]]
                if lots.take(P):
                    h = height(*P[0], hash01(k * 53 + side))
                    add(P, h, dict(a=P[0], b=P[1], side=side, s=s + wd / 2, w=math.dist(P[0], P[1]), u=v))
                    s += wd + .25
                    done = True
                    break
            if not done:
                s += 2.0
    # the blocks behind and below, street by street
    for wid, sw, q in sorted(ways):
        for side in (-1, 1):
            for (ax, az), (bx_, bz_) in zip(q, q[1:]):
                L = math.dist((ax, az), (bx_, bz_))
                if L < 9:
                    continue
                ux, uz = (bx_ - ax) / L, (bz_ - az) / L
                nx, nz = -uz * side, ux * side
                t = 1.0
                while t < L - 7.5:
                    k = int(wid % 100000 * 7 + t * 13 + side)
                    u, v = hash01(k), hash01(k * 3 + 1)
                    wd = min(8.5 + 5.5 * u, L - t - .5)
                    x, z = ax + ux * (t + wd / 2), az + uz * (t + wd / 2)
                    d = abs(fr.near(x + nx * 9, z + nz * 9)[1])
                    if wd < 7.5 or d > 122:
                        t += 9
                        continue
                    o = sw / 2 + .8
                    for dp in (9.5 + 4.5 * v, 7.5):
                        P = [(ax + ux * a + nx * c, az + uz * a + nz * c) for a, c in ((t, o), (t + wd, o), (t + wd, o + dp), (t, o + dp))]
                        if min(p[0] for p in P) > 345 and lots.take(P):
                            add(P, height(x, z, hash01(k * 5 + 2)))
                            t += wd + .2
                            break
                    else:
                        t += 2.5
    return out, front


# -------------------------------------------------------------- street life
class Bag:
    """Parts given in survey coordinates, stored round one landmark origin."""

    def __init__(self, id, x, z, **k):
        self.x, self.z, self.parts = x, z, []
        self.lm = dict(id=id, name=k.pop('name', id.title()), at=S(x, z), label=False, keep_buildings=True, **k)

    def add(self, parts, x=0.0, z=0.0, y=0.0):
        self.parts += cp.move(parts, x - self.x, y, z - self.z)

    def out(self):
        return dict(self.lm, parts=self.parts)


SHOP = ('#FFB14A', '#FF9334', '#FFD07A', TURQ, '#FF9E3E', CRIM, '#FFC25A', GREEN)
TENT = (CRIM, '#E9DCC0', '#0F8A7C', GOLD, '#D8582E', LAPIS)


def facade(bag, fr, f):
    """Concrete frame, shops, awnings, balconies and washing on one plot."""
    (x0, z0), (x1, z1) = f['a'], f['b']
    L, h, k = f['w'], f['h'], int(f['id'] % 1000003)
    ux, uz = (x1 - x0) / L, (z1 - z0) / L
    c = fr.at(f['s'])
    nx, nz = uz, -ux
    if (c[0] - x0) * nx + (c[2] - z0) * nz < 0:
        nx, nz = -nx, -nz
    yaw = round(math.degrees(math.atan2(-uz, ux)), 1)
    o = []

    def put(t, out, y, w, hh, d, *a, **kw):
        o.append(cp.box(x0 + ux * t + nx * out, y, z0 + uz * t + nz * out, w, hh, d, *a, yaw=yaw, **kw))
        return o[-1]

    fl = 3.2
    nf = int((h - 4.4) / fl) + 1
    # exposed concrete frame between the bricks
    slab = put(L / 2, .1, 4.15, L, .34, .36, CEMENT, FLOOD, .2)
    if nf > 1:
        cp.row(slab, nf, [0, fl, 0])
    for t in (.25, L / 2, L - .25):
        put(t, .08, 0, .42, h, .3, CEMENT, FLOOD, .17)
    # shops
    n = max(1, int((L - 1) / 4.6))
    gap = (L - n * 3.6) / (n + 1)
    for i in range(n):
        t = gap + 1.8 + i * (3.6 + gap)
        c1 = SHOP[(k + i * 3) % 8]
        if (k + i) % 5 != 4:  # stall in front of the lit window the game draws
            put(t, .32, .15, 3.4, .85, .5, '#6B3A22', c1, .3)
            put(t - .6, .28, 1.0, .9, .5, .3, (GOLD, CRIM, GREEN)[(k + i) % 3], (GOLD, CRIM, GREEN)[(k + i) % 3], 1.0)
            put(t + .65, .28, 1.0, .9, .4, .3, (TURQ, AMBER, ROSE)[(k + i) % 3], (TURQ, AMBER, ROSE)[(k + i) % 3], 1.0)
        a = TENT[(k + i * 2) % 6]
        put(t, .75, 2.72, 3.7, .14, 1.35, a, a, .5)
        put(t, 1.42, 2.48, 3.7, .28, .08, GOLD if a != GOLD else CRIM, GOLD if a != GOLD else CRIM, 1.3)
    # balconies with washing, air conditioners
    for j in range(1, min(nf, 5)):
        r = hash01(k * 7 + j)
        t = L * (.28 if (k + j) % 2 else .72)
        y = 4.5 + (j - 1) * fl
        if r < .55:
            put(t, .6, y, 2.9, .95, 1.1, (CEMENT, '#1F7F78', '#B7472F', '#C9A063')[(k + j) % 4], FLOOD if (k + j) % 4 != 1 else TURQ, .24 if (k + j) % 4 != 1 else .09)
            if r < .33:
                for m in range(4):
                    cc = (CRIM, IVORY, TURQ, GOLD, ROSE)[(k + m + j) % 5]
                    put(t - 1.05 + m * .7, 1.22, y + .15, .52, .85 + .3 * (m % 2), .05, cc, cc, .55)
        elif r < .85:
            put(t, .3, y + .4, .85, .6, .5, '#C9CED4', COOL, .28)
    # unfinished top: columns of the next floor, reinforcing bars
    if k % 3 == 0:
        for t in (.4, L - .4):
            put(t, -.4, h, .4, 1.2, .4, CEMENT, FLOOD, .2)
    bag.add(o)


def roof_stuff(bag, x, z, h, k, big):
    r = hash01(k * 11)
    if r < .30:
        bag.add([cyl(0, h, 0, .75, 1.6, '#2E8C86', TURQ, .3, seg=7)], x, z)
    elif r < .62:
        bag.add(dish(0, h, 0, .8, -2.2 + r), x, z)
    if big and hash01(k * 19) < .16:
        a, b_ = ((CRIM, GOLD), (TURQ, GOLD), ('#E0D2B0', CRIM), (LAPIS, GOLD))[k % 4]
        bag.add(pigeon_loft(0, h, 0, 4.5 + 4 * hash01(k * 23), a, b_), x + 1.5, z + 1)
    elif big and hash01(k * 29) < .2:  # washing line
        cs = (CRIM, IVORY, TURQ, GOLD, ROSE)
        bag.add([beam((-3, h + 1.8, 0), (3, h + 1.8, 0), .06, CEMENT, FLOOD, .3)] + [box(-2.4 + i * 1.2, h + .9, 0, .8, .9, .05, cs[(k + i) % 5], cs[(k + i) % 5], .6) for i in range(5)], x, z)


def garland(bag, fr, s, k):
    """Ramadan bunting across the street, above the runner."""
    cs = (CRIM, TURQ, GOLD, GREEN, IVORY)
    y0, sag, half = 12.6, 2.7, 10.4
    P = []
    for i in range(9):
        t = i / 8 * 2 - 1
        P.append(fr.at(s, t * half, y0 - sag * (1 - t * t)))
    o = [beam(a, c, .09, IVORY, IVORY, .8) for a, c in zip(P, P[1:])]
    for i in range(1, 8):
        x, y, z = P[i]
        c = cs[(i + k) % 5]
        o.append(cyl(x, y - 1.15, z, .02, 1.1, c, c, 1.25, top=.5, seg=4))
    x, y, z = P[4]
    o += fanous(x, y - 1.75, z, .72, tint=((CRIM, TURQ), (TURQ, GOLD), (GREEN, CRIM))[k % 3] + (GOLD,))
    bag.add(o)


# ------------------------------------------------------------------- desert
SANDS = ('#A87A46', '#B08250', '#9E7040')


def sand_floor(fr, s0, s1, s2, s3):
    """Sand tiles west of the city; the paved stretches [s0, s1] and [s2, s3]
    keep a clear corridor."""
    out = Bag('sand', -500, 150)
    ss = [s for a, c in ((s0, s1), (s2, s3)) for s in np.arange(a, c + .1, 6.0)]
    T = np.array([fr.at(s)[0::2] for s in ss])
    lo = np.array([fr.at(s)[0::2] for s in np.arange(s0, fr.len + .1, 6.0)])

    def tile(x0, z0, x1, z1, depth):
        dx = np.maximum(np.maximum(x0 - T[:, 0], T[:, 0] - x1), 0)
        dz = np.maximum(np.maximum(z0 - T[:, 1], T[:, 1] - z1), 0)
        d = float(np.sqrt((dx * dx + dz * dz).min()))
        w = x1 - x0
        if d < 8.6:
            if w > 5:
                xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
                for a in ((x0, z0, xm, zm), (xm, z0, x1, zm), (x0, zm, xm, z1), (xm, zm, x1, z1)):
                    tile(*a, depth + 1)
            return
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        far = float(np.sqrt(((lo - (cx, cz)) ** 2).sum(1).min())) - w * .7
        h = .12 if far < 120 else (.5 if far < 380 else 1.6)
        out.add([box(0, -.4, 0, w, .4 + h, z1 - z0, SANDS[int(abs(cx // 70) + abs(cz // 70)) % 3], EMBER, .055)], cx, cz)

    for i in range(-11, 3):
        for j in range(-8, 9):
            x0, z0 = 336 + (i - 2) * 160 - 160, 60 + j * 160
            tile(x0, z0, x0 + 160, z0 + 160, 0)
    return out.out()


def dunes():
    out = Bag('dunes', -500, 150)
    spec = [  # x, z, rx, h, rz
        (-505, 175, 34, 9, 62), (-560, 320, 70, 13, 40), (-470, 395, 80, 11, 34), (-330, 372, 74, 9, 30), (-210, 420, 60, 8, 26), (-545, 60, 26, 7, 40),
        (190, -128, 46, 7, 20), (90, -112, 40, 6, 16), (-20, -120, 44, 6, 16), (120, 190, 40, 5, 18), (215, 235, 36, 6, 22), (60, 160, 26, 4, 14),
        (-700, 480, 120, 20, 50), (-1010, 560, 170, 28, 70), (-1150, 330, 90, 26, 120), (-1180, 60, 120, 30, 140), (-1040, -220, 130, 26, 90), (-1120, -480, 160, 34, 90),
        (-860, -640, 150, 26, 60), (-560, -760, 170, 28, 60), (-1500, -330, 260, 60, 150), (-1420, -760, 260, 62, 140), (-1560, 220, 220, 58, 200), (-1350, 760, 260, 56, 130),
        (-260, -800, 160, 24, 60), (-420, 640, 150, 20, 50), (-80, 720, 150, 18, 60)]
    for i, (x, z, rx, h, rz) in enumerate(spec):
        big = h > 15
        out.add([ball(0, -.3, 0, [rx, h, rz], SANDS[i % 3], EMBER, .10 if big else .075, seg=16, rings=4, half=True),
                 ball(rx * .42, -.3, rz * .3, [rx * .62, h * .66, rz * .7], SANDS[(i + 1) % 3], EMBER, .10 if big else .075, seg=14, rings=4, half=True)], x, z)
    return out.out()


RIM = [(-462, 330), (-446, 250), (-452, 160), (-440, 70), (-446, -20), (-428, -42), (-428, -112), (-392, -150), (-330, -190), (-250, -206), (-200, -230), (-176, -262),
       (-88, -262), (-84, -440), (-150, -600), (-420, -690), (-820, -670), (-1000, -430), (-1040, -120), (-1080, 200), (-1090, 490), (-840, 490), (-640, 450), (-520, 400)]
TOP = [(-552, 45), (-552, -120), (-470, -210), (-448, -306), (-206, -306), (-204, -556), (-430, -640), (-800, -620), (-940, -420), (-980, -120), (-1020, 200), (-1030, 445),
       (-860, 445), (-838, 372), (-836, 240), (-740, 190), (-620, 110)]


def inside(poly_, x, z):
    c = False
    for (ax, az), (bx, bz) in zip(poly_, poly_[1:] + poly_[:1]):
        if (az > z) != (bz > z) and x < (bx - ax) * (z - az) / (bz - az) + ax:
            c = not c
    return c


def ground(x, z):
    return PLATEAU if inside(TOP, x, z) else (TERRACE_Y if inside(RIM, x, z) else 0.0)


def plateau():
    """The limestone plateau: two rock terraces under the pyramids."""
    out = Bag('plateau', -600, -50)
    out.add([prism(RIM, -.5, TERRACE_Y, '#A67A46', EMBER, .12), prism(TOP, TERRACE_Y - .2, PLATEAU, '#B4884F', EMBER, .10)])
    for q, y, east in ((RIM, TERRACE_Y, -470), (TOP, PLATEAU, -840)):  # lit rims towards the track
        for p0, p1 in zip(q, q[1:] + q[:1]):
            if min(p0[0], p1[0]) >= east and max(p0[1], p1[1]) < 420 and min(p0[1], p1[1]) > -320:
                out.add([beam((p0[0], y + .1, p0[1]), (p1[0], y + .1, p1[1]), .3, AMBER, AMBER, .9)])
    return out.out()


def tombs(osm, fr):
    """Mastabas and rock-cut tombs on their OSM footprints."""
    out, skip = Bag('tombs', -250, -50), []
    for e in osm:
        t = e.get('tags', {})
        if 'building' not in t:
            continue
        for ring_ in citylib.rings_of(e):
            pts = [SURVEY.g(p) for p in ring_[:-1]]
            x, z = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            if x < 336 or t['building'] == 'ruins':
                skip.append(e['id'])
            if t['building'] not in ('ruins', 'yes') or x > 80 or x < -900 or (t['building'] == 'yes' and 'historic' not in t and x > -100):
                continue
            if t.get('historic') == 'tomb' or 'Pyramid' in t.get('name:en', '') or e['id'] in (4420396, 4420397, 4420398):
                continue
            area = abs(citylib.area2(pts)) / 2
            west = z < -300 and x < -440
            s, _, ty = fr.near(x, z)
            d = min(abs(fr.near(*p)[1]) for p in pts)
            u = hash01(e['id'])
            if area < (140 if west else 26) or (d < 13.5 and ty < 9):
                continue
            h = (5.0 + 3.0 * u) if z < -190 else (2.6 + 3.2 * u if area < 160 else 4 + 3 * u)
            if d < 16:
                h = min(h, ty - 2.5)
            base = min(ground(*p) for p in pts)
            fp = citylib.simplify([tuple(p) for p in pts], 1.2)
            if len(fp) < 3:
                continue
            col = ('#C29A62', '#B38A55', '#CFA76E', '#A87E4C')[e['id'] % 4]
            o = [prism(fp, base - .3, base + h, col, FLOOD if u > .25 else EMBER, .2 + .16 * hash01(e['id'] + 3), top=.95)]
            if d < 95 and area > 40:  # lit doorway towards the track, gold cornice on some
                cx, _, cz = fr.at(s)
                best = max(zip(fp, fp[1:] + fp[:1]), key=lambda q: math.dist(*q) * max(0, ((cx - (q[0][0] + q[1][0]) / 2) * abs(q[1][1] - q[0][1]) + 0) or 0) + math.dist(*q))
                (ax, az), (bx, bz) = min(((p, q) for p, q in zip(fp, fp[1:] + fp[:1]) if math.dist(p, q) > 3.5), default=best,
                                         key=lambda q: math.dist(((q[0][0] + q[1][0]) / 2, (q[0][1] + q[1][1]) / 2), (cx, cz)))
                L = math.dist((ax, az), (bx, bz)) + 1e-6
                yaw = round(math.degrees(math.atan2(-(bz - az) / L, (bx - ax) / L)), 1)
                mx, mz = (ax + bx) / 2 * .985 + x * .015, (az + bz) / 2 * .985 + z * .015
                c = (AMBER, TURQ, GOLD, CRIM)[e['id'] % 4]
                o += [box(mx, base, mz, 1.7, min(2.6, h * .7), .7, DARK, c, 1.5, yaw=yaw), box(mx, base + min(2.6, h * .7), mz, 2.6, .4, .9, '#D9B67C', FLOOD, .6, yaw=yaw)]
                if u > .6:
                    o.append(prism(fp, base + h, base + h + .22, GOLD if u > .8 else AMBER, GOLD if u > .8 else AMBER, .75, top=.99))
            out.add(o)
    return out.out(), skip


def causeway_lights(fr, s0, s1, step, id, lat=8.0):
    """Fire bowls on slim posts outside the parapet."""
    out = Bag(id, *fr.at((s0 + s1) / 2)[0::2])
    for i, s in enumerate(np.arange(s0, s1, step)):
        for sd in (-1, 1):
            x, y, z = fr.at(s, sd * lat)
            out.add([cyl(0, y - 1.2, 0, .22, 2.6, '#7A4A2C', AMBER, .5, seg=5), cyl(0, y + 1.4, 0, .3, .5, GOLD, GOLD, 1.0, top=.85, seg=8), cyl(0, y + 1.8, 0, .6, 1.5, EMBER, AMBER, 2.3, top=.05, seg=6)], x, z)
    return out.out()


def avenue(fr, s0, s1):
    """Obelisks and jackals along the last climb."""
    out = Bag('avenue', *fr.at((s0 + s1) / 2)[0::2])
    for i, s in enumerate(np.arange(s0, s1, 21.0)):
        h = fr.heading(s)
        for sd in (-1, 1):
            x, y, z = fr.at(s, sd * 10.2)
            out.add([box(0, 0, 0, 4.4, y - .2, 4.4, '#B48A52', FLOOD, .3, yaw=round(math.degrees(math.atan2(h[0], h[1])), 1)), box(0, y - .2, 0, 5.0, .5, 5.0, GOLD, GOLD, 1.2, yaw=round(math.degrees(math.atan2(h[0], h[1])), 1))], x, z)
            if i % 2 == 0:
                out.add([box(0, y + .3, 0, 2.0, 13.5, 2.0, '#B06A50', '#FF8A5C', .42, top=.62), box(0, y + 13.8, 0, 1.25, 1.7, 1.25, GOLD, GOLD, 2.5, top=.03), box(0, y + .3, 0, 2.7, .9, 2.7, STONE, FLOOD, .5)], x, z)
                for zz in range(5):  # light the glyph column on all sides
                    w_ = 2.0 * (1 - .38 * (zz * 2.4 + 2.2) / 13.5) + .1
                    c = (TURQ, GOLD, ROSE)[(zz + i) % 3]
                    out.add([box(0, y + 1.8 + zz * 2.4, 0, w_, .28, w_, c, c, 1.9), box(0, y + 2.5 + zz * 2.4, 0, w_, 1.0, .5, c, c, 1.6), box(0, y + 2.5 + zz * 2.4, 0, .5, 1.0, w_, c, c, 1.6)], x, z)
            else:
                k = 1.0
                out.add(anubis_yaw(0, y + .3, 0, 4.4, h), x, z)
    return out.out()


def anubis_yaw(x, y, z, size, h):
    """Jackal looking back at the runner (against heading h)."""
    c, s = -h[1], -h[0]
    o = []
    for p in cp.anubis(0, 0, 0, size):
        q = dict(p)
        a, yy, d = p['pos']
        q['pos'] = [cp._r(x + a * c + d * s), cp._r(y + yy), cp._r(z - a * s + d * c)]
        q['yaw'] = round(math.degrees(math.atan2(s, c)), 1)
        o.append(q)
    return o


def caravan():
    out = Bag('gemal', -462, 120)
    for i in range(6):
        z, x = 40 + i * 24, -458 - 3 * math.sin(i)
        # walking south along the rim: turn the +x model to +z
        o = []
        for p in cp.camel(0, 0, 2.3, 0, (CRIM, TURQ, GOLD, LAPIS, ROSE, GREEN)[i]):
            q = dict(p)
            for k in ('pos', 'from', 'to'):
                if k in q:
                    q[k] = [-q[k][2], q[k][1], q[k][0]]
            if 'size' in q:
                q['size'] = q['size'][::-1]
            if 'radii' in q:
                q['radii'] = q['radii'][::-1]
            o.append(q)
        out.add(o, x, z, TERRACE_Y)
    return out.out()


def lasers():
    """Beams of the sound-and-light show, from the real theatre terrace."""
    out = Bag('lasers', 200, 80)
    for (x, z, y), (a, b_, h), c in (((186, 116, 5), (-662, -77, 148), TURQ), ((222, 108, 5), (-326.5, -431, 160), GOLD), ((166, 120, 14), (-900.5, 310, 76), CRIM)):
        out.add([beam((x, y, z), (a, h, b_), .42, c, c, 1.25), box(x, 0, z, 2.4, y, 2.4, DARK, c, .5), box(x, y - .3, z, 3, 1.0, 3, c, c, 2.0)])
    return out.out()


# -------------------------------------------------------------------- hooks
WATER = [(1667, 501)]
_build_route = citylib.build_route


def ribbon(q, w):
    """Closed polygon of width w round a polyline."""
    n = []
    for i in range(len(q)):
        (x0, z0), (x1, z1) = q[max(0, i - 1)], q[min(len(q) - 1, i + 1)]
        L = math.hypot(x1 - x0, z1 - z0) + 1e-9
        n.append((-(z1 - z0) / L * w / 2, (x1 - x0) / L * w / 2))
    a = [(x + dx, z + dz) for (x, z), (dx, dz) in zip(q, n)]
    c = [(x - dx, z - dz) for (x, z), (dx, dz) in zip(q, n)]
    return a + c[::-1] + a[:1]


def way(i, pts, **tags):
    return dict(type='way', id=9_100_000_000 + i, tags=tags, geometry=[dict(zip(('lat', 'lon'), S(*p))) for p in pts])


def _route_then_dress(city, osm, proj):
    wps, rng = _build_route(city, osm, proj)
    fr = Frame(wps, proj)
    s_bab = fr.near(1192, -54)[0]
    s_ground = next(w['s'] for w in wps if w['s'] > rng[3][0] + 60 and w['y'] < .05)

    # ---- canals (OSM centre lines) become water; the far-city ring would put
    # office blocks round the pyramids, so the desert edge is declared water
    # too: hidden under the sand and cancelled on the map by its mirror image
    add = []
    for e in osm:
        if e['id'] in CANALS and e['type'] == 'way':
            q = [p for p in (SURVEY.g(p) for p in e['geometry']) if p[1] < 1000]
            if len(q) > 1:
                add.append(way(len(add), ribbon(q, 9.0), natural='water', name='Tereet El-Mansureya'))
    xs, zs = [w['x'] + fr.o[0] for w in wps], [w['z'] + fr.o[1] for w in wps]
    x0, z0, z1 = min(xs) - 425, min(zs) - 425, max(zs) + 425
    rim = [(x0, z0), (300, z0), (300, z0 + 45), (x0 + 45, z0 + 45), (x0 + 45, z1 - 45), (300, z1 - 45), (300, z1), (x0, z1), (x0, z0)]
    add += [way(50, rim, natural='water'), way(51, rim[::-1], natural='water')]
    osm += add

    blocks, front = infill(osm, fr, s_bab)
    osm += blocks
    graves, skip = tombs(osm, fr)
    city['skip_buildings'] = sorted(set(city['skip_buildings']) | set(skip))

    # ---- dressing
    lms = [l for l in city['landmarks'] if not l.get('auto')]
    mid = fr.at(rng[1][0])
    shops = [Bag('dakakin', *mid[0::2]), Bag('souk', *mid[0::2])]
    for f in front:
        facade(shops[0 if f['s'] < rng[1][0] else 1], fr, f)
    roofs, n = Bag('sotooh', 760, -40), 0
    for e in blocks:
        q = [SURVEY.g(p) for p in e['geometry'][:-1]]
        x, z = sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4
        s, lat, y = fr.near(x, z)
        h = float(e['tags']['height'])
        if s > s_bab and 12 < abs(lat) < 78 and h < y + 4:
            roof_stuff(roofs, x, z, h, e['id'] % 100003, abs(lat) > 17)
        elif s < s_bab and abs(lat) < 30 and hash01(e['id']) < .3:
            roof_stuff(roofs, x, z, h, e['id'] % 100003, True)
    zeina = Bag('zeina', *mid[0::2])
    for k, s in enumerate(np.arange(rng[0][0] + 118, s_bab - 30, 46.0)):
        garland(zeina, fr, float(s), k)
    trees = Bag('nakhl', 300, 60)
    k = 0
    for a, c, step, lats in ((20, rng[0][1] - 60, 30, (25.5,)), (s_ground + 10, rng[4][0] - 70, 27, (-15.5, 15.5)), (rng[6][0] + 8, rng[6][1] - 10, 34, (-17, 17))):
        for s in np.arange(a, c, step):
            for lat in lats:
                k += 1
                x, y, z = fr.at(float(s) + 5 * hash01(k), lat + 2.5 * hash01(k * 3))
                trees.add(palm(0, 0, 8.5 + 4.5 * hash01(k * 7), 6.28 * hash01(k * 5)), x, z)
    s_top = fr.near(-116, 14)[0]
    lms += [dict(l, auto=True) for l in (
        shops[0].out(), shops[1].out(), roofs.out(), zeina.out(), trees.out(), graves, sand_floor(fr, s_ground - 8, rng[4][0] + 26, rng[5][1] - 40, rng[7][0] + 24), dunes(), plateau(),
        causeway_lights(fr, s_top + 48, rng[4][1] - 30, 22, 'fire1'), causeway_lights(fr, s_ground - 6, rng[4][0] - 80, 26, 'fire2', 12.6), avenue(fr, fr.len - 128, fr.len - 8), caravan(), lasers())]
    city['landmarks'] = lms
    print(f'  infill: {len(blocks)} blocks, {len(front)} on the street; ' + ', '.join(
        f'{l["id"]} {sum(1 for _ in citylib.expand(l["parts"]))}' for l in lms))
    return wps, rng


citylib.build_route = _route_then_dress

# --------------------------------------------------------------------- city
bx, bz = TERRACE[0] + _d[0] * 150 - _d[1] * 7, TERRACE[1] + _d[1] * 150 + _d[0] * 7  # berth of the solar barque
CITY = dict(
    id='cairo', name='Cairo', country='Egypt',
    subtitle='Nazlet El-Semman → Abu El-Hol → Akhet',
    blurb='Sprint over the brick roofs of Giza, past the Sphinx and up a pharaoh\'s causeway into the sunset between the pyramids.',
    origin=ORIGIN, bbox=BBOX, query=QUERY,
    accent=TURQ, palette=[TURQ, GOLD, CRIM, AMBER, LAPIS, GREEN],
    seed=11, skyline_min=80, legs=LEGS,
    finale=dict(name='Akhet', callout='AKHET IGNITED!', hud_title='HORIZON IGNITED', colors=[GOLD, TURQ, CRIM, AMBER, IVORY, LAPIS]),
    skip_buildings=[],
    tree_clear=[(S(0, 0), 330), (S(-330, 0), 420), (S(-900, 200), 400)],
    landmarks=[
        dict(id='bab', name='Bab El-Ahram', along=S(1192, -54), yaw=180, parts=bab()),
        dict(id='mosque', name='Gami El-Semman', at=S(905, 6), yaw=0, parts=mosque()),
        dict(id='minaret', name='Minaret', at=S(640, -100), label=False, parts=minaret(0, 0, 34, 1.8, TURQ)),
        dict(id='felucca', name='Feluccas', at=S(676, -40), label=False, keep_buildings=True,
             parts=felucca(-6.5, -62) + felucca(4.5, 34, .9, '#FFD9A0') + felucca(-4.6, -34, .8, '#FFB9A0') + felucca(9, 62, 1.0)),
        dict(id='sphinx', name='Abu El-Hol · Great Sphinx', at=S(-10, 2), yaw=90, scale=1.3, parts=sphinx()),
        dict(id='pylon', name='Valley Temple of Khafre', along=S(84, 64), yaw=180, parts=pylon_gate()),
        dict(id='hypostyle', name='Granite Hall', along=S(56, 57), yaw=180, label=False, keep_buildings=True, parts=hypostyle()),
        dict(id='sphinxtemple', name='Sphinx Temple', at=S(66, 4), label=False, parts=ruin_temple(43, 42, 3, 3.2)),
        dict(id='khafre', name='Pyramid of Khafre', at=S(-662, -77), y=PLATEAU, parts=khafre()),
        dict(id='khufu', name='Great Pyramid of Khufu', at=S(-326.5, -431), y=PLATEAU, parts=khufu()),
        dict(id='menkaure', name='Pyramid of Menkaure', at=S(-900.5, 310), y=PLATEAU, parts=menkaure()),
        dict(id='queens1', name='Queens of Khufu', at=S(-134, -340), y=TERRACE_Y, label=False, parts=queens([(0, -57), (0, 0), (-1, 54)], 46, 30, AMBER)),
        dict(id='queens3', name='Queens of Menkaure', at=S(-943, 409), y=PLATEAU, label=False, parts=queens([(46, 0), (0, 0), (-46, 0)], 34, 25, ROSE)),
        dict(id='mortuary', name='Temple of Khafre', at=S(-490, -77), y=TERRACE_Y, label=False, parts=ruin_temple(106, 44, 5, 6.5, columns=9)),
        dict(id='gallery', name='Star Gallery', along=S(-141, 7.7), on_deck=True, yaw=180, label=False, parts=star_gallery()),
        dict(id='khentkawes', name='Tomb of Khentkawes', at=S(-206, 213), yaw=-5, parts=khentkawes()),
        dict(id='menkaure_valley', name='Valley Temple of Menkaure', at=S(-119, 313), label=False, parts=ruin_temple(50, 48, 9, 5.5)),
        dict(id='sungate', name='Gate of Ra', along=S(-212, 262), yaw=180, parts=sun_gate()),
        dict(id='barque', name='Barque of Ra', at=S(bx, bz), y=12.5, scale=1.25, yaw=round(math.degrees(math.atan2(-_d[0], -_d[1])), 1), label=False, parts=solar_barque()),
        dict(id='crow', name='Wall of the Crow', at=S(231, 354.5), yaw=6.5, label=False,
             parts=[box(-54, 0, 0, 76, 10, 10, '#B88C54', FLOOD, .24, top=.96), box(46, 0, 0, 92, 9, 10, '#A97E4A', FLOOD, .2, top=.96), box(-8, 7, 0, 18, 3, 10, '#C49A60', FLOOD, .4), box(-8, 0, 0, 14, 6.6, 1, DARK, AMBER, .9)]),
        dict(id='tents', name='Tents', at=S(232, -72), label=False, keep_buildings=True,
             parts=tent(-26, 2, 5.5, 6.5, CRIM, IVORY) + tent(-10, -9, 6.5, 7.5, TURQ, CRIM) + tent(8, 0, 5.2, 6.2, GOLD, LAPIS) + tent(24, -10, 6, 7, CRIM, GOLD)),
        dict(id='camp', name='Desert Camp', at=S(-366, 306), scale=1.45, label=False, keep_buildings=True,  # dead ahead on the camel trail
             parts=tent(-34, 4, 8.5, 10, TURQ, GOLD) + tent(-9, 0, 10, 13, CRIM, IVORY) + tent(17, 3, 8.5, 10, GOLD, CRIM)
             + [cyl(4, 0, -16, 1.6, .7, '#7A4A2C', AMBER, .8, seg=8), cyl(4, .6, -16, 1.3, 3.8, EMBER, AMBER, 2.4, top=.05, seg=7)]),
    ],
    vehicles=[
        dict(type='TukTuk', size=[1.5, 1.98, 2.9], weight=4, parts=tuktuk()),
        dict(type='TukTukRed', size=[1.5, 1.98, 2.9], weight=3, parts=tuktuk('#C82F3E', GOLD)),
        dict(type='Microbus', size=[1.85, 2.5, 4.8], weight=3, parts=microbus()),
        dict(type='TaxiAbyadAswad', size=[1.75, 1.75, 4.3], weight=3, parts=taxi()),
        dict(type='MarketCart', size=[1.6, 1.9, 3.1], weight=2, parts=market_cart()),
    ],
    carriage=dict(type='TramMasr', length=14.0, height=3.2, parts=tram()),
    roller=dict(name='COLUMN DRUM', radius=1.2, parts=column_drum()),
    swinger=dict(name='FANOUS', radius=1.5, parts=big_fanous()),
    signs=['YALLA YALLA!', 'KOSHARI', 'AHWA', 'EL-AHRAM', 'SHAI BIL NAANA', 'FUUL · TAAMEYA', 'NAZLET SEMMAN', 'HABIBI', 'KHAN EL-HARAM', 'ASEER ASAB', 'EL-GIZA', 'MASR',
           'BARDEES 24', 'NEFER NEFER', 'AHLAN WA SAHLAN', 'MUMMY?'],
    road_signs=[
        dict(s=110, title='EL-GIZA', sub=['↑ El-Ahram', '→ Midan El-Giza']),
        dict(at=S(1420, -52), title='EL-AHRAM', sub=['↑ Abu El-Hol', '← Nazlet El-Batran']),
        dict(at=S(200, 30), title='ABU EL-HOL', sub=['↑ Khafre', '→ Khufu', '← Menkaure']),
    ],
    theme=dict(
        deck='stone_arch', facade=dict(tower='#C08A5C', mid='#B9714A', low='#AF6040'), facade_style=dict(low='classic', mid='classic', tower='classic'),
        window='#FFC070', tree='#3E7A3E', sign_spacing=8, ped_rails=False,
        look=dict(zenith='#04122A', middle='#0B4A5E', horizon='#C44C24', glow='#FF7E2E', glow_power=.75, orb='#FFA646', orb_size=.07, orb_height=.165,
                  stars=1.0, clouds=.16, cloud_lit='#C8603E', cloud_dark='#0E2A3C', key='#FFD2A0', key_power=1.2, ambient=[1.12, .98, .92],
                  neon=[TURQ, GOLD, CRIM], lamp='#FFB65C', trim=.28, media=.03, wetness=.015, haze=.3, saturation=1.1, weather='dust')),
)

if __name__ == '__main__':
    citylib.run(CITY, __file__)

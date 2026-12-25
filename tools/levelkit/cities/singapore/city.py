"""Singapore, the garden city: Telok Ayer shophouses -> bank towers ->
the bay (sea-lion fountain, durian domes, observation wheel) -> through the
double-helix footbridge -> between the legs of the three towers that carry a
ship -> around the tallest supertree -> a terrace facing the glass domes.

Coordinates below are metres in a plan frame read from the OSM extract
(x = east, z = south, zero at 1.2815 N 103.8446 E); LL() turns them into
lat/lon. Map data (c) OpenStreetMap contributors, ODbL.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citylib  # noqa: E402
from parts import *  # noqa: E402,F403
from parts import _p  # noqa: E402

REF = citylib.Proj(1.2815, 103.8446)
START = (305, 155)


def LL(x, z):
    return (round(REF.lat - z / REF.mlat, 7), round(REF.lon + x / REF.mlon, 7))


ORIGIN = LL(*START)
W = lambda x, z: (x - START[0], z - START[1])  # plan frame -> level frame

# ------------------------------------------------------------------- places
SKYPARK = [(1823, -378), (1827, -394), (1830, -400), (1834, -405), (1837, -407), (1840, -407), (1843, -406), (1847, -404), (1849, -400),
           (1851, -395), (1852, -386), (1854, -373), (1851, -352), (1847, -329), (1841, -307), (1835, -284), (1825, -256), (1811, -224),
           (1796, -193), (1774, -157), (1759, -132), (1724, -88), (1709, -92), (1700, -101), (1694, -112), (1711, -132), (1734, -165),
           (1739, -172), (1751, -191), (1769, -226), (1783, -257), (1790, -274), (1797, -292), (1808, -327), (1816, -356)]
FULLERTON = [(903, -533), (907, -547), (922, -573), (934, -589), (952, -588), (961, -579), (964, -555), (978, -549), (982, -533), (978, -510),
             (969, -510), (963, -505), (961, -474), (955, -464), (935, -460), (924, -477), (903, -516)]
# supertrees: x, z, height, canopy radius (positions and heights from OSM)
GROVE = [(2152, -49, 50, 15.5, 3.0), (2129, -9, 42, 13, 2.3), (2177, -92, 39, 12.5, 2.2), (2114, -89, 34, 11.5, 2.0), (2100, -55, 33, 11, 2.0),
         (2121, 21, 36, 11.5, 2.0), (2195, -56, 36, 11, 2.0), (2173, -18, 31, 10, 1.8), (2141, -104, 33, 11, 1.9), (2205, -28, 27, 9, 1.7),
         (2212, -77, 30, 9.5, 1.8), (2206, -111, 34, 10.5, 1.8)]
CLUSTERS = [(2108, -322, 26, 9, 1.7), (2085, -318, 26, 9, 1.7), (2112, -299, 30, 10, 1.8)]
CROWNS = [(EMERALD, VIOLET), (MAGENTA, EMERALD), (CYAN, VIOLET), (ORANGE, MAGENTA), (EMERALD, CYAN), (VIOLET, PINK)]

HEIGHTS = {'UOB Plaza Tower 1': 245, 'UOB Plaza Tower 2': 162, 'Republic Plaza': 245, 'One Raffles Place Tower 1': 245, 'AIA Tower': 140, 'Prudential Tower': 133,
           'Hitachi Tower': 170, 'OUE Tower': 120, 'Marina Bay Tower': 245, 'Asia Square Tower 1': 229, 'Asia Square Tower 2': 221, 'Fraser Tower': 235,
           'Hong Leong Building': 192, 'Samsung Hub': 152, 'CapitaGreen': 242, 'GSH Plaza': 118, 'Bank of Singapore Centre': 107, 'HSBC': 84, 'Maybank Tower': 90,
           'Manulife Tower': 110, 'Six Battery Road': 180, 'CIMB Plaza': 90, 'The Arcade': 88, 'Tung Centre': 118, 'OCBC Centre': 198, 'Chevron House': 152,
           'CapitaSky': 129, 'Guoco Tower': 245, 'Far East Finance Building': 100, 'IOI Central Boulevard Towers': 120}


def height_guess(t, area, u, x, z):
    px, pz = x + START[0], z + START[1]
    if 560 < px < 1010 and -480 < pz < 330:
        return 62 + u * 120 if area > 700 else 22 + u * 34
    if px > 1250:
        return 12 + u * 9
    return 14 + u * 20 if area > 700 else 9 + u * 5


# ----------------------------------------------------- vehicles and carriage
def wheels(xs, zs, rad, w=.24, rim=COOL):
    o = []
    for x in xs:
        for z in zs:
            s = 1 if x > 0 else -1
            o += [ball(x, rad, z, [w * .6, rad, rad], '#0B0C12', '#2A2C3A', .3, seg=8, rings=5), ball(x + s * w * .5, rad, z, [.05, rad * .55, rad * .55], '#8A93A6', rim, .7, seg=7, rings=4)]
    return o


def lamps(x, y, zf, zb, w=.3):
    return [p for s in (-1, 1) for p in (box(s * x, y, zf, w, .16, .1, PEARL, '#F4FAFF', 3.0), box(s * x, y + .05, zb, w, .15, .1, RED, RED, 3.0))]


def taxi(name, body, glow, weight):
    P = [box(0, .3, 0, 1.84, .56, 4.7, body, glow, .62), box(0, .82, -.25, 1.7, .56, 2.7, '#16202E', '#6FA8D8', .5, top=.82), box(0, 1.36, -.25, 1.42, .1, 2.1, body, glow, .75),
         box(0, .5, 0, 1.88, .1, 4.5, PEARL, PEARL, .8), box(0, 1.46, -.2, .95, .24, .3, WARM, WARM, 2.6), box(0, 1.5, -.2, .5, .15, .34, EMERALD, EMERALD, 2.8),
         box(0, .42, -2.36, .55, .14, .04, PEARL, WARM, 1.2), box(0, .34, 2.34, 1.2, .16, .08, '#2A2F3A', COOL, .5)]
    return dict(type=name, size=[1.9, 1.7, 4.8], weight=weight, parts=P + lamps(.68, .6, 2.35, -2.36) + wheels((-.82, .82), (1.5, -1.45), .33))


def double_decker():
    """Leafy-green double-deck bus with a wrap of light."""
    G, L = '#1C8F4E', EMERALD
    P = [box(0, .35, 0, 2.5, 3.75, 9.8, G, L, .34), box(0, 1.35, .3, 2.56, .85, 8.4, '#20303A', WARM, 1.0), box(0, 2.72, 0, 2.56, .88, 9.0, '#20303A', WARM, 1.05),
         box(0, 4.05, 0, 2.3, .15, 9.5, PEARL, PEARL, .7), box(0, 2.3, 0, 2.58, .16, 9.82, ORANGE, ORANGE, 1.7), box(0, .42, 0, 2.58, .1, 9.84, VIOLET, VIOLET, 1.9),
         box(0, 1.05, 4.9, 2.2, 1.15, .1, '#20303A', COOL, .7), box(0, 2.7, 4.9, 2.3, .95, .1, '#20303A', COOL, .7), box(0, 2.32, 4.95, 1.7, .3, .08, NIGHT, ORANGE, 2.4),
         box(0, 1.35, -4.9, 1.9, .8, .1, '#20303A', WARM, 1.0), box(0, 2.72, -4.9, 2.1, .85, .1, '#20303A', WARM, 1.1), box(0, 3.62, -4.93, 1.0, .28, .06, NIGHT, ORANGE, 2.3)]
    P += [row(box(s * 1.285, 1.3, -3.7, .06, 2.4, .14, G, L, .4), 6, [0, 0, 1.5]) for s in (-1, 1)]
    return dict(type='DoubleDecker', size=[2.5, 4.2, 9.9], weight=3, parts=P + lamps(1.0, .62, 4.93, -4.93, .36) + wheels((-1.12, 1.12), (3.2, -2.7), .5, .3))


def pod():
    """Autonomous shuttle: a glass capsule on hidden wheels."""
    P = [cyl(0, .26, 0, .98, .55, PEARL, COOL, .55, seg=16, stretch=[1, 1.92]), ball(0, 1.25, 0, [1.02, 1.08, 1.98], PEARL, COOL, .42, seg=14, rings=8), ball(0, 1.42, 0, [1.05, .56, 1.9], '#1B2A3A', CYAN, .6, seg=14, rings=6),
         box(0, 2.22, -.1, .5, .2, .5, NIGHT, VIOLET, 2.6, top=.7), box(0, .6, 1.78, .95, .12, .2, EMERALD, EMERALD, 3.0), box(0, .6, -1.78, .95, .12, .2, RED, RED, 3.0)]
    for s in (-1, 1):
        P += [box(s * .97, .5, 0, .08, .08, 1.9, EMERALD, EMERALD, 2.4), ball(s * .3, 1.35, .4, [.18, .3, .18], '#2A3A52', WARM, .8, seg=6, rings=4)]
    return dict(type='AutoPod', size=[2.05, 2.4, 3.9], weight=4, parts=P + wheels((-.86, .86), (1.15, -1.15), .3))


def trishaw():
    """Decked-out trishaw: rider, canopy and far too many fairy lights."""
    P = [box(.45, .55, .1, .95, .3, 1.5, '#A81E28', RED, .7), box(.45, .85, -.55, .95, .7, .18, '#A81E28', RED, .8), box(.45, 1.95, -.05, 1.15, .12, 1.7, GOLD, GOLD, 1.0),
         box(.45, 1.82, .8, 1.15, .16, .1, PINK, PINK, 2.4), box(.45, 1.82, -.9, 1.15, .16, .1, CYAN, CYAN, 2.4),
         tube((1.0, .6, -.75), (1.0, 1.95, -.85), .07, GOLD, 1.8), tube((-.1, .6, -.75), (-.1, 1.95, -.85), .07, GOLD, 1.8), tube((1.0, .6, .75), (1.0, 1.95, .75), .07, GOLD, 1.8),
         beam((-.6, .35, .95), (-.6, 1.0, .1), .09, STEEL, COOL, .6), beam((-.6, .35, -.85), (-.6, 1.0, .1), .09, STEEL, COOL, .6), beam((-.6, 1.0, .1), (-.6, 1.25, .7), .08, STEEL, COOL, .6),
         box(-.6, 1.05, -.2, .36, .62, .3, TEAL, EMERALD, .8), ball(-.6, 1.86, -.1, .17, '#C98F6A', FLOOD, .6, seg=7, rings=4), cyl(-.6, 1.94, -.1, .38, .22, GOLD, GOLD, .9, top=.04, seg=9),
         beam((-.6, 1.5, -.05), (-.6, 1.25, .62), .12, '#C98F6A', FLOOD, .5), box(.45, .95, .1, .5, .5, .34, VIOLET, VIOLET, .6), ball(.45, 1.62, .1, .17, '#C98F6A', FLOOD, .6, seg=7, rings=4),
         box(-.1, .5, 1.25, 1.2, .12, .1, PEARL, '#F4FAFF', 2.6), box(-.1, .5, -1.2, 1.2, .12, .1, RED, RED, 3.0)]
    P += [ball(x, .35, z, [.07, .35, .35], '#0B0C12', c, .9, seg=9, rings=5) for x, z, c in ((-.6, .95, CYAN), (-.6, -.85, CYAN), (1.02, .0, PINK))]
    return dict(type='Trishaw', size=[1.8, 2.1, 2.7], weight=2, parts=P)


def light_rail():
    """Driverless light-rail car: white shell, emerald sweep, wide windows."""
    L, H = 14.0, 3.2
    P = [box(0, .55, 0, 2.72, 1.05, 13.4, PEARL, COOL, .36), box(0, 1.6, 0, 2.76, 1.02, 12.3, NIGHT, WARM, .78), box(0, 2.62, 0, 2.72, .42, 13.4, PEARL, COOL, .4),
         box(0, 3.0, 0, 2.6, .2, 13.0, '#7F8CA0'), box(0, .3, 0, 2.3, .3, 12.6, '#20242E', VIOLET, .5), box(0, 1.42, 0, 2.8, .14, 13.42, EMERALD, EMERALD, 2.1),
         box(0, .6, 0, 2.8, .1, 13.42, VIOLET, VIOLET, 1.8)]
    for s in (-1, 1):
        P += [box(0, .62, s * 6.78, 2.5, .95, .44, PEARL, COOL, .4, top=.94), box(0, 1.55, s * 6.74, 2.36, 1.1, .4, '#1C2A38', CYAN, .5, top=.9), box(0, 2.68, s * 6.72, 2.2, .3, .36, NIGHT, ORANGE, 2.2),
              box(0, 1.0, s * 7.0, 1.0, .12, .06, EMERALD, EMERALD, 2.6), row(box(s * 1.385, .7, -3.6, .06, 1.9, 1.7, '#C9D6E4', COOL, .5), 3, [0, 0, 3.6]),
              row(box(s * 1.41, 1.6, -4.02, .05, .85, .62, NIGHT, WARM, 1.0), 3, [0, 0, 3.6]), row(box(s * 1.41, 1.6, -3.18, .05, .85, .62, NIGHT, WARM, 1.0), 3, [0, 0, 3.6])]
        for z in (-4.6, 4.6):
            P += [box(s * .75, 0, z, .45, .62, 1.9, '#12141C', TEAL, .25)]
    for s in (-1, 1):
        c = ('#F4FAFF', RED)[s < 0]
        P += [box(q * .95, .95, s * 7.0, .34, .2, .06, c, c, 3.0) for q in (-1, 1)]
    return dict(type='LightRail', length=L, height=H, parts=P)


# ------------------------------------------------------------ moving hazards
def durian(R=1.15):
    """Rolling durian: a husk of blunt thorns with golden seams."""
    q = R * .8
    P = [ball(0, 0, 0, q, '#5E7F22', LIME, .32, seg=14, rings=9)]
    for lat, n in ((-68, 5), (-42, 9), (-14, 12), (14, 12), (42, 9), (68, 5)):
        a = math.radians(lat)
        y, rr = q * math.sin(a), q * math.cos(a)
        up = (R - q) * 1.15
        c, s = math.cos(a), math.sin(a)
        o = 15 if lat in (14, 42, -68) else 0
        P += [ring(beam((0, y * .92, -.1), (0, y + up * .55 * s, up * .55 * c), .34, '#8FB02E', LIME, .55), n, rr, a0=o, a1=360 + o),
              ring(beam((0, y + up * .45 * s, up * .45 * c), (0, y + up * 1.05 * s, up * 1.05 * c), .16, '#E9FF9A', '#E6FF6A', 1.5), n, rr, a0=o, a1=360 + o)]
    m = 14  # split seams showing the golden flesh
    for k in range(3):
        t = math.pi * k / 3 + .3
        pts = [(q * 1.02 * math.cos(b) * math.cos(t), q * 1.02 * math.sin(b), q * 1.02 * math.cos(b) * math.sin(t)) for b in (2 * math.pi * i / m for i in range(m + 1))]
        P += poly(pts, .13, GOLD, ORANGE, 2.2)
    return dict(name='DURIAN ROLL', radius=R, parts=P)


def seed_pod(R=1.35):
    """Glowing supertree seed: ember core inside a cage of violet petals."""
    P = [ball(0, -.05, 0, [.86, .98, .86], ORANGE, ORANGE, 2.0, seg=12, rings=8), torus(0, -.1, 0, .98, .1, GOLD, GOLD, 2.4, axis='y', seg=16),
         cyl(0, R - .34, 0, .34, .34, EMERALD, EMERALD, 1.6, top=.16, seg=8), cyl(0, R - .62, 0, .62, .3, VIOLET, VIOLET, 1.0, top=.32, seg=8)]
    prof = [(.45, .92), (.98, .5), (1.2, -.1), (1.02, -.72), (.5, -1.2)]
    for i, ((a, y), (b, y2)) in enumerate(zip(prof, prof[1:])):
        P += [ring(beam((0, y, a - 1), (0, y2, b - 1), .36 - .03 * i, '#7A35D8', grad((VIOLET, PURPLE, MAGENTA), i / 3), .95), 8, 1.0),
              ring(beam((0, y, a - .84), (0, y2, b - .84), .09, EMERALD, EMERALD, 2.2), 8, 1.0)]
    P += [ring(beam((0, -1.12, -.05), (0, -1.5, .3), .16, MAGENTA, MAGENTA, 1.8), 8, .42), ball(0, -1.28, 0, .3, EMERALD, EMERALD, 2.2, seg=7, rings=4)]
    return dict(name='SEED POD', radius=R, parts=P)


# ------------------------------------------------------------ route dressing
def bumboat():
    """River bumboat with painted eyes and a lantern-lit awning."""
    H = '#7A3A22'
    o = [_p('prism', H, HOT, .3, points=[[-2.0, -6.5], [2.0, -6.5], [2.4, 0], [1.9, 5], [0, 8], [-1.9, 5], [-2.4, 0]], y0=0, y1=1.6, top=1.12),
         _p('prism', RED, RED, 1.1, points=[[-2.2, -6.9], [2.2, -6.9], [2.6, 0], [2.0, 5.2], [0, 8.6], [-2.0, 5.2], [-2.6, 0]], y0=1.5, y1=1.8, top=1.02),
         box(0, 3.6, -1.2, 4.4, .25, 9.4, '#1F8F6A', EMERALD, .6), box(0, 1.8, -1.2, 3.4, .5, 8.6, DARK, AMBER, 1.3)]
    for s in (-1, 1):
        o += [row(box(s * 2.0, 1.7, -5.4, .14, 1.9, .14, H, FLOOD, .4), 5, [0, 0, 2.1]), row(ball(s * 2.1, 3.25, -5.0, [.3, .36, .3], RED, HOT, 2.0, seg=6, rings=4), 4, [0, 0, 2.4]),
              ball(s * 1.5, 1.25, 5.9, [.28, .42, .5], PEARL, PEARL, 1.6, seg=7, rings=4), ball(s * 1.68, 1.25, 6.1, [.2, .22, .26], NIGHT, seg=6, rings=3)]
    return o


def near_s(rt, x, z, a, b):
    """Route.project(), vectorised."""
    A, D = rt.p[:-1, [0, 2]], citylib.np.diff(rt.p[:, [0, 2]], axis=0)
    u = citylib.np.clip((([x, z] - A) * D).sum(1) / (D ** 2).sum(1), 0, 1)
    d = ((A + D * u[:, None] - [x, z]) ** 2).sum(1)
    s = rt.s[:-1] + u * citylib.np.diff(rt.s)
    d[(s < a) | (s > b)] = 1e18
    return float(s[d.argmin()])


def path_dressing(rt, rng):
    """Landmarks that follow the finished track. Returns (landmarks, OSM-like
    building stubs for the shophouse terraces)."""
    V = rt.p

    def frame(s):
        a, b = rt.at(s - 4)[0], rt.at(s + 4)[0]
        d = math.hypot(b[0] - a[0], b[2] - a[2])
        return rt.at(s)[0], ((b[0] - a[0]) / d, (b[2] - a[2]) / d)

    def at(s, lat, y):
        """Level-frame point: lat to the right, y above the track."""
        p, h = frame(s)
        return (p[0] - h[1] * lat, p[1] + y, p[2] + h[0] * lat)

    def group(gid, name, parts_of, s, **k):
        """Landmark anchored at route s holding parts given in the level frame."""
        c = rt.at(s)[0]
        ox, oz = round(c[0]), round(c[2])
        return dict(id=gid, name=name, at=LL(ox + START[0], oz + START[1]), label=False, keep_buildings=True, parts=moved(parts_of, -ox, 0, -oz), **k)

    def hit(x, z, a=0, b=None):
        q = W(x, z)
        return near_s(rt, q[0], q[1], a, b if b is not None else rt.s[-1])

    out, stubs = [], []
    rnd = random.Random(65)

    # ---- shophouse terraces along Telok Ayer Street
    end = rng[0][1] - 34
    st, sh = hit(327, 55, 0, end), hit(364, 4, 0, end)
    out += [dict(id='thian_hock_keng', name='Thian Hock Keng Temple', along=st, offset=(-14.8, 0), yaw=-90, parts=temple_hokkien()),
            dict(id='nagore_dargah', name='Nagore Dargah', along=sh, offset=(-12.6, 0), yaw=-90, parts=shrine_minarets()),
            dict(id='huat_gate', name='Lantern Gate', along=(st + sh) / 2 + 6, yaw=0, parts=paifang('HUAT AH'))]
    gaps = {-1: [(st - 32, st + 18), (sh - 10, sh + 10)], 1: []}
    walls = []
    FRONT = 11.0
    for side in (-1, 1):
        s, k = 8.0 + (side > 0) * 2, 3 if side > 0 else 0
        while s < end:
            w = 6.9 + rnd.random() * 1.2
            c = s + w / 2
            if any(a < c + w / 2 and c - w / 2 < b for a, b in gaps[side]):
                s += 1.5
                continue
            h = rnd.choice((8.6, 9.0, 10.8, 11.2, 11.6))
            p, hd = frame(c)
            f = at(c, side * FRONT, 0)
            n = (hd[1] * side, -hd[0] * side)  # towards the street
            yaw = math.degrees(math.atan2(n[0], n[1]))
            cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            for q in shophouse(w, h, k + (3 if side > 0 else 0)):
                q = dict(q)
                x, y, z = q['pos']
                q['pos'] = [r(f[0] + x * cy + z * sy), y, r(f[2] - x * sy + z * cy)]
                q['yaw'] = r(q.get('yaw', 0) + yaw, 1)
                if 'repeat' in q:
                    a = q['repeat']['step']
                    q['repeat'] = dict(n=q['repeat']['n'], step=[r(a[0] * cy, 3), 0, r(-a[0] * sy, 3)])
                walls.append((c, q))
            g = []
            for x, z in ((-w / 2, -.62), (w / 2, -.62), (w / 2, -9.6), (-w / 2, -9.6), (-w / 2, -.62)):
                a = LL(f[0] + x * cy + z * sy + START[0], f[2] - x * sy + z * cy + START[1])
                g.append(dict(lat=a[0], lon=a[1]))
            stubs.append(dict(type='way', id=91000000000 + len(stubs), tags=dict(building='yes', height=str(h + .2)), geometry=g))
            s += w + .05
            k += rnd.choice((1, 1, 2, 3))
    out.append(group('shophouses', 'Shophouses', [p for _, p in walls], end / 2))

    # ---- strings of lanterns above the street
    P = []
    s = 24.0
    i = 0
    while s < end - 10:
        if abs(s - (st + sh) / 2 - 6) > 9:
            a, b = at(s, -11, 10.6), at(s + 5 * (-1) ** i, 11, 10.6)
            pts = [tuple(a[q] + (b[q] - a[q]) * t - (1.3 * 4 * t * (1 - t) if q == 1 else 0) for q in range(3)) for t in (0, .2, .4, .6, .8, 1)]
            P += poly(pts, .06, STEEL, GOLD, .8)
            P += [ball(x, y - .5, z, [.56, .5, .56], (RED, ORANGE, RED, MAGENTA)[(i + j) % 4], (RED, ORANGE, RED, MAGENTA)[(i + j) % 4], 1.9, seg=6, rings=4) for j, (x, y, z) in enumerate(pts[1:-1])]
        s += 26
        i += 1
    out.append(group('lanterns', 'Lantern strings', P, end / 2))

    # ---- the lantern dragon that leaps through the bank district
    s0 = hit(700, -129, rng[1][0], rng[2][1])
    P, prev, n = [], None, 0
    hoops, span = 3, 15.0
    for q in range(hoops):
        sgn = 1 if q % 2 else -1
        for j in range(13):
            t = math.pi * j / 12
            pt = at(s0 + q * span + span * .8 * j / 12, sgn * 10.0 * math.cos(t), -1.6 + (13.2 + q * .6) * math.sin(t))
            if j:
                n += 1
                th = min(2.3, 1.1 + n * .06)
                P += [beam(prev, pt, th, '#C8202A', (RED, HOT)[n % 2], .85), beam((prev[0], prev[1] - th * .42, prev[2]), (pt[0], pt[1] - th * .42, pt[2]), th * .62, GOLD, GOLD, 1.3)]
                m = [(prev[v] + pt[v]) / 2 for v in range(3)]
                P.append(beam((m[0], m[1] + th * .4, m[2]), (m[0] - .3, m[1] + th * .4 + 1.5, m[2]), .55, GOLD, ORANGE, 2.0))
            prev = pt
    sN = s0 + hoops * span + 1
    neck = [at(sN, 9.6, -1), at(sN + 2.5, 10.2, 5), at(sN + 3, 9.8, 10), at(sN + .5, 8.0, 13.6), at(sN - 3.5, 5.4, 14.4)]
    for a, b in zip(neck, neck[1:]):
        P += [beam(a, b, 2.4, '#C8202A', RED, .85), beam((a[0], a[1] - .9, a[2]), (b[0], b[1] - .9, b[2]), 1.5, GOLD, GOLD, 1.3)]
    H = lambda ds, l, y: at(sN - 5.2 + ds, 4.4 + l, 14.0 + y)  # head frame: -ds = towards the runner
    P += [ball(*H(0, 0, 0), [2.0, 1.7, 2.0], '#C8202A', RED, .95, seg=10, rings=6), beam(H(-.6, 0, .1), H(-4.0, 0, -.6), 1.9, '#C8202A', HOT, 1.0), beam(H(-.4, 0, -1.4), H(-3.4, 0, -2.2), 1.2, GOLD, GOLD, 1.1),
          beam(H(-1.2, 0, -.9), H(-3.4, 0, -1.4), 1.0, ORANGE, ORANGE, 2.6), ball(*H(-6.2, 0, -1.6), 1.15, WARM, '#FFF0C0', 2.4, seg=10, rings=6)]
    for q in (-1, 1):
        P += [ball(*H(-1.5, q * 1.05, 1.15), .52, PEARL, EMERALD, 2.8, seg=7, rings=4), beam(H(.4, q * .9, 1.2), H(2.2, q * 1.9, 3.2), .5, GOLD, GOLD, 1.8), beam(H(2.2, q * 1.9, 3.2), H(4.0, q * 1.7, 4.4), .32, GOLD, GOLD, 2.0),
              beam(H(-3.8, q * .8, -.2), H(-4.6, q * 3.0, .9), .2, GOLD, GOLD, 2.2), beam(H(-4.6, q * 3.0, .9), H(-2.8, q * 4.6, 1.8), .16, GOLD, GOLD, 2.2),
              box(*H(-3.9, q * .5, .3), .5, .5, .5, GOLD, GOLD, 1.8), beam(H(0, q * 1.7, -.2), H(1.8, q * 3.0, .5), .7, ORANGE, ORANGE, 1.4), beam(H(.4, q * 1.5, -1.0), H(2.4, q * 2.6, -1.4), .6, ORANGE, HOT, 1.4)]
    out.append(dict(group('dragon', 'Lantern Dragon', P, s0 + 25), label=True))

    # ---- rain trees and palms
    def trees(gid, kind, s0, s1, step, lats, h0):
        P, s, i = [], s0, 0
        while s < s1:
            for lat in lats:
                x, y, z = at(s + (6 if lat > 0 else 0), lat + rnd.random() * 1.2, 0)
                P += kind(round(x, 1), round(z, 1), h0 + rnd.random() * 3, i * 1.7 + (lat > 0))
            s += step
            i += 1
        out.append(group(gid, gid, P, (s0 + s1) / 2))
    a, b = rng[2]
    trees('raintrees_quay', raintree, s0 + 62, b - 50, 34, (-11.8, 11.8), 13)
    a, b = rng[4]
    trees('palms_esplanade', palm, a + 75, b - 40, 29, (-10.4, 10.2), 11)

    # ---- waves of light over the waterfront walk
    P = []
    sw = rng[4][0] + 190
    N = 8
    for i in range(N):
        t = i / (N - 1)
        top = 10.6 + 2.0 * math.sin(i * 1.25)
        c, c2 = grad((ORANGE, MAGENTA, VIOLET, CYAN, EMERALD), t), grad((GOLD, PINK, CYAN, EMERALD, LIME), t)
        for w, hh, col, th, g in ((8.4, top, c, .5, 2.0), (9.7, top + 1.5, c2, .3, 2.0)):
            pts = []
            for j in range(11):
                f = math.pi * j / 10
                pts.append(at(sw + i * 15 + 1.6 * math.sin(f * 2 + i), -w * math.copysign(abs(math.cos(f)) ** .7, math.cos(f)), hh * math.sin(f) ** .75))
            P += poly(pts, th, col, col, g)
    out.append(dict(group('light_waves', 'Waves of Light', P, sw + 56), label=True))

    # ---- the double helix, wrapped round its leg
    a, b = rng[5][0] + 4, rng[5][1] + 2
    P = []
    pitch, n = 27.0, 12
    ds = pitch / n
    C = lambda s, a, R: at(s, R * math.cos(a), 2.1 + R * math.sin(a))
    steps = int((b - a) / ds)
    hues = (VIOLET, MAGENTA, HOT, ORANGE, GOLD, EMERALD, CYAN, VIOLET)
    for i in range(steps):
        s1, s2 = a + i * ds, a + (i + 1) * ds
        t = i / steps
        for q in range(3):
            f = 2 * math.pi * (q / 3 + i / n)
            f2 = f + 2 * math.pi / n
            c = grad(hues, t)
            P.append(beam(C(s1, f, 9.7), C(s2, f2, 9.7), .5, STEEL, c, 1.7))
            if q < 2:
                g, g2 = -f * 1.0 + math.pi * q / 3, -f2 + math.pi * q / 3
                P.append(beam(C(s1, g, 8.35), C(s2, g2, 8.35), .32, STEEL, mix('#FFFFFF', c, .35), 1.5))
        if i % 5 == 0:  # struts tie the two spirals together, dots of light
            for q in range(6):
                f = math.pi / 3 * q + i * .2
                if math.sin(f) > -.35:
                    P.append(beam(C(s1, f, 8.3), C(s1, f + .12, 9.8), .18, STEEL, COOL, .7))
    for i, s in enumerate(citylib.np.arange(a + 30, b - 20, 58)):  # splayed legs in the water, viewing pods
        y = rt.at(s)[0][1]
        for q in (-1, 1):
            foot, knee = at(s, q * 3.0, -y), at(s + 5, q * 9.3, -1.5)
            P += [beam(foot, knee, .9, STEEL, VIOLET, .7), beam(foot, at(s - 5, q * 9.3, -1.5), .9, STEEL, VIOLET, .7)]
        P += [cyl(*at(s, 0, -y), 4.6, .8, STONE, CYAN, .8, seg=12)]
        side = -1 if i % 2 else 1
        x, py, z = at(s + 14, side * 13.4, -1.2)
        P += [cyl(x, py, z, 5.0, .9, STEEL, VIOLET, .7, top=5.6, seg=14), torus(x, py + 2.0, z, 5.5, .16, CYAN, CYAN, 2.0, axis='y', seg=14)]
    out.append(dict(group('helix', 'Helix Bridge', P, (a + b) / 2), label=False))

    # ---- branching pylons and cables carrying the garden skyway
    P = []
    s = rng[7][0] + 14
    while s < rt.s[-1] - 26:
        x, y, z = at(s, 0, 0)
        c = grad((EMERALD, VIOLET, ORANGE), (s - rng[7][0]) / (rt.s[-1] - rng[7][0]))
        P += [cyl(x, 0, z, 1.5, y - 5.5, '#4A2850', c, .7, top=.9, seg=8), ring(beam((0, y - 5.8, .7), (0, y - 1.3, 5.6), .4, STEEL, c, 1.7), 10, .1, (r(x), r(z)))]
        s += 27
    mid = hit(2152, -23, rng[7][0])
    hub = W(2152, -49)
    for i in range(-9, 10):  # fan of cables from the great tree
        s = mid + i * 5.2
        q = at(s, -6.9, .9)
        if math.dist((q[0], q[2]), hub) > 30:
            continue
        d = math.dist((q[0], q[2]), hub)
        P.append(tube((hub[0] + (q[0] - hub[0]) / d * 3.1, 37 + abs(i) * .4, hub[1] + (q[2] - hub[1]) / d * 3.1), q, .2, (GOLD, EMERALD)[i % 2], 1.7))
    out.append(group('skyway_steel', 'Skyway pylons', P, (rng[7][0] + rt.s[-1]) / 2))

    # ---- finale: a last supertree straight ahead, small ones on the wings
    e, h = rt.at(rt.s[-1])
    F = lambda d, lat: (e[0] + h[0] * d - h[1] * lat, e[2] + h[1] * d + h[0] * lat)
    P = []
    for (d, lat, hh, R, tr), c, n in (((40, 0, 47, 17, 2.9), (ORANGE, MAGENTA), 18), ((24, -26, 33, 11, 2.0), (EMERALD, CYAN), 10), ((24, 26, 33, 11, 2.0), (VIOLET, PINK), 10)):
        x, z = F(d, lat)
        P += supertree(x, z, hh, R, tr, c, n=n)
    out.append(dict(group('crown_tree', 'Crown Supertree', P, rt.s[-1]), label=True))
    return out, stubs


_build_route = citylib.build_route


def dressed_route(city, osm, proj):
    """Traces the route, fixes what OSM lacks (tower heights), widens the bank
    streets instead of leaving them bare, and adds the path-bound landmarks."""
    wps, rng = _build_route(city, osm, proj)
    rt = citylib.bl.Route(wps)
    grid = citylib.bl.Grid([[(w['x'], w['z']) for w in wps]], 40)
    leg0, bank = rng[0][1], rng[2][1]
    skip = set(city.get('skip_buildings', []))
    FACE = 10.6
    for e in list(osm):
        t = e.get('tags', {})
        if 'merlion' in t.get('name', '').lower():  # a protected emblem: keep the park, not the name
            t.pop('name')
        if 'building' not in t or e['id'] >= 91000000000:
            continue
        n = t.get('name') or ''
        if n in HEIGHTS:
            t['height'] = str(HEIGHTS[n])
        rings = [e['geometry']] if e.get('geometry') else [m['geometry'] for m in e.get('members', []) if m.get('geometry')]
        pts = [p for g in rings for p in g if p]
        if not pts:
            continue
        q = [proj.g(p) for p in pts]
        cx, cz = sum(p[0] for p in q) / len(q) + START[0], sum(p[1] for p in q) / len(q) + START[1]
        if math.hypot(cx - 1102, cz + 557) < 12 or 1640 < cx < 1720 and -600 < cz < -540:  # kiosks hiding the fountain and the lotus
            skip.add(e['id'])
            continue
        if cx > 1890 and -520 < cz < 260 or 1240 < cx < 1760 and -960 < cz < -690:  # gardens, floating stage
            skip.add(e['id'])
            continue
        d = min(grid.dist(*p, 24) for p in q)
        if d > 23:
            continue
        loc = []
        for p in q:
            s = near_s(rt, p[0], p[1], 0, bank + 10)
            c, h = rt.at(s)
            loc.append((s, (p[0] - c[0]) * -h[1] + (p[1] - c[2]) * h[0]))
        near = [v for v in loc if abs(v[1]) < 60 and 1 < v[0] < bank]
        if not near:
            continue
        if min(near, key=lambda v: abs(v[1]))[0] < leg0 - 30:  # the terraces take this strip
            skip.add(e['id'])
            continue
        mean = sum(v[1] for v in near) / len(near)
        if abs(mean) < 3:
            continue
        side = 1 if mean > 0 else -1
        for p, v in zip(pts, loc):
            if 1 < v[0] < bank and v[1] * side < FACE and abs(v[1]) < 60:
                w = rt.place(v[0], side * (FACE + .1), 0)
                p['lat'], p['lon'] = LL(w[0] + START[0], w[2] + START[1])
    city['skip_buildings'] = sorted(skip)
    extra, stubs = path_dressing(rt, rng)
    osm += stubs
    city['landmarks'] = extra + LANDMARKS
    return wps, rng


citylib.build_route = dressed_route


# ---------------------------------------------------------------- landmarks
def fullerton():
    """Neo-classical river-front palace: footprint walls, giant order, attic."""
    ox, oz = 943, -525
    P = [[a - ox, b - oz] for a, b in FULLERTON]
    o = [_p('prism', '#C9BFA8', FLOOD, .3, points=P, y0=0, y1=30), _p('prism', '#E3DAC4', FLOOD, .75, points=P, y0=24, y1=26, top=1.03), _p('prism', '#D8CDB4', FLOOD, .4, points=P, y0=30, y1=36, top=.86)]
    area = sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P)))
    for (x0, z0), (x1, z1) in zip(P, P[1:] + P[:1]):
        L = math.hypot(x1 - x0, z1 - z0)
        if L < 6.5:
            continue
        ux, uz = (x1 - x0) / L, (z1 - z0) / L
        nx, nz = (uz, -ux) if area > 0 else (-uz, ux)
        n = max(2, int(L // 5.4))
        g = (L - (n - 1) * 5.4) / 2
        yaw = round(math.degrees(math.atan2(nx, nz)), 1)
        step = [ux * 5.4, 0, uz * 5.4]
        f = lambda t, d: (x0 + ux * t + nx * d, z0 + uz * t + nz * d)
        (a, b), (c, d) = f(g, .7), f(g + 2.7, .1)
        o += [row(cyl(a, 6, b, .75, 18, '#EFE8D6', WARM, .75, top=.62, seg=6), n, step), row(box(c, 7.5, d, 2.5, 5.2, .3, DARK, AMBER, 1.1, yaw=yaw), n - 1, step),
              row(box(c, 15.5, d, 2.5, 5.2, .3, DARK, AMBER, .9, yaw=yaw), n - 1, step), row(box(c, 1.0, d, 2.2, 3.6, .3, DARK, WARM, 1.2, yaw=yaw), n - 1, step)]
    return dict(id='fullerton', name='Old Post Office', at=LL(ox, oz), parts=o)


def domes():
    """The two conservatories with their jungles."""
    out = []
    for gid, name, (x, z), yaw, (rx, ry, rz), e, ribs, sk in (
            ('flower_dome', 'Flower Dome', (2236, -337), -23, (84, 37, 46), TEAL, 13, 1.0), ('cloud_forest', 'Cloud Forest', (2386, -264), 38, (47, 56, 46), CYAN, 10, 1.4)):
        o = glass_dome(rx, ry, rz, ribs, e, skew=sk)
        rnd = random.Random(gid)
        for i in range(16 if gid == 'flower_dome' else 8):
            a, q = i * 2.4, math.sqrt((i + .5) / 16)
            h = 7 + rnd.random() * 9
            px, pz = rx * .72 * q * math.cos(a), rz * .72 * q * math.sin(a)
            o += [ball(px, h * .62, pz, [h * .42, h * .42, h * .42], (LEAF, LEAF2, LEAF3)[i % 3], seg=7, rings=4)]
            if i % 3 == 0:
                o.append(ball(px + 5, 2, pz, 1.8, (PINK, ORANGE, GOLD)[i % 9 // 3], (PINK, ORANGE, GOLD)[i % 9 // 3], 1.6, seg=7, rings=4))
        if gid == 'cloud_forest':  # planted mountain with a waterfall
            o += [cyl(0, 0, 0, 20, 36, '#1F4A34', EMERALD, .4, top=8, seg=12)]
            o += [ring(ball(0, 6 + j * 8, 0, [4.6, 4.0, 3.6], (LEAF, LEAF2, LEAF3)[j % 3], seg=7, rings=3), 9 - j, 19 - j * 3, a0=j * 17, a1=j * 17 + 360) for j in range(4)]
            for a in (100, 190, 330):
                c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
                o.append(beam((10 * c, 35, 10 * s), (21 * c, 1, 21 * s), 2.6, '#CFFBFF', '#CFFBFF', 1.7))
        out.append(dict(id=gid, name=name, at=LL(x, z), yaw=yaw, parts=o))
    return out


def grove():
    ox, oz = 2152, -49
    o = []
    for i, (x, z, h, R, tr) in enumerate(GROVE):
        o += supertree(x - ox, z - oz, h, R, tr, CROWNS[i % 6], n=18 if i < 1 else (14 if i in (1, 2) else (12 if i == 7 else 10)))
    # sky bar on top of the tallest tree
    o += [cyl(0, 47.5, 0, 7.5, 1.4, STEEL, GOLD, 1.3, top=9.0, seg=16), cyl(0, 48.9, 0, 5.5, 3.2, '#20303A', WARM, 1.4, seg=12), cyl(0, 52.1, 0, 7.8, .7, PEARL, EMERALD, 1.4, seg=16)]
    rnd = random.Random(3)
    for i in range(24):  # giant tropical undergrowth
        a, q = rnd.random() * 6.283, 14 + rnd.random() * 58
        x, z = q * math.cos(a), q * math.sin(a)
        if any(math.dist((x + ox, z + oz), t[:2]) < 5 for t in GROVE):
            continue
        h = 3 + rnd.random() * 5
        o.append(ball(x, h * .5, z, [h * .8, h * .62, h * .8], (LEAF, LEAF2, LEAF3)[i % 3], seg=7, rings=4))
        if i % 3 == 0:
            o.append(ball(x + h * .7, 1.6, z + 2, 1.3, (MAGENTA, ORANGE, CYAN)[i % 9 // 3], (MAGENTA, ORANGE, CYAN)[i % 9 // 3], 1.7, seg=6, rings=4))
    return dict(id='supertrees', name='Supertree Grove', at=LL(ox, oz), parts=o)


def bay_lights():
    """Wishing spheres and bumboats on the bay, crystal pavilion, laser show."""
    ox, oz = 1470, -640
    rnd = random.Random(9)
    o = []
    for i in range(56):
        x, z = 1160 + rnd.random() * 560, -790 + rnd.random() ** 1.6 * 150
        if 1450 < x and z < -676:
            z = -676 + rnd.random() * 90
        c = (PEARL, WARM, PINK, CYAN, PEARL, LIME)[i % 6]
        o.append(ball(x - ox, .2, z - oz, .8 + rnd.random() * .8, c, c, 1.5, seg=7, rings=3, half=True))
    x, z = 1557 - ox, -406 - oz
    o += [_p('prism', '#BFE9FF', CYAN, .5, points=[[x - 22, z - 26], [x + 4, z - 28], [x + 14, z + 4], [x - 8, z + 28], [x - 24, z + 12]], y0=0, y1=15, top=.55),
          _p('prism', '#DDF4FF', VIOLET, .8, points=[[x - 4, z - 12], [x + 18, z - 8], [x + 8, z + 20], [x - 10, z + 14]], y0=0, y1=22, top=.2)]
    boats = [dict(id=f'boat{i}', name='Bumboat', at=LL(x, z), yaw=yaw, scale=1.35, label=False, keep_buildings=True, parts=bumboat())
             for i, (x, z, yaw) in enumerate(((1185, -520, 160), (1195, -735, 200)))]
    beams = []
    cx, cz = 1812, -300
    for i, (dx, dz, up, c) in enumerate(((-300, -190, 60, EMERALD), (-330, -40, 90, VIOLET), (-240, -330, 120, CYAN), (-120, -360, 75, EMERALD), (-300, 90, 70, MAGENTA), (-40, -340, 150, VIOLET))):
        a = (-14 + i * 4, 206, -70 + i * 26)
        for j, al in enumerate((.5, .3, .16, .07)):  # fading laser
            p, q = [tuple(a[v] + (dx, up, dz)[v] * t for v in range(3)) for t in (j / 4, (j + 1) / 4)]
            beams.append(tube(p, q, 1.0, c, 1.8, alpha=al))
    return [dict(id='bay', name='Wishing Spheres', at=LL(ox, oz), label=False, keep_buildings=True, parts=o), *boats,
            dict(id='lasers', name='Light show', at=LL(cx, cz), label=False, keep_buildings=True, parts=beams)]


SHIP = (1790, -250)
LANDMARKS = [
    fullerton(),
    dict(id='sea_lion', name='Singa Laut Fountain', at=LL(1099, -603), yaw=96, scale=1.12, parts=sea_lion()),
    dict(id='durian_hall', name='Durian Concert Hall', at=LL(1178, -878), yaw=10, parts=durian_dome(47, 29, 34)),
    dict(id='durian_theatre', name='Durian Theatre', at=LL(1217, -971), yaw=19, parts=durian_dome(36, 31, 49, e=ORANGE, rows=7, n=26)),
    dict(id='wheel', name='Bay Wheel', at=LL(2062, -881), yaw=-74, parts=wheel()),
    dict(id='lotus', name='Lotus Museum', at=LL(1632, -507), yaw=20, scale=1.12, parts=lotus_museum()),
    dict(id='tower3', name='Sky Ship Tower North', along=LL(1822, -331), yaw=0, label=False, parts=tower_leaning(50, 33, edge=EMERALD, gap=8.8)),
    dict(id='tower2', name='Sky Ship Tower Mid', along=LL(1791, -233), yaw=0, label=False, parts=tower_leaning(60, 51, edge=CYAN)),
    dict(id='tower1', name='Sky Ship Tower South', at=LL(1734, -130), yaw=-34.8, label=False, parts=tower_leaning(59, 51, edge=VIOLET, street=False)),
    dict(id='sky_ship', name='Sky Ship Towers', at=LL(*SHIP), keep_buildings=True, parts=sky_ship([(a - SHIP[0], b - SHIP[1]) for a, b in SKYPARK])),
    grove(),
    dict(id='clusters', name='Silver Supertrees', at=LL(2100, -310), label=False, keep_buildings=True,
         parts=[p for i, (x, z, h, R, tr) in enumerate(CLUSTERS) for p in supertree(x - 2100, z + 310, h, R, tr, (CYAN, VIOLET), n=10, bare=True)]),
    *domes(), *bay_lights(),
]

CITY = dict(
    id='singapore', name='Singapore', country='Singapore',
    subtitle='Telok Ayer → Marina Bay → Supertree Grove',
    blurb='From lantern-lit shophouses through a glowing double helix, under a ship in the sky and up among the supertrees.',
    origin=ORIGIN, bbox=(1.2755, 103.8390, 1.2945, 103.8705),
    accent='#19F0A0', palette=[EMERALD, VIOLET, HOT, CYAN, MAGENTA, GOLD],
    legs=[
        dict(name='Telok Ayer Street', local='直落亚逸街', via=[LL(305, 155), LL(370, 28), LL(439, -80), LL(495, -176), LL(561, -251)], prefer=['Telok Ayer Street']),
        dict(name='Church Street', local='Raffles Place', via=[LL(561, -251), LL(602, -194), LL(645, -135)], prefer=['Church Street']),
        dict(name='Collyer Quay', local='Raffles Place', via=[LL(645, -135), LL(758, -131), LL(867, -174), LL(922, -290)], prefer=['Collyer Quay']),
        dict(name='Jubilee Bridge', local='Jambatan Jubli', mode='line', height=5, deck='bridge', ramp=100,
             via=[LL(925, -300), LL(962, -368), LL(1012, -404), LL(1062, -440), LL(1100, -500), LL(1124, -560), LL(1128, -606), LL(1120, -655), LL(1108, -700), LL(1112, -742), LL(1134, -778), LL(1172, -801), LL(1215, -812)]),
        dict(name='Esplanade', local='Teluk Marina', mode='line', via=[LL(1215, -812), LL(1400, -816), LL(1560, -816), LL(1680, -816)], height=0, ramp=90),
        dict(name='Helix Bridge', local='双螺旋桥', mode='line', height=7, deck='bridge', ramp=90,
             via=[LL(1680, -816), LL(1722, -813), LL(1750, -796), LL(1769, -766), LL(1780, -725), LL(1783, -677), LL(1781, -630), LL(1779, -575)]),
        dict(name='Bayfront', local='Bayfront Avenue', mode='line', height=9, deck='bridge', ramp=60,
             via=[LL(1779, -575), LL(1784, -520), LL(1800, -462), LL(1823, -408), LL(1829, -360), LL(1816, -308), LL(1804, -260), LL(1780, -204), LL(1779, -183), LL(1785, -173),
                  LL(1794, -167), LL(1806, -163), LL(1862, -144)]),
        dict(name='Supertree Skyway', local='Taman Persisiran', mode='line', height=17, deck='bridge', ramp=125,
             via=[LL(1862, -144), LL(1940, -118), LL(1970, -111), LL(2050, -93), LL(2098, -76), LL(2118, -64), LL(2126, -46), LL(2133, -32), LL(2145, -24), LL(2159, -24), LL(2171, -31),
                  LL(2178, -44), LL(2181, -60), LL(2186, -80), LL(2191, -102), LL(2198, -124), LL(2208, -146), LL(2224, -174), LL(2230, -184)]),
    ],
    finale=dict(name='Crown Supertree', callout='GARDEN CITY IGNITED!', hud_title='SINGAPURA IGNITED', colors=[EMERALD, VIOLET, HOT, CYAN, MAGENTA, GOLD]),
    landmarks=LANDMARKS,
    vehicles=[taxi('BlueTaxi', '#1D5BD6', '#2F7BFF', 5), taxi('YellowTaxi', '#E8B21C', '#FFC021', 5), double_decker(), pod(), trishaw()],
    carriage=light_rail(), roller=durian(), swinger=seed_pod(),
    arch_text=('SHIOK', 'NeonArch_CrestEN'),
    signs=['MAKAN', 'SHIOK!', 'LAH', 'SATAY', 'KOPI-O KOSONG', 'HUAT AH!', 'LAKSA', 'CHILLI CRAB', 'TELOK AYER', 'KAYA TOAST', 'JALAN-JALAN', 'HO LIAO', 'TEH TARIK', 'DIM SUM', 'ROTI PRATA', 'MAJULAH'],
    road_signs=[
        dict(at=LL(420, -52), title='RAFFLES PLACE', sub=['↑ Church Street', '← Boat Quay'], shield='1'),
        dict(at=LL(640, -138), title='MARINA BAY', sub=['↑ Collyer Quay', '→ Telok Ayer']),
        dict(at=LL(900, -245), title='ESPLANADE', sub=['↑ Jubilee Bridge', '← Boat Quay'], shield='3'),
        dict(at=LL(1330, -816), title='HELIX BRIDGE', sub=['↑ Bayfront', '← Bay Wheel']),
    ],
    theme=dict(
        deck='bridge', facade=dict(tower='#7F9CC4', mid='#8FB0B8', low='#E0A78C'), facade_style=dict(low='classic', mid='modern', tower='modern'), window='#FFD9A0', tree='#2F8F55',
        sign_spacing=9, ped_rails=True,
        look=dict(zenith='#080620', middle='#231450', horizon='#1B6E78', glow='#FF6A3A', glow_power=.4, orb='#E6FFF4', orb_size=.05, orb_height=.42, stars=.8, clouds=.42, cloud_lit='#5B3F96',
                  cloud_dark='#0D0A26', key='#BFD8FF', key_power=1.1, ambient=[.92, .98, 1.12], neon=[EMERALD, VIOLET, HOT], lamp='#FFC98A', trim=.55, media=.35, wetness=.92, haze=.46,
                  saturation=1.14, weather='clear')),
    max_buildings=1700, skyline_min=70, seed=65, default_height=height_guess,
    clear_circles=[(LL(1470, -820), 60)],
    tree_clear=[(LL(2152, -49), 70), (LL(2200, -165), 50), (LL(2236, -300), 85), (LL(2330, -255), 60), (LL(2050, -95), 28)],
)

if __name__ == '__main__':
    citylib.run(CITY, __file__)

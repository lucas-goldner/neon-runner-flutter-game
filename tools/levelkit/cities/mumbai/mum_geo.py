"""Mumbai: the route and the frame everything else is measured in.

Design frame: metres east / south of REF (x = east, z = south). Every position
was read from the OpenStreetMap extract (ODbL): the bend of Marine Drive, Veer
Nariman Road, the Oval, Cross and Azad Maidan, the terminus, Bazaar Gate
Street (Perin Nariman Street), Shahid Bhagat Singh Road, Apollo Bunder.
"""
import math
import os
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', '..'))
import citylib  # noqa: E402

bl = citylib.bl
REF = (18.9300, 72.8300)
BBOX = (18.9172, 72.8165, 18.9480, 72.8430)
_M = 111320.0
_K = _M * math.cos(math.radians(REF[0]))


def W(x, z):
    """Design metres -> (lat, lon)."""
    return (REF[0] - z / _M, REF[1] + x / _K)


START = (-630.0, -745.0)                 # Marine Drive, at D Road
ORIGIN = W(*START)
PROJ = citylib.Proj(*ORIGIN)

# landmarks, from OSM
TOWER = (4.0, 37.0)                      # Rajabai Clock Tower
GATEWAY = (480.0, 896.0)
HOTEL = (336.0, 900.0)                   # the hotel on Apollo Bunder
MUNICIPAL = (440.0, -1186.0)
TOWN_HALL = (641.0, -204.0)
POST_OFFICE = (757.0, -990.0)
CINEMA = (-279.0, -293.0)


def curve(*knots, step=12.0):
    """Smooth curve through (x, z, heading), heading in degrees from east
    towards south, as (lat, lon) via points."""
    out = []
    for (x0, z0, a0), (x1, z1, a1) in zip(knots, knots[1:]):
        L = math.hypot(x1 - x0, z1 - z0)
        t0 = [L * math.cos(math.radians(a0)), L * math.sin(math.radians(a0))]
        t1 = [L * math.cos(math.radians(a1)), L * math.sin(math.radians(a1))]
        n = max(1, round(L / step))
        last = (x1, z1, a1) == knots[-1]
        for i in range(n + last):
            s = i / n
            h = (2 * s ** 3 - 3 * s ** 2 + 1, s ** 3 - 2 * s ** 2 + s, 3 * s ** 2 - 2 * s ** 3, s ** 3 - s ** 2)
            out.append(W(h[0] * x0 + h[1] * t0[0] + h[2] * x1 + h[3] * t1[0],
                         h[0] * z0 + h[1] * t0[1] + h[2] * z1 + h[3] * t1[1]))
    return out


K = dict(
    a=(-630, -745, 92), a1=(-641, -590, 97), a2=(-659, -475, 101), a3=(-616, -402, 6),
    b=(-480, -383, 8), b1=(-310, -358, 12), b2=(-245, -334, 48),
    c=(-172, -243, 53), c1=(-131, -226, -10), c2=(-92, -262, -68),
    d=(-52, -360, -67), d1=(4, -490, -68), d2=(32, -590, -73),
    e=(56, -672, -70), e1=(122, -812, -59), e2=(215, -918, -40),
    f=(330, -992, -31), f1=(430, -1050, -26), f2=(505, -1072, 0), f3=(602, -1072, 0), f4=(650, -1024, 90),
    g=(647, -970, 96), g1=(630, -900, 105), g2=(612, -835, 100), g3=(608, -770, 90), g4=(609, -700, 90), g5=(606, -600, 91),
    h=(606, -545, 89), h1=(613, -440, 86), h2=(619, -345, 93),
    i=(606, -268, 104), i1=(594, -180, 95), i2=(585, -90, 100), i3=(557, -18, 120),
    j=(507, 48, 124), j1=(463, 138, 110), j2=(434, 230, 100),
    k=(420, 330, 93), k1=(423, 470, 87), k2=(436, 640, 86), k3=(444, 768, 87),
)


def c(names):
    return curve(*[K[n] for n in names.split()])


SKYWALK, LINE, TERRACE = 6.5, 8.0, 13.0
LEGS = [
    dict(name='Marine Drive', local="The Queen's Necklace", mode='line', via=c('a a1 a2 a3'), mix=['traffic', 'gauntlet', 'slide']),
    dict(name='Churchgate', local='Veer Nariman Road', mode='line', via=c('a3 b b1 b2'), mix=['yard', 'traffic', 'slide']),
    dict(name='Oval Maidan', local='The Clock Tower', mode='line', via=c('b2 c c1 c2'), mix=['slide', 'gauntlet']),
    dict(name='Film Set Street', local='Cross Maidan', mode='line', via=c('c2 d d1 d2 e'), mix=['gauntlet', 'slide', 'yard']),
    dict(name='Monsoon Skywalk', local='Azad Maidan', mode='line', height=SKYWALK, deck='steel', ramp=130, via=c('e e1 e2 f'),
         mix=['slide', 'rail', 'combo']),
    dict(name='The Terminus', local='CSMT', mode='line', ramp=100, via=c('f f1 f2 f3 f4'), mix=['slide', 'gauntlet']),
    dict(name='Local Line', local='Bora Bazaar', mode='line', height=LINE, ramp=165, deck='steel', via=c('f4 g g1 g2 g3 g4 g5 h'),
         mix=['trains', 'slide', 'yard']),
    dict(name='Bazaar Gate', local='Perin Nariman Street', mode='line', ramp=112, via=c('h h1 h2 i'), mix=['slide', 'gauntlet']),
    dict(name='Fort Arcades', local='Horniman Circle', mode='line', via=c('i i1 i2 i3 j'), mix=['traffic', 'gauntlet', 'yard']),
    dict(name='Marigold Lane', local='Shahid Bhagat Singh Road', mode='line', via=c('j j1 j2 k'), mix=['gauntlet', 'slide']),
    dict(name='Apollo Bunder', local='Gateway Terrace', mode='line', height=TERRACE, ramp=240, deck='stone_arch', via=c('k k1 k2 k3'),
         mix=['slide', 'rail', 'combo']),
]

ELEMENTS = citylib.fetch(DIR, 'osm', citylib.standard_query(BBOX))
bl.LAT0, bl.LON0, bl.MLAT, bl.MLON = PROJ.lat, PROJ.lon, PROJ.mlat, PROJ.mlon
_wps, _rng = citylib.build_route(dict(legs=LEGS, theme={}), ELEMENTS, PROJ)
ROUTE = bl.Route(_wps)
END = float(ROUTE.s[-1])
S = {leg['name']: r for leg, r in zip(LEGS, _rng)}


def s_of(x, z):
    """Metres along the route of the design point (x, z)."""
    return float(ROUTE.project(*PROJ.ll(*W(x, z)), 0, END))


class Fr:
    """A place to build at: local x to the LEFT, y up, z along the run, like
    the kit's own landmark frames."""

    def __init__(self, x, y, z, yaw):
        self.o, self.yaw = (x, y, z), yaw
        self.c, self.s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def p(self, v):
        x, y, z = v
        return [round(self.o[0] + x * self.c + z * self.s, 2), round(self.o[1] + y, 2), round(self.o[2] - x * self.s + z * self.c, 2)]

    def d(self, v):
        x, y, z = v
        return [round(x * self.c + z * self.s, 3), round(y, 3), round(-x * self.s + z * self.c, 3)]

    def at(self, x, y, z, turn=0.0):
        return Fr(*self.p((x, y, z)), self.yaw + turn)


def on(s, x=0.0, y=None, turn=0.0):
    """Frame on the track at s; y = None: at deck height, else above the street."""
    p, h = ROUTE.at(s)
    f = Fr(p[0], p[1] if y is None else y, p[2], math.degrees(math.atan2(h[0], h[1])))
    return f.at(x, 0, 0, turn) if x or turn else f


def deck(s):
    return float(ROUTE.at(s)[0][1])


def lev(x, z):
    """Design point -> level metres (x, z)."""
    return PROJ.ll(*W(x, z))


def design(s):
    """Track position s in design metres."""
    o = on(s).o
    return o[0] + START[0], o[2] + START[1]


def spot(x, z, face=(0, 1), y=0.0):
    """Frame at a design point, +z turned towards the direction `face`."""
    a, b = lev(x, z)
    return Fr(a, y, b, math.degrees(math.atan2(*face)))


def put(parts, f):
    """Local parts -> level coordinates."""
    out = []
    for p in parts:
        p = dict(p)
        sh = p['shape']
        up = f.o[1]
        if 'around' in p:  # positions are relative to the rim: only the circle moves
            a = dict(p['around'])
            c0 = a.get('center', [0, 0])
            q = f.p((c0[0], 0, c0[1]))
            a['center'] = [q[0], q[2]]
            a['from'], a['to'] = round(a.get('from', 0) - f.yaw, 2), round(a.get('to', 360) - f.yaw, 2)
            p['around'] = a
            for k in ('pos', 'from', 'to', 'pivot'):
                if k in p:
                    p[k] = [p[k][0], round(p[k][1] + up, 2), p[k][2]]
            if 'points' in p:
                p['y0'], p['y1'] = round(p['y0'] + up, 2), round(p['y1'] + up, 2)
            out.append(p)
            continue
        if sh == 'prism':
            if p.get('rot'):  # a flat cut-out standing upright: turns about its pivot
                o = p['pivot']
                n = f.p(o)
                p['points'] = [[round(a - o[0] + n[0], 3), round(b - o[2] + n[2], 3)] for a, b in p['points']]
                p['pivot'] = n
                p['rot'] = [p['rot'][0], round(p['rot'][1] + f.yaw, 2), p['rot'][2]]
                up = n[1] - o[1]
            else:
                q = [f.p((a, 0, b)) for a, b in p['points']]
                p['points'] = [[a, b] for a, _, b in q]
            p['y0'], p['y1'] = round(p['y0'] + up, 3), round(p['y1'] + up, 3)
        elif sh == 'loft':
            p['rings'] = [[f.p(v) for v in r] for r in p['rings']]
        else:
            for k in ('pos', 'from', 'to', 'pivot'):
                if k in p:
                    p[k] = f.p(p[k])
            if p.get('rot'):
                p['rot'] = [p['rot'][0], round(p['rot'][1] + f.yaw, 2), p['rot'][2]]
            elif sh in ('box', 'gable', 'arch'):
                p['yaw'] = round(p.get('yaw', 0) + f.yaw, 2)
            elif sh == 'torus' and p.get('axis') != 'y' or 'stretch' in p or sh == 'cylinder' and p.get('seg', 16) < 7 or \
                    'radii' in p and abs(p['radii'][0] - p['radii'][2]) > .01:
                p['rot'] = [0, round(f.yaw, 2), 0]
        if 'repeat' in p:
            p['repeat'] = dict(p['repeat'], step=f.d(p['repeat']['step']))
        out.append(p)
    return out


def world(id, name, parts, at=None, **k):
    """Landmark whose parts are given in level coordinates."""
    x, z = at or ROUTE.at(END / 2)[0][::2]
    x, z = round(float(x), 1), round(float(z), 1)
    out = []
    for p in parts:
        p = dict(p)
        for q in ('pos', 'from', 'to', 'pivot'):
            if q in p:
                p[q] = [round(p[q][0] - x, 2), p[q][1], round(p[q][2] - z, 2)]
        if 'points' in p:
            p['points'] = [[round(a - x, 2), round(b - z, 2)] for a, b in p['points']]
        if 'rings' in p and p['shape'] == 'loft':
            p['rings'] = [[[round(v[0] - x, 2), v[1], round(v[2] - z, 2)] for v in r] for r in p['rings']]
        if 'around' in p:
            a = p['around']
            p['around'] = dict(a, center=[round(a['center'][0] - x, 2), round(a['center'][1] - z, 2)])
        out.append(p)
    k.setdefault('keep_buildings', True)
    k.setdefault('label', bool(at))
    return dict(id=id, name=name, at=(PROJ.lat - z / PROJ.mlat, PROJ.lon + x / PROJ.mlon), parts=out, **k)


if __name__ == '__main__':
    print(round(END), {k: (round(a), round(b)) for k, (a, b) in S.items()})

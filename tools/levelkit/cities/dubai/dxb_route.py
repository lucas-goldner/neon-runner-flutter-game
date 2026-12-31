"""Dubai: the route and the frame everything else is measured in.

Design frame: metres east (x) / south (z) of REF, beside the great tower. Streets,
the metro viaduct, tower footprints and the lake were read from the
OpenStreetMap extract (ODbL).
"""
import math
import os
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', '..'))
import citylib  # noqa: E402

bl = citylib.bl
REF = (25.1972, 55.2744)
BBOX = (25.1885, 55.2650, 25.2280, 55.2910)
_M = 111320.0
_K = _M * math.cos(math.radians(REF[0]))


def W(x, z):
    """Design metres -> (lat, lon)."""
    return (REF[0] - z / _M, REF[1] + x / _K)


def unit(a, b):
    m = math.dist(a, b)
    return ((b[0] - a[0]) / m, (b[1] - a[1]) / m)


def fillet(P, step=12.0):
    """Polyline [(x, z, corner radius), ...] with its corners rounded off.
    Returns the points and, for every corner, where its arc begins and ends."""
    out, marks = [P[0][:2]], []
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = unit(a, b), unit(b, c)
        turn = math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1])
        R = b[2] if len(b) > 2 else 60.0
        if abs(turn) < .02:
            out.append(b[:2])
            marks.append((b[:2], b[:2]))
            continue
        t = R * math.tan(abs(turn) / 2)
        p = (b[0] - u[0] * t, b[1] - u[1] * t)
        sg = 1 if turn > 0 else -1
        n = (-u[1] * sg, u[0] * sg)
        cc = (p[0] + n[0] * R, p[1] + n[1] * R)
        k = max(3, int(R * abs(turn) / step))
        arc = []
        for i in range(k + 1):
            f = turn * i / k
            q = (-n[0] * R, -n[1] * R)
            arc.append((cc[0] + q[0] * math.cos(f) - q[1] * math.sin(f), cc[1] + q[0] * math.sin(f) + q[1] * math.cos(f)))
        out += arc
        marks.append((arc[0], arc[-1]))
    out.append(P[-1][:2])
    return out, marks


def cross(p, u, q, v):
    """Where the lines p + t u and q + t v meet."""
    d = u[0] * v[1] - u[1] * v[0]
    t = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / d
    return (p[0] + u[0] * t, p[1] + u[1] * t)


# --------------------------------------------------------- fixed points (OSM)
SPIRE = (-25.0, 2.0)                                   # axis of the great tower
STREET = [(515, -1908), (494, -1866), (441, -1776), (397, -1707), (344, -1621), (294, -1540)]     # Al Sukook Street, between its carriageways
LINE = [(109, -1525), (-1, -1344), (-134, -1118), (-190, -1002), (-211, -942), (-235, -850), (-253, -792), (-272, -748), (-296, -709), (-450, -514)]   # Red Line viaduct
TWIN_A, TWIN_B = (-413.0, -448.0), (-339.0, -504.0)     # the real twin towers by the metro station
STATION = (-488.0, -465.0)                              # Burj Khalifa / Dubai Mall station
BLVD = [(-165, -194), (-85, -218), (-22, -233), (40, -249)]

GAP = ((TWIN_A[0] + TWIN_B[0]) / 2, (TWIN_A[1] + TWIN_B[1]) / 2)
_ax = unit(TWIN_A, TWIN_B)
THROUGH = (-_ax[1], _ax[0])                             # heading between the twins (south-east)

# finale: a straight run at the tower, over the fountain lake
FIN, RUN_IN, R_TURN = (424.0, 262.0), 106.0, 126.0
VIEW = unit(FIN, SPIRE)                                 # final heading
_n = (-VIEW[1], VIEW[0])                                # right of the final heading
_e = (FIN[0] - VIEW[0] * RUN_IN, FIN[1] - VIEW[1] * RUN_IN)
ROOF_END = (_e[0] + _n[0] * 2 * R_TURN, _e[1] + _n[1] * 2 * R_TURN)   # the roof line runs parallel, the other way
BACK = (-VIEW[0], -VIEW[1])


def _legs():
    # 1 street, 2 climb through the gap between two towers onto the viaduct
    u = unit(STREET[-2], STREET[-1])
    gap = (170.0, -1482.0)
    c1 = cross(STREET[-1], u, gap, (-1.0, 0.0))
    v = unit(LINE[0], LINE[1])
    c2 = cross(LINE[0], v, gap, (-1.0, 0.0))
    a, ma = fillet([(*p, 200) for p in STREET[:-1]] + [(*c1, 70), (*c2, 74), (*LINE[1], 200)])
    # 3 viaduct -> between the twins
    w = unit(LINE[-2], LINE[-1])
    c3 = cross(LINE[-2], w, GAP, THROUGH)
    b, mb = fillet([(*LINE[1], 0)] + [(*p, 220) for p in LINE[2:-1]] + [(*c3, 88), (*GAP, 0)])
    # 5 boulevard -> roof -> turn -> terrace
    ub = unit(BLVD[0], BLVD[1])
    c4 = cross(GAP, THROUGH, BLVD[0], ub)
    ue = unit(BLVD[-2], BLVD[-1])
    c5 = cross(BLVD[-1], ue, ROOF_END, BACK)
    c, mc = fillet([(*GAP, 0), (*c4, 78), (*BLVD[1], 200), (*BLVD[2], 200), (*c5, 100), (*ROOF_END, 0)])
    cc = (_e[0] + _n[0] * R_TURN, _e[1] + _n[1] * R_TURN)
    d = []
    for i in range(29):
        f = math.pi * i / 28
        d.append((cc[0] + (_n[0] * math.cos(f) + BACK[0] * math.sin(f)) * R_TURN, cc[1] + (_n[1] * math.cos(f) + BACK[1] * math.sin(f)) * R_TURN))
    return a, ma, b, mb, c, mc, d


A, MA, B, MB, C, MC, U = _legs()


def cut(pts, p):
    """Splits a polyline at its point nearest to p."""
    i = min(range(len(pts)), key=lambda k: math.dist(pts[k], p))
    return pts[:i + 1], pts[i:]


a1, a2 = cut(A, MA[len(STREET) - 2][0])       # street | climb
b1, b2 = cut(B, MB[-1][0])                    # viaduct | sky bridge
_g = (GAP[0] + THROUGH[0] * 52, GAP[1] + THROUGH[1] * 52)
c1, c2 = cut(C[:1] + [_g] + C[1:], _g)        # sky bridge | boulevard
c2, c3 = cut(c2, MC[3][0])                    # boulevard | roof
L = lambda pts: [W(*p) for p in pts]

START = A[0]
ORIGIN = W(*START)
PROJ = citylib.Proj(*ORIGIN)
DECK, SKY, ROOF, TERRACE = 12.0, 18.0, 18.0, 12.0

LEGS = [
    dict(name='Al Sukook Street', local='Souk Al Dhahab', mode='line', via=L(a1), mix=['traffic', 'slide']),
    dict(name='Golden Ramp', local='Sheikh Zayed Road', mode='line', height=DECK, ramp=215, deck='concrete', via=L(a2), mix=['slide']),
    dict(name='Red Line Viaduct', local='Sheikh Zayed Road', mode='line', height=DECK, deck='concrete', shield='E11', via=L(b1), mix=['trains', 'yard', 'slide', 'combo']),
    dict(name='Sky Bridge', local='Burj Towers', mode='line', height=SKY, ramp=100, deck='bridge', via=L(b2 + c1[1:]), mix=['slide']),
    dict(name='The Boulevard', local='Downtown', mode='line', height=0, ramp=212, deck='bridge', via=L(c2), mix=['traffic', 'slide']),
    dict(name='Mall Roof', local='Vertiport One', mode='line', height=ROOF, ramp=208, deck='concrete', via=L(c3), mix=['slide', 'yard', 'combo']),
    dict(name='Garden Loop', local='Roof Gardens', mode='line', height=ROOF, deck='concrete', via=L(U), mix=['yard', 'slide']),
    dict(name='Fountain Terrace', local='The Lake', mode='line', height=TERRACE, ramp=90, deck='bridge', via=L([U[-1], FIN]), mix=['slide']),
]

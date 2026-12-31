"""Reykjavík: the route and the frame everything else is measured in.

Design frame: metres east / south of REF (x = east, z = south). Street, quay
and shore positions were read from the OpenStreetMap extract (ODbL). Headings
are degrees from east towards south: 0 = east, 90 = south, 180 = west.
"""
import math
import os
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', '..'))
import citylib  # noqa: E402

REF = (64.1465, -21.9300)
BBOX = (64.1355, -21.9620, 64.1590, -21.8990)
_M = 111320.0
_K = _M * math.cos(math.radians(REF[0]))
bl = citylib.bl


def W(x, z):
    """Design metres -> (lat, lon)."""
    return (REF[0] - z / _M, REF[1] + x / _K)


def L(pts):
    return [W(*p) for p in pts]


def hv(a):
    a = math.radians(a)
    return math.cos(a), math.sin(a)


def turn(p, a0, a1, r, step=7.0):
    """Circular arc from p with heading a0 to heading a1 (a1 > a0 = to the
    right). Returns the points after p; the last one ends the arc."""
    sg = 1 if a1 > a0 else -1
    c = (p[0] - sg * r * math.sin(math.radians(a0)), p[1] + sg * r * math.cos(math.radians(a0)))
    n = max(2, round(abs(math.radians(a1 - a0)) * r / step))
    out = []
    for i in range(1, n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        out.append((c[0] + sg * r * math.sin(a), c[1] - sg * r * math.cos(a)))
    return out


def go(p, a, d):
    h = hv(a)
    return (p[0] + h[0] * d, p[1] + h[1] * d)


def ang(p, q):
    return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) % 360


# ------------------------------------------------------- fixed places (OSM)
CROSS = (211.0, 169.0)                      # the ridge passes over Laugavegur
TOWER = (147.5, 504.5)                      # foot of the church tower's front
AXIS = 58.95                                # Skólavörðustígur, towards the church
HALL = (-138.0, -431.0)                     # concert hall at the old harbour
BOAT = (399.0, -101.0)                      # the promontory on the shore path

# Laugavegur and Bankastræti, down to the square at Lækjartorg
MAIN = [(540, 316), (476, 288), (433, 268), (392, 251), (336, 225), (290, 204), (241, 183), (191, 159), (131, 131), (77, 106), (32, 84), (-16, 62), (-61, 41),
        (-104, 20), (-140, 3), (-176, -14), (-214, -33), (-267, -59), (-296, -73)]
START = MAIN[0]
# down to the quay, along it, and round over the water of the old harbour
QUAY0 = (-369.0, -309.0)
QA = 226.0                                  # heading of the quay
QUAY1 = go(QUAY0, QA, 182)
RT = 43.0
BASIN = turn(QUAY1, QA, 360 + 17.2, RT)
FLOE0 = BASIN[-1]
HALL_IN = (-206.0, -452.0)
HALL_OUT = (-70.0, -410.0)
HA = ang(HALL_IN, HALL_OUT)
SHORE = [(-20, -391), (34, -371), (84, -346), (122, -312), (152, -279)]
SA = 37.0                                   # heading of the shore path
S1 = (180.0, -258.0)
RIDGE_A = 117.0                             # heading of Frakkastígur
_x = (380.5, -102.0)                        # where shore path and ridge would meet
S2 = go(_x, SA, -44 * math.tan(math.radians(40)))
SHORE_TURN = turn(S2, SA, RIDGE_A, 44)
R0 = SHORE_TURN[-1]
# the finish: 104 m from the tower, straight along Skólavörðustígur
FIN = go(TOWER, AXIS, -104)
F0 = go(FIN, AXIS, -58)
RF = 74.0
_c = (F0[0] + RF * math.sin(math.radians(AXIS)), F0[1] - RF * math.cos(math.radians(AXIS)))
R2A = 146.0                                 # heading of the basalt canyon
R2 = (_c[0] - RF * math.sin(math.radians(R2A)), _c[1] + RF * math.cos(math.radians(R2A)))
LAST_TURN = turn(R2, R2A, AXIS, RF)


def meet(p, a, q, b):
    (hx, hz), (gx, gz) = hv(a), hv(b)
    t = ((q[0] - p[0]) * gz - (q[1] - p[1]) * gx) / (hx * gz - hz * gx)
    return t, (p[0] + hx * t, p[1] + hz * t)


_t, BEND = meet(R0, RIDGE_A, R2, R2A)
RB = 100.0
_k = RB * math.tan(math.radians((R2A - RIDGE_A) / 2))
BEND0 = go(BEND, RIDGE_A, -_k)
BEND_ARC = turn(BEND0, RIDGE_A, R2A, RB)
RIDGE_H = 14.0

LEGS = [
    dict(name='Laugavegur', local='Miðborg', mode='line', via=L(MAIN[:12]), mix=['traffic', 'gauntlet', 'slide']),
    dict(name='Bankastræti', local='Lækjartorg', mode='line', via=L(MAIN[11:]), mix=['gauntlet', 'slide']),
    dict(name='Gamla höfnin', local='Old Harbour', mode='line', via=L([MAIN[-1], (-318, -88), (-338, -122), (-350, -180), (-359, -245), QUAY0, QUAY1]),
         mix=['gauntlet', 'traffic', 'gauntlet']),
    dict(name='Ice Floe Crossing', local='Reykjavíkurhöfn', mode='line', via=L([QUAY1, *BASIN, HALL_IN]), mix=['gauntlet', 'trains', 'slide']),
    dict(name='Crystal Hall', local='Austurhöfn', mode='line', via=L([HALL_IN, HALL_OUT, *SHORE[:2]]), mix=['slide']),
    dict(name='Sæbraut', local='Faxaflói', mode='line', via=L([*SHORE[1:], S1, S2]), mix=['yard', 'gauntlet']),
    dict(name='Glacier Climb', local='Frakkastígur', mode='line', height=RIDGE_H, ramp=262, deck='bridge',
         via=L([S2, *SHORE_TURN, BEND0, *BEND_ARC, go(BEND_ARC[-1], R2A, 62)]), mix=['slide', 'gauntlet']),
    dict(name='Basalt Canyon', local='Skólavörðuholt', mode='line', height=RIDGE_H, deck='bridge',
         via=L([go(BEND_ARC[-1], R2A, 62), R2, *LAST_TURN, FIN]), mix=['slide', 'gauntlet']),
]
ORIGIN = W(*START)
PROJ = citylib.Proj(*ORIGIN)

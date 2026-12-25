"""Sydney: the route and the frame everything else is measured in.

Design frame: metres east / south of REF (x = east, z = south). Every street
position was read from the OpenStreetMap extract (ODbL).
"""
import math
import os
import sys

import numpy as np

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', '..'))
import citylib  # noqa: E402

REF = (-33.8470, 151.2110)
BBOX = (-33.8712, 151.1990, -33.8400, 151.2240)
_M = 111320.0
_K = _M * math.cos(math.radians(REF[0]))


def W(x, z):
    """Design metres -> (lat, lon)."""
    return (REF[0] - z / _M, REF[1] + x / _K)


START = (-148.0, -165.0)                  # Lavender Bay foreshore
ORIGIN = W(*START)
PROJ = citylib.Proj(*ORIGIN)
bl = citylib.bl

# --------------------------------------------------------- fixed points (OSM)
N, S = (100.9, 336.9), (-160.8, 839.2)     # centres of the two pylon pairs
SPAN = math.dist(N, S)
AX = ((S[0] - N[0]) / SPAN, (S[1] - N[1]) / SPAN)  # bridge axis, southbound
GATE = (-37.0, 229.0)                      # the funfair entrance
OPERA = (384.0, 1120.0)
DECK = 28.0


def left(h):
    return (h[1], -h[0])


def axis(t, right=0.0):
    """`t` metres south of the north pylons, `right` of the bridge axis."""
    r = (-AX[1], AX[0])
    return (N[0] + AX[0] * t + r[0] * right, N[1] + AX[1] * t + r[1] * right)


def arc(c, r, h0, h1, ccw=True, n=16):
    """Circle round c from heading h0 to h1 (degrees, 0 = north, clockwise)."""
    d = ((h0 - h1) % 360) if ccw else -((h1 - h0) % 360)
    out = []
    for i in range(n + 1):
        a = math.radians(h0 - d * i / n)
        h = (math.sin(a), -math.cos(a))
        q = left(h) if ccw else (-left(h)[0], -left(h)[1])
        out.append((c[0] - q[0] * r, c[1] - q[1] * r))
    return out


# corkscrew: a left-hand climb round the north-east pylon onto the bridge
R1, T1 = 66.0, -62.0
_e, _l = axis(T1), left(AX)
C1 = (_e[0] + _l[0] * R1, _e[1] + _l[1] * R1)
HB = math.degrees(math.atan2(AX[0], -AX[1])) % 360   # bridge heading, about 207

# First Fleet Park -> viaduct -> light jetty in Sydney Cove
R3 = 50.0
V0 = (0.993, 0.118)                        # the station viaduct runs east
C3 = (94.0, 1555.0)
V_END = (C3[0] - left(V0)[0] * R3, C3[1] - left(V0)[1] * R3)
# finale: 45 m straight towards the Opera House
FIN, HF = (238.0, 1178.0), (0.911, -0.411)
_a = (FIN[0] - HF[0] * 45, FIN[1] - HF[1] * 45)
R4 = 75.0
C4 = (_a[0] - left(HF)[0] * R4, _a[1] - left(HF)[1] * R4)
hd = lambda h: math.degrees(math.atan2(h[0], -h[1]))


def L(*p):
    return [W(*q) for q in p]


JETTY = (0.03, -0.9995)
R2 = 46.0                                  # park curve, George Street -> viaduct
_v = lambda t: (V_END[0] - V0[0] * t, V_END[1] - V0[1] * t)
P2 = _v(268)
C2 = (P2[0] + left(V0)[0] * R2, P2[1] + left(V0)[1] * R2)
_G = 190.0                                 # heading of George Street at the park

LEGS = [
    dict(name='Funfair Midway', local='Milsons Point', mode='line',
         via=L(START, (-144.5, -60), (-137, -10), (-119, 45), (-91, 125), (-72, 169), GATE), mix=['traffic', 'slide']),
    dict(name='Olympic Drive', local='Bradfield Park', mode='line',
         via=L(GATE, (-4, 262), (31, 304), (56, 340)), mix=['slide']),
    dict(name='Corkscrew', local='Bradfield Park', mode='line', height=DECK, ramp=405, deck='steel',
         via=L((56, 340), (87, 369), (130, 380), *arc(C1, R1, 90, HB + 70)), mix=['slide']),
    dict(name='Harbour Bridge', local='Sydney Harbour', mode='line', height=DECK, deck='bridge', shield='M1',
         via=L(*arc(C1, R1, HB + 70, HB, n=6), axis(-30), axis(SPAN + 18)), mix=['yard', 'trains', 'combo', 'slide']),
    dict(name='Hickson Road', local='Dawes Point', mode='line', height=0, ramp=370, deck='steel',
         via=L(axis(SPAN + 18), (-204, 923), (-219, 985), (-220, 1022), (-210, 1066), (-195, 1101), (-181, 1130), (-165, 1165), (-161, 1185),
               (-166, 1207)), mix=['slide']),
    dict(name='George Street', local='The Rocks', mode='line',
         via=L((-166, 1207), (-173, 1232), (-174, 1260), (-178, 1284), (-188, 1319), (-199.5, 1354), (-206.5, 1378), (-210.5, 1402), (-212, 1426),
               (-215, 1450), (-218.5, 1473), arc(C2, R2, _G, hd(V0))[0]), mix=['traffic', 'slide']),
    dict(name='Circular Quay', local='Quay Viaduct', mode='line', height=9.5, ramp=130, deck='concrete',
         via=L(*arc(C2, R2, _G, hd(V0), n=10), V_END), mix=['slide', 'yard']),
    dict(name='Light Jetty', local='Sydney Cove', mode='line', height=0, ramp=130, deck='concrete',
         via=L(*arc(C3, R3, hd(V0), hd(JETTY), n=10), arc(C4, R4, hd(JETTY), hd(HF), ccw=False)[0]), mix=['slide', 'combo', 'yard']),
    dict(name='Bennelong Point', local='Opera Terrace', mode='line', height=11, ramp=140, deck='steel',
         via=L(*arc(C4, R4, hd(JETTY), hd(HF), ccw=False, n=12), FIN), mix=['slide']),
]

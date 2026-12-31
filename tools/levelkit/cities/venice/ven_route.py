"""Venice: the way over the water, read from the OSM waterways.

Frame of this folder: metres, x = east, z = south, zero at (LAT0, LON0) near
the Scalzi bridge. Canal Grande -> Rialto -> Rio de San Salvador -> Rio dei
Bareteri -> Rio de San Zulian -> Rio del Palazzo -> Bacino San Marco.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..'))
import citylib  # noqa: E402

LAT0, LON0 = 45.4410, 12.3215
MLAT, MLON = 111320.0, 111320.0 * math.cos(math.radians(LAT0))
BBOX = (45.4265, 12.3170, 45.4460, 12.3480)

LOW = .5      # the pontoon floats this high: water and planks share one mirror
ROOFS = 12.2  # the altane, wooden terraces over the roofs
HUMP = 5.4    # the votive bridge


def LL(x, z):
    return LAT0 - z / MLAT, LON0 + x / MLON


def g(p):
    return (p['lon'] - LON0) * MLON, -(p['lat'] - LAT0) * MLAT


def fillet(pts, step=6.0):
    """Polyline [(x, z, radius)] with rounded corners, sampled every [step] m."""
    out = [np.array(pts[0][:2], float)]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        p, q, r = (np.array(v[:2], float) for v in (a, b, c))
        u, w = (q - p) / np.linalg.norm(q - p), (r - q) / np.linalg.norm(r - q)
        ang = math.acos(max(-1, min(1, float(u @ w))))
        if ang < .02 or not b[2]:
            out.append(q)
            continue
        t = b[2] * math.tan(ang / 2)
        s, e = q - u * t, q + w * t
        n = max(2, int(b[2] * ang / step))
        side = 1 if u[0] * w[1] - u[1] * w[0] > 0 else -1
        ctr = s + np.array([-u[1], u[0]]) * side * b[2]
        v = s - ctr
        for i in range(n + 1):
            f = side * ang * i / n
            out.append(ctr + np.array([v[0] * math.cos(f) - v[1] * math.sin(f), v[0] * math.sin(f) + v[1] * math.cos(f)]))
        assert np.linalg.norm(out[-1] - e) < .5
    out.append(np.array(pts[-1][:2], float))
    p = np.array(out)
    c = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    t = np.linspace(0, c[-1], int(c[-1] / step) + 1)
    return np.stack([np.interp(t, c, p[:, 0]), np.interp(t, c, p[:, 1])], 1)


# the middle of the Canal Grande (OSM way 398987317), with the odd corner eased
CANAL = [(-68, 183, 0), (-24, 119, 200), (24, 50, 300), (92, -14, 260), (213, -80, 420), (337, -128, 420), (461, -157, 420),
         (575, -150, 420), (702, -114, 420), (840, -31, 420), (935, 44, 420), (1010, 93, 420), (1083, 145, 170), (1126, 207, 150)]
RIALTO = (1127.2, 328.1)                    # middle of the bridge
AXIS = math.degrees(math.atan2(36.6, -30.4))  # the canal under it, degrees from east to south
u = lambda a: (math.cos(math.radians(a)), math.sin(math.radians(a)))


def off(p, a, t):
    return p[0] + u(a)[0] * t, p[1] + u(a)[1] * t


def cross(p, a, q, b):
    """Where the lines p + a and q + b meet (angles in degrees)."""
    A = np.array([[u(a)[0], -u(b)[0]], [u(a)[1], -u(b)[1]]])
    t = np.linalg.solve(A, np.array([q[0] - p[0], q[1] - p[1]], float))
    return off(p, a, t[0])


RIO_A, RIO_B = 52.0, 45.0
PAL = 76.0                                  # Rio del Palazzo
PONTE_PAGLIA = (1523.5, 818.0)
SOSPIRI = (1512.6, 774.0)
FINISH, LAST = (1445.0, 912.0), 251.0       # terrace off the Molo, heading for the clock tower
c1 = cross(RIALTO, AXIS, (1086, 451), RIO_A)
s1 = off(PONTE_PAGLIA, PAL, 196)
s2 = cross(s1, 164.0, FINISH, LAST)
PATH = CANAL + [(*off(RIALTO, AXIS, -36), 54), (*c1, 40), (1086, 451, 120), (1134, 514, 200), (1221, 597, 34), (1292, 499, 40), (1362, 503, 60), (1410, 566, 200),
                (*cross((1410, 566), 57, SOSPIRI, PAL), 90), (*PONTE_PAGLIA, 0), (*s1, 50), (*s2, 45), (*FINISH, 0)]
LINE = fillet(PATH, 4.0)
CUM = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(LINE, axis=0).T))])


def project(x, z):
    """Metres along LINE nearest to (x, z)."""
    d = np.diff(LINE, axis=0)
    q = np.array([x, z]) - LINE[:-1]
    t = np.clip((q * d).sum(1) / (d ** 2).sum(1), 0, 1)
    r = ((q - d * t[:, None]) ** 2).sum(1)
    i = int(r.argmin())
    return float(CUM[i] + t[i] * (CUM[i + 1] - CUM[i]))


def piece(a, b):
    """Via points of a leg between a and b metres."""
    n = max(2, int((b - a) / 8) + 1)
    t = np.linspace(a, b, n)
    return [LL(float(np.interp(v, CUM, LINE[:, 0])), float(np.interp(v, CUM, LINE[:, 1]))) for v in t]


S_SCALZI = project(96, -16)
S_RIALTO = project(*RIALTO)
S_SIGHS = project(*SOSPIRI)
S_BARETERI = project(1240, 572)
S_MARCUOLA = project(575, -150)
S_PESARO = project(838, -30)
CUTS = [0, 118, S_SCALZI + 56, S_MARCUOLA - 40, S_PESARO - 6, S_RIALTO - 128, S_RIALTO + 86, S_BARETERI + 4, S_SIGHS - 146, S_SIGHS + 92, float(CUM[-1]) - 205, float(CUM[-1])]


def legs():
    P = [piece(a, b) for a, b in zip(CUTS, CUTS[1:])]
    leg = lambda i, name, local, h, **k: dict(name=name, local=local, mode='line', via=P[i], height=h, deck=k.pop('deck', 'bridge'), **k)
    return [
        leg(0, 'Santa Lucia', 'Fondamenta dei Scalzi', 0, mix=['gauntlet']),
        leg(1, 'Ponte degli Scalzi', 'Ferrovia', LOW, ramp=26, mix=['gauntlet']),
        leg(2, 'Canal Grande', 'Canalasso', LOW, mix=['traffic', 'yard']),
        leg(3, 'Carnevale', "Festa sull'Acqua", LOW, mix=['gauntlet', 'slide']),
        leg(4, "Ca' d'Oro", 'Ponte Votivo', HUMP, ramp=84, deck='stone_arch', mix=['rail', 'gauntlet']),
        leg(5, 'Rialto', 'Riva del Vin', LOW, ramp=84, mix=['slide', 'gauntlet']),
        leg(6, 'Rio de San Salvador', 'Calli e Campielli', LOW, mix=['slide', 'gauntlet']),
        leg(7, 'Altane', 'Sora i Copi', ROOFS, ramp=150, mix=['rail', 'slide']),
        leg(8, 'Ponte dei Sospiri', 'Rio del Palazzo', LOW, ramp=150, mix=['slide', 'gauntlet']),
        leg(9, 'Bacino', 'Laguna', LOW, mix=['traffic']),
        leg(10, 'San Marco', 'Molo', LOW, mix=['gauntlet']),
    ]


ORIGIN = LL(*LINE[0])
_proj = citylib.Proj(*ORIGIN)


def route():
    """The kit's own route, so that dressing can follow it: (Route, leg ranges)."""
    wps, rng = citylib.build_route(dict(legs=legs(), theme={}), [], _proj)
    return citylib.bl.Route(wps), rng


if __name__ == '__main__':
    rt, rng = route()
    print(round(rt.s[-1]), [(l['name'], round(a), round(b)) for l, (a, b) in zip(legs(), rng)])

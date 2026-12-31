"""Rio de Janeiro: the extract, the working frame and the route.

Working frame: metres east (x) and south (z) of REF. Every street, the plan of
the aqueduct, the staircase, the tunnel and the shore were read from the
OpenStreetMap extract (ODbL).
"""
import math
import os
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, '..', '..'))
import citylib  # noqa: E402

BBOX = (-22.9368, -43.2012, -22.9052, -43.1668)
EXTRA = '''  way["highway"="steps"]({b});
  way["natural"~"^(beach|sand|coastline|bare_rock)$"]({b});
  relation["natural"~"^(beach|wood|bay)$"]({b});
  node["natural"="peak"](-22.965,-43.235,-22.895,-43.145);
  way["historic"]({b});
  way["leisure"~"^(stadium|marina|pitch|track)$"]({b});
  way["place"="square"]({b});
  way["man_made"]({b});
  way["amenity"="place_of_worship"]({b});
  way["highway"]["area"="yes"]({b});
  way["aerialway"](-22.965,-43.235,-22.895,-43.145);
  node["tourism"~"^(attraction|artwork|viewpoint)$"](-22.965,-43.235,-22.895,-43.145);
  way["tourism"]({b});
);
out geom;'''.replace('{b}', ','.join(f'{v:.5f}' for v in BBOX))
QUERY = citylib.standard_query(BBOX).replace(');\nout geom;', EXTRA)

REF = (-22.9113, -43.1930)
_M = 111320.0
_K = _M * math.cos(math.radians(REF[0]))
FRAME = citylib.Proj(*REF)


def W(x, z):
    """Working metres -> (lat, lon)."""
    return REF[0] - z / _M, REF[1] + x / _K


def fillet(knots, step=9.0):
    """Polyline through (x, z, radius) knots with rounded corners; returns the
    points and, per knot, the index where its curve ends."""
    out, ends = [knots[0][:2]], [0]
    for (ax, az, _), (bx, bz, r), (cx, cz, _) in zip(knots, knots[1:], knots[2:]):
        ux, uz, vx, vz = bx - ax, bz - az, cx - bx, cz - bz
        lu, lv = math.hypot(ux, uz), math.hypot(vx, vz)
        ux, uz, vx, vz = ux / lu, uz / lu, vx / lv, vz / lv
        turn = math.acos(max(-1, min(1, ux * vx + uz * vz)))
        t = r * math.tan(turn / 2)
        side = 1 if ux * vz - uz * vx > 0 else -1         # 1 = to the right
        px, pz = bx - ux * t, bz - uz * t
        ox, oz = px - uz * r * side, pz + ux * r * side   # centre of the curve
        n = max(2, round(r * turn / step))
        a0 = math.atan2(pz - oz, px - ox)
        out += [(ox + r * math.cos(a0 + side * turn * i / n), oz + r * math.sin(a0 + side * turn * i / n)) for i in range(n + 1)]
        ends.append(len(out) - 1)
    out.append(knots[-1][:2])
    ends.append(len(out) - 1)
    return out, ends


KNOTS = [
    (-418.0, -105.0, 0),        # Rua Marquês de Sapucaí, between sectors 4 and 5
    (-307.7, 323.6, 62),        # Praça da Apoteose
    (149.0, 205.8, 150),        # Túnel Martim de Sá -> Avenida Henrique Valadares
    (483.0, 71.3, 150),         # Praça da Cruz Vermelha
    (1010.0, 177.0, 150),       # Avenida Mem de Sá, the ramp leaves the street
    (1370.8, 66.0, 46),         # north end of the arches
    (1275.0, 431.0, 44),        # round the hill
    (1500.0, 314.4, 58),        # Escadaria -> Largo da Lapa
    (1728.0, 372.0, 110),       # Rua Teixeira de Freitas -> Praça Paris
    (2085.0, 852.0, 200),       # Marina da Glória, along the quay
    (2430.0, 1255.0, 260),      # Flamengo beach
    (2535.0, 1410.0, 0),        # terrace above the bay
]
PATH, ENDS = fillet(KNOTS)

CUM = [0.0]
for _a, _b in zip(PATH, PATH[1:]):
    CUM.append(CUM[-1] + math.dist(_a, _b))
LENGTH = CUM[-1]
START, FINISH = PATH[0], PATH[-1]
ORIGIN = W(*START)
DECK = 13.0                         # top of the aqueduct


def cut(a, b):
    """Via points of the stretch a..b of the drawn path (metres)."""
    def pt(s):
        i = max(0, min(len(CUM) - 2, next((k for k in range(len(CUM) - 1) if CUM[k + 1] >= s), len(CUM) - 2)))
        t = (s - CUM[i]) / (CUM[i + 1] - CUM[i])
        return tuple(p + (q - p) * t for p, q in zip(PATH[i], PATH[i + 1]))
    inner = [PATH[i] for i, s in enumerate(CUM) if a + 2 < s < b - 2]
    return [W(*q) for q in [pt(a), *inner, pt(b)]]


# (name, local, end of the leg in metres of the drawn path, options)
_LEGS = [
    ('Sambódromo', 'Marquês de Sapucaí', 350, dict(mix=['gauntlet', 'slide'])),
    ('Túnel do Samba', 'Túnel Martim de Sá', 900, dict(mix=['trains', 'slide'])),
    ('Praça da Cruz Vermelha', 'Avenida Henrique Valadares', 1300, dict(mix=['traffic', 'gauntlet'])),
    ('Avenida Mem de Sá', 'Lapa', 1610, dict(mix=['yard', 'slide'])),
    ('Santa Teresa', 'Bonde de Santa Teresa', 2200, dict(height=DECK, ramp=300, deck='stone_arch', mix=['slide', 'trains'])),
    ('Arcos da Lapa', 'Aqueduto da Carioca', 2494, dict(height=DECK, deck='bridge', mix=['trains', 'yard'])),
    ('Escadaria', 'Rua Manoel Carneiro', 2690, dict(height=0, ramp=160, deck='bridge', mix=['slide'])),
    ('Praça Paris', 'Passeio', 3010, dict(mix=['traffic', 'slide'])),
    ('Passarela da Glória', 'Aterro do Flamengo', 3190, dict(height=6.5, ramp=120, deck='concrete', mix=['slide'])),
    ('Marina da Glória', 'Aterro do Flamengo', 3560, dict(height=0, ramp=130, deck='concrete', mix=['yard', 'gauntlet'])),
    ('Jardim Tropical', 'Parque do Flamengo', 3830, dict(mix=['slide', 'combo'])),
    ('Praia do Flamengo', 'Baía de Guanabara', None, dict(height=10, ramp=170, deck='bridge', mix=['slide'])),
]
LEGS, _s = [], 0.0
for _n, _l, _e, _k in _LEGS:
    _e = _e or LENGTH
    LEGS.append(dict(name=_n, local=_l, mode='line', via=cut(_s, _e), **_k))
    _s = _e

if __name__ == '__main__':
    print(len(citylib.fetch(DIR, 'osm', QUERY)), 'elements,', round(LENGTH), 'm')
    for k, e in zip(KNOTS, ENDS):
        print(k, 'curve ends at', round(CUM[e]), tuple(round(v) for v in PATH[e]))

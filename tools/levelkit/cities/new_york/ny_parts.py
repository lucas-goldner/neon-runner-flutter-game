"""Landmark, vehicle and street-dressing builders for the New York level.

Everything is made of the kit's primitives (see tools/levelkit/README.md).
Dimensions come from OpenStreetMap (footprints, heights, building parts);
openings are widened where the runner passes through.
"""
import math
import random

WARM, WHITE, CYAN = '#FFD9A0', '#FFF6E0', '#27D3FF'
AMBER, GREEN = '#FFB347', '#39FF9C'
LIME, TERRA = '#B5AA94', '#C9BDA0'


# ------------------------------------------------------------- shorthands
def _p(shape, color, kw):
    d = {'shape': shape, 'color': color}
    d.update(kw)
    return d


def rnd(v):
    return [round(float(x), 2) for x in v]


def box(pos, size, color, **k):
    return _p('box', color, dict(pos=rnd(pos), size=rnd(size), **k))


def cyl(pos, r, h, color, top=None, seg=12, **k):
    d = dict(pos=rnd(pos), height=round(h, 2), seg=seg, **k)
    if top is None:
        d['r'] = r
    else:
        d['rBottom'], d['rTop'] = r, top
    return _p('cylinder', color, d)


def sph(pos, r, color, seg=8, rings=5, **k):
    return _p('sphere', color, dict(pos=rnd(pos), r=r, seg=seg, rings=rings, **k))


def gable(pos, size, color, **k):
    return _p('gable', color, dict(pos=rnd(pos), size=rnd(size), **k))


def arch(pos, size, opening, color, **k):
    return _p('arch', color, dict(pos=rnd(pos), size=rnd(size), opening=rnd(opening), **k))


def beam(a, b, thick, color, **k):
    return _p('beam', color, {'from': rnd(a), 'to': rnd(b), 'thick': thick, **k})


def lit(color, glow=1.5):
    return dict(emissive=color, glow=glow)


def rep(n, dx=0.0, dy=0.0, dz=0.0):
    return dict(repeat=dict(n=int(n), step=rnd([dx, dy, dz])))


def wall(pos, size, color, hue='#FF9A48', g0=.24, g1=.03, n=4):
    """Stone mass lit from below: `n` stacked boxes, glow fading upwards."""
    x, y, z = pos
    w, h, d = size
    e = [(k / n) ** 1.35 for k in range(n + 1)]         # thinner bands near the lamps
    return [box((x, y - h / 2 + h * (a + b) / 2, z), (w, h * (b - a), d), color,
                **lit(hue, round(g1 + (g0 - g1) * (1 - k / max(1, n - 1)) ** 1.5, 3))) for k, (a, b) in enumerate(zip(e, e[1:]))]


def round_trim(cx, y0, w, h, z, color, thick=0.35, n=10, glow=2.2):
    """Neon outline of a round-headed opening (matches the `arch` part)."""
    r = min(w / 2, h)
    pts = [(cx - w / 2, y0)] + [(cx - w / 2 * math.cos(math.pi * i / n), y0 + h - r + r * math.sin(math.pi * i / n))
                                for i in range(n + 1)] + [(cx + w / 2, y0)]
    return [beam((*a, z), (*b, z), thick, color, **lit(color, glow)) for a, b in zip(pts, pts[1:])]


def win_grid(rng, u0, u1, nu, y0, y1, ny, plane, size, color='#FFC878', glow=1.35, p=0.6, axis='x'):
    """Randomly lit office windows on a facade plane, as repeated slabs.
    axis 'x': facade spans x at z = plane; axis 'z': spans z at x = plane."""
    out = []
    du, dy = (u1 - u0) / nu, (y1 - y0) / ny
    for j in range(ny):
        i = 0
        while i < nu:
            if rng.random() < p:
                n = min(nu - i, rng.randint(1, 4))
                u, y = u0 + (i + 0.5) * du, y0 + (j + 0.5) * dy
                c = rng.choice([color, color, '#FFB95E', '#FFDDA6', '#8FC8FF'])
                k = lit(c, round(glow * rng.uniform(.6, 1.3), 2))
                if axis == 'x':
                    if n > 1:
                        k.update(rep(n, du))
                    out.append(box((u, y, plane), (size[0], size[1], 0.3), c, **k))
                else:
                    if n > 1:
                        k.update(rep(n, 0, 0, du))
                    out.append(box((plane, y, u), (0.3, size[1], size[0]), c, **k))
                i += n
            i += rng.randint(1, 2)
    return out


def us_flag(x, y, z, w=4.6, h=2.6, yaw=0.0, pole_h=6.0):
    """Flag flying along local x from a pole at (x, z); 7 coarse stripes."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def q(u):
        return x + u * c, z - u * s
    out = []
    n = 7
    a = q(w / 2)
    for i in range(n):
        col = '#E0263C' if i % 2 == 0 else '#F4F4F4'
        out.append(box((a[0], y + h - (i + 0.5) * h / n, a[1]), (w, h / n, 0.12), col, yaw=yaw, **lit(col, 0.8)))
    a = q(w * 0.2)
    out.append(box((a[0], y + h * 0.71, a[1]), (w * 0.4, h * 0.57, 0.2), '#22409A', yaw=yaw, **lit('#3358E0', 0.9)))
    if pole_h:
        out.append(cyl((x, y + h - pole_h, z), 0.12, pole_h + 0.5, '#D9DEE6', seg=6))
    return out


# --------------------------------------------------------------- downtown
def trinity():
    """Trinity Church: brownstone Gothic Revival tower + spire (86 m).
    Front (towards Broadway) at +z."""
    S, D, W = '#9A7257', '#6E4F3D', '#7E5C47'
    up = lit('#D98A4A', 0.32)
    P = [box((0, 10, -4), (15, 20, 15), S, **up),
         box((0, 25, -4), (13, 10, 13), S, **up),
         box((0, 36, -4), (11.4, 12, 11.4), S, **up),
         box((0, 20.2, -4), (15.8, 0.8, 15.8), D), box((0, 30.2, -4), (13.8, 0.8, 13.8), D),
         box((0, 41.8, -4), (12.6, 1.2, 12.6), D),
         cyl((0, 42.4, -4), 4.6, 41, W, top=0.25, seg=8, **lit('#E0954F', 0.4)),
         box((0, 85, -4), (0.35, 5.0, 0.35), '#FFD36A', **lit('#FFD36A', 2)),
         box((0, 85.6, -4), (2.2, 0.35, 0.35), '#FFD36A', **lit('#FFD36A', 2))]
    for sx in (-1, 1):
        for sz in (-1, 1):
            P += [box((sx * 6.9, 12, -4 + sz * 6.9), (2.6, 24, 2.6), D),
                  box((sx * 5.7, 33, -4 + sz * 5.7), (2.2, 18, 2.2), D),
                  cyl((sx * 5.7, 42, -4 + sz * 5.7), 1.3, 12.5, W, top=0.08, seg=6, **up)]
    for i in range(8):      # ribs glowing up the spire
        t = 2 * math.pi * (i + 0.5) / 8
        P.append(beam((4.7 * math.cos(t), 42.6, -4 + 4.7 * math.sin(t)), (0, 83, -4), 0.22, '#FFC27A', **lit('#FFC27A', 1.5)))
    # portal under a gablet, west window
    P += [gable((0, 8.2, 4.1), (9.5, 7.5, 1.2), D),
          box((0, 4.2, 3.9), (4.6, 8.4, 0.5), '#FFB45E', **lit('#FFA43C', 1.8)),
          gable((0, 8.4, 4.5), (4.6, 3.4, 0.6), '#FFB45E', **lit('#FFA43C', 1.8)),
          box((0, 17.3, 3.75), (3.4, 3.2, 0.4), '#5FB7FF', **lit('#5FB7FF', 1.6)),
          gable((0, 18.9, 3.75), (3.4, 2.4, 0.4), '#C86BFF', **lit('#C86BFF', 1.6))]
    # belfry louvres on all four faces, clock dials below them
    f = 5.75
    for dx, dz in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        for k in (-1.5, 0, 1.5):
            P.append(box((dx * f + (k if dz else 0), 36, -4 + dz * f + (k if dx else 0)),
                         (.6 if dz else .3, 7.6, .6 if dx else .3), '#FFB45E', **lit('#FFA43C', 1.3)))
        g = 6.65
        P.append(box((dx * g, 25.6, -4 + dz * g), (3.6 if dz else .3, 3.6, 3.6 if dx else .3), '#F7E3B4', **lit('#FFE6A8', 2.0)))
    P += [box((0, 26.2, 2.85), (0.25, 1.5, 0.2), '#2A1C16'), box((0.45, 25.6, 2.85), (1.0, 0.25, 0.2), '#2A1C16')]
    # nave, aisles and buttresses running back (-z)
    P += [box((0, 10.5, -31), (14, 21, 40), S, **up), gable((0, 21, -31), (15, 7.5, 40.6), '#4D4B55'),
          box((0, 6, -31), (25, 12, 39), S, **up), box((0, 12.3, -31), (25.6, 0.7, 39.6), D),
          box((0, 7, -56), (19, 14, 11), S)]
    for sx in (-1, 1):
        P += [box((sx * 12.9, 7, -14), (1.6, 14, 1.4), D, **rep(6, 0, 0, -7)),
              cyl((sx * 12.9, 14, -14), 0.8, 4.4, W, top=0.05, seg=4, **rep(6, 0, 0, -7)),
              cyl((sx * 7.1, 21, -14), 0.8, 6.0, W, top=0.05, seg=4, **rep(6, 0, 0, -7))]
        for i in range(5):
            c = ('#5FB7FF', '#C86BFF', '#FF6B7A', '#FFC84A', '#4AF0B0')[i]
            P += [box((sx * 12.65, 6.4, -17.5 - 7 * i), (0.35, 6.2, 2.4), c, **lit(c, 1.5)),
                  box((sx * 7.2, 16.4, -17.5 - 7 * i), (0.35, 4.6, 2.0), '#FFC27A', **lit('#FFB05A', 1.2))]
    return P


def st_pauls():
    """St Paul's Chapel: portico to Broadway (+z), Georgian steeple behind."""
    S, W = '#A98563', '#E9DFC8'
    up = lit('#E0A05A', 0.25)
    soft = lit('#FFE1AE', 0.55)
    win = lit('#FFB05A', 1.3)
    P = [box((0, 6, -20), (24, 12, 40), S, **up), gable((0, 12, -20), (26, 6, 42), '#4C545C'),
         gable((0, 11.3, 1), (25, 5.5, 5.5), W, **soft), box((0, 10.7, 1), (25, 1.3, 5.5), W, **soft),
         box((0, 0.4, 1.5), (25, 0.8, 7), W),
         cyl((-10.8, 0.8, 3), 0.8, 9.3, W, top=0.68, seg=10, **soft, **rep(4, 7.2)),
         box((0, 5.5, 0.15), (3.6, 7, 0.3), '#FFC27A', **lit('#FFB05A', 1.8))]
    for sx in (-1, 1):
        P += [box((sx * 12.1, 3.2, -6), (0.3, 3.4, 1.9), '#FFC27A', **win, **rep(5, 0, 0, -6.6)),
              box((sx * 12.1, 8.3, -6), (0.3, 3.6, 1.9), '#FFC27A', **win, **rep(5, 0, 0, -6.6))]
    z = -38
    P += [box((0, 12, z), (10, 24, 10), S, **up), box((0, 24.4, z), (11, .8, 11), W, **soft),
          box((0, 28.5, z), (8.2, 7.5, 8.2), W, **soft), box((0, 32.6, z), (9.2, .8, 9.2), W),
          cyl((0, 33, z), 3.6, 9, W, seg=8, **soft), cyl((0, 42, z), 4.1, .8, W, seg=8),
          cyl((0, 42.8, z), 2.7, 8, W, seg=8, **lit('#FFE1AE', 0.7)),
          cyl((0, 50.8, z), 3.0, 15, '#7FA79A', top=0.1, seg=8, **lit('#8CE0C8', 0.6)),
          sph((0, 66.3, z), 0.7, '#FFD36A', **lit('#FFD36A', 2))]
    for dx, dz in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        P.append(box((dx * 4.15, 28.6, z + dz * 4.15), (2.4 if dz else .3, 4.6, 2.4 if dx else .3), '#FFC27A', **lit('#FFB05A', 1.6)))
    return P


def cathedral_of_commerce(rng):
    """The 1913 neo-Gothic skyscraper on Broadway: cream shaft, green crown.
    Broadway front at z = 0, tower centred at z = -14."""
    T, D, G = TERRA, '#B9AD90', '#5FA58C'
    rib = '#F3EAD2'
    P = wall((0, 60, -28), (45, 120, 55), T) + wall((0, 85, -13.6), (27, 170, 27.6), T, g0=.26, g1=.07, n=5)
    P += [box((0, 182, -14), (24, 24, 24), T, **lit('#FFDFA6', 0.4)),
         cyl((0, 194, -14), 14.6, 33, G, top=3.4, seg=4, **lit('#5CFFC2', 0.55)),
         cyl((0, 227, -14), 3.3, 5, T, seg=8, **lit('#FFE9B8', 1.4)),
         cyl((0, 232, -14), 3.0, 9, G, top=0.1, seg=8, **lit('#5CFFC2', 1.2))]
    # base arcade: lit portal under a Gothic gable
    P += [box((0, 4.5, .4), (5.0, 9, 0.6), '#FFC27A', **lit('#FFB05A', 2)), gable((0, 9, .4), (5.0, 4, 0.6), '#FFC27A', **lit('#FFB05A', 2)),
          box((-19, 3.6, .1), (3.6, 7.2, 0.5), WARM, **lit('#FFCF8A', 1.4), **rep(3, 5.0)),
          box((9, 3.6, .1), (3.6, 7.2, 0.5), WARM, **lit('#FFCF8A', 1.4), **rep(3, 5.0))]
    for y, w, d, zc in ((14, 46.4, 56.4, -28), (100, 46.4, 56.4, -28), (119.4, 47, 57, -28), (169.4, 28.6, 28.6, -14), (193.4, 25.6, 25.6, -14)):
        P.append(box((0, y, zc), (w, 1.4, d), D, **lit('#FFE9B8', 0.8)))
    # vertical piers: the building's signature
    P += [box((-22, 57, .1), (0.9, 85, 0.8), rib, **lit('#FFE9B8', 0.42), **rep(3, 4.0)),
          box((14, 57, .1), (0.9, 85, 0.8), rib, **lit('#FFE9B8', 0.42), **rep(3, 4.0)),
          box((-13.2, 92, .4), (1.1, 154, 1.0), rib, **lit('#FFE9B8', 0.5), **rep(7, 4.4)),
          box((-11.6, 181.5, -1.8), (0.9, 23, 0.6), rib, **lit('#FFE9B8', 0.8), **rep(7, 3.87))]
    P += win_grid(rng, -13.2, 13.2, 6, 18, 166, 24, .3, (2.2, 3.0), p=0.55, glow=1.3)
    for sx in (-1, 1):
        P += win_grid(rng, sx * 18 - 4, sx * 18 + 4, 2, 18, 98, 13, 0, (2.0, 3.0), p=0.5)
        if sx < 0:          # south side only: nobody sees the north flank
            P += win_grid(rng, -26, -2, 5, 122, 166, 7, sx * 13.6, (1.7, 3.0), p=0.5, axis='z')
            P += win_grid(rng, -54, -2, 9, 18, 98, 12, sx * 22.6, (2.2, 3.0), p=0.45, axis='z')
        for sz in (-1, 1):
            zz = -14 + sz * 12
            P += [cyl((sx * 12, 168, zz), 1.9, 7, T, seg=8, **lit('#FFE9B8', .5)),
                  cyl((sx * 12, 175, zz), 2.0, 7, G, top=0.1, seg=8, **lit('#5CFFC2', 0.9)),
                  cyl((sx * 10.5, 194, -14 + sz * 10.5), 2.3, 14, T, seg=8, **lit('#FFE9B8', .7)),
                  cyl((sx * 10.5, 208, -14 + sz * 10.5), 2.4, 8, G, top=0.1, seg=8, **lit('#5CFFC2', 1.1))]
    for dx, dz in ((0, 1), (1, 0), (0, -1), (-1, 0)):      # dormers on the copper roof
        for y, r in ((199, 9.7), (208, 7.6), (217, 5.4)):
            P.append(box((dx * r, y, -14 + dz * r), (2.6, 3.4, 2.6), '#FFE9B8', **lit('#FFD27A', 2)))
    return P


def city_hall(rng):
    """City Hall: white French Renaissance palace, domed cupola, Justice."""
    W = '#F1EBDA'
    up = lit('#FFE9C4', 0.42)
    P = [box((0, 6.8, 0), (40, 13.6, 17), W, **up), box((-29, 6.8, 3), (18, 13.6, 27), W, **up), box((29, 6.8, 3), (18, 13.6, 27), W, **up),
         box((0, 14, 0), (40, .8, 18), W), box((-29, 14, 3), (19, .8, 28), W), box((29, 14, 3), (19, .8, 28), W),
         box((0, 17, -1), (18, 5, 10), W, **up),
         box((0, 0.8, 13), (26, 1.6, 9), W), box((0, 1.9, 11), (22, 2.2, 6), W), box((0, 7.6, 10.4), (18, 1, 4.5), W),
         cyl((-8, 2.8, 12), 0.5, 4.6, W, seg=8, **up, **rep(6, 3.2)),
         cyl((0, 19.5, 0), 4.4, 1.4, W, seg=8), cyl((0, 20.9, 0), 3.2, 6, W, seg=12, **lit('#FFE9C4', 0.9)),
         cyl((0, 26.9, 0), 3.8, .6, W, seg=12),
         _p('sphere', '#9FB8B0', dict(pos=[0, 27.5, 0], r=3.1, half=True, seg=12, rings=4, **lit('#BFFFE6', .6))),
         cyl((0, 30.3, 0), .7, 2.2, W, seg=6), cyl((0, 32.5, 0), .55, 2.6, '#FFD36A', top=.25, seg=6, **lit('#FFD36A', 1.6)),
         sph((0, 35.4, 0), .4, '#FFD36A', **lit('#FFD36A', 1.6))]
    P += [box((-16, 10.6, 8.6), (1.8, 3.2, .3), WARM, **lit(WARM, 1.3), **rep(9, 4))]
    for sx in (-1, 1):
        P += [box((sx * 29 - 6, y, 16.6), (1.8, 3.2, .3), WARM, **lit(WARM, 1.3), **rep(5, 3)) for y in (3.6, 10)]
        P += us_flag(sx * 12, 19.4, -1, 4.2, 2.4)
    return P


def municipal(rng):
    """Municipal Building: Chambers Street runs through the triumphal arch.
    Local z = running direction, z = 6 under the tower."""
    L, D, EF = LIME, '#A89A80', '#EFE6D0'
    up = lit('#FF9A48', 0.05)
    P = [arch((0, 0, 7), (56, 32, 32), (15.6, 24), L, seg=10, **lit('#FF9A48', .22))]      # vault
    P += wall((0, 69.5, 7), (56, 75, 32), L, g0=.16)                                        # centre block
    for sx in (-1, 1):
        P += wall((sx * 43, 53.5, -3), (30, 107, 54), L, n=5)                   # wings embrace the forecourt
        P += [box((sx * 43, 109, -3), (26, 5, 46), L, **up), gable((sx * 43, 111.5, -3), (24, 5, 40), '#6B7F78'),
              # Corinthian screen across the forecourt
              cyl((sx * 12.2, 3, -28), 1.25, 17.5, EF, top=1.05, seg=10, **lit('#FFE2B0', 0.5), **rep(4, sx * 5.0)),
              box((sx * 18.4, 1.5, -28), (19, 3, 5), D), box((sx * 18.4, 22.5, -28), (19.2, 4, 4.4), L, **lit('#FFE2B0', 0.35)),
              box((sx * 18.4, 24.8, -28), (19.6, .8, 5.2), D)]
    P += [arch((0, 0, -28), (18, 27, 5), (15.6, 23), L, seg=10, **lit('#FFE2B0', 0.35)), box((0, 27.8, -28), (19.5, 1.6, 6), D),
          box((0, 30.2, -28), (13, 3.4, 3), L, **lit('#FFE2B0', 0.5))]
    # neon outlines of the arches and the lit vault
    P += round_trim(0, 0, 15.6, 23, -30.7, AMBER, 0.45)
    P += round_trim(0, 0, 15.4, 23.9, -9.3, CYAN, 0.4)
    for z in (-1, 7, 15):
        P += round_trim(0, 0, 15.3, 23.8, z, '#FFC27A', 0.28, glow=1.8)
    P += round_trim(0, 0, 15.6, 24, 23.3, AMBER, 0.45)
    corn = lit('#FFE2B0', 0.45)
    for y, dw in ((29, 1.2), (88, 1.2), (106.5, 3.2)):
        P += [box((0, y, 6), (56 + dw, 1.3, 32 + dw), D, **corn)]
        P += [box((sx * 43, y, -3), (30 + dw, 1.3, 54 + dw), D, **corn) for sx in (-1, 1)]
    # crown colonnade below the main cornice
    for sx in (-1, 1):
        P.append(box((sx * 43 - 12.5, 97.5, -30.4), (1.1, 16, .7), EF, **lit('#FFE2B0', 0.6), **rep(9, 3.1)))
    P.append(box((-24, 97.5, -9.4), (1.1, 16, .7), EF, **lit('#FFE2B0', 0.6), **rep(16, 3.2)))
    P += win_grid(rng, -26, 26, 14, 32, 86, 13, -9.2, (1.9, 2.5), p=0.62)
    for sx in (-1, 1):
        P += win_grid(rng, sx * 43 - 14, sx * 43 + 14, 8, 10, 86, 17, -30.2, (1.9, 2.5), p=0.6)
        P += win_grid(rng, -28, -10, 5, 32, 86, 12, sx * 27.8, (1.9, 2.5), p=0.5, axis='z')
    # the wedding-cake tower
    G = lit('#FFE2B0', 0.55)
    HOT = lit('#FFD08A', .7)
    P += [box((0, 115, 6), (37, 16, 34), L, **G), box((0, 123.4, 6), (39, 1.2, 36), D, **G),
          cyl((0, 124, 6), 10.4, 22.5, L, seg=16, **HOT), cyl((0, 146.5, 6), 12.6, 2, D, seg=16, **G),
          cyl((0, 148.5, 6), 6.4, 14.5, L, seg=14, **HOT), cyl((0, 163, 6), 7.8, 1.6, D, seg=14, **G),
          cyl((0, 164.6, 6), 4.2, 5, L, seg=12, **lit('#FFD08A', .9)),
          cyl((0, 169.6, 6), 4.2, 7.5, '#8FA89C', top=.8, seg=12, **lit('#FFE2B0', .8)),
          cyl((0, 124, 0), .75, 22.5, '#F6EEDA', seg=6, **lit('#FFE9C4', .9), around=dict(n=16, r=11.8, rz=11.8, center=[0, 6])),
          cyl((0, 148.5, 0), .5, 14.5, '#F6EEDA', seg=6, **lit('#FFE9C4', 1), around=dict(n=12, r=7.3, rz=7.3, center=[0, 6]))]
    P += [box((-15, 115, -11.2), (1.6, 11, .4), WARM, **lit(WARM, 1.2), **rep(9, 3.75))]
    for sx in (-1, 1):
        for sz in (-1, 1):
            z = 6 + sz * 14
            P += [cyl((sx * 15.6, 124, z), 3.2, 12, L, seg=10, **G), cyl((sx * 15.6, 136, z), 2.2, 4, L, seg=10, **lit('#FFD08A', 1.2)),
                  cyl((sx * 15.6, 140, z), 2.6, 5, '#8FA89C', top=.1, seg=10, **G)]
    # gilded figure on top
    AU = lit('#FFC21A', 2)
    P += [sph((0, 177.8, 6), 1.1, '#FFD23A', **AU), cyl((0, 178.6, 6), .9, 4.2, '#FFD23A', top=.45, seg=8, **AU),
          sph((0, 183.4, 6), .62, '#FFD23A', **AU), beam((0, 182, 6), (-2.4, 184.6, 6), .35, '#FFD23A', **AU),
          beam((0, 182, 6), (1.6, 180, 6), .35, '#FFD23A', **AU)]
    return P


def downtown_spire():
    """541 m chamfered-glass skyscraper of the rebuilt trade center."""
    a = 31.0
    P = [_p('prism', '#7F9DBD', dict(points=[[-a, -a], [a, -a], [a, a], [-a, a]], y0=0, y1=56, **lit('#7FC7FF', .35)))]
    secs = 6                      # square base chamfers into a rotated square top
    for k in range(secs):
        c = a * max(.05, min(.95, (k + .5) / secs))
        ring = [(-a, -a + c), (-a + c, -a), (a - c, -a), (a, -a + c), (a, a - c), (a - c, a), (-a + c, a), (-a, a - c)]
        P.append(_p('prism', '#5B7FA6', dict(points=[rnd(q) for q in ring], y0=round(56 + 361 * k / secs, 1),
                                             y1=round(56 + 361 * (k + 1) / secs, 1), metal=.6, rough=.15,
                                             **lit('#3E86C8', round(.22 + .1 * (k % 2), 2)))))
    for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):      # facet edges drawn as light
        for q in (-1, 1):
            P.append(beam((sx * a + (q * a if sz else 0), 56, sz * a + (q * a if sx else 0)), (sx * a, 417, sz * a), .9, '#CFEFFF',
                          **lit('#9FDBFF', 1.5)))
    P += [cyl((0, 417, 0), 20, 4, '#CFEFFF', seg=16, **lit('#CFEFFF', 1.6)),
          cyl((0, 421, 0), 2.6, 120, '#DDE9F5', top=.4, seg=8, **lit('#BFE6FF', 1.1)), sph((0, 541, 0), 1.8, '#FF5A4A', **lit('#FF3A2A', 3))]
    return P


# ---------------------------------------------------------- elevated station
def el_station(L=94.0):
    """1900s elevated station: side platforms, green canopies, globe lamps.
    Built around the track (y = 0 on the deck), the hero runs through."""
    G, DG, W = '#3E8F6E', '#24503F', '#8A5E3B'
    P = []
    n = int(L // 8)
    z0 = -L / 2
    for sx in (-1, 1):
        P += [box((sx * 9.1, 0.55, 0), (4.4, 1.1, L), '#6B7480'), box((sx * 9.1, 1.14, 0), (4.4, .12, L), W),
              box((sx * 6.98, 1.2, 0), (.35, .1, L), '#FFD23A', **lit('#FFD23A', 1.8)),
              box((sx * 11.1, 2.3, 0), (.16, 2.3, L), DG, **lit('#2E7D5F', .3)),
              box((sx * 11.0, 2.6, z0 + 6), (.2, 1.1, 5.4), WARM, **lit(WARM, 1.5), **rep(n - 1, 0, 0, 8)),
              box((sx * 9.2, 4.95, 0), (4.5, .28, L), G, **lit('#39C990', .22)),
              box((sx * 6.95, 4.85, 0), (.22, .8, L), '#7FE3BE', **lit('#39FFB0', 1.0)),
              gable((sx * 9.2, 5.1, 0), (4.5, 1.1, L), DG),
              cyl((sx * 8.6, 1.2, z0 + 3), .17, 3.7, DG, seg=6, **rep(n, 0, 0, 8)),
              beam((sx * 8.6, 3.7, z0 + 3), (sx * 7.1, 4.8, z0 + 3), .14, G, **rep(n, 0, 0, 8)),
              box((sx * 8.0, 4.7, z0 + 7), (.25, .12, 2.4), WHITE, **lit(WHITE, 2.4), **rep(n - 1, 0, 0, 8)),
              sph((sx * 7.35, 3.0, z0 + 1), .42, GREEN, **lit(GREEN, 2.6), **rep(2, 0, 0, L - 2)),
              cyl((sx * 7.35, 1.2, z0 + 1), .09, 1.5, DG, seg=6, **rep(2, 0, 0, L - 2)),
              # blank enamel name boards and benches
              box((sx * 10.95, 3.75, z0 + 14), (.2, .7, 4.2), '#1C2B6B', **lit('#3C5BFF', 1.2), **rep(5, 0, 0, 16)),
              box((sx * 10.3, 1.75, z0 + 18), (.6, .14, 2.6), W, **rep(5, 0, 0, 16))]
    for z in (z0 + 4, L / 2 - 4):        # lattice crossovers high above the track
        P += [box((0, 7.6, z), (23, .3, 3.2), '#4B5663'), box((0, 10.6, z), (24, .3, 3.8), DG), gable((0, 10.7, z), (24, 1.4, 3.8), G)]
        for q in (-1.5, 1.5):
            P += [box((0, 9.0, z + q), (22.6, 1.3, .1), WARM, **lit(WARM, 1.1)), box((0, 7.9, z + q), (23, .5, .2), G, **lit('#39FFB0', .5)),
                  box((-11, 9.1, z + q), (.25, 2.8, .25), DG, **rep(12, 2))]
        P += [box((sx * 10.9, 4.4, z), (.5, 6.6, 3.0), DG) for sx in (-1, 1)]
    return P


# --------------------------------------------------------- Brooklyn Bridge
def bb_tower(D, side, half=6.7):
    """Granite tower with two pointed arches; the track uses the arch at
    x = -9. `D` = deck height. Local z = axis of the bridge."""
    S, S2, C = '#BBA588', '#A8937A', '#CDB99C'
    up = lit('#E89A4E', 0.30)
    warm = lit('#E89A4E', 0.18)
    PI, PO, OUT = 9 - half, 9 + half, 21.8       # pier faces, outer edge
    spring, R = D + 20.5, 2 * half
    rise = math.sqrt(R * R - half * half)
    apex, wall = spring + rise, D + 42.0

    def halfwidth(h):       # of the pointed opening, h above the springing
        return max(0.0, math.sqrt(max(0.0, R * R - h * h)) - half)
    P = [box((0, 3, 0), (50, 6, 24), '#6E6558'), box((0, 6.3, 0), (48, .6, 22), S2),
         box((0, 6.5 + (D - 7.4) / 2, 0), (2 * OUT + 1.6, D - 7.4, 17), S, **warm),
         box((0, 14, 0), (2 * OUT + 2.4, .9, 17.8), C), box((0, D - 1.6, 0), (2 * OUT + 2.6, 1.2, 18), C, **up)]
    # three piers with buttresses
    for x, w in ((0, 2 * PI), (-(PO + OUT) / 2, OUT - PO), ((PO + OUT) / 2, OUT - PO)):
        P += [box((x, (D + wall) / 2, 0), (w, wall - D, 13), S, **up)]
        for sz in (-1, 1):
            bw = w * .52
            P += [box((x, D + 11, sz * 7.2), (bw, 22, 2.0), S2, **up), box((x, D + 22.4, sz * 7.2), (bw + .5, .8, 2.4), C),
                  box((x, D + 31, sz * 6.9), (bw, 17, 1.4), S2, **up)]
    # spandrels: masonry courses following the pointed arcs
    n = 11
    for sx in (-1, 1):
        for k in range(n):
            y0, y1 = spring + rise * k / n, spring + rise * (k + 1) / n
            hw = (halfwidth(y0 - spring) + halfwidth(y1 - spring)) / 2
            fill = half - hw
            if fill > .12:
                P += [box((sx * 9 + q * (hw + fill / 2), (y0 + y1) / 2, 0), (fill, y1 - y0 + .02, 12.2), S, **up) for q in (-1, 1)]
    P += [box((0, (apex + wall) / 2 - .2, 0), (2 * OUT, wall - apex + .6, 12.8), S, **up)]
    # cornices, blind arcade and cap
    P += [box((0, wall + .4, 0), (2 * OUT + 2, 1.2, 15.4), C, **lit('#FFB468', .5)), box((0, wall + 2.6, 0), (2 * OUT - .6, 3.4, 13), S, **up),
          box((0, wall + 4.9, 0), (2 * OUT + 2.6, 1.3, 16), C, **lit('#FFB468', .6)), box((0, wall + 6.0, 0), (2 * OUT + .6, 1.0, 14), S2)]
    P += [box((-19, wall + 2.4, sz * 6.8), (1.4, 2.6, .8), C, **rep(9, 4.75)) for sz in (-1, 1)]
    # neon voussoirs on both faces
    near, far = (AMBER, CYAN) if side < 0 else (CYAN, AMBER)
    for sx in (-1, 1):
        for z, col in ((-6.9, near), (6.9, far)):
            for q in (-1, 1):
                pts = [(sx * 9 + q * half, D + .2)] + [(sx * 9 + q * halfwidth(rise * k / 9), spring + rise * k / 9) for k in range(10)]
                P += [beam((a[0], a[1], z), (b[0], b[1], z), .42, col, **lit(col, 2.4)) for a, b in zip(pts, pts[1:])]
        # floodlights at the pier feet washing the arches
        P += [box((sx * 9 + q * (half - .15), D + .9, z), (.3, .7, 1.2), '#FFE0AE', **lit('#FFC27A', 3)) for q in (-1, 1) for z in (-4, 4)]
        P += [cyl((sx * 17.6, wall + 6.5, 0), 1.6, 1.4, C, seg=10)]
    P += [sph((x, wall + 7.6, 0), .5, '#FF5A4A', **lit('#FF3A2A', 3)) for x in (-20, 20)]
    P += us_flag(0, wall + 13.5, 0, 10.0, 5.8, yaw=205, pole_h=13.5)
    return P


def bb_spans(yt, L1, LM, L2, D, flat_to):
    """Deck, trusses, promenade, four cable planes. z = t - LM/2, t = metres
    after the Manhattan tower; yt(t) = track height; the track is at x = -9."""
    def Z(t):
        return t - LM / 2
    STEEL, CAB = '#8E7E68', '#C6D3E2'
    TAN = lit('#D9A46A', .22)
    WIRE, STAY, ROPE = lit('#9FD0FF', .5), lit('#FFD9A0', .6), lit('#7FC4FF', .55)
    planes = (-17.7, -1.75, 1.75, 17.7)
    top, mid = D + 44.0, D + 2.4
    ye = yt(LM + L2)
    P = []

    def cy(t):
        if t < 0:
            u = 1 + t / L1
            return (D + 1.5) + (top - D - 1.5) * u - 4 * 9.0 * u * (1 - u)
        if t <= LM:
            return mid + (top - mid) * ((t - LM / 2) / (LM / 2)) ** 2
        u = (t - LM) / L2
        return top + (ye + 1.5 - top) * u - 4 * 9.0 * u * (1 - u)

    # main cables + necklace lights
    ts = [-L1 + L1 * i / 18 for i in range(18)] + [LM * i / 32 for i in range(32)] + [LM + L2 * i / 18 for i in range(19)]
    for x in planes:
        P += [beam((x, cy(a), Z(a)), (x, cy(b), Z(b)), .62, CAB, **ROPE) for a, b in zip(ts, ts[1:])]
    t = -L1 + 6
    while t < LM + L2:
        P += [box((x, cy(t) + .75, Z(t)), (.55, .55, .55), WHITE, **lit('#FFF2CC', 3)) for x in planes]
        t += 20.0
    # vertical suspenders
    t = -L1 + 8
    while t < LM + L2 - 4:
        if min(abs(t), abs(t - LM)) > 9 and cy(t) - yt(t) > 3:
            P += [beam((x, yt(t) + .3, Z(t)), (x, cy(t), Z(t)), .15, CAB, **WIRE) for x in planes]
        t += 12.0
    # diagonal stays: the fan that makes the bridge
    for t0 in (0, LM):
        for sg in (-1, 1):
            for k in range(1, 12):
                t = t0 + sg * k * 12.0
                P += [beam((x, top - 1.5, Z(t0 + sg * 5)), (x, yt(t) + .6, Z(t)), .16, CAB, **STAY) for x in planes]
    # --- level part: repeated pieces
    f0 = -L1
    B = 11.0                                  # truss bay
    N = 3 * int((flat_to - f0) // (3 * B))
    F = f0 + B * N
    by3 = rep(N // 3, 0, 0, 3 * B)            # long members, three bays each
    by1 = rep(N, 0, 0, B)
    m, ml = Z(f0 + 1.5 * B), 3 * B + .05
    trusses = [(-17.9, 3.6), (17.9, 3.6), (-2.1, 2.5), (2.1, 2.5)]
    for x, h in trusses:
        P += [box((x, D + h, m), (.42, .42, ml), STEEL, **TAN, **by3), box((x, D - .1, m), (.42, .5, ml), STEEL, **TAN, **by3),
              box((x, D + h / 2, Z(f0)), (.24, h, .24), STEEL, **TAN, **(by1 if abs(x) > 5 else rep(N // 2, 0, 0, 2 * B)))]
        if abs(x) > 5:
            P += [beam((x, D, Z(f0)), (x, D + h, Z(f0 + B)), .22, STEEL, **TAN, **by1),
                  beam((x, D + h, Z(f0)), (x, D, Z(f0 + B)), .22, STEEL, **TAN, **by1),
                  box((x + (.3 if x < 0 else -.3), D + h + .1, m), (.12, .14, ml), '#FF7A3A', **lit('#FF6A2A', 1.9), **by3)]
    P += [box((9.9, D - .75, m), (15.6, .7, ml), '#39414D', **by3),            # oncoming roadway
          box((-16.9, D - .75, m), (2.0, .7, ml), '#39414D', **by3), box((0, D - 3.2, m), (.8, 4.2, ml), STEEL, **by3),
          box((-17.9, D - 2.6, m), (.5, 3.6, ml), STEEL, **TAN, **by3), box((17.9, D - 2.6, m), (.5, 3.6, ml), STEEL, **TAN, **by3),
          box((0, D - 4.6, Z(f0)), (36, .5, .6), STEEL, **by3),
          box((0, D + 2.7, m), (3.9, .22, ml), '#A0713F', **lit('#C98A4B', .3), **by3),   # wooden promenade
          box((-1.95, D + 3.75, m), (.1, .1, ml), '#7FE3FF', **lit(CYAN, 1.6), **by3),
          box((1.95, D + 3.75, m), (.1, .1, ml), '#7FE3FF', **lit(CYAN, 1.6), **by3)]
    nl = int((F - f0) // 32)
    P += [box((0, D + 4.6, Z(f0 + 12)), (.18, 3.6, .18), '#2B313B', **rep(nl, 0, 0, 32)),
          box((0, D + 6.6, Z(f0 + 12)), (.6, .7, .6), WHITE, **lit('#FFE6B0', 3), **rep(nl, 0, 0, 32))]
    P += [box((x, D - .36, Z(f0 + 4)), (.18, .06, 3.2), '#FFFFFF', **lit('#FFFFFF', .7), **rep(int((F - f0) // 18), 0, 0, 18)) for x in (7.5, 12.5)]
    # --- sloping Brooklyn side span: pieces follow the track height
    t = F
    while t < LM + L2 - 1:
        u = min(t + 16, LM + L2)
        a, b, za, zb = yt(t), yt(u), Z(t), Z(u)
        for x, h in trusses:
            P += [beam((x, a + h, za), (x, b + h, zb), .42, STEEL, **TAN), beam((x, a - .1, za), (x, b - .1, zb), .5, STEEL, **TAN),
                  beam((x, a, za), (x, a + h, za), .24, STEEL, **TAN)]
            if abs(x) > 5:
                P += [beam((x, a, za), (x, b + h, zb), .2, STEEL, **TAN), beam((x, a + h, za), (x, b, zb), .2, STEEL, **TAN),
                      beam((x, a + h + .3, za), (x, b + h + .3, zb), .14, '#FF7A3A', **lit('#FF6A2A', 1.9))]
        P += [beam((4.05 + 3.9 * k, a - 2.35, za), (4.05 + 3.9 * k, b - 2.35, zb), 3.92, '#39414D') for k in range(4)]
        P += [beam((q, a + 2.4, za), (q, b + 2.4, zb), .8, '#A0713F', **lit('#C98A4B', .3)) for q in (-1.6, -.8, 0, .8, 1.6)]
        P += [beam((q, a + 3.75, za), (q, b + 3.75, zb), .1, '#7FE3FF', **lit(CYAN, 1.6)) for q in (-1.95, 1.95)]
        t = u
    # oncoming traffic on the other roadway
    rng = random.Random(4)
    t = -L1 + 20
    while t < LM + L2 - 20:
        x, y = rng.choice((5.0, 10.0, 15.0)), yt(t) - .4
        c = rng.choice(('#FFC629', '#FFC629', '#D7DEE8', '#28303C', '#8E1F2D'))
        P += [box((x, y + .75, Z(t)), (1.9, .8, 4.5), c, **lit(c, .25)), box((x, y + 1.4, Z(t) + .2), (1.6, .6, 2.2), '#1A2230'),
              box((x, y + .8, Z(t) - 2.3), (1.7, .22, .1), WHITE, **lit(WHITE, 3)), box((x, y + .85, Z(t) + 2.3), (1.7, .18, .1), '#FF2A2A', **lit('#FF2A2A', 2.4))]
        t += rng.uniform(34, 58)
    return P


# -------------------------------------------------------- Manhattan Bridge
def mb_tower(planes=(-2.6, 2.6)):
    """102 m riveted-steel tower: four legs, arches, latticework, globes."""
    B, B2, LT = '#7FA6CC', '#5F86AC', '#A9D4FF'
    up = lit('#4E9BE6', .42)
    P = [box((0, 4, 0), (46, 8, 20), '#9C9280', **lit('#FFB468', .18)), box((0, 8.4, 0), (47.5, 1, 21.5), '#B5AA95')]
    legs = (-17.4, -6.9, 6.9, 17.4)
    for x in legs:
        P += [box((x, 11, 0), (4.0, 5, 9.5), B2, **up), box((x, 53, 0), (2.7, 88, 6.6), B, **up)]
        P += [box((x, 54, sz * 3.45), (.5, 86, .25), LT, **lit('#6FC4FF', 1.9)) for sz in (-1, 1)]
    ys = [13.5, 24, 34.5] + [47 + 9.6 * i for i in range(6)]      # lattice in the outer bays
    for sx in (-1, 1):
        for z in planes:
            for a, b in zip(ys, ys[1:]):
                if a != 34.5:
                    P += [beam((sx * 8.2, a, z), (sx * 16.1, b, z), .75, B, **up), beam((sx * 16.1, a, z), (sx * 8.2, b, z), .75, B, **up)]
        P += [box((sx * 12.15, y, 0), (8.2, 1.3, 5.6), B2, **up) for y in ys]
    # centre bay: the famous arch below the deck, tall portal above it
    P += [arch((0, 25.5, 0), (11.4, 10.5, 5.4), (10.4, 8.0), B, seg=12, **up), box((0, 47.4, 0), (11.4, 2.4, 5.6), B2, **up),
          arch((0, 74, 0), (11.4, 22, 5.4), (10.4, 16.5), B, seg=12, **up)]
    for z in (-2.95, 2.95):
        P += round_trim(0, 25.5, 10.6, 8.1, z, LT, .4, 12, 2.4) + round_trim(0, 74, 10.6, 16.6, z, LT, .4, 12, 2.4)
    for sx in (-1, 1):
        P += [beam((sx * 5.5, 49, 0), (-sx * 5.5, 60.5, 0), .7, B, **up), beam((sx * 5.5, 60.5, 0), (-sx * 5.5, 72, 0), .7, B, **up)]
    P += [box((0, 60.5, 0), (11.4, .9, 5), B2, **up), box((0, 73, 0), (11.4, 1.4, 5.4), B2, **up)]
    # crown
    P += [box((0, 97.3, 0), (42, 2.2, 9.4), B, **up), box((0, 98.8, 0), (44, .8, 11), LT, **lit('#8FD0FF', 1.3)),
          box((0, 100.2, 0), (12, 2.2, 6), B, **up), box((0, 101.7, 0), (13.4, .7, 7), LT, **lit('#8FD0FF', 1.1))]
    P += [box((-19, 95.4, sz * 3.9), (1.0, 1.8, .8), LT, **lit('#8FD0FF', .8), **rep(15, 2.71)) for sz in (-1, 1)]
    for x in legs:
        P += [cyl((x, 99.2, 0), 2.0, 2.0, B2, top=1.3, seg=8, **up), sph((x, 102.9, 0), 1.9, '#CDEBFF', seg=10, rings=6, **lit('#BFE6FF', 1.5)),
              cyl((x, 104.6, 0), .35, 3.0, LT, top=.05, seg=6, **lit('#CDEBFF', 2))]
    return P


def mb_spans(LS, LM):
    """Two-level deck with subway trains, four cables and hangers.
    z = 0 at the Brooklyn tower, +z towards Manhattan."""
    B, B2, CAB = '#6E93B8', '#4E7296', '#BFD6EE'
    up = lit('#3E8AD6', .3)
    xs = (-17.4, -6.9, 6.9, 17.4)
    top, mid = 99.0, 50.0
    z0 = -LS
    n = 2 * int((LS + LM) // 28)
    by2, by1 = rep(n // 2, 0, 0, 28), rep(n, 0, 0, 14)         # 14 m truss bays
    P = [box((0, 45.4, z0 + 14), (35, .8, 28.05), '#3A4452', **by2), box((0, 37.4, z0 + 14), (37, .8, 28.05), '#323B48', **by2)]
    for x in (-18.4, 18.4):
        P += [box((x, 46, z0 + 14), (.9, 1.2, 28.05), B, **up, **by2), box((x, 37, z0 + 14), (.9, 1.2, 28.05), B, **up, **by2),
              box((x, 41.5, z0), (.6, 8.2, .6), B, **up, **by1), beam((x, 37.4, z0), (x, 45.6, z0 + 14), .5, B, **up, **by1),
              box((x * 1.03, 46.9, z0 + 14), (.2, .25, 28.05), CYAN, **lit(CYAN, 2.2), **by2),
              box((x, 48.6, z0 + 5), (.7, .7, .7), WHITE, **lit('#FFE6B0', 3), **by2), box((x, 47.4, z0 + 5), (.2, 2.2, .2), B2, **by2)]

    def cy(z):
        if z < 0:
            u = 1 + z / LS
            return 27 + (top - 27) * u - 4 * 6.0 * u * (1 - u)
        return mid + (top - mid) * ((z - LM / 2) / (LM / 2)) ** 2
    zs = [-LS + LS * i / 10 for i in range(10)] + [LM * i / 26 for i in range(27)]
    for x in xs:
        P += [beam((x, cy(a), a), (x, cy(b), b), .8, CAB, **lit('#6FB8FF', .7)) for a, b in zip(zs, zs[1:])]
        z = -LS + 12
        while z < LM:
            P.append(box((x, cy(z) + .9, z), (.7, .7, .7), WHITE, **lit('#EAF6FF', 3)))
            if abs(z) > 6 and cy(z) > 48:
                P.append(beam((x, 45.8, z), (x, cy(z), z), .2, CAB, **lit('#8FC8FF', .45)))
            z += 20
    # subway trains crossing on the outer tracks
    for x, z, k in ((-14.6, -110, 7), (14.6, 60, 8)):
        P += [box((x, 39.9, z), (2.9, 3.2, 17.4), '#C9D2DC', metal=.7, rough=.3, **rep(k, 0, 0, 18)),
              box((x * 1.105, 40.5, z), (.2, 1.1, 15.8), '#FFE9B8', **lit('#FFE9B8', 2.2), **rep(k, 0, 0, 18))]
    return P


def mb_anchorage():
    """Granite anchorage on Water Street with its pedestrian archway."""
    S = '#A89C86'
    P = [arch((0, 0, 0), (56, 24, 52), (15, 16), S, seg=10, **lit('#FFB468', .2)), box((0, 25, 0), (58, 2, 54), '#B9AD97'),
         box((0, 17.6, 0), (57.4, .9, 53.4), '#B9AD97')]
    for z in (-26.3, 26.3):
        P += round_trim(0, 0, 15, 16, z, AMBER, .4, 10, 2.2)
        P += [box((sx * 20, 10, z), (4.5, 16, 1.2), '#97896F') for sx in (-1, 1)]
    return P


def midtown_spire(wide=1.3):
    """Art-deco Midtown tower with setbacks, lit crown and mast (443 m),
    `wide` times fatter than the real one so it reads from across the river."""
    L = '#C9C2B4'
    up = lit('#C9D8FF', .28)
    P = [box((0, 12, 0), (129, 24, 57), L, **up), box((0, 50, 0), (100, 100, 50), L, **up), box((0, 95, 0), (80, 70, 46), L, **up),
         box((0, 175, 0), (57, 290, 41), L, **up), box((0, 160, 0), (41, 320, 50), L, **up), box((0, 301, 0), (46, 38, 36), L, **up)]
    P += [box((-24, 170, sz * 20.8), (2.2, 270, .6), '#FFE9B8', **lit('#FFE2A8', .9), **rep(9, 6)) for sz in (-1, 1)]
    P += [box((-16, 165, sz * 25.3), (2.4, 290, .6), '#FFE9B8', **lit('#FFE2A8', 1.0), **rep(6, 6.4)) for sz in (-1, 1)]
    c1, c2, c3 = '#FF7A1A', '#FFFFFF', '#2F7BFF'
    P += [box((0, 311, 0), (47.5, 20, 38), c1, **lit(c1, 1.6)), box((0, 326, 0), (34, 12, 28), c2, **lit(c2, 1.7)),
          cyl((0, 332, 0), 9.5, 38, c3, top=7.5, seg=8, **lit(c3, 1.9)), cyl((0, 370, 0), 8, 11, c2, top=3, seg=8, **lit(c2, 2)),
          cyl((0, 381, 0), 2.6, 62, '#E8EEF6', top=.6, seg=6, **lit('#FF6A4A', 1.4)), sph((0, 443, 0), 3, '#FF5A4A', **lit('#FF3A2A', 3))]
    for p in P:
        if p['shape'] == 'box':
            p['size'] = rnd((p['size'][0] * wide, p['size'][1], p['size'][2] * wide))
            p['pos'] = rnd((p['pos'][0] * wide, p['pos'][1], p['pos'][2] * wide))
            if 'repeat' in p:
                p['repeat']['step'][0] = round(p['repeat']['step'][0] * wide, 2)
        elif 'rBottom' in p:
            p['rBottom'], p['rTop'] = round(p['rBottom'] * wide, 2), round(p['rTop'] * wide, 2)
    return P


# ------------------------------------------------------------------- DUMBO
def clock_tower(rng):
    """Clocktower Building, Main Street: four giant glowing dials."""
    C, D = '#A89A80', '#A8997C'
    dial = lit('#FFE9B0', 2.2)
    P = wall((0, 30, 0), (44, 60, 62), C, n=4) + [box((0, 61, 0), (46, 2, 64), D, **lit('#FFC98A', .5)),
         box((0, 70, 0), (18, 20, 18), C, **lit('#FFC98A', .4)), box((0, 80.6, 0), (20, 1.4, 20), D, **lit('#FFC98A', .8)),
         cyl((0, 81.3, 0), 10.5, 8, '#6F8F86', top=2.2, seg=4, **lit('#7FFFD6', .45)), cyl((0, 89, 0), .4, 7, '#D9DEE6', top=.1, seg=6, **lit(WHITE, 1))]
    for dx, dz in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        x, z = dx * 9.15, dz * 9.15
        for w, h, t in ((9.6, 4.2, .3), (4.2, 9.6, .32), (7.9, 7.9, .31)):       # disc made of slabs
            P.append(box((x, 71, z), (w if dz else t, h, w if dx else t), '#FFF0C8', **dial))
        P.append(_p('torus', '#2A2118', dict(pos=rnd((dx * 9.4, 71, dz * 9.4)), r=5.2, tube=.35, axis='z' if dz else 'x', seg=24, sides=4)))
        e, u = (dx * 9.6, dz * 9.6), (dz, -dx)
        P += [beam((e[0], 71, e[1]), (e[0] + u[0] * 2.6, 72.6, e[1] + u[1] * 2.6), .5, '#1A130C'),
              beam((e[0], 71, e[1]), (e[0] - u[0] * .9, 75.0, e[1] - u[1] * .9), .4, '#1A130C')]
    for s in (-1, 1):
        if s > 0:           # the river side stays dark
            P += win_grid(rng, -20, 20, 9, 5, 57, 12, s * 31.1, (2.9, 2.6), p=.6)
        P += win_grid(rng, -29, 29, 12, 5, 57, 12, s * 22.1, (2.9, 2.6), p=.6, axis='z')
    return P


def carousel():
    """Glass waterfront pavilion with a glowing merry-go-round inside."""
    ring = dict(n=14, r=6.2, rz=6.2, center=[0, 0])
    P = [box((0, .3, 0), (24, .6, 24), '#8B929C'), box((0, 8.6, 0), (24, .5, 24), '#DDE6F0', **lit('#BFE6FF', .5)),
         box((0, 4.6, 0), (22.5, 7.6, 22.5), '#BFE6FF', alpha=.16, **lit('#9FDBFF', .35)),
         cyl((0, .8, 0), 7.6, .5, '#FF4F7B', seg=16, **lit('#FF4F7B', .8)), cyl((0, 1.2, 0), 1.6, 5.2, '#FFD23A', seg=10, **lit('#FFC21A', 1.4)),
         cyl((0, 6.2, 0), 7.9, 1.8, '#FF3D81', top=1.0, seg=16, **lit('#FF3D81', 1.3)),
         cyl((0, 1.3, 0), .09, 4.9, '#FFE9B8', seg=5, **lit('#FFE9B8', 2), around=ring),
         box((0, 2.5, 0), (.5, .9, 1.5), WHITE, **lit(WHITE, 1.4), around=ring),
         sph((0, 6.2, 0), .22, '#FFF2CC', seg=5, rings=3, **lit('#FFF2CC', 3), around=dict(n=24, r=7.95, rz=7.95, center=[0, 0]))]
    P += [box((sx * 11.8, 4.4, sz * 11.8), (.4, 8.2, .4), '#DDE6F0') for sx in (-1, 1) for sz in (-1, 1)]
    return P


FONT = dict(B=('1110', '1001', '1001', '1110', '1001', '1001', '1110'), R=('1110', '1001', '1001', '1110', '1010', '1001', '1001'),
            O=('0110', '1001', '1001', '1001', '1001', '1001', '0110'), K=('1001', '1010', '1100', '1000', '1100', '1010', '1001'),
            L=('1000', '1000', '1000', '1000', '1000', '1000', '1111'), Y=('1001', '1001', '1001', '0110', '0110', '0110', '0110'),
            N=('1001', '1101', '1101', '1011', '1011', '1001', '1001'), A=('0110', '1001', '1001', '1111', '1001', '1001', '1001'),
            D=('1110', '1001', '1001', '1001', '1001', '1001', '1110'), E=('1111', '1000', '1000', '1110', '1000', '1000', '1111'),
            G=('0110', '1001', '1000', '1011', '1001', '1001', '0110'), H=('1001', '1001', '1001', '1111', '1001', '1001', '1001'),
            I=('0110', '0110', '0110', '0110', '0110', '0110', '0110'), J=('0011', '0001', '0001', '0001', '0001', '1001', '0110'),
            M=('1001', '1111', '1111', '1001', '1001', '1001', '1001'), P=('1110', '1001', '1001', '1110', '1000', '1000', '1000'),
            S=('0111', '1000', '1000', '0110', '0001', '0001', '1110'), T=('1111', '0110', '0110', '0110', '0110', '0110', '0110'),
            U=('1001', '1001', '1001', '1001', '1001', '1001', '0110'), W=('1001', '1001', '1001', '1001', '1111', '1111', '1001'),
            Z=('1111', '0001', '0010', '0010', '0100', '1000', '1111'))


def marquee(at, yaw, y0, text, col, edge, px=.42):
    """Vertical theatre marquee standing out from a facade, facing the runner.
    at(u) -> world xz, u metres to the runner's right of the sign centre."""
    step = 7 * px + .55
    H, w = step * len(text) + 1.0, 4 * px + 1.0
    P = []

    def q(u, y, sz, c, **k):
        a = at(u)
        P.append(box((a[0], y, a[1]), sz, c, yaw=yaw, **k))
    q(0, y0 + H / 2, (w, H, .45), '#141A2A', **lit(edge, .05))
    for s in (-1, 1):
        q(s * (w / 2 + .12), y0 + H / 2, (.2, H + .4, .6), edge, **lit(edge, 2.2))
        n = int(H / 1.3)
        q(s * (w / 2 + .12), y0 + .6, (.3, .3, .9), WHITE, **lit('#FFE2A0', 3), **rep(n, 0, (H - 1.2) / (n - 1)))
        q(0, y0 + H / 2 + s * (H / 2 + .3), (w + 1.0, .3, .7), edge, **lit(edge, 2.2))
    q(0, y0 + H + .9, (w * .6, .9, .5), col, **lit(col, 2))
    for i, ch in enumerate(text):
        for r, row in enumerate(FONT[ch]):
            y, k = y0 + H - .75 - i * step - (r + .5) * px, 0
            while k < 4:
                n = len(row[k:]) - len(row[k:].lstrip('1'))
                if n:
                    q((k + n / 2 - 2) * px, y, (n * px, px * 1.01, .7), col, **lit(col, 2.4))
                k += max(1, n)
    return P


def neon_sign(text, colors, px=1.55, y0=8.0):
    """Giant scaffold sign made of light tubes; reads from the -z side."""
    P = []
    adv = 5.1 * px
    W = adv * len(text) - px * 1.1
    for i, ch in enumerate(text):
        c = colors[i % len(colors)]
        for r, row in enumerate(FONT[ch]):
            y = y0 + (6 - r + .5) * px
            k = 0
            while k < 4:
                if row[k] == '1':
                    n = 1
                    while k + n < 4 and row[k + n] == '1':
                        n += 1
                    x = W / 2 - (i * adv + (k + n / 2) * px)       # mirrored: seen from behind z = 0
                    P.append(box((x, y, 0), (n * px, px * 1.01, .5), c, **lit(c, 2.1)))
                    k += n
                else:
                    k += 1
    H = y0 + 7 * px
    P += [box((0, y0 - .7, .6), (W + 3, .3, .3), '#46505E'), box((0, H + .7, .6), (W + 3, .3, .3), '#46505E'), box((0, (y0 + H) / 2, .8), (W + 3, .2, .2), '#46505E')]
    P += [box((-W / 2 - 1.2, H / 2 + .4, .8), (.3, H + .8, .3), '#46505E', **rep(9, (W + 2.4) / 8)), beam((-W / 2 - 1.2, 0, 5.0), (-W / 2 - 1.2, H, .9), .22, '#46505E', **rep(9, (W + 2.4) / 8))]
    P += [box((-W / 2 - 1.2, y, .3), (.34, .34, .34), WHITE, **lit('#FFF2CC', 3), **rep(int(W // 2) + 2, (W + 2.4) / (int(W // 2) + 1))) for y in (y0 - .7, H + .7)]
    return P


def ball_court():
    """Floodlit street basketball cage."""
    L, WD = 28.0, 15.0
    P = [box((0, .06, 0), (L + 6, .12, WD + 6), '#1F6FA8', **lit('#1F8FE0', .28)), box((0, .1, 0), (L, .12, WD), '#C4562B', **lit('#FF6A2A', .38))]
    LN = dict(color='#FFFFFF', **lit('#FFFFFF', 1.2))
    for z in (-WD / 2, WD / 2):
        P.append(box((0, .19, z), (L, .06, .18), **LN))
    P += [box((x, .19, 0), (.18, .06, WD), **LN) for x in (-L / 2, 0, L / 2)]
    P.append(_p('torus', '#FFFFFF', dict(pos=[0, .19, 0], r=1.8, tube=.09, axis='y', seg=18, sides=4, **lit('#FFFFFF', 1.2))))
    for s in (-1, 1):
        x = s * L / 2
        P += [box((x - s * 2.9, .15, 0), (5.8, .1, 4.9), '#1F6FA8', **lit('#1F8FE0', .6)), cyl((x + s * .8, 0, 0), .14, 3.6, '#9AA5B2', seg=6),
              beam((x + s * .8, 3.5, 0), (x - s * 1.0, 3.5, 0), .16, '#9AA5B2'), box((x - s * 1.1, 3.5, 0), (.12, 1.2, 1.9), '#F4F7FB', **lit('#F4F7FB', 1.0)),
              _p('torus', '#FF6A1A', dict(pos=rnd((x - s * 1.5, 3.05, 0)), r=.3, tube=.05, axis='y', seg=12, sides=4, **lit('#FF6A1A', 2.4))),
              cyl((x - s * 1.5, 2.55, 0), .16, .48, '#FFFFFF', top=.28, seg=8, **lit('#FFFFFF', .9))]
        for z in (-WD / 2 - 2.6, WD / 2 + 2.6):
            P += [cyl((s * 11, 0, z), .16, 9.5, '#5B6675', seg=6), box((s * 11, 9.7, z), (2.6, .7, .5), WHITE, **lit('#EAF6FF', 3))]
    fx, fz = L / 2 + 3, WD / 2 + 3
    for z in (-fz, fz):
        P += [box((-fx, 1.8, z), (.1, 3.6, .1), '#7C8896', **rep(12, 2 * fx / 11))] + [box((0, y, z), (2 * fx, .07, .07), '#7C8896') for y in (1.2, 2.4, 3.6)]
    for x in (-fx, fx):
        P += [box((x, 1.8, -fz), (.1, 3.6, .1), '#7C8896', **rep(8, 0, 0, 2 * fz / 7))] + [box((x, y, 0), (.07, .07, 2 * fz), '#7C8896') for y in (1.2, 2.4, 3.6)]
    return P


def ferry(x, z, yaw, c='#FF8A1A'):
    """Harbour ferry (world coordinates)."""
    a = math.radians(yaw)
    out = []

    def b(u, y, v, s, col, **k):
        out.append(box((x + u * math.cos(a) + v * math.sin(a), y, z - u * math.sin(a) + v * math.cos(a)), s, col, yaw=yaw, **k))
    b(0, 1.6, 0, (13, 3.2, 52), c, **lit(c, .35))
    b(0, 5, 0, (12.4, 3.6, 44), c, **lit(c, .3))
    b(0, 8.4, 0, (11.4, 3.0, 36), c, **lit(c, .3))
    b(0, 5.2, 0, (12.7, 1.3, 40), WARM, **lit(WARM, 2))
    b(0, 8.6, 0, (11.7, 1.2, 33), WARM, **lit(WARM, 2))
    b(0, 11.4, -13, (6, 2.8, 4), '#F2F2F2', **lit(WARM, .8))
    b(0, 11.4, 13, (6, 2.8, 4), '#F2F2F2', **lit(WARM, .8))
    b(0, 12, 0, (3, 4.6, 5), '#22304A')
    return out


# --------------------------------------------------- street dressing (world)
def water_tower(x, y, z, r=2.2, h=4.4, glow='#FF9A4A'):
    """Rooftop wooden water tank on steel legs."""
    leg, I = 3.2, '#3A424E'
    P = [cyl((x, y + leg, z), r, h, '#8A5E3F', seg=12, **lit(glow, .3)),
         cyl((x, y + leg + h, z), r * 1.12, 1.9, '#4A4E57', top=.12, seg=12, **lit(glow, .16)), box((x, y + leg - .2, z), (r * 2.05, .3, r * 2.05), I)]
    P += [cyl((x, y + leg + h * f, z), r * 1.03, .14, '#2C323B', seg=12) for f in (.55,)]
    k = r * .8
    for sx in (-1, 1):
        P += [beam((x + sx * k, y, z + sz * k), (x + sx * k, y + leg, z + sz * k), .28, I) for sz in (-1, 1)]
        P += [beam((x + sx * k, y, z - k), (x + sx * k, y + leg, z + k), .14, I), beam((x - k, y, z + sx * k), (x + k, y + leg, z + sx * k), .14, I)]
    return P


def fire_escape(m, n, floors, y0, step, col):
    """Zig-zag iron stairs on a facade: wall point m, outward normal n."""
    nx, nz = n
    tx, tz = nz, -nx
    yaw = round(math.degrees(math.atan2(nx, nz)), 1)
    I, w = '#46505E', 4.4
    P = []

    def at(u, v, y):
        return m[0] + tx * u + nx * v, y, m[1] + tz * u + nz * v
    for i in range(floors):
        y = y0 + i * step
        P += [box(at(0, .65, y), (w, .14, 1.2), I, yaw=yaw), box(at(0, 1.22, y + .95), (w, .1, .1), col, yaw=yaw, **lit(col, .9)),
              box(at(0, 1.22, y + .5), (w, .06, .06), I, yaw=yaw), box(at(-w / 2, 1.22, y + .5), (.08, 1.0, .08), I, yaw=yaw),
              box(at(w / 2, 1.22, y + .5), (.08, 1.0, .08), I, yaw=yaw),
              box(at(0, .06, y + 1.5), (1.3, 1.8, .1), '#FFB45E', yaw=yaw, **lit('#FFA84A', .75 if (i * 7 + int(m[0])) % 3 else .15))]
        if i + 1 < floors:
            s = 1 if i % 2 else -1
            P.append(beam(at(-s * 1.7, .75, y + .1), at(s * 1.5, .75, y + step), .24, I))
    P.append(beam(at(1.6, .9, y0), at(1.6, .9, max(1.6, y0 - 2.6)), .16, I))
    return P


def steam_stack(x, z, y=0.0):
    """Orange-and-white street steam chimney with a drifting plume."""
    P = [cyl((x, y, z), .8, .25, '#2B313B', seg=10)]
    for i in range(5):
        c = '#FF6A1A' if i % 2 == 0 else '#F7F3EA'
        P.append(cyl((x, y + .75 * i, z), .48, .75, c, seg=10, **lit(c, .7)))
    h = 3.7
    for i in range(5):          # faint overlapping puffs: no hard cone edges
        r = .5 + .3 * i
        P.append(sph((x + .1 * i * math.sin(i * 1.7), y + h + .2 + i * 1.3, z + .1 * i * math.cos(i * 2.3)), round(r, 2), '#C9D6E8', seg=7, rings=4,
                     alpha=round(.17 - .025 * i, 3), rough=1))
    return P


def subway_entrance(at, yaw):
    """Green iron stair railing with glowing globes. at(u, v) -> world xz."""
    G = '#1F6B4C'
    neon = lit('#39FF9C', .9)

    def q(u, y, v):
        a = at(u, v)
        return a[0], y, a[1]
    P = []
    for u in (-1.0, 1.0):
        P += [box(q(u, 1.05, 0), (.1, .1, 5.2), GREEN, yaw=yaw, **neon), box(q(u, .5, 0), (.06, .9, 5.2), G, yaw=yaw),
              box(q(u, 1.3, -2.6), (.2, 2.6, .2), G, yaw=yaw), sph(q(u, 2.95, -2.6), .38, GREEN, **lit(GREEN, 2.8))]
    P += [box(q(0, 1.05, 2.6), (2.1, .1, .1), GREEN, yaw=yaw, **neon), box(q(0, .5, 2.6), (2.1, .9, .06), G, yaw=yaw),
          box(q(0, 2.35, -2.6), (2.0, .5, .14), '#11161F', yaw=yaw), box(q(0, .06, 0), (1.9, .08, 5.0), WARM, yaw=yaw, **lit(WARM, .9))]
    P += [sph(q(-.6 + .6 * i, 2.35, -2.68), .17, c, seg=6, rings=4, **lit(c, 2.2)) for i, c in enumerate(('#2F6BFF', '#FFD23A', '#FF3B30'))]
    return P


def hot_dog_cart(at, yaw):
    def q(u, y, v):
        a = at(u, v)
        return a[0], y, a[1]
    return [box(q(0, .95, 0), (1.1, .9, 2.0), '#D5DBE3', yaw=yaw, metal=.7, rough=.3),
            box(q(0, .95, 0), (1.14, .3, 2.04), '#FF3B30', yaw=yaw, **lit('#FF3B30', .8)), cyl(q(0, 1.4, 0), .06, 1.5, '#D5DBE3', seg=5),
            cyl(q(0, 2.5, 0), 1.5, .75, '#FFC629', top=.05, seg=8, **lit('#FFC629', .9)), cyl(q(0, 2.42, 0), 1.52, .1, '#2F6BFF', seg=8, **lit('#2F6BFF', 1.2))]


# ----------------------------------------------------------------- vehicles
def wheels(w, zs, r=.36):
    out = []
    for z in zs:
        for sx in (-1, 1):
            x = sx * (w / 2 - .12)
            out += [_p('torus', '#0D1015', dict(pos=rnd((x, r, z)), r=round(r * .68, 2), tube=round(r * .32, 2), axis='x', seg=12, sides=5)),
                    box((x, r, z), (.12, r * .9, r * .9), '#A9B2BD')]
    return out


def lamps(w, y, zf, zr, s=.36):
    return [box((sx * (w / 2 - .32), y, zf), (s, .2, .08), WHITE, **lit(WHITE, 3)) for sx in (-1, 1)] + \
        [box((sx * (w / 2 - .32), y + .05, zr), (s, .2, .08), '#FF2222', **lit('#FF2A2A', 2.6)) for sx in (-1, 1)]


def cab(color='#FFC629', taxi=True):
    dark = '#141B26'
    k = lit(color, .22 if taxi else .05)
    P = [box((0, .62, 0), (1.9, .62, 4.7), color, **k), box((0, .98, 1.55), (1.8, .16, 1.5), color, **k), box((0, .98, -1.75), (1.8, .16, 1.1), color, **k),
         box((0, 1.22, -.2), (1.72, .56, 2.5), dark, top=.84, metal=.4, rough=.1), box((0, 1.5, -.2), (1.46, .08, 2.0), color, **k),
         box((0, .36, 2.33), (1.84, .2, .16), '#C7CFD9', metal=.8), box((0, .36, -2.33), (1.84, .2, .16), '#C7CFD9', metal=.8),
         box((0, .68, 2.36), (1.0, .24, .06), '#2B313B')]
    P += lamps(1.9, .74, 2.38, -2.38) + wheels(1.9, (1.45, -1.45))
    for sx in (-1, 1):
        P.append(box((sx * 1.0, 1.02, .95), (.2, .14, .18), color))
        if taxi:   # checker belt
            P += [box((sx * .96, .72, -1.9), (.04, .1, .16), '#111418', **rep(12, 0, 0, .33)), box((sx * .96, .62, -1.735), (.04, .1, .16), '#111418', **rep(12, 0, 0, .33))]
    if taxi:
        P += [box((0, 1.66, -.1), (.8, .24, .3), '#FFF4C8', **lit('#FFE27A', 3)), box((0, 1.66, -.1), (.94, .12, .2), '#111418')]
    return P


def city_bus():
    W, B = '#E8EEF5', '#1E5BD6'
    P = [box((0, 1.65, 0), (2.5, 2.6, 10), W, **lit(W, .12)), box((0, 3.02, 0), (2.36, .16, 9.7), '#C3CCD6'),
         box((0, 3.18, -2.6), (1.7, .26, 2.6), '#AAB4C0'), box((0, .98, 0), (2.54, .34, 10.04), B, **lit(B, .9)),
         box((0, 1.24, 0), (2.54, .08, 10.04), '#FFC629', **lit('#FFC629', 1.2)),
         box((0, 1.95, 4.99), (2.2, 1.15, .1), '#0F1620', metal=.4, rough=.1), box((0, 2.76, 5.0), (1.9, .32, .1), '#1A1208'),
         box((0, 2.76, 5.06), (1.6, .18, .04), '#FF9A1A', **lit('#FF8A00', 3)), box((0, 2.1, -4.99), (2.1, .9, .1), '#0F1620'),
         box((0, 2.76, -5.02), (.7, .22, .06), '#FF9A1A', **lit('#FF8A00', 2.6))]
    for sx in (-1, 1):
        P += [box((sx * 1.25, 2.0, -4.0), (.06, .92, 1.32), '#FFE9B8', **lit('#FFE9B8', 1.3), **rep(5, 0, 0, 1.5)),
              box((sx * 1.26, 1.72, 4.0), (.06, 1.7, 1.0), '#0F1620')]
    P += lamps(2.5, .72, 5.03, -5.03, .42) + wheels(2.5, (3.1, -2.9), .48)
    return P


def fire_truck():
    R = '#D81E2C'
    k = lit(R, .3)
    P = [box((0, 1.05, 0), (2.5, 1.1, 9.4), R, **k), box((0, 2.05, 3.3), (2.4, 1.1, 2.6), R, **k), box((0, 2.2, 4.62), (2.1, .75, .06), '#0F1620'),
         box((0, 2.05, -1.6), (2.46, .9, 6.6), R, **k), box((0, 1.12, 0), (2.54, .16, 9.44), '#F7F3EA', **lit('#F7F3EA', 1.0)),
         box((-.62, 2.74, 3.6), (.9, .28, .4), '#FF2A2A', **lit('#FF1A1A', 3)), box((.62, 2.74, 3.6), (.9, .28, .4), '#3A7BFF', **lit('#2F6BFF', 3)),
         box((0, .62, 4.72), (2.5, .3, .2), '#C7CFD9', metal=.8), cyl((0, 2.45, -2.8), .7, .5, '#8B929C', seg=10)]
    P += [box((sx * .55, 3.0, -.9), (.14, .22, 8.2), '#DCE3EB', metal=.6) for sx in (-1, 1)] + [box((0, 3.0, -4.8), (1.1, .12, .12), '#DCE3EB', **rep(14, 0, 0, .6))]
    for sx in (-1, 1):
        P += [box((sx * 1.24, 2.02, -4.0), (.06, .62, 1.1), '#C7CFD9', metal=.6, **rep(4, 0, 0, 1.45)), box((sx * 1.21, 2.25, 3.3), (.06, .7, 1.5), '#0F1620')]
    P += lamps(2.5, .95, 4.75, -4.75, .4) + wheels(2.5, (3.2, -2.4, -3.5), .5)
    return P


def food_truck():
    T = '#19B8A6'
    k = lit(T, .3)
    P = [box((0, 1.6, -.5), (2.3, 2.3, 5.4), T, **k), box((0, 1.1, 2.8), (2.2, 1.3, 1.3), T, **k), box((0, 1.98, 2.55), (2.0, .75, 1.1), '#0F1620', top=.85),
         box((0, 2.8, -.5), (2.2, .1, 5.3), '#F7F3EA'), box((0, 2.95, -1.8), (.9, .3, .9), '#8B929C'), box((0, .5, 3.45), (2.1, .24, .16), '#C7CFD9'),
         box((0, .82, -.5), (2.34, .2, 5.44), '#FFC629', **lit('#FFC629', 1.1)),
         # giant hot dog on the roof
         _p('sphere', '#E8A85A', dict(pos=[0, 3.2, .4], radii=[.5, .34, 1.25], seg=10, rings=5, **lit('#E8A85A', .4))),
         _p('sphere', '#E0452C', dict(pos=[0, 3.42, .4], radii=[.24, .22, 1.55], seg=8, rings=5, **lit('#FF4A2A', .9)))]
    for sx in (-1, 1):
        P += [box((sx * 1.16, 1.75, -.6), (.06, .85, 2.8), '#FFE9B8', **lit('#FFE2A0', 2.2)), box((sx * 1.2, 2.32, -.6), (.2, .12, 3.0), '#FF3B5C', **lit('#FF3B5C', 1.2)),
              sph((sx * 1.2, 2.62, -2.9), .1, WHITE, seg=5, rings=3, **lit('#FFF2CC', 3), **rep(9, 0, 0, .6))]
    P += lamps(2.3, .85, 3.48, -3.22) + wheels(2.3, (2.3, -1.9), .42)
    return P


def subway_car(L=14.0, H=3.2):
    """Stainless-steel subway car, flat roof exactly at H."""
    S, SD, W, b0 = '#C3CCD6', '#97A3B0', 2.8, .75
    glass = lit('#FFE6B0', 1.6)
    P = [box((0, (b0 + H - .22) / 2, 0), (W, H - .22 - b0, L), S, metal=.75, rough=.28, **lit('#A9C8E8', .1)),
         box((0, H - .11, 0), (W - .16, .22, L - .1), SD, metal=.6, rough=.4), box((0, .5, 0), (W - .5, .5, L - 1.0), '#1A2028'),
         box((0, 1.42, 0), (W + .06, .1, L), '#2F6BFF', **lit('#2F6BFF', 1.6))]
    P += [box((0, y, 0), (W + .05, .06, L - .1), '#E9F0F7', metal=.8, rough=.2, **lit('#BFD8F0', .22)) for y in (.95, 1.12, 1.29, 2.72)]
    for sx in (-1, 1):
        x = sx * (W / 2 + .03)
        P += [box((sx * W / 2, 2.12, -4.65), (.07, .82, 1.7), '#FFEFC6', **glass, **rep(4, 0, 0, 3.1)),
              box((sx * W / 2, 1.86, -6.2), (.09, 1.95, 1.15), '#A9B4C0', metal=.7, **rep(5, 0, 0, 3.1)),
              box((x, 2.15, -6.45), (.06, .75, .36), '#FFEFC6', **glass, **rep(5, 0, 0, 3.1)),
              box((x, 2.15, -5.95), (.06, .75, .36), '#FFEFC6', **glass, **rep(5, 0, 0, 3.1))]
        P += [box((sx * .95, .5, z), (.3, .62, 1.9), '#0F1318') for z in (-4.6, 4.6)]
        P += [_p('torus', '#59636F', dict(pos=rnd((sx * 1.12, .42, z)), r=.28, tube=.12, axis='x', seg=10, sides=4)) for z in (-5.3, -3.9, 3.9, 5.3)]
    # cab ends: black mask, door, windows, route bullet, marker lamps
    for sz in (-1, 1):
        z = sz * (L / 2 + .01)
        P += [box((0, 1.95, z), (W - .3, 1.75, .08), '#11161E'), box((0, 1.75, z + sz * .05), (.86, 2.0, .06), S, metal=.7),
              box((0, 2.2, z + sz * .09), (.58, .72, .05), '#FFEFC6', **lit('#FFE6B0', 1.4)),
              sph((.92 * sz, 2.72, z + sz * .02), .2, '#FF9A1A', seg=10, rings=6, **lit('#FF8A00', 2.4)),
              box((-.55 * sz, 2.72, z + sz * .05), (1.3, .2, .05), '#FF9A1A', **lit('#FF8A00', 1.8)), box((0, .62, z), (W - .5, .32, .5), '#1A2028')]
        P += [box((sx * .92, 2.1, z + sz * .05), (.62, .72, .06), '#6FB8E8', **lit('#4FA8E8', .6)) for sx in (-1, 1)]
        c = (WHITE, WHITE, 3) if sz > 0 else ('#FF2222', '#FF2A2A', 2.8)
        P += [box((sx * 1.0, 1.25, z + sz * .06), (.42, .24, .08), c[0], **lit(c[1], c[2])) for sx in (-1, 1)]
    return P

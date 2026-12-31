"""Mexico City: buildings and monuments. Free-standing models face +z."""
import math
import random

from mx_kit import *  # noqa: F401,F403
from mx_kit import _p
from mx_fiesta import band

STONE, UP = '#A98F7C', '#E09A6A'        # volcanic stone and its warm floodlight


def monument():
    """Monumento a la Revolución: a copper dome on four great arches. The
    runner passes along z. Plan 36 x 36 m, 67 m high."""
    S, F = '#B29A84', '#E8A070'
    o = [arch(0, 0, z, 36, 34, 9.4, 17.6, 26.5, S, F, .42, seg=12) for z in (-13.3, 13.3)] + [arch(x, 0, 0, 35.4, 33.9, 9.0, 17.6, 26.5, S, F, .34, seg=12, yaw=90) for x in (-13.3, 13.3)]
    # lit soffits and marigold ropes round the openings
    for z, s in ((-18.15, -1), (18.15, 1), (-8.4, -1), (8.4, 1)):
        outer = abs(z) > 10
        pts = arch_line(0, 0, z, 18.6 if outer else 18.0, 27.0 if outer else 26.7, 12)
        o += [beam(p, q, .95 if outer else .4, MARI if i % 2 else '#FF7A0A', MARI if i % 2 else '#FF6A0A', 1.45) for i, (p, q) in enumerate(zip(pts, pts[1:]))]
        if outer:
            o += [flower(p[0], p[1], z + s * .3, .95, MAGENTA, 1.4, 5) for p in pts[1:-1]] if s < 0 else []
    for e in (-1, 1):
        o += [*[beam(p, q, .5, TURQ, TURQ, 1.6) for p, q in (lambda P: zip(P, P[1:]))([(e * 18.2, y, z) for z, y, _ in arch_line(0, 0, 0, 18.4, 26.8, 10)])]]
        for s in (-1, 1):
            o += [box(e * 13.4, 0, s * 13.4, 10.2, 3.2, 10.2, '#8C7768', F, .4), *[box(e * (18.1 if k else 13.4), 6 + 0 * k, s * (13.4 if k else 18.1), .3 if k else 1.1, 20, 1.1 if k else .3, GOLD, WARM, 1.1) for k in (0, 1)]]
            # stone guardians on the corners
            x, z = e * 14.6, s * 14.6
            o += [box(x, 36.6, z, 6.2, 5.6, 6.2, S, F, .55, top=.82), box(x, 42.2, z, 4.0, 3.4, 4.0, S, F, .62, top=.75), ball(x, 46.6, z, 1.25, S, F, .7, seg=7, rings=5), box(x - e * 3.0, 36.6, z, 1.6, 6.2, 3.0, S, F, .6, top=.7), box(x, 36.6, z - s * 3.0, 3.0, 6.2, 1.6, S, F, .6, top=.7)]
    o += [box(0, 33.9, 0, 38.4, 2.7, 38.4, '#C4AC94', F, .62), box(0, 36.5, 0, 25.5, 6.4, 25.5, S, F, .5, top=.94), box(0, 33.4, 0, 37.4, .5, 37.4, MARI, MARI, 1.5)]
    o += [rep(box(-16, 34.4, s * 19.3, 1.2, 1.4, .3, '#7A5A4A', WARM, 1.2), 17, 2.0) for s in (-1, 1)]
    # ceiling rosette under the inner dome
    o += [cyl(0, 32.6, 0, 8.4, .5, '#7A2A5A', MAGENTA, .7, seg=16), torus(0, 32.4, 0, 6.3, .35, MARI, MARI, 1.8, axis='y', seg=18, sides=3), torus(0, 32.3, 0, 3.4, .3, TURQ, TURQ, 1.8, axis='y', seg=14, sides=3), ball(0, 32.4, 0, (1.6, .7, 1.6), GOLD, GOLD, 2.2, seg=9, rings=4)]
    # copper dome: ribs, bands, lantern
    prof = [(13.4, 0), (13.3, 3.4), (12.2, 8.2), (9.9, 12.8), (6.6, 16.2), (3.4, 18.0)]
    C, G = '#C8683A', '#FF7E3A'
    o += [cyl(0, 42.8, 0, 14.0, 1.0, '#E0B080', WARM, .9, seg=20), lathe(0, 43.6, 0, prof, C, G, .66, seg=20, smooth=True)]
    for k in range(12):
        a = 2 * math.pi * k / 12
        P = [(r * 1.015 * math.cos(a), 43.6 + y, r * 1.015 * math.sin(a)) for r, y in prof]
        o += [beam(p, q, .5, '#FFB070', '#FF9A4A', 1.25) for p, q in zip(P, P[1:])]
    o += [cyl(0, 61.3, 0, 3.7, .7, '#E0B080', WARM, 1.0, seg=12), cyl(0, 62.0, 0, 2.3, 3.0, WARM, '#FFD08A', 1.7, seg=10), lathe(0, 65.0, 0, [[3.0, 0], [2.2, 1.3], [.2, 2.6]], C, G, .9, seg=12), ball(0, 68.0, 0, .55, GOLD, GOLD, 2.4, seg=6, rings=4)]
    return o


def winged_column():
    """A golden winged figure on a slender column, 46 m."""
    o = [cyl(0, 0, 0, 10.5, .9, '#8A7468', UP, .4, seg=20), cyl(0, .9, 0, 8.4, .8, '#A08A7A', UP, .5, seg=20), cyl(0, 1.7, 0, 6.4, .8, '#B8A08C', UP, .55, seg=16), box(0, 2.5, 0, 6.6, 5.2, 6.6, '#CDB8A2', UP, .6, top=.9), box(0, 7.7, 0, 6.8, .7, 6.8, WHITE, WARM, .9)]
    for e in (-1, 1):
        for s in (-1, 1):
            o += [box(e * 4.9, 1.7, s * 4.9, 2.0, 2.6, 2.0, '#B8A08C', UP, .6), ball(e * 4.9, 5.0, s * 4.9, (.9, 1.1, .9), GOLD, GOLD, 1.3, seg=7, rings=5)]
    o += [around(light(0, .9, 0, .9, .26), 30, 9.4), around(ball(0, 1.0, 0, (.95, .7, .95), MARI, '#FF7A0A', 1.3, seg=5, rings=3), 18, 10.2)]
    o += [cyl(0, 8.4, 0, 1.9, 24.5, '#E8D8C2', '#FFC890', .72, top=1.45, seg=14)]
    o += [cyl(0, y, 0, r, .5, GOLD, GOLD, 1.4, seg=14) for y, r in ((8.4, 2.3), (14, 1.95), (20, 1.85), (26, 1.78))]
    o += [lathe(0, 32.9, 0, [[1.5, 0], [1.9, .9], [2.7, 1.7], [2.7, 2.2]], GOLD, GOLD, 1.1, seg=12), cyl(0, 35.1, 0, 1.2, 1.2, GOLD, GOLD, 1.0, seg=10)]
    # the figure: gown, torso, raised wreath, wings
    G, E = '#FFC23A', '#FFB020'
    y = 36.2
    o += [lathe(0, y, 0, [[1.2, 0], [.95, 1.7], [.62, 3.0], [.8, 4.0], [.45, 4.9], [.2, 5.2]], G, E, 1.05, seg=9), ball(0, y + 5.8, 0, .56, G, E, 1.2, seg=8, rings=5), beam((.6, y + 4.6, 0), (1.7, y + 6.2, .5), .34, G, E, 1.2), beam((1.7, y + 6.2, .5), (1.5, y + 7.9, .8), .3, G, E, 1.2),
          torus(1.5, y + 8.5, .8, .6, .14, LIME, LIME, 1.9, seg=9, sides=3), beam((-.6, y + 4.5, 0), (-1.6, y + 3.2, .7), .34, G, E, 1.2), beam((.2, y + .3, 0), (.5, y - .2, -1.6), .4, G, E, 1.0)]
    for e in (-1, 1):
        for i in range(6):
            a = math.radians(76 - 24 * i)
            L = 5.4 - .45 * i
            p, q = (e * .4, y + 4.3 - .1 * i, -.4), (e * (.4 + L * math.cos(a)), y + 4.3 + L * math.sin(a), -1.5)
            m = [p[j] + (q[j] - p[j]) * .6 for j in range(3)]
            n = (-math.sin(a) * e * .55, math.cos(a) * .55)
            o.append(ribbon([((p[0] - n[0] * .5, p[1] - n[1] * .5, p[2]), (p[0] + n[0] * .5, p[1] + n[1] * .5, p[2])), ((m[0] - n[0], m[1] - n[1], m[2]), (m[0] + n[0], m[1] + n[1], m[2])), (q, q)], '#FFE08A' if i % 2 else G, '#FFD060' if i % 2 else E, 1.35))
    return o


def opera():
    """White marble opera palace with orange and gold domes. Front to +z,
    origin at the great dome. Plan about 78 x 112 m."""
    M, F, W = '#EADCD0', '#EDB9A2', '#FFD08A'
    o = [box(0, 0, -23, 82, 1.2, 116, '#CDBFB4', F, .34), box(0, 1.2, -46, 62, 21, 66, M, F, .5), box(0, 22.2, -52, 40, 13, 34, M, F, .46), box(0, 35.2, -52, 42, 1.3, 36, WHITE, F, .85), box(0, 22.2, -46, 64, 1.2, 68, WHITE, F, .85),
         box(0, 1.2, 3, 76, 18.5, 34, M, F, .55), box(0, 19.7, 3, 78, 1.4, 36, WHITE, F, .95), box(0, 1.2, 14, 46, 23, 30, M, F, .6), box(0, 24.2, 14, 48, 1.5, 32, WHITE, F, 1.0), box(0, 25.7, 6, 36, 6, 30, M, F, .55, top=.92)]
    # curved front bay with columns, a great arched window over it
    o += [cyl(0, 1.2, 28.5, 12.5, 15.8, M, F, .55, seg=18, stretch=[1, .55]), cyl(0, 17.0, 28.5, 13.4, 1.4, WHITE, F, 1.0, seg=18, stretch=[1, .6])]
    o += [cyl(9.9 * math.cos(math.radians(a)) * 1.32, 1.6, 28.8 + 9.9 * math.sin(math.radians(a)) * .82, .8, 15.2, WHITE, F, .85, seg=8) for a in (12, 38, 64, 90, 116, 142, 168)]
    o += [box(5.6 * k, 2.2, 28.6 + (6.6 - .28 * (5.6 * k) ** 2 * .12) - .35, 3.0, 12.4, .8, '#7A3A1E', W, 1.35) for k in (-1, 0, 1)]
    o += [sphere_fan(0, 21.6, 29.2, 13.6, 13.0)]
    A = arch_line(0, 21.4, 29.7, 28.4, 14.2, 14)
    o += [beam(p, q, 1.3, WHITE, F, 1.1) for p, q in zip(A, A[1:])]
    A = arch_line(0, 21.4, 30.0, 23.0, 11.5, 12)
    o += [beam(p, q, .5, GOLD, GOLD, 1.7) for p, q in zip(A, A[1:])] + [beam((0, 21.8, 30.0), (22 * .5 * math.cos(math.radians(a)), 21.8 + 11 * math.sin(math.radians(a)), 30.0), .3, GOLD, GOLD, 1.5) for a in (30, 60, 90, 120, 150)]
    # wings: paired columns and tall arched windows
    for e in (-1, 1):
        for k in range(4):
            x = e * (18.5 + 5.4 * k)
            zf = 29.3 if k < 1 else 20.3
            o += [box(x, 3.4, zf, 2.5, 9.6, .5, '#6E3420', W, 1.25), box(x, 13.6, zf + .1, 3.4, .6, .8, WHITE, F, 1.0), cyl(x, 13.0, zf - .1, 1.25, .5, W, W, 1.3, seg=8, rot=[90, 0, 0]), cyl(x + e * 2.7, 1.4, zf + .2, .62, 17.4, WHITE, F, .85, seg=7)]
        o += [rep(box(e * 38.2, 3.4, -10.5, .5, 9.6, 2.5, '#6E3420', W, 1.2), 6, 0, 0, 5.3), rep(box(e * 31.2, 4.2, -74, .5, 11, 2.6, '#6E3420', W, 1.05), 10, 0, 0, 6.3), rep(cyl(e * 31.4, 1.4, -70.8, .6, 20.4, WHITE, F, .8, seg=6), 10, 0, 0, 6.3)]
        # winged sculptures on the front corners
        o += [box(e * 21.5, 25.7, 27, 3, 2.4, 3, WHITE, F, .8), lathe(e * 21.5, 28.1, 27, [[1.2, 0], [.8, 2.2], [.9, 3.4], [.1, 5]], WHITE, F, 1.0, seg=7), ribbon([((e * 21.5, 30.0, 26.6), (e * 21.5, 32.0, 26.6)), ((e * 24.6, 32.4, 26), (e * 24.0, 35.2, 26))], WHITE, F, 1.1), ribbon([((e * 21.5, 30.0, 26.6), (e * 21.5, 32.0, 26.6)), ((e * 18.4, 32.4, 26), (e * 19.0, 35.2, 26))], WHITE, F, 1.1)]
    o += dome(0, 27.5, 0, 14.2, 17.5, 7.0) + dome(0, 25.6, 18.2, 7.4, 8.2, 2.0, 10) + dome(-21.5, 21.0, 2, 8.2, 9.2, 2.6, 10) + dome(21.5, 21.0, 2, 8.2, 9.2, 2.6, 10)
    return o


def sphere_fan(x, y, z, rx, ry):
    """Half-round glowing glass over the entrance."""
    pts = arc_pts(x, y, z, rx, ry, 0, 180, 12)
    return ribbon([((p[0], y, z), p) for p in pts], '#FF9A5A', '#FF8A4A', .95)


def dome(x, y, z, r, h, drum, n=16):
    """Glazed-tile dome: orange at the hem, gold, pale yellow at the top."""
    M, F = '#EADCD0', '#EDB9A2'
    o = [cyl(x, y, z, r * 1.02, drum, M, F, .7, seg=n), cyl(x, y + drum, z, r * 1.1, .8, WHITE, F, 1.1, seg=n)]
    if drum > 4:
        o += [around(box(0, y + 1.0, -.2, 1.5, drum - 1.6, .5, '#7A3A1E', '#FFD08A', 1.5), n, r * 1.05, c=(x, z))]
    y += drum + .8
    prof = [(r * math.cos(math.radians(a)), h * math.sin(math.radians(a))) for a in (0, 16, 33, 50, 66, 80)]
    cols = ['#FF6A1A', '#FF8A1E', '#FFA82C', '#FFC848', '#FFE07A']
    o += [lathe(x, y, z, [list(prof[i]), list(prof[i + 1])], c, c, .92, seg=n) for i, c in enumerate(cols)]
    for k in range(n // 2):
        a = 2 * math.pi * k / (n // 2)
        if math.sin(a) < -.3:            # nobody sees the back
            continue
        P = [(x + q * 1.02 * math.cos(a), y + v, z + q * 1.02 * math.sin(a)) for q, v in prof]
        o += [beam(p, q, r * .035, WHITE, '#FFE8C8', 1.2) for p, q in zip(P, P[1:])]
    o += [cyl(x, y + h * .97, z, r * .2, h * .13, WHITE, WARM, 1.5, seg=8), lathe(x, y + h * 1.1, z, [[r * .24, 0], [r * .14, h * .1], [.05, h * .2]], '#FF8A1E', '#FF8A1E', 1.2, seg=8)]
    return o


def tower_crown():
    """Setback crown, clock ring and mast on top of the corner skyscraper."""
    T, E = '#2A5A7A', '#3AA0D8'
    o = [box(0, 141, 0, 21, 9, 21, T, E, .4), box(0, 150, 0, 15, 9, 15, T, E, .5), box(0, 159, 0, 9, 7, 9, T, E, .6)]
    o += [box(0, y, 0, w, .9, w, c, c, 1.8) for y, w, c in ((140.6, 25.4, TURQ), (149.8, 21.6, MAGENTA), (158.8, 15.6, MARI), (165.8, 9.6, GOLD))]
    o += [beam((e * 12.4, 46, s * 12.4), (e * 12.4, 140, s * 12.4), .7, MAGENTA, MAGENTA, 1.5) for e in (-1, 1) for s in (-1, 1)]
    o += [beam((0, 166, 0), (0, 186, 0), 1.6, '#C8D8E8', '#BFE6FF', .9), beam((0, 186, 0), (0, 206, 0), .8, '#C8D8E8', '#BFE6FF', 1.0), ball(0, 206.5, 0, 1.3, RED, RED, 2.6, seg=7, rings=5), *[torus(0, y, 0, 3.2 - .5 * i, .3, MARI, MARI, 2.0, axis='y', seg=12, sides=3) for i, y in enumerate((172, 178, 184, 190))]]
    return o


def tile_house(L=58.0, H=15.0):
    """House clad in blue and white tiles. Front to +z, a flat skin."""
    o = [box(0, 0, -1.2, L, H, 1.6, '#2A5AB0', '#2F6AD8', .6), box(0, H, -1.0, L + 1, 1.0, 2.4, WHITE, WHITE, .9)]
    n = max(4, round(L / 3.2))
    w = L / n
    for i in range(n):
        for j in range(4):
            if (i + j) % 2 == 0:
                o.append(ribbon([((-L / 2 + w * (i + .5), 1.6 + 3.4 * j, -.36), (-L / 2 + w * (i + .5), 1.6 + 3.4 * j, -.36)), ((-L / 2 + w * i + .3, 3.3 + 3.4 * j, -.36), (-L / 2 + w * (i + 1) - .3, 3.3 + 3.4 * j, -.36)), ((-L / 2 + w * (i + .5), 5.0 + 3.4 * j, -.36), (-L / 2 + w * (i + .5), 5.0 + 3.4 * j, -.36))], WHITE, '#D8ECFF', .95))
    m = max(2, round(L / 7.5))
    for i in range(m):
        x = -L / 2 + L * (i + .5) / m
        o += [box(x, .3, -.3, 2.6, 3.8, .4, '#3A1A10', WARM, 1.3), box(x, 6.4, -.3, 2.2, 4.4, .4, '#3A1A10', WARM, 1.4), box(x, 5.9, 0, 3.4, .4, 1.4, MARI, MARI, 1.3), box(x, 11.0, -.2, 3.0, .5, .6, WHITE, WHITE, 1.1)]
    return o


def cathedral():
    """The great cathedral: twin bell towers with bell-shaped caps, dome and
    lantern. Front to +z, origin at the centre of the plan (72 x 134 m)."""
    S, F, D = '#C9B59A', '#FFB078', '#3A2030'
    o = [box(0, 0, -6, 44, 26, 116, S, F, .4), box(0, 0, -8, 70, 17, 104, S, F, .36), box(0, 17, -8, 71.5, 1.2, 105.5, '#E2D0B4', F, .7), box(0, 26, -6, 45.5, 1.2, 117.5, '#E2D0B4', F, .7), gable(0, 27, -10, 18, 6, 104, '#B09878', F, .4)]
    o += [box(e * 35.3, 5, -52, .5, 8, 2.4, D, WARM, 1.0) for e in ()]
    for e in (-1, 1):
        o += [rep(box(e * 35.2, 5.5, -50, .5, 7.5, 2.6, D, WARM, 1.0), 7, 0, 0, 14), rep(box(e * 35.6, 0, -57, 1.2, 20, 2.2, S, F, .5), 8, 0, 0, 14)]
    # facade: three carved portals between buttresses
    zf = 60
    o += [box(0, 0, zf - 4, 46, 31, 8, S, F, .5), box(0, 31, zf - 4, 47.5, 1.4, 9, '#E2D0B4', F, .8), box(0, 32.4, zf - 3, 16, 7, 5, S, F, .6, top=.8), cyl(0, 36.2, zf, 2.5, .6, WHITE, WARM, 1.8, seg=14, rot=[90, 0, 0]), box(0, 39.4, zf - 3, 7, 4.5, 4, '#E2D0B4', F, .8, top=.5)]
    for x, w, h in ((0, 6.4, 12), (-15, 4.6, 9.5), (15, 4.6, 9.5)):
        o += [box(x, 0, zf + .4, w, h - w / 2, .7, D, WARM, 1.5), cyl(x, h - w / 2, zf + .1, w / 2, .7, D, WARM, 1.5, seg=12, rot=[90, 0, 0])]
        A = arch_line(x, 0, zf + .8, w + 1.6, h + .8, 8)
        o += [beam(p, q, .8, '#F0DFC4', F, 1.0) for p, q in zip(A, A[1:])]
        o += [cyl(x + s * (w / 2 + 1.9), 0, zf + .7, .6, 17, '#F0DFC4', F, .8, seg=7) for s in (-1, 1)] + [cyl(x + s * (w / 2 + 1.9), 18.6, zf + .7, .5, 9.5, '#F0DFC4', F, .8, seg=7) for s in (-1, 1)]
        o += [box(x, 17, zf + .5, w + 6, 1.5, 1.4, '#F0DFC4', F, .95), box(x, 28, zf + .5, w + 6, 1.4, 1.4, '#F0DFC4', F, .95), box(x, 19.8, zf + .3, w * .8, 6.6, .6, WHITE, '#FFE0B8', 1.15)]
    for e in (-1, 1):
        o += [box(e * 7.6, 0, zf + .6, 2.4, 33, 2.4, S, F, .62)]
        # bell towers
        x, z = e * 29.5, zf - 7
        o += [box(x, 0, z, 15.5, 32, 15.5, S, F, .52), box(x, 32, z, 17, 1.5, 17, '#F0DFC4', F, .95), box(x, 33.5, z, 13.6, 12, 13.6, S, F, .58), box(x, 45.5, z, 15, 1.3, 15, '#F0DFC4', F, .95), box(x, 46.8, z, 10.2, 7.6, 10.2, S, F, .64), box(x, 54.4, z, 11.4, 1.1, 11.4, '#F0DFC4', F, 1.0)]
        for s, ax in ((6.9, 0), (-6.9, 0), (6.9, 1), (-6.9, 1)):
            for k in (-1, 0, 1):
                q = (x + s, z + 4.1 * k) if ax else (x + 4.1 * k, z + s)
                o.append(box(q[0], 35.4, q[1], .5 if ax else 2.0, 7.6, 2.0 if ax else .5, D, '#FF9A3A', 1.25))
            q = (x + s * .75, z) if ax else (x, z + s * .75)
            o.append(box(q[0], 48.0, q[1], .5 if ax else 2.6, 4.8, 2.6 if ax else .5, D, '#FF9A3A', 1.3))
        for k in range(3):
            o.append(box(x + 4.8 * (k - 1), 8, zf + .9, .9, 18, .5, D, WARM, .8))
        o += [lathe(x, 55.5, z, [[5.9, 0], [5.2, .8], [4.3, 2.6], [3.8, 4.8], [3.0, 6.6], [1.4, 7.8], [.5, 8.2]], '#D8C4A4', '#FFC088', .85, seg=12, smooth=True), torus(x, 56.3, z, 5.6, .24, GOLD, GOLD, 1.6, axis='y', seg=14, sides=3), ball(x, 64.4, z, .95, GOLD, GOLD, 1.9, seg=7, rings=5), beam((x, 65, z), (x, 68, z), .3, GOLD, GOLD, 1.8), beam((x - 1, 67, z), (x + 1, 67, z), .3, GOLD, GOLD, 1.8)]
    # crossing dome with a tall lantern
    o += [cyl(0, 27, -14, 9.4, 8.5, S, F, .6, seg=12), around(box(0, 28.8, -.1, 2.2, 5.4, .5, D, WARM, 1.4), 12, 9.6, c=(0, -14)), cyl(0, 35.5, -14, 10.2, 1.0, '#F0DFC4', F, 1.0, seg=12), lathe(0, 36.5, -14, [[9.3, 0], [8.6, 3.4], [6.4, 6.6], [3.0, 8.6]], '#D8A038', '#FFB040', .8, seg=16, smooth=True), cyl(0, 44.8, -14, 2.3, 5.6, WARM, WARM, 1.6, seg=8), lathe(0, 50.4, -14, [[2.9, 0], [1.9, 1.5], [.3, 3.4]], '#D8A038', '#FFB040', 1.0, seg=8)]
    return o


def sagrario():
    """The carved red and white parish church beside the cathedral."""
    R, S, F = '#A8443A', '#EAD9BE', '#FFB078'
    o = [box(0, 0, -23, 48, 14, 40, R, '#D8604A', .5), prism([(-24, 0), (24, 0), (24, 1.2), (-24, 1.2)], 0, 13, R, '#D8604A', .55)]
    for i, (w, h) in enumerate(((40, 15.5), (32, 18), (24, 20.5), (17, 23), (10, 25))):
        o.append(box(0, 13 if i else 0, .3 + .02 * i, w, h - (13 if i else 0), 1.8, R, '#D8604A', .6))
        o += [box(e * w / 2, h - .3, .4, 1.3, 1.4, 2.0, S, F, 1.0) for e in (-1, 1)]
    for k, (y, h, w) in enumerate(((0, 9.2, 14.5), (9.8, 7.4, 13.2), (17.8, 4.6, 9.6))):
        o += [box(0, y, 1.4, w, h, 1.0, S, F, .72)] + [box(x * w / 5.2, y + .2, 2.0, .9, h - .4, .9, WHITE, F, 1.0, top=.7) for x in (-2, -1, 1, 2)] + [box(0, y + h, 1.7, w + 1.4, .6, 1.6, WHITE, F, 1.05)]
    o += [box(0, 0, 2.0, 3.8, 6.4, .7, '#3A1A20', WARM, 1.6), cyl(0, 13.4, 2.0, 1.5, .5, WARM, WARM, 1.8, seg=10, rot=[90, 0, 0]), cyl(0, 14, -23, 7.5, 3.4, S, F, .7, seg=8), lathe(0, 17.4, -23, [[7.4, 0], [6.4, 3.2], [3.4, 5.4], [1, 6.2]], '#D8A038', '#FFB040', .8, seg=12), cyl(0, 23.4, -23, 1.2, 2.6, WARM, WARM, 1.6, seg=8)]
    return o


def palace_front(L=196.0):
    """Lights on the long red palace front: windows, balconies, cornice, the
    bell over the middle door. Origin at the middle of the wall, front +z."""
    o = [box(0, 19.0, .3, L, .9, 1.0, '#E2C8A8', '#FFB078', 1.0), box(0, 6.4, .3, L, .5, .8, '#E2C8A8', '#FFB078', .8), box(0, 12.8, .3, L, .5, .8, '#E2C8A8', '#FFB078', .8)]
    n = 22
    st = (L - 10) / (n - 1)
    x0 = -(L - 10) / 2
    o += [rep(box(x0, y, .25, 2.0, h, .4, '#3A1418', WARM, g), n, st) for y, h, g in ((1.2, 3.8, .9), (7.6, 3.9, 1.5), (13.9, 3.4, 1.25))] + [rep(box(x0, 7.0, .7, 3.0, .5, 1.1, MARI, '#FF8A1A', 1.3), n, st), rep(box(x0, 19.9, .3, 1.5, 1.4, .8, '#B04A3C', '#E0604A', .7), n, st)]
    for x, h in ((0, 28), (-L / 2 + 5, 25), (L / 2 - 5, 25)):
        o += [box(x, 0, .4, 11 if x else 14, h, 1.6, '#A8443A', '#D8604A', .55), box(x, h, .5, 12 if x else 15, 1.0, 2.2, '#E2C8A8', '#FFB078', 1.0), box(x, .2, 1.3, 5.2, 7.2, .4, '#2A1018', WARM, 1.3), box(x, 9.4, 1.4, 4.4, 5.4, .4, '#3A1418', WARM, 1.6)]
    o += [arch(0, 29, .6, 7, 6.4, 1.6, 3.4, 4.6, '#E2C8A8', '#FFB078', .9), lathe(0, 30.0, .6, [[1.2, 0], [.9, .7], [.6, 1.9], [.1, 2.3]], GOLD, GOLD, 1.5, seg=8), box(0, 35.4, .6, 4, 1.6, 1.4, '#E2C8A8', '#FFB078', 1.0, top=.4)]
    o += fringe(-L / 2 + 2, L / 2 - 2, 18.9, 1.0, 2.0, FEAST, 7.0)
    return o


# ==================================================================== ofrenda
def ofrenda(deck):
    """Altar of the dead as a seven-step pyramid. The causeway runs through
    it (along z) at y = deck under a vault full of candles. 72 m wide."""
    o = []
    H = [4.4, 4.2, 4.2, 4.0, 3.8, 3.8, 3.6]
    W = [36, 31, 26, 21.4, 17.4, 13.4, 9.4]
    DP = [18.5, 16.4, 14.3, 12.2, 10.2, 8.2, 6.2]
    C = ['#8A1E6E', '#C22A7E', '#5A2AA8', '#1E8E8A', '#C22A7E', '#6A2AB8', '#C2503A']
    E = [MAGENTA, ROSE, VIOLET, TURQ, MAGENTA, VIOLET, MARI]
    y, top = 0.0, deck + 10.6
    for i, (h, w, d) in enumerate(zip(H, W, DP)):
        full = y >= top - .5
        for e in ((0,) if full else (-1, 1)):
            x, ww = (0, 2 * w) if full else (e * (w + 8.0) / 2, w - 8.0)
            o.append(box(x, y, 0, ww, h, 2 * d, C[i], E[i], .42))
            for s in (-1, 1):
                a, b = x - ww / 2, x + ww / 2
                o += [box(x, y + h - .34, s * (d + .1), ww + .3, .62, .9, MARI, '#FF7A0A', 1.35)]
                if s < 0:
                    o += fringe(a + .3, b - .3, y + h - .4, s * (d + .22), 1.8, FEAST, 3.4, i)
                n = max(1, int(ww // (2.3 if s < 0 else 4.6)))
                o += [rep(light(a + ww / n / 2, y + h, s * (d - .5), 1.0, .26), n, ww / n)]
            if not full or w > 12:          # candles down the flanks
                for q in ((e,) if e else (-1, 1)):
                    o += [box(q * w, y + h - .34, 0, .9, .62, 2 * d, MARI, '#FF7A0A', 1.3), rep(light(q * (w - .5), y + h, -d + 1.6, 1.0, .26), int(2 * d // 4.5), 0, 0, 4.5)]
        y += h
    # the vault: hoops of marigold and candle niches
    for z in (-18.7, -12.4, -6.2, 0, 6.2, 12.4, 18.7):
        out = abs(z) > 14
        yy0 = deck if not out else deck
        pts = arch_line(0, yy0, z, 16.0, 10.4, 9)
        o += [beam(p, q, 1.25 if out else .6, MARI if k % 2 else '#FF7A0A', MARI if k % 2 else '#FF6A0A', 1.4) for k, (p, q) in enumerate(zip(pts, pts[1:]))]
        if out:
            o += [flower(p[0], p[1], z + (.5 if z > 0 else -.5), 1.0, (MAGENTA, GOLD)[k % 2], 1.5, 6) for k, p in enumerate(pts)]
    for e in (-1, 1):
        o += [arch(0, deck - 1.2, e * 9.4, 16.6, 13.4, 5.2, 15.6, 11.4, '#6A1E5E', MAGENTA, .45, seg=10)]
        o += [rep(box(e * 7.96, deck + 1.6, z0, .3, 2.6, 1.5, WARM, FLAME, 1.7), 5, 0, 0, 5.2) for z0 in (-10.4,)] + [rep(candle(e * 7.6, deck + .2, -11.8, 1.1, .24)[0], 9, 0, 0, 2.95), rep(candle(e * 7.6, deck + .2, -11.8, 1.1, .24)[1], 9, 0, 0, 2.95)]
    # offerings on the steps: sugar skulls, bread of the dead, pumpkins, jugs
    st = [0]
    for h in H:
        st.append(st[-1] + h)
    for e in (-1, 1):
        o += skull(e * 28.0, st[1] + 2.1, -15.6, 2.0, MAGENTA, TURQ, MARI, 0) + skull(e * 18.6, st[3] + 1.9, -11.8, 1.8, TURQ, MAGENTA, LIME, 0)
        o += [ball(e * 23.4, st[2] + .9, -14.0, (1.6, 1.0, 1.4), '#D88A3A', '#FFA040', 1.0, seg=9, rings=5, half=True), *[beam((e * 23.4 - 1.3 * math.cos(a), st[2] + 1.6, -14.0 - 1.1 * math.sin(a)), (e * 23.4 + 1.3 * math.cos(a), st[2] + 1.6, -14.0 + 1.1 * math.sin(a)), .4, '#F0B060', '#FFC070', 1.1) for a in (.6, 2.2)]]
        o += [ball(e * 33.2, st[1] + .9, -15.8, (1.4, 1.0, 1.4), '#FF7A1A', '#FF7A1A', 1.1, seg=9, rings=5), *candle(e * 21.0, st[2] - 0, -14.4, 3.4, .55), *candle(e * 14.4, st[4], -10.6, 4.2, .6), *candle(e * 9.6, st[6], -6.6, 5.0, .7)]
    # crown: a great sugar skull under an arch of marigolds
    y = st[7]
    o += skull(0, y + 4.6, 0, 4.4, MAGENTA, TURQ, MARI, 2) if False else move(skull(0, 0, 0, 4.4, MAGENTA, TURQ, MARI, 2), 0, y + 4.6, 0, 180)
    A = arch_line(0, y - .5, .6, 16.5, 12.6, 14)
    o += [beam(p, q, 1.5, MARI if k % 2 else '#FF7A0A', MARI if k % 2 else '#FF6A0A', 1.4) for k, (p, q) in enumerate(zip(A, A[1:]))] + [flower(p[0], p[1], -.2, 1.2, (MAGENTA, GOLD, TURQ)[k % 3], 1.5, 6) for k, p in enumerate(A[::2])]
    return o


# ================================================================ Templo Mayor
def stone_serpent(k=1.0):
    """Head of a carved serpent, facing +z, 3 m high at k = 1."""
    S, F = '#9A8878', '#FF9A5A'
    o = [box(0, 0, -.6, 2.4, 1.0, 3.8, S, F, .55), box(0, 1.5, -.9, 2.3, 1.2, 3.2, S, F, .6, top=.86), box(0, 1.0, 1.1, 2.1, .5, .9, RED, RED, 1.2), box(0, 2.2, 1.0, 1.7, .8, .8, S, F, .7, top=.7), ribbon([((-.35, 1.2, 1.3), (.35, 1.2, 1.3)), ((-.3, .5, 2.5), (.3, .5, 2.5))], RED, RED, 1.6)]
    for e in (-1, 1):
        o += [ball(e * 1.05, 2.3, -.2, (.4, .5, .5), GOLD, GOLD, 1.9, seg=6, rings=3), box(e * .7, .95, 1.2, .25, .7, .25, WHITE, WHITE, 1.4), box(e * .7, 2.75, -.8, .8, .5, 1.8, TURQ, TURQ, 1.1)]
    return move(o, k=k)


def stepped(x, z, w, d, h, n, face, col, em, g=.45):
    """Terraced block that climbs away from its stair side (face = -1/1)."""
    return [box(x, h * i / n, z + face * -(d * i / n) / 2, w - .5 * i, h / n + .02, d * (1 - i / n), mix(col, '#FFFFFF', .05 * i), em, g + .03 * i) for i in range(n)]


def ruins(deck):
    """Excavated shells of the old temple, one behind the other; stairs look
    at the arriving runner (-z). Left (+x) the rain god's blue half, right the
    red half. The raised walkway passes in the middle along z."""
    o = []
    for k in range(5):
        z = -34 + 15.5 * k
        h = 4.0 + 2.1 * k
        for e in (-1, 1):
            c, em, n = ('#4A6A8A', '#2F8AC8', TURQ) if e > 0 else ('#8A4438', '#D8503A', '#FF6A3A')
            w = 27 - 2.0 * k
            o += stepped(e * (8.6 + w / 2), z + 5.0, w, 11.5, h, 4, 1, mix(STONE, c, .55), mix(UP, em, .6), .42)
            # stairs: thin lit treads, balustrades, serpent heads
            m = 4 + k
            for i in range(m):
                o.append(box(e * 16.5, h * (i + 1) / m - .2, z - 3.6 + 3.4 * i / m, 8.5, .22, .55, n, n, 1.25))
            for q in (11.6, 21.4):
                o += [box(e * q, 0, z - 2.0, 1.3, h * .98, 3.6, STONE, UP, .6, top=.8)]
            if k in (0, 2):
                o += move(stone_serpent(1.0 + .15 * k), e * 11.6, 0, z - 5.6, 180) + move(stone_serpent(1.0 + .15 * k), e * 21.4, 0, z - 5.6, 180)
            o += [rep(light(e * 9.6, h, z + 9.6, .8, .2), int(w // 3.2), e * 3.2)]
    # stubs of columns and offering stones
    for x, z, h, c in ((31, -40, 5, TURQ), (-31, -40, 5, RED), (34, -22, 7, TURQ), (-34, -22, 7, RED), (12, -44, 1.6, TURQ), (-12, -44, 1.6, RED)):
        o += [box(x, 0, z, 2.2, h, 2.2, STONE, UP, .55, top=.9), box(x, h, z, 2.6, .5, 2.6, c, c, 1.3), *candle(x, h + .5, z, 1.0, .3)]
    return o


def ghost_temple(deck):
    """The lost temple redrawn in light above its ruins: every edge a neon
    line. The runner enters through its stairway. Same frame as ruins()."""
    o = []
    B, R, C = TURQ, '#FF5A3A', '#FFD08A'
    t, n, H = .34, 5, 6.4
    hw, z0, z1 = 40.0, -40.0, 44.0
    lvl = lambda i: (hw - 4.6 * i, z0 + 5.2 * i, z1 - 4.0 * i)
    for i in range(n):
        w, a, b = lvl(i)
        y0, y1 = 4 + H * i, 4 + H * (i + 1)
        w2, a2, b2 = lvl(i + .55)
        for e, c in ((1, B), (-1, R)):
            for y, ww, za, zb in ((y1, w2, a2, b2),):
                o += [beam((e * 11.6, y, za), (e * ww, y, za), t, c, c, 1.9), beam((e * ww, y, za), (e * ww, y, zb), t, c, c, 1.6), beam((e * ww, y, zb), (e * (1 if i else 9), y, zb), t, c, c, 1.4)]
            o += [beam((e * w, y0, a), (e * w2, y1, a2), t, c, c, 1.8), beam((e * w, y0, b), (e * w2, y1, b2), t, c, c, 1.4)]
    # stairway lines up to the twin shrines
    top = 4 + H * n
    wt, at0, _ = lvl(n - .45)
    for e, c in ((1, B), (-1, R)):
        for x in (3.2, 11.2):
            o.append(beam((e * x, deck + 11.4 if x < 4 else 1.0, z0 + (7.4 if x < 4 else -4)), (e * x, top, at0), .5, C, C, 1.8))
        X = (3.0, 15.0)
        zf, zb = at0 + 3, at0 + 15
        for x in X:
            for z in (zf, zb):
                o += [beam((e * x, top, z), (e * x, top + 8, z), t, c, c, 1.9)]
            o += [beam((e * x, top + 8, zf), (e * x, top + 8, zb), t, c, c, 1.9), beam((e * x, top + 8, zf), (e * (x + (1.6 if x < 9 else -1.6)), top + 16, zf + 2.4), t, c, c, 1.9), beam((e * x, top + 8, zb), (e * (x + (1.6 if x < 9 else -1.6)), top + 16, zb - 2.4), t, c, c, 1.9)]
        for y, dx, dz in ((top + 8, 0, 0), (top + 16, 1.6, 2.4)):
            o += [beam((e * (3.0 + dx), y, zf + dz), (e * (15.0 - dx), y, zf + dz), t, c, c, 2.0), beam((e * (3.0 + dx), y, zb - dz), (e * (15.0 - dx), y, zb - dz), t, c, c, 1.8)]
        o += [beam((e * 7.0, top, zf), (e * 7.0, top + 5, zf), t, C, C, 2.0), beam((e * 11.0, top, zf), (e * 11.0, top + 5, zf), t, C, C, 2.0), beam((e * 7.0, top + 5, zf), (e * 11.0, top + 5, zf), t, C, C, 2.0)]
    return o


def serpent_gate(deck):
    """Two stone serpents guard the way out to the lake; a lintel of old
    glyph blocks rests on them. Along z, on the deck (y = 0)."""
    o = []
    for e, c, em in ((1, '#4A7A9A', '#2FA0D8'), (-1, '#9A4A3A', '#E0563A')):
        o += [box(e * 11.0, -deck, 0, 7.4, deck + 3.2, 9, STONE, UP, .5, top=.94), box(e * 10.7, 3.2, .8, 6.0, 7.8, 5.4, c, em, .6, top=.94)] + move(stone_serpent(1.55), e * 10.2, 3.2, -3.4, 180)
        o += [box(e * 10.7, y, -1.95, 6.2, .4, .5, (TURQ if e > 0 else MARI), (TURQ if e > 0 else MARI), 1.7) for y in (8.6, 10.4)]
        o += fire(e * 10.7, 14.4, .8, 1.6)
    o += [box(0, 11.0, .8, 28, 3.2, 5.0, STONE, UP, .6), box(0, 10.75, .8, 28.6, .35, 5.4, MARI, MARI, 1.6), box(0, 14.2, .8, 28.6, .5, 5.6, '#C8B09A', UP, .9)]
    for i in range(9):        # glyph discs
        x = -11.2 + 2.8 * i
        c = (TURQ, MARI, MAGENTA)[i % 3]
        o += [torus(x, 12.6, -1.85, .95, .2, c, c, 1.7, seg=8, sides=3), box(x, 12.2, -1.9, .7, .7, .3, GOLD, GOLD, 1.6)]
    return o


def fire(x, y, z, r, k=1.0):
    """Bowl with a tall flame."""
    return [lathe(x, y, z, [[r * .5, 0], [r * .55, r * .3], [r, r * .8], [r * 1.05, r * 1.0]], '#6A4A3E', '#C8683A', .6, seg=9), cyl(x, y + r * .95, z, r * .9, r * .12, '#FF5A12', '#FF5A12', 2.0, seg=9),
            lathe(x, y + r, z, [[r * .75, 0], [r * .85, r * .6], [r * .45, r * 1.7], [.03, r * 3.0 * k]], '#FF7A1A', '#FF6A12', 1.7, seg=7), lathe(x + r * .1, y + r, z - .1, [[r * .5, 0], [r * .55, r * .5], [r * .22, r * 1.4], [.02, r * 2.2 * k]], '#FFE08A', '#FFD060', 2.6, seg=6)]


def great_temple():
    """The rebuilt great temple: four and a half terraces, double stair, twin
    shrines (blue for the rain, red for the sun) and fire bowls. Front to +z,
    origin under the middle; 84 x 70 m, 46 m high."""
    o = []
    S, F = '#8E7768', '#D88A62'
    T = [(42, 35, 0, 6.6), (37.2, 30.6, 6.6, 6.6), (32.4, 26.2, 13.2, 6.4), (27.6, 21.8, 19.6, 6.4), (22.8, 17.4, 26.0, 5.6)]
    for i, (w, d, y, h) in enumerate(T):
        o += [box(0, y, 0, 2 * w, h, 2 * d, S, F, .38 + .03 * i, top=.955), box(0, y + h - .5, 0, 2 * w * .955 + .7, .7, 2 * d * .955 + .7, '#C8A890', '#FFA878', .8)]
        yt = y + h + .2
        for e in (-1, 1):
            x0, w1 = e * 21.0, w * .955 - .7
            if w1 > 22:
                n = int((w1 - 20.5) // 2.4) + 1
                o.append(rep(light(e * w1, yt, d * .955 - .7, 1.0, .26), n, -e * 2.4))
            o.append(rep(light(e * w1, yt, -d * .9, 1.0, .26), int(1.8 * d // 4.4), 0, 0, 4.4))
            o.append(box(e * (w * .977 + .2), y + 1.2, 0, .3, .5, 2 * d * .9, MARI, '#FF8A1A', 1.0))
            c = BLUE if e > 0 else RED
            if w > 24:
                o += [rep(box(e * (22.6 + 2.6 * 0), y + h * .42, d * .985, 1.5, 1.5, .4, (TURQ if e > 0 else MARI), (TURQ if e > 0 else MARI), 1.3), max(1, int((w - 22.5) // 3.2)), e * 3.2)]
    # double stair with balustrades
    n, z0, z1, top = 26, 41.5, 17.0, 31.8
    for e in (-1, 1):
        c, em = ('#4A6E92', '#2F8AD0') if e > 0 else ('#94483A', '#E0563A')
        for i in range(n):
            t = i / n
            o.append(box(e * 9.6, top * t, z0 + (z1 - z0) * (t + .5 / n), 14.4, top / n + .02, (z0 - z1) / n + .3, mix(S, c, .5), mix(F, em, .55), .5 + .16 * (i % 2)))
        for x in (1.7, 17.6):
            o += [ribbon([((e * x - 1.15, top * t + 1.3, z0 + (z1 - z0) * t), (e * x + 1.15, top * t + 1.3, z0 + (z1 - z0) * t)) for t in (0, 1)], '#C8A890', '#FFA878', .9)]
            for q in (-1.15, 1.15):
                o.append(ribbon([((e * x + q, top * t, z0 + (z1 - z0) * t), (e * x + q, top * t + 1.3, z0 + (z1 - z0) * t)) for t in (0, 1)], S, F, .5))
                o.append(beam((e * x + q, 1.4, z0), (e * x + q, top + 1.4, z1), .3, TURQ if e > 0 else MARI, TURQ if e > 0 else MARI, 1.7))
            o += move(stone_serpent(1.35), e * x, 0, z0 + 2.4)
        for i in range(0, n, 2):       # candles on the treads beside the way up
            t = (i + 1) / n
            o += [light(e * x, top * t, z0 + (z1 - z0) * t - .4, .9, .24) for x in (3.6, 15.8)]
    # shrines with tall roof combs
    y = 31.8
    for e in (-1, 1):
        x = e * 11.0
        c, em, c2 = ('#2A6EC0', BLUE, TURQ) if e > 0 else ('#C2382E', '#FF4A32', MARI)
        o += [box(x, y, 0, 16.4, 1.2, 15, '#C8A890', '#FFA878', .8), box(x, y + 1.2, -.6, 14.6, 5.8, 12.4, c, em, .62), box(x, y + 1.2, 5.7, 5.2, 4.8, .6, '#2A0E12', '#FFB050', 1.6), box(x, y + 7.0, -.6, 15.8, .8, 13.6, WHITE, WHITE, 1.1), box(x, y + 7.8, -.6, 14.2, 7.0, 11.6, c, em, .68, top=.78), box(x, y + 14.8, -.6, 12.2, .8, 10.2, WHITE, WHITE, 1.1)]
        for k in range(5):
            o.append(box(x - 4.6 + 2.3 * k, y + 15.6, -.6, 1.2, 1.7, 1.6, c2, c2, 1.5))
        if e > 0:
            o += [rep(box(x - 5.2, y + 8.4, 5.05, 1.1, 5.4, .5, WHITE, WHITE, 1.25, rot=[-6, 0, 0]), 5, 2.6)]
        else:
            o += [ball(x + 2.6 * (k - 2), y + 9.6 + 2.8 * j, 5.0 - .5 * j, .75, WHITE, WHITE, 1.35, seg=6, rings=3) for k in range(5) for j in range(2)]
        o += [box(x + q * 6.2, y + 1.2, 5.6, 1.4, 5.8, .8, c2, c2, 1.1) for q in (-1, 1)]
        o += fire(e * 20.6, y + .2, 9.0, 1.9) + fire(e * 24.0, 0, 46, 2.6, 1.2) + fire(e * 31.0, 13.2, 27.5, 1.6)
    o += fire(0, y, 9.5, 1.5)
    return o


def island(w0, d0):
    """Quay round the temple: steps into the water, marigold carpet."""
    o = [box(0, 0, 0, 2 * w0, .7, 2 * d0, '#4A3A38', '#8A5A48', .34), box(0, .7, 0, 2 * w0 - 4, .7, 2 * d0 - 4, '#5A4642', '#9A6450', .4), box(0, 1.38, d0 - 9, 26, .12, 14, MARI, '#FF7A0A', .8)]
    for s in (-1, 1):
        o += [rep(light(-w0 + 1, .7, s * (d0 - .9), .9, .26), int(2 * w0 // 3.6), 3.6), rep(light(s * (w0 - .9), .7, -d0 + 1, .9, .26), int(2 * d0 // 4), 0, 0, 4)]
    return o


# =================================================================== mountains
def volcano(R=660.0, H=330.0, seed=5):
    """Snow-capped cone with a glowing crater and a drifting plume."""
    rng = random.Random(seed)
    n = 30
    ph = [rng.uniform(0, 6.28) for _ in range(4)]
    rough = lambda a, t: 1 + (.055 * math.sin(3 * a + ph[0]) + .04 * math.sin(7 * a + ph[1]) + .03 * math.sin(13 * a + ph[2])) * (1 - .6 * t)
    T = [0, .16, .32, .48, .60, .72, .84, 1.0]
    rad = lambda t: R * (.075 + .925 * (1 - t) ** 1.32)
    ring = lambda t, dy=None: [[round(rad(t) * rough(2 * math.pi * k / n, t) * math.cos(2 * math.pi * k / n), 1), round(H * t + (dy(k) if dy else 0), 1), round(rad(t) * rough(2 * math.pi * k / n, t) * math.sin(2 * math.pi * k / n), 1)] for k in range(n)]
    o = [_p('loft', '#2E1A44', ramp(['#2A1450', '#4A2272'], (t0 + t1) / 2), .62, rings=[ring(t0), ring(t1)], caps=False) for t0, t1 in zip(T, T[1:])]
    # snow with tongues running down the gullies
    jag = [H * (-.10 * (k % 2) - .07 * rng.random() - .08 * (k % 5 == 0)) for k in range(n)]
    base = []
    for k in range(n):
        t = .56 + jag[k] / H
        a = 2 * math.pi * k / n
        r = rad(t) * rough(a, t) * 1.012 + 1.5
        base.append([round(r * math.cos(a), 1), round(H * t + 1, 1), round(r * math.sin(a), 1)])
    up = lambda t: [[round(x * 1.012 + 1.5 * (1 if x > 0 else -1), 1), round(y + 1, 1), round(z * 1.012 + 1.5 * (1 if z > 0 else -1), 1)] for x, y, z in ring(t)]
    for k in range(n):                      # facets shaded one by one
        j = (k + 1) % n
        shade = .5 + .5 * math.cos(2 * math.pi * (k + .5) / n - 3.6)
        c = mix('#7A6AC8', '#EAE6FF', shade)
        r1, r2 = up(.72), up(.86)
        r3 = up(1.0)
        for A, B in ((base, r1), (r1, r2), (r2, r3)):
            o.append(ribbon([(A[k], A[j]), (B[k], B[j])], c, c, .74))
    rc = rad(1.0)
    o += [cyl(0, H * .985, 0, rc * 1.03, H * .03, '#FF7A2A', '#FF6A1A', 1.9, seg=16)]
    # plume: lit from below, drifting to one side
    for i in range(13):
        t = i / 12
        c = ramp(['#FF7A2A', '#E8508A', '#8A3A9A', '#5A2E86', '#43246E'], t)
        x, y = 330 * t ** 1.7 + rng.uniform(-10, 10), H + 16 + 205 * t ** .8
        r = 26 + 74 * t
        o.append(ball(x, y, rng.uniform(-14, 14), (r * 1.18, r * .84, r), c, c, 1.25 - .55 * min(1, t * 2), seg=9, rings=5, smooth=True))
    return o


def sleeping_mountain(L=1250.0, H=150.0):
    """The long snowy ridge that looks like somebody asleep under a sheet."""
    prof = [(-.5, 0), (-.42, .3), (-.34, .52), (-.29, .9), (-.24, .78), (-.17, .62), (-.08, 1.0), (.02, .93), (.12, .66), (.22, .72), (.30, .55), (.40, .28), (.5, 0)]
    o, cols = [], ['#EAE6FF', '#A89AE0']
    P = [(L * u, H * v) for u, v in prof]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        c = '#3A1E62'
        o.append(ribbon([((a[0], a[1] * .62, 40), (a[0] * 1.02, 0, 160)), ((b[0], b[1] * .62, 40), (b[0] * 1.02, 0, 160))], c, c, .8))
        s = cols[i % 2]
        o.append(ribbon([((a[0], a[1], 0), (a[0], a[1] * .6, 41)), ((b[0], b[1], 0), (b[0], b[1] * .6, 41))], s, s, .62))
    return o


def foothills(R0, a0, a1, seed=2, h=62.0):
    """Dark ridge along the far shore with village lights."""
    rng = random.Random(seed)
    o, n = [], 26
    P = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        P.append((R0 * math.cos(a), h * (.35 + .65 * abs(math.sin(i * 1.7 + seed)) * rng.uniform(.5, 1)), R0 * math.sin(a)))
    for i, (p, q) in enumerate(zip(P, P[1:])):
        c = ('#2A1448', '#30184E')[i % 2]
        o.append(ribbon([((p[0], 0, p[2]), p), ((q[0], 0, q[2]), q)], c, c, .85))
        for _ in range(2):
            t = rng.random()
            o.append(box(p[0] * .985 + (q[0] - p[0]) * t, 2 + rng.random() * 9, p[2] * .985 + (q[2] - p[2]) * t, 2.6, 2.6, 2.6, WARM, rng.choice([WARM, MARI, ROSE]), 2.0))
    return o


# ==================================================================== small
def flower_arch(word=None, w=17.4, h=11.4, c=MARI, c2=MAGENTA, size=1.7):
    """Marigold arch over the road, read by the arriving runner (from -z)."""
    pts = arch_line(0, 0, 0, w, h, 12)
    d = '#FF7A0A' if c == MARI else mix(c, BLUE, .6)
    o = [beam(p, q, 1.3, c if k % 2 else d, c if k % 2 else d, 1.2) for k, (p, q) in enumerate(zip(pts, pts[1:]))]
    o += [flower(p[0], p[1], -.6, .85, (c2, GOLD, TURQ)[k % 3], 1.5, 6) for k, p in enumerate(pts[1:-1])]
    for e in (-1, 1):
        o += [box(e * w / 2, 0, 0, 2.4, 1.2, 2.4, '#7A2A5A', c2, .7), *candle(e * (w / 2 + 1.5), 0, -1.2, 1.5, .3), *candle(e * (w / 2 + 2.2), 0, -.4, 1.0, .28)]
    if word:
        L = len(word) * size * .95 + 1.2
        o += [box(0, h + .8, 0, L, size + 1.1, .5, '#3A1050', VIOLET, .5), box(0, h + .6, 0, L + .4, .25, .7, c2, c2, 1.8), box(0, h + 1.9 + size, 0, L + .4, .25, .7, c2, c2, 1.8)] + move(text(word, 0, h + 1.4, .4, size, GOLD, 2.4), 0, 0, 0, 180)
    return o


def hemicycle():
    """White marble half-ring of columns."""
    M, F = '#F4EAE0', '#FFD0B0'
    o = [around(cyl(0, 1.6, 0, .75, 8.4, M, F, .8, seg=7), 13, 12.5, 180, 375), around(box(0, 10, 0, 6.1, 1.6, 2.4, M, F, .9), 13, 12.5, 180, 375), around(box(0, 0, 0, 6.2, 1.6, 4, '#CDBFB4', F, .5), 13, 12.5, 180, 375),
         box(0, 0, -12, 7, 14, 4, M, F, .85), box(0, 14, -12, 8, .8, 5, WHITE, F, 1.1), box(0, 14.8, -12, 3, 2.4, 2.4, GOLD, GOLD, 1.0, top=.6)]
    return o


def fountain(r=8.0, c=TURQ):
    """Tiered basin with water of light."""
    o = [cyl(0, 0, 0, r, .9, '#A08A80', UP, .5, seg=18), cyl(0, .9, 0, r - .7, .1, '#1E6A8A', c, .8, seg=18), torus(0, .95, 0, r - .2, .22, MARI, MARI, 1.5, axis='y', seg=20, sides=3), lathe(0, .9, 0, [[.8, 0], [.6, 2.6], [3.0, 3.4], [3.2, 3.7]], '#C8B4A4', '#FFC0A0', .7, seg=12), lathe(0, 4.3, 0, [[.5, 0], [.4, 1.8], [1.6, 2.4], [1.7, 2.6]], '#C8B4A4', '#FFC0A0', .8, seg=10)]
    for k in range(9):
        a = 2 * math.pi * k / 9
        q = lambda d, y: (d * math.cos(a), y, d * math.sin(a))
        o += poly([q(.2, 7.2), q(1.5, 8.6), q(3.2, 6.8), q(4.6, 1.2)], .16, WHITE, c, 1.5)
    o += [around(light(0, .9, 0, .8, .2), 18, r + .7)]
    return o

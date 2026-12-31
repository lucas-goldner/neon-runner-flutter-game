"""Everything on the horizon: the volcano, the table mountain across the bay,
the snowy hills behind the church. Seen from 700 m to 2 km away."""
import math

from rvk_kit import *  # noqa: F403


def volcano(h=360, r=390):
    """Snow-capped cone with a broken crater, a fountain, a glowing cloud and
    a lava river that forks on its way down. Local +z looks at the city."""
    n = 26
    lip = lambda a: 1 - .13 * max(0, math.cos(a)) ** 6          # the breach, towards +z

    def ring(t, k=0.0):
        out = []
        for i in range(n):
            a = 2 * math.pi * i / n
            rr = r * (1 - t) ** 1.55 * (1 + .11 * math.sin(a * 5 + 1) * (1 - t) + .13 * (noise(i, round(t * 20)) - .5)) + 34 * (t ** .5)
            y = h * t * (lip(a) if t > .9 else 1) + k
            out.append((math.sin(a) * rr, y, math.cos(a) * rr))
        return out

    ts = [0, .1, .22, .36, .5, .64, .78, .9, 1]
    R = [ring(t) for t in ts]
    o = []
    # dark ash slopes below, snow above, both in slices so that the light breaks on them
    for a, b in zip(range(len(ts)), range(1, len(ts))):
        t = ts[b]
        snow = t < .92
        c = '#C9D8F2' if t < .3 else ('#E4EEFF' if snow else '#4A2A2C')
        o.append(loft([R[a], R[b]], c, '#5E86D8' if snow else '#FF5A1F', .17 if snow else .5, caps=False))
    # bare ridges
    for i in range(0, n, 2):
        a = 2 * math.pi * (i + .5) / n
        P = []
        for t in (.96, .8, .64, .5, .38 - .1 * noise(i, 3)):
            rr = r * (1 - t) ** 1.55 * 1.03 + 34 * t ** .5
            w = a + .1 * (noise(i, t) - .5)
            P.append((math.sin(w) * rr, h * t + 1.5, math.cos(w) * rr))
        for (p, q), th in zip(zip(P, P[1:]), (4, 7, 9, 7)):
            o.append(beam(p, q, th, BASALT, '#33405E', .5))
    # crater: a glowing pool below the lip
    top = [(math.sin(2 * math.pi * i / 12) * 30, h * .93, math.cos(2 * math.pi * i / 12) * 30) for i in range(12)]
    o.append(loft([top, [(x * .9, y + 2, z * .9) for x, y, z in top]], EMBER, EMBER, 2.6))

    def river(a0, a1, t1, w0, w1, wob, m=11):
        """Ribbon of lava lying on the slope."""
        rings = []
        for i in range(m + 1):
            t = .9 + (t1 - .9) * i / m
            a = a0 + (a1 - a0) * (i / m) + wob * math.sin(i * 1.35)
            rr = r * max(0, 1 - t) ** 1.55 * 1.1 + 36 * max(t, 0) ** .5 + 3
            w = w0 + (w1 - w0) * i / m
            c, s = math.cos(a), math.sin(a)
            y = h * t
            rings.append([(s * rr - c * w, y + 2, c * rr + s * w), (s * rr + c * w, y + 2, c * rr - s * w),
                          (s * rr + c * w * .6, y + 7, c * rr - s * w * .6 + 2), (s * rr - c * w * .6, y + 7, c * rr + s * w * .6 + 2)])
        return rings

    main, left, right = river(0, .1, .02, 9, 20, .035), river(.03, -.42, .12, 6, 12, .03, 9), river(-.02, .5, .2, 5, 10, .03, 9)
    for R2, g in ((main, 2.3), (left, 1.9), (right, 1.8)):
        o.append(loft(R2, LAVA, LAVA, g))
        o.append(loft([[tuple(v * k + d for v, k, d in zip(p, (1, 1, 1), (0, 2.5, 3))) for p in q] for q in
                       [[q[3], q[2], tuple((a + b) / 2 for a, b in zip(q[1], q[2])), tuple((a + b) / 2 for a, b in zip(q[0], q[3]))] for q in R2]], EMBER, EMBER, g * .8))
    # fountain
    for i in range(17):
        a, u = 2 * math.pi * i / 17, noise(i, 7)
        lean, up = 14 + 44 * u, 70 + 95 * (1 - u) * (.6 + .4 * noise(i, 2))
        x, z = math.sin(a), math.cos(a)
        P = [(x * lean * k + noise(i) * 4, h * .92 + up * (4 * k - 3.1 * k * k) / 1.25, z * lean * k) for k in (0, .3, .6, .95)]
        for (p, q), t, c in zip(zip(P, P[1:]), (9, 6, 3.4), ('#FFE08A', EMBER, LAVA)):
            o.append(beam(p, q, t, c, c, 2.6))
    # ash cloud lit from below, drifting away
    for x, y, z, rr, g in ((10, 175, -10, 46, .75), (52, 222, -30, 62, .5), (112, 262, -60, 76, .34), (188, 296, -90, 88, .22), (-24, 214, -40, 44, .5), (275, 322, -120, 92, .13)):
        o.append(ball(x, h + y - 60, z, [rr * 1.15, rr * .8, rr], '#3B3350', mix('#FF6A3A', '#7A4AA0', min(1, (y - 175) / 160)), g, seg=9, rings=6, smooth=True))
    return o


def table_mountain(x0, x1, z, h, n=34, seed=1, depth=170):
    """The long flat-topped mountain across the bay: snow on ledges, dark
    basalt bands between them, gullies. Runs along x, faces +z."""
    o = []
    X = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    env = [min(1, math.sin(math.pi * min(1, max(0, i / n)) * .98 + .03) * 1.7) for i in range(n + 1)]
    top = [h * e * (.84 + .16 * math.sin(i * .55 + seed) + .1 * (noise(i, seed) - .5)) for i, e in enumerate(env)]
    gul = [26 * noise(i, seed, 5) + 14 * math.sin(i * 1.9) for i in range(n + 1)]
    prof = [(0, 0), (.36, .34), (.43, .5), (.62, .66), (.68, .82), (.8, 1.0)]
    P = [[(x, t * v, z - depth * u + g * (1 - v * .4)) for x, t, g in zip(X, top, gul)] for u, v in prof]
    for k, (a, b) in enumerate(zip(P, P[1:])):
        rock = k in (1, 3)
        o.append(skin(list(zip(a, b)), '#3A4A70' if rock else '#D6E4FF', '#3C5CA8' if rock else '#6C93E8', .34 if rock else .26, (0, -1, -1), 8))
    o.append(skin([(p, (p[0], p[1] - 4, p[2] - 90)) for p in P[-1]], SNOW, '#7FB0FF', .3, t=8))
    o.append(loft([[p, (p[0], p[1] + 4.5, p[2])] for p in P[-1][1:-1]], '#000000', '#A8EAFF', 1.1, caps=False))
    return o


def ridge(P, seed=1, depth=230):
    """Alpine ridge: P = [(x, z, height)] along the crest as seen from the
    north; snow fields, bare ribs, a moonlit edge."""
    o, n = [], len(P)
    rows = []
    for i, (x, z, h) in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(n - 1, i + 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        m = math.hypot(dx, dz) or 1
        fx, fz = dz / m, -dx / m                       # towards the viewer
        j = lambda k: noise(i, k, seed) - .5
        rib = 1 if i % 2 else -1                       # ribs and gullies by turns
        q = [(x + fx * depth * u + 30 * j(k) * u, h * (v + (.05 * rib + .06 * j(k + 9)) * (0 < v < 1)), z + fz * depth * (u + (.09 * rib if 0 < u < 1 else 0)))
             for k, (u, v) in enumerate(((1, 0), (.62, .22), (.36, .5), (.16, .78), (0, 1)))]
        rows.append(q)
    for k in range(4):
        rock = k == 2
        o.append(sheet(rows, k, '#7F97C8' if rock else '#D6E4FF', '#4C6FC0' if rock else '#6C93E8', .26, (0, -1, 1), 8))
    o.append(loft([[q[4], (q[4][0], q[4][1] + 4, q[4][2])] for q in rows], '#000000', '#A8EAFF', 1.05, caps=False))
    return o


def alps(x0, x1, z0, z1, n, h, seed=1):
    """Crest line for ridge(): a few summits with saddles in between."""
    P = []
    for i in range(n + 1):
        t = i / n
        env = math.sin(math.pi * min(1, max(0, t)) * .96 + .06) ** .5
        s = .5 + .28 * math.sin(t * 17 + seed) + .16 * math.sin(t * 41 + seed * 2) + .3 * (noise(i, seed) - .5)
        P.append((x0 + (x1 - x0) * t, z0 + (z1 - z0) * t - 260 * math.sin(math.pi * t) + 40 * noise(i, seed, 3), h * env * max(.22, s)))
    return P

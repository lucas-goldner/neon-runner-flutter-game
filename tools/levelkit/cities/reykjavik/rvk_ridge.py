"""The imagined ridge of lava and ice between the shore and the church. Built
in the design frame along the track: at(s, lat) -> (x, z), yy(s) = height,
lat > 0 = right."""
import math

from rvk_kit import *  # noqa: F403

COOLED, CE = '#262C42', '#3A4570'


def lava_field(at, yy, s0, s1, skip=lambda s, lat: False):
    """Slopes of broken lava on both sides of the climb, with glowing cracks,
    snow in the lee, and fire along the edge of the track."""
    o = []
    n = max(2, round((s1 - s0) / 9))
    for sd in (-1, 1):
        rows = []
        for i in range(n + 1):
            s = s0 + (s1 - s0) * i / n
            y = max(.25, yy(s) - .75)
            q = [(7.15, y), (9.2 + noise(i, sd), y + .9 + 1.5 * noise(i, sd, 2)), (12.6 + 1.6 * noise(i, sd, 3), y * .82 + 2.4 * noise(i, sd, 4)), (17.5 + 2.5 * noise(i, sd, 5), y * .45 + 1.6 * noise(i, sd, 6)), (24 + 5 * noise(i, sd, 7), 0)]
            rows.append((s, q))
        P = [[(lambda w, h: (w[0], h, w[1]))(at(s, sd * a), h) for a, h in q] for s, q in rows]
        # two tones: dark rock below, snow-dusted crust on top
        for k, (c, e, g) in enumerate((('#23263A', '#363E62', .6), (COOLED, CE, .62), ('#D6E4FA', '#6C9AE4', .3), (COOLED, CE, .5))):
            o.append(sheet(P, k, c, e, g))
        # cracks: zigzags running down the slope
        for i in range(n):
            if noise(i, sd, 8) < .3:
                continue
            u = noise(i, sd, 9)
            pts = []
            for k in range(5):
                a, b = P[i][k], P[i + 1][k]
                t = min(.95, max(.05, u + .35 * (noise(i, k, sd) - .5)))
                pts.append(tuple(a[j] + (b[j] - a[j]) * t + (.24 if j == 1 else 0) for j in range(3)))
            m = 5 if noise(i, sd, 11) > .4 else 4
            d = (P[i + 1][0][0] - P[i][0][0], P[i + 1][0][2] - P[i][0][2])
            o.append(ribbon(pts[:m], .5, LAVA, 2.5, d))
            if noise(i, sd, 12) > .3:         # a fork along the crust
                a, b = pts[2], P[i + 1][3]
                o.append(ribbon([a, (b[0], b[1] + .25, b[2])], .4, EMBER, 2.3, d))
    return o


def geyser(h, w=2.6, k=1.0):
    """Pool, bulging column and steam."""
    o = [lathe(0, -.4, 0, [(w * 2.2, 0), (w * 1.7, .55), (w * 1.35, .75), (w * 1.2, .55)], '#D9E8FF', '#7FB0F0', .42, seg=11), cyl(0, 0, 0, w * 1.28, .22, '#27E0E8', '#19C8E0', 1.7, seg=11)]
    o += [lathe(0, 0, 0, [(w * .75, 0), (w * .42, h * .12), (w * .3, h * .5), (w * .46, h * .78), (w * .72, h * .93), (w * .3, h)], '#DDFBFF', '#7FE6FF', .95, seg=9),
          lathe(0, 0, 0, [(w * .34, 0), (w * .2, h * .3), (w * .22, h * .82), (.05, h * 1.08)], WHITE, '#E8FFFF', 1.5, seg=6)]
    for i in range(9):
        a = i * 2.4
        o.append(bulb(math.cos(a) * w * (.6 + .06 * i), h * (.68 + .045 * i), math.sin(a) * w * (.6 + .06 * i), .22, '#DFFBFF', 1.8))
    for x, y, z, rr, al in ((.6, .92, 0, 2.3, .3), (1.9, 1.18, .5, 3.0, .22), (3.6, 1.42, .2, 3.8, .15)):
        o.append(ball(x * k, h * y, z, rr, '#CFE6F5', '#6FA8D8', .22, alpha=al, seg=8, rings=5))
    return o


def steam(h=6, r=1.6):
    return [ball(.35 * i, .8 + h * i / 3, .2 * i, r * (.6 + .32 * i), '#CFE6F5', '#6FA8D8', .2, alpha=.26 - .055 * i, seg=7, rings=4) for i in range(4)]


CAVE = [(7.3, -.9), (8.3, 1.6), (9.0, 4.8), (8.2, 8.2), (5.4, 11.2), (1.8, 12.6), (-1.8, 12.6), (-5.4, 11.2), (-8.2, 8.2), (-9.0, 4.8), (-8.3, 1.6), (-7.3, -.9)]


def ice_cave(at, yy, s0, s1):
    """The blue tunnel through the glacier: scalloped walls, veins of light,
    icicles, crystals. Open at both ends."""
    o = []
    n = round((s1 - s0) / 6.5)
    S = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
    inner = []
    for i, s in enumerate(S):
        y, ring = yy(s), []
        flare = 1 + .16 * max(0, 1 - min(i, n - i) / 1.5)
        for k, (a, b) in enumerate(CAVE):
            j = .75 * noise(i, k, 21) * (1 if abs(a) > 7.4 or b > 8 else .4)
            aa = (abs(a) + j) * (1 if a > 0 else -1) * flare
            x, z = at(s, aa)
            ring.append((x, y + (b + (j if b > 8 else 0)) * (flare if b > 0 else 1), z))
        inner.append(ring)
    m = len(CAVE)
    out = [(lambda c, p: (p[0] - c[0], p[1] - yy(s) - 5, p[2] - c[1]))(at(s, 0), q[0]) for s, q in zip(S, inner)]
    # wall panels, one loft per strip so that colours can change up the wall
    for k in range(m - 1):
        t = abs(k - (m - 2) / 2) / ((m - 2) / 2)      # light falls through the crown
        c = ramp(['#A8F0FF', '#4CC4FF', '#1E84F4', '#0F4FC4', '#0B3596'], t)
        o.append(sheet(inner, k, mix(c, '#0A2A6A', .25), c, .62, out))
    # veins of light at every other ring, brighter at the mouths
    for i, q in enumerate(inner):
        if i % 2 == 0 or i == n:
            end = i in (0, n)
            e = '#DFFBFF' if end else ['#5FF0FF', '#7FB8FF', '#6FFFE0'][i // 2 % 3]
            o += poly(q, .34 if end else .2, e, e, 2.2 if end else 1.5)
    # icicles from the vault and crystals along the walls
    for i in range(n * 3):
        s = S[0] + 3 + (S[-1] - S[0] - 6) * noise(i, 31)
        a = -5.2 + 10.4 * noise(i, 32)
        h = 1.1 + 2.3 * noise(i, 33)
        x, z = at(s, a)
        top = 12.9 - .062 * a * a * 1.3
        o.append(cyl(x, yy(s) + top - h, z, .02, h, '#CFF6FF', '#7FE0FF', 1.25, top=.3, seg=5))
    for i in range(n * 2):
        s = S[0] + 4 + (S[-1] - S[0] - 8) * noise(i, 41)
        sd = 1 if i % 2 else -1
        x, z = at(s, sd * (7.75 + .5 * noise(i, 42)))
        hd = noise(i, 44) * 360
        c = [CYAN, '#7FFFE8', '#9AB8FF'][i % 3]
        for k in range(2):
            o.append(cyl(x, yy(s) - .3, z, .42 - .1 * k, 1.5 + 1.9 * noise(i, 43, k), mix(c, WHITE, .4), c, 1.15, top=.05, seg=5, rot=[12 * (1 - 2 * k), r3(hd), 14 * (1 - 2 * k)]))
    return o


def glacier(at, yy, s0, s1, street):
    """Outer body of the glacier round the cave; street(x, z) = distance from
    the street below, which stays open."""
    o = []
    n = round((s1 - s0) / 9)
    S = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
    prof = [(27, None), (21, .42), (15.5, .78), (11.5, 1.0), (6, 1.12), (0, 1.17)]
    over_ = lambda s, sd: any(street(*at(s + q, sd * l)) < 11.5 for l in (17, 22, 27, 30.5) for q in (-9, 0, 9))
    for sd in (-1, 1):
        rows = []
        for i, s in enumerate(S):
            y = yy(s) + 13.8
            e = min(1, .66 + .2 * min(i, n - i))
            over = over_(s, sd)
            q = []
            for k, (a, h) in enumerate(prof):
                j = noise(i, k, sd + 50)
                lat = a * (.88 + .24 * j) if a else 0
                hh = (0 if h is None else y * h * e * (.93 + .14 * j)) + (0 if a else 0)
                if over and k <= 1:                      # shoulders over the street
                    hh = 9.0 if k == 0 else max(13.6, hh)
                    lat = 19.5 if k == 0 else 17.5
                x, z = at(s, sd * max(lat, 0))
                q.append((x, max(hh, y + .6 if k >= 3 else 0), z))
            rows.append(q)
        for k in range(len(prof) - 1):
            snow = k >= 3
            c = [('#5FB8F4', '#1B6FD8', .62), ('#8FD4FF', '#2A8CE8', .6), ('#BFE8FF', '#4FA8F4', .5), SN, SN][k]
            o.append(sheet(rows, k, *c, [(at(s, 0)[0] - q[k][0], -8, at(s, 0)[1] - q[k][2]) for s, q in zip(S, rows)], .8))
        # crevasses that glow from inside
        for i in range(1, n):
            if noise(i, sd, 61) > .35:
                q = rows[i]
                o += poly([(p[0], p[1] + .15, p[2]) for p in q[(2 if any(over_(S[w], sd) for w in (i - 1, i, i + 1)) else 0):4]], .3, CYAN, '#2FC4FF', 1.7)
        # end faces round the mouths of the cave
        for i in (0, n):
            q, s = rows[i], S[i]
            hole = [(9.2, -yy(s)), (9.9, 2), (10.6, 5.4), (9.6, 9.6), (6.3, 13.0), (2.1, 14.6)]
            H = [(lambda w, b: (w[0], yy(s) + b, w[1]))(at(s, sd * a), b) for a, b in hole]
            for k in range(5):
                quad = [H[k], H[k + 1], q[min(5, k + 1)], q[k]]
                w0, w1 = at(s, 0), at(s + (-1 if i == 0 else 1), 0)
                b = 1.6 + 1.6 * noise(i, k, sd)                 # broken, bulging ice
                tip = [sum(p[j] for p in quad) / 4 + (0 if j == 1 else (w1[j // 2] - w0[j // 2]) * b) for j in range(3)]
                o.append(loft([quad, [tip] * 4], '#9FDCFF', ['#1B78E8', '#2F9CF4', '#58C0FF', '#2F9CF4', '#1B78E8'][k], .62, caps=False))
            # seracs: towers of ice along the brow
            for k in range(8):
                a = 8.6 + 2.0 * k
                hh = (13 - 1.0 * k) * (.55 + .6 * noise(i, k, sd + 7))
                x, z = at(s + (1.5 if i == 0 else -1.5), sd * (a - 4))
                y = yy(s) + 13.6 - max(0, a - 13) * 1.15
                o.append(cyl(x, y - 5, z, 2.1 - .1 * k, hh + 4, '#B9E6FF', ['#3FA4F4', '#2B86E8', '#6FCBFF'][k % 3], .6, top=.25, seg=5, rot=[9 * (noise(k, i) - .5) * 2, r3(noise(k, 3) * 90), -sd * 8]))
    return o


def street_arch(at2, s0, s1, seed=3):
    """The gate of ice where the glacier spans Laugavegur: a vault 15 m wide
    and 11 m high along the street frame at2(s, lat)."""
    o = []
    n = 6
    arc = [(7.7, 0), (8.1, 3.4), (7.7, 6.6), (5.6, 9.4), (2.2, 10.9), (-2.2, 10.9), (-5.6, 9.4), (-7.7, 6.6), (-8.1, 3.4), (-7.7, 0)]
    R = []
    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / n
        f = 1.12 if i in (0, n) else 1
        R.append([(lambda w, b: (w[0], b, w[1]))(at2(s, (a + (.5 * noise(i, k, seed) if a > 0 else -.5 * noise(i, k, seed))) * f), b + .4 * noise(i, k, seed + 1)) for k, (a, b) in enumerate(arc)])
    for k in range(len(arc) - 1):
        t = abs(k - 4) / 4
        c = ramp(['#9FECFF', '#2F9CFF', '#1558D4'], t)
        o.append(sheet(R, k, mix(c, '#0A2A6A', .25), c, .75, [tuple(a - b for a, b in zip(q[k], (sum(p[0] for p in q) / len(q), 4, sum(p[2] for p in q) / len(q)))) for q in R]))
    for i, q in enumerate(R):
        e = '#E4FCFF' if i in (0, n) else CYAN
        if i % 2 == 0:
            o += poly(q, .4 if i in (0, n) else .22, e, e, 2.3 if i in (0, n) else 1.5)
    # fronts: broken ice between the vault and the shoulders of the glacier
    out = [(17.5, 0), (18.5, 5), (17, 10), (12, 13.6), (4, 14), (-4, 14), (-12, 13.6), (-17, 10), (-18.5, 5), (-17.5, 0)]
    for i, s in ((0, s0), (n, s1)):
        O = [(lambda w, b: (w[0], b, w[1]))(at2(s + (2.5 if i == 0 else -2.5), a), b) for a, b in out]
        for k in range(len(arc) - 1):
            a, b, c2, d = R[i][k], R[i][k + 1], O[k + 1], O[k]
            m = tuple(sum(p[j] for p in (a, b, c2, d)) / 4 for j in range(3))
            w0, w1 = at2(s, 0), at2(s + (-1 if i == 0 else 1), 0)
            m = (m[0] + (w1[0] - w0[0]) * 1.3, m[1], m[2] + (w1[1] - w0[1]) * 1.3)
            o.append(loft([[a, b, c2, d], [m] * 4], '#A9E0FF', ['#1F7CEC', '#46B0FF', '#2A90F4'][k % 3], .62, caps=False))
    for i in range(16):
        s = s0 + (s1 - s0) * (0 if i % 2 else 1)
        a = -5.6 + 11.2 * i / 15
        x, z = at2(s, a)
        h = 1.0 + 1.7 * noise(i, seed)
        o.append(cyl(x, 11.6 - .05 * a * a - h, z, .02, h, '#DFFBFF', '#9FF0FF', 1.8, top=.26, seg=4))
    return o


def basalt(at, yy, s0, s1, hgt, inner=None, seed=0):
    """Organ pipes of basalt on both sides, fire at their feet and snow on
    their heads. hgt(s, side) = height of the wall above the track."""
    o = []
    p = 2.7
    for sd in (-1, 1):
        for r_, (lat, k) in enumerate(((8.55, .34), (10.9, .7), (13.3, 1.0))):
            n = int((s1 - s0) / p)
            for i in range(n):
                s = s0 + p * (i + .5 * (r_ % 2) + .25)
                H = hgt(s, sd) * k
                if H < .5 or (r_ == 1 and hgt(s, sd) < 4.7) or (r_ == 2 and hgt(s, sd) < 2):
                    continue
                h = H * (.72 + .5 * noise(i, r_, sd + seed)) + .35
                x, z = at(s, sd * (lat + .3 * noise(i, sd, r_)))
                y = yy(s)
                u = noise(i, r_, sd, 7)
                c, e, g = [('#2A3048', '#3A4676', .5), ('#20263A', '#2A3458', .5), ('#38415E', '#4E62A0', .55)][int(u * 3) % 3]
                y0 = 0 if r_ == 2 else max(0, y - 2.5)
                o.append(cyl(x, y0, z, 1.54, y + h - y0, c, e, g, seg=6))
                if u > .46:
                    o.append(cyl(x, y + h, z, 1.56, .3, *SN, seg=6))
                if r_ == 0:                                # lit from the fire below
                    if u < .55:
                        o.append(cyl(x, y - .3, z, 1.57, .95 + .7 * u, '#7A3A34', '#FF5A1E', .8, seg=6))
                elif u < .13 and h > 4:                    # a crack full of light
                    x2, z2 = at(s, sd * (lat - 1.46))
                    o += poly([(x2, y + .4, z2), (x2 + .3, y + h * .35, z2 + .2), (x2 - .2, y + h * .62, z2 - .2), (x2 + .1, y + h * .9, z2)], .26, LAVA, LAVA, 2.4)
        # river of fire along the foot of the wall, as far as there is a wall
        end = s0
        while end < s1 and hgt(end, sd) >= 2:
            end += 3
        n = max(2, round((end - s0) / 6))
        R = []
        for i in range(n + 1):
            s = s0 + (end - s0) * i / n
            y = yy(s)
            q = [(7.0, .06), (7.85, .06), (7.85, -.3), (7.0, -.3)]
            R.append([(lambda w, b: (w[0], y + b, w[1]))(at(s, sd * a), b) for a, b in q])
        o.append(loft(R, LAVA, '#FF6A1E', 1.9))
    return o


def lava_fall(h, w=3.2):
    """Curtain of lava down a wall; +z = towards the viewer."""
    o = []
    for i in range(5):
        x = (i - 2) * w / 5
        k = noise(i, 5)
        o.append(loft([[(x - w * .11, 0, .9 + .2 * k), (x + w * .11, 0, .9 + .2 * k), (x + w * .11, 0, .5), (x - w * .11, 0, .5)], [(x - w * .09, h * .55, .5 + .15 * k), (x + w * .1, h * .55, .5 + .15 * k), (x + w * .1, h * .55, .1), (x - w * .09, h * .55, .1)],
                       [(x - w * .1, h, .1), (x + w * .1, h, .1), (x + w * .1, h, -.8), (x - w * .1, h, -.8)]], [LAVA, EMBER, '#FFD060'][i % 3], [LAVA, EMBER, '#FFC040'][i % 3], 2.4))
    o.append(cyl(0, -.1, 1.0, w * .8, .35, EMBER, EMBER, 2.6, seg=9))
    return o


def hanging_bridge(at, yy, s, seed=0):
    """Natural bridge of basalt columns hanging over the canyon."""
    o = []
    for j in range(2):
        for i in range(11):
            a = -10 + 2 * i
            x, z = at(s + 1.9 * j, a + (1 if j else 0))
            b = 9.4 + 2.6 * (1 - (a / 11) ** 2) + .9 * noise(i, j, seed)
            t = 15.4 + 1.6 * noise(i, j, seed + 1)
            o.append(cyl(x, yy(s) + b, z, 1.15, t - b, '#262C42', '#36426E', .55, seg=6))
            if j == 0:
                o.append(cyl(x, yy(s) + t, z, 1.17, .3, SNOW, seg=6))
            if noise(i, j, seed, 3) > .45:
                o.append(cyl(x, yy(s) + b - .1, z, .6, .2, LAVA, LAVA, 2.2, seg=6))
    return o

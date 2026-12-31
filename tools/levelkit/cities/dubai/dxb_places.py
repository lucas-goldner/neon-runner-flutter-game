"""Dubai: the landmarks. Own reinterpretations with neutral names."""
import math
import random

from dxb_base import (AMBER, CLAY, DARK, GLASS, GOLD, INDIGO, MAGENTA, NIGHT, PEARL, SAND, STEEL, TIMBER, TURQ, WARM, arch, ball, beam, box, cyl, gable,
                      lathe, loft, mix, poly, prism, ramp, rep, text, torus, turn)

C, S = lambda d: math.cos(math.radians(d)), lambda d: math.sin(math.radians(d))


# ================================================================ The Spire
def spire():
    """828 m: three wings round a six-sided core; 24 setbacks climb it in a
    spiral, a telescoping needle on top. Light rises from amber at the foot to
    white and turquoise at the tip."""
    TOP = 828.0
    glow = lambda y: ramp([AMBER, '#FFC766', PEARL, '#C9F4F0', '#7FEFE6', '#E9FFFB'], y / TOP)
    skin = lambda y: ramp(['#6E4A3E', '#6A6480', '#5F78A8', '#5F93B4', '#7FB2C4'], y / TOP)
    o = []
    wings = (90, 213, 327)                       # south, north-west, north-east, as built
    n_tier = 8
    height = lambda w, k: 82 + (588 - 82) * ((3 * k + w) / 23) ** .93
    reach = lambda k: 74 - 8.1 * k               # k = 0: outermost bay
    width = lambda k: 17.2 + .75 * k
    for w, a in enumerate(wings):
        u, v = (C(a), S(a)), (-S(a), C(a))
        P = lambda r, q: (u[0] * r + v[0] * q, u[1] * r + v[1] * q)
        for k in range(n_tier):
            h, b, r1 = height(w, k), width(k), reach(k)
            r0 = 0 if k == n_tier - 1 else reach(k + 1) - .34 * width(k + 1)
            y0 = 0 if k == 0 else 0
            plan = lambda f: [P(r0, -b / 2 * f), P(r1 - .36 * b, -b / 2 * f), P(r1 - .1 * b, -.33 * b * f), P(r1 + (f - 1) * 9, -.1 * b), P(r1 + (f - 1) * 9, .1 * b),
                              P(r1 - .1 * b, .33 * b * f), P(r1 - .36 * b, b / 2 * f), P(r0, b / 2 * f)]
            # glass, cut into slices so that the light can change with height
            cuts = [y0] + [c for c in (70, 180, 300, 430) if y0 + 25 < c < h - 25] + [h]
            for c0, c1 in zip(cuts, cuts[1:]):
                m = (c0 + c1) / 2
                o.append(prism(plan(1), c0, c1, skin(m), mix(glow(m), '#6A8CF0', .4), round(.46 + .22 * m / TOP, 2)))
            # floors: thin rings of light, closer together near the ground
            ring = plan(1.045)
            y, step = 11.0, 11.0
            while y < h - 6:
                n = 1
                span = min(h - 6, y + 110)
                n = max(1, int((span - y) // step))
                o.append(rep(prism(ring, y, y + 1.5, mix(glow(y + 40), '#20284A', .35), glow(y + 40), .85), n, dy=step))
                y += n * step
                step = min(19.0, step + 2)
            # crown of every setback, and a line of light down its nose
            o += [prism(plan(1.09), h - 5.0, h + 2.0, PEARL, glow(h), 2.1),
                  beam((*P(r1 + .5, 0),)[:1] + (2,) + (P(r1 + .5, 0)[1],), (P(r1 + .5, 0)[0], h, P(r1 + .5, 0)[1]), 2.6, PEARL, glow(h * .6), 1.9)]
            for e in (-1, 1):
                q = P(r1 - .36 * b, e * (b / 2 + .25))
                o.append(beam((q[0], 2, q[1]), (q[0], h, q[1]), .8, PEARL, glow(h * .5), 1.2))
    # core and needle
    for y0, y1, r, g in ((0, 300, 15.5, .4), (300, 612, 15.5, .55), (612, 652, 11.4, .8), (652, 694, 8.8, 1.0), (694, 736, 6.6, 1.2), (736, 776, 4.8, 1.5), (776, 808, 3.4, 1.8)):
        o.append(cyl(0, y0, 0, r, y1 - y0, skin(y1), mix(glow(y1), '#6A8AE0', .3), g, seg=6 if r > 10 else 8))
        if y1 > 600:
            o.append(cyl(0, y1 - 3, 0, r * 1.14, 3.6, PEARL, glow(y1), 2.2, seg=8))
            for i in range(3):
                a = 30 + 120 * i
                o.append(beam((C(a) * r * 1.02, max(y0, 590), S(a) * r * 1.02), (C(a) * r * 1.02, y1, S(a) * r * 1.02), 1.5, PEARL, glow(y1), 1.8))
    o += [rep(cyl(0, 600, 0, 11.5, 1.6, PEARL, glow(640), 1.0, seg=8), 5, dy=11), cyl(0, 808, 0, 1.3, 20, '#FFFFFF', '#E9FFFB', 2.6, top=.25, seg=6),
          ball(0, 829, 0, 3.4, '#FFFFFF', '#FF5A3C', 2.6, seg=8, rings=6)]
    # foot: three curved pavilions between the wings, with lit colonnades
    for w, a in enumerate((151, 270, 30)):
        for i in range(-3, 4):
            q = a + i * 11
            x, z = C(q) * 63, S(q) * 63
            o += [box(x, 0, z, 11.6, 9, 9, '#8A6A54', AMBER, .5, yaw=round(90 - q, 1)), box(x, 9, z, 12.6, 1.0, 11, PEARL, GOLD, 1.6, yaw=round(90 - q, 1)),
                  box(C(q) * 58, .5, S(q) * 58, 9.4, 6.6, .6, '#FFE9BE', WARM, 1.3, yaw=round(90 - q, 1))]
    return o


# ======================================================== Ring of Tomorrow
def ring(cy=26.6):
    """Upright oval ring, 66 m wide; the track runs through the hole. The
    strokes on it are invented flourishes, not letters."""
    RX, RY = 27.0, 24.0                          # centre line of the tube
    ta, tz = 7.6, 10.5                           # half thickness: radial, along the track

    def surf(t, f, k=1.0):
        """Point at angle t round the ring and f round the tube; f = 0 outside, 180 inside, 270 facing the runner."""
        nx, ny = C(t) * RY, S(t) * RX
        m = math.hypot(nx, ny)
        nx, ny = nx / m, ny / m
        a = ta * (1.12 if S(t) < 0 else 1.0) * k
        return (C(t) * RX + nx * a * C(f), cy + S(t) * RY + ny * a * C(f), tz * k * S(f))
    N, M = 48, 14
    o = []
    # four skins with slightly different light, so that the metal shimmers
    for q in range(4):
        t0 = 45 + 90 * q
        rings = [[surf(t0 + 90 * i / 12, 360 * j / M) for j in range(M)] for i in range(13)]
        o.append(loft(rings, '#8C98B4', '#7D8FC4', (.42, .5, .4, .32)[q], caps=False))
    rng = random.Random(21)
    seg = 0

    def stroke(uv, t0, f0, sz, th, col, g):
        """uv: metres along the ring / across the tube."""
        nonlocal seg
        pts = []
        for u, v in uv:
            t = t0 + math.degrees(u * sz / 24.0)
            pts.append(surf(t, f0 + math.degrees(v * sz / 9.0), 1.03))
        seg += len(pts) - 1
        return poly(pts, th, col, col, g)
    arc = lambda cu, cv, r, a0, a1, n=5: [(cu + r * C(a0 + (a1 - a0) * i / n), cv + r * S(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    shapes = [                                   # width and polylines, in stroke heights
        (4.4, [[(0, 1.0), (.5, .2), (1.4, 0), (2.4, .1), (3.4, -.1), (4.4, .5)]]),
        (1.0, [[(.1, .1), (.35, 1.5), (.25, 3.1)]]),
        (4.0, [arc(1.9, .3, 1.75, 178, 352, 7) + [(4.0, .9)]]),
        (2.6, [[(0, 0), (.9, .1)] + arc(1.5, .75, .7, 270, -30, 6) + [(1.0, .1), (2.6, 0)]]),
        (5.0, [[(0, 2.3), (1.6, 2.9), (3.4, 2.2), (5.2, 2.8)], [(.4, .4), (1.6, 0), (3.2, .1), (4.8, -.5)]]),
        (1.8, [[(.2, .1), (.4, 1.4), (.3, 2.6)], [(1.2, .1), (1.45, 1.6), (1.3, 3.0)]]),
    ]
    for f0, sz, th, col, g in ((272, 2.05, .66, PEARL, 2.2), (222, 1.3, .46, TURQ, 1.9), (90, 2.0, .6, PEARL, 1.8)):
        t, last = rng.uniform(0, 40), -1
        end = t + 352
        while t < end:
            i = rng.choice([q for q in range(len(shapes)) if q != last])
            last = i
            w, st = shapes[i]
            for s in st:
                o += stroke(s, t, f0, sz, th, col, g)
            if rng.random() < .6:                # loose dots
                u, v = rng.uniform(.6, w * .8), rng.choice([-1.3, 2.0])
                o += stroke([(u, v), (u + .26, v + .26)], t, f0, sz, th * 1.9, GOLD, g)
            t += math.degrees((w + .35) * sz / 24.0)
    # band of light round the hole and a lit garden mound under the ring
    for f in (200, 160):
        P = [surf(360 * i / 40, f, 1.02) for i in range(41)]
        o += poly(P, .5, PEARL, TURQ if f == 200 else GOLD, 2.2)
    o.append(lathe(0, 0, 0, [(1, 0), (.93, 2.2), (.78, 4.4), (.5, 6.0), (.05, 6.6)], SAND, '#C88A5A', .34, seg=20, stretch=[40, 21]))
    for i in range(18):
        a = 20 * i
        o.append(ball(C(a) * 38, 1.2, S(a) * 19, .55, PEARL, WARM, 2.0, seg=6, rings=4))
    return o


# ======================================================== golden shell halls
def shell(half=48.0, name=None):
    """Metro station: a ribbed golden shell over the viaduct, open at both
    ends. y = 0 is the deck."""
    n, K = 12, 11
    w = lambda t: 11.4 + 7.6 * (1 - abs(t) ** 2.2)
    h = lambda t: 10.2 + 6.6 * (1 - abs(t) ** 2.0) + 1.4 * max(0, abs(t) - .8) * 5
    low = -4.0

    def bow(t, k=1.0, out=0.0):
        z = half * t
        pts = []
        for j in range(K + 1):
            a = -14 + 208 * j / K
            y = S(a)
            y = math.copysign(abs(y) ** .82, y)
            pts.append(((w(t) + out) * C(a) * k, max(low, (h(t) + out) * y * k), z))
        return pts
    o = []
    for part, (a, b) in enumerate(((-1.0, -.36), (-.40, .40), (.36, 1.0))):
        rings = []
        lift = .55 if part == 1 else 0.0         # the middle plate overlaps the end plates
        m = 5
        for i in range(m + 1):
            t = a + (b - a) * i / m
            outer, inner = bow(t, 1, .45 + lift), bow(t, 1, lift)
            rings.append(outer + inner[::-1])
        o.append(loft(rings, '#A8762E', '#E89A2E', .52 if part == 1 else .44, caps=False))
        for t in (a, b):
            o += poly(bow(t, 1, .55 + lift), .42, PEARL, GOLD, 1.9)
    for i in range(1, n):                        # ribs
        t = -1 + 2 * i / n
        o += poly(bow(t, 1, .62 + (.55 if abs(t) < .4 else 0)), .26, '#FFD98A', GOLD, 1.1)
    # inside: strip lights, platforms, glass screens
    for e in (-1, 1):
        o += [box(e * 10.6, -.6, 0, 7.0, 1.7, half * 1.7, '#5A6078', '#8FA0D8', .3), box(e * 7.35, 1.1, 0, .35, .14, half * 1.7, TURQ, TURQ, 2.0),
              rep(box(e * 7.4, 1.1, -half * .8, .22, 2.6, .22, '#DDE6F4', '#DDF4FF', .8), 13, dz=half * 1.6 / 12), box(e * 7.4, 3.7, 0, .3, .35, half * 1.62, '#DDE6F4', '#CFF6FF', 1.5),
              rep(box(e * 11.5, 1.1, -half * .7, 1.2, 2.2, 3.4, '#33406A', INDIGO, .7), 6, dz=half * 1.4 / 5)]
        o += poly([(e * 5.2 * 1, h(t) * .86, half * t) for t in (-.92, -.6, -.3, 0, .3, .6, .92)], .4, PEARL, '#FFF0D0', 2.2)
    if name:
        for s in (-1, 1):
            z = s * (half + .6)
            o += [box(0, 8.0, z, 15.5, 2.3, .5, DARK, '#2A2F66', .5), beam((-7.8, 7.9, z), (7.8, 7.9, z), .2, GOLD, GOLD, 2.0), beam((-7.8, 10.4, z), (7.8, 10.4, z), .2, GOLD, GOLD, 2.0)]
            o += text(name, 0, 8.6, z + s * .4, 1.02, PEARL, 2.4, yaw=180 if s < 0 else 0)
    # concourse hanging under the deck
    o += [box(0, -9, 0, 25, 5.2, half * 1.35, '#4A5070', '#6F7FC0', .35), box(0, -7.4, 0, 25.4, 2.4, half * 1.3, '#FFE2B0', WARM, 1.0)]
    return o


# ========================================================== gold souk arcade
def souk(at, head, s0, s1, seed=4):
    """Timber lattice roof on carved posts, gold in every window. Follows the
    track (world metres)."""
    o, s, i = [], s0, 0
    rng = random.Random(seed)
    P = lambda s, lat, y: (lambda q: (q[0], y, q[1]))(at(s, lat))
    bay = 8.0
    EAVE, RIDGE = 8.6, 12.6
    while s < s1 - .5:
        e1 = min(s1, s + bay)
        yaw = head((s + e1) / 2)
        for e in (-1, 1):
            # post with bracket and lamp
            o += [beam(P(s, 7.35 * e, 0), P(s, 7.35 * e, EAVE), .42, TIMBER, '#C9742E', .5), beam(P(s, 7.35 * e, EAVE - 2.0), P(s, 5.6 * e, EAVE + .9), .26, TIMBER, '#C9742E', .55),
                  beam(P(s, 7.35 * e, EAVE), P(e1, 7.35 * e, EAVE), .4, TIMBER, AMBER, .75)]
            # shop: wall, glowing window, rows of gold, awning
            x, _, z = P((s + e1) / 2, 10.9 * e, 0)
            tint = rng.choice([SAND, '#CDA878', '#E0C49C', '#C99C74'])
            hh = rng.choice([7.6, 8.4, 9.4, 11.0])
            o.append(box(x, 0, z, 4.6, hh, e1 - s, tint, '#D88A4A', .34, yaw=yaw))
            x, _, z = P((s + e1) / 2, 8.62 * e, 0)
            o += [box(x, .75, z, .3, 2.5, 6.4, '#6A2C14', '#D8601A', .62, yaw=yaw), box(x, .62, z, .7, .16, 6.8, PEARL, '#FFE2A0', 1.8, yaw=yaw), box(x, 3.2, z, .6, .1, 6.6, PEARL, '#FFE2A0', 1.8, yaw=yaw), box(x, 3.5, z, .5, .9, 7.0, DARK, rng.choice([TURQ, MAGENTA, GOLD, INDIGO]), .9, yaw=yaw)]
            for k in range(3):
                q = P(s + 2.0 + k * 2.0, 8.42 * e, 0)
                kind = (k + i) % 3
                if kind == 0:
                    o.append(torus(q[0], 2.3, q[2], .52, .12, '#FFD25A', '#FFC02E', 2.3, axis='z', seg=7, sides=3, rot=[0, round(yaw + 90, 1), 0]))
                elif kind == 1:
                    o.append(cyl(q[0], 1.0, q[2], .12, 1.8, '#FFD25A', '#FFC02E', 2.2, top=.6, seg=5))
                else:
                    o.append(ball(q[0], 2.0, q[2], (.3, .6, .3), '#FFD25A', '#FFC02E', 2.2, seg=5, rings=3))
            a, b, c, d = P(s + .4, 8.5 * e, 4.9), P(e1 - .4, 8.5 * e, 4.9), P(e1 - .4, 7.0 * e, 4.25), P(s + .4, 7.0 * e, 4.25)
            col = [MAGENTA, TURQ, AMBER, '#F2E2C0'][(i + (e > 0)) % 4]
            dn = lambda v: (v[0], v[1] - .12, v[2])
            o.append(loft([[a, d, dn(d), dn(a)], [b, c, dn(c), dn(b)]], mix(col, '#806050', .35), col, .55))
            # lattice: rafter and crossing battens
            for q in (0, bay / 2):
                if s + q < s1:
                    o.append(beam(P(s + q, 7.35 * e, EAVE), P(s + q, 0, RIDGE), .3, TIMBER, '#D9812F', .6))
            for q in (0, bay / 2):
                o += [beam(P(s + q, 7.35 * e, EAVE + .1), P(s + q + bay / 2, 2.5 * e, 11.3), .17, CLAY, '#E89A4A', .6),
                      beam(P(s + q + bay / 2, 7.35 * e, EAVE + .1), P(s + q, 2.5 * e, 11.3), .17, CLAY, '#E89A4A', .6)]
            o.append(beam(P(s, 2.5 * e, 11.3), P(e1, 2.5 * e, 11.3), .2, TIMBER, '#D9812F', .6))
        o.append(beam(P(s, 0, RIDGE), P(e1, 0, RIDGE), .34, TIMBER, AMBER, .9))
        if i % 2 == 0:                           # pierced lantern under the ridge
            x, _, z = P(s, 0, 0)
            o += lantern(x, 10.35, z, .62, [GOLD, TURQ, AMBER, MAGENTA][i // 2 % 4])
            o.append(beam((x, 11.2, z), (x, RIDGE, z), .07, TIMBER, AMBER, .5))
        s = e1
        i += 1
    return o


def lantern(x, y, z, r, col, g=1.7):
    return [lathe(x, y - r * 1.2, z, [(.12 * r, 0), (.75 * r, .45 * r), (r, 1.1 * r), (.7 * r, 1.8 * r), (.2 * r, 2.2 * r)], mix(col, '#FFFFFF', .2), col, g, seg=6),
            torus(x, y - .1 * r, z, r * 1.04, r * .1, '#6A4420', GOLD, .8, axis='y', seg=6, sides=3)]


def souk_gate(word, w=20.0):
    """Portal of the souk: pointed arch of carved plaster with a neon name."""
    o = []
    for e in (-1, 1):
        o += [box(e * 8.6, 0, 0, 3.6, 13.5, 3.2, SAND, '#E09A56', .5), box(e * 8.6, 13.5, 0, 4.2, .6, 3.8, '#F2DEB8', GOLD, 1.3), box(e * 8.6, 14.1, 0, 2.0, 2.2, 1.8, SAND, '#E09A56', .55),
              lathe(e * 8.6, 16.3, 0, [(1.1, 0), (1.35, .8), (.8, 1.9), (.08, 3.2)], '#F0C060', GOLD, 1.1, seg=8)]
        for s in (-1, 1):
            o += [box(e * 8.6, 1.6, s * 1.62, 2.2, 7.6, .12, '#7A4A2C', AMBER, .8), box(e * 8.6, 2.0, s * 1.7, 1.7, 6.8, .1, '#FFE6B4', TURQ, .9)]
            o += [box(e * 8.6, 2.0 + 1.7 * k, s * 1.78, 1.8, .16, .08, '#6A4420', '#6A4420', .3) for k in range(5)]
    n = 7
    prof = [(e * 6.8 * (1 - (i / n) ** 1.6), 8.4 + 5.6 * (i / n) ** .8) for e in (1,) for i in range(n + 1)]
    for s in (-1, 1):
        for e in (-1, 1):
            o += poly([(e * x, y, s * 1.7) for x, y in prof], .34, PEARL, GOLD, 2.0)
    for (x0, y0), (x1, y1) in zip(prof, prof[1:]):
        for e in (-1, 1):
            a, b = min(x0, x1), max(x0, x1)
            o.append(box(e * (a + b) / 2, (y0 + y1) / 2, 0, b - a + .02, 17.2 - (y0 + y1) / 2, 2.8, SAND, '#E09A56', .46))
    o += [box(0, 17.2, 0, 16, .7, 3.6, '#F2DEB8', GOLD, 1.3), box(0, 14.55, -1.6, 13.2, 2.1, .3, DARK, '#3A1A2A', .4)]
    o += text(word, 0, 15.05, -1.9, 1.08, PEARL, 2.5)
    return o


def wind_tower(x, z, h, yaw, col=TURQ):
    """Square wind-catcher house: slotted shaft, timber poles."""
    b = [box(0, 0, 0, 5.0, h, 5.0, SAND, '#D88A4A', .36), box(0, h, 0, 5.7, .5, 5.7, '#F2DEB8', AMBER, .9), box(0, h * .52, 0, 5.3, .35, 5.3, '#F2DEB8', AMBER, .8)]
    for a in range(4):
        q = turn([rep(box(-1.35, h * .56, 2.54, .62, h * .36, .1, '#5A3420', '#FF9A3C', 1.3), 3, dx=1.35), beam((-1.9, h * .78, 2.4), (-1.9, h * .78, 3.7), .2, TIMBER, AMBER, .5),
                  beam((1.9, h * .78, 2.4), (1.9, h * .78, 3.7), .2, TIMBER, AMBER, .5)], 0, 0, 0, 90 * a)
        b += q
    b.append(box(0, h + .5, 0, .5, 1.4, .5, col, col, 1.8))
    return turn(b, x, 0, z, yaw)


# ================================================================== greenery
def palm(x, y, z, h, u, lights=True, n=7):
    """Date palm: trunk with a string of lights, arching fronds. About 80 faces."""
    lean = (C(u * 360) * h * .06, S(u * 360) * h * .06)
    tx, tz = x + lean[0], z + lean[1]
    o = [beam((x, y, z), (tx, y + h, tz), h * .052, '#7A5538', '#B0683A', .4)]
    if lights:
        o += [box(x + lean[0] * f, y + h * f, z + lean[1] * f, h * .07, .18, h * .07, PEARL, [GOLD, TURQ][int(u * 97) % 2], 2.0, yaw=round(u * 90, 1)) for f in (.3, .62)]
    L = min(h * .42, 4.4)
    for i in range(n):
        a = 360 * (i + u) / n
        up = .34 if i % 2 else .14
        c, s = C(a), S(a)
        w = L * .16
        rings = []
        for r, dy, ww in ((L * .04, 0, w * .4), (L * .55, L * (up + .12), w), (L * 1.02, L * (up - .46), w * .12)):
            px, py, pz = tx + c * r, y + h + dy, tz + s * r
            rings.append([(px - s * ww, py - ww * .6, pz + c * ww), (px, py + .1, pz), (px + s * ww, py - ww * .6, pz - c * ww)])
        o.append(loft(rings, '#3E8A5E', '#2FA070', .34, caps=False))
    return o


# ================================================================== towers
def twins(gap=93.0, y0=-18.0):
    """Two lens-shaped towers and the bridge high between them. Origin between
    the towers on the deck; the track runs along z."""
    o = []
    for e, h in ((1, 264.0), (-1, 236.0)):
        cx = e * gap / 2
        lens = lambda k: [(cx + 15.5 * k * C(a) * abs(C(a)) ** .15, 27 * k * S(a)) for a in range(0, 360, 30)]
        for a, b in ((y0, 60), (60, 130), (130, h - 14)):
            col = ramp(['#7A5AA0', '#4A6EC0', '#3FA8C8'], (a + b) / 2 / h)
            o.append(prism(lens(1), a, b, '#2C4470', col, .34))
        o.append(prism(lens(.94), h - 14, h, '#3A5A88', TURQ, .6))
        o.append(rep(prism(lens(1.025), y0 + 6, y0 + 7.1, '#7C93C8', '#BFD4FF', .75), int((h - 20 - y0) // 9), dy=9))
        for a in (30, 90, 150, 210, 270, 330):
            q = (cx + 15.8 * C(a), 27.5 * S(a))
            o.append(beam((q[0], y0, q[1]), (q[0], h + (6 if a % 180 == 90 else 0), q[1]), .7, PEARL, GOLD if a % 180 == 90 else PEARL, 1.7))
        o += [prism(lens(1.05), h - 15, h - 13.4, PEARL, GOLD, 2.0), prism(lens(1.0), h, h + 1.4, PEARL, GOLD, 2.0)]
    # bridge: a slim hull with a glowing belly, seen from below on the way in
    for y, w, g in ((112, 9, 1), (118, 15, 0)):
        o.append(box(0, y, 0, gap - 24, 6, w, '#3A4A72', TURQ if g else INDIGO, .7 if g else .5))
    o += [box(0, 111, 0, gap - 24, 1.0, 5.0, PEARL, TURQ, 2.0), box(0, 124, 0, gap + 6, 1.2, 17, PEARL, GOLD, 1.7), rep(box(-gap / 2 + 18, 125.2, 0, 1.2, 5.5, 1.2, PEARL, MAGENTA, 1.8), 9, dx=(gap - 36) / 8)]
    for e in (-1, 1):
        o += poly([(e * 30, 96, 0), (e * 22, 105, 0), (e * 12, 111, 0)], 1.4, STEEL, TURQ, .9)
    return o


def twisted(h, r, turn_deg, cols, y0=0.0, n=20, sides=4, waist=.0):
    """A tower that turns as it rises; lines of light follow its corners."""
    def plan(f, k=1.0):
        a0, q = turn_deg * f, r * k * (1 - .16 * f - waist * math.sin(math.pi * f))
        P = []
        for i in range(sides):
            a = a0 + 360 * i / sides
            for d in (-11, 11):
                P.append((C(a + d) * q, h * f, S(a + d) * q))
        return P
    o = []
    m = 5
    for j in range(m):
        o.append(loft([plan(j / m + i / n) for i in range(n // m + 1)], '#30426E', ramp(cols, (j + .5) / m), .36, caps=j == m - 1))
    for i in range(2, 2 * n, 2):
        f = i / 2 / n
        a, b = plan(f, 1.03), plan(f + 1.5 / h, 1.03)
        o.append(loft([a, b], '#8FA4D8', ramp(cols, f), .95, caps=False))
    for i in range(sides):
        P = [plan(j / n, 1.04)[2 * i] for j in range(n + 1)]
        o += poly(P, h * .0065, PEARL, ramp(cols, .9), 1.7)
    top = plan(1, .6)
    o += [cyl(0, h, 0, r * .3, h * .04, PEARL, cols[-1], 1.6, seg=8), cyl(0, h * 1.04, 0, h * .004, h * .1, PEARL, PEARL, 1.6, top=.2, seg=5)]
    return o


def sail():
    """Sail-shaped tower on its own island: 321 m, a taut white skin between
    two curved legs and a mast."""
    H = 300.0
    o = []
    belly = lambda f: 62 * math.sin(math.pi * min(1, .2 + .8 * f)) ** .75 * (1 - f) ** .25 + 5 * (1 - f)
    half = lambda f: 36 * (1 - f) ** .6 + 1.2
    m = 14
    ring_ = []
    for i in range(m + 1):
        f = i / m
        w, b, y = half(f), belly(f), 14 + H * f
        ring_.append([(0, y, -20 * (1 - f) ** 2 - 1.5), (w, y, -4 * (1 - f)), (w * .72, y, b * .62), (w * .3, y, b * .94), (-w * .3, y, b * .94), (-w * .72, y, b * .62), (-w, y, -4 * (1 - f))])
    cols = [AMBER, '#FF7A70', MAGENTA, '#8E7BFF', '#5FD0F0', PEARL]
    for i in range(m):
        o.append(loft(ring_[i:i + 2], '#C8D0E4', ramp(cols, i / m), .62, caps=i == m - 1))
        o += poly(ring_[i][1:], .9, PEARL, PEARL, 1.2)
    for j in (1, 6):
        o += poly([r[j] for r in ring_], 2.6, PEARL, PEARL, 1.8)
    o += poly([r[0] for r in ring_], 3.0, PEARL, TURQ, 1.6)
    for i in range(0, m - 2, 3):                 # cross-braces on the flanks
        for j in (1, 6):
            o += [beam(ring_[i][0], ring_[i + 3][j], 1.3, PEARL, PEARL, 1.2), beam(ring_[i][j], ring_[i + 3][0], 1.3, PEARL, PEARL, 1.2)]
    o += [cyl(0, 14 + H, -2, 1.6, 26, PEARL, PEARL, 2.0, top=.3, seg=6), box(0, 214, -14, 26, 7, 12, '#B8C4DC', TURQ, .9), cyl(-24, 226, 6, 12, 1.6, '#8FA0C0', GOLD, 1.0, seg=14),
          torus(-24, 227.8, 6, 12, .7, PEARL, GOLD, 2.0, axis='y', seg=16)]
    o += [cyl(0, 0, 0, 78, 8, SAND, AMBER, .35, seg=20, top=70), torus(0, 8, 0, 71, 1.0, PEARL, WARM, 1.8, axis='y', seg=28)]
    return o


def mirror_gate(h=150.0, y0=-12.0):
    """Two mirror-glass blades that lean together over the line. The track
    runs between their feet."""
    o = []
    leg = lambda y: 26.5 - 13.5 * min(1, max(0, (y - 26) / 74)) ** 1.3        # centre line of a blade
    wide = lambda y: 11.0 + 3.2 * min(1, max(0, (y - 26) / 74))
    ys = [y0, 6, 20, 32, 46, 60, 74, 88, 100, 118, h - 16, h]
    for e in (-1, 1):
        R = []
        for y in ys:
            c, w = leg(y), wide(y) * (1 if y < h - 1 else .7)
            d = 15.5 - 3.5 * max(0, y) / h
            R.append([(e * (c - w), y, -d), (e * (c + w), y, -d * .72), (e * (c + w), y, d * .72), (e * (c - w), y, d)])
        for i in range(len(R) - 1):
            o.append(loft(R[i:i + 2], '#2C4A7C', ramp(['#2E6AA8', '#4A74D8', '#6A7BFF', '#40B8D8'], i / 10), .3, caps=i == len(R) - 2))
        for j in range(4):
            o += poly([r[j] for r in R], .8, PEARL, GOLD if j in (0, 3) else TURQ, 1.8)
        for y in [-1, 3, 7, 11, 15, 19, 24, *range(30, int(h) - 4, 8)]:
            c, w, d = leg(y), wide(y) + .25, 15.8 - 3.5 * max(0, y) / h
            t = .45 if y < 28 else .9
            o.append(loft([[(e * (c - w), q, -d), (e * (c + w), q, -d * .72), (e * (c + w), q, d * .72), (e * (c - w), q, d)] for q in (y, y + t)], '#9FB4E0', GOLD if y == 3 else '#CFE0FF', 1.5 if y == 3 else .8, caps=False))
        for i in range(1, 8):                    # mullions beside the lanes, some panes lit
            z = -15.6 + 31.2 * i / 8
            o.append(beam((e * 15.3, y0, z), (e * 15.3, 24, z), .3, '#9FB4E0', TURQ, .9))
            for j, (y, g) in enumerate(((3.5, WARM), (11.5, TURQ), (15.5, WARM), (7.5, MAGENTA))):
                if (i * 5 + j * 3) % 7 < 2:
                    o.append(box(e * 15.45, y, z + 1.95, .1, 3.3, 3.3, '#FFE8C0', g, .8))
    o += [box(0, h, 0, 24, 2.0, 22, PEARL, GOLD, 1.8), cyl(0, h + 2, 0, 1.2, 24, PEARL, PEARL, 1.8, top=.2, seg=6)]
    o.append(box(0, 88, 0, 7, 3.0, 24, PEARL, TURQ, 1.5))
    return o


# ============================================================ vertiport, taxi
def air_taxi(k=1.0):
    """Six-rotor air taxi, origin on the ground."""
    o = [ball(0, 1.45, .2, (1.05, .95, 2.3), '#E8EDF6', '#AFC4F0', .5, seg=10, rings=6), ball(0, 1.75, .95, (.86, .75, 1.35), '#15233C', TURQ, .5, seg=8, rings=5),
         beam((0, 1.7, -1.5), (0, 2.1, -3.6), .4, '#D8DEEC', '#AFC4F0', .45), box(0, 1.9, -3.7, .14, 1.3, .8, GOLD, GOLD, 1.0)]
    for e in (-1, 1):
        o += [beam((e * .7, .5, -1.4), (e * .7, .5, 1.6), .14, CHR, '#9FB0D0', .5)]
        for z in (1.9, -.1, -2.2):
            o += [beam((e * .5, 2.1, z * .8), (e * 3.1, 2.35, z), .2, '#D8DEEC', '#AFC4F0', .5), cyl(e * 3.1, 2.4, z, .95, .07, '#8FF5EA', TURQ, 1.2, seg=10)]
    return turn(o, 0, 0, 0, 0, k) if k != 1 else o


CHR = '#AEB9CC'


def vertiport():
    """Landing decks both sides of the lanes: a disc of light the track cuts
    through. y = 0 is the track, local +z the running direction."""
    o = [cyl(0, -1.6, 0, 31, 1.45, '#39415E', '#4A5CB0', .3, seg=28)]
    for r, c, t in ((30.4, GOLD, .5), (22, TURQ, .34), (13, PEARL, .3)):
        # rings of light are let into the deck and broken where the lanes pass
        n = 40
        for i in range(n):
            a, b = 360 * i / n, 360 * (i + .82) / n
            p, q = (C(a) * r, S(a) * r), (C(b) * r, S(b) * r)
            if min(abs(p[0]), abs(q[0])) < 7.4:
                continue
            o.append(beam((p[0], -.08, p[1]), (q[0], -.08, q[1]), t, c, c, 2.0))
    for e in (-1, 1):
        # parked and landing craft, chevrons, wind sock, lounge
        o += turn(air_taxi(1.25), e * 17, -.1, -6 * e, 90 * e - 30) + turn(air_taxi(1.25), e * 14.5, 8.5 + 3 * (e > 0), 17, 170 * e)
        for k in range(3):
            z = 6 + k * 2.6
            o += [beam((e * 19 - 3, -.05, z), (e * 19, -.05, z + 2.2), .4, GOLD, GOLD, 1.9), beam((e * 19 + 3, -.05, z), (e * 19, -.05, z + 2.2), .4, GOLD, GOLD, 1.9)]
        o += [cyl(e * 27, -.2, -14, 1.1, 13, '#4A5678', TURQ, .5, top=.8, seg=8), cyl(e * 27, 12.8, -14, 3.6, 3.2, '#2A3A60', TURQ, .8, top=4.4, seg=10), cyl(e * 27, 16, -14, 4.7, .6, PEARL, GOLD, 1.8, seg=10),
              ball(e * 27, 17.6, -14, .7, '#FFFFFF', '#FF4A3C', 2.6, seg=6, rings=4)]
        for z in (-26, 26):
            o += [beam((e * 8.6, -.4, z), (e * 8.6, 7.6, z), .5, STEEL, TURQ, .8), beam((e * 8.6, 7.6, z), (e * 6.6, 10.4, z), .5, STEEL, TURQ, .9)]
    for z in (-26, 26):
        o += [box(0, 10.2, z, 13.8, 1.9, .5, DARK, '#26306A', .6), beam((-6.9, 10.2, z), (6.9, 10.2, z), .22, TURQ, TURQ, 2.2), beam((-6.9, 12.1, z), (6.9, 12.1, z), .22, GOLD, GOLD, 2.2)]
        o += text('VERTIPORT 1', 0, 10.55, z - .4, 1.15, PEARL, 2.4)
    return o


# ================================================================ fountains
def fountains(lake):
    """Dancing jets in the lake: rings and lines that fan, bow and leap."""
    o = []
    jet = lambda x, z, h, c, r=.5, g=1.3, lean=(0, 0): [loft([[(x + r * a, .1, z + r * b) for a, b in SQ], [(x + lean[0] * .5 + r * .62 * a, h * .62, z + lean[1] * .5 + r * .62 * b) for a, b in SQ],
                                                              [(x + lean[0] + r * 1.5 * a, h, z + lean[1] + r * 1.5 * b) for a, b in SQ]], mix(c, '#FFFFFF', .4), c, g, caps=False)]
    SQ = ((1, 0), (0, 1), (-1, 0), (0, -1))
    for kind, x, z, r, n, h, c in lake:
        if kind == 'crown':                      # ring, jets lean outwards; geyser in the middle
            for i in range(n):
                a = 360 * i / n
                q = h * (.62 + .38 * abs(S(a * 2.5)))
                o += jet(x + C(a) * r, z + S(a) * r, q, c, .55, 1.2, (C(a) * q * .3, S(a) * q * .3))
            o += jet(x, z, h * 2.1, PEARL, 1.5, 1.25)
            o.append(ball(x, .2, z, (r * 1.35, .25, r * 1.35), mix(c, '#203050', .4), c, .7, seg=14, rings=2))
        elif kind == 'cup':                      # jets lean in and cross
            for i in range(n):
                a = 360 * i / n
                q = h * (.75 + .25 * (i % 2))
                o += jet(x + C(a) * r, z + S(a) * r, q, c, .5, 1.2, (-C(a) * r * 1.25, -S(a) * r * 1.25))
            o.append(torus(x, .3, z, r, .35, PEARL, c, 1.8, axis='y', seg=20, sides=3))
    return o


def wave_line(P, h, cols, phase=0.0, r=.55):
    """A row of jets whose tops draw a wave."""
    o = []
    SQ = ((1, 0), (0, 1), (-1, 0), (0, -1))
    n = len(P)
    for i, (x, z) in enumerate(P):
        f = i / max(1, n - 1)
        q = h * (.45 + .55 * abs(math.sin(math.pi * (2.0 * f + phase))))
        s = math.sin(math.pi * (3 * f + phase)) * q * .16
        c = ramp(cols, f)
        o.append(loft([[(x + r * a, .1, z + r * b) for a, b in SQ], [(x + s * .4 + r * .6 * a, q * .6, z + r * .6 * b) for a, b in SQ], [(x + s + r * 1.5 * a, q, z + r * 1.5 * b) for a, b in SQ]],
                      mix(c, '#FFFFFF', .4), c, 1.25, caps=False))
    return o


def abra(x, z, yaw, col=AMBER):
    """Wooden water taxi with a lit canopy."""
    b = [loft([[(-1.5, 1.0, -4.6), (1.5, 1.0, -4.6), (.7, 0, -4.2), (-.7, 0, -4.2)], [(-1.9, 1.0, 0), (1.9, 1.0, 0), (1.1, -.2, 0), (-1.1, -.2, 0)], [(-.25, 2.0, 5.6), (.25, 2.0, 5.6), (.15, .3, 4.4), (-.15, .3, 4.4)]],
              '#8A5530', AMBER, .4), box(0, 3.1, -.6, 3.6, .25, 6.4, '#F2E2C0', WARM, .8)]
    b += [box(e * 1.55, 1.0, q, .14, 2.1, .14, TIMBER, AMBER, .5) for e in (-1, 1) for q in (-3.4, 2.2)]
    b += [box(0, 2.85, -.6, .4, .2, 5.4, PEARL, WARM, 2.0), box(0, 3.35, -.6, 3.7, .12, 6.5, col, col, 1.4)]
    return turn(b, x, 0, z, yaw, 1.25)


# ================================================================ small stuff
def glass_tube(at, yy, s0, s1, step=7.5):
    """Hoops, panes and light strips of the glass walkway."""
    o, s, i = [], s0, 0
    sect = [(7.5, 0), (8.3, 3.6), (7.5, 7.0), (4.6, 9.3), (0, 10.0), (-4.6, 9.3), (-7.5, 7.0), (-8.3, 3.6), (-7.5, 0)]
    n = int(round((s1 - s0) / step))
    P = lambda s, q: (lambda v: (v[0], yy(s) + q[1], v[1]))(at(s, q[0]))
    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / n
        col = ramp([TURQ, PEARL, GOLD, PEARL, TURQ], i / n)
        o += poly([P(s, q) for q in sect], .36, mix(col, STEEL, .4), col, 1.5)
        if i < n:
            e = s0 + (s1 - s0) * (i + 1) / n
            for q in (sect[2], sect[6], sect[4]):
                o.append(beam(P(s, q), P(e, q), .22, STEEL, TURQ, .9))
            for q, v in ((sect[0], sect[1]), (sect[1], sect[2]), (sect[6], sect[7]), (sect[7], sect[8])):
                a, b, c, d = P(s, q), P(s, v), P(e, v), P(e, q)
                k = .06
                o.append(loft([[a, b, (b[0], b[1] + k, b[2]), (a[0], a[1] + k, a[2])], [d, c, (c[0], c[1] + k, c[2]), (d[0], d[1] + k, d[2])]], '#3FA8D0', TURQ, .1, caps=False, alpha=.22))
    return o


def boulevard_arch(col, col2):
    """Crescent of light over the boulevard, local frame of the track."""
    pts = [(9.4 * C(a), 1.0 + 11.2 * S(a) ** .9, 0) for a in range(0, 181, 15)]
    inner = [(8.6 * C(a), 1.0 + 9.4 * S(a) ** .9, 0) for a in range(0, 181, 15)]
    o = poly(pts, .4, mix(col, '#FFFFFF', .3), col, 1.9) + poly(inner, .22, mix(col2, '#FFFFFF', .3), col2, 1.8)
    for k in range(1, len(pts) - 1, 1):
        a, b = pts[k], inner[k]
        o.append(beam(a, b, .14, STEEL, col, .9))
    m = len(pts) // 2
    o += [ball(0, 11.3, 0, .8, PEARL, GOLD, 2.2, seg=6, rings=4)]
    for k in (4, 8):
        x, y = inner[k][0], inner[k][1]
        o += [beam((x, y, 0), (x, y - 1.0, 0), .06, STEEL, GOLD, .8)] + lantern(x, y - 1.6, 0, .45, GOLD if k % 2 else TURQ)
    return o


def skylight(x, y, z, r, col, h=.62):
    """Glass dome on the mall roof, lit from inside."""
    o = [ball(x, y, z, (r, r * h, r), '#4A5C88', col, .5, seg=12, rings=4, half=True), torus(x, y + .3, z, r * 1.02, .4, PEARL, GOLD, 1.6, axis='y', seg=16)]
    for i in range(6):
        a = 60 * i
        o += poly([(x + C(a) * r * C(q) * 1.02, y + r * h * S(q) * 1.02, z + S(a) * r * C(q) * 1.02) for q in (0, 35, 65, 90)], .3, PEARL, mix(col, '#FFFFFF', .5), 1.3)
    return o


def deck_run(pts, y=11.2, w=9.6, piers=True):
    """The rest of the metro viaduct, beyond the runner's part."""
    o = []
    for (a, b) in zip(pts, pts[1:]):
        L = math.dist(a, b)
        yaw = round(math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])), 2)
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        n = (math.cos(math.radians(yaw)), -math.sin(math.radians(yaw)))
        o.append(box(m[0], y - 1.6, m[1], w, 1.6, L + 1, '#5A6078', '#7F8FD0', .3, yaw=yaw))
        for e in (-1, 1):
            o.append(box(m[0] + n[0] * e * w / 2, y, m[1] + n[1] * e * w / 2, .3, 1.0, L + 1, '#C8D0E0', TURQ, 1.1, yaw=yaw))
        if piers:
            k = max(1, int(L // 34))
            for i in range(k):
                f = (i + .5) / k
                x, z = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
                o.append(cyl(x, 0, z, 1.3, y - 1.6, '#6A7088', '#8F9FE0', .3, seg=8, top=1.9))
    return o


def oasis(half=21.0):
    """Glass hot-house over the lanes: ribs, panes and date palms inside. y = 0 is the deck."""
    o = []
    W_, H_ = 16.0, 15.0
    k = lambda t: math.sqrt(max(0, 1 - .42 * t * t))
    bow = lambda t: [(W_ * k(t) * C(a), max(-.5, H_ * k(t) * S(a) ** .85 if S(a) > 0 else 0), half * t) for a in range(0, 181, 15)]
    n = 8
    B = [bow(-1 + 2 * i / n) for i in range(n + 1)]
    for i, b in enumerate(B):
        o += poly(b, .5 if i in (0, n) else .3, PEARL, GOLD if i in (0, n) else TURQ, 2.0 if i in (0, n) else 1.5)
    for j in range(1, 12):
        if j % 2:
            o += poly([b[j] for b in B], .24, PEARL, TURQ, 1.2)
    skin = [[*b, *[(x * 1.01, y + .12, z) for x, y, z in b[::-1]]] for b in B]
    o.append(loft(skin, '#2FA0B8', TURQ, .14, caps=False, alpha=.2))
    for i in range(4):
        for e in (-1, 1):
            z = -half * .7 + i * half * .47
            o += palm(e * 10.2, -.2, z, 6.6 + (i % 2), (i * .37 + (e > 0) * .21) % 1)
            o.append(box(e * 10.2, -.4, z, 4.6, .9, 5.4, '#C8A878', AMBER, .5))
            o.append(box(e * 7.85, -.4, z, .3, 1.0, 5.4, TURQ, TURQ, 1.4))
    return o


def topper(kind, w, h, col):
    """Crowns for real towers beside the viaduct (own shapes), origin on the roof."""
    if kind == 'needle':
        return [box(0, 0, 0, w * .7, h * .22, w * .7, '#3A4A78', col, .6), prism([(-w * .3, -w * .3), (w * .3, -w * .3), (w * .3, w * .3), (-w * .3, w * .3)], h * .22, h * .6, '#4A5C90', col, .8, top=.25),
                cyl(0, h * .6, 0, w * .04, h * .4, PEARL, PEARL, 2.0, top=.1, seg=6)]
    if kind == 'pyramid':
        return [prism([(-w / 2, -w / 2), (w / 2, -w / 2), (w / 2, w / 2), (-w / 2, w / 2)], 0, h * .7, '#5A4A6A', col, .75, top=.04), box(0, -.8, 0, w * 1.06, 1.6, w * 1.06, PEARL, col, 1.8),
                cyl(0, h * .68, 0, .5, h * .32, PEARL, PEARL, 2.0, top=.1, seg=5)]
    if kind == 'hoop':
        return [box(0, 0, 0, w * .9, 3, w * .9, '#3A4A78', col, .7), torus(0, h * .5, 0, h * .42, h * .045, PEARL, col, 1.7, seg=22, sides=4), ball(0, h * .5, 0, h * .16, PEARL, col, 1.6, seg=10, rings=6)]
    if kind == 'fins':
        o = [box(0, 0, 0, w * .8, h * .16, w * .8, '#3A4A78', col, .6)]
        for i, k in enumerate((1.0, .82, .64, .46)):
            o.append(loft([[(-w * .4 + i * w * .24, 0, -w * .4), (-w * .34 + i * w * .24, 0, -w * .4), (-w * .34 + i * w * .24, 0, w * .4), (-w * .4 + i * w * .24, 0, w * .4)],
                           [(-w * .4 + i * w * .24, h * k, -w * .3), (-w * .34 + i * w * .24, h * k, -w * .3), (-w * .34 + i * w * .24, h * k * .55, w * .4), (-w * .4 + i * w * .24, h * k * .55, w * .4)]],
                          '#5A6EA8', col, 1.0))
        return o
    # dome lantern
    return [cyl(0, 0, 0, w * .42, h * .3, '#3A4A78', col, .6, seg=12), lathe(0, h * .3, 0, [(w * .42, 0), (w * .46, h * .14), (w * .3, h * .36), (w * .08, h * .5), (.2, h * .7)], '#C89A50', col, 1.0, seg=12)]


def falcon_fin(x, y, z, yaw, h, col):
    """Curved blade of light that lines the ramp."""
    P = [(0, 0), (.9, h * .35), (.7, h * .68), (-.6, h)]
    b = poly([(p, q, 0) for p, q in P], .5, mix(col, '#FFFFFF', .3), col, 1.6) + poly([(p + .9, q * .8, .0) for p, q in P], .24, PEARL, PEARL, 1.5)
    return turn(b, x, y, z, yaw)

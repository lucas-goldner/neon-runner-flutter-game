"""The old harbour and the shore: trawlers in their winter lights, a whale of
ice leaping over the track, the Crystal Hall, the Dream Boat, small things."""
import math

from rvk_kit import *  # noqa: F403


def trawler(c, seed=0, L=34, lights=(GOLD, '#FF5A6E', CYAN, '#8CFF9E')):
    """Stern trawler dressed in bulbs for the holidays; +z = bow."""
    st = [(-.5, 3.7, 3.4), (-.36, 4.1, 3.0), (-.1, 4.3, 2.8), (.16, 4.2, 3.1), (.32, 3.5, 3.9), (.43, 2.1, 4.9), (.5, .35, 5.9)]
    rings = [[(-w, d, z * L), (-w * .97, d * .5, z * L), (-w * .62, -.3, z * L - (1.6 if z > .3 else 0)), (w * .62, -.3, z * L - (1.6 if z > .3 else 0)), (w * .97, d * .5, z * L), (w, d, z * L)] for z, w, d in st]
    o = [loft(rings, *paint(c, .42))]
    for s in (-1, 1):                    # white strake, lit bulwark
        o += poly([(s * w * 1.0, d + .12, z * L) for z, w, d in st], .34, WHITE, '#DCE8FF', .9)
        o += poly([(s * w * .985, d * .62, z * L) for z, w, d in st[:-1]], .16, lights[seed % 4], lights[seed % 4], 1.9)
    o.append(loft([[(-w * .9, d + .05, z * L), (w * .9, d + .05, z * L), (w * .9, d + .24, z * L), (-w * .9, d + .24, z * L)] for z, w, d in st[:-1]], SNOW))
    H, HE = '#F0F4FF', '#8FB0E8'
    zb = L * .1
    o += [box(0, 3.0, zb, 6.6, 2.7, 9.5, H, HE, .5), box(0, 5.7, zb + .8, 5.6, 2.5, 6.4, H, HE, .56), box(0, 8.2, zb + 1.4, 4.6, 2.2, 4.4, H, HE, .62), box(0, 10.4, zb + 1.3, 5.2, .35, 5.2, SNOW),
          box(0, 8.95, zb + 1.5, 4.75, .95, 4.4, '#FFE0A0', LAMP, 1.5), box(0, 6.4, zb + .8, 5.72, .75, 5.6, '#FFD890', LAMP, 1.15), box(0, 4.0, zb, 6.72, .7, 8.2, '#31405F', '#6F93D8', .5)]
    # funnel, mast, radar
    o += [box(0, 5.7, zb - 4, 1.7, 3.6, 2.0, *paint(c, .5), top=.8), box(0, 8.3, zb - 4, 1.5, .5, 1.8, WHITE, '#DCE8FF', .9),
          cyl(0, 10.6, zb + .8, .2, 7.2, H, HE, .7, top=.1, seg=6), beam((-1.9, 14.6, zb + .8), (1.9, 14.6, zb + .8), .16, H, HE, .7), box(0, 12.6, zb + .8, 2.6, .24, .4, WHITE, WHITE, 1), bulb(0, 18, zb + .8, .3, '#FF3B3B', 2.8)]
    # stern gantry with a net drum, boom
    zs = -L * .43
    for s in (-1, 1):
        o += [beam((s * 3.4, 3, zs), (s * 2.7, 11.2, zs + .5), .55, '#F0B428', '#C87E10', .74), beam((s * 3.4, 3, zs + 3.4), (s * 2.7, 11.2, zs + .5), .3, '#F0B428', '#C87E10', .74)]
    o += [beam((-2.9, 11.2, zs + .5), (2.9, 11.2, zs + .5), .6, '#F0B428', '#C87E10', .74), cyl(-2.2, 4.3, zs + 5.4, 1.15, 4.4, '#19A88C', '#0E7E68', .74, seg=9, rot=[0, 0, -90]),
          beam((0, 5.6, zb - 5.4), (1.4, 12.4, zs + 6), .3, '#F0B428', '#C87E10', .74)]
    for i in range(3):
        o.append(box(-1.7 + 1.5 * i, 3.1, zb - 7.4, 1.2, .9, 1.0, [('#2B7BE0'), ('#F0713A'), ('#2B7BE0')][i], [('#1C55A8'), ('#B84C1C'), ('#1C55A8')][i], .8))
    # bulbs from stem over the mast to the gantry
    for a, b, n in (((0, 6.3, L * .49), (0, 17.6, zb + .8), 9), ((0, 17.6, zb + .8), (0, 11.5, zs + .5), 9)):
        for i in range(n):
            t = (i + .5) / n
            o.append(bulb(a[0], a[1] + (b[1] - a[1]) * t - 1.6 * 4 * t * (1 - t) * .5, a[2] + (b[2] - a[2]) * t, .24, lights[(i + seed) % 4], 2.6))
    return o


def whale():
    """A humpback of glacier ice frozen in mid-leap over the track. It leaves
    the water on the left (+x) and dives in on the right."""
    c, e = '#BFE9FF', '#2C9BE8'
    A, B, y0 = 25.0, 21.5, -3.2
    prof = [(0, .85), (.07, 1.05), (.17, 1.7), (.3, 2.8), (.44, 3.8), (.58, 4.4), (.7, 4.45), (.8, 4.0), (.89, 3.1), (.96, 1.9), (1, .7)]
    pos = lambda t: math.radians(16 + 146 * t)
    cen = lambda t: (A * math.cos(pos(t)), y0 + B * math.sin(pos(t)))

    def nrm(t):
        x0, y1 = cen(t - .01)
        x1, y2 = cen(t + .01)
        dx, dy = x1 - x0, y2 - y1
        m = math.hypot(dx, dy)
        return dy / m, -dx / m            # points outwards (the back)

    def pt(t, rr, a, k=1.0):
        (x, y), (nx, ny) = cen(t), nrm(t)
        u, v = math.cos(a) * rr * k, math.sin(a) * rr * .92 * k
        return (x + nx * u, y + ny * u, v)
    R = lambda t: next(r0 + (r1 - r0) * (t - a) / (b - a) for (a, r0), (b, r1) in zip(prof, prof[1:]) if a <= t <= b)
    n = 12
    back, belly = [], []
    for t, rr in prof:
        ring = [pt(t, rr, 2 * math.pi * (i + .5) / n) for i in range(n)]
        back.append(ring)
    o = [loft(back, c, e, .62)]
    # light along the spine, the flanks and the grooved throat
    T = [i / 14 for i in range(15)]
    o += poly([pt(t, R(t), 0, 1.02) for t in T], .24, WHITE, '#8FF0FF', 1.9)
    for a in (82, -82):
        o += poly([pt(t, R(t), math.radians(a), 1.02) for t in T[1:]], .16, CYAN, CYAN, 1.8)
    for a in (118, 135, 152, 170, 188, 206, 224, 241):
        o += poly([pt(t, R(t), math.radians(a), 1.03) for t in (.5, .62, .74, .85, .95)], .17, '#E8FBFF', '#C8F6FF', 1.7)
    # jaw line, eye, dorsal fin, knobs on the head
    for s in (-1, 1):
        o += poly([pt(1, .5, math.radians(100 * s)), pt(.93, R(.93), math.radians(96 * s), 1.04), pt(.84, R(.84), math.radians(104 * s), 1.04)], .22, '#0B4F9E', '#0F6BD0', 1.2)
        q = pt(.83, R(.83), math.radians(84 * s), 1.05)
        o.append(ball(*q, .34, WHITE, '#FFFFFF', 2.4, seg=6, rings=4))
        # long flippers
        f = lambda t, k: pt(t, R(t), math.radians(120 * s), k)
        a0, a1 = f(.7, .95), f(.78, .95)
        w = [(a0, a1)]
        for k, (dx, dy, dz) in enumerate(((1.2, -2.6, 2.6), (3.4, -4.4, 5.0), (6.0, -5.4, 6.6))):
            m = 1 - .27 * (k + 1)
            cx, cy, cz = [(p + q) / 2 for p, q in zip(a0, a1)]
            hx, hy = (a1[0] - a0[0]) / 2 * m, (a1[1] - a0[1]) / 2 * m
            w.append(((cx + dx - hx, cy + dy - hy, cz + dz * s), (cx + dx + hx, cy + dy + hy, cz + dz * s)))
        rings = [[p, q, (q[0] + .25, q[1] + .3, q[2]), (p[0] + .25, p[1] + .3, p[2])] for p, q in w]
        o += [loft(rings, c, '#4FC0FF', .8), *poly([p for p, _ in w], .16, WHITE, '#BFF6FF', 1.7)]
    x, y = cen(.33)
    nx, ny = nrm(.33)
    o.append(loft([[pt(.27, R(.27), 0, .9), pt(.38, R(.38), 0, .9), (x + nx * 3.9 + 1.4, y + ny * 3.9, .12)], [(p[0], p[1], p[2] - .3) for p in (pt(.27, R(.27), 0, .9), pt(.38, R(.38), 0, .9), (x + nx * 3.9 + 1.4, y + ny * 3.9, .12))]], c, '#4FC0FF', .9))
    # flukes, spread along the track
    x, y = cen(0)
    for s in (-1, 1):
        P = [(x - .6, y + .9), (x + 1.9, y - .3), (x + 2.9, y - 1.0)]
        rings = [[(x - .8, y + .7, s * .2), (x + 1.4, y - 1.2, s * .2), (x + 1.5, y - .8, s * .2)], [(x + .9, y + 1.0, s * 3.2), (x + 2.8, y - .8, s * 3.0), (x + 2.9, y - .5, s * 3.0)],
                 [(x + 3.5, y + .5, s * 6.0), (x + 4.0, y - .3, s * 5.6), (x + 4.05, y, s * 5.6)]]
        o += [loft(rings, c, '#4FC0FF', .85), *poly([q[0] for q in rings], .22, WHITE, '#BFF6FF', 1.9), *poly([q[1] for q in rings], .18, WHITE, '#BFF6FF', 1.6)]
    # frozen splash where it leaves the water and where it dives
    for (x, r0, m, hh) in ((cen(0)[0] - .4, 3.2, 13, 4.2), (cen(1)[0] + .2, 4.6, 19, 8.6)):
        for i in range(m):
            a = 2 * math.pi * i / m
            h = hh * (.55 + .6 * noise(i, m))
            rr = r0 * (.85 + .25 * noise(i, 3))
            px, pz = x + math.cos(a) * rr, math.sin(a) * rr
            if abs(px) < 9:
                continue
            k = '#DFF8FF' if i % 3 else CYAN
            o.append(cyl(px, .1, pz, .62, h, k, '#8FE0FF' if i % 3 else CYAN, .95 if i % 3 else 1.5, top=.03, seg=5, rot=[math.sin(a) * 27, 0, -math.cos(a) * 27]))
        for i in range(8):
            a, u = i * 2.4, noise(i, m, 9)
            px = x + math.cos(a) * r0 * (1.3 + .7 * u)
            if abs(px) > 9:
                o.append(bulb(px, hh * (.6 + .8 * u), math.sin(a) * r0 * 1.5, .3, '#DFF8FF', 1.9))
    return o


# --------------------------------------------------------- the Crystal Hall
def comb(A, B, C, D, R, tone, seed=0, bulge=.75, fit=.9):
    """Honeycomb of faceted glass over the quad A (bottom left), B (bottom
    right), C (top right), D (top left). tone(u, v, k) -> (colour, glow)."""
    dist = math.dist
    W, H = (dist(A, B) + dist(D, C)) / 2, (dist(A, D) + dist(B, C)) / 2
    m = [(sum(p[k] for p in (A, B, C, D))) / 4 for k in range(3)]
    U = [(B[k] + C[k] - A[k] - D[k]) / 2 for k in range(3)]
    V = [(D[k] + C[k] - A[k] - B[k]) / 2 for k in range(3)]
    n = [U[1] * V[2] - U[2] * V[1], U[2] * V[0] - U[0] * V[2], U[0] * V[1] - U[1] * V[0]]
    q = math.hypot(*n)
    n = [v / q for v in n]
    u1 = [v / math.hypot(*U) for v in U]
    v1 = [n[1] * u1[2] - n[2] * u1[1], n[2] * u1[0] - n[0] * u1[2], n[0] * u1[1] - n[1] * u1[0]]
    dx, dy = math.sqrt(3) * R, 1.5 * R
    o = []
    j = 0
    y = R
    while y < H - R * .8:
        x = dx / 2 + (dx / 2 if j % 2 else 0)
        while x < W - dx * .42:
            s, t = x / W, y / H
            c = [(A[k] * (1 - s) + B[k] * s) * (1 - t) + (D[k] * (1 - s) + C[k] * s) * t for k in range(3)]
            k = noise(round(x), round(y), seed)
            col, g = tone(s, t, k)
            rim = [[c[i] + R * fit * (math.sin(a) * u1[i] + math.cos(a) * v1[i]) + n[i] * .12 for i in range(3)] for a in (math.pi / 3 * w for w in range(6))]
            # an off-centre point makes every pane catch the light differently
            ex, ey = (k - .5) * R * .7, (noise(x, y, 5) - .5) * R * .7
            tip = [c[i] + n[i] * bulge + u1[i] * ex + v1[i] * ey for i in range(3)]
            o.append(loft([rim, [tip] * 6], mix(col, '#0A1430', .45), col, g, caps=False))
            x += dx
        y += dy
        j += 1
    return o


def crystal_hall():
    """Two leaning crystals of honeycomb glass and the lit passage between
    them. +z = running direction, +x = the seaward crystal."""
    cols = ['#2BFFB0', '#1FD8E8', '#2F8BFF', '#7A5BFF', '#E04FE0', '#FF5A8E', '#FFB03A']

    def tone(shift):
        def f(u, v, k):
            w = .5 + .5 * math.sin(u * 5.2 + v * 3.1 + shift) * math.cos(v * 4.3 - u * 2.2 + shift * .7)
            c = ramp(cols, .06 + .88 * w)
            if k < .13:
                return mix(c, '#0F2C5A', .72), .7
            if k > .9:
                return mix(c, WHITE, .5), 1.7
            return c, .72 + .75 * k
        return f
    o = []
    G, GE = '#0B1836', '#14407E'
    # seaward crystal
    a, b, c, d = (8.7, 0, -50), (8.7, 0, 46), (43, 0, 54), (39, 0, -44)
    a1, b1, c1, d1 = (14.5, 41, -59), (12.5, 45, 44), (41, 38, 50), (44, 33, -50)
    core = lambda Q, y: [(mx + (x - mx) * .9, max(0, yy - y), mz + (z - mz) * .95) for mx, mz in [(sum(p[0] for p in Q) / 4, sum(p[2] for p in Q) / 4)] for x, yy, z in Q]
    o.append(loft([core([a, b, c, d], 0), core([a1, b1, c1, d1], .6)], G, GE, .8))
    # landward crystal, lower, leaning the other way
    e, f, g, h = (-8.7, 0, -40), (-8.7, 0, 55), (-34, 0, 48), (-31, 0, -46)
    e1, f1, g1, h1 = (-12.5, 30, -48), (-11, 27, 60), (-37, 25, 52), (-36, 34, -52)
    o.append(loft([core([e, f, g, h], 0), core([e1, f1, g1, h1], .6)], G, GE, .8))
    top = lambda q, k: loft([q, [(x, y + k, z) for x, y, z in q]], SNOW)
    o += [top([a1, b1, c1, d1], .7), top([e1, f1, g1, h1], .6)]
    o += comb(b, a, a1, b1, 2.75, tone(.2), 1)                 # passage, left
    o += comb(e, f, f1, e1, 2.75, tone(2.1), 2)                # passage, right
    o += comb(a, d, d1, a1, 2.9, tone(3.6), 3, 1.0)            # west fronts, towards the harbour
    o += comb(h, e, e1, h1, 2.9, tone(5.0), 4, 1.0)
    o += comb(f, g, g1, f1, 3.6, tone(1.0), 5, 1.0)            # east front of the low crystal
    # bright edges
    for P in ([a, a1, d1, d], [b, b1, a1], [e, e1, h1, h], [f, f1, e1], [b1, c1, d1], [f1, g1, h1]):
        o += poly(P, .42, WHITE, '#BFF4FF', 1.7)
    # frames of light across the passage
    for i in range(9):
        z = -44 + 11 * i
        c2 = ramp(cols, i / 8)
        P = [(8.2, .1, z), (9.6, 7.6, z), (5.6, 13.6, z), (-5.6, 13.6, z), (-9.6, 7.6, z), (-8.2, .1, z)]
        o += poly(P, .34, mix(c2, WHITE, .3), c2, 1.9)
        if i < 8:
            o += [beam((5.6, 13.6, z), (0, 15.2, z + 5.5), .2, mix(c2, WHITE, .5), c2, 1.5), beam((-5.6, 13.6, z), (0, 15.2, z + 5.5), .2, mix(c2, WHITE, .5), c2, 1.5),
                  beam((5.6, 13.6, z + 11), (0, 15.2, z + 5.5), .2, mix(c2, WHITE, .5), c2, 1.5), beam((-5.6, 13.6, z + 11), (0, 15.2, z + 5.5), .2, mix(c2, WHITE, .5), c2, 1.5)]
    return o


# ------------------------------------------------------------- the Dream Boat
def dream_boat():
    """A ship made of nothing but its lines: keel, ribs, a sail of strings and
    a sun at the masthead. +z = bow. 30 m long, 17 m high."""
    S, E = '#D5E2F2', '#8EC4FF'
    y = lambda z: 1.5 + 7.6 * abs(z / 14) ** 2.7 + (1.8 * max(0, z / 14) ** 6)
    Z = [-14 + 28 * i / 16 for i in range(17)]
    o = poly([(0, y(z), z) for z in Z], .7, S, E, .85)
    o += poly([(0, y(14), 14), (0, 13.2, 14.6), (0, 14.6, 13.9), (0, 14.7, 12.8), (0, 13.9, 12.3)], .55, S, E, .95) + poly([(0, y(-14), -14), (0, 11, -14.5), (0, 12, -13.9)], .55, S, E, .9)
    wide = lambda z: 4.6 * math.sqrt(max(0, 1 - (z / 14.4) ** 2)) ** 1.1
    gun = lambda z: 5.4 + 4.6 * abs(z / 14) ** 2.4
    for s in (-1, 1):
        G = [(s * wide(z), gun(z), z) for z in Z]
        o += poly(G, .42, S, E, .85) + poly([(s * wide(z) * .82, (gun(z) + y(z)) / 2 - .4, z) for z in Z], .22, CYAN, '#6FE8FF', 1.8)
        for i, z in enumerate(Z[2:-2]):
            w, b, g = wide(z), y(z), gun(z)
            up = 1.3 + 1.2 * math.sin(i * .9) ** 2
            o += poly([(0, b, z), (s * w * .62, b + .5, z), (s * w * .95, (b + g) / 2 + .2, z), (s * w, g, z), (s * (w + .7), g + up, z)], .3, S, E, .8)
            o.append(bulb(s * (w + .7), g + up + .25, z, .3, ['#9FF6E0', CYAN, '#9AA8FF', '#E8A0FF'][i % 4], 2.6))
    # mast, sail of strings, sun
    o += [beam((0, y(0), 0), (0, 15.4, -.4), .5, S, E, .9), torus(0, 16.6, -.4, 1.75, .22, 'x', GOLD, '#FFC24A', 2.4, seg=16), torus(0, 16.6, -.4, .75, .2, 'x', '#FFE7A8', '#FFE7A8', 2.6, seg=10)]
    for i in range(12):
        a = 2 * math.pi * i / 12
        o.append(beam((0, 16.6 + math.sin(a) * 2.2, -.4 + math.cos(a) * 2.2), (0, 16.6 + math.sin(a) * 3.1, -.4 + math.cos(a) * 3.1), .16, GOLD, '#FFC24A', 2.2))
    for i in range(9):
        t = i / 8
        c = ramp(['#2BFFB0', CYAN, '#7A5BFF', '#E060E0'], t)
        o.append(beam((0, 14.6, -.4), (0, y(-13 + 25 * t) + .5, -13 + 25 * t), .1, c, c, 1.9))
    # plinth: a disc of polished stone in the snow
    o += [cyl(0, 0, 0, 10.5, .8, '#6E7B96', '#8FB4F0', .4, seg=20, stretch=[.8, 1.5]), cyl(0, .8, 0, 9.4, .18, SNOW, seg=20, stretch=[.8, 1.5])]
    for z in (-7, 0, 7):
        for s in (-1, 1):
            o.append(box(s * 5.6, .9, z, .6, .4, .6, WHITE, '#BFF0FF', 2.4))
    return o


# ---------------------------------------------------------------- small things
def pier_light(h=11):
    """Yellow harbour beacon."""
    Y, E = '#FFC21E', '#D88E0C'
    return [cyl(0, 0, 0, 2.3, 1.2, '#8E98AE', '#9FB8E8', .4, seg=8), cyl(0, 1.2, 0, 1.75, h - 3.6, Y, E, .78, top=1.3, seg=8), cyl(0, h - 2.4, 0, 1.9, .4, Y, E, .9, seg=8), cyl(0, h - 2, 0, 1.0, 1.7, '#FFF4C8', '#FFF0B0', 2.6, seg=8),
            cyl(0, h - .3, 0, 1.35, 1.0, '#E0342F', '#A81C1C', .8, top=.1, seg=8), *[box(0, 3 + 2.4 * i, 1.55 - .12 * i, .7, 1.0, .3, '#FFE3A0', LAMP, 1.5) for i in range(2)], cyl(0, .9, 0, 2.1, .45, SNOW, seg=8)]


def seal(k=1.0):
    B, E = '#7D88A6', '#8FB0F0'
    return [ball(0, .42 * k, 0, [.55 * k, .45 * k, 1.35 * k], B, E, .42, seg=8, rings=5), ball(0, 1.0 * k, 1.15 * k, [.36 * k, .38 * k, .42 * k], B, E, .5, seg=7, rings=5), ball(0, .95 * k, 1.55 * k, .12 * k, '#0E1424', seg=5, rings=3),
            loft([[(-.1, .3 * k, -1.2 * k), (.1, .3 * k, -1.2 * k), (.1, .5 * k, -1.2 * k), (-.1, .5 * k, -1.2 * k)], [(-.7 * k, .75 * k, -1.9 * k), (.7 * k, .75 * k, -1.9 * k), (.7 * k, .85 * k, -1.9 * k), (-.7 * k, .85 * k, -1.9 * k)]], B, E, .45)]


def puffin(k=1.0):
    o = [ball(0, .85 * k, 0, [.42 * k, .7 * k, .4 * k], '#1C2338', '#4A62A8', .5, seg=6, rings=4), ball(0, .8 * k, .16 * k, [.3 * k, .56 * k, .32 * k], WHITE, '#DCE8FF', .8, seg=6, rings=4), ball(0, 1.62 * k, .06 * k, [.34 * k, .34 * k, .34 * k], '#1C2338', '#4A62A8', .5, seg=6, rings=4),
         ball(0, 1.6 * k, .16 * k, [.27 * k, .26 * k, .27 * k], WHITE, '#DCE8FF', .9, seg=6, rings=4), loft([[(-.09 * k, 1.76 * k, .36 * k), (.09 * k, 1.76 * k, .36 * k), (.09 * k, 1.36 * k, .36 * k), (-.09 * k, 1.36 * k, .36 * k)], [(-.03 * k, 1.5 * k, .82 * k), (.03 * k, 1.5 * k, .82 * k), (.03 * k, 1.42 * k, .82 * k), (-.03 * k, 1.42 * k, .82 * k)]], '#FF7A1E', '#FF6A1E', 1.5)]
    for s in (-1, 1):
        o.append(box(s * .16 * k, 0, .1 * k, .2 * k, .18 * k, .36 * k, '#FF7A1E', '#FF6A1E', 1.4))
    return o


def berg(h, w, seed=0):
    """Small iceberg, broken and blue."""
    n = 6
    ring = lambda t, y: [(math.cos(2 * math.pi * i / n) * w * t * (.7 + .5 * noise(i, seed)), y * (.8 + .4 * noise(i, seed, 2)), math.sin(2 * math.pi * i / n) * w * t * (.7 + .5 * noise(i, seed, 4))) for i in range(n)]
    return [loft([[(x, -.1, z) for x, _, z in ring(1, 0)], ring(.9, h * .34), ring(.3, h)], '#D8F0FF', '#4FB4F0', .48)]


def turf_house(n=3, c='#F2F6FF'):
    """Row of old turf farmhouses: white gables between walls of turf, snow on
    the grass roofs. +z = front."""
    o = []
    for i in range(n):
        x = (i - (n - 1) / 2) * 5.6
        h = 3.9 - .35 * abs(i - (n - 1) / 2)
        o += [loft([[(x - 2.8, 0, z), (x + 2.8, 0, z), (x + 2.5, 1.7, z), (x, h + 1.0, z), (x - 2.5, 1.7, z)] for z in (-9, -.5)], '#3E5A4C', '#4E7A64', .34), roof(x, 1.6, -4.7, 5.5, h - .5, 8.8, .3),
              box(x, 0, -.35, 3.5, 2.1, .3, *paint(c, .4)), gable(x, 2.1, -.35, 3.5, h - 1.6, .3, *paint(c, .4)), box(x, .1, -.14, 1.0, 1.75, .1, ['#C8362E', '#2468C8', '#1E8C6C'][i % 3], ['#8A1E1A', '#184A94', '#125C46'][i % 3], .8),
              box(x, 2.35, -.14, .75, .75, .1, '#FFD890', LAMP, 1.7), box(x + 1.25, .85, -.14, .6, .7, .1, '#FFD890', LAMP, 1.4)]
    return o


def horse(coat='#B0683A', rug='#E0342F', graze=False, seed=0):
    """Icelandic horse in its winter coat, wearing a woollen rug; +z = head."""
    c, e, dk = coat, dim(coat, .45), mix(coat, '#1A1420', .55)
    ring = lambda z, w, y0, y1: [(-w, (y0 + y1) / 2, z), (-w * .6, y1, z), (w * .6, y1, z), (w, (y0 + y1) / 2, z), (w * .55, y0, z), (-w * .55, y0, z)]
    o = [loft([ring(-.95, .2, .85, 1.25), ring(-.75, .36, .68, 1.42), ring(0, .42, .62, 1.36), ring(.6, .36, .66, 1.42), ring(.85, .2, .85, 1.35)], c, e, .74),
         loft([ring(-.5, .45, .8, 1.43), ring(.3, .45, .78, 1.41)], rug, dim(rug, .6), .95, caps=False), loft([ring(-.18, .46, .8, 1.44), ring(-.04, .46, .8, 1.44)], WHITE, '#DCE8FF', 1, caps=False)]
    for x, z, k in ((-.24, -.72, .1), (.24, -.72, -.08), (-.22, .62, -.06), (.22, .62, .14)):
        o.append(beam((x, .8, z), (x, 0, z + k), .17, dk, dim(dk, .5), .74))
    n0, h0 = (0, 1.2, .72), ((0, .62, 1.5) if graze else (0, 1.9, 1.22))
    h1 = (0, .12, 1.78) if graze else (0, 1.58, 1.72)
    o += [beam(n0, h0, .36, c, e, .74), beam(h0, h1, .25, c, e, .74), beam((0, n0[1] + .24, n0[2] - .1), (0, h0[1] + .2, h0[2] - .1), .16, '#F2DDB0', '#E0B878', .7), beam((0, 1.3, -.95), (0, .35, -1.15), .2, '#F2DDB0', '#E0B878', .7)]
    return o


def fish_rack(L=15.0, seed=0):
    """Drying rack on the shore: poles, a string of bulbs, cod by the dozen.
    Runs along x, faces +z."""
    P, E = '#8A6A4E', '#C08A5A'
    o = []
    for i in range(4):
        x = -L / 2 + L * i / 3
        for s in (-1, 1):
            o.append(beam((x, 0, s * 2.1), (x, 5.0, -s * .35), .2, P, E, .45))
    for y, z in ((4.7, 0), (3.2, .95), (3.2, -.95)):
        o.append(beam((-L / 2 - .6, y, z), (L / 2 + .6, y, z), .17, P, E, .5))
    n = int(L / .62)
    for y, z in ((4.65, 0), (3.15, .95)):
        o.append(row(loft([[(-L / 2 + .3, y, z), (-L / 2 + .42, y, z), (-L / 2 + .36, y, z + .1)], [(-L / 2 + .12, y - .55, z), (-L / 2 + .6, y - .55, z), (-L / 2 + .36, y - .55, z + .22)], [(-L / 2 + .3, y - 1.25, z), (-L / 2 + .42, y - 1.25, z), (-L / 2 + .36, y - 1.25, z + .06)]], '#C8DCEC', '#7FB4E0', .55, caps=False), n, (.62, 0, 0)))
    o.append(box(0, 4.8, 0, L + 1.2, .16, .3, *SN))
    for i in range(8):
        o.append(bulb(-L / 2 + L * (i + .5) / 8, 5.15, .1, .17, GOLD if i % 2 else '#FF8A5A', 2.4))
    return o


def cairn(seed=0):
    """Waymark of stacked stones with a lantern on top."""
    o, y = [], 0
    for i, (w, h) in enumerate(((2.0, .62), (1.65, .55), (1.3, .5), (.95, .45), (.7, .4))):
        o.append(box((noise(seed, i) - .5) * .2, y, (noise(seed, i, 2) - .5) * .2, w, h, w * .9, *[('#4A556E', '#6A82B8', .45), ('#38425A', '#566CA0', .45)][i % 2], yaw=noise(seed, i, 3) * 60))
        y += h
    return o + [ball(0, y + .32, 0, .34, LAMP, LAMP, 2.5, seg=7, rings=5), cyl(0, 0, 0, 1.75, .22, *SN, seg=7)]

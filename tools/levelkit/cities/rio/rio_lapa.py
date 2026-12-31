"""From the tunnel to the foot of the staircase: tunnel, samba circle, painted
houses, the white aqueduct, the hill and the tiled steps."""
from rio_base import *
from rio_parade import hibiscus, leaf

PLASTER, LIME = '#E2F2EA', '#FFF0DA'       # the green tint keeps stone joints off the white plaster
HOUSE = ['#FF5A8A', '#FFB52E', '#1FC7C0', '#FF7A3A', '#7E6BFF', '#3FD07A', '#FF6A5A', '#38A8FF']


# ------------------------------------------------------- Túnel Martim de Sá
SHELL = [(7.6, 0), (7.6, 3.8), (7.0, 6.5), (5.3, 8.6), (2.8, 9.8), (0, 10.2)]
SHELL = SHELL + [(-x, y) for x, y in SHELL[-2::-1]]


def tunnel(L):
    """Lining, ribs of light and a wave along both walls; frame along +z."""
    o, n = [], 10
    out = [(x * 1.07 + (.25 if x > 0 else -.25 if x < 0 else 0), y + (.5 if y > 5 else 0)) for x, y in SHELL]
    cols = [PINK, ORANGE, SUN, PARROT, TURQ, VIOLET, PINK]
    prof = SHELL + out[::-1]
    for i in range(n):
        a, b = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n
        c = ramp(cols, (i + .5) / n)
        o.append(loft([[(x, y, a) for x, y in prof], [(x, y, b) for x, y in prof]], mix(c, INK, .72), mix(c, '#30105A', .45), .42, caps=False))
    m = int(L / 9.4)
    rib = [(x * .985, y * .99) for x, y in SHELL]
    for i in range(m + 1):
        z = -L / 2 + L * i / m
        c = ramp(cols, i / m)
        o.append(loft([[(x, y, z - .2), (x * .955, y - .2, z - .2)] for x, y in rib], mix(c, WHITE, .2), c, 1.9, caps=False))
    # the promenade wave, white on dark
    k = int(L / 2.8)
    for e in (-1, 1):
        o.append(box(e * 7.52, .35, 0, .1, 2.7, L, INK, '#0E0B1E', .3))
        w = [(1.7 + .72 * math.sin(i), -L / 2 + L * i / k) for i in range(k + 1)]
        o.append(loft([[(e * 7.44, y - .32, z), (e * 7.44, y + .32, z)] for y, z in w], WHITE, WHITE, 1.15, caps=False))
    return o


def portal(name, col):
    """White tunnel mouth, read from the -z side."""
    o = [arch(0, 0, 0, 40, 15.5, 2.4, 15.6, 10.4, PLASTER, LIME, .5, seg=12)]
    pts = [(-7.8, .2, -1.4)] + [(-7.8 * math.cos(math.pi * i / 12), 2.6 + 7.8 * math.sin(math.pi * i / 12), -1.4) for i in range(13)] + [(7.8, .2, -1.4)]
    o += poly(pts, .5, WHITE, col, 2.0) + [box(0, 15.5, 0, 41, .9, 3.4, PLASTER, LIME, .8)]
    o += [rep(box(-19, 16.4, 0, 1.2, 1.2, 1.2, col, col, 1.6), 12, 3.45)]
    if name:
        o += text(name, 0, 11.3, -1.5, 2.9, col, 2.3)
    for e in (-1, 1) if name else ():
        o += [box(e * 14.2, 1.2, -1.3, 6.6, 9.6, .3, '#1A1440', VIOLET, .35)]
        for j, a in enumerate((52, 90, 128)):
            o += leaf(e * 14.2, 1.4, -1.7, 7.2, 2.6, a, .1, col=(PARROT, '#12B8C8', PARROT)[j], e=(PARROT, TURQ, PARROT)[j])
        o += hibiscus(e * 14.2, 3.6, -2.4, 2.4, PINK if e > 0 else ORANGE)
    return o


def tunnel_hill(L):
    """Morro de Paula Matos, with a slot for the tunnel."""
    U = [-.5, -.42, -.28, -.1, .1, .28, .42, .5]
    H = [16, 27, 40, 50, 52, 42, 28, 16]
    R, rng = [], random.Random(4)
    for u, h in zip(U, H):
        z, w = u * (L - 3), 26 + h * .9
        j = lambda: rng.uniform(.88, 1.12)
        R.append([(w * 1.15, 0, z), (w * .86, h * .4 * j(), z), (w * .5, h * .74 * j(), z), (-6, h, z), (-w * .75, h * .82 * j(), z), (-w * 1.2, h * .42 * j(), z), (-w * 1.55, 0, z),
                  (-8.6, 0, z), (-8.6, 4, z), (-6.4, 9.6, z), (0, 11.4, z), (6.4, 9.6, z), (8.6, 4, z), (8.6, 0, z)])
    o = [loft(R, '#12302A', '#1B4A3C', .34, caps=False)]
    # houses climbing the slope over both mouths
    for i in range(34):
        side = -1 if i % 2 else 1
        t = rng.uniform(.04, .3)
        z = side * (L - 3) * (.5 - t * .5)
        x = rng.uniform(-44, 36)
        u = abs(z) / (L - 3)
        h = max(12, 52 - 72 * max(0, u - .1))
        y = h * (1 - (abs(x + 6) / (26 + h)) ** 1.6) - 1.5
        if y < 10:
            continue
        c = rng.choice(HOUSE)
        s = rng.uniform(4.5, 7)
        o += [box(x, y - 3, z, s, s * .8 + 3, s, mix(c, INK, .35), c, .5), pane(x, y + s * .3, z + side * s * .52, s * .3, s * .32, WARM, WARM, 2.2),
              pane(x + s * .3, y + s * .3, z + side * s * .52, s * .2, s * .3, WARM, SUN, 1.8)]
    return o


# ---------------------------------------------- the samba circle, Cruz Vermelha
def pandeiro():
    """A tambourine big enough to run through."""
    R, cy, n = 11.4, 7.2, 24
    o = []
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        am = (a0 + a1) / 2
        if cy + R * math.sin(am) < -1.0:
            continue
        p = lambda a, r, z: (r * math.cos(a), cy + r * math.sin(a), z)
        slot = i % 4 == 1
        w = 1.2 if slot else 3.4
        for z in ((-1.35, 1.35) if slot else (0,)):
            o.append(loft([[p(a0, R - .55, z - w / 2 + (.65 if slot else 0)), p(a0, R + .55, z - w / 2 + (.65 if slot else 0)), p(a0, R + .55, z + w / 2 - (.65 if slot else 0) + (.0)), p(a0, R - .55, z + w / 2 - (.65 if slot else 0))],
                           [p(a1, R - .55, z - w / 2 + (.65 if slot else 0)), p(a1, R + .55, z - w / 2 + (.65 if slot else 0)), p(a1, R + .55, z + w / 2 - (.65 if slot else 0)), p(a1, R - .55, z + w / 2 - (.65 if slot else 0))]],
                          '#B8621E', '#FF7E2A', .72, caps=False))
        if slot:                            # a pair of jingles
            for dz, k in ((-.42, 0), (.42, 1)):
                x, y, _ = p(am, R, 0)
                o += [cyl(x, y, dz - .12, 1.45, .24, GOLD, SUN, 1.35, seg=12, rot=[90, 0, 0]), ball(x, y, dz - (.3 if not k else -.3), (.5, .5, .22), WHITE, WHITE, 1.8, seg=6, rings=3)]
    for z, c in ((-1.85, PINK), (1.85, TURQ)):
        o.append(torus(0, cy, z, R + .1, .26, c, c, 2.1, seg=30, sides=3))
    o.append(torus(0, cy, -1.8, R - .75, .12, WHITE, WHITE, 1.8, seg=30, sides=3))
    # ribbons in seven colours fly from the rim
    for i, a in enumerate((28, 42, 56, 124, 138, 152)):
        c = PALETTE[i]
        x, y = R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))
        e = 1 if x > 0 else -1
        o += poly([(x, y, .6), (x + e * 2.6, y + 1.7, 1.2), (x + e * 5.0, y + .6, 1.8), (x + e * 7.6, y + 1.9, 2.4)], .5, c, c, 1.3)
    return o


def surdo(r=2.6, h=4.4, col=TURQ):
    o = [cyl(0, .5, 0, r, h, mix(col, INK, .25), col, .7, seg=16), cyl(0, .2, 0, r + .22, .5, WHITE, SUN, 1.3, seg=16), cyl(0, h + .3, 0, r + .22, .5, WHITE, SUN, 1.3, seg=16), cyl(0, h + .75, 0, r - .1, .12, WHITE, WHITE, 1.1, seg=16)]
    o += [ring(part('box', SUN, SUN, 1.8, pos=[0, h / 2 + .5, .1], size=[.16, h, .16]), 8, r)]
    o += [torus(0, h * .5 + .4, 0, r + .06, .2, PINK, PINK, 1.8, axis='y', seg=16)]
    return o


def cavaquinho():
    """The small four-string guitar of every samba circle, 11 m tall."""
    W1, NE = '#C86A24', '#5A2A14'
    o = [disc(0, 3.0, 0, 2.9, 1.2, W1, '#FF7E2A', .8, seg=16), disc(0, 6.1, 0, 2.15, 1.2, W1, '#FF7E2A', .8, seg=16), box(0, 3.4, -.6, 3.2, 2.6, 1.2, W1, '#FF7E2A', .8),
         disc(0, 4.9, -1.22, 1.0, .06, INK, INK, .1, seg=14), torus(0, 4.9, -1.3, 1.05, .14, SUN, SUN, 2.0, seg=16), torus(0, 3.0, -1.2, 2.85, .13, PINK, PINK, 1.9, seg=20), torus(0, 6.1, -1.2, 2.1, .13, PINK, PINK, 1.9, seg=18),
         box(0, 7.6, -.8, .95, 5.0, .7, NE, ORANGE, .5), box(0, 12.6, -.7, 1.5, 1.9, .5, NE, ORANGE, .7), box(0, 1.9, -1.35, 1.7, .35, .3, NE, SUN, 1.0)]
    for i in range(4):
        x = -.33 + .22 * i
        o.append(beam((x, 2.1, -1.55), (x, 13.4, -1.3), .07, WHITE, WHITE, 2.2))
        o.append(ball((-1 if i % 2 else 1) * .95, 13.1 + .7 * (i // 2), -.6, .26, SUN, SUN, 1.8, seg=6, rings=4))
    return o


def agogo():
    """Double bell."""
    o = poly([(-1.6, .3, 0), (-1.6, 3.4, 0), (0, 5.0, 0), (1.6, 3.4, 0)], .34, WHITE, WHITE, .8)
    for x, y, k in ((-1.6, 3.4, 1.25), (1.6, 3.4, .95)):
        o.append(cyl(x, y, 0, .5 * k, 4.2 * k, SUN, GOLD, 1.0, top=1.5 * k, seg=12))
        o.append(torus(x, y + 4.2 * k, 0, 1.5 * k, .13, ORANGE, ORANGE, 2.0, axis='y', seg=14))
    return o


def samba_circle():
    o = pandeiro()
    for e, z, m, y in ((1, 9, surdo(2.5, 4.4, TURQ), 20), (-1, 9, surdo(2.9, 5.0, PINK), -20), (1, -9, agogo(), 0), (-1, -7, cavaquinho(), 16)):
        o += [cyl(e * 16.5, 0, z, 3.6, .5, '#2A1A4A', VIOLET, .5, seg=14), torus(e * 16.5, .55, z, 3.6, .14, SUN, SUN, 1.8, axis='y', seg=16)]
        if any('around' in p for p in m):
            y = 0
        o += moved(m, e * 16.5, .5, z, yaw=0 if not y else y)
    return o


# ---------------------------------------------------------- painted houses
def sobrado(w, h, col, i, rng):
    """Front of a colonial house, facing -z, its back on z = 0."""
    e, dim = mix(mix(col, ORANGE, .1), INK, .34), mix(col, INK, .22)     # glow over .7 keeps the plaster free of brick joints
    o = [box(0, 0, -.3, w - .12, h, .6, dim, e, .74), box(0, h, -.4, w, .5, 1.0, PLASTER, LIME, .85), pane(0, 4.15, -.64, w, .3, PLASTER, LIME, .85), pane(0, 0, -.63, w - .1, .7, mix(col, INK, .6))]
    n = 2 if w < 7 else 3
    trim = ('#1E78FF', PARROT, WHITE, PINK, SUN)[i % 5]
    for k in range(n):
        x = (k - (n - 1) / 2) * w / n
        a, b = rng.random() < .8, rng.random() < .75
        o += [pane(x, .1, -.7, 1.75, 3.0, '#FFDC9A' if a else INK, WARM if a else INK, 1.35 if a else .1), pane(x, 3.1, -.74, 2.1, .36, trim, trim, 1.1),
              pane(x, 5.0, -.68, 2.4, 2.6, trim, trim, .8), pane(x, 5.0, -.74, 1.25, 2.6, '#FFE2A8' if b else '#24304A', WARM, 1.2 if b else .15), pane(x, 7.6, -.74, 1.7, .3, PLASTER, LIME, 1.0),
              pane(x, 4.8, -.86, 1.7, .85, mix(trim, INK, .5), trim, .5), pane(x, 5.65, -.9, 1.9, .14, trim, trim, 1.6)]
        if h > 10.5:
            o.append(pane(x, 8.6, -.7, 1.2, 1.5, '#FFE2A8', WARM, 1.1))
    if i % 3 == 0:                          # awning with a scalloped edge
        c = (PINK, SUN, TURQ)[(i // 3) % 3]
        u = w / 2 - .3
        o.append(panel((-u, 3.9, -.7), (-u, 3.45, -2.3), (u, 3.45, -2.3), (u, 3.9, -.7), c, c, 1.0))
        m = int(u * 2 / 1.1)
        o += [pane(-u + (q + .5) * 2 * u / m, 3.05, -2.3, .9 * u / m, .42, WHITE, WHITE, 1.4, top=1.3 * u / m) for q in range(m)]
    if i % 4 == 1:
        o += [box(0, h + .5, -.35, w * .5, 1.0, .5, dim, e, .74), box(0, h + 1.5, -.4, w * .56, .25, .7, PLASTER, LIME, .9)]
    return o


def house_row(at, head, spans, seed=2):
    """Rows of painted houses, back to back with the mapped blocks."""
    o, rng, i = [], random.Random(seed), 0
    for s0, s1, e in spans:
        s = s0
        while s < s1:
            w = rng.uniform(6.2, 9.4)
            x, z = at(s + w / 2, e * 10.35)
            # local -z looks at the track: +90 turns it to the runner's right
            o += moved(sobrado(w, rng.uniform(9.0, 11.6), HOUSE[(i * 3 + (e > 0)) % 8], i, rng), x, 0, z, yaw=head(s + w / 2) + (-90 if e > 0 else 90))
            s += w + .1
            i += 1
    return o


def bunting(at, yy, head, s0, s1, step=17.0, y=9.6, half=9.6, seed=5):
    """Little paper flags zigzagging over the street."""
    o, k, s = [], 0, s0
    while s < s1:
        d = 5.5 if k % 2 else -5.5
        (x0, z0), (x1, z1) = at(s - d, -half), at(s + d, half)
        h = yy(s) + y
        n = 13
        P = [(x0 + (x1 - x0) * i / n, h - 1.1 * math.sin(math.pi * i / n), z0 + (z1 - z0) * i / n) for i in range(n + 1)]
        o += poly(P[::3] + ([P[-1]] if n % 3 else []), .07, WHITE, WHITE, .8)
        for i in range(n):
            q = [(P[i][j] + P[i + 1][j]) / 2 for j in range(3)]
            c = PALETTE[(i + k) % 6]
            u, v = (x1 - x0) / 2 / math.dist((x0, z0), (x1, z1)), (z1 - z0) / 2 / math.dist((x0, z0), (x1, z1))
            o.append(panel((q[0] - u, q[1], q[2] - v), (q[0] - .04 * u, q[1] - 1.2, q[2] - .04 * v), (q[0] + .04 * u, q[1] - 1.2, q[2] + .04 * v), (q[0] + u, q[1], q[2] + v), c, c, 1.25))
        s += step
        k += 1
    return o


def ribbons(at, yy, head, ss, y=8.4):
    """Curtains of long satin ribbons, ends well above the runner."""
    o, k = [], 0
    for s in ss:
        yaw = head(s)
        a, b = at(s, -9.4), at(s, 9.4)
        h = yy(s)
        o.append(beam((a[0], h + 14.2, a[1]), (b[0], h + 14.2, b[1]), .3, SUN, SUN, 1.7))
        for e in (-1, 1):
            q = at(s, e * 9.4)
            o.append(beam((q[0], h, q[1]), (q[0], h + 14.6, q[1]), .34, PINK, PINK, .9))
        for i in range(23):
            t = -8.4 + 16.8 * i / 22
            L = 2.6 + 2.9 * (t / 8.4) ** 2 + .7 * math.sin(i * 1.9 + k)
            x, z = at(s + .25 * math.sin(i * 2.3), t)
            c = PALETTE[(i + k) % 6]
            u, v = .27 * math.cos(math.radians(yaw)), -.27 * math.sin(math.radians(yaw))
            y, d = h + 14.1, .5 * math.sin(i + k)
            o.append(loft([[(x - u, y, z - v), (x + u, y, z + v)], [(x - u + d, y - L * .5, z - v), (x + u + d, y - L * .5, z + v)], [(x - u, y - L, z - v), (x + u, y - L, z + v)]], c, c, 1.15, caps=False))
        k += 1
    return o


def caipirinha():
    """Neon sign on a roof: a tumbler with lime, ice and straw, 9 m high."""
    G = '#CFFFF0'
    o = [beam((e * 1.6, -3.0, .4), (e * 1.6, .2, .4), .3, '#50607A', TURQ, .4) for e in (-1, 1)]
    o += [part('cylinder', '#9FF0E0', TURQ, .5, pos=[0, .2, 0], rBottom=2.3, rTop=2.9, height=6.0, seg=14, alpha=.42), cyl(0, .4, 0, 2.15, 4.2, '#9ADF7A', '#7BE05A', 1.0, top=2.55, seg=12), torus(0, 6.2, 0, 2.9, .14, G, G, 2.2, axis='y', seg=18),
          torus(0, .25, 0, 2.3, .16, G, G, 2.0, axis='y', seg=16), beam((.6, 1.0, -.5), (2.6, 9.6, -1.0), .42, PINK, PINK, 2.0)]
    for x, y, a in ((-.9, 4.6, 12), (.8, 4.9, 40), (0, 5.4, 70)):
        o.append(box(x, y - .4, -.6, 1.2, 1.2, 1.2, WHITE, '#D8FFFF', 1.0, yaw=a))
    o += [disc(-2.7, 6.6, -.6, 1.9, .4, '#46D44A', '#52E04A', 1.2, seg=16), disc(-2.7, 6.6, -1.0, 1.55, .12, '#E8FFB0', '#D8FF7A', 1.4, seg=16)]
    for i in range(8):
        a = math.pi * i / 4
        o.append(beam((-2.7, 6.6, -1.2), (-2.7 + 1.5 * math.cos(a), 6.6 + 1.5 * math.sin(a), -1.2), .12, '#46D44A', '#52E04A', 1.6))
    return o


def lapa_gate():
    """Neon gantry over the foot of the tram ramp."""
    o = [box(0, 8.0, 0, 17.6, .5, .9, SUN, SUN, 1.4), box(0, 12.6, 0, 17.6, .5, .9, PINK, PINK, 1.6), box(0, 8.5, .35, 17.0, 4.1, .3, '#1C0E46', VIOLET, .5)] + text('LAPA', 0, 8.95, -.2, 3.2, [PINK, SUN, TURQ, PARROT], 2.4, gap=1.35)
    for e in (-1, 1):
        o += [beam((e * 8.6, -3, 0), (e * 8.6, 13.4, 0), .7, '#1C0E46', VIOLET, .7), beam((e * 8.6, 0, -.5), (e * 8.6, 13, -.5), .22, TURQ, TURQ, 2.0)]
        for i in range(5):                  # a rising sun of bulbs on both posts
            a = math.radians(18 + 36 * i)
            o.append(beam((e * 8.6 + 1.3 * math.cos(a), 13.6 + 1.3 * math.sin(a), 0), (e * 8.6 + 3.0 * math.cos(a), 13.6 + 3.0 * math.sin(a), 0), .4, PALETTE[i], PALETTE[i], 1.9))
        o.append(ball(e * 8.6, 13.6, 0, .95, WHITE, SUN, 2.2, seg=8, rings=5))
    return o


# ------------------------------------------------------------ Arcos da Lapa
def arcos(L, H, join, end, bays=25):
    """The white aqueduct, two tiers of arches; frame along +z, top H m high.
    Wide enough for three lanes. The parapet stands from z = join to z = end."""
    o, b, D = [], L / bays, 14.4
    T = H - .78
    h0, h1 = T * .5, T * .5
    for t, (y, h, k) in enumerate(((0, h0, .8), (h0, h1, .74))):
        o.append(rep(arch(0, y, 0, b, h, D, b * k, h - 1.35, PLASTER, LIME, .56 + .1 * t, seg=8, yaw=90), bays, 0, 0, b))
    for p in o:                             # the wall runs along z: size is given across the opening
        p['pos'][2] = round(-L / 2 + b / 2, 3)
    for e in (-1, 1):
        x = e * (D / 2)
        o += [box(x, h0 - .32, 0, .7, .5, L, PLASTER, LIME, 1.0), box(x, T - .5, 0, .8, .55, L, PLASTER, LIME, 1.1), box(e * (D / 2 + .1), T, (join + end) / 2, .5, 1.75, end - join, PLASTER, LIME, .85)]
        o += [rep(box(x, 0, -L / 2, .9, T, 1.7, PLASTER, LIME, .62), bays + 1, 0, 0, b), rep(box(e * (D / 2 + .7), .1, -L / 2, .6, .35, .9, WARM, '#FFB04A', 2.4), bays + 1, 0, 0, b)]

    return o


def tramway(track, s0, s1, lift, step=8.0):
    """Rails between the lanes, poles and the wire of the yellow tram."""
    o, n = [], int((s1 - s0) / step)
    S = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
    for lat in (-.62, .62):
        o += poly([track(s, lat, lift) for s in S], .09, '#C8D0E0', '#FFD9A0', .4)
    o += poly([track(s, 0, 8.6) for s in S[::2]], .09, '#404A60', TURQ, .7)
    for i in range(0, n + 1, 4):
        s, e = S[i], 1 if (i // 4) % 2 else -1
        a, b = track(s, e * 7.35, -1.0), track(s, e * 7.35, 9.0)
        o += [beam(a, b, .26, '#2A7A66', PARROT, .45), beam(track(s, e * 7.35, 8.8), track(s, -e * .6, 8.8), .16, '#2A7A66', PARROT, .45), ball(*track(s, e * 6.7, 7.9), .42, WHITE, WARM, 2.3, seg=6, rings=4)]
    return o


def catedral():
    """The great cone beside the aqueduct, lit through four bands of glass."""
    P = [(52, 0), (47.5, 8), (42.5, 18), (37, 30), (32, 42), (27.5, 54), (24.5, 64), (23, 74)]
    o = [lathe(0, 0, 0, P, '#7E7AA0', '#6A5AA8', .42, seg=28)]
    cols = [RED, ORANGE, SUN, PARROT, TURQ, '#2E6BFF', VIOLET]
    for q in range(4):
        a = math.radians(45 + 90 * q)
        c, s = math.cos(a), math.sin(a)
        for i in range(7):
            (r0, y0), (r1, y1) = P[i], P[i + 1]
            w0, w1 = 4.6 - i * .3, 4.6 - (i + 1) * .3
            k = lambda r, y, w: (c * (r + .7) - s * w, y, s * (r + .7) + c * w)
            o.append(loft([[k(r0, y0, w0), k(r0, y0, -w0), k(r0 - 2, y0, 0)], [k(r1, y1, w1), k(r1, y1, -w1), k(r1 - 2, y1, 0)]], cols[(i + q) % 7], cols[(i + q) % 7], 1.15, caps=False))
    for i in (2, 4, 6):
        r, y = P[i]
        o.append(torus(0, y, 0, r + .5, .35, '#B8B0D8', '#C8B8FF', .8, axis='y', seg=28, sides=3))
    o += [ring(part('box', '#B8B0D8', '#C8B8FF', .9, pos=[0, 74.8, 0], size=[1.2, 1.6, 1.2]), 20, 22.6), box(0, 74, 0, .8, 9, .8, WHITE, WHITE, 1.8), box(0, 79, 0, 4.6, .8, .8, WHITE, WHITE, 1.8)]
    return o


# ------------------------------------------------------------- the hill
def hillside(track, yy, spans, seed=9):
    """Painted houses with lit windows on the slope beside the tram line."""
    o, rng, i = [], random.Random(seed), 0
    for s0, s1, e, lat0, lat1, dy in spans:
        s = s0
        while s < s1:
            lat = rng.uniform(lat0, lat1)
            x, y, z = track(s, e * lat, 0)
            w, d, h = rng.uniform(7, 10), rng.uniform(6, 9), rng.uniform(5.5, 9)
            y0 = y + dy + (lat - 12) * .38 + rng.uniform(-1, 1)
            c, yaw = HOUSE[(i * 5) % 8], rng.uniform(-14, 14)
            hd = track.head(s) + (-90 if e > 0 else 90) + yaw
            fx, fz = -math.sin(math.radians(hd)), -math.cos(math.radians(hd))     # towards the track
            ux, uz = math.cos(math.radians(hd)), -math.sin(math.radians(hd))
            o += [box(x, 0, z, w, max(3.0, y0 + h), d, mix(c, INK, .4), mix(c, INK, .36), .74, yaw=hd), gable(x, max(3.0, y0 + h), z, d + .8, 1.9, w + .8, '#8A3A28', '#D8562E', .42, yaw=hd + 90)]
            for k in (-1, 1):
                q = (x + ux * k * w * .24 + fx * (d / 2 + .04), z + uz * k * w * .24 + fz * (d / 2 + .04))
                y1 = y0 + h * .42
                o.append(panel((q[0] - ux * .8, y1, q[1] - uz * .8), (q[0] - ux * .8, y1 + 2, q[1] - uz * .8), (q[0] + ux * .8, y1 + 2, q[1] + uz * .8), (q[0] + ux * .8, y1, q[1] + uz * .8), WARM, WARM if rng.random() < .8 else TURQ, 1.7))
            s += w * rng.uniform(.95, 1.35)
            i += 1
    return o


def under(track, yy, s0, s1, step=10.0, half=6.7, col='#3A2A3A', e='#7A3A3A', g=.3):
    """Earth and masonry that carry the line round the hill."""
    o, n = [], int((s1 - s0) / step)
    R = []
    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / n
        y = max(.15, yy(s) - .78)
        a, b, c, d = track(s, -half, 0), track(s, half, 0), track(s, half + .18 * y, 0), track(s, -half - .18 * y, 0)
        R.append([(a[0], y, a[2]), (b[0], y, b[2]), (c[0], 0, c[2]), (d[0], 0, d[2])])
    o.append(loft(R, col, e, g))
    return o


# --------------------------------------------------------- Escadaria
def staircase(track, yy, head, s0, s1):
    """Red and yellow tiled steps: bands across the lanes, stepped walls with
    mosaic beside them."""
    o, rng = [], random.Random(7)
    s, i = s0, 0
    while s < s1:
        # tile bands, flush with the ground
        y = (yy(s + .4) - yy(s - .4)) / .8
        cols = [RED, SUN, RED, '#1E78FF', RED, PARROT, RED, WHITE]
        if i % 2 == 0:
            a, b = track(s, -6.6, .045), track(s, 6.6, .045)
            o.append(beam_flat(a, b, 1.05, y, track, s, RED, '#FF2A1E', .5))
        else:
            for k in range(5):
                u0, u1 = -6.6 + 13.2 * k / 5, -6.6 + 13.2 * (k + 1) / 5 - .12
                c = cols[(i * 3 + k * 5) % 8]
                o.append(beam_flat(track(s, u0, .045), track(s, u1, .045), .52, y, track, s, c, c, .6))
        s += 1.5
        i += 1
    # stepped side walls
    s, i = s0, 0
    d = 3.0
    while s < s1:
        for e in (-1, 1):
            h, yaw = yy(s) + 1.25, head(s)
            x, _, z = track(s + d / 2, e * 7.75, 0)
            o += [box(x, 0, z, 1.3, h, d, '#8E1414', '#FF2418', .7, yaw=yaw), box(x, h, z, 1.6, .22, d + .1, SUN, SUN, 1.35, yaw=yaw)]
            for k in range(2):
                x, _, z = track(s + d * (.27 + .46 * k), e * 7.06, 0)
                c = TILE[(i * 5 + k * 3 + (e > 0)) % 8]
                u, v = .52 * math.sin(math.radians(yaw)), .52 * math.cos(math.radians(yaw))
                o.append(panel((x - u, h - 1.0, z - v), (x - u, h - .2, z - v), (x + u, h - .2, z + v), (x + u, h - 1.0, z + v), c, c, 1.1))
            if i % 5 == (0 if e > 0 else 2):
                x, _, z = track(s + d / 2, e * 9.6, 0)
                c = TILE[(i + 2) % 8]
                o += [box(x, 0, z, 2.1, h + .9, 2.1, '#8E1414', '#FF2418', .6, yaw=yaw), box(x, h + .9, z, 2.4, .24, 2.4, SUN, SUN, 1.3, yaw=yaw)]
                o += [ball(x, h + 2.0, z, (1.3, 1.1, 1.3), '#22B060', '#1FC070', .8, seg=6, rings=4), ball(x, h + 3.0, z, .4, PINK, PINK, 1.8, seg=5, rings=3)]
        s += d
        i += 1
    return o


def beam_flat(a, b, w, slope, track, s, col, e, g):
    """Thin tile slab between two points, w m deep, lying on the slope."""
    c = track(s + w, 0, 0)
    d = track(s, 0, 0)
    dx, dz = c[0] - d[0], c[2] - d[2]
    q = lambda p, k, dy: (p[0] + dx * k, p[1] + (c[1] - d[1]) * k + dy, p[2] + dz * k)
    return loft([[q(a, 0, 0), q(a, 1, 0)], [q(b, 0, 0), q(b, 1, 0)]], col, e, g, caps=False)


def lampadario():
    """Ornate four-armed lamp of the Largo da Lapa."""
    o = [cyl(0, 0, 0, 2.6, .8, PLASTER, LIME, .6, seg=12), cyl(0, .8, 0, 1.6, 1.6, PLASTER, LIME, .7, top=1.1, seg=10), lathe(0, 2.4, 0, [(.9, 0), (.45, 1.2), (.6, 2.2), (.35, 3.4), (.3, 7.4), (.55, 8.0), (.2, 8.8)], '#1F6A5A', PARROT, .5, seg=8),
         ball(0, 12.2, 0, 1.0, WHITE, WARM, 2.2, seg=10, rings=6)]
    for i in range(4):
        a = math.pi / 2 * i + .6
        c, s = math.cos(a), math.sin(a)
        o += poly([(0, 8.6, 0), (c * 1.4, 9.6, s * 1.4), (c * 2.6, 9.0, s * 2.6)], .22, '#1F6A5A', PARROT, .6) + [ball(c * 2.6, 9.7, s * 2.6, .72, WHITE, WARM, 2.2, seg=8, rings=5)]
    return o

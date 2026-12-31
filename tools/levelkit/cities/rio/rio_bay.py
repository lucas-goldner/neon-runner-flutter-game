"""Gardens, marina, tropical garden, beach, terrace and the mountains."""
from rio_base import *
from rio_fleet import cabin
from rio_parade import hibiscus, leaf

PLASTER, LIME = '#E2F2EA', '#FFF0DA'


# ------------------------------------------------------- the wave promenade
def waves(track, s0, s1, lat0, lat1, bands=2, lam=15.0, step=1.9, lift=.03, fill=.42, base=True):
    """Black and white wave pattern laid flush with the ground: long white
    ribbons swinging over a dark strip."""
    o, n = [], max(4, int((s1 - s0) / step))
    w = (lat1 - lat0) / bands
    if base:
        m = max(1, int((s1 - s0) / 9))
        R = []
        for i in range(m + 1):
            s = s0 + (s1 - s0) * i / m
            a, b, c = track(s, lat0, lift - .012), track(s, lat1, lift - .012), track(s, (lat0 + lat1) / 2, -.35)
            R.append([a, b, c])
        o.append(loft(R, '#0C0C16', '#0C0C1A', .6, caps=False))
    for k in range(bands):
        R = []
        mid = lat0 + w * (k + .5)
        for i in range(n + 1):
            s = s0 + (s1 - s0) * i / n
            q = mid + w * .3 * math.sin(2 * math.pi * s / lam)
            h = w * fill / 2 * (1 + .25 * math.cos(2 * math.pi * s / lam))
            R.append([track(s, q - h, lift), track(s, q + h, lift)])
        o.append(loft(R, '#E8E2F4', '#FFF0F6', .42, caps=False))
    return o


# --------------------------------------------------------------- Praça Paris
def fountain():
    """Round basin with lit jets."""
    o = [cyl(0, 0, 0, 11, .9, PLASTER, LIME, .6, seg=20), cyl(0, .9, 0, 10.2, .1, '#0E6E9A', TURQ, .9, seg=20), torus(0, .95, 0, 10.7, .3, SUN, SUN, 1.5, axis='y', seg=24),
         cyl(0, .9, 0, 3.6, 1.6, PLASTER, LIME, .8, seg=14), cyl(0, 2.5, 0, .8, 2.4, PLASTER, LIME, .8, seg=8), cyl(0, 4.7, 0, .9, .9, PLASTER, LIME, .9, top=2.6, seg=12)]
    for i in range(10):
        a = 2 * math.pi * i / 10
        c, s = math.cos(a), math.sin(a)
        o += poly([(c * 8.6, 1.0, s * 8.6), (c * 7.2, 5.0, s * 7.2), (c * 4.8, 6.4, s * 4.8), (c * 2.8, 5.0, s * 2.8)], .26, '#BFF6FF', (TURQ, PINK)[i % 2], 1.7)
    o += [cyl(0, 5.4, 0, .5, 7.5, '#D8FBFF', TURQ, 1.6, top=.1, seg=6)]
    return o


def balustrade(track, s0, s1, lat, step=6.0):
    """Low white parapet with globe lamps along the park path."""
    o, n = [], int((s1 - s0) / step)
    for i in range(n):
        a, b = track(s0 + step * i, lat, 0), track(s0 + step * (i + 1) - .3, lat, 0)
        for y, h in ((.9, .35), (.1, .3)):
            o.append(panel((a[0], a[1] + y, a[2]), (a[0], a[1] + y + h, a[2]), (b[0], b[1] + y + h, b[2]), (b[0], b[1] + y, b[2]), PLASTER, LIME, .5))
        for k in range(4):
            p = [a[j] + (b[j] - a[j]) * (k + .5) / 4 for j in range(3)]
            u, v = (b[0] - a[0]) * .05, (b[2] - a[2]) * .05
            o.append(panel((p[0] - u, p[1], p[2] - v), (p[0] - u, p[1] + 1, p[2] - v), (p[0] + u, p[1] + 1, p[2] + v), (p[0] + u, p[1], p[2] + v), PLASTER, LIME, .4))
        if i % 3 == 0:
            o += [box(a[0], a[1], a[2], .8, 1.7, .8, PLASTER, LIME, .8), ball(a[0], a[1] + 2.25, a[2], .55, WHITE, WARM, 2.3, seg=6, rings=4)]
    return o


def topiary(h=5.0):
    return [cyl(0, 0, 0, 1.5, 1.0, PLASTER, LIME, .7, seg=8), lathe(0, 1.0, 0, [(1.7, 0), (1.9, 1.0), (1.3, h * .6), (.2, h)], '#148A5E', '#12A868', .75, seg=7), ball(0, 1.0 + h + .5, 0, .55, SUN, SUN, 1.8, seg=5, rings=3)]


def pergola(cols, seed=1):
    """Arch overgrown with bougainvillea; the lanes run through."""
    rng, o = random.Random(seed), []
    A = [(8.0, 0), (8.0, 5.2), (6.9, 8.0), (4.0, 9.9), (0, 10.5), (-4.0, 9.9), (-6.9, 8.0), (-8.0, 5.2), (-8.0, 0)]
    for z in (-1.5, 1.5):
        o += poly([(x, y, z) for x, y in A], .38, PLASTER, LIME, .75)
    for (x0, y0), (x1, y1) in zip(A, A[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        ox, oy = (uy, -ux)                  # away from the opening
        o.append(loft([[(x0 + ox * .1, y0 + oy * .1, -1.6), (x0 + ox * 1.3, y0 + oy * 1.3, 0), (x0 + ox * .1, y0 + oy * .1, 1.6)], [(x1 + ox * .1, y1 + oy * .1, -1.6), (x1 + ox * 1.3, y1 + oy * 1.3, 0), (x1 + ox * .1, y1 + oy * .1, 1.6)]], '#138A58', '#12A868', .72, caps=False))
        n = max(2, round(L / 1.35))
        for i in range(n):                  # clusters of flat blossoms
            t, w = (i + .5) / n, rng.uniform(.15, 1.0)
            x, y, z, r = x0 + ux * L * t + ox * w, y0 + uy * L * t + oy * w, -1.75 + .9 * w, rng.uniform(.85, 1.2)
            c, a0 = rng.choice(cols), rng.uniform(0, 1.2)
            for k in range(5):
                a = a0 + 2 * math.pi * k / 5
                p = lambda d, q, dz=0.0: (x + d * math.cos(a) - q * math.sin(a), y + d * math.sin(a) + q * math.cos(a), z + dz)
                o.append(panel(p(.1, 0, -.1), p(r * .7, .42 * r), p(r, 0, -.12), p(r * .7, -.42 * r), mix(c, WHITE, .12), c, 1.15))
            o.append(panel((x - .2, y - .2, z - .16), (x - .2, y + .2, z - .16), (x + .2, y + .2, z - .16), (x + .2, y - .2, z - .16), WHITE, SUN, 1.8))
    return o


def igreja():
    """White octagonal church of the hill above the park: two octagons, a front
    tower with a small bell dome, stone edges, a lit terrace."""
    def octa(cx, cz, a, b):
        return [(cx + a * math.cos(math.radians(22.5 + 45 * i)), cz + b * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
    STONE = '#C89A6A'
    o = [prism(octa(0, 0, 27, 24), -14, 0, '#B9A48C', '#FFB878', .35), rep(box(-14, 0, -22.4, .5, 1.6, .5, PLASTER, WARM, 1.8), 8, 4)]
    for cz, a, b, h in ((4, 11.5, 13, 15), (-9, 9, 9, 14)):
        P = octa(0, cz, a, b)
        o += [prism(P, 0, h, PLASTER, LIME, .82), prism(octa(0, cz, a * 1.05, b * 1.05), h, h + 1.1, STONE, '#FFB060', .8), prism(octa(0, cz, a * .92, b * .92), h + 1.1, h + 5.2, '#A8503A', '#D8562E', .45, top=.35)]
        o += [box(x, 0, z, .9, h, .9, STONE, '#FFB060', .7) for x, z in P]
        for i in range(8):
            (x0, z0), (x1, z1) = P[i], P[(i + 1) % 8]
            o.append(box((x0 + x1) / 2, h * .42, (z0 + z1) / 2, 1.7, 3.6, 1.7, '#FFE2A8', WARM, 1.5, yaw=math.degrees(math.atan2(x0 + x1, z0 + z1 - 2 * cz))))
    o += [box(0, 0, -19.5, 7.4, 22, 7.0, PLASTER, LIME, .9), box(0, 22, -19.5, 8.4, .9, 8.0, STONE, '#FFB060', .9), box(0, 22.9, -19.5, 5.8, 4.2, 5.8, PLASTER, LIME, .95),
          lathe(0, 27.1, -19.5, [(3.6, 0), (3.4, 1.4), (2.2, 3.2), (.9, 4.4), (.5, 6.0)], '#5A6A9A', '#8A9AE0', .7, seg=8), box(0, 33, -19.5, .4, 3.4, .4, WHITE, WHITE, 1.8), box(0, 34.6, -19.5, 1.7, .4, .4, WHITE, WHITE, 1.8)]
    for e in (-1, 1):
        o += [box(e * 3.5, 0, -23.0, .8, 22, .5, STONE, '#FFB060', .7), box(e * 1.5, 23.6, -22.6, 1.3, 2.6, .4, INK, WARM, 1.2)]
    o += [box(0, .3, -23.2, 2.6, 5.4, .4, '#7A3A1E', WARM, 1.2), box(0, 9.5, -23.2, 2.2, 3.6, .4, '#FFE2A8', WARM, 1.6), disc(0, 17.2, -23.0, 1.7, .4, WHITE, WARM, 1.7, seg=12)]
    return o


# ------------------------------------------------------------------ marina
def pipa(x, y, z, yaw, k, a, b):
    """Diamond kite with a ribbon tail."""
    o = [panel((0, 1.3, 0), (-1, .1, 0), (0, 0, -.12), (1, .1, 0), a, a, 1.25), panel((-1, .1, 0), (0, -1.7, 0), (1, .1, 0), (0, 0, -.12), b, b, 1.25)]
    T = [(0, -1.7), (.5, -2.6), (-.3, -3.5), (.5, -4.5), (0, -5.6)]
    o.append(loft([[(u - .12, v, 0), (u + .12, v, 0)] for u, v in T], WHITE, a, 1.5, caps=False))
    o += [panel((u - .45, v + .22, 0), (u - .45, v - .22, 0), (u + .45, v + .22, 0), (u + .45, v - .22, 0), b, b, 1.4) for u, v in T[1:-1]]
    return moved(o, x, y, z, yaw=yaw, k=k)


def sailboat(x, z, yaw, L, col, rng):
    """Moored yacht: hull, cabin, mast, furled sail, a string of bulbs."""
    w, h = L * .15, L * .1
    H = [[(-L / 2, h * .9), (-L / 2, 0)], [(-L * .2, h * .9), (-L * .2, -.2)], [(L * .2, h * .95), (L * .2, -.2)], [(L / 2, h * 1.2), (L * .42, 0)]]
    W2 = [w * .75, w, w * .8, .05]
    o = []
    R = [[(-q, a[1], a[0]), (q, a[1], a[0]), (q * .5, b[1], b[0]), (-q * .5, b[1], b[0])] for (a, b), q in zip(H, W2)]
    o.append(loft(R, '#E8ECF4', mix(WHITE, col, .25), .75))
    m = L * 1.25
    o += [box(0, h * .9, -L * .08, w * 1.1, h * .7, L * .34, '#F0E8E0', WARM, .9), beam((0, h, L * .1), (0, m, L * .1), .2, WHITE, WHITE, 1.1), beam((0, h * 2.1, L * .1), (0, h * 2.1, -L * .36), .42, col, col, 1.0),
          box(0, h * .55, 0, w * 2.02, .22, L * .62, col, col, 1.3), box(0, m, L * .1, .4, .4, .4, WHITE, RED if col != RED else PARROT, 2.4)]
    for a, b, n in (((0, m, L * .1), (0, h * 1.3, L * .48), 3), ((0, m, L * .1), (0, h * 1.3, -L * .48), 3)):
        for i in range(1, n + 1):
            t = i / (n + .6)
            o.append(box(*[a[k] + (b[k] - a[k]) * t for k in range(3)], .3, .3, .3, WHITE, rng.choice([WARM, col]), 2.3))
    return moved(o, x, 0, z, yaw=yaw)


# ---------------------------------------------------------- tropical garden
def garden_arch(i, rng):
    """Two giant leaves that close over the lanes, with a flower at the top."""
    o = []
    g = [('#0FA46C', '#10C07A'), ('#12B8A0', '#10D2B4'), ('#3FB040', '#52D048'), ('#1E9ED0', '#20B0E8')][i % 4]
    g2 = [('#12B8A0', '#10D2B4'), ('#3FB040', '#52D048'), ('#1E9ED0', '#20B0E8'), ('#0FA46C', '#10C07A')][i % 4]
    for e in (-1, 1):
        for P, z, (c0, c1) in (([(10.2, -.3, .5), (9.9, 4.2, 1.5), (8.9, 8.2, 2.0), (5.6, 11.2, 1.7), (1.9, 11.6, 1.0), (-.6, 10.2, .05)], .5 * e, g), ([(11.4, -.3, .4), (11.8, 5.0, 1.6), (11.0, 9.6, 2.1), (7.8, 13.6, 1.9), (3.4, 15.0, 1.1), (.6, 14.6, .05)], 1.9, g2)):
            R, mid = [], []
            for k, (x, y, w) in enumerate(P):
                (x0, y0, _), (x1, y1, _) = P[max(0, k - 1)], P[min(5, k + 1)]
                m = math.hypot(x1 - x0, y1 - y0)
                nx, ny = -(y1 - y0) / m * w, (x1 - x0) / m * w
                R.append([(e * (x + nx), y + ny, z + .35 * w), (e * x, y, z - .25 * w), (e * (x - nx), y - ny, z + .35 * w), (e * x, y, z + .1 * w)])
                mid.append((e * x, y, z - .3 * w - .03))
            o.append(loft(R, c0, c1, 1.02, caps=False))
            o += poly(mid, .2, SUN, SUN, 1.7)
        for a, L, w in ((70, 6.5, 2.4), (112, 5.5, 2.1), (150, 4.6, 1.8), (32, 4.6, 1.8)):
            c = [(PARROT, '#10D088'), ('#FF4F9A', PINK), ('#12B8C8', TURQ), ('#FF8A2A', ORANGE)][(i + int(a)) % 4]
            o += leaf(e * 11.4, 0, .6 - .3 * (a % 3), L, w, a if e > 0 else 180 - a, .15, *c, 1.0, rib=None)
        if (i + (e > 0)) % 2:
            o += hibiscus(e * 9.6, 4.6, -2.0, 2.5, (PINK, ORANGE, RED, '#FF6AC0')[i % 4], a0=rng.uniform(0, 72))
        else:                               # torch flower
            o += [beam((e * 10.2, 0, -1.4), (e * 9.8, 4.4, -1.8), .34, PARROT, PARROT, .8), lathe(e * 9.8, 4.2, -1.8, [(.3, 0), (1.5, .8), (1.25, 1.9), (.7, 3.0), (.1, 4.0)], RED, (RED, PINK)[i % 2], 1.2, seg=8), torus(e * 9.8, 5.0, -1.8, 1.55, .2, SUN, SUN, 1.9, axis='y', seg=8)]
    if i % 2:
        o += [beam((0, 10.6, 0), (0, 9.4, -.3), .14, PARROT, PARROT, 1.2), *hibiscus(0, 8.9, -.4, 1.75, (SUN, PINK)[(i // 2) % 2], RED)]
    return o


def macaw(x, y, z, yaw, k, up, cols):
    """Macaw in flight, long tail, two-coloured wings."""
    a, b, c = cols
    o = [ball(0, 0, 0, (.62, .6, 1.5), a, a, 1.2, seg=7, rings=5), ball(0, .35, 1.6, .62, a, a, 1.25, seg=7, rings=5), beam((0, .3, 2.1), (0, -.15, 2.6), .42, WHITE, WHITE, 1.1)]
    for q, l in ((-.25, 3.6), (0, 4.6), (.25, 3.6)):
        o.append(beam((q, 0, -1.2), (q * 2.2, -.3, -l), .3, b if q else a, b if q else a, 1.2))
    for e in (-1, 1):
        T = [(0, .1, .9), (0, .1, -.7)], [(e * 1.9, up * .55, 1.2), (e * 1.9, up * .55, -1.0)], [(e * 3.4, up, .5), (e * 3.4, up, -1.2)], [(e * 4.6, up * 1.1, -.6), (e * 4.4, up * 1.1, -1.4)]
        for (p, col) in zip(range(3), (a, c, b)):
            A, B = T[p], T[p + 1]
            o.append(loft([[A[0], A[1], (A[1][0], A[1][1] - .08, A[1][2])], [B[0], B[1], (B[1][0], B[1][1] - .08, B[1][2])]], col, col, 1.15, caps=False))
    return moved(o, x, y, z, yaw=yaw, k=k)


# ------------------------------------------------------------------- beach
def parasol(x, z, c, d, rng):
    h = 2.6
    return [beam((x, 0, z), (x, h, z), .12, WHITE, WHITE, .8), cyl(x, h - .25, z, 1.9, .85, c, c, 1.0, top=.08, seg=8), box(x + 1.7, .25, z + .6, .8, .2, 2.0, d, d, .8, yaw=rng.uniform(-40, 40))]


def kiosk(name_col, i):
    """Round beach kiosk with a palm roof, coconuts and bulbs."""
    o = [cyl(0, 0, 0, 2.7, 1.15, '#1A4A6A' if i % 2 else '#7A1E5A', TURQ if i % 2 else PINK, .6, seg=10), cyl(0, 1.15, 0, 3.0, .16, WHITE, WARM, 1.5, seg=10), cyl(0, 1.3, 0, 1.4, 1.9, '#FFE2B0', WARM, 1.3, seg=8),
         cyl(0, 3.1, 0, 4.0, 2.0, '#C89A4A', '#FFB04A', .6, top=.3, seg=10), torus(0, 3.12, 0, 4.0, .12, name_col, name_col, 2.1, axis='y', seg=14)]
    o += [ring(ball(0, 1.62, -.3, .36, '#2FD060', '#38E060', 1.0, seg=6, rings=4), 9, 2.75), ring(box(0, 2.75, 0, .26, .26, .26, WHITE, WARM, 2.4), 10, 3.7)]
    return o


def net(x, z, yaw):
    """Beach volleyball under lights."""
    o = [beam((e * 5, 0, 0), (e * 5, 3.1, 0), .22, SUN, SUN, 1.0) for e in (-1, 1)] + [box(0, 1.6, 0, 10, .08, .06, WHITE, WHITE, 1.4), box(0, 2.9, 0, 10, .14, .08, WHITE, WHITE, 1.8), box(0, 2.25, 0, 10, .05, .05, WHITE, WHITE, .9),
         rep(box(-4.5, 1.6, 0, .05, 1.35, .05, WHITE, WHITE, .8), 10, 1.0), ball(1.4, 4.4, .6, .42, SUN, WHITE, 2.0, seg=7, rings=5)]
    o += [beam((e * 7, 0, 4), (e * 7, 9, 4), .22, '#8A90B0', VIOLET, .4) for e in (-1, 1)] + [box(e * 7, 8.7, 3.8, 1.5, .9, .3, WHITE, '#FFF2D8', 2.2) for e in (-1, 1)]
    return moved(o, x, 0, z, yaw=yaw)


# ------------------------------------------------------------ the terrace
def terrace(fin, head, top, urca, sugar):
    """Cable-car landing around the podium: two masts, wheels, planters and
    the cables to the mountains, strung with beads of light. Working metres."""
    fx, fz, y = fin
    h = math.radians(head)
    fwd, rgt = (math.sin(h), math.cos(h)), (-math.cos(h), math.sin(h))
    q = lambda lat, f, yy=0.0: (fx + rgt[0] * lat + fwd[0] * f, y + yy, fz + rgt[1] * lat + fwd[1] * f)
    o = []
    for e in (-1, 1):
        a, b, c = q(e * 14.5, 5), q(e * 14.5, -5), q(e * 13.2, 1)
        o += [beam((a[0], 0, a[2]), (c[0], y + 13, c[2]), .8, PLASTER, LIME, .7), beam((b[0], 0, b[2]), (c[0], y + 13, c[2]), .8, PLASTER, LIME, .7), beam(q(e * 14.4, 3.2, 4), q(e * 14.4, -2.9, 4), .4, SUN, SUN, 1.5)]
        w = q(e * 13.2, 1.4, 13.4)
        o += [torus(*w, 2.1, .3, (PINK, SUN)[e > 0], (PINK, SUN)[e > 0], 2.0, axis='x', seg=18, rot=[0, round(head, 1), 0]), ball(*w, .6, WHITE, WHITE, 1.8, seg=7, rings=5)]
        for i in range(3):
            p = 2 * math.pi * i / 6
            d = (fwd[0] * math.cos(p) * 2, math.sin(p) * 2, fwd[1] * math.cos(p) * 2)
            o.append(beam([w[k] - d[k] for k in range(3)], [w[k] + d[k] for k in range(3)], .16, WHITE, WHITE, 1.2))
    # cables: from the right-hand mast to Urca hill, on to the Sugarloaf

    def cable(a, b, sag, n, beads, t, bead=.0):
        P = [tuple(a[k] + (b[k] - a[k]) * i / n - (sag * 4 * (i / n) * (1 - i / n) if k == 1 else 0) for k in range(3)) for i in range(n + 1)]
        r = poly(P, t, '#5A5470', '#FFB8D8', .9)
        for i in range(1, beads):
            u = (i / beads) ** 1.25
            k = min(n - 1, int(u * n))
            f = u * n - k
            p = [P[k][j] + (P[k + 1][j] - P[k][j]) * f for j in range(3)]
            z = bead * (1 + 1.6 * u)
            r.append(ball(*p, z, WHITE, (WARM, SUN, PINK)[i % 3], 2.4, seg=5, rings=3))
        return r, P
    a = q(13.2, 1.4, 15.5)
    c1, P1 = cable(a, urca, 26, 14, 17, .5, .9)
    a2 = q(-13.2, 1.4, 15.5)
    c2, P2 = cable(a2, sugar, 40, 14, 20, .5, 1.0)
    c3, P3 = cable(urca, sugar, 18, 8, 15, 1.4, 3.0)
    o += c1 + c2 + c3
    # cabins on their way
    for P, i, f, k in ((P2, 0, .62, 2.3), (P2, 2, .3, 2.6), (P1, 1, .2, 2.4), (P1, 4, .1, 3.0), (P3, 3, .2, 6.5), (P3, 5, .5, 6.5)):
        p = [P[i][j] + (P[i + 1][j] - P[i][j]) * f for j in range(3)]
        yaw = math.degrees(math.atan2(P[i + 1][0] - P[i][0], P[i + 1][2] - P[i][2]))
        o += [beam(p, (p[0], p[1] - k * 1.1, p[2]), .14 * k, WHITE, WHITE, .8)] + moved(cabin(k > 5), p[0], p[1] - k * 2.2, p[2], yaw=yaw, k=k)
    return o


# --------------------------------------------------------------- mountains
ROCK, ROCK_E, WOOD, WOOD_E = '#4A3658', '#8A4870', '#10302C', '#1C5444'


def sugarloaf(x, z, h=396.0, k=1.0):
    """Bare granite dome with a wooded foot, floodlit from below."""
    f = lambda t: .80 * math.sqrt(max(0, 1 - t ** 2.5)) + .2 * (1 - t) ** 1.1
    o = [hill(x, z, h, 186 * k, 165 * k, ROCK, ROCK_E, .5, seg=20, rings=13, rough=.045, seed=3, shape=f, lean=(-26, 0)),
         hill(x + 40, z + 6, h * .3, 330 * k, 270 * k, WOOD, WOOD_E, .32, seg=18, rings=5, rough=.13, seed=5), hill(x - 170, z + 30, h * .2, 190 * k, 160 * k, WOOD, WOOD_E, .32, seg=14, rings=4, rough=.16, seed=8)]
    tx = x - 24
    o += [box(tx, h - 4, z, 40, 9, 18, PLASTER, WARM, .9), box(tx, h + 1, z - 9.4, 38, 3, .6, WARM, WARM, 2.2), beam((tx + 8, h + 4, z), (tx + 8, h + 34, z), 1.6, WHITE, RED, .9), ball(tx + 8, h + 36, z, 3.0, RED, RED, 2.6, seg=6, rings=4)]
    return o, (tx, h + 6, z)


def urca(x, z, h=212.0):
    o = [hill(x, z, h, 260, 190, ROCK, ROCK_E, .36, seg=18, rings=9, rough=.07, seed=12, shape=lambda t: .7 * math.sqrt(max(0, 1 - t ** 3)) + .3 * (1 - t)),
         hill(x + 20, z, h * .42, 330, 250, WOOD, WOOD_E, .32, seg=16, rings=4, rough=.13, seed=15), box(x, h - 3, z, 46, 9, 24, PLASTER, WARM, .9), box(x, h + 2, z - 12.4, 44, 3, .6, WARM, WARM, 2.2)]
    return o, (x, h + 8, z)


def statue(x, y, z, k, yaw):
    """The figure with open arms, kept plain: robe, arms, bowed head, plinth."""
    S, G = '#F4F0E8', '#FFF2DC'
    o = [box(0, -8, 0, 9, 9, 9, '#6A6070', '#A08090', .5, top=.8), loft([[(-3.0, 0, -2.4), (3.0, 0, -2.4), (3.0, 0, 2.4), (-3.0, 0, 2.4)], [(-2.3, 9, -1.8), (2.3, 9, -1.8), (2.3, 9, 1.8), (-2.3, 9, 1.8)], [(-2.7, 19, -1.7), (2.7, 19, -1.7), (2.7, 19, 1.7), (-2.7, 19, 1.7)], [(-2.0, 23.6, -1.4), (2.0, 23.6, -1.4), (2.0, 23.6, 1.4), (-2.0, 23.6, 1.4)]], S, G, 1.35),
         ball(0, 26.6, .3, (1.5, 2.0, 1.6), S, G, 1.4, seg=8, rings=6), cyl(0, 23.2, 0, 1.0, 2.0, S, G, 1.3, seg=8)]
    for e in (-1, 1):
        o += [loft([[(e * 1.6, 22.6, -1.3), (e * 1.6, 22.6, 1.3), (e * 1.6, 17.0, 1.2), (e * 1.6, 17.0, -1.2)], [(e * 8.5, 22.2, -.9), (e * 8.5, 22.2, .9), (e * 8.5, 18.6, 1.0), (e * 8.5, 18.6, -1.0)], [(e * 12.0, 22.0, -.7), (e * 12.0, 22.0, .7), (e * 12.0, 19.8, .8), (e * 12.0, 19.8, -.8)]], S, G, 1.35),
              box(e * 13.2, 20.6, 0, 2.6, 1.3, 1.0, S, G, 1.4)]
    return moved(o, x, y, z, yaw=yaw, k=k)


def corcovado(x, z, h, k, look, seed=2):
    """The peak with the statue; `look` = yaw the figure faces."""
    c, s = math.cos(math.radians(look)), math.sin(math.radians(look))
    f = lambda t: .55 * (1 - t) ** .62 + .45 * (1 - t) ** 1.7
    o = [hill(x, z, h, 520, 400, WOOD, WOOD_E, .34, seg=20, rings=10, rough=.09, seed=seed, shape=f, yaw=look), hill(x - 330 * c, z + 330 * s, h * .62, 460, 330, WOOD, WOOD_E, .3, seg=16, rings=6, rough=.14, seed=seed + 5, yaw=look),
         hill(x + 420 * c, z - 420 * s, h * .5, 480, 330, WOOD, WOOD_E, .3, seg=16, rings=6, rough=.14, seed=seed + 9, yaw=look)]
    return o + statue(x, h + 5 * k, z, k, look)

"""Seoul: stone gates, palace halls, the mountain, hanok houses."""
import math
import random

from seo_kit import (D_GREEN, D_RED, FLOOD, GOLD, GRANITE, LIME, MINT, WARM, WHITE, WOOD, Fr, arch, ball, bar, beam, box, brackets, cherry, cyl, giwa, loft,
                     pane, poly, rep, text)

STONE_E = '#C79A78'


def merlons(fr, half, v, w, n, h=1.5, d=.9, sides=(-1, 1)):
    st = 2 * half / n
    return [rep(box(fr, -half + st / 2, v, s * w, st * .78, h, d, '#A9A3B4', FLOOD, .42), n, (st, 0, 0), fr) for s in sides]


def hall(fr, v, a, b, h, n, glow=.75, wall='#2A7F6E', sides=(-1, 1)):
    """One storey of a painted timber pavilion: red posts, lattice doors with
    lamplight behind them. a, b = half width / depth, n = bays."""
    st = 2 * a / n
    o = [box(fr, 0, v, 0, 2 * a - .5, h, 2 * b - .5, '#6B2A22', '#FF9A4A', .34)]
    for s in sides:
        o += [rep(cyl(fr, -a, v, s * b, .42, h, '#B8382C', '#FF5A3C', .42, seg=6), n + 1, (st, 0, 0), fr),
              rep(box(fr, -a + st / 2, v + h * .14, s * (b - .18), st * .7, h * .62, .2, WARM, WARM, 1.15), n, (st, 0, 0), fr),
              rep(box(fr, -a + st / 2, v + h * .14, s * (b - .05), st * .1, h * .62, .16, wall, D_GREEN, .5), n, (st, 0, 0), fr),
              box(fr, 0, v + h * .42, s * (b - .05), 2 * a - .6, .16, .16, wall, D_GREEN, .5),
              box(fr, 0, v + h - .5, s * b, 2 * a + .8, .5, .5, D_GREEN, D_GREEN, .75), box(fr, 0, v + h - .95, s * b, 2 * a + .6, .2, .3, D_RED, D_RED, .9)]
    return o


def opening_glow(fr, u, ow, oh, d, col, g=1.9, t=.34, n=8, sides=(-1,)):
    r = min(ow / 2, oh)
    pts = lambda w: [(u - ow / 2 - .2, 0, w)] + [(u - (ow / 2 + .2) * math.cos(math.pi * i / n), oh - r + (r + .2) * math.sin(math.pi * i / n), w) for i in range(n + 1)] + [(u + ow / 2 + .2, 0, w)]
    o = []
    for s in sides:
        o += poly(fr, pts(s * (d / 2 + .1)), t, col, col, g)
    return o


def city_gate(half, base_h, depth, arches, tiers, bays=5, board=None, stone=GRANITE, flood=.36, line=GOLD, ribs=0, parapet=16):
    """Fortress or palace gate: granite base with round arches and one or two
    storeys of painted pavilion. tiers = [(a, b, storey, eave a, eave b, roof h, lift)]."""
    F = Fr()
    o = []
    edge = -half
    cells = sorted(arches)
    cuts = [-half] + [(cells[i][0] + cells[i][1] / 2 + cells[i + 1][0] - cells[i + 1][1] / 2) / 2 for i in range(len(cells) - 1)] + [half]
    for (u, ow, oh), l, r in zip(cells, cuts, cuts[1:]):
        w = 2 * min(u - l, r - u)
        o.append(arch(F, u, 0, 0, w, base_h, depth, ow, oh, stone, STONE_E, flood))
        if u - l > w / 2 + .1:
            o.append(box(F, (l + u - w / 2) / 2, 0, 0, u - w / 2 - l, base_h, depth, stone, STONE_E, flood))
        if r - u > w / 2 + .1:
            o.append(box(F, (r + u + w / 2) / 2, 0, 0, r - u - w / 2, base_h, depth, stone, STONE_E, flood))
        o += opening_glow(F, u, ow, oh, depth, line, 1.7, sides=(-1, 1) if u == 0 else (-1,))
    # lamplight grazing the wall from the foot
    for s in (-1, 1):
        for e in (-1, 1):
            x0 = cells[-1][0] + cells[-1][1] / 2 + .5
            o.append(box(F, e * (x0 + half) / 2, .05, s * (depth / 2 + .25), half - x0, .22, .3, WARM, WARM, 2.0))
    o += [box(F, 0, base_h, 0, 2 * half + 1.0, .55, depth + 1.0, '#CFC8C6', FLOOD, .6)]
    o += merlons(F, half, base_h + .55, depth / 2, parapet)
    v = base_h + .55
    for k, (a, b, st, ea, eb, rh, lift) in enumerate(tiers):
        o += hall(F, v, a, b, st, bays)
        v += st
        o += brackets(F, a, b + .35, v - .02, 24 if k == 0 else 20, .55)
        last = k == len(tiers) - 1
        nxt = None if last else tiers[k + 1]
        o += giwa(F, 0, v + 1.7, 0, ea, eb, rh, lift, ridge=(ea - eb * .82) if last else nxt[0] + .6, nu=8, nw=4, rows=4, wall=(a + .3, b + .3, 1.5), soffit=(D_GREEN, .5), t=.42,
                  ribs=ribs if last else 0)
        if board and last:
            bw, bh = board[1]
            y = v - st - .2 + (st - bh) * .5
            o += [box(F, 0, y, -(b + .9), bw, bh, .3, '#0B0C12', '#1A1C2C', .4), *poly(F, [(-bw / 2, y, -(b + 1.05)), (bw / 2, y, -(b + 1.05)), (bw / 2, y + bh, -(b + 1.05)), (-bw / 2, y + bh, -(b + 1.05))], .16, D_RED, '#FF6A3C', 1.4, close=True)]
            if board[0]:
                o += text(F, board[0], 0, y + bh * .2, -(b + 1.15), bh * .6, GOLD, 2.4, gap=bw / (len(board[0]) + .25), t=.17)
        v += 1.7 + (rh * .5 if not last else 0)
    return o


def gwanghwamun():
    return city_gate(31, 12.4, 15, [(0, 13.8, 9.6), (-20, 9.0, 7.6), (20, 9.0, 7.6)],
                     [(17.4, 5.6, 4.8, 24.5, 11.2, 5.0, 1.7), (13.8, 4.2, 3.4, 20.6, 9.6, 6.6, 2.1)], bays=5, board=('門化光', (8.0, 2.5)), ribs=14)


def east_gate():
    return city_gate(20, 11.2, 11, [(0, 13.6, 9.2)], [(9.6, 3.6, 3.6, 14.2, 7.0, 4.8, 1.4)], bays=3, parapet=10, line=MINT)


def heunginjimun():
    o = city_gate(27, 13.2, 16, [(0, 15.2, 10.6)], [(17.0, 5.6, 4.6, 23.2, 10.8, 4.8, 1.6), (14.6, 4.4, 3.4, 20.4, 9.4, 6.4, 2.0)], bays=5, board=(None, (4.4, 3.4)), ribs=12,
                  stone='#C4AE98', flood=.46, line=GOLD)
    F = Fr()
    y = 13.2 + .55 + 4.6 + 1.7 + 2.4 - .2 + 0                      # name board, read from the right
    for i, ch in enumerate('흥인지문'):
        o += text(F, ch, .95 if i < 2 else -.95, y + (1.62 if i % 2 == 0 else .25), -5.55, 1.2, GOLD, 2.4, t=.12)
    # the half-moon wall outside, opened where the run leaves
    for a0, a1 in ((188, 250), (338, 372)):
        n = max(3, int((a1 - a0) / 11))
        for i in range(n):
            t = math.radians(a0 + (a1 - a0) * (i + .5) / n)
            ww = math.radians((a1 - a0) / n) * 30
            u, w = 30 * math.cos(t), 8 - 30 * math.sin(t)
            G = F.at(u, 0, w, 90 - math.degrees(t) + 180)
            o += [box(G, 0, 0, 0, ww + .5, 7.4, 3.4, '#C4AE98', STONE_E, .42), box(G, 0, 7.4, 0, ww + .5, .4, 4.0, '#CFC8C6', FLOOD, .6), box(G, 0, 7.8, -1.2, ww * .8, 1.3, .7, '#A9A3B4', FLOOD, .45),
                  box(G, 0, .05, -2.0, ww * .8, .2, .3, WARM, WARM, 1.9)]
    return o


def haetae(fr):
    """Stone guardian that swallows fires, on its pedestal."""
    S, e = '#D9D2CE', ('#FFD2A6', .5)
    o = [box(fr, 0, 0, 0, 2.6, 1.5, 3.4, '#A9A3A6', FLOOD, .4), box(fr, 0, 1.5, 0, 3.0, .3, 3.8, S, WARM, .8), ball(fr, 0, 2.7, .3, (.95, 1.0, 1.35), S, *e, seg=8, rings=5),
         ball(fr, 0, 4.0, -.65, (.9, .9, .85), S, *e, seg=8, rings=5), ball(fr, 0, 3.75, -1.4, (.55, .4, .45), S, *e, seg=6, rings=4)]
    for q in (-1, 1):
        o += [box(fr, q * .6, 1.8, -.8, .55, 1.4, .6, S, *e), ball(fr, q * .75, 4.55, -.3, .4, S, *e, seg=6, rings=4), ball(fr, q * .38, 4.2, -1.42, .17, WARM, WHITE, 2.0, seg=5, rings=3),
              ball(fr, q * .95, 3.7, -.2, .42, S, *e, seg=6, rings=4)]
    return o


def palace():
    """What shows above the walls: inner gate, cloisters and the throne hall."""
    N = (0, -1)
    o = []
    # Heungnyemun
    G = Fr((-1, 0, -410), N)
    o += [box(G, 0, 0, 0, 30, 1.6, 15, GRANITE, STONE_E, .4)] + hall(Fr((-1, 1.6, -410), N), 0, 12.5, 4.6, 6.0, 3, sides=(-1,))
    o += brackets(G, 12.5, 5, 7.6, 16, sides=(-1,)) + giwa(G, 0, 9.4, 0, 17.4, 9.2, 7.4, 1.9, gabled=True, nu=8, nw=4, wall=(12.8, 4.9, 1.6), t=.42)
    # cloisters on either side of the inner court
    for x, z, a, turn in ((-39, -410, 23, 0), (37, -410, 23, 0), (-59, -470, 52, 90), (57, -470, 52, 90)):
        C = Fr((x, 0, z), N).at(0, 0, 0, turn)
        o += [box(C, 0, 0, 0, 2 * a, 4.6, 5.4, '#E4DCD2', FLOOD, .46), rep(cyl(C, -a + 2, .4, -2.8, .32, 4.2, '#B8382C', '#FF5A3C', .5, seg=3), int(a / 2), (4, 0, 0), C), box(C, 0, 3.9, -2.9, 2 * a, .7, .3, D_GREEN, D_GREEN, .7)]
        o += giwa(C, 0, 5.2, 0, a + 1.5, 4.6, 3.4, .5, ridge=a + 1.2, gabled=True, nu=4, nw=2, rows=2, edge=None, wall=(a, 2.7, .7), t=.32)
    # Geunjeongjeon on its two terraces
    T = Fr((4, 0, -575), N)
    for k, (a, h) in enumerate(((31, 2.6), (26, 2.4))):
        y = sum((2.6, 2.4)[:k])
        o += [box(T, 0, y, 0, 2 * a, h, 2 * a - 12, GRANITE, STONE_E, .42), box(T, 0, y + h, -(a - 6), 2 * a, .8, .3, WHITE, WARM, .9), box(T, 0, y + .2, -(a - 5.8), 2 * a, .24, .3, WARM, WARM, 1.8)]
    U = Fr((4, 5, -575), N)
    o += hall(U, 0, 18, 12, 9, 5, glow=.9, sides=(-1,)) + brackets(U, 18, 12.4, 9, 22, .8, sides=(-1,)) + giwa(U, 0, 11.6, 0, 26, 19, 6.6, 2.4, ridge=16, nu=8, nw=4, rows=3, wall=(18.4, 12.4, 2.2), t=.6)
    o += hall(Fr((4, 21, -575), N), 0, 15, 9, 4.4, 5, sides=(-1,)) + brackets(U, 15, 9.4, 20.4, 20, .8, sides=(-1,)) + giwa(U, 0, 23.0, 0, 23.4, 16.6, 12, 3.0, gabled=True, nu=8, nw=4, wall=(15.4, 9.4, 2.2), t=.7)
    # outer walls with tiled caps, and the corner watchtower out in the street
    for a, b in (((-150, -300), (-41, -294)), ((25, -294), (120, -298)), ((120, -298), (192, -318)), ((192, -318), (203, -334)), ((203, -378), (203, -470))):
        L = math.dist(a, b)
        C = Fr(((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2), (-(b[1] - a[1]), b[0] - a[0]) if b[0] < 200 else (1, 0))
        o += wall_run(C, L)
    K = Fr((222, 0, -312), N)
    o += [box(K, 0, 0, 0, 13, 6.4, 13, GRANITE, STONE_E, .42, top=.92), box(K, 0, 6.4, 0, 12.6, .4, 12.6, '#CFC8C6', FLOOD, .6)] + hall(Fr((222, 6.8, -312), N), 0, 3.6, 3.6, 3.8, 3)
    o += brackets(Fr((222, 0, -312), N), 3.7, 3.9, 10.5, 8, .4) + giwa(K, 0, 11.7, 0, 6.6, 6.6, 5.4, 1.5, ridge=.3, nu=4, nw=4, rows=3, wall=(3.8, 3.8, 1.1), t=.34)
    return o


def wall_run(fr, L, h=4.8):
    """Palace wall: granite courses, brick band, tiled cap."""
    return [box(fr, 0, 0, 0, L, h * .55, 1.5, GRANITE, STONE_E, .34), box(fr, 0, h * .55, 0, L, h * .45, 1.2, '#C98F72', FLOOD, .4), box(fr, 0, h * .72, 0, L, .12, 1.3, LIME, LIME, .7),
            *roof_cap(fr, 0, h, 0, L / 2 + .3, 1.3, 1.1)]


def roof_cap(fr, u, v, w, a, b, h, line=.7):
    """Simple tiled cap of a garden wall; ridge along u."""
    r = lambda q, y: [(u - a, v + y, w - q), (u + a, v + y, w - q), (u + a, v + y, w + q), (u - a, v + y, w + q)]
    return [loft(fr, [r(b, 0), r(.12, h)], '#2B3450', '#43569A', .42), bar(fr, [(u - a, v + h, w), (u + a, v + h, w)], .32, LIME, LIME, line), bar(fr, [(u - a, v - .05, w - b), (u + a, v - .05, w - b)], .16, WARM, WARM, .8)]


# ---------------------------------------------------------------- mountains
def slope(R, H, seed, squash=1.0, curve=1.25):
    """The skin of a hill: (angle, height 0..1) -> offset x, y, z."""
    rng = random.Random(seed)
    ph = [rng.uniform(0, 6.28) for _ in range(5)]

    def at(t, q):
        r = R * (1 - q) ** curve + 2
        k = 1 + (.16 * math.sin(3 * t + ph[0]) + .12 * math.sin(5 * t + ph[1] + q * 2) + .07 * math.sin(9 * t + ph[2] - q * 3)) * (1 - q * .6)
        return r * k * math.cos(t), H * q + H * .035 * math.sin(4 * t + ph[3] + 5 * q) * (0 < q < 1), r * k * squash * math.sin(t)
    return at


def mountain(cx, cz, R, H, seed, col='#0E1536', e='#1D2A66', g=.5, n=20, rows=7, squash=1.0, curve=1.25):
    """Jagged granite cone as one skin."""
    F, at = Fr(), slope(R, H, seed, squash, curve)
    rings = []
    for j in range(rows + 1):
        P = [at(2 * math.pi * i / n, j / rows) for i in range(n)]
        rings.append([(-(cx + x), y, cz + z) for x, y, z in P])
    return loft(F, rings, col, e, g)


def ridge_lights(pts, step, col=WARM, g=1.9, s=2.6):
    """The old city wall, lit at night, as a string of lamps over the ridge."""
    F = Fr()
    o = []
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b)
        o.append(beam(F, (-a[0], a[1], a[2]), (-b[0], b[1], b[2]), s * .5, '#8A7A74', FLOOD, .8))
        for i in range(int(L // step)):
            t = i * step / L
            p = [a[k] + (b[k] - a[k]) * t for k in range(3)]
            o.append(ball(F, -p[0], p[1] + s * .6, p[2], s * .62, col, col, g, seg=4, rings=2))
    return o


# -------------------------------------------------------------------- hanok
def hanok(fr, W, rng, kind=0):
    """House front on the line w = 0 (houses stand on the +w side), width W."""
    H, D = 3.3 + rng.random() * .5, 5.2
    c, m = W / 2 - .5, WOOD
    warm = rng.choice([WARM, '#FFE2B0', '#FFCF8A'])
    o = [box(fr, 0, 0, D / 2 + .7, W - .3, .5, D, '#8E8A96', FLOOD, .32), box(fr, 0, .5, D / 2 + 1.0, W - .9, H - .4, D - .7, '#EDE6DC', FLOOD, .42)]
    n = max(3, int(W // 3.7))
    st = 2 * c / n
    o += [rep(cyl(fr, -c, .5, 1.12, .22, H - .3, m, FLOOD, .16, seg=3), n + 1, (st, 0, 0), fr), bar(fr, [(-c - .3, H + .05, 1.1), (c + .3, H + .05, 1.1)], .4, m, FLOOD, .2)]
    gap = rng.randrange(n)
    o.append(bar(fr, [(-c, 1.0 + (H - 1.5) * .62, 1.12), (c, 1.0 + (H - 1.5) * .62, 1.12)], .12, m))
    for i in range(n):
        x = -c + st * (i + .5)
        if i == gap and kind != 1:
            o.append(pane(fr, x, .5, 1.22, st - .5, H - .7, '#8A5A3A', FLOOD, .4))     # plank door
            continue
        o += [pane(fr, x, 1.0, 1.2, st - .55, H - 1.5, warm, warm, 1.2), rep(pane(fr, x - st * .14, 1.0, 1.13, .12, H - 1.5, m), 2, (st * .28, 0, 0), fr)]
    o += giwa(fr, 0, H + .55, D / 2 + .7, W / 2 + .35, 4.0, 2.7, .8, gabled=True, nu=4, nw=2, rows=2, edge=None, wall=(W / 2 - .4, 2.2, .5), soffit=('#6A4430', .35), t=.26, line_g=.7)
    # lit eave tiles, street side only
    y0 = H + .55
    P = [(-W / 2 - .35, y0 + .8, D / 2 + .7 - 4.0), (-W / 4, y0 + .13, D / 2 + .8 - 4.0), (W / 4, y0 + .13, D / 2 + .8 - 4.0), (W / 2 + .35, y0 + .8, D / 2 + .7 - 4.0)]
    return o + poly(fr, P, .2, WARM, WARM, 1.05)


def garden_wall(fr, W, rng):
    """Courtyard wall with a tiled cap and a blossom tree leaning over it."""
    o = [box(fr, 0, 0, 1.2, W, 1.1, .8, '#9A938F', FLOOD, .34), box(fr, 0, 1.1, 1.2, W, 1.2, .6, '#D8B08A', FLOOD, .42), rep(pane(fr, -W / 2 + 1, 1.45, .87, 1.1, .16, LIME, LIME, .9), int(W // 2), (2, 0, 0), fr)]
    return o + roof_cap(fr, 0, 2.3, 1.2, W / 2, .8, .6) + cherry(fr, rng.uniform(-2, 2), 3.6, 7.6, 3.3, -1.2, cr=2)

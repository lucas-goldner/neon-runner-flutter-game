"""San Marco and the churches: lit scenery. Local frames: +z = the front."""
import math

from ven_kit import (AQUA, BRICK, COBALT, DARK, GOLD, ISTRIA, LEAD, MARBLE, MILK, ROSE, TEAL, TILE, Wall, ball, beam, box, cyl, diamond, disc, gable,
                     lancet, lathe, line, loft, prism, ring, round_top, row, torus)

WARM, FLOOD, PALE = '#FFA85C', '#E8B99A', '#EFE4D6'

# the winged lion, as a plate
LION = [(1.6, .3), (2.4, 1.4), (2.3, 2.5), (1.2, 2.4), (.4, 3.5), (-1.8, 3.2), (-.6, 2.1), (-2.3, 1.7), (-2.4, .3)]


def ogee(w, h):
    """Gable of the basilica: a round lunette that sweeps up into a point."""
    return [(0, 0), (w / 2, 0), (w / 2, h * .18), (w * .4, h * .42), (w * .2, h * .6), (w * .07, h * .78), (0, h), (-w * .07, h * .78), (-w * .2, h * .6), (-w * .4, h * .42),
            (-w / 2, h * .18), (-w / 2, 0)]


def statue(x, y, z, h=2.2, c=MARBLE, e=MILK, g=.8):
    return lathe(x, y, z, [[.32 * h / 2, 0], [.2 * h / 2, h * .55], [.3 * h / 2, h * .72], [.09 * h / 2, h * .82], [.13 * h / 2, h * .93], [0, h]], c, e, g, seg=5)


def campanile(H=96.0):
    """The bell tower: brick, a white belfry, a copper-green spire, an angel."""
    k = H / 98.6
    y1, y2, y3, y4 = 50 * k, 60.5 * k, 70 * k, 94 * k
    P = [box(0, 0, 0, 14.5, 1.6, 14.5, ISTRIA, FLOOD, .35), box(0, 0, 0, 12.4, y1, 12.4, BRICK, '#D0633E', .42)]
    for a in (0, 90, 180, 270):
        w = Wall(6.2 * math.sin(math.radians(a)), 0, 6.2 * math.cos(math.radians(a)), a)
        P += [row(w.box(-4.6, 2, .8, y1 - 5, .35, BRICK, '#F0885A', .62), 1, (0, 0, 0))] + [w.box(u, 2, .8, y1 - 5, .35, BRICK, '#F0885A', .62) for u in (-1.55, 1.55, 4.6)]
        P += [w.pane(round_top(2.4, 3.0), (k2 - 1) * 3.1, y1 - 3.6, .1, BRICK, '#F0885A', .55, n=.3) for k2 in range(3)]
        P += [w.box(0, v, .5, 1.6, .1, DARK, WARM, 1.2) for v in (14, 24, 34)]
        # belfry
        P += [w.pane(round_top(1.95, y2 - y1 - 2.4), (j - 1.5) * 2.75, y1 + 1.0, .12, '#4A2413', '#FFB56B', 1.35, n=.25) for j in range(4)]
        P += [w.box((j - 2) * 2.75, y1 + .9, .62, y2 - y1 - 2.0, .5, MARBLE, MILK, .8, n=.2) for j in range(5)]
        # the gilded lion / Justice reliefs on the attic
        P += [w.box(0, y2 + 1.8, 6.6, 5.4, .2, ISTRIA, MILK, .55), w.pane(LION, 0, y2 + 2.2, .3, GOLD, GOLD, 1.4, n=.2)]
    P += [box(0, y1, 0, 13.4, .9, 13.4, MARBLE, MILK, .85), box(0, y1 + .9, 0, 12.0, y2 - y1 - 1.6, 12.0, ISTRIA, FLOOD, .5), box(0, y2 - .9, 0, 13.8, .9, 13.8, MARBLE, MILK, .9)]
    P += [box(0, y2, 0, 11.6, y3 - y2 - .6, 11.6, BRICK, '#E07848', .5), box(0, y3 - .7, 0, 12.8, .8, 12.8, MARBLE, MILK, .9)]
    P.append(cyl(0, y3, 0, 8.5, y4 - y3, '#4B8C88', '#4FC4B4', .55, top=.35, seg=4))
    P += [beam((sx * 6.0, y3, sz * 6.0), (sx * .2, y4, sz * .2), .3, '#7FE0D0', '#7FF0DC', .9) for sx in (-1, 1) for sz in (-1, 1)]
    P += [ball(0, y4 + .3, 0, .6, GOLD, GOLD, 1.6, seg=6, rings=4), statue(0, y4 + .6, 0, 4.4, GOLD, GOLD, 1.7)]
    P += [loft([[(0, y4 + 2.4, z), (sg * 1.9, y4 + 4.6, z), (sg * 1.5, y4 + 2.6, z), (sg * .3, y4 + 1.8, z)] for z in (-.12, .12)], GOLD, GOLD, 1.6) for sg in (-1, 1)]
    return P


def onion(x, y, z, r, h):
    """A lead dome of the basilica with its lantern and gilded cross."""
    s = h / 13.0
    P = [cyl(x, y - 4.2 * s, z, r * .93, 4.4 * s, ISTRIA, FLOOD, .5, seg=12),
         lathe(x, y, z, [[r * 1.02, 0], [r * 1.1, 1.8 * s], [r * 1.06, 4.4 * s], [r * .88, 7.2 * s], [r * .55, 9.6 * s], [r * .2, 11.2 * s], [r * .16, 11.8 * s]], LEAD, '#8FB2DC', .5, seg=14),
         lathe(x, y + 11.6 * s, z, [[1.1 * s, 0], [1.1 * s, 2.4 * s], [1.7 * s, 3.2 * s], [1.5 * s, 4.6 * s], [.3 * s, 6.0 * s], [.1, 6.6 * s]], '#B9C6D8', '#CFE0FF', .75, seg=8),
         ball(x, y + 18.4 * s, z, .42, GOLD, GOLD, 1.8, seg=5, rings=3), box(x, y + 18.6 * s, z, .18, 2.6 * s, .18, GOLD, GOLD, 1.9), box(x, y + 19.7 * s, z, 1.3 * s, .18, .18, GOLD, GOLD, 1.9)]
    P.append(ring(box(0, y - 3.4 * s, .02, .75 * s, 2.3 * s, .14, DARK, '#FFC06A', 1.4), 10, r * .93, x, z))
    P.append(ring(box(0, y + .3, .1, .16, 7.0 * s, .16, '#AFC3E0', '#BFD6FF', .75, rot=[-7, 0, 0]), 8, r * 1.02, x, z))
    return P


def pinnacle(x, y, z, h=6.5):
    return [box(x, y, z, 1.3, h * .5, 1.3, ISTRIA, FLOOD, .5), cyl(x, y + h * .5, z, 1.0, h * .5, MARBLE, MILK, .7, top=.06, seg=4), ball(x, y + h, z, .22, GOLD, GOLD, 1.8, seg=5, rings=3)]


def basilica():
    """San Marco: front (+z) to the square, south side (+x) to the water."""
    P = [box(0, 0, -4, 46, 15, 50, PALE, FLOOD, .4), box(0, 0, -36, 30, 15, 22, PALE, FLOOD, .36)]
    # five domes on a Greek cross
    for x, z, r, h in ((0, 9, 6.6, 12.5), (0, -9, 7.4, 13.8), (15.5, -9, 6.0, 11.5), (-15.5, -9, 6.0, 11.5), (0, -28, 6.0, 11.5)):
        P += onion(x, 21.0, z, r, h)
        P.append(box(x, 14.5, z, r * 2.0, 3.6, r * 2.0, PALE, FLOOD, .4))
    sides = [(Wall(0, 0, 21.0, 0), ((-18.4, 7.4), (-9.8, 7.6), (0, 10.4), (9.8, 7.6), (18.4, 7.4)), 25.5), (Wall(23.0, 0, 0, 90), ((-16.0, 7.6), (-6.5, 8.6), (4.0, 8.6), (14.0, 7.8)), 21.0)]
    for i, (w, doors, half) in enumerate(sides):
        P += [w.box(0, 0, half * 2, 11.6, 1.2, PALE, FLOOD, .42), w.box(0, 11.6, half * 2 + 1, .55, 2.4, MARBLE, MILK, .85), w.box(0, 12.8, half * 2, .22, .3, MARBLE, MILK, .9, n=1.9)]
        for j, (u, dw) in enumerate(doors):
            big = i == 0 and j == 2
            hh = 11.2 if big else 9.4
            P += [w.pane(round_top(dw, hh), u, 0, .5, ISTRIA, '#F2D3B0', .55, n=1.2), w.pane(round_top(dw - 1.5, hh - .9), u, 0, .1, '#6B3A14', '#FFB040', 1.25, n=1.7)]
            P += [w.pane(round_top(dw * .42, hh * .5), u, 0, .1, '#1E1420', '#7A4A2A', .6, n=1.82), w.pane(disc(dw * .2, 8), u, hh * .62, .1, TEAL, AQUA, .9, n=1.82)]
            P += [w.box(u + sg * (dw / 2 + .1), 0, .5, 6.4, .6, '#C98A78', '#F0A890', .7, n=1.3) for sg in (-1, 1)]
            # the upper lunette and its gable
            gh = 10.5 if big else 8.0
            gw = dw + (.6 if big else 1.0)
            P += [w.pane(ogee(gw + 1.4, gh + 1.0), u, 12.0, .7, MARBLE, MILK, .85, n=-.4), w.pane(round_top(gw - 1.0, gh * .56), u, 12.2, .1, '#1E2C6E' if big else '#7A4312', '#3F6CFF' if big else '#FFB347', 1.0, n=.35)]
            P += [w.pane(disc(.8 if big else .5, 6), u, 12.2 + gh * .62, .12, GOLD, GOLD, 1.5, n=.35)]
            x, y, z = w.p(u, 12.0 + gh + 1.0, 0)
            P.append(statue(x, y - .2, z, 2.0, GOLD, GOLD, 1.3))
        edges = [doors[0][0] - doors[0][1] / 2 - .9] + [(a[0] + b[0]) / 2 for a, b in zip(doors, doors[1:])] + [doors[-1][0] + doors[-1][1] / 2 + .9]
        for u in edges:
            x, y, z = w.p(u, 12.1, .2)
            P += pinnacle(x, y, z, 7.5)
    # four gilded horses over the middle door
    for sg in (-2.6, -.95, .95, 2.6):
        P.append(loft([[(sg + t, 12.4, 22.2), (sg + t, 14.2, 22.3), (sg + t, 14.1, 23.6), (sg + t, 15.6, 24.5), (sg + t, 15.0, 25.0), (sg + t, 13.7, 24.4), (sg + t, 12.4, 24.2)] for t in (-.28, .28)], GOLD, GOLD, 1.25))
    # clear part of the apse and a treasury block
    P.append(cyl(0, 0, -47, 9, 13, PALE, FLOOD, .36, seg=8))
    return P


def clock_tower():
    """The tower with the blue dial, the lion and the two bronze bell strikers."""
    P = [box(0, 0, 0, 9.4, 24.6, 8.0, PALE, FLOOD, .42)] + [box(sg * 9.4, 0, 0, 9.4, 17.5, 7.0, PALE, FLOOD, .36) for sg in (-1, 1)]
    w = Wall(0, 0, 4.0, 0)
    P += [w.pane(round_top(5.4, 7.4), 0, 0, .15, '#5A2E18', WARM, 1.2, n=.1)] + [w.box(0, v, 10.2, .6, .9, MARBLE, MILK, .85) for v in (8.2, 14.6, 19.4, 24.2)]
    P += [w.pane(disc(2.75, 14), 0, 11.5, .3, GOLD, GOLD, 1.3), w.pane(disc(2.3, 14), 0, 11.5, .14, '#12307E', COBALT, 1.35, n=.3), w.pane(disc(1.0, 10), 0, 11.5, .1, GOLD, GOLD, 1.2, n=.45)]
    P += [w.pane(diamond(.3, .34), 1.65 * math.sin(math.tau * i / 12), 11.33 + 1.65 * math.cos(math.tau * i / 12), .1, MILK, MILK, 2.0, n=.45) for i in range(12)]
    P += [w.beam((0, 11.5, .7), (1.2, 12.9, .7), .16, MILK, MILK, 2.2)]
    P += [w.box(0, 14.9, 8.6, 4.2, .12, '#152A78', COBALT, 1.0), w.pane(LION, 0, 15.2, .3, GOLD, GOLD, 1.5, n=.12)]
    P += [w.pane(diamond(.26, .3), u, v, .08, GOLD, GOLD, 2.0, n=.12) for u, v in ((-3.6, 18.2), (3.4, 18.4), (3.6, 16.0), (-3.5, 15.6), (2.6, 18.7), (-2.7, 18.8))]
    P += [w.pane(lancet(1.2, 2.6), u, 20.6, .1, DARK, WARM, 1.1) for u in (-2.8, 0, 2.8)] + [Wall(s * 9.4, 0, 3.5, 0).pane(round_top(1.3, 2.7), u, v, .1, DARK, WARM, 1.1) for s in (-1, 1) for u in (-2.6, 0, 2.6) for v in (5.6, 10.6)]
    P += [lathe(0, 25.4, 0, [[1.5, 0], [1.25, 1.4], [.95, 2.3], [.2, 2.7]], '#8C6A3A', '#D8A858', .9, seg=8), box(0, 24.8, 0, 9.0, .5, 6.0, MARBLE, MILK, .7)]
    for sg in (-1, 1):
        P += [statue(sg * 2.7, 25.3, 0, 3.6, '#5B4A3A', '#C08A54', .85), beam((sg * 2.6, 27.9, 0), (sg * 1.5, 28.7, 0), .18, '#5B4A3A', '#C08A54', .9), box(sg * 1.35, 28.4, 0, .5, .4, .4, '#5B4A3A', '#E0A868', 1.0)]
    return P


def lion_column(kind):
    """A granite column with the winged lion, or the saint and his dragon."""
    P = [lathe(0, 0, 0, [[3.2, 0], [3.2, .5], [2.6, .5], [2.6, 1.0], [2.0, 1.0], [2.0, 1.6], [1.25, 1.9]], ISTRIA, FLOOD, .5, seg=8),
         cyl(0, 1.9, 0, 1.12, 11.6, '#A98078' if kind else '#8E8A8C', '#D99A86' if kind else '#B9B4C0', .5, top=.95, seg=12),
         lathe(0, 13.5, 0, [[1.0, 0], [1.7, 1.5], [1.7, 1.9]], MARBLE, MILK, .85, seg=8), box(0, 15.4, 0, 3.6, .45, 2.4, MARBLE, MILK, .85)]
    if kind:   # lion of San Marco, looking east
        P += [loft([[(-2.0, 17.0, z), (-1.7, 18.3, z * .9), (1.0, 18.5, z * .9), (1.6, 17.7, z), (.9, 17.1, z)] for z in (-.42, .42)], GOLD, GOLD, 1.2)]
        P += [box(x, 15.8, z, .34, 1.5, .34, GOLD, GOLD, 1.1) for x in (-1.6, 1.1) for z in (-.3, .3)]
        P += [ball(1.75, 18.7, 0, [.72, .78, .66], GOLD, GOLD, 1.15, seg=8, rings=5), ball(2.4, 18.5, 0, [.34, .28, .3], GOLD, GOLD, 1.3, seg=6, rings=4)]
        P += [loft([[(.6, 18.2, sg * .4), (-.2, 20.6, sg * .9), (-2.4, 20.9, sg * 1.0), (-1.5, 19.5, sg * .6), (-1.2, 18.3, sg * .4)], [(.6, 18.2, sg * .5), (-.2, 20.6, sg * 1.0), (-2.4, 20.9, sg * 1.1), (-1.5, 19.5, sg * .7), (-1.2, 18.3, sg * .5)]],
                   GOLD, GOLD, 1.4) for sg in (-1, 1)]
        P += line([(-1.9, 17.9, 0), (-2.8, 18.4, 0), (-3.0, 19.4, 0)], .2, GOLD, GOLD, 1.2)
    else:
        P += [statue(0, 16.6, 0, 4.4, MARBLE, MILK, .95), beam((.95, 16.0, .2), (.75, 21.6, .2), .14, GOLD, GOLD, 1.5), torus(0, 20.4, 0, .62, .07, 'z', GOLD, GOLD, 1.8, seg=10, sides=3)]
        P += [loft([[(-2.0, 15.9, z), (-1.2, 16.6, z), (1.2, 16.6, z), (2.3, 16.1, z)] for z in (-.4, .4)], '#5E9488', AQUA, .5), beam((-.7, 18.6, .4), (-1.0, 17.2, .5), .5, MARBLE, MILK, .8)]
    return P


def palace(SW, NW, SE, NE, wing=None):
    """Palazzo Ducale as an upright skin on its real corners (x, z): two storeys of
    white arcades carry a rosy wall with lozenges, great windows, white battlements."""
    P = []
    core = [NW, SW, SE, NE]
    inset = lambda d: [(x + (sum(p[0] for p in core) / 4 - x) * d / 40, z + (sum(p[1] for p in core) / 4 - z) * d / 40) for x, z in core]
    P += [prism(inset(3.2), 0, 12.3, '#6B4636', '#FFA868', .42), prism(core, 12.3, 24.2, ROSE, '#F0A08C', .38), prism(inset(2.0), 24.2, 27.6, TILE, '#8A4630', .3, top=.7)]
    for (a, b), n, shown in (((NW, SW), 18, True), ((SW, SE), 16, True)):
        L = math.dist(a, b)
        ux, uz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        ang = math.degrees(math.atan2(-uz, ux))
        w = Wall((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2, ang)
        st = L / n
        P += [w.box(0, 5.9, L, .5, 1.0, MARBLE, MILK, .9, n=-.3), w.box(0, 11.9, L, .6, 1.2, MARBLE, MILK, .95, n=-.3), w.box(0, 6.3, L, 1.0, .25, MARBLE, MILK, .6, n=.05), w.box(0, 24.0, L + .4, .5, .7, MARBLE, MILK, .85)]
        P.append(w.box(0, 9.7, L, 2.3, .3, ISTRIA, '#F4D8BE', .62))
        for i in range(n):
            u = (i + .5 - n / 2) * st
            P += [w.pane([(sg * st / 2, 2.6), (sg * st / 2, 0), (sg * st * .36, 0), (sg * st * .3, 1.0), (0, 1.95), (0, 2.6)], u, 3.4, .16, ISTRIA, '#F4D8BE', .68, n=.1) for sg in (-1, 1)]
            P += [w.pane(lancet(st / 2 - .5, 3.0), u + sg * st / 4, 6.9, .1, '#5A2E1C', '#FFAE6B', 1.05, n=.05) for sg in (-1, 1)]
            P += [w.pane(diamond(.95, 1.15), u + sg * st / 4, 10.45, .1, '#5A2E1C', '#FFAE6B', 1.2, n=.32) for sg in (-1, 1)]
        for i in range(n + 1):
            x, _, z = w.p((i - n / 2) * st, 0, -.1)
            P += [cyl(x, 0, z, .48, 3.5, MARBLE, MILK, .85, seg=6)]
            P += [w.box((i - n / 2) * st, 6.9, .34, 3.0, .4, MARBLE, MILK, .95, n=.05)]
        P.append(row(w.box(-L / 2 + st / 2, 24.4, 1.3, 1.7, .45, MARBLE, MILK, .95, n=.05, top=.35), int(L / 2.05), (ux * 2.05, 0, uz * 2.05)))
        # lozenges on the rosy wall
        for v, sh in ((13.2, 0), (17.0, .5), (20.8, 0)):
            P.append(row(w.pane(diamond(1.5, 2.5), (-n / 2 + .5 + sh) * st, v, .06, '#C9604E', '#D9604C', .5), n - (1 if sh else 0), (ux * st, 0, uz * st)))
        m = 6
        for j in range(m + 1):
            u = (j - m / 2) * L / (m + 1)
            if j == m // 2:
                P += [w.box(u, 13.4, 6.4, 9.0, .35, MARBLE, MILK, .75), w.pane(lancet(3.6, 7.0), u, 14.6, .1, '#5A2E1C', '#FFB66E', 1.45, n=.4), w.box(u, 13.4, 5.6, 1.2, 1.6, MARBLE, MILK, .85, n=.3)]
                P += [w.pane([(0, 0), (3.2, 0), (2.2, 1.4), (.6, 2.4), (0, 4.2), (-.6, 2.4), (-2.2, 1.4), (-3.2, 0)], u, 22.4, .5, MARBLE, MILK, .9)]
                P += pinnacle(*w.p(u - 3.4, 21.0, .2), 5.5) + pinnacle(*w.p(u + 3.4, 21.0, .2), 5.5)
                P.append(statue(*w.p(u, 26.4, .2), 2.6, GOLD, GOLD, 1.4))
            else:
                P += [w.pane(lancet(3.7, 6.6), u, 14.2, .16, MARBLE, MILK, .8), w.pane(lancet(2.8, 5.7), u, 14.6, .1, '#5A2E1C', '#FFB066', 1.35, n=.16)]
    # the white Renaissance side above the small canal
    N = wing[1] if wing else NE
    if wing:
        P += [prism(wing, 0, 21.5, ISTRIA, FLOOD, .4), prism(wing, 21.5, 24, TILE, '#8A4630', .3, top=.7)]
    L = math.dist(SE, N)
    w = Wall((SE[0] + N[0]) / 2, 0, (SE[1] + N[1]) / 2, math.degrees(math.atan2(-(N[1] - SE[1]) / L, (N[0] - SE[0]) / L)))
    P += [w.box(0, -.3, L, 21.6, .3, ISTRIA, '#EAD0B8', .42)] + [w.box(0, v, L, .45, .8, MARBLE, MILK, .85) for v in (6.6, 12.4, 17.6, 21.2)]
    n = round(L / 5.2)
    for i in range(n):
        u = (i + .5 - n / 2) * L / n
        P += [w.pane(round_top(2.6, 5.2), u, .2, .1, '#5A2E1C', WARM, .95 if i % 4 else 1.4, n=.3), w.pane(round_top(1.7, 3.8), u, 7.7, .1, '#5A2E1C', '#FFB66E' if i % 3 else '#6F86B8', 1.3 if i % 3 else .5, n=.3)]
        P += [w.pane(round_top(1.7, 3.4), u, 13.4, .1, '#5A2E1C', '#FFB66E' if (i + 1) % 3 else '#6F86B8', 1.3 if (i + 1) % 3 else .5, n=.3), w.pane(disc(.55, 8), u, 19.6, .1, '#5A2E1C', '#FFB66E', 1.2, n=.3)]
    P.append(row(w.box(-L / 2, 0, .55, 21, .6, MARBLE, MILK, .7), n + 1, (w.u[0] * L / n, 0, w.u[1] * L / n)))
    for c in (SW, SE, NW):
        P += [cyl(c[0], 0, c[1], .8, 24, MARBLE, MILK, .75, seg=6)] + pinnacle(c[0], 24.4, c[1], 6.0)
    return P


def library(a, b, c, d):
    """The long white library: two storeys of arches, statues on the roof."""
    P = [prism([a, b, c, d], 0, 15.4, ISTRIA, FLOOD, .4), prism([a, b, c, d], 15.4, 17.2, TILE, '#8A4630', .28, top=.75)]
    for p, q in ((a, b), (b, c)):
        L = math.dist(p, q)
        n = round(L / 4.2)
        ux, uz = (q[0] - p[0]) / L, (q[1] - p[1]) / L
        w = Wall((p[0] + q[0]) / 2, 0, (p[1] + q[1]) / 2, math.degrees(math.atan2(-uz, ux)))
        st = L / n
        P += [w.box(0, v, L + .6, h, t, MARBLE, MILK, .85) for v, h, t in ((6.8, .8, .9), (14.4, 1.0, 1.2))] + [w.box(0, 16.4, L, .25, .4, MARBLE, MILK, .9)]
        for i in range(n):
            u = (i + .5 - n / 2) * st
            P += [w.pane(round_top(st * .62, 5.6), u, 0, .1, '#5A2E1C', WARM, .95, n=.05), w.pane(round_top(st * .5, 5.2), u, 8.4, .1, '#5A2E1C', '#FFBE80', 1.25, n=.05)]
        P += [row(w.box(-L / 2, 0, .6, 6.8, .6, MARBLE, MILK, .78), n + 1, (ux * st, 0, uz * st)), row(w.box(-L / 2, 7.6, .5, 6.8, .55, MARBLE, MILK, .85), n + 1, (ux * st, 0, uz * st))]
        P.append(row(statue(*w.p(-L / 2, 15.6, .2), 2.6), n + 1, (ux * st, 0, uz * st)))
    return P


def salute():
    """The great domed church at the mouth of the canal; front = +z."""
    P = [prism([(22 * math.sin(math.tau * (i + .5) / 8), 22 * math.cos(math.tau * (i + .5) / 8)) for i in range(8)], 1.8, 17.5, PALE, FLOOD, .45)]
    P += [box(0, 0, 24, 34, .6, 16, ISTRIA, FLOOD, .4), box(0, .6, 23, 30, .6, 13, ISTRIA, FLOOD, .45), box(0, 1.2, 22, 26, .6, 10, ISTRIA, FLOOD, .5)]
    # front: a triumphal arch
    w = Wall(0, 1.8, 21.0, 0)
    P += [w.box(0, 0, 17, 17.0, 3.0, PALE, '#F4D8BE', .55), w.pane(round_top(6.6, 12.4), 0, 0, .12, '#5A2E1C', '#FFB66E', 1.35, n=3.0), w.box(0, 14.2, 18.6, 1.3, 4.0, MARBLE, MILK, .9)]
    P += [cyl(u, 1.8, 24.7, .72, 14.2, MARBLE, MILK, .85, seg=8) for u in (-7.4, -4.7, 4.7, 7.4)] + [w.pane([(-9.4, 0), (9.4, 0), (0, 4.4)], 0, 15.5, 4.0, MARBLE, MILK, .8), statue(0, 21.6, 24, 3.4, MARBLE, MILK, 1.0)]
    for i in range(1, 8):   # chapels round the octagon
        a = 360 * i / 8
        v = Wall(20.4 * math.sin(math.radians(a)), 1.8, 20.4 * math.cos(math.radians(a)), a)
        P += [v.pane([(-6.2, 0), (6.2, 0), (6.2, 12.5), (0, 16.4), (-6.2, 12.5)], 0, 0, .8, PALE, '#F4D8BE', .5), v.pane([(-4.6, 0), (4.6, 0), (4.6, 3.6), (3.2, 5.6), (0, 6.5), (-3.2, 5.6), (-4.6, 3.6)], 0, 5.6, .1, DARK, WARM, 1.05, n=.8)]
        P.append(statue(*v.p(0, 16.2, .4), 2.4))
    # drum, the snail-shell buttresses, the big dome
    P += [cyl(0, 17.5, 0, 14.0, 11.5, PALE, FLOOD, .5, seg=16), cyl(0, 28.4, 0, 15.0, 1.2, MARBLE, MILK, .95, seg=16)]
    P.append(ring(loft([[(-.95, 20.4, 0), (.95, 20.4, 0), (.95, 24.8, 0), (.0, 26.6, 0), (-.95, 24.8, 0)], [(-.95, 20.4, .2), (.95, 20.4, .2), (.95, 24.8, .2), (0, 26.6, .2), (-.95, 24.8, .2)]], DARK, '#FFBE80', 1.35), 16, 13.95, a0=0, a1=360))
    for i in range(8):
        for d in (-13, 13):
            a = 360 * i / 8 + 22.5 + d * .55
            r = math.radians(a)
            u, n = (math.cos(r), -math.sin(r)), (math.sin(r), math.cos(r))
            q = lambda t, y, o: (n[0] * t + u[0] * o, y, n[1] * t + u[1] * o)
            P.append(loft([[q(14.0, 17.5, o), q(20.6, 17.5, o), q(21.4, 19.6, o), q(20.2, 21.6, o), q(17.6, 22.0, o), q(15.6, 24.6, o), q(14.0, 27.4, o)] for o in (-.55, .55)], MARBLE, MILK, .72))
    P.append(lathe(0, 29.4, 0, [[14.4, 0], [14.2, 3.4], [12.8, 7.6], [10.2, 11.2], [6.6, 13.8], [3.0, 15.0], [2.9, 15.6]], LEAD, '#9CC0E8', .52, seg=20))
    P.append(ring(line([(0, 29.6, .1), (0, 33.0, -.05)], .3, '#B9CCE6', '#CFE2FF', .8)[0], 16, 14.4))
    P += [cyl(0, 45, 0, 2.7, 6.2, MARBLE, MILK, .85, seg=8), ring(box(0, 45.6, .02, .8, 3.6, .12, DARK, '#FFBE80', 1.6), 8, 2.62), lathe(0, 51.2, 0, [[3.1, 0], [2.4, 1.9], [.5, 3.2], [.3, 4.0]], LEAD, '#9CC0E8', .7, seg=8), statue(0, 55.0, 0, 4.0, GOLD, GOLD, 1.5)]
    # the second dome and the two bell towers behind
    P += [box(0, 0, -27, 24, 19, 18, PALE, FLOOD, .4), cyl(0, 19, -27, 7.4, 6.0, PALE, FLOOD, .5, seg=12), lathe(0, 25, -27, [[7.9, 0], [7.4, 3.0], [5.2, 6.0], [1.6, 7.8], [1.4, 9.8], [0, 12]], LEAD, '#9CC0E8', .52, seg=14)]
    for sg in (-1, 1):
        P += [box(sg * 10.5, 0, -38, 4.6, 32, 4.6, PALE, FLOOD, .45), box(sg * 10.5, 26, -38, 4.9, 4.6, 4.9, '#5A2E1C', '#FFBE80', 1.0), box(sg * 10.5, 32, -38, 5.4, .7, 5.4, MARBLE, MILK, .9)]
        P += [lathe(sg * 10.5, 32.7, -38, [[2.5, 0], [2.6, 1.6], [1.5, 3.4], [.3, 5.2], [0, 7.0]], LEAD, '#9CC0E8', .55, seg=8)]
    return P


def san_giorgio():
    """The white temple front, the dome and the brick bell tower across the water."""
    P = [box(0, 0, -30, 26, 20, 58, '#C98A70', '#D98A6A', .4), gable(0, 20, -30, 27, 6, 58, TILE, '#C25F38', .32), box(0, 0, -36, 46, 16, 18, '#C98A70', '#D98A6A', .38), gable(0, 16, -36, 19, 5, 46, TILE, '#C25F38', .3, yaw=90)]
    w = Wall(0, 0, 0, 0)
    P += [w.box(0, 0, 15, 24, 1.6, MARBLE, MILK, .82), w.pane([(-9, 0), (9, 0), (0, 4.8)], 0, 23.6, 1.8, MARBLE, MILK, .95)] + [w.box(sg * 12.5, 0, 11, 12, 1.0, MARBLE, MILK, .75) for sg in (-1, 1)]
    P += [w.pane([(-6.6 if sg < 0 else -6, 0), (6 if sg < 0 else 6.6, 0), ((5.2, 4.0) if sg < 0 else (-5.2, 4.0))], sg * 13.4, 12, 1.0, MARBLE, MILK, .85) for sg in (-1, 1)]
    P += [cyl(u, 0, 2.0, .85, 21.5, MARBLE, MILK, 1.0, seg=8) for u in (-6.2, -2.4, 2.4, 6.2)] + [w.pane(round_top(2.6, 7.0), 0, 0, .1, '#5A2E1C', WARM, 1.4, n=1.7)]
    P += [w.pane(round_top(2.0, 5.0), sg * 12.5, 3, .1, '#5A2E1C', WARM, 1.0, n=1.1) for sg in (-1, 1)] + [statue(x, y, 1, 3.0, MARBLE, MILK, 1.0) for x, y in ((0, 28.2), (-8.6, 24.0), (8.6, 24.0))]
    P += [cyl(0, 24, -36, 8.0, 7.0, PALE, FLOOD, .5, seg=12), ring(box(0, 25.2, .02, 1.5, 4.0, .14, DARK, '#FFBE80', 1.4), 12, 7.95, 0, -36)]
    P += [lathe(0, 31, -36, [[8.6, 0], [8.4, 2.6], [6.8, 6.0], [4.0, 8.6], [1.4, 9.6], [1.4, 12.4], [.6, 14.0], [0, 16.5]], LEAD, '#9CC0E8', .55, seg=14), statue(0, 47, -36, 2.6, GOLD, GOLD, 1.5)]
    x, z = -17.0, -56.0
    P += [box(x, 0, z, 9, 44, 9, BRICK, '#D0633E', .46)] + [box(x + sx * 4.2, 1, z + sz * 4.2, .9, 42, .9, BRICK, '#F0885A', .66) for sx in (-1, 1) for sz in (-1, 1)]
    P += [box(x, 44, z, 10.2, .9, 10.2, MARBLE, MILK, .95), box(x, 44.9, z, 8.6, 9.0, 8.6, PALE, MILK, .7), box(x, 53.9, z, 10.0, .9, 10.0, MARBLE, MILK, .95)]
    for a in (0, 90, 180, 270):
        v = Wall(x + 4.3 * math.sin(math.radians(a)), 45.6, z + 4.3 * math.cos(math.radians(a)), a)
        P += [v.pane(round_top(1.9, 7.0), u, 0, .1, '#5A2E1C', '#FFB56B', 1.4) for u in (-2.6, 0, 2.6)]
    P += [cyl(x, 54.8, z, 3.4, 3.4, PALE, FLOOD, .6, seg=8), cyl(x, 58.2, z, 3.7, 12.5, '#4B8C88', '#4FC4B4', .6, top=.2, seg=8), statue(x, 70.6, z, 3.2, GOLD, GOLD, 1.6)]
    return P


def customs_point(pts):
    """The low warehouses on the last tip of land, with the golden globe."""
    P = [prism(pts, 0, 8.4, PALE, FLOOD, .42), prism(pts, 8.4, 11.4, TILE, '#C25F38', .3, top=.8)]
    for a, b in ((pts[0], pts[1]), (pts[1], pts[2])):
        L = math.dist(a, b)
        ux, uz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        for s in (1, -1):
            w = Wall((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2, math.degrees(math.atan2(-uz, ux)) + (0 if s > 0 else 180))
            n = int(L / 9)
            P += [w.pane(round_top(3.4, 5.4), (j - (n - 1) / 2) * 9, .4, .1, '#5A2E1C', WARM, 1.05, n=.1) for j in range(n)]
    x, z = pts[1]
    P += [box(x - 5, 0, z + 3, 10, 13, 10, ISTRIA, '#F4D8BE', .55), box(x - 5, 13, z + 3, 11, .8, 11, MARBLE, MILK, .9), box(x - 5, 13.8, z + 3, 5.5, 4.4, 5.5, PALE, '#F4D8BE', .6), box(x - 5, 18.2, z + 3, 6.4, .6, 6.4, MARBLE, MILK, .9)]
    P += [ball(x - 5, 21.6, z + 3, 2.4, GOLD, GOLD, 1.35, seg=12, rings=7), statue(x - 5, 23.8, z + 3, 4.0, '#6FA89C', '#8FE8D4', .9), loft([[(x - 5, 26.4, z + 3 + o), (x - 2.2, 27.6, z + 3 + o), (x - 2.6, 25.4, z + 3 + o)] for o in (-.08, .08)], GOLD, GOLD, 1.6)]
    P += [statue(x - 5 + sg * 1.7, 18.8, z + 5.4, 2.6, '#5B4A3A', '#C08A54', .8) for sg in (-1, 1)]
    return P


def green_dome():
    """San Simeon Piccolo: a small round church under a towering copper dome."""
    P = [cyl(0, 0, -8, 12.0, 15.0, PALE, FLOOD, .42, seg=16), cyl(0, 14.6, -8, 12.6, .9, MARBLE, MILK, .9, seg=16)]
    P += [box(0, i * .75, 12.6 - i * .75, 15.5, .75, 8.5 - i * .4, ISTRIA, FLOOD, .42) for i in range(4)]
    P += [box(0, 3, 4.5, 14.5, 10.6, 5, PALE, FLOOD, .5)] + [cyl(u, 3, 9.4, .66, 9.6, MARBLE, MILK, .9, seg=8) for u in (-6.2, -3.8, 3.8, 6.2, -1.7, 1.7)]
    w = Wall(0, 0, 7.0, 0)
    P += [w.box(0, 12.6, 15.2, 1.2, 3.8, MARBLE, MILK, .88), w.pane([(-7.8, 0), (7.8, 0), (0, 3.6)], 0, 13.8, 3.6, MARBLE, MILK, .78), w.pane([(-5.6, .5), (5.6, .5), (0, 3.0)], 0, 13.8, .12, '#C98A4A', GOLD, .8, n=3.6), w.pane(round_top(2.8, 6.8), 0, 3, .1, '#5A2E1C', '#FFB66E', 1.4)]
    P += [ring(box(0, 6.5, .05, 1.5, 4.0, .14, DARK, WARM, 1.1), 14, 11.95, 0, -8)]
    P.append(lathe(0, 15.5, -8, [[12.4, 0], [12.6, 3.0], [12.2, 8.0], [10.8, 13.4], [8.2, 18.0], [4.6, 21.2], [2.2, 22.2], [2.2, 22.8]], '#3E8C88', '#3FB8AC', .52, seg=18))
    P.append(ring(beam((0, 15.7, .15), (0, 24.0, -.15), .28, '#6FD6CA', '#7FF0E0', .85), 9, 12.55, 0, -8))
    P += [cyl(0, 38, -8, 1.9, 5.0, MARBLE, MILK, .85, seg=8), ring(box(0, 38.6, .02, .7, 3.0, .1, DARK, '#FFBE80', 1.6), 8, 1.85, 0, -8), lathe(0, 43, -8, [[2.2, 0], [2.0, 1.4], [.7, 2.6], [.2, 3.6]], '#3E8C88', '#3FB8AC', .7, seg=8), statue(0, 46.4, -8, 2.8, GOLD, GOLD, 1.5)]
    return P


def baroque_front():
    """The pale two-storey church front beside the station."""
    w = Wall(0, 0, 0, 0)
    P = [w.box(0, 0, 22, 12, 1.2, MARBLE, '#F4D8BE', .5), w.box(0, 12, 15, 9.5, 1.2, MARBLE, '#F4D8BE', .5), w.pane([(-8.2, 0), (8.2, 0), (0, 4.6)], 0, 21.6, 1.6, MARBLE, MILK, .85), w.box(0, 11.6, 23, .8, 2.0, MARBLE, MILK, .95), w.box(0, 21.0, 16, .7, 2.0, MARBLE, MILK, .95)]
    P += [w.box(u, 0, .8, 11.6, .7, MARBLE, MILK, .85, n=1.2) for u in (-10.2, -7.6, -5, -3.2, 3.2, 5, 7.6, 10.2)] + [w.box(u, 12.4, .7, 8.6, .7, MARBLE, MILK, .85, n=1.2) for u in (-6.8, -4.6, -2.8, 2.8, 4.6, 6.8)]
    P += [w.pane(round_top(3.4, 8.0), 0, 0, .1, '#5A2E1C', '#FFB66E', 1.4, n=1.2), w.pane(round_top(2.8, 6.2), 0, 13.2, .1, '#5A2E1C', '#FFB66E', 1.3, n=1.2)] + [w.pane(round_top(1.5, 3.6), sg * 6.3, 3.4, .1, DARK, WARM, 1.0, n=1.2) for sg in (-1, 1)]
    P += [statue(x, y, .8, 2.6, MARBLE, MILK, 1.0) for x, y in ((0, 26.0), (-7.6, 21.8), (7.6, 21.8), (-10.4, 12.4), (10.4, 12.4))]
    return P


def domed_church():
    """San Geremia: white cross with a pale dome and an old brick tower."""
    P = [box(0, 0, 0, 40, 15, 15, PALE, FLOOD, .4), box(0, 0, 0, 15, 15, 40, PALE, FLOOD, .4), gable(0, 15, 0, 15.5, 4.5, 40, TILE, '#C25F38', .3), gable(0, 15, 0, 15.5, 4.5, 40, TILE, '#C25F38', .3, yaw=90)]
    P += [cyl(0, 17, 0, 7.6, 6.0, PALE, FLOOD, .55, seg=14), ring(box(0, 18.4, .02, 1.3, 3.4, .12, DARK, '#FFBE80', 1.4), 10, 7.55), lathe(0, 23, 0, [[8.2, 0], [8.0, 2.8], [6.4, 6.2], [3.6, 8.6], [1.3, 9.4], [1.3, 12.0], [0, 14.5]], '#C9D2DE', '#C4D8F4', .55, seg=16)]
    for a in (0, 90, 180, 270):
        w = Wall(20 * math.sin(math.radians(a)), 0, 20 * math.cos(math.radians(a)), a)
        P += [w.pane([(-7.6, 0), (7.6, 0), (0, 4.6)], 0, 15, .8, MARBLE, MILK, .8), w.pane(round_top(3.0, 7.0), 0, 0, .1, '#5A2E1C', WARM, 1.2, n=.1)]
    P += [box(-14, 0, -14, 6, 30, 6, BRICK, '#D0633E', .46), box(-14, 24, -14, 6.3, 4, 6.3, '#5A2E1C', '#FFB56B', .9), box(-14, 30, -14, 6.8, .7, 6.8, MARBLE, MILK, .9), cyl(-14, 30.7, -14, 3.6, 7, TILE, '#C25F38', .4, top=.1, seg=8)]
    return P


def brick_tower(h=34.0, spire='#4B8C88'):
    """Any parish bell tower, a little out of plumb as they all are."""
    P = [box(0, 0, 0, 6, h, 6, BRICK, '#D0633E', .46)] + [box(sx * 2.8, 1, sz * 2.8, .6, h - 2, .6, BRICK, '#F0885A', .66) for sx in (-1, 1) for sz in (-1, 1)]
    P += [box(0, h, 0, 6.8, .6, 6.8, MARBLE, MILK, .95), box(0, h + .6, 0, 5.8, 5.4, 5.8, PALE, FLOOD, .6), box(0, h + 6.0, 0, 6.8, .6, 6.8, MARBLE, MILK, .95), cyl(0, h + 6.6, 0, 3.6, 9.5, spire, '#4FC4B4', .55, top=.15, seg=8)]
    for a in (0, 90, 180, 270):
        w = Wall(2.9 * math.sin(math.radians(a)), h + 1.2, 2.9 * math.cos(math.radians(a)), a)
        P += [w.pane(round_top(1.5, 4.0), u, 0, .1, '#5A2E1C', '#FFB56B', 1.45) for u in (-1.25, 1.25)]
    P.append(ball(0, h + 16.4, 0, .4, GOLD, GOLD, 1.8, seg=5, rings=3))
    return P

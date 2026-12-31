"""Mexico City: the parade. Giant festive skeleton puppets, alebrije dream
animals, the feathered serpent, flower boats. All free designs; every figure
faces +z."""
import math
import random

from mx_kit import *  # noqa: F401,F403

BN = dict(color=BONE, e='#F0C9B4', g=.72)


def bone(a, b, t):
    """A cartoon bone: shaft and a knob at the far joint."""
    return [beam(a, b, t, BONE, '#F0C9B4', .72), ball(*b, t * .95, BONE, '#F0C9B4', .75, seg=5, rings=3)]


def band(x, y, z, r, h, col, g=1.7, seg=12):
    """Bright hoop round a leg, a skirt or a hat."""
    return cyl(x, y - h / 2, z, r, h, col, col, g, seg=seg)


def hand(x, y, z, e, up=1):
    o = []
    for k in (-1, 0, 1):
        o.append(beam((x, y, z), (x + k * .28 + e * .1, y + up * .78, z + .1), .14, BONE, '#F0C9B4', .8))
    return o


def ribs(y, w=1.0):
    """Painted ribs on a costume front."""
    o = [box(0, y, .86 * w, .22, 1.7 * w, .16, BONE, BONE, .95)]
    for i in range(3):
        for e in (-1, 1):
            o.append(beam((0, y + .25 + .5 * i * w, .95 * w), (e * (.62 + .1 * i) * w, y + .42 + .5 * i * w, .62 * w), .15, BONE, BONE, .95))
    return o


def catrina(c1=MAGENTA, c2=VIOLET, c3=MARI, up=1):
    """The elegant lady: tiered gown, feather boa, a hat like a garden. ~16 m."""
    o = []
    prof = [(3.9, 0), (3.5, 1.9), (2.9, 3.4), (2.2, 4.9), (1.45, 6.3), (.86, 7.4)]
    cols = [c1, c2, c1, c2, c1]
    for i, ((r0, y0), (r1, y1)) in enumerate(zip(prof, prof[1:])):
        o.append(lathe(0, y0, 0, [[r0 * 1.04, 0], [r1 * 1.0, y1 - y0 + .1]], cols[i], cols[i], .5, seg=14))
        o.append(band(0, y0 + .16, 0, r0 * 1.07, .24, c3 if i % 2 else GOLD, 1.7, 14))
    # marigold bouquet pattern down the front
    for i, (u, y) in enumerate(((0, 1.1), (-1.3, 2.4), (1.2, 2.7), (0, 3.9), (-.7, 5.2), (.6, 5.7))):
        r = float(3.9 - .41 * y)
        o.append(ball(u, y, math.sqrt(max(.1, r * r - u * u)) + .05, .42, (MARI, TURQ, LIME)[i % 3], (MARI, TURQ, LIME)[i % 3], 1.6, seg=5, rings=3))
    o += [lathe(0, 7.3, 0, [[.84, 0], [1.0, .9], [1.3, 1.9], [.9, 2.6], [.42, 2.9]], c2, c2, .5, seg=10)] + ribs(7.7)
    # puff sleeves and arms: one lifts a lantern, one holds the skirt
    for e in (-1, 1):
        o.append(ball(e * 1.45, 9.6, 0, (.95, .85, .85), c1, c1, .62, seg=7, rings=4))
    a, b, d = (up * 1.9, 9.8, .2), (up * 3.7, 10.9, .7), (up * 4.1, 13.4, 1.0)
    o += bone(a, b, .42) + bone(b, d, .38) + hand(*d, up)
    o += [ball(d[0], d[1] + 1.5, d[2], .85, MARI, '#FF7A0A', 1.4, seg=8, rings=5), *[flower(d[0] + .75 * math.cos(t), d[1] + 1.4 + .75 * math.sin(t), d[2] + .3, .36, (MAGENTA, GOLD)[int(t) % 2], 1.5, 5) for t in (0, 1.3, 2.5, 3.8, 5)]]
    a, b, d = (-up * 1.9, 9.6, .2), (-up * 3.3, 8.0, .6), (-up * 2.8, 5.7, 1.9)
    o += bone(a, b, .42) + bone(b, d, .38) + hand(*d, -up, -1)
    # boa of marigolds
    pts = [(-1.3, 8.2, 1.1), (-1.5, 9.3, 1.0), (-.8, 10.2, .7), (.8, 10.2, .7), (1.5, 9.3, 1.0), (1.4, 7.9, 1.2), (1.2, 6.2, 1.5)]
    o += [beam(p, q, .55, MARI, '#FF7A0A' if i % 2 else MARI, 1.2) for i, (p, q) in enumerate(zip(pts, pts[1:]))]
    o += [cyl(0, 10.1, 0, .28, .8, BONE, '#F0C9B4', .7, seg=6)] + skull(0, 12.1, 0, 1.45, c1, TURQ, c3, 1)
    # hat: broad tilted brim, crown, flowers, three plumes
    hat = [lathe(0, 13.25, 0, [[1.5, 0], [3.2, -.15], [3.55, .12], [3.2, .3], [1.45, .42]], c2, c2, .62, seg=16), lathe(0, 13.5, 0, [[1.4, 0], [1.25, 1.1], [.2, 1.5]], c1, c1, .6, seg=12), band(0, 13.38, 0, 3.6, .16, GOLD, 1.8, 16)]
    for i in range(7):
        t = math.radians(20 + 23 * i)
        hat.append(flower(1.75 * math.cos(t), 14.0 + (.35 if i % 2 else 0), 1.75 * math.sin(t), .56, (MARI, MAGENTA, MARI, GOLD)[i % 4], 1.35, 5))
    o += hat
    for k, (x, tilt, L) in enumerate(((-.9, -30, 4.2), (0, 8, 5.0), (.9, 38, 4.4))):
        o += plume(x, 14.4, -.3, L, 1.2, 50 * (1 if x >= 0 else -1), [c3, c1, TURQ][k:] + [GOLD], tilt)
    return o


def charro(c1='#2B2F8F', c2=TURQ, c3=GOLD, up=1):
    """The musician: short jacket, silver buttons, a wide hat and a guitar."""
    o = []
    for e in (-1, 1):
        o += [cyl(e * .95, .5, 0, .72, 6.6, c1, c1, .72, top=.62, seg=8), ball(e * .95, .4, .35, (.7, .5, 1.1), INK, c2, .4, seg=8, rings=4), rep(box(e * 1.5, 1.1, .35, .22, .26, .3, c3, c3, 2.0), 5, 0, 1.2, 0),
              band(e * .95, .7, 0, .8, .2, c3, 1.7, 8)]
    o += [box(0, 6.8, 0, 2.7, .7, 1.7, MAGENTA, MAGENTA, 1.0), lathe(0, 7.3, 0, [[1.05, 0], [1.25, 1.2], [1.6, 2.6], [1.0, 3.2], [.42, 3.5]], c1, c1, .72, seg=10, stretch=[1.1, .8])] + move(ribs(8.0, 1.05), 0, 0, .08)
    for e in (-1, 1):
        o += [ball(e * 1.75, 10.0, 0, (.7, .55, .7), c3, c3, 1.0, seg=8, rings=4), beam((e * .55, 7.4, 1.0), (e * .9, 10.0, 1.05), .16, c3, c3, 1.7)]
        # bow tie
        o.append(ribbon([((e * .06, 10.35, 1.05), (e * .06, 10.6, 1.05)), ((e * .95, 9.95, 1.15), (e * .95, 11.0, 1.15))], RED, RED, 1.4))
    # guitar slung across
    g = [ball(-.2, 0, 0, (1.35, 1.35, .42), '#E8862E', '#FF9A3C', .9, seg=12, rings=5), ball(1.35, .5, 0, (1.0, 1.0, .38), '#E8862E', '#FF9A3C', .9, seg=10, rings=5), ball(.55, .22, .33, (.5, .5, .1), INK, seg=8, rings=4),
         beam((1.9, .7, .15), (5.2, 1.95, .15), .42, '#8A4A22', '#FF9A3C', .5), beam((5.1, 1.9, .15), (5.9, 2.2, .15), .7, '#8A4A22', MARI, .9), beam((-1.0, -.3, .45), (5.2, 1.98, .42), .07, WHITE, WHITE, 1.4)]
    g += [torus(-.2, 0, .1, 1.36, .1, c2, c2, 1.9, seg=14, sides=3)]
    o += [dict(p, pos=[p['pos'][0], round(p['pos'][1] + 7.7, 3), round(p['pos'][2] + 1.75, 3)]) if 'pos' in p else dict(p, **{'from': R3((p['from'][0], p['from'][1] + 7.7, p['from'][2] + 1.75)), 'to': R3((p['to'][0], p['to'][1] + 7.7, p['to'][2] + 1.75))}) for p in g]
    o += bone((-1.8, 9.8, .1), (-3.0, 8.4, .6), .42) + bone((-3.0, 8.4, .6), (-.6, 7.7, 2.3), .38) + hand(-.5, 7.7, 2.4, 1, -1)
    o += bone((1.8, 9.8, .1), (3.3, 8.2, .5), .42) + bone((3.3, 8.2, .5), (3.6, 9.2, 1.9), .38) + hand(3.6, 9.3, 2.0, 1)
    o += [cyl(0, 10.6, 0, .28, .8, BONE, '#F0C9B4', .7, seg=6)] + skull(0, 12.5, 0, 1.45, c2, MAGENTA, c3, 1)
    o.append(ribbon([((-.62, 11.95, 1.52), (-.7, 11.78, 1.5)), ((0, 12.12, 1.62), (0, 11.86, 1.62)), ((.62, 11.95, 1.52), (.7, 11.78, 1.5))], INK))   # moustache
    # sombrero with an upturned rim
    o += [lathe(0, 13.6, 0, [[1.4, .1], [3.0, -.1], [4.1, .55], [4.3, 1.15], [4.0, .85], [2.9, .25], [1.3, .45]], c1, c1, .72, seg=18), lathe(0, 13.8, 0, [[1.4, 0], [1.15, 1.6], [.7, 2.5], [.15, 2.8]], c1, c1, .72, seg=12),
          torus(0, 14.75, 0, 4.3, .13, c3, c3, 1.9, axis='y', seg=18, sides=3), band(0, 14.3, 0, 1.46, .4, MAGENTA, 1.6, 12), *[box(3.55 * math.cos(t), 13.92, 3.55 * math.sin(t), .4, .4, .4, c2, c2, 1.9) for t in (.2, .8, 1.3, 1.85, 2.35, 2.95)]]
    return o


def dancer(cols=(MARI, MAGENTA, TURQ, WHITE, VIOLET), up=1):
    """Folk dancer: both arms open a skirt of ribbons like a great shell."""
    o = []
    cy, R = 7.0, 7.0
    bands = [(.95, .80), (.80, .66), (.66, .52), (.52, .36), (.36, .12)]
    for e in (-1, 1):
        A = [math.radians(-52 + 104 * i / 8) for i in range(9)]
        q = lambda r, i: (e * r * R * math.cos(A[i]), cy + r * R * math.sin(A[i]) * .92, -.2 + (.38 if i % 2 else -.2) * r)
        for (r1, r0), c in zip(bands, cols):
            o.append(ribbon([(q(r0, i), q(r1, i)) for i in range(9)], c, c, .95))
        o.append(ribbon([(q(.945, i), q(.985, i)) for i in range(9)], WHITE, WHITE, 1.7))
        o += bone((e * 1.2, 9.4, .3), (e * 3.4, 10.6, .7), .4) + bone((e * 3.4, 10.6, .7), (e * 4.6, 12.0, .5), .36) + hand(e * 4.6, 12.1, .5, e)
    o += [lathe(0, 0, 0, [[3.0, 0], [2.4, 3.0], [1.2, 5.6], [.78, 7.0]], cols[1], cols[1], .55, seg=12), band(0, .3, 0, 3.05, .3, WHITE, 1.6), band(0, 2.0, 0, 2.68, .3, cols[0], 1.7),
          lathe(0, 6.9, 0, [[.78, 0], [.95, .9], [1.25, 2.0], [.8, 2.8], [.4, 3.0]], WHITE, '#FFD9E8', .7, seg=10)] + ribs(7.2) + [cyl(0, 9.8, 0, .28, .8, BONE, '#F0C9B4', .7, seg=6)] + skull(0, 11.7, 0, 1.45, cols[1], cols[2], cols[0], 1)
    # braids with ribbons and a crown of flowers
    for e in (-1, 1):
        o += poly([(e * 1.35, 12.0, .1), (e * 1.75, 10.6, .5), (e * 1.5, 9.2, .9)], .5, INK, cols[2], .35) + [ball(e * 1.5, 9.1, .9, .4, cols[1], cols[1], 1.6, seg=6, rings=4)]
    for i in range(8):
        t = math.radians(8 + 164 * i / 7)
        o.append(flower(1.55 * math.cos(t), 12.5 + 1.35 * math.sin(t), .35, .62, (MARI, MAGENTA, GOLD, MARI)[i % 4], 1.3, 5))
    return o


# ================================================================= alebrijes
def dots(pts, cols, g=1.7, seg=5):
    """Painted dots: (x, y, z, r)."""
    return [ball(x, y, z, r, cols[i % len(cols)], cols[i % len(cols)], g, seg=seg, rings=2) for i, (x, y, z, r) in enumerate(pts)]


def jaguar_gate(c1='#D81E86', c2='#7A2BD8', c3=TURQ):
    """A winged jaguar as tall as a house stands astride the avenue; the
    runner passes under its belly. +z is its face, length along z."""
    o, W = [], 9.4
    E = dict(e=c1, g=.62)
    # body: three overlapping barrels, belly at y = 9.6
    o += [ball(0, 13.6, 5.6, (8.8, 4.2, 6.6), c1, c1, .62, seg=14, rings=7, smooth=True), ball(0, 13.4, -1, (8.0, 3.9, 6.6), mix(c1, c2, .5), mix(c1, c2, .5), .62, seg=14, rings=7, smooth=True),
          ball(0, 13.9, -7.2, (8.8, 4.5, 5.6), c2, c2, .62, seg=14, rings=7, smooth=True)]
    for z, c in ((6.6, c1), (-8.2, c2)):
        for e in (-1, 1):
            o += [ball(e * W, 11.6, z, (2.2, 3.6, 2.7), c, c, .62, seg=10, rings=6, smooth=True), cyl(e * W, 1.6, z, 1.45, 8.8, c, c, .6, top=1.9, seg=10), ball(e * W, 1.0, z + .9, (1.9, 1.3, 2.4), mix(c, WHITE, .25), c, .8, seg=10, rings=5)]
            o += [band(e * W, y, z, r + .12, .36, col, 1.8, 10) for y, r, col in ((3.2, 1.55, LIME), (4.9, 1.65, MARI), (6.6, 1.75, c3), (8.3, 1.85, LIME))]
            o += [ball(e * W + k * .9, .9, z + 2.9, (.32, .4, .7), WHITE, WHITE, 1.4, seg=5, rings=3) for k in (-1, 0, 1)]
    # rosettes along flanks, chest and belly
    rng = random.Random(4)
    pts = []
    for z in (-10.4, -7.6, -4.8, -2, .8, 3.6, 6.4, 9.2):
        for e in (-1, 1):
            for a in (-28, 4, 36):
                a2 = math.radians(a + rng.uniform(-6, 6))
                pts.append((e * 8.75 * math.cos(a2) * (1 - (abs(z) / 15) ** 3), 13.6 + 4.2 * math.sin(a2), z, .52 + .2 * rng.random()))
    o += dots(pts, [LIME, MARI, c3, GOLD, ROSE])
    for z in (-9, -5, -1, 3, 7):     # stripes over the belly, seen from below
        o += poly([(x, 9.55 + .035 * x * x - .1, z) for x in (-6.0, -2.0, 2.0, 6.0)], .34, c3 if z % 4 else MARI, c3 if z % 4 else MARI, 1.6)
    # head
    y, z = 17.6, 13.6
    o += [ball(0, 15.6, 9.6, (4.6, 4.4, 4.2), c1, c1, .62, seg=12, rings=6, smooth=True), ball(0, y, z, (4.6, 4.0, 3.9), c1, c1, .66, seg=16, rings=9, smooth=True), ball(0, y - 1.5, z + 3.1, (2.7, 1.9, 2.1), mix(c1, WHITE, .35), ROSE, .8, seg=12, rings=6, smooth=True),
          ball(0, y - .5, z + 5.1, (.85, .55, .5), TURQ, TURQ, 1.5, seg=8, rings=4), box(0, y - 3.7, z + 2.9, 3.4, .9, 2.4, INK, RED, .5), ribbon([((-.7, y - 3.1, z + 4.4), (.7, y - 3.1, z + 4.4)), ((-.8, y - 4.6, z + 5.2), (.8, y - 4.6, z + 5.2)), ((0, y - 5.6, z + 5.0), (0, y - 5.6, z + 5.0))], RED, RED, 1.5)]
    for e in (-1, 1):
        o += [ball(e * 1.9, y + .9, z + 3.3, (1.15, 1.25, .6), WHITE, GOLD, 1.7, seg=10, rings=6), ball(e * 1.8, y + .85, z + 3.85, (.42, .85, .3), INK, seg=7, rings=4), torus(e * 1.9, y + .9, z + 3.45, 1.3, .2, c3, c3, 1.9, seg=12, sides=3),
              cyl(e * 1.25, y - 4.3, z + 4.2, .3, 1.2, WHITE, WHITE, 1.4, seg=5), lathe(e * 3.3, y + 2.6, z - .3, [[1.5, 0], [1.0, 1.7], [.05, 3.0]], c2, c2, .7, seg=8, rot=[0, 0, -e * 20]), lathe(e * 3.2, y + 2.8, z + .3, [[.9, 0], [.6, 1.3], [.05, 2.2]], ROSE, ROSE, 1.3, seg=6, rot=[0, 0, -e * 20])]
        o += [beam((e * 1.6, y - 1.2, z + 4.4), (e * 5.8, y - .4 + .9 * k, z + 4.6), .13, LIME, LIME, 1.8) for k in (-1, 0, 1)]
        # curling horns
        o.append(tube([(e * (1.5 + 2.6 * math.sin(t)), y + 3.4 + 1.9 * (1 - math.cos(t)) + t * .4, z - .6 - .4 * t) for t in (0, .5, 1.0, 1.5, 2.1, 2.7)], [.62, .56, .48, .4, .28, .1], GOLD, GOLD, 1.1, sides=6))
    o += dots([(0, y + 2.9, z + 2.6, .55), (-1.1, y + 2.9, z + 2.3, .38), (1.1, y + 2.9, z + 2.3, .38), (-3.5, y - .4, z + 2.3, .45), (3.5, y - .4, z + 2.3, .45), (-4.0, y + .8, z + 1.2, .4), (4.0, y + .8, z + 1.2, .4)], [LIME, MARI, MARI, c3, c3, GOLD, GOLD])
    # wings: rainbow feathers in two rows
    for e in (-1, 1):
        for row, (n, L0, w) in enumerate(((9, 15.5, 2.0), (7, 8.6, 1.8))):
            for i in range(n):
                t = i / (n - 1)
                a = math.radians(74 - 78 * t)
                L = L0 * (1 - .42 * t)
                x0, y0, z0 = e * (5.6 + 2.6 * t), 16.9 - .9 * t, -1.5 - 5.5 * t + .5 * row
                rows = []
                for k in range(5):
                    u = k / 4
                    b = a - .38 * u * u
                    px, py, pz = x0 + e * math.cos(b) * L * u, y0 + math.sin(b) * L * u, z0 - 2.2 * u
                    ww = w * (.4 + 1.5 * u * (1.2 - u)) if k < 4 else .05
                    rows.append(((px - e * math.sin(b) * ww / 2, py + math.cos(b) * ww / 2, pz), (px + e * math.sin(b) * ww / 2, py - math.cos(b) * ww / 2, pz)))
                c = ramp([MARI, MAGENTA, VIOLET, TURQ, LIME] if not row else [GOLD, LIME, TURQ, MAGENTA], t)
                o += [ribbon(rows[:3], mix(c, WHITE, .12), c, .85), ribbon(rows[2:], c, c, 1.35)]
    # tail
    T = [(0, 14.5, -12), (1.2, 16.2, -15), (3.0, 19.2, -16.6), (3.6, 22.6, -16.0), (1.6, 25.0, -15.2), (-.8, 24.2, -15), (-1.0, 22.4, -15)]
    o += [tube(T[k:k + 2], [1.3 - .15 * k, 1.15 - .15 * k], (c2, LIME, c1, MARI, c3, MAGENTA)[k], (c2, LIME, c1, MARI, c3, MAGENTA)[k], (.62, 1.1, .62, 1.0, 1.0, .9)[k], sides=7) for k in range(6)]
    return o


def axolotl(c1='#FF6FB0', c2=MAGENTA, c3=TURQ):
    """The city's own water creature with a crown of feather gills, half out
    of the lake. Faces +z, 24 m long."""
    o = [ball(0, 1.6, 0, (3.9, 3.4, 9.5), c1, c1, .7, seg=14, rings=8, smooth=True), ball(0, 4.2, 9.2, (5.4, 3.7, 4.6), c1, c1, .74, seg=16, rings=9, smooth=True)]
    for e in (-1, 1):
        o += [ball(e * 3.3, 5.6, 12.1, (.85, .95, .6), INK, seg=9, rings=5), ball(e * 3.1, 5.95, 12.6, .28, WHITE, WHITE, 2.6, seg=5, rings=3), torus(e * 3.3, 5.6, 12.15, 1.05, .16, c3, c3, 1.8, seg=11, sides=3),
              ball(e * 4.0, 3.7, 12.0, (.8, .5, .4), RED, ROSE, 1.3, seg=7, rings=4), ball(e * 3.9, .6, 4.4, (1.9, .9, 1.0), c1, c1, .8, seg=8, rings=5), *[beam((e * 5.2, .8, 4.4), (e * 6.9, .6 + .5 * k, 4.6 + 1.1 * k), .4, c2, c2, 1.1) for k in (-1, 0, 1)]]
        for k, (a, L) in enumerate(((62, 7.6), (28, 8.2), (-4, 6.8))):       # gills
            A = math.radians(a)
            base = (e * 4.2, 5.4 + 1.1 * math.sin(A), 7.6)
            tip = (e * (4.2 + L * math.cos(A)), 5.4 + L * math.sin(A), 5.6)
            m = (e * (4.2 + .55 * L * math.cos(A)), 5.9 + .62 * L * math.sin(A), 6.6)
            o += [tube([base, m, tip], [.62, .5, .12], c2, c2, 1.0, sides=6)]
            for i in range(6):
                t = .22 + .13 * i
                p = [base[j] + (tip[j] - base[j]) * t for j in range(3)]
                n = (-math.sin(A) * e, math.cos(A))
                for s in (-1, 1):
                    f = 1.7 * (1 - .5 * t)
                    q = (p[0] + s * n[0] * f + e * math.cos(A) * .9, p[1] + s * n[1] * f + math.sin(A) * .9, p[2])
                    o.append(ribbon([((p[0], p[1] - .22, p[2]), (p[0], p[1] + .22, p[2])), (q, q)], ROSE if i % 2 else MARI, ROSE if i % 2 else MARI, 1.5))
    o += poly([(x, 3.3 + .045 * x * x, 13.75 - .055 * x * x) for x in (-3.4, -1.7, 0, 1.7, 3.4)], .22, INK)
    o += dots([(-2.2, 7.3, 9.6, .55), (0, 7.8, 9.4, .7), (2.2, 7.3, 9.6, .55), (-1.2, 7.4, 11.2, .4), (1.2, 7.4, 11.2, .4)] + [(e * 2.7, 3.7, z, .5) for z in (-5, -2, 1, 4) for e in (-1, 1)], [c3, MARI, c3, LIME, LIME])
    # tail fin and its back frill
    F = [(0, 4.6, 4, 1.2), (0, 4.9, 0, 1.6), (0, 4.4, -4, 2.2), (0, 3.4, -8, 3.4), (0, 3.2, -12, 4.2), (0, 3.0, -15.5, 3.0), (0, 3.2, -18, .1)]
    o.append(ribbon([((x, y - .6, z), (x + .3, y + h, z)) for x, y, z, h in F], c2, c2, 1.0))
    o.append(tube([(0, 1.6, -7), (0, 2.0, -12), (0, 3.1, -17.5)], [2.2, 1.2, .1], c1, c1, .7, sides=7))
    return o


def colibri(c1=TURQ, c2=MAGENTA, c3=MARI, flap=.5):
    """Hummingbird lantern hovering with spread wings, 13 m across; beak to +z."""
    o = [ball(0, 0, 0, (1.35, 1.5, 3.0), c1, c1, .7, seg=10, rings=6, smooth=True), ball(0, 1.3, 2.9, 1.15, c1, c1, .8, seg=10, rings=6, smooth=True), ball(0, .5, 2.7, (.95, 1.0, 1.0), c2, c2, 1.2, seg=8, rings=5),
         cyl(0, 1.3, 3.9, .17, 3.6, GOLD, GOLD, 1.4, top=.04, seg=5, rot=[84, 0, 0]), torus(0, 0, -.8, 1.42, .16, c3, c3, 1.7, seg=10, sides=3), torus(0, 0, .6, 1.46, .16, LIME, LIME, 1.7, seg=10, sides=3)]
    for e in (-1, 1):
        o += [ball(e * .85, 1.65, 3.5, .3, WHITE, WHITE, 2.0, seg=6, rings=4), ball(e * .98, 1.65, 3.7, .17, INK, seg=5, rings=3)]
        for i in range(6):
            a = flap + .16 * i
            L = 6.4 - .55 * i
            z1 = .9 - 1.35 * i
            p, q = (e * 1.0, .9, .9 - .3 * i), (e * L * math.cos(a), .9 + L * math.sin(a), z1)
            m = [p[j] + (q[j] - p[j]) * .6 for j in range(3)]
            c = ramp([c1, VIOLET, c2, c3], i / 5)
            o.append(ribbon([((p[0], p[1], p[2] + .3), (p[0], p[1], p[2] - .3)), ((m[0], m[1], m[2] + .75), (m[0], m[1], m[2] - .75)), (q, q)], c, c, 1.15))
    for i in range(-2, 3):
        c = (c2, VIOLET, c3, VIOLET, c2)[i + 2]
        o.append(ribbon([((i * .3 - .25, -.1, -2.6), (i * .3 + .25, -.1, -2.6)), ((i * 1.2 - .5, -1.4 - .2 * abs(i), -5.4), (i * 1.2 + .5, -1.4 - .2 * abs(i), -5.4)), ((i * 1.6, -2.0, -6.4), (i * 1.6, -2.0, -6.4))], c, c, 1.2))
    return o


def owl(c1=VIOLET, c2=TURQ, c3=MARI):
    """Round owl lantern with fan ears, 9 m tall, sitting on a flower drum."""
    o = [cyl(0, 0, 0, 3.0, 1.8, MAGENTA, MAGENTA, .8, seg=14), torus(0, 1.8, 0, 3.0, .24, MARI, MARI, 1.6, axis='y', seg=14, sides=3), rep(ball(0, .9, 3.0, .4, LIME, LIME, 1.6, seg=6, rings=3), 1),
         ball(0, 5.2, 0, (3.1, 3.7, 2.7), c1, c1, .66, seg=14, rings=8, smooth=True)]
    for e in (-1, 1):
        o += [cyl(e * 1.25, 6.9, 1.6, 1.45, .7, c2, c2, 1.1, seg=12, rot=[72, 0, 0]), ball(e * 1.25, 7.15, 2.5, (.85, .85, .4), WHITE, GOLD, 1.8, seg=9, rings=5), ball(e * 1.25, 7.15, 2.85, .42, INK, seg=7, rings=4)]
        o += [ribbon([((e * 1.0, 8.0, .5), (e * 1.8, 7.8, .5)), ((e * (1.8 + .9 * k), 10.6 - .7 * k, .2), (e * (2.6 + .9 * k), 10.0 - .7 * k, .2)), ((e * (2.6 + 1.0 * k), 11.4 - .9 * k, 0), (e * (2.6 + 1.0 * k), 11.4 - .9 * k, 0))], (c3, MAGENTA, c2)[k], (c3, MAGENTA, c2)[k], 1.3) for k in range(3)]
        o += [ribbon([((e * 2.7, 7.0 - 1.1 * k, .6), (e * 2.8, 6.2 - 1.1 * k, .6)), ((e * (5.2 - .4 * k), 6.0 - 1.2 * k, -.4), (e * (4.9 - .4 * k), 5.0 - 1.2 * k, -.4))], (LIME, c3, c2, MAGENTA)[k], (LIME, c3, c2, MAGENTA)[k], 1.15) for k in range(4)]
    o += [lathe(0, 6.0, 2.9, [[.5, .5], [.32, 0], [.02, -.7]], GOLD, GOLD, 1.5, seg=5)]
    o += dots([(x, 5.4 - 1.1 * r, 2.75 - .1 * x * x - .12 * r * r, .36) for r in range(3) for x in ((-1.5, -.5, .5, 1.5) if r != 1 else (-1, 0, 1))], [c3, LIME, ROSE, c2])
    return o


# ======================================================== the feathered serpent
def serpent(at, y0, s0, hops=3, stride=74.0):
    """Leaps over the causeway in great arches. World frame: at(s, lat)."""
    o, side = [], -1
    cols = [TURQ, '#16A08C', TURQ, '#2F7BFF', TURQ, '#16A08C']
    for h in range(hops):
        P = []
        n = 14
        for i in range(n + 1):
            t = i / n
            u = math.cos(math.pi * t)                       # from one bank to the other
            lat = side * u * 17.0
            y = -2.5 + (y0 + 16.5) * math.sin(math.pi * t) ** .62
            x, z = at(s0 + stride * h + 26 * (t - .5), lat)
            P.append((x, y, z))
        for i in range(n):
            c = cols[(i + h) % len(cols)]
            o.append(tube([P[i], P[i + 1]], 1.75, c, c, .72, sides=8, caps=False))
            if i % 2 == 0 and i:
                a, b = P[i], P[i + 1]
                d = [(b[j] - a[j]) for j in range(3)]
                m = math.sqrt(sum(v * v for v in d))
                f = [a[j] + d[j] / m * .55 for j in range(3)]
                o.append(tube([a, f], 1.95, (MARI, MAGENTA, LIME)[(i // 2) % 3], (MARI, MAGENTA, LIME)[(i // 2) % 3], 1.35, sides=8, caps=False))
        # feather crest on the outside of the bow
        c0 = P[n // 2]
        for i in range(1, n):
            a, b = P[i], P[i + 1] if i < n else P[i]
            v = [(P[i][j] - P[n // 2][j]) * .5 for j in range(3)]
            v[1] = P[i][1] - (y0 - 2)
            m = math.sqrt(sum(q * q for q in v)) or 1
            v = [q / m for q in v]
            L = 4.4
            c = ramp([MAGENTA, MARI, LIME, MARI, MAGENTA], i / n)
            r0, r1 = [a[j] + v[j] * 1.3 for j in range(3)], [b[j] + v[j] * 1.3 for j in range(3)]
            tip = [(a[j] * .35 + b[j] * .65) + v[j] * L for j in range(3)]
            o.append(ribbon([(r0, r1), (tip, tip)], c, c, 1.35))
        side = -side
    return o


def serpent_head(c1=TURQ, ruff=True):
    """Head that rises beside the causeway, jaws open towards +z; 15 m tall."""
    o = [tube([(0, -2, -5), (0, 4, -5.5), (0, 9, -3.6), (0, 11.5, 0)], [1.8, 1.9, 2.0, 2.3], c1, c1, .72, sides=9)]
    o += [torus(0, y, z, 2.0, .3, c, c, 1.4, axis='y', seg=10, sides=3) for y, z, c in ((2, -5.2, MARI), (5, -5.3, MAGENTA), (8, -4.2, LIME))]
    if ruff:
        for i in range(17):
            a = math.radians(-50 + 280 * i / 16)
            L = 8.6 if i % 2 else 6.8
            c = (MARI, MAGENTA, LIME, VIOLET, GOLD)[i % 5]
            d, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
            f = lambda r, w, z: ((d[0] * r - n[0] * w, 12 + d[1] * r - n[1] * w, z), (d[0] * r + n[0] * w, 12 + d[1] * r + n[1] * w, z))
            o.append(ribbon([f(1.8, .45, .2), f(L * .65, .8, -1.2), f(L, .06, -2.2)], c, c, 1.25))
    o += [ball(0, 12.4, 1.8, (2.7, 2.2, 3.0), c1, c1, .78, seg=12, rings=7, smooth=True), box(0, 11.9, 5.2, 3.6, 1.7, 5.2, c1, c1, .78, top=.82), box(0, 13.2, 7.6, 2.7, 1.1, 1.3, c1, c1, .9, top=.7), box(0, 9.2, 4.6, 3.2, .8, 5.0, '#16A08C', c1, .7, rot=[14, 0, 0]),
          box(0, 11.5, 5.0, 3.0, .4, 4.8, RED, RED, 1.2), ribbon([((-.55, 10.0, 6), (.55, 10.0, 6)), ((-.5, 9.4, 9.4), (.5, 9.4, 9.4)), ((-.9, 8.2, 11.4), (-.3, 8.2, 11.4))], RED, RED, 1.6), ribbon([((-.1, 9.4, 9.4), (.5, 9.4, 9.4)), ((.4, 8.3, 11.3), (1.0, 8.3, 11.3))], RED, RED, 1.6)]
    for e in (-1, 1):
        o += [ball(e * 2.1, 13.6, 3.2, (.75, .95, .95), GOLD, GOLD, 1.9, seg=9, rings=5), ball(e * 2.65, 13.6, 3.6, (.3, .7, .4), INK, seg=6, rings=4), box(e * 2.0, 14.5, 3.0, 1.2, .5, 2.6, MAGENTA, MAGENTA, 1.4, rot=[-12, 0, e * 14])]
        o += [cyl(e * 1.35, 10.4, z, .1, 1.5, WHITE, WHITE, 1.5, top=.34, seg=5) for z in (3.8, 5.4, 7.0)]
        o.append(torus(e * 1.0, 13.9, 7.9, .5, .2, MARI, MARI, 1.6, seg=8, sides=3))
    return o


# =============================================================== flower boats
def trajinera(word='LUPITA', c1=MAGENTA, c2=TURQ, k=0):
    """Flat flower boat, 14 m, with a painted front arch and its name."""
    o = [box(0, .1, 0, 3.6, .85, 12.6, '#7A2A3C', c1, .5), box(0, .1, 7.0, 3.4, .7, 1.9, '#7A2A3C', c1, .5, rot=[-18, 0, 0]), box(0, .1, -7.0, 3.4, .7, 1.9, '#7A2A3C', c1, .5, rot=[18, 0, 0]), box(0, .95, 0, 3.7, .14, 13.0, c2, c2, 1.5),
         box(0, 1.0, .2, 1.2, .8, 8.2, OCHRE, WARM, .9)]
    for e in (-1, 1):
        o += [rep(box(e * 1.7, .95, -5.2, .16, 3.0, .16, LIME, LIME, 1.1), 4, 0, 0, 3.4), beam((e * 1.75, 4.0, -5.4), (e * 1.75, 4.0, 5.4), .32, MARI, '#FF7A0A', 1.3)]
        o += [rep(light(e * 1.72, 1.1, -5.9, .55, .17), 5, 0, 0, 2.9)]
    o += [ribbon([((-1.95, 3.9, z), (-1.95, 3.9, z + 2.1)) if a == 0 else ((x, y, z), (x, y, z + 2.1)) for a, (x, y) in enumerate(((-1.95, 3.9), (-1.0, 4.75), (0, 5.05), (1.0, 4.75), (1.95, 3.9)))], (c1, MARI, c2, VIOLET, LIME)[(i + k) % 5], (c1, MARI, c2, VIOLET, LIME)[(i + k) % 5], .85)
          for i, z in enumerate((-5.4, -3.2, -1.0, 1.2, 3.4))]
    # the painted front: a high round board thick with flowers
    z = 5.9
    A = [math.radians(8 + 164 * i / 9) for i in range(10)]
    o.append(ribbon([((1.95 * math.cos(a), 3.4, z), (2.5 * math.cos(a), 3.7 + 3.5 * math.sin(a), z)) for a in A], c1, c1, .8))
    o += [flower(2.55 * math.cos(a), 3.75 + 3.5 * math.sin(a), z + .1, .5, (MARI, GOLD, MARI, ROSE)[i % 4], 1.35, 5) for i, a in enumerate(A)]
    o += [torus(0, 5.7, z + .1, .75, .14, c2, c2, 1.8, seg=10, sides=3), ball(0, 5.7, z + .1, (.5, .5, .2), GOLD, GOLD, 1.8, seg=7, rings=4)]
    o += text(word, 0, 3.75, z + .2, min(1.0, 4.4 / (len(word) * .95)), WHITE, 2.2)
    return o


def chinampa(w, d, seed=0, crop=MARI):
    """Floating garden: a low island with rows of marigolds and slim willows."""
    rng = random.Random(seed)
    o = [box(0, 0, 0, w, .55, d, '#2A2018', '#6A3A2A', .3), box(0, .5, 0, w - .5, .14, d - .5, '#2E3A22', '#3A5A2A', .3)]
    n = int((w - 2.4) // 1.9)
    x0 = -(n - 1) * .95
    for i in range(n):
        c = crop if i % 4 != 3 else MAGENTA
        o.append(box(x0 + 1.9 * i, .6, 0, 1.05, .62, d - 3.4, c, '#FF6A0A' if c == MARI else c, 1.05 if i % 2 else .8, top=.7))
    for e in (-1, 1):
        for k in range(int(d // 11)):
            h = rng.uniform(5.5, 8.5)
            z = -d / 2 + 3 + k * 11 + rng.uniform(-2, 2)
            o += [ball(e * (w / 2 - .7), h * .62, z, (1.05, h * .5, 1.05), '#2F7A3C', '#3E8A3A', .5, seg=6, rings=5), light(e * (w / 2 - .3), .6, z + 2.5, .7, .18)]
    return o

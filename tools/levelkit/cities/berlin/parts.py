"""Berlin landmark models, assembled from level kit primitives.

Local frame of every model: x right, y up, z forward, origin on the ground.
All lettering, artwork and figures are invented for the game.
"""
import math

# night-time material presets -------------------------------------------------
SAND = dict(color='#CDB184', emissive='#FFB25E', glow=.34, rough=.85)
SAND_HI = dict(color='#E2C999', emissive='#FFC272', glow=.5, rough=.8)
SAND_LO = dict(color='#8F7A5E', emissive='#C77B38', glow=.14, rough=.9)
STONE = dict(color='#A8A29A', emissive='#C9A27A', glow=.14, rough=.9)
CONCRETE = dict(color='#8C96A3', emissive='#8FB4E0', glow=.12, rough=.9)
STEEL = dict(color='#66707E', emissive='#7FA8D8', glow=.1, metal=.8, rough=.4)
DARK = dict(color='#20242E', rough=.7)
COPPER = dict(color='#4FA48F', emissive='#46E8C4', glow=.34, rough=.6)
COPPER_LO = dict(color='#3B7F70', emissive='#2FB79A', glow=.24, rough=.7)
GOLD = dict(color='#E8B23C', emissive='#FFC63A', glow=1.1, metal=.8, rough=.3)
BRICK = dict(color='#A4503B', emissive='#FF6A3C', glow=.2, rough=.9)
BRICK_HI = dict(color='#BE6148', emissive='#FF7A48', glow=.3, rough=.9)
WARM = dict(color='#FFD79A', emissive='#FFC36B', glow=1.3)
PINK = dict(color='#FF4F9E', emissive='#FF2E8C', glow=.75, rough=.4)

HOT, CYAN, VIOLET, YELLOW, GREEN, ORANGE = '#FF2E9A', '#19E3FF', '#8A4DFF', '#FFD400', '#A6FF3D', '#FF5A1F'
NEON = [HOT, CYAN, VIOLET, YELLOW, GREEN, ORANGE]


def p(shape, style=None, **kw):
    return dict(style or {}, shape=shape, **kw)


def lamp(c, glow=1.8):
    return dict(color=c, emissive=c, glow=glow)


def box(style, x, y, z, w, h, d, **kw):
    """Box given by its base centre."""
    return p('box', style, pos=[x, y + h / 2, z], size=[w, h, d], **kw)


def cyl(style, x, y, z, r, h, r2=None, seg=12, **kw):
    return p('cylinder', style, pos=[x, y, z], rBottom=r, rTop=r if r2 is None else r2, height=h, seg=seg, **kw)


def beam(style, a, b, t, **kw):
    return p('beam', style, **{'from': list(a), 'to': list(b), 'thick': t}, **kw)


def chain(style, pts, t, **kw):
    return [beam(style, a, b, t, **kw) for a, b in zip(pts, pts[1:])]


# ------------------------------------------------------------ Brandenburg Gate
def quadriga(y, k=1.3):
    """Four horses, chariot and winged figure, facing +z."""
    c = dict(color='#6FB8A4', emissive='#7FFFE0', glow=.55, rough=.5)
    P = []
    for i, x in enumerate((-2.7, -.95, .95, 2.7)):
        x *= k
        f = .35 * k * (1 if i in (1, 2) else 0)
        z = 2.0 * k + f
        P += [p('sphere', c, pos=[x, y + 2.0 * k, z], radii=[.5 * k, .62 * k, 1.35 * k], seg=8, rings=5),
              beam(c, (x, y + 2.3 * k, z + .9 * k), (x, y + 3.5 * k, z + 1.75 * k), .62 * k),
              beam(c, (x, y + 3.5 * k, z + 1.55 * k), (x, y + 3.0 * k, z + 2.45 * k), .42 * k),
              beam(c, (x - .2 * k, y, z - 1.0 * k), (x - .2 * k, y + 1.9 * k, z - .9 * k), .26 * k),
              beam(c, (x + .2 * k, y, z - .7 * k), (x + .2 * k, y + 1.9 * k, z - .9 * k), .26 * k),
              beam(c, (x - .2 * k, y, z + 1.1 * k), (x - .2 * k, y + 1.9 * k, z + .8 * k), .26 * k),
              beam(c, (x + .2 * k, y + 1.7 * k, z + .9 * k), (x + .2 * k, y + 1.35 * k, z + 1.9 * k), .26 * k),
              beam(c, (x, y + 2.2 * k, z - 1.3 * k), (x, y + 1.0 * k, z - 1.8 * k), .24 * k)]
    z = -1.5 * k
    P += [box(c, 0, y + .7 * k, z, 2.6 * k, 1.5 * k, 1.9 * k, top=1.15),
          p('torus', c, pos=[-1.55 * k, y + .95 * k, z], r=.85 * k, tube=.13 * k, axis='x', seg=14, sides=4),
          p('torus', c, pos=[1.55 * k, y + .95 * k, z], r=.85 * k, tube=.13 * k, axis='x', seg=14, sides=4),
          cyl(c, 0, y + 1.2 * k, z, .75 * k, 3.6 * k, .38 * k, seg=8),
          p('sphere', c, pos=[0, y + 5.2 * k, z], r=.42 * k, seg=8, rings=6)]
    for s in (-1, 1):  # wings, two feathered tiers
        P += [beam(c, (s * .3 * k, y + 4.0 * k, z - .3 * k), (s * 2.0 * k, y + 5.6 * k, z - .9 * k), .5 * k),
              beam(c, (s * .3 * k, y + 3.5 * k, z - .3 * k), (s * 2.2 * k, y + 4.7 * k, z - .9 * k), .44 * k),
              beam(c, (s * .3 * k, y + 3.0 * k, z - .3 * k), (s * 1.9 * k, y + 3.8 * k, z - .8 * k), .38 * k)]
    # raised arm with the staff and a golden wreath
    P += [beam(c, (-.4 * k, y + 4.2 * k, z), (-1.0 * k, y + 4.0 * k, z + .9 * k), .26 * k),
          beam(c, (-1.0 * k, y + 1.4 * k, z + .9 * k), (-1.0 * k, y + 6.4 * k, z + .9 * k), .16 * k),
          p('torus', GOLD, pos=[-1.0 * k, y + 7.1 * k, z + .9 * k], r=.68 * k, tube=.16 * k, axis='z', seg=14, sides=4),
          beam(GOLD, (-1.9 * k, y + 8.3 * k, z + .9 * k), (-1.0 * k, y + 7.9 * k, z + .9 * k), .2 * k),
          beam(GOLD, (-.1 * k, y + 8.3 * k, z + .9 * k), (-1.0 * k, y + 7.9 * k, z + .9 * k), .2 * k)]
    return P


def doric(style, x, y, z, r, h, seg=12):
    """Column with base, tapered shaft and capital, top at y + h."""
    return [box(style, x, y, z, r * 2.5, r * .5, r * 2.5),
            cyl(style, x, y + r * .5, z, r, h - r * 1.6, r * .82, seg=seg),
            cyl(style, x, y + h - r * 1.1, z, r * .84, r * .5, r * 1.25, seg=seg),
            box(style, x, y + h - r * .6, z, r * 2.6, r * .6, r * 2.6)]


def brandenburg_gate():
    P = []
    xs = (8.0, 13.2, 18.4)
    H = 15.4
    for s in (-1, 1):
        for i, x in enumerate(xs):
            for z in (-5.2, 5.2):
                P += doric(SAND_HI, s * x, 0, z, .98, H, 14)
            P.append(box(SAND_LO, s * x, 0, 0, 1.3, H, 8.4))
            # coloured light wash on the passage walls
            c = lamp((HOT, VIOLET, CYAN)[i], 1.5)
            for z in (-3.4, 3.4):
                P.append(box(c, s * (x - .72), .5, z, .12, H - 2.2, .32))
            if i:
                P.append(box(c, s * (x + .72), .5, 0, .12, H - 2.2, .32))
    # entablature: architrave, frieze with triglyphs, cornice
    P += [box(SAND, 0, H, 0, 39.6, 1.3, 12.6),
          box(SAND_LO, 0, H + 1.3, 0, 39.2, 1.5, 12.2),
          box(SAND_HI, 0, H + 2.8, 0, 41.4, .55, 14.2)]
    for z in (-6.2, 6.2):
        P.append(box(SAND_HI, -19.0, H + 1.3, z, .75, 1.45, .3, repeat=dict(n=20, step=[2.0, 0, 0])))
    # stepped attic carrying the Quadriga, with the relief panel
    y = H + 3.35
    P += [box(SAND, 0, y, 0, 37.0, .8, 11.6), box(SAND, 0, y + .8, 0, 27.0, .8, 10.4),
          box(SAND, 0, y + 1.6, 0, 22.0, 3.4, 9.0), box(SAND_HI, 0, y + 5.0, 0, 23.2, .5, 10.0),
          box(SAND, 0, y + 5.5, 0, 12.0, 1.1, 8.6)]
    for z in (-4.55, 4.55):
        P.append(box(dict(SAND_LO, glow=.4), 0, y + 2.1, z, 19.0, 2.3, .2))
        P.append(box(SAND_HI, -8.1, y + 2.2, z * 1.02, .8, 2.0, .3, repeat=dict(n=10, step=[1.8, 0, 0])))
    P.append(box(lamp(HOT, 1.5), 0, y + 5.5, 4.9, 22, .14, .14))
    P.append(box(lamp(HOT, 1.5), 0, y + 5.5, -4.9, 22, .14, .14))
    P += quadriga(y + 6.6, 1.35)
    # Torhäuser: the two small temple wings
    for s in (-1, 1):
        cx = s * 27.2
        P += [box(SAND_LO, cx, 0, 0, 7.4, 8.4, 17.0), box(SAND, cx, 8.4, 0, 11.6, 1.7, 23.0),
              p('gable', SAND_HI, pos=[cx, 10.1, 0], size=[12.4, 2.7, 24.0])]
        for z in (-10.4, 10.4):
            for i in range(4):
                P += doric(SAND_HI, cx - 4.8 + 3.2 * i, 0, z, .55, 8.4, 10)
        for i in range(5):
            P += doric(SAND_HI, cx - s * 4.9, 0, -6.9 + 3.45 * i, .55, 8.4, 10)
        P.append(box(WARM, cx - s * 3.76, 1.4, 0, .12, 5.4, 12.0))
        P.append(box(SAND, s * 20.6, 0, 0, 2.0, 9.2, 6.0))
    return P


# ------------------------------------------------------------------- Reichstag
def reichstag():
    """Local +z = the west front, x along the 137 m facade."""
    W, D, H = 137.0, 97.0, 25.0
    st, hi = dict(STONE, glow=.2), dict(STONE, color='#BDB3A4', glow=.3)
    P = [box(st, 0, 0, 0, W - 8, H, D - 8), box(hi, 0, H, 0, W - 5, 1.3, D - 5), box(st, 0, H + 1.3, 0, W - 12, 2.2, D - 12),
         box(hi, 0, 0, 0, W - 5, 5.0, D - 5)]
    # window bays (warm light) and pilasters on all sides
    for z in (-(D - 8) / 2 - .15, (D - 8) / 2 + .15):
        P += [box(WARM, -48, 7.5, z, 3.0, 11.5, .3, repeat=dict(n=6, step=[6.4, 0, 0])),
              box(WARM, 16, 7.5, z, 3.0, 11.5, .3, repeat=dict(n=6, step=[6.4, 0, 0])),
              box(hi, -51.2, 5, z, 1.2, H - 5, 1.0, repeat=dict(n=7, step=[6.4, 0, 0])),
              box(hi, 12.8, 5, z, 1.2, H - 5, 1.0, repeat=dict(n=7, step=[6.4, 0, 0]))]
    for x in (-(W - 8) / 2 - .15, (W - 8) / 2 + .15):
        P += [box(WARM, x, 7.5, -28.8, .3, 11.5, 3.0, repeat=dict(n=10, step=[0, 0, 6.4])),
              box(hi, x, 5, -32, 1.0, H - 5, 1.2, repeat=dict(n=11, step=[0, 0, 6.4]))]
    # corner towers
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * (W / 2 - 8.5), sz * (D / 2 - 8.5)
            P += [box(hi, x, 0, z, 17, 31, 17), box(st, x, 31, z, 18.4, 1.2, 18.4), box(hi, x, 32.2, z, 15, 6.5, 15),
                  box(st, x, 38.7, z, 16.2, .9, 16.2)]
            for ax, az in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                P.append(cyl(hi, x + ax * 6.8, 39.6, z + az * 6.8, .9, 3.4, .5, seg=6))
            for i in (-1, 1):
                P += [box(WARM, x + i * 3.4, 8, z + sz * 8.6, 2.8, 15, .3), box(WARM, x + sx * 8.6, 8, z + i * 3.4, .3, 15, 2.8)]
    # west portico: six columns, pediment, flight of steps
    z = D / 2 + 3.0
    P += [box(hi, 0, 0, z, 36, 5.2, 13), box(hi, 0, 20.4, z, 36, 4.0, 13), p('gable', hi, pos=[0, 24.4, z], size=[38, 7.6, 14]),
          box(WARM, 0, 6, z - 3.0, 28, 13, .4)]
    for i in range(6):
        P.append(cyl(dict(hi, glow=.5), -14.5 + 5.8 * i, 5.2, z + 5.0, 1.25, 15.2, 1.0, seg=10))
    for i in range(4):
        P.append(box(st, 0, 0, z + 8 + 1.8 * i, 34, 4.2 - 1.05 * i, 1.8))
    # the glass dome: ribs, rings, spiralling ramps and the mirror cone
    R, y0, hd = 25.0, 29.5, 29.0
    P += [cyl(hi, 0, H + 3, 0, R + 2.5, 1.6, seg=28), cyl(lamp('#FFE7B0', 1.2), 0, y0 - .6, 0, R + .6, .5, seg=28)]
    prof = [(math.sin(a), math.cos(a)) for a in [math.radians(v) for v in (2, 20, 38, 56, 72)]]
    rib = lamp('#DDF3FF', 1.2)
    pts = [(0, y0 + hd * sy / prof[-1][0], -(R - R * cx)) for sy, cx in prof]
    for b in chain(rib, pts, .42):
        P.append(dict(b, around=dict(n=24, r=R)))
    for sy, cx in prof[1:]:
        P.append(p('torus', rib, pos=[0, y0 + hd * sy / prof[-1][0], 0], r=R * cx, tube=.2, axis='y', seg=28, sides=3))
    P.append(p('sphere', dict(color='#9FD8FF', emissive='#7CCBFF', glow=1.0, alpha=.38, rough=.1), pos=[0, y0, 0],
               radii=[R * .97, hd * 1.03, R * .97], half=True, seg=24, rings=6))
    P.append(cyl(dict(color='#EAF6FF', emissive='#FFE2A6', glow=1.6, metal=.9, rough=.1), 0, y0, 0, 2.0, 22.0, 8.5, seg=16))
    ramp = lamp('#FFC870', 1.7)
    for ph in (0, math.pi):
        q = []
        for i in range(31):
            u = i / 30
            e = math.asin(min(1, u * .86 * prof[-1][0]))
            r = R * .9 * math.cos(e)
            a = ph + u * math.pi * 2.6
            q.append((r * math.cos(a), y0 + .5 + hd * .86 * u, r * math.sin(a)))
        P += chain(ramp, q, .7)
    P.append(cyl(rib, 0, y0 + hd, 0, 6.4, .6, seg=16))
    return P


# --------------------------------------------------------------- painted wall
def wall_art():
    """Two rows of painted concrete segments (abstract, invented motifs)."""
    P = []
    grey = dict(color='#9AA0A8', emissive='#9AA0A8', glow=.12, rough=.95)
    n, w = 13, 6.0
    bg = ['#FF2E9A', '#1B2A6B', '#FFD400', '#0E8F8A', '#8A4DFF', '#FF5A1F', '#12151F', '#19A8FF', '#F2F2F2', '#C4123F',
          '#2FBF4A', '#3A1466', '#FFB000']
    for s in (-1, 1):
        X = 9.3
        P.append(p('beam', grey, **{'from': [s * X, 3.75, -n * w / 2], 'to': [s * X, 3.75, n * w / 2], 'thick': .62}))
        f = X - .23  # inner face
        for i in range(n):
            z = (i - (n - 1) / 2) * w
            c = bg[(i * 5 + (0 if s > 0 else 4)) % len(bg)]
            P.append(box(dict(color=c, emissive=c, glow=.55, rough=.9), s * X, 0, z, .34, 3.6, w - .08))
            k = (i * 5 + (3 if s > 0 else 0)) % 6
            m = NEON[(i + (2 if s > 0 else 0)) % 6]
            if m == c:
                m = '#FFFFFF'
            L, wh, bk = lamp(m, 1.1), lamp('#FFFFFF', .8), dict(color='#0B0D14', rough=.9)
            x = s * f
            if k == 0:  # big profile eye
                P += [box(wh, x, 1.0, z, .12, 1.7, 4.4), box(L, x - s * .06, 1.0, z, .12, 1.7, 1.7),
                      box(bk, x - s * .12, 1.4, z, .12, .9, .8), box(bk, x - s * .02, 2.75, z, .14, .28, 4.8)]
            elif k == 1:  # equaliser bars
                for j, h in enumerate((1.2, 2.4, 1.7, 3.0, 2.1, 1.0, 2.6)):
                    P.append(box(lamp(NEON[j % 6], 1.0), x, .25, z - 2.4 + .8 * j, .12, h, .5))
            elif k == 2:  # heart
                for a, b, h in ((-.8, 2.1, 1.0), (.8, 2.1, 1.0), (0, 1.7, 1.0), (-.6, 1.3, .9), (.6, 1.3, .9), (0, .7, 1.0)):
                    P.append(box(L, x, b, z + a, .12, h, 1.5 if b > .9 else 1.0))
            elif k == 3:  # zigzag
                q = [(x, .7 + 2.1 * (j % 2), z - 2.7 + .9 * j) for j in range(7)]
                P += chain(L, q, .42)
            elif k == 4:  # comic face: eyes, nose, lips
                P += [box(wh, x, 2.2, z - 1.2, .12, .9, 1.0), box(wh, x, 2.2, z + 1.2, .12, .9, 1.0),
                      box(bk, x - s * .06, 2.4, z - 1.0, .12, .4, .4), box(bk, x - s * .06, 2.4, z + 1.4, .12, .4, .4),
                      box(L, x, 1.3, z, .14, 1.2, .5), box(lamp('#FF2040', 1.1), x, .5, z, .14, .6, 2.6)]
            else:  # rainbow stripes
                for j in range(6):
                    P.append(box(lamp(NEON[j], .9), x, .3 + .52 * j, z, .1, .4, w - .5))
    return P


# --------------------------------------------------------------- pink pipes
def _tube_z(style, x, y, z0, z1, r):
    """Round-looking horizontal pipe along z: three crossed boxes (an octagon)."""
    L, z = z1 - z0, (z0 + z1) / 2
    return [p('box', style, pos=[x, y, z], size=[2 * r * a, 2 * r * b, L]) for a, b in ((1, .42), (.42, 1), (.76, .76))]


def _tube_x(style, x0, x1, y, z, r):
    L, x = x1 - x0, (x0 + x1) / 2
    return [p('box', style, pos=[x, y, z], size=[L, 2 * r * a, 2 * r * b]) for a, b in ((1, .42), (.42, 1), (.76, .76))]


def pink_pipes(length=420, H=8.0):
    """Berlin's overground pink pipes lining the skyway, looping over it.
    on_deck: y = 0 is the track, the ground lies H metres below."""
    P = []
    n = int(length / 60)
    L2 = n * 30
    joint = dict(color='#C7317A', emissive='#FF6FB5', glow=.5, rough=.5)
    blue = dict(color='#6C5BFF', emissive='#5A48FF', glow=.95, rough=.4)
    for s in (-1, 1):
        # above the skyway's 1.25 m girders, so they read as two pink lines
        P += _tube_z(PINK, s * 8.0, 1.95, -L2, L2, .45) + _tube_z(PINK, s * 9.05, 1.1, -L2, L2, .45)
        P.append(box(joint, s * 8.0, 1.42, -L2 + 5, 1.06, 1.06, .22, repeat=dict(n=n * 6, step=[0, 0, 10])))
        P.append(box(STEEL, s * 8.5, -H, -L2 + 10, .35, H + 1.6, .35, repeat=dict(n=n * 3, step=[0, 0, 20])))
        for e in (-1, 1):  # both ends dive into the ground
            for x, y in ((8.0, 1.95), (9.05, 1.1)):
                P += [p('sphere', PINK, pos=[s * x, y, e * L2], r=.5, seg=8, rings=6), cyl(PINK, s * x, -H, e * L2, .45, H + y, seg=8)]
    for i in range(n):  # overhead loops, alternately pink and blue-violet
        z = -L2 + 30 + 60 * i
        c = PINK if i % 2 == 0 else blue
        P += _tube_x(c, -7.9, 7.9, 8.8, z, .45)
        for s in (-1, 1):
            P += [cyl(c, s * 9.05, 1.1, z, .45, 6.5, seg=8), beam(c, (s * 9.05, 7.6, z), (s * 7.9, 8.8, z), .78),
                  p('sphere', c, pos=[s * 9.05, 7.6, z], r=.5, seg=8, rings=5), p('sphere', c, pos=[s * 7.9, 8.8, z], r=.5, seg=8, rings=5),
                  p('torus', joint, pos=[s * 9.05, 4.4, z], r=.5, tube=.12, axis='y', seg=8, sides=4)]
        for x in (-4.5, 0, 4.5):
            P.append(p('torus', joint, pos=[x, 8.8, z], r=.5, tube=.12, axis='x', seg=8, sides=4))
        P.append(p('beam', lamp('#FFFFFF', 1.4), **{'from': [-7.2, 8.28, z], 'to': [7.2, 8.28, z], 'thick': .12}))
    return P


# ------------------------------------------------------------- street dressing
def light_balloons(length):
    """Two rows of glowing white balloons on thin stems."""
    P, n = [], int(length / 8) + 1
    z = -(n - 1) * 4.0
    for s in (-1, 1):
        rp = dict(n=n, step=[0, 0, 8.0])
        P += [p('sphere', dict(color='#DCE8F8', emissive='#E6EEFF', glow=.8), pos=[s * 8.8, 3.0, z], radii=[.52, .6, .52], seg=8, rings=5, repeat=rp),
              box(dict(color='#C8D4E4', emissive='#BFD8FF', glow=.35), s * 8.8, 0, z, .07, 2.45, .07, repeat=rp),
              box(DARK, s * 8.8, 0, z, .5, .16, .5, repeat=rp)]
    return P


def lime_avenue(length, step=16.0, x=10.2, posters=True):
    """Lime trees wrapped in golden winter lights, with neon Litfaß columns."""
    P, n = [], int(length / step) + 1
    z = -(n - 1) * step / 2
    leaf = dict(color='#3C7A48', emissive='#4F9A4A', glow=.22, rough=.9)
    gold = lamp('#FFC052', 1.45)
    for s in (-1, 1):
        rp = dict(n=n, step=[0, 0, step])
        P += [cyl(dict(color='#5A4632', emissive='#FFB84F', glow=.42), s * x, 0, z, .24, 3.7, .17, seg=6, repeat=rp),
              p('sphere', leaf, pos=[s * x, 6.0, z], radii=[2.55, 2.8, 2.55], seg=9, rings=6, repeat=rp)]
        for y, r in ((4.6, 2.29), (6.0, 2.64), (7.4, 2.29)):  # on the crown's facet edges
            P.append(p('torus', gold, pos=[s * x, y, z], r=r, tube=.08, axis='y', seg=9, sides=3, repeat=rp))
    if posters:
        for i in range(0, n - 1, 3):
            s = 1 if (i // 3) % 2 else -1
            c, k = [s * 9.4, z + (i + .5) * step], i // 3
            P += [cyl(dict(color='#2B3040', rough=.8), c[0], 0, c[1], .92, .35, seg=12),
                  cyl(dict(color='#39405A', emissive='#39405A', glow=.4), c[0], .35, c[1], .78, 2.9, seg=12),
                  cyl(dict(color='#2F6B5C', emissive='#3FA58C', glow=.4), c[0], 3.25, c[1], 1.0, .22, seg=12),
                  p('sphere', dict(color='#2F6B5C', emissive='#3FA58C', glow=.4), pos=[c[0], 3.45, c[1]], radii=[.8, .7, .8], half=True, seg=10, rings=4),
                  p('torus', lamp(NEON[k % 6], 2.2), pos=[c[0], 3.3, c[1]], r=1.02, tube=.07, axis='y', seg=14, sides=4)]
            for j in range(5):  # abstract poster: colour field, disc, bars
                t = {'from': 72 * j + 20, 'to': 72 * j + 380}
                a, b = NEON[(k + j) % 6], NEON[(k + j + 2) % 6]
                P += [dict(box(lamp(a, .95), 0, .6, .0, .78, 2.3, .06), around=dict(n=1, r=.8, center=c, **t)),
                      dict(box(lamp(b, 1.3), 0, 1.7, .04, .46, .8, .06), around=dict(n=1, r=.8, center=c, **t)),
                      dict(box(lamp('#FFFFFF', 1.1), 0, .85, .04, .56, .12, .06), around=dict(n=1, r=.8, center=c, **t))]
    return P


# --------------------------------------------------------------- techno bear
def techno_bear():
    """Invented 16 m neon bear with headphones, fists up on the kerb."""
    fur = dict(color='#6B4A8F', emissive='#8A4DFF', glow=.55, rough=.8)
    fur2 = dict(color='#B78CFF', emissive='#C9A2FF', glow=.7, rough=.8)
    pink, cy, bk = lamp(HOT, 1.6), lamp(CYAN, 1.8), dict(color='#0B0D14', rough=.4)

    def ball(st, x, y, z, a, b=None, c=None, seg=12, rings=7):
        return p('sphere', st, pos=[x, y, z], radii=[a, b or a, c or a], seg=seg, rings=rings)
    P = [cyl(dict(DARK, color='#2A2F3D'), 0, 0, 0, 4.4, 1.0, seg=18), p('torus', cy, pos=[0, 1.0, 0], r=4.4, tube=.14, axis='y', seg=24, sides=4),
         ball(fur, 0, 6.2, 0, 2.9, 3.6, 2.4), ball(fur2, 0, 5.9, .8, 2.0, 2.7, 1.9)]
    for s in (-1, 1):
        P += [cyl(fur, s * 1.55, 1.0, 0, 1.25, 3.4, 1.35, seg=10), ball(fur, s * 1.6, 1.6, .9, 1.25, .75, 1.7),
              beam(fur, (s * 2.2, 8.4, 0), (s * 4.3, 10.6, .3), 1.5), beam(fur, (s * 4.3, 10.4, .3), (s * 4.0, 13.2, .5), 1.35),
              ball(fur2, s * 4.0, 13.6, .5, 1.05),
              ball(fur, s * 1.75, 14.1, 0, .85, .85, .5), ball(pink, s * 1.75, 14.1, .3, .45, .45, .35),
              cyl(cy, s * .85, 12.35, 1.75, .3, .5, seg=8),
              # headphones
              p('sphere', bk, pos=[s * 2.55, 11.9, 0], radii=[.75, 1.25, 1.25], seg=12, rings=7),
              p('torus', pink, pos=[s * 2.95, 11.9, 0], r=.85, tube=.2, axis='x', seg=16, sides=4)]
        P.append(box(bk, s * .85, 12.0, 1.9, 1.3, .95, .3))
        P.append(box(cy, s * .85, 12.1, 2.07, 1.1, .75, .08))
    P += [ball(fur, 0, 11.8, 0, 2.35, 2.2, 2.1), ball(fur2, 0, 11.1, 1.75, 1.15, .85, .9), ball(bk, 0, 11.5, 2.6, .42, .32, .3),
          box(pink, 0, 10.65, 2.5, .9, .14, .2), box(bk, 0, 12.35, 1.95, .5, .2, .3)]
    q = [(2.6 * math.cos(math.radians(a)), 11.9 + 2.95 * math.sin(math.radians(a)), 0) for a in range(0, 181, 20)]
    P += chain(pink, q, .45)
    # equaliser on the belly
    for i, h in enumerate((.8, 1.6, 2.3, 1.3, 1.9)):
        P.append(box(lamp(NEON[i], 1.6), -1.2 + .6 * i, 4.8, 2.62, .4, h, .25))
    return P


# --------------------------------------------------- Neue Wache / Bebelplatz
def neue_wache():
    st, hi = dict(SAND, color='#B9A98C', glow=.24), dict(SAND_HI, glow=.5)
    P = [box(st, 0, 0, -5, 24, 11.5, 21), box(hi, 0, 11.5, -5, 25, 1.0, 22),
         box(dict(WARM, glow=.8), 0, 1.2, 3.6, 15, 7.2, .3), box(st, 0, 0, 8.4, 25, .9, 8.5),
         box(hi, 0, 9.4, 8.2, 21, 2.6, 5.6), p('gable', hi, pos=[0, 12.0, 8.2], size=[22.4, 3.6, 6.6])]
    for i in range(6):
        P += doric(hi, -8.75 + 3.5 * i, .9, 9.8, .72, 8.5, 12)
    for i in (-1, 1):
        P += doric(hi, i * 8.75, .9, 6.2, .72, 8.5, 12)
        P.append(box(st, i * 10.6, 0, 4.4, 3.6, 12.2, 4.0))
    return P


def hedwig():
    """St. Hedwig's Cathedral: rotunda with a big copper dome and portico."""
    st = dict(SAND, color='#BFB096', glow=.26)
    P = [cyl(st, 0, 0, 0, 19.5, 14.5, seg=28), cyl(SAND_HI, 0, 14.5, 0, 20.4, 1.1, seg=28), cyl(st, 0, 15.6, 0, 18.4, 2.0, seg=28),
         p('sphere', COPPER, pos=[0, 17.2, 0], radii=[18.2, 14.6, 18.2], half=True, seg=28, rings=7),
         cyl(SAND_HI, 0, 31.2, 0, 2.6, 1.6, 2.2, seg=12), p('sphere', GOLD, pos=[0, 34.4, 0], r=.8, seg=8, rings=6),
         beam(GOLD, (0, 34.8, 0), (0, 38.4, 0), .26), beam(GOLD, (-1.1, 37.1, 0), (1.1, 37.1, 0), .26)]
    q = [(0, 17.2 + 14.8 * math.sin(math.radians(a)), -18.4 * (1 - math.cos(math.radians(a)))) for a in (0, 18, 36, 54, 72, 84)]
    P += [dict(b, around=dict(n=14, r=18.4)) for b in chain(dict(COPPER, color='#7FD2BC', glow=.7), q, .36)]
    P.append(dict(box(WARM, 0, 4, .1, 2.2, 6.5, .3), around=dict(n=18, r=19.5)))
    P += [box(st, 0, 0, 19, 24, 1.0, 9), box(SAND_HI, 0, 11.4, 20, 23, 2.8, 6), p('gable', SAND_HI, pos=[0, 14.2, 20], size=[24.4, 4.6, 7])]
    for i in range(6):
        P += doric(SAND_HI, -9.5 + 3.8 * i, 1.0, 21.6, .75, 10.4, 10)
    return P


# ----------------------------------------------------- Schlossbrücke statues
def schloss_bridge(gap=17.0):
    """Eight marble groups on tall plinths along the parapets."""
    marble = dict(color='#E9EDF2', emissive='#DDEBFF', glow=.65, rough=.5)
    red = dict(color='#7E4A46', emissive='#FF6A5A', glow=.16, rough=.5)
    P = []
    for s in (-1, 1):
        X = 9.6
        P += [box(red, s * X, 0, 0, .9, .5, gap * 3 + 29), box(red, s * X, 1.25, 0, .7, .22, gap * 3 + 29)]
        P.append(box(lamp(CYAN, 1.0), s * (X - .2), .55, -gap * 1.5 - 13.5, .12, .7, 1.5, repeat=dict(n=40, step=[0, 0, 2.0])))
        for i in range(4):
            z = (i - 1.5) * gap
            P += [box(red, s * X, 0, z, 2.6, .7, 2.6), box(red, s * X, .7, z, 2.0, 3.6, 2.0), box(marble, s * X, 4.3, z, 2.5, .45, 2.5),
                  box(lamp(YELLOW, 1.6), s * X, 4.2, z, 2.7, .1, 2.7)]
            y = 4.75
            t = 1 if i % 2 else -1
            # standing winged goddess
            P += [cyl(marble, s * X, y, z - .3 * t, .55, 2.0, .3, seg=8), cyl(marble, s * X, y + 1.9, z - .3 * t, .36, 1.1, .42, seg=8),
                  p('sphere', marble, pos=[s * X, y + 3.35, z - .3 * t], r=.3, seg=8, rings=5),
                  beam(marble, (s * X, y + 2.8, z - .3 * t), (s * X, y + 3.9, z + .8 * t), .22),
                  *[beam(marble, (s * X, y + 2.75, z - .4 * t), (s * X + w * .75, y + 3.7, z - .95 * t), .34) for w in (-1, 1)],
                  *[beam(marble, (s * X + w * .7, y + 3.75, z - .92 * t), (s * X + w * .95, y + 2.1, z - 1.05 * t), .4) for w in (-1, 1)],
                  # kneeling / striding hero with spear and shield
                  beam(marble, (s * X, y, z + 1.0 * t), (s * X, y + 1.3, z + .65 * t), .34),
                  beam(marble, (s * X - .3, y, z + .1 * t), (s * X - .1, y + 1.3, z + .6 * t), .34),
                  cyl(marble, s * X, y + 1.2, z + .6 * t, .34, 1.1, .4, seg=8),
                  p('sphere', marble, pos=[s * X, y + 2.6, z + .6 * t], r=.26, seg=8, rings=5),
                  beam(marble, (s * X, y + .1, z + 1.5 * t), (s * X, y + 3.6, z + 1.0 * t), .1)]
    return P


# --------------------------------------------------------------- Altes Museum
def altes_museum():
    st, hi = dict(SAND, color='#B8AA90', glow=.22), dict(SAND_HI, color='#E8DABB', glow=.55)
    red = dict(color='#B0412F', emissive='#FF5A3A', glow=.8, rough=.9)
    P = [box(st, 0, 0, -28, 87, 19, 50), box(st, 0, 0, 0, 87, 3.2, 8), box(red, 0, 3.2, -3.0, 82, 12.2, .4),
         box(hi, 0, 15.6, .2, 88, 3.4, 8.6), box(hi, 0, 19.0, .2, 89.4, .6, 9.8), box(st, 0, 19.0, -26, 33, 5.8, 30),
         box(hi, 0, 24.8, -26, 34, .7, 31), box(st, -42.0, 3.2, .4, 3.4, 12.4, 8), box(st, 42.0, 3.2, .4, 3.4, 12.4, 8)]
    for i in range(18):
        x = -38.25 + 4.5 * i
        P += [cyl(hi, x, 3.2, 3.1, .78, 11.6, .66, seg=10), box(hi, x, 14.8, 3.1, 2.1, .8, 1.7)]
        P.append(box(st, x, 19.6, 4.2, .7, 1.8, .7))
    for i in range(6):
        P.append(box(st, 0, 0, 4.6 + .9 * i, 29, 3.0 - .5 * i, .9))
    for s in (-1, 1):
        P += [box(hi, s * 16.4, 0, 7.6, 3.6, 3.4, 7.0), beam(COPPER, (s * 16.4, 3.4, 8.8), (s * 16.4, 6.6, 9.6), .9),
              p('sphere', COPPER, pos=[s * 16.4, 5.0, 7.6], radii=[.8, 1.0, 2.0], seg=8, rings=5)]
    return P


# --------------------------------------------------------------- Berliner Dom
def ribbed_dome(P, x, y, z, r, h, n, rib_t, style=COPPER, ribs=None, seg=20, lantern=1.0):
    ribs = ribs or GOLD
    P += [p('sphere', style, pos=[x, y, z], radii=[r, h, r], half=True, seg=seg, rings=7)]
    q = [(0, y + h * 1.01 * math.sin(math.radians(a)), -r * 1.01 * (1 - math.cos(math.radians(a)))) for a in (0, 20, 40, 58, 74, 86)]
    P += [dict(b, around=dict(n=n, r=r * 1.01, center=[x, z])) for b in chain(ribs, q, rib_t)]
    k = lantern
    P += [cyl(SAND_HI, x, y + h * .985, z, r * .19 * k, r * .12, seg=10), cyl(WARM, x, y + h + r * .1, z, r * .13 * k, r * .3 * k, seg=8),
          p('sphere', style, pos=[x, y + h + r * (.1 + .3 * k), z], radii=[r * .17 * k, r * .2 * k, r * .17 * k], half=True, seg=10, rings=4),
          p('sphere', GOLD, pos=[x, y + h + r * (.14 + .52 * k), z], r=r * .05 * k, seg=8, rings=5)]
    return y + h + r * (.14 + .57 * k)


def dom(W=76.0, D=92.0):
    """Berliner Dom, local +z = main front towards the Lustgarten."""
    st, hi, lo = dict(SAND, color='#B7A688', glow=.26), dict(SAND_HI, color='#D9C6A0', glow=.42), dict(SAND_LO, glow=.12)
    P = [box(st, 0, 0, 0, W - 6, 24, D - 6), box(hi, 0, 24, 0, W - 3, 1.4, D - 3), box(st, 0, 25.4, 0, W - 12, 3.0, D - 12),
         box(hi, 0, 0, 0, W - 3, 3.6, D - 3)]
    # tall windows and pilasters around the body
    for s in (-1, 1):
        x, z = s * (W / 2 - 2.9), s * (D / 2 - 2.9)
        P += [box(WARM, x, 6.5, -(D / 2 - 14), .3, 13, 3.0, repeat=dict(n=int((D - 22) / 8), step=[0, 0, 8.0])),
              box(hi, x, 3.6, -(D / 2 - 10), 1.2, 20.4, 1.4, repeat=dict(n=int((D - 14) / 8), step=[0, 0, 8.0])),
              box(hi, x, 3.6, -(D / 2 - 12.2), 1.2, 20.4, .9, repeat=dict(n=int((D - 14) / 8), step=[0, 0, 8.0]))]
    P.append(box(WARM, -26, 6.5, -(D / 2 - 2.9), 3.0, 13, .3, repeat=dict(n=8, step=[7.4, 0, 0])))
    # triumphal-arch portal
    z = D / 2 - 1.5
    P += [p('arch', hi, pos=[0, 0, z], size=[27, 31, 8], opening=[11.5, 23], seg=10), box(WARM, 0, 0, z - 3.0, 11.5, 22, .4),
          box(hi, 0, 31, z, 28.6, 1.6, 9.6), box(st, 0, 32.6, z, 20, 2.2, 6), box(st, 0, 0, z + 6, 56, 1.8, 6)]
    for s in (-1, 1):
        for x in (7.6, 11.6):
            P.append(cyl(dict(hi, glow=.65), s * x, 2, z + 5.0, .95, 20, .8, seg=10))
            P.append(cyl(COPPER, s * x, 32.6, z + 1, .6, 3.2, .3, seg=6))
        for i in range(4):
            P.append(cyl(hi, s * (15.4 + 2.9 * i), 3.6, z + 1.6, .7, 14.5, .6, seg=8))
        P.append(box(dict(WARM, glow=.9), s * 19.8, 4, z + .1, 9.6, 13, .3))
    # four corner towers with their own green domes
    for sx in (-1, 1):
        for sz, big in ((1, 1.0), (-1, .84)):
            x, zz, k = sx * (W / 2 - 8), sz * (D / 2 - 8.5), big
            P += [box(hi, x, 0, zz, 15 * k, 33 * k, 15 * k), box(st, x, 33 * k, zz, 16.4 * k, 1.4, 16.4 * k)]
            y = 33 * k + 1.4
            P += [cyl(st, x, y, zz, 6.4 * k, 11 * k, 6.0 * k, seg=8), cyl(hi, x, y + 11 * k, zz, 7.0 * k, 1.0, seg=8),
                  dict(box(WARM, 0, y + 2, .1, 1.7 * k, 7 * k, .3), around=dict(n=8, r=6.0 * k, center=[x, zz])),
                  dict(cyl(hi, 0, y, .7, .5 * k, 11 * k, seg=6), around=dict(n=8, r=6.4 * k, center=[x, zz], **{'from': 22.5, 'to': 382.5}))]
            ribbed_dome(P, x, y + 11 * k + 1, zz, 6.2 * k, 7.6 * k, 8, .32, seg=14, lantern=1.7)
    # drum and main dome
    R, y = 17.6, 28.4
    P += [cyl(hi, 0, y, 0, R + 4.6, 3.0, seg=28), cyl(lo, 0, y + 3, 0, R - .6, 15, seg=28), cyl(hi, 0, y + 18, 0, R + 1.6, 1.6, seg=28),
          cyl(COPPER_LO, 0, y + 19.6, 0, R + .9, 2.0, R, seg=28),
          dict(box(WARM, 0, y + 5.5, .1, 2.5, 9.5, .4), around=dict(n=16, r=R - .5)),
          dict(cyl(hi, 0, y + 3, .4, .62, 15, seg=6), around=dict(n=32, r=R + .2, **{'from': 5.6, 'to': 365.6})),
          dict(cyl(COPPER, 0, y + 19.6, 0, .5, 2.6, .25, seg=6), around=dict(n=16, r=R + 1.1))]
    top = ribbed_dome(P, 0, y + 21.4, 0, R, 20.5, 16, .55, seg=28, lantern=1.3)
    P += [beam(GOLD, (0, top, 0), (0, top + 6.4, 0), .5), beam(GOLD, (-1.9, top + 4.2, 0), (1.9, top + 4.2, 0), .5)]
    return P


def schloss_dome(base=30.0):
    """Dome of the rebuilt palace opposite the cathedral (sits on the OSM block)."""
    st, hi = dict(SAND, color='#C9BB9B', glow=.3), SAND_HI
    P = [box(st, 0, 0, 0, 34, base + 3, 30), box(hi, 0, base + 3, 0, 35.4, 1.2, 31.4),
         p('arch', hi, pos=[0, 0, 15.6], size=[28, base + 1, 3], opening=[8.5, 16], seg=8), box(WARM, 0, 0, 14.9, 8.4, 15.8, .4)]
    for s in (-1, 1):
        for x in (6.6, 12.4):
            P.append(cyl(hi, s * x, 1, 18.2, .95, 19, .8, seg=10))
        P.append(box(WARM, s * 9.5, 5, 17.2, 2.6, 5, .3))
        P.append(box(WARM, s * 9.5, 13, 17.2, 2.6, 5, .3))
    y = base + 4.2
    P += [cyl(st, 0, y, 0, 12.4, 15, seg=16), cyl(hi, 0, y + 15, 0, 13.4, 1.2, seg=16),
          dict(box(WARM, 0, y + 3, .1, 2.2, 8.5, .3), around=dict(n=8, r=12.2, **{'from': 22.5, 'to': 382.5})),
          dict(box(hi, 0, y, .5, 1.1, 15, 1.0), around=dict(n=16, r=12.4, **{'from': 11.2, 'to': 371.2}))]
    top = ribbed_dome(P, 0, y + 16.2, 0, 12.0, 14.0, 8, .5, ribs=dict(COPPER, color='#8ADBC6', glow=.8), seg=16, lantern=2.0)
    P.append(beam(GOLD, (0, top, 0), (0, top + 3, 0), .3))
    return P


# --------------------------------------------------- Marienkirche / Rathaus
def marienkirche():
    """Local +z = the west tower front."""
    P = [box(BRICK, 0, 0, -8, 23, 15, 58), p('gable', dict(color='#8E3D2C', emissive='#FF5A30', glow=.16, rough=.9), pos=[0, 15, -8], size=[25, 13, 58]),
         box(BRICK, 0, 0, -41, 14, 13, 12)]
    for s in (-1, 1):
        P += [box(WARM, s * 11.6, 4, -31, .3, 8.5, 2.2, repeat=dict(n=7, step=[0, 0, 7.4])),
              box(BRICK_HI, s * 12.1, 0, -34.7, 1.6, 13, 1.1, repeat=dict(n=8, step=[0, 0, 7.4]))]
    st = dict(STONE, color='#B9AE9E', glow=.28)
    P += [box(st, 0, 0, 27, 15, 22, 14), box(BRICK_HI, 0, 22, 27, 13.5, 20, 12.5), box(st, 0, 42, 27, 14.6, 1.2, 13.6),
          p('arch', st, pos=[0, 0, 34.3], size=[8, 11, 1.2], opening=[4, 8.5], seg=6), box(WARM, 0, 0, 33.9, 4, 8, .3)]
    for y in (26, 34):
        for s in (-1, 1):
            P += [box(WARM, s * 3, y, 33.3, 2.0, 5.5, .3), box(WARM, s * 6.8, y, 27, .3, 5.5, 2.0)]
    # neo-gothic copper spire: lantern, pinnacles, needle
    P += [cyl(COPPER, 0, 43.2, 27, 5.8, 9, 5.0, seg=8), dict(box(WARM, 0, 44.6, .1, 1.7, 6, .3), around=dict(n=8, r=5.1, center=[0, 27], **{'from': 22.5, 'to': 382.5})),
          cyl(COPPER, 0, 52.2, 27, 6.2, 1, seg=8), cyl(COPPER_LO, 0, 53.2, 27, 4.0, 6.5, 3.4, seg=8), cyl(COPPER, 0, 59.7, 27, 4.2, .8, seg=8),
          cyl(COPPER, 0, 60.5, 27, 3.4, 27, .15, seg=8), p('sphere', GOLD, pos=[0, 88, 27], r=.7, seg=8, rings=5),
          beam(GOLD, (0, 88, 27), (0, 91.5, 27), .25),
          dict(cyl(COPPER, 0, 43.2, 0, .9, 9.5, .08, seg=6), around=dict(n=4, r=8.4, center=[0, 27], **{'from': 45, 'to': 405})),
          dict(cyl(COPPER, 0, 53.2, 0, .5, 7, .05, seg=6), around=dict(n=8, r=5.4, center=[0, 27]))]
    return P


def rotes_rathaus(W=99.0, D=70.0):
    """Red town hall, local +z = main front with the clock tower."""
    P = [box(BRICK, 0, 0, 0, W, 24, D), box(BRICK_HI, 0, 24, 0, W + 1.6, 1.8, D + 1.6), box(BRICK, 0, 25.8, 0, W - 2, 2.2, D - 2)]
    for z in (D / 2 + .1, -D / 2 - .1):
        for y, h in ((3.5, 6.5), (12.5, 8.5)):
            P.append(box(WARM, -45, y, z, 2.8, h, .3, repeat=dict(n=16, step=[6, 0, 0])))
        P.append(box(BRICK_HI, -48, 0, z, 1.3, 24, .9, repeat=dict(n=17, step=[6, 0, 0])))
    for x in (W / 2 + .1, -W / 2 - .1):
        for y, h in ((3.5, 6.5), (12.5, 8.5)):
            P.append(box(WARM, x, y, -30, .3, h, 2.8, repeat=dict(n=11, step=[0, 0, 6])))
    for sx in (-1, 1):
        for sz in (-1, 1):
            P += [box(BRICK_HI, sx * (W / 2 - 5), 0, sz * (D / 2 - 5), 12, 32, 12), box(BRICK, sx * (W / 2 - 5), 32, sz * (D / 2 - 5), 13, 1.2, 13)]
    z = D / 2 - 5
    P += [box(BRICK_HI, 0, 0, z, 14.5, 46, 14.5), p('arch', BRICK_HI, pos=[0, 0, z + 8], size=[12, 15, 2.4], opening=[6.5, 11.5], seg=8),
          box(WARM, 0, 0, z + 7.4, 6.5, 11, .3), box(BRICK, 0, 46, z, 16, 1.4, 16), box(BRICK_HI, 0, 47.4, z, 12.5, 16, 12.5),
          box(BRICK, 0, 63.4, z, 15, 1.6, 15), box(BRICK_HI, 0, 65, z, 10, 6.5, 10), box(BRICK, 0, 71.5, z, 11.6, 1.2, 11.6),
          cyl(STEEL, 0, 72.7, z, .4, 18, .12, seg=6), box(lamp(ORANGE, 2.2), 0, 90.4, z, .8, .8, .8)]
    for a in ((0, 1), (1, 0), (-1, 0), (0, -1)):  # clock faces and belfry windows
        ax = 'z' if a[1] else 'x'
        o = 6.35
        P += [box(lamp('#FFF3C9', 1.7), a[0] * o, 52.5, z + a[1] * o, 5.4 if a[1] else .3, 5.4, .3 if a[1] else 5.4),
              p('torus', dict(BRICK, color='#5A2A20'), pos=[a[0] * (o + .2), 55.2, z + a[1] * (o + .2)], r=2.9, tube=.32, axis=ax, seg=20, sides=4),
              beam(DARK, (a[0] * (o + .3), 55.2, z + a[1] * (o + .3)), (a[0] * (o + .3), 57.3, z + a[1] * (o + .3)), .3),
              beam(DARK, (a[0] * (o + .3), 55.2, z + a[1] * (o + .3)),
                   (a[0] * (o + .3) + (1.5 if a[1] else 0), 55.8, z + a[1] * (o + .3) + (1.5 if a[0] else 0)), .3)]
        for i in (-1, 1):
            P += [box(WARM, a[0] * 7.35 + (i * 3.2 if a[1] else 0), 20, z + a[1] * 7.35 + (i * 3.2 if a[0] else 0),
                      2.4 if a[1] else .3, 18, .3 if a[1] else 2.4),
                  dict(cyl(BRICK_HI, a[0] * 5.8 + i * 5.8 * a[1], 65, z + a[1] * 5.8 + i * 5.8 * a[0], .9, 9, .5, seg=6))]
    return P


# --------------------------------------------------------------- Fernsehturm
def fernsehturm():
    """TV tower, full 368 m; steel sphere turned into a giant disco ball."""
    con = dict(color='#B9C2CC', emissive='#9FC4F0', glow=.3, rough=.8)
    P = []
    prof = [(0, 17.5), (6, 13.5), (16, 10.2), (40, 8.4), (110, 7.0), (196, 6.2)]
    for (a, r), (b, q) in zip(prof, prof[1:]):
        P.append(cyl(con, 0, a, 0, r, b - a, q, seg=20))
    for y in range(24, 196, 14):  # climbing LED rings
        r = 9.7 - 3.2 * min(1, y / 190) ** .5
        P.append(p('torus', lamp(HOT if (y // 14) % 2 else CYAN, 1.5), pos=[0, y, 0], r=r + .1, tube=.3, axis='y', seg=20, sides=4))
    Y, R = 213.0, 21.0
    P.append(p('sphere', dict(color='#C3CBD6', emissive='#FF5FB4', glow=.5, metal=.9, rough=.2), pos=[0, Y, 0], r=R, seg=24, rings=14))
    for i, e in enumerate((-58, -44, -30, 16, 30, 44, 58)):  # faceted mirror tiles
        a = math.radians(e)
        n = max(8, int(24 * math.cos(a)))
        c = [lamp(HOT, 1.6), dict(color='#E8EEF6', emissive='#FFFFFF', glow=.9), lamp(VIOLET, 1.4), lamp(CYAN, 1.3)][i % 4]
        P.append(dict(box(c, 0, Y + R * math.sin(a) - 1.6, -.45, 2.8, 3.2, 1.5), around=dict(n=n, r=R * math.cos(a), **{'from': 7 * (i % 2), 'to': 360 + 7 * (i % 2)})))
    P += [cyl(dict(DARK, color='#10131C'), 0, Y - 6.2, 0, R + .15, 10.0, seg=28),  # observation deck and restaurant
          cyl(lamp('#FFD98A', 1.8), 0, Y - 5.0, 0, R + .5, 2.5, seg=28), cyl(lamp('#FFD98A', 1.8), 0, Y - .2, 0, R + .5, 2.5, seg=28),
          cyl(con, 0, Y + 19.5, 0, 6.6, 9, 5.8, seg=16), cyl(con, 0, Y + 28.5, 0, 7.8, 1.4, seg=16)]
    for y in (Y + 22, Y + 25.8):
        P.append(p('torus', lamp('#FF2030', 2.0), pos=[0, y, 0], r=6.6, tube=.55, axis='y', seg=18, sides=4))
    red, wh = dict(color='#D8202C', emissive='#FF2A34', glow=.9), dict(color='#F4F6FA', emissive='#FFFFFF', glow=.6)
    y, r = Y + 29.9, 4.0
    for i in range(9):
        h = 13.0
        P.append(cyl(red if i % 2 == 0 else wh, 0, y, 0, r, h, r * .84, seg=10))
        y, r = y + h, r * .78
    P.append(p('sphere', lamp('#FF2030', 3.0), pos=[0, y, 0], r=2.2, seg=8, rings=6))
    # folded concrete canopies around the foot
    for k in range(6):
        a = math.radians(60 * k + 30)
        ux, uz = math.cos(a), math.sin(a)
        vx, vz = -uz, ux
        tip = (ux * 56, uz * 56)
        P.append(p('prism', dict(con, color='#D6DCE4', glow=.4), points=[[ux * 14 + vx * 9, uz * 14 + vz * 9], [tip[0], tip[1]], [ux * 14 - vx * 9, uz * 14 - vz * 9]], y0=5.2, y1=6.2))
        P += [beam(lamp(VIOLET, 1.6), (ux * 14 + vx * 9, 5.1, uz * 14 + vz * 9), (tip[0], 5.1, tip[1]), .25),
              beam(lamp(VIOLET, 1.6), (ux * 14 - vx * 9, 5.1, uz * 14 - vz * 9), (tip[0], 5.1, tip[1]), .25),
              cyl(con, ux * 30, 0, uz * 30, .45, 5.2, seg=6)]
    P += [cyl(dict(color='#9FC8E8', emissive='#FFCB7A', glow=1.0, alpha=.6), 0, 0, 0, 20, 5.2, seg=18)]
    return P


# --------------------------------------------------------- Bahnhof Alexanderplatz
def station_hall(L=104.0, H=8.0):
    """Glass barrel vault over the elevated tracks. on_deck: y = 0 is the track."""
    P = []
    W, y0, R = 13.2, 3.4, 13.2
    white = dict(color='#D7E4F0', emissive='#BFE4FF', glow=.55, metal=.6, rough=.4)
    seg = [math.radians(a) for a in range(0, 181, 18)]
    prof = [(R * math.cos(a), y0 + 9.6 * math.sin(a)) for a in seg]
    n = 13
    st = L / (n - 1)
    for a, b in zip(prof, prof[1:]):
        P.append(beam(white, (a[0], a[1], -L / 2), (b[0], b[1], -L / 2), .5, repeat=dict(n=n, step=[0, 0, st])))
    for i, a in enumerate(prof[1:-1]):  # purlins; every other one is a light strip
        s = lamp(CYAN if i % 4 == 0 else HOT, 1.4) if i % 2 == 0 else white
        P.append(beam(s, (a[0], a[1], -L / 2), (a[0], a[1], L / 2), .22))
    gl = dict(color='#8FD0FF', emissive='#4FA8E8', glow=.45, alpha=.22, rough=.1)
    for a, b in zip(prof, prof[1:]):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        P.append(p('prism', gl, points=[[a[0], -L / 2], [b[0], -L / 2], [b[0], L / 2], [a[0], L / 2]], y0=my, y1=my + .06) if abs(a[0] - b[0]) > 1.6 * abs(a[1] - b[1])
                 else box(gl, mx, min(a[1], b[1]), 0, .08, abs(a[1] - b[1]), L))
    brick = dict(BRICK, glow=.25)
    for s in (-1, 1):
        P += [box(white, s * W, 0, -L / 2, .5, y0, .5, repeat=dict(n=n, step=[0, 0, st])),
              box(gl, s * W, .9, 0, .1, y0 - .9, L), box(brick, s * W, -H, 0, 1.0, H + .9, L),
              # platform with a light edge, benches and back-lit panels
              box(dict(CONCRETE, color='#5C6573'), s * 9.9, -1.0, 0, 5.8, 1.35, L), box(lamp(YELLOW, 1.3), s * 7.05, .34, 0, .16, .06, L),
              box(dict(DARK, color='#2A3042'), s * 10.6, .35, -L / 2 + 13, 1.0, .5, 3.6, repeat=dict(n=5, step=[0, 0, 19])),
              box(lamp('#2B6BFF', 1.2), s * 12.8, 1.5, -L / 2 + 8.6, .12, 1.1, 6.0, repeat=dict(n=6, step=[0, 0, st * 2])),
              box(lamp('#FFFFFF', 1.5), s * 12.72, 1.9, -L / 2 + 8.6, .12, .3, 4.6, repeat=dict(n=6, step=[0, 0, st * 2])),
              box(brick, s * 11.0, -H, -L / 2 + 4, 5.0, H - 1.0, 3.0, repeat=dict(n=9, step=[0, 0, 12]))]
    # end screens above the tracks, portal light arches and a hall clock
    for z in (-L / 2, L / 2):
        P += chain(lamp(YELLOW, 1.8), [(x * 1.03, y + .3, z) for x, y in prof], .34)
        P.append(beam(white, (-W + .6, 8.2, z), (W - .6, 8.2, z), .4))
        for x in (-7.5, -3.75, 0, 3.75, 7.5):
            P.append(beam(white, (x, 8.2, z), (x, y0 + 9.6 * math.sqrt(1 - (x / R) ** 2), z), .22))
        o = -.3 if z < 0 else .3
        P += [box(dict(DARK, color='#0C1740', emissive='#1C49D8', glow=.7), 0, 7.35, z + o, 11.0, 1.5, .25),
              box(lamp('#FFFFFF', 1.4), -3.9, 7.95, z + o * 1.5, .62, .36, .1, repeat=dict(n=10, step=[.87, 0, 0]))]
    # disco balls hanging in the hall
    for z in (-26, 0, 26):
        P += [beam(STEEL, (0, 11.2, z), (0, 13, z), .12),
              p('sphere', dict(color='#DDE6F2', emissive='#C8D8FF', glow=.8, metal=1.0, rough=.1), pos=[0, 9.9, z], r=1.5, seg=16, rings=10)]
        for i, e in enumerate((-40, -14, 14, 40)):
            a = math.radians(e)
            P.append(dict(box(lamp([HOT, '#FFFFFF', CYAN, YELLOW][i], 1.7), 0, 9.9 + 1.5 * math.sin(a) - .13, -.04, .26, .26, .16),
                          around=dict(n=9, r=1.5 * math.cos(a), center=[0, z], **{'from': 20 * (i % 2), 'to': 360 + 20 * (i % 2)})))
    return P


# ------------------------------------------------- Alexanderplatz: Haus / clock
def haus_mosaic():
    """Twelve-storey slab with a two-storey mosaic belt (abstract tiles)."""
    P = [box(dict(CONCRETE, color='#6F7B8A'), 0, 0, 0, 44, 54, 15)]
    glass = lamp('#FFD9A0', .8)
    cold = dict(color='#33485E', emissive='#5FA8D8', glow=.35, rough=.2)
    for i in range(14):
        y = 1.5 + 3.75 * i
        if i in (2, 3):
            continue
        for z in (-7.6, 7.6):
            P.append(box(glass if (i * 7) % 5 < 2 else cold, 0, y, z, 42.5, 2.1, .2))
        for x in (-22.1, 22.1):
            P.append(box(cold, x, y, 0, .2, 2.1, 13.5))
    y0, tile = 9.0, 7.4 / 4
    cols = ['#FFD400', '#FF5A1F', '#19A8FF', '#FF2E9A', '#F2F2F2', '#A6FF3D', '#C4123F', '#19E3FF', '#8A4DFF']
    P.append(box(dict(color='#1B2A4B', emissive='#24448A', glow=.7), 0, y0, 0, 45.2, 7.4, 16.2))
    for j in range(4):
        for i in range(22):
            c = cols[(i * i + j * 5 + i * j) % len(cols)]
            m = lamp(c, .95)
            if (i + j) % 3 != 2:
                for z in (-8.2, 8.2):
                    P.append(box(m, -21.0 + 2.0 * i, y0 + .2 + tile * j, z, 1.8, tile * .85, .2))
        for i in range(7):
            c = cols[(i * 3 + j * 4) % len(cols)]
            for x in (-22.7, 22.7):
                P.append(box(lamp(c, .95), x, y0 + .2 + tile * j, -6.6 + 2.2 * i, .2, tile * .85, 1.9))
    P += [box(STEEL, 0, 54, 0, 30, 3.2, 8), box(lamp(CYAN, 1.8), 0, 54, 7.5, 44, .3, .3), box(lamp(CYAN, 1.8), 0, 54, -7.5, 44, .3, .3)]
    return P


def world_clock():
    """Weltzeituhr: 24-sided drum on a column, orbit rings on top."""
    alu = dict(color='#AEB9C6', emissive='#A9CFFF', glow=.35, metal=.8, rough=.3)
    P = [cyl(dict(CONCRETE, color='#5C6573'), 0, 0, 0, 4.6, .25, seg=24), p('torus', lamp(CYAN, 1.8), pos=[0, .28, 0], r=4.4, tube=.09, axis='y', seg=28, sides=4),
         cyl(alu, 0, .25, 0, .75, 2.7, seg=16), cyl(alu, 0, 2.6, 0, 1.0, .5, 2.6, seg=24),
         cyl(dict(alu, color='#7D8896'), 0, 3.0, 0, 3.0, 2.9, seg=24), cyl(alu, 0, 2.9, 0, 3.15, .18, seg=24), cyl(alu, 0, 5.85, 0, 3.15, .18, seg=24)]
    hours = ['#FFD400', '#FF9A1F', '#FF5A1F', '#FF2E9A', '#C04DFF', '#5A5BFF', '#19A8FF', '#19E3FF']
    for i in range(24):  # hour band in rainbow order and etched city plates
        rng = {'from': 15 * i + 7.5, 'to': 15 * i + 367.5}
        P.append(dict(box(lamp(hours[min(i, 23 - i) * 8 // 12], 1.5), 0, 3.9, .02, .66, .62, .12), around=dict(n=1, r=3.0, **rng)))
    for y, h in ((3.2, .12), (3.42, .12), (3.64, .12), (4.78, .12), (5.0, .12), (5.22, .12), (5.44, .12)):
        P.append(dict(box(lamp('#EAF4FF', .9), 0, y, .02, .5 if y < 5 else .42, h, .08), around=dict(n=24, r=2.98, **{'from': 7.5, 'to': 367.5})))
    P += [cyl(alu, 0, 6.0, 0, .16, 2.0, seg=8), p('sphere', lamp('#FFE07A', 1.8), pos=[0, 8.1, 0], r=.42, seg=12, rings=8)]
    for r, t, c in ((1.2, 20, HOT), (1.8, 42, CYAN), (2.4, 66, YELLOW)):  # tilted orbits as beam rings
        a = math.radians(t)
        q = [(r * math.cos(u), 8.1 + r * math.sin(u) * math.sin(a), r * math.sin(u) * math.cos(a)) for u in [2 * math.pi * k / 20 for k in range(21)]]
        P += chain(dict(alu, emissive=c, glow=1.3), q, .09)
        k = {1.2: 3, 1.8: 9, 2.4: 15}[r]
        P.append(p('sphere', lamp(c, 1.7), pos=list(q[k]), r=.2 + r * .03, seg=10, rings=6))
    return P


# ------------------------------------------------------------------- vehicles
def wheels(x, zs, r=.34, w=.24):
    P = []
    for z in zs:
        for s in (-1, 1):
            P += [beam(DARK, (s * x - s * w / 2, r, z), (s * x + s * w / 2, r, z), r * 1.6),
                  p('torus', dict(color='#0E1016', rough=.9), pos=[s * x, r, z], r=r * .72, tube=r * .3, axis='x', seg=12, sides=4),
                  beam(dict(color='#AEB6C2', metal=.8), (s * (x + w * .5), r, z), (s * (x + w * .62), r, z), r * .7)]
    return P


def lights(w, y, zf, zb, h=.16, front='#FFF1C4', back='#FF0C18'):
    return [box(lamp(front, 2.4), s * w, y, zf, .34, h, .08) for s in (-1, 1)] + \
           [box(lamp(back, 1.5), s * w, y, zb, .34, h, .08) for s in (-1, 1)]


def zweitakter():
    """Tiny pastel two-stroke saloon."""
    b, roof = dict(color='#8FD6C2', emissive='#8FD6C2', glow=.16, rough=.4), dict(color='#F1EBDD', emissive='#F1EBDD', glow=.14, rough=.4)
    gl = dict(color='#1C2A3A', emissive='#4FA8E8', glow=.25, rough=.1)
    P = [box(b, 0, .34, 0, 1.54, .52, 3.55), box(b, 0, .86, 1.2, 1.4, .1, 1.1), box(b, 0, .86, -1.35, 1.4, .1, .8),
         box(gl, 0, .86, -.1, 1.42, .5, 1.86, top=.84), box(roof, 0, 1.33, -.1, 1.24, .1, 1.5),
         box(roof, 0, .56, 0, 1.58, .07, 3.4), box(dict(color='#C9D0DA', metal=.9), 0, .36, 1.82, 1.5, .13, .12),
         box(dict(color='#C9D0DA', metal=.9), 0, .36, -1.82, 1.5, .13, .12), box(DARK, 0, .52, 1.785, .7, .2, .04)]
    for s in (-1, 1):
        P += [cyl(lamp('#FFF1C4', 2.4), s * .56, .56, 1.76, .001, .001), p('sphere', lamp('#FFF1C4', 2.2), pos=[s * .55, .68, 1.76], radii=[.15, .15, .07], seg=10, rings=6),
              box(lamp('#FF0C18', 1.5), s * .66, .6, -1.79, .14, .24, .06), box(b, s * .73, .86, -1.65, .06, .16, .5)]
        for z in (-.62, .1):
            P.append(box(roof, s * .66, .86, z + .1, .06, .5, .06))
    P = [q for q in P if q.get('height') != .001]
    return P + wheels(.68, (1.12, -1.12), .29, .2)


def taxi():
    """Ivory taxi with a lit roof sign."""
    b = dict(color='#E9DFC0', emissive='#E9DFC0', glow=.18, rough=.35)
    gl = dict(color='#17212E', emissive='#4FA8E8', glow=.22, rough=.1)
    P = [box(b, 0, .3, 0, 1.86, .5, 4.7), box(b, 0, .8, 1.45, 1.76, .14, 1.6, top=.96), box(b, 0, .8, -1.85, 1.76, .16, .9, top=.96),
         box(gl, 0, .86, -.3, 1.72, .52, 2.6, top=.8), box(b, 0, 1.36, -.3, 1.4, .08, 1.9), box(DARK, 0, .28, 2.32, 1.3, .24, .1),
         box(lamp('#FFC400', 2.4), 0, 1.44, -.1, .72, .24, .24), box(DARK, 0, 1.5, .025, .46, .1, .02), box(DARK, 0, 1.5, -.225, .46, .1, .02)]
    for s in (-1, 1):
        P += [box(b, s * .8, .86, -.3, .06, .5, .08), box(DARK, s * .94, .5, -.2, .02, .06, 2.4)]
    return P + lights(.7, .58, 2.34, -2.34) + wheels(.82, (1.45, -1.45), .34, .24)


def doppeldecker():
    """Big yellow double-decker."""
    y = dict(color='#F7C600', emissive='#FFC400', glow=.32, rough=.45)
    gl, lit = dict(color='#1A2430', emissive='#5FB4E8', glow=.25, rough=.1), lamp('#FFE3A8', .9)
    P = [box(y, 0, .35, 0, 2.5, .85, 10), box(gl, 0, 1.2, 0, 2.44, .9, 9.9), box(y, 0, 2.1, 0, 2.5, .52, 10), box(gl, 0, 2.62, 0, 2.44, .85, 9.9),
         box(y, 0, 3.47, 0, 2.5, .42, 10, top=.97), box(gl, 0, 1.0, 4.98, 2.2, 1.35, .1), box(gl, 0, 2.6, 4.98, 2.3, .95, .1),
         box(lamp('#FFA51E', 2.0), 0, 2.36, 5.02, 1.7, .22, .06), box(dict(color='#22262E'), 0, .2, 0, 2.4, .2, 9.6),
         box(lamp(HOT, 1.6), -1.05, 3.89, 0, .1, .05, 9.4), box(lamp(HOT, 1.6), 1.05, 3.89, 0, .1, .05, 9.4)]
    for s in (-1, 1):
        for z in (-3.9, -2.3, -.7, .9, 2.5, 4.0):
            P += [box(y, s * 1.235, 1.2, z, .05, .9, .14), box(y, s * 1.235, 2.62, z, .05, .85, .14)]
        for z in (-3.1, .1, 3.25):
            P.append(box(lit, s * 1.226, 2.7, z, .02, .6, 1.1))
        P.append(box(lit, s * 1.226, 1.3, -1.5, .02, .65, 1.2))
    return P + lights(.95, .62, 5.03, -5.03, .24) + wheels(1.1, (3.1, -2.4, -3.5), .48, .3)


def soundwagen():
    """Techno parade truck: flatbed, speaker stacks, light rig."""
    cab = dict(color='#2B2F7A', emissive='#4D4BFF', glow=.35, rough=.4)
    gl, bk = dict(color='#17212E', emissive='#5FB4E8', glow=.3, rough=.1), dict(color='#14161F', rough=.8)
    P = [box(cab, 0, .5, 3.35, 2.4, 1.0, 1.9), box(gl, 0, 1.5, 3.3, 2.3, .8, 1.7, top=.92), box(cab, 0, 2.3, 3.2, 2.2, .14, 1.6),
         box(bk, 0, .5, -1.0, 2.45, .55, 6.6), box(lamp(HOT, 2.0), 0, .72, -1.0, 2.5, .12, 6.62)]
    for z, h in ((-3.6, 2.5), (-1.9, 1.9), (1.5, 2.2)):
        P.append(box(bk, 0, 1.05, z, 2.2, h, 1.25))
        for s in (-1, 1):
            for k in range(2):
                yy = 1.55 + k * (h - .95)
                P += [p('torus', lamp(NEON[(k + (0 if z > 0 else 2)) % 6], 1.8), pos=[s * 1.12, yy, z], r=.36, tube=.06, axis='x', seg=14, sides=4)]
    for x in (-.55, .55):
        for yy in (1.6, 2.9):
            P += [p('torus', lamp(CYAN if yy < 2 else HOT, 1.9), pos=[x, yy, -4.25], r=.4, tube=.07, axis='z', seg=14, sides=4),
                  p('sphere', dict(color='#3A3F52', emissive='#8A4DFF', glow=.5), pos=[x, yy, -4.2], radii=[.24, .24, .1], seg=8, rings=5)]
    for s in (-1, 1):
        P += [beam(STEEL, (s * 1.1, 1.0, -4.2), (s * 1.1, 3.95, -4.2), .12), beam(STEEL, (s * 1.1, 1.0, 2.1), (s * 1.1, 3.95, 2.1), .12),
              beam(lamp(YELLOW, 1.8), (s * 1.1, 3.95, -4.2), (s * 1.1, 3.95, 2.1), .1)]
    P += [beam(lamp(YELLOW, 1.8), (-1.1, 3.95, -4.2), (1.1, 3.95, -4.2), .1), beam(lamp(YELLOW, 1.8), (-1.1, 3.95, 2.1), (1.1, 3.95, 2.1), .1),
          p('sphere', dict(color='#E8EEF6', emissive='#FFFFFF', glow=.9, metal=1.0, rough=.1), pos=[0, 3.45, .1], r=.42, seg=12, rings=8)]
    return P + lights(.9, .75, 4.32, -4.32) + wheels(1.05, (3.2, -1.9, -3.0), .44, .28)


def imbisswagen():
    """Currywurst van: striped awning and a sausage on the roof."""
    b = dict(color='#F3EBDC', emissive='#FFE9C2', glow=.2, rough=.5)
    red = lamp('#FF3B30', .9)
    P = [box(b, 0, .4, -.5, 2.1, 1.85, 4.2), box(red, 0, .4, -.5, 2.14, .5, 4.24), box(b, 0, .4, 2.1, 2.0, .75, 1.1),
         box(dict(color='#17212E', emissive='#5FB4E8', glow=.3), 0, 1.15, 1.95, 1.9, .75, .9, top=.86), box(b, 0, 2.25, -.5, 2.2, .1, 4.3)]
    for s in (-1, 1):
        P.append(box(lamp('#FFE3A8', 1.5), s * 1.06, 1.2, -.6, .04, .75, 2.4))
        for i in range(6):
            P.append(box(red if i % 2 else dict(color='#FFFFFF', emissive='#FFFFFF', glow=.6), s * 1.18, 1.95, -1.6 + .4 * i, .28, .1, .4))
    sausage = dict(color='#B5482A', emissive='#FF6A2A', glow=.6, rough=.4)
    q = [(0, 2.95 - .28 * math.cos(math.pi * (i / 6 - .5)), -2.0 + .5 * i) for i in range(7)]
    P += chain(sausage, q, .46) + [p('sphere', sausage, pos=list(v), r=.27, seg=8, rings=6) for v in (q[0], q[-1])]
    P += chain(lamp('#FFD400', 1.4), [(.12 * (-1) ** i, 3.22 - .28 * math.cos(math.pi * (i / 10 - .5)), -1.9 + .28 * i) for i in range(11)], .1)
    return P + lights(.8, .65, 2.68, -2.64) + wheels(.95, (1.75, -1.7), .36, .24)


def ubahn(L=13.0, H=3.2):
    """Yellow U-Bahn car, flat roof exactly at H."""
    y = dict(color='#F7C600', emissive='#FFC400', glow=.34, rough=.4)
    dk, gl = dict(color='#1B1E27', rough=.6), dict(color='#141C28', emissive='#FFE0A0', glow=.75, rough=.1)
    grey = dict(color='#9AA5B4', emissive='#9AA5B4', glow=.1, metal=.5)
    P = [box(dk, 0, .22, 0, 2.3, .5, L - .6), box(y, 0, .7, 0, 2.7, .95, L), box(gl, 0, 1.65, 0, 2.64, .85, L - .1), box(y, 0, 2.5, 0, 2.7, .4, L),
         box(grey, 0, 2.9, 0, 2.56, .3, L - .1), box(lamp('#19E3FF', 1.1), 0, 1.6, 0, 2.73, .06, L - .4)]
    for s in (-1, 1):
        for z in (-L * .32, 0, L * .32):  # double doors
            P += [box(dict(y, color='#FFD93A', glow=.45), s * 1.345, .74, z, .06, 1.95, 1.5), box(gl, s * 1.385, 1.6, z - .36, .03, .85, .5),
                  box(gl, s * 1.385, 1.6, z + .36, .03, .85, .5), box(dk, s * 1.39, .74, z, .02, 1.95, .05), box(lamp('#FF5A1F', 1.8), s * 1.38, 2.72, z, .04, .08, .5)]
        for z in (-L / 2 + .3, -L * .18, L * .18, L / 2 - .3):
            P.append(box(y, s * 1.33, 1.65, z, .05, .85, .28))
    for e in (-1, 1):  # both cab ends: windscreen, black mask, light pairs
        z = e * L / 2
        P += [box(dk, 0, 1.45, z, 2.45, 1.2, .1), box(dict(color='#24364A', emissive='#6FC4FF', glow=.5), -.62, 1.55, z + e * .06, .98, .95, .04),
              box(dict(color='#24364A', emissive='#6FC4FF', glow=.5), .62, 1.55, z + e * .06, .98, .95, .04),
              box(lamp('#FFA51E', 1.9), 0, 2.55, z + e * .04, 1.3, .24, .06), box(dk, 0, .35, z + e * .1, .5, .3, .4)]
        c, g = ('#FFF6D8', 2.6) if e > 0 else ('#FF0C18', 1.5)
        for x in (-.95, .95):
            P += [box(lamp(c, g), x, .98, z + e * .04, .42, .22, .06)]
        P.append(box(lamp(c, g), 0, 2.86, z + e * .02, .3, .14, .08))
    for zz in (-L * .34, L * .34):
        P += wheels(.95, (zz - .8, zz + .8), .4, .2)
    return P

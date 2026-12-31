"""Puts Venice together: monuments at their real places, and all the dressing
that follows the way (fronts, roofs, boats, poles, lanterns, laundry)."""

import numpy as np
from shapely.geometry import Point

import citylib
import ven_kit as K
import ven_places as P
import ven_route as R
from ven_fleet import CARRIAGE, HURDLE, ROLLER, SWINGER, VEHICLES  # noqa: F401
from ven_fronts import chimney, front, gondola, palina, rnd, simple_front
from ven_kit import GLASS, LAMP, OAK, RUBY, TEAL, TILE, Wall, box, cyl, loft, prism

A0 = R._proj.ll(R.LAT0, R.LON0)      # zero of this folder's frame in kit coordinates
SKIP = P.SKIP


# ------------------------------------------------------------ roof heights
def height(t, area, i, x, z, dist):
    """Metres. Nothing of this is mapped in detail, so: palaces on the Canal
    Grande 14-20 m, houses on the small canals 9-14 m, low roofs under the
    altane; far houses only count where they face the Bacino."""
    u = rnd(i, 3)
    x, z = x - A0[0], z - A0[1]
    try:
        lv = float(str(t['building:levels']).split(';')[0]) * 3.5 + 1.5
    except (KeyError, ValueError):
        lv = None
    s = R.project(x, z)
    if dist > 126:
        shore = z > 640 and ((1560 < x < 1960 and z < 830) or (880 < x < 1260 and 820 < z < 1240) or (x > 1600 and z > 1200))
        return round(16 + 3.5 * u, 1) if shore and area > 90 else round(10 + 4 * u, 1)
    if i in P.HEIGHTS:
        return P.HEIGHTS[i]
    if t.get('building') == 'church':
        return round(15 + 4 * u, 1)
    if R.S_BARETERI + 20 < s < R.S_SIGHS - 60:
        return round(10 + .5 * u if dist < 45 else 10 + 2 * u, 1)   # the game raises every house to 10 m at least
    if s < 205 and dist < 70 and z + x > 40:      # low houses, so that the green dome shows
        return round(10 + .6 * u, 1)
    if s < R.S_RIALTO + 90:
        if dist < 62:
            return round(min(20.0, max(12.5, lv or 0, 13.2 + 6 * u + (1.5 if area > 500 else 0))), 1)
        return round(10 + 5 * u, 1)
    return round(10.5 + 4.5 * u, 1)


# --------------------------------------------------------------- monuments
def landmarks():
    return P.monuments()


# ---------------------------------------------------------------- dressing
def spread(name, parts, **k):
    """World-space parts as one unlabelled landmark."""
    return dict(id=name, name=name, at=R.ORIGIN, label=False, keep_buildings=True, parts=parts, **k)


def dress(town, rt, rng, proj, water):
    end = rt.s[-1]
    leg = {l['name']: r for l, r in zip(R.legs(), rng)}
    at = lambda s, lat, y=0.0: rt.place(s, lat, 0)[:1] + [rt.at(s)[0][1] + y] + rt.place(s, lat, 0)[2:]
    wet = lambda x, z, r=1.0: water.contains(Point(x, z).buffer(r))
    taken = P.OWN_FRONTS
    out = []

    # ---- painted fronts
    canal, rii, roofs, moor = [], [], [], []
    fr = [f for f in town.fronts() if f['id'] not in taken]
    grand = lambda s: s < R.S_RIALTO + 95
    for f in fr:
        w = Wall(f['x'], 0, f['z'], f['ang'])
        i = f['key'] + int(f['L'] * 7)
        if grand(f['s']):
            canal += front(w, f['L'], f['h'], i, rich=f['dist'] < 36)
            n = 0
            for u in np.arange(-f['L'] / 2 + 1.5, f['L'] / 2, 5.5):
                x, _, z = w.p(u, 0, 4.2)
                if wet(x, z, .3) and rnd(i, 30 + n) < .27 and abs(town.near(x, z)[1][0] - x) + abs(town.near(x, z)[1][1] - z) > 11:
                    moor.append((x, z, f['ang'], i + n))
                n += 1
        elif f['s'] < R.S_BARETERI + 40 or f['s'] > R.S_SIGHS - 100:
            rii += simple_front(w, f['L'], f['h'], i)
    print('  fronts', len(fr), 'faces', sum(len(citylib.expand(q)) for q in (canal, rii)))

    # ---- hipped roofs of terracotta and chimneys on the houses close by
    for h in town.houses:
        s, t = town.near(*h['fp'][0])
        reach = 92 if R.S_BARETERI < s < R.S_SIGHS - 40 else 44
        if h['d'] > reach or h['area'] < 60 or len(h['fp']) > 14 or h['name'] in P.NO_ROOF:
            continue
        # sits on the parapet that the game puts round every flat roof
        roofs.append(prism(h['fp'], h['h'] + .55, h['h'] + 2.7 + .9 * rnd(h['id'], 5), TILE, '#C25F38', .4, top=.5))
        if rnd(h['id'], 6) < .5:
            q = h['fp'][int(rnd(h['id'], 7) * len(h['fp']))]
            cx, cz = np.mean(h['fp'], axis=0)
            roofs += chimney(q[0] * .7 + cx * .3, h['h'] + .7, q[1] * .7 + cz * .3)
    out += [spread('palazzi', canal), spread('case', rii), spread('tetti', roofs)]

    # ---- mooring poles and gondolas before the palaces
    boats = []
    for k, (x, z, a, i) in enumerate(moor):
        boats += palina(x, z, [RUBY, K.COBALT, TEAL, K.VIOLET][int(rnd(i, 1) * 4)], 3.6 + rnd(i, 2))
        if k % 4 == 0:
            q = Wall(x, 0, z, a).p(1.6, 0, .9)
            if wet(q[0], q[2], .8):
                boats += gondola(q[0], q[2], a + 90 if k % 2 else a - 90, .02, seat=GLASS[k % 6], covered=k % 5 == 0)
    out.append(spread('ormeggi', boats))

    # ---- the walkway: a plank apron and small lanterns on both sides
    walk = []
    low = [s for s in np.arange(8, end - 6, 12.0) if .3 < rt.at(s)[0][1] < 1.2]
    runs = []
    for s in low:
        if runs and s - runs[-1][-1] < 13:
            runs[-1].append(s)
        else:
            runs.append([s])
    for run in runs:
        if len(run) < 3:
            continue
        for sg in (-1, 1):
            walk.append(loft([[at(s, sg * a, b) for a, b in ((7.0, -.12), (8.1, -.12), (8.1, -.32), (7.0, -.32))] for s in run], OAK, '#B8743E', .5))
            for s in run[1:-1:2]:
                p = at(s + (6 if sg > 0 else 0), sg * 7.85, -.2)
                if p and s < end - 70:
                    walk += [box(*p, .13, 1.1, .13, '#4A3024', '#8A5A3A', .6), cyl(p[0], p[1] + 1.1, p[2], .15, .5, LAMP, LAMP, 2.0, top=.24, seg=5)]
        # planks laid across the pontoon
        for s in np.arange(run[0], run[-1], 2.6):
            walk.append(loft([[at(s + t, l, .045) for t, l in ((0, -6.6), (0, 6.6), (.26, 6.6), (.26, -6.6))]], '#5E3B24', '#9A5F34', .32))
    out.append(spread('passerella', walk))
    print('  dressing faces', sum(len(citylib.expand(l['parts'])) for l in out), {l['id']: len(citylib.expand(l['parts'])) for l in out})
    return out + P.along_the_way(town, rt, leg, at, wet, spread)

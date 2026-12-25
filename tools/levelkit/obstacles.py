"""Shared obstacle generator: dense, always-solvable lane-runner layouts.

`populate()` fills a stretch of route. Difficulty comes from density and
variety; fairness comes from construction: every row first picks a *solution*
(a lane plus run / jump / slide, reachable from the previous one) and only
then blocks the remaining lanes.

Element types written to the level's `route`:
  streetBarriers  1.15 m high, one lane           -> dodge or jump
  lowBars         overhead bar, one lane          -> dodge or slide
  slidePortals    full-width neon arch            -> slide
  platforms       parked carriages (h ~3.2 m), optional ramp -> dodge, or run
                  up the ramp and along the roof
  trafficBlocks   stretch where cars respawn ahead of the runner
  trainBlocks     stretch with oncoming carriages in the outer lanes
  grindRails / wallRuns / wallToRailTransfers, pinGates, boostRings
  movers          moving obstacles (see animate()): swinging ball, laser gate,
                  drone drops, roller, trench, pistons, cross traffic
  sparks          collectibles [s, lateral, height above route] that trace
                  the solution path
"""
import math
import sys
from collections import defaultdict

import numpy as np

LANE = 3.6
KEYS = ('pinGates', 'boostRings', 'streetBarriers', 'lowBars', 'slidePortals', 'platforms',
        'grindRails', 'wallRuns', 'wallToRailTransfers', 'trafficBlocks', 'trainBlocks', 'movers', 'sparks')


def r2(v):
    return round(float(v), 2)


class Populator:
    def __init__(self, route, rng, palette, prefix, avoid=(), carriage=None, arch_text=('NEON', 'NeonArch_CrestEN')):
        self.rt, self.rng, self.pal, self.prefix = route, rng, palette, prefix
        self.avoid = [tuple(a) for a in avoid]
        self.out = {k: [] for k in KEYS}
        self.n = defaultdict(int)
        self.car_len = float((carriage or {}).get('length', 14.0))
        self.car_h = float((carriage or {}).get('height', 3.2))
        self.arch_text = arch_text
        self.lane = 0  # current solution lane

    # ------------------------------------------------------------ helpers
    def y(self, s):
        return float(self.rt.at(s)[0][1])

    def yaw(self, s):
        return round(self.rt.yaw(s), 3)

    def pt(self, s, lat, dy=0.0):
        return self.rt.place(s, lat, dy)

    def id(self, kind):
        self.n[kind] += 1
        return f'{self.prefix}_{kind}_{self.n[kind]}'

    def col(self):
        return self.pal[int(self.rng.integers(len(self.pal)))]

    def clear(self, a, b):
        return all(b < x or a > y for x, y in self.avoid)

    def flat(self, a, b):
        return abs(self.y(a) - self.y(b)) < 0.06 and abs(self.y((a + b) / 2) - self.y(a)) < 0.06

    def straight(self, a, b, dev=0.34):
        """Max sagitta of the centreline over [a, b] stays under `dev` m."""
        p, q = self.rt.at(a)[0], self.rt.at(b)[0]
        dx, dz = q[0] - p[0], q[2] - p[2]
        L = math.hypot(dx, dz) + 1e-9
        for i in range(1, 6):
            m = self.rt.at(a + (b - a) * i / 6)[0]
            if abs((m[0] - p[0]) * dz - (m[2] - p[2]) * dx) / L > dev:
                return False
        return True

    # ------------------------------------------------------------ elements
    def barrier(self, s, lane):
        lat = LANE * lane
        self.out['streetBarriers'].append({
            'id': self.id('barrier'), 'index': 0.0, 'type': 'street_barrier', 's': r2(s), 'endS': r2(s),
            'laneIndex': float(lane), 'lateral': r2(lat), 'groundY': r2(self.y(s)), 'width': 2.8,
            'height': 1.15, 'depth': 0.9, 'pos': self.pt(s, lat), 'yaw': self.yaw(s), 'avoidLane': 0.0,
            'avoidLateral': 0.0, 'avoidAction': 'jump', 'speed': 0.0})

    def bar(self, s, lane):
        lat = LANE * lane
        self.out['lowBars'].append({
            'id': self.id('bar'), 's': r2(s), 'laneIndex': float(lane), 'lateral': r2(lat),
            'groundY': r2(self.y(s)), 'width': 3.3, 'clear': 1.3, 'top': 3.1, 'pos': self.pt(s, lat),
            'yaw': self.yaw(s)})

    def arch(self, s, label=''):
        text, crest = self.arch_text
        c = self.col()
        self.out['slidePortals'].append({
            'id': self.id('arch'), 'index': 0.0, 'type': 'slide_portal', 'nodeName': 'NeonSlideArch',
            'crestNodeName': crest, 'style': 'torii_neon_jp' if crest.endswith('JP') else 'torii_neon_en',
            's': r2(s), 'endS': r2(s), 'lateral': 0.0, 'groundY': r2(self.y(s)), 'solidArchBottomY': 2.65,
            'solidArchTopY': 6.45, 'laserBottomY': 1.18, 'laserTopY': 2.5, 'bottomY': 1.48, 'topY': 2.5,
            'clearUnderHeight': 1.48, 'solidClearUnderHeight': 2.65, 'postHalfSpan': 5.85, 'width': 11.7,
            'height': 6.45, 'pos': self.pt(s, 0), 'yaw': self.yaw(s), 'crestLabel': text, 'label': text,
            'accent': c, 'secondaryAccent': self.col(), 'streetLabel': label, 'avoidLateral': 0.0,
            'avoidAction': 'slide', 'speed': 0.0})

    def platform(self, s, lane, cars, ramp):
        L = cars * self.car_len
        self.out['platforms'].append({
            'id': self.id('carriage'), 's0': r2(s), 's1': r2(s + L), 'laneIndex': float(lane),
            'lateral': r2(LANE * lane), 'groundY': r2(self.y(s)), 'height': r2(self.car_h), 'cars': int(cars),
            'carLength': r2(self.car_len), 'ramp': bool(ramp), 'rampLength': 7.0})
        return s + L

    def gate(self, s, label):
        y = self.y(s)
        self.out['pinGates'].append({
            'id': self.id('pin'), 'index': 0.0, 's': r2(s), 'lateral': 0.0, 'groundY': r2(y),
            'postHalfSpan': 5.6, 'clearWidth': 10.4, 'clearHeight': 7.87, 'pos': self.pt(s, 0),
            'yaw': self.yaw(s), 'color': self.col(), 'label': label, 'elevated': y > 0.35})

    def ring(self, s, label, lane=0, high=False):
        lat, y = LANE * lane, self.y(s)
        cy = 4.65 if high else 2.65
        o = {'id': self.id('boost'), 'index': 0.0, 's': r2(s), 'lateral': r2(lat), 'yOffset': cy,
             'groundY': r2(y), 'bottomY': r2(y + (2.0 if high else 0.0)), 'ringCenterY': r2(y + cy),
             'elevatedOverTraffic': bool(high), 'radius': 2.4, 'pos': self.pt(s, lat, cy), 'yaw': self.yaw(s),
             'color': self.col(), 'label': label, 'speedBoostMps': 6.0, 'bonusKv': 2.5, 'bonusPts': 850.0}
        if high:
            pl = 5.9 if lane >= 0 else -5.9
            q = self.pt(s, pl)
            o.update({'pierLateral': pl, 'pierX': q[0], 'pierZ': q[2]})
        self.out['boostRings'].append(o)

    def rail(self, s, lane, length, high):
        """high: 4 m street rail (jump on); otherwise a low rail on the deck."""
        lat = LANE * lane
        n = max(6, int(length / 5))
        pts = []
        for i in range(n + 1):
            u = i / n
            dy = (3.85 + 0.28 * math.sin(math.pi * u)) if high else (0.65 + 0.1 * math.sin(math.pi * u))
            pts.append(self.pt(s + length * u, lat, dy))
        pl = (5.9 if lat > 0 else -5.9) if high else lat
        posts = []
        m = max(3, int(length / 11))
        for i in range(m + 1):
            u = i / m
            ss = s + length * u
            q, p = self.pt(ss, lat), self.pt(ss, pl)
            y = self.y(ss)
            posts.append({'u': round(u, 3), 'x': p[0], 'yBase': r2(y), 'yTop': r2(pts[int(round(u * n))][1]),
                          'z': p[2], 'pierLateral': pl, 'railX': q[0], 'railZ': q[2], 'cantilevered': bool(high)})
        o = {'id': self.id('rail'), 'kind': 'street_rail' if high else 'yamanote_sky_rail',
             'heroRailLaunch': False, 'ignitesGoogleSign': False, 'startS': r2(s), 'endS': r2(s + length),
             'lateral': r2(lat), 'laneIndex': float(lane), 'pierLateral': r2(pl), 'points': pts, 'posts': posts}
        self.out['grindRails'].append(o)
        return o

    def wall(self, s, side, length, label):
        """Wall run -> 14 m aerial transfer -> low rail."""
        off = 5.6
        pts = [self.pt(s + length * i / 7, side * off, 2.6) for i in range(8)]
        _, h = self.rt.at(s + length / 2)
        right = (-h[1], h[0])
        w = {'id': self.id('wall'), 'startS': r2(s), 'endS': r2(s + length), 'side': float(side),
             'lateralOffset': off, 'height': 4.6,
             'normal': [round(-right[0] * side, 3), 0.0, round(-right[1] * side, 3)], 'points': pts}
        e, land = s + length, s + length + 14
        ra = self.rail(land, side, 46, False)
        w['transfersToRailId'] = ra['id']
        self.out['wallRuns'].append(w)
        self.out['wallToRailTransfers'].append({
            'id': self.id('transfer'), 'index': 0.0, 'label': label, 'wallRunId': w['id'], 'railId': ra['id'],
            'launchS': r2(e), 'landS': r2(land), 'jumpGapM': 14.0, 'side': float(side),
            'lateralFrom': side * 4.4, 'lateralTo': side * LANE, 'launchPos': self.pt(e, side * 4.4, 2.8),
            'apexPos': self.pt(e + 7, side * 4.0, 4.4), 'landPos': ra['points'][0], 'bonusKv': 3.5,
            'speedBoostMps': 5.0, 'bonusPts': 1200.0})
        return ra['endS']

    def sparks(self, a, b, lane0, lane1=None, dy=0.95, step=3.2):
        lane1 = lane0 if lane1 is None else lane1
        n = max(1, int((b - a) / step))
        for i in range(n + 1):
            u = i / n
            e = u * u * (3 - 2 * u)
            self.out['sparks'].append([r2(a + (b - a) * u), r2(LANE * (lane0 + (lane1 - lane0) * e)), r2(dy)])

    def spark_arc(self, s, lane, span=16.0, apex=2.1, base=0.0):
        for i in range(6):
            u = i / 5
            self.out['sparks'].append([r2(s - span / 2 + span * u), r2(LANE * lane),
                                       r2(base + 0.95 + apex * 4 * u * (1 - u))])

    # -------------------------------------------------------------- blocks
    def step_lane(self, gap):
        """Next solution lane, reachable within `gap` metres."""
        reach = 1 if gap < 26 else 2
        opts = [l for l in (-1, 0, 1) if abs(l - self.lane) <= reach]
        w = [0.55 if l == self.lane else 1.0 for l in opts]
        t = sum(w)
        return opts[int(self.rng.choice(len(opts), p=[x / t for x in w]))]

    def row(self, s, gap, hard):
        """One solvable row across all lanes."""
        rng = self.rng
        prev, lane = self.lane, self.step_lane(gap)
        act = rng.random()
        jump_ok = self.flat(s - 6, s + 6)
        action = 'run' if act > 0.24 + 0.3 * hard or not jump_ok else ('jump' if rng.random() < 0.55 else 'slide')
        self.sparks(s - gap + 7, s - 7, prev, lane)
        if action == 'jump':
            self.barrier(s, lane)
            self.spark_arc(s, lane)
        elif action == 'slide':
            self.bar(s, lane)
        else:
            self.sparks(s - 2, s + 3, lane)
        for l in (-1, 0, 1):
            if l == lane:
                continue
            # neighbours are blocked most of the time; more often when hard
            if rng.random() < 0.62 + 0.3 * hard:
                (self.barrier if rng.random() < 0.6 or not jump_ok else self.bar)(s, l)
        self.lane = lane
        self.n['rows'] += 1

    def gauntlet(self, a, b, hard):
        s = a
        while s < b:
            gap = float(self.rng.uniform(27, 34)) - 8 * hard
            if self.clear(s - 4, s + 4):
                if self.rng.random() < 0.09 and self.flat(s - 8, s + 8) and s + 20 < b:
                    self.arch(s)
                    self.sparks(s - gap + 6, s + 6, self.lane, dy=0.6)
                    self.n['rows'] += 1
                else:
                    self.row(s, gap, hard)
            s += gap

    def yard(self, a, b, hard):
        """Parked carriages: two lanes blocked, ramps lead onto the roofs."""
        rng = self.rng
        s = a + 6
        while s + self.car_len + 12 < b:
            cars = int(rng.integers(1, 4))
            while cars > 1 and s + cars * self.car_len + 12 > b:
                cars -= 1
            L = cars * self.car_len
            if not (self.clear(s - 6, s + L + 6) and self.flat(s, s + L) and
                    self.straight(s, s + min(L, 2 * self.car_len))):
                self.row(s, 24, hard)
                s += 24
                continue
            free = self.step_lane(24)
            others = [l for l in (-1, 0, 1) if l != free]
            ramp_lane = others[int(rng.integers(2))]
            both = rng.random() < 0.55 + 0.35 * hard
            for l in others:
                if l == ramp_lane or both:
                    off = 0.0 if l == ramp_lane else float(rng.uniform(0, 6))
                    n = cars if l == ramp_lane else max(1, cars - int(rng.integers(0, 2)))
                    self.platform(s + off, l, n, ramp=(l == ramp_lane))
            # roof line of sparks rewards taking the ramp
            self.sparks(s + 7, s + L - 1, ramp_lane, dy=self.car_h + 0.95, step=2.8)
            self.sparks(s - 16, s - 3, self.lane, free)
            self.lane = free
            # the open lane still asks for a jump / slide alongside long sets
            q = s + 15
            while q < s + L - 5:
                if rng.random() < 0.55 + 0.35 * hard:
                    if rng.random() < 0.6:
                        self.barrier(q, free)
                        self.spark_arc(q, free)
                    else:
                        self.bar(q, free)
                q += float(rng.uniform(19, 25))
            self.n['rows'] += 1
            s += L + float(rng.uniform(17, 23))

    def block(self, kind, a, b, name, hard):
        # the opening ring already pulls the runner towards the rail / wall
        side = 1 if self.rng.random() < 0.5 else -1
        lead = side if kind in ('rail', 'combo') else self.lane
        self.gate(a + 4, name)
        if self.clear(a + 12, a + 20):
            self.ring(a + 16, f'{name} OVERDRIVE', lane=lead)
        body, end = a + 32, b - 5
        if kind == 'traffic':
            # cars roll on at 6.5 m/s, so the first pack is met ~50 m past its
            # spawn point: start the block early
            self.out['trafficBlocks'].append([r2(a - 14), r2(b)])
        elif kind == 'trains':
            self.out['trainBlocks'].append([r2(a + 20), r2(b)])
            s = body
            while s < end:  # centre lane keeps the runner jumping and sliding
                if self.clear(s - 4, s + 4):
                    (self.barrier if self.rng.random() < 0.6 else self.bar)(s, 0)
                    self.sparks(s - 14, s - 6, 0)
                s += float(self.rng.uniform(26, 36))
            self.lane = 0
        elif kind == 'yard':
            self.yard(body, end, hard)
        elif kind == 'slide':
            s, k = body, 0
            while s < end:
                if self.clear(s - 8, s + 8) and self.flat(s - 8, s + 8) and k % 3 == 0:
                    self.arch(s)
                    self.sparks(s - 12, s + 6, self.lane, dy=0.6)
                    self.n['rows'] += 1
                elif self.clear(s - 4, s + 4):
                    self.row(s, 24, hard)
                s += 25 - 3 * hard
                k += 1
        elif kind == 'rail':
            lane = side
            high = self.y(a) < 0.35
            L = 46.0 if high else 70.0
            if self.clear(body, body + L + 10):
                ra = self.rail(body + 6, lane, L, high)
                s = ra['startS'] + 12
                while s < ra['endS'] - 4:
                    for l in (-1, 0, 1):
                        if l != lane:
                            (self.barrier if self.rng.random() < 0.6 else self.bar)(s, l)
                    self.n['rows'] += 1
                    s += 19
                self.lane = lane
                self.gauntlet(ra['endS'] + 26, end, hard)
            else:
                self.gauntlet(body, end, hard)
        elif kind == 'combo':
            if self.clear(body, body + 130):
                e = self.wall(body + 4, side, 44, f'{name} AERIAL TRANSFER')
                self.lane = side
                self.gauntlet(e + 26, end, hard)
            else:
                self.gauntlet(body, end, hard)
        else:
            self.gauntlet(body, end, hard)

    def layout(self, a, b, kinds, name_at, hard0=0.0, hard1=1.0):
        s, k = a, 0
        while s + 110 < b:
            kind = kinds[k % len(kinds)]
            L = float(self.rng.uniform(210, 240) if kind in ('rail', 'combo', 'yard', 'trains') else self.rng.uniform(165, 205))
            e = min(b, s + L)
            if b - e < 110:
                e = b
            hard = hard0 + (hard1 - hard0) * ((s - a) / max(1.0, b - a))
            if e - s < 190 and kind in ('rail', 'combo'):
                kind = 'gauntlet'
            if kind in ('traffic', 'trains') and not self.clear(s - 14, e):
                kind = 'gauntlet'
            self.block(kind, s, e, name_at(s + 20), hard)
            s, k = e, k + 1

    def report(self):
        o = self.out
        return ', '.join(f'{len(o[k])} {k}' for k in KEYS if o[k]) + f' | {self.n["rows"]} rows'


# ------------------------------------------------------------ pacing pass
def tighten(pop, a, b, hard, gates=(), extra_rings=(), max_gap=40.0, spacing=30.0):
    """Closes the lulls the block layout leaves (block lead-ins, the stretch
    under the viaduct, the join to the Shibuya finale): every gap longer than
    `max_gap` metres between two hazards gets evenly spaced rows that leave
    the lane open which the sparks / the next element ask for."""
    o, rng, lane_w = pop.out, pop.rng, 3.6
    solid = [(e['s'], e['s'], 0, 0) for k in ('streetBarriers', 'lowBars', 'slidePortals') for e in o[k]]
    solid += [(e['s0'] - (e['rampLength'] if e['ramp'] else 0), e['s1'], 14, 20) for e in o['platforms']]
    solid += [(e['startS'], e['endS'], 16, 27) for e in o['grindRails'] + o['wallRuns']]
    # rows stay behind the first cars of a traffic block and out of the way of
    # the last trains, which run on a little past the start of their block
    solid += [(t[0] + 2, t[1] + 14, 0, 8) for t in o['trafficBlocks']]
    solid += [(t[0] - 4, t[1] + 4, 0, 6) for t in o['trainBlocks']]
    solid = sorted([(a, a, 0, 0), (b, b, 16, 0)] + [e for e in solid if a < e[1] and e[0] < b])
    rings = [(e['s'], round(e['lateral'] / lane_w)) for e in [*o['boostRings'], *extra_rings]
             if not e['elevatedOverTraffic']]
    doors = [e['s'] for e in [*o['pinGates'], *gates]]
    guides = [(e['startS'], round((e.get('lateral') or e.get('side', 0) * lane_w) / lane_w))
              for e in o['grindRails'] + o['wallRuns']]
    added, end, lead_out = 0, solid[0][1], 0
    for s0, s1, lead_in, out_m in solid[1:]:
        gap = s0 - end
        if gap > max_gap:
            lo, hi = end + max(lead_out, 18), s0 - max(lead_in, 16)
            n = max(1, math.ceil(gap / spacing) - 1)
            for i in range(n):
                s = min(max(end + gap * (i + 1) / (n + 1), lo), hi) if hi > lo else (lo + hi) / 2
                near = min(rings, key=lambda r: abs(r[0] - s), default=(1e9, 0))
                if abs(near[0] - s) < 6:  # never inside a boost ring
                    s = near[0] - 6 if near[0] - 6 >= lo else near[0] + 6
                if any(abs(d - s) < 2.5 for d in doors):
                    s += 5
                # open lane: the boost ring's, else where the sparks already run,
                # else the next rail / wall
                trail = [q for q in o['sparks'] if q[2] < 1.6 and -6 < q[0] - s < 26]
                ahead = [g for g in guides if 0 < g[0] - s < 45]
                if abs(near[0] - s) < 14:
                    lane = near[1]
                elif trail:
                    lane = round(min(trail, key=lambda q: abs(q[0] - s))[1] / lane_w)
                elif ahead:
                    lane = min(ahead)[1]
                else:
                    lane = int(rng.integers(-1, 2))
                for l in (-1, 0, 1):
                    if l != lane and rng.random() < 0.7 + 0.3 * hard:
                        (pop.barrier if rng.random() < 0.6 else pop.bar)(s, l)
                # one trail only: sparks that now lead into a blocked lane go
                o['sparks'] = [q for q in o['sparks']
                               if not (abs(q[0] - s) < 5 and q[2] < 1.6 and abs(q[1] - lane_w * lane) > 1.6)]
                if not any(abs(q[0] - s) < 6 and abs(q[1] - lane_w * lane) < 1 for q in trail):
                    pop.sparks(s - 9, s + 6, lane)
                pop.n['rows'] += 1
                added += 1
        if s1 >= end:
            end, lead_out = s1, out_m
    # nothing collectible inside the added obstacles
    def buried(q):
        return any(abs(e['s'] - q[0]) < 1.2 and abs(e['lateral'] - q[1]) < 1.8 and q[2] < 1.3
                   for e in o['streetBarriers'])
    o['sparks'] = [q for q in o['sparks'] if not buried(q)]
    # Cars roll on at 6.5 m/s while the runner closes in, so the first pack of
    # a block is met ~50 m past its spawn point: spawn it right after the last
    # row instead of behind the ring.
    hz = [e['s'] for k in ('streetBarriers', 'lowBars', 'slidePortals') for e in o[k]]
    hz += [e['s1'] for e in o['platforms']] + [e['endS'] for e in o['grindRails']]
    for t in o['trafficBlocks']:
        t[0] = r2(min(t[0], max([h for h in hz if h < t[0] + 14], default=a) + 5 - 14))
    print(f'pacing: {added} rows added in the lulls', file=sys.stderr)


def dress_combos(pop):
    """Makes the acrobatic lines worth it: sparks along every wall, transfer
    arc and rail, and rows in the other two lanes beside a wall run and its
    landing rail. Whatever the generator already put there is left alone."""
    o, lane_w = pop.out, 3.6

    def line(a, b, lat, dy, step=4.0):
        if any(a < q[0] < b and abs(q[1] - lat) < 1.2 and abs(q[2] - dy) < 1.0 for q in o['sparks']):
            return
        n = max(1, int((b - a) / step))
        o['sparks'] += [[r2(a + (b - a) * i / n), r2(lat), r2(dy)] for i in range(n + 1)]

    def flank(s, side):
        for l in (0, -side):
            if not any(e['laneIndex'] == l and abs(e['s'] - s) < 13 for k in ('streetBarriers', 'lowBars') for e in o[k]):
                (pop.barrier if pop.rng.random() < 0.6 else pop.bar)(s, l)

    rails = {e['id']: e for e in o['grindRails']}
    for e in rails.values():  # height = hero's chest on the rail
        line(e['startS'] + 3, e['endS'] - 3, e['lateral'], 5.0 if e['kind'] == 'street_rail' else 1.7)
    for w in o['wallRuns']:
        side, a, b, ra = int(w['side']), w['startS'], w['endS'], rails[w['transfersToRailId']]
        line(a + 9, b - 2, side * 4.7, 4.9)
        o['sparks'] += [[r2(b + 14 * u), r2(side * (4.5 - 0.8 * u)), dy] for u, dy in ((0.25, 5.5), (0.5, 5.3), (0.75, 4.0))]
        for s in (a + 12, a + 33, ra['startS'] + 2, ra['startS'] + 24):
            flank(s, side)
    # trains only fill the outer lanes: no holes in the centre lane either
    for a, b in o['trainBlocks']:
        at = sorted(e['s'] for k in ('streetBarriers', 'lowBars') for e in o[k] if e['laneIndex'] == 0 and a + 5 < e['s'] < b)
        for p, q in zip([a - 8] + at, at + [b + 6]):
            if q - p > 42:
                (pop.barrier if pop.rng.random() < 0.6 else pop.bar)((p + q) / 2, 0)


def break_lanes(pop, a, b, max_free=80.0):
    """No lane stays empty for long: where one can be held for more than
    `max_free` metres, the nearest existing row also gets a barrier (jump) or
    bar (slide) in that lane, with the sparks bent over / under it."""
    o, lane_w, added = pop.out, 3.6, 0
    pts = ('streetBarriers', 'lowBars')
    for lane in (-1, 0, 1):
        for _ in range(60):
            busy = [(e['s'], e['s']) for k in pts for e in o[k] if e['laneIndex'] == lane]
            busy += [(e['s'], e['s']) for e in o['slidePortals']]
            busy += [(e['s0'] - (e['rampLength'] if e['ramp'] else 0), e['s1']) for e in o['platforms']
                     if e['laneIndex'] == lane]
            busy += [(e['startS'], e['endS']) for e in o['grindRails'] if e['laneIndex'] == lane]
            busy += [(e['startS'], e['endS']) for e in o['wallRuns'] if e['side'] == lane]
            busy += [(t[0] + 14, t[1] + 12) for t in o['trafficBlocks']]
            busy += [(t[0] - 28, t[1] + 4) for t in o['trainBlocks'] if lane]
            busy = sorted([(a, a), (b, b)] + [e for e in busy if a < e[1] and e[0] < b])
            rows = {e['s'] for k in pts for e in o[k]}
            pick, cur = None, busy[0][1]
            for s0, s1 in busy[1:]:
                if s0 - cur > max_free:
                    near = [s for s in rows if cur + 24 < s < s0 - 24] or [r2((cur + s0) / 2)]
                    ok = [s for s in near if not any(
                        -5 < s - r['s'] < 14 and abs(r['lateral'] - lane_w * lane) < 3 for r in o['boostRings'])]
                    if ok:
                        pick = min(ok, key=lambda s: abs(s - (cur + s0) / 2))
                        break
                cur = max(cur, s1)
            if pick is None:
                break
            jump = pop.flat(pick - 6, pick + 6) and pop.rng.random() < 0.6
            n = len(o['sparks'])
            o['sparks'] = [q for q in o['sparks']
                           if not (abs(q[0] - pick) < 9 and q[2] < 2.2 and abs(q[1] - lane_w * lane) < 1.8)]
            (pop.barrier if jump else pop.bar)(pick, lane)
            if len(o['sparks']) < n:
                if jump:
                    pop.spark_arc(pick, lane)
                else:
                    pop.sparks(pick - 7, pick + 6, lane, dy=0.6)
            added += 1
    print(f'pacing: {added} idle lanes broken up', file=sys.stderr)


def polish(pop, a, b, hard=0.75):
    """Pacing passes to run once every layout() of a level is in place."""
    tighten(pop, a, b, hard)
    dress_combos(pop)
    break_lanes(pop, a, b)


MOVER_MIX = ['laser', 'roll', 'swing', 'pit', 'drop', 'piston', 'cross']


def animate(pop, a, b, allow=lambda kind, s: True, gates=(), rings=(), every=44.0):
    """Turns plain rows of barriers and bars into moving obstacles, about one
    every `every` metres. The lane the sparks run in stays the way through
    (free, or a jump / slide across the whole track), so a level that could be
    solved before still can. Each kind keeps clear of what it would hit."""
    o, lane_w = pop.out, LANE
    rng = np.random.default_rng(int(a * 7 + b * 13) + len(o['sparks']))
    rows = defaultdict(list)
    for k in ('streetBarriers', 'lowBars'):
        for e in o[k]:
            if a <= e['s'] <= b:
                rows[e['s']].append((k, e))
    single = [e['s'] for k in ('streetBarriers', 'lowBars', 'slidePortals') for e in o[k]]
    busy = [(e['s0'] - (e['rampLength'] if e['ramp'] else 0) - 20, e['s1'] + 16) for e in o['platforms']]
    busy += [(e['startS'] - 16, e['endS'] + 22) for e in o['grindRails'] + o['wallRuns']]
    busy += [(t[0] - 8, t[1] + 34) for t in o['trafficBlocks']]
    busy += [(t[0] - 45, t[1] + 30) for t in o['trainBlocks']]
    points = [(e['s'], 13) for e in [*o['boostRings'], *rings]] + [(e['s'], 9) for e in [*o['pinGates'], *gates]]
    count, last_s = {k: 0 for k in MOVER_MIX}, a - 200
    recent = []
    for s in sorted(rows):
        if s - last_s < every * 0.42:
            continue
        near = sorted(abs(q - s) for q in single if abs(q - s) > 0.05)
        if (near and near[0] < 15) or any(p <= s <= q for p, q in busy) or any(abs(q - s) < r for q, r in points):
            continue
        if not pop.clear(s - 12, s + 16):
            continue
        trail = [q for q in o['sparks'] if abs(q[0] - s) < 11 and q[2] < 3.2]
        if trail:
            lane = round(min(trail, key=lambda q: abs(q[0] - s))[1] / lane_w)
        else:
            free = [l for l in (-1, 0, 1) if l not in [e['laneIndex'] for _, e in rows[s]]]
            lane = free[int(rng.integers(len(free)))] if free else 0
        lane = max(-1, min(1, lane))
        flat, street = pop.flat(s - 8, s + 14), pop.y(s) < 0.05
        ahead = min([q - s for q in single if q > s + 0.05], default=40)
        ok = {
            'laser': True, 'drop': flat, 'pit': flat and ahead > 21, 'piston': True,
            'swing': lane != 0 and pop.straight(s - 40, s + 4, 2.2),
            'roll': ahead > 17 and pop.straight(s - 45, s + 14, 2.4),
            'cross': lane != 0 and street and flat and pop.straight(s - 40, s + 4, 2.2),
        }
        kinds = [k for k in MOVER_MIX if ok[k] and k not in recent[-2:] and allow(k, s)]
        if not kinds or rng.random() < 0.06:
            continue
        kind = min(kinds, key=lambda k: count[k] + rng.random() * 0.9)
        m = {'id': pop.id('mover'), 'kind': kind, 's': r2(s), 'groundY': r2(pop.y(s)), 'pos': pop.pt(s, 0),
             'yaw': pop.yaw(s)}
        others = [l for l in (-1, 0, 1) if l != lane]
        arc = slide = False
        if kind in ('swing', 'piston', 'cross'):
            m['safe'] = lane
        elif kind == 'laser':
            m['high'] = slide = bool(count[kind] % 2)
            arc = not slide
        elif kind == 'drop':
            rng.shuffle(others)
            m['lanes'] = [int(l) for l in others]
        elif kind == 'roll':
            m['lane'] = int(others[int(rng.integers(2))])
            # later ones swerve on their way
            m['from'] = m['lane'] if count[kind] < 2 or rng.random() < 0.4 else int(rng.integers(-1, 2))
            m['travel'] = r2(min(16.0, ahead - 3))
        elif kind == 'pit':
            m['length'] = 5.5
            arc = True
        o['movers'].append(m)
        count[kind] += 1
        recent.append(kind)
        last_s = s
        gone = {id(e) for _, e in rows[s]}
        for k in ('streetBarriers', 'lowBars'):
            o[k] = [e for e in o[k] if id(e) not in gone]
        if kind == 'roll':  # the third lane keeps what stood there
            for k, e in rows[s]:
                if e['laneIndex'] not in (lane, m['lane'], m['from']):
                    o[k].append(e)
        # the spark trail shows the way through
        mid = s + m.get('length', 0) / 2
        o['sparks'] = [q for q in o['sparks'] if not (abs(q[0] - mid) < 9.5 and q[2] < 3.4)]
        if arc:
            pop.spark_arc(mid, lane, span=15.0)
        else:
            pop.sparks(s - 8, s + 7, lane, dy=0.6 if slide else 0.95)
    print('movers: ' + ', '.join(f'{v} {k}' for k, v in count.items()), file=sys.stderr)


STREET_MIX = ['gauntlet', 'yard', 'traffic', 'rail', 'slide', 'yard', 'gauntlet', 'traffic', 'combo']
DECK_MIX = ['gauntlet', 'trains', 'yard', 'rail', 'trains', 'slide', 'combo', 'yard']

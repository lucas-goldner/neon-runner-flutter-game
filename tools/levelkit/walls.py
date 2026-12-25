"""Keeps walls of neighbouring OpenStreetMap buildings from flickering."""
import math
from collections import defaultdict


def _pairs(buildings):
    """Pairs of buildings with walls in the same plane, facing the same way."""
    walls, grid = [], defaultdict(list)
    for i, b in enumerate(buildings):
        fp = b['footprint']
        n = len(fp)
        area = sum(fp[k][0] * fp[(k + 1) % n][1] - fp[(k + 1) % n][0] * fp[k][1] for k in range(n))
        for k in range(n):
            p, q = fp[k], fp[(k + 1) % n]
            dx, dz = q[0] - p[0], q[1] - p[1]
            m = math.hypot(dx, dz)
            if m < 1.5:
                continue
            dx, dz = (dx / m, dz / m) if area >= 0 else (-dx / m, -dz / m)
            off = dx * p[1] - dz * p[0]
            t = sorted((p[0] * dx + p[1] * dz, q[0] * dx + q[1] * dz))
            ang = round(math.atan2(dz, dx) * 40)
            for a in (ang, ang + 1):
                for o in (math.floor(off * 2), math.floor(off * 2) + 1):
                    grid[a, o].append(len(walls))
            walls.append((i, dx, dz, off, *t))
    out = set()
    for ks in grid.values():
        for x, a in enumerate(ks):
            for c in ks[x + 1:]:
                A, C = walls[a], walls[c]
                if A[0] != C[0] and A[1] * C[1] + A[2] * C[2] > 0.9995 and abs(A[3] - C[3]) < 0.1 and \
                        min(A[5], C[5]) - max(A[4], C[4]) > 1:
                    out.add((min(A[0], C[0]), max(A[0], C[0])))
    return out


def separate(buildings, pull=0.22):
    """Pulls the smaller building of every such pair in by a hand's width.
    Returns how many were moved."""
    moved = set()
    for _ in range(10):
        pairs = _pairs(buildings)
        if not pairs:
            break
        for i in {i if buildings[i]['area'] < buildings[j]['area'] else j for i, j in pairs}:
            b = buildings[i]
            fp = b['footprint']
            cx, cz = sum(p[0] for p in fp) / len(fp), sum(p[1] for p in fp) / len(fp)
            half = max(1.0, min(max(abs(p[k] - c) for p in fp) for k, c in ((0, cx), (1, cz))))
            f = 1 - min(0.2, pull / half)
            b['footprint'] = [[round(cx + (p[0] - cx) * f, 2), round(cz + (p[1] - cz) * f, 2)] for p in fp]
            moved.add(i)
    return len(moved)

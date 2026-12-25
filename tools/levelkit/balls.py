"""Rolling and swinging hazards of the first six cities (`roller`, `swinger`
in the level kit; format in README.md). Newer cities keep theirs in their own
folder."""
import math


def _ico():
    g = (1 + 5 ** 0.5) / 2
    k = 1 / math.hypot(1, g)
    v = []
    for a in (-1, 1):
        for b in (-g, g):
            v += [(0, a * k, b * k), (a * k, b * k, 0), (b * k, 0, a * k)]
    return v


def _on(d, r):
    return [round(c * r, 3) for c in d]


def _fib(n):
    """n even directions over a sphere."""
    out = []
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        q = math.sqrt(1 - y * y)
        a = i * math.pi * (3 - 5 ** 0.5)
        out.append((math.cos(a) * q, y, math.sin(a) * q))
    return out


def _ball(r, color, emissive, glow, **kw):
    return {'shape': 'sphere', 'pos': [0, 0, 0], 'r': r, 'color': color, 'emissive': emissive, 'glow': glow,
            'seg': 24, 'rings': 14, **kw}


def _hoop(r, tube, axis, color, glow=1.4, pos=(0, 0, 0), emissive=None):
    return {'shape': 'torus', 'pos': list(pos), 'r': r, 'tube': tube, 'axis': axis, 'color': color,
            'emissive': emissive or color, 'glow': glow, 'seg': 28}


def _football():
    parts = [_ball(1.15, '#F4F6F8', '#DCE8F5', 0.45)]
    for d in _ico():
        parts.append({'shape': 'sphere', 'pos': _on(d, 0.8), 'r': 0.41, 'color': '#0B2A5B', 'emissive': '#1746A0',
                      'glow': 0.4, 'seg': 10, 'rings': 8})
    parts.append(_hoop(1.13, 0.035, 'x', '#27E08A', 1.6))
    return dict(name='FOOTBALL', radius=1.15, parts=parts)


def _samba_drum():
    parts = [{'shape': 'cylinder', 'pos': [0, -1.0, 0], 'r': 1.18, 'height': 2.0, 'color': '#1746C8',
              'emissive': '#2B6BFF', 'glow': 0.5, 'seg': 24},
             {'shape': 'cylinder', 'pos': [0, 1.0, 0], 'r': 1.08, 'height': 0.05, 'color': '#FFF4DC',
              'emissive': '#FFE9B8', 'glow': 0.9, 'seg': 24},
             {'shape': 'cylinder', 'pos': [0, -1.06, 0], 'r': 1.08, 'height': 0.06, 'color': '#FFF4DC',
              'emissive': '#FFE9B8', 'glow': 0.9, 'seg': 24}]
    for y in (-0.98, 0.98):
        parts.append(_hoop(1.2, 0.08, 'y', '#FFD23F', 1.5, (0, y, 0)))
    parts.append(_hoop(1.2, 0.06, 'y', '#27E08A', 1.6))
    parts.append({'shape': 'box', 'pos': [0, 0, 0], 'size': [0.07, 1.8, 0.07], 'color': '#DDE6F0', 'metal': 0.7,
                  'emissive': '#DDE6F0', 'glow': 0.6, 'around': {'n': 12, 'r': 1.21}})
    return dict(name='SAMBA DRUM', radius=1.3, parts=parts)


def _doughnut():
    def ring(tube, x, color, em, glow):
        return {'shape': 'torus', 'pos': [x, 0, 0], 'r': 0.72, 'tube': tube, 'axis': 'x', 'color': color,
                'emissive': em, 'glow': glow, 'seg': 32, 'sides': 12}
    parts = [ring(0.43, 0, '#C98446', '#E39A50', 0.35), ring(0.41, 0.09, '#FF5FA8', '#FF4FA0', 0.6),
             ring(0.41, -0.09, '#FF5FA8', '#FF4FA0', 0.6)]
    cols = ['#FFE14A', '#35E0FF', '#FFFFFF', '#5BFF9C', '#FF8A3D']
    for i in range(30):
        a = 2 * math.pi * i / 15 + (i // 15) * 0.2
        r = 0.72 + 0.2 * math.sin(i * 2.4)
        sg = 1 if i < 15 else -1
        x = sg * (0.09 + math.sqrt(max(0.0, 0.41 ** 2 - (r - 0.72) ** 2)))
        parts.append({'shape': 'box', 'pos': [round(x, 3), round(r * math.sin(a), 3), round(r * math.cos(a), 3)],
                      'size': [0.07, 0.08, 0.2] if i % 2 else [0.07, 0.2, 0.08], 'color': cols[i % 5],
                      'emissive': cols[i % 5], 'glow': 1.3})
    return dict(name='GIANT DOUGHNUT', radius=1.15, parts=parts)


def _big_apple():
    parts = [{'shape': 'sphere', 'pos': [sx * 0.24, 0, sz * 0.24], 'radii': [1.16, 1.24, 1.16], 'color': '#D31225',
              'emissive': '#FF2438', 'glow': 0.5, 'seg': 20, 'rings': 12} for sx in (-1, 1) for sz in (-1, 1)]
    parts += [{'shape': 'cylinder', 'pos': [0, 1.02, 0], 'r': 0.09, 'height': 0.5, 'color': '#5A3718', 'seg': 8},
              {'shape': 'sphere', 'pos': [0.42, 1.36, 0], 'radii': [0.46, 0.08, 0.22], 'color': '#36D24A',
               'emissive': '#46FF62', 'glow': 1.2, 'seg': 12, 'rings': 6},
              {'shape': 'sphere', 'pos': [-0.62, 0.55, -0.98], 'radii': [0.2, 0.3, 0.12], 'color': '#FFFFFF',
               'emissive': '#FFE3E3', 'glow': 1.3, 'seg': 10, 'rings': 6}]
    return dict(name='BIG APPLE', radius=1.4, parts=parts)


def _barrel():
    parts = []
    n = 18
    for i in range(n):  # staves, bulging in the middle
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        col = ['#A5622B', '#8C5122', '#B87033'][i % 3]
        for x0, x1, r0, r1 in ((-1.3, -0.45, 0.8, 1.0), (-0.45, 0.45, 1.0, 1.0), (0.45, 1.3, 1.0, 0.8)):
            parts.append({'shape': 'beam', 'from': [x0, round(r0 * c, 3), round(r0 * s, 3)],
                          'to': [x1, round(r1 * c, 3), round(r1 * s, 3)], 'thick': 0.3, 'color': col,
                          'emissive': '#D9823A', 'glow': 0.3})
    for x, r in ((-1.18, 0.95), (-0.5, 1.13), (0.5, 1.13), (1.18, 0.95)):
        parts.append(_hoop(r, 0.06, 'x', '#FFC94A', 1.3, (x, 0, 0)))
    for x in (-1.2, 1.2):
        parts.append({'shape': 'sphere', 'pos': [x, 0, 0], 'radii': [0.1, 0.86, 0.86], 'color': '#7A431B',
                      'emissive': '#A35A26', 'glow': 0.3, 'seg': 16, 'rings': 8})
    return dict(name='OAK BARREL', radius=1.15, parts=parts)


def _great_bell():
    gold = {'color': '#B8862B', 'emissive': '#FFB52E', 'metal': 0.5, 'rough': 0.35}
    parts = [{'shape': 'cylinder', 'pos': [0, -1.15, 0], 'rBottom': 1.42, 'rTop': 1.05, 'height': 0.55, 'seg': 28,
              'glow': 0.55, **gold},
             {'shape': 'cylinder', 'pos': [0, -0.6, 0], 'rBottom': 1.05, 'rTop': 0.82, 'height': 1.3, 'seg': 28,
              'glow': 0.45, **gold},
             {'shape': 'sphere', 'pos': [0, 0.7, 0], 'radii': [0.82, 0.5, 0.82], 'half': True, 'seg': 28, 'glow': 0.5,
              **gold},
             _hoop(1.42, 0.09, 'y', '#FFD36B', 1.3, (0, -1.15, 0)), _hoop(1.05, 0.05, 'y', '#FFD36B', 1.1, (0, -0.6, 0)),
             _hoop(0.84, 0.05, 'y', '#FFD36B', 1.1, (0, 0.62, 0)), _hoop(0.2, 0.07, 'z', '#8A6A2A', 0.4, (0, 1.32, 0)),
             {'shape': 'sphere', 'pos': [0, -1.25, 0], 'r': 0.3, 'color': '#FFE9B0', 'emissive': '#FFE0A0', 'glow': 1.8,
              'seg': 14}]
    return dict(name='GREAT BELL', radius=1.5, parts=parts)


def _berliner():
    parts = [{'shape': 'sphere', 'pos': [0, 0, 0], 'radii': [0.92, 1.15, 1.15], 'color': '#C67A2C',
              'emissive': '#E08B35', 'glow': 0.4, 'seg': 24, 'rings': 14},
             {'shape': 'torus', 'pos': [0, 0, 0], 'r': 0.95, 'tube': 0.225, 'axis': 'x', 'color': '#F6DDA8',
              'emissive': '#FFE3AC', 'glow': 0.6, 'seg': 32, 'sides': 8}]
    for sg in (-1, 1):
        parts.append({'shape': 'sphere', 'pos': [sg * 0.8, 0, 0], 'radii': [0.24, 0.42, 0.42], 'color': '#C40F2E',
                      'emissive': '#FF1F45', 'glow': 1.3, 'seg': 14, 'rings': 8})
    for i, (x, y, z) in enumerate(_fib(36)):  # sugar
        parts.append({'shape': 'box', 'pos': [round(x * 0.93, 3), round(y * 1.15, 3), round(z * 1.15, 3)],
                      'size': [0.09, 0.09, 0.09], 'yaw': i * 37 % 90, 'color': '#FFFFFF', 'emissive': '#FFFFFF', 'glow': 1.1})
    return dict(name='JAM DOUGHNUT', radius=1.15, parts=parts)


def _disco_ball():
    parts = [{'shape': 'sphere', 'pos': [0, 0, 0], 'r': 1.34, 'color': '#39435E', 'emissive': '#5A6CA0', 'glow': 0.25,
              'metal': 0.8, 'rough': 0.2, 'seg': 24, 'rings': 14},
             {'shape': 'cylinder', 'pos': [0, 1.3, 0], 'r': 0.28, 'height': 0.24, 'color': '#2A3346', 'metal': 0.7}]
    cols = ['#EAF2FF', '#FF3D9A', '#BFD4FF', '#35E0FF', '#FFFFFF', '#8C5BFF', '#FFE14A']
    for j in range(9):  # mirror tiles, ring by ring
        t = math.radians(-72 + 18 * j)
        r, y = 1.33 * math.cos(t), 1.33 * math.sin(t)
        n = max(3, round(2 * math.pi * r / 0.40 / 3))
        for k in range(3):
            c = cols[(j * 2 + k * 3) % 7]
            a0 = 360 / (3 * n) * k + j * 7
            parts.append({'shape': 'box', 'pos': [0, round(y, 3), 0], 'size': [0.3, 0.33, 0.1], 'color': c,
                          'emissive': c, 'glow': 1.0 if k == 0 else 1.5,
                          'around': {'n': n, 'r': round(r, 3), 'from': round(a0, 1), 'to': round(a0 + 360, 1)}})
    return dict(name='DISCO BALL', radius=1.4, parts=parts)


def _column_drum():
    n = 18
    parts = [{'shape': 'beam', 'from': [-1.25, round(0.98 * math.cos(2 * math.pi * i / n), 3),
                                        round(0.98 * math.sin(2 * math.pi * i / n), 3)],
              'to': [1.25, round(0.98 * math.cos(2 * math.pi * i / n), 3), round(0.98 * math.sin(2 * math.pi * i / n), 3)],
              'thick': 0.25, 'color': '#EBDDC2' if i % 2 else '#D6C4A3', 'emissive': '#FFDCA4', 'glow': 0.42}
             for i in range(n)]
    for x in (-1.25, 1.25):
        parts.append({'shape': 'sphere', 'pos': [x, 0, 0], 'radii': [0.1, 1.06, 1.06], 'color': '#CDB994',
                      'emissive': '#FFD79A', 'glow': 0.35, 'seg': 20, 'rings': 8})
        parts.append(_hoop(1.05, 0.08, 'x', '#FFC56B', 1.2, (x, 0, 0)))
    parts.append(_hoop(1.08, 0.06, 'x', '#FF9A3D', 1.4))
    return dict(name='COLUMN DRUM', radius=1.15, parts=parts)


def _amphora():
    clay = {'color': '#B4522A', 'emissive': '#E8703A', 'glow': 0.45}
    parts = [{'shape': 'sphere', 'pos': [0, -0.15, 0], 'radii': [1.12, 1.2, 1.12], 'seg': 24, 'rings': 14, **clay},
             {'shape': 'cylinder', 'pos': [0, 0.7, 0], 'rBottom': 0.62, 'rTop': 0.4, 'height': 0.55, 'seg': 20, **clay},
             {'shape': 'cylinder', 'pos': [0, 1.2, 0], 'rBottom': 0.42, 'rTop': 0.6, 'height': 0.22, 'seg': 20, **clay},
             {'shape': 'cylinder', 'pos': [0, -1.5, 0], 'rBottom': 0.4, 'rTop': 0.5, 'height': 0.35, 'seg': 16, **clay},
             _hoop(1.12, 0.06, 'y', '#FFD79A', 1.2, (0, -0.15, 0)), _hoop(1.05, 0.05, 'y', '#1B1210', 0.05, (0, 0.24, 0)),
             _hoop(1.04, 0.05, 'y', '#1B1210', 0.05, (0, -0.56, 0)), _hoop(0.6, 0.05, 'y', '#FFD79A', 1.2, (0, 1.42, 0))]
    for sg in (-1, 1):
        parts.append({'shape': 'torus', 'pos': [sg * 0.72, 0.86, 0], 'r': 0.36, 'tube': 0.09, 'axis': 'z', 'seg': 20, **clay})
    return dict(name='AMPHORA', radius=1.45, parts=parts)


def _daruma():
    red = {'color': '#C8141E', 'emissive': '#FF2A2A', 'glow': 0.45}
    parts = [_ball(1.15, red['color'], red['emissive'], red['glow'])]
    for sg in (-1, 1):  # a face on both sides, so one is always coming round
        z = sg * 0.72
        parts += [{'shape': 'sphere', 'pos': [0, 0.18, z], 'radii': [0.72, 0.56, 0.5], 'color': '#FFF1DC',
                   'emissive': '#FFE6C2', 'glow': 0.8, 'seg': 18, 'rings': 10}]
        for sx in (-1, 1):
            parts += [{'shape': 'sphere', 'pos': [sx * 0.3, 0.24, sg * 1.12], 'r': 0.17, 'color': '#0B0B10', 'seg': 12},
                      {'shape': 'box', 'pos': [sx * 0.33, 0.5, sg * 1.1], 'size': [0.4, 0.1, 0.12], 'color': '#0B0B10'},
                      {'shape': 'box', 'pos': [sx * 0.34, -0.08, sg * 1.14], 'size': [0.34, 0.07, 0.1], 'color': '#0B0B10'}]
        parts.append({'shape': 'box', 'pos': [0, -0.5, sg * 1.02], 'size': [0.5, 0.34, 0.12], 'color': '#FFC93C',
                      'emissive': '#FFC93C', 'glow': 1.4})
    for sx in (-1, 1):
        parts.append(_hoop(0.82, 0.05, 'x', '#FFC93C', 1.5, (sx * 0.78, 0, 0)))
    return dict(name='DARUMA', radius=1.15, parts=parts)


def _lantern():
    parts = [{'shape': 'sphere', 'pos': [0, 0, 0], 'radii': [1.2, 1.35, 1.2], 'color': '#E0231C', 'emissive': '#FF3A1E',
              'glow': 0.95, 'seg': 24, 'rings': 14}]
    for i in range(-3, 4):
        y = i * 0.32
        parts.append(_hoop(round(1.2 * math.sqrt(1 - (y / 1.35) ** 2), 3), 0.035, 'y', '#7A0C0C', 0.4, (0, round(y, 2), 0)))
    for y0 in (-1.42, 1.14):
        parts.append({'shape': 'cylinder', 'pos': [0, y0, 0], 'r': 0.66, 'height': 0.28, 'color': '#14141C', 'seg': 20})
    parts += [_hoop(0.68, 0.04, 'y', '#FFC93C', 1.5, (0, 1.16, 0)), _hoop(0.68, 0.04, 'y', '#FFC93C', 1.5, (0, -1.16, 0))]
    for sg in (-1, 1):  # brush strokes
        for x, y, w, h in ((0, 0.42, 0.62, 0.12), (0, 0.02, 0.8, 0.12), (0, 0.0, 0.12, 1.0), (-0.24, -0.38, 0.12, 0.34),
                           (0.24, -0.38, 0.12, 0.34)):
            z = 1.2 * math.sqrt(max(0.05, 1 - (y / 1.35) ** 2 - (x / 1.2) ** 2)) + 0.02
            parts.append({'shape': 'box', 'pos': [x, y, round(sg * z, 3)], 'size': [w, h, 0.1], 'color': '#0D0D12'})
    return dict(name='RED LANTERN', radius=1.45, parts=parts)


ROLLER = dict(sao_paulo=_football(), new_york=_doughnut(), london=_barrel(), berlin=_berliner(), rome=_column_drum(),
              tokyo=_daruma())
SWINGER = dict(sao_paulo=_samba_drum(), new_york=_big_apple(), london=_great_bell(), berlin=_disco_ball(),
               rome=_amphora(), tokyo=_lantern())

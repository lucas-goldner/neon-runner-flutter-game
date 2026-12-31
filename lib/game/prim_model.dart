import 'dart:math' as math;

import 'package:flutter_scene/scene.dart' as fs;
import 'package:vector_math/vector_math.dart' as vm;

import 'mesh_buf.dart';
import 'world_builder.dart' show hexColor, pbr, unlit;

double _d(dynamic v, [double fb = 0]) => (v as num?)?.toDouble() ?? fb;
List<double> _l(dynamic v) => [for (final e in v as List<dynamic>) (e as num).toDouble()];

/// Models described as lists of primitive parts in the level JSON
/// (landmarks, vehicles, carriages). Shapes and keys are documented in
/// `tools/levelkit/README.md`; the tessellation mirrors
/// `citylib.part_faces()`, so the kit's previews match the game.
class PrimModel {
  PrimModel._(this.pieces);

  /// One mesh per distinct material.
  final List<(fs.MeshGeometry, fs.Material)> pieces;

  /// One model at the origin. A [prop] never gets carriage windows or roofs.
  factory PrimModel(List<dynamic> parts, {bool prop = false}) =>
      PrimModel.merged([(parts, vm.Matrix4.identity())], moonlit: false, prop: prop);

  /// Bakes several placed part lists into one model. Colours live in the
  /// vertices, so everything collapses into a few materials: opaque parts by
  /// coarse roughness / metalness, all glowing parts in one unlit mesh (their
  /// moonlight is baked when [moonlit]), and glass per colour.
  factory PrimModel.merged(List<(List<dynamic>, vm.Matrix4)> models,
      {bool moonlit = true, bool prop = false}) {
    final bufs = <String, MeshBuf>{};
    final mats = <String, fs.Material>{};
    for (final (parts, at) in models) {
      for (final p0 in parts) {
        final p = p0 as Map<String, dynamic>;
        final alpha = _d(p['alpha'], 1);
        final em = p['emissive'] as String?;
        final base = hexColor((p['color'] as String?) ?? '#8899AA');
        final rough = _d(p['rough'], 0.62), metal = _d(p['metal'], 0.1);
        final String key;
        // a carriage roof: the runner's floor for long stretches
        final roof = !moonlit && !prop && p['shape'] == 'box' && _l(p['size'])[0] > 2 && _l(p['size'])[2] > 8 &&
            _l(p['pos'])[1] > 2.75;
        if (leafMaterial != null && moonlit && p['shape'] == 'sphere' && base.y > base.x * 1.2 && base.y > base.z * 1.2 &&
            _d(p['glow']) < 1) {
          key = 'leaves';
          mats.putIfAbsent(key, () => leafMaterial!);
          _paint = (_) => _white;
        } else if (alpha < 1) {
          key = 'glass|${p['color']}|$alpha|$em|${p['glow']}';
          mats.putIfAbsent(key, () => _glass(p, alpha));
          _paint = (_) => _white;
        } else if (roof || (em != null && _d(p['glow'], 1) > 0.02)) {
          key = 'glow';
          mats.putIfAbsent(key, () => glowMaterial ?? unlit(_white.clone()));
          final glow = em == null ? 0.0 : _d(p['glow'], 1), e = hexColor(em ?? '#000000', glow);
          // softly lit stone keeps its shape: faces turned away glow less
          // what the shader should make of the part (see model.fmat)
          final dark = base.x + base.y + base.z < 0.09;
          final kind = !moonlit && !prop && dark && glow >= 0.3 && glow < 1
              ? 0.5
              : (moonlit && glow < 0.7 && base.y < base.x * 1.15 && _span(p) > 3.2 ? 0.75 : 1.0);
          final soft = ((1.6 - glow) / 1.2).clamp(0.0, 1.0) * 0.42;
          _paint = (n) {
            final k = 1 - soft * (0.5 - 0.5 * n.dot(_key));
            final sun = moonlit ? math.max(0.0, n.dot(_moon)) * 0.42 : 0.12;
            final sky = 0.5 + 0.5 * n.y;
            return vm.Vector4(
                e.x * k + base.x * (0.03 + 0.05 * sky + sun * 0.72),
                e.y * k + base.y * (0.045 + 0.08 * sky + sun * 0.82),
                e.z * k + base.z * (0.085 + 0.15 * sky + sun),
                roof && n.y > 0.7 ? 0.62 : kind);
          };
        } else {
          final r = rough < 0.4 ? 0.28 : (rough < 0.72 ? 0.58 : 0.85), m = metal > 0.45 ? 0.7 : 0.08;
          key = 'solid|$r|$m';
          mats.putIfAbsent(key, () => pbr(_white.clone(), roughness: r, metallic: m));
          _paint = (_) => base;
        }
        final buf = bufs.putIfAbsent(key, () => MeshBuf()..useColors = true);
        final turn = _turn(p);
        for (final m in _copies(p)) {
          _tessellate(p, buf, turn == null ? at * m : at * m * turn);
        }
      }
    }
    return PrimModel._([
      for (final e in bufs.entries)
        if (!e.value.isEmpty) (e.value.build(), mats[e.key]!),
    ]);
  }

  /// Shader for the glowing parts, set per city before models are built.
  static fs.Material? glowMaterial;

  /// Shader for green spheres, which are tree crowns.
  static fs.Material? leafMaterial;

  /// The second-largest side of a part: how big a face it can show.
  static double _span(Map<String, dynamic> p) {
    switch (p['shape']) {
      case 'box' || 'arch' || 'gable':
        return (_l(p['size'])..sort())[1];
      case 'cylinder':
        return math.min(_d(p['height'], 1), 2 * _d(p['r'], _d(p['rBottom'], 1)));
      case 'prism':
        return _d(p['y1']) - _d(p['y0']);
      default:
        return 0;
    }
  }

  static final vm.Vector4 _white = vm.Vector4(1, 1, 1, 1);

  /// Direction towards the moon in the level frame (see `_configureLighting`).
  static final vm.Vector3 _moon = vm.Vector3(0.7427, 0.48, -0.4737).normalized();

  static final vm.Vector3 _key = vm.Vector3(0.55, 0.45, 0.7).normalized();

  /// Vertex colour for a face normal of the part being tessellated.
  static vm.Vector4 Function(vm.Vector3 n) _paint = (_) => _white;

  static fs.Material _glass(Map<String, dynamic> p, double a) {
    final m = pbr(hexColor((p['color'] as String?) ?? '#8899AA', 1, a),
        roughness: _d(p['rough'], 0.62), metallic: _d(p['metal'], 0.1), doubleSided: false);
    final em = p['emissive'] as String?;
    if (em != null) m.emissiveFactor = hexColor(em, _d(p['glow'], 1));
    return m..alphaMode = fs.AlphaMode.blend;
  }

  /// `rot` in degrees: around z, then x, then y, about `pivot` or `pos`.
  static vm.Matrix4? _turn(Map<String, dynamic> p) {
    if (p['rot'] == null) return null;
    final r = _l(p['rot']), o = _l(p['pivot'] ?? p['pos'] ?? const [0, 0, 0]);
    return vm.Matrix4.translationValues(o[0], o[1], o[2]) *
        vm.Matrix4.rotationY(r[1] * vm.degrees2Radians) *
        vm.Matrix4.rotationX(r[0] * vm.degrees2Radians) *
        vm.Matrix4.rotationZ(r[2] * vm.degrees2Radians) *
        vm.Matrix4.translationValues(-o[0], -o[1], -o[2]) as vm.Matrix4;
  }

  static List<vm.Matrix4> _copies(Map<String, dynamic> p) {
    final rp = p['repeat'] as Map<String, dynamic>?, ar = p['around'] as Map<String, dynamic>?;
    if (ar != null) {
      final n = (ar['n'] as num).toInt(), rx = _d(ar['r']), rz = _d(ar['rz'], rx);
      final a0 = _d(ar['from']) * vm.degrees2Radians, a1 = _d(ar['to'], 360) * vm.degrees2Radians;
      final c = ar['center'] == null ? const [0.0, 0.0] : _l(ar['center']);
      return [
        for (int k = 0; k < n; k++)
          () {
            final t = a0 + (a1 - a0) * k / n;
            return vm.Matrix4.compose(
                vm.Vector3(c[0] + rx * math.cos(t), 0, c[1] + rz * math.sin(t)),
                vm.Quaternion.axisAngle(
                    vm.Vector3(0, 1, 0), math.atan2(math.cos(t) / rx, math.sin(t) / rz)),
                vm.Vector3.all(1));
          }(),
      ];
    }
    if (rp != null) {
      final st = _l(rp['step']);
      return [
        for (int k = 0; k < (rp['n'] as num).toInt(); k++)
          vm.Matrix4.translationValues(st[0] * k, st[1] * k, st[2] * k),
      ];
    }
    return [vm.Matrix4.identity()];
  }

  /// Adds a planar polygon, wound and lit to face away from [inside].
  ///
  /// With [smooth] normals (one per corner, in the part's frame) the light
  /// rolls over the edges instead of breaking at them.
  static void _face(MeshBuf b, vm.Matrix4 m, List<vm.Vector3> poly, vm.Vector3 inside,
      {bool concaveXZ = false, List<vm.Vector3>? smooth}) {
    final q = [for (final v in poly) m.transform3(v.clone())];
    final ref = m.transform3(inside.clone());
    vm.Vector3 n = vm.Vector3.zero();
    for (int i = 1; i + 1 < q.length && n.length2 < 1e-10; i++) {
      n = (q[i] - q[0]).cross(q[i + 1] - q[0]);
    }
    if (n.length2 < 1e-12) return;
    n.normalize();
    final cen = q.fold(vm.Vector3.zero(), (vm.Vector3 a, v) => a + v) / q.length.toDouble();
    if (n.dot(cen - ref) < 0) n = -n;
    final base = b.vertexCount;
    final col = _paint(n);
    final len = math.sqrt(n.x * n.x + n.z * n.z);
    for (int i = 0; i < q.length; i++) {
      final v = q[i];
      var vn = n;
      var vc = col;
      if (smooth != null) {
        vn = m.rotate3(smooth[i].clone())..normalize();
        vc = _paint(vn);
      }
      // metres along the wall and up it; floors use the plan
      if (len > 0.3) {
        b.vertex(v, vn, (v.z * n.x - v.x * n.z) / len, v.y, vc);
      } else {
        b.vertex(v, vn, v.x, v.z, vc);
      }
    }
    void tri(int i, int j, int k) {
      if ((q[j] - q[i]).cross(q[k] - q[i]).dot(n) >= 0) {
        b.tri(base + i, base + j, base + k);
      } else {
        b.tri(base + i, base + k, base + j);
      }
    }

    if (concaveXZ && poly.length > 4) {
      final t = triangulatePolygon([for (final v in poly) ...[v.x, v.z]]);
      for (int i = 0; i + 2 < t.length; i += 3) {
        tri(t[i], t[i + 1], t[i + 2]);
      }
    } else {
      for (int i = 1; i + 1 < q.length; i++) {
        tri(0, i, i + 1);
      }
    }
  }

  static void _tessellate(Map<String, dynamic> p, MeshBuf b, vm.Matrix4 m) {
    vm.Vector3 v(double x, double y, double z) => vm.Vector3(x, y, z);
    final yaw = _d(p['yaw']) * vm.degrees2Radians, cy = math.cos(yaw), sy = math.sin(yaw);
    switch (p['shape']) {
      case 'box':
        final c = _l(p['pos']), s = _l(p['size']), top = _d(p['top'], 1);
        vm.Vector3 q(double x, double y, double z) {
          final k = y > 0 ? top : 1.0;
          final lx = x * s[0] / 2 * k, lz = z * s[2] / 2 * k;
          return v(c[0] + lx * cy + lz * sy, c[1] + y * s[1] / 2, c[2] - lx * sy + lz * cy);
        }
        final lo = [q(-1, -1, -1), q(1, -1, -1), q(1, -1, 1), q(-1, -1, 1)];
        final hi = [q(-1, 1, -1), q(1, 1, -1), q(1, 1, 1), q(-1, 1, 1)];
        final cen = v(c[0], c[1], c[2]);
        _face(b, m, lo, cen);
        _face(b, m, hi, cen);
        for (int i = 0; i < 4; i++) {
          _face(b, m, [lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]], cen);
        }
      case 'cylinder':
        final c = _l(p['pos']);
        final n = _d(p['seg'], 16).toInt(), rb = _d(p['r'], _d(p['rBottom'], 1)), rt = _d(p['rTop'], rb);
        final h = _d(p['height'], 1), st = p['stretch'] == null ? const [1.0, 1.0] : _l(p['stretch']);
        List<vm.Vector3> ring(double r, double y) => [
              for (int i = 0; i < n; i++)
                () {
                  final a = 2 * math.pi * i / n + math.pi / n;
                  return v(c[0] + math.cos(a) * r * st[0], y, c[2] + math.sin(a) * r * st[1]);
                }(),
            ];
        final lo = ring(rb, c[1]), hi = ring(rt, c[1] + h), cen = v(c[0], c[1] + h / 2, c[2]);
        for (int i = 0; i < n; i++) {
          _face(b, m, [lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]], cen);
        }
        if (rt > 0.01) _face(b, m, hi, cen);
      case 'sphere':
        final c = _l(p['pos']);
        final r = p['radii'] != null ? _l(p['radii']) : List.filled(3, _d(p['r'], 1));
        final n = _d(p['seg'], 16).toInt(), k = _d(p['rings'], 8).toInt();
        final lo = p['half'] == true ? 0.0 : -math.pi / 2;
        vm.Vector3 q(int j, int i) {
          final e = lo + (math.pi / 2 - lo) * j / k, t = 2 * math.pi * i / n;
          return v(c[0] + r[0] * math.cos(e) * math.cos(t), c[1] + r[1] * math.sin(e),
              c[2] + r[2] * math.cos(e) * math.sin(t));
        }
        final cen = v(c[0], c[1], c[2]), soft = p['smooth'] == true;
        vm.Vector3 out(vm.Vector3 a) =>
            v((a.x - c[0]) / (r[0] * r[0]), (a.y - c[1]) / (r[1] * r[1]), (a.z - c[2]) / (r[2] * r[2]));
        for (int j = 0; j < k; j++) {
          for (int i = 0; i < n; i++) {
            final f = [q(j, i), q(j, i + 1), q(j + 1, i + 1), q(j + 1, i)];
            _face(b, m, f, cen, smooth: soft ? [for (final a in f) out(a)] : null);
          }
        }
      case 'lathe':
        final c = _l(p['pos']), st = p['stretch'] == null ? const [1.0, 1.0] : _l(p['stretch']);
        final n = _d(p['seg'], 16).toInt(), soft = p['smooth'] == true;
        final prof = [for (final e in p['profile'] as List<dynamic>) _l(e)];
        vm.Vector3 q(int j, int i) {
          final a = 2 * math.pi * (i + 0.5) / n;
          return v(c[0] + math.cos(a) * prof[j][0] * st[0], c[1] + prof[j][1], c[2] + math.sin(a) * prof[j][0] * st[1]);
        }
        // outward slope of the profile between two of its points
        (double, double) slope(int j) {
          final dr = prof[j + 1][0] - prof[j][0], dy = prof[j + 1][1] - prof[j][1];
          final l = math.sqrt(dr * dr + dy * dy) + 1e-9;
          return (dy / l, -dr / l);
        }
        vm.Vector3 round(int j, int i) {
          final a = 2 * math.pi * (i + 0.5) / n;
          final (r0, y0) = slope(math.max(0, j - 1));
          final (r1, y1) = slope(math.min(prof.length - 2, j));
          return v(math.cos(a) * (r0 + r1), y0 + y1 + 1e-6, math.sin(a) * (r0 + r1));
        }
        for (int j = 0; j + 1 < prof.length; j++) {
          final (ro, yo) = slope(j);
          for (int i = 0; i < n; i++) {
            final a = 2 * math.pi * (i + 1) / n;
            final f = [q(j, i), q(j, i + 1), q(j + 1, i + 1), q(j + 1, i)];
            final mid = (f[0] + f[1] + f[2] + f[3]) * 0.25;
            _face(b, m, f, mid - v(math.cos(a) * ro, yo, math.sin(a) * ro),
                smooth: soft ? [round(j, i), round(j, i + 1), round(j + 1, i + 1), round(j + 1, i)] : null);
          }
        }
        final top = prof.length - 1;
        if (prof[top][0] > 0.01) _face(b, m, [for (int i = 0; i < n; i++) q(top, i)], v(c[0], c[1] + prof[top][1] - 1, c[2]));
      case 'loft':
        final rings = [
          for (final r in p['rings'] as List<dynamic>)
            [for (final e in r as List<dynamic>) () { final a = _l(e); return v(a[0], a[1], a[2]); }()],
        ];
        final n = rings.first.length;
        final faces = [
          for (int j = 0; j + 1 < rings.length; j++)
            for (int i = 0; i < n; i++)
              [rings[j][i], rings[j][(i + 1) % n], rings[j + 1][(i + 1) % n], rings[j + 1][i]],
        ];
        final caps = p['caps'] == false ? const <List<vm.Vector3>>[] : [rings.first.reversed.toList(), rings.last];
        // the winding tells inside from outside, whatever the shape
        var volume = 0.0;
        for (final f in faces.followedBy(caps)) {
          for (int i = 1; i + 1 < f.length; i++) {
            volume += (f[0] - rings.first.first).dot((f[i] - rings.first.first).cross(f[i + 1] - rings.first.first));
          }
        }
        final sg = volume < 0 ? -1.0 : 1.0;
        vm.Vector3 behind(List<vm.Vector3> f) {
          var k = vm.Vector3.zero();
          for (int i = 1; i + 1 < f.length; i++) {
            k += (f[i] - f[0]).cross(f[i + 1] - f[0]);
          }
          final mid = f.fold(vm.Vector3.zero(), (vm.Vector3 a, e) => a + e) / f.length.toDouble();
          return k.length2 < 1e-14 ? mid - v(0, 1, 0) : mid - k.normalized() * sg;
        }
        for (final f in faces) {
          _face(b, m, f, behind(f));
        }
        for (final f in caps) {
          final flat = f.every((e) => (e.y - f.first.y).abs() < 1e-6);
          _face(b, m, f, behind(f), concaveXZ: flat);
        }
      case 'prism':
        final pts = [for (final e in p['points'] as List<dynamic>) _l(e)];
        final y0 = _d(p['y0']), y1 = _d(p['y1']), k = _d(p['top'], 1);
        final cx = pts.fold(0.0, (a, e) => a + e[0]) / pts.length,
            cz = pts.fold(0.0, (a, e) => a + e[1]) / pts.length;
        final lo = [for (final e in pts) v(e[0], y0, e[1])];
        final hi = [for (final e in pts) v(cx + (e[0] - cx) * k, y1, cz + (e[1] - cz) * k)];
        double area = 0;
        for (int i = 0, j = pts.length - 1; i < pts.length; j = i++) {
          area += pts[j][0] * pts[i][1] - pts[i][0] * pts[j][1];
        }
        final sg = area >= 0 ? 1.0 : -1.0;
        for (int i = 0; i < pts.length; i++) {
          final j = (i + 1) % pts.length;
          final mid = (lo[i] + lo[j]) * 0.5;
          // outward normal of the edge; the inside reference sits behind it
          final nx = (lo[j].z - lo[i].z) * sg, nz = -(lo[j].x - lo[i].x) * sg;
          final l = math.sqrt(nx * nx + nz * nz) + 1e-9;
          _face(b, m, [lo[i], lo[j], hi[j], hi[i]], v(mid.x - nx / l, (y0 + y1) / 2, mid.z - nz / l));
        }
        _face(b, m, hi, v(cx, y0 - 1, cz), concaveXZ: true);
      case 'gable':
        final c = _l(p['pos']), s = _l(p['size']);
        vm.Vector3 q(double x, double y, double z) => v(c[0] + x * cy + z * sy, c[1] + y, c[2] - x * sy + z * cy);
        final w = s[0] / 2, h = s[1], z = s[2] / 2, cen = q(0, h * 0.3, 0);
        _face(b, m, [q(-w, 0, -z), q(w, 0, -z), q(0, h, -z)], cen);
        _face(b, m, [q(-w, 0, z), q(w, 0, z), q(0, h, z)], cen);
        _face(b, m, [q(-w, 0, -z), q(0, h, -z), q(0, h, z), q(-w, 0, z)], cen);
        _face(b, m, [q(w, 0, -z), q(w, 0, z), q(0, h, z), q(0, h, -z)], cen);
      case 'arch':
        final c = _l(p['pos']), s = _l(p['size']), o = _l(p['opening']);
        vm.Vector3 q(double x, double y, double z) => v(c[0] + x * cy + z * sy, c[1] + y, c[2] - x * sy + z * cy);
        final w = s[0] / 2, h = s[1], z = s[2] / 2, ow = o[0] / 2, oh = o[1];
        final r = math.min(ow, oh), n = _d(p['seg'], 8).toInt();
        final cur = [
          (-ow, 0.0),
          for (int i = 0; i <= n; i++)
            (-ow * math.cos(math.pi * i / n), oh - r + r * math.sin(math.pi * i / n)),
          (ow, 0.0),
        ];
        for (final zz in [-z, z]) {
          final back = q(0, h / 2, 0);
          _face(b, m, [q(-w, 0, zz), q(-ow, 0, zz), q(-ow, h, zz), q(-w, h, zz)], back);
          _face(b, m, [q(ow, 0, zz), q(w, 0, zz), q(w, h, zz), q(ow, h, zz)], back);
          for (int i = 0; i + 1 < cur.length; i++) {
            final a = cur[i], e = cur[i + 1];
            if (e.$1 > a.$1 + 1e-6) {
              _face(b, m, [q(a.$1, a.$2, zz), q(e.$1, e.$2, zz), q(e.$1, h, zz), q(a.$1, h, zz)], back);
            }
          }
        }
        for (int i = 0; i + 1 < cur.length; i++) {
          final a = cur[i], e = cur[i + 1];
          // the soffit faces the opening: put the reference outside the arch
          final mx = (a.$1 + e.$1) / 2, my = (a.$2 + e.$2) / 2;
          final ref = i == 0
              ? q(-ow - 1, my, 0)
              : (i == cur.length - 2 ? q(ow + 1, my, 0) : q(mx * 2, my * 2 - (oh - r) + 0.01, 0));
          _face(b, m, [q(a.$1, a.$2, -z), q(e.$1, e.$2, -z), q(e.$1, e.$2, z), q(a.$1, a.$2, z)], ref);
        }
        for (final sx in [-w, w]) {
          _face(b, m, [q(sx, 0, -z), q(sx, 0, z), q(sx, h, z), q(sx, h, -z)], q(0, h / 2, 0));
        }
        _face(b, m, [q(-w, h, -z), q(w, h, -z), q(w, h, z), q(-w, h, z)], q(0, 0, 0));
      case 'beam':
        final a0 = _l(p['from']), b0 = _l(p['to']), t = _d(p['thick'], 0.4) / 2;
        final a = v(a0[0], a0[1], a0[2]), e = v(b0[0], b0[1], b0[2]);
        final dir = (e - a)..normalize();
        final u = dir.cross(dir.y.abs() < 0.95 ? v(0, 1, 0) : v(1, 0, 0))..normalize();
        final w = dir.cross(u);
        final o = [u + w, u - w, -u - w, -u + w];
        final lo = [for (final k in o) a + k * t], hi = [for (final k in o) e + k * t], cen = (a + e) * 0.5;
        for (int i = 0; i < 4; i++) {
          _face(b, m, [lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]], cen);
        }
        _face(b, m, lo, cen);
        _face(b, m, hi, cen);
      case 'torus':
        final c = _l(p['pos']), bigR = _d(p['r'], 1), r = _d(p['tube'], 0.2);
        final n = _d(p['seg'], 36).toInt(), k = _d(p['sides'], 6).toInt(), ax = (p['axis'] as String?) ?? 'z';
        vm.Vector3 q(int i, double rr, double off) {
          final t = 2 * math.pi * i / n;
          final x = (bigR + rr) * math.cos(t), y = (bigR + rr) * math.sin(t);
          return switch (ax) {
            'x' => v(c[0] + off, c[1] + y, c[2] + x),
            'y' => v(c[0] + x, c[1] + off, c[2] + y),
            _ => v(c[0] + x, c[1] + y, c[2] + off),
          };
        }
        for (int i = 0; i < n; i++) {
          final cen = (q(i, 0, 0) + q(i + 1, 0, 0)) * 0.5;
          for (int j = 0; j < k; j++) {
            final f0 = 2 * math.pi * j / k, f1 = 2 * math.pi * (j + 1) / k;
            _face(
                b,
                m,
                [
                  q(i, r * math.cos(f0), r * math.sin(f0)),
                  q(i + 1, r * math.cos(f0), r * math.sin(f0)),
                  q(i + 1, r * math.cos(f1), r * math.sin(f1)),
                  q(i, r * math.cos(f1), r * math.sin(f1)),
                ],
                cen);
          }
        }
    }
  }

  /// A node drawing the model once (geometry and materials are shared).
  fs.Node node([String name = '']) {
    final n = fs.Node(name: name);
    for (final (g, m) in pieces) {
      n.add(fs.Node(mesh: fs.Mesh(g, m)));
    }
    return n;
  }

  /// A node drawing the model at every slot with GPU instancing.
  fs.Node instanced(List<vm.Matrix4> slots, [String name = '']) {
    final n = fs.Node(name: name);
    if (slots.isEmpty) return n;
    for (final (g, m) in pieces) {
      final im = fs.InstancedMesh(geometry: g, material: m);
      for (final s in slots) {
        im.addInstance(s);
      }
      n.add(fs.Node()..addComponent(fs.InstancedMeshComponent(im)));
    }
    return n;
  }
}

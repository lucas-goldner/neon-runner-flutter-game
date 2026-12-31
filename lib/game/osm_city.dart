import 'dart:math' as math;

import 'package:flutter_scene/scene.dart' as fs;
import 'package:vector_math/vector_math.dart' as vm;

import 'level_data.dart';
import 'mesh_buf.dart';
import 'world_builder.dart';

double _d(dynamic v, [double fb = 0]) => (v as num?)?.toDouble() ?? fb;

/// Mulberry32 PRNG, identical to the demo's `Jm()`.
double Function() mulberry32(int seed) {
  var t = seed & 0xFFFFFFFF;
  // Math.imul, exact on the web too (split into 16-bit halves).
  int imul(int a, int b) {
    final ah = (a >> 16) & 0xFFFF, al = a & 0xFFFF;
    final bh = (b >> 16) & 0xFFFF, bl = b & 0xFFFF;
    return (al * bl + ((((ah * bl + al * bh) & 0xFFFF) * 65536))) & 0xFFFFFFFF;
  }
  return () {
    t = (t + 1831565813) & 0xFFFFFFFF;
    var e = imul(t ^ (t >> 15), 1 | t);
    e = ((e + imul(e ^ (e >> 7), 61 | e)) & 0xFFFFFFFF) ^ e;
    return ((e ^ (e >> 14)) & 0xFFFFFFFF) / 4294967296.0;
  };
}

/// The demo's `lg()` hash noise.
double _lg(double e, double t) {
  final n = math.sin(e * 127.1 + t * 311.7) * 43758.5453123;
  return n - n.floorToDouble();
}

/// Port of `_buildOsmSkylineAndStorefronts`: extruded OSM buildings in three
/// facade classes, rooftop crowns + parapets, aviation beacons, and the
/// demo's procedural filler blocks. Built in the reference frame.
class OsmCity {
  OsmCity(this.world);
  final ShibuyaWorld world;
  ShibuyaLevel get level => world.level;

  /// Walls of a closed footprint for the facade shader (see facade.fmat):
  /// UVs in metres, building seed and size in the vertex colour. U runs the
  /// same way round on every wall, whatever the polygon's winding.
  static void facadeBox(MeshBuf b, List<XZ> pts, double h, int seed, bool shops) {
    double area = 0;
    for (int i = 0, j = pts.length - 1; i < pts.length; j = i++) {
      area += pts[j].x * pts[i].z - pts[i].x * pts[j].z;
    }
    final sg = area >= 0 ? 1.0 : -1.0;
    for (int i = 0; i < pts.length; i++) {
      final a = pts[i], c = pts[(i + 1) % pts.length];
      final dx = c.x - a.x, dz = c.z - a.z;
      final len = math.sqrt(dx * dx + dz * dz);
      if (len < 0.05) continue;
      final n = vm.Vector3(dz / len * sg, 0, -dx / len * sg);
      final info = vm.Vector4(seed / 255, math.min(len, 1270) / 1280, h / 256, shops ? 1 : 0);
      b.quad(vm.Vector3(a.x, 0, a.z), vm.Vector3(c.x, 0, c.z), vm.Vector3(c.x, h, c.z), vm.Vector3(a.x, h, a.z), n,
          u0: sg > 0 ? 0 : len, u1: sg > 0 ? len : 0, v0: 0, v1: h, color: info);
    }
  }

  final List<List<double>> bounds = []; // minX,maxX,minZ,maxZ

  Future<void> build() async {
    MeshBuf walls() => MeshBuf()..useColors = true;
    final towers = walls(), mids = walls(), lows = walls(), crowns = MeshBuf();
    final beacons = <vm.Vector3>[];
    var seed = 0;

    final roofs = MeshBuf();
    void extrude(MeshBuf b, List<XZ> pts0, double h) {
      final pts = List<XZ>.from(pts0);
      if (pts.length > 3 &&
          (pts.first.x - pts.last.x).abs() < 1e-3 &&
          (pts.first.z - pts.last.z).abs() < 1e-3) {
        pts.removeLast();
      }
      seed = (seed * 5 + 17 + (h * 3).round()) % 251;
      facadeBox(b, pts, h, seed, true);
      final tris = triangulatePolygon([for (final q in pts) ...[q.x, q.z]]);
      final cap = roofs;
      final base = cap.vertexCount;
      for (final q in pts) {
        cap.vertex(vm.Vector3(q.x, h, q.z), vm.Vector3(0, 1, 0), q.x * 0.04, q.z * 0.04);
      }
      for (int i = 0; i + 2 < tris.length; i += 3) {
        cap.tri(base + tris[i], base + tris[i + 1], base + tris[i + 2]);
      }
    }

    for (final o in level.buildings) {
      if (o['isGoogleHero'] == true || o['replacedByHeroArch'] == true) continue;
      final s = ShibuyaLevel.pts(o['footprint']);
      if (s.length < 3) continue;
      final c = _d(o['height'], 22).clamp(10.0, 235.0);
      final hero = o['isHeroSkyscraper'] == true;
      final style = o['archStyle'];
      final target = (style == 'modern_glass_tower' || hero || c >= 58)
          ? towers
          : (style == 'commercial_midrise' || c >= 26)
              ? mids
              : lows;
      extrude(target, s, c);
      double mnx = 1e9, mxx = -1e9, mnz = 1e9, mxz = -1e9;
      for (final q in s) {
        mnx = math.min(mnx, q.x);
        mxx = math.max(mxx, q.x);
        mnz = math.min(mnz, q.z);
        mxz = math.max(mxz, q.z);
      }
      bounds.add([mnx, mxx, mnz, mxz, c + (o['isHeroSkyscraper'] == true ? 7.4 : (c >= 58 ? 4.8 : 2.2))]);
      final cen = o['center'] as List<dynamic>;
      final v = _d(cen[0]), y = _d(cen[1]);
      final b = (math.sqrt(_d(o['area'], 250)) * 0.34).clamp(3.0, 14.0);
      final S = hero ? 7.4 : (c >= 58 ? 4.8 : 2.2);
      final fy = _d(o['facingYaw']);
      if (hero) {
        final e = math.max(8.0, (mxx - mnx) * 0.68), t = math.max(8.0, (mxz - mnz) * 0.68);
        const a = 3.2, l = 2.6, p = 1.6;
        crowns.box(vm.Vector3(v, c + a * 0.5, y), vm.Vector3(math.min(b * 1.45, e), a, math.min(b * 1.25, t)), fy);
        final u = math.min(b * 1.05, e * 0.72), d = math.min(b * 0.92, t * 0.72);
        crowns.box(vm.Vector3(v, c + a + l * 0.5, y), vm.Vector3(u, l, d), fy);
        crowns.box(vm.Vector3(v, c + a + l + p * 0.5, y), vm.Vector3(u * 0.48, p, d * 0.48), fy);
        final sw = math.min(b * 1.56, e * 1.04), cw = math.min(b * 1.36, t * 1.04);
        final ce = math.cos(fy), se = math.sin(fy);
        vm.Vector3 rot(double lx, double ly, double lz) =>
            vm.Vector3(v + lx * ce + lz * se, ly, y - lx * se + lz * ce);
        for (final k in [-1.0, 1.0]) {
          crowns.box(rot(0, c + a + 0.15, k * cw * 0.5), vm.Vector3(sw, 0.55, 0.55), fy);
          crowns.box(rot(k * sw * 0.5, c + a + 0.15, 0), vm.Vector3(0.55, 0.55, cw), fy);
        }
        final w = u * 0.46, tt = d * 0.46, oy = c + a + l + 0.55;
        for (final ex in [-1.0, 1.0]) {
          for (final ez in [-1.0, 1.0]) {
            beacons.add(rot(ex * w, oy, ez * tt));
          }
        }
      } else {
        crowns.box(vm.Vector3(v, c + S * 0.5, y), vm.Vector3(b, S, b * 0.85), fy);
      }
      final C = hero ? 1.65 : (c >= 58 ? 1.15 : 0.72);
      for (int e = 0; e < s.length; e++) {
        final t = s[e], n = s[(e + 1) % s.length];
        final dx = n.x - t.x, dz = n.z - t.z;
        final len = math.sqrt(dx * dx + dz * dz);
        if (len < 1.2) continue;
        crowns.box(vm.Vector3((t.x + n.x) * 0.5, c + C * 0.5, (t.z + n.z) * 0.5),
            vm.Vector3(0.42, C, len + 0.18), math.atan2(dx, dz));
      }
      if (!hero && c >= 55) beacons.add(vm.Vector3(v, c + S + 0.65, y));
    }

    // ---- procedural filler blocks
    final fillers = <List<double>>[
      [17.5, -195.5, 15.5, 20, 36], [17.5, -218.5, 15.5, 20, 27], [17.5, -241.5, 15.5, 20, 42],
      [18, -265, 16, 20, 34], [-5.5, -232, 18, 20, 38], [-4.5, -257, 19, 22, 48],
      [-31, -260, 20, 22, 54], [-48, -234, 20, 22, 46], [-6, -284, 20, 20, 44],
      [-32, -288, 22, 22, 58], [16, -292, 18, 20, 46], [42, -299, 22, 18, 38],
      [61.5, -213, 14, 18, 34], [64.5, -236, 14, 18, 28], [4, 46, 24, 20, 42],
      [34, 46, 22, 22, 52], [-24, 44, 20, 18, 38], [52, 48, 18, 22, 64],
    ];
    const grids = [
      [-48, 66, 36, 215, 24, 24, 24, 68], [102, 174, 24, 96, 23, 22, 26, 58],
      [104, 224, -268, -26, 25, 25, 22, 62], [112, 230, -32, -18, 24, 20, 26, 52],
      [-70, 12, -282, -206, 24, 24, 26, 54], [-60, 8, -194, -48, 23, 23, 24, 52],
      [274, 356, 82, 332, 25, 25, 24, 72], [148, 218, 162, 295, 23, 24, 28, 64],
      [212, 330, 302, 350, 26, 22, 30, 78],
    ];
    for (int e = 0; e < grids.length; e++) {
      final t = grids[e];
      for (double n = t[2].toDouble(); n <= t[3]; n += t[5]) {
        for (double r = t[0].toDouble(); r <= t[1]; r += t[4]) {
          final i = _lg(r * 0.37 + e * 13, n * 0.41 + 7), a = _lg(r * 0.53 + 19, n * 0.29 + e * 31);
          final c = 15.5 + 5 * _lg(r + 3, n + 11), l = 15.5 + 5 * _lg(r + 17, n + 5);
          final u = t[6] + (t[7] - t[6]) * math.pow(_lg(r * 1.1 + 29, n * 1.3 + 43), 0.85);
          fillers.add([r + (i - 0.5) * 4.5, n + (a - 0.5) * 4.5, c, l, u.roundToDouble()]);
        }
      }
    }
    if (!level.isTokyo) fillers.clear(); // real buildings only
    for (final o in fillers) {
      final cx = o[0], cz = o[1], w = o[2], dd = o[3], h = o[4];
      final s = w * 0.5, c = dd * 0.5;
      if (!_fillerOk(cx, cz, s, c)) continue;
      final target = h >= 58 ? towers : (h >= 26 ? mids : lows);
      extrude(target, [XZ(cx - s, cz - c), XZ(cx + s, cz - c), XZ(cx + s, cz + c), XZ(cx - s, cz + c)], h);
      final p = h >= 55 ? 3.8 : (h >= 40 ? 3.0 : 2.1);
      crowns.box(vm.Vector3(cx, h + p * 0.5, cz), vm.Vector3(w * 0.52, p, dd * 0.48), 0);
      crowns.box(vm.Vector3(cx, 0.09, cz), vm.Vector3(w + 1.8, 0.18, dd + 1.8), 0);
      final g = h >= 58 ? 1.05 : 0.82;
      for (final e in [-1.0, 1.0]) {
        crowns.box(vm.Vector3(cx, h + g * 0.5, cz + e * c), vm.Vector3(w + 0.2, g, 0.44), 0);
        crowns.box(vm.Vector3(cx + e * s, h + g * 0.5, cz), vm.Vector3(0.44, g, dd + 0.2), 0);
      }
      if (h >= 60) beacons.add(vm.Vector3(cx, h + p + 0.65, cz));
      bounds.add([cx - s, cx + s, cz - c, cz + c, h + p]);
    }

    void add(MeshBuf b, fs.Material m, String name) {
      if (b.isEmpty) return;
      world.refRoot.add(fs.Node(name: name, mesh: fs.Mesh(b.build(), m)));
    }

    if (Uri.base.queryParameters['dumpb'] == '1') {
      // ignore: avoid_print
      print('BOUNDS ${bounds.map((b) => b.map((v) => v.toStringAsFixed(1)).join(',')).join(';')}');
    }
    final roof = world.shaders.look.roof;
    add(roofs, pbr(hexColor(roof), emissive: hexColor('#0C1220'), roughness: 0.92), 'OsmPlainRoofs');
    add(towers, world.shaders.towers, 'OsmSkyscrapers230m');
    add(mids, world.shaders.mids, 'OsmCommercialMidrise');
    add(lows, world.shaders.lows, 'OsmShibuyaBlocks');
    add(crowns, pbr(hexColor(roof == '#232C3E' ? '#243045' : roof), roughness: 0.72, metallic: 0.3, emissive: hexColor('#0C1220')),
        'OsmRooftopCrowns');
    if (beacons.isNotEmpty) {
      final im = fs.InstancedMesh(
          geometry: fs.SphereGeometry(radius: 0.62),
          material: pbr(hexColor('#FF2222'), emissive: hexColor('#FF1E1E', 4.2), roughness: 0.2));
      for (final b in beacons) {
        im.addInstance(vm.Matrix4.translation(b));
      }
      world.refRoot.add(fs.Node(name: 'SkyscraperAviationBeacons')
        ..addComponent(fs.InstancedMeshComponent(im)));
    }
  }

  double _segDist(double e, double t, double n, double r, double i, double a) {
    final o = i - n, s = a - r, c = o * o + s * s;
    final l = c > 1e-6 ? (((e - n) * o + (t - r) * s) / c).clamp(0.0, 1.0) : 0.0;
    final dx = e - (n + l * o), dz = t - (r + l * s);
    return math.sqrt(dx * dx + dz * dz);
  }

  /// `_` in the demo: true when the box stays clear of the segment.
  bool _clear(double x0, double x1, double z0, double z1, double ax, double az, double bx, double bz, double c) {
    final l = (x0 + x1) * 0.5, u = (z0 + z1) * 0.5;
    final p = math.sqrt(math.pow((x1 - x0) * 0.5, 2) + math.pow((z1 - z0) * 0.5, 2));
    if (_segDist(l, u, ax, az, bx, bz) > p + c) return true;
    for (final q in [[l, u], [x0, z0], [x1, z0], [x0, z1], [x1, z1]]) {
      if (_segDist(q[0], q[1], ax, az, bx, bz) < c) return false;
    }
    final hx = (ax + bx) * 0.5, hz = (az + bz) * 0.5;
    return !(hx > x0 - c && hx < x1 + c && hz > z0 - c && hz < z1 + c);
  }

  /// Port of the demo's filler placement test `x()`.
  bool _fillerOk(double e, double t, double n, double r) {
    final i = e - n, d = e + n, g = t - r, x = t + r;
    final slots = level.meta['heroArchSlots'] as Map<String, dynamic>;
    final v = slots['scrambleCorner'] as Map<String, dynamic>?;
    final y = slots['shibuya109'] as Map<String, dynamic>?;
    final b = slots['scrambleMediaFacade'] as Map<String, dynamic>?;
    List<dynamic> pos(Map<String, dynamic> m) => m['pos'] as List<dynamic>;
    double f = -15.0, p = 24.0, m = -18.0, h = 16.0; // drift loop bounds
    final dl = (level.route['scrambleDriftLoop'] as Map<String, dynamic>)['points'] as List<dynamic>?;
    if (dl != null && dl.isNotEmpty) {
      f = 1e9;
      p = -1e9;
      m = 1e9;
      h = -1e9;
      for (final q in dl) {
        final qx = _d(q[0]), qz = _d((q as List).length >= 3 ? q[2] : q[1]);
        f = math.min(f, qx);
        p = math.max(p, qx);
        m = math.min(m, qz);
        h = math.max(h, qz);
      }
    }
    if ((d > -26 && i < 40 && x > -26 && g < 26) ||
        (d > f - 8.5 && i < p + 8.5 && x > m - 8.5 && g < h + 8.5) ||
        (v != null && d > _d(pos(v)[0]) - 17.5 && i < _d(pos(v)[0]) + 17.5 && x > _d(pos(v)[2]) - 15.5 && g < _d(pos(v)[2]) + 15.5) ||
        (y != null && math.sqrt(math.pow(e - _d(pos(y)[0]), 2) + math.pow(t - _d(pos(y)[2]), 2)) < math.sqrt(n * n + r * r) + 17.5) ||
        (b != null && d > _d(pos(b)[0]) - 20 && i < _d(pos(b)[0]) + 20 && x > _d(pos(b)[2]) - 13 && g < _d(pos(b)[2]) + 13) ||
        (d > 204 && i < 274 && x > 224 && g < 300) ||
        !_clear(i, d, g, x, 242.89, 257.3, 266, 190, 26)) {
      return false;
    }
    final a = level.waypoints;
    for (int k = 0; k < a.length - 1; k++) {
      if (!_clear(i, d, g, x, a[k].x, a[k].z, a[k + 1].x, a[k + 1].z, 12.6)) return false;
    }
    for (final w in level.route['wallRuns'] as List<dynamic>) {
      for (final q in w['points'] as List<dynamic>) {
        final qx = _d(q[0]), qz = _d(q[2]);
        if (qx > i - 6 && qx < d + 6 && qz > g - 6 && qz < x + 6) return false;
      }
    }
    for (final w in level.route['grindRails'] as List<dynamic>) {
      for (final q in w['points'] as List<dynamic>) {
        final qx = _d(q[0]), qz = _d(q[2]);
        if (qx > i - 5.5 && qx < d + 5.5 && qz > g - 5.5 && qz < x + 5.5) return false;
      }
    }
    final bays = slots['yamanoteViaductBays'] as List<dynamic>? ?? const [];
    for (int k = 0; k < bays.length; k++) {
      final tp = bays[k]['pos'] as List<dynamic>;
      if (_d(tp[0]) > i - 13 && _d(tp[0]) < d + 13 && _d(tp[2]) > g - 13.5 && _d(tp[2]) < x + 13.5) return false;
      if (k < bays.length - 1) {
        final np = bays[k + 1]['pos'] as List<dynamic>;
        if (!_clear(i, d, g, x, _d(tp[0]), _d(tp[2]), _d(np[0]), _d(np[2]), 12.2)) return false;
      }
    }
    final river = (level.meta['shibuyaRiver'] as Map<String, dynamic>)['points'] as List<dynamic>;
    for (int k = 0; k < river.length - 1; k++) {
      if (!_clear(i, d, g, x, _d(river[k][0]), _d(river[k][1]), _d(river[k + 1][0]), _d(river[k + 1][1]), 11)) {
        return false;
      }
    }
    for (final bb in bounds) {
      if (d + 2.4 > bb[0] && i - 2.4 < bb[1] && x + 2.4 > bb[2] && g - 2.4 < bb[3]) return false;
    }
    for (final sb in slots['shopfrontBlocks'] as List<dynamic>? ?? const []) {
      final tp = sb['pos'] as List<dynamic>;
      if (_d(tp[0]) > i - 13.5 && _d(tp[0]) < d + 13.5 && _d(tp[2]) > g - 13.5 && _d(tp[2]) < x + 13.5) return false;
    }
    return true;
  }
}

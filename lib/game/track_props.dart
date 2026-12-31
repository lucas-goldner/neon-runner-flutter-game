import 'dart:math' as math;

import 'package:flutter_scene/scene.dart' as fs;
import 'package:vector_math/vector_math.dart' as vm;

import 'glb_library.dart';
import 'hero_sim.dart';
import 'level_data.dart';
import 'mesh_buf.dart';
import 'prim_model.dart';
import 'route_spline.dart';
import 'world_builder.dart';

double _d(dynamic v, [double fb = 0]) => (v as num?)?.toDouble() ?? fb;

/// Data-driven pieces shared by every level: runnable carriages with ramps,
/// low bars and collectible sparks; plus, for the OSM cities, landmarks,
/// water, elevated-deck structures and the finale podium.
class TrackProps {
  TrackProps(this.world);
  final ShibuyaWorld world;
  ShibuyaLevel get level => world.level;
  fs.Node get ref => world.refRoot;
  RouteSpline get spline => world.spline;

  late final PrimModel? carriage =
      level.carriage == null ? null : PrimModel(level.carriage!['parts'] as List<dynamic>);

  void build() {
    _platforms();
    _lowBars();
    _buildSparks();
    if (level.isTokyo) return;
    _landmarks();
    _water();
    _decks();
    _finalePodium();
  }

  void _add(MeshBuf b, fs.Material m, String name) {
    if (!b.isEmpty) ref.add(fs.Node(name: name, mesh: fs.Mesh(b.build(), m)));
  }

  // --------------------------------------------------------- carriages
  void _platforms() {
    final list = [
      for (final p in level.route['platforms'] as List<dynamic>? ?? const []) PlatformRt(p as Map<String, dynamic>),
    ];
    final model = carriage;
    if (list.isEmpty || model == null) return;
    final cars = <vm.Matrix4>[], ramps = <vm.Matrix4>[];
    final o = RouteSample();
    for (final p in list) {
      for (int i = 0; i < p.cars; i++) {
        spline.sample(p.s0 + p.carLength * (i + 0.5), o);
        cars.add(GlbLibrary.slot(o.x + o.rx * p.lateral, o.y, o.z + o.rz * p.lateral, o.yaw));
      }
      if (p.ramp) {
        spline.sample(p.s0, o);
        ramps.add(GlbLibrary.slot(o.x + o.rx * p.lateral, o.y, o.z + o.rz * p.lateral, o.yaw));
      }
    }
    ref.add(model.instanced(cars, 'ParkedCarriages'));
    if (ramps.isEmpty) return;
    // Wedge in local space: from z = -rampLength on the track up to the roof
    // edge at z = 0, with glowing chevrons that read "run up here".
    final h = list.first.height, l = list.first.rampLength;
    const w = 1.36;
    final body = MeshBuf(), glow = MeshBuf();
    vm.Vector3 v(double x, double y, double z) => vm.Vector3(x, y, z);
    final n = v(0, l, -h)..normalize();
    body
      ..quad(v(-w, 0, -l), v(w, 0, -l), v(w, h, 0), v(-w, h, 0), n)
      ..quad(v(-w, 0, 0), v(w, 0, 0), v(w, h, 0), v(-w, h, 0), v(0, 0, 1));
    for (final sx in [-w, w]) {
      final nn = v(sx.sign, 0, 0);
      final a = body.vertex(v(sx, 0, -l), nn, 0, 0), b = body.vertex(v(sx, 0, 0), nn, 0, 0),
          c = body.vertex(v(sx, h, 0), nn, 0, 0);
      body
        ..tri(a, b, c)
        ..tri(a, c, b);
    }
    vm.Vector3 on(double x, double t) => v(x, h * t, -l * (1 - t)) + n * 0.03;
    for (int k = 0; k < 4; k++) {
      final t = 0.12 + k * 0.22;
      for (final sx in [-1.0, 1.0]) {
        glow.quad(on(0, t + 0.12), on(0, t + 0.055), on(sx * w * 0.72, t - 0.03), on(sx * w * 0.72, t + 0.035), n);
      }
    }
    for (final sx in [-w, w]) {
      glow.quad(on(sx, 0), on(sx * 0.93, 0), on(sx * 0.93, 1), on(sx, 1), n);
    }
    void inst(MeshBuf b, fs.Material m, String name) {
      final im = fs.InstancedMesh(geometry: b.build(), material: m);
      for (final s in ramps) {
        im.addInstance(s);
      }
      ref.add(fs.Node(name: name)..addComponent(fs.InstancedMeshComponent(im)));
    }

    inst(body, pbr(hexColor('#2A3850'), roughness: 0.5, metallic: 0.4), 'CarriageRamps');
    inst(glow, unlit(hexColor('#FFC53D', 2.2)), 'CarriageRampChevrons');
  }

  // ----------------------------------------------------------- low bars
  void _lowBars() {
    final list = level.route['lowBars'] as List<dynamic>? ?? const [];
    if (list.isEmpty) return;
    final frame = MeshBuf(), glow = MeshBuf();
    vm.Vector3 v(double x, double y, double z) => vm.Vector3(x, y, z);
    for (final sx in [-1.62, 1.62]) {
      frame
        ..box(v(sx, 1.55, 0), v(0.16, 3.1, 0.16), 0)
        ..box(v(sx, 0.08, 0), v(0.5, 0.16, 0.7), 0);
    }
    // open frame: the chase camera follows through right behind the slide
    glow
      ..box(v(0, 1.44, 0), v(3.3, 0.16, 0.2), 0)
      ..box(v(0, 3.06, 0), v(3.3, 0.1, 0.2), 0);
    // "duck" chevrons pointing down on both faces
    for (final z in [-0.07, 0.07]) {
      for (int k = 0; k < 3; k++) {
        final cx = -0.95 + k * 0.95;
        for (final sx in [-1.0, 1.0]) {
          glow.quad(v(cx, 1.72, z), v(cx, 1.92, z), v(cx + sx * 0.34, 2.62, z), v(cx + sx * 0.34, 2.42, z),
              v(0, 0, z.sign));
        }
      }
    }
    final slots = [
      for (final b in list)
        GlbLibrary.slot(_d((b['pos'] as List)[0]), _d((b['pos'] as List)[1]), _d((b['pos'] as List)[2]), _d(b['yaw'])),
    ];
    for (int i = 0; i < list.length; i++) {
      _bars.add((s: _d(list[i]['s']), lateral: _d(list[i]['lateral']), slot: slots[i]));
    }
    _barDown = List.filled(list.length, false);
    void inst(MeshBuf b, fs.Material m, String name) {
      final im = fs.InstancedMesh(geometry: b.build(), material: m);
      for (final s in slots) {
        im.addInstance(s);
      }
      _barMeshes.add(im);
      ref.add(fs.Node(name: name)..addComponent(fs.InstancedMeshComponent(im)));
    }

    inst(frame, pbr(hexColor('#1B2333'), roughness: 0.5, metallic: 0.5), 'LowBarFrames');
    inst(glow, unlit(hexColor('#FF2E8A', 2.3)), 'LowBarNeon');
  }

  // -------------------------------------------------------------- sparks
  static const int _maxSparks = 84;
  fs.InstancedMesh? _sparkMesh;
  static final vm.Matrix4 _hidden = vm.Matrix4.compose(
      vm.Vector3(0, -900, 0), vm.Quaternion.identity(), vm.Vector3.all(0.001));

  void _buildSparks() {
    if ((level.route['sparks'] as List<dynamic>? ?? const []).isEmpty) return;
    // eight-sided bolt gem
    final b = MeshBuf();
    vm.Vector3 v(double x, double y, double z) => vm.Vector3(x, y, z);
    const r = 0.24, h = 0.42;
    final ring = [v(r, 0, 0), v(0, 0, r), v(-r, 0, 0), v(0, 0, -r)];
    for (int i = 0; i < 4; i++) {
      for (final y in [h, -h]) {
        final a = ring[i], c = ring[(i + 1) % 4], t = v(0, y, 0);
        final n = (a + c + t)..normalize();
        final i0 = b.vertex(a, n, 0, 0), i1 = b.vertex(c, n, 0, 0), i2 = b.vertex(t, n, 0, 0);
        b
          ..tri(i0, i1, i2)
          ..tri(i0, i2, i1);
      }
    }
    final im = fs.InstancedMesh(
        geometry: b.build(),
        material: world.shaders.gem);
    for (int i = 0; i < _maxSparks; i++) {
      im.addInstance(_hidden);
    }
    _sparkMesh = im;
    ref.add(fs.Node(name: 'Sparks')..addComponent(fs.InstancedMeshComponent(im)));
  }

  final List<({double s, double lateral, vm.Matrix4 slot})> _bars = [];
  final List<fs.InstancedMesh> _barMeshes = [];
  List<bool> _barDown = const [];

  /// A bar the runner has just slid under would fill the chase camera's view:
  /// it drops away until the camera (about 9 m behind) is through.
  void syncLowBars(HeroSim sim) {
    for (int i = 0; i < _bars.length; i++) {
      final b = _bars[i], behind = sim.s - b.s;
      final down = behind > 0.7 && behind < 14 && (b.lateral - sim.lateral).abs() < 2.6;
      if (down == _barDown[i]) continue;
      _barDown[i] = down;
      for (final m in _barMeshes) {
        m.setInstanceTransform(i, down ? _hidden : b.slot);
      }
    }
  }

  /// Moves the spark pool onto the next uncollected sparks.
  void syncSparks(HeroSim sim, double time) {
    final im = _sparkMesh;
    if (im == null) return;
    final list = sim.sparks;
    int lo = 0, hi = list.length;
    while (lo < hi) {
      final m = (lo + hi) >> 1;
      if (list[m][0] < sim.s - 6) {
        lo = m + 1;
      } else {
        hi = m;
      }
    }
    final o = RouteSample();
    im.updateInstanceTransforms((t) {
      int k = 0;
      for (int i = lo; i < list.length && k < _maxSparks; i++) {
        final p = list[i];
        if (p[0] > sim.s + 170) break;
        if (sim.sparkTaken[i]) continue;
        spline.sample(p[0], o);
        final bob = math.sin(time * 3.4 + p[0] * 0.35) * 0.07;
        t[k++].setFrom(GlbLibrary.slot(
            o.x + o.rx * p[1], o.y + p[2] + bob, o.z + o.rz * p[1], time * 2.6 + p[0] * 0.2));
      }
      while (k < _maxSparks) {
        t[k++].setFrom(_hidden);
      }
    }, recomputeWinding: false);
  }

  // ---------------------------------------------------------- landmarks
  void _landmarks() {
    if (level.landmarks.isEmpty) return;
    ref.add(PrimModel.merged([
      for (final l in level.landmarks)
        (
          l['parts'] as List<dynamic>,
          GlbLibrary.slot(_d((l['pos'] as List)[0]), _d((l['pos'] as List)[1]), _d((l['pos'] as List)[2]), _d(l['yaw']),
              vm.Vector3.all(_d(l['scale'], 1))),
        ),
    ]).node('CityLandmarks'));
  }

  // -------------------------------------------------------------- water
  void _water() {
    if (level.water.isEmpty) return;
    final b = MeshBuf();
    final up = vm.Vector3(0, 1, 0);
    final polys = <List<XZ>>[];
    for (final w in level.water) {
      var pts = ShibuyaLevel.pts(w);
      if (pts.length > 3 && (pts.first.x - pts.last.x).abs() < 0.05 && (pts.first.z - pts.last.z).abs() < 0.05) {
        pts = pts.sublist(0, pts.length - 1);
      }
      if (pts.length < 3) continue;
      polys.add(pts);
      final t = triangulatePolygon([for (final q in pts) ...[q.x, q.z]]);
      final base = b.vertexCount;
      for (final q in pts) {
        b.vertex(vm.Vector3(q.x, 0.03, q.z), up, q.x / 9, q.z / 9);
      }
      for (int i = 0; i + 2 < t.length; i += 3) {
        b
          ..tri(base + t[i], base + t[i + 1], base + t[i + 2])
          ..tri(base + t[i], base + t[i + 2], base + t[i + 1]);
      }
    }
    // the sea runs on past the edge of the map
    for (final f in level.meta['waterFar'] as List<dynamic>? ?? const []) {
      final e = [for (final v in f as List<dynamic>) (v as num).toDouble()];
      b.quad(vm.Vector3(e[0], 0.12, e[1]), vm.Vector3(e[2], 0.12, e[1]), vm.Vector3(e[2], 0.12, e[3]),
          vm.Vector3(e[0], 0.12, e[3]), up,
          u0: e[0] / 9, v0: e[1] / 9, u1: e[2] / 9, v1: e[3] / 9);
    }
    if (!b.isEmpty) {
      world.mirrorRef.add(fs.Node(name: 'CityWater', mesh: fs.Mesh(b.build(), world.shaders.water)));
    }
    // Street-level bridges: a strip of tarmac (and stone parapets) carries
    // the track wherever it crosses the water at grade.
    bool wet(double x, double z) {
      for (final p in polys) {
        var c = false;
        for (int i = 0, j = p.length - 1; i < p.length; j = i++) {
          if ((p[i].z > z) != (p[j].z > z) &&
              x < (p[j].x - p[i].x) * (z - p[i].z) / (p[j].z - p[i].z) + p[i].x) {
            c = !c;
          }
        }
        if (c) return true;
      }
      return false;
    }

    final road = MeshBuf(), wall = MeshBuf();
    final a = RouteSample(), e = RouteSample();
    for (double s = 0; s + 4 <= spline.length; s += 4) {
      spline.sample(s, a);
      spline.sample(s + 4, e);
      if (a.y > 0.05 || e.y > 0.05) continue;
      vm.Vector3 q(RouteSample o, double lat, double y) => vm.Vector3(o.x + o.rx * lat, y, o.z + o.rz * lat);
      bool wetAt(double lat) => wet(a.x + a.rx * lat, a.z + a.rz * lat) || wet(e.x + e.rx * lat, e.z + e.rz * lat);
      final all = wetAt(0);
      if (all) road.quad(q(a, -11.8, 0.04), q(a, 11.8, 0.04), q(e, 11.8, 0.04), q(e, -11.8, 0.04), up);
      for (final sg in [-1.0, 1.0]) {
        // a quay: only the edge of the road reaches over the water
        if (!all) {
          if (!wetAt(sg * 9.5) && !wetAt(sg * 6.5)) continue;
          final l = math.min(sg * 4, sg * 11.8), r = math.max(sg * 4, sg * 11.8);
          road.quad(q(a, l, 0.04), q(a, r, 0.04), q(e, r, 0.04), q(e, l, 0.04), up);
        }
        final mid = q(a, sg * 11.9, 0.55) + (q(e, sg * 11.9, 0.55) - q(a, sg * 11.9, 0.55)) * 0.5;
        wall.box(mid, vm.Vector3(0.4, 1.1, 4.3), a.yaw);
      }
    }
    _add(road, pbr(hexColor('#111C2D'), emissive: hexColor('#08101E', 0.24), roughness: 0.6), 'WaterCrossingRoad');
    _add(wall, pbr(hexColor('#4A5568'), roughness: 0.7), 'WaterCrossingParapets');
  }

  // --------------------------------------------------- elevated decks
  void _decks() {
    final w = level.waypoints;
    int i = 0;
    while (i < w.length) {
      if (w[i].surface != 'skyramp') {
        i++;
        continue;
      }
      final st = w[i].deck ?? 'concrete';
      int j = i;
      while (j + 1 < w.length && w[j + 1].surface == 'skyramp' && (w[j + 1].deck ?? 'concrete') == st) {
        j++;
      }
      _deck(math.max(0.0, w[math.max(0, i - 1)].s), w[math.min(w.length - 1, j + 1)].s, st);
      i = j + 1;
    }
  }

  void _deck(double s0, double s1, String style) {
    final deck = MeshBuf(), trim = MeshBuf(), glow = MeshBuf(), sup = MeshBuf();
    final masonry = style.endsWith('arch');
    final half = 6.9, thick = style == 'bridge' ? 0.7 : (masonry ? 1.0 : 0.9);
    final n = math.max(1, ((s1 - s0) / 4).ceil());
    final smp = [for (int k = 0; k <= n; k++) spline.sample(s0 + (s1 - s0) * k / n)];
    vm.Vector3 q(RouteSample o, double lat, double y) =>
        vm.Vector3(o.x + o.rx * lat, y, o.z + o.rz * lat);
    final up = vm.Vector3(0, 1, 0), down = vm.Vector3(0, -1, 0);
    vm.Vector3 rt(RouteSample o) => vm.Vector3(o.rx, 0, o.rz);
    final parH = switch (style) { 'steel' => 1.25, 'bridge' => 0.9, _ => 1.05 };
    for (int k = 0; k < n; k++) {
      final a = smp[k], b = smp[k + 1];
      deck
        ..quad(q(a, -half, a.y - 0.02), q(a, half, a.y - 0.02), q(b, half, b.y - 0.02), q(b, -half, b.y - 0.02), up)
        ..quad(q(a, -half, a.y - thick), q(a, half, a.y - thick), q(b, half, b.y - thick), q(b, -half, b.y - thick),
            down);
      for (final sg in [-1.0, 1.0]) {
        final out = rt(a) * sg, h = sg * half, hi = sg * (half - 0.3);
        deck.quad(q(a, h, a.y - thick), q(b, h, b.y - thick), q(b, h, b.y), q(a, h, a.y), out);
        if (style == 'steel') {
          // plate girder flanges with X lattice between
          trim
            ..quad(q(a, h, a.y + parH), q(b, h, b.y + parH), q(b, h, b.y + parH - 0.16), q(a, h, a.y + parH - 0.16), out)
            ..cylinder(q(a, h, a.y), q(b, h, b.y + parH), 0.06, 0.06, seg: 4)
            ..cylinder(q(a, h, a.y + parH), q(b, h, b.y), 0.06, 0.06, seg: 4)
            ..cylinder(q(a, h, a.y - thick - 0.5), q(a, h, a.y + parH), 0.1, 0.1, seg: 5);
          trim.quad(q(a, h, a.y - thick - 0.55), q(b, h, b.y - thick - 0.55), q(b, h, b.y - thick), q(a, h, a.y - thick), out);
        } else if (style == 'bridge') {
          trim
            ..cylinder(q(a, h, a.y + parH), q(b, h, b.y + parH), 0.07, 0.07, seg: 5)
            ..cylinder(q(a, h, a.y), q(a, h, a.y + parH), 0.05, 0.05, seg: 4);
        } else {
          trim
            ..quad(q(a, h, a.y), q(b, h, b.y), q(b, h, b.y + parH), q(a, h, a.y + parH), out)
            ..quad(q(a, hi, a.y), q(b, hi, b.y), q(b, hi, b.y + parH), q(a, hi, a.y + parH), -out)
            ..quad(q(a, hi, a.y + parH), q(b, hi, b.y + parH), q(b, h, b.y + parH), q(a, h, a.y + parH), up);
        }
        final gl = sg * (half - 0.33);
        glow.quad(q(a, gl, a.y + 0.1), q(b, gl, b.y + 0.1), q(b, gl, b.y + 0.2), q(a, gl, a.y + 0.2), -out);
      }
    }
    // supports
    if (masonry) {
      final bay = style == 'stone_arch' ? 11.0 : 13.0;
      final bays = math.max(1, ((s1 - s0) / bay).round());
      for (int k = 0; k < bays; k++) {
        final a0 = s0 + (s1 - s0) * k / bays, a1 = s0 + (s1 - s0) * (k + 1) / bays;
        final mid = spline.sample((a0 + a1) / 2);
        final under = mid.y - thick;
        if (under < 0.3) continue;
        const seg = 10;
        // tall aqueducts get a second, lower tier of arches
        final tiers = style == 'stone_arch' && under > 9 ? [0.0, under * 0.55, under] : [0.0, under];
        for (int t = 0; t + 1 < tiers.length; t++) {
          final y0 = tiers[t], ht = tiers[t + 1] - y0;
          final open = math.max(0.0, ht - 0.9);
          final rise = math.min(open, bay * 0.38);
          double crown(double u) {
            final v = (u * 2 - 1).abs() / 0.76; // pier shoulders
            if (v >= 1 || open < 1.2) return y0;
            return y0 + open - rise + rise * math.sqrt(1 - v * v);
          }

          for (int i = 0; i < seg; i++) {
            final u0 = i / seg, u1 = (i + 1) / seg;
            final p = spline.sample(a0 + (a1 - a0) * u0), r = spline.sample(a0 + (a1 - a0) * u1);
            final c0 = crown(u0 + 1e-4), c1 = crown(u1 - 1e-4);
            final top0 = t + 2 == tiers.length ? p.y - thick : tiers[t + 1];
            final top1 = t + 2 == tiers.length ? r.y - thick : tiers[t + 1];
            for (final sg in [-1.0, 1.0]) {
              final h = sg * (half - 0.35);
              sup.quad(q(p, h, math.min(c0, top0)), q(r, h, math.min(c1, top1)), q(r, h, top1), q(p, h, top0), rt(p) * sg);
            }
            if (c0 > y0 + 0.01 || c1 > y0 + 0.01) {
              sup.quad(q(p, -half + 0.35, c0), q(p, half - 0.35, c0), q(r, half - 0.35, c1), q(r, -half + 0.35, c1), down);
            }
            final jump = (c0 <= y0 + 0.01) != (c1 <= y0 + 0.01);
            if (jump) {
              final o = c0 <= y0 + 0.01 ? r : p;
              final c = math.max(c0, c1);
              sup.quad(q(o, -half + 0.35, y0), q(o, half - 0.35, y0), q(o, half - 0.35, c), q(o, -half + 0.35, c),
                  vm.Vector3(o.tx, 0, o.tz) * (c0 <= y0 + 0.01 ? 1 : -1));
            }
          }
          if (t + 2 < tiers.length) {
            for (final sg in [-1.0, 1.0]) {
              final p = spline.sample(a0), r = spline.sample(a1);
              glow.quad(q(p, sg * (half - 0.3), tiers[t + 1] - 0.05), q(r, sg * (half - 0.3), tiers[t + 1] - 0.05),
                  q(r, sg * (half - 0.3), tiers[t + 1] + 0.05), q(p, sg * (half - 0.3), tiers[t + 1] + 0.05), rt(p) * sg);
            }
          }
        }
      }
    } else if (style != 'bridge') {
      final gap = style == 'steel' ? 15.0 : 24.0;
      for (double s = s0 + gap / 2; s < s1; s += gap) {
        final o = spline.sample(s);
        final top = o.y - thick;
        if (top < 1.4) continue;
        if (style == 'steel') {
          for (final sg in [-1.0, 1.0]) {
            sup
              ..box(q(o, sg * 5.7, top / 2), vm.Vector3(0.5, top, 0.5), o.yaw)
              ..cylinder(q(o, sg * 5.7, top - 1.6), q(o, sg * 3.6, top - 0.2), 0.12, 0.12, seg: 5)
              ..box(q(o, sg * 5.7, 0.25), vm.Vector3(1.0, 0.5, 1.0), o.yaw);
          }
          sup.box(q(o, 0, top - 0.35), vm.Vector3(12.4, 0.7, 0.5), o.yaw);
        } else {
          sup
            ..cylinder(q(o, 0, 0), q(o, 0, top), 1.05, 1.25, seg: 12)
            ..box(q(o, 0, top - 0.45), vm.Vector3(11.6, 0.9, 1.6), o.yaw);
        }
      }
    }
    final (String body, String edge, double rough, double metal) = switch (style) {
      'steel' => ('#2F4A4A', '#3E6460', 0.55, 0.55),
      'brick_arch' => ('#6E3B30', '#83493B', 0.86, 0.02),
      'stone_arch' => ('#9C8560', '#B49A72', 0.85, 0.02),
      'bridge' => ('#3A4658', '#8794A8', 0.55, 0.45),
      _ => ('#39455A', '#4A586F', 0.74, 0.08),
    };
    if (!deck.isEmpty) {
      world.mirrorRef.add(fs.Node(name: 'Deck_$style', mesh: fs.Mesh(deck.build(), world.shaders.deck)));
    }
    _add(trim, pbr(hexColor(edge), roughness: rough, metallic: metal), 'DeckTrim_$style');
    _add(sup, pbr(hexColor(body), roughness: rough, metallic: metal), 'DeckSupports_$style');
    _add(glow, unlit(hexColor((level.route['accent'] as String?) ?? '#38BDF8', 2.0)), 'DeckNeon_$style');
  }

  // ------------------------------------------------------ finale podium
  void _finalePodium() {
    final f = level.finale;
    final b = MeshBuf(), glow = MeshBuf();
    vm.Vector3 p(double r, double a, double y) => vm.Vector3(f.x + math.cos(a) * r, y, f.z + math.sin(a) * r);
    const n = 32;
    void ring(MeshBuf m, double r0, double r1, double y) {
      for (int i = 0; i < n; i++) {
        final a = 2 * math.pi * i / n, c = 2 * math.pi * (i + 1) / n;
        m.quad(p(r0, a, y), p(r1, a, y), p(r1, c, y), p(r0, c, y), vm.Vector3(0, 1, 0));
      }
    }

    ring(b, 0, 11.5, f.y - 0.01);
    for (int i = 0; i < n; i++) {
      final a = 2 * math.pi * i / n, c = 2 * math.pi * (i + 1) / n;
      final o = vm.Vector3(math.cos(a), 0, math.sin(a));
      b
        ..quad(p(11.5, a, f.y - 1.1), p(11.5, c, f.y - 1.1), p(11.5, c, f.y), p(11.5, a, f.y), o)
        ..quad(p(9.5, a, 0), p(9.5, c, 0), p(11.5, c, f.y - 1.1), p(11.5, a, f.y - 1.1), o);
      glow.quad(p(11.55, a, f.y - 0.35), p(11.55, c, f.y - 0.35), p(11.55, c, f.y - 0.15), p(11.55, a, f.y - 0.15), o);
    }
    _add(b, pbr(hexColor('#2B3750'), roughness: 0.55, metallic: 0.3), 'FinalePodium');
    ring(glow, 5.2, 5.9, f.y + 0.02);
    ring(glow, 2.6, 3.1, f.y + 0.02);
    _add(glow, unlit(hexColor((level.route['accent'] as String?) ?? '#FF4F00', 2.2)), 'FinaleRings');
  }
}

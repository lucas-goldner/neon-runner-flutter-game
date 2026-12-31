import 'dart:math' as math;

import 'package:flutter_scene/scene.dart' as fs;
import 'package:vector_math/vector_math.dart' as vm;

import 'mesh_buf.dart';
import 'route_spline.dart';
import 'world_builder.dart';

/// Street lamps along the whole route, alternating sides: post and arm, a
/// lit head, the beam you see in the rain, and the round of light on the
/// ground. Every part is one merged mesh.
class StreetLamps {
  StreetLamps(this.world);
  final ShibuyaWorld world;

  static const double spacing = 27, height = 6.8;

  void build() {
    final post = MeshBuf(), head = MeshBuf();
    final cone = MeshBuf()..useColors = true, pool = MeshBuf()..useColors = true;
    final sp = world.spline, level = world.level;
    final look = world.shaders.look;
    final lamp = hexColor(look.lamp);
    final o = RouteSample();

    // keep clear of rails and wall-run panels, which use the same verges
    final keep = <List<double>>[
      for (final key in ['wallRuns', 'grindRails'])
        for (final w in level.route[key] as List<dynamic>? ?? const [])
          for (final q in w['points'] as List<dynamic>)
            [(q[0] as num).toDouble(), (q[2] as num).toDouble()],
    ];

    final movers = [
      for (final m in level.route['movers'] as List<dynamic>? ?? const [])
        if (m['kind'] == 'cross' || m['kind'] == 'swing') (m['s'] as num).toDouble(),
    ];

    // spots inside halls or landmark walls, worked out by the level kit
    final off = {for (final v in level.route['noLamps'] as List<dynamic>? ?? const []) (v as num).round()};

    int n = 0;
    // none in front of the finale
    final end = sp.length - (level.isTokyo ? 12 : 48);
    for (double s = 16; s < end; s += spacing, n++) {
      sp.sample(s, o);
      if (o.surface == 'hero_ramp' || o.surface == 'viaduct' || o.surface == 'ramp') continue;
      if (off.contains(s.round()) || movers.any((m) => (m - s).abs() < 6)) continue;
      final deck = o.surface == 'skyramp';
      final side = n.isEven ? 1.0 : -1.0;
      final lat = deck ? 6.55 : 7.9;
      final bx = o.x + o.rx * lat * side, bz = o.z + o.rz * lat * side;
      if (world.inScramblePlaza(bx, bz) || world.insideBuilding(bx, bz, 0.4)) continue;
      if (keep.any((k) => (k[0] - bx).abs() < 3.4 && (k[1] - bz).abs() < 3.4)) continue;

      vm.Vector3 p(double l, double y) => vm.Vector3(o.x + o.rx * l * side, o.y + y, o.z + o.rz * l * side);
      final top = height, reach = lat - 2.5;
      post
        ..cylinder(p(lat, 0), p(lat, 0.7), 0.13, 0.17, seg: 8)
        ..cylinder(p(lat, 0.7), p(lat, top - 0.7), 0.06, 0.1, seg: 8);
      // swan neck
      var prev = p(lat, top - 0.7);
      for (int i = 1; i <= 5; i++) {
        final t = i / 5 * math.pi / 2;
        final q = p(lat - (lat - reach) * (1 - math.cos(t)), top - 0.7 + 0.7 * math.sin(t));
        post.cylinder(prev, q, 0.05, 0.05, seg: 6);
        prev = q;
      }
      post.box(p(reach - 0.25, top + 0.02), vm.Vector3(0.34, 0.12, 1.0), o.yaw + math.pi / 2);
      head.box(p(reach - 0.25, top - 0.06), vm.Vector3(0.26, 0.06, 0.86), o.yaw + math.pi / 2);

      // beam: an open cone, UV v = 0 at the lamp
      const seg = 18;
      const r0 = 0.16, r1 = 3.0;
      final c = p(reach - 0.25, 0);
      vm.Vector3 ring(double a, double r, double y) =>
          vm.Vector3(c.x + math.cos(a) * r, o.y + y, c.z + math.sin(a) * r);
      int first = 0;
      for (int i = 0; i <= seg; i++) {
        final a = i / seg * 2 * math.pi;
        final nn = vm.Vector3(math.cos(a), (r1 - r0) / top, math.sin(a))..normalize();
        final i0 = cone.vertex(ring(a, r0, top - 0.1), nn, i / seg, 0, lamp);
        cone.vertex(ring(a, r1, 0.05), nn, i / seg, 1, lamp);
        if (i == 0) first = i0;
        if (i > 0) {
          final b = first + i * 2;
          cone
            ..tri(b - 2, b - 1, b)
            ..tri(b, b - 1, b + 1);
        }
      }

      // pool, following the slope of the road
      const half = 5.2;
      final fwd = RouteSample(), back = RouteSample();
      sp.sample(math.min(sp.length, s + half), fwd);
      sp.sample(math.max(0, s - half), back);
      final slope = (fwd.y - back.y) / (2 * half);
      vm.Vector3 g(double l, double t) => vm.Vector3(
          o.x + o.rx * l * side + o.tx * t, o.y + 0.045 + slope * t, o.z + o.rz * l * side + o.tz * t);
      final inner = reach - 0.25;
      pool.quad(g(inner - half, -half), g(inner + half, -half), g(inner + half, half), g(inner - half, half),
          vm.Vector3(0, 1, 0), color: lamp);
    }

    void add(MeshBuf b, fs.Material m, String name) {
      if (!b.isEmpty) world.refRoot.add(fs.Node(name: name, mesh: fs.Mesh(b.build(), m)));
    }

    add(post, pbr(hexColor('#1A2130'), roughness: 0.38, metallic: 0.85), 'StreetLampPosts');
    add(head, unlit(vm.Vector4(lamp.x * 7, lamp.y * 7, lamp.z * 7, 1)), 'StreetLampHeads');
    add(cone, world.shaders.cone, 'StreetLampBeams');
    add(pool, world.shaders.pool, 'StreetLampPools');
  }
}

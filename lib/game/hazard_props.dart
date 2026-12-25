import 'dart:math' as math;

import 'package:flutter_scene/scene.dart' as fs;
import 'package:vector_math/vector_math.dart' as vm;

import 'glb_library.dart';
import 'hero_sim.dart';
import 'mesh_buf.dart';
import 'movers.dart';
import 'prim_model.dart';
import 'route_spline.dart';
import 'world_builder.dart';

vm.Vector3 _v(double x, double y, double z) => vm.Vector3(x, y, z);

/// Draws the moving obstacles of a level ([MoverRt]). What stands still is
/// merged into a few meshes; every moving part is a node of its own that is
/// only shown while the runner is near.
class HazardProps {
  HazardProps(this.world, this.sim, this._car);
  final ShibuyaWorld world;
  final HeroSim sim;

  /// Builds a street vehicle and adds it to the world.
  final fs.Node Function(String type) _car;

  static const double _show = 190;
  static const amber = '#FFB01F', pink = '#FF2E8A', red = '#FF3B30', green = '#2BE38B';

  final MeshBuf _steel = MeshBuf(), _amber = MeshBuf(), _red = MeshBuf(), _pit = MeshBuf()..useColors = true;
  final MeshBuf _hazard = MeshBuf(), _haze = MeshBuf()..useColors = true;
  final List<void Function(double time, double dt)> _sync = [];
  final List<bool Function()> _near = [];

  late final fs.Material _dark = pbr(hexColor('#1B2333'), roughness: 0.45, metallic: 0.6);
  late final fs.Material _amberGlow = unlit(hexColor(amber, 2.4));
  late final fs.Material _pinkGlow = unlit(hexColor(pink, 2.6));
  late final fs.Material _redGlow = unlit(hexColor(red, 2.4));
  late final fs.Material _greenGlow = unlit(hexColor(green, 1.9));

  void build() {
    if (sim.movers.isEmpty) return;
    for (final m in sim.movers) {
      switch (m.kind) {
        case MoverKind.swing:
          _swing(m);
        case MoverKind.laser:
          _laser(m);
        case MoverKind.drop:
          _drop(m);
        case MoverKind.roll:
          _roll(m);
        case MoverKind.pit:
          _trench(m);
        case MoverKind.piston:
          _piston(m);
        case MoverKind.cross:
          _cross(m);
      }
    }
    void add(MeshBuf b, fs.Material mat, String name) {
      if (!b.isEmpty) world.refRoot.add(fs.Node(name: name, mesh: fs.Mesh(b.build(), mat)));
    }

    add(_steel, _dark, 'HazardSteel');
    add(_hazard, pbr(hexColor('#E0901A'), emissive: hexColor(amber, 0.35), roughness: 0.5), 'HazardPaint');
    add(_amber, _amberGlow, 'HazardAmber');
    add(_red, _redGlow, 'HazardRed');
    if (!_haze.isEmpty) {
      world.refRoot.add(fs.Node(name: 'HazardPitGlow', mesh: fs.Mesh(_haze.build(), world.shaders.haze)));
    }
    if (!_pit.isEmpty) {
      world.mirrorRef.add(fs.Node(name: 'HazardPits', mesh: fs.Mesh(_pit.build(), world.shaders.pit)));
    }
  }

  void sync(double time, double dt) {
    for (int i = 0; i < _sync.length; i++) {
      if (_near[i]()) _sync[i](time, dt);
    }
  }

  // ------------------------------------------------------------ helpers
  /// A node that follows [m]: shown while near, moved by [update].
  void _part(MoverRt m, fs.Node n, void Function(double time, double dt) update, {fs.Node? parent}) {
    n.visible = false;
    (parent ?? world.refRoot).add(n);
    _near.add(() {
      final on = m.ahead > -16 && m.ahead < _show;
      if (n.visible != on) n.visible = on;
      return on;
    });
    _sync.add(update);
  }

  static vm.Vector3 _at(RouteSample o, double lat, double y, [double fwd = 0]) =>
      _v(o.x + o.rx * lat + o.tx * fwd, o.y + y, o.z + o.rz * lat + o.tz * fwd);

  /// 1 in front of the runner, sinking to 0 behind: the camera follows right
  /// through the spot.
  static double _clear(MoverRt m) => (1 - (-m.ahead - 1.2) / 2.6).clamp(0.0, 1.0);

  static vm.Matrix4 _slot(RouteSample o, double lat, double y, [double yaw = 0]) =>
      GlbLibrary.slot(o.x + o.rx * lat, o.y + y, o.z + o.rz * lat, o.yaw + yaw);

  // models used where a level brings none of its own
  static const _wreckingBall = [
    {'shape': 'sphere', 'pos': [0, 0, 0], 'r': 1.5, 'color': '#39435A', 'metal': 0.7, 'rough': 0.35, 'seg': 24, 'rings': 14},
    {'shape': 'torus', 'pos': [0, 0, 0], 'r': 1.5, 'tube': 0.1, 'axis': 'y', 'color': '#FFB01F', 'emissive': '#FF8A00', 'glow': 1.8},
    {'shape': 'cylinder', 'pos': [0, 1.3, 0], 'r': 0.4, 'height': 0.4, 'color': '#1B2333', 'metal': 0.7, 'rough': 0.35},
  ];
  static const _bigBall = [
    {'shape': 'sphere', 'pos': [0, 0, 0], 'r': 1.15, 'color': '#C22B2B', 'emissive': '#FF3B30', 'glow': 0.35, 'seg': 24, 'rings': 14},
    {'shape': 'torus', 'pos': [0, 0, 0], 'r': 1.15, 'tube': 0.07, 'axis': 'x', 'color': '#FFE08A', 'emissive': '#FFC53D', 'glow': 1.6},
    {'shape': 'torus', 'pos': [0, 0, 0], 'r': 1.15, 'tube': 0.07, 'axis': 'z', 'color': '#FFE08A', 'emissive': '#FFC53D', 'glow': 1.6},
  ];

  PrimModel _model(String key, List<Map<String, Object>> fallback) {
    final d = world.level.meta[key] as Map<String, dynamic>?;
    return PrimModel((d?['parts'] as List<dynamic>?) ?? fallback, prop: true);
  }

  late final PrimModel _ballModel = _model('swinger', _wreckingBall);
  late final PrimModel _rollModel = _model('roller', _bigBall);

  // -------------------------------------------------------------- swing
  late final fs.MeshGeometry _chain = () {
    final b = MeshBuf();
    final len = MoverRt.chain - sim.swingR;
    for (int i = 0; i < 16; i++) {
      final y = -len * (i + 0.5) / 16;
      b.box(_v(0, y, 0), i.isEven ? _v(0.2, len / 16 * 1.1, 0.07) : _v(0.07, len / 16 * 1.1, 0.2), 0);
    }
    return b.build();
  }();

  late final fs.MeshGeometry _shadowRing = () {
    final b = MeshBuf();
    _ringFlat(b, 1.25, 1.5);
    _ringFlat(b, 0.0, 0.32);
    return b.build();
  }();

  static void _ringFlat(MeshBuf b, double r0, double r1, {int seg = 28, double y = 0}) {
    for (int i = 0; i < seg; i++) {
      final a = 2 * math.pi * i / seg, c = 2 * math.pi * (i + 1) / seg;
      vm.Vector3 p(double r, double t) => _v(math.cos(t) * r, y, math.sin(t) * r);
      b.quad(p(r0, a), p(r1, a), p(r1, c), p(r0, c), _v(0, 1, 0));
    }
  }

  void _swing(MoverRt m) {
    final o = world.spline.sample(m.s);
    const top = MoverRt.pivotY, half = 6.72;
    // a lattice gantry over the track
    for (final sg in [-1.0, 1.0]) {
      _steel
        ..box(_at(o, sg * half, 0.2), _v(0.9, 0.4, 1.3), o.yaw)
        ..box(_at(o, sg * half, top / 2, -0.4), _v(0.16, top, 0.16), o.yaw)
        ..box(_at(o, sg * half, top / 2, 0.4), _v(0.16, top, 0.16), o.yaw);
      for (int i = 0; i < 6; i++) {
        final y0 = 0.5 + i * (top - 0.6) / 6, y1 = 0.5 + (i + 1) * (top - 0.6) / 6;
        _steel.cylinder(_at(o, sg * half, y0, i.isEven ? -0.4 : 0.4), _at(o, sg * half, y1, i.isEven ? 0.4 : -0.4), 0.05, 0.05, seg: 4);
      }
      for (int i = 0; i < 3; i++) {
        _hazard.box(_at(o, sg * half, 0.8 + i * 0.7, -0.5), _v(0.34, 0.34, 0.05), o.yaw);
      }
      _red.box(_at(o, sg * half, top + 0.45), _v(0.3, 0.3, 0.3), o.yaw);
    }
    for (final z in [-0.4, 0.4]) {
      _steel
        ..cylinder(_at(o, -half, top, z), _at(o, half, top, z), 0.09, 0.09, seg: 6)
        ..cylinder(_at(o, -half, top + 0.7, 0), _at(o, half, top + 0.7, 0), 0.08, 0.08, seg: 6);
    }
    for (int i = 0; i < 9; i++) {
      final a = -half + 2 * half * i / 9, b = -half + 2 * half * (i + 1) / 9;
      for (final z in [-0.4, 0.4]) {
        _steel.cylinder(_at(o, i.isEven ? a : b, top, z), _at(o, i.isEven ? b : a, top + 0.7), 0.04, 0.04, seg: 4);
      }
      _amber.box(_at(o, (a + b) / 2, top - 0.12, -0.42), _v(0.5, 0.07, 0.07), o.yaw);
    }
    _steel.box(_at(o, 0, top - 0.05), _v(0.9, 0.5, 1.0), o.yaw);
    // the thing on its chain
    final arm = fs.Node(name: 'HazardSwing');
    arm
      ..add(fs.Node(mesh: fs.Mesh(_chain, _dark)))
      ..add(_ballModel.node()..localTransform = vm.Matrix4.translationValues(0, -MoverRt.chain, 0));
    final pivot = _slot(o, 0, top - 0.2);
    _part(m, arm, (t, dt) {
      arm.localTransform = pivot * (vm.Matrix4.identity()..rotateZ(-m.swingAngle));
    });
    // its landing point, sliding over the road
    final ring = fs.Node(name: 'HazardSwingMark', mesh: fs.Mesh(_shadowRing, _redGlow));
    _part(m, ring, (t, dt) => ring.localTransform = _slot(o, m.swingLateral, 0.06), parent: world.mirrorRef);
  }

  // -------------------------------------------------------------- laser
  static const double _beamHalf = 5.75;

  fs.MeshGeometry _beams(bool up) {
    final b = MeshBuf();
    for (final y in [0.0, MoverRt.beamGap]) {
      b.cylinder(_v(-_beamHalf, y, 0), _v(_beamHalf, y, 0), 0.055, 0.055, seg: 6);
    }
    // arrows between the beams: over it, or under it
    for (int i = 0; i < 6; i++) {
      final x = -4.5 + i * 1.8;
      const g = MoverRt.beamGap;
      for (final sx in [-1.0, 1.0]) {
        final y0 = up ? 0.42 * g : 0.58 * g, y1 = up ? 0.75 * g : 0.25 * g, w = up ? 0.13 : -0.13;
        b.quad(_v(x, y1 + w, -0.02), _v(x, y1, -0.02), _v(x + sx * 0.36, y0, -0.02), _v(x + sx * 0.36, y0 + w, -0.02),
            _v(0, 0, -1));
      }
    }
    return b.build();
  }

  late final fs.MeshGeometry _beamJump = _beams(true), _beamSlide = _beams(false);
  late final fs.MeshGeometry _sledge = () {
    final b = MeshBuf();
    for (final sg in [-1.0, 1.0]) {
      b
        ..box(_v(sg * (_beamHalf + 0.12), 0, 0), _v(0.36, 0.3, 0.46), 0)
        ..box(_v(sg * (_beamHalf + 0.12), MoverRt.beamGap, 0), _v(0.36, 0.3, 0.46), 0);
    }
    return b.build();
  }();

  void _laser(MoverRt m) {
    final o = world.spline.sample(m.s);
    for (final sg in [-1.0, 1.0]) {
      final x = sg * (_beamHalf + 0.2);
      _steel
        ..box(_at(o, x, 0.12), _v(0.9, 0.24, 1.1), o.yaw)
        ..box(_at(o, x + sg * 0.18, 1.55), _v(0.22, 3.1, 0.3), o.yaw)
        ..box(_at(o, x, 3.1), _v(0.6, 0.18, 0.6), o.yaw);
      _amber.box(_at(o, x, 3.27), _v(0.26, 0.16, 0.26), o.yaw);
    }
    // the line on the ground it guards
    for (int i = 0; i < 8; i++) {
      _amber.quad(_at(o, -5.4 + i * 1.4, 0.045, -0.1), _at(o, -4.5 + i * 1.4, 0.045, -0.1), _at(o, -4.5 + i * 1.4, 0.045, 0.1),
          _at(o, -5.4 + i * 1.4, 0.045, 0.1), _v(0, 1, 0));
    }
    final n = fs.Node(name: 'HazardLaser');
    final jump = fs.Node(mesh: fs.Mesh(_beamJump, _amberGlow)), slide = fs.Node(mesh: fs.Mesh(_beamSlide, _pinkGlow));
    n
      ..add(fs.Node(mesh: fs.Mesh(_sledge, _dark)))
      ..add(jump)
      ..add(slide);
    _part(m, n, (t, dt) {
      n.localTransform = _slot(o, 0, m.beamY);
      final up = m.beamY > (MoverRt.beamLow + MoverRt.beamHigh) / 2;
      final live = _clear(m) > 0.5 && (!m.hit || (m.hitTime < 0.5 && (m.hitTime * 24).floor().isEven));
      jump.visible = live && !up;
      slide.visible = live && up;
    });
  }

  // --------------------------------------------------------------- drop
  late final fs.MeshGeometry _crateBody = (MeshBuf()..box(_v(0, 0.6, 0), _v(2.3, 1.14, 1.5), 0)).build();
  late final fs.MeshGeometry _crateEdges = () {
    final b = MeshBuf();
    const w = 1.17, h = MoverRt.crateH, d = 0.77, t = 0.09;
    for (final x in [-w, w]) {
      for (final z in [-d, d]) {
        b.box(_v(x, h / 2, z), _v(t, h, t), 0);
      }
      for (final y in [t / 2, h - t / 2]) {
        b.box(_v(x, y, 0), _v(t, t, 2 * d), 0);
      }
    }
    for (final z in [-d, d]) {
      for (final y in [t / 2, h - t / 2]) {
        b.box(_v(0, y, z), _v(2 * w, t, t), 0);
      }
      // an arrow up on both faces: this side up, and hop over
      for (final sx in [-1.0, 1.0]) {
        b.quad(_v(0, 0.95, z * 1.01), _v(0, 0.78, z * 1.01), _v(sx * 0.42, 0.42, z * 1.01), _v(sx * 0.42, 0.59, z * 1.01),
            _v(0, 0, z.sign));
      }
    }
    return b.build();
  }();
  late final fs.MeshGeometry _droneBody = () {
    final b = MeshBuf()..box(_v(0, 0, 0), _v(0.9, 0.26, 0.9), 0);
    for (final x in [-1.0, 1.0]) {
      for (final z in [-1.0, 1.0]) {
        b
          ..cylinder(_v(0, 0.02, 0), _v(x * 0.95, 0.12, z * 0.95), 0.05, 0.05, seg: 5)
          ..cylinder(_v(x * 0.95, 0.05, z * 0.95), _v(x * 0.95, 0.24, z * 0.95), 0.1, 0.1, seg: 6);
      }
    }
    for (final x in [-0.45, 0.45]) {
      b.cylinder(_v(x, -0.1, 0), _v(x * 1.3, -0.55, 0), 0.04, 0.04, seg: 4);
    }
    return b.build();
  }();
  late final fs.MeshGeometry _rotors = () {
    final b = MeshBuf();
    for (final x in [-1.0, 1.0]) {
      for (final z in [-1.0, 1.0]) {
        final c = _v(x * 0.95, 0.26, z * 0.95);
        for (int i = 0; i < 16; i++) {
          final a = 2 * math.pi * i / 16, e = 2 * math.pi * (i + 1) / 16;
          vm.Vector3 p(double r, double t) => c + _v(math.cos(t) * r, 0, math.sin(t) * r);
          b.quad(p(0.5, a), p(0.57, a), p(0.57, e), p(0.5, e), _v(0, 1, 0));
        }
      }
    }
    b.box(_v(0, -0.05, -0.47), _v(0.5, 0.08, 0.05), 0);
    return b.build();
  }();
  late final fs.MeshGeometry _target = () {
    final b = MeshBuf();
    _ringFlat(b, 1.2, 1.38);
    _ringFlat(b, 0.55, 0.66);
    for (final (x, z) in [(1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0)]) {
      b.box(_v(x * 1.3, 0, z * 1.3), _v(x == 0 ? 0.12 : 0.6, 0.01, z == 0 ? 0.12 : 0.6), 0);
    }
    return b.build();
  }();

  void _drop(MoverRt m) {
    final o = world.spline.sample(m.s);
    final crateMat = pbr(hexColor('#3A2C52'), emissive: hexColor('#6B3FA0', 0.12), roughness: 0.6);
    for (int i = 0; i < m.lanes.length; i++) {
      final lat = kLaneW * m.lanes[i];
      final crate = fs.Node(name: 'HazardCrate')
        ..add(fs.Node(mesh: fs.Mesh(_crateBody, crateMat)))
        ..add(fs.Node(mesh: fs.Mesh(_crateEdges, _amberGlow)));
      _part(m, crate, (t, dt) {
        final gone = m.hit && m.hitLane == m.lanes[i];
        final sway = m.falling[i] < 0 ? math.sin(t * 2.1 + i) * 0.14 : 0.0;
        crate.localTransform = _slot(o, lat + sway, gone ? -30 : m.crateY(i) + sway.abs() - 1.4 * (1 - _clear(m)));
      });
      final drone = fs.Node(name: 'HazardDrone')
        ..add(fs.Node(mesh: fs.Mesh(_droneBody, _dark)))
        ..add(fs.Node(mesh: fs.Mesh(_rotors, _greenGlow)));
      _part(m, drone, (t, dt) {
        // away it goes once the crate is off
        final f = math.max(0.0, m.falling[i]);
        final sway = math.sin(t * 2.1 + i) * 0.14;
        drone.localTransform = _slot(o, lat + sway + lat.sign * f * f * 2.5,
            MoverRt.crateFrom + MoverRt.crateH + 0.55 + sway.abs() + f * f * 6);
      });
      final mark = fs.Node(name: 'HazardTarget', mesh: fs.Mesh(_target, _redGlow));
      _part(m, mark, (t, dt) {
        final landed = m.falling[i] >= MoverRt.fallTime;
        final blink = m.falling[i] >= 0 || (t * 3.2 + i * 0.5) % 1 < 0.62;
        final k = m.falling[i] > 0 ? 1 - 0.3 * (m.falling[i] / MoverRt.fallTime).clamp(0.0, 1.0) : 1.0;
        mark.localTransform = _slot(o, lat, landed || !blink ? -30 : 0.06)..scaleByDouble(k, 1, k, 1);
      }, parent: world.mirrorRef);
    }
  }

  // --------------------------------------------------------------- roll
  void _roll(MoverRt m) {
    final spin = _rollModel.node(), n = fs.Node(name: 'HazardRoller')..add(spin);
    final o = RouteSample();
    double kick = 0;
    _part(m, n, (t, dt) {
      if (!m.hit) kick = 0;
      world.spline.sample(m.rollS, o);
      var lat = m.rollLateral, y = sim.rollR;
      if (m.hit) {
        if (kick == 0) kick = m.rollLateral >= sim.lateral ? 1 : -1;
        final h = m.hitTime;
        lat += kick * 9 * h;
        y = math.max(sim.rollR, sim.rollR + 9 * h - 13 * h * h);
      }
      n.localTransform = _slot(o, lat, y);
      spin.localTransform = vm.Matrix4.identity()..rotateX(-m.rolled / sim.rollR + (m.hit ? m.hitTime * 6 : 0));
    });
  }

  // --------------------------------------------------------------- pit
  void _trench(MoverRt m) {
    const half = 5.9, step = 1.1;
    final c = m.length / step;
    final up = _v(0, 1, 0);
    for (int i = 0; i < c.round(); i++) {
      final a = world.spline.sample(m.s + i * step), b = world.spline.sample(m.s + (i + 1) * step);
      final base = _pit.vertexCount;
      for (final (o, z) in [(a, i * step), (b, (i + 1) * step)]) {
        for (final lat in [-half, half]) {
          _pit.vertex(_at(o, lat, 0.035), up, lat, z, vm.Vector4(o.tx * 0.5 + 0.5, o.tz * 0.5 + 0.5, 0, 1));
        }
      }
      _pit
        ..tri(base, base + 1, base + 2)
        ..tri(base + 1, base + 3, base + 2);
    }
    final a = world.spline.sample(m.s), b = world.spline.sample(m.s + m.length);
    // painted edge and warning lights at the near side, a plain lip beyond
    for (int i = 0; i < 12; i++) {
      final x = -half + (i + 0.25) * 2 * half / 12, w = half / 12;
      _amber.quad(_at(a, x, 0.05, -0.75), _at(a, x + w, 0.05, -0.75), _at(a, x + w + 0.3, 0.05, -0.12), _at(a, x + 0.3, 0.05, -0.12), up);
    }
    // light and heat rising out of it
    final hot = hexColor('#FF7A1C');
    for (final (at, h) in [(0.35, 1.3), (0.7, 2.0), (0.98, 2.8)]) {
      final o = world.spline.sample(m.s + m.length * at);
      final n = _v(-o.tx, 0, -o.tz), base = _haze.vertexCount;
      for (final (lat, y) in [(-half, 0.0), (half, 0.0), (half, h), (-half, h)]) {
        _haze.vertex(_at(o, lat, 0.04 + y), n, lat, y / h, hot);
      }
      _haze
        ..tri(base, base + 1, base + 2)
        ..tri(base, base + 2, base + 3);
    }
    for (final o in [a, b]) {
      _steel.box(_at(o, 0, 0.05), _v(2 * half + 0.3, 0.12, 0.16), o.yaw);
    }
    for (final o in [a, b]) {
      for (final sg in [-1.0, 1.0]) {
        _steel.cylinder(_at(o, sg * 6.15, 0), _at(o, sg * 6.15, 1.0), 0.05, 0.07, seg: 6);
        _amber.box(_at(o, sg * 6.15, 1.1), _v(0.24, 0.24, 0.24), o.yaw);
      }
    }
  }

  // ------------------------------------------------------------- piston
  late final fs.MeshGeometry _pillar = () {
    final b = MeshBuf()..box(_v(0, 0.5, 0), _v(2.5, 1, 1.5), 0);
    return b.build();
  }();
  late final fs.MeshGeometry _pillarGlow = () {
    // unit height: chevrons on both faces and a lit crown
    final b = MeshBuf()..box(_v(0, 0.985, 0), _v(2.56, 0.05, 1.56), 0);
    for (final z in [-0.76, 0.76]) {
      for (int k = 0; k < 3; k++) {
        final y = 0.16 + k * 0.26;
        for (final sx in [-1.0, 1.0]) {
          b.quad(_v(0, y, z), _v(0, y + 0.1, z), _v(sx * 1.0, y + 0.24, z), _v(sx * 1.0, y + 0.14, z), _v(0, 0, z.sign));
        }
      }
    }
    return b.build();
  }();
  late final fs.MeshGeometry _collar = () {
    final b = MeshBuf();
    for (final sg in [-1.0, 1.0]) {
      b
        ..box(_v(sg * 1.42, 0, 0), _v(0.12, 0.04, 2.0), 0)
        ..box(_v(0, 0, sg * 0.94), _v(2.9, 0.04, 0.12), 0);
    }
    return b.build();
  }();

  void _piston(MoverRt m) {
    final o = world.spline.sample(m.s);
    for (final l in [-1, 0, 1]) {
      final lat = kLaneW * l;
      final n = fs.Node(name: 'HazardPiston')
        ..add(fs.Node(mesh: fs.Mesh(_pillar, _dark)))
        ..add(fs.Node(mesh: fs.Mesh(_pillarGlow, _amberGlow)));
      _part(m, n, (t, dt) {
        final h = math.max(0.03, m.pistonY(l) * _clear(m));
        n.localTransform = _slot(o, lat, 0.02)..scaleByDouble(1, h, 1, 1);
      });
      final shut = fs.Node(mesh: fs.Mesh(_collar, _redGlow)), open = fs.Node(mesh: fs.Mesh(_collar, _greenGlow));
      final c = fs.Node(name: 'HazardPistonCollar', localTransform: _slot(o, lat, 0.05))
        ..add(shut)
        ..add(open);
      _part(m, c, (t, dt) {
        final up = m.pistonY(l) > MoverRt.pistonH * 0.5;
        shut.visible = up;
        open.visible = !up;
      });
    }
  }

  // -------------------------------------------------------------- cross
  void _cross(MoverRt m) {
    final o = world.spline.sample(m.s);
    // where the lights go and which way: stop lines and arrows on the road
    final d = m.crossDir;
    for (final z in [-1.75, 1.75]) {
      for (int i = 0; i < 9; i++) {
        _amber.quad(_at(o, -6.1 + i * 1.4, 0.05, z - 0.07), _at(o, -5.3 + i * 1.4, 0.05, z - 0.07),
            _at(o, -5.3 + i * 1.4, 0.05, z + 0.07), _at(o, -6.1 + i * 1.4, 0.05, z + 0.07), _v(0, 1, 0));
      }
    }
    for (int i = 0; i < 4; i++) {
      final x = -4.6 + i * 3.0;
      for (final sz in [-1.0, 1.0]) {
        _amber.quad(_at(o, x + d * 0.5, 0.05), _at(o, x + d * 0.15, 0.05), _at(o, x - d * 0.55, 0.05, sz * 0.75),
            _at(o, x - d * 0.2, 0.05, sz * 0.75), _v(0, 1, 0));
      }
    }
    final car = sim.crossCars[m.index % sim.crossCars.length];
    final n = _car(car.$1);
    world.refRoot.remove(n);
    final yaw = math.atan2(o.rx * d, o.rz * d);
    _part(m, n, (t, dt) {
      final p = _at(o, m.crossLateral, 0);
      n.localTransform = GlbLibrary.slot(p.x, p.y, p.z, yaw);
    });
  }
}

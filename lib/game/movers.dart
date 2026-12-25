import 'dart:math' as math;

/// Moving obstacles (`route.movers` of a level).
///
/// * [swing]  something heavy on a chain sweeps across the track: two lanes
///   are blocked, the lane it has just left is free
/// * [laser]  a beam across all lanes that glides between low (jump) and high
///   (slide)
/// * [drop]   drones release crates into the lanes marked on the ground
/// * [roll]   something round rolls towards the runner and may change lanes
/// * [pit]    an open trench across all lanes: jump
/// * [piston] three pillars pump up and down; one lane is always open
/// * [cross]  a car dashes across the street: pass behind it
enum MoverKind { swing, laser, drop, roll, pit, piston, cross }

double _smooth(double t) {
  final x = t.clamp(0.0, 1.0);
  return x * x * (3 - 2 * x);
}

/// One moving obstacle. Periodic ones run on their own clock, which speeds up
/// or slows down a little while the runner approaches so that they arrive
/// together at the phase the level was built for. What you see coming is
/// therefore always solvable, at any running speed.
class MoverRt {
  MoverRt(Map<String, dynamic> d, this.index)
      : kind = MoverKind.values.byName(d['kind'] as String),
        s = (d['s'] as num).toDouble(),
        safe = ((d['safe'] as num?) ?? 0).round(),
        lane = ((d['lane'] as num?) ?? 0).round(),
        from = ((d['from'] as num?) ?? (d['lane'] as num?) ?? 0).round(),
        high = d['high'] == true,
        length = ((d['length'] as num?) ?? 0).toDouble(),
        travel = ((d['travel'] as num?) ?? 15).toDouble(),
        lanes = [for (final l in d['lanes'] as List<dynamic>? ?? const []) (l as num).round()] {
    reset();
  }

  final MoverKind kind;
  final int index;

  /// Where the runner meets it, metres along the route.
  final double s;

  /// The open lane ([swing], [piston], [cross]).
  final int safe;

  /// The lane it ends up in and the one it starts from ([roll]).
  final int lane, from;

  /// The beam is up, so slide ([laser]).
  final bool high;

  /// Extent along the track ([pit]).
  final double length;

  /// How far ahead of [s] a [roll] starts.
  final double travel;

  /// Lanes that get a crate ([drop]).
  final List<int> lanes;

  // ---- constants shared with the view
  static const double laneW = 3.6;
  static const double pivotY = 9.2, chain = 7.2, swingAmp = 0.7; // rad
  static const double pistonH = 2.5, pistonHalf = 1.3;
  static const double crateH = 1.2, crateFrom = 7.6, fallTime = 0.55;
  static const double beamLow = 0.42, beamHigh = 1.52, beamGap = 0.62;
  static const double kerb = 9.0;
  static const double _rollRate = 0.3, _crossRate = 0.27;

  // ---- state
  double phase = 0;

  /// Metres still to go to the runner (negative once passed).
  double ahead = 1e9;
  bool passed = false, hit = false;

  /// Seconds since the runner hit it.
  double hitTime = 0;

  /// Seconds since each crate was released, -1 before.
  late List<double> falling;

  void reset() {
    phase = index * 1.7;
    ahead = 1e9;
    passed = hit = false;
    hitTime = 0;
    falling = List.filled(lanes.length, -1);
  }

  static double _period(MoverKind k) => switch (k) {
        MoverKind.swing => 3.0,
        MoverKind.laser => 3.2,
        MoverKind.piston => 3.9,
        _ => 0,
      };

  double get _omega => 2 * math.pi / _period(kind);

  /// Phase at which the runner is meant to meet it.
  double get _meet => switch (kind) {
        // on its way out of the open lane, over the other two
        MoverKind.swing => safe < 0 ? 0.42 : math.pi + 0.42,
        // a second after the last change
        MoverKind.laser => high ? 1.68 * math.pi : 0.68 * math.pi,
        MoverKind.piston => 0.77 * 2 * math.pi / 3,
        _ => 0,
      };

  void step(double dt, double heroS, double speed) {
    ahead = s - heroS;
    if (hit) hitTime += dt;
    if (ahead < -40 || ahead > 220) return;
    if (_period(kind) > 0) {
      var w = _omega;
      if (ahead > 0 && ahead < 205 && speed > 4) {
        final eta = ahead / speed;
        var err = (_meet - (phase + w * eta)) % (2 * math.pi);
        if (err > math.pi) err -= 2 * math.pi;
        w += (err / math.max(0.25, eta)).clamp(-0.5 * w, 0.5 * w);
      }
      phase = (phase + w * dt) % (2 * math.pi);
    }
    for (int i = 0; i < falling.length; i++) {
      if (falling[i] >= 0) {
        falling[i] += dt;
      } else if (ahead < 60 - 9.0 * i) {
        falling[i] = 0;
      }
    }
  }

  // ---- swing
  double get swingAngle => swingAmp * math.sin(phase);
  double get swingLateral => chain * math.sin(swingAngle);
  double get swingY => pivotY - chain * math.cos(swingAngle);

  // ---- laser: height of the lower of the two beams
  double get beamY {
    final u = phase / math.pi; // 0..1 low, 1..2 high
    final up = u < 1 ? 1 - _smooth(u / 0.16) : _smooth((u - 1) / 0.16);
    return beamLow + (beamHigh - beamLow) * up;
  }

  // ---- piston: height per lane (-1, 0, 1)
  double pistonY(int l) {
    if (hit && l == hitLane) return pistonH * (1 - _smooth(hitTime / 0.12));
    final u = phase / (2 * math.pi / 3);
    final k = u.floor() % 3, f = _smooth((u - u.floor()) / 0.28);
    int open(int i) => switch (i % 3) { 0 => safe, 1 => _other(0), _ => _other(1) };
    if (l == open(k)) return pistonH * (1 - f);
    if (l == open(k + 2)) return pistonH * f;
    return pistonH;
  }

  int _other(int i) => [for (final l in [-1, 0, 1]) if (l != safe) l][i];
  int hitLane = 0;

  // ---- roll: position along the track and across it
  double get rollS => s + (_rollRate * ahead).clamp(-60.0, travel);
  double get rollLateral {
    final t = _smooth(1 - (ahead - 20) / 32);
    return laneW * (from + (lane - from) * t);
  }

  /// Distance rolled so far, for the spin.
  double get rolled => travel - (rollS - s);

  // ---- cross: across the street, from the open lane's kerb
  double get crossLateral {
    final dir = safe < 0 ? 1.0 : -1.0;
    return dir * math.max(-kerb, 2.2 - _crossRate * ahead);
  }

  double get crossDir => safe < 0 ? 1 : -1;

  // ---- drop: height of a crate's underside above the track
  double crateY(int i) {
    final t = falling[i];
    if (t < 0) return crateFrom;
    final u = t / fallTime;
    if (u < 1) return crateFrom * (1 - u * u);
    final b = (t - fallTime) / 0.22; // one small bounce
    return b < 1 ? 0.3 * 4 * b * (1 - b) : 0;
  }

  /// What the runner will find in [l] on arrival: 0 jump, 1 slide, 2 leave
  /// the lane, null free.
  int? blocks(int l) => switch (kind) {
        MoverKind.pit => 0,
        MoverKind.laser => high ? 1 : 0,
        MoverKind.drop => lanes.contains(l) ? 0 : null,
        MoverKind.roll => l == lane ? 2 : null,
        _ => l == safe ? null : 2,
      };
}

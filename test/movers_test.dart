// Moving obstacles are fair: whatever the running speed, the way through that
// the level was built for is open when the runner arrives.
//   flutter test test/movers_test.dart
import 'dart:io';
import 'dart:math' as math;

import 'package:flutter_test/flutter_test.dart';
import 'package:neon_scramble/game/game_state.dart';
import 'package:neon_scramble/game/hero_sim.dart';
import 'package:neon_scramble/game/level_data.dart';
import 'package:neon_scramble/game/movers.dart';

const speeds = [16.0, 22.0, 28.0, 33.0, 39.0, 45.0];

/// Runs up to the obstacle from 215 m away and calls [at] while within
/// [reach] metres of it.
void approach(MoverRt m, double speed, double reach, void Function(double ahead) at) {
  m.reset();
  for (double s = m.s - 215; s < m.s + 8; s += speed / 60) {
    m.step(1 / 60, s, speed);
    if (m.ahead.abs() < reach) at(m.ahead);
  }
}

void main() {
  test('swing: the open lane is clear, the other two are not', () {
    for (final v in speeds) {
      for (final safe in [-1, 1]) {
        for (int i = 0; i < 5; i++) {
          final m = MoverRt({'kind': 'swing', 's': 500, 'safe': safe}, i);
          approach(m, v, 1.2, (_) {
            expect((m.swingLateral - 3.6 * safe).abs(), greaterThan(1.6 * .85 + .4 + .45), reason: '$v m/s, lane $safe');
          });
          approach(m, v, 0.4, (_) => expect(m.swingLateral * safe, lessThan(-0.6)));
        }
      }
    }
  });

  test('laser: up or down as planned, and settled for at least 0.6 s', () {
    for (final v in speeds) {
      for (final high in [true, false]) {
        for (int i = 0; i < 5; i++) {
          final m = MoverRt({'kind': 'laser', 's': 500, 'high': high}, i);
          approach(m, v, v * 0.6, (ahead) {
            if (ahead > -1) {
              expect(m.beamY, closeTo(high ? MoverRt.beamHigh : MoverRt.beamLow, 0.01), reason: '$v m/s, $ahead m to go');
            }
          });
        }
      }
    }
  });

  test('pistons: only the open lane is down, settled for 0.4 s', () {
    for (final v in speeds) {
      for (final safe in [-1, 0, 1]) {
        final m = MoverRt({'kind': 'piston', 's': 500, 'safe': safe}, safe + 3);
        approach(m, v, v * 0.42, (ahead) {
          if (ahead < -1) return;
          for (final l in [-1, 0, 1]) {
            expect(m.pistonY(l), closeTo(l == safe ? 0 : MoverRt.pistonH, 0.02), reason: '$v m/s lane $l');
          }
        });
      }
    }
  });

  test('roller: ends in its lane, crates are down, the car has left the lane', () {
    for (final v in speeds) {
      final r = MoverRt({'kind': 'roll', 's': 500, 'lane': 1, 'from': -1}, 0);
      approach(r, v, 12, (_) => expect(r.rollLateral, closeTo(3.6, 0.05)));
      final d = MoverRt({'kind': 'drop', 's': 500, 'lanes': [0, 1]}, 0);
      approach(d, v, 4, (_) => expect(math.max(d.crateY(0), d.crateY(1)), lessThan(0.35), reason: '$v m/s'));
      final c = MoverRt({'kind': 'cross', 's': 500, 'safe': -1}, 0);
      approach(c, v, 1.4, (_) => expect(c.crossLateral - 2.8 - 0.3, greaterThan(-3.6 + 0.4)));
    }
  });

  test('a jump clears as much on a climb as on the flat', () {
    double apex(HeroSim sim, double from) {
      sim.reset();
      sim.seek(from / sim.spline.length);
      double best = 0;
      sim.pressJump();
      for (int i = 0; i < 40; i++) {
        sim.step(1 / 60);
        best = math.max(best, sim.y - sim.spline.sample(sim.s).y);
      }
      return best;
    }

    final level = ShibuyaLevel.parse(File('assets/data/levels/cairo.json').readAsStringSync());
    final sim = HeroSim(level, GameState()..finishLoading()..beginRun());
    sim.movers.clear();
    // the steepest and the flattest 40 m
    double rise(double s) => sim.spline.sample(s + 40).y - sim.spline.sample(s).y;
    final spots = [for (double s = 100; s < sim.spline.length - 200; s += 10) s]..sort((a, b) => rise(a).compareTo(rise(b)));
    final flat = spots.where((s) => rise(s).abs() < 0.02).first, steep = spots.last;
    expect(rise(steep), greaterThan(4));
    expect(apex(sim, steep), closeTo(apex(sim, flat), 0.25));
  });

  test('the autopilot gets through nearly all of them, in every level', () {
    final files = [
      File('assets/data/shibuya_level.json'),
      ...Directory('assets/data/levels').listSync().whereType<File>().where((f) => !f.path.endsWith('index.json')),
    ];
    final only = Platform.environment['CITY'];
    for (final f in files) {
      final level = ShibuyaLevel.parse(f.readAsStringSync());
      if (only != null && !only.split(',').contains(level.cityId)) continue;
      final st = GameState()..finishLoading();
      final sim = HeroSim(level, st);
      if (sim.movers.isEmpty) continue;
      st.toggleAutoPilot();
      sim.reset();
      st.beginRun();
      for (int i = 0; i < 60 * 600 && !sim.routeComplete; i++) {
        sim.step(1 / 60);
        st.tick(1 / 60);
        sim.events.clear();
      }
      final hit = [for (final m in sim.movers) if (m.hit) '${m.kind.name}@${m.s.round()}'];
      final met = sim.movers.where((m) => m.passed).length;
      stdout.writeln('${level.cityId}: ${sim.movers.length} moving obstacles, met $met, hit ${hit.length} $hit');
      expect(sim.routeComplete, isTrue);
      expect(met, greaterThan(sim.movers.length * 0.85));
      expect(hit.length, lessThanOrEqualTo((met * 0.15).ceil()));
    }
  });
}

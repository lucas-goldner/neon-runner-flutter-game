// Headless play-tester: runs every level through HeroSim without rendering.
//   flutter test test/playtest_test.dart
import 'dart:convert';
import 'dart:io';
import 'dart:math' as math;

import 'package:flutter_test/flutter_test.dart';
import 'package:neon_scramble/game/game_state.dart';
import 'package:neon_scramble/game/hero_sim.dart';
import 'package:neon_scramble/game/level_data.dart';

Map<String, String> _levels() {
  final out = {'tokyo': 'assets/data/shibuya_level.json'};
  final dir = Directory('assets/data/levels');
  if (dir.existsSync()) {
    for (final f in dir.listSync().whereType<File>()) {
      final n = f.uri.pathSegments.last;
      if (n.endsWith('.json') && n != 'index.json') out[n.replaceAll('.json', '')] = f.path;
    }
  }
  final only = Platform.environment['CITY'];
  if (only != null) out.removeWhere((k, _) => !only.split(',').contains(k));
  return out;
}

class Run {
  int stumbles = 0, steps = 0, sparks = 0, roofs = 0;
  double time = 0, s = 0;
  bool done = false;
  final List<String> hits = [];
}

Run play(ShibuyaLevel level, {required bool bot, double maxT = 700}) {
  final st = GameState()..finishLoading();
  final sim = HeroSim(level, st);
  if (bot) st.toggleAutoPilot();
  sim.reset();
  st.beginRun();
  final r = Run();
  var last = 0;
  var wasRoof = false;
  while (r.time < maxT && !sim.routeComplete) {
    sim.step(1 / 60);
    st.tick(1 / 60);
    sim.events.clear();
    r.time += 1 / 60;
    r.steps++;
    expect(sim.x.isFinite && sim.y.isFinite && sim.speed.isFinite, isTrue);
    if (sim.stumbles != last) {
      last = sim.stumbles;
      r.hits.add('${sim.s.toStringAsFixed(0)}/${sim.laneIndex}/${st.callout?.label}');
    }
    if (sim.onRoof && !wasRoof) r.roofs++;
    wasRoof = sim.onRoof;
  }
  r
    ..stumbles = sim.stumbles
    ..sparks = sim.sparkCount
    ..s = sim.s
    ..done = sim.routeComplete;
  return r;
}

int _lanes(Map<String, dynamic> mover) => switch (mover['kind']) {
      'roll' => 1,
      'drop' || 'swing' || 'piston' || 'cross' => 2,
      _ => 3,
    };

void main() {
  _levels().forEach((id, path) {
    test('play $id', () {
      final level = ShibuyaLevel.parse(File(path).readAsStringSync());
      final auto = play(level, bot: true);
      final idle = play(level, bot: false);
      final r = level.route;
      final ev = <double>[
        for (final e in r['streetBarriers'] as List) (e['s'] as num).toDouble(),
        for (final e in r['lowBars'] as List? ?? const []) (e['s'] as num).toDouble(),
        for (final e in r['slidePortals'] as List) (e['s'] as num).toDouble(),
        for (final e in r['platforms'] as List? ?? const []) (e['s0'] as num).toDouble(),
        // counted per blocked lane, like the rows they stand in for
        for (final e in r['movers'] as List? ?? const [])
          for (int i = 0; i < _lanes(e as Map<String, dynamic>); i++) (e['s'] as num).toDouble(),
      ]..sort();
      final km = level.routeLength / 1000;
      stdout.writeln(jsonEncode({
        'level': id,
        'length': level.routeLength.round(),
        'obstaclesPerKm': (ev.length / km).round(),
        'moving': (r['movers'] as List? ?? const []).length,
        'sparks': (r['sparks'] as List? ?? const []).length,
        'bot': {'done': auto.done, 'sec': auto.time.round(), 'hits': auto.stumbles, 'sparks': auto.sparks, 'roofs': auto.roofs},
        'idle': {'done': idle.done, 'sec': idle.time.round(), 'hits': idle.stumbles, 's': idle.s.round()},
      }));
      if (!idle.done) stdout.writeln('   idle stuck: ${idle.hits.skip(math.max(0, idle.hits.length - 4)).join('  ')}');
      stdout.writeln('   bot hits at ${auto.hits.take(40).join('  ')}');
      expect(auto.done, isTrue, reason: 'autopilot must finish $id');
      expect(idle.done, isTrue, reason: 'the no-fail run must always finish $id');
      expect(math.max(1, idle.stumbles), greaterThan(auto.stumbles));
    });
  });
}

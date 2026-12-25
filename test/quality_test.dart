import 'package:flutter_test/flutter_test.dart';
import 'package:neon_scramble/game/quality.dart';

void main() {
  bool run(FrameGovernor g, double fps, double seconds) {
    var down = false;
    for (int i = 0; i < fps * seconds; i++) {
      down = g.add(1 / fps) || down;
    }
    return down;
  }

  test('a smooth game keeps its level', () {
    expect(run(FrameGovernor(), 60, 20), isFalse);
    expect(run(FrameGovernor(), 45, 20), isFalse);
  });

  test('a slow one steps down within four seconds', () {
    expect(run(FrameGovernor(), 25, 4), isTrue);
  });

  test('a hidden tab or a single hitch does not count', () {
    final g = FrameGovernor();
    for (int i = 0; i < 10; i++) {
      expect(run(g, 60, 1), isFalse);
      expect(g.add(4), isFalse);
      expect(g.add(0.2), isFalse);
    }
  });
}

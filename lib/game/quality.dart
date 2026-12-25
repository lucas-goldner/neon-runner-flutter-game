import 'package:flutter/foundation.dart' show TargetPlatform, defaultTargetPlatform;
import 'package:flutter_scene/scene.dart' as fs;

/// Graphics levels. [auto] starts at a level that suits the device and steps
/// down when frames run long (see [FrameGovernor]).
enum GfxQuality {
  auto('Auto'),
  high('High'),
  medium('Medium'),
  low('Low');

  const GfxQuality(this.label);
  final String label;

  static GfxQuality _deviceLevel() {
    final phone = defaultTargetPlatform == TargetPlatform.iOS || defaultTargetPlatform == TargetPlatform.android;
    return phone ? medium : high;
  }

  /// The level [auto] currently stands for.
  static GfxQuality autoLevel = _deviceLevel();

  GfxQuality get resolved => this == auto ? autoLevel : this;

  /// The player's choice, kept while they switch cities. `?gfx=low` in the
  /// address presets it on the web.
  static GfxQuality current = values.firstWhere(
      (q) => q.name == Uri.base.queryParameters['gfx'], orElse: () => auto);

  /// Resolution of the road's mirror image against the screen; 0 is none.
  double get mirrorScale => switch (resolved) { high => 0.5, medium => 0.34, _ => 0.0 };

  void applyTo(fs.Scene scene, {bool adaptive = true}) {
    final q = resolved;
    scene.renderScale = q == low ? 0.72 : 1.0;
    scene.renderQuality
      ..adaptive = adaptive && this == auto
      ..targetFrameRate = 60
      ..minRenderScale = 0.7
      ..adaptiveTiers = true;
    scene.postProcess.bloom
      ..enabled = q != low
      ..threshold = 1.15
      ..intensity = 0.2
      ..scatter = 0.68;
  }
}

/// Watches frame times on [GfxQuality.auto]. The renderer first lowers its
/// own resolution; when three seconds in a row still average under 40 frames
/// a second, [add] returns true and the caller drops a level. It never steps
/// back up, so the picture does not flicker between levels.
class FrameGovernor {
  static const double windowSeconds = 3, slowFrame = 1 / 40;

  double _time = 0;
  int _frames = 0;

  void reset() {
    _time = 0;
    _frames = 0;
  }

  /// Adds one frame of [dt] seconds.
  bool add(double dt) {
    // a pause (hidden tab, a breakpoint), not a slow frame
    if (dt > 0.5) {
      reset();
      return false;
    }
    _time += dt;
    _frames++;
    if (_time < windowSeconds) return false;
    final slow = _time / _frames > slowFrame;
    reset();
    return slow;
  }
}

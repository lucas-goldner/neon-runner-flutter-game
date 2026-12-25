import 'package:flutter/foundation.dart' show TargetPlatform, defaultTargetPlatform;
import 'package:flutter_scene/scene.dart' as fs;

/// Graphics levels. [auto] picks one for the device and lets the renderer
/// lower its resolution when frames run long.
enum GfxQuality {
  auto('Auto'),
  high('High'),
  medium('Medium'),
  low('Low');

  const GfxQuality(this.label);
  final String label;

  /// The level this setting stands for on this device.
  GfxQuality get resolved {
    if (this != auto) return this;
    final phone = defaultTargetPlatform == TargetPlatform.iOS || defaultTargetPlatform == TargetPlatform.android;
    return phone ? medium : high;
  }

  GfxQuality get next => values[(index + 1) % values.length];

  /// `?gfx=low` in the address picks a level on the web.
  static GfxQuality fromUrl() {
    final v = Uri.base.queryParameters['gfx'];
    return values.firstWhere((q) => q.name == v, orElse: () => auto);
  }

  double get mirrorScale => switch (resolved) { high => 0.5, medium => 0.34, _ => 0.0 };

  void applyTo(fs.Scene scene, {bool adaptive = true}) {
    final q = resolved;
    scene.renderScale = q == low ? 0.72 : 1.0;
    scene.renderQuality
      ..adaptive = adaptive && this == auto
      ..targetFrameRate = 60
      ..minRenderScale = 0.55
      ..adaptiveTiers = true;
    scene.postProcess.bloom
      ..enabled = q != low
      ..threshold = 1.0
      ..intensity = 0.32
      ..scatter = 0.68;
    scene.ambientOcclusion.enabled = false;
  }
}

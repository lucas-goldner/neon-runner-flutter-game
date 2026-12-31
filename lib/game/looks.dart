import 'dart:math' as math;

import 'package:flutter_scene/scene.dart' as fs;
import 'package:vector_math/vector_math.dart' as vm;

import 'level_data.dart';
import 'quality.dart';
import 'world_builder.dart' show hexColor;

vm.Vector3 _rgb(String hex, [double k = 1]) {
  final c = hexColor(hex, k);
  return vm.Vector3(c.x, c.y, c.z);
}

enum Weather { rain, clear, dust, snow, confetti, petals, embers }

/// The sky, light and colour mood of one city.
class CityLook {
  const CityLook({
    required this.zenith,
    required this.middle,
    required this.horizon,
    required this.glow,
    required this.glowPower,
    required this.orb,
    required this.orbSize,
    required this.stars,
    required this.cloudLit,
    required this.cloudDark,
    required this.cover,
    required this.key,
    required this.keyPower,
    required this.ambient,
    required this.neon,
    required this.wetness,
    this.haze = 0.5,
    this.saturation = 1.08,
    this.trim = 0.4,
    this.media = 0.1,
    this.lamp = '#FFC27A',
    this.weather = Weather.rain,
    this.orbHeight = 0.36,
    this.fallColor,
    this.water,
    this.aurora = 0,
    this.auroraLow = '#3DFFB0',
    this.auroraHigh = '#8A4DFF',
    this.ground = '#2A3140',
    this.street = '#222937',
    this.pavement = '#4A4F5C',
    this.roof = '#232C3E',
  });

  /// `meta.theme.look` of a level file. Colours are `#RRGGBB`; whatever is
  /// left out comes from [base].
  factory CityLook.fromJson(Map<String, dynamic> j, CityLook base) {
    double d(String k, double fb) => (j[k] as num?)?.toDouble() ?? fb;
    String c(String k, String fb) => (j[k] as String?) ?? fb;
    return CityLook(
      zenith: c('zenith', base.zenith),
      middle: c('middle', base.middle),
      horizon: c('horizon', base.horizon),
      glow: c('glow', base.glow),
      glowPower: d('glow_power', base.glowPower),
      orb: c('orb', base.orb),
      orbSize: d('orb_size', base.orbSize),
      orbHeight: d('orb_height', base.orbHeight),
      stars: d('stars', base.stars),
      cloudLit: c('cloud_lit', base.cloudLit),
      cloudDark: c('cloud_dark', base.cloudDark),
      cover: d('clouds', base.cover),
      key: c('key', base.key),
      keyPower: d('key_power', base.keyPower),
      ambient: [for (final v in j['ambient'] as List<dynamic>? ?? base.ambient) (v as num).toDouble()],
      neon: [for (final v in j['neon'] as List<dynamic>? ?? base.neon) v as String],
      wetness: d('wetness', base.wetness),
      haze: d('haze', base.haze),
      saturation: d('saturation', base.saturation),
      trim: d('trim', base.trim),
      media: d('media', base.media),
      lamp: c('lamp', base.lamp),
      fallColor: j['fall_color'] as String?,
      water: j['water'] as String?,
      aurora: d('aurora', base.aurora),
      auroraLow: c('aurora_low', base.auroraLow),
      auroraHigh: c('aurora_high', base.auroraHigh),
      ground: c('ground', base.ground),
      street: c('street', base.street),
      pavement: c('pavement', base.pavement),
      roof: c('roof', base.roof),
      weather: Weather.values.byName(c('weather', base.weather.name)),
    );
  }

  final String zenith, middle, horizon, glow, orb, cloudLit, cloudDark, key, lamp;
  final double glowPower, orbSize, stars, cover, keyPower, wetness, haze, saturation, trim, media;

  /// Colour of whatever falls or drifts through the air, if not the usual one.
  final String? fallColor;

  /// What still water shines like where nothing is mirrored; the sky if unset.
  final String? water;

  /// Northern lights: strength, and the colours of their lower and upper edge.
  final double aurora;
  final String auroraLow, auroraHigh;

  /// Open ground, tarmac, pavements and roofs (snow, sand, clay tiles).
  final String ground, street, pavement, roof;

  /// Height of the moon or sun above the horizon, in radians.
  final double orbHeight;
  final Weather weather;

  /// Multiplies the neon-street environment light.
  final List<double> ambient;

  /// Three neon colours used by trims, shop signs and the glow on the walls.
  final List<String> neon;

  static const tokyo = CityLook(
    zenith: '#080A26', middle: '#231C5E', horizon: '#7B2F86', glow: '#FF3D8B', glowPower: 0.55,
    orb: '#FFF1DC', orbSize: 0.045, stars: 0.7, cloudLit: '#8A4A9C', cloudDark: '#0E0F2E', cover: 0.5,
    key: '#C9D4FF', keyPower: 1.15, ambient: [1.05, 0.95, 1.1],
    neon: ['#1FA8FF', '#FF2D7E', '#FF6A1A'], wetness: 0.72, trim: 0.55, media: 0.32, lamp: '#FFD9A8',
  );
  static const saoPaulo = CityLook(
    zenith: '#0C1038', middle: '#3B2B78', horizon: '#C4527A', glow: '#FF7A3D', glowPower: 0.8,
    orb: '#FFE3C2', orbSize: 0.04, stars: 0.45, cloudLit: '#C0607E', cloudDark: '#1A1440', cover: 0.62,
    key: '#FFD0C0', keyPower: 1.2, ambient: [1.15, 0.95, 1.05],
    neon: ['#19D3A2', '#FF3F8E', '#FFB01F'], wetness: 0.66, trim: 0.45, media: 0.16,
  );
  static const newYork = CityLook(
    zenith: '#050C2A', middle: '#143A80', horizon: '#C4703E', glow: '#FF9A3C', glowPower: 0.75,
    orb: '#FFEFD2', orbSize: 0.055, stars: 1, cloudLit: '#4C5F9C', cloudDark: '#0A1536', cover: 0.34,
    key: '#C4D6FF', keyPower: 1.25, ambient: [1.05, 0.98, 1.0],
    neon: ['#2F8BFF', '#FF3B3B', '#FFB52E'], wetness: 0.62, trim: 0.5, media: 0.3,
  );
  static const london = CityLook(
    zenith: '#081A24', middle: '#19485A', horizon: '#5E9096', glow: '#E8B25E', glowPower: 0.4,
    orb: '#E9F4F2', orbSize: 0.04, stars: 0.15, cloudLit: '#5D8C94', cloudDark: '#0C222C', cover: 0.9,
    key: '#BFE2EA', keyPower: 1.0, ambient: [0.88, 1.05, 1.08],
    neon: ['#23C4C9', '#FF4A55', '#FFB347'], wetness: 0.92, haze: 0.62, saturation: 1.02, trim: 0.3, media: 0.08,
    lamp: '#FFC98A',
  );
  static const berlin = CityLook(
    zenith: '#0A0622', middle: '#331A74', horizon: '#2E78B4', glow: '#B13DFF', glowPower: 0.6,
    orb: '#EDE6FF', orbSize: 0.042, stars: 0.8, cloudLit: '#5B4AB0', cloudDark: '#100B30', cover: 0.46,
    key: '#CFC6FF', keyPower: 1.1, ambient: [1.0, 0.95, 1.15],
    neon: ['#22D3EE', '#B13DFF', '#FF3D7F'], wetness: 0.68, trim: 0.5, media: 0.12, lamp: '#FFD08A',
  );
  static const rome = CityLook(
    zenith: '#1A2458', middle: '#74508E', horizon: '#F0864A', glow: '#FFB347', glowPower: 0.95,
    orb: '#FFB866', orbSize: 0.065, stars: 0.25, cloudLit: '#F2906E', cloudDark: '#3A2A5C', cover: 0.5,
    key: '#FFC898', keyPower: 1.6, ambient: [1.25, 1.0, 0.92],
    neon: ['#FF9A3C', '#FF5A6E', '#6FA8FF'], wetness: 0.46, trim: 0.15, media: 0, lamp: '#FFB866',
    orbHeight: 0.2,
  );

  static CityLook of(ShibuyaLevel level) {
    final base = switch (level.cityId) {
      'sao_paulo' => saoPaulo,
      'new_york' => newYork,
      'london' => london,
      'berlin' => berlin,
      'rome' => rome,
      _ => tokyo,
    };
    final own = level.theme['look'] as Map<String, dynamic>?;
    return own == null ? base : CityLook.fromJson(own, base);
  }

  vm.Vector3 get fog {
    final h = _rgb(horizon), m = _rgb(middle);
    return (h * 0.42 + m * 0.58) * 0.62;
  }

  vm.Vector3? get fallRgb => fallColor == null ? null : _rgb(fallColor!);
  vm.Vector3 get keyColor => _rgb(key);
  vm.Vector3 neonRgb(int i, [double k = 1]) => _rgb(neon[i], k);
}

/// The game's own shaders (`assets/shaders/*.fmat`), set up for one city.
class CityShaders {
  CityShaders._(this.look, this.level);

  final CityLook look;
  final ShibuyaLevel level;
  late final fs.PreprocessedMaterial road, sidewalk, street, deck, sky, hero, water, foliage, model, gem, pit, haze, towers, mids, lows, skyline, cone, pool;

  /// Directions towards the moon (or sun), in the scene's frame.
  late final vm.Vector3 orbDir, keyDir;

  static Future<CityShaders> load(ShibuyaLevel level) async {
    final look = CityLook.of(level);
    final s = CityShaders._(look, level);

    // The moon hangs a little to the side of where the run is heading.
    final a = level.waypoints.first, b = level.waypoints.last;
    final yaw = math.atan2(-(b.z - a.z), b.x - a.x) - 0.42;
    vm.Vector3 dir(double el) =>
        vm.Vector3(math.cos(yaw) * math.cos(el), math.sin(el), math.sin(yaw) * math.cos(el));
    s.orbDir = dir(look.orbHeight);
    s.keyDir = dir(0.72);

    Future<fs.PreprocessedMaterial> load(String name) => fs.loadFmatMaterial('assets/shaders/$name.fmat');
    Future<fs.PreprocessedMaterial> road(String name, String tint, double k, double wet) async {
      final m = await load('wet_road');
      m.parameters
        ..setVec3('tint', _rgb(tint, k))
        ..setVec3('sheen', look.fog * 0.9)
        ..setFloat('wetness', wet)
        ..setFloat('rain', look.weather == Weather.rain ? 1 : 0)
        ..setFloat('carpet', name == 'ground' ? 1 : 0)
        ..setVec3('lights', _rgb(look.lamp, 2.2));
      return m;
    }

    s.road = await road('ground', look.ground, 1, look.wetness);
    s.street = await road('street', look.street, 1, look.wetness * 0.9);
    s.sidewalk = await road('sidewalk', look.pavement, 1, look.wetness * 0.45);
    s.deck = await road('deck', '#2C3342', 1, look.wetness * 0.9);

    s.sky = await load('city_sky');
    s.sky.parameters
      ..setVec3('zenith', _rgb(look.zenith))
      ..setVec3('middle', _rgb(look.middle))
      ..setVec3('horizon', _rgb(look.horizon))
      ..setVec3('glow', _rgb(look.glow, look.glowPower))
      ..setVec3('glow_dir', vm.Vector3(math.cos(yaw + 0.5), 0, math.sin(yaw + 0.5)))
      ..setVec3('orb_dir', s.orbDir)
      ..setVec3('orb_color', _rgb(look.orb))
      ..setFloat('orb_size', look.orbSize)
      ..setFloat('stars', look.stars)
      ..setVec3('cloud_lit', _rgb(look.cloudLit))
      ..setVec3('cloud_dark', _rgb(look.cloudDark))
      ..setFloat('cloud_cover', look.cover)
      ..setFloat('aurora', look.aurora)
      ..setVec3('aurora_low', _rgb(look.auroraLow))
      ..setVec3('aurora_high', _rgb(look.auroraHigh));

    final fac = level.theme['facade'] as Map<String, dynamic>? ?? const {};
    final style = level.theme['facade_style'] as Map<String, dynamic>? ?? const {};
    final win = _rgb((level.theme['window'] as String?) ?? '#FFD9A6');
    Future<fs.PreprocessedMaterial> face(String key, String fallback, double k) async {
      final m = await load('facade');
      m.parameters
        ..setVec3('wall', _rgb((fac[key] as String?) ?? fallback, k))
        ..setVec3('window', win)
        ..setVec3('neon_a', look.neonRgb(0))
        ..setVec3('neon_b', look.neonRgb(1))
        ..setVec3('neon_c', look.neonRgb(2))
        ..setFloat('classic', style[key] == 'classic' ? 1 : 0)
        ..setFloat('tall', key == 'tower' ? 1 : 0)
        ..setFloat('trim', look.trim)
        ..setFloat('media', look.media)
        ..setFloat('detail', 1)
        ..setFloat('bright', 1);
      return m;
    }

    s.towers = await face('tower', '#7D8CA8', 0.4);
    s.mids = await face('mid', '#8A92A4', 0.42);
    s.lows = await face('low', '#97938F', 0.42);
    s.skyline = await face('tower', '#7D8CA8', 0.14);
    s.hero = await load('hero');
    s.hero.parameters
      ..setVec3('rim_a', look.neonRgb(0))
      ..setVec3('rim_b', look.neonRgb(1));
    s.water = await load('water');
    s.water.parameters
      ..setVec3('sky', look.water == null ? look.fog * 1.3 : _rgb(look.water!))
      ..setVec3('light_a', _rgb(look.lamp, 1.6))
      ..setVec3('light_b', look.neonRgb(0, 1.6));
    s.gem = await load('gem');
    s.pit = await load('pit');
    s.pit.parameters
      ..setVec3('glow', _rgb('#FF6A14', 1.2))
      ..setVec3('pipe', look.neonRgb(0));
    s.model = await load('model');
    s.model.parameters
      ..setVec3('sky', look.fog * 2.2)
      ..setVec3('street', _rgb(look.lamp));
    s.foliage = await load('foliage');
    s.foliage.parameters
      ..setVec3('leaf', _rgb((level.theme['tree'] as String?) ?? '#2C5A46', 0.75))
      ..setVec3('under', _rgb(look.lamp, 1.4))
      ..setVec3('rim', _rgb(look.horizon, 2));
    s.cone = await load('light_cone');
    s.cone.parameters.setFloat('strength', 0.55);
    s.haze = await load('light_cone');
    s.haze.parameters.setFloat('strength', 0.6);
    s.pool = await load('light_pool');
    s.pool.parameters.setFloat('strength', 0.5);
    return s;
  }

  void apply(GfxQuality q) {
    final detail = q == GfxQuality.low ? 0.0 : 1.0;
    for (final m in [towers, mids, lows]) {
      m.parameters.setFloat('detail', detail);
    }
    skyline.parameters.setFloat('detail', 0);
  }

  /// Moves the clouds and lets the stars twinkle.
  void tick(double time) => sky.parameters.setFloat('time', time);

  /// Height of the mirror: the road surface the runner is on.
  void mirrorAt(double y) {
    for (final m in [road, street, sidewalk, deck, water]) {
      m.parameters.setFloat('plane_y', y);
    }
  }
}

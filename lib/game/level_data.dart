import 'dart:convert';

import 'package:flutter/services.dart' show rootBundle;

/// 2D point in route/map space: `x` = meters east, `z` = meters south
/// (the web demo's right-handed three.js frame, origin at Shibuya Scramble).
class XZ {
  const XZ(this.x, this.z);
  final double x;
  final double z;
}

/// A sampled route waypoint (8 m spacing) with unit tangent.
class RouteWaypoint {
  const RouteWaypoint({
    required this.s,
    required this.x,
    required this.y,
    required this.z,
    required this.tx,
    required this.tz,
    required this.width,
    required this.surface,
    this.deck,
  });

  final double s;
  final double x;
  final double y;
  final double z;
  final double tx;
  final double tz;
  final double width;
  final String surface;

  /// Structure style of an elevated city waypoint (`concrete`, `steel`,
  /// `brick_arch`, `stone_arch`, `bridge`).
  final String? deck;
}

/// One entry of `assets/data/levels/index.json` (the city picker).
class CityCard {
  CityCard.fromJson(Map<String, dynamic> j)
      : id = j['id'] as String,
        name = j['name'] as String,
        country = (j['country'] as String?) ?? '',
        subtitle = (j['subtitle'] as String?) ?? '',
        blurb = (j['blurb'] as String?) ?? '',
        accent = (j['accent'] as String?) ?? '#FF4F00',
        lengthM = ((j['lengthM'] as num?) ?? 0).toInt();
  final String id, name, country, subtitle, blurb, accent;
  final int lengthM;

  static List<CityCard> all = const [];
  static Future<List<CityCard>> loadAll() async {
    if (all.isNotEmpty) return all;
    final text = await rootBundle.loadString('assets/data/levels/index.json', cache: false);
    return all = [
      for (final c in jsonDecode(text) as List<dynamic>) CityCard.fromJson(c as Map<String, dynamic>),
    ];
  }
}

/// Shibuya level data exported from the web demo's bundled OpenStreetMap
/// extract (route spline, buildings, roads, rails, props). Loaded once from
/// `assets/data/shibuya_level.json`.
class ShibuyaLevel {
  ShibuyaLevel._(this.raw);

  final Map<String, dynamic> raw;

  /// Loads a level by city id (`tokyo` is the original Shibuya level).
  static Future<ShibuyaLevel> load([String id = 'tokyo']) async {
    final text = await rootBundle.loadString(
        id == 'tokyo' ? 'assets/data/shibuya_level.json' : 'assets/data/levels/$id.json',
        cache: false); // megabytes per city; a failed load must be retryable
    return ShibuyaLevel.parse(text);
  }

  factory ShibuyaLevel.parse(String text) =>
      ShibuyaLevel._(jsonDecode(text) as Map<String, dynamic>);

  /// City id; the hand-built Shibuya set pieces only exist in `tokyo`.
  String get cityId => (meta['city'] as String?) ?? 'tokyo';
  bool get isTokyo => cityId == 'tokyo';
  String get cityName => isTokyo ? 'Tokyo' : ((meta['card'] as Map)['name'] as String);
  Map<String, dynamic> get theme => (meta['theme'] as Map<String, dynamic>?) ?? const {};
  List<dynamic> get landmarks => (meta['landmarks'] as List<dynamic>?) ?? const [];
  List<dynamic> get vehicles => (meta['vehicles'] as List<dynamic>?) ?? const [];
  Map<String, dynamic>? get carriage => meta['carriage'] as Map<String, dynamic>?;
  List<dynamic> get water => (meta['water'] as List<dynamic>?) ?? const [];

  /// Finish: rooftop position, camera facing and texts.
  late final LevelFinale finale = LevelFinale._(this);

  Map<String, dynamic> get route => raw['route'] as Map<String, dynamic>;
  Map<String, dynamic> get overview => raw['overview'] as Map<String, dynamic>;
  Map<String, dynamic> get minimap => raw['minimap'] as Map<String, dynamic>;
  Map<String, dynamic> get meta => raw['meta'] as Map<String, dynamic>;
  Map<String, dynamic> get streets => raw['streets'] as Map<String, dynamic>;
  List<dynamic> get buildings => raw['buildings'] as List<dynamic>;

  double get routeLength => (route['length'] as num).toDouble();

  late final List<RouteWaypoint> waypoints = [
    for (final w in route['waypoints'] as List<dynamic>)
      RouteWaypoint(
        s: _d(w['s']),
        x: _d(w['x']),
        y: _d(w['y']),
        z: _d(w['z']),
        tx: _d(w['tx']),
        tz: _d(w['tz']),
        width: _d(w['width']),
        surface: (w['surface'] ?? 'street') as String,
        deck: w['deck'] as String?,
      ),
  ];

  static double _d(dynamic v) => (v as num?)?.toDouble() ?? 0.0;

  /// Converts `[[x, z], ...]` JSON into points.
  static List<XZ> pts(dynamic list) => [
        for (final p in list as List<dynamic>)
          XZ((p[0] as num).toDouble(), (p[1] as num).toDouble()),
      ];

  /// Converts a list of polylines `[[[x, z], ...], ...]`.
  static List<List<XZ>> lines(dynamic list) => [
        if (list != null)
          for (final l in list as List<dynamic>)
            pts(l is Map ? l['points'] : l),
      ];
}

/// The route's end point: the Google Stream rooftop in Tokyo, a landmark
/// terrace in the other cities (`meta.finale`).
class LevelFinale {
  LevelFinale._(ShibuyaLevel l) {
    double d(dynamic v) => (v as num).toDouble();
    final f = l.meta['finale'] as Map<String, dynamic>?;
    if (f != null) {
      final p = f['pos'] as List<dynamic>, q = f['lightPos'] as List<dynamic>;
      x = d(p[0]);
      y = d(p[1]);
      z = d(p[2]);
      facingYaw = d(f['facingYaw']);
      lookX = d(q[0]);
      lookY = d(q[1]);
      lookZ = d(q[2]);
      name = f['name'] as String;
      short = f['short'] as String;
      callout = f['callout'] as String;
      hudTitle = f['hudTitle'] as String;
      colors = [for (final c in f['colors'] as List<dynamic>) c as String];
      return;
    }
    final g = l.meta['googleTower'] as Map<String, dynamic>;
    final b = g['rooftopBeacon'] as List<dynamic>, sc = g['signCenter'] as List<dynamic>;
    x = d(b[0]);
    y = 22;
    z = d(b[2]);
    facingYaw = d(g['facingYaw']);
    lookX = d(sc[0]);
    lookY = d(sc[1]) + 3.2;
    lookZ = d(sc[2]);
    name = 'Google Shibuya Stream';
    short = 'STREAM';
    callout = 'GOOGLE IGNITED!';
    hudTitle = 'SHIBUYA IGNITED';
    colors = const ['#1064FF', '#EE1F19', '#FFB300', '#1064FF', '#16A34A', '#EE1F19'];
  }
  late final double x, y, z, facingYaw, lookX, lookY, lookZ;
  late final String name, short, callout, hudTitle;
  late final List<String> colors;
}

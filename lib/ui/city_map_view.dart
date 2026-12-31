import 'dart:math' as math;
import 'dart:ui' as ui;

import 'package:flutter/widgets.dart';

import '../game/level_data.dart';
import 'maps_title_card.dart' show CityPickerLayout;
import 'ui_tokens.dart';

/// Title-screen map for the OpenStreetMap cities: a dark street map fitted to
/// the route, with a light pulse running along it from start to finale.
class CityMapView extends StatelessWidget {
  const CityMapView({super.key, required this.level, required this.time, required this.cities});

  /// How many cities the start card offers: the map keeps clear of it.
  final int cities;
  final ShibuyaLevel level;
  final double time;

  @override
  Widget build(BuildContext context) => RepaintBoundary(
        child: CustomPaint(painter: _CityMapPainter(_CityMap.of(level), time, cities), size: Size.infinite),
      );
}

Color _hex(String s) => Color(int.parse('FF${s.replaceFirst('#', '')}', radix: 16));

class _CityMap {
  _CityMap._(this.level) {
    double x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
    for (final w in level.waypoints) {
      x0 = math.min(x0, w.x);
      x1 = math.max(x1, w.x);
      z0 = math.min(z0, w.z);
      z1 = math.max(z1, w.z);
    }
    route = Rect.fromLTRB(x0, z0, x1, z1);
    final wb = level.overview['bounds'] as Map<String, dynamic>;
    double d(String k) => (wb[k] as num).toDouble();
    extent = Rect.fromLTRB(d('minX'), d('minZ'), d('maxX'), d('maxZ'));
    accent = _hex((level.route['accent'] as String?) ?? '#FF4F00');
    line = _path([
      [for (final w in level.waypoints) XZ(w.x, w.z)],
    ]);
    deck = Path();
    final wps = level.waypoints;
    for (int i = 0; i + 1 < wps.length; i++) {
      if (wps[i].y < 0.3) continue;
      deck
        ..moveTo(wps[i].x, wps[i].z)
        ..lineTo(wps[i + 1].x, wps[i + 1].z);
    }
    picture = _record();
  }

  static final Map<ShibuyaLevel, _CityMap> _cache = {};
  static _CityMap of(ShibuyaLevel l) {
    if (!_cache.containsKey(l)) _cache.clear();
    return _cache.putIfAbsent(l, () => _CityMap._(l));
  }

  final ShibuyaLevel level;
  late final Rect route, extent;
  late final Color accent;
  late final Path line, deck;
  late final ui.Picture picture;

  static Path _path(List<List<XZ>> lines, {bool close = false}) {
    final p = Path();
    for (final l in lines) {
      if (l.length < 2) continue;
      p.moveTo(l[0].x, l[0].z);
      for (final q in l.skip(1)) {
        p.lineTo(q.x, q.z);
      }
      if (close) p.close();
    }
    return p;
  }

  static Paint _stroke(Color c, double w) => Paint()
    ..style = PaintingStyle.stroke
    ..color = c
    ..strokeWidth = w
    ..strokeCap = StrokeCap.round
    ..strokeJoin = StrokeJoin.round;

  ui.Picture _record() {
    final rec = ui.PictureRecorder();
    final c = Canvas(rec);
    final ov = level.overview;
    final roads = ov['roads'] as Map<String, dynamic>, rails = ov['rails'] as Map<String, dynamic>;
    List<List<XZ>> rl(String k) => ShibuyaLevel.lines(roads[k]);
    c.drawPath(_path([for (final p in ov['parks'] as List<dynamic>) ShibuyaLevel.pts(p['points'])], close: true),
        Paint()..color = const Color(0xFF17352A));
    c.drawPath(_path([for (final w in level.water) ShibuyaLevel.pts(w)], close: true),
        Paint()..color = const Color(0xFF173A66));
    final b = _path([for (final b in level.buildings) ShibuyaLevel.pts(b['footprint'])], close: true);
    c.drawPath(b, Paint()..color = const Color(0xFF1C2740));
    c.drawPath(b, _stroke(const Color(0x33708CC0), 1));
    c.drawPath(_path(rl('pedestrian')), _stroke(const Color(0xFF24304A), 3));
    c.drawPath(_path(rl('local')), _stroke(const Color(0xFF28354F), 5));
    c.drawPath(_path(rl('secondary')), _stroke(const Color(0xFF33456A), 9));
    c.drawPath(_path(rl('arterial')), _stroke(const Color(0xFF3F557F), 13));
    c.drawPath(_path(rl('expressway')), _stroke(const Color(0xFF7A6330), 13));
    c.drawPath(_path(ShibuyaLevel.lines(rails['metro'])), _stroke(const Color(0x668B5CF6), 4));
    c.drawPath(_path(ShibuyaLevel.lines(rails['yamanote'])), _stroke(const Color(0x9934A853), 4));
    c.drawPath(_path(ShibuyaLevel.lines(rails['tram'])), _stroke(const Color(0x8038BDF8), 3));
    return rec.endRecording();
  }
}

class _CityMapPainter extends CustomPainter {
  _CityMapPainter(this.m, this.time, this.cities);
  final int cities;
  final _CityMap m;
  final double time;

  @override
  void paint(Canvas canvas, Size size) {
    canvas.drawRect(Offset.zero & size, Paint()..color = const Color(0xFF0B1220));
    // Fit the route above the start card. Long north-south routes are turned
    // a quarter so they use the width of a landscape screen.
    final phone = size.width < 700;
    final card = CityPickerLayout(size, cities).cardTop(size); // top of the start card, from the bottom
    final area = Rect.fromLTRB(phone ? 48 : 70, phone ? 70 : 56, size.width - (phone ? 48 : 70),
        math.max(size.height * .3, size.height - card - 30));
    // (and wide routes on a portrait phone use its height)
    final turn = (m.route.height > m.route.width * 1.25 && area.width > area.height * 1.25) ||
        (m.route.width > m.route.height * 1.25 && area.height > area.width * 1.25);
    final rw = math.max(200.0, turn ? m.route.height : m.route.width);
    final rh = math.max(200.0, turn ? m.route.width : m.route.height);
    final k = math.min(area.width / rw, area.height / rh);
    final c = m.route.center;
    Offset p(double x, double z) {
      final dx = (x - c.dx) * k, dz = (z - c.dy) * k;
      return area.center + (turn ? Offset(dz, -dx) : Offset(dx, dz));
    }

    canvas.save();
    canvas.translate(area.center.dx, area.center.dy);
    if (turn) canvas.rotate(-math.pi / 2);
    canvas.scale(k, k);
    canvas.translate(-c.dx, -c.dy);
    canvas.drawPicture(m.picture);
    // fade the edges of the mapped area into the background
    const bg = Color(0xFF0B1220), clear = Color(0x000B1220);
    final e = m.extent;
    void fade(Rect r, Alignment from, Alignment to) => canvas.drawRect(
        r.inflate(2), Paint()..shader = LinearGradient(begin: from, end: to, colors: const [bg, clear]).createShader(r));
    fade(Rect.fromLTWH(e.left, e.top, 260, e.height), Alignment.centerLeft, Alignment.centerRight);
    fade(Rect.fromLTWH(e.right - 260, e.top, 260, e.height), Alignment.centerRight, Alignment.centerLeft);
    fade(Rect.fromLTWH(e.left, e.top, e.width, 260), Alignment.topCenter, Alignment.bottomCenter);
    fade(Rect.fromLTWH(e.left, e.bottom - 260, e.width, 260), Alignment.bottomCenter, Alignment.topCenter);
    final px = 1 / k;
    canvas.drawPath(m.line, _CityMap._stroke(m.accent.withValues(alpha: .25), 20 * px));
    canvas.drawPath(m.line, _CityMap._stroke(m.accent, 6.5 * px));
    canvas.drawPath(m.deck, _CityMap._stroke(const Color(0xFFFFFFFF), 2.4 * px));
    for (final metric in m.line.computeMetrics()) {
      for (int i = 0; i < 3; i++) {
        final a = ((time * 0.11 + i / 3) % 1) * metric.length;
        canvas.drawPath(metric.extractPath(a, a + metric.length * 0.05),
            _CityMap._stroke(const Color(0xE6FFFFFF), 7 * px));
      }
    }
    canvas.restore();

    final placed = <Rect>[Rect.fromLTRB(0, size.height - card - 4, size.width, size.height)];
    final w0 = m.level.waypoints.first, w1 = m.level.waypoints.last;
    void marker(Offset o, Color col, double r) {
      final s = 1 + 0.12 * math.sin(time * 3);
      canvas
        ..drawCircle(o, r * 1.9 * s, Paint()..color = col.withValues(alpha: .22))
        ..drawCircle(o, r, Paint()..color = col)
        ..drawCircle(o, r * .45, Paint()..color = const Color(0xFFFFFFFF));
      placed.add(Rect.fromCircle(center: o, radius: r * 2));
    }

    marker(p(w0.x, w0.z), const Color(0xFF34D399), 8);
    marker(p(w1.x, w1.z), m.accent, 10);

    void label(String text, Offset at, {bool pill = false, Color color = const Color(0xFFDCE6F4), double fs = 13}) {
      final tp = TextPainter(
        text: TextSpan(
          text: text,
          style: TextStyle(
              fontFamily: Ui.fontUi,
              fontFamilyFallback: Ui.fontFallback,
              fontSize: fs,
              fontWeight: pill ? FontWeight.w700 : FontWeight.w600,
              color: color,
              height: 1,
              shadows: const [Shadow(color: Color(0xFF0B1220), blurRadius: 5)]),
        ),
        textDirection: TextDirection.ltr,
      )..layout();
      final w = tp.width + (pill ? 18 : 6), h = tp.height + (pill ? 11 : 4);
      for (final o in [
        Offset(w / 2 + 14, 0), Offset(-w / 2 - 14, 0), Offset(0, -h / 2 - 13), Offset(0, h / 2 + 13), //
        Offset(w / 2 + 10, -h - 4), Offset(-w / 2 - 10, -h - 4), Offset(w / 2 + 10, h + 4), Offset(-w / 2 - 10, h + 4),
      ]) {
        final r = Rect.fromCenter(center: at + o, width: w, height: h);
        if (r.left < 10 || r.right > size.width - 10 || r.top < 10) continue;
        if (placed.any((q) => q.overlaps(r.inflate(3)))) continue;
        placed.add(r);
        if (pill) {
          final rr = RRect.fromRectAndRadius(r, Radius.circular(h / 2));
          canvas
            ..drawRRect(rr, Paint()..color = const Color(0xE60F1728))
            ..drawRRect(rr, _CityMap._stroke(m.accent, 1.4));
        }
        tp.paint(canvas, r.center - Offset(tp.width / 2, tp.height / 2));
        return;
      }
    }

    label(m.level.finale.name, p(w1.x, w1.z), pill: true, fs: 14);
    final labels = List<Map<String, dynamic>>.from((m.level.overview['labels'] as List<dynamic>).cast())
      ..sort((a, b) => (a['priority'] as num).compareTo(b['priority'] as num));
    for (final l in labels) {
      final at = p((l['x'] as num).toDouble(), (l['z'] as num).toDouble());
      if (!(Offset.zero & size).deflate(20).contains(at)) continue;
      final kind = l['kind'];
      if (l['label'] == m.level.finale.name) continue;
      if (kind == 'landmark') {
        canvas.drawCircle(at, 3.5, Paint()..color = const Color(0xFFFDE68A));
      }
      label(l['label'] as String, at,
          pill: kind == 'landmark',
          fs: kind == 'landmark' ? 12.5 : 11.5,
          color: kind == 'street'
              ? const Color(0xFF9CC2FF)
              : (kind == 'station' ? const Color(0xFFB8C4D8) : const Color(0xFFF1F5FB)));
    }
  }

  @override
  bool shouldRepaint(_CityMapPainter old) => old.time != time || old.m != m;
}

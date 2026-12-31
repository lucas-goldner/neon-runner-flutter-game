// The title card and HUD must fit, and stay tappable, from small phones to
// desktops.   flutter test test/layout_test.dart
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:neon_scramble/game/game_state.dart';
import 'package:neon_scramble/game/level_data.dart';
import 'package:neon_scramble/game/quality.dart';
import 'package:neon_scramble/ui/hud_overlay.dart';
import 'package:neon_scramble/ui/maps_title_card.dart';

const _cities = [
  'Tokyo', 'São Paulo', 'New York', 'London', 'Berlin', 'Rome', //
  'Paris', 'Istanbul', 'Cairo', 'Hong Kong', 'Singapore', 'Sydney', //
  'Venice', 'Reykjavík', 'Dubai', 'Mumbai', 'Bangkok', 'Seoul', //
  'San Francisco', 'Mexico City', 'Rio de Janeiro', 'Cape Town',
];

const _sizes = [Size(360, 640), Size(390, 844), Size(430, 932), Size(667, 375), Size(844, 390), Size(768, 1024), Size(1280, 720)];

Future<void> _fonts() async {
  Future<void> load(String family, List<String> files) async {
    final l = FontLoader(family);
    for (final f in files) {
      l.addFont(Future.value(ByteData.view(File('assets/fonts/$f').readAsBytesSync().buffer)));
    }
    await l.load();
  }

  await load('Inter', ['Inter-Regular.otf', 'Inter-Medium.otf', 'Inter-SemiBold.otf', 'Inter-Bold.otf']);
  await load('JetBrainsMono', ['JetBrainsMono-Medium.ttf', 'JetBrainsMono-Bold.ttf']);
}

Future<void> _pump(WidgetTester t, Size size, Widget child) async {
  t.view.physicalSize = size;
  t.view.devicePixelRatio = 1;
  addTearDown(t.view.reset);
  await t.pumpWidget(MaterialApp(home: Scaffold(body: child)));
  await t.pump(const Duration(milliseconds: 700));
}

void _onScreen(WidgetTester t, Finder f, Size size) {
  final r = t.getRect(f);
  expect(r.left >= 0 && r.top >= 0 && r.right <= size.width && r.bottom <= size.height, isTrue,
      reason: '$f at $r is outside $size');
}

void main() {
  setUpAll(_fonts);
  final cards = [
    for (final n in _cities)
      CityCard.fromJson({
        'id': n,
        'name': n,
        'subtitle': 'Brandenburger Tor → Museumsinsel → Alexanderplatz',
        'lengthM': 3400,
      }),
  ];
  for (final size in _sizes) {
    final tag = '${size.width.round()}x${size.height.round()}';
    testWidgets('title card $tag', (t) async {
      var plays = 0;
      final picked = <String>[];
      final levels = <GfxQuality>[];
      await _pump(t, size, MapsTitleCard(onPlay: () => plays++, cities: cards, cityId: 'Berlin', onCity: picked.add, onQuality: levels.add));
      expect(t.takeException(), isNull);
      _onScreen(t, find.text('PLAY'), size);
      await t.tap(find.text('PLAY'));
      // the chosen city is in sight from the start; the others may take a swipe
      _onScreen(t, find.text('Berlin'), size);
      final card = t.getRect(find.byType(CityPicker));
      expect(CityPickerLayout(size, cards.length).cardTop(size) - (size.height - card.top), inInclusiveRange(20, 150));
      for (final c in cards) {
        await t.ensureVisible(find.text(c.name));
        await t.pump();
        _onScreen(t, find.text(c.name), size);
        await t.tap(find.text(c.name));
      }
      for (final q in GfxQuality.values) {
        _onScreen(t, find.text(q.label), size);
        await t.tap(find.text(q.label));
      }
      expect(levels, GfxQuality.values);
      expect(plays, 1);
      expect(picked, [for (final c in _cities) if (c != 'Berlin') c]);
    });
    testWidgets('hud $tag', (t) async {
      final level = ShibuyaLevel.parse(File('assets/data/levels/rome.json').readAsStringSync());
      final st = GameState()
        ..phase = AppPhase.playing
        ..score = 1234567
        ..combo = 12
        ..sparks = 512
        ..sparksTotal = 700
        ..speedKmh = 128;
      var photo = 0, cities = 0, again = 0;
      Widget hud() => HudOverlay(
            state: st,
            level: level,
            onToggleAutoPilot: () {},
            onToggleMute: () {},
            onTogglePhoto: () => photo++,
            onPlayAgain: () => again++,
            onCities: () => cities++,
            onPhotoPreset: (_) {},
          );
      await _pump(t, size, hud());
      expect(t.takeException(), isNull);
      _onScreen(t, find.text('Cities'), size);
      expect(t.getRect(find.text('SCORE')).overlaps(t.getRect(find.text('Auto-Pilot'))), isFalse);
      await t.tap(find.text('Cities'));
      await t.tap(find.text('Photo'));
      expect([cities, photo], [1, 1]);
      st.photoMode = true;
      await _pump(t, size, hud());
      expect(t.takeException(), isNull);
      _onScreen(t, find.text('Resume'), size);
      await t.tap(find.text('Resume'));
      expect(photo, 2);
      st
        ..photoMode = false
        ..phase = AppPhase.finale;
      await _pump(t, size, hud());
      expect(t.takeException(), isNull);
      _onScreen(t, find.text('Play Again'), size);
      await t.tap(find.text('Play Again'));
      await t.tap(find.text('Cities').last);
      expect([again, cities], [1, 2]);
    });
  }
}

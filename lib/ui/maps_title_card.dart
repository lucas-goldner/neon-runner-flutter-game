import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../game/level_data.dart';
import '../game/quality.dart';
import 'hud_icons.dart';
import 'ui_tokens.dart';

/// `.maps-title-card` (lower-third start card) + `.osm-attribution-badge`.
class MapsTitleCard extends StatelessWidget {
  const MapsTitleCard({
    super.key,
    required this.onPlay,
    required this.cities,
    required this.cityId,
    required this.onCity,
    required this.onQuality,
  });

  final VoidCallback onPlay;
  final ValueChanged<GfxQuality> onQuality;
  final List<CityCard> cities;
  final String cityId;
  final ValueChanged<String> onCity;

  @override
  Widget build(BuildContext context) {
    final size = MediaQuery.sizeOf(context);
    final compact = size.width <= 1180;
    CityCard? city;
    for (final c in cities) {
      if (c.id == cityId) city = c;
    }
    // an even grid: three columns on upright phones, six everywhere else
    final cols = size.width < 560 ? 3 : 6;
    const gap = 8.0;
    final chipW = math.min(112.0, (size.width - 40 - 52 - 2 - gap * (cols - 1)) / cols);
    final short = size.height < 480;
    final chips = Column(
      mainAxisSize: MainAxisSize.min,
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        for (int r = 0; r * cols < cities.length; r++)
          Padding(
            padding: EdgeInsets.only(top: r == 0 ? 0 : gap),
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                for (int i = r * cols; i < math.min(cities.length, (r + 1) * cols); i++)
                  Padding(
                    padding: EdgeInsets.only(left: i == r * cols ? 0 : gap),
                    child: SizedBox(
                      width: chipW,
                      child: _CityChip(
                          card: cities[i],
                          short: short,
                          selected: cities[i].id == cityId,
                          onTap: () => onCity(cities[i].id)),
                    ),
                  ),
              ],
            ),
          ),
      ],
    );
    final title = Column(
      mainAxisSize: MainAxisSize.min,
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            const PlasmaDot(),
            const SizedBox(width: 10),
            Text(
              'NEON SCRAMBLE',
              style: Ui.ui(28, weight: FontWeight.w700, letterSpacingEm: 0.05, height: 1),
            ),
          ],
        ),
        const SizedBox(height: 5),
        Padding(
          padding: const EdgeInsets.only(left: 18),
          child: Text(
            city?.subtitle ?? '',
            style: Ui.ui(14, weight: FontWeight.w500, color: Ui.textStrongSub, height: 1.2),
          ),
        ),
      ],
    );
    return Stack(
      fit: StackFit.expand,
      children: [
        Positioned(
          left: 0,
          right: 0,
          bottom: 34,
          child: Center(
            child: ConstrainedBox(
              constraints: BoxConstraints(
                minWidth: math.min(488, size.width - 40),
                maxWidth: size.width - 40,
              ),
              child: IntrinsicWidth(
                child: GlassDock(
                  radius: 22,
                  color: Ui.surfaceGlassStrong,
                  padding: const EdgeInsets.fromLTRB(26, 20, 26, 16),
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      if (size.width < 560) ...[
                        FittedBox(fit: BoxFit.scaleDown, alignment: Alignment.centerLeft, child: title),
                        const SizedBox(height: 14),
                        _PlayButton(onTap: onPlay),
                      ] else
                        Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [title, const SizedBox(width: 28), _PlayButton(onTap: onPlay)],
                        ),
                      const SizedBox(height: 14),
                      chips,
                      const SizedBox(height: 14),
                      Container(
                        padding: const EdgeInsets.only(top: 12),
                        decoration: const BoxDecoration(
                          border: Border(
                            top: BorderSide(color: Ui.borderSubtle),
                          ),
                        ),
                        child: Wrap(
                          alignment: WrapAlignment.spaceBetween,
                          crossAxisAlignment: WrapCrossAlignment.center,
                          runSpacing: 10,
                          spacing: 20,
                          children: [
                            FittedBox(
                              fit: BoxFit.scaleDown,
                              child: ControlsStrip(items: ControlsStrip.itemsFor(size.width)),
                            ),
                            FittedBox(fit: BoxFit.scaleDown, child: _GraphicsPicker(onPick: onQuality)),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ),
          ),
        ),
        Positioned(
          left: 20,
          bottom: compact ? null : 20,
          top: compact ? 16 : null,
          child: const OsmAttributionBadge(),
        ),
      ],
    );
  }
}

/// Graphics level: Auto adapts to the device and its frame rate.
class _GraphicsPicker extends StatelessWidget {
  const _GraphicsPicker({required this.onPick});
  final ValueChanged<GfxQuality> onPick;

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Text('Graphics', style: Ui.ui(12, weight: FontWeight.w500, color: Ui.textSecondary, height: 1)),
        const SizedBox(width: 8),
        for (final q in GfxQuality.values)
          Semantics(
            button: true,
            selected: q == GfxQuality.current,
            label: 'Graphics ${q.label}',
            child: MouseRegion(
              cursor: SystemMouseCursors.click,
              child: GestureDetector(
                behavior: HitTestBehavior.opaque,
                onTap: () => onPick(q),
                child: Container(
                  padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 7),
                  decoration: BoxDecoration(
                    color: q == GfxQuality.current ? const Color(0x26FFFFFF) : null,
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: Text(q.label,
                      style: Ui.ui(12,
                          weight: FontWeight.w600,
                          color: q == GfxQuality.current ? Ui.textPrimary : Ui.textSecondary,
                          height: 1)),
                ),
              ),
            ),
          ),
      ],
    );
  }
}

/// City picker chip: name, country and route length.
class _CityChip extends StatefulWidget {
  const _CityChip({required this.card, required this.selected, required this.onTap, this.short = false});
  final CityCard card;

  /// Less padding, for screens with little height.
  final bool short;
  final bool selected;
  final VoidCallback onTap;

  @override
  State<_CityChip> createState() => _CityChipState();
}

class _CityChipState extends State<_CityChip> {
  bool _hover = false;

  @override
  Widget build(BuildContext context) {
    final c = widget.card;
    final accent = Color(int.parse('FF${c.accent.substring(1)}', radix: 16));
    final on = widget.selected;
    return Semantics(
      button: true,
      selected: on,
      label: '${c.name}, ${c.country}',
      child: MouseRegion(
        cursor: SystemMouseCursors.click,
        onEnter: (_) => setState(() => _hover = true),
        onExit: (_) => setState(() => _hover = false),
        child: GestureDetector(
          onTap: on ? null : widget.onTap,
          child: AnimatedContainer(
            duration: const Duration(milliseconds: 140),
            padding: EdgeInsets.symmetric(horizontal: 11, vertical: widget.short ? 5 : 8),
            decoration: BoxDecoration(
              color: accent.withValues(alpha: on ? .24 : (_hover ? .14 : .06)),
              borderRadius: BorderRadius.circular(12),
              border: Border.all(color: accent.withValues(alpha: on ? .95 : (_hover ? .6 : .3)), width: 1.2),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisSize: MainAxisSize.min,
              children: [
                FittedBox(
                  fit: BoxFit.scaleDown,
                  child: Text(c.name, maxLines: 1, style: Ui.ui(14, weight: FontWeight.w700, height: 1.1)),
                ),
                const SizedBox(height: 3),
                Text('${(c.lengthM / 1000).toStringAsFixed(1)} km',
                    style: Ui.mono(10.5, weight: FontWeight.w500, color: Ui.textSecondary, height: 1)),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

/// Row of `<kbd>` groups separated by `·` (title strip and onboarding hint).
class ControlsStrip extends StatelessWidget {
  /// Keyboard hints, or swipes on phone-sized screens.
  static List<(List<String>, String, bool)> itemsFor(double width) => width < 700
      ? const [
          (['←', '→'], 'Swipe lanes', false),
          (['↑'], 'Jump', false),
          (['↓'], 'Slide', false),
        ]
      : const [
          (['A', 'D'], 'Lanes', true),
          (['Space'], 'Jump / Roof Vault', false),
          (['S'], 'Slide', false),
        ];

  const ControlsStrip({
    super.key,
    required this.items,
    this.slashed = true,
    this.color = Ui.textSecondary,
  });

  final Color color;

  /// (keys, label, use "/" between keys)
  final List<(List<String>, String, bool)> items;
  final bool slashed;

  @override
  Widget build(BuildContext context) {
    final style = Ui.ui(12.5, weight: FontWeight.w500, color: color);
    final sepStyle =
        Ui.ui(12.5, weight: FontWeight.w500, color: Ui.textSecondary);
    final children = <Widget>[];
    for (int i = 0; i < items.length; i++) {
      final (keys, label, slash) = items[i];
      if (i > 0) {
        children.add(Padding(
          padding: const EdgeInsets.symmetric(horizontal: 10),
          child: Opacity(opacity: 0.65, child: Text('·', style: sepStyle)),
        ));
      }
      final group = <Widget>[];
      for (int k = 0; k < keys.length; k++) {
        if (k > 0) {
          group.add(const SizedBox(width: 5));
          if (slash && slashed) {
            group.add(Opacity(
              opacity: 0.72,
              child: Text('/',
                  style: Ui.ui(11,
                      weight: FontWeight.w500, color: Ui.textSecondary)),
            ));
            group.add(const SizedBox(width: 5));
          }
        }
        group.add(Kbd(keys[k]));
      }
      group.add(const SizedBox(width: 5));
      group.add(Text(label, style: style));
      children.add(Row(mainAxisSize: MainAxisSize.min, children: group));
    }
    return DefaultTextStyle(
      style: style,
      child: Row(
        mainAxisSize: MainAxisSize.min,
        mainAxisAlignment: MainAxisAlignment.center,
        children: children,
      ),
    );
  }
}

class OsmAttributionBadge extends StatelessWidget {
  const OsmAttributionBadge({super.key});

  @override
  Widget build(BuildContext context) {
    return IgnorePointer(
      child: GlassDock(
        color: const Color(0xD10B0F19),
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 5),
        child: Text(
          'Map data © OpenStreetMap contributors',
          style: Ui.ui(11,
              weight: FontWeight.w500, color: Ui.textStrongSub, height: 1.2),
        ),
      ),
    );
  }
}

class _PlayButton extends StatelessWidget {
  const _PlayButton({required this.onTap});
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return HoverPress(
      onTap: onTap,
      lift: 1.5,
      builder: (context, hover) => Container(
        height: 46,
        padding: const EdgeInsets.symmetric(horizontal: 28),
        decoration: BoxDecoration(
          gradient: Ui.primaryGradient,
          borderRadius: BorderRadius.circular(9999),
          boxShadow: [
            BoxShadow(
              color: hover ? const Color(0x7AFF6B1A) : const Color(0x5CFF6B1A),
              blurRadius: hover ? 28 : 24,
              offset: Offset(0, hover ? 12 : 8),
            ),
          ],
        ),
        foregroundDecoration: BoxDecoration(
          borderRadius: BorderRadius.circular(9999),
          border: Border(
            top: BorderSide(
              color: hover ? const Color(0x6BFFFFFF) : const Color(0x52FFFFFF),
            ),
          ),
        ),
        child: Row(
          mainAxisAlignment: MainAxisAlignment.center,
          mainAxisSize: MainAxisSize.min,
          children: [
            const PlayTriangleIcon(size: 15, color: Ui.bgAbyssal),
            const SizedBox(width: 8),
            Text(
              'PLAY',
              style: Ui.ui(16,
                  weight: FontWeight.w700,
                  color: Ui.bgAbyssal,
                  letterSpacingEm: 0.08,
                  height: 1),
            ),
          ],
        ),
      ),
    );
  }
}

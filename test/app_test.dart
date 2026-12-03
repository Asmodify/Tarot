import 'dart:math';
import 'dart:convert';
import 'dart:io';

import 'package:material_ui/material_ui.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:tarot/data/models.dart';
import 'package:tarot/data/reading.dart';
import 'package:tarot/data/repository.dart';
import 'package:tarot/main.dart';
import 'package:tarot/pages/home_page.dart';
import 'package:tarot/pages/reading_page.dart';

/// Reads the real bundled files from disk, so tests cover the shipped data.
TarotData loadFromDisk() {
  Map<String, dynamic> read(String path) =>
      jsonDecode(File(path).readAsStringSync()) as Map<String, dynamic>;
  final cards = (read('data/cards.json')['cards'] as List)
      .map((c) => TarotCard.fromJson(c as Map<String, dynamic>))
      .toList();
  final en = Strings.fromJson(read('data/i18n/en.json'));
  return TarotData(
    cards: cards,
    strings: {
      'en': en,
      for (final code in ['mn', 'vi'])
        code: Strings.fromJson(read('data/i18n/$code.json'), fallback: en),
    },
  );
}

void main() {
  final data = loadFromDisk();

  group('data', () {
    test('deck has 78 unique cards with images on disk', () {
      expect(data.cards, hasLength(78));
      expect(data.cards.map((c) => c.id).toSet(), hasLength(78));
      expect(data.cards.where((c) => c.isMajor), hasLength(22));
      for (final card in data.cards) {
        expect(File(card.image).existsSync(), isTrue, reason: card.image);
        expect(card.upright, isNotEmpty, reason: card.id);
        expect(card.reversed, isNotEmpty, reason: card.id);
      }
    });

    test('every language names every card and has every UI string', () {
      final keys = data.strings['en']!.ui.keys;
      for (final code in ['mn', 'vi']) {
        final s = data.strings[code]!;
        expect(s.ui.keys, containsAll(keys), reason: code);
        for (final card in data.cards) {
          expect(s.cardNames[card.id], isNotNull, reason: '$code ${card.id}');
        }
      }
    });
  });

  group('reading', () {
    test('draws four different cards and stays stable', () {
      final reading = Reading(data.cards, random: Random(1));
      final first = reading.draw(0);
      expect(reading.draw(0), same(first));
      for (var i = 1; i < 4; i++) {
        reading.draw(i);
      }
      expect(reading.isComplete, isTrue);
      expect(reading.drawn.toSet(), hasLength(4));
    });
  });

  testWidgets('full flow: splash, draw four cards, open the reading', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(1080, 2340);
    tester.view.devicePixelRatio = 3;
    addTearDown(tester.view.reset);

    await tester.pumpWidget(
      TarotApp(data: data, splashDuration: const Duration(milliseconds: 10)),
    );
    await tester.pump(const Duration(milliseconds: 20));
    await tester.pump(const Duration(seconds: 1));
    expect(find.byType(HomePage), findsOneWidget);

    final readButton = find.byKey(const Key('read-cards'));
    expect(tester.widget<FilledButton>(readButton).onPressed, isNull);

    for (var i = 0; i < 4; i++) {
      await tester.tap(find.byKey(Key('slot-$i')));
      await tester.pump(const Duration(seconds: 1));
    }
    expect(tester.widget<FilledButton>(readButton).onPressed, isNotNull);

    await tester.tap(readButton);
    await tester.pump();
    await tester.pump(const Duration(seconds: 1));
    expect(find.byType(ReadingPage), findsOneWidget);
    expect(find.text('OVERVIEW'), findsOneWidget);

    // Switch to Mongolian from the reading page.
    await tester.tap(find.byKey(const Key('language-button')).last);
    await tester.pump();
    await tester.pump(const Duration(seconds: 1));
    await tester.tap(find.text('Монгол').last);
    await tester.pump();
    await tester.pump(const Duration(seconds: 1));
    expect(find.text('ЕРӨНХИЙ'), findsOneWidget);
  });
}

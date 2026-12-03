import 'dart:convert';

import 'package:flutter/services.dart';

import 'models.dart';

/// Languages the app ships with. English is the fallback for anything missing.
const supportedLanguages = <String, String>{
  'en': 'English',
  'mn': 'Монгол',
  'vi': 'Tiếng Việt',
};

/// Everything the app needs, loaded once from bundled assets (works offline).
class TarotData {
  const TarotData({required this.cards, required this.strings});

  final List<TarotCard> cards;
  final Map<String, Strings> strings;

  Strings stringsFor(String languageCode) =>
      strings[languageCode] ?? strings['en']!;

  static Future<TarotData> load([AssetBundle? bundle]) async {
    final assets = bundle ?? rootBundle;
    final deck = jsonDecode(
      await assets.loadString('data/cards.json'),
    ) as Map<String, dynamic>;
    final cards = (deck['cards'] as List)
        .map((c) => TarotCard.fromJson(c as Map<String, dynamic>))
        .toList(growable: false);

    final english = Strings.fromJson(
      jsonDecode(await assets.loadString('data/i18n/en.json'))
          as Map<String, dynamic>,
    );
    final strings = <String, Strings>{'en': english};
    for (final code in supportedLanguages.keys.where((c) => c != 'en')) {
      strings[code] = Strings.fromJson(
        jsonDecode(await assets.loadString('data/i18n/$code.json'))
            as Map<String, dynamic>,
        fallback: english,
      );
    }
    return TarotData(cards: cards, strings: strings);
  }
}

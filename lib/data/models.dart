/// A single tarot card, loaded from `data/cards.json`.
class TarotCard {
  const TarotCard({
    required this.id,
    required this.name,
    required this.number,
    required this.arcana,
    required this.suit,
    required this.image,
    required this.keywords,
    required this.fortuneTelling,
    required this.upright,
    required this.reversed,
  });

  factory TarotCard.fromJson(Map<String, dynamic> json) {
    List<String> strings(Object? value) =>
        (value as List? ?? const []).map((e) => e.toString()).toList();
    final meanings = json['meanings'] as Map<String, dynamic>? ?? const {};
    return TarotCard(
      id: json['id'] as String,
      name: json['name'] as String,
      number: json['number'].toString(),
      arcana: json['arcana'] as String,
      suit: json['suit'] as String,
      image: 'images/${json['img']}',
      keywords: strings(json['keywords']),
      fortuneTelling: strings(json['fortune_telling']),
      upright: strings(meanings['upright']),
      reversed: strings(meanings['reversed']),
    );
  }

  final String id;
  final String name;
  final String number;
  final String arcana;
  final String suit;
  final String image;
  final List<String> keywords;
  final List<String> fortuneTelling;
  final List<String> upright;
  final List<String> reversed;

  bool get isMajor => arcana == 'major';
}

/// UI strings and translated card names for one language.
class Strings {
  const Strings({required this.ui, required this.cardNames, this.fallback});

  factory Strings.fromJson(Map<String, dynamic> json, {Strings? fallback}) {
    final cards = json['cards'] as Map<String, dynamic>? ?? const {};
    return Strings(
      ui: (json['ui'] as Map<String, dynamic>? ?? const {}).map(
        (k, v) => MapEntry(k, v.toString()),
      ),
      cardNames: cards.map(
        (id, v) => MapEntry(id, (v as Map<String, dynamic>)['name'].toString()),
      ),
      fallback: fallback,
    );
  }

  final Map<String, String> ui;
  final Map<String, String> cardNames;
  final Strings? fallback;

  /// Looks up a UI string, falling back to English, then to the key itself.
  String t(String key) => ui[key] ?? fallback?.ui[key] ?? key;

  /// The card's name in this language, or its English name.
  String cardName(TarotCard card) => cardNames[card.id] ?? card.name;
}

import 'dart:math';

import 'models.dart';

/// The four positions of the daily reading, as UI string keys.
const readingPositions = ['overview', 'work', 'love', 'finance'];

/// Draws cards without replacement, so one reading never repeats a card.
class Reading {
  Reading(List<TarotCard> deck, {Random? random})
    : _remaining = List.of(deck),
      _random = random ?? Random(),
      drawn = List.filled(readingPositions.length, null);

  final List<TarotCard> _remaining;
  final Random _random;
  final List<TarotCard?> drawn;

  bool get isComplete => drawn.every((c) => c != null);

  /// Draws a card for [position]. Drawing an already-drawn position is a no-op.
  TarotCard draw(int position) {
    final existing = drawn[position];
    if (existing != null) return existing;
    final card = _remaining.removeAt(_random.nextInt(_remaining.length));
    drawn[position] = card;
    return card;
  }
}

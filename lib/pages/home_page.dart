import 'dart:math';

import 'package:material_ui/material_ui.dart';
import 'package:lottie/lottie.dart';

import '../data/models.dart';
import '../data/reading.dart';
import '../main.dart';
import '../theme.dart';
import '../widgets/flip_card.dart';
import '../widgets/language_button.dart';
import 'reading_page.dart';

/// Card image aspect ratio (the scans are 350 x 600).
const cardAspect = 350 / 600;

class HomePage extends StatefulWidget {
  const HomePage({super.key, this.random});

  /// Optional seeded random source, used by tests.
  final Random? random;

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  Reading? _reading;

  Reading _readingFor(List<TarotCard> deck) =>
      _reading ??= Reading(deck, random: widget.random);

  void _newReading() => setState(() => _reading = null);

  @override
  Widget build(BuildContext context) {
    final scope = AppScope.of(context);
    return ValueListenableBuilder<String>(
      valueListenable: scope.language,
      builder: (context, code, _) {
        final strings = scope.data.stringsFor(code);
        final reading = _readingFor(scope.data.cards);
        final now = DateTime.now();
        final date =
            '${now.day.toString().padLeft(2, '0')}/${now.month.toString().padLeft(2, '0')}';
        return Scaffold(
          appBar: AppBar(
            title: Text('${strings.t('today')} $date'),
            leading: IconButton(
              key: const Key('new-reading'),
              tooltip: strings.t('newReading'),
              icon: const Icon(Icons.refresh),
              onPressed: _newReading,
            ),
            actions: const [LanguageButton()],
          ),
          body: SafeArea(
            child: LayoutBuilder(
              builder: (context, box) {
                // Fit a 2 x 2 grid plus the label and button rows.
                const gap = 16.0;
                final byWidth = (box.maxWidth - gap * 3) / 2;
                final byHeight = ((box.maxHeight - 180) / 2 - 40) * cardAspect;
                final cardWidth = max(80.0, min(byWidth, byHeight));
                return SingleChildScrollView(
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  child: SizedBox(
                    width: box.maxWidth,
                    child: Column(
                      children: [
                        Text(
                          reading.isComplete ? '' : strings.t('tapToDraw'),
                          style: const TextStyle(color: colorMuted),
                        ),
                        const SizedBox(height: 12),
                        Wrap(
                          alignment: WrapAlignment.center,
                          spacing: gap,
                          runSpacing: gap,
                          children: [
                            for (var i = 0; i < readingPositions.length; i++)
                              SizedBox(
                                width: cardWidth,
                                child: _CardSlot(
                                  key: Key('slot-$i'),
                                  card: reading.drawn[i],
                                  label: strings.t(readingPositions[i]),
                                  cardName: reading.drawn[i] == null
                                      ? null
                                      : strings.cardName(reading.drawn[i]!),
                                  onTap: () => setState(() => reading.draw(i)),
                                ),
                              ),
                          ],
                        ),
                        const SizedBox(height: 24),
                        AnimatedOpacity(
                          opacity: reading.isComplete ? 1 : 0,
                          duration: const Duration(milliseconds: 300),
                          child: FilledButton.icon(
                            key: const Key('read-cards'),
                            onPressed: reading.isComplete
                                ? () => Navigator.of(context).push(
                                    MaterialPageRoute(
                                      builder: (_) => ReadingPage(
                                        cards: reading.drawn
                                            .cast<TarotCard>()
                                            .toList(),
                                      ),
                                    ),
                                  )
                                : null,
                            icon: const Icon(Icons.arrow_forward),
                            label: Text(strings.t('solveCards')),
                          ),
                        ),
                      ],
                    ),
                  ),
                );
              },
            ),
          ),
        );
      },
    );
  }
}

class _CardSlot extends StatelessWidget {
  const _CardSlot({
    super.key,
    required this.card,
    required this.label,
    required this.cardName,
    required this.onTap,
  });

  final TarotCard? card;
  final String label;
  final String? cardName;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        AspectRatio(
          aspectRatio: cardAspect,
          child: GestureDetector(
            onTap: card == null ? onTap : null,
            child: FlipCard(
              flipped: card != null,
              back: Container(
                decoration: BoxDecoration(
                  color: colorSurface,
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: colorAccent.withValues(alpha: .4)),
                ),
                child: Lottie.asset('assets/lottie/lottie_card.json'),
              ),
              front: card == null
                  ? const SizedBox.shrink()
                  : ClipRRect(
                      borderRadius: BorderRadius.circular(8),
                      child: Image.asset(card!.image, fit: BoxFit.cover),
                    ),
            ),
          ),
        ),
        const SizedBox(height: 8),
        Text(
          cardName ?? label,
          textAlign: TextAlign.center,
          maxLines: 2,
          style: const TextStyle(color: colorBone, letterSpacing: 1.2),
        ),
      ],
    );
  }
}

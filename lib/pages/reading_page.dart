import 'package:material_ui/material_ui.dart';

import '../data/models.dart';
import '../data/reading.dart';
import '../main.dart';
import '../theme.dart';
import '../widgets/language_button.dart';

class ReadingPage extends StatelessWidget {
  const ReadingPage({super.key, required this.cards});

  final List<TarotCard> cards;

  @override
  Widget build(BuildContext context) {
    final scope = AppScope.of(context);
    return ValueListenableBuilder<String>(
      valueListenable: scope.language,
      builder: (context, code, _) {
        final strings = scope.data.stringsFor(code);
        return Scaffold(
          appBar: AppBar(
            title: Text(strings.t('solveCards')),
            actions: const [LanguageButton()],
          ),
          body: Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 720),
              child: ListView.separated(
                padding: const EdgeInsets.all(20),
                itemCount: cards.length,
                separatorBuilder: (_, _) => const Divider(height: 40),
                itemBuilder: (context, i) => _CardMeaning(
                  position: strings.t(readingPositions[i]),
                  name: strings.cardName(cards[i]),
                  card: cards[i],
                ),
              ),
            ),
          ),
        );
      },
    );
  }
}

class _CardMeaning extends StatelessWidget {
  const _CardMeaning({
    required this.position,
    required this.name,
    required this.card,
  });

  final String position;
  final String name;
  final TarotCard card;

  @override
  Widget build(BuildContext context) {
    final accent = Theme.of(context).colorScheme.primary;
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        ClipRRect(
          borderRadius: BorderRadius.circular(6),
          child: Image.asset(card.image, width: 72),
        ),
        const SizedBox(width: 16),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                position.toUpperCase(),
                style: TextStyle(
                  color: accent,
                  fontWeight: FontWeight.w700,
                  letterSpacing: 1.5,
                ),
              ),
              const SizedBox(height: 4),
              Text(
                name,
                style: const TextStyle(
                  color: colorBone,
                  fontSize: 20,
                  fontWeight: FontWeight.w700,
                ),
              ),
              const SizedBox(height: 4),
              Text(
                card.keywords.join(' · '),
                style: const TextStyle(color: colorMuted),
              ),
              const SizedBox(height: 12),
              for (final line in card.upright)
                Padding(
                  padding: const EdgeInsets.only(bottom: 6),
                  child: Text(
                    '• $line',
                    style: const TextStyle(color: colorBone, height: 1.4),
                  ),
                ),
            ],
          ),
        ),
      ],
    );
  }
}

import 'package:material_ui/material_ui.dart';

import '../data/repository.dart';
import '../main.dart';

class LanguageButton extends StatelessWidget {
  const LanguageButton({super.key});

  @override
  Widget build(BuildContext context) {
    final scope = AppScope.of(context);
    return ValueListenableBuilder<String>(
      valueListenable: scope.language,
      builder: (context, code, _) => PopupMenuButton<String>(
        key: const Key('language-button'),
        tooltip: scope.data.stringsFor(code).t('language'),
        initialValue: code,
        onSelected: scope.language.select,
        itemBuilder: (_) => [
          for (final entry in supportedLanguages.entries)
            PopupMenuItem(value: entry.key, child: Text(entry.value)),
        ],
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 16),
          child: Center(
            child: Text(
              code.toUpperCase(),
              style: TextStyle(
                color: Theme.of(context).colorScheme.primary,
                fontWeight: FontWeight.w700,
              ),
            ),
          ),
        ),
      ),
    );
  }
}

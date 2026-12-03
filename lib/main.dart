import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'data/repository.dart';
import 'pages/splash_page.dart';
import 'theme.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  final data = await TarotData.load();
  final prefs = await SharedPreferences.getInstance();
  runApp(TarotApp(data: data, prefs: prefs));
}

/// Holds the chosen language and saves it between launches.
class LanguageController extends ValueNotifier<String> {
  LanguageController(this._prefs) : super(_initial(_prefs?.getString(_key)));

  static const _key = 'language';
  final SharedPreferences? _prefs;

  static String _initial(String? saved) {
    if (saved != null && supportedLanguages.containsKey(saved)) return saved;
    final system =
        WidgetsBinding.instance.platformDispatcher.locale.languageCode;
    return supportedLanguages.containsKey(system) ? system : 'en';
  }

  void select(String code) {
    if (!supportedLanguages.containsKey(code)) return;
    value = code;
    _prefs?.setString(_key, code);
  }
}

/// Gives every page access to the data and the language.
class AppScope extends InheritedWidget {
  const AppScope({
    super.key,
    required this.data,
    required this.language,
    required super.child,
  });

  final TarotData data;
  final LanguageController language;

  static AppScope of(BuildContext context) =>
      context.dependOnInheritedWidgetOfExactType<AppScope>()!;

  @override
  bool updateShouldNotify(AppScope oldWidget) =>
      data != oldWidget.data || language != oldWidget.language;
}

class TarotApp extends StatefulWidget {
  const TarotApp({
    super.key,
    required this.data,
    this.prefs,
    this.splashDuration = const Duration(milliseconds: 2500),
  });

  final TarotData data;
  final SharedPreferences? prefs;
  final Duration splashDuration;

  @override
  State<TarotApp> createState() => _TarotAppState();
}

class _TarotAppState extends State<TarotApp> {
  late final LanguageController _language = LanguageController(widget.prefs);

  @override
  void dispose() {
    _language.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return AppScope(
      data: widget.data,
      language: _language,
      child: ValueListenableBuilder<String>(
        valueListenable: _language,
        builder: (context, code, _) => MaterialApp(
          title: widget.data.stringsFor(code).t('appName'),
          debugShowCheckedModeBanner: false,
          theme: buildTheme(),
          home: SplashPage(duration: widget.splashDuration),
        ),
      ),
    );
  }
}

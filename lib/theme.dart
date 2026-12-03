import 'package:material_ui/material_ui.dart';

const colorInk = Color(0xFF0E0D0D);
const colorSurface = Color(0xFF171515);
const colorBone = Color(0xFFF2EBDD);
const colorAccent = Color(0xFFD7262F);
const colorMuted = Color(0xFFA59E92);

ThemeData buildTheme() {
  final base = ThemeData(
    useMaterial3: true,
    brightness: Brightness.dark,
    colorScheme: ColorScheme.fromSeed(
      seedColor: colorAccent,
      brightness: Brightness.dark,
      primary: colorAccent,
      surface: colorInk,
      onSurface: colorBone,
    ),
    scaffoldBackgroundColor: colorInk,
    fontFamily: 'Raleway',
  );
  return base.copyWith(
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
        backgroundColor: colorAccent,
        foregroundColor: colorBone,
        padding: const EdgeInsets.symmetric(horizontal: 28, vertical: 16),
      ),
    ),
    appBarTheme: const AppBarTheme(
      backgroundColor: colorInk,
      foregroundColor: colorBone,
      elevation: 0,
      centerTitle: true,
    ),
  );
}

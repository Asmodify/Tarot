# Tarot

Tarot card readings in Flutter, for Android, iOS, web, Windows, Linux and macOS.

Draw four cards (Overview, Work, Love, Finance), flip them, and read what they mean.
Works fully offline. Languages: English, Монгол (Mongolian), Tiếng Việt.

## Run it

Needs **Flutter 3.47 or newer** (`flutter --version`).

```bash
flutter pub get
flutter run              # pick a device, or:
flutter run -d chrome    # web
flutter run -d linux     # desktop (also windows / macos)
flutter test
```

## Project layout

```
data/cards.json      all 78 cards: names, keywords, upright + reversed meanings, etc.
data/i18n/*.json     UI strings and card names per language (English is the fallback)
images/              card scans, named by card id (m00-m21, c/p/s/w01-14)
lib/                 the Flutter app
```

`data/` is plain JSON on purpose, so the website and other apps can share the same deck.
To add a language, copy `data/i18n/mn.json`, translate it, and add the code to
`supportedLanguages` in `lib/data/repository.dart`.

## Credits

- Based on [flutter_tarot_card](https://github.com/hongvinhmobile/flutter_tarot_card)
  by Dao Hong Vinh (lambiengcode), MIT License (see `LICENSE`).
- Card images: Rider-Waite-Smith deck, art by Pamela Colman Smith (1909). The scans in `images/`
  are from the 1971 U.S. Games Systems recolored edition (they carry a "© 1971 U.S. Games" mark).
  The 1909 drawings are public domain, but U.S. Games claims copyright on its recoloring, so these
  scans should be swapped for scans of the original 1909 printing before a public release.

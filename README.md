# Soccerlife — Spin FC

A spin-the-wheel football career game with a 3-step player creator (identity, playstyle, club). Pick a club from the top 5 leagues, search any of 2,748 real clubs, or get a random club. Then spin each season for form, events and trophies.

## Install on Android (direct APK)
1. On your phone, download **[SpinFC.apk](https://github.com/Zaymustdiw/soccerlife/raw/main/SpinFC.apk)**.
2. Open the downloaded file. If Android asks, allow your browser/files app to **Install unknown apps**.
3. Tap **Install**, then open **Spin FC**.

Requires Android 7.0 or newer. Works fully offline. If Play Protect warns about an unknown developer, tap *More details → Install anyway* (the app is signed with a debug key, not a Play Store key).

## Play in a browser
Open `index.html` in any browser (works offline, phone or PC).

## Project layout
- `index.html` — the whole game (HTML/JS with the club database and crest sprite sheet inlined)
- `SpinFC.apk` — Android build: a WebView app that loads `index.html` from its assets
- `android/` — the Android wrapper source (manifest, smali activity, icon), built with apktool and signed with uber-apk-signer

# Soccerlife — Football Career

A spin-the-wheel football career game. Create a player (identity, playstyle, club), then play your career from a Hub with Match, Profile and Others tabs. Spin the wheel for match performances, career events, progression, cups and contracts, or simulate a month or a whole season.

## Install on Android (direct APK)
1. On your phone, download **[SpinFC.apk](https://github.com/Zaymustdiw/soccerlife/raw/main/SpinFC.apk)**.
2. Open the file. If Android asks, allow installing unknown apps.
3. Tap **Install**, then open the app.

Android 7.0 or newer. Fully offline. Play Protect may warn about an unknown developer because the APK is signed with a debug key: tap *More details, Install anyway*.

## Engine
Built on [Phaser 3](https://phaser.io) (bundled offline in `lib/`). The prize wheel, pointer physics, confetti and the match highlight replays all run in the Phaser engine.

## Datapacks
Pick a datapack from the morphing **Datapack** dropdown on the home screen. The game reloads with that pack.

| Pack | Notes |
|---|---|
| Modern Complete (v63) | Real squads, ratings and crests for 2,748 clubs |
| Pro Datapack (v88) | 4,122 clubs with logos. Modern squads where clubs match, estimated ratings elsewhere |
| Golden Era 2006 (v88) | 2006-era club list and logos, ratings estimated |
| Retro Legends 1998 (v88) | 1998-era club list and logos, ratings estimated |

The v88 packs only contain names and logos, so ratings and leagues are matched to the Modern pack by club name and filled in by estimate for the rest.

## Play in a browser
Open `index.html` (keep the `packs/` folder next to it). Add `?fast=1` for quick wheels.

## Layout
- `index.html`: the game
- `lib/`: Phaser engine
- `packs/`: datapack files loaded at startup
- `tools/`: scripts that build the packs from the source datapacks
- `android/`: Android WebView wrapper source

## v5 additions
- Squads, managers and per-club pages (squad, manager honours, history). Era packs use names from the pack with generated stats.
- Earn your place: starting XI, bench or U21 reserves, driven by manager trust.
- Transfer windows with real dates (summer and winter), deadline day, loans with buy options, pre-contracts in your final year, and fees based on rating, age, potential and contract length.
- Other clubs make transfers too (see Market news).
- Potential changes with performance.
- 1,500+ headline combinations credited to outlets and reporters. All stories are fictional.

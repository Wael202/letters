# App voice plan (F23, I21)

Goal: every phone and the web version speak with the same clear Arabic voice, offline, instead of whatever voice
the device has (Majed, Mariam, or none).

## How it works

1. `scripts/voice.py` asks the app for every text it can speak (`voiceLines()`, about 1,166 texts, 7,000 characters).
2. It sends each text once to a text-to-speech service and saves `voice/<key>.mp3` plus `voice/manifest.json`.
   This runs on a developer machine before a release, never in the app.
3. `scripts/build.py` writes the list of keys into the page (`VKEYS`) and copies the files into the web app and
   the iOS app. The service worker keeps them in a separate cache (`harf-voice-…`) that changes only when the voice changes.
4. In the app, `speak()` plays `voice/<key>.mp3` when the key is listed, and the device voice otherwise or if the file fails.
   The app makes no network calls and holds no key.

## Offline

- iPhone and Android: the files are inside the app; they work from the first launch without internet.
- Web: the first visit needs internet, like any website; the service worker then keeps the page and all voice files.
- New words or stories: run `scripts/voice.py` again (only the new texts are made), then `scripts/build.py`.

## Status and open points

- Built: the pipeline, playback, cache and checks V01 to V03. No audio has been made yet.
- Waiting for the owner's approval to use Google Cloud Text-to-Speech and for an API key (saved as a network secret, never in the repo).
- Pick the voice: `python3 scripts/voice.py --samples` writes `voice-samples/index.html` with 4 candidate voices.
- Check Google's terms for using generated audio in a children's app.
- A teacher listens to every file (`voice/lines.tsv` from `--list`), above all single syllables and vowel marks;
  `manifest.json` has an `ok` flag per file for that review.
- Later: replace the files with a teacher's recordings using the same keys; nothing else changes.

# App voice plan (F23, I21)

Goal: every phone and the web version speak with the same clear Arabic voice, offline, instead of whatever voice
the device has (Majed, Mariam, or none).

## How it works

1. `scripts/voice.py` asks the app for every text it can speak (`voiceLines()`, about 1,166 texts, 7,000 characters).
2. It sends each text once to Google's Gemini speech model (`gemini-3.8-flash-tts`, one voice such as Kore), trims the
   silence, converts the audio to MP3 with ffmpeg and saves `voice/<key>.mp3` plus `voice/manifest.json`.
   This runs on a developer machine before a release, never in the app. Readings much longer than their text are
   flagged `check: too long` in the manifest, because a speech model can add words.
3. `scripts/build.py` writes the list of keys into the page (`VKEYS`) and copies the files into the web app and
   the iOS app. The service worker keeps them in a separate cache (`harf-voice-…`) that changes only when the voice changes.
4. In the app, `speak()` plays `voice/<key>.mp3` when the key is listed, and the device voice otherwise or if the file fails.
   The app makes no network calls and holds no key.

## Offline

- iPhone and Android: the files are inside the app; they work from the first launch without internet.
- Web: the first visit needs internet, like any website; the service worker then keeps the page and all voice files.
- New words or stories: run `scripts/voice.py` again (only the new texts are made), then `scripts/build.py`.

## Status and open points

- Built: the pipeline, playback, cache and checks V01 to V03. All 1,166 files made with voice Kore on 19 Dec 2026 (8.7 MB, about 17 minutes); none flagged too long. Waiting for a teacher listening check.
- Listening check: `python3 scripts/voice_review.py` writes `voice-samples/review.html` (one offline file, about 9 MB, not in git),
  grouped into letter names, syllables, words and sentences, with ✓ good / ✗ remake and a note. The teacher saves
  `voice-review.json`; `python3 scripts/voice_review.py --apply voice-review.json` marks the good files `ok` and deletes
  the ones to remake (note kept under `redo`), then `scripts/voice.py` makes those again and `scripts/build.py` ships them.
  A remade file gets 3 takes; `python3 scripts/voice_review.py --remade` shows only the files not yet approved, with the
  takes and the earlier note, and the chosen take becomes the app's file on `--apply`.
- First review (20 Dec 2026): 1,024 of 1,166 good, 142 to remake. Most common note (72 files): a short syllable with
  tanween (بً) lost its noon. Changes made:
  - `spoken()` in `scripts/voice.py` sends a reading spelling to the service, never to the app: بً → بَنْ, جَمِيلَةً → جَمِيلَتَنْ,
    a sentence ends in the pause form (كَبِيرٌ → كَبِيرْ, سَعِيدَةْ → سَعِيدَهْ), and an al- fragment starts clearly (السَّ → أَسَّ).
  - 103 words and sentences were spoken without vowel marks (letter words `WG`, sentence builder `SEN`), so the voice guessed
    (قرد, ظرف). The app now speaks them from a fully marked form (`VSAY`, `sayOf()`), flagged for teacher review.
  - Short vowels read long, a heavy shadda or ظ read as z are left to the 3 takes.
- 28 Dec 2026 (owner: «قراها صوت مختلف، القراءة بالحركات أيضًا غير دقيقة», heard on سِ and سُ): the 136 files marked
  for a remake had never been remade, so the app still played them. An automatic listening check (a Gemini model that
  writes down the vowelled syllable it hears) went over the 162 short syllables (letter + fatha, kasra or damma, with and
  without shadda); 79 were heard with no vowel, a long vowel or another letter in two checks out of two, among them 14 the
  teacher had marked for a remake and 65 the teacher had approved. Up to 14 new takes were made for each, and 73 were
  replaced by the first take that the check heard right twice (every س syllable among them). They are marked `ok: false`
  with a `check` note (and `was_ok` where the teacher had approved the old file), so `scripts/voice_review.py --remade`
  shows them to the teacher. 16 found no good take and keep their old file: دِّ ضُ ضِ بُّ دِ طِّ حِّ عِ طُ زِّ فِّ هِّ ضِّ شُّ ضُّ هَّ
  (the check often hears ض as د and ط as ت, so some of these may be fine). The check is a filter, not a teacher: a
  teacher still listens to every replaced file. The other remake notes (tanween, words) are not remade yet.
- 29 Dec 2026 (owner: سِ and سُ still sound like the bare letter, «اس»; fatha is fine; keep the sukun «أَسْ»): measured
  on the clips, the hiss of س، ش، ص ran 200 to 370 ms and the vowel after it only 120 to 150 ms, so the letter drowned the
  vowel; fatha was balanced (about 140 ms hiss, 150 ms vowel). New takes from the service rarely fixed this, so the kasra
  and damma clips of these three letters are now cut from the teacher-approved long-vowel clips (سِي، سُو، شِي، شُو، صِي، صُو):
  the hiss is capped at 130 ms and the vowel cut to 160 ms with a fade. Marked `ok: false` for the teacher.
  The menu's version line now shows the build number, for example «1.0.0 (77)», to tell whether a phone has the update.
- 29 Dec 2026, later: the remade files never reached the apps. `scripts/build.py` copied a voice file only when it was
  missing, and a remade file keeps its name, so builds 74 and 75 shipped the old audio under the new fingerprint. The build
  now also copies a file whose content changed, and check V05 makes sure the web and iPhone copies match `voice/`.
  Phones keep a voice address for good, so the 194 files whose shipped copy was out of date carry `"rev": 2` in the
  manifest, which gives them a new address (build 77). The kasra and damma of س، ش، ص now keep a 240 ms vowel
  (owner: kasra like "see", damma like "soo"; first message in this thread: «Sii soo»).
- 19 Dec 2026: the owner approved Google. Google Cloud Text-to-Speech refused the owner's API key ("API keys are not supported"),
  so the script uses the Gemini speech models with the owner's Gemini key, saved as a network secret (never in the repo).
- The free Gemini tier allows a few requests a minute and may have a daily cap: making all files takes hours and may
  need two days; the script continues where it stopped. Sending the text alone works; an instruction in the text is read aloud.
- Pick the voice: `python3 scripts/voice.py --samples` writes `voice-samples/index.html` with 4 Gemini voices (Kore, Leda, Aoede, Zephyr).
- Check Google's terms (Gemini API) for using generated audio in a children's app.
- A teacher listens to every file (`voice/lines.tsv` from `--list`), above all single syllables and vowel marks;
  `manifest.json` has an `ok` flag per file for that review.
- Later: replace the files with a teacher's recordings using the same keys; nothing else changes.

## Voice on the Claude link (20 Dec 2026)

The Claude link allows at most 512 files in one version, and the app has 1,085 clips. `python3 scripts/build.py --artifact`
writes `dist/artifact/`: the page with `VPACK` on and the clips packed into 16 bundles (`voice/p0.json` to `pf.json`,
key → base64 MP3). The page loads the bundle of the current letter's name at start and any other bundle only when one of its clips is
first needed (release test v1.0.0: loading all 8.1 MB at first open was too much on mobile data). A silent clip
starts inside the tap, so the browser lets the same player go on once the bundle arrives; the device voice speaks only
if that fails. Vercel and
the iPhone app keep one file per clip (`VPACK` off). Until 20 Dec the Claude link carried the unbuilt source page, whose
voice list is empty, so it always used the device voice.

10 more files (20 Dec 2026): the spoken names of the four bottom-bar sections and the six letter-page cards. They
need the teacher's listening check with the remade files.

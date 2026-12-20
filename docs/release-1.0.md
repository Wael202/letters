# Letter Friends 1.0: first release (web pilot)

Prepared 20 Dec 2026 for the owner to publish. Free, for a pilot with 3 families. Web first (Vercel); the iPhone and
Android apps follow the same page.

## What is in it

- Letters: tracing, rows, building a word and harakat. A letter is mastered with the trace plus half of the other steps.
- Word reading, stories with help words, the Noorani chapters (madd, tanween, shadda, sun and moon lam, noon sakinah).
- Games: Word Blocks, Falling Letters, Odd One Out, the daily challenge, coins and the shop.
- Brain breaks (six short games) once the daily goal is met; adaptive review of weak letters.
- Parent dashboard behind a maths question or PIN: progress, weekly goal, reminder file, backup and restore, privacy summary.
- Built-in Arabic voice (Kore): 1,085 audio files, offline. The device voice reads anything without a file.
- No microphone and no voice recording (owner, 19 and 20 Dec 2026): no 🎤 button, no «انطق» step, no permission prompt.
- Navigation: a ☰ menu for settings (parent items behind the gate) and a bottom bar for the four sections; the Letters section opens on a letter page with large activity cards. Version 1.0.0 shows in the menu, the dashboard and the backup.
- No account, ads, analytics, tracking or links out. Works offline after the first visit.

## Checks

- `python3 tests/letter_friends_tests.py harf-friends.html`: 140 of 140 pass.
- Claude link: `python3 scripts/build.py --artifact`, then publish `dist/artifact/` (index.html and 16 voice bundles).
- `python3 tests/web_host_check.py`: 5 of 5 pass (Vercel headers, `/privacy` in both languages, offline app and voice).

## Before you publish: the owner's call

| Item | Status | If you publish today |
| --- | --- | --- |
| Contact line in both privacy policies | needs your name and email | the page shows the bracketed placeholder |
| Privacy policy marked "draft" (no lawyer review yet) | the page shows a red "draft" banner | fine for a private pilot; remove "(draft)" from both titles after review |
| 169 remade or new voice files (159 + 10 spoken menu labels) | waiting for the teacher (`voice-samples/review-remade.html`) | they play; any the teacher rejects is remade in an update |
| New Arabic labels (bottom bar, letter page, leave question, menu, About) | waiting for teacher review | used as is |
| Contact line in «عن التطبيق» | needs your name and email (`CONTACT` in harf-friends.html) | shows «يُضاف عنوان التواصل قبل النشر» |
| Spoken forms of 104 words and sentences (`VSAY`), Noorani word lists, ة→ت examples | waiting for teacher review | content is used as is |
| Quranic content | needs a qualified reviewer | none is shown in this release |

## Release tests

- 20 Dec 2026 (earlier build): mission farming, parent area staying open, pen labels, version number, madd examples: fixed.
- v1.0.0 (artifact 1797760794-72cc), verdict ready to release. Still open there and fixed since: blank child name (now
  refused), messages over panel titles (now at the bottom while a panel is open), Noorani letters with no example word
  (madd, shadda and leen offer only letters that have one), 8.1 MB of voice loaded at first open (now one bundle at
  start, the rest only when a clip is needed).

## Publish today

Follow `docs/hosting-plan.md`, "Steps for the owner": merge the pull request, import the repository in Vercel
(no build settings: `vercel.json` sets them), keep analytics off, then open `/` and `/privacy` and try it offline on a phone.
Share the `https://<project>.vercel.app` address with the 3 families.

## After publishing

- Teacher listening check of the remade voice files: `python3 scripts/voice_review.py --apply voice-review.json`,
  `python3 scripts/voice.py`, `python3 scripts/build.py`, push. Vercel updates the site; phones get it on the next visit.
- Later releases: voice recording (I20), pronunciation check (I3, `MIC_ON`), Android (I18), colour and shape names (I19).

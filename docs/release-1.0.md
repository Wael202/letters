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

- `python3 tests/letter_friends_tests.py harf-friends.html`: 137 of 137 pass.
- `python3 tests/web_host_check.py`: 5 of 5 pass (Vercel headers, `/privacy` in both languages, offline app and voice).

## Before you publish: the owner's call

| Item | Status | If you publish today |
| --- | --- | --- |
| Contact line in both privacy policies | needs your name and email | the page shows the bracketed placeholder |
| Privacy policy marked "draft" (no lawyer review yet) | the page shows a red "draft" banner | fine for a private pilot; remove "(draft)" from both titles after review |
| 159 remade or new voice files | waiting for the teacher (`voice-samples/review-remade.html`) | they play; any the teacher rejects is remade in an update |
| Spoken forms of 104 words and sentences (`VSAY`), Noorani word lists, ة→ت examples | waiting for teacher review | content is used as is |
| Quranic content | needs a qualified reviewer | none is shown in this release |

## Publish today

Follow `docs/hosting-plan.md`, "Steps for the owner": merge the pull request, import the repository in Vercel
(no build settings: `vercel.json` sets them), keep analytics off, then open `/` and `/privacy` and try it offline on a phone.
Share the `https://<project>.vercel.app` address with the 3 families.

## After publishing

- Teacher listening check of the remade voice files: `python3 scripts/voice_review.py --apply voice-review.json`,
  `python3 scripts/voice.py`, `python3 scripts/build.py`, push. Vercel updates the site; phones get it on the next visit.
- Later releases: voice recording (I20), pronunciation check (I3, `MIC_ON`), Android (I18), colour and shape names (I19).

# What is left after the 19 Dec 2026 build

All roadmap items that can be built inside this repository are built and covered by the automated checks
(`tests/letter_friends_tests.py`, 129 of 129 pass). The work below needs a person, a device or a decision
that cannot be supplied here.

## Needs a qualified reviewer

| Item | What to review | Where |
| --- | --- | --- |
| I2 Arabic teacher | The 230-word lexicon, 25 stories (the 6 stage 4 stories and their 237 voice files are new on 2 Jan 2027), rule texts, the ة-to-ت examples (`TAA`), the new labels for brain breaks, review, backup, PIN, weekly goal and privacy | `harf-friends.html` (`LEX`, `STORIES`, `RULES`, labels) |
| I9 Noorani | The new word lists `LMS` (sun lam), `LMQ` (moon lam) and `NSW` (noon sakinah), and both rule texts | `RULES.lm`, `RULES.ns` |
| I9 Quran teacher | The four noon sakinah rules (idhar, idgham, iqlab, ikhfa) need two-word phrases; short Quranic phrases need a qualified reviewer before any are added | not started on purpose |
| I8 Stroke order | Compare all 30 letters with a handwriting reference; ه, ع and غ already follow the owner's description | `WP` waypoints |
| I10 Legal | The privacy policy and kids-category checklist are drafts; a lawyer should check them and the policy needs a hosted address | `docs/privacy-policy.md`, `docs/kids-category-checklist.md` |

## Needs a Mac, Xcode, Android Studio or a real phone

- Build `harf-friends-ios/` in Xcode and upload to TestFlight (needs an Apple Developer account).
- I18 Android: add the Capacitor Android platform (`npx cap add android`), build in Android Studio and publish on Google Play.
- I3 (later release): the pronunciation check is off in the first release (`MIC_ON=false`, owner 20 Dec 2026). Before switching it on, add a native speech-recognition plugin; iOS web views have no speech recognition.
- Check on a real iPhone: VoiceOver reading of the new labels, the fish speed in «انتظر ثم المس», drag feel in «ظلّ الشكل»,
  the share sheet for backups and the calendar reminder file.

## Needs the owner's decision

Decided on 19 Dec 2026: free on iOS, Android and the web; a pilot with 3 families; first release in 3 to 5 weeks;
no 15-minute break offer; spoken colour and shape names added to the roadmap (I19). Still open:

- The marketing plan.
- Store texts and screenshots.
- Web hosting on Vercel: ready in the repository (`vercel.json`, `/privacy` in Arabic and English); the owner
  creates the Vercel project, fills in the policy's contact details and checks Vercel's plan terms (`docs/hosting-plan.md`).
- I21 app voice: first teacher review on 20 Dec 2026 approved 1,024 files; the rest are remade with 3 takes each for a second
  listen (`scripts/voice_review.py --remade`). Before that: all 1,166 files made with voice Kore on 19 Dec 2026 (8.7 MB, about 17 minutes of audio) after the owner
  raised Google's limit. Next a teacher listens to them on the review page (`scripts/voice_review.py`) and marks any to remake (`docs/voice-plan.md`).
- I20 (later release): voice recording is out of the first release; its code waits in an inactive template. Test it on real phones before switching `REC_ON` on.
- I19: the Arabic colour and shape names to use (then it can be built).

## Not built on purpose

- I4 Split the file into modules: it conflicts with the rule to keep the app in one offline file. The test suite already runs on every change.
- I16 Opt-in usage counts: they need a server, and the app makes no network calls.
- Push notifications: no server; the reminder is a calendar file instead.

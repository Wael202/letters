# What is left after the 19 Dec 2026 build

All roadmap items that can be built inside this repository are built and covered by the automated checks
(`tests/letter_friends_tests.py`, 124 of 124 pass). The work below needs a person, a device or a decision
that cannot be supplied here.

## Needs a qualified reviewer

| Item | What to review | Where |
| --- | --- | --- |
| I2 Arabic teacher | The 230-word lexicon, 19 stories, rule texts, the new labels for brain breaks, review, backup, PIN, weekly goal and privacy | `harf-friends.html` (`LEX`, `STORIES`, `RULES`, labels) |
| I9 Noorani | The new word lists `LMS` (sun lam), `LMQ` (moon lam) and `NSW` (noon sakinah), and both rule texts | `RULES.lm`, `RULES.ns` |
| I9 Quran teacher | The four noon sakinah rules (idhar, idgham, iqlab, ikhfa) need two-word phrases; short Quranic phrases need a qualified reviewer before any are added | not started on purpose |
| I8 Stroke order | Compare all 30 letters with a handwriting reference; ه, ع and غ already follow the owner's description | `WP` waypoints |
| I10 Legal | The privacy policy and kids-category checklist are drafts; a lawyer should check them and the policy needs a hosted address | `docs/privacy-policy.md`, `docs/kids-category-checklist.md` |

## Needs a Mac, Xcode or a real iPhone

- Build `harf-friends-ios/` in Xcode and upload to TestFlight (needs an Apple Developer account).
- I3: add a native speech-recognition plugin; iOS web views have no speech recognition, so the app skips those steps today.
- Check on a real iPhone: VoiceOver reading of the new labels, the fish speed in «انتظر ثم المس», drag feel in «ظلّ الشكل»,
  the share sheet for backups and the calendar reminder file.

## Needs the owner's decision

- I14, I15: pilot families, store listing, screenshots, price and free trial (deferred by the owner).
- Brain breaks: a 15-minute mid-session offer (now off) and spoken colour and shape names (now off).
- Whether the 12-week roadmap with launch last is the right timeline.
- The «ة becomes ت in the middle» example (قِطَّتِي), offered but not built.

## Not built on purpose

- I4 Split the file into modules: it conflicts with the rule to keep the app in one offline file. The test suite already runs on every change.
- I16 Opt-in usage counts: they need a server, and the app makes no network calls.
- Push notifications: no server; the reminder is a calendar file instead.
- Voice recordings are not part of the backup file.

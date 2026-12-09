# CLAUDE.md - Letter Friends

Arabic learning app for children. Single-file vanilla HTML/CSS/JS, right-to-left, no framework, no build step
for the app itself, no network calls. Treat the child's safety and the accuracy of Arabic content as the top priorities.

## Source of truth
- Edit only `harf-friends.html`. Never edit `harf-friends-pwa/index.html` or `harf-friends-ios/www/index.html` by hand:
  run `python3 scripts/build.py` after every change (it also bumps the service-worker cache, which installed apps need).
- After any change run `python3 tests/letter_friends_tests.py harf-friends.html`. It must report `fail: 0`.
  Add or update a check in the same group when you add or change a feature.
- After changing any Arabic content, run `python3 scripts/review_pack.py` to rebuild the teacher review pack
  (`docs/teacher-review.html` and `.pdf`), and record what changed since the last review in `docs/product-decisions.md`.

## Plans and decisions
- Read `docs/product-decisions.md` before changing content or behaviour: it records the owner's decisions.
- The roadmap, requirements (F1.1 to F17.2, N1 to N12) and test plan are in `docs/requirements-plans-test-report.md`.
  Keep them in step when you add or change a feature.

## Code map (search for these comment banners in harf-friends.html)
- Tracing: `setup()`, `stroke()`, `check()`, `score()`, `chains()`, `post()`, `WP` waypoints, `offTrack()`; rows: `rowsBuild()`, `mkCell()`.
- Level rules: `REQ()`, `stepOk()`, `lvDone()`, `flag()`; rewards: `reward(xp,pal,noCoins)`, `chest()`, `streak()`, `hud()`.
- Data per child: `P` (saved to localStorage key `harf-v1:<profileId>`); profiles: `PR` (`harf-profiles`), max 3.
- Speech: `speak()` and `tts()` return a promise that ends with the speech; `sayForm()` gives the marked form the voice reads, `canon()` maps unmarked text to its marked form, `clipOf()` finds a recording (unmarked recordings only for the canonical form); voice and speed `VS` (localStorage `harf-voice`), `arVoice()`, sound check `sndTest()`.
  Listening: `listen()`, `heardOk()`, `nameTargets()`, iOS plugin `capSR()`, parent confirm `parentOk()`. Recordings in IndexedDB (`clips`, `clipOf()`).
- Stories read-aloud: `readAloud()`, `stopRead()`. Marked form of a word-building word: `wSay()`.
- Word reading: `LEX` lexicon (`word|emoji`, space separated), `rwFor()`, `isCh()`, `rawL()` (madd letters become `*`).
- Stories: `STORIES` (stage 4 has `qs`, three questions), `rdDraw()`, `rdQuiz()`, stars `rStars()` saved in `P.rst`, help words `P.help`. Scenes: `SYM`, `scene()`, `SC`, backgrounds `BG2`, characters `person()`.
- Level 3 Noorani: madd `MCH`, `maddIdx()`, `nq*` functions; other rules in `RULES` (tn, sd, ln, ql) with `idx`, `vr`, `cmp`.
- Games hub (`gmDraw()`): Word Blocks `wb*`, Falling Letters `fl*`, Odd One Out `od*`, daily challenge `dc*`, adaptive review `rv*` (data `P.wk` mistakes, `P.md` mastery dates, `wkMiss()`), coins `addCoins()`, shop `shop()`.
- Parent dashboard: `gate()` (maths question or parent code `pinForm()`, 10 minutes; lock-out in localStorage `harf-gate`, code hash in `harf-pin`), `dash()`, `dataOf()`, backup and restore `bk*`.

## Rules
- Keep everything in one file and offline; no external scripts, fonts, analytics or links out.
- Arabic text must carry full vowel marks. Fathatan is written with a final alif except on ة.
  Madd letters (ا after fatha, و after damma, ي after kasra) never count as consonant examples.
- Do not invent Arabic content without flagging it for teacher review. Religious content (Quranic text) needs
  a qualified reviewer before release.
- Tap targets at least 44 px; check 360, 390 and 430 px widths; respect reduced motion; no autoplaying sound.
- Adult-only areas (profile edit, dashboard) stay behind `gate()`.
- Never block a child: a missing microphone or voice must skip the step, not stop it.

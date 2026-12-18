# CLAUDE.md - Letter Friends

Arabic learning app for children. Single-file vanilla HTML/CSS/JS, right-to-left, no framework, no build step
for the app itself, no network calls. Treat the child's safety and the accuracy of Arabic content as the top priorities.

## Source of truth
- Edit only `harf-friends.html`. Never edit `harf-friends-pwa/index.html` or `harf-friends-ios/www/index.html` by hand:
  run `python3 scripts/build.py` after every change (it also bumps the service-worker cache, which installed apps need).
- Bump `APPV` (shown in the pronunciation review) before publishing, so the owner can see which copy the phone shows.
- After any change run `python3 tests/letter_friends_tests.py harf-friends.html`. It must report `fail: 0`.
  Add or update a check in the same group when you add or change a feature.
- After changing any Arabic content, run `python3 scripts/review_pack.py` to rebuild the teacher review pack
  (`docs/teacher-review.html` and `.pdf`), and record what changed since the last review in `docs/product-decisions.md`.

## Plans and decisions
- Read `docs/product-decisions.md` before changing content or behaviour: it records the owner's decisions.
- The roadmap, requirements (F1.1 to F17.2, N1 to N13) and test plan are in `docs/requirements-plans-test-report.md`.
  Keep them in step when you add or change a feature.

## Code map (search for these comment banners in harf-friends.html)
- Tracing: `setup()`, `stroke()`, `check()`, `score()`, `chains()`, `post()`, `WP` waypoints, `offTrack()`; letter forms `fm`, `tCh()`, `fmBar()` (ZWJ joined forms, saved in `P.forms`); rows: `rowsBuild()`, `mkCell()`.
- Level rules: `REQ()`, `stepOk()`, `lvDone()`, `flag()`; rewards: `reward(xp,pal,noCoins,key)` (a repeated key on the same day: no mission step or coin; `P.dk`), `chest()`, `streak()`, `hud()`.
- Data per child: `P` (saved to localStorage key `harf-v1:<profileId>`); profiles: `PR` (`harf-profiles`), max 3.
- Speech: `speak()`, `tts()` → `spokenText()` (lexicon `PRON`, then `voiceText()`/`tanw()`/`pausal()`, then `ttsNorm()`), `maddSyl()`, `listen()`,
  recordings in IndexedDB (`clips`); parents' pronunciation review `prReview()` with `translit()` (results in localStorage `harf-pron`;
  per-device syllable fixes `PFX` via `spokenRate()`, chosen in the «🔧 إصلاح» tab, saved in `harf-pfix`; per-text fixes `IVX` for any item marked ❌, saved in `harf-pitem`);
  built-in teacher recordings in `BUILTIN` (only via `scripts/import_recordings.py`, list in `docs/recording-script.md`).
  `speak(t,done,o)` and `tts(t,done|rate,o)` also return a promise that ends with the speech; `sayForm()` gives the marked form, `canon()` maps unmarked
  text to it, `clipOf()` finds a recording; voice `vCur()` (localStorage `harf-voice`), speed `VS` (`harf-vrate`), sound check `sndTest()`.
  Listening: `listen()`, `heardOk()`, `nameTargets()`, iOS plugin `capSR()`, parent confirm `parentOk()`.
- Word reading: `LEX` lexicon (`word|emoji`, space separated), `rwFor()`, `isCh()`, `rawL()` (madd letters become `*`).
- Stories: `STORIES` (stage 4 has `qs`, three questions), `rdDraw()`, `rdQuiz()`, stars `rStars()` in `P.rst`, help words `P.help`, read-aloud `readAloud()`/`stopRead()`.
  Scenes: `SYM`, `scene()`, `SC`, backgrounds `BG2`, characters `person()`. Word building marks: `wSay()`, `VW0`.
- Level 3 Noorani: madd `MCH`, `maddIdx()`, `nq*` functions; other rules in `RULES` (tn, sd, ln, ql) with `idx`, `vr`, `cmp`.
- Numbers 1 to 100: `nuW()` (Arabic words), `nuDraw()`, `nuQuiz()`, stars in `P.nu`.
- Games hub (`gmDraw()`): Word Blocks `wb*`, Falling Letters `fl*`, Odd One Out `od*`, coins `addCoins()`, shop `shop()`.
- Parent dashboard: `gate()` (maths question or parent code `pinForm()`, 10 minutes, ended when the dashboard closes; «forgot» asks two questions; lock-out `harf-gate`, code hash `harf-pin`), `dash()`, `dataOf()`, backup and restore `bk*`.
- Review: `wkMiss()` (every mistake source calls it; data `P.wk` mistakes, `P.md` mastery dates), `rvLetters()`, `rvStart()`; daily challenge `dc*`.
- Weekly goal and reminder: `wgOf()`, `wgDraw()` (strip `#wgs`), `wgSet()`; reminder `rmGet()`, `rmSync()`, `rmEnable()`, `capLN()`.
- Privacy and text size: per-child listening switch `micSet()` (`P.nol`; `listen()` skips when set), large text `FSL` (localStorage `harf-fs`, `fsSet()`, CSS zoom 1.15), both in the dashboard.
- Language: `LANG` (localStorage `harf-lang`: ar, both, en), English table `EN` with patterns `ENP`, `enOf()`, DOM translator `i18Start()`/`i18Text()` (skips `I18SKIP`, `data-noi18n`),
  English voice `enTts()` and spoken questions `SPQ` (hooked at the top of `speak()`), first-run picker `langPick()`, switch `langSet()` (dashboard 🌐). Lesson content is never translated.
- The live artifact can be edited from inside the page: before each round, pull it and merge it first.

## Rules
- Keep everything in one file and offline; no external scripts, fonts, analytics or links out.
- Style «مرِح وجريء» (owner's choice): Cairo is embedded as base64 `@font-face` (SIL OFL) for the interface; lesson Arabic keeps Amiri / Noto Naskh. Theme tokens and button styles are in the block at the end of `<style>`.
- Arabic text must carry full vowel marks. Fathatan is written with a final alif except on ة.
  Madd letters (ا after fatha, و after damma, ي after kasra) never count as consonant examples.
- Do not invent Arabic content without flagging it for teacher review: list every new Arabic string in `docs/teacher-review.md`.
- No Quranic text in the app, and no lesson that only a teacher can pass on by recitation (تلقٍّ), e.g. الحروف المقطّعة,
  المدّ اللازم, noon sakinah rules (owner's decision).
- Tap targets at least 44 px; check 360, 390 and 430 px widths; respect reduced motion; no autoplaying sound.
- Adult-only areas (profile edit, dashboard) stay behind `gate()`. Exception (owner's decision): the child may change
  their own avatar with `avPick()`; name, delete and adding a child still need the gate.
- Never block a child: a missing microphone or voice must skip the step, not stop it.

## Before publishing (remind the owner every time)
- Whenever the owner talks about publishing or releasing the app (App Store, TestFlight, web), remind them first:
  contact the publisher of «الرياض الندية شرح القاعدة النورانية» (صلاح بن محمد حمد) for permission, as its notice asks
  ("حقوق الطبع مكفولة لكل مسلم بشرط مراسلتنا"). The contact details are at the end of the book file the owner has.
- Teacher review of all Arabic lesson text (`LQ`, `LEX`, `tnw()` tanween words, `SEN` sentences, `HEXW` hat words, `nuW()` numbers) is still open.

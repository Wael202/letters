# Letter Friends - Requirements, Plans and Test Report

As of 10 Dec 2026 (phase 2 round 1 added). Exported from the shared doc "Letter Friends - Requirements, Plans and Test Report".

Contents: 1 Scope · 2 Functional requirements · 3 Non-functional requirements · 4 Roadmap · 5 Implementation plans ·
6 Test strategy · 7 Test results · 8 Defects and fixes · 9 Risks and next steps

## 1. Scope and feature inventory

Letter Friends is a single-file Arabic learning app for children aged about 4 to 8, delivered as a web page, an installable iPhone web app and a TestFlight project. It has 19 features in four areas: letters, reading, rewards and games, and adult tools.

| ID | Feature | Where in the app | Data kept |
| --- | --- | --- | --- |
| F1 | Letter tracing for 30 letters with direction arrows | Level 1, ارسم | steps done per letter |
| F2 | 12 practice rows per letter | Level 1, ارسم, تدريب نسخ | steps done per letter |
| F3 | Word building from tiles | Level 1, ركّب | steps done per letter |
| F4 | Harakat, sukoon and shadda | Level 1, حركات | vowel bits per letter |
| F5 | Spoken Arabic and pronunciation check | all screens | no audio stored |
| F6 | Recording the child's or parent's voice | recording sheet | clips in IndexedDB |
| F7 | Letter level rules: every step required | Level 1 | list of mastered letters |
| F8 | Advanced forms, madd, tanween, sentences | Level 1, متقدم | none |
| F9 | Level 2 illustrated stories: short ones 40 words or fewer, 8-page ones 60 or fewer | Level 2 | stories read, help words |
| F10 | Six words per letter: 2 start, 2 middle, 2 end | Level 1, اقرأ | none |
| F11 | Up to 3 child profiles per device | profile chip | one record per child |
| F12 | XP, streak, daily mission, chest, stickers | top bar | XP, days, stickers |
| F13 | Parent dashboard behind a maths question | profile chip | reads child data |
| F14 | Level 3 Noorani: madd, tanween, shadda, leen, qalqalah | Level 3 | stars per chapter |
| F15 | Games: Word Blocks, Falling Letters, Odd One Out, coins, shop | games tab | coins, levels, owned friends |
| F16 | Offline install (PWA) and iOS wrapper | home screen, TestFlight | cache version |
| F17 | Right-to-left layout, light and dark theme, phone sizes | everywhere | none |
| F18 | Adaptive review fed by mistakes everywhere (phase 2) | games tab, 🔁 | mistakes per letter |
| F19 | Weekly goal and daily reminder (phase 2) | strip under the daily mission; dashboard | target, prize week, reminder time |
| F20 | Language: Arabic, Arabic + English, or English interface, with English spoken instructions in English mode; lessons stay Arabic | first-run picker; dashboard 🌐 | `harf-lang` per device |

All progress is stored on the device in the browser's storage. There is no account, no server and no network call after the page loads.

## 2. Functional requirements

There are 93 requirements, each with an acceptance criterion that a test can check. "Child" means the active profile.

| Req | Requirement | Acceptance criterion |
| --- | --- | --- |
| F1.1 | The app offers all 30 letters in a picker | 30 buttons; choosing one loads that letter |
| F1.2 | A ghost letter and numbered direction arrows show how to trace | arrows visible until the letter is complete |
| F1.3 | Tracing is accepted only when the letter is covered, the child stayed inside, and every dot or stroke was touched | covering the glyph without touching dots does not complete it |
| F1.4 | A line drawn well outside the letter clears the drawing, shakes the pad and shows a message | pen centre outside the tolerance area resets ink |
| F1.5 | The pen colour can be changed | colour choice persists and applies to new strokes |
| F1.7 | Trace and write each letter alone, at the start, middle and end of a word («منفصل · أوّل · وسط · آخر» under the letters, with an example word); non-joining letters (ا د ذ ر ز و ة) alone and end only, ء alone; optional practice saved per form, not a mastery step | B17 |
| F1.6 | Completing the trace wakes the mascot and awards XP | step t flagged once; XP rises |
| F2.1 | Twelve bigger cells, 3 per row: guide with arrows, guide, faded guide, blank | 12 cells in 3 columns; rows 1 to 3 show guides |
| F2.2 | Each cell is accepted on coverage, direction and staying inside | 12 accepted cells flag step r |
| F2.3 | A cell can be cleared with its own button | ink and progress for that cell reset |
| F2.4 | A cell waits for the whole letter (every part: hamza, dots, the end of each stroke), on the same path and arrows as the big pad; a touch on the letter under the ✕ corner draws; scrolling keeps the writing | B18 |
| F3.1 | The child builds a word from letter tiles | correct order completes the word and flags step w |
| F4.1 | Fatha, damma and kasra can be applied to a letter and heard | three marks shown, each speaks the syllable |
| F4.2 | Sukoon and shadda are shown with examples | both marks reachable; shadda doubles the example |
| F4.3 | A challenge mode asks the child to pick the heard mark | correct pick awards XP; wrong pick replays the sound |
| F5.1 | Letter, word, syllable and sentence audio plays on tap | speech starts on tap when an Arabic voice exists |
| F5.2 | If no Arabic voice exists the child is told and is never blocked | message shown; steps still completable |
| F5.3 | Pronunciation check compares what was said with the target after normalising marks, and accepts common ways to say a letter name («باء» or «با», «زاي» or «زين») | match flags step s; no microphone marks it done; a near miss such as «باب» for ب is refused |
| F5.4 | Parents can review every sound (letters, syllables, words, sentences) against an expected Latin reading, mark ✅/❌ and copy the result | review behind the gate; marks saved; voice text cleaned (D31) |
| F5.5 | A missed try shows and plays the right name and is not counted as a mistake; after 3 missed tries an adult who heard the child can confirm the answer, behind the parent question | the miss message names the right answer; no letter mistake is recorded; the step is flagged only after the right answer to the parent question |
| F5.6 | Listening stops after 8 seconds if the recogniser never answers | a message is shown and the child can try again |
| F5.7 | Inside the iOS app, the native speech plugin checks pronunciation | the plugin listens in ar-SA; refused permission skips the step (tested with a stand-in; real iPhone pending) |
| F5.8 | The best Arabic voice on the device is used, and the family can choose another voice and a slower or faster speed in the sound check | choice is kept on the device and used for all speech |
| F6.1 | A parent can record any letter, word, syllable or sentence | clip saved to IndexedDB and replaces the voice |
| F6.2 | Recording errors explain the cause | blocked microphone, unsupported browser and silence give separate messages |
| F7.1 | A letter is mastered only when all required steps are done | trace, rows, word, speaking, plus harakat where it applies |
| F7.2 | Mastering a letter awards a bonus and a new friend | friend count rises by 1; reward shown once |
| F7.3 | Review brings back letters the child got wrong and letters mastered long ago, plus help words, without a microphone | mistakes are recorded per letter and ranked first; a right answer lowers them; mastery is never removed |
| F8.1 | Letter forms (isolated, start, middle, end) are shown | non-joining letters show isolated and end forms only |
| F8.2 | Madd and tanween ladders play a syllable and ask which was heard | correct pick awards XP |
| F8.3 | Sentence builder orders shuffled words (35 vowelled sentences) | correct order completes; a verbal sentence also completes verb first (D29) |
| F9.1 | Level 2 lists stories with titles and pictures | 25 stories listed; each page has a picture |
| F9.2 | Short stories have 40 words or fewer; 8-page stories 60 or fewer | word count check passes |
| F9.3 | Vowel marks fade across three stages | stage 1 shows all marks, stage 3 shows none |
| F9.4 | Words the child asks for help with are tracked and reviewed | help list shows them; "I know it" removes one |
| F9.5 | A story unlocks when its needed letters are learned | locked story names the missing letters |
| F9.6 | Picture words come first in Level 2 (القراءة), after the letters: 4 beginner stages (short vowels, madd, sukun, shadda), each word with its picture; tap to hear; «اقرأ واختر الصورة» game of 8 words | 3 stars saved per stage (D35) |
| F9.7 | Stage 4: six longer stories, 8 pages each, a drawn scene per page, three questions with written answers | D16 passes |
| F9.8 | Stars 1 to 3 per story from mistakes and help taps; best kept and shown on the card | D17 passes |
| F9.9 | «Read to me» reads the whole line in one go (joined speech) and lights each word as it is said | one utterance; words lit in order with and without voice word events; a tap on a word stops the reading |
| F10.1 | Each letter shows 6 words: 2 start, 2 middle, 2 end | 29 letters have the full 2+2+2; ة has end words only |
| F10.2 | The letter in each word is highlighted | highlight sits in the listed position |
| F10.3 | Madd letters do not count as the consonant | نَار is not an Alif example; نُور is not a Waw example |
| F10.4 | Each word can be heard and recorded | tap plays; recording replaces it |
| F11.1 | Up to 3 profiles with a name and an avatar; the child can change their own avatar without the parent question | a fourth profile cannot be added; avatar change needs no gate, name edit does (G17) |
| F11.2 | «🌟 حروف اسمي» in Level 1: the child's name with its mastered letters (tap a letter to learn it), «ركّب اسمي» builds the name from shuffled tiles, and a certificate when every letter of the name is mastered; with no Arabic name the parent is asked to write it (behind the gate) | G18 |
| F11.3 | «🔢 الأرقام 1 – 100» in the games hub: numbers in the digits the child sees (1 2 3) with the Arabic word under each and the Arabic voice (counting form, stop at the end); 10 decades, «عُدّ معي» counts a decade aloud, «اسمع واختر» 8-question listening quiz with near choices (24 / 42), stars per decade; the 100 words are in the pronunciation review («الأرقام») | G19 |
| F11.2 | Each profile has separate progress | switching profile shows that child's data |
| F11.3 | Editing or deleting a profile needs the parent question | wrong answer keeps the form closed |
| F12.1 | The daily mission counts activities to 5; the same step of the same letter counts once a day | bar fills; reaching 5 opens the daily chest; repeats give stars only |
| F12.2 | The streak survives one rest day | two missed days reset it |
| F12.3 | Stickers collect in an album | each chest adds one sticker |
| F13.1 | The dashboard opens only after a correct multiplication answer | wrong answer stays locked; success lasts 10 minutes |
| F13.2 | It shows letters mastered, streak, XP, stories, game levels and coins per child | numbers equal stored data |
| F13.3 | A 14-day chart and a letter grid show activity and status | bars match stored day counts |
| F13.4 | The report can be shared as text | share sheet or clipboard receives the summary |
| F13.5 | Progress of all children can be saved to a file and restored, from the dashboard only | a broken, foreign or markup-carrying file is refused; a child name with a quote restores; restore asks first and replaces progress |
| F13.6 | The parent gate locks after 3 wrong answers (1 minute each time), and a parent can set a 4-digit code that replaces the question | a reload does not clear the lock; a forgotten code gets a two-digit multiplication; the code is not in the backup |
| F14.1 | Madd lessons for ا و ي and all three together | 4 chapters, each with lesson and 3 games |
| F14.2 | Madd detection follows vowel marks | ا after fatha, و after damma, ي after kasra, bare |
| F14.3 | Tanween, shadda, leen and qalqalah chapters | each has lesson, hear-and-choose, sort, find-it |
| F14.4 | Fathatan is written with a final alif except on ة | بًا shown; قطّةً has no alif |
| F14.5 | A wrong answer never ends a round | the child can retry the same item |
| F14.6 | Noorani Qaida path: 17 lessons from Sheikh Haqqani's book in 6 stages (stage 6, Dec 2026: moon lam, hamzat al-wasl, stopping, each with a short quiz; teacher review) (no Quranic text, no teacher-only lessons), each with a simple rule, a spelling (تهجّي) example, a teacher note and links to the matching practice; each lesson shows 3 stars (listened, practised, finished) | 14 lessons open; links work; progress saved in `P.nql` and stars in `P.nqls` (D19, D25); topic menus explain each activity (D26) |
| F15.1 | Coins are earned in every activity and shown in the top bar | balance equals stored coins |
| F15.2 | Word Blocks: tapping tiles spells target words; correct tiles pop and drop | words complete only with the right letters in order |
| F15.3 | Falling Letters: tapping the needed falling letter fills the word; freeze stops them | tiles tappable while frozen |
| F15.4 | Odd One Out: one different cell among 9 to 25, showing only real letter-and-mark pairs | tapping it scores; wrong taps cost no coins; no mark on alif, no bare shadda, fathatan with its alif; the spoken name is the odd letter |
| F15.5 | Hints and shuffle cost coins and are refused when coins are short | balance below price shows a message and spends nothing |
| F15.6 | Levels end with 1 to 3 stars and a bonus; every third level gives a chest | star count follows mistakes |
| F15.7 | The shop sells avatars and a mystery sticker box | purchase deducts coins and equips the avatar |
| F15.8 | A daily coin bonus can be taken once per day | second tap same day not offered |
| F15.9 | Daily challenge: 6 set rounds a day (picture to word, first letter, odd one out), bigger prize once a day | same rounds all day; prize of 30 coins and a sticker only on the first finish |
| F16.1 | The installed app works offline after the first load | cache lists all files |
| F16.2 | The iOS project wraps the same page | www/index.html equals the web app |
| F17.1 | The layout is right to left on a 390 px wide screen | no horizontal scrolling |
| F17.2 | Dark theme follows the phone setting | colours switch with the setting |
| F17.4 | Stickers: a card at the top of «أصدقائي» with the count, how to win one and a big view; tap a sticker to see it big | H05 |
| F17.3 | Visual style «مرِح وجريء»: Cairo font embedded in the file (no network), purple/yellow/pink/teal palette, raised rounded buttons; lesson letters and words keep the Naskh font | H04 |
| F18.1 | Mistakes feed the review: off-track tracing (pad and rows), wrong harakat pick, wrong tile in Word Blocks, missed needed letter in Falling Letters, wrong cell in Odd One Out (not on marks-only boards), plus word tiles and challenge | each source raises the letter's mistake count |
| F19.1 | The weekly goal counts days played since Monday | days before Monday do not count |
| F19.2 | A strip under the daily mission shows the week and reminds the child | 7 day cells, today outlined; no overlay at start |
| F19.3 | Reaching the goal pays 15 coins once per week | second time in the same week pays nothing |
| F19.4 | The parent sets the target, 1 to 7 days, per child | dashboard − and + buttons, also for a child who is not active |
| F19.5 | Inside the iOS app the parent can switch on one daily reminder at a chosen time | asks permission; schedules id 7001 daily; off cancels it; web shows an explanation and makes no call |
| F20.1 | Language setting: a new install asks once (Arabic, Arabic + English, English; Arabic + English preselected); a device that already has children keeps Arabic | picker on first run only; choice saved in `harf-lang` |
| F20.2 | Arabic + English shows a small English line under each Arabic label; English shows the interface in English. Lesson letters, words and stories stay Arabic | English labels, Arabic lesson text untouched, no sideways scroll at 360, 390 and 430 px |
| F20.3 | English mode: the spoken challenge questions are said in English (the Arabic sound to judge follows), and a 🔊 next to each instruction reads it in English on tap | English question then Arabic sound; no autoplay |
| F20.4 | Parents change the language in the dashboard, behind the parent gate | three buttons in the dashboard only; the page reloads in the chosen language |

## 3. Non-functional requirements

The app must stay safe, fast and usable by a child alone on a phone. These are the targets the tests check.

| ID | Area | Requirement | How it is measured |
| --- | --- | --- | --- |
| N1 | Performance | The page is ready in under 2 seconds and a tap responds in under 100 ms | headless load time; tap to DOM change |
| N2 | Size | One file under 600 KB (raised from 250 KB, owner, 13 Dec 2026) | file size |
| N3 | Offline | After one visit every screen works without a network | service worker cache list; no external requests |
| N4 | Privacy | No account, no analytics; the app sends nothing off the device. Only pronunciation practice uses the device's speech service (disclosed; parents can turn it off per child) | network log shows no outgoing requests; listening switch test (P09) |
| N5 | Child safety | No ads, links out or chat; adult areas behind a question | search for external links; gate test |
| N6 | Accessibility | Tap targets at least 44 px; buttons have text or a label; contrast follows the theme | measured sizes; label check |
| N7 | Layout | Works at 360 to 430 px wide, portrait, without horizontal scroll | width test at 360, 390, 430 |
| N8 | Reliability | No uncaught script errors during any flow | console errors collected in every test |
| N9 | Storage | Progress survives reload and a broken storage record does not crash the app | reload test; corrupted-data test |
| N10 | Content quality | All Arabic words, vowel marks and rules are reviewed by an Arabic teacher | review sign-off, not testable by script |
| N11 | Motion | Confetti and animations respect the reduced-motion setting | setting check |
| N12 | Audio | Sounds never autoplay without a tap | speech starts only after a user action |
| N14 | Larger text | A per-device large text option enlarges the whole interface by 15% without sideways scroll, and tracing still works | P10 at 360, 390, 430 px |
| N13 | Numbers | Numbers are shown in English digits (1 2 3), never Arabic-Indic (١ ٢ ٣) | page text and stroke numbers use 0-9 (A17) |

## 4. Improvement roadmap

The roadmap runs in four phases over about 12 weeks, and each phase ends at a gate that must be met before the next one starts. Week numbers are proposals, not commitments.

| Phase | Weeks | Contents | Gate at the end |
| --- | --- | --- | --- |
| 1 Prove it | 1 to 2 | Fix test defects; teacher reviews words; test on a real iPhone; native speech plugin | Gate 1: teacher sign-off and no critical bugs |
| 2 Teach and retain | 3 to 6 | Adaptive review loop; daily challenge game; weekly goal and reminder; Noorani noon and lam | Gate 2: pilot children finish a letter level |
| 3 Safe to ship | 7 to 9 | Privacy policy; kids category checks; progress backup; accessibility pass | Gate 3: policy and checks done and signed off |
| 4 Launch | 10 to 12 | Pilot with families; store listing; price and free trial; marketing plan | - |

Phase 1 makes the current app trustworthy, phase 2 improves learning and the habit loop, phase 3 covers children's safety and privacy, and phase 4 prepares the launch.

Status as of 15 Dec 2026 (version 2026-12-15.1):

| ID | Improvement | Area | Value | Effort | Phase | Status |
| --- | --- | --- | --- | --- | --- | --- |
| I1 | Test speech, recording and tracing on a real iPhone | Learning | High | Low | 1 | Partly: the owner tests on iPhone and Mac through the app link (voice reviews for Majed and Mariam done); microphone and recording need the downloaded file or the iOS app |
| I2 | Arabic teacher reviews the words, stories and rules | Learning | High | Medium | 1 | Open: pack ready in `docs/teacher-review.pdf` (262 words, 27 stories) |
| I3 | Native speech recognition inside the iOS app (F5.7) | Learning | High | Medium | 1 | Built; not yet run on a real iPhone |
| I4 | Split the single file into modules | Engineering | Medium | Medium | 1 | Deferred: file about 380 KB of 600 KB; the 184-check suite runs on every change |
| I5 | Adaptive review fed by all mistakes | Learning | High | Medium | 2 | Done |
| I6 | Daily challenge | Habit | High | Low | 2 | Done |
| I7 | Weekly goal and local reminders | Habit | High | Medium | 2 | Done (iOS reminder untested on a device) |
| I8 | Verify stroke order against a handwriting reference | Learning | Medium | Medium | 2 | Open: needs a reference book or teacher |
| I9 | More Noorani lessons (no Quranic text, nothing needing recitation) | Learning | Medium | High | 2 | Done: 17 lessons in 6 stages; 24 letter slots hidden until words are approved |
| I10 | Privacy policy and the App Store kids-category checklist | Safety | High | Medium | 3 | Drafted: `docs/privacy-policy.md`, `docs/kids-category-checklist.md`; in-app privacy note and per-child listening switch built |
| I11 | Parent gate with a PIN option and a short lock-out | Safety | Medium | Low | 3 | Done; re-locks on close, two questions when the code is forgotten |
| I12 | Progress backup and restore through a file | Safety | Medium | Low | 3 | Done (the download does not work inside the Claude app viewer, only in the web app or iOS app) |
| I13 | Accessibility: labels, larger text, reduced motion | Safety | Medium | Medium | 3 | Done in code (🔠 large text, pen names, labels); VoiceOver pass on a real device open |
| I14 | Pilot with a few families and measure what they finish | Business | High | Medium | 4 | Open |
| I15 | Store listing, screenshots, price and free trial | Business | High | Medium | 4 | Open |
| I16 | Opt-in usage counts that never leave identifiable data | Business | Medium | Medium | 4 | Open (would change the privacy policy) |
| I17 | Language: Arabic + English interface and English voice prompts for families abroad | Reach | High | Medium | 2 | Done (F20) |
| I18 | Parent guide and English word meanings (option 2 of the language plan) | Reach | Medium | Medium | 3 | Open: waiting for the owner |

**Next round (proposed):**
1. Owner: teacher review (I2), publisher permission, and one session on a real iPhone with the downloaded file or a TestFlight build (I1, I3, VoiceOver for I13).
2. Words for the 24 hidden Noorani letters once a teacher approves them.
3. Voice review of the 41 new words (Majed and Mariam).
4. Parent guide and English word meanings (I18), if the owner wants it.
5. Store listing and pilot (I14, I15) after gate 1.

## 5. Implementation plans per feature

Each plan says how the feature works today, then the steps to improve it. The steps follow the roadmap phases in section 4.

| Feature | How it works today | Implementation steps | Main risk |
| --- | --- | --- | --- |
| F1 Tracing | The letter is drawn to a hidden canvas as a mask. Coverage, out-of-bounds ink and touched dots are scored. A thinned centre line gives the arrows and the dots. A line outside a wider area resets the pad. | 1. Compare the generated stroke order with a handwriting reference for all 30 letters. 2. Store hand-set waypoints for any letter that differs, as already done for ع and غ. 3. Add a per-letter regression image test. | Arrows may not match school stroke order |
| F2 Practice rows | Twelve small canvases reuse the same scoring with a lower coverage bar. | 1. Make coverage thresholds data per row. 2. Add a replay animation of the correct stroke. | Small cells are hard for small fingers |
| F3 Word building | Tiles are placed in order from the word list. | 1. Add syllable tiles for long words. 2. Show the word's picture first. | Words in the list are not teacher-reviewed |
| F4 Harakat | A table of letters with each mark drives the syllable and the challenge. | 1. Add a sukoon and shadda practice board. 2. Record real syllable audio, not synthetic speech. | Synthetic voices mispronounce some marks |
| F5 Speech | The best on-device Arabic voice reads text aloud; the family can pick the voice and speed. The browser, or the native plugin in the iOS app, listens for the answer; normalisation removes marks and accepts common letter-name forms. Listening stops after 8 seconds; after 3 misses a parent can confirm. | 1. Test the native plugin on a real iPhone. 2. Record real syllable audio for the harakat. 3. Log per-letter recognition failures on the device. | Recognisers are trained on adults and miss many children's voices |
| F6 Recording | The recorder saves a short clip to IndexedDB and plays it instead of synthetic speech. | 1. Add export and import of clips. 2. Add a clip manager to delete one clip. | Browsers differ in audio formats |
| F7 Level rules | The required steps are a function of the letter. A letter is mastered when all are flagged. | 1. Move the rules into one table that the dashboard also reads. 2. Add a parent override to mark a letter mastered. | Hidden rules confuse parents |
| F8 Advanced | Forms use joining characters. Ladders and sentences are data lists. | 1. Add more sentences by theme. 2. Add reading of a word in all four forms. | Shaping differs by font |
| F9 Stories | Stories are data: pages, words, a picture function. Marks fade by stage. Help words are counted. «Read to me» lights each word as it is read. | 1. Add 15 more stories. 2. Move stories to a data file reviewed by a teacher. | Content volume and review time |
| F10 Word reading | A lexicon of about 230 words is filtered by letter position. Madd letters are excluded by vowel marks. | 1. Let a teacher edit the list as a table. 2. Mark each word with level and picture. | Rule edge cases, such as hamza seats |
| F11 Profiles | One record per child plus a list. Switching reloads the page. | 1. Remove the reload by swapping state in place. 2. Add an age setting that changes difficulty. | Storage can be cleared by the browser |
| F12 Rewards | Activities add XP and daily counts. Five a day opens a chest. | 1. Add a streak freeze earned by coins. 2. Add a sticker album page with sets. | Rewards can overshadow learning |
| F13 Dashboard | It reads each child's stored data and draws totals, a 14-day chart and a letter grid. | 1. Add trouble letters and words from the help list. 2. Add a weekly summary message. 3. Add a PIN option. | A child may guess a short question |
| F14 Noorani | Rule objects supply the marked-letter finder, the wrong version and the lesson cards. Madd is a separate set of games. | 1. Add the noon sakinah rules with the same rule object. 2. Add lam shamsiyya and qamariyya. 3. Add short Quranic phrases, teacher reviewed. | Religious content needs expert review |
| F15 Games | Three games share coins, levels, stars and the shop. | 1. Add the daily challenge. 2. Add a coin cap per day. 3. Balance prices after the pilot. | Coins can feel like a casino to a child |
| F16 Offline and iOS | A service worker caches the page and icons. The iOS project wraps the same page. | 1. Add an automated check that the cache list is complete. 2. Build the iOS project on a Mac and upload to TestFlight. | Cache version not bumped after a change |
| F17 Layout | Everything is right to left with flexible grids and theme variables. | 1. Test at 360, 390 and 430 px and in landscape. 2. Add larger-text support. | Small phones crop the falling-letters field |

## 6. Test strategy and test cases

Every requirement in section 2 maps to at least one automated check, 192 in total, in one script that anyone can re-run after a change. The script is `tests/letter_friends_tests.py`; it writes `results.json` and `results.md`.

**Levels of testing**

1. Unit-level checks call the app's own functions, for example the madd detector, the six-word picker and the streak count.
2. Feature checks drive the screens with real clicks and finger strokes: tracing, practice rows, word tiles, games and the shop.
3. End-to-end journeys follow a child and a parent through several features in one session.
4. Non-functional checks measure load time, file size, network calls, screen widths, tap-target sizes, saved-data recovery and theme.
5. A manual checklist covers what a script cannot judge: real iPhone audio, handwriting feel and Arabic content accuracy.

**Environment.** Chromium in headless mode at 360, 390 and 430 px wide. Speech output, speech recognition, the microphone and the recorder are replaced by stand-ins so results repeat exactly. WebKit was requested but was not installed in the build workspace and could not be downloaded, so iPhone Safari is covered by the manual checklist below.

**Test cases by group**

| Group | Checks | Requirements covered | What is exercised |
| --- | --- | --- | --- |
| A Non-functional | A01 to A17 | N1 to N13, F16 | load, size, network, widths, tap targets, broken data, reload, offline bundle, English digits |
| B Letters | B01 to B16 | F1, F2, F7 | 30 letters, tracing by arrows, dots required, out-of-bounds reset, rows, level rules, ه direction |
| C Build, harakat, speech, recording | C01 to C11 | F3 to F6 | tiles, marks, shadda, challenge, speaking right and wrong, no microphone, recording, blocked microphone |
| D Advanced, stories, words | D01 to D19 | F8 to F10 | forms, ladders, sentences, stories under 40 words, six words per letter in the right positions, madd exclusion, sukun hat examples are true sukun words, tanween examples on the chosen letter, no ماما/بابا, vowelled voice text, challenge questions read aloud |
| E Profiles, rewards, dashboard | E01 to E10 | F11 to F13 | 3-profile limit, separate data, parent gate, dashboard numbers and chart, mission, streak, stickers |
| F Noorani | F01 to F09 | F14 | madd rule, 16 madd and rule games to completion, hold timing, fathatan alif, retry on wrong |
| G Games and shop | G01 to G15 | F15 | coins, daily bonus, Word Blocks, Falling Letters and freeze, Odd One Out, prices, shop, avatars |
| R Review, weekly goal, reminder | R01 to R13 | F18, F19 | mistake sources, Monday week, prize once, parent target, notification stub with and without the iOS plugin, permission refused |
| M From the stories and daily-challenge branch | M01 to M26 | N6, F1.4, F3.1, F5.3 to F5.8, F6.1, F7.3, F9.7 to F9.9, F10.1, F13.5, F13.6, F14.2, F14.3, F15.4, F15.9 | button names and dialogs, letter-name forms, parent confirm, listening time limit, iOS plugin, old recordings, read-aloud, stage 4 structure and stars, backup and restore, gate lock-out and parent code, daily challenge, adaptive review, game audit, wobble on all letters |
| L Language | L01 to L10 | F20 | first-run picker, existing families keep Arabic, both and English layouts at three widths, English spoken questions and 🔊 buttons, setting behind the gate, every entry reachable (L08), no Arabic interface line left on any screen in English (L09), composed lines and screen-reader labels translated (L10) |
| P Fixes from the owner's test report, privacy and larger text | P01 to P10 | F12.1, F13.1, F13.6, F11.1, F5.1, F1.5, N8, F14.2, N4, N14 | mission counts a repeated step once, dashboard re-locks on close, two questions when the code is forgotten, a name is required, ✕ on sound check, pen colour names, messages below open panels, no Noorani letter without words |
| H Layout and theme | H01 to H03 | F17 | widths, dark theme |
| I End-to-end | I01 to I05 | all | journeys below |

**End-to-end journeys**

1. A new child traces Alif with real finger strokes, builds a word, says the letter and masters it.
2. The reward loop: five activities open the daily chest, coins buy an avatar in the shop, and the avatar appears on the profile chip.
3. The child plays Word Blocks, Odd One Out and a Noorani game; the parent dashboard then shows the new levels.
4. Switching between two children keeps their data apart and restores it.
5. The whole run produces no script errors.

**Manual checklist for a real iPhone**

- [ ] The Arabic voice reads letters, syllables with marks, and tanween clearly
- [ ] Recording your own voice saves and plays back
- [ ] Tracing with a finger feels natural, and the out-of-bounds reset is not too strict
- [ ] The hold-the-sound game timing suits a child's press
- [ ] Falling Letters speed is fair at levels 1, 5 and 10
- [ ] The installed home-screen app works in flight mode
- [ ] Text is readable with the phone's larger text setting

## 7. Test results

**Phase 2 round 1 (10 Dec 2026):** 107 of 107 checks pass in 298 seconds. The file is now 239 KB, close to the 250 KB limit in N2; the next feature needs either a higher limit or the file split (roadmap I4). Syncing the owner's in-page edits first made 2 checks fail: D05 (the 6 new 8-page stories have 45 to 52 words; the owner chose to allow up to 60 for 8-page stories, so the check was updated) and B06 (the test did not scroll the pad into view on the longer page; test fixed).

**Not yet covered by requirements or checks:** features the owner added inside the live page between 7 and 10 Dec: the daily challenge, review rounds (only the parts above are checked), the parent PIN, backup and restore, voice settings, and the story quizzes. They reach `main` through the phase 2 pull request untested.

**First test round (7 Dec 2026):**

All 94 checks pass on the final build, including the 5 end-to-end journeys, in 293 seconds. The first run had 5 failures and 1 warning; after fixing the test script and one real accessibility defect, the last two full runs passed 94 of 94. Per-check results: [test-results.md](test-results.md).

Update, 7 Dec 2026 (Claude Code): the daily challenge (G16, G17) and backup and restore (E11, E12) added 4 checks; all 98 pass in 305 s.

Update 2, 7 Dec 2026 (Claude Code): the Arabic voice and speech work added C12 to C17 and D13 to D15; all 107 pass in 354 s. B06 now follows each letter's guide path 6 px to one side for all 30 letters: the old version started on the top pixel of the letter, which for أ is the separate hamza, so its result depended on timing. G10 now builds 60 boards per level and checks every board type; this found a real defect (an Odd One Out board with no odd cell), now fixed.

Update 3, 8 Dec 2026 (Claude Code): accessibility (A17), the parent gate lock-out and code (E13, E14) and adaptive review (G18, G19) added 5 checks; all 112 pass in 364 s. E13 and E14 type answers and the code in Arabic-Indic digits, as phones set to Arabic do.

Update 21 Dec 2026 (Claude Code): an audit of English mode found about 60 interface lines and the screen-reader labels still in Arabic, mostly lines built from parts (a number or letter inside, the parent tip prefix, lesson and stage counters, rule headers, dashboard lines). English mode now translates whole entries first, then composed-line patterns, part by part around « · », and also translates `aria-label`, `title` and `placeholder`; the copied parent report is in English in English mode. L09 opens every screen in English and fails on any Arabic interface line left (it found 76 before the fix); L10 checks composed lines, labels, and that no pattern overrides a whole entry. All 194 pass in 462 s.

Update 4, 8 Dec 2026 (Claude Code): the owner's decisions are applied. The gate lock is 1 minute every time, and a missed pronunciation shows and plays the right name without counting as a mistake. C14 and E13 now check both; all 112 pass in 367 s.

Update 6, 9 Dec 2026 (Claude Code): a deep audit of all games found wrong reading and wrong boards (see `docs/product-decisions.md`, "Games audit"). G20 to G23 now build thousands of rounds of every game at every level and check them; all 117 pass in 369 s.

Update 7, 9 Dec 2026 (Claude Code): story stage 4 (F9.7, F9.8) added D16 (eight pages, a scene per page, three questions with three different options, full marks) and D17 (quiz flow and stars); D05 now allows 40 to 90 words in stage 4. All 119 pass in 369 s.

Update 8, 10 Dec 2026 (Claude Code): «Read to me» now reads a whole line as one utterance; D13 now checks one utterance lit by voice word events, and D18 checks the timed light for voices without word events and the new speeds (0.6, 0.9, 1.1). All 120 pass in 371 s.

Update 5, 8 Dec 2026 (Claude Code): the content review fixed 13 items (see `docs/content-review-2026-12-08.md`). F10 is a new check for those fixes, and F01 now checks that a doubled ya is not madd. All 113 pass in 367 s. F10 then grew to cover the owner's decisions on endings, pictures and example words; all 113 still pass.

| Group | Checks | First run | Final run |
| --- | --- | --- | --- |
| A Non-functional | 16 | 15 pass, 1 warning | 16 pass |
| B Letters | 14 | 11 pass, 3 fail | 14 pass |
| C Build, harakat, speech, recording | 11 | 10 pass, 1 fail | 11 pass |
| D Advanced, stories, words | 12 | 12 pass | 12 pass |
| E Profiles, rewards, dashboard | 10 | 10 pass | 10 pass |
| F Noorani | 9 | 7 pass, 2 fail | 9 pass |
| G Games and shop | 15 | 15 pass | 15 pass |
| H Layout and theme | 2 | 1 pass, 1 fail | 2 pass |
| I End-to-end journeys | 5 | 4 pass, 1 fail | 5 pass |

**Measured values from the final run**

- Page ready in 0.09 s; a letter tap responds in 16 ms.
- File size 170 KB at that time (239 KB after phase 2 round 1); no network requests after load.
- No horizontal scroll at 360, 390 or 430 px on any of 8 main screens.
- All 30 letters complete when the arrows are followed; none of 23 dotted letters completes without its dots.
- 29 letters have the full 2+2+2 word set; ة has its 2 end words, as designed.
- Word pools: tanween 35, shadda 18, leen 25, qalqalah 45 words.
- Odd One Out built a valid board at every level from 1 to 15, 6 boards each.

The automated run used Chromium with stand-in speech and microphone. Results on a real iPhone are not yet known.

## 8. Defects found and fixes

One real product defect was found and fixed; the other first-run failures were faults in the test script itself, all fixed and re-run.

| ID | Found by | Defect | Cause | Fix | Status |
| --- | --- | --- | --- | --- | --- |
| D-1 | A14 | 10 buttons were smaller than the 44 px touch minimum: pen colours 32 px, level steps, tabs, the daily goal bar, the arrows and order toggles | sizes chosen for looks | minimum height 44 px for buttons, tabs, steps and the goal bar; pen colours 44 px | Fixed, published |
| T-1 | B03 | The script skipped single-point dot strokes, so dotted letters looked incomplete | test drew no line for a one-point chain | draw a dot for one-point chains | Fixed |
| T-2 | B10, B11, F03 | Clicks landed on the daily chest pop-up, which correctly opened after 5 activities | earlier tests reached the daily goal | close the pop-up before finger gestures | Fixed |
| T-3 | C11 | The blocked-microphone stub ran at set-up time | the browser runs a function returned by the script | wrap the stub | Fixed |
| T-4 | F02, I03 | The next tap came before the next question appeared | waits of 1.5 s against a 1.55 s redraw | waits of 1.8 s | Fixed |
| T-5 | H01, summary | Results recorded as true or false, not pass or fail | result mapping | map to pass or fail | Fixed |

**Earlier defects fixed during development and now covered by tests**

| Defect | Covered by |
| --- | --- |
| Taps ignored while Falling Letters is frozen | G08 |
| Madd alif counted as Alif in the word lists | D10 |
| Fathatan shown without the final alif | F06 |
| The Falling Letters card crashed the games hub on insert | G07, I03 |
| Live page and download bundles out of step | A09, A10 |

**Known limitations, not defects**

- ة cannot have start or middle words.
- The pronunciation check inside the iOS app uses the native plugin; it has not yet been tried on a real iPhone.
- The parent question is a single-digit multiplication that an older child may solve.

## 9. Risks and next steps

The biggest open risk is content accuracy, not code: every Arabic word, vowel mark, story and Noorani rule was written by an AI and has not been reviewed by a teacher.

| Risk | Effect | Mitigation |
| --- | --- | --- |
| Arabic content not reviewed | A child learns a wrong mark or rule | Teacher review before any pilot (gate 1) |
| Behaviour on a real iPhone unknown | Speech, recording or tracing may feel different | Run the manual checklist in section 6 |
| Religious content in Level 3 | Errors are sensitive for families | Review by a qualified Quran teacher |
| Children's privacy rules | Store rejection or legal exposure | Privacy policy and kids-category checks in phase 3 |
| Coins and prizes | Rewards can pull attention from learning | Daily coin cap; review after the pilot |
| Single file (about 320 KB; limit raised to 600 KB on 13 Dec 2026) | Changes get harder and riskier | Split into modules if it nears the limit; run this suite on every change |

**Next steps**

- [ ] Run the 7-item manual checklist on your iPhone
- [ ] Send the word lists, stories and Noorani rules to an Arabic teacher: the pack is ready in `docs/teacher-review.pdf` (made by `scripts/review_pack.py`)
- [ ] Re-run `tests/letter_friends_tests.py` after every change
- [x] Move the project to Claude Code as a repository, with the test suite
- [x] Phase 2 features built (review, daily challenge, weekly goal, Noorani path, language)
- [x] Phase 3 code: parent gate and code, backup, privacy note and listening switch, larger text
- [ ] Phase 3 paperwork: finish `docs/privacy-policy.md` (contact details, public URL) and `docs/kids-category-checklist.md`

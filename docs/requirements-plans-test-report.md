# Letter Friends - Requirements, Plans and Test Report

As of 7 Dec 2026. Exported from the shared doc "Letter Friends - Requirements, Plans and Test Report".

Contents: 1 Scope · 2 Functional requirements · 3 Non-functional requirements · 4 Roadmap · 5 Implementation plans ·
6 Test strategy · 7 Test results · 8 Defects and fixes · 9 Risks and next steps

## 1. Scope and feature inventory

Letter Friends is a single-file Arabic learning app for children aged about 4 to 8, delivered as a web page, an installable iPhone web app and a TestFlight project. It has 22 features in four areas: letters, reading, rewards and games, and adult tools.

| ID | Feature | Where in the app | Data kept |
| --- | --- | --- | --- |
| F1 | Letter tracing for 30 letters with direction arrows | Level 1, ارسم | steps done per letter |
| F2 | 12 practice rows per letter | Level 1, ارسم, صفوف التدريب | steps done per letter |
| F3 | Word building from tiles | Level 1, ركّب | steps done per letter |
| F4 | Harakat, sukoon and shadda | Level 1, حركات | vowel bits per letter |
| F5 | Spoken Arabic; pronunciation check later (off in the first release, `MIC_ON`) | all screens | no audio stored |
| F6 | Recording the child's or parent's voice (later release, not in the first release; switch `REC_ON`) | recording sheet | clips in IndexedDB |
| F7 | Letter level rules: tracing plus half of the other steps | Level 1 | list of mastered letters |
| F8 | Advanced forms, madd, tanween, sentences | Level 1, متقدم | none |
| F9 | Level 2 illustrated stories, 40 words or fewer | Level 2 | stories read, help words |
| F10 | Six words per letter: 2 start, 2 middle, 2 end | Level 1, اقرأ | none |
| F11 | Up to 3 child profiles per device | profile chip | one record per child |
| F12 | XP, streak, daily mission, chest, stickers | top bar | XP, days, stickers |
| F13 | Parent dashboard behind a maths question | profile chip | reads child data |
| F14 | Level 3 Noorani: madd, tanween, shadda, leen, qalqalah, sun and moon lam, noon sakinah | Level 3 | stars per chapter |
| F15 | Games: Word Blocks, Falling Letters, Odd One Out, coins, shop | games tab | coins, levels, owned friends |
| F16 | Offline install (PWA) and iOS wrapper | home screen, TestFlight | cache version |
| F17 | Right-to-left layout, light and dark theme, phone sizes | everywhere | none |
| F18 | Next step after the daily goal (learn, brain break, rest) and brain-break games | daily chest, goal bar, games tab | breaks per day, game levels, on/off |
| F19 | Adaptive review of weak and mastered letters and story help words | «مراجعة اليوم» button under the goal bar | per-letter box, due date, mistakes |
| F20 | Progress backup and restore through a file | parent dashboard | date of the last backup |
| F21 | Parent PIN instead of the sum, and a short lock-out | parent gate, dashboard | PIN hash, wrong-try count |
| F23 | App voice: generated audio files played offline, device voice as fallback | every 🔊 | voice/ files, list in the page |
| F22 | Weekly goal and a daily calendar reminder | chest, friends page, dashboard | weekly target, bonus date, reminder time |
| F24 | Interface language: Arabic, Arabic with English, or English, for families outside the Arab world | first run, parent settings | harf-lang per device |

All progress is stored on the device in the browser's storage. There is no account, no server and no network call by the app after the page loads. The browser's own speech recognition, used by «انطق», may send audio to Apple or Google (see `docs/privacy-policy.md`).

## 2. Functional requirements

There are 95 requirements, each with an acceptance criterion that a test can check. "Child" means the active profile.

| Req | Requirement | Acceptance criterion |
| --- | --- | --- |
| F1.1 | The app offers all 30 letters in a picker | 30 buttons; choosing one loads that letter |
| F1.2 | A ghost letter and numbered direction arrows show how to trace | arrows visible until the letter is complete |
| F1.3 | Tracing is accepted only when the letter is covered, the child stayed inside, and every dot or stroke was touched | covering the glyph without touching dots does not complete it |
| F1.4 | A line drawn well outside the letter clears the drawing, shakes the pad and shows a message | pen centre outside the tolerance area resets ink |
| F1.5 | The pen colour can be changed | colour choice persists and applies to new strokes |
| F1.6 | Completing the trace wakes the mascot and awards XP | step t flagged once; XP rises |
| F2.1 | Twelve cells in three rows: faint letter, lighter letter, blank | 12 cells; rows 1 and 2 show guides |
| F2.2 | Each guided cell (rows 1 and 2) is accepted on coverage, direction and staying inside | 12 accepted cells flag step r |
| F2.3 | A cell can be cleared with its own button | ink and progress for that cell reset |
| F2.4 | The blank row is written freely (owner, 30 Dec 2026): nothing is wiped; the writing is moved and resized onto the letter and judged on shape, so a letter written smaller, larger or off-centre counts, while a scribble or a straight line does not | B16 |
| F3.1 | The child builds a word from letter tiles | correct order completes the word and flags step w |
| F4.1 | Fatha, damma and kasra can be applied to a letter and heard | three marks shown, each speaks the syllable |
| F4.2 | Sukoon and shadda are shown with examples | both marks reachable; shadda doubles the example |
| F4.3 | A challenge mode asks the child to pick the heard mark | correct pick awards XP; wrong pick replays the sound |
| F5.1 | Letter, word, syllable and sentence audio plays on tap | speech starts on tap when an Arabic voice exists |
| F5.2 | If no Arabic voice exists the child is told and is never blocked | message shown; steps still completable |
| F5.3 | Pronunciation check compares what was said with the target after normalising marks (later release) | match flags step s; no microphone marks it done |
| F5.4 | The first release does not use the microphone (owner, 20 Dec 2026) | no 🎤 button, no «انطق» step, no permission prompt; a level needs the trace plus half of the other steps |
| F6.1 | A parent can record any letter, word, syllable or sentence | clip saved to IndexedDB and replaces the voice |
| F6.2 | Recording errors explain the cause | blocked microphone, unsupported browser and silence give separate messages |
| F6.3 | Recording is not in the first release (owner, 19 Dec 2026) | no 🎙️ button or «سجّل صوتك» sheet in the page; saved clips are not played; the code stays in an inactive template for a later release (I20) |
| F7.1 | A letter is mastered when it is traced and half of its other steps are done (rows, word, speaking, plus harakat where it applies) | trace plus 2 of 3, or 2 of 4 |
| F7.2 | Mastering a letter awards a bonus and a new friend | friend count rises by 1; reward shown once |
| F8.1 | Letter forms (isolated, start, middle, end) are shown | non-joining letters show isolated and end forms only |
| F8.2 | Advanced holds letter shapes and sentences only, for the chosen letter, without its own letter grid; long vowels and tanween are taught in Noorani (owner, 26 Dec 2026: remove repetition; the madd and tanween ladders left Advanced) | two tabs; no letter grid; the shapes, the «where is this shape?» challenge and the sentences (1 Jan 2027: ظ showed هـ and «هذه قطة») use only the chosen letter; every letter has at least two sentences (D02) |
| F8.3 | Sentence builder orders shuffled words | correct order completes |
| F8.4 | Letter forms show one example word with a picture for the letter at the start, in the middle and at the end of a word (from the reading words); tapping it says the word | three example cards with the letter highlighted (ة: end plus the ة-to-ت note); each at least 44 px and spoken on tap |
| F9.1 | Level 2 lists stories with titles and pictures | 25 stories listed; each page has a picture |
| F9.2 | Each story in stages 1 to 3 has 40 words or fewer; a stage 4 story has 60 or fewer | word count check passes |
| F9.3 | Vowel marks fade across three stages | stage 1 shows all marks, stage 3 shows none |
| F9.4 | Words the child asks for help with are tracked and reviewed | help list shows them; "I know it" removes one |
| F9.5 | A story unlocks when its needed letters are learned | locked story names the missing letters |
| F9.6 | Stage 4 «قصص أطول» (2 Jan 2027): longer stories of 7 or 8 pages (about 42 to 47 words) without vowel marks, each ending with three picture questions; the reward comes after the third | 6 stories under their own heading; fully vowelled source; answers not all in one place; reward once at the end (D15) |
| F9.7 | Storybook pictures (2 Jan 2027): every story page shows a drawn scene instead of emoji, the list shows drawn thumbnails and question answers are drawn pictures; motion respects reduced motion | each page has a scene naming only pieces that exist; no emoji on a story page or answer (D16) |
| F10.1 | Each letter shows 6 words: 2 start, 2 middle, 2 end | 29 letters have the full 2+2+2; ة has end words only |
| F10.2 | The letter in each word is highlighted | highlight sits in the listed position |
| F10.3 | Madd letters do not count as the consonant | نَار is not an Alif example; نُور is not a Waw example |
| F10.4 | Each word can be heard and recorded | tap plays; recording replaces it |
| F10.5 | ة in the middle: the reading screen shows ة becoming ت when a letter follows (قِطَّةٌ ← قِطَّتِي) | 3 examples, both letters highlighted, a listen button, no overflow at 360 px |
| F11.1 | Up to 3 profiles with a name and an avatar | a fourth profile cannot be added |
| F11.2 | Each profile has separate progress | switching profile shows that child's data |
| F11.3 | Editing or deleting a profile needs the parent question | wrong answer keeps the form closed |
| F11.4 | «🌟 حروف اسمي» on every letter page and on «كل الحروف»: with no Arabic name the child writes it with letter tiles (each tap says the letter; saved for that child only, the profile name is untouched); the name is read aloud and «تهجَّ اسمي» spells it letter by letter; tapping a letter of the name shows the letter, its name and up to three example words with pictures, all read aloud, and «ارسم الحرف» opens its page; «ركّب اسمي» builds the name from shuffled tiles; a certificate (20 points, once) when every letter of the name is mastered | G29 |
| F12.1 | The daily mission counts activities to 5 | bar fills; reaching 5 opens the daily chest |
| F12.2 | The streak survives one rest day | two missed days reset it |
| F12.3 | Stickers collect in an album; no unicorn or rainbow stickers, avatars or pen (owner, 21 Dec 2026: princess 👸, superhero 🦸‍♂️, camel 🐪 and a gold pen ذَهَبِيٌّ, teacher review of the pen name); saved ones move to the replacements | each chest adds one sticker; old 🦄, 🌈 and rainbow pen are replaced on load |
| F12.4 | Repeating a finished step the same day gives stars only (release test, 20 Dec 2026) | no mission count and no coins for the repeat |
| F13.1 | The dashboard opens only after a correct multiplication answer | wrong answer stays locked; success lasts 10 minutes |
| F13.2 | It shows letters mastered, streak, XP, stories, game levels and coins per child | numbers equal stored data |
| F13.3 | A 14-day chart and a letter grid show activity and status | bars match stored day counts |
| F13.4 | The report can be shared as text | share sheet or clipboard receives the summary |
| F14.1 | Madd lessons for ا و ي and all three together | 4 chapters, each with lesson and 3 games |
| F14.2 | Madd detection follows vowel marks | ا after fatha, و after damma, ي after kasra, bare |
| F14.3 | Tanween, shadda, leen and qalqalah chapters | each has lesson, hear-and-choose, sort, find-it |
| F14.4 | Fathatan is written with a final alif except on ة | بًا shown; قطّةً has no alif |
| F14.5 | A wrong answer never ends a round | the child can retry the same item |
| F14.6 | Sun and moon lam, and noon sakinah chapters (word lists flagged for teacher review) | sun lam words have a silent lam and shadda; moon lam words a lam with sukoon; each noon word has one نْ |
| F14.7 | Lesson examples match the chosen letter (release tests, 20 Dec 2026) | madd, shadda and leen: each example word has the chosen letter carrying the rule, and letters with no such word are not offered; tanween, noon sakinah and sun lam keep every letter and fall back to general examples |
| F15.1 | Coins are earned in every activity and shown in the top bar | balance equals stored coins |
| F15.2 | Word Blocks: tapping tiles spells target words; correct tiles pop and drop | words complete only with the right letters in order |
| F15.3 | Falling Letters: tapping the needed falling letter fills the word; freeze stops them | tiles tappable while frozen |
| F15.4 | Odd One Out: one different cell among 9 to 25 | tapping it scores; wrong taps cost no coins |
| F15.5 | Hints and shuffle cost coins and are refused when coins are short | balance below price shows a message and spends nothing |
| F15.6 | Levels end with 1 to 3 stars and a bonus; every third level gives a chest | star count follows mistakes |
| F15.7 | The shop sells avatars and a mystery sticker box | purchase deducts coins and equips the avatar |
| F15.8 | A daily coin bonus can be taken once per day | second tap same day not offered |
| F15.9 | Daily challenge: one fixed puzzle a day, 5 Odd One Out boards one level above the child's level | same boards all day for a child; different on another day |
| F15.10 | The daily challenge gives 20 coins and a medal once a day | second finish the same day not offered; dashboard counts medals |
| F16.1 | The installed app works offline after the first load | cache lists all files |
| F16.2 | The iOS project wraps the same page | www/index.html equals the web app |
| F17.1 | The layout is right to left on a 390 px wide screen | no horizontal scrolling |
| F17.2 | Dark theme follows the phone setting | colours switch with the setting |
| F17.3 | Screen readers get spoken labels for icon buttons, counters and drawing areas; pop-ups are dialogs; short messages are announced | no unlabelled icon-only button on the main screens |
| F17.4 | Parents can turn on larger text and less motion for the device | text grows without sideways scroll at 360 px; animations and confetti stop |
| F17.5 | A ☰ menu holds the settings (UX review, 20 Dec 2026): child items (who is playing, friends, pen colours, sound check; the shop left the menu on 26 Dec 2026 and stays in Games and the coin chip) open directly; parent items (dashboard, writing and stories settings) pass the gate. The letter screens show a one-row letter strip, so tracing starts on the first screen | no pen colours, arrows, letter order, sound check, rule text or story lock on the child screens |
| F17.6 | A bottom bar holds the four sections (letters, stories, Noorani, games); the counters share the top bar; the step count shows on the letter page | bar fixed at the bottom, 4 buttons of 44 px or more, no sideways scroll at 360 px |
| F17.7 | Pen colours have spoken names; the version number shows in the menu, the dashboard and the backup | every pen button names its colour; 1.0.0 shows in all three |
| F17.8 | Letter page: the Letters section opens on the chosen letter (big letter, its sound, previous and next) with large activity cards (trace, rows, build, harakat where it applies, read, advanced); a card opens the activity with a back button; «كُلُّ الْحُرُوفِ» shows the 30-letter grid | at most 20 buttons on the first screen at 390 px; cards at least 60 px; the pad keeps its full size |
| F17.9 | Child screens: one coins-and-streak chip; letter strip and letter-page cards 60 px; leaving a half-drawn letter asks first; bottom-bar sections and letter-page cards say their names (10 voice files, teacher review) | chip shows 🪙 and 🔥; cells 60 px; the question appears only with ink on the pad; names play from voice files |
| F17.10 | Parent pages: ☰ opens progress and report, weekly goal and reminder, parent settings, backup and the privacy summary as separate pages behind the gate; About the app (version, voice, help, contact) without the gate | each item passes the gate and shows only its page; About shows 1.0.0 and Kore |
| F17.11 | A child cannot be saved without a name; messages sit at the bottom while a panel is open (release test v1.0.0) | blank name keeps the form open; the message never covers a panel title |
| F17.12 | Games after the live test of 21 Dec: the Odd One Out hint costs coins once per board and is clearly marked; the round counter reaches the last round; a tap after the daily challenge ends does nothing; Word Blocks keeps fast taps and shows the trophy within about a second | 40 of 50 coins left after two hint taps; 5 / 5 shown; no error after the end; 3 of 3 fast taps kept (H14) |
| F17.13 | Lessons after the live test of 21 Dec: madd letters are coloured, not underlined (an underline looked like a kasra); a highlighted letter does not colour the letter joined to it; the dashboard count matches the child's (trace plus half the rest); Advanced and the harakat challenge follow the chosen letter and the challenge credits it; a wrong story answer shows feedback; shadda does not move the buttons; reward text is centred | no underline; ligatures off; ب shows 2/3 in both; no shift; centred text (H15) |
| F17.14 | No repetition (owner, 26 Dec 2026): Trace no longer repeats the step circles or the big-letter / practice-rows switch (the letter page has both as cards); the ☰ menu has no Shop | Trace shows neither; the Rows card opens the rows; no Shop in the menu, Shop still in Games and on the coin chip (H16) |
| F18.1 | Reaching the daily goal shows the choice: keep learning, brain break, rest | three buttons after the chest; closing equals keep learning |
| F18.2 | Tapping the finished goal bar reopens the choice | choice shown only when the day's count is at least 5 |
| F18.3 | A brain break is locked until the daily goal is met | games-tab card shows a lock before, opens after |
| F18.4 | At most 2 brain breaks a day | third attempt shows the "tomorrow" message |
| F18.5 | Shape memory: pairs match by shape; a mismatch flips back and costs nothing | board completes; mistakes never end the round |
| F18.6 | Switch the rule: sorting follows the rule shown, and the rule changes during the round | correct box depends on the current rule |
| F18.7 | What comes next: the right answer follows the pattern | each generated row has exactly one correct option |
| F18.8 | A finished break gives one fixed prize of 2 coins | coins rise by 2 once per break |
| F18.9 | Difficulty adapts per game, levels 1 to 3 | level rises after 2 good rounds, falls after 1 hard round |
| F18.10 | The parent can turn brain breaks off in the dashboard | with the setting off, no brain-break button or card appears |
| F18.11 | Wait then tap: tap only the striped green fish; at level 3 the rule flips to every fish except it | right taps score; wrong taps and misses never end the round |
| F18.12 | Shadow match: drag, or tap then tap, each shape onto its shadow; level 3 shadows are turned | a wrong shadow wobbles; two boards finish the break |
| F19.1 | Letter mistakes are recorded: a wrong build tile, a wrong spoken letter, a missed Odd One Out letter; tracing slips are not | mistake count per letter rises; a tracing reset leaves it unchanged |
| F19.2 | Review shows due letters the child has met, weakest first, then story help words, up to 5 items | letters not met and letters due later are left out; the button shows the count |
| F19.3 | A right pick moves the letter's next review out (1, 3, 7, 14, 30 days); a mistake brings it back today, and a right pick after a mistake brings it back tomorrow | due dates follow the schedule |
| F19.4 | Mastering a letter schedules its first review tomorrow; a review counts once toward the daily mission | one activity per finished review |
| F19.5 | The parent dashboard lists the letters with the most mistakes | letters and counts match stored data |
| F24.1 | Language setting: a new install asks once (Arabic, Arabic + English, English; Arabic + English preselected); Arabic + English is the default for any device with no saved choice, including existing families (owner, 22 Dec 2026) | picker on first run only; a saved choice is kept |
| F24.2 | Arabic + English shows an English line under each Arabic label, at the same size as the Arabic (owner, 22 Dec 2026); English shows the interface, labels for screen readers and the copied report in English. Letters, words, story titles and lesson content stay Arabic | no Arabic interface line left in English (L09); English and Arabic the same size (L11); lesson content unchanged |
| F24.3 | In English mode a 🔊 next to each instruction reads it in English on tap (device voice; no autoplay) | nothing plays without a tap |
| F24.4 | Parents change the language in the parent settings, behind the parent gate | three buttons; the page reloads in the chosen language |
| F20.1 | The dashboard saves one file with every child's profile and progress | file holds all profiles and their data; the last backup date is shown |
| F20.2 | Restoring a file asks first, then replaces all children and progress on the device | nothing changes until the parent confirms |
| F20.3 | Broken, foreign, oversized or unsafe files are refused | a message explains; stored data is unchanged |
| F21.1 | Three wrong answers lock the parent gate for one minute | even the right answer is refused while locked |
| F21.2 | A parent can set a 4-digit PIN that is asked instead of the sum; "forgot PIN" removes it after a two-digit multiplication | the PIN is not stored as plain text |
| F22.1 | The weekly goal counts days in the last 7 with the daily mission done; reaching it gives 15 coins at most once in 7 days | count and bonus follow stored days |
| F22.2 | The parent sets the weekly goal from 3 to 7 days (default 4); the child sees it on the chest, friends and rest screens | limits hold |
| F23.1 | Every text the app speaks has a voice-file key (`voiceLines()`) | no text spoken on the main screens is missing from the list |
| F23.2 | A text with a file plays it; otherwise, or if the file fails, the device voice speaks | no request leaves the device; the child is never stuck |
| F23.3 | The build lists the files in the page and the service worker keeps them in their own cache | an app update does not download the voice again |
| F23.4 | Every spoken word and sentence carries vowel marks; words shown without marks (letter words, sentence builder) are spoken from a fully marked form (`VSAY`, teacher review) | no bare text in `voiceLines()` apart from letter names |
| F22.3 | The dashboard gives a calendar file (.ics) with a daily event and alarm at a chosen time | file has a daily rule and an alarm; no network or notification permission is used |
| F18.13 | Bubble breath: 5 slow breaths with a growing and shrinking bubble | starts only on tap; with reduced motion the bubble changes colour, not size |

## 3. Non-functional requirements

The app must stay safe, fast and usable by a child alone on a phone. These are the targets the tests check.

| ID | Area | Requirement | How it is measured |
| --- | --- | --- | --- |
| N1 | Performance | The page is ready in under 2 seconds and a tap responds in under 100 ms | headless load time; tap to DOM change |
| N2 | Size | One file under 360 KB (250 KB until 21 Dec 2026; the English interface text added about 50 KB, and the stage 4 stories about 8 KB on 2 Jan 2027, which passed 320 KB; owner to confirm) | file size |
| N3 | Offline | After one visit every screen works without a network | service worker cache list; no external requests |
| N4 | Privacy | No account, no analytics, no data leaves the device by the app; parents get a privacy summary | network log shows no outgoing requests; summary in the dashboard (E23) |
| N5 | Child safety | No ads, links out or chat; adult areas behind a question | search for external links; gate test |
| N6 | Accessibility | Tap targets at least 44 px; buttons have text or a label; contrast follows the theme | measured sizes; label check |
| N7 | Layout | Works at 360 to 430 px wide, portrait, without horizontal scroll | width test at 360, 390, 430 |
| N8 | Reliability | No uncaught script errors during any flow | console errors collected in every test |
| N9 | Storage | Progress survives reload and a broken storage record does not crash the app | reload test; corrupted-data test |
| N10 | Content quality | All Arabic words, vowel marks and rules are reviewed by an Arabic teacher | review sign-off, not testable by script |
| N11 | Motion | Confetti and animations respect the reduced-motion setting | setting check |
| N12 | Audio | Sounds never autoplay without a tap | speech starts only after a user action |

## 4. Improvement roadmap

The owner set the first release for 3 to 5 weeks from 19 Dec 2026, free, on iOS, Android and the web, after a pilot with 3 families. Most of phases 2 and 3 are already built, so the phases are compressed; each phase still ends at a gate.

| Phase | Weeks | Contents | Gate at the end |
| --- | --- | --- | --- |
| 1 Prove it | 1 | Teacher reviews words and the app voice; test on a real iPhone; native speech plugin (test defects fixed) | Gate 1: teacher sign-off and no critical bugs |
| 2 Teach and retain | built | Adaptive review loop; daily challenge game; weekly goal and reminder; Noorani noon and lam; spoken colour and shape names (I19) | Gate 2: pilot children finish a letter level |
| 3 Safe to ship | 2 to 3 | Privacy policy (legal review, hosting); kids category checks; progress backup and accessibility (built); Android build (I18) | Gate 3: policy and checks done and signed off |
| 4 Launch | 3 to 5 | Pilot with 3 families; store listings on the App Store and Google Play (free); web release | First release |

Phase 1 makes the current app trustworthy, phase 2 improves learning and the habit loop, phase 3 covers children's safety and privacy, and phase 4 prepares the launch.

| ID | Improvement | Area | Value | Effort | Phase |
| --- | --- | --- | --- | --- | --- |
| I1 | Test speech and tracing on a real iPhone | Learning | High | Low | 1 |
| I2 | Arabic teacher reviews the 230 words, 25 stories and rules | Learning | High | Medium | 1 |
| I3 | Pronunciation check (off in the first release): native speech recognition inside the iOS app, then switch `MIC_ON` on | Learning | High | Medium | after release |
| I4 | Split the single file into modules and run the test suite on every change | Engineering | Medium | Medium | 1 |
| I5 | Adaptive review that brings back weak letters and words (built: spaced review of letters and story help words) | Learning | High | Medium | 2 |
| I6 | Daily challenge: one set puzzle a day with a bigger prize (built: Odd One Out boards, 20 coins and a medal) | Habit | High | Low | 2 |
| I7 | Weekly goal and local reminders (built: weekly goal with bonus; reminder as a calendar file, since the app has no server for push) | Habit | High | Medium | 2 |
| I8 | Verify stroke order against a handwriting reference | Learning | Medium | Medium | 2 |
| I9 | More Noorani lessons: noon sakinah, lam, short Quranic phrases (built: sun and moon lam, spotting noon sakinah; its four rules and Quranic phrases wait for a qualified teacher) | Learning | Medium | High | 2 |
| I10 | Privacy policy and the App Store kids-category checklist (drafts: `docs/privacy-policy.md`, `docs/kids-category-checklist.md`; legal review and hosting by the owner) | Safety | High | Medium | 3 |
| I11 | Parent gate with a PIN option and a short lock-out (built) | Safety | Medium | Low | 3 |
| I12 | Progress backup and restore through a file (built) | Safety | Medium | Low | 3 |
| I13 | Accessibility: VoiceOver labels, larger text, reduced motion (built; still to check with VoiceOver on a real iPhone) | Safety | Medium | Medium | 3 |
| I14 | Pilot with 3 families and measure what they finish (owner decision) | Business | High | Medium | 4 |
| I15 | Store listings and screenshots; the app is free, so no price or trial (owner decision) | Business | High | Medium | 4 |
| I16 | Opt-in usage counts that never leave identifiable data | Business | Medium | Medium | 4 |
| I17 | "Next step or break" choice after the daily goal, with short brain-break games (built: all six games; `docs/brain-break-plan.md`) | Habit | High | Medium | 2 |
| I18 | Android app: add the Capacitor Android platform to the same `www` page, build and publish on Google Play (needs Android Studio and a Play developer account) | Business | High | Medium | 3 |
| I21 | App voice (F23, built): make the files once with a generated voice (`scripts/voice.py`), teacher listening check, later replace with a teacher's recordings | Learning | High | Low | 3 |
| I20 | Voice recording (built, taken out of the first release): test on real phones, then switch `REC_ON` on | Learning | Medium | Low | after release |
| I19 | Brain breaks say colour and shape names in Arabic (teacher-reviewed names, recorded or synthetic voice, a parent switch) | Learning | Medium | Low | 2 |

## 5. Implementation plans per feature

Each plan says how the feature works today, then the steps to improve it. The steps follow the roadmap phases in section 4.

| Feature | How it works today | Implementation steps | Main risk |
| --- | --- | --- | --- |
| F1 Tracing | The letter is drawn to a hidden canvas as a mask. Coverage, out-of-bounds ink and touched dots are scored. A thinned centre line gives the arrows and the dots. A line outside a wider area resets the pad. | 1. Compare the generated stroke order with a handwriting reference for all 30 letters. 2. Store hand-set waypoints for any letter that differs, as already done for ع and غ. 3. Add a per-letter regression image test. | Arrows may not match school stroke order |
| F2 Practice rows | Twelve small canvases reuse the same scoring with a lower coverage bar. | 1. Make coverage thresholds data per row. 2. Add a replay animation of the correct stroke. | Small cells are hard for small fingers |
| F3 Word building | Tiles are placed in order from the word list. | 1. Add syllable tiles for long words. 2. Show the word's picture first. | Words in the list are not teacher-reviewed |
| F4 Harakat | A table of letters with each mark drives the syllable and the challenge. | 1. Add a sukoon and shadda practice board. 2. Record real syllable audio, not synthetic speech. | Synthetic voices mispronounce some marks |
| F5 Speech | The browser reads text aloud; listening for the answer is off in the first release (`MIC_ON=false`). Normalisation removes marks before comparing. | 1. Add the native speech plugin on iOS. 2. Keep the skip path so no step ever blocks. 3. Log per-letter recognition failures on the device. | iOS web views have no speech recognition |
| F6 Recording | Not in the first release (`REC_ON=false`, the UI sits in an inactive template); when on, the recorder saves a short clip to IndexedDB and plays it instead of synthetic speech. | 1. Test on real iPhones and Android phones, then switch it on (I20). 2. Add export and import of clips. 2. Add a clip manager to delete one clip. | Browsers differ in audio formats |
| F7 Level rules | The required steps are a function of the letter. A letter is mastered when all are flagged. | 1. Move the rules into one table that the dashboard also reads. 2. Add a parent override to mark a letter mastered. | Hidden rules confuse parents |
| F8 Advanced | Forms use joining characters. Ladders and sentences are data lists. | 1. Add more sentences by theme. 2. Add reading of a word in all four forms. | Shaping differs by font |
| F9 Stories | Stories are data: pages, words, a picture function. Marks fade by stage. Help words are counted. Stage 4 adds 6 longer stories with three questions (2 Jan 2027). | 1. Add more stories (6 added on 2 Jan 2027). 2. Move stories to a data file reviewed by a teacher. 3. Add read-aloud highlighting. | Content volume and review time |
| F10 Word reading | A lexicon of about 230 words is filtered by letter position. Madd letters are excluded by vowel marks. | 1. Let a teacher edit the list as a table. 2. Mark each word with level and picture. | Rule edge cases, such as hamza seats |
| F11 Profiles | One record per child plus a list. Switching reloads the page. | 1. Remove the reload by swapping state in place. 2. Add an age setting that changes difficulty. | Storage can be cleared by the browser |
| F12 Rewards | Activities add XP and daily counts. Five a day opens a chest. | 1. Add a streak freeze earned by coins. 2. Add a sticker album page with sets. | Rewards can overshadow learning |
| F13 Dashboard | It reads each child's stored data and draws totals, a 14-day chart, a letter grid and the hardest letters. | 1. Done: trouble letters and help words are listed. 2. Add a weekly summary message. 3. Add a PIN option. | A child may guess a short question |
| F14 Noorani | Rule objects supply the marked-letter finder, the wrong version and the lesson cards. Madd is a separate set of games. | 1. Done: sun and moon lam (`lm`) and spotting noon sakinah (`ns`) use the same rule object. 2. With a teacher, add idhar, idgham, iqlab and ikhfa (they need two-word phrases). 3. Add short Quranic phrases, teacher reviewed. | Religious content needs expert review |
| F15 Games | Three games share coins, levels, stars and the shop; a daily challenge gives 5 seeded Odd One Out boards. | 1. Done: the owner confirmed the daily challenge game and prize. 2. Add a coin cap per day. 3. Balance prices after the pilot. | Coins can feel like a casino to a child |
| F16 Offline and iOS | A service worker caches the page and icons. The iOS project wraps the same page. | 1. Add an automated check that the cache list is complete. 2. Build the iOS project on a Mac and upload to TestFlight. | Cache version not bumped after a change |
| F18 Next step and brain break | Built: the chest offers learn, brain break or rest; six brain-break games (memory, rule switch, patterns, wait then tap, shadow match, bubble breath), levels 1 to 3; 2 a day; 2 coins each; parent on/off. | 1. Done: the owner decided no 15-minute mid-session offer. Next: spoken colour and shape names (I19). 2. Teacher review of the new Arabic labels. 3. Check fish speed and drag feel on a real iPhone. | A break can feel like more work if it is too long |
| F19 Adaptive review | Built: per-letter Leitner boxes (`P.wk`), mistakes from build, speaking and Odd One Out, a daily review of up to 5 items with picture choices, story help words included; the dashboard lists hard letters. | 1. Done: the owner confirmed the schedule and what counts as a mistake. 2. Add harakat and word-reading mistakes. 3. Teacher checks the review words. | Too many reviews can feel like extra homework |
| F20 Backup | Built: the dashboard writes a JSON file of all profiles and progress (share sheet on phones, download elsewhere) and restores it after strict checks and a confirmation. | 1. Add voice recordings to the backup. 2. Remind parents when the last backup is old. | A restored file replaces newer progress |
| F17 Layout | Everything is right to left with flexible grids and theme variables. | 1. Test at 360, 390 and 430 px and in landscape. 2. Add larger-text support. | Small phones crop the falling-letters field |

## 6. Test strategy and test cases

Every requirement in section 2 maps to at least one automated check, 143 in total, in one script that anyone can re-run after a change. The script is `tests/letter_friends_tests.py`; it writes `results.json` and `results.md`.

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
| A Non-functional | A01 to A16 | N1 to N12, F16 | load, size, network, widths, tap targets, broken data, reload, offline bundle |
| B Letters | B01 to B16 | F1, F2, F7 | 30 letters, tracing by arrows, dots required, out-of-bounds reset, rows, level rules |
| L Language | L01 to L10 (no L05) | F24 | first-run picker, existing families keep Arabic, both and English layouts at three widths, 🔊 English reading, setting behind the gate, every entry reachable, no Arabic interface line left on any screen in English, composed lines and screen-reader labels |
| C Build, harakat, speech, recording | C01 to C12 | F3 to F6 | tiles, marks, shadda, challenge, speaking right and wrong, no microphone, recording, blocked microphone, recording not in the page |
| D Advanced, stories, words | D01 to D15 | F8 to F10 | forms, ladders, sentences, stories under 40 words (60 in stage 4), stage 4 questions, six words per letter in the right positions, madd exclusion |
| E Profiles, rewards, dashboard, review, backup, PIN, weekly goal, privacy | E01 to E23 | F11 to F13, F19 to F22 | 3-profile limit, separate data, parent gate, dashboard numbers and chart, mission, streak, stickers |
| F Noorani | F01 to F11 | F14 | madd rule, 16 madd and rule games to completion, hold timing, fathatan alif, retry on wrong |
| G Games, shop, brain break, daily challenge | G01 to G29 | F15, F18, F12.3, F11.4 | coins, daily bonus, Word Blocks, Falling Letters and freeze, Odd One Out, prices, shop, avatars |
| H Layout, theme, accessibility, menu | H01 to H05 | F17 | widths, dark theme |
| V App voice | V01 to V03 | F23 | every spoken text has a file key, file playback with fallback, build and cache |
| I End-to-end | I01 to I05 | all | journeys below |

**End-to-end journeys**

1. A new child traces Alif with real finger strokes, builds a word, says the letter and masters it.
2. The reward loop: five activities open the daily chest, coins buy an avatar in the shop, and the avatar appears on the profile chip.
3. The child plays Word Blocks, Odd One Out and a Noorani game; the parent dashboard then shows the new levels.
4. Switching between two children keeps their data apart and restores it.
5. The whole run produces no script errors.

**Manual checklist for a real iPhone**

- [ ] The Arabic voice reads letters, syllables with marks, and tanween clearly
- [ ] Tracing with a finger feels natural, and the out-of-bounds reset is not too strict
- [ ] The hold-the-sound game timing suits a child's press
- [ ] Falling Letters speed is fair at levels 1, 5 and 10
- [ ] Brain break: the fish in wait-then-tap stay long enough, and dragging in shadow match feels natural
- [ ] The installed home-screen app works in flight mode
- [ ] Text is readable with the phone's larger text setting and with the app's «خط أكبر»
- [ ] VoiceOver reads the top bar, the drawing pad and the pop-ups sensibly

## 7. Test results

Update 18 Dec 2026: with the brain-break feature (F18, checks G16 to G25) all 104 checks pass, in 312 seconds; with the daily challenge (G26, G27) 106 of 106 pass; on 19 Dec with adaptive review (E11 to E14) 110 of 110 pass; with backup (E15 to E17) 113 of 113; with the parent PIN (E18, E19) 115 of 115; with the owner's tracing changes (B12 to B15) 116 of 116; with the weekly goal and reminder (E20 to E22) 119 of 119; with the accessibility pass (H03, H04) 121 of 121; with the privacy summary (E23) 122 of 122; with the sun lam and noon sakinah chapters (F10, F11) 124 of 124; with the ة-to-ت example (D13) 125 of 125; with recording hidden (C12) 126 of 126; with the app-voice pipeline (V01 to V03) 129 of 129; with recording taken out of the page (C12 updated), Vercel hosting and the two-language privacy page, 129 of 129 again, plus 5 of 5 web-host checks; on 20 Dec with the spoken forms (V04) and no microphone (C13) 131 of 131; with the UX quick wins (H05) 132 of 132; with the bottom bar and the release-test fixes (H06 to H09, E04 now checks the parent area locks again on close) 136 of 136; with the letter page (H10) 137 of 137; with the remaining UX items and the v1.0.0 release-test fixes (H11 to H13) 140 of 140; with the fixes from the live test of 21 Dec (H14, H15) 142 of 142; with the unicorn and rainbow replacements (G28) 143 of 143; G22 found the brain-break close button 40 px wide (fixed, D-2). On 26 Dec 2026, with the repetition removed (D02 rewritten, H16 added), 155 of 155 pass, plus 5 of 5 web-host checks. On 28 Dec 2026 (156 of 156 pass, web host 5 of 5), V01 also taps the sukun hat and the sukun and shadda example words (نَمْر had no voice file and is replaced by شَمْس); 73 short-syllable voice files were remade. On 29 Dec 2026, A10 also checks the build number in the version line; the kasra and damma clips of س، ش، ص were cut from the long-vowel clips; 156 of 156 pass, web host 5 of 5. Later on 29 Dec, V05 checks that the built apps carry the same audio as `voice/` (the build had kept old copies of remade files); 157 of 157 pass, web host 5 of 5. On 30 Dec 2026, with free writing in the blank practice row (B16), 158 of 158 pass.

All 94 checks pass on the final build, including the 5 end-to-end journeys, in 293 seconds. The first run had 5 failures and 1 warning; after fixing the test script and one real accessibility defect, the last two full runs passed 94 of 94. Per-check results: [test-results.md](test-results.md).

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
- File size 170 KB; no network requests after load.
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
| D-3 | G10 | Odd One Out could build a board with no odd cell (the "different" letter equalled the others) | for a letter with no look-alike group, the random fallback could pick the same letter | the fallback excludes the letter | Fixed |
| T-6 | B06 | B06 sometimes drew on the daily chest pop-up | B03 masters all letters, which opens the chest 1.1 s later | B03 waits and closes the pop-up | Fixed |
| D-2 | G22 | The ✕ close button on the brain-break and next-step screens was 40 px wide | padding copied from older overlays | minimum width 44 px | Fixed |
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
- The pronunciation check is skipped inside the iOS wrapper until a native speech plugin is added.
- The parent question is a single-digit multiplication that an older child may solve; parents can now set a PIN instead.

## 9. Risks and next steps

The biggest open risk is content accuracy, not code: every Arabic word, vowel mark, story and Noorani rule was written by an AI and has not been reviewed by a teacher.

| Risk | Effect | Mitigation |
| --- | --- | --- |
| Arabic content not reviewed | A child learns a wrong mark or rule | Teacher review before any pilot (gate 1) |
| Behaviour on a real iPhone unknown | Speech or tracing may feel different | Run the manual checklist in section 6 |
| Religious content in Level 3 | Errors are sensitive for families | Review by a qualified Quran teacher |
| Children's privacy rules | Store rejection or legal exposure | Drafts written; a lawyer reviews them, especially speech recognition, and the owner hosts the policy |
| Coins and prizes | Rewards can pull attention from learning | Daily coin cap; review after the pilot |
| Single 170 KB file | Changes get harder and riskier | Split into modules; run this suite on every change |

**Next steps**

- [ ] Run the 7-item manual checklist on your iPhone
- [ ] Send the word lists, stories and Noorani rules to an Arabic teacher
- [ ] Re-run `tests/letter_friends_tests.py` after every change
- [x] Move the project to Claude Code as a repository, with the test suite
- [ ] Start phase 2 of the roadmap after gate 1

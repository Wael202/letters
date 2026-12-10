# Automated test results

Last full run: 10 Dec 2026, Chromium headless, 107 checks, 107 pass, 0 fail, 297 s.
Re-generate with `python3 tests/letter_friends_tests.py harf-friends.html` (writes tests/results.md).

| ID | Req | Check | Result | Detail |
|---|---|---|---|---|
| A01 | N8 | Page loads with no script errors | PASS |  |
| A02 | N2 | Single file under 250 KB | PASS | 239 KB |
| A03 | N4 | No network requests at all after load | PASS |  |
| A04 | N1 | Ready in under 2 s and a tap responds in under 100 ms | PASS | load 0.14s, tap 33 ms |
| A05 | N5 | No links to external sites or forms in the page | PASS | [] |
| A06 | N11 | Animations check the reduced-motion setting | PASS |  |
| A07 | N12 | No speech starts before the first tap | PASS |  |
| A08 | N3 | Service worker cache lists every file of the web-app bundle | PASS | missing from cache: [] |
| A09 | F16.2 | iOS project page equals the web-app page | PASS |  |
| A10 | F16.1 | Web-app bundle page differs from source only by manifest and service worker lines | PASS | 3 extra lines, 0 source lines missing (bundle out of date) |
| A11 | N7 | No horizontal scroll at 360 px in all main screens | PASS |  |
| A12 | N7 | No horizontal scroll at 390 px in all main screens | PASS |  |
| A13 | N7 | No horizontal scroll at 430 px in all main screens | PASS |  |
| A14 | N6 | Tap targets: buttons smaller than 44 px (informational) | PASS | 0 small:  |
| A15 | N9 | Corrupted saved data does not crash the app | PASS |  |
| A16 | N9 | Progress survives a reload | PASS |  |
| B01 | F1.1 | Letter picker shows 30 letters | PASS |  |
| B02 | F1.2 | All 30 letters build a guide with at least one arrow chain | PASS | [] |
| B03 | F1.3 | Following the arrows completes every letter | PASS | not completed: [] |
| B04 | F1.3 | Covering only the first stroke of a dotted letter does not complete it | PASS | 23 dotted letters tested; wrongly completed: [] |
| B05 | F1.4 | A line far outside the letter clears the pad and shows a message | PASS | drew=True cleared=True |
| B06 | F1.4 | A small wobble beside the letter does not reset it | PASS | start [150, 180] |
| B07 | F1.5 | Pen colour setting is used for strokes | PASS | #e85d9a |
| B08 | F1.6 | Completing a trace flags the step once and awards XP | PASS | ok=True step=1 xp=10 then 13 |
| B09 | F2.1 | Practice rows: 12 cells in 3 rows with the right guides | PASS | 12 cells |
| B10 | F2.2 | All 12 practice cells can be completed and flag the rows step | PASS | cells done 12, flag 1 |
| B11 | F2.3 | The clear button of a practice cell removes its ink | PASS |  |
| B12 | F7.1 | A letter needs all required steps; harakat only where the letter has them | PASS | [['t', 'r', 'w', 's', 'h'], ['t', 'r', 'w', 's']] |
| B13 | F7.1 | Letter is not mastered with a step missing | PASS |  |
| B14 | F7.2 | Finishing the last step masters the letter, adds a friend and a bonus | PASS | [1, 70] |
| C01 | F3.1 | Word building: wrong tile rejected, right order completes and flags the step | PASS | letter ق |
| C02 | F4.1 | Harakat: three marks show the right syllable and flag the step after all three | PASS | 4 marks, letter ث |
| C03 | F4.2 | Shadda toggle changes the syllable display | PASS | ثَ -> ثَّ |
| C04 | F4.3 | Harakat challenge: right pick gives XP, wrong pick replays | PASS |  |
| C05 | F5.1 | Hear button speaks the letter name | PASS |  |
| C06 | F5.3 | Pronunciation: saying the right name flags the speaking step | PASS |  |
| C07 | F5.3 | Pronunciation: a wrong answer shows what was heard and does not flag | PASS |  |
| C08 | F5.2 | Microphone refused: step is skipped, never blocks | PASS | [True, True] |
| C09 | F5.2 | No speech engine: app shows a message and keeps working | PASS |  |
| C10 | F6.1 | A parent can record a clip and it replaces the synthetic voice | PASS | 1 clip(s) saved |
| C11 | F6.2 | Blocked microphone gives a clear message instead of failing silently | PASS | إذن الميكروفون مرفوض. اسمح بالميكروفون من إعدادات المتصفح له |
| D01 | F8.1 | Letter forms: non-joining letters show isolated and end forms only | PASS |  |
| D02 | F8.2 | Madd ladder: tapping the right syllable awards XP | PASS |  |
| D03 | F8.3 | Sentence builder renders and accepts the right order | PASS |  |
| D04 | F9.1 | Level 2 lists the stories | PASS | 25 stories, 26 buttons |
| D05 | F9.2 | Short stories (up to 6 pages) have 40 words or fewer; 8-page stories 60 or fewer | PASS | [] |
| D06 | F9.3 | Vowel marks fade through the stages | PASS |  |
| D07 | F9.4 | Help words are recorded and can be cleared | PASS |  |
| D08 | F10.1 | Six words per letter (2 start, 2 middle, 2 end): all letters except ة | PASS | ['ة:002'] |
| D09 | F10.2 | Every listed word really has the letter in the listed position | PASS | [] |
| D10 | F10.3 | Madd letters never count as the consonant (alif, waw, yaa) | PASS | [] |
| D11 | F10.4 | Words tab renders the six words and each word can be heard | PASS | 48 buttons |
| D12 | F10.1 | Content list: hamza word set, zero words missing an emoji | PASS | 0 without emoji, 230 words |
| E01 | F11.1 | Up to 3 profiles; the add button disappears at 3 | PASS |  |
| E02 | F11.2 | Each profile has separate progress | PASS |  |
| E03 | F11.3 | Editing a profile asks the parent question first; wrong answer keeps it closed | PASS |  |
| E04 | F13.1 | Dashboard opens only after the correct answer and stays open for the session window | PASS |  |
| E05 | F13.2 | Dashboard numbers equal stored data for each child | PASS | p1 ok=True p2 has 500=True |
| E06 | F13.3 | Dashboard chart bars match the stored day counts | PASS | 0,0,0,0,0,0,0,0,0,0,0,0,2,7 |
| E07 | F13.4 | Report text can be built for sharing | PASS |  |
| E08 | F12.1 | Daily mission counts to 5 and the chest opens at 5 | PASS | stickers 1 |
| E09 | F12.2 | Streak survives one rest day and breaks after two | PASS | with rest day 3, two missed 1 |
| E10 | F12.3 | Stickers are kept in the album | PASS |  |
| F01 | F14.2 | Madd detection follows the vowel marks | PASS | ['ا', 'و', 'ي', '', '', 'ي', ''] |
| F02 | F14.1 | Four madd chapters, each with a lesson and three games, can all be finished | PASS | [] |
| F03 | F14.1 | Hold-the-sound game: long press accepted for madd, quick tap for short | PASS | n after long=1, short=2, wrong short=2 |
| F04 | F14.3 | Tanween, shadda, leen and qalqalah: all 12 games can be finished | PASS | [] |
| F05 | F14.3 | Rule pools are not empty and word variants really differ | PASS | {'tn': [35, 230, True], 'sd': [21, 209, True], 'ln': [24, 206, True], 'ql': [43, 187, True]} |
| F06 | F14.4 | Fathatan is written with a final alif except on ة; hear game variant drops it | PASS | ['بًا', 'كِتَابَ', 'كُرَةَ'] |
| F07 | F14.4 | No tanween word ends in an alif after ة (ة takes no alif) | PASS | [] |
| F08 | F14.5 | A wrong answer in a game keeps the round open | PASS |  |
| F09 | F14.1 | Stars are counted per chapter and shown on the home screen | PASS |  |
| G01 | F15.1 | Rewards add coins and the top bar shows them | PASS |  |
| G02 | F15.8 | Daily coin bonus is offered once per day | PASS |  |
| G03 | F15.2 | Word Blocks: a level can be finished, tiles pop, stars and coins are given | PASS | [{'lv': 2, 'w': 2}, 45] |
| G04 | F15.2 | Word Blocks: a wrong tile shakes and gives no letter | PASS | True |
| G05 | F15.5 | Hint and shuffle are refused with too few coins and spend nothing | PASS |  |
| G06 | F15.5 | Hint costs 10 coins, shuffle costs 8, and keep every tile | PASS |  |
| G07 | F15.3 | Falling Letters: tapping the needed letter fills the word and a level can be finished | PASS | 24 |
| G08 | F15.3 | Falling Letters: letters are tappable while frozen | PASS |  |
| G09 | F15.3 | Falling Letters: letters that reach the ground disappear and the game never stalls | PASS |  |
| G10 | F15.4 | Odd One Out: every level builds one odd cell and a level can be finished | PASS | [] |
| G11 | F15.4 | Odd One Out: wrong taps cost no coins | PASS |  |
| G12 | F15.6 | A level with mistakes gets fewer stars than a perfect one | PASS |  |
| G13 | F15.7 | Shop: avatar purchase deducts coins and equips; too few coins is refused | PASS | [[10, 0], [440, 1, '🐲']] |
| G14 | F15.7 | Shop: mystery box gives a new sticker and costs 25 | PASS |  |
| G15 | F15.7 | Bought avatars appear in the profile editor | PASS |  |
| R01 | F18.1 | Review learns from tracing off-track, harakat challenge and all three games | PASS | {'trace': 1, 'harakat': 1, 'blocks': 1} |
| R02 | F18.1 | Odd One Out: a wrong tap counts the odd letter, but not on boards that differ only in marks | PASS | [1, 0] |
| R03 | F18.1 | Falling Letters: a wrong tap counts the letter that was needed | PASS | 1 |
| R04 | F19.2 | Weekly goal counts days played since Monday and shows on the home strip | PASS | [2, 2, 7, 'هدف الأسبوع 2 / 7 · أسبوع جديد قريبًا 💪', 7] |
| R05 | F19.1 | Days before this Monday do not count toward the weekly goal | PASS | 0 |
| R06 | F19.3 | Reaching the weekly goal pays the prize once per week | PASS | [15, 15, True] |
| R07 | F19.4 | Parent sets the weekly target from 1 to 7 for the active and for another child | PASS | [5, 7, 1] |
| R08 | F19.5 | Without the iOS app: no reminder calls, the dashboard explains it, nothing breaks | PASS | [False, True, True] |
| R09 | F19.5 | Inside the iOS app: enabling asks permission and schedules one daily reminder; disabling cancels it | PASS | {'calls': '["req",["can",7001],["sch",7001,17,0],["can",7001],["sch",7001,18,30],["can",7001]]', 'on': True, 'off': False} |
| R10 | F19.5 | Permission refused: the reminder stays off and the parent is told | PASS | [False, 0, 'اسمح بالإشعارات من إعدادات الآيفون'] |
| R12 | F19.5 | Inside the iOS app without Capacitor.Plugins: the plugin is reached through registerPlugin | PASS | reg:LocalNotifications,can,sch,can |
| R13 | F18.1 | A fed mistake puts the letter in the next review, and the review round can be finished | PASS | [True, True, 0] |
| R11 | N8 | Weekly goal and reminder add no overlay at start and no script errors | PASS |  |
| H01 | F17.1 | Layout fits at 360, 390 and 430 px (see A11 to A13) | PASS |  |
| H02 | F17.2 | Dark theme switches colours with the phone setting | PASS | rgb(29, 24, 56) vs rgb(255, 244, 220) |
| I01 | E2E | Journey 1: new child masters a letter through the real UI controls | PASS | trace=1 done=True xp=60 |
| I02 | E2E | Journey 2: reward loop - daily mission, chest, coins, shop, new avatar in the profile | PASS | chest=True own=['🐲'] |
| I03 | E2E | Journey 3: play every game, return to the hub, then see all of it on the parent dashboard | PASS | لوحة الأهل 👨‍👩‍👧 Parent dashboard ✕ إغلاق 🐲 طفل ١ 1/30 حروف متقنة 🔥 1 أيام متتالية ⭐ 150 نقاط 📖 0 قصص 🟢 لعب اليوم · هذا الأسبوع: 1 أيام لعب، 1 منها حقق الهدف اليومي 🧱 بلوكات الكلمات: المستوى 2 · 2 كلم |
| I04 | E2E | Journey 4: switching profile keeps data apart and returns with the right data | PASS | p1 150 p2 0 |
| I05 | E2E | Journey 5: no script errors across the whole run | PASS |  |

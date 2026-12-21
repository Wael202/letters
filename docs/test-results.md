# Automated test results

Last full run: 21 Dec 2026, Chromium headless, 142 checks, 142 pass, 0 fail, 399 s.
Re-generate with `python3 tests/letter_friends_tests.py harf-friends.html` (writes tests/results.md).

| ID | Req | Check | Result | Detail |
|---|---|---|---|---|
| A01 | N8 | Page loads with no script errors | PASS |  |
| A02 | N2 | Single file under 250 KB | PASS | 246 KB |
| A03 | N4 | No network requests at all after load | PASS |  |
| A04 | N1 | Ready in under 2 s and a tap responds in under 100 ms | PASS | load 0.07s, tap 14 ms |
| A05 | N5 | No links to external sites or forms in the page | PASS | [] |
| A06 | N11 | Animations check the reduced-motion setting | PASS |  |
| A07 | N12 | No speech starts before the first tap | PASS |  |
| A08 | N3 | Service worker cache lists every file of the web-app bundle | PASS | missing from cache: [] |
| A09 | F16.2 | iOS project page equals the web-app page | PASS |  |
| A10 | F16.1 | Web-app bundle page differs from source only by manifest and service worker lines (and the filled-in voice list) | PASS | 3 extra lines, 0 source lines missing (bundle out of date) |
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
| B06 | F1.4 | A small wobble beside the letter does not reset it | PASS |  |
| B07 | F1.5 | Pen colour setting is used for strokes | PASS | #e85d9a |
| B08 | F1.6 | Completing a trace flags the step once and awards XP | PASS | ok=True step=1 xp=10 then 13 |
| B09 | F2.1 | Practice rows: 12 cells in 3 rows with the right guides | PASS | 12 cells |
| B10 | F2.2 | All 12 practice cells can be completed and flag the rows step | PASS | cells done 12, flag 1 |
| B11 | F2.3 | The clear button of a practice cell removes its ink | PASS |  |
| B12 | F7.1 | Letter steps: trace, rows, word, and harakat only where the letter has them (speaking only with MIC_ON); trace plus half of the rest are needed | PASS | [[['t', 'r', 'w', 'h'], ['t', 'r', 'w'], 2, 1], [['t', 'r', 'w', 's', 'h'], 2, 2]] |
| B13 | F7.1 | Not mastered without tracing, or with tracing and only one other step | PASS | [True, True] |
| B14 | F7.2 | Tracing plus two other steps masters the letter, adds a friend and a bonus | PASS | [1, 50, True] |
| B15 | F1.2 | ه starts at the top and goes round to the right first, then along the bottom and up the left side | PASS | [1, True, True] |
| C01 | F3.1 | Word building: wrong tile rejected, right order completes and flags the step | PASS | letter ق |
| C02 | F4.1 | Harakat: three marks show the right syllable and flag the step after all three | PASS | 4 marks, letter ث |
| C03 | F4.2 | Shadda toggle changes the syllable display | PASS | ثَ -> ثَّ |
| C04 | F4.3 | Harakat challenge: right pick gives XP, wrong pick replays | PASS |  |
| C05 | F5.1 | Hear button speaks the letter name | PASS |  |
| C06 | F5.3 | Pronunciation: saying the right name flags the speaking step | PASS |  |
| C07 | F5.3 | Pronunciation: a wrong answer shows what was heard and does not flag | PASS |  |
| C08 | F5.2 | Microphone refused: step is skipped, never blocks | PASS | [True, True] |
| C09 | F5.2 | No speech engine: app shows a message and keeps working | PASS |  |
| C13 | F5.4 | No microphone in the first release: no 🎤 on the letter, word and word-reading screens, no «انطق» step, listen() never starts | PASS | {'MIC_ON': False, 'seen': [], 'sr': 0, 'req': False} |
| C12 | F6.3 | Voice recording is not in the first release: no 🎙️ button or «سجّل صوتك» sheet in the page or its text, saved clips are not played | PASS | {'REC_ON': False, 'aud': False, 'sheet': False, 'words': False, 'tts': True} |
| C10 | F6.1 | Kept for later (switch on): a parent can record a clip and it replaces the synthetic voice | PASS | 1 clip(s) saved |
| C11 | F6.2 | Blocked microphone gives a clear message instead of failing silently | PASS | إذن الميكروفون مرفوض. اسمح بالميكروفون من إعدادات المتصفح له |
| D01 | F8.1 | Letter forms: non-joining letters show isolated and end forms only | PASS |  |
| D02 | F8.2 | Madd ladder: tapping the right syllable awards XP | PASS |  |
| D03 | F8.3 | Sentence builder renders and accepts the right order | PASS |  |
| D04 | F9.1 | Level 2 lists the stories | PASS | 19 stories, 19 buttons |
| D05 | F9.2 | Every story has 40 words or fewer | PASS | [] |
| D06 | F9.3 | Vowel marks fade through the stages | PASS |  |
| D07 | F9.4 | Help words are recorded and can be cleared | PASS |  |
| D08 | F10.1 | Six words per letter (2 start, 2 middle, 2 end): all letters except ة | PASS | ['ة:002'] |
| D13 | F10.5 | ة in the middle: the reading screen shows ة written as ت (قِطَّةٌ ← قِطَّتِي) with a listen button | PASS | {'n': 3, 'pair': True, 'note': True, 'btn': True, 'hl': True, 'ok': True} |
| D09 | F10.2 | Every listed word really has the letter in the listed position | PASS | [] |
| D10 | F10.3 | Madd letters never count as the consonant (alif, waw, yaa) | PASS | [] |
| D11 | F10.4 | Words tab renders the six words and each word can be heard | PASS | 37 buttons |
| D12 | F10.1 | Content list: hamza word set, zero words missing an emoji | PASS | 0 without emoji, 235 words |
| E01 | F11.1 | Up to 3 profiles; the add button disappears at 3 | PASS |  |
| E02 | F11.2 | Each profile has separate progress | PASS |  |
| E03 | F11.3 | Editing a profile asks the parent question first; wrong answer keeps it closed | PASS |  |
| E04 | F13.1 | Dashboard opens only after the correct answer and stays open for the session window | PASS | opened=True again=True relock=True |
| E05 | F13.2 | Dashboard numbers equal stored data for each child | PASS | p1 ok=True p2 has 500=True |
| E06 | F13.3 | Dashboard chart bars match the stored day counts | PASS | 0,0,0,0,0,0,0,0,0,0,0,0,2,7 |
| E07 | F13.4 | Report text can be built for sharing | PASS |  |
| E08 | F12.1 | Daily mission counts to 5 and the chest opens at 5 | PASS | stickers 1 |
| E09 | F12.2 | Streak survives one rest day and breaks after two | PASS | with rest day 3, two missed 1 |
| E10 | F12.3 | Stickers are kept in the album | PASS |  |
| E11 | F19.1 | Mistakes are recorded per letter: wrong build tile, wrong spoken letter, Odd One Out miss; tracing is not counted | PASS | [True, True, True, True] |
| E12 | F19.2 | Review list: due letters the child has met, weakest first; unmet letters and later dates are left out; the button shows the count | PASS | ['تنب', False, '🔁 مراجعة اليوم · 3'] |
| E13 | F19.3 | Review: picking the picture with the letter spaces the next review; a wrong pick retries and brings the letter back tomorrow | PASS | [[], True, [1, True, 3, True], True, [1, 4]] |
| E14 | F19.4 | Review brings back story help words; mastering a letter schedules its first review tomorrow; the dashboard lists hard letters | PASS | [True, True, True] |
| E15 | F20.1 | Backup: the dashboard saves one file with every child and their progress, and shows the date | PASS | [True, True, []] |
| E16 | F20.2 | Restore: a valid file asks first, then replaces every child and their progress | PASS | [True, [123, 45, 'طفل ١,سارة', 9], []] |
| E17 | F20.3 | Restore refuses broken, foreign, oversized or unsafe files and changes nothing | PASS | [None, 'هذا ليس ملف نسخة احتياطية صالحًا', 'هذا الملف ليس نسخة من أصدقاء الحروف', 'عدد الأطفال في الملف غير صالح', 'الملف يحتوي على بيانات غير مسموحة', 'بيانات طفل غير صالحة', 'بيانات تقدّم غير صالحة', 'الملف يحتوي على بيانات غير مسموحة', 'الملف كبير جدًا أو غير صالح', 'بيانات طفل غير صالحة'] |
| E18 | F21.1 | Parent gate: 3 wrong answers lock it for a minute, even the right answer; it opens again after the minute | PASS | [True, True, True] |
| E19 | F21.2 | Parent PIN: set in the dashboard, then asked instead of the sum; wrong PIN stays shut; "forgot PIN" removes it after a two-digit sum | PASS | [True, True, True, True, True, True, True] |
| E20 | F22.1 | Weekly goal: counts days with the mission done in the last 7; reaching it gives 15 coins once in a week | PASS | [True, [4, 20], False, True] |
| E21 | F22.2 | The parent sets the weekly goal between 3 and 7 days; the child sees it in their friends page | PASS | [7, 3, True] |
| E22 | F22.3 | Reminder: the dashboard gives a calendar file with a daily event and alarm at the chosen time | PASS | [True, '18:30'] |
| E23 | N4 | Privacy summary: reachable only from the parent dashboard; it names local storage, that the microphone is not used, and how to delete | PASS | [True, True, True] |
| F01 | F14.2 | Madd detection follows the vowel marks | PASS | ['ا', 'و', 'ي', '', '', 'ي', ''] |
| F02 | F14.1 | Four madd chapters, each with a lesson and three games, can all be finished | PASS | [] |
| F03 | F14.1 | Hold-the-sound game: long press accepted for madd, quick tap for short | PASS | n after long=1, short=2, wrong short=2 |
| F04 | F14.3 | Tanween, shadda, leen, qalqalah, sun lam and noon sakinah: all 18 games can be finished | PASS | [] |
| F05 | F14.3 | Rule pools are not empty and word variants really differ | PASS | {'tn': [35, 235, True], 'sd': [18, 217, True], 'ln': [25, 210, True], 'ql': [45, 190, True], 'lm': [17, 18, True], 'ns': [11, 227, True]} |
| F06 | F14.4 | Fathatan is written with a final alif except on ة; hear game variant drops it | PASS | ['بًا', 'كِتَابَ', 'كُرَةَ'] |
| F07 | F14.4 | No tanween word ends in an alif after ة (ة takes no alif) | PASS | [] |
| F08 | F14.5 | A wrong answer in a game keeps the round open | PASS |  |
| F10 | F14.6 | Sun lam words: shadda after a silent lam; moon lam words: sukoon on the lam; both chapters in the menu | PASS | {'bad': [], 'menu': True} |
| F11 | F14.6 | Tap game in the sun lam chapter accepts only the silent lam | PASS | 0 |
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
| G16 | F18.1 | Daily goal: chest shows learn, brain break, rest; rest closes; goal bar reopens the choice | PASS | [True, True, True, True] |
| G17 | F18.3 | Brain-break card is locked before the goal, open after; a third break the same day is refused | PASS | [True, True, True, True] |
| G18 | F18.5 | Shape memory: pairs complete the board; a mismatch flips back and costs no coins | PASS | [True, [1, 12], 0] |
| G19 | F18.6 | Switch the rule: the right box follows the current rule before and after the switch | PASS | [[], True] |
| G20 | F18.7 | What comes next: 50 rows per level each have exactly one right answer among 3 | PASS | [] |
| G21 | F18.8 | One fixed prize per break; difficulty rises after 2 good rounds and falls after 1 hard round | PASS | [2, [1, 2, 1]] |
| G22 | F18.10 | Parent setting off hides the choice button and the card; brain-break screens fit 360 px with 44 px targets | PASS | [[], True, True, []] |
| G23 | F18.11 | Wait then tap: only the right fish score; level 3 flips the rule; misses and wrong taps never end the round | PASS | [[], True, [1, 2]] |
| G24 | F18.12 | Shadow match: a drag or a tap puts a shape on its shadow; a wrong shadow wobbles; two boards finish the break | PASS | [[], True, True, [1, 2]] |
| G25 | F18.13 | Bubble breath: starts only on tap, runs 5 breaths, gives the prize; reduced motion changes colour, not size | PASS | [True, True, 'none', []] |
| G26 | F15.9 | Daily challenge: the same 5 boards all day for a child, different on another day; one level above Odd One Out | PASS | [True, True, True, 5, 5] |
| G27 | F15.10 | Daily challenge: finishing gives 20 coins and a medal once a day; the card then shows done; wrong taps cost nothing | PASS | [True, [1, True, True, 1], True, True, [1, 7, 4, 5, 3]] |
| H01 | F17.1 | Layout fits at 360, 390 and 430 px (see A11 to A13) | PASS |  |
| H02 | F17.2 | Dark theme switches colours with the phone setting | PASS | rgb(29, 24, 56) vs rgb(255, 244, 220) |
| H03 | F17.3 | Screen reader: top-bar counters, sound button, drawing pad and row cells have spoken labels; pop-ups are dialogs; messages are announced | PASS | [['العملات 0، أيام متتالية 0، المتجر', 'أيام متتالية 0', 'الأصدقاء 0 من 30', 'فحص الصوت', 'لوح الرسم: ارسم حرف ألف بإصبعك'], 12, ['dialog', 'polite', 'ar', 'rtl'], [], []] |
| H05 | F17.5 | Menu: ☰ holds the settings; child items open directly, parent items ask the gate; no settings, rule text or story lock on the child screens; tracing starts on the first screen | PASS | {'hidden': [], 'rule': False, 'dots': 3, 'pad': True, 'lock': False, 'items': 12, 'pens': 6, 'gate': True, 'arr': True, 'lockT': True} |
| H06 | F17.6 | Bottom bar: four section buttons stay fixed at the bottom, each at least 44 px; counters share the top bar; steps are labelled circles with a count | PASS | {'fixed': True, 'n': 4, 'h': 66, 'bottom': True, 'hud': True, 'stp': True, 'stc': True, 'wide': True, 'sel': True} |
| H07 | F12.4 | Repeating a finished step the same day gives stars only: no mission count and no coins | PASS | {'a': [11, 36], 'b': [11, 36], 'c': [11, 36]} |
| H08 | F17.7 | Pen colours have spoken names; the version number shows in the menu, the dashboard and the backup | PASS | {'names': True, 'menu': True, 'lab': True, 'dash': True, 'v': '1.0.0'} |
| H09 | F14.7 | Lesson examples: every example word has the chosen letter carrying the madd (or shadda, leen); a letter with no such word is not offered | PASS | {'bad': [], 'empty': 33, 'ws': ['صَابُون'], 'okB': True, 'note': True, 'rs': {'sd': True, 'ln': True}} |
| H10 | F17.8 | Letter page: the Letters section opens on the chosen letter with big activity cards; a card opens the activity with a back button; the grid picks a letter; at most 20 buttons on the first screen | PASS | {'page': True, 'n': 17, 'cards': 't,r,w,read,adv', 'minh': 96, 'trace': True, 'padw': True, 'back': True, 'grid': 30, 'pick': True, 'gm': True} |
| H11 | F17.9 | Child screens: one coins-and-streak chip; letter strip and step circles 60 px; leaving a half-drawn letter asks first; section and card names are spoken from voice files | PASS | {'chip': '🪙 0 · 🔥 0', 'cs': True, 'cell': 60, 'stp': 60, 'clean': True, 'direct': True, 'ask': True, 'stay': True, 'left': True, 'said': 'الْقِصَصُ', 'files': True} |
| H12 | F17.10 | Parent pages: the menu opens progress, goal, settings, backup and privacy as separate pages behind the gate; About shows version, voice and help without the gate | PASS | {'pages': {'p': 'true:pp', 'w': 'true:w', 's': 'true:ss', 'b': 'true:bb'}, 'pvGate': True, 'pv': True, 'about': True, 'tab': 'bb'} |
| H13 | F17.11 | A child cannot be saved without a name; messages move to the bottom while a panel is open, so they never cover its title | PASS | {'blank': True, 'low': True} |
| H14 | F17.12 | Games from the live test: the Odd One Out hint costs coins once and is clearly marked; the round counter reaches 5/5; a tap after the daily challenge ends does nothing; Word Blocks keeps three fast taps and shows the trophy within about a second | PASS | {'hint': [40, '4px'], 'cnt': True, 'wb': [3, 3], 'after': True, 'win': True, 'trophy': True} |
| H15 | F17.13 | Lessons from the live test: madd letters have no underline and highlights turn off joined-letter ligatures; the dashboard count matches the child (2/3, not 2/4); Advanced and the harakat challenge follow the chosen letter and credit it; a wrong story answer shows feedback; shadda does not move the buttons; reward text is centred | PASS | {'md': 'none', 'lig': 'none', 'cnt': '2/3 child 3', 'adv': True, 'hl': True, 'chal': True, 'cred': True, 'shift': 0, 'center': 'center', 'story': True} |
| H04 | F17.4 | Larger text and less motion: parents switch them for the device; text grows without sideways scroll at 360 px; motion stops | PASS | [14, 17, ['true', 'true'], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], True, 'a-big a-calm', []] |
| V01 | F23.1 | Every text the app speaks on the main screens has an app-voice file key (stories, madd and rule lessons, ladders, harakat, word reading) | PASS | [{'miss': [], 'n': 0, 'files': 538, 'tts': 0}, []] |
| V02 | F23.2 | App voice: a text with a file plays voice/<key>.mp3; without a file, or if the file fails, the device voice speaks | PASS | [{'a': ['voice/ecaec748d0c9fbe6.mp3'], 't1': 0, 't2': True, 't3': True, 'k': True}, []] |
| V03 | F23.3 | The source page ships no voice list (build fills it); the service worker keeps voice files in their own cache | PASS | [1095, True] |
| V04 | F23.4 | Every spoken word and sentence carries vowel marks (letter names aside): a word shown bare, such as قرد, is spoken as قِرْد | PASS | {'bare': [], 'spoken': ['قِرْد', 'الْفِيلُ كَبِيرٌ'], 'miss': []} |
| I01 | E2E | Journey 1: new child masters a letter through the real UI controls | PASS | trace=1 done=True xp=50 |
| I02 | E2E | Journey 2: reward loop - daily mission, chest, coins, shop, new avatar in the profile | PASS | chest=True own=['🐲'] |
| I03 | E2E | Journey 3: play every game, return to the hub, then see all of it on the parent dashboard | PASS | لوحة الأهل 👨‍👩‍👧 Parent dashboard ✕ إغلاق 🐲 طفل ١ 📊 التقدم 🗓️ الهدف ⚙️ الإعدادات 💾 النسخة 1/30 حروف متقنة 🔥 1 أيام متتالية ⭐ 140 نقاط 📖 0 قصص 🟢 لعب اليوم · هذا الأسبوع: 1 أيام لعب، 1 منها حقق الهدف ال |
| I04 | E2E | Journey 4: switching profile keeps data apart and returns with the right data | PASS | p1 140 p2 0 |
| I05 | E2E | Journey 5: no script errors across the whole run | PASS |  |

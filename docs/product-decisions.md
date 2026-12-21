# Product decisions and open items

The owner's decisions made while building the prototype, so future work keeps them. Newest first within each area.

## Content rules (decided by the owner)

| Decision | Where in the code |
| --- | --- |
| Each letter shows 6 reading words: 2 with the letter at the start, 2 in the middle, 2 at the end | `rwFor()`, `LEX` |
| Madd letters are not letter examples: نار، باب، عصا، دنيا were removed from Alif; madd و and ي are excluded the same way | `rawL()`, `isCh()` |
| Alif examples use a written hamza (أ إ آ); بِئْر and سُؤَال are hamza middle words | `isCh()`, `LEX` |
| حَظّ removed from the letter ح | `LEX` |
| ة is end-only: it shows 2 end words and a note | `wrDraw()` |
| Fathatan is written with a final alif (بًا), except on ة (قِطَّةً) | `RULES.tn` |
| Short stories are 40 words or fewer and illustrated (stage 4 stories, added 9 Dec 2026, run 40 to 90 words) | `STORIES` |
| Stories are written with full case endings (i'rab), not a stop-sukun: الْبَابُ كَبِيرٌ (khabar, marfu'). Questions use مَاذَا / إِلَى أَيْنَ where مَا or مَنْ would read wrongly. Titles also carry their endings | `STORIES` |
| The sort-game button says «لا يوجد مدّ», not «ما فيه مد» | Noorani games |
| The paid hint button is called «مساعدة», not «تلميح» | game hubs |
| Sukun hat examples are true sukun words: نَمْر was wrong (tiger is نَمِر) and was replaced by وَرْدَة; the list is كَلْب، وَرْدَة، تَمْر | `exFill()` |
| The voice always gets fully vowelled text: letter names and the word list are spoken from `VOC` (keys stay unvowelled so saved recordings still play); sentence-builder sentences are vowelled | `speak()`, `VOC`, `SEN` |
| Rule lessons show only examples on the chosen letter: tanween on ت shows بَيْتٌ، صَوْتًا، حُوتٍ… Tanween examples are built from `LEX` nouns (diptotes أَبْيَض، طَمَاطِم skipped). If a letter has no example (shadda, leen), the lesson says so instead of showing other letters. Needs teacher review | `tnw()`, `rLesson()` |
| No مَامَا / بَابَا: replaced by أُمِّي and أَبِي. دُب corrected to دُبّ | `LEX` |
| Challenge games (vowel hats, ladders, letter forms) read the question aloud, then the sound | `askThen()`, `startChal()`, `advQuiz()` |
| The sleeping blob in the Letters screen is replaced by the child's own avatar (greyed with 💤 while asleep, full colour when the letter is traced). The avatar picker has 6 girls and 6 boys, then animals and shop friends. The vowel-hat friend keeps its blob, because its mouth shows each vowel | `#blob`, `AVG`, `AVB`, `profForm()` |
| The device voice may ignore marks (reads ذَيْل as ذِيل). Mitigations: the voice gets an explicit pausal sukun on the last letter; the parent can pick the clearest Arabic voice and compare ذَيْل/ذِيل, بَا/بَ in the sound check; the recording sheet has a «النورانية» tab (every spelling line and lesson sound, the rule cards, leen syllables and all lesson words; e.g. the device voice read تُنْ as «ten») so a teacher's recording replaces the device voice. Madd syllables on their own (بَا، تُو، بِي) are spoken at half speed so the vowel lasts two beats; the device voice otherwise says تُو as short as تُ. Isolated lesson sounds give tanween to the voice as its sound (بٍ → بِنْ, بَيْتٍ → بَيْتِنْ), because the voice dropped the nun. Sentences, stories and story words are read with a stop (waqf) on the last word (الْبَابُ كَبِيرْ), as Arabic is read aloud; the owner found stories much better that way. The screen keeps full case endings. Recordings are the only guaranteed fix: the owner reported نَنْ read as «نن» and يِنْ as «وين». Built-in teacher recordings: a teacher records the 12 sounds of each of the 27 letters (`docs/recording-script.md`), `scripts/import_recordings.py` cuts them at the silences and builds them into `BUILTIN`; speak() plays a parent recording, then a built-in one, then the device voice. After the owner's review (voice Majed: none of the 🔧 variants fixed long و/ي or kasra/damma tanween), there is also a short sheet of 4 sounds per letter (بُو بِي بٍ بٌ); the import tool reads a 4-sound file as the short set. Choosing a 🔧 variant clears the old ✅/❌ marks of that type so it is reviewed again. The owner then marked 34 words ❌ too, so any text marked ❌ shows 5 ways to send it (default, as written, no vowels but shadda, no marks, slower), chosen by ear and saved per device (`harf-pitem`); the copied results list the choices so the right ones can become defaults in `PRON`. The review showed that the stop on the last word turned the taught sound of a spelling line into a sukun (بَا فَتْحَة بَ → … بْ); a one-letter last word now keeps its vowel. The chosen voice is saved by its id (voiceURI), because on iPhone the default and the Enhanced Majed share the name «Majed»; the sound check labels quality (⭐ enhanced, ⭐⭐ premium) and shows how many Arabic voices the app can see. The owner heard Majed say long و/ي as hard consonants and asked for a soft long vowel spelled in English (خُو → khoo, خِي → khee) for every letter with the problem: the 🔧 tab has variants 5-6 that send the English spelling (`LAT`), and a choice is saved per letter (`u:خ`) or for all letters with «طبّق على كل الحروف». Any ❌ item also has a 6th way: English spelling with doubled long vowels (`enSp()`: زَاي → zaay, أُمّ → umm), as the owner asked. Review result with Majed super-compact: 389 ✅, 6 ❌. Fixes confirmed by ear for a voice go in `VFIX` (by voice id) and apply on every device with that voice (سِي → see); the 6 sounds no option fixes (زَاي جِي ذِي رُو شَ أُمّ) are in the recording sheet as one list file (`docs/extra.txt`), which the import tool reads. Words review with Majed compact: 239 ✅, 26 ❌; 7 fixes confirmed by ear went into `VFIX`, and the 26 words joined the recording list | `pausal()`, `tts()`, `sndTest()`, `sItems()` |
| Majed compact syllables review (13 Dec 2026, owner): English spelling works for madd and kasratan (boo, qee, qin), as written works for dammatan (قٌ). Confirmed items (ب ف ق ك م ن و ي غ) are in `VFIX`. The same trend tried on ت ث ج خ د ذ ر ز س ش and on the tanween of ح ص ض ط ظ ع failed by ear in the second review, and English letters lose ح ص ض ط ظ ع (طُو too, ظِي zee, عِي ee): those syllables stay at the default and need the teacher's recordings (short list in `docs/recording-script.md`, letters ت to ع). Words no option fixes are in `docs/extra.txt` (حَرْف خَوْخ ذَيْل دُخَان added). The review rows have a 7th choice ✏️ where the parent types their own spelling for the voice (owner's «Qobaah» for قُبَّعَة, now the Majed compact default; to be confirmed by ear). نَمْلَةٌ needs a pause after the sukun of م (owner: «Nam la»), sent as «nam-latun» (to be confirmed by ear). ذُو sent as the English word «though» (owner). شَ alone is read by Majed as a currency («دولار أسترالي», owner); the letter name لَام is sent as «laam» (owner: «LAAM»); شَ it is sent with a tatweel «شَـ» so the voice sees a letter, not a symbol (to be confirmed by ear; still on the recording list). Sixth review (13 Dec 2026, version 2026-12-13.14, 30 ✅ 1 ❌): confirmed by ear qobaah, nam-latun, though, شَـ and all earlier choices; لَام is still wrong as «laam», so it joins the recording list (`docs/extra.txt`) and stays at «laam» until the owner finds a spelling that works with ✏️. Seventh review (13 Dec 2026, 392 ✅ 2 ❌): the owner fixed most of the remaining syllables with ✏️ spellings, mostly a doubled long letter (شِي → شيي, ظُو → ظوو, عِي → عيي, ذٌ → ذُن, خٍ → خِن, قٍ → قٍٍ, نٍ → nen, عُو → 'u), and شَ → شا; all are in `VFIX`. Still ❌: لَام and نٌ (recording list). Eighth review (13 Dec 2026, 632 ✅ 18 ❌): دَلْو (English), دُخَان → دوخان, بُنْدُق → بوندُق, أُمّ (English, umm) confirmed and added to `VFIX`; قُبَّعَة stays «qobaah» (the new «qobbaah» was ❌). Still ❌ (recording list `docs/extra.txt`): لَام, نٌ, بُسْتَان, تُفَّاح, ثَلْج, نَحْلَة, مَطْبَخ, ذَيْل, مِسْطَرَة, شَوْكَة, فُرْشَاة, قِرْش, مِشْط, خَيْط, بُرْتُقَال, مَرْفَأ, فَخّ. Words no spelling fixed (owner, 13 Dec 2026: drop or replace them): بُسْتَان، تُفَّاح، ثَلْج، نَحْلَة، مَطْبَخ، ذَيْل، مِسْطَرَة، شَوْكَة، فُرْشَاة، قِرْش، مِشْط، خَيْط، بُرْتُقَال، مَرْفَأ were removed from `LEX`; فَخّ in the hat words became فَخَّار; ثلج in word building became ثوم. New words so every letter keeps 2 start, 2 middle, 2 end examples: بِطِّيخ (خ end), عُشْب (ش middle), نَفْط (ط end); they need teacher review and a listen in the pronunciation review. Story lines keep their words (نَحْلَةٌ, الْخَيْطُ). The recording list is now لَام and نٌ only. The review shows a version (`APPV`) so an old copy on the phone can be spotted. Fifth review (13 Dec 2026): English spelling also right for تِي تُو ثُو حُو خُو دِي دُو رُو زُو سِي سُو شُو ضِي ضُو طِي طُو, غٍ with 5, قِطَّةٌ with the default; still ❌ with every option: ثِي جِي خِي ذِي ذُو شِي ظِي ظُو عِي عُو, نَمْلَةٌ, الْقِطَّةُ تَشْرَبُ اللَّبَنَ (recordings). Fourth check (13 Dec 2026): وَجْه is right with the default and الطَّائِرَة with no marks (4); `VFIX` updated. Third review (sentences): only الْقِطَّةُ تَحْتَ الْكُرْسِيِّ is fixed (as written); the voice makes ط and ص light (قِطَّة sounds «kitta»), so 9 sentences and lines go to `docs/sentences.txt` for recording. | Done |
| Noorani Qaida path (Level 3 → «دروس القاعدة النورانية»): based on the 17 lessons of Sheikh Noor Muhammad Haqqani's book, summarised in our own words from the owner-supplied commentary «الرياض الندية» (صلاح بن محمد حمد). 14 lessons in 5 stages: letters, harakat and tanween, madd and leen, sukun, shadda. Owner's decision: no Quranic text and nothing only a teacher can pass on by recitation, so الحروف المقطّعة, shadda after madd (المدّ اللازم), noon sakinah and tanween rules, and ghunna notes were removed. Examples are everyday words. Needs teacher review before release | `LQ`, `LQS`, `nqPath()`, `nqNl()` |
| Each path lesson shows 3 stars like the topic cards: ⭐ listened (a spelling line or «استمع»), ⭐ practised (a practice button), ⭐ finished («فهمت الدرس») (owner, Dec 2026) | Noorani path |
| Each Noorani topic menu has a short line above the lesson and each game: what the child does and how many right answers earn the star (owner, Dec 2026) | Noorani menus |
| The madd letter is highlighted by colour and a soft background, never underlined: a line under ا looked like a kasra (تَاِ) on iPhone (owner, Dec 2026) | Noorani madd |
| Madd lesson examples follow the chosen letter: under ت only words where ت carries the madd (تَا، تُو، تِي); if there are none, a note says so (owner, Dec 2026) | Noorani madd |
| Tanween is spelled out as نْ for the voice only in short syllables (بٌ → بُنْ); whole words go to the voice as written (ثُومًا), because ثُومَنْ was read wrongly on iPhone (owner, Dec 2026) | Voice |
| Sentence game has 35 sentences (23 added Dec 2026, need teacher review); for verbal sentences both orders (الْبَطَّةُ تَسْبَحُ / تَسْبَحُ الْبَطَّةُ) count as right (owner, Dec 2026) | Sentence game |
| The hats screen shows the child's avatar in the vowel colour; the mouth shape for the vowel stays as a small badge (owner, Dec 2026) | Harakat |
| The child may change their own avatar without the parent question: tap the friend (letters or hats screen) or «🎨 غيّر صورتي» in the player list. Name, delete and new child still behind the gate (owner, Dec 2026) | Profiles |
| Voice: the app keeps the device voice (offline; SSML/IPA is not supported by the browser voice, cloud TTS would need the network). Text is cleaned before speaking (NFC, shadda before its vowel, no tatweel) and a lexicon `PRON` can respell texts the voice misreads. A pronunciation review list (sound check → «مراجعة النطق», behind the parent question) lets parents or a teacher mark every sound ✅/❌ and copy the result (owner, Dec 2026) | Voice |
| Owner's review with the iPhone voice Majed (Dec 2026): long و/ي syllables and kasra/damma tanween syllables are misread for most letters; fatha, alif madd, sukun and leen are fine. A per-device fix (`PFX`, «🔧 إصلاح» tab, saved in `harf-pfix`) lets the parent pick how each type is sent; teacher recordings remain the sure fix | Voice |
| Nisba words take their final shadda: كُرْسِيّ، بُنِّيّ، قَوِيّ، وَرْدِيّ (Dec 2026, teacher review) | Words |
| All numbers in the app use English digits (1 2 3), including stroke order, stages and counters (owner, Dec 2026) | Whole app |
| Hat examples (shadda, sukun) and the madd/tanween challenge follow the chosen letter; with no word for that letter a note says so (owner, Dec 2026) | Harakat, Advanced |
| Hats screen has its own extra example words `HEXW` (الثَّعْلَب، الشَّمْس، كَتْكُوت…) so every letter has a shadda word (for ح ع غ ه through فَعَّلَ verbs such as صَحَّحَ، طَعَّمَ، صَغَّرَ، جَهَّزَ) and most a sukun word; letters with no word show practice syllables the Noorani way (أَجُّ = أَجْ + جُ; أَثْ إِثْ أُثْ). Needs teacher review (Dec 2026) | Harakat |
| The practice-rows step and tab are called «تدريب نسخ», not «صفوف» | letter steps, mode tab, dashboard |
| Merge of the other branches (owner, 13 Dec 2026: «Merge all and raise the limit to 600»): stage-4 stories (6 longer stories, 3 questions each), «اقرأ لي» read-aloud, daily challenge, adaptive review, weekly goal, reminders, parent code and backup are in. Kept from this branch: one voice engine (pronunciation fixes `VFIX`, ✏️ spellings, stop form for stories), voice chosen by its id, English digits everywhere (Arabic-Indic digits typed at the gate are still accepted), no مَامَا/بَابَا, 35 sentences, story titles with full endings, an empty word-building message until the word is done. Added from the other branch: speed buttons in the sound check (saved in `harf-vrate`), and its word-list review (abstract words such as مِبْلَغ، نَزِيه، غَيْظ replaced by picture words such as طَائِرَة، تِمْسَاح، دَلْو). Stage-4 stories and new words need teacher review | merge |

## Tracing (decided by the owner)

- Every practice is required to finish a letter level: trace, 12 rows, word, speaking, and harakat where it applies.
- Dots must be touched; a letter is not marked done before its dots.
- A line drawn outside the letter clears the pad and the child starts again; the owner judged the current tolerance "good enough".
- ه starts at the top and goes round to the right first, then along the bottom and back up the left (owner, Dec 2026); أ shows its hamza.
- ع and غ: number 1 at the top of the small upper half circle on the right, go down to finish it, then from the lower right go left for the big half circle (hand-set `WP` waypoints).
- Trace colour can be changed; arrows can be hidden.
- Practice rows made easier (owner found them too hard): 3 bigger cells per row in 4 rows (full guide with arrows, full guide, faded guide, no guide); a wider allowed band; every touch point is used so quick strokes are not cut short; going far outside undoes only that stroke, not the whole cell; lower coverage thresholds.

- Letter forms (owner's request, Dec 2026): tracing and the practice rows also teach each letter at the start, middle and end of a word, besides alone. The font draws the form with an invisible joiner (ZWJ), so the guide, dots and stroke order come from the same engine; every canvas draws right to left, because off-page canvases ignore the joiner otherwise. Hand-set stroke routes (ع غ ه) apply only to the letter alone; the forms use the automatic order, which a teacher should still check. Owner's rule: in a middle or end form the previous letter always joins from the right, so stroke 1 starts at the right join and follows the shortest way through the letter (to the left join in a middle form); the head comes before the tail (owner's drawings of ـد and ـو): stroke 1 goes up each stick and back (ـد: up, down, then left; ـبـ up the tooth and back) and round each loop anticlockwise, up the right side and leftwards over the top (ـو ـفـ ـمـ), then on to the tail; arrows show only the first time a part is passed. A tooth counts when it reaches well away from the way, however short its guide (the small right tooth of ـب on iPhone, every tooth of ـسـ). A loop that sits on the line with its two ends apart (ـص ـض ـط ـظ) is drawn as the owner drew ـص: along under it to its left end, up and over to the right (clockwise), back along the bottom, then on. Speed (owner, 13 Dec 2026): opening a letter builds its centre line from the letter's own pixels only and keeps it for the session; on a simulated slow phone a letter now opens in about 30 to 55 ms instead of 60 to 120 ms. The app starts in under 0.4 s there. Noorani stage 6 (owner asked for more Noorani resources, 13 Dec 2026): the usual editions end with sukun/shaddah practice, the moon and sun lam, hamzat al-wasl and stopping (waqf); the app adds اللام القمرية, همزة الوصل and الوقف as lessons 15 to 17, each with a short quiz (practice star). Not added: الحروف المقطّعة, المدّ اللازم, noon sakinah (teacher-only, owner's rule). Teacher review needed. File size (owner, 13 Dec 2026): the limit (N2) was raised from 250 KB to 600 KB when the stage-4 stories, daily challenge, review, weekly goal, reminders, parent code, backup and read-aloud from the other branches were merged in (owner: «Merge all and raise the limit to 600»). Numbers 1 to 100 (owner, 13 Dec 2026: «الأعداد بالعربي من 1 إلى 100 بالرسم الإنجليزي والصوت العربي»): written in 1 2 3 digits, said in Arabic in the counting form with a stop at the end (وَاحِدْ، ثَلَاثَهْ); in the games hub with a listening quiz; number words need teacher review. No repeated or overlapping arrows (owner, ـو screenshot, 13 Dec 2026): a loop starts where the way meets it, the way never goes back over itself and returns (spike) or ends by going back (ـع tail), no arrow is drawn on top of another and no number on top of another. ـهـ (owner's video, 13 Dec 2026): from the join to the crossing, the upper loop first, then the lower one, both anticlockwise like every hanging loop, then on to the left. ط and ظ joined (owner's drawing of ـطـ, 13 Dec 2026; replaces the clockwise-loop rule for them): 1 along the line from the join to the left, 2 the bowl from its left end up and over to the right, 3 the stick from the top down (pen lifted), then the dot of ظ. The isolated ط is unchanged. Numbered legs (owner, 13 Dec 2026, "more arrows with numbers"): a stroke is cut where the hand turns back (top of a stick, end of a tooth) and each leg gets the next number (ـل: 1 up, 2 down and round; dots come after); where a stick is gone up and back down, the two ways of arrows run side by side, each on its right-hand side. The hand still does not lift between legs. The example word under a form must show the letter in that very shape (owner, 13 Dec 2026): after ا د ذ ر ز و ة ء the next letter starts afresh, so ق in رَقْم is in its first form, and ح in تُفَّاح is on its own; لا is a ligature and is not used. Added مِلْح and عُشّ to `LEX` for ـح and ـش (teacher review). A tall loop on a neck (ـفـ ـقـ) is drawn anticlockwise (owner's drawing, 13 Dec 2026): up its right side, over to the left, down and on to the left, without going back. The owner's recordings (ـشـ wave over the teeth, ـع head then tail, ـص) show the one rule: the hand keeps moving from the join leftwards and takes every tooth, stick and loop on the way before the tail. The join is the rightmost point on the writing line (a tail further right below it, as in ـع ـج, is not the start), and the way ends at the leftmost point. Dots come after. Forms are optional practice with a small reward (`P.forms`), not a mastery step, so no child is held back.

## Phase 2 round 1 (10 Dec 2026)

- Scope chosen by the owner: feed more mistakes into the existing adaptive review; weekly goal; in-app reminder plus iOS notifications.
  Not chosen this round: spaced repetition, a review strip on the home screen, Noorani noon and lam.
- Build before the teacher review (gate 1); new Arabic strings go to `docs/teacher-review.md`.
- Weekly goal counts **days played** (any activity), week starts **Monday**, target set by the parent (1 to 7, default 4, my default: please confirm), prize 15 coins once a week (my choice: please confirm).
- Stories: the 8-page stories may have up to 60 words; short stories stay at 40 or fewer.
- Delivery: branch and pull request on GitHub; the live prototype is published right away.
- iOS plugins are reached through `Capacitor.Plugins` or, if missing, `Capacitor.registerPlugin(name)` (`capPlug()`); unverified on a device.
- The backup download added in the live page does nothing inside the Claude artifact viewer (no download permission there); it should work in the web app and the iOS app.

## Levels and features

- Level 1 letters, Level 2 reading (القراءة): picture words first, then short stories, Level 3 Noorani Qaida, Games tab.
- Picture words (owner's request, Dec 2026): the reviewed `LEX` words with their pictures come right after the letters as the beginner reading step, in 4 stages (short vowels only, madd, sukun, shadda), each with a look-and-listen list and an 8-word «اقرأ واختر الصورة» game (3 different pictures, stars per stage in `P.pw`). Nothing is locked: the owner chose to keep the stories open too, not gated on finishing the picture words. Abstract words (`PWX`, e.g. لَذِيذ، حَدِيث) are left out because a picture cannot show them.
- Noorani order: madd first (ا و ي and all together), then tanween, shadda, leen, qalqalah. Each chapter: lesson plus 3 games.
- Games: Word Blocks (colour-coded letters that pop), Falling Letters (with a freeze, taps work while frozen), Odd One Out (letters with shadda, tanween, other marks and forms to make it harder). Higher levels were made harder on request.
- Coins are earned everywhere and spent in a shop (avatars, sticker box).
- Up to 3 child profiles per device.
- «🌟 حروف اسمي» (owner left the choice to Claude, Dec 2026, after a look at similar apps: Lamsa, I Read Arabic, arabee, AlifBee personalise by level, none by the child's name; studies suggest a child's own name drives pride and early literacy). Level 1 shows the name's letters and how many are mastered, a build-my-name game, and a certificate (first person, «أتقنتُ كل حروف اسمي», so no gendered wording) with a 20-point reward once. The default name «طفل 1» counts as no name.
- Parent dashboard behind a maths question; profile edit and delete behind the same question.

## Added in Claude Code (7 Dec 2026), for the owner to confirm

- Daily challenge (`dc*`, games hub): 6 rounds a day built only from the existing word list and Odd One Out boards, so it adds no new Arabic words. The rounds are the same all day (seeded by the date). The first finish of the day gives 30 coins and a new sticker; replays that day give no prize. A wrong answer keeps the round and costs nothing.
- Backup and restore (`bk*`, parent dashboard, behind `gate()`): saves every child's progress to a JSON file and restores it after a confirmation. Voice recordings are not included. A file from another app, with broken data, or with any text that could carry markup (< > " ' `) is refused before anything changes.
- Fixed: Odd One Out's wrong-tap shake used an animation name that did not exist, so it never shook.
- New child-facing instruction lines (need the same teacher review as the rest): «تحدّي اليوم», «اختر الكلمة التي تناسب الصورة», «بأيّ حرف تبدأ هذه الكلمة؟», «أحسنت! أكملت تحدّي اليوم».

## Arabic voice and speech (Claude Code, 7 Dec 2026), for the owner to confirm

- Voice: the app picks the best Arabic voice on the device (on-device voices first, so it works offline). The 🔊 sound check lists the Arabic voices and three speeds (slow 0.6, normal 0.8, faster 1.0); the choice is kept on the device for all children.
- Pronunciation: «باء» and «با», «زاي» and «زين», «ألف» and «الف», the bare letter, and phrases such as «حرف الباء» are accepted. A one- or two-letter target must be the whole word, so «باب» does not pass for ب.
- After 3 missed tries, a button «للأهل: نطقها صحيحًا» appears. It opens the parent question; only then is the step marked. Reason: recognisers miss many children's voices, and the rules say never to block a child.
- Listening stops after 8 seconds if the recogniser never answers.
- iOS app: pronunciation is wired to the native plugin @capacitor-community/speech-recognition 6.x. The calls were checked against the plugin's iOS code and the Capacitor 6 iOS bridge (which puts `Capacitor.Plugins.SpeechRecognition` into the page), and the test uses a stand-in. Not yet run on a real iPhone; if it fails there, the step is skipped, never blocked.
- Stories: «اقرأ لي» reads word by word and lights each word. A recording made by a parent is used for a word when there is one.
- Word building: the finished word is shown and spoken with full vowel marks. 83 words take their marks from `LEX`; marks for 10 words (طَاسَة، نَمْل، نَحْل، رِيح، سَلَّة، ثَوْب، دَار، ذِئْب، زِرّ، ظِلّ) were added in Claude Code and need teacher review.
- Sentences (advanced tab) now carry full marks with a pausal last word, as in the stories (for example «الْقَمَرُ جَمِيلْ»). Need teacher review. Recordings made earlier for the unmarked sentences still play and still show as recorded: a recording is matched with or without marks.
- Fixed: «دُب» in `LEX` is now «دُبّ» (bear takes a shadda). Needs teacher confirmation.
- Fixed: Odd One Out could, rarely, build a board with no odd cell (م has no look-alike group and could be picked against itself).

## Safety and accessibility (Claude Code, 8 Dec 2026), for the owner to confirm

- Parent gate: 3 wrong answers lock it for 1 minute, every time (owner, 8 Dec 2026: "1 minute is enough"; the earlier doubling up to 10 minutes is removed). The lock is kept on the device, so reloading or switching child does not clear it. A right answer resets it. A child's guesses at «للأهل: نطقها صحيحًا» count too; the child's own step is never locked (they can keep trying the microphone).
- Note: a child's wrong guesses can lock the gate for 1 minute, which also keeps the parent out for that minute.
- Answers and codes typed in Arabic-Indic digits (٠-٩) are accepted.
- Parent code: optional, 4 digits, set in the dashboard. Once set it replaces the multiplication question. It is stored as a hash on its own key, not in a child's data and not in the backup file.
- Forgotten code: «نسيت الرمز؟» asks a two-digit multiplication (12 to 91 × 12 to 91) instead. Confirmed by the owner, 8 Dec 2026.
- Accessibility: icon-only buttons have spoken names (the top bar includes the numbers), pop-ups are dialogs that take focus and return it, Escape presses the close button, and messages are announced. Larger-text support is not done yet.
- Backup: a child's name may contain a quote (Du'a) and still restores; progress text with markup or quotes is still refused.

## Adaptive review (Claude Code, 8 Dec 2026), for the owner to confirm

- A «مراجعة» card appears in the games hub only when there is something to review. It is optional and needs no microphone or voice.
- What counts as a mistake on a letter: a wrong tile in word building (the letter that was needed), a wrong answer in the daily challenge's first-letter round. A missed pronunciation is not counted (owner, 8 Dec 2026): the app shows and plays the right name and the child tries again. Harakat mistakes are about the vowel, so they do not count.
- Order: letters with the most mistakes first, then mastered letters not seen for longest (up to 4 letters), then up to 2 help words from the stories that have a picture.
- Rounds: «أين حرف «...»؟» with 4 letters to choose from, and picture to word. A right answer lowers that letter's mistakes by 1; a right picture answer counts a help word down by 1.
- It never removes a mastered letter or changes the level steps. The prize is 8 coins and 10 XP, paid once a day (later sessions that day pay nothing), so wrong-then-right taps cannot be farmed.
- The dashboard lists letters with recent mistakes.
- New lines for teacher review: «مراجعة», «أين حرف «...»؟», «تدرّب على ما أخطأت فيه · بلا ميكروفون», «حصلت على جائزة المراجعة اليوم. التدريب مفيد دائمًا!», and the gate lines «أدخل رمز الأهل (٤ أرقام)», «نسيت الرمز؟», «محاولات خاطئة كثيرة. حاول مرة أخرى بعد 1:00».

## Deferred or open (not started)

- Marketing strategy and pricing: deferred by the owner ("let's discuss this later").
- Noorani: noon sakinah rules and Quranic phrases are out of scope (owner: no Quranic text, nothing that needs a teacher's recitation).
- "ة becomes ت in the middle" example (قِطَّتِي) was offered, not built.
- Question to the owner in the report: is a 12-week roadmap with launch last the right timeline?

## Before publishing (owner asked to be reminded)

- Contact the publisher of «الرياض الندية شرح القاعدة النورانية» (صلاح بن محمد حمد) for permission before release, as the book's notice asks.
- Teacher review of the Noorani lessons, the word list and the tanween words.

## Delivery

- Live prototype: Claude artifact "أصدقاء الحروف".
- Installable web app: `harf-friends-pwa/`. TestFlight: `harf-friends-ios/` (needs a Mac, Xcode and an Apple Developer account).
- Shared doc with the full report; a copy is in `docs/requirements-plans-test-report.md`.

## Teacher review pack (Claude Code, 8 Dec 2026)

- `docs/teacher-review.pdf` (printable, 48 pages) and `docs/teacher-review.html` list all the Arabic teaching content, read from the running app:
  30 letters with their accepted spoken forms and example words, 93 word-building words, the 235-word list, 12 sentences,
  19 stories (69 lines and their questions), the harakat syllables, and Level 3 (madd and the four rules with every word the app picks for them).
- Each row has an ID (L01, W001, X001, N01, S01.2, M1.05, TN01 ...) and boxes for right or wrong and a correction.
- Automatic hints flag words with no marks, letters without a mark, and fathatan without alif. The current content has none; a teacher still decides.
- Level 3 has its own sign-off line for a qualified Quran teacher.
- Not in the pack: button and instruction text in the app.

## Content review by Claude, acting as teacher (8 Dec 2026)

- The owner asked Claude to do the teacher review. The findings and all changes are in `docs/content-review-2026-12-08.md`.
- Fixed: four doubled-ya words that were taught as madd (كُرْسِيّ، بُنِّيّ، قَوِيّ، وَرْدِيّ), بالون spelling, two word swaps (تمساح for تين, طائرة for طاسة), four pictures, and five story lines or questions.
- This does not replace the human sign-off: Gate 1 still needs an Arabic teacher, and Level 3 still needs a qualified Quran teacher.
- The owner then asked Claude to apply its recommendations on the six open points ("do"). Applied: full case endings on all sentences and story lines; four pictures fixed; eight hard words replaced by خَطَأ، مَرْفَأ، دَلْو; رَقْص removed. Kept: مَامَا and بَابَا, and no qalqalah on a final shadda (to confirm with the Quran teacher).

## Games audit (Claude Code, 9 Dec 2026)

The owner reported that Odd One Out (اكتشف المختلف) read wrong words, and asked for a deep check of all games. Found and fixed:
- **Letter names were spoken without marks**, in every game and lesson, so a voice could read «ألف» as أَلْف ("thousand"). Every name and word is now read in its marked form (`sayForm()`, `NAMEV`).
- **Recordings ignored marks**, so a parent's recording of «قلم» or «بيت» played for the look-alikes قَلَمٌ، قَلَمُ and بَيَت in the Level 3 listening game. A recording without marks now plays only for the word's own marked form (`canon()`, `clipOf()`). Sentence recordings made before the full endings still play.
- **A lone «بْ» or «بَّ» was spoken alone** (qalqalah and shadda lessons). A voice cannot say that, so it is read after a hamza with fatha (أَبْ، أَبَّ), as the harakat lesson already did.
- **Odd One Out showed letter-and-mark pairs that do not exist in Arabic**: a mark on alif (اَ), a shadda with no vowel, a sukun or shadda on ة, and fathatan without its alif (بً). In the audit, 993 of 6,400 boards had one. Now only real pairs are shown, and fathatan is written with its alif (بًا) except on ة. The daily challenge uses the same boards.
- **ا and و were treated as look-alikes** in the "similar letters" rounds; they are not, and that group is removed.
- **The daily challenge's first-letter round could offer «ئ»**, which is not a letter of the alphabet; only alphabet letters are offered now.
- **The qalqalah look-alike of إِبْرِيق still had qalqalah** (on the final ق). Every qalqalah letter in the look-alike now gets a vowel.
Checked and correct: Word Blocks, Falling Letters, review, all Level 3 word pools, and 80 Odd One Out rounds over 16 levels played through the real buttons.

## Stage 4 stories (Claude Code, 9 Dec 2026), for the owner and a teacher to confirm
The owner asked for a harder story level with more words and better pictures.
- Six new stories, written by Claude and **not yet checked by a teacher**: الطَّائِرَةُ الْوَرَقِيَّةُ، الْجَمَلُ الصَّبُورُ، يَوْمٌ مَاطِرٌ، السُّلَحْفَاةُ وَالْأَرْنَبُ، النَّمْلَةُ النَّشِيطَةُ، قَارِبُ جَدِّي. Each has 8 pages (40 to 90 words), full vowel marks with full case endings, and a drawn scene on every page. They are in the teacher review pack.
- Each stage 4 story ends with three questions; the answers are written words, not pictures. A wrong answer is not marked as a mistake for the child: the button shakes and the child tries again.
- Stars (1 to 3) for every story: one star is lost for any wrong answer, and one more for using help more than twice (help words or showing the marks). The best result is kept and shown on the story card.
- New drawn characters and backgrounds (beach, sea, desert, wind, rain, snow, a room). The camel has one hump (Arabian camel).
- A page slides in when it turns, and dots show the page you are on; reduced motion turns the slide off.

## Story reading speed and accuracy (Claude Code, 10 Dec 2026), for the owner to confirm
The owner found «اقرأ لي» a bit slow.
- «اقرأ لي» used to send every word to the voice on its own, with a pause after each, so pages were slow and the words did not join (for example the alif of «الْ» was said after «فِي» instead of being dropped). It now reads the whole line in one go, as a reader would, and still lights each word as it is said. Where the voice reports word positions they move the light; where it does not, the light follows a timed estimate.
- A recording of the whole line is used if a parent made one; recordings of single words keep the word-by-word reading, with a shorter pause.
- The normal speed is now 0.9 (was 0.8) and the fast speed 1.1 (was 1); slow stays 0.6. A family that had picked normal or fast keeps the same button.

## Language for families outside the Arab world (Claude Code, 14 Dec 2026)
The owner wants the app usable by children in the US and Canada and by parents without strong Arabic, including an English version of «مرحبًا بكم». The owner chose option 1 (language setting) and option 3 (English voice prompts); a parent guide and word meanings (option 2) are not built yet.
- A language setting per device: العربية, عربي + English, English. A new install asks once, with عربي + English preselected; a device that already has children stays Arabic, so current families see no change.
- عربي + English adds a small English line under each Arabic label. English shows buttons, instructions and the parent area in English.
- Lesson content stays Arabic in every mode: letters, syllables, words, sentences and stories are never translated or transliterated on the child's screens.
- In English mode the three spoken challenge questions (what did you hear, which vowel, where is this form) are said by an English device voice; the Arabic sound to judge still follows in Arabic. Every instruction line gets a 🔊 button that reads it in English on tap (no autoplay).
- Parents change it in the dashboard (🌐 Language), behind the parent gate.
- The English wording was written by Claude and is listed for the owner's review in `docs/teacher-review.md`.
- Audit of 21 Dec 2026: lines the app builds from parts, screen-reader labels and placeholders, and the copied parent report are now English in English mode. New English for the Noorani lesson texts (lessons 1, 4, 12, 15, 16) needs teacher review.

## Numbers: «عُدّ معي» no longer cuts long numbers (14 Dec 2026)
The owner found that 99 (تِسْعَةٌ وَتِسْعُونَ) was not said to the end. Counting moved on every 1.5 seconds, so the next number cut off long ones. Each number now waits until the voice has finished, then a short pause; opening another group of ten stops the counting.

## Mariam Enhanced voice on the Mac (14 Dec 2026)
The owner turned on Mariam (Enhanced) for Arabic on the Mac and started a review there. Confirmed by ear and saved for that voice only (Majed is untouched): زَاي → zaay (choice 6), تَاءٌ مَرْبُوطَة → choice 1. وَاو is still wrong with Mariam (tried ✏️ waow) and stays open.
- Second Mariam review (22 ✅): saved بٌ boon, بَا 2, ثٌ 6, جٌ jon, جُو jo, دٍ den, دٌ don, رُو ro, زٌ 6, شَ 6, صٍ 6, صٌ 6, عٌ 6, عٍ 5, قٌ 6, لًا 6, لٌ lun, نٌ 6, هُ 6. Still wrong with Mariam: وَاو, حٍ, حٌ.
- Third Mariam review (28 ✅): words صَغَّرَ 5, فَخَّار 5, صَقْر 2, فُسْتَان 2, بَطَّة 5, بَاب 2. Still wrong: وَاو, حٍ, حٌ, حَارِس.

## Owner's full test report (14 Dec 2026, version 2026-12-14.4)
The owner ran a full crawl (all screens, phone and desktop, light and dark): no script errors. Of its 9 findings the owner chose to apply all the small fixes and, for the Noorani word gaps, only the strong proposed words.
- Daily mission: the same step of the same letter repeated on one day still gives stars, but no mission step and no coin (`reward(xp,pal,nc,key)`, keys in `P.dk`). Other activities are unchanged.
- The parent area locks again as soon as the dashboard is closed (the 10-minute window no longer outlives it).
- «نسيت الرمز؟» now needs two multiplications in a row; 3 wrong answers still lock for 1 minute.
- A new or edited child must have a name.
- Sound check has ✕ at the top; voice buttons use the plain interface font; each pen colour is named for screen readers; messages appear at the bottom while a panel is open.
- Noorani lessons (madd, shadda, leen) only offer letters that have at least one example word, so no letter ends in «لا توجد كلمات». 41 new words fill most gaps (65 empty letter slots → 23, now hidden):
  دَائِرَة عَاصِفَة عَجُوز خُوذَة شُورْبَة طُوب مَحْظُوظ عُود غُورِيلَا حُقُول كُوب نُور زُهُور طَاوُوس مَفَاتِيح حِيتَان زِينَة نَشِيد نَظِيف عِيد صَغِير كِيس تِنِّين طَوِيل سِتَّة نَجَّار بَحَّار جَدّ مُؤَذِّن أَرُزّ خَسّ شَقَّة فَنَّان غَوَّاص تَيْس حَوْض دَوْلَاب رَوْضَة فَوْق قَوْس كَوْكَب.
  Left out: words the voice misread before (تُفَّاح، ذَيْل، فَخّ), and the weak picks (loanwords such as كَامِيرَا، سِيرْك، يُويُو، جِيب; regional or rare words such as صِيصَان، خِيزُرَان، رُضَّع، صَهِيل؛ hard to picture: جُذُور، نُزُول، بَثّ، هَيْكَل; وُضُوء; مُضِيفَة, whose picture is unclear).
- Re-test (version 2026-12-14.6): 8 of 9 fixes confirmed. The new ✕ on Sound check shared its id with the OK button, so OK stopped closing the panel; OK now has its own id (fixed in 2026-12-14.7).

## Plan update and phase 3 work (15 Dec 2026)
The owner asked to check and update the plan and move on. Roadmap statuses are now in `docs/requirements-plans-test-report.md` §4.
- Privacy: the dashboard has «🎤 الميكروفون والخصوصية»: a short note (everything stays on the device; pronunciation practice sends the child's voice to the device's speech service, Apple or Google, which the app does not keep) and a per-child switch to turn listening off. With listening off the speaking step is skipped, as with no microphone.
- Larger text: «🔠 حجم النص» in the dashboard (per device): كبير enlarges the whole page by 15%. Checked at 360, 390 and 430 px; tracing still works.
- Drafts for the owner: `docs/privacy-policy.md` and `docs/kids-category-checklist.md` (need contact details and a public URL before submission).


## 15 Dec 2026: visual style «مرِح وجريء» (version 2026-12-15.2)
The owner found the look basic next to other apps. Three directions were drawn on a design board; the owner chose direction 3, «مرِح وجريء».
- Font: Cairo (weights 600 to 900, SIL Open Font License 1.1, which allows embedding in apps), embedded in the file as two woff2 subsets (Arabic, Latin; about 85 KB as text). No network use. Lesson letters, words and stories keep the Naskh font (Amiri / Noto Naskh / Geeza Pro), because vowel marks read better there.
- Colours: purple #6C4CF5, yellow #FFD23F, pink #E8378A, teal #2EC4A6 on a pale lilac background; a matching dark palette.
- Raised, rounded buttons and tabs (a darker bottom edge that presses down; no movement with reduced motion), pill chips, a yellow progress bar.
- Next: an illustrator brief for the 30 letter-friend characters in this style.

## 15 Dec 2026: رُزّ → أَرُزّ (version 2026-12-15.3)
The owner corrected the shadda word «رُزّ» 🍚 to «أَرُزّ». It still carries shadda on ز.

## 15 Dec 2026: practice rows wait for the whole letter (version 2026-12-15.4)
The owner found a practice cell of أ turning green after only the stem, before the letter was fully traced.
- Cause: each cell built its own path from the small picture, and in a small cell the hamza merged into the stem, so the stem alone passed.
- Now the cells use the same path and arrows as the big pad (scaled), and a cell is accepted only when 90% of the path, every part (the hamza, each dot) and the end of every stroke are traced.
- Also fixed: the ✕ clear button's touch area covered the top of some letters (the dots of ة, the top of ط), so touching there wiped the cell. Now a touch on the letter always draws; the ✕ corner clears only off the letter.
- Also fixed: on a phone, scrolling (the browser bars showing or hiding) redrew the page and wiped the rows. Only a change of width redraws now.

## 15 Dec 2026: stickers card (version 2026-12-15.5)
The owner could not tell what the sticker at the bottom of «أصدقائي» was, or reach it. Stickers now sit in a card at the top: «🎁 ملصقاتي» with a count (e.g. 3/30), the newest sticker shown big, a line on how to win one, and a button for each sticker that shows it big when tapped. The friends grid follows with its own line.

## 15 Dec 2026: no unicorns or rainbows (version 2026-12-15.6)
The owner does not want unicorn or rainbow pictures. Stickers: 🦄 → 🧸 (now the first sticker), 🌈 → ⚽ (the later 🧸 became 🐞). Avatar 🦄 → 🐻. Stickers and avatars already saved on a device are swapped when the app opens.

## 16 Dec 2026: مَوْز on the iPhone voice (version 2026-12-16.2)
The owner's review marked مَوْز ❌: the iPhone voice (Majed) says «mooz», and way 3 did not fix it. Version 16.1 had wrongly saved way 3 for Mariam; that is undone. Now Majed (compact and super-compact) is sent مَاوْز (a long a before the w), to give «mawz». Needs the owner's listening check.
- 16 Dec 2026 (version 2026-12-16.3): مَاوْز made the a too long (owner). Now sent as Latin «mawz», like other Latin spellings that work on Majed (qobaah, laam).

## 17 Dec 2026: tanween change undone (version 2026-12-17.2)
The owner tried version 17.1 (every tanween word spelled with نْ for the voice): "now they are almost all wrong". Undone: syllables say tanween as نْ, whole words go to the voice as written, as before. The original problem (a word in the Noorani tanween lesson read with a stop on sukoon) is to be fixed word by word, for the voice that shows it, once the owner names the words and voice.

## 18 Dec 2026: Majed review fixes (version 2026-12-18.1)
Owner's review on the iPhone (Majed compact, ❌ 7). كُوب، شُورْبَة، غُورِيلَا، دُخَان، قُبَّعَة now use way 6 (English spelling: koob, shoorbah, ghooreelaa, dukhaan, qubbaah), as the long-و syllables that work on this voice. The old spellings qobaah and دوخان were now heard as wrong. مَوْز and خَوْخ (لين) have no working spelling yet: added to the recording list for the teacher.

## 18 Dec 2026: test report v2026-12-18.1 fixes (version 2026-12-18.2)
The report found 0 script errors and 2 small issues; both are fixed, plus one more found while checking:
- With large text the child's name chip was cut («طف…»): it now takes its own row in the header.
- «أصدقائي»: the streak and the rest-day note are two lines, so the English is complete («🔥 3-day streak · ⭐ 60» / «One rest day is allowed…») and the full stop no longer jumps to the start.
- With large text the empty message bubble peeked over the app title: an idle bubble is now hidden.

## 18 Dec 2026: 8 English texts that never showed (version 2026-12-18.3)
Test report v2026-12-18.2 (0 errors) found 8 English entries that could never match: their Arabic keys kept a leading emoji or a final full stop, which the lookup removes first (dashboard text size and microphone headings, the privacy note, the listening switch, the friends line, the sticker hints). Keys fixed; test L08 now fails if any key cannot match.

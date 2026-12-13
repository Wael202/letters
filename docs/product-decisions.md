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
| Short stories are 40 words or fewer and illustrated | `STORIES` |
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
| Majed compact syllables review (13 Dec 2026, owner): English spelling works for madd and kasratan (boo, qee, qin), as written works for dammatan (قٌ). Confirmed items (ب ف ق ك م ن و ي غ) are in `VFIX`. The same trend tried on ت ث ج خ د ذ ر ز س ش and on the tanween of ح ص ض ط ظ ع failed by ear in the second review, and English letters lose ح ص ض ط ظ ع (طُو too, ظِي zee, عِي ee): those syllables stay at the default and need the teacher's recordings (short list in `docs/recording-script.md`, letters ت to ع). Words no option fixes are in `docs/extra.txt` (حَرْف خَوْخ ذَيْل دُخَان added). Third review (sentences): only الْقِطَّةُ تَحْتَ الْكُرْسِيِّ is fixed (as written); the voice makes ط and ص light (قِطَّة sounds «kitta»), so 9 sentences and lines go to `docs/sentences.txt` for recording. | Done |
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

## Tracing (decided by the owner)

- Every practice is required to finish a letter level: trace, 12 rows, word, speaking, and harakat where it applies.
- Dots must be touched; a letter is not marked done before its dots.
- A line drawn outside the letter clears the pad and the child starts again; the owner judged the current tolerance "good enough".
- ه starts at the top and goes round to the right first, then along the bottom and back up the left (owner, Dec 2026); أ shows its hamza.
- ع and غ: number 1 at the top of the small upper half circle on the right, go down to finish it, then from the lower right go left for the big half circle (hand-set `WP` waypoints).
- Trace colour can be changed; arrows can be hidden.
- Practice rows made easier (owner found them too hard): 3 bigger cells per row in 4 rows (full guide with arrows, full guide, faded guide, no guide); a wider allowed band; every touch point is used so quick strokes are not cut short; going far outside undoes only that stroke, not the whole cell; lower coverage thresholds.

- Letter forms (owner's request, Dec 2026): tracing and the practice rows also teach each letter at the start, middle and end of a word, besides alone. The font draws the form with an invisible joiner (ZWJ), so the guide, dots and stroke order come from the same engine; every canvas draws right to left, because off-page canvases ignore the joiner otherwise. Hand-set stroke routes (ع غ ه) apply only to the letter alone; the forms use the automatic order, which a teacher should still check. Owner's rule: in a middle or end form the previous letter always joins from the right, so stroke 1 starts at the right join and follows the shortest way through the letter (to the left join in a middle form); the head comes before the tail (owner's drawings of ـد and ـو): stroke 1 goes up each stick and back (ـد: up, down, then left; ـبـ up the tooth and back) and round each loop anticlockwise, up the right side and leftwards over the top (ـو ـفـ ـمـ), then on to the tail; arrows show only the first time a part is passed. A tooth counts when it reaches well away from the way, however short its guide (the small right tooth of ـب on iPhone, every tooth of ـسـ). A loop that sits on the line with its two ends apart (ـص ـض ـط ـظ) is drawn as the owner drew ـص: along under it to its left end, up and over to the right (clockwise), back along the bottom, then on. Numbered legs (owner, 13 Dec 2026, "more arrows with numbers"): a stroke is cut where the hand turns back (top of a stick, end of a tooth) and each leg gets the next number (ـل: 1 up, 2 down and round; dots come after); where a stick is gone up and back down, the two ways of arrows run side by side, each on its right-hand side. The hand still does not lift between legs. The example word under a form must show the letter in that very shape (owner, 13 Dec 2026): after ا د ذ ر ز و ة ء the next letter starts afresh, so ق in رَقْم is in its first form, and ح in تُفَّاح is on its own; لا is a ligature and is not used. Added مِلْح and عُشّ to `LEX` for ـح and ـش (teacher review). A tall loop on a neck (ـفـ ـقـ) is drawn anticlockwise (owner's drawing, 13 Dec 2026): up its right side, over to the left, down and on to the left, without going back. The owner's recordings (ـشـ wave over the teeth, ـع head then tail, ـص) show the one rule: the hand keeps moving from the join leftwards and takes every tooth, stick and loop on the way before the tail. The join is the rightmost point on the writing line (a tail further right below it, as in ـع ـج, is not the start), and the way ends at the leftmost point. Dots come after. Forms are optional practice with a small reward (`P.forms`), not a mastery step, so no child is held back.

## Levels and features

- Level 1 letters, Level 2 reading (القراءة): picture words first, then short stories, Level 3 Noorani Qaida, Games tab.
- Picture words (owner's request, Dec 2026): the reviewed `LEX` words with their pictures come right after the letters as the beginner reading step, in 4 stages (short vowels only, madd, sukun, shadda), each with a look-and-listen list and an 8-word «اقرأ واختر الصورة» game (3 different pictures, stars per stage in `P.pw`). Nothing is locked: the owner chose to keep the stories open too, not gated on finishing the picture words. Abstract words (`PWX`, e.g. لَذِيذ، حَدِيث) are left out because a picture cannot show them.
- Noorani order: madd first (ا و ي and all together), then tanween, shadda, leen, qalqalah. Each chapter: lesson plus 3 games.
- Games: Word Blocks (colour-coded letters that pop), Falling Letters (with a freeze, taps work while frozen), Odd One Out (letters with shadda, tanween, other marks and forms to make it harder). Higher levels were made harder on request.
- Coins are earned everywhere and spent in a shop (avatars, sticker box).
- Up to 3 child profiles per device.
- «🌟 حروف اسمي» (owner left the choice to Claude, Dec 2026, after a look at similar apps: Lamsa, I Read Arabic, arabee, AlifBee personalise by level, none by the child's name; studies suggest a child's own name drives pride and early literacy). Level 1 shows the name's letters and how many are mastered, a build-my-name game, and a certificate (first person, «أتقنتُ كل حروف اسمي», so no gendered wording) with a 20-point reward once. The default name «طفل 1» counts as no name.
- Parent dashboard behind a maths question; profile edit and delete behind the same question.

## Deferred or open (not started)

- Marketing strategy and pricing: deferred by the owner ("let's discuss this later").
- Daily challenge game.
- Noorani: noon sakinah rules and Quranic phrases are out of scope (owner: no Quranic text, nothing that needs a teacher's recitation).
- Native speech-recognition plugin for the iOS app.
- "ة becomes ت in the middle" example (قِطَّتِي) was offered, not built.
- Question to the owner in the report: is a 12-week roadmap with launch last the right timeline?

## Before publishing (owner asked to be reminded)

- Contact the publisher of «الرياض الندية شرح القاعدة النورانية» (صلاح بن محمد حمد) for permission before release, as the book's notice asks.
- Teacher review of the Noorani lessons, the word list and the tanween words.

## Delivery

- Live prototype: Claude artifact "أصدقاء الحروف".
- Installable web app: `harf-friends-pwa/`. TestFlight: `harf-friends-ios/` (needs a Mac, Xcode and an Apple Developer account).
- Shared doc with the full report; a copy is in `docs/requirements-plans-test-report.md`.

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
| The sort-game button says «لا يوجد مدّ», not «ما فيه مد» | Noorani games |
| The paid hint button is called «مساعدة», not «تلميح» | game hubs |

## Tracing (decided by the owner)

- Every practice is required to finish a letter level: trace, 12 rows, word, speaking, and harakat where it applies.
- Dots must be touched; a letter is not marked done before its dots.
- A line drawn outside the letter clears the pad and the child starts again; the owner judged the current tolerance "good enough".
- ه starts at the top and circles to the left; أ shows its hamza.
- ع and غ: number 1 at the top of the small upper half circle on the right, go down to finish it, then from the lower right go left for the big half circle (hand-set `WP` waypoints).
- Trace colour can be changed; arrows can be hidden.

## Levels and features

- Level 1 letters, Level 2 short stories, Level 3 Noorani Qaida, Games tab.
- Noorani order: madd first (ا و ي and all together), then tanween, shadda, leen, qalqalah. Each chapter: lesson plus 3 games.
- Games: Word Blocks (colour-coded letters that pop), Falling Letters (with a freeze, taps work while frozen), Odd One Out (letters with shadda, tanween, other marks and forms to make it harder). Higher levels were made harder on request.
- Coins are earned everywhere and spent in a shop (avatars, sticker box).
- Up to 3 child profiles per device.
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
- Noorani: noon sakinah rules, lam shamsiyya and qamariyya, short Quranic phrases (need a qualified reviewer).
- "ة becomes ت in the middle" example (قِطَّتِي) was offered, not built.
- Question to the owner in the report: is a 12-week roadmap with launch last the right timeline?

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

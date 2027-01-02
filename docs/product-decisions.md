# Product decisions and open items

The owner's decisions made while building the prototype, so future work keeps them. Newest first within each area.

## Launch (decided by the owner, 19 Dec 2026)

- The app is free: no price, no free trial, no in-app purchases (coins stay a game currency only).
- Platforms: iOS, Android and the web. Android is new: today's builds are the web app and iOS.
- Pilot: shared with 3 families before the first release.
- Timeline: first release in 3 to 5 weeks (by late January 2027), replacing the proposed 12-week roadmap.
- No brain-break offer 15 minutes into a session; breaks open only after the daily goal.
- App voice (19 Dec 2026): the owner chose a generated voice first, teacher recordings later. Files are made once
  before release and shipped in the app; the app stays offline. The owner approved Google; the files are made with the Gemini speech model (`docs/voice-plan.md`).
- Voice recording (the 🎙️ «صوتي» sheet) is hidden for the first release because it could not be tested on the web;
  the code stays behind `REC_ON=false` and returns in a later release (I20). Saved clips are not played while it is off.
- Spoken colour and shape names in the brain breaks: yes, added to the roadmap (I19); the Arabic names need teacher review.

- Web hosting: Vercel (owner, 19 Dec 2026). The privacy policy is published in Arabic and English at `/privacy`
  next to the web app. The Arabic policy is for parents and does not carry full vowel marks (the rule is for children's content).
  No analytics or toolbar at the host; strict security headers in `vercel.json` (`docs/hosting-plan.md`).

## Content rules (decided by the owner)

| Decision | Where in the code |
| --- | --- |
| Each letter shows 6 reading words: 2 with the letter at the start, 2 in the middle, 2 at the end | `rwFor()`, `LEX` |
| Madd letters are not letter examples: نار، باب، عصا، دنيا were removed from Alif; madd و and ي are excluded the same way | `rawL()`, `isCh()` |
| Alif examples use a written hamza (أ إ آ); بِئْر and سُؤَال are hamza middle words | `isCh()`, `LEX` |
| حَظّ removed from the letter ح | `LEX` |
| ة is end-only: it shows 2 end words; the middle section shows ة becoming ت (قِطَّتِي) | `wrDraw()` |
| Fathatan is written with a final alif (بًا), except on ة (قِطَّةً) | `RULES.tn` |
| Short stories are 40 words or fewer and illustrated; stage 4 «قصص أطول» allows up to 60 words (owner, 2 Jan 2027) | `STORIES` |
| The sort-game button says «لا يوجد مدّ», not «ما فيه مد» | Noorani games |
| The paid hint button is called «مساعدة», not «تلميح» | game hubs |

## Tracing (decided by the owner)

- Letter level (changed 19 Dec 2026): tracing the big letter is required, plus half of the other steps (rows, word, speaking, and harakat
  where it applies), rounded up: 2 of 3, or 2 of 4. Before, every step was required. `lvMet()`
- Dots must be touched; a letter is not marked done before its dots.
- A line drawn outside the letter clears the pad and the child starts again; the owner judged the current tolerance "good enough".
- ه (changed 19 Dec 2026): starts at the top, goes down the right side, along the bottom to the left, then up the left side back to the top
  (hand-set `WP` waypoints). Before, it circled to the left first. أ shows its hamza.
- Confirmed again on 19 Dec 2026: dots must be touched; a line outside the letter clears the pad (tolerance stays); ع and غ start at
  the top of the small upper half circle; trace colour can be changed and arrows hidden.
- ع and غ: number 1 at the top of the small upper half circle on the right, go down to finish it, then from the lower right go left for the big half circle (hand-set `WP` waypoints).
- Trace colour can be changed; arrows can be hidden.
- Practice rows, blank row (30 Dec 2026, from the owner's screen recording, "this is very hard"): the third row has no guide, so it
  no longer wipes the cell when the finger leaves the hidden letter. The child's writing is moved and resized onto the letter and judged
  on its shape (`free()`). The bold and faint rows, and the big letter, keep the wipe and their tolerance.

## Levels and features

- Level 1 letters, Level 2 short stories, Level 3 Noorani Qaida, Games tab.
- Noorani order: madd first (ا و ي and all together), then tanween, shadda, leen, qalqalah. Each chapter: lesson plus 3 games.
- Games: Word Blocks (colour-coded letters that pop), Falling Letters (with a freeze, taps work while frozen), Odd One Out (letters with shadda, tanween, other marks and forms to make it harder). Higher levels were made harder on request.
- Coins are earned everywhere and spent in a shop (avatars, sticker box).
- No unicorns or rainbows (21 Dec 2026): stickers 🦄 and 🌈 became princess 👸 and boy superhero 🦸‍♂️, the 🦄 avatar became a camel 🐪,
  and the rainbow pen became a gold pen (ذَهَبِيٌّ, for teacher review). Saved stickers, avatars and pen move to the replacements.
- Progress backup (19 Dec 2026): in the parent dashboard; one file for all children; restore replaces everything after a confirmation;
  voice recordings are not included. Files with `<`, `>` or unexpected fields are refused.
- Parent PIN (19 Dec 2026): optional 4-digit PIN set in the dashboard replaces the sum; 3 wrong answers lock the gate for 1 minute;
  "forgot PIN" asks a two-digit multiplication and removes the PIN. The PIN is stored hashed, which keeps it from a child's eyes, not from an attacker.
- Weekly goal (19 Dec 2026, for the owner to confirm): days with the daily mission done in the last 7; default 4, parent sets 3 to 7;
  15 coins once in any 7 days. Reminder: a calendar file with a daily alarm at a time the parent picks (default 17:00); the app
  itself sends no notifications because it has no server.
- Accessibility (19 Dec 2026): spoken labels, dialog and live-region semantics, a focus outline, and two device settings in the
  dashboard: «خط أكبر» (larger text, drawing areas unchanged) and «حركة أقل» (no animations or confetti).
- Privacy (19 Dec 2026): drafts in `docs/privacy-policy.md` and `docs/kids-category-checklist.md`, with an Arabic summary in the dashboard.
  They say plainly that browser speech recognition may send audio to Apple or Google. Needs a lawyer and a hosted address.
- Daily challenge: 5 Odd One Out boards a day, the same all day for a child, one level above their Odd One Out level,
  20 coins and a 🏅 medal once a day (`dcStart()`). Confirmed by the owner on 19 Dec 2026.
- Up to 3 child profiles per device.
- «🌟 حروف اسمي» (learn my name; first built on 12 Dec 2026 in PR 4 but never merged; the owner asked for it again on 26 Dec 2026). It sits at the top of the «كل الحروف» screen in Level 1: the name's letters and how many are mastered, a build-my-name game, and a certificate (first person «أتقنتُ كل حروف اسمي», so no gendered wording) with a 20-point reward once. The default name «طفل 1» counts as no name; a name in Latin letters asks the parent to write it in Arabic. The new Arabic lines (حروف اسمي، اسمع اسمي، ركّب اسمي، شهادة إتقان and the instructions) need teacher review. The name itself is read by the device voice, since it has no recording. Update 28 Dec 2026 (owner: the child writes their name, the letters relate to different words, and the voice reads it): the child writes the name in the activity with letter tiles (kept per child as `P.nmName`; the profile name and its parent question are unchanged); each name letter opens a card with its name and up to three example words from the lexicon (recorded voice); «تهجَّ اسمي» reads each letter's name and then the name. The card is also on every letter page. A long alif in a name (سارة) is linked to the letter أ and its words; a teacher should check that this is acceptable. New lines for teacher review: اكتب اسمك وتعلّم حروفه، اسمك أول كلمة لك! اكتبه بالحروف، هذا اسمي، كلمات بهذا الحرف، ارسم الحرف، تهجَّ اسمي، اكتب من جديد.
- Parent dashboard behind a maths question; profile edit and delete behind the same question.
- After the daily goal the child chooses: keep learning, brain break («استراحة ذكية») or rest. The owner chose the suggested defaults (18 Dec 2026):
  all six games are built (shape memory, switch the rule, what comes next, wait then tap, shadow match, bubble breath); 2 coins per finished break; at most 2 breaks a day;
  no 15-minute mid-session offer (confirmed by the owner on 19 Dec 2026); spoken colour and shape names are on the roadmap (I19). Plan: `docs/brain-break-plan.md`.
- New Arabic labels for this feature (أُكْمِلُ التَّعَلُّمَ، اِسْتِرَاحَةٌ ذَكِيَّةٌ، أَرْتَاحُ، نَرَاكَ غَدًا، خُذْ نَفَسًا، أَخْرِجِ الهَوَاءَ and the game names) need teacher review.
- Privacy policy label (20 Dec 2026): the owner removed "(draft)" from both versions, so `/privacy` shows no draft banner.
  A lawyer review is still advised. Contact (owner, 20 Dec 2026): Wael, wael@elaayn.com, in both policies and in «عن التطبيق».

## Arrangement: no repetition (owner, 26 Dec 2026)

Testers said the app needs organisation and better presentation; the owner said the arrangement itself, and chose to
remove the repetition first. Done: Trace no longer shows the step circles or the «حَرْفٌ كَبِيرٌ / صُفُوفُ التَّدْرِيبِ» switch
(both are cards on the letter page); Advanced keeps «أشكال» and «جمل» only, follows the chosen letter and has no letter grid of its own;
its «مدود» and «تنوين» ladders were removed because Noorani teaches madd and tanween; the Shop left the ☰ menu (it stays in Games and on the coin chip).
Still proposals, not built: one letter order on every screen, activities full screen without the bottom bar, the letter page as a numbered
path, stories in three stage tabs, Noorani in two groups, games and rewards apart, and the mission as a ring in the top bar.
Advanced practises the open letter (owner, 1 Jan 2027, «التدريب لحرف ظ ليش عرض ه؟ والجمل بعيده عن الحرف»): the «أين يقع هذا الشكل؟»
challenge asks only the open letter's shapes, and «جمل» offers only sentences with that letter as a consonant, never the same one twice in a row.
20 short sentences were added so every letter has at least two (ث خ ز ص ض ظ ع غ had none); they and their 20 voice files need teacher review.

## Advanced stories (owner, 2 Jan 2027, «I think it's time to add more advanced stories»)

A fourth stage, «المرحلة ٤ · قصص أطول», lists 6 new stories after the 19 short ones: الجمل الصبور، يوم ممطر، النملة وأصدقاؤها،
في السوق، البذرة الصغيرة، الطائرة الورقية. Each has 7 or 8 pages (42 to 47 words), is shown without vowel marks like stage 3
(a tap still reads a word, a second tap shows its marks), and ends with three picture questions instead of one; the
first reading gives 20 points instead of 15. Stages 1 to 3 keep the 40-word limit; stage 4 may reach 60 words (the owner chose
this on 2 Jan 2027). Written by Claude: the stories, questions and 237 new voice files need teacher review.

## Storybook story pictures (owner, 2 Jan 2027, «I still feel unsatisfied with the visuals … the pictures in the stories made of emojis»)

Three drawn directions were shown on the camel story; the owner chose «B · Storybook» and asked to convert all. Every page of all
25 stories now has a drawn scene (warm outlined shapes, a light paper grain, gentle motion that stops with reduced motion); the
story list shows the first scene as a thumbnail and the question answers are drawn pictures instead of emoji. The pictures are
SVG drawn in code (`PIECES`, `BG`, `SC`, `scene()`, `qpic()`), so the app stays offline and small. The quiz answers and their
meaning did not change. AI-painted pictures were offered and not chosen.

## Interface language (owner, 14 Dec 2026; brought to the released app 21 Dec 2026)
The owner wants the app usable by children in the US and Canada and by parents without strong Arabic. Built first on PR 4; on 21 Dec 2026 the owner chose to bring only the English mode to main, not the rest of PR 4.
- A language setting per device: العربية, عربي + English, English. A new install asks once, with عربي + English preselected.
- Default (owner, 22 Dec 2026): عربي + English is the default version. A device with no saved choice, including one that already has children, shows Arabic with English; a choice the parent saved is kept.
- Size (owner, 22 Dec 2026): in عربي + English, the English line is the same size as the Arabic line above it (it was 72%; the bottom bar showed it larger).
- English mode translates buttons, instructions, parent pages, screen-reader labels and the copied report. Letters, words, story titles and lesson content stay Arabic in every mode.
- Spoken prompts stay in the app's Arabic voice; a 🔊 next to an instruction reads it in English with the device voice on tap.
- Parents change it in parent settings (⚙️), behind the parent gate.
- The English was written by Claude and needs the owner's review; the Noorani rule texts need a teacher's review.

## Deferred or open (not started)

- Marketing strategy: still deferred by the owner. Pricing is decided: free (see Launch).
- Adaptive review: built on 19 Dec 2026; the owner confirmed these choices the same day. Mistakes in building, speaking and Odd One Out (not tracing) bring a letter back
  today; mastered letters return after 1, 3, 7, 14 and 30 days; a review shows up to 5 items (letters first, then story help words),
  each gives 3 XP and 1 coin, and a finished review counts as one daily activity (`rvStart()`).
- Noorani: the four noon sakinah rules (idhar, idgham, iqlab, ikhfa) and short Quranic phrases (need a qualified reviewer).
  Built on 19 Dec 2026 without asking, for the owner to check: two new chapters, «اللام الشمسية» (sun and moon lam, 17 + 18 words)
  and «النون الساكنة» (spotting نْ in 11 words; the lesson only names the four rules and says they are learned with the teacher).
  All three word lists (`LMS`, `LMQ`, `NSW`) and the rule texts need teacher review before release.
- Native speech-recognition plugin for the iOS app.
- "ة becomes ت in the middle" (built 19 Dec 2026 at the owner's request): in the word-reading screen for ة, the middle section
  shows قِطَّةٌ ← قِطَّتِي, كُرَةٌ ← كُرَتِي, سَمَكَةٌ ← سَمَكَتِي with a listen button (`wrTaa()`). Not scored. Needs teacher review.

- UX quick wins (owner, 20 Dec 2026, from `docs/ux-review.md`): a ☰ menu holds the settings; the child's screens keep
  only the activity. The new vowelled labels and menu labels need teacher review.
- No microphone in the first release (owner, 20 Dec 2026): every 🎤 button and the «انطق» step are gone, along with the
  earlier-removed recording. The code stays behind `MIC_ON=false` for a later release. A letter level now needs the trace
  plus half of the other steps: 1 of صفوف and كلمة, or 2 of 3 with حركات. Privacy texts say the app does not use the microphone.
- Spoken forms (20 Dec 2026, after the teacher's voice review): words and sentences shown without vowel marks in the letter
  levels and the sentence builder are spoken from a fully marked form (`VSAY`). Their display is unchanged for now: showing
  the marks too is an owner decision. The 104 marked forms need teacher review.
- Sukun example words on the letter page (owner, 28 Dec 2026, «قراها صوت مختلف»): نَمْر 🐯 had no voice file, so the device
  voice read it, and the tiger is نَمِر, which has no sukun. It is replaced by شَمْس ☀️ (كَلْب، شَمْس، تَمْر). The sukun and
  shadda example words are now in the voice list, and check V01 taps them, so a word without a file fails the tests.

## Delivery

- Live prototype: Claude artifact "أصدقاء الحروف".
- Installable web app: `harf-friends-pwa/`. TestFlight: `harf-friends-ios/` (needs a Mac, Xcode and an Apple Developer account).
- Shared doc with the full report; a copy is in `docs/requirements-plans-test-report.md`.

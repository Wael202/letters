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

## Levels and features

- Level 1 letters, Level 2 short stories, Level 3 Noorani Qaida, Games tab.
- Noorani order: madd first (ا و ي and all together), then tanween, shadda, leen, qalqalah. Each chapter: lesson plus 3 games.
- Games: Word Blocks (colour-coded letters that pop), Falling Letters (with a freeze, taps work while frozen), Odd One Out (letters with shadda, tanween, other marks and forms to make it harder). Higher levels were made harder on request.
- Coins are earned everywhere and spent in a shop (avatars, sticker box).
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
- Parent dashboard behind a maths question; profile edit and delete behind the same question.
- After the daily goal the child chooses: keep learning, brain break («استراحة ذكية») or rest. The owner chose the suggested defaults (18 Dec 2026):
  all six games are built (shape memory, switch the rule, what comes next, wait then tap, shadow match, bubble breath); 2 coins per finished break; at most 2 breaks a day;
  no 15-minute mid-session offer for now; no spoken colour or shape names yet. Plan: `docs/brain-break-plan.md`.
- New Arabic labels for this feature (أُكْمِلُ التَّعَلُّمَ، اِسْتِرَاحَةٌ ذَكِيَّةٌ، أَرْتَاحُ، نَرَاكَ غَدًا، خُذْ نَفَسًا، أَخْرِجِ الهَوَاءَ and the game names) need teacher review.

## Deferred or open (not started)

- Marketing strategy and pricing: deferred by the owner ("let's discuss this later").
- Adaptive review: built on 19 Dec 2026; the owner confirmed these choices the same day. Mistakes in building, speaking and Odd One Out (not tracing) bring a letter back
  today; mastered letters return after 1, 3, 7, 14 and 30 days; a review shows up to 5 items (letters first, then story help words),
  each gives 3 XP and 1 coin, and a finished review counts as one daily activity (`rvStart()`).
- Noorani: the four noon sakinah rules (idhar, idgham, iqlab, ikhfa) and short Quranic phrases (need a qualified reviewer).
  Built on 19 Dec 2026 without asking, for the owner to check: two new chapters, «اللام الشمسية» (sun and moon lam, 17 + 18 words)
  and «النون الساكنة» (spotting نْ in 11 words; the lesson only names the four rules and says they are learned with the teacher).
  All three word lists (`LMS`, `LMQ`, `NSW`) and the rule texts need teacher review before release.
- Native speech-recognition plugin for the iOS app.
- "ة becomes ت in the middle" example (قِطَّتِي) was offered, not built.
- Question to the owner in the report: is a 12-week roadmap with launch last the right timeline?

## Delivery

- Live prototype: Claude artifact "أصدقاء الحروف".
- Installable web app: `harf-friends-pwa/`. TestFlight: `harf-friends-ios/` (needs a Mac, Xcode and an Apple Developer account).
- Shared doc with the full report; a copy is in `docs/requirements-plans-test-report.md`.

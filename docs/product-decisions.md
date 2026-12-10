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
| The practice-rows step and tab are called «تدريب نسخ», not «صفوف» | letter steps, mode tab, dashboard |

## Tracing (decided by the owner)

- Every practice is required to finish a letter level: trace, 12 rows, word, speaking, and harakat where it applies.
- Dots must be touched; a letter is not marked done before its dots.
- A line drawn outside the letter clears the pad and the child starts again; the owner judged the current tolerance "good enough".
- ه starts at the top and circles to the left; أ shows its hamza.
- ع and غ: number 1 at the top of the small upper half circle on the right, go down to finish it, then from the lower right go left for the big half circle (hand-set `WP` waypoints).
- Trace colour can be changed; arrows can be hidden.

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

- Level 1 letters, Level 2 short stories, Level 3 Noorani Qaida, Games tab.
- Noorani order: madd first (ا و ي and all together), then tanween, shadda, leen, qalqalah. Each chapter: lesson plus 3 games.
- Games: Word Blocks (colour-coded letters that pop), Falling Letters (with a freeze, taps work while frozen), Odd One Out (letters with shadda, tanween, other marks and forms to make it harder). Higher levels were made harder on request.
- Coins are earned everywhere and spent in a shop (avatars, sticker box).
- Up to 3 child profiles per device.
- Parent dashboard behind a maths question; profile edit and delete behind the same question.

## Deferred or open (not started)

- Marketing strategy and pricing: deferred by the owner ("let's discuss this later").
- Noorani: noon sakinah rules, lam shamsiyya and qamariyya, short Quranic phrases (need a qualified reviewer).
- Native speech-recognition plugin: the page already calls it (`capSR()`), but `@capacitor-community/speech-recognition` is not yet in `harf-friends-ios/package.json`.
- "ة becomes ت in the middle" example (قِطَّتِي) was offered, not built.
- Question to the owner in the report: is a 12-week roadmap with launch last the right timeline?

## Delivery

- Live prototype: Claude artifact "أصدقاء الحروف".
- Installable web app: `harf-friends-pwa/`. TestFlight: `harf-friends-ios/` (needs a Mac, Xcode and an Apple Developer account).
- Shared doc with the full report; a copy is in `docs/requirements-plans-test-report.md`.

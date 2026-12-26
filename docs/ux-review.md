# UI/UX review and recommendations (20 Dec 2026)

Review of the release-1.0 build at phone widths 360, 390 and 430 px: a screenshot tour of every screen, plus checks for
tap targets, text size, contrast and overflow. The Fable advisor could not run (the account has no Fable credits), so the
review was done in this session. Nothing is changed in the app yet: these are recommendations for the owner.

## What the test found

| Finding | Measured | Why it matters |
| --- | --- | --- |
| The core activity is below the fold | the tracing canvas starts at y = 1036 px; phones show 640 to 844 px | a child opens the app and sees buttons, not the letter to trace |
| Too many controls on the first screen | 56 buttons in the first 844 px; the full home page has about 256 | young children cannot choose among 56 targets; parents see clutter |
| Settings sit on the child's screen | pen colour (6 swatches), hide arrows, letter order, sound check, the stories letter lock | a child changes them by accident; they take a third of the screen |
| Two rows of tabs | 4 level tabs + 5 sub-tabs, then a third row (big letter / practice rows) and on Advanced a fourth | three levels of navigation for a 5-year-old |
| The 30-letter grid repeats on 4 sub-tabs | about 290 px each time | it pushes every activity down |
| Adult text on the child's screen | «✍️ ارسم مطلوب، ثم 1 من الباقي», «📖 الترتيب: مسار القراءة — اضغط للأبجدي» | pre-readers cannot read it; it is rule text for parents |
| Child labels have no vowel marks | ارسم، ركّب، حركات، متقدم، اقرأ | breaks the project rule for children's Arabic |
| Mixed tab labels | «١ · الحروف»… but «🎮 ألعاب» | inconsistent; the numbers mean nothing to a child |
| Contrast | selected tab white on purple 4.4:1 (needs 4.5) | small fix |
| Parent dashboard | one 1,570 px scroll; 14-day day labels 10 px; child picker 40 px tall; letter grid cells 41 px | hard to scan; below the 13 px and 44 px minimums |
| Empty states | the 14-day chart is a blank strip on day one | looks broken |

Good already: no sideways scroll at 360 px; every child-screen target is at least 44 px; reduced-motion and larger-text
settings exist; the parental gate works; the games hub cards are clear, colourful and one tap each.

## Recommended structure

### Top bar (56 px, fixed)

`☰` on the right (the start side in RTL) · the child's avatar and name · one combined chip `🪙 0 · 🔥 0`.
The friends count, the sound check and the title subtitle move into the menu.

### Bottom tab bar (fixed, thumb reach), replaces the two rows of tabs

`✍️ الْحُرُوفُ` · `📖 الْقِصَصُ` · `🎵 النُّورَانِيَّةُ` · `🎮 الْأَلْعَابُ`, with an icon above a short label, one selected colour,
and the spoken name on tap (pre-readers).

### Letters: a "letter page" flow instead of grid + sub-tabs

1. **Choose a letter**: the 30-letter grid alone, with a star or friend on mastered letters and a ring on the next one.
2. **Letter page**: the big letter, its sound (🔊), and four large activity cards: `اُرْسُمْ` (trace) · `رَكِّبْ` (build) ·
   `حَرَكَاتٌ` (harakat, only where it applies) · `اِقْرَأْ` (read words), each with ✓ when done, plus 3 progress dots
   for the level rule (trace + half the rest), with no rule text.
3. **Activity screen**: full screen, a back arrow, and a one-row letter strip at the top to move to the next letter.
   The tracing canvas then starts at about 150 px instead of 1036 px.
4. **متقدم** (letter shapes, madd, tanween, sentences) moves to the Noorani tab as «مُرَاجَعَةٌ وَتَحَدٍّ», or stays as a fifth card.

### ☰ menu (drawer)

For the child (no gate):

| Item | Contents |
| --- | --- |
| `👤 مَنْ يَلْعَبُ؟` | switch child (adding or editing a child stays behind the gate) |
| `🐾 أَصْدِقَائِي` | collected friends (x / 30) |
| `🛍️ الْمَتْجَرُ` | shop and surprise box |
| `🖍️ أَلْوَانُ الْقَلَمِ` | the 6 pen colours (the rainbow pen became gold, 21 Dec 2026) |
| `🔊 فَحْصُ الصَّوْتِ` | sound check |

For parents (one gate when the section opens, then 10 minutes free, as today):

| Item | Contents |
| --- | --- |
| 📊 التقدم والتقرير | stats, 14-day chart, letter grid, share report |
| 👶 الأطفال | add, edit, delete profiles |
| 🎯 هدف الأسبوع والتذكير | weekly goal, calendar reminder |
| ✍️ إعدادات الكتابة | arrows on or off, letter order (reading path or abjad) |
| 📖 القصص | letter lock for stories |
| 🧩 الاستراحة الذكية | on or off, game levels |
| ♿ سهولة الاستخدام | larger text, less motion |
| 🔐 رمز الأهل | set, change, remove PIN |
| 💾 نسخة احتياطية | save, restore |
| 🔒 الخصوصية | privacy summary and policy |
| ℹ️ عن التطبيق | version, voice credits, help, contact |

The parent dashboard then becomes these short pages instead of one long scroll.

## Best practice for young children applied here

- One main action per screen; the activity, not navigation, fills the first screen.
- Icons with spoken names, not text, for pre-readers; text labels fully vowelled.
- Targets at least 60 px for the child's main actions (44 px is the minimum, for adults); keep 8 px gaps.
- Settings and anything that changes data or leaves the app behind a parental gate (Apple Kids category rule).
- Rewards after the task, not competing with it at the top: one coin and streak chip; celebrations stay as they are.
- No hidden gestures; a visible back arrow on every full-screen activity; confirm before leaving a half-finished trace.
- Consistent navigation in the same place on every screen (the bottom bar).
- Friendly empty states («اِبْدَأْ أَوَّلَ حَرْفٍ الْيَوْمَ!») instead of blank charts.

## Done: quick wins (20 Dec 2026)

Built and checked (H05, 132 of 132 checks pass): the ☰ menu (child items open directly; the dashboard and the new
«إعدادات الكتابة والقصص» page pass the gate); pen colours, arrows, letter order, sound check, the friends counter and the
stories letter lock left the child's screens; progress dots replace the rule line; one-row letter strips on trace,
build and harakat; vowelled child labels and icon level tabs; selected-tab contrast 5.9:1; dashboard labels 13 px and
44 px targets; an empty state for the 14-day chart. The tracing area now starts at 647 px instead of 1,036 px (its
top shows on the first screen), and the first screen has 49 buttons instead of 56. The bottom bar and the letter page
(below) are what bring the whole canvas up and the count down to about 20.

## Done: bottom bar and release-test fixes (20 Dec 2026)

The four sections moved to a bottom bar fixed at the foot of the screen (icons with vowelled labels, 58 px tall,
selected section in the dark purple, `aria-current` for screen readers). The counters moved into the top bar beside ☰,
and the level steps became labelled circles with a count, so the tracing area starts at 519 px at 360, 390 and 430 px
wide, with no sideways scroll. Checked by H06.

The earlier release test (report of 20 Dec 2026, on an older public build) raised five points that still applied:
repeating a finished step farmed the daily mission and coins (now stars only, H07); the parent area stayed open for
10 minutes after closing it (now it locks again on close, E04); madd lesson examples did not match the chosen letter
(now only words where that letter carries the madd, otherwise a short note, H09); pen colour buttons had no names (now
named, H08); and there was no version number (1.0.0 in the menu, the dashboard and the backup, H08). Its other points
(English support, numbers game, stickers page) belonged to a different build and do not apply.

## Done: letter page (20 Dec 2026)

The Letters section now opens on a letter page: the big letter (tap to hear it), previous and next arrows, «كُلُّ الْحُرُوفِ»
for the 30-letter grid (60 px cells, a star on mastered letters, a ring on the next one), a star count for the level rule,
and large cards (96 px): اُرْسُمْ، صُفُوفٌ، رَكِّبْ، حَرَكَاتٌ (where it applies), اِقْرَأْ، مُتَقَدِّمٌ, each ticked when done. A card
opens the activity with a back button «↩ letter»; the sub-tab row is gone. The first screen has 18 buttons instead of
49 (56 before the review). Checked by H10. New labels «اِخْتَرْ حَرْفًا» and «كُلُّ الْحُرُوفِ» need teacher review.

## Done: remaining items (20 Dec 2026)

One coins-and-streak chip; 60 px letter strip and step circles; a question before leaving a half-drawn letter
(«لَمْ تُكْمِلِ الرَّسْمَ بَعْدُ. هَلْ تَخْرُجُ؟»); the bottom-bar sections and letter-page cards say their names (10 new voice
files); the parent area split into pages (progress, goal, settings, backup) with each, plus the privacy summary, as its
own ☰ item behind the gate; «عن التطبيق» with version, voice, help and contact. Checked by H11 and H12. New Arabic
labels and the 10 voice files need teacher review. Only the pilot test with the 3 families is left, and it is the owner's.

## Plan

### Quick wins (under an hour each)

1. Add `☰` and the drawer; move pen colours, hide arrows, letter order and sound check into it (gate the parent part).
2. Move «تفعيل شرط الحروف» from the stories list into the parent area.
3. Replace the rule line with 3 progress dots; drop the letter-order button text from the child's screen.
4. Show the one-row letter strip (already used on «اقرأ») instead of the full grid on every activity.
5. Vowel the child labels and make the tab labels consistent (icons, no «١ ·» numbers). Arabic labels need teacher review.
6. Darken the selected-tab purple to reach 4.5:1; dashboard day labels to 13 px; child picker and letter cells to 44 px.
7. Empty state for the 14-day chart.

Together these bring the tracing canvas onto the first screen and cut the first-screen buttons from 56 to about 20.

### Bigger changes (a day or two each)

1. Bottom tab bar and top bar (replaces the level tabs).
2. Letter page flow (choose letter → letter page → activity).
3. Parent area split into the menu pages above.
4. Spoken labels for every icon (adds about 20 short voice files, teacher review).
5. Test with the 3 pilot families: time to the first trace, wrong taps, what parents look for.

Each change needs the matching checks in `tests/letter_friends_tests.py` (the current I-group journeys click the
level tabs and sub-tabs by id, so keep those ids or update the journeys).

## Done: removing repetition (26 Dec 2026)

After testers said the app needs organisation, the owner asked to remove the repetition first. Trace lost the step circles
and the big-letter / rows switch, Advanced lost its letter grid and the madd and tanween tabs (taught in Noorani), and the
Shop left the ☰ menu. Checked by D02, H05, H06, H11 and H16. The other arrangement changes stay proposals (see
`docs/product-decisions.md`).

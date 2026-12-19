# Plan: "Next step or break" and Brain Break games (proposal)

Status: built on 18 Dec 2026 with the owner's chosen defaults (section 9): all six games B1 to B6, 2 coins, 2 a day,
no mid-session offer, no spoken names. B4 fish show one at a time (no moving across the screen), and B5 accepts a drag or tap-then-tap.
Tests G16 to G25.
Proposed IDs: feature F18, roadmap item I17 (phase 2, "Teach and retain").

## 1. The idea in one paragraph

When the child finishes the practice of the day (the daily mission reaches 5 and the chest opens), the app asks
what to do next: **keep learning**, **take a brain break**, or **rest until tomorrow**. A brain break is a short,
calm game (about 2 minutes) that trains thinking skills rather than letters: matching shapes and colours,
switching rules, finding patterns, and waiting before tapping. These are the skills psychologists call executive
functions (working memory, cognitive flexibility, inhibition) and simple reasoning. They grow fast between ages
4 and 8 and help with reading later. The break is a gift, not more work: no losing, no timer pressure, no coin farming.

## 2. Where it fits in today's app

| Today | Code | Change |
| --- | --- | --- |
| The 5th activity of the day opens the chest, which says "come back tomorrow" | `reward()` calls `chest()` when `b+1===GOAL` | The chest gets three buttons (section 3) |
| The goal bar says «✅ أنهيت مهمة اليوم — نراك غدًا!» and does nothing on tap | `hud()`, `#mission` | Tapping it after the goal reopens the "what next" choice |
| Games tab has 3 letter games with coins and levels | `gmDraw()`, `wb*`, `fl*`, `od*` | A fourth card «استراحة ذكية» that is locked until the mission is done |
| Parent dashboard shows days, XP and game levels | `dash()`, `dataOf()` | One line for brain breaks and the on/off setting |

## 3. The "what next" moment

After the sticker in the chest, the child sees one screen with three large buttons (each at least 44 px, icon plus word):

1. **📚 أُكْمِلُ التَّعَلُّمَ** (keep learning): closes the screen and goes back to the current level. Extra activities still give XP.
2. **🧩 اِسْتِرَاحَةٌ ذَكِيَّةٌ** (brain break): opens one brain-break game chosen for today (section 4).
3. **🌙 أَرْتَاحُ** (I rest): a calm good-bye: the mascot waves, says «نَرَاكَ غَدًا» and shows tomorrow's streak day. Nothing else happens.

Rules:
- Nothing autoplays: no sound until the child taps (N12).
- The choice is never forced; closing the screen equals "keep learning".
- After a brain break the same choice comes back, with "rest" first, so the session has a natural end.
- Optional (owner to decide): a **mid-session break** offer after 15 minutes of continuous learning, even before the goal,
  with the same three buttons. Young children focus for short spans; a planned pause is better than quitting.

## 4. Brain-break games (all six built)

All games use shapes, colours and pictures, not letters, so the mind really changes task. Each round is about 2 minutes,
has no fail state and adapts its difficulty. Shapes always differ in both colour and form, so colour-blind children can play.

| # | Name (Arabic, to review) | Skill trained | How it plays | Difficulty steps |
| --- | --- | --- | --- | --- |
| B1 | **ذاكرة الأشكال** Shape memory | Working memory | Flip cards to find pairs of the same shape and colour | 6, 8, 12 cards; later pairs match by shape only, colour differs |
| B2 | **بدّل القاعدة** Switch the rule | Cognitive flexibility (brain shift) | Sort a card into one of two boxes, first by colour; the guide then says "now by shape" and the rule switches | Switch after 6 cards, then every 3, then a cue picture (🎨 or 🔷) on each card decides the rule |
| B3 | **ما التالي؟** What comes next? | Pattern reasoning | A row like 🔴🔺🔴🔺🔴 ? ; pick the next item from 3 | AB, AAB, ABC, then two changes at once (shape and colour) |
| B4 | **انتظر ثم المس** Wait, then tap | Inhibition and attention | Fish swim by; tap only the green fish, let the others pass. A soft sound for a wrong tap, never a loss | More fish, then the rule flips ("now tap every fish except the green one") |
| B5 | **ظلّ الشكل** Shadow match | Spatial reasoning | Drag a shape to its shadow; later rotated shadows | 3 shapes, 5 shapes, rotated shadows |
| B6 | **نَفَس الفقاعة** Bubble breath | Calm down | A bubble grows for 4 seconds (breathe in) and shrinks for 4 (breathe out), 5 times | None; with reduced motion the bubble changes colour instead of size |

First release was **B1, B2, B3**; B4 to B6 followed the same day.

**Which game appears.** One game per break, rotating through the set so the child meets each skill. The child can
tap «لعبة أخرى» once to swap. Difficulty is kept per game and moves up after two good rounds and down after one hard round.

**Optional language bonus.** At the end of B1 and B2 the app can say the colour or shape name in Arabic on tap
(أَحْمَرُ، أَزْرَقُ، دَائِرَةٌ، مُرَبَّعٌ، مُثَلَّثٌ). These words are new Arabic content and need teacher review (N10).

## 5. Limits that keep it healthy

- **Unlocked by learning.** The brain break opens only after the daily mission .
- **Short and capped.** At most 2 brain breaks a day, each about 2 minutes; after that the card says «غدًا استراحة جديدة».
- **No coin farming.** A finished break gives one small fixed prize (a star or 2 coins), never per tap.
  This follows the risk "coins can feel like a casino" in the report (section 9). The owner may choose no coins at all.
- **No pressure.** No countdown clock, no "game over", no red crosses. A wrong pick wobbles gently and lets the child try again.
- **Parent control.** In the dashboard (behind `gate()`): brain breaks on or off, the mid-session offer on or off,
  and a line «استراحات هذا الأسبوع: 4 · المهارات: ذاكرة، مرونة، تفكير».

## 6. Requirements to add (F18)

| Req | Requirement | Acceptance criterion |
| --- | --- | --- |
| F18.1 | Reaching the daily goal shows the choice: keep learning, brain break, rest | three buttons after the chest; closing equals keep learning |
| F18.2 | Tapping the finished goal bar reopens the choice | choice shown only when the day's count is at least 5 |
| F18.3 | A brain break is locked until the daily goal is met | games-tab card shows a lock before, opens after |
| F18.4 | At most 2 brain breaks a day | third attempt shows the "tomorrow" message |
| F18.5 | Shape memory: pairs match; a mismatch flips back and costs nothing | board completes; mistakes never end the round |
| F18.6 | Switch the rule: sorting follows the rule shown, and the rule changes during the round | correct box depends on the current rule |
| F18.7 | What comes next: the right answer follows the pattern | each generated row has exactly one correct option |
| F18.8 | A finished break gives one fixed prize | coins rise by the fixed amount once per break |
| F18.9 | Difficulty adapts per game | level rises after 2 good rounds, falls after 1 hard round |
| F18.10 | The parent can turn brain breaks off | with the setting off, no brain-break button or card appears |

Non-functional: tap targets 44 px (N6); no horizontal scroll at 360, 390, 430 px (N7); reduced motion respected (N11);
no autoplay sound (N12); no network or external assets (N3, N4); the file stays under 250 KB (N2, about 10 to 15 KB added).

## 7. Implementation plan (in `harf-friends.html` only)

1. **Data.** Add `P.bb={d:'',n:0,on:true,lv:{m:1,s:1,p:1}}` defaults (`on` is the parent setting) in `loadP()`.
   A broken record falls back to defaults (N9).
2. **Choice screen.** New `nextStep()` built with `ov()`. Call it from the button in `chest()` and from `#mission`
   when `P.days[today()]>=GOAL`. Banner: `/* ---------- NEXT STEP & BRAIN BREAK ---------- */`.
3. **Shared game frame.** `bbOpen()` picks today's game, draws a header (name, «لعبة أخرى», ✕) and calls the game;
   `bbEnd(good)` updates the level, counts the break, gives the fixed prize through `addCoins()` and shows the choice again.
4. **Games.** `bbMem()` (B1), `bbSw()` (B2), `bbPat()` (B3) draw with SVG shapes in the page (no images).
   Shapes: circle, square, triangle, star, heart; 4 colours from `COL` that differ in lightness too.
5. **Games tab.** Add the «استراحة ذكية» card in `gmDraw()`, locked or open by the rules above.
6. **Dashboard.** Add the setting and the weekly line in `dash()`; read them in `dataOf()`.
7. **Build and test.** Run `python3 scripts/build.py`, add checks (section 8), run the suite to `fail: 0`.
8. **Docs.** Add F18 to `docs/requirements-plans-test-report.md` and the owner's choices to `docs/product-decisions.md`.

Estimated effort: B1 to B3 with the choice screen, about 2 to 3 days including tests; B4 to B6, 1 to 2 more days.

## 8. Tests to add (group G, games)

| Check | What it does |
| --- | --- |
| G16 | Five activities open the chest, then the three-button choice; "rest" closes it; the goal bar reopens it |
| G17 | The brain-break card is locked before the goal and open after; a third break the same day is refused |
| G18 | Shape memory completes by tapping pairs; a mismatch costs no coins |
| G19 | Switch the rule: correct box follows the current rule before and after the switch |
| G20 | What comes next: 50 generated rows each have exactly one right answer |
| G21 | Prize is given once per break; difficulty rises and falls as specified |
| G22 | Setting off hides the choice button and the card; widths 360 to 430 px without scroll; 44 px targets |

## 9. Questions for the owner

1. Which games first? Proposed: shape memory, switch the rule, what comes next.
2. Should a brain break give coins (proposed: 2), a star only, or nothing?
3. Do you want the 15-minute mid-session break offer, or only after the daily goal? **Answer (19 Dec 2026): only after the daily goal.**
4. Limit of 2 breaks a day: right number?
5. Should the games say colour and shape names in Arabic (needs teacher review), or stay without words? **Answer (19 Dec 2026): yes, on the roadmap as I19.**

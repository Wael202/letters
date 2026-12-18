# Content review, 8 Dec 2026 (Claude Code, acting as the teacher)

The owner asked Claude to review the content as a teacher would. It went through every row of `docs/teacher-review.pdf`:
30 letters, 93 word-building words, the word list, 12 sentences, 19 stories with their questions, the harakat
syllables, and Level 3 (madd, tanween, shadda, leen, qalqalah).

**This is not the human sign-off.** It was an AI review, and AI wrote the content in the first place. A human Arabic
teacher still has to sign it off (Gate 1), and Level 3 still needs a qualified Quran teacher. The rebuilt pack
includes every change below so the teacher can check them too.

## Fixed

| ID (old pack) | Was | Now | Why |
| --- | --- | --- | --- |
| X168, X198, X199, X200 | كُرْسِي، بُنِّي، قَوِي، وَرْدِي | كُرْسِيّ، بُنِّيّ، قَوِيّ، وَرْدِيّ | These end in a doubled ya (ياء مشدّدة). Without the shadda, Level 3 taught their ya as **madd by ya**, which is wrong. They now appear under shadda instead. |
| X019 | بَلُّون | بَالُون | بَالُون is the standard spelling; بلّون is a dialect form. It now teaches madd by alif instead of shadda. |
| W021, X041 | تِين 🍈 (fig) | تِمْسَاح 🐊 (crocodile) | There is no fig emoji; 🍈 is a melon, so the picture taught the wrong word. |
| W006 | طَاسَة 🍳 (pan) | طَائِرَة ✈️ (plane) | طاسة means a bowl in most regions; a frying pan is مِقْلَاة. طائرة is clear everywhere. Also added to the word list. |
| X097 | زُجَاجَة 🍾 | زُجَاجَة 🧴 | 🍾 is a champagne bottle: unsuitable for the audience. |
| X024 | شُبَّاك 🖼️ | شُبَّاك 🪟 | 🖼️ is a framed picture (it is also the picture for صُورَة). |
| X047 | زَيْت 🍶 | زَيْت 🫒 | 🍶 is a sake bottle; word building already used 🫒. |
| W044 | ثوب "dress" | "robe" | English gloss only. |
| S07.Q | مَا أُحِبُّ؟ | مَاذَا أُحِبُّ؟ | «ما أحبّ» can read as "I don't love" or as an exclamation. |
| S09.Q | مَا رَأَيْتُ؟ | مَاذَا رَأَيْتُ؟ | «ما رأيتُ» can read as "I didn't see". |
| S15.Q | إِلَى مَنْ طَارَتِ النَّحْلَةُ؟ | إِلَى أَيْنَ طَارَتِ النَّحْلَةُ؟ | «مَنْ» is for people; the answer is a flower. |
| S11.6 | أَحْمَدُ يَقُولُ شُكْرًا يَا أَبِي | أَحْمَدُ يَقُولُ: شُكْرًا يَا أَبِي | A colon before speech, as in the other stories. |
| S14.2 | مُعَلِّمَتِي تُحِبُّ الْأَوْلَادَ | مُعَلِّمَتِي تُحِبُّ الْأَطْفَالَ | الأولاد can read as "the boys"; الأطفال includes girls. |

Test F10 guards these fixes and F01 now checks that كُرْسِيّ is not madd. All 113 checks pass.

## Checked and correct

- Letter names and the spoken forms the app accepts; all example words have the letter where the app says.
- Vowel marks on all words, sentences and stories: no missing marks, and fathatan has its alif except on ة.
- Grammar in the stories, including the forms that are easy to get wrong: «عِنْدَ أَحْمَدَ» (no tanween, as أحمد is ممنوع من الصرف), «شَبْعَانُ», «كِتَابًا جَمِيلًا», «وَرْدَةً جَمِيلَةً».
- Level 3 rule texts. Every word the app picks for madd by alif or waw, tanween, shadda, leen and qalqalah does have that rule.

## Decided and applied (the owner said "do", 8 Dec 2026)

1. **Pause marks:** every sentence and story line now has its full case ending (هَذَا بَابٌ، الْبَطَّةُ تَسْبَحُ، فِي الْمَاءِ), as in school readers. That changed all 12 sentences and 15 story lines. Titles stay in pause form. «وَهَرَبَتْ» keeps its sukun: it is the feminine ta of a past verb, not a pause.
2. **Pictures:** تُوت is now 🫐 (not 🍓), ظِلّ is ⛱️ "shade" (not 🌑), مِزْمَار 🎺 is replaced by بُوق 🎺 (a trumpet *is* a بوق), and مِشْط is 🪮.
   The same picture for قَمَر and هِلَال (🌙), and for مُثَلَّث and هَرَم (🔺), stays: both picture games already skip a wrong option with the same picture.
   🫐 and 🪮 need iOS 14 and 16.4 or newer; an older device shows an empty box.
3. **Simpler example words:** removed غَيْظ، مِبْلَغ، نَزِيه، لَهْو، نَحْو and the verbs بَدَأ، قَرَأ، هَدَأ. Added خَطَأ ❌، مَرْفَأ ⚓ (hamza on alif at the end) and دَلْو 🪣 (waw at the end). The letters now show, for example, أ: خَطَأ، مَلْجَأ · و: سَرْو، دَلْو · غ: دِمَاغ، فَارِغ · ه: وَجْه، تَنْبِيه.
4. **رَقْص 💃** removed.
5. **Qalqalah on a final shadda** (دُبّ): kept out on purpose, as a simplification for children. Recorded here so a Quran teacher can say if it should be added.
6. **مَامَا، بَابَا** kept: children use them, and أُمّ and أَب are also taught.

## New content to review

تِمْسَاح، طَائِرَة، بُوق، خَطَأ، مَرْفَأ، دَلْو, the five story changes, and the new full endings on all sentences and story lines are new or changed text.

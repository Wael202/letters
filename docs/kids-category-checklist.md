# App Store Kids category checklist (draft)

Draft of 19 Dec 2026, checked against the app as built in `harf-friends.html`. Apple changes its rules: before you submit,
check each line against the current App Store Review Guidelines (sections 1.3 Kids Category and 5.1.4 Kids) and the
App Privacy questions in App Store Connect. Status: ✅ met in the app, ⚠️ needs work or a decision, 👤 owner action.

## Content and safety

| Item | Status | Notes |
| --- | --- | --- |
| No third-party advertising | ✅ | none in the app |
| No third-party analytics or tracking | ✅ | none; the app makes no network requests (test A03) |
| No links out of the app, or links only behind a parental gate | ✅ | no external links (test A05) |
| Purchases only behind a parental gate | ✅ | no in-app purchases today; any future purchase must go behind `gate()` |
| Adult areas behind a parental gate | ✅ | dashboard, profile edit and delete, backup, settings use `gate()`: a sum or a PIN, with a one-minute lock-out (tests E03, E04, E18, E19) |
| Parental gate hard enough for a child | ⚠️ | the default sum is single-digit multiplication; recommend parents set the PIN. Apple may ask for a harder default |
| No chat or contact with strangers | ✅ | none |
| Content suits the age band (5 and under, or 6 to 8) | 👤 | choose the age band; content is for about 4 to 8 |
| Arabic content reviewed by a teacher | ⚠️ | not yet (risk in the test report, gate 1) |
| Religious content reviewed by a qualified Quran teacher | ⚠️ | Noorani rules not yet reviewed |

## Privacy

| Item | Status | Notes |
| --- | --- | --- |
| Privacy policy at a public web address | 👤 | draft in `docs/privacy-policy.md`; needs legal review and hosting |
| Privacy policy reachable in the app | ✅ | Arabic summary in the parent dashboard |
| App Privacy answers ("data not collected") | ⚠️ | the app collects nothing and, in the first release, does not use the microphone or speech recognition; answer with Apple's guidance on system services |
| Microphone permission text (iOS `NSMicrophoneUsageDescription`) | ✅ | not needed in the first release: the app does not use the microphone (owner, 20 Dec 2026); add it only when `MIC_ON` returns |
| Speech recognition permission text (`NSSpeechRecognitionUsageDescription`) | 👤 | needed when the native speech plugin is added (roadmap I3) |
| No data sent to the developer | ✅ | no server |
| Data deletion | ✅ | delete a child in profiles; remove the app to delete everything |
| COPPA, GDPR-K and UK Children's Code review | 👤 | lawyer to confirm |

## Product

| Item | Status | Notes |
| --- | --- | --- |
| Works offline | ✅ | service worker for the web app; the iOS wrapper bundles the page |
| Accessibility basics | ✅ | labels, larger text, less motion (tests H03, H04); still check VoiceOver on an iPhone |
| Screenshots and listing text without misleading claims | 👤 | phase 4 of the roadmap |
| Tested on a real iPhone | ⚠️ | manual checklist in the test report |

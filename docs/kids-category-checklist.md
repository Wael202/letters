# App Store Kids category: checklist (draft, 15 Dec 2026)

Apple's App Review Guidelines 1.3 (Kids Category) and 5.1.4 (Kids), plus COPPA (US) and PIPEDA (Canada). Status reflects version 2026-12-15.1.

| # | Requirement | Status | Where / note |
|---|---|---|---|
| 1 | No third-party analytics or advertising | ✅ | No external scripts; test A suite checks there are no outgoing requests |
| 2 | No links out, purchases or other apps without a parental gate | ✅ | No links out; no in-app purchases yet. If a price or subscription is added, it must sit behind `gate()` |
| 3 | Parental gate for adult areas | ✅ | `gate()`: multiplication or 4-digit code; 3 wrong answers lock 1 minute; re-locks when the dashboard closes |
| 4 | No personal data sent off the device | ⚠️ | Speech recognition uses Apple's service (audio may be processed by Apple). Disclosed in the app and the policy; parents can turn it off per child |
| 5 | Privacy policy URL in App Store Connect and inside the app | ⚠️ | Draft in `docs/privacy-policy.md`; needs owner contact details and a public URL. The in-app summary is in the dashboard (🎤 الميكروفون والخصوصية) |
| 6 | Privacy "nutrition label" in App Store Connect | To do | Answer: Data Not Collected (all data stays on device). Mention speech recognition in the review notes |
| 7 | Permission prompts explain the purpose | ✅ | `NSMicrophoneUsageDescription`, `NSSpeechRecognitionUsageDescription` (see `harf-friends-ios/README.txt`) |
| 8 | Age band chosen (5 and under / 6 to 8) | To do | Suggest 6 to 8, or 5 and under if the pilot shows younger use |
| 9 | Content suitable for the age, no user-generated content shared | ✅ | Recordings stay on the device; no chat or sharing |
| 10 | Rights to third-party content | ⚠️ | Permission from the publisher of «الرياض الندية» (صلاح بن محمد حمد) still pending |
| 11 | Arabic content reviewed by a teacher | ⚠️ | Pack in `docs/teacher-review.pdf`; sign-off pending (gate 1) |
| 12 | Accessibility basics | ✅ partly | Labels, 44 px targets, reduced motion, larger text option (🔠); VoiceOver run on a real device still to do |

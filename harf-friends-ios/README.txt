LETTER FRIENDS -> TESTFLIGHT (Capacitor wrapper)
================================================
TestFlight only accepts native iOS builds, so this folder wraps the web app
in a thin iOS shell (Capacitor). You need to build it on a Mac.

WHAT YOU NEED
- A Mac with Xcode 15+ (free from the Mac App Store) and Node.js 18+
- An Apple Developer Program membership (99 USD / year): developer.apple.com
- An iPhone with the TestFlight app (free)

STEPS
1. Open Terminal in this folder and run:
     npm install
     npx cap add ios
2. Set your own bundle id (it must be unique, e.g. com.yourname.harffriends)
   in capacitor.config.json BEFORE step 1 (or change it later in Xcode).
3. App icon: put resources/icon-1024.png in place and run:
     npx @capacitor/assets generate --ios --iconBackgroundColor '#fff4dc'
   (or drag the 1024 icon into ios/App/App/Assets.xcassets/AppIcon in Xcode)
4. Open ios/App/App/Info.plist and add these keys (the voice features need them):
     NSMicrophoneUsageDescription   = "To record your child's voice reading."
     NSSpeechRecognitionUsageDescription = "To check pronunciation."
   Also set the display name and keep "Requires full screen" optional.
5. npx cap sync ios
   npx cap open ios
6. In Xcode: select the "App" target > Signing & Capabilities >
   choose your Team, tick "Automatically manage signing".
   Set Version 1.0 and Build 1.
7. Choose "Any iOS Device (arm64)" as the destination, then
   Product > Archive. When it finishes: Distribute App > App Store Connect > Upload.
8. In appstoreconnect.apple.com: My Apps > + > New App (same bundle id),
   then open TestFlight, wait for the build to finish processing (10-30 min),
   answer the export-compliance question (the app uses no custom encryption: "No"),
   and add yourself under Internal Testing. Install from the TestFlight app.
   (External testers need a short Beta App Review.)

UPDATING AFTER CHANGES
   Replace www/index.html with the new file, then:
     npx cap sync ios
   Increase the Build number in Xcode, Archive and upload again.

DAILY REMINDER (local notifications)
- package.json includes @capacitor/local-notifications (v6); `npm install` and `npx cap sync ios` add it.
- The parent switches it on in the parent dashboard (behind the parent gate) and picks a time.
  iOS asks the parent for permission the first time. Nothing is scheduled until then.
- Untested on a device so far: check that the reminder arrives at the chosen time and that switching it
  off removes it (Settings > Notifications shows the app once permission is asked).

KNOWN LIMITS OF THE WRAPPED APP
- Arabic speech OUTPUT (the voice that reads words) works.
- Recording your own voice works once the microphone key above is set.
- The "pronunciation check" uses the native plugin
  @capacitor-community/speech-recognition (listed in package.json, installed by
  "npm install" and linked by "npx cap sync ios"). The page finds it through
  window.Capacitor and listens in Arabic (ar-SA). Both Info.plist keys from step 4
  are required, or iOS closes the app when the microphone starts.
  If the plugin is missing, recognition is unavailable or permission is refused,
  the app skips that step (it never blocks a child).
- The plugin calls were checked against the plugin's iOS code and the Capacitor 6
  bridge, but not yet tried on a real iPhone: run the manual checklist in the test report.
- Progress is saved on the device only.
- App Store review (not TestFlight) may question apps that are only a wrapped
  website. Adding native features (notifications, speech plugin) helps.

# Web hosting plan: Vercel

Goal: publish the web version of Letter Friends and its privacy policy at a public HTTPS address, for families and
for the App Store and Google Play listings, without adding any tracking. Nothing is published yet.

## What is ready in the repository

| File | Purpose |
| --- | --- |
| `vercel.json` | Serves only `harf-friends-pwa/` as a static site, no build step on Vercel. Sets the headers below. |
| `harf-friends-pwa/` | The web app: `index.html`, `sw.js`, manifest, icons, `voice/` audio files, `privacy.html`. Written by `scripts/build.py`. |
| `docs/privacy-policy.md`, `docs/privacy-policy.ar.md` | English and Arabic policy sources; the build turns both into `privacy.html` (served at `/privacy`). |
| `tests/web_host_check.py` | Serves the folder over local HTTPS with the `vercel.json` headers and checks the app, `/privacy`, the offline cache and offline playback. |

Headers set by `vercel.json`:

- A strict Content-Security-Policy: the page may load only its own files (`'self'`), no outside scripts, fonts,
  frames or connections. This also blocks any script a host might inject.
- `no-cache` on `/`, `index.html`, `sw.js`, the manifest and `/privacy`, so an update reaches phones on the next visit.
- One-year caching on `voice/*`: each file's address carries a fingerprint of its content (`?v=…`), so a remade file
  gets a new address and unchanged files are never downloaded twice.
- `no-referrer`, `nosniff`, HSTS, microphone, camera and location blocked (the first release does not use the microphone).

## Steps for the owner

1. **Merge the pull request** into `main` (Vercel publishes the production site from `main`).
2. **Create the project**: vercel.com → Add New → Project → Import Git Repository → `Wael202/letters`
   (allow Vercel's GitHub app to read this repository only).
3. **Project settings**: Framework Preset *Other*; Root Directory = repository root; leave Build and Output settings
   empty (`vercel.json` sets them). Deploy.
4. **Keep it tracking-free**: leave Web Analytics and Speed Insights off; turn off the Vercel Toolbar for preview
   deployments (Settings → General); do not add any Vercel integration that injects scripts.
5. **Address**: the site gets `<project>.vercel.app`; optionally add your own domain (Settings → Domains).
6. **Fill in the policy**: replace the bracketed parts in both policy files (owner name and email, date, the address
   `https://<your address>/privacy`), run `python3 scripts/build.py`, commit and push. Vercel redeploys by itself.
7. **Check the live site**: open `/` and `/privacy`; on an iPhone open the address in Safari → Share → Add to Home
   Screen, open it once online, then turn on airplane mode and check that letters, words and the voice still work.
8. **Use the policy address** in the App Store and Google Play listings (and in the kids-category checklist).

## Things to check before publishing

- **Plan and terms**: Vercel's free Hobby plan is meant for personal, non-commercial use. If the app is published by
  a business, even for free, check Vercel's current terms; the Pro plan may be required.
- **Traffic**: a first visit downloads the page (about 1 MB) and the voice files (about 8 KB each, roughly 10 MB when
  all 1,166 exist). Check the plan's monthly bandwidth against the expected number of families.
- **Legal review**: the owner removed the draft label on 20 Dec 2026; a lawyer should still review both versions, and an Arabic reviewer the Arabic text.
- **Server logs**: Vercel keeps standard request logs (IP address, browser, time). The policy says so; check Vercel's
  privacy policy and data-processing terms, and that their retention matches what the policy says.

## After publishing

- Every push to `main` redeploys. Always run `python3 scripts/build.py` before committing (it also bumps the
  service-worker cache so installed apps update).
- Run `python3 tests/web_host_check.py` after changing `vercel.json`, the service worker or the voice files.

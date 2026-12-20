# Letter Friends (أصدقاء الحروف)

An Arabic learning app for children aged about 4 to 8: letter tracing, vowel marks, word building,
illustrated stories, Noorani Qaida lessons, games with coins, up to 3 child profiles and a parent dashboard.
Everything is one HTML file with no server; progress stays on the device.

## Layout

| Path | What it is |
| --- | --- |
| `harf-friends.html` | The whole app. This is the only file you edit. |
| `harf-friends-pwa/` | Installable web app (manifest, service worker, icons). `index.html` is generated. |
| `harf-friends-ios/` | Capacitor project for TestFlight. `www/index.html` is generated. See its README. |
| `scripts/build.py` | Regenerates both bundles and bumps the service-worker cache version. |
| `tests/letter_friends_tests.py` | 94 automated checks (Playwright, Chromium, phone sized). |
| `docs/requirements-plans-test-report.md` | Requirements, roadmap, implementation plans, test strategy, results, defects, risks. |
| `docs/product-decisions.md` | The owner's content and design decisions, and open items. |
| `docs/test-results.md` | Per-check results of the last full test run. |

## Everyday workflow

```bash
# 1. edit harf-friends.html
python3 scripts/build.py            # regenerate the bundles (add --zip for dist/ zips)
pip install -r tests/requirements.txt && playwright install chromium   # first time only
python3 tests/letter_friends_tests.py harf-friends.html                # must end with fail: 0
```

Open `harf-friends.html` directly in a browser to try it. The microphone features need the page
served over https (or the iOS app).

## Ship

- Web app: upload everything in `harf-friends-pwa/` to any https static host.
- Vercel: `vercel.json` serves `harf-friends-pwa/` as the site root (no build step on Vercel). Run `python3 scripts/build.py` and commit before pushing, since Vercel serves the committed files.
- iPhone (TestFlight): follow `harf-friends-ios/README.txt` on a Mac with Xcode.

## Before any release

- An Arabic teacher must review words, vowel marks, stories and the Noorani rules.
- Run the manual iPhone checklist in the requirements and test report.

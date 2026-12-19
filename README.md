# rlp-wordsfromhome-site

The website for Words from Home, the Refugee Language Project's phrasebook and voice recorder app, at wordsfromhome.app. The app's source is [Antala/rlp-app](https://github.com/Antala/rlp-app).

```
public/                 the site, served as it is
  index.html            home: what the app does
  getting-started.html  how to start: install, add a language, take part as a speaker, served at /getting-started
  privacy.html          privacy policy, served at /privacy, linked from Google Play and the App Store
  support.html          support, served at /support
  404.html              page not found
  style.css             the one stylesheet, light and dark
  _headers              security headers, including a content security policy
  images/               the app icon and mark as SVG, and screenshots
  review/               for App Review and anyone trying the app: a demo language pack at /review/pack.json,
                        two videos of the app, ios.mp4 and android.mp4, and a page linking them at /review/
scripts/check_site.py   the checks `make test` runs
src/worker.mjs          answers byte-range requests for the review videos, which players need
tests/                  unit tests for those checks and for the Worker
wrangler.jsonc          Cloudflare Workers static assets, with the Worker in front of /review/*.mp4
```

## Rules

- Plain HTML and CSS: no framework, no build step, no JavaScript in the pages.
- No analytics, trackers, cookies, or fonts, scripts or images from another site. The content security policy in `_headers` enforces it in the browser.
- The app is generic: name no language, community, town or person. The repo is public, so a TODO names no one: plain `TODO:`, which `make test` enforces in `public/`.
- Every statement in the privacy policy and the Getting started page must be true of the app's code. Check each against `rlp-app` before changing it. Change the policy, with its "last updated" date, whenever the app changes what it stores or sends, and Getting started whenever it changes how a language is added or a speaker registered.
- Screenshots show only made-up speakers, and are cropped so that no language is named.

## Check and preview

```sh
make test     # the checker's own tests and the Worker's (needs Node), then: well-formed HTML, a title and lang on every page, internal links, anchors and assets resolve,
              # nothing loaded from another site, and no TODO naming a person
make serve    # wrangler dev, with clean URLs and the 404 page as deployed (needs Node)
```

## Deploy

`wrangler.jsonc` serves `public/` as a Worker named `rlp-wordsfromhome-site`, with `/getting-started`, `/privacy` and `/support` as clean URLs and `404.html` for anything else, at wordsfromhome.app. Static assets alone ignore a `Range` header, so `src/worker.mjs` runs first for `/review/*.mp4` and answers it with 206 Partial Content. Deploy with `npx wrangler deploy`.

## Design

The palette comes from the app icon: teal `#0F5E63`, cream `#FFF8EE` and orange `#F2A541`, with a darker teal and lighter text in the dark theme. Every text colour meets WCAG AA; orange is only a background behind dark text, or decoration. Fonts are the system's own.

## Images

`public/images/icon.svg`, `public/images/mark.svg` and `public/favicon.svg` are drawn from `store/icon/` in rlp-app, and `public/favicon.png` and `public/apple-touch-icon.png` are resized from its `icon.png`. The feature icons are inline SVG drawn for this site. The home, Point and consent screenshots are cropped and resized from `store/screenshots/play-phone/`, the home screenshot below the title so that no language is named. All have their metadata stripped; retake them when the app's screens change.

The Point screenshot shows photos from the app's library, from Wikimedia Commons, cropped and resized. Those under CC BY, credited on the home page:

- [“Hope Valley Engine Company No. 6”](https://commons.wikimedia.org/wiki/File:Hope_Valley_Engine_Company_No._6.jpg) by Candeadly, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- [“Pills”](https://commons.wikimedia.org/wiki/File:Pills_-_Flickr_-_Rod_Senna.jpg) by Rodrigo Senna, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)
- [“Asthma Inhaler”](https://commons.wikimedia.org/wiki/File:Asthma_Inhaler_(29142961342).jpg) by NIAID, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)
- [“Plåster - Adhesive bandage - 2025”](https://commons.wikimedia.org/wiki/File:Pl%C3%A5ster_-_Adhesive_bandage_-_2025.jpg) by Jonn Leffmann, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- [“Corona surgical face mask”](https://commons.wikimedia.org/wiki/File:Corona_surgical_face_mask_(50576541318).jpg) by dronepicr, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)

The clock, ambulance, thermometer and bandage are public domain or CC0. A new screenshot showing other photos must credit them the same way, from `assets/pictures/photos/credits.json` in rlp-app.

## Review pack

`public/review/` is a made-up language pack, "My language", for App Review and for anyone trying the app: add it by pasting `https://wordsfromhome.app/review/pack.json` on Add a language. It is rlp-docs' starter pack with a consent explanation that says it is a demo, a generated tone as its audio, and the placeholder flag off, so that a release build can register a speaker. It names no real language, community, place or person. Check it after any change by running `go run ./cmd/rlp-backend pack check <this repository>/public/review` in an rlp-backend checkout, keep each file's size and SHA-256 in `pack.json` up to date, and raise `version` with every change, and `consent_explanation.version` whenever its text or audio changes, as a phone that has the pack takes an update only when `version` changes.

## Review videos

`public/review/ios.mp4` and `public/review/android.mp4` walk through the app with the demo pack, for App Review and Google Play's app access: adding the language, the phrasebook, Point, registering a speaker, recording a phrase, and an organiser making a join code on a local rlp-backend and the phone joining it. They were recorded in the iOS Simulator and the Android emulator with made-up speakers, with a synthetic English narration, and are H.264 and AAC at 1080×1920. Every speaker in them is made up, and the server is a local test server. `public/review/index.html` links them, with the credits for the CC BY photos they show. Retake them when the app's screens change.

TODO: retake `ios.mp4` in the iOS Simulator; it still shows the eight-button home and the recording screen without the speaker above the microphone, which `android.mp4` already shows.

TODO: retake the dashboard stills in both videos, whose join page says to open Settings, then Server, without Volunteers and settings first.

## Licence

[CC BY 4.0](LICENSE), except the third-party photos in the screenshots and videos, which keep their own licences, listed above and on `/review/`.

The Worker, `src/worker.mjs`, and its tests, `tests/worker.test.mjs`, are under [AGPL-3.0](LICENSE-AGPL).

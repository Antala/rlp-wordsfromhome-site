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
scripts/check_site.py   the checks `make test` runs
tests/                  unit tests for those checks
wrangler.jsonc          Cloudflare Workers static assets
```

## Rules

- Plain HTML and CSS: no framework, no build step, no JavaScript.
- No analytics, trackers, cookies, or fonts, scripts or images from another site. The content security policy in `_headers` enforces it in the browser.
- The app is generic: name no language, community, town or person. The repo is public, so a TODO names no one: plain `TODO:`, which `make test` enforces in `public/`.
- Every statement in the privacy policy and the Getting started page must be true of the app's code. Check each against `rlp-app` before changing it. Change the policy, with its "last updated" date, whenever the app changes what it stores or sends, and Getting started whenever it changes how a language is added or a speaker registered.
- Screenshots show only made-up speakers, and are cropped so that no language is named.

## Check and preview

```sh
make test     # the checker's own tests, then: well-formed HTML, a title and lang on every page, internal links, anchors and assets resolve,
              # nothing loaded from another site, and no TODO naming a person
make serve    # wrangler dev, with clean URLs and the 404 page as deployed (needs Node)
```

## Deploy

`wrangler.jsonc` serves `public/` as a Worker named `rlp-wordsfromhome-site`, with `/getting-started`, `/privacy` and `/support` as clean URLs and `404.html` for anything else. Deploy with `npx wrangler deploy`. TODO: add the wordsfromhome.app custom domain route to `wrangler.jsonc` once the zone is on the Cloudflare account.

## Design

The palette comes from the app icon: teal `#0F5E63`, cream `#FFF8EE` and orange `#F2A541`, with a darker teal and lighter text in the dark theme. Every text colour meets WCAG AA; orange is only a background behind dark text, or decoration. Fonts are the system's own.

## Images

`public/images/icon.svg`, `public/images/mark.svg` and `public/favicon.svg` are drawn from `store/icon/` in rlp-app, and `public/favicon.png` and `public/apple-touch-icon.png` are resized from its `icon.png`. The feature icons are inline SVG drawn for this site. The Point and consent screenshots are cropped and resized from `store/screenshots/play-phone/`. The home screenshot is from the iOS Simulator (iPhone 17 Pro Max, light appearance, status bar at 9:41) running rlp-app's main branch with a pack's files placed in the app's container, cropped below the title so that no language is named. All have their metadata stripped; retake them when the app's screens change.

The Point screenshot shows photos from the app's library, from Wikimedia Commons, cropped and resized. Those under CC BY, credited on the home page:

- [“Hope Valley Engine Company No. 6”](https://commons.wikimedia.org/wiki/File:Hope_Valley_Engine_Company_No._6.jpg) by Candeadly, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- [“Pills”](https://commons.wikimedia.org/wiki/File:Pills_-_Flickr_-_Rod_Senna.jpg) by Rodrigo Senna, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)
- [“Asthma Inhaler”](https://commons.wikimedia.org/wiki/File:Asthma_Inhaler_(29142961342).jpg) by NIAID, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)
- [“Plåster - Adhesive bandage - 2025”](https://commons.wikimedia.org/wiki/File:Pl%C3%A5ster_-_Adhesive_bandage_-_2025.jpg) by Jonn Leffmann, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- [“Corona surgical face mask”](https://commons.wikimedia.org/wiki/File:Corona_surgical_face_mask_(50576541318).jpg) by dronepicr, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)

The clock, ambulance, thermometer and bandage are public domain or CC0. A new screenshot showing other photos must credit them the same way, from `assets/pictures/photos/credits.json` in rlp-app.

## Licence

[CC BY 4.0](LICENSE), except the third-party photos in the screenshots, which keep their own licences, listed above.

# rlp-wordsfromhome-site

The website for Words from Home, the Refugee Language Project's phrasebook and voice recorder app, at wordsfromhome.app. The app's source is [Antala/rlp-app](https://github.com/Antala/rlp-app).

```
public/            the site, served as it is
  index.html       home: what the app does
  privacy.html     privacy policy, served at /privacy, linked from Google Play and the App Store
  support.html     support, served at /support
  404.html         page not found
  style.css        the one stylesheet, light and dark
  _headers         security headers, including a content security policy
  images/          the app icon and mark as SVG, and screenshots
scripts/check_site.py   the checks `make test` runs
tests/             unit tests for those checks
wrangler.jsonc     Cloudflare Workers static assets
```

## Rules

- Plain HTML and CSS: no framework, no build step, no JavaScript.
- No analytics, trackers, cookies, or fonts, scripts or images from another site. The content security policy in `_headers` enforces it in the browser.
- The app is generic: name no language, community, town or person. The repo is public, so a TODO names no one: plain `TODO:`, which `make test` enforces in `public/`.
- Every statement in the privacy policy must be true of the app's code. Check each against `rlp-app` before changing it, and change the policy, with its "last updated" date, whenever the app changes what it stores or sends.
- Screenshots show only made-up speakers, and are cropped so that no language is named.

## Check and preview

```sh
make test     # the checker's own tests, then: well-formed HTML, a title and lang on every page, internal links, anchors and assets resolve,
              # nothing loaded from another site, and no TODO naming a person
make serve    # wrangler dev, with clean URLs and the 404 page as deployed (needs Node)
```

## Deploy

`wrangler.jsonc` serves `public/` as a Worker named `rlp-wordsfromhome-site`, with `/privacy` and `/support` as clean URLs and `404.html` for anything else. Deploy with `npx wrangler deploy`. TODO: add the wordsfromhome.app custom domain route to `wrangler.jsonc` once the zone is on the Cloudflare account.

## Design

The palette comes from the app icon: teal `#0F5E63`, cream `#FFF8EE` and orange `#F2A541`, with a darker teal and lighter text in the dark theme. Every text colour meets WCAG AA; orange is only a background behind dark text, or decoration. Fonts are the system's own.

## Images

`public/images/icon.svg`, `public/images/mark.svg` and `public/favicon.svg` are drawn from `store/icon/` in rlp-app, and `public/favicon.png` and `public/apple-touch-icon.png` are resized from its `icon.png`. The feature icons are inline SVG drawn for this site. The screenshots are cropped and resized from `store/screenshots/play-phone/`, with their metadata stripped; retake them when the app's screens change.

## Licence

[CC BY 4.0](LICENSE).

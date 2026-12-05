---
id: SD-LEARN-2026-12-05-t027-assets-license
type: learn
date: 2026-12-05T19:30:00Z
ticket: T027
title: "itch.io license detection must visit the asset page; cards never carry a license"
score: 0.9
provenance: "aes/tickets/T027-assets-license-manifest-download.md"
epistemic_state: validated
---

# itch.io license detection must visit the asset page

## Claim

The itch.io search-result cards contain title, author, and thumbnail only. They do **not**
contain license information. Any implementation that tries to decide license compliance from
the search page will report `Unknown` for every asset and reject all of them. The license must
be read from the asset's own page text, and must be reported as `Unknown` when no standard
license is recognized.

## Evidence

- Live `discover --tags platformer --max 3`: 3 candidates enriched, 1 detected as `CC0`
  (Quaternius "Universal Animation Library", text "Free to use ... (CC0 License)"), 2 rejected
  as unknown.
- `tests/test_scraping_itch.py::test_detect_license` pins the `"Unknown"` return contract.
- `tests/test_t027_assets_manifest.py` covers word-boundary detection and manifest writing.

## Rule

1. Never infer a license from a search card or from tags alone.
2. Match license tokens with word boundaries: `mit` must not match `submit`/`limited`/`transmit`.
3. Check `CC-BY-SA` and `OGA-BY` before `CC-BY` so the more specific license wins.
4. Unknown is a valid, honest result — reject it by default rather than guessing.
5. Record `author`, `author_url`, and `page_url` in the manifest for attribution.

## Real download flow

The file is not a static link. The sequence is:

```
asset page → /purchase → "No thanks, just take me to the downloads" → download page
          → click a.download_btn[data-upload_id] → browser Download event
```

Playwright captures the `Download` event and `save_as()` writes the actual archive. Paid
assets have no `direct_download_btn`, so they are reported as unavailable instead of faked.

## False positives avoided

- Do not treat every `/download` anchor as a direct file URL; it is usually a page.
- Do not scan the whole body for `mit` without boundaries.
- Do not claim a download succeeded when only a page URL was fetched.

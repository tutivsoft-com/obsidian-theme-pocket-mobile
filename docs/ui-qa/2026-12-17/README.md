# Pocket Mobile browser checks, 17 December 2026

[Phone, 320 × 460](phone.webp) · [Desktop, 900 × 650](desktop.webp)

Each sheet shows ten synthetic workspaces from the unpublished 3.6.3 stylesheet. Read left to right, top to bottom. The left column uses light mode and the right uses dark mode.

| Light | Dark |
| --- | --- |
| Reading with a checked task, link and nested list | Expanded nested callout |
| Reading and embedded tables | Long line of code |
| Edited text and Live Preview table | Selected source with a mobile bold button on phones |
| Long file and folder names | Unmatched search |
| Focused menu action and disabled Replace | Appearance scheme selector |

## Scope and results

Seven Python source checks passed. Chromium 151.0.7922.34 rendered the ten cases in both modes at 320 × 460 and 760 × 390 (phone), 780 × 780 (tablet) and 900 × 650 (desktop). All 160 combinations passed across the [published stylesheet](../../../theme.css) and [next stylesheet](../../../next-release/theme.css).

The [browser fixture](../../../tests/browser.py) uses local Obsidian 1.15.0 host CSS, synthetic HTML and layout rules to stand in for the application shell. It checks mobile horizontal scroll travel, document width, navigation wrapping, editor padding, header and toolbar sizes, folding, keyboard focus and palette changes. It also exercises hover, popover dismissal, selection, links, tasks and sample search states. Search and bold use fixture handlers. The menu button receives a click without opening a real note.

The local stylesheet predates the manifest minimum of 1.15.1. These checks do not establish compatibility with an installed app. No native app, device keyboard, touch gestures, vault persistence or safe areas were tested in this run. See the [November native and emulation results](../2026-11-24/README.md) for earlier coverage.

## Repeat locally

Run the [source checks](../../../README.md#check-the-source) first. The browser check needs Python, Playwright, its Chromium browser, Pillow and a local UTF-8 copy of Obsidian's app.css. From the repository root in a shell supporting input redirection, run

```sh
python -B tests/browser.py < /path/to/app.css
```

Pass an existing output directory after the script name to save the two WebP sheets. Keep the host stylesheet local.

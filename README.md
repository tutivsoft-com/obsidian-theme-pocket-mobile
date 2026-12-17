# Pocket Mobile

An Obsidian theme designed around phone screens and touch navigation.

The root installation files match published version 3.6.2. The theme supports dark and light modes. The preview screenshots are from Obsidian 1.15.1 on Windows.

On mobile, the theme keeps lists and callouts compact, wraps long file and folder names, and lets wide tables and rendered code blocks scroll horizontally. Collapsible callout titles and phone editor toolbar actions have 44-pixel touch targets. Version 3.6.2 was also tested in Android Obsidian, including table and code scrolling. See the [UI test results](docs/ui-qa/2026-11-24/README.md). Physical-device and iOS testing remain pending.

## Preview

![Dark mode](screenshot.png)

![Light mode](screenshot-light.png)

## Install manually

1. Download `manifest.json` and `theme.css` from [the latest published release](https://github.com/tutivsoft-com/obsidian-theme-pocket-mobile/releases/latest).
2. Put both files in `.obsidian/themes/Pocket Mobile/` in your vault.
3. Open **Settings > Appearance** and select **Pocket Mobile**. Choose a supported base colour scheme.

## Check the source

With Python 3.10 or later, install the two test dependencies and run the suite from the repository root:

```sh
python -m pip install tinycss2 cssselect2
python -B -m unittest discover -s tests -v
```

The tests parse the unpublished next-release stylesheet and check its selectors and declarations against a representative Obsidian workspace. They run without opening Obsidian.

The [offline browser checks](docs/ui-qa/2026-12-17/README.md) cover both stylesheets and include phone and desktop screenshots.

[Original design plan](PLAN.md) · [MIT license](LICENSE)

## Next source version

Source version 3.6.3. Tests and smoke checks use the next source [manifest](next-release/manifest.json) and [stylesheet](next-release/theme.css). The root installation files remain at published version 3.6.2. This next version is not published.

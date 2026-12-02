# Travel Dreamer

A small smart-home display with one job: making you want to go somewhere.

![Early mock-up of Travel Dreamer in a frame: a world map with three flights from Charlotte, their prices, the date, and a poster for Lisbon](docs/images/mockup-framed.png)

*An early concept mock-up, with sample destinations and prices. Some details, such as the poster art and the "below typical" stamp, are ideas for later versions.*

## The story

It started with a simple idea: a picture frame on the wall that quietly suggests where to go next. Not another app, notification or booking site, just something that looks like decor and starts "let's go there" conversations.

Each morning Travel Dreamer picks three round-trip flights from Charlotte (CLT), spread out across the world map, and shows what they currently cost for an upcoming travel window. Through the day the frame rotates from one destination to the next. A QR code opens that search on your phone when a daydream starts to look like a plan.

It uses a color e-ink panel, so it reflects room light like a print, doesn't glow, and holds its picture without redrawing.

## What's in this repo

| Folder | What's there |
| --- | --- |
| [hardware/](hardware/) | The selected parts, plus assembly and installation instructions |
| [software/](software/) | The source code for the display, its tests, settings and deploy scripts |
| [specs/](specs/) | Concept, V0 requirements and the interactive mock-ups |
| [plans/](plans/) | Planning notes, research findings and the decisions log |
| [docs/](docs/) | Images used in this README |

## Status (December 2026)

- **Software:** runs on a laptop and renders screens to image files, using saved fare data by default. Not yet run on the real display.
- **Hardware:** core parts selected; the frame is still to be chosen.
- **Instructions:** assembly and installation are first drafts, to be confirmed with the parts in hand.

## Credits

Weather data by [Open-Meteo](https://open-meteo.com/) (CC BY 4.0). Fonts: Archivo and Big Shoulders Display (SIL OFL 1.1). Icons: [Tabler](https://github.com/tabler/tabler-icons) (MIT). Map: Natural Earth (public domain).

## Checking in changes

Run the [tests](software/README.md#tests), then from the top folder:

```bash
git add -A
```

```bash
git commit -m "Describe the change"
```

```bash
git push
```

`.env`, `.venv/`, `data/` and `out/` are ignored.

## Notes on the specs

- The files under `specs/` are exports. The originals are the [concept doc](https://claude.ai/artifact/LV5iEBWz4UVJSyQ9U4k1QY) and the [mock-ups page](https://claude.ai/artifact/Lgi1uwVGm9c6SAWssbbPm8), exported Nov 29, 2026.
- The Markdown export replaces the concept doc's embedded wireframe with a text placeholder.
- Open [specs/mockups/travel-dreamer-mockups.html](specs/mockups/travel-dreamer-mockups.html) in a browser to try the mock-ups. It loads fonts from Google Fonts and falls back to system fonts offline.

## License

[MIT](LICENSE). Third-party material, such as map data, saved search results, fonts and icons, remains under its own terms.

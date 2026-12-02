# Travel Dreamer

An always-on picture frame that shows three inspiring round-trip flights out of CLT (Charlotte) with current prices on a world map, plus a poster for each destination.

## Files

| Path | What it is | Source |
| --- | --- | --- |
| `specs/travel-dreamer-concept-and-requirements.md` | Concept, requirements, data model, architecture, hardware and milestones | [Claude doc](https://claude.ai/artifact/LV5iEBWz4UVJSyQ9U4k1QY), exported Nov 29, 2026 |
| `specs/mockups/travel-dreamer-mockups.html` | Interactive display mockups: true size, close-up, bathroom wall. Open in a browser | [Artifact](https://claude.ai/artifact/Lgi1uwVGm9c6SAWssbbPm8), exported Nov 29, 2026 |
| `specs/mockups/bathroom.jpg` | Bathroom photo used by the mockups page | Same artifact |

## Notes

- The Markdown export replaces the doc's embedded wireframe with a text placeholder. See the online doc for the drawing.
- The mockups page loads its fonts from Google Fonts, so it looks best with an internet connection. It works offline with fallback fonts.
- The files under `specs/` are exports; the online versions are their source of truth.

## Tests

First-time setup:

```bash
python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'
```

Run:

```bash
.venv/bin/python -m pytest -q
```

## Checking in changes

Run the tests, then:

```bash
git add -A
```

```bash
git commit -m "Describe the change"
```

```bash
git push
```

`.env`, `.venv/`, `data/` and `out/` are ignored. Put new settings names, without values, in `.env.example`.

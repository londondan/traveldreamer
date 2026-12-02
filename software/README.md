# Software

Everything that makes the display run. Run the commands on this page from this `software/` folder.

| Path | What's there |
| --- | --- |
| `traveldreamer/` | The application |
| `tests/` | Automated tests |
| `config.toml`, `config/` | Settings and excluded destinations |
| `assets/` | Map data, fonts and icons |
| `content/` | The "known for" lines and city names shown on each poster; edit [known_for.txt](content/known_for.txt) to change them |
| `fixtures/` | Saved fare search results, used for testing without spending API quota |
| [deploy/](deploy/) | Scripts for the Pi and a test virtual machine |
| `prototypes/`, `mocks/` | Early experiments and the screens they produced |

## How it works

An hourly run fetches fares when due, picks the day's three destinations, stores them in SQLite, reads the current temperatures, draws the 800×480 screen and sends it to the display. On a laptop the "display" is a PNG file in `out/`.

## Setup

```bash
python3 -m venv .venv
```

```bash
.venv/bin/pip install --upgrade pip
```

```bash
.venv/bin/pip install -e '.[dev]'
```

## Run

One update, written to `out/latest.png`:

```bash
.venv/bin/python -m traveldreamer.tick
```

A simulated full day, written to `out/day/`:

```bash
.venv/bin/python -m traveldreamer.simulate
```

## Tests

```bash
.venv/bin/python -m pytest -q
```

## Weather

Current temperatures come from [Open-Meteo](https://open-meteo.com/) (free for non-commercial use, no key; data under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). A tick sends it only the coordinates of the origin and the three destinations. Set `source = "off"` under `[weather]` in `config.toml` to turn it off.

## Secrets

The default settings use saved data and need no key. For live fares, copy `.env.example` to `.env`, add your SerpApi key, and set `source = "serpapi"` in `config.toml`. Never commit `.env`; when you add a setting, put its name without a value in `.env.example`.

## Installing on the frame

See [hardware installation](../hardware/installation.md).

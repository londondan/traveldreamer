# Software

Everything that makes the display run. Run the commands on this page from this `software/` folder.

| Path | What's there |
| --- | --- |
| `traveldreamer/` | The application |
| `tests/` | Automated tests |
| `config.toml`, `config/` | Settings and excluded destinations. Settings for one machine go in `.env` as `TD_<SECTION>__<KEY>=value` (for example `TD_DISPLAY__BACKEND=inky` on the Pi), which overrides the file |
| `assets/` | Map data, fonts and icons |
| `content/` | The "known for" lines and city names shown on each poster; edit [known_for.txt](content/known_for.txt) to change them; [scenes.txt](content/scenes.txt) holds the poster scene recipes |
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

The three current destinations and their prices, without looking at the screen (handy over SSH):

```bash
.venv/bin/python -m traveldreamer.now
```

## Tests

```bash
.venv/bin/python -m pytest -q
```

## Fonts

Text is drawn at sizes where every vertical stroke comes out the same width on the panel (see [assets/fonts/README.md](assets/fonts/README.md)): the poster's small text is Archivo Bold, and sizes snap to the nearest even size. `python -m traveldreamer.fontsizes` rebuilds the table if a font changes.

## Poster scenes (V1 E4)

With `poster_art = true` under `[display]`, a city listed in [content/scenes.txt](content/scenes.txt) gets a small drawn scene at the top of its poster, built from shared parts in the six panel colours. Every city in `known_for.txt` has one; a city with no line keeps the plain poster. It is on by default (`poster_art` in `config.toml`).

Each line says what is in the picture (sky, land, town, foreground and one landmark). Where things stand comes from a random generator seeded with the airport code: the sun's place and size, the shape of the hills and peaks, which houses stand where, how far the landmark is nudged, stars, clouds and birds, and whether the whole picture is mirrored. A city always looks the same, so an unchanged screen is still skipped, but two cities with the same recipe do not match. To see the scenes (add `--panel` for an approximation of the panel's colours):

```bash
python -m traveldreamer.scene --cols 4 --start 0 --count 24
```

Use `--only LIS,HND` for particular cities, or no options for a sheet of every scene.

## Weather

Current temperatures come from [Open-Meteo](https://open-meteo.com/) (free for non-commercial use, no key; data under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). A tick sends it only the coordinates of the origin and the three destinations. Set `source = "off"` under `[weather]` in `config.toml` to turn it off.

The "Usually 51–64°F in March" line comes from [typical_weather.txt](content/typical_weather.txt), made once on a laptop from Open-Meteo's historical archive (ERA5 data, 2018 to 2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), free for non-commercial use) and never fetched by the frame. After new destinations show up in fares, add their figures (only coordinates are sent):

```bash
.venv/bin/python -m traveldreamer.climate
```

Set `typical_weather = false` under `[display]` to hide the line.

## Secrets

The default settings use saved data and need no key. For live fares, copy `.env.example` to `.env`, add your SerpApi key, and set `source = "serpapi"` in `config.toml`. Never commit `.env`; when you add a setting, put its name without a value in `.env.example`.

## Installing on the frame

See [hardware installation](../hardware/installation.md).

## Phone alerts and the search quota (V1 R1, R3)

Alerts go to your phone through [ntfy](https://ntfy.sh). Install the ntfy app, subscribe to a long random topic
name, and put the same name in `.env` as `NTFY_TOPIC=...` (the topic name is the only secret: anyone who knows
it can read the notices). Without it alerts stay off. You get a notice when no fresh fares have arrived for 36
hours and again at 72, and when the month's SerpApi searches reach 70% and 90% of the plan and when fetching
stops. Each is sent once.

```bash
python -m traveldreamer.quota      # searches used per month, and where this month is heading
```

The search stop is 225 a month. `config.toml` can lower it but never raise it above 225.

## Looking back, and debugging a pick (V1 O2, O3)

```bash
python -m traveldreamer.archive                    # the last 30 days of screens, newest first
python -m traveldreamer.archive 2027-01-10         # one day as a contact sheet (sheet_2027-01-10.png)
python -m traveldreamer.pickwhy 2027-01-10         # why that day's trio was what it was
```


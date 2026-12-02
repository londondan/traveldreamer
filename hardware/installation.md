# Installation

> **Draft, not yet tested on a Pi.** The deploy scripts are written, but these steps have not been run on the real hardware.

## 1. Prepare the SD card

With Raspberry Pi Imager, write **Raspberry Pi OS Lite (32-bit)** to the card. In its settings, set a username and password, your Wi-Fi network (2.4 GHz) and time zone, and turn on SSH.

## 2. Prepare the Pi

Connect over SSH. Turn on SPI and I2C with `sudo raspi-config` (under Interface Options), then install the tools:

```bash
sudo apt update && sudo apt install -y git python3-venv
```

## 3. Get the software

```bash
git clone https://github.com/londondan/traveldreamer.git ~/traveldreamer
```

```bash
cd ~/traveldreamer/software
```

```bash
python3 -m venv .venv && .venv/bin/pip install -e '.[pi]'
```

## 4. Configure

- Copy `.env.example` to `.env` and add your [SerpApi](https://serpapi.com/) key.
- In `config.toml`, set `backend = "inky"` under `[display]` and `source = "serpapi"` under `[fetch]`.
- Check the `[origin]` airport and the `[[windows]]` travel dates.

`config.toml` is tracked by Git, so these local edits can block a later update if the same file changes in the repo.

## 5. Start it

Run one update by hand:

```bash
.venv/bin/python -m traveldreamer.tick
```

Then install the hourly timer:

```bash
deploy/install-units.sh
```

## 6. Updating later

```bash
cd ~/traveldreamer/software && deploy/deploy.sh
```

## 7. Hang it

Place the frame near an outlet, within Wi-Fi range, where you can read it from a few feet away.

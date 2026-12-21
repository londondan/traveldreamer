# Installation

Setting up the Pi and the software. The [assembly manual](assembly.md) says when to do each part.

> **Draft, not yet tested on a Pi.** These steps have not been run on the real hardware.

## 1. Prepare the SD card

On a laptop, use [Raspberry Pi Imager](https://www.raspberrypi.com/software/):

1. Device: **Raspberry Pi Zero W**.
2. Operating system: **Raspberry Pi OS Lite (32-bit)** (it may be under "Raspberry Pi OS (other)"). The 64-bit versions do not run on a Zero W.
3. Storage: your microSD card. Everything on it will be erased.
4. Customisation: set hostname `traveldreamer`, a username and password, your Wi-Fi network (2.4 GHz only) and country, time zone `America/New_York`, and turn on SSH.
5. Write the card and wait for verification to finish.

## 2. Prepare the Pi

Connect over SSH:

```bash
ssh YOURUSER@traveldreamer.local
```

Update, and install the system packages:

```bash
sudo apt update && sudo apt full-upgrade -y
```

```bash
sudo apt install -y git python3-venv libopenblas0-pthread libgfortran5 libwebpmux3 libwebpdemux2 liblcms2-2 libopenjp2-7 libfreetype6
```

Turn on SPI and I2C, which the screen uses:

```bash
sudo raspi-config nonint do_spi 0
```

```bash
sudo raspi-config nonint do_i2c 0
```

Let the screen library control its own chip-select pin:

```bash
echo "dtoverlay=spi0-0cs" | sudo tee -a /boot/firmware/config.txt
```

```bash
sudo reboot
```

## 3. Get the software

Log in again after the reboot. On a Zero W the install is slow; let it finish.

```bash
git clone https://github.com/londondan/traveldreamer.git ~/traveldreamer
```

```bash
cd ~/traveldreamer/software && python3 -m venv .venv && .venv/bin/pip install -e '.[pi]'
```

Run the remaining commands from `~/traveldreamer/software`.

## 4. Test the screen with saved data

This uses fare results saved in the repo, so it needs no key and spends no search quota.

Settings for this Pi go in a `.env` file (never committed), not in `config.toml`, so updates from the repo never clash with them. Create it, switch the output to the screen, and use the saved data for this test (step 5 switches back to live fares):

```bash
cp .env.example .env && chmod 600 .env
```

```bash
printf 'TD_DISPLAY__BACKEND=inky\nTD_FETCH__SOURCE=fixtures\n' >> .env
```

Draw one screen, pretending it is 11 AM today:

```bash
.venv/bin/python -m traveldreamer.tick --now "$(date +%F)T11:00:00$(date +%:z)"
```

The panel flashes for about half a minute, then shows three destinations. The log line should include `refreshed=True`.

Then delete the test data, so saved fares never mix with real ones:

```bash
rm -r ~/traveldreamer/software/data
```

## 5. Switch to live fares

Add your [SerpApi](https://serpapi.com/) key after `SERPAPI_KEY=` in `.env`:

```bash
nano .env
```

Switch back to live fares by removing the test line:

```bash
sed -i '/^TD_FETCH__SOURCE=/d' .env
```

Check the `[origin]` airport and the `[[windows]]` travel dates in `config.toml`. If you edit that file, the next `deploy/deploy.sh` will refuse to run until you commit or discard the change, so prefer a setting that can go in `.env` as `TD_<SECTION>__<KEY>=value` (see `.env.example`).

Fetch once by hand. This uses up to 3 of your monthly searches. Fares are only fetched from 3 AM to 11 AM; **if it is later than 11 AM**, use:

```bash
.venv/bin/python -m traveldreamer.tick --now "$(date +%F)T11:00:00$(date +%:z)"
```

If it is between 3 AM and 11 AM, use:

```bash
.venv/bin/python -m traveldreamer.tick
```

Between midnight and 3 AM, wait until 3.

## 6. Start the hourly timer

```bash
deploy/install-units.sh
```

Keep the logs from filling the card:

```bash
sudo mkdir -p /etc/systemd/journald.conf.d && printf '[Journal]\nSystemMaxUse=100M\n' | sudo tee /etc/systemd/journald.conf.d/size.conf && sudo systemctl restart systemd-journald
```

## 7. Check it

The next run should be on the next hour (there are none from 9 PM to midnight):

```bash
systemctl list-timers traveldreamer-redraw.timer
```

Read the log:

```bash
journalctl -u traveldreamer-redraw -n 30 --no-pager
```

Check the power supply (`throttled=0x0` is good):

```bash
vcgencmd get_throttled
```

Finally, restart with `sudo reboot` and confirm the timer is still listed.

## 8. Remote access (optional)

To reach the frame from outside your home, install [Tailscale](https://tailscale.com/download/linux) and sign in with your own account:

```bash
curl -fsSL https://tailscale.com/install.sh | sh
```

```bash
sudo tailscale up
```

## Updating later

```bash
cd ~/traveldreamer/software && deploy/deploy.sh
```

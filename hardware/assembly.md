# Assembly manual

How to build the Travel Dreamer frame, from a bag of parts to a picture on the wall.

> **Draft, not yet tested.** Written before the parts arrived, from vendor documentation and a test run of the software on a laptop. Tick the boxes and correct this page during the first build.

| Part of the build | Rough time |
| --- | --- |
| [1. Check the parts](#1-check-the-parts) | 10 minutes |
| [2. Prepare the SD card](#2-prepare-the-sd-card) | 20 minutes |
| [3. Solder the header](#3-solder-the-header) | 30 minutes |
| [4. First boot](#4-first-boot-pi-on-its-own) | 15 minutes |
| [5. Join the Pi and the screen](#5-join-the-pi-and-the-screen) | 5 minutes |
| [6. Software and bench test](#6-software-and-bench-test) | 1 hour or more |
| [7. Measure and choose the frame](#7-measure-and-choose-the-frame) | 30 minutes, plus shopping |
| [8. Frame it](#8-frame-it) | 1 hour |
| [9. Hang it](#9-hang-it) | 15 minutes |

## Parts

| Part | Notes |
| --- | --- |
| Pimoroni Inky Impression 7.3" (2025 edition, Spectra 6) | The screen |
| Raspberry Pi Zero W (no header) | The computer |
| 2×20 male header strip, 2.54 mm pitch | Soldered to the Pi |
| 32 GB microSD card | Holds the operating system and software |
| 20 W USB-C charger | Check the label lists a **5 V** output |
| USB-C to micro-USB cable | |
| Frame with mat | Chosen in step 7 |

Links and prices are in the [parts list](README.md#selected-parts).

## Tools

- Fine-tip soldering iron, thin rosin-core solder (0.6–0.8 mm), damp sponge or brass wool
- Something to hold the board still (a helping-hands clamp, or tape)
- Safety glasses and a ventilated spot
- A multimeter with a continuity beep (recommended)
- A laptop with a microSD card reader
- A ruler, craft knife and small Phillips screwdriver

## Handling the screen

The e-ink panel is a very thin sheet of glass. **Never press on the screen.** Hold the board by its edges, or lay it screen down on a soft, flat surface. Unplug the power before connecting or disconnecting the Pi.

## 1. Check the parts

- [ ] Everything in the parts table is here.
- [ ] The screen has no cracks or dents. Note whatever else is in its box (standoffs, screws, a tall "booster" header); the Zero does not need them.
- [ ] The charger label shows a 5 V output, at 2 A or more.
- [ ] The charger carries a safety listing mark such as UL or ETL.
- [ ] Record the charger make and model in the [parts list](README.md#selected-parts).

## 2. Prepare the SD card

- [ ] Follow [Installation, step 1](installation.md#1-prepare-the-sd-card). Leave the card out of the Pi for now.

## 3. Solder the header

The header's **short** pins go into the board. The **long** pins stick up from the side with the chips, and later plug into the screen.

1. If your strip is longer than 20 pins per row, snap or cut it to exactly 2×20.
2. Heat the iron (about 320–350 °C for leaded solder, somewhat hotter for lead-free). Wipe the tip and give it a touch of fresh solder.
3. Push the short pins through the 40 holes **from the component side**.
4. Hold the header in place with tape, or rest the Pi upside down so the header is trapped under it. Do not hold pins with your fingers; they get hot.
5. Solder **one corner pin** on the bare underside.
6. Check that the black plastic strip sits flat against the board and the pins stand straight. If not, reheat that joint and press the plastic (not the pin) into place.
7. Solder the **opposite corner**, and check again.
8. Solder the other 38 pins. For each one: touch the iron to the pad and pin together for about a second, feed solder into the joint, remove the solder, then remove the iron. Two to three seconds in all.
9. Wash your hands afterwards, especially after leaded solder.

A good joint is a small shiny (lead-free: duller) cone that wraps the pin and covers the pad. A ball sitting on top, a gap in the ring, or solder touching the next pin needs rework: reheat, and remove extra solder with braid if needed.

- [ ] All 40 joints inspected under a bright light.
- [ ] With a multimeter, no beep between neighboring pins. One exception: **pins 2 and 4** (the outer row, at the SD card end) are both 5 V and are supposed to beep.
- [ ] No loose solder blobs or wire clippings on the board.

## 4. First boot, Pi on its own

Testing the Pi before it is joined to the screen makes any problem easier to find.

### How it gets online without a screen

The Pi joins Wi-Fi using the settings you entered in Raspberry Pi Imager (step 2): network name, password, country, hostname, username and SSH. Imager saves them to the card, so no monitor or keyboard is needed.

- **First boot:** there is no power button; plugging in starts it. The Pi sets itself up, joins your Wi-Fi and starts SSH, and the green light flickers while it works. You then type commands from your laptop.
- **Later boots:** it reconnects by itself. Once the software is installed, the timer redraws the screen on the hour, or soon after boot if it missed a run. E-ink holds its picture without power, so the old image stays up while the Pi starts.
- **Networks that won't work:** 5 GHz only, possibly WPA3 only, and networks that need a sign-in web page.

### Connect

1. Insert the SD card.
2. Plug the cable into the micro-USB port labelled **PWR IN**, then plug in the charger.
3. Wait. The first boot on a Zero W can take several minutes.
4. From the laptop, on the same Wi-Fi, connect (use the username and hostname you set in step 2):

```bash
ssh YOURUSER@traveldreamer.local
```

- [ ] You can log in.
- [ ] Shut down with `sudo shutdown -h now`, wait for the green light to stop blinking, then unplug.

## 5. Join the Pi and the screen

1. Make sure the power is unplugged.
2. Lay the screen face down on a soft cloth.
3. Turn the Pi so its **component side faces the back of the screen**, with its **USB ports facing down** and the printed text on both boards the same way up. An outline on the back of the screen board shows the position.
4. Line up all 40 pins with the socket. Check both ends: it is easy to be off by one pin.
5. Wiggle it gently down until the header is fully seated. Press on the Pi only, with the screen resting on the cloth.

The header holds the Zero on its own, so no extra hardware is needed. (The screen's standoffs and booster header can also mount a Zero, but make a thicker stack.)

- [ ] No pins are exposed beside either end of the socket.
- [ ] Nothing metal on the back of the screen touches the underside or edges of the Pi.

## 6. Software and bench test

Work on a table, with the screen propped on its edges so nothing presses on the glass.

- [ ] Plug in, log in over SSH and follow [Installation](installation.md), steps 2 to 7.
- [ ] The test screen appears after the panel flashes for about half a minute.
- [ ] Note which edge of the board is at the top when the picture is upright, and mark it on the back with tape.
- [ ] All six colors look right, and the QR code scans with a phone.
- [ ] Live fares appear and the hourly timer is listed.
- [ ] `vcgencmd get_throttled` prints `throttled=0x0`, including right after a screen refresh. Anything else points to the charger or cable.
- [ ] Leave it running for a day or two before putting it in a frame.

## 7. Measure and choose the frame

With the Pi attached and the power cable plugged in, measure and write down:

| Measurement | Expected | Actual |
| --- | --- | --- |
| Board width × height | 174 × 123 mm | |
| Visible screen width × height | about 160 × 96 mm | |
| Screen margin: left / right / top / bottom of board | not centered | |
| Total depth, front of glass to back of cable plug | | |
| Charger depth from the face of the outlet, with cable | | |

Choose a frame that:

- [ ] fits the board behind the mat (about 180 × 130 mm or larger),
- [ ] is deep enough for your measured depth, with a little air behind the Pi (at least about 38 mm, and more if the charger goes inside),
- [ ] has a mat that can be cut to the visible screen,
- [ ] has a back that can be vented or left partly open.

**If you recess the outlet:** use a recessed outlet box made for the purpose, switch off the breaker, and hire an electrician if house wiring is new to you. Don't seal the charger into a closed space where it can't shed heat.

## 8. Frame it

These steps are general until the frame is chosen.

1. Cut the mat opening to the visible screen, using your measurements. The screen is not centered on its board, so position the board to suit the opening.
2. Check the opening against the powered screen before fixing anything.
3. Fix the board to the back of the mat by its **edges or mounting holes**, with tape or small spacers. Nothing should clamp or press on the glass, including the frame's own glazing and backing.
4. Consider leaving the glazing out, to reduce glare.
5. Run the cable out of the back or bottom without sharp bends, and tape it so a tug can't pull on the Pi.
6. Close the back, keeping vent openings near the Pi.

- [ ] The picture is square in the opening and nothing is cut off.
- [ ] The SD card can still be reached, or you accept opening the frame to change it.

## 9. Hang it

1. Pick a spot near the outlet where you can read it from a few feet away, out of direct sun and away from shower spray and steam.
2. Before drilling, hold it there, powered, and check the Wi-Fi from your laptop:

```bash
ssh YOURUSER@traveldreamer.local "nmcli -f IN-USE,SIGNAL,SSID dev wifi"
```

3. Hang it on hardware rated for its weight.

- [ ] The next hourly redraw happens on the wall.
- [ ] `vcgencmd get_throttled` still prints `throttled=0x0` the next day.

## Troubleshooting

| Problem | Things to check |
| --- | --- |
| No lights on the Pi | Cable in **PWR IN**; charger has 5 V output; try another cable |
| Can't connect over SSH | See [If you can't connect](#if-you-cant-connect) |
| "No EEPROM detected" | SPI and I2C turned on, rebooted, header fully seated |
| "Chip Select ... currently claimed by spi0 CS0" | The `dtoverlay=spi0-0cs` line in [Installation, step 2](installation.md#2-prepare-the-pi) |
| Screen never changes | The software only redraws when the picture changes; check the log (Installation, step 7) |
| "Warming up" poster | No fares fetched yet; fetching happens from 3 AM to 11 AM |
| `throttled` is not `0x0` | Try a different cable, then a different charger |

### If you can't connect

The Pi can't tell you what's wrong, so check in this order:

1. On the first boot, wait at least 10 minutes.
2. Look for the Pi in your router's list of connected devices. If it is there, use its IP address in place of `traveldreamer.local`.
3. Check that the network is 2.4 GHz and not WPA3 only.
4. Rewrite the card, retyping the Wi-Fi name and password carefully.
5. As a last resort, connect a monitor and keyboard to read the error. This needs a mini HDMI adapter and a micro-USB OTG adapter, which are not on the parts list.

### Changing Wi-Fi later

Add the new network **while the old one still works**; otherwise you have to rewrite the card and reinstall. Over SSH, this saves a second network for the Pi to use when it is in range:

```bash
sudo nmcli connection add type wifi con-name newwifi ssid "NEW-NETWORK-NAME" wifi-sec.key-mgmt wpa-psk wifi-sec.psk "NEW-PASSWORD"
```

Giving a new router the same network name and password avoids the change altogether.

## To record during the first build

- [ ] Charger make and model
- [ ] Which edge is the top
- [ ] Frame and mat chosen, with dimensions
- [ ] How the board is held in the frame
- [ ] Cable route and plug clearance
- [ ] Time taken for the software install and for a screen refresh
- [ ] Photos of each step, saved in `docs/images/`

## Sources

- [Getting started with Inky Impression](https://learn.pimoroni.com/article/getting-started-with-inky-impression) (Pimoroni)
- [Pimoroni Inky library](https://github.com/pimoroni/inky)
- [Getting started with Raspberry Pi](https://www.raspberrypi.com/documentation/computers/getting-started.html)

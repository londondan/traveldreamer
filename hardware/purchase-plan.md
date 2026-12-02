# Travel Dreamer: Hardware Plan (pre-purchase)

Purpose: the full list of things to get, with the open checks to close before buying. Nothing here is verified by web search yet; all prices and part names come from the concept doc and need checking.

**Concept-doc rule:** buy hardware only after the true-size mock passes the 2 m test (Phase 2). The only exceptions are cheap items needed for that test (printing).

## 1. Core electronics (recommended kit)

| # | Part | Why | Est. cost | To verify (🔎) |
| --- | --- | --- | --- | --- |
| 1 | Raspberry Pi Zero 2 WH (pre-soldered header) | Computer; built-in 2.4 GHz Wi-Fi | $15–20 | In stock? Pi Zero 2 W price changes and supply is spotty. Is "WH" sold by an approved reseller? |
| 2 | Pimoroni Inky Impression 7.3" (Spectra 6, 800×480) | The display; 4 side buttons; plugs onto the 40-pin header | $90–110 | Is this the current model (2025 Spectra 6 edition vs the older 7-color)? Refresh time, colors, button count, Pi Zero compatibility, US availability and shipping from Pimoroni vs a US reseller |
| 3 | 32 GB microSD, A1/A2, name brand (SanDisk, Samsung) | OS, code, SQLite | ~$10 | High-endurance card worth the extra cost? |
| 4 | Official 5 V power supply with micro-USB | Reliable power | ~$10 | Zero 2 W needs micro-USB, 5 V ≥2.5 A; check the official Pi supply is still sold in the US |

Core subtotal: about $125–150.

## 2. Mounting and finish

| # | Part | Why | Est. cost | To verify |
| --- | --- | --- | --- | --- |
| 5 | Shadow-box frame (or Pimoroni's frame option) | Makes it look like decor; the Pi hides behind the screen | $10–30 | Interior depth to fit the Pi plus the display; frame size for a 7.3" panel (active area about 163 × 98 mm; the panel PCB is larger) |
| 6 | Mat / bezel with a window cut to the active area | Hides the panel edge, gives a "print" look | $5–15 or DIY | Exact window size from the Pimoroni dimensions |
| 7 | Standoffs/spacers, M2.5 screws, double-sided foam tape | Hold the Pi and screen in the frame | $5–8 | Pimoroni usually ships hardware; check |
| 8 | Short, flat, right-angle micro-USB cable (or a micro-USB right-angle adapter) | Cable exit through the back of the frame | $5–10 | Cable length to the outlet |
| 9 | Frame easel/hanger hardware | Hanging or shelf stand | $3–8 | Decide wall vs shelf (see decisions) |
| 10 | Cable clip, cord cover or paintable raceway (if wall-mounted) | Tidy cable route | $5–10 | Only if wall-hung |

## 3. Setup and bring-up tools (use what Dan already has, buy if missing)

| # | Item | Why | Est. cost |
| --- | --- | --- | --- |
| 11 | microSD card reader (USB-C or USB-A as needed for the laptop) | Flashing the card | $8–12 |
| 12 | Spare micro-USB cable (data-capable) and a second USB power source | Bench testing | $0–10 |
| 13 | Small Phillips screwdriver, scissors/craft knife, ruler | Assembly and mat cutting | $0–10 |
| 14 | Optional: micro-HDMI adapter + keyboard | Only if SSH setup fails | $0–15 |

## 4. Test and decision aids (before buying the screen)

| # | Item | Why | Est. cost |
| --- | --- | --- | --- |
| 15 | Printout of the true-size mock (800×480 at 7.3" panel size) on matte paper | The 2 m legibility test; print at exact size | $1–5 at a print shop |
| 16 | Optional: cheap foam board or a spare frame to place it in the real spot | Realistic viewing test | $0–10 |

## 5. Optional and later (not in V0 budget)

| Item | Why | Notes |
| --- | --- | --- |
| Second SD card (spare/backup image) | Fast recovery from corruption | ~$10 |
| Pi Zero 2 W + passive heatsink | Not needed at ~1 W | Skip |
| Pimoroni Inky Frame or an alternative e-ink kit | Alternative to Inky Impression | Evaluate only if the Impression fails |
| 13.3" Spectra 6 panel (1600×1200) | Fallback if 7.3" fails legibility | Different driver and likely needs a Pi 4/5 or a different HAT; much higher cost; separate plan if triggered |
| LCD alternative (small IPS display + Pi) | Only if photos are required | Different power, brightness, night schedule; separate plan |
| Small UPS/battery HAT | Power-cut ride-through | Out of scope for v1 |
| Wi-Fi extender or a 2.4 GHz SSID | Only if the Zero 2 W cannot see the router | Check at the install location first |

## 6. Budget summary

| Bucket | Low | High |
| --- | --- | --- |
| Core electronics | $125 | $150 |
| Mounting and finish | $25 | $70 |
| Tools (only if missing) | $0 | $45 |
| Test printout | $1 | $15 |
| **Total** | **~$150** | **~$280** |

The concept doc targets under ~$200, which is realistic only with a basic frame and no tools to buy. Frame choice is the main swing factor.

## 7. Open hardware questions (to close before ordering)

| # | Question | How to close |
| --- | --- | --- |
| H1 💬 | Where will it hang or sit, and how far is the nearest outlet? | Dan; measure the cable run |
| H2 💬 | Wall-hung or shelf? Landscape orientation fixed? | Dan |
| H3 💬 | Frame look: black, wood, white; shadow box with mat vs minimal bezel | Dan and wife |
| H4 💬 | Does the 7.3" size pass the legibility test? (Gate to buy) | True-size print at the real spot |
| H5 🔎 | Is the Inky Impression 7.3" (Spectra 6) compatible with Pi Zero 2 W via the 40-pin header, and is the `inky` library current for it? | Pimoroni docs and GitHub |
| H6 🔎 | Real refresh time (concept doc says ~15–30 s) and any "e-ink must refresh at least every 24 h" guidance | Pimoroni docs; test once hardware arrives |
| H7 🔎 | Does the panel need to be refreshed at a minimum interval, and what is the expected lifespan at ~25–30 refreshes/day? | Datasheet or vendor |
| H8 🔎 | Pi Zero 2 W stock, price and reseller (Adafruit, PiShop.us, Micro Center, Pimoroni). Any shipping and tariff cost? | Web search |
| H9 🔎 | Is the 2.4 GHz-only Wi-Fi OK at the install location? | Check router SSID settings and signal at the spot |
| H10 🔎 | Whether the side buttons on the 7.3" Impression sit under a frame bezel (are they reachable once framed?) | Dimensions; decide whether to expose or ignore them |
| H11 🔎 | Is there a ready-made frame or case for the Inky Impression 7.3" from Pimoroni or Etsy sellers? | Web search |
| H12 💬 | Spare Pi and spare SD card for recovery? | Dan |
| H13 🔎 | Does a Pi Zero 2 WH header clear the Inky Impression's pass-through/stacking and the frame depth? | Dimensions |
| H14 💬 | Do we want a hardware kill switch or an inline power switch for the cable? | Dan; default no |

## 8. Order of operations

1. Close H1–H4: pick the spot, print the true-size mock, run the 2 m test with the wife.
2. Run web research for H5–H11: confirm current models, dimensions, stock, total landed cost; present a shopping list with links.
3. Dan approves the list; Dan places the orders (I will not purchase anything).
4. On arrival: bring-up per the concept doc's first-time setup (Phase 3).

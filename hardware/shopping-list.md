# Travel Dreamer: shopping list

Updated 2026-12-05. Computer chosen: **Raspberry Pi Zero W without header, soldered by Dan.** Prices and stock were read from retailer pages on the date shown and change daily. Dan places all orders.

## Ordered

Dan reported on 2026-12-05 that these are ordered: the **Pi Zero W**, the **Inky Impression 7.3" screen**, a **20 W charger** (model not recorded) and the **USB-C to micro-USB cable**. Dan also confirmed buying the **2x20 header strip** and the **microSD card**.

## The list as priced

| Part | Where | Price | Stock when checked |
| --- | --- | --- | --- |
| Raspberry Pi Zero W (no header) | [Adafruit 3400](https://www.adafruit.com/product/3400) | $15.00 | "In stock", max 2 per customer (Dec 5) |
| 2x20 male header strip, 0.1 in | add-on on the same Adafruit page | $0.95 | offered with the board (Dec 5) |
| Pimoroni Inky Impression 7.3" (2025 Edition, Spectra 6), PIM773 | [PiShop.us](https://www.pishop.us/product/inky-impression-7-3-2025-edition/) | $84.95 | "In stock" (Dec 5) |
| Slim charger: Nimble Wally Ultra 30W (not chosen; a 20 W charger was ordered instead) | [Nimble](https://www.gonimble.com/products/wally-ultra-30w-wall-charger) | $34.95 list | "Add to cart" shown (Dec 5) |
| USB-C to micro-USB cable, about 1 ft, 3 A, right-angle micro-USB end preferred | any | not priced | no specific cable checked |
| 32 GB microSD, name brand | any | about $10 | not checked |
| Frame | see below | about $5-20 | not chosen |

About $146 before the cable, frame, shipping and tax. Optional: a second Zero W and header as a spare.

## Soldering

One 2x20 header, 40 joints. Fit it on the component side with the long pins pointing up, so they plug into the socket on the back of the display. Tack one corner pin, check it sits flat and square, tack the opposite corner, then solder the rest. Check for bridges before powering up. Needs a fine-tip iron and thin rosin-core solder (about 0.6-0.8 mm).

## Power

- The Wally is stated as 0.55 in (14 mm) thick, 2.56 x 1.62 in, USB-C 5 V / 3 A, UL certified.
- It supplies 5 V; after setup check for undervoltage with `vcgencmd get_throttled` (`throttled=0x0` is good).
- Alternative: recess the outlet and use the [Raspberry Pi 12.5 W micro-USB supply](https://www.pishop.us/search.php?search_query=micro-usb+power+supply+2.5a), $8.80.

## History

- Dec 1: legibility test passed on a paper print (QR scanned, checked on the wall). Zero WH chosen.
- Dec 5: Zero WH sold out. Pi 3 B+ (in stock at PiShop.us, $40) was considered and set aside for the slimmer Zero W.
- Zero 2 W: out of stock at Adafruit and "notify me" at PiShop.us on Dec 5. It can replace the Zero W later (solder a header on it).
- rpilocator now says it is discontinued; do not rely on its earlier readings.

The sections below are from the Dec 1 check.

## The Pi problem

| Board | Status 2026-12-01 | Verdict |
| --- | --- | --- |
| Zero 2 W | Out of stock: Adafruit, SparkFun, PiShop.us (page and notify-me checked). rpilocator shows Digi-Key as "Yes" at $15, but Digi-Key blocked my read and a search snippet showed 0 in stock, so unconfirmed: Dan to check Digi-Key in his own browser | Best board; buy if Digi-Key really has it |
| Zero WH (original) | In stock at Adafruit, $16, 45 units | **Recommended now.** Same size and header as the Zero 2 W; single 1 GHz core, 512 MB, 2.4 GHz Wi-Fi. Our workload (one fetch and about 16 small renders a day) is light. Slower setup and renders (seconds, not milliseconds); needs 32-bit Raspberry Pi OS Lite. Swap in a Zero 2 W later with no other change |
| Pi 3 A+ | PiShop.us page says out of stock (rpilocator showed "Yes", which was wrong) | Not available |
| Pi 3 B+, Pi 4 | rpilocator shows PiShop and Digi-Key stock, not verified on the product pages | Fallback only. Full-size Pis are much deeper and need the Inky's extension header and standoffs; frame depth gets harder. Overkill |
| Orange Pi Zero 2W and similar | Not Raspberry Pi OS; the Inky library targets Raspberry Pi | Avoid |

## Frame

- The Inky Impression 7.3" board is 174 x 123 mm and fits a 180 x 130 mm opening (a 13x18 cm / 5x7 in frame, such as IKEA FISKBO at about $3), though the screen sits off-centre. Pimoroni says this fits.
- FISKBO is only about 1 cm (1/2 in) deep, so the Pi and cable stack behind the board would stick out the back and the frame could not stand or hang flat. Use a **5x7 in shadow box or a deeper frame (at least about 1.5 in interior depth)** with the backing removed or cut. Not yet chosen; measure when the board arrives.
- The active display area is about 160 x 96 mm; the mat opening should be about that size.

## Items closed in this pass

| Open item | Result |
| --- | --- |
| SerpApi terms (concept 1.10) | Read [serpapi.com/legal](https://serpapi.com/legal): no attribution requirement and no personal-display restriction; it forbids reselling or reproducing the Service. A private household display is fine. Continuity risk remains: Google and Reddit have sued SerpApi, and Google's own terms are separate. |
| Weather (concept 1.11) | Open-Meteo has current temperature plus a Climate API (daily mean, max, min, back to 1940); no ready "monthly typical" figure, so a typical-for-month value is computed from daily history, or V0 keeps current temperature only. Free tier is non-commercial, under 10,000 calls a day, data under CC BY 4.0 (credit required: a one-line credit in the project README is enough for a private frame) |
| Licences | Archivo: OFL-1.1 ([Fontsource](https://fontsource.org/fonts/archivo/about)); Big Shoulders Display: OFL-1.1; Tabler Icons: MIT ([GitHub](https://github.com/tabler/tabler-icons)). All fine for this use. |

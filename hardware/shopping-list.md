# Travel Dreamer: shopping list (checked 2026-12-01)

Stock and prices read directly from retailer pages in the built-in browser on 2026-12-01 unless marked. Dan places all orders; nothing has been bought. Stock changes daily, so re-check on the day.

## Order now (all in stock)

| Part | Where | Price | Stock check | Notes |
| --- | --- | --- | --- | --- |
| Pimoroni Inky Impression 7.3" (2025 Edition, Spectra 6, 800x480), PIM773 | [PiShop.us](https://www.pishop.us/product/inky-impression-7-3-2025-edition/) | $84.95 | "In stock" on the page | Adafruit lists it at $89.95 but 7.3" was out of stock there |
| Raspberry Pi Zero WH (original Zero W, pre-soldered header) | [Adafruit 3708](https://www.adafruit.com/product/3708) | $16.00 | 45 in stock, max 2 per customer | The stop-gap Pi, see below |
| 5 V 2.5 A power supply with attached micro-USB cable | [Adafruit 1995](https://www.adafruit.com/product/1995) | $8.25 | 54 in stock | Fine for a Zero-class Pi |
| microSD, 32 GB, name brand (SanDisk or Samsung) | any | about $10 | not checked | Not yet chosen |
| Frame | see below | about $5-20 | not checked | Depth is the issue |

Estimated total before shipping and tax: about $125-140.

## Status 2026-12-01

Legibility test passed (paper print, QR scanned, checked on the wall). Pi chosen: Zero WH. Frame deferred until the parts arrive. The power supply brick may sit behind the frame at the outlet, so measure the brick (and plug) when it arrives to size the frame depth; Dan may recess the outlet.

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

# Research findings (round 1, 2026-11-29)

Web research only; no live API calls yet. Confidence noted per item. Items refer to numbers in `software-plan.md` (S) and `hardware-plan.md` (H).

## Data sources

| Item | Finding | Confidence |
| --- | --- | --- |
| S1.1 exact dates | Explore supports **exact dates** (`outbound_date` + `return_date`, YYYY-MM-DD; `return_date` required for round trip) **and** flexible (`month` 1–12 or 0 = next 6 months, plus `travel_duration` 1 weekend / 2 one week / 3 two weeks). Only the next 6 months are selectable for `month`. | Docs read (via subagent) |
| S1.5 filters | `adults` (default 1), `children`, `type` (1 round trip), `travel_class`, `stops` (1 nonstop, 2 ≤1 stop, 3 ≤2 stops), `max_price`, `max_duration`, `currency`, airline include/exclude. | Docs |
| S1.4 region | Region filtering only via `arrival_area_id` (a Google kgmid for a country or region, e.g. France). Europe-wide kgmid not confirmed; otherwise filter client-side. `interest` (beaches, skiing, museums, etc.) is a useful inspiration lever but **cannot be combined with `travel_mode`**. | Docs; kgmid for Europe untested |
| S1.2 response fields | Per destination: `destination_id`, `name`, `country`, `gps_coordinates`, `thumbnail`, `destination_airport.code`, `start_date`, `flight_price`, `flight_duration`, `number_of_stops`, `airline`, `airline_code`. **No price-level (low/typical/high) field and no search URL.** | Docs; confirm with a live call |
| S1.3 deal signal | Explore has no "below typical" signal. Price insights need the separate Google Flights engine (1 search per route). Confirms the concept doc's assumption. | Docs |
| S1.6 results per call | Not documented; needs a live call. | Unknown |
| S1.7 quota | Free plan: $0, **250 searches/month**, 50/hour. Only successful searches count; cached results (1 hour) and errors do not. Starter is $25/mo for 1,000. Whether Explore costs 1 credit is not stated; assume 1. | Pricing page; Explore credit unconfirmed |
| S1.9 Travelpayouts | Data API (`/v3/prices_for_dates`, price calendar, price map) is available after signing up and joining the Aviasales program. The real-time search API needs 50k MAU, so we would use only the Data API (cached fares). Explicit free-tier terms not found. Not needed in V0. | Medium |
| S1.11 weather | Open-Meteo free API: non-commercial only, CC BY 4.0 attribution required, <10,000 calls/day, 5,000/hour. Fine for us. Need to add a small attribution line somewhere (e.g. in the repo README; on-screen is optional to decide). | Official terms |
| S1.10 terms | Not yet read: SerpApi terms on displaying results on a personal device. | Open |

**Implication for F13 (QR code):** Explore returns no URL, so we must build the Google Flights search URL ourselves from origin, destination code and the window dates.

**Implication for exact dates (F16):** Because exact dates are supported, the travel-window design can work directly. Flexible `month` + `travel_duration` is still handy for a cheaper "what's out there" pass. Whether exact-date Explore returns as many destinations as flexible mode is the key live test.

## Hardware

| Item | Finding | Confidence |
| --- | --- | --- |
| H5 compatibility | Inky Impression 7.3" (2025 edition, Spectra 6, 800×480) fits the 40-pin header of all Pi models including Zero variants. | Retailer + Pimoroni listings |
| H6 refresh time | Pimoroni's spec table says **28 s** core refresh (at 25–50 °C; longer when colder). Some retailers say ~12 s (likely older listings). Units made **from April 2026** use a new "AC waveform" panel with a slightly longer refresh. Plan on ~30 s. | Medium; check build date |
| H10 buttons | Four buttons. Units made **from November 2025 have rear-mounted buttons** instead of side buttons, so they are likely **not reachable once framed**. Hearts/skip in V1 would need a different input. | Pimoroni statement via search; confirm on the product page |
| Size | Board 174.2 × 123.2 mm. Operating range 0–50 °C. | Listing |
| H8 Pi Zero 2 W supply | **Significant risk.** List price $15, but widely out of stock for months (mid-2026 memory-pricing pressure). Seen: SparkFun $17.25 / $20.70 with headers (sold out), Vilros $17.43 (sold out), Rokland $32.97 (sold out), Seeed pre-order from $22.90, Pimoroni sold out. Production continues until at least Jan 2028. Latest snapshot I found is September 2026. | Medium; needs a live check of current stock |
| H11 frames | No ready-made shadow box. 3D-printable options exist for the 2025 edition: a Printables frame ("Pimoroni Inky Impression 7.3 picture frame 2025 edition"), a Printables bezel that fits the Spectra 6 7.3" and 13.3", and MakerWorld models. If we have no printer, a 3D-print service or a DIY mat in a store-bought frame is the alternative. | Medium |

## Not yet answered

- Current US price and stock of the Inky Impression 7.3" (Pimoroni page returned HTTP 429 on both tries; retry later). US resellers to check: Pimoroni US store, Adafruit, The Pi Hut (UK), PiShop.us, Micro Center.
- Whether the Pi Zero 2 W can be had in the US now, or whether to use another Pi (e.g. Pi 3A+, Pi Zero 2 W from Micro Center) — see the decision below.
- Active display area dimensions in mm (needed for the mat cut).
- Minimum refresh interval guidance for Spectra 6.
- SerpApi terms on displaying data; State Department advisory list approach.

## Decisions this research forces

1. **Pi choice.** If the Zero 2 W cannot be found at a sane price, alternatives are a Pi 3A+ or a Pi 4/5 (more expensive, more power) or a Pi Pico 2 W "Inky Frame 7.3" (Pimoroni's all-in-one that runs MicroPython, but it would need a server-assisted design because the Pico cannot render posters). Preferred: wait or find a Zero 2 W in stock; else Pi 3A+ is the nearest like-for-like.
2. **Buttons.** Treat buttons as unavailable in V0 and probably V1; remove F11 from near-term scope, or accept a hidden-button frame.
3. **Refresh time.** Design for ~30 s per full redraw; the 45-minute rotation is comfortably fine.

---

# Round 2: live SerpApi Explore tests (2026-11-29)

Raw responses saved in `fixtures/` (usable as test fixtures). Origin CLT, 1 adult, round trip, economy, window = Mar 14–21, 2027 (the Spring window that today's date maps to under the 90-day rule).

| Test | Result |
| --- | --- |
| Exact dates, no area filter | 86 destinations, only 4 countries: 75 US, 6 Canada, 4 Mexico, 1 Bahamas. **No Europe, Asia, Africa or South America.** Only 50 of 86 have a price. |
| `month=0` (any time, next 6 months) | Same 86 North American destinations. Cheaper (cheapest dates chosen), but still no intercontinental. |
| `month=3` + `travel_duration=2` | Error "Empty results", no data. Don't rely on this combo. |
| Exact dates + `arrival_area_id` Europe (`/m/02j9z`) | 74 destinations, 28 countries, 35 priced. Cheapest: Helsinki $619, Milan $635, Stockholm $635, Porto $658, Lisbon $677, Barcelona $696. |
| Exact dates + Asia (`/m/0j0k`) | 96 destinations, 34 countries, 29 priced. Cheapest: Tel Aviv $912, Dubai $924, Mumbai $973. |
| Exact dates + South America (`/m/06n3y`) | 84 destinations, 15 countries, 21 priced. Cheapest: Cartagena $545, Guayaquil $643, Medellín $711 (also Caribbean islands such as Aruba $728). |
| Exact dates + Africa (`/m/0dg3n1`) | 117 destinations, 47 countries, 18 priced. Cheapest: Tenerife $815, Marrakesh $936, Casablanca $988. |

## What this changes

1. **One Explore call is not enough.** Without an area ID, CLT results are North America only. The "spread-out trio" (F3) needs **one call per region**: Europe, Asia, South America, Africa, plus the default call for North America/Caribbean. Oceania is untested.
2. **Budget is fine.** 5 region calls × 1 per day = about 150 searches a month, leaving about 100 for tests. Fetching 3 regions a day (Europe plus two rotating) is about 90 a month. Price insights for a shortlist would not fit alongside daily 5-region fetches; **drop price insights from V0** and use our own history.
3. **Many destinations have no price.** About 40–75% of entries per call are unpriced (no `flight_price`, no airport). Selection must filter to priced rows, which still leaves 18–52 per region.
4. **`link` exists.** Each priced row includes a Google Travel `link`. That corrects the earlier doc-based note that no link is returned. It is an Explore link, not a Flights search URL; we can still build our own for the QR code.
5. **Fields confirmed:** `destination_id`, `name`, `country`, `gps_coordinates`, `destination_airport.code`, `start_date`, `end_date`, `flight_price`, `flight_duration` (minutes), `number_of_stops`, `airline`, `airline_code`, `link`, `serpapi_link`, `thumbnail`. Zero-stop rows omit `number_of_stops` in some cases and show 0 in others; handle both.
6. **`stops` filter is unreliable.** `stops=1` (documented as nonstop only) and `stops=2` returned the same 86 names with different prices, and `stops=1` still showed 1-stop prices. Plan to filter stops and duration ourselves.
7. **Prices are high.** Mar 14–21 fixed-date fares to Europe start around $620–700 per person; Asia and Africa from about $900. Whether to show prices at those levels (versus a cheaper flexible-date view) is a real product decision, now with real numbers.
8. **Duplicate destinations.** Miami/Fort Lauderdale share FLL and Washington/Baltimore share IAD at identical prices; dedupe by airport code.
9. **No deal signal** in any response, as expected.

---

# Round 3: hardware checks (2026-11-30)

| Item | Finding | Confidence |
| --- | --- | --- |
| Inky Impression 7.3" (2025 Edition, PIM773) US price | **$84.95 at PiShop.us** (category page; confirm at checkout). UK £79.50 at The Pi Hut; Pimoroni EU €78.95 but out of stock. Cheaper than the $90–110 in the concept doc. | Medium |
| Display geometry (H13, frame) | Board **174.2 × 123.2 mm**; usable display area **160 × 96 mm**, 800 × 480. Pimoroni says the board fits a **180 × 130 mm** (about 5×7 in / 13×18 cm) picture frame, not perfectly centred. A mat window of about 160 × 96 mm is needed. | Pimoroni page via search |
| Refresh time | Pimoroni spec: ~28 s on the April 2026+ "AC waveform" panel (slightly slower, better colour and less ghosting). Older listings say ~12 s. Which panel we get depends on build date. | Medium |
| Buttons | Rear-mounted on units from Nov 2025 (confirmed again). Reachable from the back of the frame only. | Medium |
| Minimum refresh interval (H7) | Nothing found in search results. Check the E Ink datasheet or Pimoroni docs; common e-paper guidance is to refresh at least once every 24 h, which our schedule meets anyway. | Open |
| Pi Zero 2 W US stock (H8) | **Out of stock** at Adafruit (listed $19.05; WH variant is product 6008, with a "Notify Me" form) and SparkFun ($20.70 with headers, limit one per customer). Micro Center blocked my fetch (HTTP 403). Raspberry Pi's page lists no US resellers in what I could read, and now says production continues until at least **January 2030**. PiShop.us not yet checked for the Pi. | Medium |
| Pimoroni and Pi Hut product pages | Rate-limited (HTTP 429) on every try; used search snippets instead. | n/a |
| Frames (H11) | No ready-made shadow box. 3D-printable 2025-edition frame and bezel exist (Printables, MakerWorld). A 180 × 130 mm store-bought picture frame with a cut mat is the no-printer route. | Medium |

## Updated budget impact

- Inky Impression likely **$85 + shipping** (below the $90–110 estimate).
- Pi Zero 2 WH: **$19–21 if found, but currently unavailable**; this is the schedule risk.
- Core electronics now about $120–145 if the Pi turns up; a frame in the 5×7 range is cheap ($10–25).

## Still open

- Whether any US reseller (PiShop.us, Micro Center, Pimoroni US, Amazon) has the Zero 2 W now, or a back-in-stock date.
- Fallback Pi if not: Pi 3A+ or similar (more power, larger, needs a check against the Inky's header and frame depth).
- Minimum refresh interval for the panel.
- Shipping and import costs if buying from Pimoroni (UK) instead of PiShop.us.

---

# Round 4: Pi stock check (2026-11-30)

| Seller | Item | Price | Stock |
| --- | --- | --- | --- |
| PiShop.us (Raspberry Pi's approved seller for this board) | Zero 2 W, no header | $17.25 | Out of stock, "Notify Me", max 1 per order |
| PiShop.us | Zero 2 W with header (`/product/raspberry-pi-zero-2w-with-headers/`) | $20.75 | Out of stock, "Notify Me" |
| PiShop.us | Pi 3 Model A+ (the fallback) | $25.00 | Out of stock, "Notify Me" |
| Adafruit, SparkFun, Vilros | Zero 2 W | $17–21 | Out of stock (earlier rounds) |
| Pimoroni US | Zero 2 W | n/a | Pre-order; page rate-limited |
| Seeed Studio | Zero 2 W kit with header | higher than list (about $23+) | Reported in stock but shipping from China; US and EU warehouses empty (secondary source, Nov 2026) |

- No US seller I could read has the Zero 2 W or the Pi 3A+ in stock today, and no back-in-stock date is published.
- **Compatibility of alternatives:** the Inky Impression 2025 edition works with any 40-pin Pi. Full-size Pis (3, 4, 5) need the included standoffs and booster header so USB ports clear the board; Zero-size Pis plug straight in. The 3A+ was not mentioned by name in any source, so confirm before buying. A full-size Pi is much deeper than a Zero, so a 5×7 frame needs a depth check.
- Raspberry Pi has said it expects supply to improve; no firm date.

## Options

1. **Set up stock alerts** ("Notify Me") at PiShop.us for the Zero 2 W with header, Adafruit (product 6008), and Pi 3A+; buy the Inky later. Cheapest, delays hardware, no schedule cost since software comes first.
2. **Buy the Seeed kit** (China shipping, higher price, uncertain delivery time and tariffs). Not recommended until the delivered price and time are known.
3. **Use a different Pi in stock** (e.g. Pi 4/5, Pi 3B+) at higher cost and depth; requires a deeper frame and more power. Only if the wait is long.

My recommendation: option 1. The concept doc already says to build software and run the true-size mock before buying hardware, so the shortage costs us nothing yet.

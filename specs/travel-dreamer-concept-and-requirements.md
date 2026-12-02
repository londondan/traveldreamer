# Travel Dreamer: Concept & Requirements

Nov 28, 2026 · @Dan

## Concept and goals

Travel Dreamer is an always-on picture frame that shows three tempting flights out of CLT with today's prices on a world map, plus a bold poster for each destination. It exists to spark "let's go there" conversations, not to be a booking tool.

**Goals**

1. Inspire: surface destinations she would not have thought of, presented as something pretty enough to hang on a wall.
2. Inform: show a real, recent round-trip price from CLT so a deal is recognizable at a glance.
3. Zero effort: no app, no login, no buttons required. It just updates itself.
4. Cheap to run: stay inside free API tiers and draw a few watts at most.

**Non-goals (v1)**

- Booking, fare alerts by email or phone, or exact itinerary search.
- Guaranteed-accurate prices. Explore-style prices are cached estimates; the display says "from \~$X" with an as-of time.
- Multiple origin airports or a phone companion app.

## Users and context

| User | Role | What they need |
| --- | --- | --- |
| Dan's wife | Primary viewer | Glanceable inspiration from across the room; prices she can trust enough to start planning |
| Dan | Builder and admin | Simple config (budget, regions, trip length), remote access to fix it, low API cost |
| Guests | Incidental viewers | Looks like decor, not a gadget |

**Where it lives (assumed):** a shelf or wall in a living area, viewed from 1.5 to 3 m, near an outlet, on home Wi-Fi. Viewing distance drives every font-size decision below, so this assumption should be confirmed.

## Layout concept

Keep the two panes, but link them: the right-hand poster always shows the destination whose arc is highlighted on the map, and both advance together. Two panes changing independently would compete for attention and, on e-ink, cost two refreshes instead of one.

&#91;embedded content: Wireframe on a 7.3 in, 800 × 480 panel · destinations and prices are placeholders\]

- **Left pane (480 px):** a static, pre-rendered base map; three arcs from CLT with a price at each endpoint; a 3-row list underneath, because labels on a 480 px world map are tiny.
- **Right pane (320 px):** one poster per destination: city, price, three "known for" icons, flight time, weather. Cycles 1, 2, 3.
- **Two cadences:** prices refresh 1 to 2 times a day; the poster rotates more often from cached data with no API calls.

## Screen design ideas

Treat it as a daily postcard drop, not a fare board: three new picks each morning, each with one reason to go and one number that makes it feel possible. With only \~3 flights a day, the curation and the story matter more than the data volume.

**Glance hierarchy (in order of size):** where (city), how much (price), how far (flight time). Everything else is ambient detail for when she walks up close.

| Idea | What she sees | Why it inspires | Phase |
| --- | --- | --- | --- |
| Spread-out trio | Each day: at least one Europe pick plus two others far from it and from each other, so the arcs fan out across the map | Three arcs in three directions make the map itself the inspiration. Madrid, Lisbon and Barcelona together would read as one trip. | v1 |
| Weather contrast | "41°F in Charlotte, 75°F in Lisbon" | The fastest emotional hook there is, especially in winter. Free via Open-Meteo. | v1 |
| Deal stamp | A red postmark: "22% below usual" | Turns a price into a reason to act. Google's price insights (low, typical or high for a route) could supply this from day one; our own history is the backup. | v2 |
| Season hook | "Cherry blossoms in 6 weeks", "Festival season starts in March" | Gives a when, not just a where. One cached line per destination per month. | v2 |
| Postcard style | Flat, vintage travel-poster look, stamp and postmark with today's date | Matches the 6-color e-ink palette and looks like decor, not a gadget. | v1 |
| QR code to search | Small QR in the corner opening that Google Flights search | Gets her from daydream to real dates in one scan, with no app. | v1 |
| Heart and skip buttons | The Inky Impression has 4 side buttons: next, heart, skip, info | A heart saves the place and biases future picks, so it learns her taste. | v2 |
| Night freeze | Last update of the evening shows the day's favorite and stays (e-ink needs no power to hold an image) | Calm in the bedroom or living room; zero light. | v1 |
| Trip countdown | Once a trip is booked, switch to "Lisbon in 23 days" with the weather there | Keeps the frame useful after it has done its job. | v3 |
| Passport page | Monthly screen: places shown, hearted, and the best deal seen | A small sense of collection and progress. | v3 |

**Pushback:** resist putting more on screen. Of the ideas above, the spread-out trio, weather contrast and QR code give most of the delight for v1; the rest should earn their place after living with it for a few weeks.

## Design tensions

The two-pane vision works on e-ink only if the poster rotates slowly (every 30 to 60 minutes, not every few seconds). That fits a product with \~3 picks a day; it does not fit a slideshow.

| Tension | Why it matters | Recommendation |
| --- | --- | --- |
| Rotating pane on e-ink | Spectra 6 panels have no partial refresh: any change redraws the whole screen with a visible flash, roughly 15 to 30 s (approximate, confirm on hardware). | Rotate every 30 to 60 min, pause overnight. Never animate. |
| Two panes on 7.3 in | 800 × 480 at \~127 ppi; the 320 px poster is only \~6.5 cm wide. City and price need about 32 px or more to read from 2 m; map endpoint labels will be the first to fail. | Mock it at true size on a phone or printout before buying. Fallback: 13.3 in Spectra 6 (1600 × 1200), at a higher price (verify). |
| 6-color palette | Black, white, red, yellow, green, blue only. Photos and AI paintings dither into grain; flat poster art with bold shapes looks great. | Design for flat color. Choose LCD only if real photos are a must. |
| E-ink vs LCD | LCD gives photos and smooth rotation but glows, needs a night schedule, and reads as a screen rather than a print. | E-ink, unless Dan's wife prefers photos. Still Dan's call. |
| Price freshness vs API budget | SerpApi free tier is 250 searches/month. One Explore call returns many destinations at once. | 1 to 2 calls per day; rotation uses cached data only. |

## Making the infographics

Recommendation: start with a templated poster rendered from data (option A), then add one piece of cached hero art per destination (option C). Text should never be baked into generated images, because image models still garble words and prices change daily.

The destination set from CLT is finite (likely 100 to 200 airports), so anything expensive is generated once per destination and cached, not per day.

| Option | How it works | Pros | Cons |
| --- | --- | --- | --- |
| A. Templated render | A fixed layout filled from data: city, price, flight time, weather, 3 icons from an open icon set (e.g. Tabler or Phosphor, MIT-licensed), drawn with Pillow or HTML-to-PNG | Crisp on 6 colors, deterministic, free, prices always correct | Every poster looks alike; design effort up front |
| B. AI-generated poster art | An image model makes a flat "vintage travel poster" per destination; text overlaid by the template | Striking, unique per place | Gradients dither badly on e-ink; small cost per image; landmarks can be wrong; needs a quick human check |
| C. Hybrid (recommended) | A plus a cached illustration slot: AI art, or public-domain vintage posters where they exist | Most of B's wow with A's reliability | Two pipelines to maintain |
| D. Photos | Wikimedia Commons or a stock-photo API | Real places, free or cheap | Poor on 6-color e-ink; licensing and attribution to track. Only sensible on LCD |

**Facts text** ("known for", season hooks): generate once per destination with an LLM, store it, and review the list once. Wikidata gives country, population and coordinates for free.

## Functional requirements

| ID | Requirement | Priority |
| --- | --- | --- |
| F1 | Fetch round-trip fares from CLT to many destinations 1 to 2 times a day | Must |
| F2 | Pick 3 destinations per day to trigger inspiration, not to minimize price. The exact selection method is deferred until we know what the APIs return | Must |
| F3 | Geographic spread: at least one Europe destination every day; the other two far from it and from each other (another part of Europe, Asia, Africa, South America, or elsewhere in North America), so the three arcs leave CLT in clearly different directions. Never three neighbors such as Madrid, Lisbon and Barcelona | Must |
| F4 | Favor destinations priced below their typical level, using Google's price insights where the API provides them, else our own price history | Should |
| F5 | Avoid repeating a destination within a configurable window (e.g. 14 days) | Must |
| F6 | Filter candidates by config: max price, trip length, nonstop or 1-stop, regions to include or exclude | Must |
| F7 | Render the map pane: base map, 3 arcs from CLT, price labels, active arc highlighted | Must |
| F8 | Render the poster pane for the active destination from cached data | Must |
| F9 | Rotate the active destination on a configurable interval; pause in quiet hours | Must |
| F10 | Show an "as of" timestamp and a stale-data marker if the last fetch is over 36 h old | Must |
| F11 | Map the side buttons to next, heart, skip and info; hearts bias future picks | Could |
| F12 | Show current weather at the destination vs Charlotte | Should |
| F13 | Show a QR code linking to the matching flight search | Should |
| F14 | Store every fetched price to build our own history | Should |
| F15 | Trip countdown mode and a monthly summary screen | Could |

| ID | Requirement | Priority |
| --- | --- | --- |
| F16 | Price every fare against one of the family's configured travel windows, never "any dates" | Must |
| F17 | Target the first window at least N days away (minimum booking lead time; default 90 days, configurable) | Must |
| F18 | Show a small "Priced for" label with the window name and dates (e.g. "Priced for Winter break, Jan 24 to 31") in a top corner of the screen | Must |
| F19 | All prices are per person, round trip: query 1 adult with the round-trip type, and label prices "per person, round trip" on screen | Must |

### Travel windows

Prices should match when the family actually travels. There are four windows, editable in config. The exact default dates below are examples, to be set by Dan.

| Window | Default (example dates) |
| --- | --- |
| Winter break | Last week of January (e.g. Jan 24 to 31) |
| Spring | Mid-March (e.g. Mar 14 to 21) |
| Summer | Mid-June (e.g. Jun 13 to 20) |
| Fall | First week of October (e.g. Oct 1 to 8) |

**Target rule: minimum booking lead time.** Price the first window that is at least N days away. The default is N = 90 days (about 3 months), and it is configurable. A family of 5 books months ahead, so this matches the real reasoning better than "skip the next window". It reproduces all three examples: September targets January, November targets March, January targets June.

With the example dates above and N = 90:

| Today | Priced window |
| --- | --- |
| Mar 15 to Jul 3 | Fall (Oct 1) |
| Jul 4 to Oct 26 | Winter break (Jan 24) |
| Oct 27 to Dec 14 | Spring (Mar 14) |
| Dec 15 to Mar 14 | Summer (Jun 13) |

**Edge case:** the switch dates move with N. At N = 90, mid-December flips from Spring to Summer. At N = 105 (3.5 months) that flip comes around Nov 29, so most of December shows June. Pick N by asking: "on Dec 10, which trip are we shopping for?"

**API implications:** Google Flights price insights need an exact `outbound_date` and `return_date`, which come straight from the window. Explore should accept specific dates or a month plus trip length (to verify in Phase 1). Fares for fixed dates will run higher and cover fewer destinations than "cheapest any time", but they will be realistic. Price history and deal scores must compare like with like, so the same destination in the same window.

## Non-functional requirements

| Area | Requirement |
| --- | --- |
| Legibility | City and price readable from 2 m; minimum text height set after a true-size mock |
| Reliability | Unattended for months: auto-start on boot, survive power cuts and Wi-Fi drops, keep the last good screen on any error |
| API budget | At most 250 SerpApi searches a month, with a hard counter that stops fetching at \~90% |
| Cost | Hardware under \~$200; running cost $0 per month on free tiers |
| Power and noise | No fan; a few watts at most; no light at night |
| Maintainability | Config in one file; SSH access; logs rotate; code in a Git repository |
| Privacy | No accounts or tracking; API keys stored only on the device |
| Honesty | Prices labeled "from \~$X" with source and time; never shown as bookable quotes |

## Data sources and data model

Fares come from the SerpApi Google Travel Explore API (`engine=google_travel_explore`, `departure_id=CLT`), with Travelpayouts as a free fallback, per the earlier [hardware and data research](https://claude.ai/artifact/D9zjnM7tK6S9SYV7kwZkfW). Weather comes from Open-Meteo (free, no key). Everything lives in one SQLite file on the device.

**Price-trend signal (to verify in Phase 1).** Explore is the cheap way to see many destinations in one call, but as far as I know it shows a price per destination, not whether that price is low for the route. SerpApi's Google Flights engine returns a `price_insights` block (price level low, typical or high; typical price range; recent price history) per route search ([SerpApi Google Flights API](https://serpapi.com/google-flights-api)). That costs one search per destination, so the likely pattern is: one Explore call to get candidates, then price insights for a short list of about 5. That is \~180 searches a month, inside the 250 free tier but with little slack.

| Table | Key fields | Notes |
| --- | --- | --- |
| `destination` | `iata` (PK), city, country, lat, lon, region, tags | Mostly static; seeded once, grows as new airports appear |
| `destination_content` | `iata`, known\_for (3 items with icon names), season\_hooks (by month), art\_path, reviewed | Generated once per destination and cached |
| `fare_quote` | id, origin, `iata`, price\_usd (per person, round trip), window\_id, depart\_date, return\_date, stops, duration\_min, airline, source, search\_url, fetched\_at | One row per destination per fetch; this is the price history |
| `daily_pick` | date, slot (1 to 3, slot 1 = Europe), region, bearing\_from\_clt, `iata`, `fare_quote_id`, deal\_pct | The 3 chosen for the day; drives repeat-avoidance |
| `feedback` | `iata`, action (heart or skip), at | From the side buttons (F11) |
| `api_usage` | month, provider, calls | Enforces the 250/month budget |

**Added table** `travel_window`: id, name, start\_date, end\_date (or a recurring month and day plus length), sort\_order. Config also holds the window-selection rule (`min_lead_days`, default 90). `daily_pick` gains window\_id, so the display knows what to print in the "Priced for" label.

**Fallback deal score (own history):** `deal_pct = 1 - price / median(price for that destination and window, last 30 days)`, shown only once a destination has at least \~5 observations.

## Architecture sketch

One Python service on the Pi Zero 2 W, run by cron or systemd timers. The Pi only composites pre-made images; nothing heavy (map projection, AI art) runs on its 512 MB of RAM.

1. **Fetch** (1 to 2 times a day): call Explore for CLT, then price insights for a short list; write `fare_quote` rows, bump `api_usage`.
2. **Enrich:** pull weather for candidates; generate content for any new destination (on a laptop or via API, then copied to the Pi).
3. **Select:** apply filters, the below-typical price signal and the geographic-spread rules, write `daily_pick`.
4. **Render** (each rotation): paste arcs and labels onto the cached base map, fill the poster template, output one 800 × 480 PNG.
5. **Display:** quantize to the 6-color palette and push to the panel with Pimoroni's `inky` library; skip the refresh if the image did not change.

Rendering to a PNG first means the whole UI can be designed and tested on a laptop before any hardware arrives.

## Hardware and setup

It runs entirely on its own. After one evening of setup from a laptop, the Pi joins your home Wi-Fi, calls the APIs, renders the image and updates the screen, with no computer involved. Everything is Python, and the recommended kit needs no soldering.

### Bill of materials

| Part | What it does | Approx. cost |
| --- | --- | --- |
| Raspberry Pi Zero 2 WH ("H" = header pre-soldered) | The computer: 4 cores, 512 MB RAM, built-in Wi-Fi. Without the H you solder 40 pins yourself | \~$15 to 20 |
| Pimoroni Inky Impression 7.3 in (Spectra 6) | The screen. Plugs straight onto the Pi's 40-pin header; has 4 side buttons | \~$90 to 110 |
| 32 GB microSD card (A1 or A2 rated, name brand) | The "hard drive": OS, code, SQLite file | \~$10 |
| Official 5 V 2.5 A micro-USB power supply | Power. Weak phone chargers are the most common cause of flaky Pis | \~$10 |
| Shadow-box picture frame or printed stand | Makes it look like decor; the Pi sits behind the screen | \~$10 to 30 |

Total is roughly $135 to 180. Prices are approximate and should be checked at purchase.

### Language and software

- **OS:** Raspberry Pi OS Lite (Debian Linux, no desktop).
- **Language:** Python 3. Libraries: `requests` (APIs), `sqlite3` (built in), `Pillow` (draws the image), `inky` (Pimoroni's driver, talks to the screen over SPI), `qrcode`.
- **Web-app analogy:** it is a cron job that renders a PNG. The "frontend" is one static image pushed to the screen.
- **HTML/CSS rendering** (headless Chromium) would feel familiar, but it is too heavy for 512 MB of RAM. Use Pillow on the Pi, or HTML on a server (option B below).

### First-time setup

1. On the laptop, open Raspberry Pi Imager: pick Pi Zero 2 W and Pi OS Lite (64-bit). In its settings, set hostname (e.g. `traveldreamer`), Wi-Fi name and password, username, and turn on SSH. Write the card.
2. Press the screen onto the Pi's header, insert the card, plug in power. It joins Wi-Fi in a minute or two.
3. From the laptop: `ssh dan@traveldreamer.local`.
4. Run `sudo raspi-config` and enable SPI and I2C (the screen needs them).
5. `git clone` the project, create a virtualenv, `pip install`, and put the SerpApi key in a `.env` file.
6. Run Pimoroni's example script to prove the screen works.
7. Install a systemd service with timers: fetch once a morning, rotate every 45 minutes, start on boot.
8. Close the laptop. From here on it runs unattended.

**Watch out:** the Zero 2 W only does 2.4 GHz Wi-Fi. If your router merges 2.4 and 5 GHz under one name it usually still works; a 5 GHz-only network will not.

### Standalone or server-assisted?

| Option | How it works | Pros | Cons |
| --- | --- | --- | --- |
| A. All on the Pi (recommended) | Pi calls the APIs, renders and displays | One device; nothing to host; works with every other computer off | API key lives on the device; code updates are SSH plus `git pull`; rendering limited to Pillow |
| B. Server renders, Pi displays | A small cloud function or home server builds the PNG; the Pi downloads it on a timer | HTML/CSS and any library; change the design without touching the Pi; key and quota live on the server | A second thing to host and keep alive; possible hosting cost; more moving parts |

The render code is the same Python either way, so starting with A and moving to B later is cheap. During development everything runs on the laptop and writes a PNG you open in an image viewer.

### Running unattended

- **Power cut:** the screen keeps showing the last image with no power (e-ink); on restore the Pi boots and systemd restarts the service.
- **Wi-Fi or API down:** keep showing the last good trio from SQLite; the stale marker appears after 36 h (F10).
- **Quota:** the usage counter stops fetching at \~90% of the monthly 250.
- **SD card corruption:** the main long-term risk for Pis that lose power often. Mitigate with a good card, few writes, optionally a read-only filesystem, and code in Git so a re-flash takes \~20 minutes.
- **Remote access:** SSH at home; Tailscale (free for personal use) if you want to fix it from elsewhere.

### Power and mounting

The Pi Zero 2 W draws roughly 1 W on average (approximate); the e-ink draws power only while refreshing. It needs a wall outlet, so plan the cable route out the back of the frame. Battery power is out of scope for v1: an always-on Pi would drain a practical battery within days.

### Effort and risk for a hardware first-timer

| Step | Effort | Risk |
| --- | --- | --- |
| Assemble Pi and screen | 15 minutes with a pre-soldered header | Low |
| OS, Wi-Fi, SSH | One evening | Medium: Wi-Fi band and `.local` name lookup are the usual snags |
| Software | Most of the project, over several weekends | Low: ordinary Python; web skills transfer |
| Frame and finish | An afternoon | Low |

Unknowns until it is in hand: the real refresh time and colors of the Spectra 6 panel, the exact fields the APIs return, and whether 7.3 in is legible from across the room.

## Milestones

Build software first and buy hardware only after a true-size mock passes the 2 m test, so the screen decision rests on evidence.

1. **Phase 0, decide (1 evening):** answer the open questions below, especially e-ink vs LCD and panel size. Exit: choices recorded here.
2. **Phase 1, data spike (1 weekend):** a script that calls Explore for CLT, stores results in SQLite and prints a spread-out trio, and confirms which price-trend fields each API actually returns. Exit: a week of daily runs within budget.
3. **Phase 2, laptop mock (1 to 2 weekends):** render the full 800 × 480 PNG with templated posters, quantized to 6 colors. Show it to her at true size. Exit: she can read city and price from across the room and likes the look.
4. **Phase 3, hardware bring-up (1 weekend):** Pi Zero 2 W plus panel, timers, auto-start, error fallback. Exit: runs 7 days untouched.
5. **Phase 4, delight (ongoing):** deal stamps once history exists, season hooks, hero art, buttons, then countdown and passport screens. Exit: each feature added only if it survives a few weeks of living with it.

## Open questions

- [ ] Exact dates for the four windows, and whether they shift each year (e.g. school calendar).
- [ ] E-ink poster look or LCD with photos? (Best answered by showing her the Phase 2 mock.)
- [ ] 7.3 in or 13.3 in panel, given the legibility risk of two panes?
- [ ] Where will it hang, and from how far will she usually see it?
- [ ] Trip constraints: max price, nonstop only, number of travelers, cabin class?
- [ ] Any regions or places to exclude, or must-show favorites?
- [ ] Is a QR code and side buttons welcome, or should it be pure decor?
- [ ] Rotation interval and quiet hours (suggested: every 45 min, 10 PM to 7 AM frozen)?
- [ ] Does Explore return any "below typical" signal, or only a price? Can it be limited to a region (e.g. Europe only) so we can guarantee a Europe pick?
- [ ] Is \~180 searches a month for price insights worth it, or is our own price history enough?
- [ ] How do we define "far apart": a minimum distance between destinations, different regions, or different directions out of CLT? (Selection method deferred.)

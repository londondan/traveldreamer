# Travel Dreamer: V0 Requirements

Status: draft for Dan's review, 2026-12-01. Built from the concept doc (`specs/travel-dreamer-concept-and-requirements.md`) and the decisions in `plans/decisions.md` (rounds 1–15). Where this doc and the concept doc disagree, this doc wins; the differences are listed in section 12.

## 1. Goal and finish line

An always-on e-ink frame in the house that shows three inspiring round-trip flights from Charlotte (CLT) with current prices, on a world map plus one poster per destination.

**V0 is done when:**
1. A laptop renders correct 800×480 screens from real fare data (this is already started: `software/prototypes/render_mock.py`).
2. The true-size mock passes the legibility test from 2 m (phone sized to the panel; provisional, see 9).
3. The software runs on the Pi for 7 days untouched, with every scheduled fetch and redraw happening and no manual fixes.

Hardware is bought only after item 2 passes.

## 2. Scope

**In V0:** fetch, selection, hourly rotation, map pane, templated poster pane, weather line, QR code, price history storage, stale marker, quota counter, deploy and recovery basics.

**Not in V0:** side buttons (hearts, skips; they are rear-mounted and unreachable once framed), deal stamp and price insights, season hooks, trip countdown, passport or monthly summary, hero art, push alerts, fallback fare API, live LLM calls, multiple origins.

## 3. Hardware assumptions

| Item | Assumption |
| --- | --- |
| Display | Pimoroni Inky Impression 7.3" (2025 Spectra 6), 800×480, 6 colours (black, white, red, yellow, green, blue), visible area about 160×96 mm, about 28 s per full refresh |
| Computer | **Raspberry Pi Zero WH** (original Zero W, pre-soldered header; single-core 1 GHz ARMv6, 512 MB, 2.4 GHz Wi-Fi), Adafruit 3708, $16. 32-bit Raspberry Pi OS Lite |
| Upgrade path | A Pi Zero 2 W drops in later with no other change (same size and header) |
| Stock | On 2026-12-01 the Zero WH was in stock at Adafruit (45 units); the Zero 2 W was out of stock at Adafruit, SparkFun and PiShop.us, and Digi-Key was unconfirmed. Pi 3A+ was out of stock; full-size Pis are too deep for the frame. Details in `hardware/shopping-list.md` |
| Power | 5 V USB, no battery, no fan |

## 4. Data and fares

| Req | Requirement |
| --- | --- |
| D1 | Source: SerpApi `google_travel_explore`, `departure_id=CLT`, one adult, round trip, exact `outbound_date` and `return_date` of the target window. |
| D2 | One call per region (the API returns North America only without a region). Daily: Europe (`/m/02j9z`) plus 2 rotating regions of Asia (`/m/0j0k`), South America (`/m/06n3y`), Africa (`/m/0dg3n1`) and North America/Caribbean (no area id). About 90 searches a month against the 250 free limit. |
| D3 | Only rows with a price are candidates. Deduplicate by airport code. Filter stops and duration ourselves; the API `stops` filter is unreliable. |
| D4 | Travel windows (all editable in config): Winter Jan 24–31, Spring Mar 14–21, Summer Jun 13–20, Fall Oct 1–8. The target is the first window starting at least 90 days away. On 2026-11-30 that is Spring, Mar 14–21, 2027. |
| D5 | Every fare row is stored (parsed fields: destination, price, window, dates, stops, duration, airline, fetched_at, search URL). Raw JSON is kept 30 days, then pruned nightly. |
| D6 | Weather: Open-Meteo (free, non-commercial, no key): current temperature at the destination and at Charlotte. |
| D7 | Prices are per person, round trip, and are never shown as bookable quotes. |

## 5. Selection

Picks are made once a day at the morning fetch and stay fixed until the next one; later fetches only refresh prices on the same three.

| Req | Requirement |
| --- | --- |
| S1 | Candidates: priced, at most **$1,800** per person, not excluded, not picked in the last **30 days**. All three configurable. |
| S2 | **Exclusions** (editable file `software/config/excluded_countries.json`): US State Department Level 4 countries (24 as of 2026-11-30), plus Russia and Belarus always, plus Mexican airports in the six Level 4 states. Never relaxed. |
| S3 | Each day a Europe day is drawn with probability `p_europe` = **0.8** (tunable toward 0.66). Europe day: two non-Europe picks first, then the Europe pick last; the Europe pick is then **slot 1** and the two others take slots 2 and 3 in the order picked. Non-Europe day: three non-Europe picks, slots in the order picked. |
| S4 | Picks are fully random among valid candidates (no price ranking). |
| S5 | **Spread rule** between every pair of picks: at least **3,500 km** apart, and a bearing gap from CLT of at least 60° for destinations about 2,000 km apart, falling 1° per 60 km further and reaching 0 around 5,600 km. Tunable. |
| S6 | **Fallback ladder** when a trio cannot be completed, in order: the third slot may be any compatible region (e.g. Cairo, Dubai); allow repeats inside the 30-day window; relax the spread rule to distance only; show two picks. Price cap and exclusions never relax. |
| S7 | Destination without cached text is allowed and shows the fallback line (city, country, flight time). |

The prototypes `software/prototypes/spread_rule.py` and `software/prototypes/daily_picker.py` are the reference behaviour (strict rule worked on about 96–99% of simulated days).

## 6. Display

Screen is 800×480: left map pane 480 px wide, right poster pane 320 px.

| Req | Requirement |
| --- | --- |
| R1 | **Map pane:** equirectangular map (Antarctica dropped), a smooth curved arc from CLT to each pick (2 px, active pick 3 px) in red, blue and green by slot, a numbered dot at each destination, then a **3-row list** below with city, country, flight time and price. The active row is inverted. |
| R2 | **Poster pane** (templated, no hero art): colour header with the city (at least 40 px) and country; price (at least 40 px, 80 px in the mock); "per person, round trip" under the price; three "known for" items with Tabler icons; weather line; flight details (duration, stops, airline). Details are at least 16 px. |
| R3 | Top-right label "Priced for <window name>, <dates>". Bottom strip: "Updated <time>"; a small red dot beside it when prices are stale. |
| R4 | **QR code** in a poster corner, about 100 px (the mock is about 80 px; to be tested), opening a Google Flights search for CLT to the destination for the window dates. |
| R5 | Colours: only the six panel colours; flat fills, nearest-colour mapping, no dithering; text drawn without smoothing. |
| R6 | Fonts: Big Shoulders Display and Archivo (SIL OFL). Icons: Tabler (MIT), a fixed vocabulary of about 30; three tags per destination. Licences to be checked before building. |
| R7 | Copy tone: short, warm, concrete (three or four concrete things, no hype). |
| R8 | Layout is a config so a single-pane variant is cheap if 7.3" fails the legibility test. |
| R9 | Skip the panel refresh when the final PNG hash is unchanged. |
| R10 | First boot, before any fetch has succeeded: a "Warming up" poster (same layout, "Fetching your first flights", no prices). |

## 7. Daily schedule (America/New_York, NTP on)

| Time | Screen |
| --- | --- |
| 00:00 | Slot 1 of the current trio (old trio if it is before 03:00) |
| 03:00 | Fetch and pick the new trio; redraw slot 1 of the new trio. If the fetch fails, retry hourly until 11:00 and keep yesterday's trio and prices meanwhile; on success pick and redraw. |
| 07:00 | Slot 2 |
| 08:00 | Slot 3 |
| 09:00–20:00 | Slots 1, 2, 3 repeating, one redraw an hour |
| 20:00 | Slot 3, which stays up through 21:00 to midnight (no redraw) |

About 16 redraws a day. Main viewing windows: 5–8 AM and 9–11 PM. The stale dot appears when prices are older than **36 hours**.

## 8. System

| Req | Requirement |
| --- | --- |
| A1 | Python 3, Pillow, SQLite, systemd timers; everything runs on the Pi. Developed laptop-first: every render writes a PNG; tests use fixtures of real API JSON. |
| A2 | Tables: `destination`, `destination_content`, `fare_quote`, `daily_pick`, `api_usage`, `travel_window`. (`feedback` arrives in V1.) Numbered SQL migrations. |
| A3 | History: parsed fare rows kept forever (about 10–15 MB a year). Deal score needs at least 5 observations for the same destination and window; the stamp itself is V1. |
| A4 | Config in one `config.toml`; secrets in `.env` (git-ignored; `.env.example` committed). CLT origin is fixed in V0 but read from config. |
| A5 | **Quota counter** blocks calls at 225 of 250 per month and logs a warning at 70%. |
| A6 | "Known for" text and icon tags are generated in batches on the laptop (about 150 likely cities), stored in `destination_content`, and reviewed by Dan by skimming a file. No live LLM call on the Pi. |
| A7 | Storage: plain ext4, logs in journald with a size cap, nightly copy of the database as a backup. |
| A8 | Deploy: `git pull` over SSH plus a systemd restart, wrapped in `deploy.sh`. Private GitHub repo, read-only deploy key on the Pi. Remote access via Tailscale only. |
| A9 | Offline or API failure: keep showing the last good trio from SQLite; the stale dot appears after 36 h. |

## 9. Testing and acceptance

**pytest on:** window selection (date table), spread rule, repeat avoidance, quota counter, stale marker; plus a render smoke test (PNG is 800×480 and uses only the six palette colours).

**Test environments.** Logic, render and the full-day simulation run on the laptop. Until the Pi arrives, deployment, systemd timers, timezone and failure drills run in an ARM64 Linux VM on the laptop with the PNG display. Speed, memory, SPI and the panel itself can only be checked on the Zero WH.

**Acceptance for V0:**
1. All pytest tests pass.
2. A full day is simulated on the laptop from fixtures, producing 16 PNGs in the right order.
3. A year-long selection simulation shows three picks on nearly every day, with two-pick days only after every ladder step has failed.
4. The QR code scans from a phone at the printed size.
5. True-size legibility: **passed 2026-12-01 on a paper printout at 160×96 mm** (city and price readable from 4–5 ft, details on a closer look). Still to confirm on the real panel: legibility at the actual spot, real e-ink colours, and that the QR code scans.
6. On the Pi: 7 days with no manual intervention, every scheduled fetch logged, quota under the cap, and no stale dot except on forced failures.

## 10. Risks

| Risk | Handling |
| --- | --- |
| Pi Zero 2 W unavailable | Decided: build on the Zero WH (in stock). It is slower (single core, ARMv6), so measure the render and fetch time on the real board and keep Pillow work light (cache the colour mapping, pre-render the map once). Swap in a Zero 2 W when it returns |
| One API provider, no fallback | The stale marker and last-good-trio behaviour; fallback API is V1 |
| Level 4 and Mexico lists came from secondary sources | Dan to verify against travel.state.gov and refresh by hand |
| 30-day no-repeat nearly exhausts a pool of about 120 destinations from one snapshot | Ladder step 2; should ease with daily data |
| Panel refresh and lifespan at about 16 redraws a day | Measure refresh time once hardware arrives; minimum refresh guidance still unchecked |
| SerpApi key was pasted in chat | Dan to regenerate it after testing |

## 11. Open items to close before or during the build

1. ~~Slot order~~ Closed: Europe is slot 1 on Europe days, so Europe is up overnight, at 5 and 6 AM and 9 AM, and slot 3 (a non-Europe pick) is up for the 9–11 PM window.
2. SerpApi terms on showing fare data on a personal device (concept 1.10) are not yet read.
3. Weather: whether Open-Meteo gives a useful "typical for the month" figure beyond current temperature is not yet confirmed (concept 1.11); V0 shows current temperature only.
4. ~~Icon and font licences~~ Closed 2026-12-02: licence files downloaded and stored with the fonts (SIL OFL 1.1) and icons (MIT).
5. ~~Which Pi~~ Closed: Zero WH, Adafruit 3708 (Zero 2 W later if it comes back). Open: check the Zero WH header against the Inky's fit and the frame depth (hardware plan H13), and confirm 32-bit Pi OS Lite runs Python 3.11 with Pillow and the `inky` library.
6. Frame, mat and wall or shelf (hardware plan H1–H3).

## 12. Differences from the concept doc

| Concept doc | This doc |
| --- | --- |
| One Explore call covers the world | One call per region; Europe plus 2 rotating regions daily |
| F3 at least one Europe pick every day | Europe is a probability (0.8), with a fallback ladder |
| F4 price insights from Google | Dropped from V0; own history only, deal score at 5+ observations |
| F11 side buttons | Out of V0; rear-mounted |
| F5 repeat window 14 days | 30 days |
| Fetch 1–2 times a day | One fetch at 3 AM, hourly retries to 11 AM |
| F9 quiet hours | Hourly rotation, frozen 9 PM–7 AM with two scheduled screens |
| Fixed far-apart 60° bearing | Bearing gap relaxed by distance, 3,500 km floor |
| Travelpayouts fallback | Not built in V0 |

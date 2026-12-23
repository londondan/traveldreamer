# Travel Dreamer: V1 Requirements

Status: draft for Dan's review, 2026-12-06. Builds on `specs/travel-dreamer-v0-requirements.md` (V0 wins wherever this doc is silent) and the "later" items in `plans/decisions.md` and `plans/software-plan.md`. Numbers marked *proposed* are starting points to tune, not decisions.

## 1. Goal and finish line

V0 proved the loop: fetch, pick, draw, rotate. V1 makes the frame **trustworthy on the real panel, smarter about price, and richer to look at, in that order.**

The order matters. Better image fidelity is a V1 item, but it is the last one, and it is gated (section 5, W5). Three things come first because they decide whether the frame is still on the wall in six months:

1. The software has to survive the real Pi Zero W and the real panel, which V0 could only test in a laptop and a VM.
2. A price is only inspiring if it is believable. A deal stamp that says "22% below usual" does that, and it needs price history, whose clock is already running.
3. The poster is only as good as its text. Every destination needs good copy and a clean city name, not the fallback line.

**V1 is done when:**
1. The frame has run 14 days on the real Pi and panel with no manual fix (V0 asked for 7 on the Pi).
2. A deal stamp appears only where there is enough history and is right on a hand-checked sample.
3. No poster shown during the 14 days used the fallback line or a truncated city name.
4. Dan and his wife agree the poster looks better or the same as V0 on the real panel, and the QR code scans from the wall.

## 2. Scope

**In V1:** real-device validation (W1), content and name quality (W2), deal stamp from own history (W3), a second fare source and failure alerts (W4), richer poster content including optional hero art (W5), status page and small ops tools (W6).

**Not in V1:** side buttons, hearts and skips (rear-mounted, unreachable once framed); trip countdown; passport or monthly summary; multiple origins; live LLM calls on the Pi; booking; battery power; a 13.3" panel (revisit only if the 7.3" fails the wall test in W1).

## 3. What V0 left open (inputs to this phase)

| Item | Where it came from | Handling in V1 |
| --- | --- | --- |
| Real panel refresh time, colours, QR scan, wall legibility | V0 acceptance 5, still only checked on paper | W1 |
| Zero W speed and memory with Pillow | V0 risk table | W1, requirement P1 |
| Soldered header fit and frame depth | V0 open item 5 | W1 |
| Known-for text drafted by Claude, not reviewed | `content/known_for.txt` header | W2 |
| 137 destinations have text; the pool is wider | `known_for.txt` vs fare data | W2 |
| SerpApi terms for personal display | V0 open item 2 | Close first, section 9 |
| Open-Meteo "typical for the month" | V0 open item 3 | W5, requirement E2 |
| Overnight "day's favorite" | `plans/software-plan.md` 5.7 | W3, requirement P5 |
| Seasonal sense check (monsoon, extreme heat) | `plans/software-plan.md` 2.7 | W5, requirement E3 |
| What the VM soak found | Soak 2026-12-05 to 12-12 | Read the logs before finalising this doc |

## 4. Workstreams and requirements

### W1. Real-device validation (gate for everything else)

| Req | Requirement |
| --- | --- |
| P1 | Measure on the Zero W and record in `hardware/`: render time, fetch time, peak memory, panel refresh time. *Proposed* budget: one tick under 90 s end to end, memory under 300 MB. If the budget fails, fix (cache the palette map, pre-render the map pane) before adding features. |
| P2 | The `inky` driver runs on 32-bit Pi OS Lite; the panel shows the poster in the true panel colours. Record any palette mapping changes the real colours need (R5 in V0). |
| P3 | Hang it in its real spot for 3 days and re-run the legibility test at the real distance and light. Fix sizes in config, not code (V0 R8). |
| P4 | Scan the QR code from the wall with two phones. If it fails, raise the QR size, the quiet zone, or both. |
| P5 | Choose the overnight screen from observation, not theory: slot 1 (Europe) as in V0, or the best deal once W3 exists. Decision recorded here. |
| P6 | A power cut test and a Wi-Fi-off test on the real Pi (V0 A9). Both recover with no action. |
| P7 | Panel health: log a count of refreshes. Check the vendor's minimum refresh interval and lifetime guidance, and set the redraw schedule against it. |

### W2. Content and name quality

| Req | Requirement |
| --- | --- |
| C1 | **Coverage report** (`python -m traveldreamer.coverage`, built 2026-12-06): destinations priced in the last 30 days that the picker could choose ("eligible") or that are only over the price cap ("priced out"), with no `known_for` line, cheapest first. Target: at least 95% of picks over a month have real text. *Dec 1–2 snapshot: 99 of 99 eligible have text; the six priced-out gaps (Tokyo, Osaka, Chiang Mai, Kathmandu, Banjul, Flores) were drafted. The live pool will differ, so rerun the report after the first live fetches.* |
| C2 | **Batch generation on the laptop** for the missing destinations, in the same format and the same tone rules (V0 R7), merged into `content/known_for.txt` for Dan to skim. Still no live LLM call on the Pi. |
| C3 | Dan reviews the file once. A `reviewed` marker per line lets us tell reviewed copy from drafted copy. |
| C4 | **City names** (built): the content file's name wins; for a destination with no line, provider noise is stripped ("Tromsø Municipality" shows "Tromsø", "Federal Territory of Kuala Lumpur" shows "Kuala Lumpur"; "City" and "Island" are left alone because they can be the real name). A test checks that every name in the content file, and every name in the saved fares, shows in full in both the list row and the poster header, with no ellipsis; the coverage report flags any live name that would be cut off. |
| C5 | Content tests: every line fits its width at the poster font size and every tag exists as an icon (both checked). Added 2026-12-09: no poster repeats an icon tag, hooks included (Nairobi had two `wildlife`; 38 season hooks matched an icon already on their poster and were given a different one). |
| C6 | New icons only if two or more destinations need one that the set lacks (the set is about 33). Same licence rule as V0 R6. |

### W3. Deal stamp and price history

**Correction, 2026-12-06:** the data clock is not running yet. The laptop and the VM soak both fetch with `source = "fixtures"`, which replays the same saved API files, so no destination has ever changed price in the database (checked: 0 of 130). The stamp logic is built and tested on synthetic history, but real history only starts when live SerpApi fetching starts. Each destination then needs 6 days of data before its first stamp (5 earlier days plus the current one). Europe is fetched daily; the other regions about every second day, so expect roughly 6 days for Europe and 10 to 12 for the rest.

| Req | Requirement |
| --- | --- |
| H1 | **Deal score** = `1 - price / median(earlier daily prices for that destination and window, last 30 days)`. One price per day is used (the last stored that day), so hourly refreshes cannot count twice, and today's own price is not in its baseline. It needs at least **5 earlier days** (stricter than V0's "5 observations", which allowed one day refreshed five times). Compare like with like only (same destination, same window). *Built 2026-12-06: `traveldreamer/deals.py`, settings in `[deals]` of `config.toml`.* |
| H2 | **Stamp** shown only when the score is at least **15%** *proposed* below the median: a flat red pill beside "per person, round trip" reading "18% below usual" (whole percent, rounded down). No stamp when there is no signal. Never shown as a guarantee (V0 D7). *Built; threshold is `min_pct` in config.* |
| H3 | A **price-rise note** is not shown in V1 (a negative message does not serve inspiration). The data is still recorded. |
| H4 | Window changes (Spring to Summer around mid-December) start a fresh history for the new window. The stamp for a new window stays off until H1 is met. Do not compare across windows. |
| H5 | **Optional bias:** once a stamp exists, allow it to raise a destination's draw weight (for example ×2 for a stamped candidate) inside the spread rule and the 30-day repeat window. Off by default; V0's fully random choice (S4) stays the baseline until Dan turns it on. |
| H6 | A **history report** command (`python -m traveldreamer.history`, built): for each destination and window, the count, the median, and the latest price. Used to check the stamp by hand on a sample of 10 before the stamp ships. |
| H7 | Retention: parsed fare rows kept forever (V0 A3). **Size check** (built 2026-12-09, `dbsize.py`): a log warning and one phone notice at 80 MB of 100 MB and another at 100 MB (`[storage] max_mb`); `python -m traveldreamer.dbsize` prints the size. |
| H8 | **Google price insights (optional, built, off by default).** One SerpApi `google_flights` search per picked destination per day returns Google's low/typical/high label, typical range and about 60 daily prices for that route and window. When enabled (`google_insights = true` in `[deals]`), the stamp compares the route's price with the median of Google's earlier days (excluding the latest), needing at least 14 earlier points, so it works from day one. The price and its baseline come from the same call. If Google's history is usable, its answer is final, including no stamp; if it is too short or stale (more than 2 days) or for another window, own history (H1) decides. One attempt per destination per day, success or not; it respects the quota hard stop. Cost about 90 searches a month on top of about 90 for regions, so about 180 of 250. First live test 2026-12-06: CLT to LIS, Mar 14 to 21 2027 returned `price_level` typical, typical range $560 to $1,050, 61 daily points, median $784 against $784 today. Response saved as `software/fixtures/google_flights_CLT_LIS.json`. |

### W4. Resilience and alerts

| Req | Requirement |
| --- | --- |
| R1 | **Failure alert** (built 2026-12-09, `alerts.py`): if no fetch has succeeded for 36 hours (the stale dot), one push notice to Dan's phone through ntfy, and another at 72 hours (`[alerts] stale_hours`). Each is sent once per outage; a new outage after a recovery alerts again. No alert for single failures that retry and succeed, none before the first fetch ever, and none when `NTFY_TOPIC` is not in `.env` (the topic name is the secret, so it is never in the repository). A failed send is retried on the next hourly tick and can never stop a tick. Not yet tried against a real phone. |
| R2 | **Fallback fare source:** add a second provider (Travelpayouts, or another that passes the checks below) that is used only when SerpApi fails or the quota counter blocks calls (V0 A5). Before building, confirm CLT coverage, data freshness, terms of use, and whether it takes exact window dates. If it does not take exact dates, show the price with "from" and tag the row `source`; do not mix its rows into the deal score. |
| R3 | **Quota report and hard stop** (built 2026-12-09, `quota.py`). `python -m traveldreamer.quota` prints searches per month (regions, insights, failures, share of the stop) and a month-end projection. The stop cannot be loosened by a config typo: the effective stop is never above 225 (`HARD_CEILING` in code), config can only lower it, and a value that is not a positive whole number is ignored with an error in the log. Phone notices when a month first reaches 70% and 90% of the plan (`[quota] alert_fractions`), plus one when calls stop at the hard stop (added beyond the original text). |
| R4 | Backup restore is tested once: build a fresh Pi image from the repo and the nightly backup, and time it. Target under 30 minutes (concept doc: about 20). |
| R5 | A **read-only status page** over Tailscale only: last fetch, last redraw, current trio, quota used, stale state, disk. No controls. |

### W5. Richer poster (after W1 passes on the real panel)

| Req | Requirement |
| --- | --- |
| E1 | **Season hook** (built 2026-12-06, `content/season_hooks.txt`): one cached line per destination for the month a window starts in (01 Winter, 03 Spring, 06 Summer, 10 Fall), shown in place of the third known-for item only when a line exists; nothing changes otherwise. Lines describe the trip dates ("St Patrick's Day, Mar 17"), never "in 3 weeks". `[display] season_hooks` turns it off. A first seed was drafted by Claude and is unreviewed; it covers about a third of destinations per month, deliberately skipping any fact I was unsure of. |
| E2 | **Typical weather for the window** (built 2026-12-06): `python -m traveldreamer.climate` computes, once on the laptop, the mean daily high and low and the share of rainy days for each destination and each window's dates, from Open-Meteo's free historical archive (ERA5, 2018–2025, CC BY 4.0, non-commercial; coordinates only are sent). Results are stored in `content/typical_weather.txt` (508 figures, 127 destinations, all four windows), so the Pi never calls the service. The poster shows "Usually 51–64°F in March" under the current temperature; `[display] typical_weather` turns it off. Rain share is stored but not shown. The free tier limits calls per minute, so the generator backs off and retries. Rerun it when new destinations appear. |
| E3 | **Seasonal sense check:** a small config table of destination and month pairs that are poor for visiting (monsoon, extreme heat), excluded from candidates in that window. Starts empty; Dan fills it as he notices. It is an exclusion, so it never relaxes (like S2). |
| E4 | **Hero art, optional and gated.** An illustration slot on the poster, one flat image per destination, generated once on the laptop and cached in `assets/`. It ships only if all of these hold: (a) W1 is done and the real panel has been seen; (b) a test of 10 images on the real panel looks better than the templated poster to Dan and his wife; (c) the art uses flat fills in the six panel colours, so no dither is needed (V0 R5); (d) text is never baked into an image; (e) each image is reviewed for wrong landmarks. If any condition fails, V1 ships without it. |
| E4a | **Scene composer** (built 2026-12-10, off by default, `scene.py`, `content/scenes.txt`): instead of generated images, each destination's picture is assembled from drawn parts in the six panel colours from a one-line recipe. Ten cities to start, for the E4 panel test; extended on 2026-12-21 to every city in `known_for.txt` (127), with 29 landmarks and a generator seeded by the airport code that varies where things stand, so cities that share a recipe still differ. The pictured poster drops the item icons and the route line (the QR code covers it) and puts the picture across the top of the pane, which is a different area from the one E5 describes; the price stays above 40 px. |
| E5 | If E4 ships, art covers at most the area now used by icons plus the lower poster block, and the price stays at least 40 px (V0 R2). The templated poster remains the fallback for any destination without art. |
| E6 | Dither policy: flat art uses nearest-colour mapping as in V0. If a photo-like image is ever tried, test the library's palette dither and our own on the real panel, and keep dither off for text and the map. |
| E7 | **Panel preview and map style** (built 2026-12-06). `python -m traveldreamer.preview <png>` writes the screen next to an approximate real-panel version, using Pimoroni's own estimates of the Spectra 6 colours (white about light grey, red brick, blue and green dark). It is for comparing designs, not for matching colours; the real panel decides (P2). The preview showed that the blue and green arcs look almost like the black borders on the white map, so a second map style, `coast` (yellow land, coastlines only, a white edge around the arcs, thicker arcs), is now the default; `[display] map_style = "borders"` returns to the V0 map. Both maps are pre-rendered PNGs (`python -m traveldreamer.basemap`). Heavier 2 px borders were tried and rejected: Europe turned into a black mass. Two softer styles (2026-12-07) have no outline: `soft` fades the shore with a one-pixel checkerboard of land colour in the sea, `softer` adds a sparser second fringe; the eye blends the pattern into a soft edge. Only the flight arcs stay sharp. Unproven on the real panel, so `coast` stays the default until P2. 2026-12-23: the `bold` map (blue sea, green land) was pretty but harder to read, so `coast` is the default again, now with a 3 px smoothed coastline (compared with 2 px, 4 px and a mixed 3/2 px version). The third destination is green on every map except `bold`, where it stays yellow. |
| E8 | **Smoother shapes, no anti-aliasing** (built 2026-12-06). Anti-aliasing was tested and rejected: with only six colours, smoothed edge pixels turn into green fringes (nearest colour) or coloured specks (dithered), and the unsmoothed text is the cleanest. Instead `traveldreamer/smooth.py` draws the map arcs, their white edge, the numbered dots and the list-row circles with the rule "a pixel is on when its centre is inside the shape": even stroke thickness, round ends, perfectly symmetric circles, still only flat panel colours. About 10 ms more per screen on a laptop. Icons are rebuilt from the Tabler SVG sources (`assets/icons/svg/`) at 28 px with 2 px strokes, drawn large and cut to hard black/transparent pixels (`python -m traveldreamer.icons_build`); the poster's known-for rows are 30 px apart to fit them. |

### W6. Ops and tooling

| Req | Requirement |
| --- | --- |
| O1 | `deploy.sh` runs the full test suite after pulling and before restarting (built 2026-12-09). It refuses a checkout with local changes; if the tests fail it puts the checkout back on the commit that was running, restarts nothing, and exits 1, because the hourly timer runs straight from the folder. Tested against a throwaway git pair. |
| O2 | **Screen archive** (built 2026-12-09, `archive.py`): every screen that reaches the panel is saved as a small PNG named `2027-01-10_0900_slot1_LIS-HND-CPT.png` in `data/archive/` and files older than 30 days are deleted by the date in their name (`[archive]` in `config.toml`). `python -m traveldreamer.archive` lists what is kept; `python -m traveldreamer.archive 2027-01-10` makes a contact sheet of one day. A failure to save is logged and never stops a tick. Not part of the nightly database backup. |
| O3 | **Pick-why** (built 2026-12-09, `pickwhy.py`): `python -m traveldreamer.pickwhy [YYYY-MM-DD]` replays a day's pick from the stored fares, the earlier picks and the date's seed, and prints what was on offer, what was ruled out or held back and why, the Europe draw, each ladder step, and whether the replay matches the stored pick. It is a `python -m` command like the others, not a `traveldreamer pick-why` subcommand. Tracing does not change any pick (tested over 40 days). |
| O4 | **Config validation** (built 2026-12-09, `config_check.py`): the tick checks `config.toml` first (bad or overlapping windows, a non-positive price cap, an unknown region or timezone, a bad backend, TOML syntax errors) and on any error runs on the last good copy (`data/config.lastgood.toml`), logs each problem and sends one phone notice. An unknown map style is only a warning. With no good copy the tick stops and the screen keeps its picture. `python -m traveldreamer.config_check` checks the file by hand. |

## 5. Phasing

| Phase | Contents | Gate to start the next |
| --- | --- | --- |
| 1: real device | W1, plus the SerpApi terms check and the VM soak review | 14-day run on the real Pi, P1 to P7 recorded |
| 2: trust | W2 and W3 (coverage report, names, history report, deal stamp); W4 R1 and R5 | C1 target met; stamp checked by hand on 10 cases |
| 3: resilience | W4 R2 to R4, W6 | Fallback tested by forcing a SerpApi failure |
| 4: richness | W5 season hook, weather, sense check; **then** hero art as an experiment | E4 conditions, decided by the real-panel test |

## 6. Acceptance

1. **Tests:** all V0 tests pass. New tests cover: deal score thresholds (4 vs 5 observations, same-day duplicates, window change), name truncation for every content-file name, the alert timing, the fallback source switch, the quota hard stop, and config validation.
2. **Real device:** 14 days, no manual intervention, every scheduled fetch logged, quota under the cap, no stale dot except on forced failures, P1 budget met.
3. **Content:** a month-end coverage report shows at least 95% of picks with real text and zero truncated names.
4. **Deal stamp:** 10 hand-checked cases against the history report agree with the stamp, and no stamp appears with fewer than 5 observations.
5. **Failure drills on the real Pi:** SerpApi blocked, Wi-Fi off, power cut, bad config. Each ends with the last good trio on screen and, where W4 says so, an alert.
6. **Look:** side-by-side on the real panel at the wall, Dan and his wife choose between the V0 poster and any new poster element. A change ships only if it is picked or tied.

## 7. Risks

| Risk | Handling |
| --- | --- |
| Zero W is too slow for the extra drawing | P1 budget first; pre-render, cache; swap in a Zero 2 W if it returns |
| Real panel colours make flat art look muddy | E4 test on the real panel before any art is generated at scale |
| Deal stamp fires on thin data and is wrong | H1 minimum, H4 window reset, H6 hand check before shipping |
| Fallback source prices differ from SerpApi's and confuse the history | Tag by `source`, keep out of the deal score (R2) |
| Generated copy has wrong facts | C3 review; reviewed marker; Dan skims every batch |
| Alert fatigue | R1 fires only at 36 h and 72 h, not on retries |
| Hardware not yet in hand when Phase 1 is meant to start | Phases 2 and 3 can start on the VM; Phase 1 stays the gate for Phase 4 |
| Scope creep from "the frame could also..." | Anything not listed in section 2 waits for a V2 doc after 4 weeks of living with V1 |

## 8. Differences from V0

| V0 | V1 |
| --- | --- |
| Selection fully random (S4) | Still random by default; optional deal weighting (H5) |
| No deal stamp, history stored only | Stamp from own history (H1 to H4) |
| Single provider, last good trio on failure | Fallback provider, alerts at 36 h and 72 h |
| Fallback line allowed for any destination (S7) | Fallback line should be rare (C1 target 95%) |
| Raw API name on screen | Clean display name (C4) |
| Templated poster only | Optional hero art and season hook, gated on the real panel |
| 7 days unattended | 14 days unattended |

## 9. Open items for Dan

1. Read the SerpApi terms on showing fare data on a personal device (V0 open item 2). This blocks nothing in Phase 1 but should close before anything is shared beyond the house.
2. Has the real hardware arrived? If not, Phase 1 waits and Phases 2 and 3 run on the VM.
3. Does the deal stamp threshold feel right at 15%? It is a guess until there is real history.
4. Is hero art something you want to try at all, or should the templated look stay the permanent style? E4 costs most of Phase 4, so say no early if the answer is no.
5. Do you want weighting toward stamped deals (H5), or should picks stay purely random so the frame keeps surprising you?
6. Is a phone alert (R1) welcome, and through which channel?
7. What did the VM soak and the pilot show? Anything annoying, wrong, or missing belongs here before this doc is final.

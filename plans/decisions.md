# Decisions log

Closed questions, with the plan item they resolve. Newest at the bottom.

## 2026-11-30 (round 1)

| Plan item | Decision | Basis |
| --- | --- | --- |
| S2.8 / F16 pricing mode | **Fixed window dates.** Every fare is priced for an actual family travel window; no "cheapest any date" mode. | Dan's choice; matches F16 |
| S1.4 / S3.x regions | **Europe + 2 rotating regions per daily fetch.** One Explore call per region (3 calls/day, about 90 searches/month, 160 spare). Europe always; two of {Asia, South America, Africa, North America/Caribbean} rotate. Area IDs: Europe `/m/02j9z`, Asia `/m/0j0k`, South America `/m/06n3y`, Africa `/m/0dg3n1`; North America is the default call with no area ID. Oceania untested. | Live tests (round 2) |
| S2.4 / F19 travelers | **Per person only**, 1 adult, round trip, as in F19. Label "per person, round trip". | Dan's choice |
| S2.1–2.3 windows | **Doc example windows, N = 90 days.** Winter Jan 24–31, Spring Mar 14–21, Summer Jun 13–20, Fall Oct 1–8; all editable in config. Today (Nov 30, 2026) prices Spring, Mar 14–21, 2027. Years are stored as full dates. | Dan's choice; Dan can edit dates later |
| S1.8 price insights | **Dropped from V0** (does not fit the search budget next to per-region calls). Own history gives the deal score once enough observations exist. | Round 2 findings |
| S1.9 fallback API | Not built in V0. | Round 1 findings |
| Hardware sequencing | Software and true-size mock first; set Pi stock alerts; buy hardware after the 2 m test. | Pi shortage (round 4) |

## Implications to carry into requirements

- Selection works on priced rows only (18–52 usable per region); dedupe by airport code; filter stops and duration ourselves because the API `stops` filter is unreliable.
- Search URL for the QR code is built by us; Explore's `link` is a Google Travel link.
- Heart/skip buttons are out of V0 (rear-mounted, not reachable once framed).
- Design for ~30 s per screen redraw.
- Price history is keyed by destination and window, so each window's data is separate.

## 2026-11-30 (round 2: selection logic)

| Plan item | Decision | Basis |
| --- | --- | --- |
| S9.3 exclusions | **Exclude Russia and Belarus always, plus every country the US State Department currently advises against (Ukraine etc.).** Which levels count (Level 4 only, or Levels 3 and 4) is still open. Stored as an editable exclude list (`excluded_countries`), refreshed by hand from travel.state.gov. | Dan's request. The official page blocks automated reads (bot check), so the list must be pasted or built from a secondary source |
| S3.1 far-apart rule | **Anchor on bearing, relaxed by distance** (the further apart, the smaller the bearing gap needed). Exact numbers still being tuned; see the prototype. | Dan's idea; `software/prototypes/spread_rule.py` |
| S3.x pick order | **Pick the two non-Europe destinations first and Europe last.** The Europe slot then fits whatever was chosen. | Dan's proposal; tested in the prototype |

| S9.3 exclusion levels | **Level 4 only** (24 countries as of 2026-11-30, in `software/config/excluded_countries.json`), plus Russia and Belarus (already on it). Level 3 countries (Colombia, UAE, Israel, Qatar, Kenya and others) stay allowed. | Dan's choice; list from secondary trackers, not the official page |
| S9.3 Mexico | **Exclude Mexican airports in the six Level 4 states** (Colima, Guerrero, Michoacán, Sinaloa, Tamaulipas, Zacatecas), mapped by hand by IATA code in `software/config/excluded_countries.json`. The rest of Mexico stays allowed. | Dan's choice; state list from news sources (last seen Oct 6, 2026), not the official page |

## 2026-11-30 (round 3: scoring and timing)

| Plan item | Decision | Basis |
| --- | --- | --- |
| S3.4 scoring | **Fully random** from priced candidates that pass the filters (no price ranking). Needs a max-price cap to keep out silly fares; value still to set (prototype used $1,500 per person). | Dan's choice |
| S3.6 fallback | **Relax in order:** shrink the far-apart rule, then allow repeats inside the no-repeat window, then show 2 picks with a note. Price cap and exclusions never relax. | Dan's choice |
| S3.7 pick timing | **Fixed each morning.** Later fetches only refresh prices on the same trio. | Dan's choice |
| S3.5 no-repeat window | **30 days** (configurable). Caveat: Europe-last pairing with Middle East/North Africa picks leaves only a few Nordic options, so the repeat rule will relax often on those days. | Dan's choice |

## 2026-11-30 (round 4: price cap and Europe weighting)

| Plan item | Decision | Basis |
| --- | --- | --- |
| S2.5 price cap | **$1,800 per person**, round trip (configurable). | Dan's choice |
| S3.3 Europe weighting | **Europe is a probability, not a guarantee.** Each day a Europe day is drawn with probability `p_europe` (start at **0.8**, tune toward 0.66). Two non-Europe picks first, Europe last. On non-Europe days all three picks are non-Europe, which gives Middle East/North Africa picks a regular home. | Dan's idea; simulated in `software/prototypes/daily_picker.py` |
| S3.6 fallback ladder (updated) | When a Europe day cannot be completed: (1) the third slot may be any compatible destination, e.g. Cairo or Dubai; (2) allow repeats inside the no-repeat window; (3) relax the spread rule to distance only; (4) show two picks. Price cap and exclusions never relax. | Simulated: strict rule works about 96–99% of days |
| S3.1 spread rule (numbers) | Distance floor 3,500 km between any two picks; required bearing gap 60° at 2,000 km, falling 1° per 60 km, zero from about 5,600 km. | Prototype; tune later |

## 2026-11-30 (round 5: display and architecture)

| Plan item | Decision | Basis |
| --- | --- | --- |
| Round 4 numbers | Locked in: $1,800 cap, `p_europe` 0.8 to start, fallback ladder, spread-rule numbers (tunable later). | Dan's choice |
| S5.6 rotation | **Rotate every 60 minutes; frozen 9 PM to 7 AM.** About 14 redraws a day. | Dan's choice |
| S5.7 night screen | Frozen overnight on the day's favorite (proposed: slot 1, or the best deal once history exists). Not yet confirmed. | Open |
| S5.9 / F13 QR code | **Yes: small corner QR on every poster** (~100 px), opening a Google Flights search built from CLT, the destination and the window dates. | Dan's choice |
| S4.1 poster art | **Templated only in V0**: flat layout filled from data, 3 icons from an open-licence set. Hero art in V1. | Dan's choice |
| S0.3 architecture | **All on the Pi.** Developed laptop-first as PNG renders. | Dan's choice |

## 2026-11-30 (round 6: layout and night schedule)

| Plan item | Decision | Basis |
| --- | --- | --- |
| S5.7 night screen (replaces the earlier proposal) | **9 PM to midnight: slot 3 poster. Midnight to 7 AM: slot 1 poster.** Two scheduled redraws overnight; no others. Main viewing windows are 5–8 AM and 9–11 PM. | Dan's choice |
| S5.8 labels | **Top-right "Priced for <window, dates>"; "per person, round trip" under the price; as-of time in the bottom strip; stale marker is a small red dot beside the as-of time.** | Dan's choice |
| S5.2 type sizes | **City and price at least 40 px; details at least 16 px.** Confirm on the printed true-size test. | Dan's choice |
| S5.1 / S5.4 map pane | **Arcs with price dots on the map, plus a 3-row list below** (city and price readable); active row highlighted. | Dan's choice |

## 2026-11-30 (round 7: daily schedule)

| Plan item | Decision | Basis |
| --- | --- | --- |
| Day rollover | **Fetch and pick at 3:00 AM** (margin before the 5 AM viewing window, room for retries). The new trio takes over at that fetch; before it, the old trio is still the current day's. | Dan's choice |
| 7 AM poster | **Slot 2 at 7 AM**, then 3, 1, 2, 3 ... hourly. | Dan's choice |
| Rotation order | **1, 2, 3 repeating.** | Dan's choice |

Resulting day (local time): 00:00 old trio slot 1; 03:00 new trio slot 1 (redraw after fetch); 07:00 slot 2; 08:00 slot 3; then 1, 2, 3 each hour; 20:00 slot 3, which stays up at 21:00 with no redraw and through to midnight. Redraws: 14 (07:00 to 20:00) + 2 overnight = 16 a day. Viewing windows: 5-8 AM shows slot 1 (5, 6), slot 2 (7), slot 3 (8); 9-11 PM shows slot 3.


## 2026-11-30 (round 8: data model, part 1)

| Plan item | Decision | Basis |
| --- | --- | --- |
| S6.3 retention | **Keep parsed fare rows forever, plus 30 days of raw SerpApi JSON** (pruned nightly). | Dan's choice. Estimate: about 10-15 MB a year of rows, about 8 MB of raw JSON at any time; storage is never a concern on a 32 GB card |
| S6.6 SD card | **Plain ext4, logs to RAM or rotated, nightly DB backup copy.** Revisit read-only root only if corruption ever happens. | Dan's choice. Real risk is power-cut corruption, not space or wear |

Confirmed by Dan (round 9): S6.1 doc tables minus `feedback` (added in V1 by migration); S6.2 deal score needs at least 5 observations, stamp itself is V1; S6.4 one `config.toml` plus `.env`; S6.5 numbered SQL migration files. Section 6 is closed.

## 2026-11-30 (round 10: operations and reliability)

| Plan item | Decision | Basis |
| --- | --- | --- |
| S7.1 schedule and retry | **One fetch a day at 3:00 AM; if it fails, retry hourly until 11 AM.** Yesterday's trio and prices stay up meanwhile; when a fetch succeeds, pick the new trio and redraw. | Dan's choice |
| S7.3 stale marker | **Red dot when prices are older than 36 hours.** | Dan's choice |
| S7.4 monitoring | **Tailscale only** (SSH from anywhere). No push alerts in V0; the stale dot is the only alert. | Dan's choice |
| S7.8 first boot | **"Warming up" poster** (same layout, "Fetching your first flights", no prices) until the first fetch succeeds. | Dan's choice |

Confirmed by Dan (round 11): S7.2 quota counter stops at 225 of 250 (90%), warn in the log at 70%; S7.5 deploy by `git pull` over SSH plus a systemd restart via a small `deploy.sh`; S7.6 journald with a size cap; S7.7 America/New_York with NTP on. Section 7 is closed.

## 2026-11-30 (round 12: testing and workflow)

| Plan item | Decision | Basis |
| --- | --- | --- |
| S8.3 Git remote | **Private GitHub repo.** Pi deploys with `git pull` (read-only deploy key). Dan creates the repo and the Pi's access; nothing is pushed or created without his say-so. | Dan's choice |
| S8.2 tests | **Five pytest areas** (window date selection, spread rule, repeat avoidance, quota counter, stale marker) **plus a render smoke test** (PNG is 800x480 and uses only the 6 palette colours). | Dan's choice |
| S8.5 true-size mock test | **Phone sized to 7.3 in** (panel area 160x96 mm), viewed from 2 m with his wife. Caveat: a backlit phone is brighter and higher-contrast than e-ink, so it flatters legibility. Treat a pass as provisional; a paper printout is the stricter check if the phone result is borderline. | Dan's choice |

Confirmed by Dan (round 13): S8.1 laptop-first PNG rendering with fixtures of real API JSON; S8.4 `.env` ignored, `.env.example` committed. Section 8 is closed.

## 2026-11-30 (round 14: content and art)

| Plan item | Decision | Basis |
| --- | --- | --- |
| S4.4 "known for" text | **Generated once per destination and cached forever.** No live LLM call on the Pi: text and 3 icon tags are written in batches on the laptop for the ~150 likeliest cities and stored in `destination_content`. Any destination without content gets a plain fallback line (city, country, flight time) until it is added. Dan skims and fixes the file. | Dan's choice |
| S4.3 / S4.5 icons | **Tabler Icons**, a fixed vocabulary of about 30 (beach, food, castle ...); 3 tags per destination. | Dan's choice |
| S4.7 fonts | **Big Shoulders Display + Archivo**, as in the concept mockups; confirm legibility on the true-size test. | Dan's choice |
| S9.2 tone | **Short, warm, concrete**: three or four concrete things, no hype. | Dan's choice |

| Picks without content | **Allowed.** A destination with no cached text can be picked and shows the fallback line (city, country, flight time). | Dan's choice |

To verify before building: the Tabler (MIT) and the two font (SIL OFL) licences are from memory, not checked against the projects' pages. Section 4 is otherwise closed.

## 2026-11-30 (round 15: rendering leftovers)

| Plan item | Decision | Basis |
| --- | --- | --- |
| S5.3 base map | **Equirectangular, Antarctica dropped** (latitudes about 78 N to 56 S), Natural Earth public-domain outlines, pre-rendered once on the laptop. | Dan's choice; as in the mock |
| S5.4 arcs | **Smooth curves, one colour per slot** (red, blue, green matching the dot and list row); 2 px, active slot 3 px. Curves, not true great circles. | Dan's choice |
| S5.5 quantizing | **Flat fills, nearest of the 6 colours, no dithering**; text drawn without smoothing. Dither only if hero art arrives in V1. | Dan's choice |

Proposed defaults, treated as decided unless Dan objects: S5.10 skip the refresh when the final PNG hash is unchanged; S9.4 origin CLT fixed in V0, stored in config; S5.11 real refresh time is measured once hardware arrives (not a V0 software question). Software-plan questions are now all closed or deferred; the next step is the V0 requirements doc.

## 2026-12-01 (round 16: slot order)

| Plan item | Decision | Basis |
| --- | --- | --- |
| Slot numbering | **Europe is slot 1** on Europe days; the two non-Europe picks are slots 2 and 3 in the order picked. On non-Europe days, slots follow pick order. Europe is therefore on screen overnight, at 5 and 6 AM, and at 9 AM; slot 3 (non-Europe) is up for 9-11 PM. Picking order is unchanged (non-Europe first, Europe last). | Dan's choice; matches concept doc |

## 2026-12-01 (round 17: hardware check and open items)

| Plan item | Finding / decision | Basis |
| --- | --- | --- |
| Inky Impression 7.3" | In stock at PiShop.us, $84.95 (Adafruit out of stock). | Retailer page read 2026-12-01 |
| Pi | Zero 2 W out of stock at Adafruit, SparkFun, PiShop.us; Digi-Key unconfirmed (blocked my read). Pi 3A+ out of stock at PiShop.us. **Zero WH in stock at Adafruit, $16**; proposed as the stop-gap, swappable for a Zero 2 W later. | Retailer pages; Dan to choose |
| SerpApi terms, weather, licences | Closed: see `hardware/shopping-list.md`. | ToS page, Open-Meteo docs, Fontsource and GitHub |
| Frame | Open: FISKBO-size is too shallow; need a deeper 5x7 shadow box. | Dimensions from Adafruit and IKEA listings |

## 2026-12-01 (round 18: true-size legibility test)

| Plan item | Decision | Basis |
| --- | --- | --- |
| H4 / S5.2 legibility gate | **Passed on paper**, at true size (160x96 mm). City and price are easily readable from 4-5 ft and draw the viewer in for a closer look at the details. Type sizes stay as decided (city and price at least 40 px, details at least 16 px). This clears the concept doc's gate to buy hardware. Not tested: the full 2 m (about 6.5 ft) distance, the QR scan, and real e-ink colours. | Dan's test with the printed sheet |

## 2026-12-01 (round 19: purchase decisions)

| Plan item | Decision | Basis |
| --- | --- | --- |
| Legibility gate | **Fully passed**: the QR code on the printout scanned with a phone, and the printout was checked on the wall where the frame will hang. | Dan's tests |
| Pi | **Raspberry Pi Zero WH** (original Zero W with header, Adafruit, $16) because it is in stock; a Zero 2 W can replace it later with no other change. | Dan's choice |
| Order now | Inky Impression 7.3" (PiShop.us), Zero WH and 5 V 2.5 A power supply (Adafruit), 32 GB microSD. Dan places the orders. | Dan |
| Frame | **Deferred.** Dan wants to try a larger, boxier frame with a mat around the panel; interior must be deep enough for the Pi, the display board and the power supply. Choose once the parts arrive and can be measured. | Dan's choice |
| Outlet | There is an outlet behind the frame position; Dan may sink (recess) it into the wall so the plug sits flatter. | Dan |

## 2026-12-02 (round 20: repository)

| Plan item | Decision | Basis |
| --- | --- | --- |
| S8.3 Git remote (replaces round 12) | **Public GitHub repo**, `londondan/traveldreamer`, so it can be shared. The Pi can pull over HTTPS without a deploy key. | Dan's choice |
| Repository layout | **`hardware/`** for selected parts, assembly and installation; **`software/`** for code, tests, config and deploy scripts. Specs and plans stay at the top level. | Dan's choice |

## 2026-12-02 (round 21: finishing the screen)

| Plan item | Decision | Basis |
| --- | --- | --- |
| A6 content storage | "Known for" lines and display names live in `software/content/known_for.txt`, copied into `destination_content` on each run. First draft covers the fixture destinations; **not yet reviewed by Dan**. | Built 2026-12-02 |
| D6 weather | Open-Meteo, read once per scheduled redraw; a reading up to 3 hours old covers an outage, otherwise the line is left off. Credit in the README. | Built 2026-12-02 |


## 2026-12-05 (round 22: computer, replaces the round 19 Pi choice)

| Plan item | Decision | Basis |
| --- | --- | --- |
| Pi | **Raspberry Pi Zero W without header (Adafruit, $15), header soldered by Dan** (2x20, 40 joints). | Zero WH sold out; Dan can solder and prefers the slim build over a Pi 3 B+ |
| Power | Slim flat charger (Nimble Wally Ultra 30W) plus a short USB-C to micro-USB cable proposed; **not yet confirmed**. | Dan wants a minimal profile at the outlet |

## 2026-12-05 (round 23: ordered)

| Plan item | Decision | Basis |
| --- | --- | --- |
| Order | **Ordered:** Pi Zero W, Inky Impression 7.3", a 20 W charger, a USB-C to micro-USB cable. | Dan |
| Power (settles round 22) | **20 W USB-C charger** instead of the proposed 30 W Nimble; model not recorded. Check `vcgencmd get_throttled` after setup. | Dan's choice |
| Also bought | 2x20 header strip; microSD card. | Dan confirmed |

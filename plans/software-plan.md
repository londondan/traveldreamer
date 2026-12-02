# Travel Dreamer: Software Plan (pre-requirements)

Purpose: list every open question we must close before writing the V0 requirements doc. Source: `specs/travel-dreamer-concept-and-requirements.md` and the mockups page.

**How to use:** we go section by section. Each item has a *proposed default* so we can answer "yes, that" quickly. Items marked 🔎 need a web or API check by me; items marked 💬 need Dan's decision. Close an item by writing the answer in the "Decision" line.

## 0. Define V0 itself

| # | Question | Proposed default |
| --- | --- | --- |
| 0.1 💬 | What is V0's finish line? | Laptop-rendered 800×480 PNG from real data, then running on the Pi for 7 days untouched (Phases 1–3 of the concept doc) |
| 0.2 💬 | Which concept-doc features are in V0 vs later? | V0 = F1–F10, F12, F13, F14, F16–F19. Later = buttons/hearts (F11), deal stamp, season hooks, countdown, passport (F15) |
| 0.3 💬 | Where does the code run in V0: all on the Pi (option A) or server-assisted (B)? | A, developed laptop-first |
| 0.4 💬 | Language and tooling | Python 3, Pillow, SQLite, systemd timers, Git repo |

## 1. Data sources (biggest risk; close first)

| # | Question | How to close |
| --- | --- | --- |
| 1.1 🔎 | Does SerpApi `google_travel_explore` accept exact outbound/return dates, or only month + trip length? | Read docs, then one live test call |
| 1.2 🔎 | What fields does Explore return per destination (price, airport code, lat/lon, stops, duration, airline, link)? | Live test call; save raw JSON as a fixture |
| 1.3 🔎 | Does Explore return any "low/typical/high" signal, or only a price? | Live test call |
| 1.4 🔎 | Can Explore be limited by region (e.g. Europe) to guarantee a Europe pick, or must we filter client-side? | Docs + test |
| 1.5 🔎 | Does Explore support 1 adult, round trip, nonstop/1-stop filters, and a max price? | Docs + test |
| 1.6 🔎 | How many destinations does one Explore call return from CLT? Enough candidates for the spread rules? | Test; count results by region |
| 1.7 🔎 | Is the 250 searches/month free tier still current? Does every call (Explore and Flights) count equally? | SerpApi pricing page |
| 1.8 💬 | Is price insights (≈1 search per destination) worth ≈180 calls/month, or start with own history only? | Default: skip in V0, use own history; revisit after 30 days of data |
| 1.9 🔎 | Is Travelpayouts a viable fallback (coverage from CLT, data freshness, terms)? Do we build the fallback in V0? | Check docs; default: do not build it in V0 |
| 1.10 🔎 | Terms of service: is displaying SerpApi/Google fare data on a personal device OK, and is any attribution required? | Read terms |
| 1.11 🔎 | Weather: confirm Open-Meteo gives current temp + a "typical for that month" figure, and rate limits | Docs; one call |
| 1.12 💬 | What do we do on API failure: retry policy, fallback to yesterday's picks? | Default: 3 retries over a few hours, then keep last good trio |

## 2. Travel windows and pricing rules

| # | Question | Proposed default |
| --- | --- | --- |
| 2.1 💬 | Exact dates for the four windows (winter, spring, summer, fall) | Example dates in the concept doc; Dan to confirm |
| 2.2 💬 | Do windows shift year to year (school calendar)? Do we store them as full dates per year or recurring month/day + length? | Full dates per year in config; I add a warning when the next window has no dates |
| 2.3 💬 | Minimum lead time N | 90 days; test the "on Dec 10, what are we shopping for?" question |
| 2.4 💬 | Travelers: the doc says query 1 adult (F19) but the family is 5. Show per-person only, or also "× 5" total? | Per person (as in F19), plus optional small "family of 5 ≈ $X" line. Needs decision |
| 2.5 💬 | Trip filters: max price, nonstop only vs ≤1 stop, cabin (economy assumed), max flight time | Economy, ≤1 stop, no max price initially; look at real data first |
| 2.6 💬 | Include/exclude regions or countries; must-show favorites | None excluded in V0; I suggest a small exclude list for safety/advisory reasons |
| 2.7 💬 | Seasonal sense-check: should we skip destinations that are miserable in the window (monsoon, extreme heat)? | Out of V0; note for later |
| 2.8 🔎 | Do fares for fixed dates give enough destinations under typical filters? (Doc warns coverage drops) | Part of the Phase 1 data spike |

## 3. Selection logic (F2–F6)

| # | Question | Proposed default |
| --- | --- | --- |
| 3.1 💬 | How do we define "far apart"? | Bearing from CLT: the three bearings at least 60° apart, plus a minimum great-circle distance between each pair (e.g. 2,500 km). Needs Dan's call |
| 3.2 💬 | Region taxonomy: use continent + sub-region (e.g. Southern Europe vs Northern Europe) from our own table? | Own `region` column seeded from a country-to-region list |
| 3.3 💬 | Does "at least one Europe pick" always hold, even if all Europe fares are expensive? | Yes, always; pick the best Europe candidate by score |
| 3.4 💬 | Scoring: how do we rank candidates (price vs typical, inspiration tags, novelty)? Random weighted pick among top N? | Weighted random from the top 10 per slot so it never feels like "cheapest" |
| 3.5 💬 | Repeat-avoidance window | 14 days, configurable |
| 3.6 💬 | What if constraints cannot be satisfied (fewer than 3 candidates)? | Relax in order: spread distance, then price cap, then show 2 picks with a note |
| 3.7 💬 | Fixed daily picks or re-picked at each fetch? | Picked once each morning; later fetches only refresh prices on the same trio |
| 3.8 💬 | Do "heart/skip" buttons exist in V0? | No; hardware buttons are wired but unused (see hardware plan) |

## 4. Content and art (posters)

| # | Question | Proposed default |
| --- | --- | --- |
| 4.1 💬 | Poster approach for V0: A (templated only) or C (template + cached hero art)? | A in V0; add hero art in V1 |
| 4.2 💬 | Display type: e-ink only (decided in concept doc) or still open to LCD? | E-ink; confirm after the true-size mock test |
| 4.3 🔎 | Icon set license and picking: Tabler or Phosphor (MIT) | Check licenses, pick one |
| 4.4 💬 | "Known for" text: LLM-generated once per destination, human-reviewed. Who reviews, and how many destinations are in the seed set? | I generate for the top ~150 CLT destinations in one batch; Dan skims |
| 4.5 💬 | Which three "known for" icons, from a fixed vocabulary (beach, food, castle, etc.)? | Fixed vocabulary of ~30 icons |
| 4.6 🔎 | Source for the destination list: all airports reachable from CLT; Wikidata for country, population, coordinates | Check the CLT route list vs what Explore returns |
| 4.7 💬 | Fonts (open-licensed, readable at 2 m on 6 colors) | Big Shoulders Display + Archivo + a mono, as in the mockups; confirm license and legibility on the true-size test |

## 5. Rendering and display

| # | Question | Proposed default |
| --- | --- | --- |
| 5.1 💬 | Layout: 480 px map pane + 320 px poster pane (concept) vs a single-pane alternative if 7.3 in fails the legibility test | Build the two-pane layout; keep layout in a config so a single-pane variant is cheap |
| 5.2 💬 | Minimum type sizes | City and price ≥ 32 px; confirm in the true-size test |
| 5.3 🔎 | Base map: which projection and data (Natural Earth, public domain)? Pre-rendered once on the laptop | Equirectangular or Robinson; arcs as great circles |
| 5.4 💬 | Arc style for e-ink (1-2 px lines vs dashed, color per arc) | Color per arc from the 6-color palette |
| 5.5 🔎 | Quantizing: use the `inky` library's palette dither or our own; how to avoid grain on flat art | Test both on the laptop; flat fills only |
| 5.6 💬 | Rotation interval and quiet hours | 45 min, frozen 10 PM–7 AM; "night freeze" shows the day's favorite |
| 5.7 💬 | What is the "day's favorite" that freezes overnight? | Slot 1 (Europe) unless a pick is the best deal |
| 5.8 💬 | "Priced for" label, "as of" time, stale marker: where each goes and how big (F10, F18) | Top-right label, bottom as-of; stale marker a small red dot |
| 5.9 💬 | QR code: size, content (Google Flights search URL for the window dates), scannability at e-ink resolution | ~100 px; test with a phone |
| 5.10 💬 | Skip the refresh when the image is unchanged | Yes, hash the final PNG |
| 5.11 🔎 | Real refresh time of the panel and whether it can be sped up | Check from the hardware once in hand |

## 6. Data model and storage

| # | Question | Proposed default |
| --- | --- | --- |
| 6.1 💬 | Adopt the concept doc's tables as-is (`destination`, `destination_content`, `fare_quote`, `daily_pick`, `feedback`, `api_usage`, `travel_window`)? | Yes; `feedback` created but unused in V0 |
| 6.2 💬 | Price history must compare like with like (same destination, same window). How many observations before showing a deal score? | ≥5, as in the doc; deal stamp itself is V1 |
| 6.3 💬 | Retention: keep all fare rows forever or prune? | Keep all; volume is tiny |
| 6.4 💬 | Config format (single file) | One `config.toml`; secrets in `.env` |
| 6.5 💬 | Migrations approach | Simple numbered SQL files |
| 6.6 💬 | SD card wear: write-minimizing settings, read-only root later? | Plain ext4 in V0; log to RAM; revisit |

## 7. Operations and reliability

| # | Question | Proposed default |
| --- | --- | --- |
| 7.1 💬 | Schedule: fetch 1×/day (morning) or 2×? | 1×/day at ~5 AM, retry later if it fails |
| 7.2 💬 | Hard quota counter stops at ~90% of 250 (225) | As in the doc; also warn at 70% |
| 7.3 💬 | Error handling: how does the user learn the system is stale or broken? | Stale marker on screen; plus an optional health ping (see 7.4) |
| 7.4 💬 | Remote monitoring: Tailscale only, or also a daily "I'm alive" email/ntfy to Dan? | Tailscale in V0; ntfy push as a nice-to-have |
| 7.5 💬 | Deployment: `git pull` over SSH plus a systemd restart | Yes; a small `deploy.sh` |
| 7.6 💬 | Logging: where and how big | journald with size cap |
| 7.7 💬 | Time zone and DST on the Pi | America/New_York, NTP on |
| 7.8 💬 | Offline boot: what does it show before the first fetch has ever succeeded? | A "Warming up" poster with sample content |

## 8. Testing and development workflow

| # | Question | Proposed default |
| --- | --- | --- |
| 8.1 💬 | Laptop-first dev: everything writes a PNG; fixtures of real API JSON for tests | Yes |
| 8.2 💬 | Tests that matter: window selection (the date table), spread rule, repeat avoidance, quota counter, stale marker | pytest on those five |
| 8.3 💬 | Repo layout, license, where the Git remote lives | Private GitHub repo; Dan to confirm |
| 8.4 💬 | Secrets handling in Git | `.env` ignored; `.env.example` committed |
| 8.5 💬 | How we do the true-size mock test with the wife (printout or phone sized to 7.3 in)? | Print at exact size, hang it where the frame will go |

## 9. Product and privacy questions

| # | Question | Proposed default |
| --- | --- | --- |
| 9.1 💬 | Is a QR code welcome, or should the frame be pure decor? | QR small and in a corner; remove if she dislikes it |
| 9.2 💬 | Tone of copy ("known for", hooks): playful or neutral? | Short, warm, concrete |
| 9.3 💬 | Any sensitive destinations (conflict zones, travel advisories) to filter out? | Exclude Level 4 advisory countries; I check the US State Dept list |
| 9.4 💬 | Does the frame show the origin "CLT" as fixed, or configurable? | Fixed in V0, stored in config |

## Closing order (suggested)

1. **Session A (decisions Dan can make from the armchair):** sections 0, 2, 5.6–5.9, 9.
2. **Session B (I research live):** all 🔎 items in section 1, then 4.3, 4.6, 5.3, 5.5. This will probably need a free SerpApi key; Dan creates the account.
3. **Session C (design logic):** sections 3 and 6, using real API output from Session B.
4. **Then:** I write the V0 requirements doc.

## Inconsistencies noticed in the concept doc (to resolve)

- F19 says query 1 adult, but the family is 5 and "number of travelers" is an open question (2.4).
- Open question "7.3 in or 13.3 in" vs the hardware BOM which already assumes 7.3 in; the 13.3 in panel needs a different driver and likely a different computer (see hardware plan).
- F11 buttons are marked "Could", but they are part of the Inky Impression hardware either way.
- The 36-hour stale threshold assumes a daily fetch; if we fetch once a day and one fetch fails, the marker appears the next evening. Confirm that is the intent.
- Price-insights math (~180/mo) assumes ~5 shortlisted routes per day for 30 days on top of Explore, which leaves little slack inside 250.

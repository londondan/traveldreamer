"""Prototype daily picker: simulates a year of picks from the saved fixtures.

Algorithm (all knobs are CLI flags):
  1. Today's pool = Europe + 2 rotating regions of {asia, southamerica, africa, northamerica}.
  2. Draw a Europe day with probability --p-europe.
  3. Europe day: pick two non-Europe destinations first (random, pairwise rule ok),
     then Europe last (random among compatible, not shown within --no-repeat days).
  4. Non-Europe day: three non-Europe picks, pairwise rule ok.
  5. If a Europe day fails, relax down a ladder:
       L1 Europe slot may be ANY compatible destination (e.g. Cairo, Dubai) - 'relax Europe'
       L2 allow repeats inside the no-repeat window (Europe slot first)
       L3 relax the spread rule to distance-only (3,500 km)
       L4 show only two picks
"""
import argparse, collections, itertools, json, math, random
from pathlib import Path
import spread_rule as s

ROOT = Path(__file__).resolve().parent.parent
CFG = json.load(open(ROOT / "config" / "excluded_countries.json"))
BAD_COUNTRY = set(CFG["level4"]) | set(CFG["aliases"]) | set(CFG["always_exclude"])
BAD_AIRPORT = set(CFG["mexico_level4_states"]["airports"])
MENA = {"Egypt", "Morocco", "United Arab Emirates", "Israel", "Bahrain", "Qatar", "Jordan", "Saudi Arabia",
        "Tunisia", "Oman", "Kuwait", "Algeria"}
ROTATING = ["asia", "southamerica", "africa", "northamerica"]

def pool(max_price):
    out = []
    for d in s.load():
        if d["price"] > max_price or d["dist"] < 1500: continue
        if d["country"] in BAD_COUNTRY or d["code"] in BAD_AIRPORT: continue
        d["mena"] = d["country"] in MENA
        out.append(d)
    return out

def simulate(a, seed):
    rnd = random.Random(seed)
    P = pool(a.max_price)
    strict = s.make_ok(argparse.Namespace(min_km=a.min_km, bmax=a.bmax, bmin=0, km_start=a.km_start,
                                          km_per_deg=a.km_per_deg, fixed60=False))
    loose = s.make_ok(argparse.Namespace(min_km=a.min_km, bmax=0, bmin=0, km_start=0, km_per_deg=1, fixed60=False))
    last = {}  # code -> day last shown
    log = []
    for day in range(a.days):
        regs = rnd.sample(ROTATING, 2)
        today = [d for d in P if d["region"] in regs or d["region"] == "europe"]
        fresh = lambda d: day - last.get(d["code"], -9999) >= a.no_repeat
        non = [d for d in today if d["region"] != "europe" and fresh(d)]
        eu_all = [d for d in today if d["region"] == "europe"]
        europe_day = rnd.random() < a.p_europe
        level, trio = 0, None
        if not europe_day:
            trio = triple(non, strict, rnd)
            if trio is None: europe_day = True  # nothing to show without Europe either; fall through
        if europe_day:
            for lvl in range(1, 6):
                trio = europe_last(lvl, non, eu_all, today, fresh, strict, loose, rnd)
                if trio is not None: level = lvl - 1; break
        if trio is None: level, trio = 5, []
        for d in trio: last[d["code"]] = day
        log.append((level, trio))
    return log

def triple(cands, ok, rnd, tries=200):
    for _ in range(tries):
        if len(cands) < 3: return None
        t = rnd.sample(cands, 3)
        if all(ok(x, y) for x, y in itertools.combinations(t, 2)): return t
    return None

def europe_last(lvl, non, eu_all, today, fresh, strict, loose, rnd, tries=300):
    ok = loose if lvl >= 4 else strict
    nonpool = non if lvl < 3 else [d for d in today if d["region"] != "europe"]
    for _ in range(tries):
        if len(nonpool) < 2: break
        b, c = rnd.sample(nonpool, 2)
        if not ok(b, c): continue
        if lvl == 1:    # strict Europe, fresh
            cands = [e for e in eu_all if fresh(e)]
        elif lvl == 2:  # Europe slot may be any compatible fresh destination
            cands = [e for e in today if e["code"] not in (b["code"], c["code"]) and fresh(e)]
        elif lvl == 3:  # repeats allowed for the third slot
            cands = [e for e in eu_all]
        else:           # relaxed spread rule, repeats allowed, any region
            cands = [e for e in today if e["code"] not in (b["code"], c["code"])]
        cands = [e for e in cands if ok(e, b) and ok(e, c)]
        if cands: return [b, c, rnd.choice(cands)]
    if lvl == 5:
        return rnd.sample(nonpool, 2) if len(nonpool) >= 2 else None
    return None

def report(a):
    N = a.days * a.runs
    lv = collections.Counter(); reg = collections.Counter(); eu_days = mena_days = 0; slotco = collections.Counter()
    used = collections.Counter(); gaps = []
    for r in range(a.runs):
        log = simulate(a, r)
        seen = {}
        for day, (level, trio) in enumerate(log):
            lv[level] += 1
            if any(d["region"] == "europe" for d in trio): eu_days += 1
            if any(d["mena"] for d in trio): mena_days += 1
            for d in trio:
                reg[d["region"]] += 1; used[d["name"]] += 1
                if d["code"] in seen: gaps.append(day - seen[d["code"]])
                seen[d["code"]] = day
    names = {0: "strict (Europe last)", 1: "L1 Europe slot -> any region (relax Europe)", 2: "L2 repeats allowed", 3: "L3 spread relaxed", 4: "L4 spread relaxed+any", 5: "2 picks only"}
    print(f"p_europe={a.p_europe} cap=${a.max_price} no_repeat={a.no_repeat}d  days={N}")
    print(f"  days with >=1 European pick: {100*eu_days/N:.0f}%   days with a Middle East/N.Africa pick: {100*mena_days/N:.0f}%")
    print("  ladder level used: " + ", ".join(f"{k}:{100*v/N:.1f}%" for k, v in sorted(lv.items())))
    tot = sum(reg.values()); print("  pick share by region: " + ", ".join(f"{k} {100*v/tot:.0f}%" for k, v in reg.most_common()))
    print(f"  distinct destinations used per year-run: ~{len(used)}; shortest repeat gap: {min(gaps) if gaps else 'n/a'} days")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--p-europe", type=float, default=0.8); ap.add_argument("--max-price", type=float, default=1800)
    ap.add_argument("--no-repeat", type=int, default=30); ap.add_argument("--days", type=int, default=365)
    ap.add_argument("--runs", type=int, default=20); ap.add_argument("--min-km", type=float, default=3500)
    ap.add_argument("--bmax", type=float, default=60); ap.add_argument("--km-start", type=float, default=2000)
    ap.add_argument("--km-per-deg", type=float, default=60)
    report(ap.parse_args())

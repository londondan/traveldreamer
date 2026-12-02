"""Prototype of the 'far apart' rule (F3) run over saved Explore fixtures.

Rule (tunable): a pair of destinations is OK if
  1. endpoints are >= MIN_KM apart, and
  2. bearing gap from CLT >= required(km), where required falls from
     BEARING_MAX at <= KM_START down to BEARING_MIN, losing 1 degree per KM_PER_DEG km.

Usage: python3 spread_rule.py [--min-km 3500] [--bmax 60] [--bmin 20] [--km-start 2000] [--km-per-deg 200] [--fixed60]
"""
import argparse, collections, itertools, json, math, random
from pathlib import Path

FIX = Path(__file__).resolve().parent.parent / "fixtures"
CLT = (35.2140, -80.9431)
FILES = {"europe": "explore_exact_europe.json", "asia": "explore_exact_asia.json",
         "southamerica": "explore_exact_southamerica.json", "africa": "explore_exact_africa.json",
         "northamerica": "explore_exact_nofilter.json"}

def bearing(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b)); d = lo2 - lo1
    y = math.sin(d) * math.cos(la2)
    x = math.cos(la1) * math.sin(la2) - math.sin(la1) * math.cos(la2) * math.cos(d)
    return (math.degrees(math.atan2(y, x)) + 360) % 360

def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))

def load():
    out, seen = [], set()
    for region, fn in FILES.items():
        for x in json.load(open(FIX / fn))["destinations"]:
            code = (x.get("destination_airport") or {}).get("code")
            if "flight_price" not in x or not code or code in seen:
                continue
            seen.add(code)
            p = (x["gps_coordinates"]["latitude"], x["gps_coordinates"]["longitude"])
            out.append(dict(region=region, name=x["name"], country=x["country"], code=code,
                            price=x["flight_price"], pos=p, brg=bearing(CLT, p), dist=km(CLT, p)))
    return out

def make_ok(a):
    def required(d):
        return max(a.bmin, min(a.bmax, a.bmax - (d - a.km_start) / a.km_per_deg))
    def ok(p, q):
        d = km(p["pos"], q["pos"]); g = abs(p["brg"] - q["brg"]); g = min(g, 360 - g)
        if a.fixed60:
            return g >= 60
        return d >= a.min_km and g >= required(d)
    return ok

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-km", type=float, default=3500); ap.add_argument("--bmax", type=float, default=60)
    ap.add_argument("--bmin", type=float, default=20); ap.add_argument("--km-start", type=float, default=2000)
    ap.add_argument("--km-per-deg", type=float, default=200); ap.add_argument("--fixed60", action="store_true")
    ap.add_argument("--max-price", type=float, default=1500)
    a = ap.parse_args()
    dest = [d for d in load() if d["price"] <= a.max_price and d["dist"] > 1500]  # drop domestic hops
    ok = make_ok(a)
    eu = [d for d in dest if d["region"] == "europe"]
    others = [d for d in dest if d["region"] != "europe"] + eu
    print(f"rule: {'fixed 60deg' if a.fixed60 else vars(a)}")
    print(f"candidates: {len(dest)}  by region: {dict(collections.Counter(d['region'] for d in dest))}")
    trios = []
    for e in eu:
        for b, c in itertools.combinations([d for d in others if d["code"] != e["code"]], 2):
            if ok(e, b) and ok(e, c) and ok(b, c):
                trios.append((e, b, c))
    print(f"valid trios (1 Europe + 2 any): {len(trios)}")
    combos = collections.Counter(tuple(sorted([t[1]["region"], t[2]["region"]])) for t in trios)
    print("share of trios by the two non-anchor regions:")
    for k, v in combos.most_common():
        print(f"  {k[0]:13}+ {k[1]:13} {100*v/len(trios):5.1f}%")
    random.seed(1)
    print("\nexample trios:")
    for e, b, c in random.sample(trios, min(8, len(trios))):
        print("  " + " | ".join(f"{d['name']} ({d['region']}, ${d['price']}, {d['brg']:.0f}deg)" for d in (e, b, c)))
    # which individual destinations get used most/least
    used = collections.Counter(d["name"] for t in trios for d in t)
    print("\nnever usable:", sorted(d["name"] for d in dest if d["name"] not in used)[:15])

if __name__ == "__main__":
    main()

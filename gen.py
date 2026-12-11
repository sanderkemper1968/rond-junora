#!/usr/bin/env python3
"""Bouwt rond-junora.html uit template.html + data/*.json.

- Rijtijd en -afstand vanaf Junora worden via de openbare OSRM-server berekend
  en in data/osrm_cache.json bewaard (alleen nieuwe coördinaten worden opgevraagd).
- Categorie 'actief' = actief_a.json + actief_b.json.
"""
import json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
START = (45.7448, 1.7018)
PEILDATUM = "11 december 2026"
CATS = {
    "golf": ["golf.json"], "todo": ["todo.json"], "musea": ["musea.json"],
    "actief": ["actief_a.json", "actief_b.json"],
    "resto": ["resto.json"], "wijn": ["wijn.json"], "markt": ["markt.json"],
    "strand": ["strand.json"],
}
CACHE_F = os.path.join(DATA, "osrm_cache.json")
cache = json.load(open(CACHE_F)) if os.path.exists(CACHE_F) else {}


def ck(lat, lng):
    return f"{lat:.5f},{lng:.5f}"


def osrm_batch(points):
    coords = ";".join([f"{START[1]},{START[0]}"] + [f"{lng},{lat}" for lat, lng in points])
    url = (f"https://router.project-osrm.org/table/v1/driving/{coords}"
           f"?sources=0&annotations=duration,distance")
    for attempt in range(4):
        try:
            raw = subprocess.run(["curl", "-s", "-m", "60", "-A", "rond-app-builder/1.0", url],
                                 capture_output=True, text=True).stdout
            r = json.loads(raw)
            if r.get("code") == "Ok":
                return r["durations"][0][1:], r["distances"][0][1:]
        except Exception as e:  # noqa
            print("  OSRM-fout, opnieuw:", e)
        time.sleep(3)
    sys.exit("OSRM niet bereikbaar")


def main():
    out, seen = {}, {}
    for cat, files in CATS.items():
        items = []
        for f in files:
            p = os.path.join(DATA, f)
            if not os.path.exists(p):
                print(f"!! ontbreekt: {f}")
                continue
            for b in json.load(open(p, encoding="utf-8")):
                if b["n"] in {x["n"] for x in items}:
                    print(f"  dubbel binnen {cat}: {b['n']}")
                    continue
                items.append(b)
        for b in items:
            b["lat"], b["lng"] = round(float(b["lat"]), 5), round(float(b["lng"]), 5)
            b.setdefault("score", "–")
            if not b.get("score") or b["score"] in ("-", "—"):
                b["score"] = "–"
            for k in [k for k in b if k not in ("n", "plaats", "info", "lat", "lng", "score", "w", "web", "rev", "desc")]:
                del b[k]
            seen.setdefault(b["n"].lower(), []).append(cat)
        out[cat] = items

    todo = [(b["lat"], b["lng"]) for c in out.values() for b in c if ck(b["lat"], b["lng"]) not in cache]
    todo = list(dict.fromkeys(todo))
    print(f"OSRM: {len(todo)} nieuwe punten")
    for i in range(0, len(todo), 80):
        chunk = todo[i:i + 80]
        durs, dists = osrm_batch(chunk)
        for (lat, lng), d, m in zip(chunk, durs, dists):
            cache[ck(lat, lng)] = [d, m]
        time.sleep(1.5)
    json.dump(cache, open(CACHE_F, "w"), indent=0)

    for cat, items in out.items():
        for b in items:
            d, m = cache[ck(b["lat"], b["lng"])]
            if d is None:
                print(f"  geen route: {b['n']}")
                d, m = 0, 0
            b["km"] = round(m / 1000, 1)
            b["min"] = max(1, round(d / 60))
        items.sort(key=lambda b: b["min"])
        if not items:
            continue
        far = [b for b in items if b["min"] > 150]
        print(f"{cat:8s} {len(items):3d} items, {min(b['min'] for b in items)}–{max(b['min'] for b in items)} min"
              + (f"  (>150 min: {', '.join(b['n'] for b in far)})" if far else ""))

    for n, cats in seen.items():
        if len(cats) > 1:
            print(f"  zelfde naam in meerdere tabbladen: {n} → {cats}")

    style = open(os.path.join(HERE, "style.part.css"), encoding="utf-8").read()
    tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    data_js = json.dumps(out, ensure_ascii=False, indent=1).replace("</", "<\\/")
    html = tpl.replace("__STYLE__", style).replace("__PEILDATUM__", PEILDATUM).replace("__DATA__", data_js)
    dst = os.path.join(HERE, "index.html")
    open(dst, "w", encoding="utf-8").write(html)
    print("Geschreven:", dst, f"({sum(len(v) for v in out.values())} plekken)")


if __name__ == "__main__":
    main()

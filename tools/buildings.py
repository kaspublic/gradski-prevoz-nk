"""Preuzima zgrade iz OpenStreetMap-a (Overpass) za Nikšić i pravi buildings.txt.
Svaki red = jedna zgrada, kodirana kao Google polyline (preciznost 1e5), '\\' zamijenjen sa '!'."""
import json, sys, time, urllib.request, urllib.parse

S, W, N, E = 42.750, 18.905, 42.812, 18.995
Q = f'[out:json][timeout:180];way["building"]({S},{W},{N},{E});out geom;'
URLS = ["https://overpass-api.de/api/interpreter",
        "https://overpass.kumi.systems/api/interpreter",
        "https://overpass.private.coffee/api/interpreter"]

def fetch():
    last = None
    for attempt in range(3):
        for u in URLS:
            try:
                req = urllib.request.Request(u, data=urllib.parse.urlencode({"data": Q}).encode(),
                                             headers={"User-Agent": "gradski-prevoz-nk (github.com/kaspublic/gradski-prevoz-nk)"})
                with urllib.request.urlopen(req, timeout=240) as r:
                    return json.load(r)
            except Exception as e:
                last = e; print("fail", u, e, file=sys.stderr)
        time.sleep(20)
    raise SystemExit(f"Overpass nije dostupan: {last}")

def enc_num(v):
    v = ~(v << 1) if v < 0 else (v << 1)
    out = ""
    while v >= 0x20:
        out += chr((0x20 | (v & 0x1f)) + 63); v >>= 5
    return out + chr(v + 63)

def area(pts):
    a = 0
    for i in range(len(pts)):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2

data = fetch()
lines = []
for el in data.get("elements", []):
    g = el.get("geometry")
    if not g or len(g) < 4:
        continue
    pts = [(round(p["lat"] * 1e5), round(p["lon"] * 1e5)) for p in g]
    if pts[0] == pts[-1]:
        pts = pts[:-1]
    ded = [pts[0]] + [p for i, p in enumerate(pts[1:], 1) if p != pts[i - 1]]
    if len(ded) < 3:
        continue
    # površina u m² (1e-5 stepena ≈ 1.11 m lat, 0.82 m lon)
    if area([(p[0] * 1.11, p[1] * 0.82) for p in ded]) < 12:
        continue
    s, pla, plo = "", 0, 0
    for la, lo in ded:
        s += enc_num(la - pla) + enc_num(lo - plo); pla, plo = la, lo
    lines.append(s.replace("\\", "!"))
lines.sort()
open("buildings.txt", "w").write("\n".join(lines) + "\n")
print(len(lines), "zgrada,", sum(map(len, lines)), "bajtova")

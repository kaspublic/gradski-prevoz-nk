"""Preuzima autobuska stajališta iz OpenStreetMap-a za Nikšić u osm_stops.json (za provjeru lokacija)."""
import json, sys, time, urllib.request, urllib.parse
S, W, N, E = 42.745, 18.900, 42.815, 19.000
Q = f'''[out:json][timeout:120];
(node["highway"="bus_stop"]({S},{W},{N},{E});
 node["public_transport"~"platform|stop_position"]({S},{W},{N},{E});
 way["amenity"="bus_station"]({S},{W},{N},{E});
 relation["route"="bus"]({S},{W},{N},{E}););
out tags center;'''
URLS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter",
        "https://overpass.private.coffee/api/interpreter"]
for attempt in range(3):
    for u in URLS:
        try:
            req = urllib.request.Request(u, data=urllib.parse.urlencode({"data": Q}).encode(),
                                         headers={"User-Agent": "gradski-prevoz-nk (github.com/kaspublic/gradski-prevoz-nk)"})
            with urllib.request.urlopen(req, timeout=180) as r:
                d = json.load(r)
            out = []
            for el in d["elements"]:
                c = el.get("center") or {"lat": el.get("lat"), "lon": el.get("lon")}
                out.append({"type": el["type"], "id": el["id"], "lat": c.get("lat"), "lon": c.get("lon"), "tags": el.get("tags", {})})
            json.dump(out, open("tools/osm_stops.json", "w"), ensure_ascii=False, indent=0)
            print(len(out), "objekata"); sys.exit(0)
        except Exception as e:
            print("fail", u, e, file=sys.stderr)
    time.sleep(20)
sys.exit(1)

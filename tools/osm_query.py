"""Pokreće Overpass upit iz tools/query.overpassql i snima rezultat u tools/query_result.json (pomoćni alat)."""
import json, sys, time, urllib.request, urllib.parse
Q = open("tools/query.overpassql").read()
URLS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter",
        "https://overpass.private.coffee/api/interpreter"]
for attempt in range(3):
    for u in URLS:
        try:
            req = urllib.request.Request(u, data=urllib.parse.urlencode({"data": Q}).encode(),
                                         headers={"User-Agent": "gradski-prevoz-nk (github.com/kaspublic/gradski-prevoz-nk)"})
            with urllib.request.urlopen(req, timeout=180) as r:
                d = json.load(r)
            json.dump(d, open("tools/query_result.json", "w"), ensure_ascii=False, indent=0)
            print(len(d.get("elements", [])), "elemenata"); sys.exit(0)
        except Exception as e:
            print("fail", u, e, file=sys.stderr)
    time.sleep(20)
sys.exit(1)

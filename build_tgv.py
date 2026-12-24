"""Télécharge l'open data SNCF (tgvmax) et produit tgv.json pour index.html."""
import csv, collections, json, math, datetime, os, subprocess, sys

W = sys.argv[1] if len(sys.argv) > 1 else "data"
os.makedirs(W, exist_ok=True)
URLS = {
    "all.csv": "https://data.sncf.com/api/explore/v2.1/catalog/datasets/tgvmax/exports/csv?where=od_happy_card%3D%22OUI%22&select=date,train_no,origine_iata,destination_iata,origine,destination,heure_depart,heure_arrivee&delimiter=%3B",
    "stations.csv": "https://raw.githubusercontent.com/trainline-eu/stations/master/stations.csv",
    "fr.geojson": "https://raw.githubusercontent.com/gregoiredavid/france-geojson/master/metropole-version-simplifiee.geojson",
}
for f, u in URLS.items():
    p = os.path.join(W, f)
    if f != "all.csv" and os.path.exists(p) and os.path.getsize(p) > 1000:
        continue
    subprocess.run(["curl", "-sSL", "--fail", "--retry", "3", "-m", "300", "-o", p, u], check=True)

rows = list(csv.DictReader(open(os.path.join(W, "all.csv"), encoding="utf-8-sig"), delimiter=";"))
if len(rows) < 1000:
    sys.exit(f"Trop peu de trains ({len(rows)}), abandon")
co = {}
for r in csv.DictReader(open(os.path.join(W, "stations.csv"), encoding="utf-8"), delimiter=";"):
    if r["sncf_id"] and r["latitude"]:
        co.setdefault(r["sncf_id"], (float(r["latitude"]), float(r["longitude"])))
names = collections.defaultdict(set)
for r in rows:
    names[r["origine"]].add(r["origine_iata"]); names[r["destination"]].add(r["destination_iata"])
sn = sorted(n for n in names if any(i in co for i in names[n]))
idx = {n: i for i, n in enumerate(sn)}
st = []
for n in sn:
    pts = [co[i] for i in names[n] if i in co]
    st.append([n, round(sum(p[0] for p in pts) / len(pts), 4), round(sum(p[1] for p in pts) / len(pts), 4)])
dates = sorted(set(r["date"] for r in rows)); di = {d: i for i, d in enumerate(dates)}
hm = lambda t: int(t[:2]) * 60 + int(t[3:5])
t, seen = [], set()
for r in rows:
    if r["origine"] not in idx or r["destination"] not in idx:
        continue
    k = (r["date"], r["train_no"], r["origine"], r["destination"])
    if k in seen:
        continue
    seen.add(k)
    t += [di[r["date"]], int(r["train_no"]) if r["train_no"].isdigit() else 0, idx[r["origine"]], idx[r["destination"]], hm(r["heure_depart"]), hm(r["heure_arrivee"])]
lats = [s[1] for s in st]; lons = [s[2] for s in st]
g = json.load(open(os.path.join(W, "fr.geojson"), encoding="utf-8"))
geom = g["features"][0]["geometry"] if "features" in g else g["geometry"]
polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
B = dict(lat0=min(41.2, min(lats)) - 0.3, lat1=max(51.2, max(lats)) + 0.3, lon0=min(-5.3, min(lons)) - 0.3, lon1=max(9.7, max(lons)) + 0.3)
K = math.cos(math.radians(46.5))
P = lambda lon, lat: ((lon - B["lon0"]) * K * 100, (B["lat1"] - lat) * 100)
paths = []
for poly in polys:
    pts = [P(*c[:2]) for c in poly[0]][::2]
    if len(pts) >= 4:
        paths.append("M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts) + "Z")
out = dict(fetched=datetime.datetime.now(datetime.timezone.utc).isoformat(), dates=dates, st=st, t=t,
           map=dict(B, K=K, W=round((B["lon1"] - B["lon0"]) * K * 100), H=round((B["lat1"] - B["lat0"]) * 100), path="".join(paths)))
dst = os.path.join(W, "tgv.json")
json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(f"OK {len(t)//6} trains, {len(st)} gares, {len(dates)} jours -> {dst} ({os.path.getsize(dst)} octets)")

"""Reúne lo ya narrado (artefactos de otras ejecuciones) para que una parte no repita nada.
uso: previas.py <carpeta con artefactos> <parte> <partes> <salida>"""
import sys, os, json, glob, shutil
D, k, n, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; os.makedirs(out, exist_ok=True); solo = os.environ.get("SOLO", ""); REH = set(json.load(open("unamuno/rehechas.json")))
L = [(f["id"], f["habla"]) for c in json.load(open("unamuno/libro.json")) for p in c["parrafos"] for f in p["frases"]]; H = dict(L); F = [f for f, _ in L]
if solo: S = set(json.load(open(solo))); F = [f for f in F if f in S]
F = F[len(F) * k // n:len(F) * (k + 1) // n]; R = {}
vale = lambda f, d: d["habla"] == H[f] if "habla" in d else f not in REH   # una toma vale si leyó el texto actual
for d in sorted(glob.glob(f"{D}/**/datos_*.json", recursive=True)):
    try: J = json.load(open(d))
    except ValueError: continue
    for f in F:
        a = f"{os.path.dirname(d)}/{f}.flac"
        if f in J and vale(f, J[f]) and os.path.exists(a) and (f not in R or J[f]["nota"] > R[f]["nota"]): t = max(J[f].get("tomas", 1), R.get(f, {}).get("tomas", 0)); R[f] = dict(J[f], tomas=t); shutil.copy(a, f"{out}/{f}.flac")
json.dump(R, open(f"{out}/datos_{k:03d}.json", "w"), ensure_ascii=False); print(f"aprovechadas {len(R)} de {len(F)}")

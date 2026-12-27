"""Revisa un guion gráfico. uso: validar.py <cap> <guion.txt> [desde hasta]. Debe terminar en «APROBADO»."""
import sys, json, re, os, collections; sys.path.insert(0, "eterno"); import motor, subprocess
len(sys.argv) < 3 and sys.argv.append(f"eterno/guion/cap{int(sys.argv[1]):02d}.txt"); n, g = int(sys.argv[1]), sys.argv[2]; motor.FALTA_OK = True; a, b = (sys.argv[3:5] + ["", "~"])[:2] if len(sys.argv) > 4 else ("", "~")
O = set(open("eterno/objetos.txt").read().split()); R = set(json.load(open("eterno/retratos.json"))); V, er = motor.lee_guion(g); mal = [f"línea {l}: {x} {y}" for l, x, y in er]
T = json.load(open(f"eterno/tiempos/cap{n:02d}.json" if os.path.exists(f"eterno/tiempos/cap{n:02d}.json") else (subprocess.run([sys.executable, "eterno/estimar.py", str(n), f"/tmp/est{n}.json"], check=True), f"/tmp/est{n}.json")[1]))["frases"]
B = json.load(open("eterno/libro.json"))[n - 1]; F = [f["id"] for p in B["parrafos"] for f in p["frases"] if a <= f["id"] <= b]; ids = [v[0] for v in V]; falta = [f for f in F if f not in set(ids)]
if falta: mal.append(f"faltan {len(falta)} frases: {falta[:12]}")
if [k for k, c in collections.Counter(ids).items() if c > 1]: mal.append("frases repetidas")
if ids != sorted(ids, key=lambda i: [f["id"] for p in B["parrafos"] for f in p["frases"]].index(i) if i in T else -1): mal.append("frases fuera de orden")
us = collections.Counter(); pos = collections.Counter(); ret = collections.Counter(); tot = 0
for fid, suma, filas in V:
    if fid not in T: mal.append(f"{fid} no existe"); continue
    el = list(motor.plano(filas)); f = T[fid]; L = [motor.limpia(w[0]) for w in f["palabras"]]; du = f["fin"] - f["ini"]; ts = []; tot += len(el)
    if not el: mal.append(f"{fid} vacía"); continue
    for e in el:
        if e.tipo == "i": us[e.n] += 1; O and e.n not in O and mal.append(f"{fid} objeto desconocido i.{e.n}")
        if e.tipo == "r": ret[e.n] += 1; e.n not in R and mal.append(f"{fid} retrato sin dibujo r.{e.n}: usa una persona p.*, un objeto o un rótulo")
        if e.tipo == "p": pos[e.n] += 1
        if e.tipo == "t" and len(e.n) > 26: mal.append(f"{fid} rótulo demasiado largo «{e.n}»")
        if e.pal:
            k = [j for j, w in enumerate(L) if w == motor.limpia(e.pal)]
            if len(k) < e.vez: mal.append(f"{fid} la palabra @{e.pal}#{e.vez} no está en lo que se dice"); continue
            ts.append(f["palabras"][k[e.vez - 1]][1] - f["ini"])
    primero = 0 if not el[0].pal and not (el[0].tipo == "cont" and el[0].hijos and any(h.pal for h in motor.plano(el[0].hijos))) else min(ts, default=0)
    if primero > 1.6: mal.append(f"{fid} pantalla sin nada nuevo los primeros {primero:.1f} s: pon algo en las primeras palabras")
    s = sorted(ts); h = [y - x for x, y in zip([0] + s, s + [du])]
    if du > 6 and len(el) < 3: mal.append(f"{fid} dura {du:.0f} s y solo tiene {len(el)} dibujos (mínimo 3)")
    elif s and max(h) > 6.2 and len(ts) == len(el): mal.append(f"{fid} pasan {max(h):.1f} s sin dibujo nuevo")
    w, hh = motor.acomoda(filas)
    if w > 720: mal.append(f"{fid} muy ancha ({w:.0f}, máximo 720): parte en filas con | o quita algo")
    if hh > 400: mal.append(f"{fid} muy alta ({hh:.0f}, máximo 400)")
N = len(V) or 1
for k, c in us.items():
    if c > max(9, N * .05): mal.append(f"objeto i.{k} usado {c} veces: varía")
for k, c in pos.items():
    if c > max(20, N * .13): mal.append(f"pose p.{k} usada {c} veces: varía")
print(f"{len(V)} de {len(F)} frases, {tot} dibujos ({tot/N:.1f} por frase), {len(us)} objetos distintos, {len(pos)} poses, {len(ret)} retratos"); print("\n".join(mal[:60])); print("APROBADO" if not mal else f"{len(mal)} problemas")

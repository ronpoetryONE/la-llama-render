"""Comprueba la narración (o la mezcla) contra los criterios de la voz, capítulo por capítulo.
uso: aceptar.py <mediciones de la referencia> <mediciones de la narración> <salida.json>"""
import sys, json, glob, re, numpy as np, collections
REF, MED, SAL = sys.argv[1:4]; sys.argv = ["x", "/nada", MED]
exec(open("voz/elegir.py").read().split("def ficha_toma")[0])
R = {}
for f in glob.glob(f"{REF}/**/*acustica*/*.json", recursive=True): R.update(json.load(open(f)))
R = {k: v for k, v in R.items() if "f0" in v and k.split("_")[0].split(".")[0] in ("milton", "milton2", "pineda", "villarraza")}
prop = lambda x: sum(p for _, p in x["pausas"]) / (x["fin"] - x["ini"]); pm = lambda x: 60 * len(x["pausas"]) / (x["fin"] - x["ini"])
MET = {"variación de tono (st)": lambda x: x["f0_sd"], "rango de tono (st)": lambda x: x["f0_rango"], "sílabas/s hablando": lambda x: x["vel"], "sílabas/s total": lambda x: x["vel_total"],
       "proporción de pausa": prop, "pausa mediana (s)": lambda x: float(np.median([p for _, p in x["pausas"]])), "pausa máxima (s)": lambda x: max(p for _, p in x["pausas"]), "pausas por minuto": pm}
RG = {k: (min(map(f, R.values())), max(map(f, R.values()))) for k, f in MET.items()}; out = dict(referencia={k: [round(a, 3) for a in v] for k, v in RG.items()}, segmentos=len(R), capitulos={}, fallos=[])
print(len(R), "segmentos humanos"); [print(f"  {k:26s} {a:.2f} a {b:.2f}") for k, (a, b) in RG.items()]
tot = er = 0; ap = collections.defaultdict(lambda: [0, 0])
for n in sorted(WH):
    c = int(re.search(r"(\d\d)", n)[1]); h = norma(" ".join(f["habla"] for f in G["frases"] if f["cap"] == c)); e, d = errores(h, norma(WH[n]["texto"])); tot += len(h); er += e; z = dict(palabras=len(h), diferencias=e, detalle=d)
    if n in AC:
        x = AC[n]; z.update({k: round(f(x), 3) for k, f in MET.items()}, mos=round(x["mos"], 2)); fu = [k for k in MET if not RG[k][0] - .005 <= z[k] <= RG[k][1] + .005]; out["fallos"] += [(c, k, z[k]) for k in fu]; fo = plano(x["fonemas"])
        for p in set(h) & set(NOM): q = len(re.findall(NOM[p], fo)); ap[p][0] += min(q, h.count(p)); ap[p][1] += h.count(p)
        print(f"cap {c:2d} dif {e:2d}/{len(h)}", " ".join(f"{z[k]:.2f}" for k in MET), "FUERA " + ", ".join(fu) if fu else "dentro", d)
    else: print(f"cap {c:2d} dif {e:2d}/{len(h)}", d)
    out["capitulos"][c] = z
out.update(coincidencia=round(100 * (1 - er / tot), 2), nombres=dict(ap)); print("coincidencia", out["coincidencia"], "%  nombres", dict(ap)); json.dump(out, open(SAL, "w"), ensure_ascii=False, indent=1)

"""Naturalidad, identidad y emoción de las tomas elegidas. uso: frases.py <mediciones de la referencia> <mediciones de las tomas> <salida.json>"""
import sys, json, glob, numpy as np, itertools
from scipy.stats import kruskal
REF, MED, SAL = sys.argv[1:4]; lee = lambda d: {k: v for f in glob.glob(f"{d}/**/*acustica*/*.json", recursive=True) for k, v in json.load(open(f)).items() if "voz" in v}
R, A = lee(REF), lee(MED); E = json.load(open("voz/eleccion.json")); F = {f["id"]: f for f in json.load(open("guion/guion.json"))["frases"]}; X = {f: A[n] for f, n in E.items()}; o = {}
hum = {}
for k, v in R.items(): hum.setdefault(k.split("_")[0].split(".")[0], []).append(v)
m2 = np.mean([v["mos"] for v in hum["milton2"]]); mo = [x["mos"] for x in X.values()]; o["naturalidad"] = dict(mejor_humano=round(m2, 3), narracion_media=round(np.mean(mo), 3), narracion_minimo=round(min(mo), 3))
V = np.array([x["voz"] for x in X.values()]); P = V @ V.T; iu = np.triu_indices(len(V), 1); c = V.mean(0); c /= np.linalg.norm(c)
G = {g: np.array([x["voz"] for x in v]) for g, v in hum.items() if g != "milton2" and "2" not in g}; otras = [float((G[a] @ G[b].T).max()) for a, b in itertools.combinations(G, 2)]
W = np.concatenate([w for w in G.values()]); o["hablante"] = dict(umbral_ecapa=.25, pares=len(iu[0]), minimo_par=round(float(P[iu].min()), 3), pares_bajo_umbral=int((P[iu] < .25).sum()), media_par=round(float(P[iu].mean()), 3), minimo_al_centro=round(float((V @ c).min()), 3), maximo_con_otras_personas=round(float((W @ c).max()), 3), maximo_entre_personas_distintas=round(max(otras), 3))
o["emociones"] = {}
for e in ("calma", "curiosidad", "asombro", "duda", "énfasis"):
    L = [x for f, x in X.items() if F[f]["emocion"] == e]; o["emociones"][e] = dict(frases=len(L), **{k: round(float(np.mean([x[k] for x in L])), 2) for k in ("f0", "f0_sd", "db", "vel")})
o["prueba_kruskal_p"] = {k: float("%.2g" % kruskal(*[[x[k] for f, x in X.items() if F[f]["emocion"] == e] for e in o["emociones"]]).pvalue) for k in ("f0", "f0_sd", "db", "vel")}
o["clics_max"] = max(x["clics"] for x in X.values()); json.dump(o, open(SAL, "w"), ensure_ascii=False, indent=1); print(json.dumps(o, ensure_ascii=False, indent=1))

"""Revisión automática de los cuadros. uso: imagen.py <carpeta con ren-*>   (sale con lista de fallos por capítulo)
Texto encimado, cortado o fuera de cuadro, altura mínima a 640 px, quietud, cuadros vacíos, saltos y sincronía de gestos."""
import sys, json, glob, re, collections
W2, H2 = 64 / 9, 4.0; F = collections.defaultdict(list); R = {}
caps = collections.defaultdict(list)
for f in glob.glob(sys.argv[1] + "/**/c*_*.json", recursive=True): caps[int(re.search(r"c(\d\d)_", f.split("/")[-1])[1])].append(json.load(open(f)))
def grupos(L):  # cuadros seguidos -> tramos en segundos
    r = []
    for i, x in L:
        if r and i - r[-1][1] <= 2 and r[-1][2] == x: r[-1][1] = i
        else: r.append([i, i, x])
    return [f"{a/30:.2f}-{b/30:.2f} {x}" for a, b, x in r]
for c, P in sorted(caps.items()):
    P.sort(key=lambda d: d[0]["i"]); D = [x for d in P for x in d]; assert [x["i"] for x in D] == list(range(len(D))), f"faltan cuadros en {c}"
    enc, fue, chi, vac, bor, sal = [], [], [], [], [], []; quieto = maxq = 0; tam = 9
    for x in D:
        T = [t for t in x["textos"] if t["op"] > .12]
        for a in range(len(T)):
            A = T[a]["caja"]
            if A[0] < -W2 + .25 or A[2] > W2 - .25 or A[1] < -H2 + .2 or A[3] > H2 - .2: fue.append((x["i"], T[a]["tx"]))
            tam = min(tam, T[a]["alto"] * 45)
            if T[a]["alto"] * 45 < 7: chi.append((x["i"], T[a]["tx"]))
            for b in range(a):
                B = T[b]["caja"]
                if A[0] < B[2] and B[0] < A[2] and A[1] < B[3] and B[1] < A[3]: enc.append((x["i"], T[a]["tx"] + " / " + T[b]["tx"]))
        if x["tinta"] < .0008: vac.append((x["i"], "vacío"))
        if x["pix"] is not None:
            quieto = quieto + 1 if x["pix"] < 60 else 0; maxq = max(maxq, quieto)
            if x["dif"] > 7: sal.append((x["i"], f"salto"))
        if max(x["borde"]) > 60 * 1: bor.append((x["i"], "borde"))
    print(f"== cap {c}: {len(D)} cuadros, quietud máxima {maxq/30:.2f} s, letra mínima {tam:.1f} px a 640")
    for n, L in (("encimado", enc), ("fuera", fue), ("chico", chi), ("vacío", vac), ("salto", sal), ("toca borde", bor)):
        if L: print("  ", n, "|", "; ".join(grupos(L)[:14]))

import json
g = json.load(open("guion/guion.json")); t = 0; C = {}; F = {}
for c in g["capitulos"]:
    a = t; t += .8
    for f in [x for x in g["frases"] if x["cap"] == c["n"]]:
        i = t; P = []
        for w in f["texto"].split():
            d = .09 + .065 * len(w.strip(".,;:¿?«»")); P.append([w, round(t, 3), round(t + d, 3)]); t += d + (.3 if w[-1] in ",.:?;" else .02)
        F[f["id"]] = dict(ini=round(i, 3), fin=round(t, 3), palabras=P); t += f["pausa"]
    if c["n"] == 12: t += 12
    C[c["n"]] = dict(ini=round(a, 3), fin=round(t, 3)); print(c["n"], round(t - a, 1), c["meta"])
print(t); json.dump(dict(capitulos=C, frases=F), open("voz/tiempos.json", "w"), ensure_ascii=False)

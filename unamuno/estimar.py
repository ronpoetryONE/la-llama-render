"""Tiempos provisionales por palabra (hasta que llega la voz medida). uso: estimar.py <cap> <salida>"""
import json, sys
n = int(sys.argv[1]); c = json.load(open("unamuno/libro.json"))[n - 1]; t = 1.; F = {}
for p in c["parrafos"]:
    for f in p["frases"]:
        i = t; W = []
        for w in f["habla"].split(): d = .09 + len(w) * .062; W.append([w, round(t, 3), round(t + d, 3)]); t += d + (.28 if w[-1] in ",;:" else .5 if w[-1] in ".?!" else 0)
        F[f["id"]] = dict(ini=round(i, 3), fin=W[-1][2], palabras=W); t += .1
    t += .7
json.dump(dict(dur=t + 2, frases=F), open(sys.argv[2], "w"), ensure_ascii=False)

"""Clics, ruido de fondo y finales de frase de la narración, comparados con los lectores humanos. uso: limpieza.py <med_ref.json> <med_caps.json> <salida.json>"""
import sys, json, numpy as np, soundfile as sf
H = json.load(open(sys.argv[1])); C = json.load(open(sys.argv[2])); T = json.load(open("voz/tiempos.json"))
H = {k: v for k, v in H.items() if k.split("_")[0] in ("milton", "milton2", "pineda", "villarraza")}
m = lambda D, f: [f(v) for v in D.values()]
cl = lambda v: v["clics"] / v["dur"] * 60; ru = lambda v: v["db"] - v["ruido"]
R = dict(clics_min_humano=[round(min(m(H, cl)), 1), round(max(m(H, cl)), 1)], clics_min_caps=[round(min(m(C, cl)), 1), round(max(m(C, cl)), 1)],
         voz_sobre_ruido_humano=[round(min(m(H, ru)), 1), round(max(m(H, ru)), 1)], voz_sobre_ruido_caps=[round(min(m(C, ru)), 1), round(max(m(C, ru)), 1)])
fin = []; sal = []
for c, v in T["capitulos"].items():
    y, sr = sf.read(f"voz/narracion/cap{int(c):02d}.flac"); y = y.mean(1) if y.ndim > 1 else y; n = int(.02 * sr); e = 10 * np.log10(np.convolve(y ** 2, np.ones(n) / n, "same") + 1e-12)
    fr = sorted((k, f) for k, f in T["frases"].items() if int(k[1:3]) == int(c)); 
    for (k, f), sg in zip(fr, fr[1:] + [None]):
        a, b = f["ini"] - v["ini"], f["fin"] - v["ini"]; tope = np.percentile(e[int(a * sr):int(b * sr)], 95); lim = (sg[1]["ini"] - v["ini"]) if sg else v["fin"] - v["ini"] - .05
        z = e[int(b * sr) - int(.05 * sr):int(min(lim, b + 1.0) * sr)]; fin.append((round(float(tope - z.min()), 1), k))
        # caída más brusca en 5 ms cerca del final: un corte seco cae de golpe desde la voz
        q = e[int((b - .25) * sr):int(min(lim, b + .4) * sr)]; p = int(.02 * sr); d = np.where(q[:-p] > tope - 18, q[:-p] - q[p:], 0); sal.append((round(float(d.max()), 1), k))
R.update(silencio_tras_frase_min=min(fin), caida_20ms=sorted(sal)[-6:]); json.dump(R, open(sys.argv[3], "w"), ensure_ascii=False, indent=1); print(json.dumps(R, ensure_ascii=False))

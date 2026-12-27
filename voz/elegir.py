"""Mide cada toma contra los criterios, conserva la mejor de cada frase y arma la narración con tiempos por palabra.
uso: elegir.py <carpeta de audios> <carpeta de mediciones> [montar <salida.wav>]"""
import sys, json, glob, os, re, unicodedata, difflib, collections, numpy as np
AUD, MED = sys.argv[1:3]; G = json.load(open("guion/guion.json")); F = {f["id"]: f for f in G["frases"]}
def lee(t):
    d = {}
    for f in glob.glob(f"{MED}/**/*{t}*/*.json", recursive=True): d.update(json.load(open(f)))
    return d
AC, WH, AL = lee("acustica"), lee("whisper"), lee("alinear"); RUTA = {os.path.basename(f): f for f in glob.glob(AUD + "/**/*.wav", recursive=True)}
# formas que Whisper escribe distinto y suenan igual
EQ = {"wíner": "wiener", "winer": "wiener", "viner": "wiener", "jainz": "heinz", "hainz": "heinz", "fon": "von", "forster": "foerster", "ferster": "foerster", "niuton": "newton", "autopoyesis": "autopoiesis", "autopoyeticos": "autopoieticos", "be": "b", "ce": "c", "de": "d", "ve": "b", "ouroboro": "uroboro", "eidos": "eidos", "1": "uno", "2": "dos", "3": "tres"}
def norma(x):
    x = "".join(c for c in unicodedata.normalize("NFD", x.lower()) if unicodedata.category(c) != "Mn"); return [EQ.get(w, w) for w in re.findall(r"[a-z0-9]+", x.replace("eleidos", "el eidos"))]
def errores(a, b):
    r = []; n = 0
    for op, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != "equal": r.append((" ".join(a[i:j]), " ".join(b[k:l]))); n += max(j - i, l - k)
    return n, r
# fonemas aceptados de los nombres (el reconocedor usa símbolos IPA)
NOM = {"autopoiesis": r"a(ʊ|u|w)*topo(i|j|ɪ|ʝ|ʎ|dʒ|ɟ|ʒ)+es(i|ɪ)s", "autopoieticos": r"a(ʊ|u|w)*topo(i|j|ɪ|ʝ|ʎ|dʒ|ɟ|ʒ)+etikos", "eidos": r"e(i|j|ɪ)?(ð|d)os", "entelequia": r"entelek(i|j)a", "uroboro": r"u(ɾ|r)o(b|β)o(ɾ|r)o", "foerster": r"f(e|ɛ|ø)(ɾ|r)st((e|ɛ)(ɾ|r)|ɚ)", "von": r"(f|v)(o|ɔ)(n|ɱ|m)", "wiener": r"(w|ɡw|ɣw|u)(i|ɪ)n(e|ɛ)(ɾ|r)", "maturana": r"matu(ɾ|r)ana"}
def plano(f): return "".join(s for s, _, _ in f).replace("ː", "").replace("aʊ", "au").replace("eɪ", "ei").replace("oɪ", "oi")
def ficha_toma(n):
    a, w = AC[n], WH.get(n); f = F[n[:6]]
    if "malo" in a or not w: return None
    e, dif = errores(norma(f["habla"]), norma(w["texto"])); fo = plano(a["fonemas"]); mal = []
    for p in norma(f["habla"]):
        if p in NOM and not re.search(NOM[p], fo): mal.append((p, fo))
    return dict(n=n, err=e, dif=dif, mal=mal, **{k: a[k] for k in ("mos", "f0", "f0_sd", "f0_rango", "db", "vel", "vel_total", "clics", "cola", "pausas", "ini", "fin", "dur", "ruido", "pico", "voz", "silabas")}, al=min((x[2] for x in AL[n]["palabras"]), default=0) if n in AL and "palabras" in AL[n] else 0)
# blancos por emoción, en desvíos respecto de la media del narrador: tono, amplitud de tono, velocidad
OBJ = dict(calma=(-.7, -.6, .0), curiosidad=(.7, .5, .3), asombro=(.1, .3, -.5), duda=(-.2, .1, -.7), énfasis=(.6, .3, -.1))
LENTO = float(os.environ.get('LENTO', .35))   # preferencia por las tomas pausadas
def elige():
    T = collections.defaultdict(list)
    for n in AC:
        x = ficha_toma(n)
        if x: T[n[:6]].append(x)
    V = {}; todas = [x for v in T.values() for x in v]
    # huella de cada frase contra el centro de todas las tomas
    c = np.mean([x["voz"] for x in todas], 0); c /= np.linalg.norm(c)
    m = {k: (np.mean([x[k] for x in todas]), np.std([x[k] for x in todas])) for k in ("f0", "f0_sd", "vel")}
    for f, v in sorted(T.items()):
        o = OBJ[F[f]["emocion"]]
        for x in v:
            x["sim"] = float(np.dot(x["voz"], c)); z = [(x[k] - m[k][0]) / m[k][1] for k in ("f0", "f0_sd", "vel")]
            if F[f]["ritmo"] == "lento": o2 = (o[0], o[1], o[2] - .3)
            else: o2 = o
            larga = max([p for _, p in x["pausas"]], default=0)
            x["habla"] = x["fin"] - x["ini"]; x["lenta"] = (x["habla"] - np.mean([q["fin"] - q["ini"] for q in v])) / (np.std([q["fin"] - q["ini"] for q in v]) + .05)
            x["nota"] = LENTO * min(1.5, x["lenta"]) + 1.6 * x["mos"] + 3 * x["sim"] - .22 * sum(abs(a - b) for a, b in zip(z, o2)) - 1.2 * x["err"] - 2.5 * len(x["mal"]) - .3 * max(0, x["clics"] - 6) / 6 - (1.5 if x["cola"] < .03 else 0) - 2 * max(0, larga - .75) - (1. if x["al"] < .25 else 0) - (.8 if x["pico"] > .99 else 0)
        v.sort(key=lambda x: -x["nota"]); V[f] = v
    return V
if __name__ == "__main__":
    V = elige(); falta = [f for f in F if f not in V]; print("tomas", sum(map(len, V.values())), "frases sin tomas", falta)
    E = {f: v[0] for f, v in V.items()}
    for f, x in E.items():
        if x["err"] or x["mal"] or x["sim"] < .55 or x["al"] < .25: print(f, F[f]["emocion"], f"err {x['err']} {x['dif']} mal {x['mal']} sim {x['sim']:.2f} al {x['al']:.2f} mos {x['mos']:.2f}")
    print("mos medio", round(np.mean([x["mos"] for x in E.values()]), 3), "mínimo", round(min(x["mos"] for x in E.values()), 2), "sim media", round(np.mean([x["sim"] for x in E.values()]), 2))
    for e in OBJ:
        L = [x for f, x in E.items() if F[f]["emocion"] == e]
        if L: print(f"{e:11s}", " ".join(f"{k} {np.mean([x[k] for x in L]):.2f}" for k in ("f0", "f0_sd", "db", "vel", "vel_total", "mos", "sim")))
    json.dump({f: x["n"] for f, x in E.items()}, open("voz/eleccion.json", "w"), indent=1)

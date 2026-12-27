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
    x = "".join(c for c in unicodedata.normalize("NFD", x.lower()) if unicodedata.category(c) != "Mn"); return [EQ.get(w, w) for w in re.findall(r"[a-z0-9]+", x)]
def errores(a, b):
    r = []; n = 0
    for op, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != "equal": r.append((" ".join(a[i:j]), " ".join(b[k:l]))); n += max(j - i, l - k)
    return n, r
# fonemas aceptados de los nombres (el reconocedor usa símbolos IPA)
NOM = {"autopoiesis": r"a(ʊ|u|w)?tθ?opo(i|j|ɪ|ʝ|ʎ|dʒ|ɟ|ʒ)*es(i|ɪ)s", "autopoieticos": r"a(ʊ|u|w)?topo(i|j|ɪ|ʝ|ʎ)*etikos", "eidos": r"e(i|j|ɪ)?(ð|d)os", "entelequia": r"entelek(i|j)a", "uroboro": r"u(ɾ|r)o(b|β)o(ɾ|r)o", "foerster": r"f(e|ɛ|ø)(ɾ|r)st(e|ɛ)(ɾ|r)", "von": r"(f|v)(o|ɔ)(n|ɱ|m)", "wiener": r"(w|ɡw|ɣw|u)(i|ɪ)n(e|ɛ)(ɾ|r)", "maturana": r"matu(ɾ|r)ana"}
def plano(f): return "".join(s for s, _, _ in f).replace("ː", "").replace("aʊ", "au").replace("eɪ", "ei").replace("oɪ", "oi")
def ficha_toma(n):
    a, w = AC[n], WH.get(n); f = F[n[:6]]
    if "malo" in a or not w: return None
    e, dif = errores(norma(f["habla"]), norma(w["texto"])); fo = plano(a["fonemas"]); mal = []
    for p in norma(f["habla"]):
        if p in NOM and not re.search(NOM[p], fo): mal.append((p, fo))
    return dict(n=n, err=e, dif=dif, mal=mal, **{k: a[k] for k in ("mos", "f0", "f0_sd", "f0_rango", "db", "vel", "vel_total", "clics", "cola", "pausas", "ini", "fin", "dur", "ruido", "pico", "voz", "silabas")}, al=min((x[2] for x in AL[n]["palabras"]), default=0) if n in AL and "palabras" in AL[n] else 0)

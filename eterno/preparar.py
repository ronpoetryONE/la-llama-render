"""Parte la traducción en unidades, párrafos y frases (eterno/libro.json) y comprueba que no se pierde ni una palabra."""
import re, json
TIT = ["El plan de este libro", "El hombre de la caverna", "Los profesores y los hombres prehistóricos", "La antigüedad de la civilización", "Dios y la religión comparada", "El hombre y las mitologías", "Los demonios y los filósofos", "La guerra de los dioses y los demonios", "El fin del mundo", "El Dios de la caverna", "Los enigmas del Evangelio", "La historia más extraña del mundo", "El testimonio de los herejes", "La huida del paganismo", "Las cinco muertes de la fe", "El resumen de este libro"]
NO = re.compile(r"(?:^|[\s«(¿¡_])(?:[A-Z]|Mr|Mrs|Dr|Sr|Sra|St|Sto|San|a|C|J|G|K|H)\.$")
def frases(p):
    r = []; a = 0
    for m in re.finditer(r"[.!?…]+[»”)_]*(?=\s)", p):
        sig = p[m.end():].lstrip()[:1]; s = p[a:m.end()]
        if NO.search(re.sub(r"[»”)_]+$", "", s)) or not (sig.isupper() or sig in "¿¡«_("): continue
        r.append(s.strip()); a = m.end()
    if p[a:].strip(): r.append(p[a:].strip())
    return r
def corta(s, n=230):
    """frase larga en trozos por ; : , sin cambiar una letra"""
    if len(s) <= n: return [s]
    m = len(s) / 2; c = [(abs(x.end() - m) - {";": 55, ":": 45, "—": 30}.get(x.group(), 0), x.end()) for x in re.finditer(r"[;:](?=\s)|,(?=\s)|—(?=\s)", s) if 40 < x.end() < len(s) - 40]
    if not c: c = [(abs(x.end() - m), x.end()) for x in re.finditer(r"\s(?=(?:y|que|como|porque|pero|sino|de|en)\s)", s) if 40 < x.end() < len(s) - 40]
    if not c: return [s]
    p = min(c)[1]; return corta(s[:p].strip(), n) + corta(s[p:].strip(), n)
def titulo(p): return len(p) < 75 and p[-1] not in ".!?»…:" and "\n" not in p
if __name__ == "__main__":
    B = []; tot = 0
    for n, tit in enumerate(TIT, 1):
        P = [p for p in open(f"eterno/texto/es/{n:02d}.txt").read().strip().split("\n\n") if p.strip()]; c = dict(n=n, titulo=tit, parrafos=[]); k = 0; h = 9000
        if n == 1: P = ["El hombre eterno", "G. K. Chesterton"] + P
        for p in P:
            ti = titulo(p); ver = "\n" in p
            if ver: L = [y.strip() for y in p.split("\n") if y.strip()]; z = [" / ".join(L[i:i + 2]) for i in range(0, len(L), 2)]
            elif ti: z = [p.strip()]
            else: z = [q for f in frases(p) for q in corta(f)]
            for i in range(len(z) - 1):
                if z[i].count("_") % 2: z[i] += "_"; z[i + 1] = "_" + z[i + 1]
            F = []
            for f in z:
                if ti: h += 1; F.append(dict(id=f"u{n:02d}f{h}", texto=f))
                else: k += 1; F.append(dict(id=f"u{n:02d}f{k:04d}", texto=f))
            assert " ".join(f["texto"] for f in F).replace(" / ", " ").replace("_", "").split() == p.replace("_", "").split(), p[:80]
            tipo = "titulo" if ti else "verso" if ver else "prosa"
            if ti and c["parrafos"] and c["parrafos"][-1]["tipo"] == "titulo": c["parrafos"][-1]["frases"] += F
            else: c["parrafos"].append(dict(tipo=tipo, frases=F))
        B.append(c); f = [x for p in c["parrafos"] for x in p["frases"]]; tot += len(f)
        print(n, tit, len(c["parrafos"]), "párrafos", len(f), "frases", sum(len(x["texto"].split()) for x in f), "palabras; máx", max(len(x["texto"]) for x in f), "| títulos:", [x["texto"] for p in c["parrafos"] if p["tipo"] == "titulo" for x in p["frases"]])
    json.dump(B, open("eterno/libro.json", "w"), ensure_ascii=False, indent=0); print("total", tot, "frases")

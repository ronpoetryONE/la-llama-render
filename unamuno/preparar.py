"""Parte el texto íntegro en capítulos, párrafos y frases. Escribe unamuno/libro.json. Comprueba que no se pierde ni una palabra."""
import re, json
t = open("unamuno/texto/gutenberg59852.txt", encoding="utf-8-sig").read(); L = t.split("\n")
ROM = "I II III IV V VI VII VIII IX X XI".split()
ini = {}
for i, l in enumerate(L):
    if l.strip() in ROM and not L[i + 1].strip() and l.strip() not in ini: ini[l.strip()] = i
cor = [ini[r] for r in ROM] + [next(i for i, l in enumerate(L) if l.strip() == "CONCLUSIÓN")]; fin = next(i for i, l in enumerate(L) if l.strip() == "NOTAS")
NO = re.compile(r"(?:\b(?:Mr|Sr|Sra|Dr|San|S|St|D|P|pág|págs|cap|caps|lib|vol|t|v|vv|núm|art|etc|cf|ob|cit|op|Ob|Op|p|pp|q|e|i|J|A|B|C|E|F|G|H|M|N|R|T|W|sec|ed|Ed|loc|tom|parág|fol|ss|Cor|Rom|Tim|Juan|Mat|Luc|Marc|Hech|Gal|Jo|Io|Purg|Tuscul|Orat|Inf|Col|act|part|vers|esc|scene|lettre|Paneg|Abt|D|ap|Hon|Marc|prop|propositiones|chap|sect|Dial|Gén|Deut|Quaest|Enn|Aug|Hist|gr|obs|II|I|II|III|IV|V|VI|VII|VIII|IX|X|XI|XII|XV|XVII|XX|LX|XL))\.$")
def frases(p):
    r = []; a = 0
    for m in re.finditer(r"[.!?…]+[»”\")\]]*(?:\[\d+\])?[.,;]?(?=\s)", p):
        s = p[a:m.end()].rstrip(",;"); sig = p[m.end():].lstrip()[:1]
        if p[a:m.end()][-1] in ",;" or NO.search(re.sub(r"[»”\"\]]+$|\[\d+\]", "", s)) or (sig and not (sig.isupper() or sig in "¿¡«_(-\"0123456789")): continue
        r.append(s.strip()); a = m.end()
    if p[a:].strip(): r.append(p[a:].strip())
    return r
def corta(s, n=230):
    """frase larga en trozos por ; : , — sin cambiar una letra"""
    if len(s) <= n: return [s]
    c = [(m.end(), m.group()) for m in re.finditer(r"[;:](?=\s)|,(?=\s)|(?<=\w)(?= --)|(?<=--)(?=[ ,])", s)]; m = len(s) / 2
    c = [(abs(p - m) - {";": 55, ":": 45}.get(g, 0), p) for p, g in c if 40 < p < len(s) - 40]
    if not c: c = [(abs(x.end() - m), x.end()) for x in re.finditer(r"\s(?=(?:y|que|como|porque|pero|sino|de|en)\s)", s) if 40 < x.end() < len(s) - 40]
    if not c: return [s]
    p = min(c)[1]; return corta(s[:p].strip(), n) + corta(s[p:].strip(), n)
B = []
for n, (a, b) in enumerate(zip(cor, cor[1:] + [fin]), 1):
    q = "\n".join(L[a + 1:b]).strip("\n"); P = [x for x in re.split(r"\n\s*\n", q) if x.strip()]; caps = dict(n=n, titulo=" ".join(P[0].split()), parrafos=[]); k = 0
    for j, p in enumerate(P[1:], 1):
        ver = bool(re.match(r"\s{4,}", p)) and p.count("\n") > 0; x = " ".join(p.split())
        if re.fullmatch(r"[\*\s]+", x): caps["parrafos"].append(dict(tipo="corte", frases=[])); continue
        z = [y.strip() for y in p.split("\n") if y.strip()] if ver else [c for f in frases(x) for c in corta(f)]
        if ver:   # versos: de dos en dos
            z = [" / ".join(z[i:i + 2]) for i in range(0, len(z), 2)]
        for i in range(len(z) - 1):   # cursiva partida entre dos trozos: se cierra y se vuelve a abrir
            if z[i].count("_") % 2: z[i] += "_"; z[i + 1] = "_" + z[i + 1]
        F = []
        for f in z: k += 1; F.append(dict(id=f"u{n:02d}f{k:04d}", texto=f))
        assert " ".join(f["texto"] for f in F).replace(" / ", " ").replace("_", "").split() == x.replace("_", "").split(), x[:80]
        caps["parrafos"].append(dict(tipo="verso" if ver else "prosa", frases=F))
    B.append(caps)
# portada, títulos y notas del autor
NOT = {int(m.group(1)): " ".join(m.group(2).split()) for m in re.finditer(r"^\[(\d+)\] (.*?)(?=^\[\d+\]|\Z)", "\n".join(L[fin + 1:next(i for i, l in enumerate(L) if l.strip() == "ÍNDICE")]).strip() + "\n", re.S | re.M)}
NUM = "uno dos tres cuatro cinco seis siete ocho nueve diez once".split(); vistas = []
for c in B:
    n = c["n"]; t0 = c["titulo"]; bon = t0[0] + t0[1:].lower().replace("dios a dios", "Dios a Dios").replace("quijote", "Quijote").replace("don ", "Don ")
    c["titulo"] = bon; cab = ([dict(id="u01f9001", texto="Del sentimiento trágico de la vida"), dict(id="u01f9002", texto="Miguel de Unamuno")] if n == 1 else []) + [dict(id=f"u{n:02d}f9003", texto="Conclusión" if n == 12 else f"Capítulo {NUM[n-1]}"), dict(id=f"u{n:02d}f9004", texto=bon)]
    ms = [int(x) for p in c["parrafos"] for f in p["frases"] for x in re.findall(r"\[(\d+)\]", f["texto"])]; vistas += ms
    c["parrafos"].insert(0, dict(tipo="titulo", frases=cab)); k = 9100
    for m in ms:
        Z = [q for f in frases(NOT[m]) for q in corta(f)]; F = []
        for i in range(len(Z) - 1):
            if Z[i].count("_") % 2: Z[i] += "_"; Z[i + 1] = "_" + Z[i + 1]
        for q in Z: k += 1; F.append(dict(id=f"u{n:02d}f{k}", texto=q))
        F[0]["nota"] = m; c["parrafos"].append(dict(tipo="nota", frases=F))
assert sorted(vistas) == sorted(NOT), (sorted(vistas), sorted(NOT))
json.dump(B, open("unamuno/libro.json", "w"), ensure_ascii=False, indent=0)
for c in B:
    f = [x for p in c["parrafos"] for x in p["frases"]]; print(c["n"], c["titulo"], len(c["parrafos"]), "párrafos", len(f), "frases", sum(len(x["texto"].split()) for x in f), "palabras; máx", max(len(x["texto"]) for x in f), "cortas", sum(len(x["texto"]) < 25 for x in f))

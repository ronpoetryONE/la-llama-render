"""Coteja una traducción con su original, párrafo por párrafo. uso: revisa_traduccion.py NN"""
import sys, re
n = int(sys.argv[1]); P = [[p for p in open(f"eterno/texto/{d}/{n:02d}.txt").read().strip().split("\n\n") if p.strip()] for d in ("orig", "es")]; A, B = P; mal = []
if len(A) != len(B): mal.append(f"{len(A)} párrafos en el original y {len(B)} en la traducción")
fr = lambda t: len(re.findall(r"[.!?…]+[»’”\")]*(?=\s|$)", re.sub(r"\b(Mr|Mrs|Dr|St|Sr|Sra|Prof|H|G|K|J|L|W)\.", r"\1", t)))
for i, (a, b) in enumerate(zip(A, B)):
    x, y = len(a.split()), len(b.split()); r = y / x
    if x > 40 and not .86 < r < 1.24: mal.append(f"párrafo {i+1}: {x} palabras -> {y} (x{r:.2f}): ¿falta o sobra algo? «{b[:50]}»")
    if x > 40 and abs(fr(a) - fr(b)) > max(2, .3 * fr(a)): mal.append(f"párrafo {i+1}: {fr(a)} frases -> {fr(b)}")
    if a.count("\n") != b.count("\n"): mal.append(f"párrafo {i+1}: versos {a.count(chr(10))+1} -> {b.count(chr(10))+1}")
    for c, d in ("«»", "()", "¿?", "¡!"):
        if b.count(c) != b.count(d): mal.append(f"párrafo {i+1}: {c}{d} sin pareja")
    if b.count("_") % 2: mal.append(f"párrafo {i+1}: cursiva sin cerrar")
t = " ".join(B); w = len(t.split())
for m in re.finditer(r"[\"“”‘’]|\b(vosotros|vuestr\w+|os)\b|\d+|\b(the|and|which|that)\b|N\. del T", t): mal.append("revisar: …" + t[max(0, m.start() - 30):m.end() + 30] + "…")
S = [s for s in re.split(r"(?<=[.!?…»])\s+(?=[A-ZÁÉÍÓÚ¿¡«])", t)]
for s in S:
    if len(re.findall(r"\w{3,}mente\b", s)) > 2: mal.append("muchos -mente: " + s[:90])
print(f"unidad {n}: {len(B)} párrafos, {len(' '.join(A).split())} -> {w} palabras, frase más larga {max(len(s.split()) for s in S)}, «ser» pasivo {len(re.findall(r'\\b(fue|fueron|era|eran|es|son|sido) \\w+[ai]d[oa]s?\\b', t))}, -mente {len(re.findall(r'\\w{3,}mente\\b', t))}, su/sus {len(re.findall(r'\\bsus?\\b', t))}")
print("\n".join(mal[:40])); print("APROBADO" if not mal else f"{len(mal)} avisos")

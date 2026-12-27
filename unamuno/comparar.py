"""Compara lo que se debía decir con lo que se oyó, por sonido y no por ortografía. Las palabras de otras lenguas y los nombres extranjeros se juzgan aparte (alineación)."""
import re, unicodedata, difflib
from num2words import num2words
def rn(x):
    q = [dict(i=1, v=5, x=10, l=50, c=100)[c] for c in x]; return sum(-v if v < w else v for v, w in zip(q, q[1:] + [0]))
def limpia(x): return "".join(c for c in unicodedata.normalize("NFD", x.lower().replace("ñ", "ny")) if unicodedata.category(c) != "Mn")
def son(w):
    w = limpia(w); w = re.sub(r"(?<!c)h", "", w)
    for a, b in (("ph", "f"), ("qu", "k"), ("ce", "se"), ("ci", "si"), ("ge", "je"), ("gi", "ji"), ("gue", "ge"), ("gui", "gi"), ("ch", "C"), ("c", "k"), ("z", "s"), ("v", "b"), ("ll", "y"), ("x", "s"), ("w", "u"), ("ps", "s")): w = w.replace(a, b)
    w = re.sub(r"(.)\1", r"\1", w); w = re.sub(r"^(i)(?=[aeou])", "y", w); return re.sub(r"y$", "i", w)
def palabras(t):
    t = re.sub(r"(\d)[.,](\d{3})\b", r"\1\2", t); r = []
    for w in re.findall(r"\d+|[^\W\d_]+", t):
        if w.isdigit(): r += num2words(int(w), lang="es").split()
        elif len(w) > 1 and re.fullmatch(r"[IVXLC]+", w): r += num2words(rn(w.lower()), lang="es").split()
        else: r.append(w)
    return r
NUM = set(son(w) for n in range(0, 1000) for w in num2words(n, lang="es").split())
def raras(f):
    """palabras de la lectura que no están tal cual en el texto impreso, o que van en cursiva latina: son de otra lengua"""
    b = {limpia(w) for w in re.findall(r"[^\W\d_]+", f["texto"])}; r = {son(w) for w in palabras(f["habla"]) if limpia(w) not in b} - NUM
    for x in re.findall(r"_([^_]*)_", f["texto"]):
        if not re.search(r"[áéíóúñ]|\b(de|la|el|los|las|del|en|un|una)\b", x) or re.search(r"\b(est|et|quam|quod)\b", x): r |= {son(w) for w in palabras(x)}
    r |= {son(w) for w in re.findall(r"(?<=\s)[A-ZÁÉÍÓÚ][^\W\d_]+", f["habla"])}   # nombres propios
    return r
def errores(f, oido):
    a, b = [son(w) for w in palabras(f["habla"])], [son(w) for w in palabras(oido)]; R = raras(f); n = 0; d = []
    for op, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal": continue
        x, y = "".join(a[i:j]), "".join(b[k:l])
        if x == y or (x and y and difflib.SequenceMatcher(None, x, y).ratio() > .86 and len(x) > 6): continue
        z = [w for w in a[i:j] if w not in R]
        if not z and i < j and .35 * len(x) <= len(y) + 1 <= 2.2 * len(x) + 3: continue
        if any(w in R for w in a[max(0, i - 1):j + 1]) and len(z) <= 1 and abs(len(y) - len(x)) <= 4 and (i < j or len(y) <= 4): continue
        n += max(len(z), 1 if i < j else l - k); d.append((" ".join(a[i:j]), " ".join(b[k:l])))
    return n, d
if __name__ == "__main__":
    f = dict(texto="Tomad a Kant, que vivió a fines del siglo XVIII y hasta el XIX.", habla="Tomad a Kant, que vivió a fines del siglo dieciocho y hasta el diecinueve.")
    print(errores(f, "Tomada Kant, que vivió a fines del siglo XVIII y hasta el 19."), errores(f, "Tomad a Kant, que murió a fines del siglo XVIII."))

"""Convierte guion/fuente.txt en guion.json y guion.md, y compara cada cita con el texto del PDF."""
import re, json, sys, unicodedata
caps, fr, cap = [], [], None
for l in open("guion/fuente.txt", encoding="utf8"):
    l = l.strip()
    if not l or l[0] == "#": continue
    if l[0] == "@": n, t, s = l[1:].split("|"); cap = int(n); caps.append(dict(n=cap, titulo=t, meta=int(s))); i = 0; continue
    m, x = l.split(" :: "); em, ri, pa, cl, pg = m.split("/"); i += 1
    tx, _, ha = x.partition(" => ")
    fr.append(dict(id=f"c{cap:02d}f{i:02d}", cap=cap, texto=tx, habla=(ha or tx).replace("«", "").replace("»", ""), emocion=em, ritmo=ri, pausa=float(pa), clave=cl, pag=pg))
    assert cl.lower() in tx.lower(), (cl, tx)
json.dump(dict(capitulos=caps, frases=fr), open("guion/guion.json", "w"), ensure_ascii=False, indent=1)
w = lambda s: len(s.split())
with open("guion/guion.md", "w") as f:
    f.write("# Guion con páginas\n\nPáginas de la Revista MAD 47 (2022), 36-49. Cada frase: texto, página que la respalda, emoción, ritmo, pausa posterior y palabra clave.\n")
    for c in caps:
        f.write(f"\n## {c['n']}. {c['titulo']}\n\n| Id | Texto | Página | Emoción | Ritmo | Pausa (s) | Palabra clave |\n|---|---|---|---|---|---|---|\n")
        q = [x for x in fr if x["cap"] == c["n"]]
        for x in q: f.write(f"| {x['id']} | {x['texto']} | {x['pag']} | {x['emocion']} | {x['ritmo']} | {x['pausa']} | {x['clave']} |\n")
        print(c["n"], c["titulo"], len(q), "frases", sum(w(x["texto"]) for x in q), "palabras")
print("total", sum(w(x["texto"]) for x in fr), len(fr))
if len(sys.argv) > 1:
    P = open(sys.argv[1]).read(); P = re.sub(r"-\n\s*", "", P); P = re.sub(r"\s+", " ", P)
    for x in fr:
        for q in re.findall("«(.*?)»", x["texto"]): print("CITA", "exacta" if q in P else "NO COINCIDE", x["id"], q)

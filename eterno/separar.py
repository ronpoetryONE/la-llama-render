"""Separa el original (Gutenberg 65688) en 16 unidades, un párrafo por bloque: eterno/texto/orig/NN.txt"""
import re, sys
t = open(sys.argv[1], encoding="utf-8-sig").read(); t = t[t.index("*** START"):t.index("Transcriber's Note:")]; L = [l.rstrip() for l in t.split("\n")]
K = [i for i, l in enumerate(L) if re.fullmatch(r"(PREFATORY NOTE|INTRODUCTION|CHAPTER [IVX]+|CONCLUSION|APPENDIX I+|PART I+|CONTENTS)", l)] + [len(L)]; B = []
for a, b in zip(K, K[1:]):
    if L[a] == "CONTENTS": continue
    P = [x for x in re.split(r"\n\s*\n", "\n".join(L[a:b])) if x.strip()]; B.append((L[a], ["\n".join(y.strip() for y in p.split("\n") if y.strip()) if re.match(r"\s{3,}", p) else " ".join(p.split()) for p in P]))
U = []
for k, p in B:
    if k == "PREFATORY NOTE" or k.startswith("PART") or k == "CONCLUSION": U.append(p)
    elif k == "INTRODUCTION" or k.startswith("APPENDIX") or (U and U[-1][0].startswith("PART") and len(U[-1]) < 3): U[-1] += p
    else: U.append(p)
for n, p in enumerate(U, 1): open(f"eterno/texto/orig/{n:02d}.txt", "w").write("\n\n".join(p) + "\n"); print(n, len(p), sum(len(x.split()) for x in p), p[:4 if n in (2, 10) else 2], [x[:50] for x in p if "\n" in x][:4])

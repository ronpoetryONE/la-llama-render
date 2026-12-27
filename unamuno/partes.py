"""Qué partes de la narración (de n) contienen frases del capítulo c. uso: partes.py <cap> <n>"""
import json, sys
c, n = int(sys.argv[1]), int(sys.argv[2]); F = [k["n"] for k in json.load(open("unamuno/libro.json")) for p in k["parrafos"] for _ in p["frases"]]
print(" ".join(str(k) for k in range(n) if c in F[len(F) * k // n:len(F) * (k + 1) // n]))

"""Subtítulos .srt con los tiempos por palabra de la narración. uso: subtitulos.py <salida.srt>"""
import json, sys
F = json.load(open("voz/tiempos.json"))["frases"]; S = []
def corta(P):
    if len(" ".join(w for w, _, _ in P)) <= 74: return [P]
    n = sum(len(w) + 1 for w, _, _ in P); k = 0; m = None
    for i, (w, a, b) in enumerate(P[:-1]):
        k += len(w) + 1; c = abs(k - n / 2) - (18 if w[-1] in ",.:;?!»" else 0) + (14 if w.lower() in ("de", "la", "el", "en", "y", "a", "los", "las", "un", "una", "que", "por", "su", "se", "no") else 0)
        if m is None or c < m[0]: m = (c, i + 1)
    return corta(P[:m[1]]) + corta(P[m[1]:])
def lin(t):
    if len(t) <= 42: return t
    W = t.split(); i = min(range(1, len(W)), key=lambda i: abs(len(" ".join(W[:i])) - len(" ".join(W[i:]))) - (6 if W[i - 1][-1] in ",.:;?" else 0)); return " ".join(W[:i]) + "\n" + " ".join(W[i:])
for f in F.values():
    for P in corta(f["palabras"]): S.append([P[0][1], P[-1][2], lin(" ".join(w for w, _, _ in P))])
for i, s in enumerate(S): s[1] = min(s[1] + .45, S[i + 1][0] - .05 if i + 1 < len(S) else 1e9); s[1] = max(s[1], s[0] + .8) if i + 1 == len(S) else s[1]
h = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000)
open(sys.argv[1], "w").write("\n".join(f"{i}\n{h(a)} --> {h(b)}\n{t}\n" for i, (a, b, t) in enumerate(S, 1))); print(len(S), "subtítulos, línea máxima", max(len(l) for s in S for l in s[2].split("\n")), "velocidad máx", round(max(len(t) / (b - a) for a, b, t in S), 1), "c/s")

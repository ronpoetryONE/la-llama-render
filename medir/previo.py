"""Control previo al render final, en borrador: cortes en el borde superior o inferior, cuadros casi vacíos y empalmes entre capítulos.
uso: previo.py [cap ...]   (sin argumentos, todos). Sale con error si hay algo que mirar."""
import sys, os; os.environ["ANCHO"] = "320"; sys.path.insert(0, "anim")
import importlib, numpy as np; from multiprocessing import Pool
PASO = .25
def uno(x):
    import ver; c, t = x; return c, t, np.asarray(ver.saca(importlib.import_module(f"cap{c:02d}"), t).convert("L")).astype(int)
def main():
    from motor import Tiempos
    caps = [int(a) for a in sys.argv[1:]] or list(range(1, 13)); D = {c: Tiempos(c).dur for c in caps}
    X = [(c, float(t)) for c in caps for t in [*np.arange(0, D[c] - 1 / 30, PASO), D[c] - 1 / 30]]; ant = None; mal = 0
    with Pool(4) as P:
        g = {}
        for c, t, a in P.imap(uno, X, chunksize=16):
            f = [n for n, v in (("corte arriba", a[0]), ("corte abajo", a[-1])) if (v > 55).any()] + (["casi vacío"] if (a > 60).sum() < 60 else [])
            for n in f: g.setdefault((c, n), []).append(t)
            if ant and ant[0] == c - 1 and t == 0:
                d = np.abs(a - ant[1]).mean()
                if d > .6: print(f"empalme {c-1}-{c}: diferencia {d:.2f}"); mal += 1
            ant = (c, a)
    for (c, n), T in sorted(g.items()): mal += 1; print(f"cap {c:2d} {n}: {len(T)} cuadros, " + ", ".join(f"{t:.2f}" for t in T[:12]))
    print("avisos", mal); sys.exit(mal > 0)
if __name__ == "__main__": main()

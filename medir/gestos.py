"""Sincronía: para cada palabra que gobierna un gesto, busca el arranque (o la llegada, si es un contacto) de movimiento más cercano realmente ejecutado al dibujar,
y comprueba en la imagen que algo cambia ahí. uso: gestos.py <salida.json> [cap ...]"""
import sys, json, os; sys.path.insert(0, "anim"); os.environ["ANCHO"] = "320"
import multiprocessing as mp, numpy as np
def cap(c):
    import motor, importlib, inspect
    AR = set(); LL = set()
    def envuelve(n):
        f = getattr(motor, n)
        def g(t, a, *r, **k):
            if isinstance(a, (int, float)) or np.isscalar(a): AR.add(round(float(a), 3)); LL.add(round(float(a) + float(r[0] if r else k.get('d', {'s': .8, 'sale': .8, 'muelle': 1.2}.get(n, 9))), 3))
            return f(t, a, *r, **k)
        return g
    N = {n: envuelve(n) for n in ("u", "s", "sale", "muelle")}
    ent = motor.entre
    def entre(t, a, b, *r, **k): AR.add(round(float(a), 3)); AR.add(round(float(b), 3)); return ent(t, a, b, *r, **k)
    for n, f in N.items(): setattr(motor, n, f)
    motor.entre = entre
    from ver import saca; mod = importlib.import_module(f"cap{c:02d}"); R = []
    for fr, pal, n, t in mod.T.usados:
        AR.clear(); LL.clear(); x = [np.asarray(saca(mod, max(0, t + d))).astype(int) for d in (-.45, -.15, .30)]; [motor.cuadro(mod, t + d) for d in (0, .1)]
        antes, tras = (np.abs(x[1] - x[0]).max(2) > 14).sum(), (np.abs(x[2] - x[1]).max(2) > 14).sum(); d = min((a - t for a in AR), key=abs, default=9)
        l = min((a - t for a in LL), key=abs, default=9); R.append(dict(llegada=round(l, 3), cap=c, frase=fr, palabra=pal, n=n, t=t, desfase=round(d, 3), cambio_antes=int(antes), cambio_tras=int(tras)))
    return R
if __name__ == "__main__":
    C = [int(x) for x in sys.argv[2:]] or range(1, 13)
    with mp.get_context("spawn").Pool(4, maxtasksperchild=1) as p: R = sum(p.map(cap, C, 1), [])
    json.dump(R, open(sys.argv[1], "w"), ensure_ascii=False, indent=0); m = [r for r in R if min(abs(r["desfase"]), abs(r["llegada"])) > .15]; q = [r for r in R if r["cambio_tras"] < 25]
    print(len(R), "gestos; desfase máximo", max(min(abs(r["desfase"]), abs(r["llegada"])) for r in R), "; medio", round(np.mean([min(abs(r["desfase"]), abs(r["llegada"])) for r in R]), 3)); print("tarde:", *[(r["cap"], r["frase"], r["palabra"], r["n"], r["desfase"], r["llegada"]) for r in m], sep="\n  "); print("sin cambio visible:", *[(r["cap"], r["frase"], r["palabra"], r["n"], r["cambio_antes"], r["cambio_tras"]) for r in q], sep="\n  ")

"""Construye unamuno/figuras.json con los objetos que usan los guiones gráficos, a partir de colecciones de licencia libre (game-icons CC BY 3.0; Tabler, Phosphor y Health Icons MIT).
uso: objetos.py <carpeta con los paquetes> [todos]"""
import json, sys, re, glob, numpy as np, svgelements as se
D = sys.argv[1]; C = {k: json.load(open(glob.glob(f"{D}/iconify-json-{p}-*/package/icons.json")[0]))["icons"] for k, p in dict(g="game-icons", t="tabler", h="healthicons").items()}
def busca(n):
    if n[:2] in ("t.", "h."): return C[n[0]].get(n[2:]), {"t": 24, "h": 48}[n[0]]
    return C["g"].get(n), 512
def simple(P, e):  # Douglas-Peucker
    if len(P) < 3: return P
    a, b = P[0], P[-1]; v = b - a; L = np.hypot(*v); d = np.abs(v[0] * (P[:, 1] - a[1]) - v[1] * (P[:, 0] - a[0])) / L if L > 1e-9 else np.hypot(*(P - a).T); i = int(d.argmax())
    return np.vstack([simple(P[:i + 1], e)[:-1], simple(P[i:], e)]) if d[i] > e else np.array([a, b])
def figura(n):
    ic, tam = busca(n)
    if ic is None: return None
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {tam} {tam}">{ic["body"]}</svg>'; import io; R = []
    for el in se.SVG.parse(io.StringIO(svg)).elements():
        if not isinstance(el, se.Shape): continue
        for sp in se.Path(el).as_subpaths():
            p = se.Path(sp); L = p.length(error=1e-2) / tam
            if L < .02 or not np.isfinite(L): continue
            m = max(10, int(L * 150)); R.append((L, simple(np.array(p.npoint(np.linspace(0, 1, m)), float) / tam, .0016)))
    if not R: return None
    R.sort(key=lambda z: -z[0]); A = np.vstack([p for _, p in R]); a, b = A.min(0), A.max(0); k = (b - a).max(); q = []
    for _, P in R:   # puntos intermedios para que el temblor de la mano se note parejo
        P = (P - (a + b) / 2) / k; z = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.unique(np.r_[z, np.arange(0, z[-1], .035)]); q.append(np.round(np.stack([np.interp(u, z, P[:, 0]), np.interp(u, z, P[:, 1])], 1), 4).tolist())
    return dict(w=round(float((b - a)[0] / k), 3), h=round(float((b - a)[1] / k), 3), p=q)
if __name__ == "__main__":
    N = sorted({m for f in glob.glob("unamuno/guion/*.txt") for m in re.findall(r"\bi\.((?:[th]\.)?[a-z0-9-]+)", open(f).read())}) if len(sys.argv) < 3 else sys.argv[2].split(",")
    from multiprocessing import Pool
    with Pool() as p: R = dict(zip(N, p.map(figura, N)))
    print(len(N), "objetos; no existen:", [n for n in N if R[n] is None]); json.dump({k: v for k, v in R.items() if v}, open("unamuno/figuras.json", "w"), separators=(",", ":"))

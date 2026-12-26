from bloqueg import *
from taller import tejido
import numpy as np
from mathutils.bvhtree import BVHTree

def bata(lat, madera):
    g = vacio()
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(sys.modules['nucleo'].__file__)), 'telas', 'bata.npz'))
    v = d['v']
    c = d['c']
    uv = d['uv']
    H = float(d['largo'])
    cap = d['capa']
    m = tejido((0.66, 0.67, 0.64), 'rough_linen', 3.2, 0.35, 0.05, 0.15, pasa=0.1)
    caras = [tuple((i for i in f if i >= 0)) for f in c.tolist()]
    V = [tuple(x) for x in v.tolist()]

    def pon(nombre, V, C, U, gr=0.0014):
        o = malla(nombre, V, C, m, True)
        l = o.data.uv_layers.new(name='UV')
        for q in o.data.loops:
            l.data[q.index].uv = U[q.vertex_index]
        o.parent = g
        w = o.modifiers.new('G', 'SOLIDIFY')
        w.thickness = gr
        w.offset = 0
        w = o.modifiers.new('S', 'SUBSURF')
        w.levels = 0
        w.render_levels = 1
        return o
    B = pon('Bata', V, caras, uv.tolist())
    T = BVHTree.FromPolygons(V, caras)
    cu = v[d['cuello']].astype(float)
    for _ in range(8):
        cu[1:-1] = 0.25 * cu[:-2] + 0.5 * cu[1:-1] + 0.25 * cu[2:]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cu, axis=0), axis=1))]
    k = len(cu)
    W = []
    C = []
    U = []
    p = 9
    tg = np.gradient(cu, axis=0)
    tg /= np.linalg.norm(tg, axis=1)[:, None] + 1e-09
    for i in range(k):
        s = min(L[i], L[-1] - L[i]) / (L[-1] / 2)
        lado = -1 if i < k / 2 else 1
        an = np.interp(s, [0, 0.1, 0.42, 0.56, 0.6, 0.66, 1], [0.004, 0.034, 0.088, 0.08, 0.05, 0.066, 0.06])
        q = Vector(cu[i])
        e = Vector((cu[i][0] * 1.0, 0, 0))
        atras = max(0, min(1, (s - 0.72) / 0.2))
        fu = Vector((lado, -0.12, -0.1 if s < 0.6 else -0.45)).lerp(Vector((cu[i][0] * 2, 1, -1.2)), atras).normalized()
        for j in range(p):
            t = j / (p - 1)
            x = q + fu * an * t + Vector((0, 0, 1)) * (0.02 * math.sin(math.pi * min(1, t * 1.5)) * max(0, min(1, (s - 0.5) / 0.25)))
            if atras < 0.5:
                h = T.ray_cast(Vector((x.x, -0.6, x.z)), Vector((0, 1, 0)), 1.2)
                if h[0] is not None:
                    x.y = min(x.y, h[0].y) - 0.0035 - 0.007 * math.sin(math.pi * t) * (1 - t * 0.6)
                else:
                    x.y -= 0.004
            W.append(tuple(x))
            U.append((float(L[i]), an * t))
    C = [(i * p + j, (i + 1) * p + j, (i + 1) * p + j + 1, i * p + j + 1) for i in range(k - 1) for j in range(p - 1)]
    pon('Solapas', W, C, U, 0.0022)
    f = np.where(cap == 1)[0]

    def en(x, y):
        j = f[np.argsort((uv[f, 0] - x) ** 2 + (uv[f, 1] - y) ** 2)[:3]]
        return Vector(v[j].mean(0))

    def bolsillo(x0, x1, y0, y1):
        W = []
        U = []
        n = 9
        for a in range(n + 1):
            for b in range(n + 1):
                x = x0 + (x1 - x0) * a / n
                y = y0 + (y1 - y0) * b / n
                q = en(x, y)
                W.append((q.x, q.y - 0.0065 - (0.004 if b == n else 0), q.z))
                U.append((x, y))
        for _ in range(3):
            W = [tuple(sum((Vector(W[max(0, min(n, a + i)) * (n + 1) + max(0, min(n, b + j))]) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))), Vector()) / 5) if 0 < a < n and 0 < b < n else W[a * (n + 1) + b] for a in range(n + 1) for b in range(n + 1)]
        pon('Bolsillo', W, [(a * (n + 1) + b, (a + 1) * (n + 1) + b, (a + 1) * (n + 1) + b + 1, a * (n + 1) + b + 1) for a in range(n) for b in range(n)], U, 0.003)
    for l in (-1, 1):
        bolsillo(*sorted((l * 0.075, l * 0.225)), 0.2, 0.38)
    bolsillo(0.07, 0.17, H - 0.36, H - 0.24)
    bo = mat('Boton', (0.42, 0.4, 0.36), 0.35)
    for i in range(5):
        q = en(0.022, H - 0.4 - i * 0.115)
        t = torno(redondea([(0, 0.0), (0.0085, 0.0), (0.0095, 0.0012), (0.0088, 0.0026), (0.0065, 0.0022), (0, 0.002)], 0.0004), bo, 24, padre=g)
        t.location = q - Vector((0, 0.004, 0))
        t.rotation_euler = (math.radians(90), 0, 0)
    P = [Vector((x * 0.0205, 0, -0.075 - 0.052 * abs(x / 10) ** 1.5)) for x in range(-10, 11)]
    curva([tuple(q) for q in P], 0.013, madera, g)
    curva([(0, 0, -0.07), (0, 0, -0.028), (0.004, 0, -0.016), (0.016, 0, -0.008), (0.022, 0, 0.004), (0.016, 0, 0.017), (0.003, 0, 0.021), (-0.009, 0, 0.014)], 0.0019, lat, g)
    return g
import sys

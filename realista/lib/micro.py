from pano import *

class cKDTree:

    def __init__(s, P):
        s.P = np.asarray(P)

    def query(s, W, k=1):
        D = []
        I = []
        for a in range(0, len(W), 8000):
            d = ((W[a:a + 8000, None] - s.P[None]) ** 2).sum(2)
            i = np.argpartition(d, k, 1)[:, :k] if k < d.shape[1] else np.argsort(d, 1)[:, :k]
            q = np.take_along_axis(d, i, 1)
            o = np.argsort(q, 1)
            D.append(np.sqrt(np.take_along_axis(q, o, 1)))
            I.append(np.take_along_axis(i, o, 1))
        D, I = (np.concatenate(D), np.concatenate(I))
        return (D[:, 0], I[:, 0]) if k == 1 else (D, I)

def piel(centro, lado=2.4, n=430, semilla=3):
    r = np.random.default_rng(semilla)
    P = []
    while len(P) < 420:
        q = r.random(2) * lado * 1.15 - lado * 0.575
        if all((np.hypot(*q - p) > 0.08 for p in P)):
            P.append(q)
        elif r.random() < 0.0006:
            break
    P = np.array(P)
    u = np.linspace(-lado / 2, lado / 2, n)
    X, Y = np.meshgrid(u, u, indexing='ij')
    W = np.stack([X.ravel(), Y.ravel()], 1)
    W = W + 0.022 * np.stack([np.sin(W[:, 1] * 13 + 1) + 0.5 * np.sin(W[:, 1] * 31), np.sin(W[:, 0] * 11) + 0.5 * np.sin(W[:, 0] * 27 + 2)], 1)
    d, i = cKDTree(P).query(W, k=2)
    borde = d[:, 1] - d[:, 0]
    h = 0.075 * (1 - np.exp(-(borde / 0.035))) * (0.75 + 0.5 * r.random(len(P))[i[:, 0]])
    Q = P[r.permutation(len(P))[:95]] + r.normal(0, 0.03, (95, 2))
    dq, _ = cKDTree(Q).query(W)
    h -= 0.11 * np.exp(-(dq / 0.017) ** 2) - 0.012 * np.exp(-((dq - 0.034) / 0.012) ** 2)
    h += 0.03 * np.sin(W[:, 0] * 2.1 + W[:, 1] * 1.3)
    fi = np.zeros(len(h))
    for k, a in ((38, 0.0032), (75, 0.0018), (150, 0.001)):
        t = r.random(6) * 6.28
        fi += a * (np.sin(W[:, 0] * k + t[0] + 2 * np.sin(W[:, 1] * k * 0.4 + t[1])) * np.sin(W[:, 1] * k * 1.1 + t[2] + 2 * np.sin(W[:, 0] * k * 0.5 + t[3])))
    h += fi
    V = np.stack([X.ravel(), Y.ravel(), h], 1) + np.array(centro)
    I = np.arange(n * n).reshape(n, n)
    C = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new('Piel')
    me.vertices.add(len(V))
    me.vertices.foreach_set('co', V.astype('f4').ravel())
    me.loops.add(C.size)
    me.loops.foreach_set('vertex_index', C.ravel())
    me.polygons.add(len(C))
    me.polygons.foreach_set('loop_start', np.arange(0, C.size, 4))
    me.update(calc_edges=True)
    me.shade_smooth()
    m = mat('PielCerca', (0.013, 0.0105, 0.0095), 0.36)
    N = m.node_tree
    R = Red(N)
    b = N.nodes['Principled BSDF']
    g = R.nodo('ShaderNodeNewGeometry')
    f = R.ruido(g.outputs['Position'], 60, 6)
    bu = R.nodo('ShaderNodeBump')
    bu.inputs['Distance'].default_value = 0.004
    bu.inputs['Strength'].default_value = 0.6
    R.une(f, bu.inputs['Height'])
    R.une(bu.outputs[0], b.inputs['Normal'])
    R.une(R.rango(R.ruido(g.outputs['Position'], 9, 4), 0.3, 0.7, 0.28, 0.52), b.inputs['Roughness'])
    me.materials.append(m)
    o = bpy.data.objects.new('Piel', me)
    bpy.context.scene.collection.objects.link(o)
    return o

def fibras(centro, semilla=5, n=300):
    r = np.random.default_rng(semilla)
    m = mat('Fibra', (0.3, 0.185, 0.095), 0.62, capa=0.0)
    N = m.node_tree
    R = Red(N)
    b = N.nodes['Principled BSDF']
    uv = R.nodo('ShaderNodeTexCoord').outputs['UV']
    es = R.nodo('ShaderNodeVectorMath', operation='MULTIPLY')
    es.inputs[1].default_value = (9, 34, 1)
    R.une(uv, es.inputs[0])
    f = R.ruido(es.outputs[0], 1, 4)
    bu = R.nodo('ShaderNodeBump')
    bu.inputs['Distance'].default_value = 0.012
    bu.inputs['Strength'].default_value = 0.9
    R.une(f, bu.inputs['Height'])
    R.une(bu.outputs[0], b.inputs['Normal'])
    mx = R.nodo('ShaderNodeMix', data_type='RGBA')
    R.une(R.rango(f, 0.35, 0.65), mx.inputs[0])
    mx.inputs[6].default_value = (0.13, 0.07, 0.032, 1)
    mx.inputs[7].default_value = (0.42, 0.29, 0.17, 1)
    R.une(mx.outputs[2], b.inputs['Base Color'])
    b.inputs['Sheen Weight'].default_value = 0.2
    c = Vector(centro)
    duna = lambda x, y: 0.34 * math.sin(x * 0.75 + 0.5 * math.sin(y * 0.45)) * math.cos(y * 0.38 + 0.6) + 0.05 * y * 0.25 + 0.12 * math.sin(x * 1.9 + y * 0.9)
    for g_, (cant, rad) in enumerate(((n, 0.04), (n, 0.02), (n // 2, 0.009))):
        cu = bpy.data.curves.new('Fibras', 'CURVE')
        cu.dimensions = '3D'
        cu.bevel_depth = rad
        cu.bevel_resolution = 3
        cu.materials.append(m)
        for i in range(cant):
            y0 = r.uniform(-1.6, 1) ** 1 if False else r.random() ** 1.5 * 11 - 1.6
            x = r.uniform(-1, 1) * (2.2 + y0 * 0.5)
            a = r.normal(0, 0.55) + (math.pi if r.random() < 0.5 else 0) + (0.9 if r.random() < 0.22 else 0)
            L = r.uniform(1.4, 4.2)
            K = 34
            sp = cu.splines.new('POLY')
            sp.points.add(K - 1)
            f1, f2, f3 = r.random(3) * 6.28
            cap = r.uniform(-0.1, 0.075)
            px, py = (x - math.cos(a) * L / 2, y0 - math.sin(a) * L / 2)
            for k in range(K):
                t = k / (K - 1)
                a2 = a + 0.5 * math.sin(t * 5 + f1)
                px += math.cos(a2) * L / K
                py += math.sin(a2) * L / K
                z = duna(px, py) + cap + 0.085 * math.sin(t * L * 3.4 + f2) + 0.03 * math.sin(t * L * 9 + f3) + 0.35 * max(0, r.random() - 0.0) * 0
                sp.points[k].co = (px, py, z, 1)
                sp.points[k].radius = (0.75 + 0.35 * math.sin(t * 7 + f3)) * min(1, 8 * t + 0.1, 8 * (1 - t) + 0.1)
        o = bpy.data.objects.new('Fibras', cu)
        o.location = c
        bpy.context.scene.collection.objects.link(o)
    bajo = mat('Hondo', (0.05, 0.028, 0.014), 0.9)
    p = plano(40, (c.x, c.y + 10, c.z - 0.55), bajo, 1)
    return duna

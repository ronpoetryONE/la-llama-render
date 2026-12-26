from pano import *
from guante import Guante, forrar, cuero, retorcido

def _tela(nombre, c1, c2, k=4300, rug=0.88, relieve=0.55, sucio=None):
    M = mat(nombre, c1, rug)
    N = M.node_tree
    R = Red(N)
    b = N.nodes['Principled BSDF']
    at = R.nodo('ShaderNodeAttribute', attribute_name='reposo')
    V = at.outputs['Vector']
    x = R.nodo('ShaderNodeSeparateXYZ')
    R.une(V, x.inputs[0])
    X, Y = (x.outputs[0], x.outputs[1])
    zz = R.m('ABSOLUTE', R.m('SINE', R.m('MULTIPLY', X, k * 0.5)))
    a = R.m('SINE', R.m('ADD', R.m('MULTIPLY', Y, k * 1.25), R.m('MULTIPLY', zz, 2.4)))
    h = R.m('ADD', R.m('MULTIPLY', a, 0.5), R.m('ADD', R.m('MULTIPLY', zz, 0.7), R.m('MULTIPLY', R.ruido(V, 1500, 3), 0.7)))
    mx = R.nodo('ShaderNodeMix', data_type='RGBA')
    R.une(R.rango(h, -0.2, 1.2, 1, 0), mx.inputs[0])
    mx.inputs[6].default_value = (*c1, 1)
    mx.inputs[7].default_value = (*c2, 1)
    sal = mx.outputs[2]
    if sucio:
        m2 = R.nodo('ShaderNodeMix', data_type='RGBA')
        d = R.m('MULTIPLY', R.rango(R.m('ADD', Y, R.m('MULTIPLY', R.ruido(V, 30, 4), 0.1)), 0.085, 0.2), R.rango(R.ruido(V, 70, 5), 0.32, 0.62, 0.25, 1))
        R.une(R.m('MAXIMUM', d, R.rango(R.ruido(V, 24, 5), 0.6, 0.78, 0, 0.6)), m2.inputs[0])
        R.une(sal, m2.inputs[6])
        m2.inputs[7].default_value = (*sucio, 1)
        sal = m2.outputs[2]
    R.une(sal, b.inputs['Base Color'])
    bu = R.nodo('ShaderNodeBump')
    bu.inputs['Distance'].default_value = 0.00035
    bu.inputs['Strength'].default_value = relieve
    R.une(h, bu.inputs['Height'])
    R.une(bu.outputs[0], b.inputs['Normal'])
    b.inputs['Sheen Weight'].default_value = 0.18
    b.inputs['Specular IOR Level'].default_value = 0.18
    return M

class Sabio(Guante):

    def _bordado(g, brillo=1.0):
        pass

def _hacer(e, m, cls=Sabio, **k):
    g = cls(e.s, e.n, **k)
    g.e = e
    e.__dict__.setdefault('guantes', []).append(g)
    g.o.data.materials[0] = forrar(m, g.vbr, (0.05, 0.035, 0.022), (1, 0.55, 0.25))
    for L, q in zip(g.estrella, (0.55, 0.45, 0.8)):
        L.data.energy *= q
    return g

class Medidor(Sabio):

    def aro(g, y):
        g._prep()
        q = g.S[np.abs(g.S[:, 1] - y) < 0.006]
        c = Vector((float((q[:, 0].min() + q[:, 0].max()) / 2), y, float((q[:, 2].min() + q[:, 2].max()) / 2)))
        P = []
        for i in range(220):
            w = -math.pi / 2 + i / 220 * math.tau
            d = Vector((math.cos(w), 0, math.sin(w)))
            h, nr, _, _ = g._bvh.ray_cast(c + d * 0.2, -d)
            if h is None:
                h, nr, _, _ = g._bvh.find_nearest(c + d * 0.04)
            P.append((h, Vector((nr.x, 0, nr.z)).normalized()))
        return P

    def cinta(g, alto=0.0165, y0=0.0035):
        e_ = {}
        for k in g.C:
            for a, b in zip(k, k[1:] + k[:1]):
                q = (min(a, b), max(a, b))
                e_[q] = e_.get(q, 0) + 1
        yb = max((float(g.S[i, 1]) for q, n_ in e_.items() if n_ == 1 for i in q)) + y0
        print('BOCA', float(g.S[:, 1].min()), yb - y0)
        m_ = 9
        filas = [g.aro(yb + alto * j / (m_ - 1)) for j in range(m_)]
        n_ = len(filas[0])
        L = [0.0]
        for i in range(n_):
            L.append(L[-1] + (filas[m_ // 2][(i + 1) % n_][0] - filas[m_ // 2][i][0]).length)
        g.cm = max(8, round(L[-1] / 0.0108))
        u = L[-1] / g.cm

        def en(s_, v, al):
            i = min(n_ - 1, int(np.searchsorted(L, s_, side='right')) - 1)
            i = max(0, i)
            t = (s_ - L[i]) / max(1e-09, L[i + 1] - L[i])
            r = v * (m_ - 1)
            j = min(m_ - 2, int(r))
            f = r - j
            X = lambda j_: filas[j_][i][0].lerp(filas[j_][(i + 1) % n_][0], t) + filas[j_][i][1].lerp(filas[j_][(i + 1) % n_][1], t) * al
            return X(j).lerp(X(j + 1), f)
        g.en_cinta = en
        g.largo_cinta = L[-1]
        vs = []
        fs = []
        K = (0, 0.0, 0.04, 0.1, 0.5, 0.9, 0.96, 1.0, 1.0)
        A = (0.0001, 0.0011, 0.0017, 0.0014, 0.0014, 0.0014, 0.0017, 0.0011, 0.0001)
        w = len(K)
        for i in range(n_):
            vs += [tuple(en(L[i], k, al)) for k, al in zip(K, A)]
        fs = [(i * w + j, i * w + j + 1, (i + 1) % n_ * w + j + 1, (i + 1) % n_ * w + j) for i in range(n_) for j in range(w - 1)]
        M = mat('Cinta', (0.62, 0.36, 0.055), 0.55)
        R = Red(M.node_tree)
        b = M.node_tree.nodes['Principled BSDF']
        V = R.nodo('ShaderNodeAttribute', attribute_name='reposo').outputs['Vector']
        ru = R.ruido(V, 55, 5)
        mx = R.nodo('ShaderNodeMix', data_type='RGBA')
        R.une(R.rango(ru, 0.35, 0.75, 0, 0.75), mx.inputs[0])
        mx.inputs[6].default_value = (0.62, 0.36, 0.055, 1)
        mx.inputs[7].default_value = (0.3, 0.155, 0.028, 1)
        R.une(mx.outputs[2], b.inputs['Base Color'])
        x = R.nodo('ShaderNodeSeparateXYZ')
        R.une(V, x.inputs[0])
        bu = R.nodo('ShaderNodeBump')
        bu.inputs['Distance'].default_value = 0.0002
        bu.inputs['Strength'].default_value = 0.4
        R.une(R.m('SINE', R.m('MULTIPLY', x.outputs[1], 7000)), bu.inputs['Height'])
        R.une(bu.outputs[0], b.inputs['Normal'])
        g.pega(vs, fs, M, 'Cinta')
        ti = mat('TintaCinta', (0.012, 0.01, 0.012), 0.6)
        vs = []
        fs = []

        def tira(s0, s1, v0, v1, N=6):
            a_ = len(vs)
            for k in range(N + 1):
                v = v0 + (v1 - v0) * k / N
                vs.extend([tuple(en(s0 % L[-1], v, 0.00152)), tuple(en(s1 % L[-1], v, 0.00152))])
            fs.extend([(a_ + 2 * k, a_ + 2 * k + 1, a_ + 2 * k + 3, a_ + 2 * k + 2) for k in range(N)])
        for i in range(g.cm):
            for q in range(5):
                h = 0.46 if q == 0 else 0.24
                s0 = (i + q / 5) * u + 0.0002
                an = 0.00052 if q == 0 else 0.00034
                tira(s0, s0 + an, 0.985 - h, 0.93)
        for i in range(g.cm):
            c = bpy.data.curves.new('n', 'FONT')
            c.body = str(i + 1)
            c.font = bpy.data.fonts.load(os.path.join(RAIZ, 'lib', 'datos', 'cormorant.ttf'), check_existing=True)
            c.size = 0.0098
            c.align_x = 'CENTER'
            c.offset = 0.00022
            c.resolution_u = 3
            o = bpy.data.objects.new('n', c)
            bpy.context.scene.collection.objects.link(o)
            dg = bpy.context.evaluated_depsgraph_get()
            dg.update()
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            a_ = len(vs)
            vs.extend([tuple(en(((i + 0.5) * u - v.co.x) % L[-1], 0.115 + v.co.y / alto, 0.00154)) for v in me.vertices])
            fs.extend([tuple((a_ + k for k in p_.vertices)) for p_ in me.polygons])
            bpy.data.objects.remove(o)
            bpy.data.meshes.remove(me)
        g.pega(vs, fs, ti, 'Marcas', False)
        hi = mat('HiloCinta', (0.16, 0.055, 0.012), 0.5)
        retorcido(hi)
        vs = []
        fs = []
        for v in (0.045, 0.955):
            c = [(en(L[i % n_], v, 0.0015), filas[4][i % n_][1]) for i in range(n_ + 1)]
            a_, b_ = g.cose(c, paso=0.0034, largo=0.0024, r=0.00026)
            fs += [tuple((i + len(vs) for i in q)) for q in b_]
            vs += a_
        g.pega(vs, fs, hi, 'PespunteCinta')

    def nervios(g):
        al = g.o.data.materials[0]
        vs = []
        fs = []
        hv, hf = ([], [])
        for x0, x1, y0, y1 in ((0.0165, 0.0205, 0.036, 0.132), (0.0005, 0.0, 0.032, 0.138), (-0.015, -0.02, 0.036, 0.128)):
            c = [g._sobre((mezcla(x0, x1, t), mezcla(y0, y1, t)), 1) for t in np.linspace(0, 1, 70)]
            c = [q for q in c if q[0]]
            N = 9
            a_ = len(vs)
            for i, (q, nr) in enumerate(c):
                t = (c[min(len(c) - 1, i + 1)][0] - c[max(0, i - 1)][0]).normalized()
                l = t.cross(nr).normalized()
                e_ = min(1, i / 6, (len(c) - 1 - i) / 6) ** 0.5
                for k in range(N):
                    w = math.pi * k / (N - 1)
                    vs.append(tuple(q + l * math.cos(w) * 0.0017 + nr * (math.sin(w) ** 0.8 * 0.0015 * e_ + 5e-05)))
            fs += [(a_ + i * N + k, a_ + (i + 1) * N + k, a_ + (i + 1) * N + k + 1, a_ + i * N + k + 1) for i in range(len(c) - 1) for k in range(N - 1)]
            for s_ in (-1, 1):
                d = [(q + (c[min(len(c) - 1, i + 1)][0] - c[max(0, i - 1)][0]).normalized().cross(nr).normalized() * s_ * 0.0026, nr) for i, (q, nr) in enumerate(c)]
                a2, b2 = g.cose(d, paso=0.004, largo=0.0026, r=0.00028)
                hf += [tuple((i + len(hv) for i in q)) for q in b2]
                hv += a2
        g.pega(vs, fs, al, 'Nervios')
        hi = mat('HiloViejo', (0.24, 0.105, 0.022), 0.45)
        retorcido(hi)
        g.pega(hv, hf, hi, 'PespunteNervios')

def blanco(e, **k):
    k.setdefault('nombre', 'Blanco')
    k.setdefault('puntadas', 0.03)
    k.setdefault('luz_e', 0.07)
    M = _tela('Algodon', (0.42, 0.395, 0.34), (0.15, 0.135, 0.11), 3300, 0.92, 0.8)
    N = M.node_tree
    R = Red(N)
    b = N.nodes['Principled BSDF']
    g = _hacer(e, M, cls=Medidor, **k)
    q = g.S[(g.S[:, 0] > 0.008) & (g.S[:, 0] < 0.04) & (g.S[:, 1] > 0.12)]
    c = q[q[:, 1].argmax()]
    V = R.nodo('ShaderNodeAttribute', attribute_name='reposo').outputs['Vector']
    d = R.nodo('ShaderNodeVectorMath', operation='DISTANCE')
    d.inputs[1].default_value = (float(c[0]), float(c[1]) - 0.004, float(c[2]) - 0.004)
    R.une(V, d.inputs[0])
    m = R.rango(R.m('ADD', d.outputs['Value'], R.m('MULTIPLY', R.ruido(V, 150, 5), 0.02)), 0.018, 0.027, 0.85, 0)
    mx = R.nodo('ShaderNodeMix', data_type='RGBA')
    R.une(m, mx.inputs[0])
    R.une(b.inputs['Base Color'].links[0].from_socket, mx.inputs[6])
    mx.inputs[7].default_value = (0.01, 0.016, 0.05, 1)
    R.une(mx.outputs[2], b.inputs['Base Color'])
    g.cinta()
    g.nervios()
    for o, *_ in g.pegados:
        for m_ in o.data.materials:
            if m_ and m_.name.startswith('HiloLuz'):
                m_.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.24, 0.105, 0.022, 1)
    return g

def jardinero(e, **k):
    k.setdefault('nombre', 'Jardinero')
    k.setdefault('esc', 1.1)
    k.setdefault('puntadas', 0.03)
    k.setdefault('luz_e', 0.07)
    return _hacer(e, _tela('Lona', (0.17, 0.15, 0.072), (0.065, 0.058, 0.026), 2600, 0.92, 0.9, (0.045, 0.026, 0.014)), **k)

def fina(e, **k):
    k.setdefault('nombre', 'Fina')
    k.setdefault('esc', 0.97)
    k.setdefault('puntadas', 0.03)
    k.setdefault('luz_e', 0.07)
    return _hacer(e, cuero((0.115, 0.016, 0.018), 0.36), **k)

def calibre(e, g, claves=None, reposo=None, t_deja=None, giro=-8, baja=(0.006, -0.012, -0.085)):
    from cosas import bronce
    s = e.s
    la = bronce(0.22, (0.8, 0.58, 0.24))
    C = bpy.data.objects.new('Calibre', None)
    s.collection.objects.link(C)
    mk = mat('Marca', (0.02, 0.015, 0.01), 0.6)
    for q in (caja((0.0016, 0.007, 0.115), (0, 0, 0.0575), la, 0.0004), caja((0.03, 0.006, 0.004), (0.015, 0, 0.002), la, 0.0008), caja((0.026, 0.006, 0.004), (0.013, 0, 0.05), la, 0.0008), caja((0.01, 0.0085, 0.018), (0, 0, 0.056), la, 0.0012)):
        q.parent = C
    for i in range(24):
        q = caja((0.0004, 0.0005, 0.0004), (0, 0, 0), mk, 0)
        q.scale = (3.2 if i % 5 == 0 else 2, 1, 1)
        q.parent = C
        q.location = (0, -0.0037, 0.004 + i * 0.0045)
    for f in range(1, e.n + 1):
        y = Vector(g.yema(f))
        u = suave(min(1, max(0, (f - e.f(t_deja)) / 7))) if t_deja else 0
        C.location = (y + Vector(baja)).lerp(Vector(reposo or (0, 0, 0)), u)
        C.rotation_euler = (u * math.pi / 2, math.radians(4 * math.sin(f * 0.09)) * (1 - u), math.radians(giro) * (1 - u) + u * 1.1)
        C.keyframe_insert('location', frame=f)
        C.keyframe_insert('rotation_euler', frame=f)
    e._lin(C)
    return C

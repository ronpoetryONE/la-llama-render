from cosas import *
from guante import _pc2

def mat_lino(color=(0.03, 0.045, 0.085), hilos=520, raya=None):
    M = mat('Lino', color, 0.86)
    R = Red(M.node_tree)
    b = M.node_tree.nodes['Principled BSDF']
    t = R.nodo('ShaderNodeTexCoord')
    x = R.nodo('ShaderNodeSeparateXYZ')
    R.une(t.outputs['UV'], x.inputs[0])
    k = hilos * math.pi
    u, v = (x.outputs[0], x.outputs[1])
    e1 = R.nodo('ShaderNodeVectorMath', operation='MULTIPLY')
    e1.inputs[1].default_value = (6, 260, 1)
    R.une(t.outputs['UV'], e1.inputs[0])
    e2 = R.nodo('ShaderNodeVectorMath', operation='MULTIPLY')
    e2.inputs[1].default_value = (260, 6, 1)
    R.une(t.outputs['UV'], e2.inputs[0])
    ur = R.m('ADD', R.ruido(e1.outputs[0], 1, 2), R.ruido(e2.outputs[0], 1, 2))
    h = R.m('MULTIPLY', R.m('SINE', R.m('MULTIPLY', u, k)), R.m('SINE', R.m('MULTIPLY', v, k)))
    bu = R.nodo('ShaderNodeBump')
    bu.inputs['Distance'].default_value = 0.0005
    bu.inputs['Strength'].default_value = 0.7
    R.une(R.m('ADD', h, ur), bu.inputs['Height'])
    R.une(bu.outputs[0], b.inputs['Normal'])
    mx = R.nodo('ShaderNodeMix', data_type='RGBA')
    R.une(R.rango(ur, 0.7, 1.35), mx.inputs[0])
    mx.inputs[6].default_value = (*[c * 0.55 for c in color], 1)
    mx.inputs[7].default_value = (*[min(1, c * 1.5 + 0.004) for c in color], 1)
    R.une(mx.outputs[2], b.inputs['Base Color'])
    b.inputs['Sheen Weight'].default_value = 0.45
    b.inputs['Specular IOR Level'].default_value = 0.2
    return M

def pano(e, X0, paso, fijos=lambda f: {}, cajas=(), m=None, nombre='Pano', previo=40, piso=0.0, margen=0.0035, sub=5, it=9, roce=0.55, aire=0.985, viento=None, grosor=0.0011, blando=0.35, desde=1):
    P = np.array(X0, 'f8')
    ny, nx, _ = P.shape
    du, dv = paso
    dg = math.hypot(du, dv)
    Q = P.copy()
    dt = 1 / 24 / sub
    w = np.ones((ny, nx, 1))
    g = np.array([0, 0, -9.81]) * dt * dt
    V = np.empty((e.n, ny, nx, 3), 'f4')
    S = []
    t_ = slice(None)
    for c in (0, 1):
        S += [((t_, slice(c, nx - 1, 2)), (t_, slice(c + 1, nx, 2)), du, 1.0), ((slice(c, ny - 1, 2), t_), (slice(c + 1, ny, 2), t_), dv, 1.0), ((slice(c, ny - 1, 2), slice(0, nx - 1)), (slice(c + 1, ny, 2), slice(1, nx)), dg, 0.55), ((slice(c, ny - 1, 2), slice(1, nx)), (slice(c + 1, ny, 2), slice(0, nx - 1)), dg, 0.55)]
    for c in range(4):
        S += [((t_, slice(c, nx - 2, 4)), (t_, slice(c + 2, nx, 4)), 2 * du, blando), ((slice(c, ny - 2, 4), t_), (slice(c + 2, ny, 4), t_), 2 * dv, blando)]
    import hashlib
    FI = {f: fijos(f) for f in range(1, e.n + 1)}
    hu = hashlib.sha1(repr((P.round(6).tolist(), paso, sorted(((f, sorted(((k, tuple((round(float(q), 6) for q in v))) for k, v in d.items()))) for f, d in FI.items())), cajas, previo, piso, margen, sub, it, roce, aire, blando, viento is None, desde, 4)).encode()).hexdigest()[:14]
    gu = os.path.join(RAIZ, 'salida', 'sim', f'pano_{hu}.npy')
    os.makedirs(os.path.dirname(gu), exist_ok=True)
    hecho = os.path.exists(gu) and viento is None
    if hecho:
        V = np.load(gu)
    ant = {}
    for f in () if hecho else range(desde - previo, e.n + 1):
        fi = FI[max(desde, f)]
        w[:] = 1
        ks = list(fi)
        if ks:
            J = np.array([k[0] for k in ks])
            I = np.array([k[1] for k in ks])
            w[J, I] = 0
            D = np.array([fi[k] for k in ks], 'f8')
            A = np.array([ant.get(k, fi[k]) for k in ks], 'f8')
        Pw = [(w[a] / (w[a] + w[b] + 1e-09), w[b] / (w[a] + w[b] + 1e-09)) for a, b, _, _ in S]
        for z in range(sub):
            v = (P - Q) * (aire if f >= desde else 0.93)
            Q = P.copy()
            P = P + v + g
            if viento is not None:
                P = P + np.asarray(viento(f, P)) * dt * dt
            if ks:
                P[J, I] = A + (D - A) * (z + 1) / sub
            for _ in range(it):
                for (a, b, L, k), (fa, fb) in zip(S, Pw):
                    pa, pb = (P[a], P[b])
                    d = pb - pa
                    l = np.sqrt(np.einsum('ijk,ijk->ij', d, d)) + 1e-12
                    r = (l - L) / l * k
                    if k < 0.5:
                        np.minimum(r, 0, out=r)
                    d *= r[:, :, None]
                    pa += d * fa
                    pb -= d * fb
                for c, h in cajas:
                    q = P - np.array(c)
                    H = np.array(h) + margen
                    de = H - np.abs(q)
                    en = (de > 0).all(2)
                    if en.any():
                        x = np.argmin(np.where(np.ones(3, bool), de[en], 0), 1)
                        r = q[en]
                        n_ = np.arange(len(x))
                        r[n_, x] = np.sign(r[n_, x] + 1e-09) * H[x]
                        o = P[en]
                        o2 = r + np.array(c)
                        u_ = Q[en]
                        t_ = o2 - u_
                        t_[n_, x] = 0
                        o2 = o2 - t_ * roce * 0.25
                        P[en] = o2
                b_ = P[..., 2] < piso + margen * 0.5
                if b_.any():
                    P[b_, 2] = piso + margen * 0.5
                    P[b_, :2] -= (P[b_, :2] - Q[b_, :2]) * roce * 0.25
                if ks:
                    P[J, I] = A + (D - A) * (z + 1) / sub
        ant = dict(fi)
        if f >= desde:
            V[f - 1] = P
        if f == desde:
            V[:desde] = P
    if not hecho and viento is None:
        np.save(gu, V)
    fs = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    o = malla(nombre, V[0].reshape(-1, 3).tolist(), fs, m or mat_lino(), True)
    uv = o.data.uv_layers.new(name='UVMap')
    li = np.empty(len(o.data.loops), 'i4')
    o.data.loops.foreach_get('vertex_index', li)
    uv.data.foreach_set('uv', np.stack([li % nx / (nx - 1), li // nx * dv / (du * (nx - 1))], 1).astype('f4').ravel())
    d = os.path.join(RAIZ, 'salida', 'sim')
    os.makedirs(d, exist_ok=True)
    e._pan = getattr(e, '_pan', 0) + 1
    ruta = f"{d}/pano_{os.environ.get('PLANO', 'X')}_{e._pan}.pc2"
    _pc2(ruta, V.reshape(e.n, -1, 3))
    c = o.modifiers.new('Cache', 'MESH_CACHE')
    c.cache_format = 'PC2'
    c.filepath = ruta
    c.frame_start = 1
    so = o.modifiers.new('Grosor', 'SOLIDIFY')
    so.thickness = grosor
    so.offset = 0
    sb = o.modifiers.new('Sub', 'SUBSURF')
    sb.levels = 0
    sb.render_levels = 1
    return (o, V)

def colgado(x0, x1, ancho, y, z, atras, adelante, fondo, nx=46, dv=None, pliegues=5):
    du = ancho / (nx - 1)
    dv = dv or du
    j1 = int(round(atras / dv))
    j2 = max(1, int(round(fondo / dv)))
    j3 = int(round(adelante / dv))
    r = abs(x1 - x0) / ancho
    am = ancho / pliegues / (2 * math.pi) * 2 * math.sqrt(max(0, 1 / max(r, 0.2) - 1)) * r if r < 1 else 0
    X = []
    for j in range(j1 + j2 + j3 + 1):
        F = []
        for i in range(nx):
            u = i / (nx - 1)
            x = x0 + (x1 - x0) * u
            o = am * 0.5 * (1 + math.sin(u * pliegues * math.tau))
            if j <= j1:
                p = (x, y - fondo / 2 - 0.004 - o, z + 0.004 - (j1 - j) * dv)
            elif j < j1 + j2:
                p = (x, y - fondo / 2 + (j - j1) * fondo / j2, z + 0.004 + o * 0.6)
            else:
                p = (x, y + fondo / 2 + 0.004 + o, z + 0.004 - (j - j1 - j2) * dv)
            F.append(p)
        X.append(F)
    return (np.array(X), (du, dv), j1 + j2 // 2)

def espejo(loc, w=0.54, h=0.4, g=0.03, mad=None):
    x, y, z = loc
    mad = mad or pbr('wood_table_worn', '2k', 3.2, 1.0, tinte=(0.62, 0.4, 0.27))
    M = mat('Azogue', (0.9, 0.91, 0.89), 0.012, 1)
    R = Red(M.node_tree)
    b = M.node_tree.nodes['Principled BSDF']
    t = R.nodo('ShaderNodeTexCoord')
    q = R.nodo('ShaderNodeSeparateXYZ')
    R.une(t.outputs['Generated'], q.inputs[0])
    bo = R.m('MINIMUM', R.m('MINIMUM', q.outputs[0], R.m('SUBTRACT', 1, q.outputs[0])), R.m('MINIMUM', q.outputs[1], R.m('SUBTRACT', 1, q.outputs[1])))
    ma = R.m('MULTIPLY', R.rango(R.ruido(t.outputs['Object'], 60, 8), 0.44, 0.78), R.rango(bo, 0.0, 0.055, 1, 0))
    mx = R.nodo('ShaderNodeMix', data_type='RGBA')
    R.une(ma, mx.inputs[0])
    mx.inputs[6].default_value = (0.9, 0.91, 0.89, 1)
    mx.inputs[7].default_value = (0.1, 0.075, 0.05, 1)
    R.une(mx.outputs[2], b.inputs['Base Color'])
    R.une(R.m('ADD', 0.01, R.m('MULTIPLY', ma, 0.35)), b.inputs['Roughness'])
    v = malla('Vidrio', [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], M, False)
    v.location = (x, y, z + h / 2 + g + 0.012)
    v.rotation_euler = (-math.pi / 2, 0, 0)
    L = [v]
    br = bronce(0.24, (0.72, 0.5, 0.2))
    c = z + h / 2 + g + 0.012
    for s_ in (-1, 1):
        L += [caja((g, 0.034, h + 2 * g), (x + s_ * (w / 2 + g / 2 - 0.002), y - 0.008, c), mad, 0.006), caja((w + g, 0.034, g), (x, y - 0.008, c + s_ * (h / 2 + g / 2 - 0.002)), mad, 0.006), caja((0.0035, 0.006, h), (x + s_ * (w / 2 - 0.0015), y + 0.0105, c), br, 0.001), caja((w, 0.006, 0.0035), (x, y + 0.0105, c + s_ * (h / 2 - 0.0015)), br, 0.001), caja((0.05, 0.13, 0.016), (x + s_ * w * 0.36, y - 0.02, z + 0.008), mad, 0.005)]
    return (L, ((x, y - 0.008, c), (w / 2 + g - 0.002, 0.017, h / 2 + g - 0.002)), c + h / 2 + g - 0.002)

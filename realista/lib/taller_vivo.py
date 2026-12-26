from cosas import *

def nudo_vivo(e, loc, r, rot, claves, luz_=0.05, halo=0.02):
    o = nudo(e, loc, r, rot, 2.2)
    m = o.data.materials[0] = o.data.materials[0].copy()
    b = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    e.valor(b, 'default_value', [(q[0], 0.02 + 9 * q[1], *q[2:]) for q in claves])
    d = Vector((0, 0, 1))
    d.rotate(o.rotation_euler)
    L = luz('POINT', tuple(Vector(loc) + d * halo), 0, tam=0.004, color=(1, 0.62, 0.26))
    L.visible_camera = False
    e.valor(L.data, 'energy', [(q[0], luz_ * q[1], *q[2:]) for q in claves])
    return o

def agua_que_canta(e, cen, r, claves, k=430, am=0.00055):
    n = e.n
    nr, na = (46, 96)
    R_ = np.linspace(0, 1, nr) ** 0.9 * r
    A = np.arange(na) * math.tau / na
    X = np.outer(R_, np.cos(A))
    Y = np.outer(R_, np.sin(A))
    V = np.zeros((n, nr * na, 3), 'f4')
    V[:, :, 0] = X.ravel()
    V[:, :, 1] = Y.ravel()
    RR = np.hypot(X, Y).ravel()
    AA = np.arctan2(Y, X).ravel()
    fas = 0
    for f in range(1, n + 1):
        s = e.curva(claves, f)
        gi = f * 0.12
        V[f - 1, :, 2] = s * am * (np.cos(RR * k) * np.cos(f * 2.1) * (0.35 + 0.65 * (RR / r) ** 1.5) * (1 + 0.8 * np.cos(4 * (AA - gi)) * (RR / r) ** 2)) + am * 0.1 * np.sin(X.ravel() * 60 + f * 0.13)
    fs = [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nr - 1) for j in range(na)]
    m = mat('Agua', (0.55, 0.5, 0.4), 0.02, trans=1, ior=1.33)
    o = malla('Agua', V[0].tolist(), fs, m, True)
    o.location = cen
    from guante import _pc2
    d = os.path.join(RAIZ, 'salida', 'sim')
    os.makedirs(d, exist_ok=True)
    ruta = f"{d}/agua_{os.environ.get('PLANO', 'X')}.pc2"
    _pc2(ruta, V)
    c = o.modifiers.new('Cache', 'MESH_CACHE')
    c.cache_format = 'PC2'
    c.filepath = ruta
    c.frame_start = 1
    return o

def objetos(e, sitios):
    r = {}
    if 'violin' in sitios:
        from violin_entero import violin
        x, y, g = sitios['violin']
        P, O, CL, CU = violin(e, (x, y, 0.037), (0, 0, g), 0.75)
        r['violin'] = P
        for i, (a, b, c, d) in enumerate(CU):
            h = hilo(e, [tuple(a), tuple(b), tuple(c), tuple(d)], 0.0004, (0.6, 0.58, 0.5), 0.0)
            h.parent = P
    if 'reloj' in sitios:
        x, y, g = sitios['reloj']
        r['reloj'] = pieza('vintage_pocket_watch', 'vintage_pocket_watch', 1.4, (x, y, 0), g) if False else None
        from reloj import caja_reloj, bolsillo
        c = bpy.data.collections.new('Vacia')
        p, b = bolsillo(e, c, (x, y, 0), g, 0.046)
        r['reloj'] = p
    if 'busto' in sitios:
        import busto as B
        from P38 import mate
        x, y, g = sitios['busto']
        o = B.entero((x, y, 0), (0, 0, math.radians(g)), 0.6, 0)
        mate(o.data.materials[0])
        r['busto'] = o
    return r

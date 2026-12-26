from taller_vivo import *
import glob

def mesa_puesta(e, loc=(0.24, -0.03, 0), silla=(0.085, -0.06, 0), giro=0, humo=True):
    s = e.s
    x, y, _ = loc
    ma = pbr('wood_table_worn', '2k', 5, 1, tinte=(1.0, 0.72, 0.46))
    H = 0.074
    caja((0.176, 0.13, 0.008), (x, y, H - 0.004), ma, 0.0025)
    [setattr(torno([(0, 0), (0.0045, 0), (0.006, 0.008), (0.0042, 0.014), (0.006, 0.03), (0.005, 0.052), (0.007, 0.06), (0.007, H - 0.008), (0, H - 0.008)], ma, 24, 'Pata'), 'location', (x + a * 0.074, y + b * 0.052, 0)) for a in (-1, 1) for b in (-1, 1)]
    nx, ny = (70, 36)
    V = []
    F = []
    L, W = (0.215, 0.118)
    for i in range(nx + 1):
        for j in range(ny + 1):
            u = (i / nx - 0.5) * L
            v = (j / ny - 0.5) * W
            ex = max(0, abs(u) - 0.089)
            c = math.copysign(1, u)
            V.append((x + (u if ex == 0 else c * (0.0895 + 0.003 * math.sin(v * 150 + c) * min(1, ex * 60))), y + v, H + 0.0008 - ex * 0.98 + 0.0002 * math.sin(u * 90) * math.sin(v * 110)))
    F = [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for i in range(nx) for j in range(ny)]
    mt = malla('Mantel', V, F, mat('LinoM', (0.62, 0.57, 0.46), 0.85), True)
    so = mt.modifiers.new('G', 'SOLIDIFY')
    so.thickness = 0.0006
    lo = mat('Loza', (0.74, 0.71, 0.64), 0.22, capa=0.6)
    az = mat('FiloAzul', (0.03, 0.07, 0.2), 0.25, capa=0.6)
    z = H + 0.0014
    pl = torno([(0, 0), (0.012, 0), (0.016, 0.0015), (0.027, 0.0055), (0.0272, 0.0062), (0.016, 0.003), (0, 0.0022)], lo, 64, 'Plato')
    pl.location = (x - 0.036, y, z)
    fi = torno([(0.0255, 0.005), (0.0273, 0.0056), (0.0273, 0.0064), (0.0255, 0.0058)], az, 64, 'Filo')
    fi.location = (x - 0.036, y, z)
    ta = torno([(0, 0), (0.008, 0), (0.0105, 0.004), (0.0115, 0.012), (0.0118, 0.02), (0.011, 0.02), (0.0106, 0.012), (0.0098, 0.004), (0, 0.003)], lo, 48, 'Taza')
    ta.location = (x - 0.01, y + 0.036, z)
    as_ = hilo(e, [(0.0112 + 0.0065 * math.sin(t), 0, 0.0115 - 0.006 * math.cos(t)) for t in np.linspace(0.2, math.pi - 0.2, 16)], 0.0013, (0.74, 0.71, 0.64), 0, 'Asa')
    as_.data.materials[0] = lo
    as_.location = (x - 0.01, y + 0.036, z)
    te = torno([(0, 0.0155), (0.0108, 0.0155)], mat('Te', (0.16, 0.05, 0.012), 0.05), 40, 'Te')
    te.location = (x - 0.01, y + 0.036, z)
    pa = torno([(0, 0), (0.012, 0), (0.0155, 0.004), (0.015, 0.009), (0.01, 0.0135), (0, 0.015)], pbr('wood_table_worn', '2k', 30, 2, tinte=(1.9, 1.15, 0.55), rug=1.3), 40, 'Pan')
    pa.location = (x - 0.036, y, z + 0.0028)
    pa.scale = (1.0, 0.72, 1)
    fr = torno([(0, 0), (0.007, 0), (0.0095, 0.006), (0.008, 0.014), (0.0045, 0.02), (0.0055, 0.024), (0.0048, 0.024), (0.0038, 0.02), (0, 0.018)], mat('Verde', (0.03, 0.1, 0.07), 0.12, capa=0.7), 40, 'Florero')
    fr.location = (x + 0.05, y + 0.02, z)
    P0 = Vector((x + 0.05, y + 0.02, z + 0.02))
    ho = mat('Tallo', (0.06, 0.15, 0.04), 0.6)
    pe = mat('Petalo', (0.8, 0.76, 0.66), 0.6)
    ce = mat('Centro', (0.85, 0.48, 0.06), 0.6)
    for i, (dx, dy, h) in enumerate(((0.006, -0.004, 0.03), (-0.007, 0.002, 0.036), (0.002, 0.006, 0.042))):
        q = P0 + Vector((dx, dy, h))
        t = hilo(e, [tuple(P0 + Vector((dx * u * u, dy * u * u, h * u))) for u in np.linspace(0, 1, 10)], 0.0006, (0.06, 0.15, 0.04), 0, 'TalloF')
        t.data.materials[0] = ho
        d = Vector((dx * 18, dy * 18 - 0.35, 1)).normalized()
        Q = d.to_track_quat('Z', 'Y')
        for k in range(13):
            a = k * math.tau / 13
            v = [Q @ Vector((r * math.cos(a + w), r * math.sin(a + w), 0.0012 * (r / 0.008))) + q for r, w in ((0.002, -0.12), (0.0065, -0.2), (0.009, 0), (0.0065, 0.2), (0.002, 0.12))]
            malla('PetaloF', [tuple(p) for p in v], [(0, 1, 2, 3, 4)], pe, False)
        bo = torno([(0, -0.0005), (0.0026, 0), (0.002, 0.0014), (0, 0.0019)], ce, 20, 'CentroF')
        bo.location = q
        bo.rotation_mode = 'QUATERNION'
        bo.rotation_quaternion = Q
    ve = vela(e, (x + 0.062, y - 0.03, z), 0.034, 0.0, 0.0052, semilla=5) if False else None
    S = bpy.data.objects.new('Silla', None)
    s.collection.objects.link(S)
    S.location = silla
    S.rotation_euler.z = math.radians(giro)
    hs = 0.046
    po = lambda o, l, r=(0, 0, 0): (setattr(o, 'parent', S), setattr(o, 'location', l), setattr(o, 'rotation_euler', r))
    po(caja((0.058, 0.056, 0.006), (0, 0, 0), ma, 0.0022), (0, 0, hs - 0.003))
    for a in (-1, 1):
        for b in (-1, 1):
            po(torno([(0, 0), (0.0026, 0), (0.0036, 0.01), (0.0028, 0.016), (0.004, 0.028), (0.0032, hs - 0.006), (0, hs - 0.006)], ma, 20, 'PataS'), (a * 0.022, b * 0.021, 0), (b * 0.05, -a * 0.05, 0))
        po(torno([(0, 0), (0.0014, 0), (0.0014, 0.044), (0, 0.044)], ma, 12, 'Trav'), (-0.022, a * 0.0215, 0.018), (0, math.pi / 2, 0))
    for b in (-0.021, 0.021):
        po(torno([(0, 0), (0.0032, 0), (0.0026, 0.02), (0.0036, 0.04), (0.0026, 0.062), (0.004, 0.07), (0, 0.073)], ma, 20, 'Montante'), (-0.0255, b, hs - 0.002), (0, -0.13, 0))
    for b in (-0.01, 0, 0.01):
        po(torno([(0, 0), (0.0017, 0), (0.0022, 0.024), (0.0016, 0.05), (0, 0.05)], ma, 14, 'Barrote'), (-0.0262, b, hs), (0, -0.13, 0))
    po(caja((0.005, 0.054, 0.016), (0, 0, 0), ma, 0.002), (-0.0342, 0, hs + 0.056), (0, -0.13, 0))
    cj = malla('CojinS', *_cojin(0.05, 0.0085), mat('PanoRojo', (0.2, 0.025, 0.02), 0.85), True)
    po(cj, (0.002, 0, hs + 0.0045))
    from guante import Guante
    v, f = Guante.cose(None, [(Vector((0.0205 * math.copysign(abs(math.cos(t)) ** 0.5, math.cos(t)), 0.0205 * math.copysign(abs(math.sin(t)) ** 0.5, math.sin(t)), 0.004)), Vector((0, 0, 1))) for t in np.linspace(0, math.tau, 80)], paso=0.003, largo=0.0021, r=0.0003)
    b = malla('BordeS', v, f, mat('HiloS', (0.8, 0.5, 0.14), 0.4, 0.3, emision=(1, 0.5, 0.14), fuerza=0.15), True)
    po(b, (0.002, 0, hs + 0.0045))
    return (S, dict(silla=Vector(silla) + Vector((-0.0315, 0, hs + 0.057))))

def _cojin(l, h, n=22):
    V = []
    F = []
    for s_ in (1, -1):
        for i in range(n + 1):
            for j in range(n + 1):
                u, v = (i / n * 2 - 1, j / n * 2 - 1)
                V.append((u * l / 2 * (1 - 0.05 * v * v), v * l / 2 * (1 - 0.05 * u * u), s_ * h / 2 * ((1 - u ** 4) * (1 - v ** 4)) ** 0.5))
    k = (n + 1) ** 2
    for i in range(n):
        for j in range(n):
            a = i * (n + 1) + j
            F += [(a, a + n + 1, a + n + 2, a + 1), (k + a, k + a + 1, k + a + n + 2, k + a + n + 1)]
    return (V, F)

def lampara_grande(e, loc=(0.16, -0.02, 1.02), cadena=0.34, tira=None, claves=None, energia=48):
    s = e.s
    x, y, z = loc
    es = mat('EsmalteV', (0.012, 0.05, 0.036), 0.16, capa=0.8)
    la = bronce(0.2, (0.8, 0.57, 0.24))
    p = torno([(0, 0.075), (0.02, 0.075), (0.024, 0.06), (0.06, 0.04), (0.15, 0.004), (0.162, -0.012), (0.16, -0.014), (0.148, 0.0), (0.058, 0.034), (0.0, 0.05)], es, 96, 'PantallaG')
    p.location = loc
    bl = mat('BlancoG', (0.85, 0.8, 0.68), 0.35)
    p.data.materials.append(bl)
    for q in p.data.polygons:
        q.material_index = 1 if q.normal.z < -0.2 else 0
    co = torno([(0, 0.07), (0.004, 0.07), (0.004, 2.3), (0, 2.3)], la, 12, 'Cordon')
    co.location = loc
    fo = mat('FocoG', (1, 0.9, 0.75), 0.3, emision=(1, 0.72, 0.42), fuerza=1)
    b = torno([(0, -0.03), (0.018, -0.024), (0.026, -0.006), (0.02, 0.014), (0.01, 0.034), (0, 0.036)], fo, 40, 'FocoG')
    b.location = loc
    b.visible_shadow = False
    b.visible_diffuse = False
    claves = claves or [(e.ini, 0)]
    e.valor(fo.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 'default_value', [(c[0], c[1] * 14, *c[2:]) for c in claves])
    L = luz('AREA', (x, y, z - 0.02), 0, (x, y, 0), 0.13, (1, 0.72, 0.42))
    L.data.shape = 'DISK'
    L.visible_camera = False
    e.valor(L.data, 'energy', [(c[0], c[1] * energia, *c[2:]) for c in claves])
    C = Vector((x + 0.09, y - 0.06, z - 0.005))
    ani = lambda f: C + Vector((0, 0, -cadena - (e.curva(tira, f) if tira else 0)))
    ca = bpy.data.objects.new('CadenaG', None)
    s.collection.objects.link(ca)
    n = int(cadena / 0.0062)
    me = torno([(0, -0.0019), (0.0013, -0.0013), (0.0019, 0), (0.0013, 0.0013), (0, 0.0019)], la, 10, 'Cuenta').data
    for o in [o for o in s.objects if o.name.startswith('Cuenta')]:
        bpy.data.objects.remove(o)
    for i in range(n):
        o = bpy.data.objects.new('CuentaC', me)
        s.collection.objects.link(o)
        o.parent = ca
        o.location = (0, 0, -i * 0.0062)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0085, minor_radius=0.0014, major_segments=36, minor_segments=10)
    t = bpy.context.object
    t.data.materials.append(la)
    t.data.shade_smooth()
    t.rotation_euler = (math.pi / 2, 0, 0.3)
    t.parent = ca
    t.location = (0, 0, -cadena - 0.0085)
    for f in range(1, e.n + 1):
        ca.location = C + Vector((0, 0, -(e.curva(tira, f) if tira else 0)))
        ca.keyframe_insert('location', frame=f)
    e._lin(ca)
    return (lambda f: ani(f) + Vector((0, 0, -0.0165)), L)

def pared_dibujos(e, y=-2.35, x0=-1.55, x1=1.75, z0=-0.12, z1=1.62, semilla=6, cuantos=62):
    s = e.s
    X = []
    pa = caja((5.2, 0.06, 4.2), (0, y - 0.03, 1.3), pbr('clay_plaster', '2k', 0.55, 1, tinte=(0.7, 0.62, 0.52)), 0)
    X.append(pa)
    r = random.Random(semilla)
    fs = sorted(glob.glob(os.path.join(RAIZ, 'lib', 'dibujos', '*.jpg')))
    MT = []
    la = bronce(0.25, (0.8, 0.57, 0.24))
    for f in fs:
        M = bpy.data.materials.new('Dibujo')
        M.use_nodes = True
        N = M.node_tree
        b = N.nodes['Principled BSDF']
        t = N.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(f)
        N.links.new(t.outputs[0], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = 0.85
        MT.append(M)
    G = []
    it = 0
    while len(G) < cuantos and it < 6000:
        it += 1
        h = r.uniform(0.2, 0.36) if it > 400 else r.uniform(0.34, 0.46)
        cx, cz = (r.uniform(x0, x1), r.uniform(z0, z1))
        d = min([math.hypot((cx - a) / 1, (cz - c) / 1.25) - (h + k) * 0.31 for a, c, k in G], default=1)
        if d < -0.012 or (d > 0.1 and len(G) > 4 and (it < 4000)):
            continue
        G.append((cx, cz, h))
    ch = min(range(len(G)), key=lambda i: math.hypot(G[i][0] - 0.08, G[i][1] - 0.72))
    ord_ = list(range(16))
    for i, (cx, cz, h) in enumerate(G):
        w = h * 720 / 944
        nx, nz = (8, 10)
        V = []
        F = []
        U = []
        b0, b1 = (r.uniform(0, 0.016), r.uniform(0, 0.02))
        a = r.uniform(-0.09, 0.09)
        for j in range(nz + 1):
            for k in range(nx + 1):
                u, v = (k / nx, j / nz)
                px, pz = ((u - 0.5) * w, (v - 0.5) * h)
                de = 0.0015 + b0 * max(0, 0.45 - v) ** 2 * 4 * u + b1 * max(0, 0.4 - v) ** 2 * 5 * (1 - u)
                V.append((cx + px * math.cos(a) - pz * math.sin(a), y + de + 0.0008 * (i % 5), cz + px * math.sin(a) + pz * math.cos(a)))
                U.append((1 - u, v))
        F = [(j * (nx + 1) + k, (j + 1) * (nx + 1) + k, (j + 1) * (nx + 1) + k + 1, j * (nx + 1) + k + 1) for j in range(nz) for k in range(nx)]
        o = malla('Hoja', V, F, MT[(i * 5 + i // 16) % len(MT)], True)
        l = o.data.uv_layers.new(name='UV')
        [setattr(l.data[q.index], 'uv', U[q.vertex_index]) for q in o.data.loops]
        X.append(o)
        q = torno([(0, 0.0), (0.0045, 0.0), (0.0055, 0.002), (0.003, 0.0045), (0, 0.005)], la, 20, 'Chinche')
        q.rotation_euler = (-math.pi / 2, 0, 0)
        q.location = (cx - h * 0.45 * math.sin(a), y + 0.004, cz + h * 0.45 * math.cos(a))
        X.append(q)
    return (X, G)

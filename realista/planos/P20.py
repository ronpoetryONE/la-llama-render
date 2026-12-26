from bloque_c import *
from nucleo import *
ORDEN = 64
ASIENTA = 112
AJUSTES = dict(muestras=24, paso=2)
SONIDOS = [(ORDEN, 'v2_arena', 0.11, 'largo'), (ORDEN + 30, 'paper', 0.08)]
LAR, ALT = (0.13, 0.195)

def perfil(ang0, cae, largo, n, alza=0, curva=1.6):
    P = [(0, 0)]
    ds = largo / n
    for i in range(n):
        s = (i + 0.5) * ds
        a = ang0 * math.exp(-(s / 0.0135) ** 1.15) - cae * min(1, s / 0.05) + alza * (s / largo) ** curva
        P.append((P[-1][0] + math.cos(a) * ds, P[-1][1] + math.sin(a) * ds))
    return P

def hoja(lado, pf, z0, alto, m, ny=14, y0=0, onda=0, sem=0, fun=None):
    V = []
    C = []
    UV = []
    n = len(pf) - 1
    for j in range(ny + 1):
        for i, (x, z) in enumerate(pf if fun is None else fun(j / ny)):
            q = noise.noise(Vector((x * 22, j * 0.33, sem * 3.7))) * onda * (i / n)
            V.append((lado * (x + 0.0005), (j / ny - 0.5) * alto + y0, z0 + z + q))
            UV.append((i / n if lado > 0 else 1 - i / n, j / ny))
    for j in range(ny):
        for i in range(n):
            a = j * (n + 1) + i
            C.append((a, a + 1, a + n + 2, a + n + 1) if lado > 0 else (a, a + n + 1, a + n + 2, a + 1))
    o = malla('Hoja', V, C, m, True)
    u = o.data.uv_layers.new(name='UV')
    u.data.foreach_set('uv', [c for l in o.data.loops for c in UV[l.vertex_index]])
    return o

def papel(img=None):
    M, a = material('Papel', Roughness=0.82)
    uv = a.obj('UV')
    x, y, _ = a.xyz(uv)
    p = a.obj('Object')
    borde = a.m('MINIMUM', a.m('MINIMUM', x, 1 - x) * 0.667, a.m('MINIMUM', y, 1 - y))
    b = a.rango(borde + a.ruido(p, 55, 5) * 0.05, 0.02, 0.115, 1, 0)
    man = a.rango(a.ruido(p, 38, 6, 0.7), 0.6, 0.8) * 0.5
    fib = a.ruido(a.vm('MULTIPLY', p, (900, 2600, 900)), 1, 3, 0.6)
    c = a.mix(b, (0.8, 0.69, 0.5), (0.5, 0.33, 0.165))
    c = a.mix(man, c, (0.55, 0.36, 0.18))
    c = a.mix(a.rango(fib, 0.3, 0.75, 0, 0.13), c, (0.52, 0.4, 0.25))
    n = a.bump(fib * 0.35 + a.ruido(p, 300, 4) * 0.8, 0.00012, 0.55)
    if img:
        c = a.mix(a.img(img, a.vec(1 - x, y)) * 0.055, c, (0.2, 0.13, 0.08))
    a.pon(Base_Color=c, Normal=n)
    tr = a.nodo('ShaderNodeBsdfTranslucent', {'Color': a.mix(0.5, c, (1, 0.78, 0.48), 'MULTIPLY')})
    ms = a.nodo('ShaderNodeMixShader', {0: 0.22})
    a.N.links.new(a.b.outputs[0], ms.inputs[1])
    a.N.links.new(tr.outputs[0], ms.inputs[2])
    a.sale(ms)
    return M

def canto():
    M, a = material('Canto', Roughness=0.85)
    p = a.obj('Object')
    x, y, z = a.xyz(p)
    w = a.vec(x * 18, y * 18, z * 5200 + a.ruido(p, 40, 3) * 9)
    l = a.ruido(w, 1, 2, 0.7)
    l2 = a.ruido(a.vec(x * 7, y * 7, z * 1500 + a.ruido(p, 20, 2) * 6), 1, 2, 0.6)
    a.pon(Base_Color=a.mix(a.rango(l, 0.32, 0.62), (0.2, 0.115, 0.05), a.mix(a.ruido(p, 45, 4), (0.66, 0.49, 0.28), (0.5, 0.33, 0.16))), Normal=a.bump(l + l2 * 1.4, 0.0009, 0.9))
    return M

def bloque_hojas(lado, pf, z0, m):
    n = len(pf) - 1
    V = []
    C = []
    y = ALT / 2
    for s in (-1, 1):
        b = len(V)
        for i, (x, z) in enumerate(pf):
            V += [(lado * (x + 0.0004), s * (y - 0.0004), z0 + z - 0.0003), (lado * (x * 1.0 + 0.004 * i / n), s * (y - 0.0004), 0.0035)]
        for i in range(n):
            a = b + 2 * i
            C.append((a, a + 2, a + 3, a + 1) if s * lado < 0 else (a, a + 1, a + 3, a + 2))
    b = len(V)
    x, z = pf[-1]
    k = 10
    for j in range(k + 1):
        yy = (j / k * 2 - 1) * (y - 0.0004)
        V += [(lado * (x + 0.0004), yy, z0 + z - 0.0003), (lado * (x + 0.0022), yy, (z0 + z) * 0.5), (lado * (x + 0.004), yy, 0.0035)]
    for j in range(k):
        for q in (0, 1):
            a = b + 3 * j + q
            C.append((a, a + 1, a + 4, a + 3) if lado < 0 else (a, a + 3, a + 4, a + 1))
    return malla('Bloque', V, C, m, False)

def letras(P, sup):
    D = np.load(os.path.join(os.path.dirname(REC), 'lib', 'bloque_c_img', 'letras.npz'))
    pts, lar, gli, L = (D['puntos'], D['largos'], D['glifo'], D['letras'])
    ini = np.r_[0, np.cumsum(lar)]

    def mt(nom, col, rug, metal):
        M, a = material(nom, Metallic=metal)
        p = a.obj('Object')
        u = a.atrib('azar', 'INSTANCER')
        r = a.ruido(p, 3.1, 4, 0.6)
        a.pon(Base_Color=a.mix(r * 0.6 + u * 0.25, col, tuple((c * 1.9 + 0.004 for c in col)) if not metal else (0.8, 0.42, 0.12)), Roughness=a.rango(r, 0.3, 0.7, rug, rug + 0.22), Normal=a.bump(a.ruido(p, 9, 4, 0.6), 0.02, 0.5))
        return M
    MT = (mt('TintaLetra', (0.014, 0.01, 0.008), 0.34, 0), mt('OroLetra', (1.0, 0.6, 0.2), 0.18, 1), mt('Rubrica', (0.23, 0.014, 0.008), 0.38, 0))
    bases = []
    ind = {}
    cen = {}
    for g, mk in sorted({(int(l[1]), int(l[6])) for l in L}):
        cv = bpy.data.curves.new('Letra', 'CURVE')
        cv.dimensions = '2D'
        cv.fill_mode = 'BOTH'
        cv.extrude = 0.03 if mk < 2 else 0.011
        cv.bevel_depth = 0.007 if mk < 2 else 0.003
        cv.bevel_resolution = 1
        cv.offset = -0.004
        ks = np.nonzero(gli == g)[0]
        Q = np.concatenate([pts[ini[k]:ini[k + 1]] for k in ks])
        c = (Q.min(0) + Q.max(0)) / 2
        cen[g] = c
        for k in ks:
            q = pts[ini[k]:ini[k + 1]] - c
            sp = cv.splines.new('POLY')
            sp.points.add(len(q) - 1)
            sp.points.foreach_set('co', np.c_[q, np.zeros(len(q)), np.ones(len(q))].astype(np.float32).ravel())
            sp.use_cyclic_u = True
        o = bpy.data.objects.new('L', cv)
        bpy.context.scene.collection.objects.link(o)
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(o)
        o = bpy.data.objects.new('L', me)
        bpy.context.scene.collection.objects.link(o)
        me.materials.clear()
        me.materials.append(MT[mk])
        ind[g, mk] = len(bases)
        bases.append(o)
    N = len(L)
    g = np.random.default_rng(23)
    tipo = np.array([ind[int(l[1]), int(l[6])] for l in L])
    cu = L[:, 4] * 0.001
    pag = L[:, 0].astype(int)
    mk = L[:, 6].astype(int)
    X = L[:, 2] + np.array([cen[int(k)][0] for k in L[:, 1]]) * L[:, 4]
    Y = L[:, 3] - np.array([cen[int(k)][1] for k in L[:, 1]]) * L[:, 4]
    Fi = np.empty((N, 3))
    Rf = np.zeros((N, 3))
    Ca = np.empty((N, 3))
    Rc = np.empty((N, 3))
    alto = cu * 0.037
    for i in range(N):
        p, an = sup(pag[i], X[i], Y[i])
        Fi[i] = p
        Rf[i, 1] = -an
        Fi[i] += np.array((-math.sin(an), 0, math.cos(an))) * alto[i]
    aire = g.random(N) < 0.2
    aire[mk == 2] = False
    vis = [(1, 34, 70), (1, 62, 52), (1, 95, 84), (1, 48, 102), (1, 108, 40), (1, 24, 118), (1, 82, 118), (0, 96, 74), (1, 70, 86), (1, 112, 108), (0, 70, 110)]
    k_oro = 0
    for i in range(N):
        while True:
            pg = int(g.random() < 0.56)
            x = g.uniform(3, 127)
            y = g.uniform(4, 191)
            d = 0.5 + 0.9 * noise.noise(Vector((x * 0.045 + pg * 7, y * 0.045, 3))) + 0.4 * noise.noise(Vector((x * 0.13, y * 0.13, pg * 5)))
            if g.random() < d:
                break
        if mk[i] == 1:
            pg, x, y = vis[k_oro % 11]
            k_oro += 1
            aire[i] = False
        if mk[i] == 2:
            pg, x, y = (1, 58, 98)
        p, an = sup(pg, x, y)
        giro = g.uniform(-math.pi, math.pi) if mk[i] != 2 else -0.62
        tx, ty = g.normal(0, 0.16, 2)
        nor = Vector((-math.sin(an), 0, math.cos(an)))
        M = Matrix.Rotation(-an, 3, 'Y') @ Matrix.Rotation(giro, 3, 'Z') @ Euler((tx if mk[i] < 2 else 0.05, ty if mk[i] < 2 else 0.04, 0)).to_matrix()
        h = alto[i] + cu[i] * 0.42 * math.hypot(tx, ty) * (mk[i] < 2) + (abs(g.normal(0, 0.0005)) if mk[i] == 0 else 0.0009)
        if aire[i]:
            M = Euler(g.uniform(-math.pi, math.pi, 3)).to_matrix()
            h = 0.004 + 0.075 * g.random() ** 1.5
        Ca[i] = np.array(p) + np.array(nor) * h
        Rc[i] = M.to_euler()
    Rc = Rf + ((Rc - Rf + math.pi) % (2 * math.pi) - math.pi)
    W = np.where(aire[:, None], g.normal(0, 0.35, (N, 3)), 0)
    V = np.where(aire[:, None], g.normal(0, 0.0022, (N, 3)), 0)
    ren = L[:, 5] / max(1, L[:, 5].max())
    dur = 24 + g.random(N) * 7
    t0 = ORDEN + (ASIENTA - ORDEN - 31) * (ren * 0.8 + 0.2 * g.random(N))
    t0[mk == 1] = ASIENTA - 31 + np.linspace(-4, 0, (mk == 1).sum())
    dur[mk == 1] = 27
    t0[mk == 2] = ORDEN + 2
    dur[mk == 2] = 30
    sube = 0.01 + 0.026 * g.random(N)
    sube[mk == 2] = 0.016
    lado = g.normal(0, 0.01, (N, 2))
    esc = cu.copy()
    o, pon = instancias('Letras', bases, Ca, tipo, esc, Rc)
    o.parent = P

    def mover(f):
        t = np.minimum(f, t0) / 24
        e = liso((f - t0) / dur)[:, None]
        a = Ca + V * t[:, None]
        r = Rc + W * t[:, None]
        b = np.sin(math.pi * e[:, 0])
        q = a + (Fi - a) * e
        q[:, 2] += sube * b
        q[:, :2] += lado * b[:, None]
        pon(q, r + (Rf - r) * np.clip(e * 1.12, 0, 1))
    return mover

def libro(s):
    D = os.path.join(os.path.dirname(REC), 'lib', 'bloque_c_img')
    iz = bpy.data.images.load(D + '/pagina_izq.png')
    de = bpy.data.images.load(D + '/pagina_der.png')
    for i in (iz, de):
        i.colorspace_settings.name = 'Non-Color'
    pd, pi, pb, mc = (papel(iz), papel(de), papel(), canto())
    z0 = 0.0045
    n0 = 64
    cu = pbr('fabric_leather_02', '2k', 7, 1.0, tinte=(0.3, 0.17, 0.1))
    L = []
    for l in (-1, 1):
        o = caja((LAR + 0.012, ALT + 0.012, 0.0034), (l * ((LAR + 0.012) / 2 + 0.003), 0, 0.0017), cu, 0.0012)
        L.append(o)
    L.append(caja((0.02, ALT + 0.012, 0.003), (0, 0, 0.0012), cu, 0.001))
    for lado, m, a0, cae in ((1, pd, 1.13, 0.075), (-1, pi, 1.05, 0.095)):
        pf = perfil(a0, cae, LAR - 0.002, n0)
        L.append(bloque_hojas(lado, pf, z0, mc))
        L.append(hoja(lado, perfil(a0, cae, LAR - 0.002, n0), z0, ALT, pb))
        for k in range(5):
            r = random.Random(k * 7 + lado)
            L.append(hoja(lado, perfil(a0 + 0.02 * k, cae - 0.01 * (k + 1) * r.uniform(0.6, 1.4), LAR - 0.0025 * r.random(), n0), z0 + 0.00016 * (k + 1), ALT - 0.001 * r.random(), pb, onda=0.0012, sem=k + lado * 9, y0=r.uniform(-0.0006, 0.0006)))
        if lado < 0:
            L.append(hoja(lado, perfil(a0 + 0.12, cae - 0.055, LAR, n0), z0 + 0.0011, ALT, m, ny=20, onda=0.0015, sem=31))
    PF = (perfil(1.17, 0.04, LAR, n0), perfil(1.25, 0.012, LAR, n0))
    L.append(hoja(1, PF[1], z0 + 0.0011, ALT, pd, ny=40))

    def sup(pag, x, y):
        u = x / 130 if pag else 1 - x / 130
        q = min(max(u, 0), 0.9999) * n0
        i = int(q)
        (x0, za), (x1, zb) = (PF[pag][i], PF[pag][i + 1])
        k = q - i
        X = x0 + (x1 - x0) * k
        Z = za + (zb - za) * k + z0 + 0.0011
        m = 1 if pag else -1
        v = 1 - y / 195
        if not pag:
            Z += noise.noise(Vector((X * 22, v * 20 * 0.33, 31 * 3.7))) * 0.0015 * u
        return ((m * (X + 0.0005), (v - 0.5) * ALT, Z), math.atan2(zb - za, x1 - x0) * m)
    ms, a = material('Seda', Base_Color=(0.2, 0.012, 0.01), Roughness=0.38, Sheen_Weight=0.5)
    p = a.obj('UV')
    a.pon(Normal=a.bump(a.m('SINE', a.xyz(p)[0] * 160), 0.0002, 0.5))
    V = []
    C = []
    UV = []
    pts = [Vector((-0.004, 0.105, 0.01)), Vector((0.001, 0.06, 0.0075)), Vector((0.0025, -0.03, 0.0075)), Vector((0.0, -0.099, 0.0068)), Vector((-0.006, -0.112, 0.0045)), Vector((-0.016, -0.132, 0.0008)), Vector((-0.034, -0.15, 0.0011)), Vector((-0.048, -0.176, 0.0009))]
    for i in range(71):
        u = i / 70 * (len(pts) - 1)
        k = min(int(u), len(pts) - 2)
        q = u - k
        P = [pts[max(0, min(len(pts) - 1, k + j))] for j in (-1, 0, 1, 2)]
        c = 0.5 * (2 * P[1] + (P[2] - P[0]) * q + (2 * P[0] - 5 * P[1] + 4 * P[2] - P[3]) * q * q + (3 * P[1] - P[0] - 3 * P[2] + P[3]) * q ** 3)
        d = (P[2] - P[0]).normalized()
        w = Vector((0, 0, 1)).cross(d).normalized() * 0.0032
        for e in (-1, 1):
            V.append(tuple(c + w * e + Vector((0, 0, 0.0007 * e * math.sin(i * 0.21)))))
            UV.append(((e + 1) / 2, i / 9))
    for i in range(70):
        C.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    ci = malla('Cinta', V, C, ms, True)
    u = ci.data.uv_layers.new(name='UV')
    u.data.foreach_set('uv', [c for l in ci.data.loops for c in UV[l.vertex_index]])
    ci.modifiers.new('S', 'SOLIDIFY').thickness = 0.0003
    L.append(ci)
    P = bpy.data.objects.new('Libro', None)
    s.collection.objects.link(P)
    for o in L:
        o.parent = P
    P.rotation_euler = (0, 0, math.radians(-7))
    return (P, letras(P, sup))

def construir(s, n):
    P, mv = libro(s)
    cada_cuadro(mv)
    plano(2.4, (0, 0.3, 0), pbr('wood_table_worn', '2k', 1.1, 1.0, tinte=(0.34, 0.25, 0.2), rug=0.75))
    luz('SPOT', (-1.25, 1.05, 0.74), 520, (0.05, 0.02, 0), 0.016, (1.0, 0.72, 0.42), angulo=math.radians(17), mezcla=0.35)
    mm = mat('Marco', (0.02, 0.02, 0.02), 0.9)
    for q in (-0.075, 0.088):
        o = caja((0.014, 0.014, 1.2), (-0.8 + 0.61 * q, 0.7 + 0.79 * q, 0.45), mm, 0)
        o.visible_camera = False
    luz('AREA', (-0.9, 0.5, 0.9), 4, (0, 0, 0), 0.6, (0.5, 0.66, 1.0))
    cielo('lythwood_room', 0.035, visible=False)
    polvo(900, (0, 0.1, 0.16), (0.7, 0.6, 0.32), 0.00022, (0.006, 0.004, 0.004), (1, 0.9, 0.75))
    bpy.context.view_layer.update()
    w = lambda x, y, z: P.matrix_world @ Vector((x, y, z))
    m1 = w(0.043, -0.004, 0.016)
    m2 = w(0.07, 0.024, 0.016)
    c = camara((0.1, -0.4, 0.3), tuple(m1), 58, foco=tuple(m1), f=9.0)
    recorrido(c, [(1, tuple(m1 + Vector((0.045, -0.285, 0.245))), tuple(m1)), (n, tuple(m2 + Vector((0.02, -0.17, 0.185))), tuple(m2))], 0.001)

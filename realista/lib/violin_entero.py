import violin as V_
from violin import *
from cosas import *
MMv = 0.001

def _barre(nombre, P, W, H, m, X=None):
    P = np.array(P, float)
    n = len(P)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-09
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    vs = []
    K = 20
    for i in range(n):
        for k in range(K):
            a = k * math.tau / K
            c, s = (math.cos(a), math.sin(a))
            q = 0.42
            x = math.copysign(abs(c) ** q, c) * W[i] / 2
            h = math.copysign(abs(s) ** q, s) * H[i] / 2
            vs.append((x * MMv, (P[i][0] + N[i][0] * h) * MMv, (P[i][1] + N[i][1] * h) * MMv))
    fs = [(i * K + k, i * K + (k + 1) % K, (i + 1) * K + (k + 1) % K, (i + 1) * K + k) for i in range(n - 1) for k in range(K)] + [tuple(range(K))[::-1], tuple(((n - 1) * K + k for k in range(K)))]
    return malla(nombre, vs, fs, m, True)

def violin(e, loc=(0, 0, 0), rot=(0, 0, 0), k=0.75):
    s = e.s
    P = bpy.data.objects.new('Violin', None)
    s.collection.objects.link(P)
    P.location = loc
    P.rotation_euler = [math.radians(a) for a in rot]
    P.scale = (k,) * 3
    T = Tapa(0.8)
    O = {}
    eb = ebano()
    ar = arce((0.5, 0.17, 0.045), (0.24, 0.06, 0.015), 1)
    ma = arce((0.56, 0.24, 0.075), (0.26, 0.08, 0.022), 1)

    def pon(n_, o):
        me = o.data
        V = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get('co', V)
        V = V.reshape(-1, 3)
        c = (V.min(0) + V.max(0)) / 2
        for m_ in me.materials:
            pass
        me.attributes.new('casa3', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', V.astype('f4').ravel())
        V -= c
        me.vertices.foreach_set('co', V.ravel())
        me.update()
        q = bpy.data.objects.new(n_, None)
        s.collection.objects.link(q)
        q.parent = P
        q.location = c
        o.parent = q
        O[n_] = (q, Vector(c))
        return q
    tp = T.malla(abeto(), arce((0.3, 0.135, 0.042), (0.16, 0.06, 0.018)))
    b = puente(T, arce((0.66, 0.41, 0.18), (0.42, 0.22, 0.085)))
    zp = T.z(15, PUENTE)
    q = pon('tapa', tp)
    b.parent = q
    b.location = -O['tapa'][1]
    E0 = T.E
    T.E = np.full_like(T.E, 50.0)
    fo = T.malla(arce((0.52, 0.2, 0.055), (0.24, 0.065, 0.018), 1), arce((0.3, 0.135, 0.042), (0.16, 0.06, 0.018)))
    T.E = E0
    for v in fo.data.vertices:
        v.co.z = -0.032 - v.co.z
    fo.data.flip_normals()
    pon('fondo', fo)
    L = [(x * MMv, y * MMv) for x, y in encoger(T.sil, 2.8)]
    n = len(L)
    a = malla('Aros', [(x, y, -0.0325) for x, y in L] + [(x, y, -0.0004) for x, y in L], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], ar, True)
    so = a.modifiers.new('G', 'SOLIDIFY')
    so.thickness = 0.0012
    so.offset = -1
    q = pon('aros', a)
    cl = arce((0.62, 0.44, 0.24), (0.44, 0.28, 0.13))
    c0 = O['aros'][1]
    for x, y, w, d in ((0, 13, 26, 12), (0, 341, 26, 12), (74, 139, 12, 12), (-74, 139, 12, 12), (63, 236, 10, 10), (-63, 236, 10, 10)):
        t = caja((w * MMv, d * MMv, 0.031), (x * MMv - c0.x, y * MMv - c0.y, -0.0163 - c0.z), cl, 0.002)
        t.parent = q
    alt = lambda y: zp + ARRIBA - (y - PUENTE) * 0.066

    def losa(nombre, y0, y1, w0, w1, z0, z1, g, R=42, kk=30):
        V = []
        C = []
        m = 16
        for i in range(kk + 1):
            t = i / kk
            y = y0 + (y1 - y0) * t
            w = w0 + (w1 - w0) * t
            z = z0 + (z1 - z0) * t
            for j in range(m + 1):
                u = j / m * 2 - 1
                x = u * (w / 2)
                V.append((x * MMv, y * MMv, (z - (R - math.sqrt(R * R - x * x))) * MMv))
            for j in range(m + 1):
                u = 1 - j / m * 2
                x = u * (w / 2 - 0.4)
                V.append((x * MMv, y * MMv, (z - g) * MMv))
        q = 2 * (m + 1)
        C = [(i * q + j, i * q + (j + 1) % q, (i + 1) * q + (j + 1) % q, (i + 1) * q + j) for i in range(kk) for j in range(q)] + [tuple(range(q))[::-1], tuple((kk * q + j for j in range(q)))]
        o = malla(nombre, V, C, eb, True)
        o.data.set_sharp_from_angle(angle=math.radians(40))
        return o
    dz = losa('Diapason', 253, 486, 42.5, 25, alt(253) - 6.0, alt(486) - 2.2, 7.0)
    ys = np.linspace(343, 486, 26)
    zf = [alt(y) - 9.2 for y in ys]
    PA = [(y, z - 8 - 10 * math.exp(-((y - 343) / 16) ** 2)) for y, z in zip(ys, zf)]
    W = [33 - 9 * (y - 343) / 143 for y in ys]
    H = [17 + 20 * math.exp(-((y - 343) / 16) ** 2) - 3 * (y - 343) / 143 for y in ys]
    z1 = PA[-1][1]
    for i in range(1, 14):
        u = i / 13
        PA.append((486 + 66 * u, z1 - 1 - 11 * u * u))
        W.append(24 - 9 * u)
        H.append(16 + 5 * math.sin(math.pi * u) - 4 * u)
    y2, z2 = PA[-1]
    r0 = 13.5
    for i in range(1, 86):
        u = i / 85
        w = -math.pi / 2 + 0
        a_ = u * math.tau * 1.9
        r = r0 * (1 - u) ** 0.85 + 2.2
        cy, cz = (y2 + 2, z2 + r0 + 2.2)
        PA.append((cy + r * math.sin(a_), cz - r * math.cos(a_)))
        W.append(15 + 13 * u)
        H.append(9 - 5.2 * u)
    mg = _barre('Mango', PA, W, H, ma)
    q = pon('mango', mg)
    dz.parent = q
    dz.location = -O['mango'][1]
    ce = caja((0.024, 0.004, 0.007), (0, 0.488, (alt(488) - 3) * MMv), mat('Hueso', (0.8, 0.74, 0.6), 0.35), 0.0008)
    ce.parent = q
    ce.location = Vector(ce.location) - O['mango'][1]
    pon('cordal', losa('Cordal', 22, 141, 20, 43, zp + 7, zp + 21.5, 6.5))
    CL = []
    for i in range(4):
        l = 1 if i % 2 else -1
        y = 500 + 12.5 * i
        z = np.interp(y, [p[0] for p in PA[25:39]], [p[1] for p in PA[25:39]]) + 2
        c = torno([(0, -0.03), (0.0028, -0.03), (0.0036, 0.006), (0.0056, 0.0085), (0.0058, 0.0105), (0.004, 0.012), (0.0036, 0.0145), (0, 0.0145)], eb, 24, 'Clavija')
        ca = torno([(0, -0.0115), (0.006, -0.0095), (0.01, -0.004), (0.0112, 0.001), (0.01, 0.006), (0.006, 0.0095), (0, 0.0108)], eb, 30, 'Pala')
        ca.scale = (1, 0.3, 1)
        ca.parent = c
        ca.location = (0, 0, 0.0235)
        q = bpy.data.objects.new(f'clavija{i}', None)
        s.collection.objects.link(q)
        q.parent = O['mango'][0]
        q.location = Vector((l * 0.012, y * MMv, z * MMv)) - O['mango'][1]
        c.parent = q
        c.rotation_euler = (0, l * math.pi / 2, 0)
        CL.append((q, Vector((0, y, z))))
    CU = []
    for i, x in enumerate(CX):
        z = zp + ztop(x) + 0.3
        CU.append([Vector((x * 0.92, 139, zp + 21.5 - (42 - math.sqrt(42 * 42 - x * x)) - 0.6)) * MMv, Vector((x, PUENTE, z)) * MMv, Vector((x * 0.52, 488, alt(488) + 0.6)) * MMv, Vector((x * 0.3, CL[i][1].y, CL[i][1].z + 3)) * MMv])
    return (P, O, CL, CU)

def arco(e, k=0.75):
    P = bpy.data.objects.new('Arco', None)
    e.s.collection.objects.link(P)
    P.scale = (k,) * 3
    pe = mat('Pernambuco', (0.2, 0.055, 0.016), 0.28, capa=0.6)
    eb = ebano()
    L = 0.7
    cu = bpy.data.curves.new('Vara', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = 1
    cu.bevel_resolution = 5
    cu.materials.append(pe)
    sp = cu.splines.new('POLY')
    sp.points.add(60)
    for i, p in enumerate(sp.points):
        u = i / 60
        p.co = (-L / 2 + L * u, -0.0225 + 0.0125 * math.sin(math.pi * u) ** 1.2, 0, 1)
        p.radius = 0.0043 - 0.0014 * u
    o = bpy.data.objects.new('Vara', cu)
    e.s.collection.objects.link(o)
    o.parent = P
    for q in (caja((0.655, 0.0008, 0.0085), (0.008, 0, 0), mat('Cerdas', (0.82, 0.78, 0.66), 0.5), 0), caja((0.048, 0.0215, 0.011), (-L / 2 + 0.045, -0.0108, 0), eb, 0.003), caja((0.01, 0.022, 0.0105), (L / 2 - 0.004, -0.0105, 0), pe, 0.003)):
        q.parent = P
    t = torno([(0, -0.012), (0.0045, -0.012), (0.005, 0), (0.0045, 0.012), (0, 0.012)], mat('Plata', (0.8, 0.79, 0.76), 0.2, 1), 24)
    t.parent = P
    t.rotation_euler = (0, math.pi / 2, 0)
    t.location = (-L / 2 - 0.01, -0.0225, 0)
    return P

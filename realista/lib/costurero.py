from amiga import *

def costurero(e, loc, abre, tapas, W=0.28, D=0.15, h=0.04, surtido=True, semilla=3):
    P = bpy.data.objects.new('Costurero', None)
    e.s.collection.objects.link(P)
    P.location = loc
    mad = pbr('wood_table_worn', '2k', 3.4, 1.0, tinte=(1.15, 0.72, 0.44))
    osc = pbr('wood_table_worn', '2k', 4.2, 1.0, tinte=(0.7, 0.4, 0.24))
    fie = mat('Terciopelo', (0.105, 0.012, 0.016), 0.9)
    fie.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = 0.7
    br = bronce(0.24, (0.78, 0.54, 0.22))
    t = 0.0046
    B = {}

    def vacio(n_):
        o = bpy.data.objects.new(n_, None)
        e.s.collection.objects.link(o)
        o.parent = P
        return o

    def pon(o, pa):
        o.parent = pa
        return o

    def cajon(k, l):
        w = W if l == 0 else W / 2 - 0.0006
        cx = 0 if l == 0 else l * (W / 4)
        q = vacio(f'Piso{k}{l}')
        hh = h - 0.0008
        pon(caja((w, D, t), (cx, 0, t / 2), mad, 0.0008), q)
        pon(caja((w - 2 * t, D - 2 * t, 0.0012), (cx, 0, t + 0.0006), fie, 0), q)
        for s_ in (-1, 1):
            pon(caja((w, t, hh), (cx, s_ * (D / 2 - t / 2), hh / 2), mad, 0.0012), q)
            pon(caja((t, D, hh), (cx + s_ * (w / 2 - t / 2), 0, hh / 2), mad, 0.0012), q)
        for s_ in (-1, 1):
            pon(caja((w + 0.0006, 0.0006, 0.0016), (cx, s_ * (D / 2), hh - 0.004), br, 0), q)
        q['cx'] = cx
        q['w'] = w
        B[k, l] = q
        return q
    cajon(0, 0)
    [cajon(k, l) for k in (1, 2) for l in (-1, 1)]
    T = {}
    for l in (-1, 1):
        q = bpy.data.objects.new('Tapa', None)
        e.s.collection.objects.link(q)
        q.parent = B[2, l]
        q.location = (l * W / 2, 0, h)
        pon(caja((W / 2 - 0.0006, D + 0.003, 0.007), (-l * W / 4, 0, 0.0036), osc, 0.002), q)
        pon(caja((W / 2 - 0.024, D - 0.024, 0.0014), (-l * W / 4, 0, 0.0074), mad, 0.0006), q)
        T[l] = q
        pon(torno([(0, 0.02), (0.0045, 0.0195), (0.0062, 0.016), (0.005, 0.012), (0.0026, 0.0095), (0.0034, 0.007), (0.006, 0.0062), (0, 0.0062)], br, 28), q).location = (-l * (W / 2 - 0.018), 0, 0.0015)
    for s_ in (-1, 1):
        pon(caja((W + 0.01, D + 0.01, 0.01), (0, 0, -0.0002), osc, 0.002), B[0, 0]) if s_ > 0 else None
    [pon(torno([(0, -0.012), (0.008, -0.012), (0.0095, -0.008), (0.007, -0.002), (0.006, 0)], br, 24), B[0, 0]).__setattr__('location', (sx * (W / 2 - 0.012), sy * (D / 2 - 0.012), 0)) for sx in (-1, 1) for sy in (-1, 1)]
    for z in B[0, 0].children:
        pass
    P.location = Vector(loc) + Vector((0, 0, 0.012))
    asa = bpy.data.objects.new('Asa', None)
    e.s.collection.objects.link(asa)
    asa.parent = B[1, -1]
    asa.location = (-W / 2 - 0.0012, 0, h * 0.56)
    pon(caja((0.0022, 0.034, 0.018), (0, 0, 0), br, 0.0009), asa)
    an = [(-0.0045 - 0.0145 * math.sin(a_), 0.0125 * math.cos(a_), -0.001) for a_ in np.linspace(0, math.pi, 18)]
    import oficina as Of
    pon(Of.tubo(an, 0.0016, br), asa)
    [pon(torno([(0, -0.003), (0.0028, -0.002), (0.0028, 0.002), (0, 0.003)], br, 16), asa).__setattr__('location', (-0.004, sy * 0.0125, -0.001)) for sy in (-1, 1)]
    nu = nudo(e, (0, -D / 2 - 0.0016, h * 0.5), 0.006, (90, 0, 0), 0.7)
    pon(nu, B[0, 0])
    a = W / 4
    R = math.hypot(a, h)
    BR = []
    for k in (1, 2):
        for l in (-1, 1):
            for cara in (-1, 1):
                for j in (0, 1):
                    o = caja((R + 0.008, 0.0016, 0.0062), (0, 0, 0), br, 0.0007)
                    o.parent = P
                    BR.append((o, k, l, cara, j))
    for f in range(1, e.n + 1):
        s_ = e.curva(abre, f)
        x = a - 2 * a * s_
        dx = a - x
        dz = math.sqrt(max(0, R * R - x * x)) - h
        an_ = e.curva(tapas, f)
        for k in (1, 2):
            for l in (-1, 1):
                q = B[k, l]
                q.location = (l * k * dx, 0, k * (h + dz))
                q.keyframe_insert('location', frame=f)
        for l in (-1, 1):
            T[l].rotation_euler = (0, math.radians(l * an_), 0)
            T[l].keyframe_insert('rotation_euler', frame=f)
        for o, k, l, cara, j in BR:
            base = Vector((l * (k - 1) * dx, 0, (k - 1) * (h + dz)))
            p0 = base + Vector((l * (W / 2 - 0.012 - j * 0.045), cara * (D / 2 + 0.0016 + 0.0018 * (k - 1)), h * 0.55))
            d = Vector((-l * x, 0, h + dz))
            c = p0 + d / 2
            o.location = c
            o.rotation_euler = (0, -math.atan2(d.z, d.x), 0)
            o.keyframe_insert('location', frame=f)
            o.keyframe_insert('rotation_euler', frame=f)
    for o in [z[0] for z in BR] + [q for k_, q in B.items() if k_ != (0, 0)] + list(T.values()):
        e._lin(o)
    if surtido:
        _surtido(e, B, W, D, h, t, mad, br, semilla)
    M0 = Matrix.Translation(P.location)

    def asa_en(f):
        s_ = e.curva(abre, f)
        x = a - 2 * a * s_
        dx = a - x
        dz = math.sqrt(max(0, R * R - x * x)) - h
        return Vector(P.location) + Vector((-dx - W / 2 - 0.016, 0, h + dz + h * 0.56 - 0.001))
    return (P, B, asa_en)

def _copia(e, o):
    c = o.copy()
    e.s.collection.objects.link(c)
    for h in o.children:
        d = h.copy()
        e.s.collection.objects.link(d)
        d.parent = c
    return c

def _surtido(e, B, W, D, h, t, mad, br, semilla):
    r = random.Random(semilla)
    pon = lambda o, q: (setattr(o, 'parent', q), o)[1]
    z0 = t + 0.0013
    tonos = [(0.42, 0.035, 0.035), (0.55, 0.13, 0.05), (0.66, 0.34, 0.07), (0.6, 0.5, 0.2), (0.2, 0.32, 0.1), (0.06, 0.22, 0.2), (0.05, 0.13, 0.3), (0.13, 0.07, 0.26), (0.34, 0.07, 0.2), (0.7, 0.62, 0.5)]

    def div(q, cx, w, nx, ny):
        for i in range(1, nx):
            pon(caja((0.0024, D - 2 * t, h * 0.62), (cx - w / 2 + t + (w - 2 * t) * i / nx, 0, h * 0.31), mad, 0.0005), q)
        for j in range(1, ny):
            pon(caja((w - 2 * t, 0.0024, h * 0.62), (cx, -D / 2 + t + (D - 2 * t) * j / ny, h * 0.31), mad, 0.0005), q)
    nx, ny = (10, 4)
    for i in range(nx):
        for j in range(ny):
            c = carrete((0, 0, 0), 0.034, tonos[i], simple=False)
            c.parent = B[0, 0]
            c.location = (-W / 2 + t + 0.0135 + (W - 2 * t - 0.027) * i / (nx - 1), -D / 2 + t + 0.0352 * (j + 1) - 0.0004, z0 + 0.0124)
            c.rotation_euler = (math.pi / 2, 0, 0)
    q = B[1, -1]
    cx, w = (q['cx'], q['w'])
    div(q, cx, w, 3, 3)
    cw, cd = ((w - 2 * t) / 3, (D - 2 * t) / 3)
    for i in range(3):
        for j in range(3):
            m0 = boton(0.0062, tonos[(i * 3 + j) % 10], 4)
            for k in range(15):
                c = m0 if k == 0 else _copia(e, m0)
                c.parent = q
                a = r.random() * 6.28
                ra = math.sqrt(r.random()) * 0.0095
                c.location = (cx - w / 2 + t + cw * (i + 0.5) + ra * math.cos(a) * 1.15, -D / 2 + t + cd * (j + 0.5) + ra * math.sin(a) * 1.25, z0 + 0.0018 + 0.0021 * (k // 4))
                c.rotation_euler = (r.gauss(0, 0.16), r.gauss(0, 0.16), r.random() * 6)
    q = B[1, 1]
    cx, w = (q['cx'], q['w'])
    div(q, cx, w, 1, 2)
    for i in range(13):
        c = aguja(0.05 - 0.0016 * i, 0.00055 + 2e-05 * (13 - i))
        c.parent = q
        c.location = (cx - w / 2 + t + 0.012 + 0.0088 * i, -D / 4 + 0.022, z0 + 0.0012)
        c.rotation_euler = (math.pi / 2, 0, 0)
    for i in range(4):
        c = torno([(0.0092, 0), (0.0096, 0.0006), (0.0086, 0.012), (0.007, 0.0185), (0.0035, 0.0212), (0, 0.0216)], br, 36)
        c.parent = q
        c.location = (cx - w / 2 + t + 0.018 + 0.0285 * i, D / 4, z0)
    q = B[2, -1]
    cx, w = (q['cx'], q['w'])
    div(q, cx, w, 3, 3)
    for i in range(3):
        for j in range(3):
            o, _ = ovillo(0.0162, 0.0009, 46, tonos[(i * 3 + j * 2 + 2) % 10], 0.0, semilla=5 + i * 3 + j)
            o.parent = q
            o.location = (cx - w / 2 + t + cw * (i + 0.5), -D / 2 + t + cd * (j + 0.5), z0 + 0.0158)
    q = B[2, 1]
    cx, w = (q['cx'], q['w'])
    tj = tijeras(0.118)
    tj = tj[0]
    tj.parent = q
    tj.location = (cx + 0.022, -0.018, z0 + 0.005)
    tj.rotation_euler = (math.pi / 2, 0, math.radians(8))
    vs = []
    fs = []
    N = 520
    for i in range(N + 1):
        a_ = i / N * math.tau * 8.5
        ra = 0.0035 + 0.0155 * i / N
        vs += [(cx - w / 2 + 0.03 + ra * math.cos(a_), 0.036 + ra * math.sin(a_), z0), (cx - w / 2 + 0.03 + ra * math.cos(a_), 0.036 + ra * math.sin(a_), z0 + 0.013)]
    fs = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(N)]
    c = malla('Cinta', vs, fs, mat('CintaMetrica', (0.7, 0.5, 0.13), 0.55), True)
    c.parent = q

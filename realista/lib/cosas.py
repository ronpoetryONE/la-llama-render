from escena import *

def bronce(rug=0.24, tono=(0.62, 0.4, 0.16)):
    M = mat('Bronce', tono, rug, 1)
    N = M.node_tree
    R = Red(N)
    b = N.nodes['Principled BSDF']
    t = R.nodo('ShaderNodeTexCoord')
    vo = R.nodo('ShaderNodeTexVoronoi', feature='SMOOTH_F1')
    vo.inputs['Scale'].default_value = 95
    R.une(t.outputs['Object'], vo.inputs['Vector'])
    bu = R.nodo('ShaderNodeBump')
    bu.inputs['Distance'].default_value = 0.001
    bu.inputs['Strength'].default_value = 0.55
    R.une(vo.outputs['Distance'], bu.inputs['Height'])
    R.une(bu.outputs[0], b.inputs['Normal'])
    mx = R.nodo('ShaderNodeMix', data_type='RGBA')
    R.une(R.rango(R.ruido(t.outputs['Object'], 22, 5), 0.42, 0.68), mx.inputs[0])
    mx.inputs[6].default_value = (*tono, 1)
    mx.inputs[7].default_value = (tono[0] * 0.25, tono[1] * 0.2, tono[2] * 0.22, 1)
    R.une(mx.outputs[2], b.inputs['Base Color'])
    return M

def cuenco(loc, r=0.072, m=None):
    h = r * 0.92
    ext = [(r * 0.0, 0), (r * 0.4, 0), (r * 0.62, h * 0.07), (r * 0.84, h * 0.24), (r * 0.98, h * 0.52), (r * 1.03, h * 0.78), (r * 1.0, h * 0.97), (r * 1.01, h)]
    e_ = 0.0032
    inn = [(r * 0.955, h), (r * 0.95, h * 0.95), (r * 0.975, h * 0.78), (r * 0.93, h * 0.53), (r * 0.79, h * 0.27), (r * 0.58, h * 0.12), (r * 0.36, h * 0.065), (0, h * 0.06)]

    def den(P, k=6):
        P = [Vector(p) for p in P]
        P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
        o = []
        for a in range(1, len(P) - 2):
            p0, p1, p2, p3 = P[a - 1:a + 3]
            for t in [z / k for z in range(k)]:
                o.append(tuple(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)))
        return o + [tuple(P[-2])]
    o = torno([(max(0, a), b) for a, b in den(ext) + den(inn)], m or bronce(), 96, 'Cuenco')
    o.location = loc
    return o

def fichas(e, pts, t0, cada=0.045, alto=0.062, colores=None, giro_final=62, parar=None, velocidad=None):
    cols = colores or [(0.55, 0.1, 0.07), (0.75, 0.52, 0.18), (0.1, 0.2, 0.32), (0.7, 0.64, 0.52), (0.16, 0.28, 0.2), (0.48, 0.22, 0.1)]
    P = [Vector((*p[:2], p[2] if len(p) > 2 else 0)) for p in pts]
    sal = []
    rnd = random.Random(3)
    for i, p in enumerate(P):
        o = carrete(p, alto, rnd.choice(cols))
        t = velocidad(i) if velocidad else t0 + i * cada
        sal.append((o, t))
        if parar and i >= parar:
            continue
        q = P[i + 1] if i + 1 < len(P) else p + (p - P[i - 1])
        d = (q - p).normalized()
        r = alto * 0.36
        eje = Vector((-d.y, d.x, 0))
        piv = p + d * r
        dist = (q - p).length
        lim = math.degrees(math.asin(min(0.98, max(0.2, (dist - r * 0.55) / alto)))) if i + 1 < len(P) else 90
        lim = min(giro_final + rnd.uniform(-3, 3), lim) if i + 1 < len(P) else 90
        o.rotation_mode = 'QUATERNION'
        f0 = e.f(t)
        T = 5 if i + 1 < len(P) else 7
        for k in range(-1, T + 7):
            if k <= 0:
                a = 0
            elif k <= T:
                a = lim * (k / T) ** 1.9
            else:
                a = lim - (3.2 if lim < 89 else 7) * math.exp(-(k - T) * 0.7) * abs(math.sin((k - T) * 1.25))
            Q = Quaternion(eje, math.radians(a))
            f = f0 + k
            if 1 <= f <= e.n:
                o.location = piv + Q @ (p - piv)
                o.rotation_quaternion = Q
                o.keyframe_insert('location', frame=f)
                o.keyframe_insert('rotation_quaternion', frame=f)
        if f0 + T + 6 < 1:
            o.keyframe_insert('location', frame=1)
            o.keyframe_insert('rotation_quaternion', frame=1)
        if o.animation_data:
            e._lin(o)
    return sal

def boton(r=0.006, color=(0.62, 0.5, 0.34), huecos=4):
    m = mat('Boton', color, 0.22, capa=0.4)
    o = torno([(0, r * 0.1), (r * 0.55, r * 0.12), (r * 0.72, r * 0.26), (r * 0.92, r * 0.3), (r, r * 0.18), (r * 0.96, 0), (0, 0)], m, 28, 'Boton')
    n = mat('Hoyo', (0.01, 0.008, 0.006), 1)
    for i in range(huecos):
        a = i * math.tau / huecos + 0.785
        h = torno([(0, r * 0.128), (r * 0.1, r * 0.128)], n, 10, 'h')
        h.location = (r * 0.25 * math.cos(a), r * 0.25 * math.sin(a), 0)
        h.parent = o
    return o

def aguja(largo=0.052, r=0.00065, m=None):
    a = m or mat('Acero', (0.8, 0.8, 0.82), 0.14, 1)
    o = torno([(0, 0), (r * 0.35, largo * 0.05), (r * 0.8, largo * 0.16), (r, largo * 0.35), (r, largo * 0.8)], a, 16, 'Aguja')
    w = r * 1.9
    pts = [(w * math.sin(t) * 0.62, 0, largo * 0.88 + largo * 0.085 * -math.cos(t)) for t in [i * math.tau / 28 for i in range(29)]]
    cu = bpy.data.curves.new('Ojo', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r * 0.55
    cu.materials.append(a)
    q = cu.splines.new('POLY')
    q.points.add(28)
    [setattr(x, 'co', (*p, 1)) for x, p in zip(q.points, pts)]
    k = bpy.data.objects.new('Ojo', cu)
    bpy.context.scene.collection.objects.link(k)
    k.parent = o
    return o

def dicho(k):
    return ''.join(map(chr, np.load(os.path.join(RAIZ, 'lib', 'datos', 'rotulos.npz'))[k]))

def letras(e, texto, alto=0.05, loc=(0, 0, 0), rot=(90, 0, 0), fuente=os.path.join(RAIZ, 'lib', 'datos', 'cormorant.ttf'), grosor=0.00034, brillo=1.7, entra=None, sale=None, relleno=0.55, palabras=None):
    from mathutils.geometry import interpolate_bezier
    c = bpy.data.curves.new('Letras', 'FONT')
    c.body = texto
    c.size = alto
    c.align_x = 'CENTER'
    c.resolution_u = 6
    c.font = bpy.data.fonts.load(fuente, check_existing=True)
    o = bpy.data.objects.new('Letras', c)
    e.s.collection.objects.link(o)
    vl = bpy.context.view_layer
    vl.update()
    re_ = o.copy()
    re_.data = c.copy()
    e.s.collection.objects.link(re_)
    [x.select_set(False) for x in list(vl.objects) if x]
    vl.objects.active = o
    o.select_set(True)
    bpy.ops.object.convert(target='CURVE')
    o = bpy.context.object
    L = []
    for sp in o.data.splines:
        if sp.type == 'BEZIER':
            B = sp.bezier_points
            n_ = len(B)
            P = []
            [P.extend(interpolate_bezier(B[i].co, B[i].handle_right, B[(i + 1) % n_].handle_left, B[(i + 1) % n_].co, 9)[:-1]) for i in range(n_)]
        else:
            P = [Vector(p.co[:3]) for p in sp.points]
        L.append(P + [P[0]])
    bpy.data.objects.remove(o)
    x0 = min((p.x for P in L for p in P))
    x1 = max((p.x for P in L for p in P))
    m = mat('HiloLetra', (1, 0.55, 0.18), 0.4, emision=(1, 0.44, 0.11), fuerza=brillo)
    raiz = bpy.data.objects.new('Titulo', None)
    e.s.collection.objects.link(raiz)
    raiz.location = loc
    raiz.rotation_euler = [math.radians(a) for a in rot]
    iv = []
    if palabras:
        t_ = texto.split()
        cur = 0
        anc = []
        for w in t_:
            q = bpy.data.curves.new('w', 'FONT')
            q.font = c.font
            q.size = alto
            q.body = ' '.join(t_[:t_.index(w) + 1]) if t_.count(w) == 1 else ' '.join(t_[:cur + 1])
            k = bpy.data.objects.new('w', q)
            e.s.collection.objects.link(k)
            vl.update()
            anc.append(x0 + k.dimensions.x + alto * 0.04)
            bpy.data.objects.remove(k)
            cur += 1
        iv = anc
    for P in L:
        cx = min((p.x for p in P))
        if palabras:
            k = next((i for i, b in enumerate(iv) if cx < b), len(iv) - 1)
            a_ = iv[k - 1] if k else x0
            t0 = palabras[k] - 0.06 + 0.24 * max(0, min(1, (cx - a_) / max(1e-06, iv[k] - a_)))
            t1 = t0 + 0.26
        else:
            u = (cx - x0) / (x1 - x0)
            t0 = entra[0] + (entra[1] - entra[0] - 0.3) * u
            t1 = t0 + 0.3
        cu = bpy.data.curves.new('Trazo', 'CURVE')
        cu.dimensions = '3D'
        cu.bevel_depth = grosor
        cu.bevel_resolution = 2
        cu.use_fill_caps = True
        cu.materials.append(m)
        s_ = cu.splines.new('POLY')
        s_.points.add(len(P) - 1)
        [setattr(a, 'co', (*b, 1)) for a, b in zip(s_.points, P)]
        k = bpy.data.objects.new('Trazo', cu)
        e.s.collection.objects.link(k)
        k.parent = raiz
        for f in range(1, e.n + 1):
            cu.bevel_factor_end = max(0, min(1, (f - e.f(t0)) / max(1, e.f(t1) - e.f(t0))))
            cu.keyframe_insert('bevel_factor_end', frame=f)
            if sale:
                u = (cx - x0) / (x1 - x0)
                a = sale[0] + (sale[1] - sale[0] - 0.3) * (1 - u)
                cu.bevel_factor_start = max(0, min(1, (f - e.f(a)) / 7))
                cu.keyframe_insert('bevel_factor_start', frame=f)
    if relleno:
        re_.parent = raiz
        re_.data.materials.clear()
        rm = mat('Relleno', (0.5, 0.25, 0.08), 0.6, emision=(1, 0.44, 0.11), fuerza=relleno)
        re_.data.materials.append(rm)
        re_.data.fill_mode = 'FRONT'
        N = rm.node_tree
        R = Red(N)
        b = N.nodes['Principled BSDF']
        t = R.nodo('ShaderNodeTexCoord')
        sx = R.nodo('ShaderNodeSeparateXYZ')
        R.une(t.outputs['Object'], sx.inputs[0])
        K = [(e(q) + 7, x) for q, x in zip(palabras, iv)] if palabras else [(e(entra[0]) + 8, x0), (e(entra[1]) + 6, x1)]
        K = [(1, x0 - 0.01)] + K
        pr = R.valor(K)
        al = R.rango(R.m('SUBTRACT', pr, sx.outputs[0]), -0.002, 0.012)
        if sale:
            al = R.m('MULTIPLY', al, R.valor([(1, 1), (e(sale[0]), 1), (e(sale[1]) - 3, 0), (e.n + 1, 0)]))
        R.une(al, b.inputs['Alpha'])
    return raiz

def bordar(e, texto, alto, loc, palabras, sale=None, rot=(90, 0, 0), fuente=os.path.join(RAIZ, 'lib', 'datos', 'cormorant.ttf'), paso=0.0019, grosor=0.00104, angulo=28, dura=0.3, brillo=0.1, semilla=3, engorda=0.0006, peso=0.0011):
    from mathutils.geometry import interpolate_bezier
    rn = random.Random(semilla)
    vl = bpy.context.view_layer
    ft = bpy.data.fonts.load(fuente, check_existing=True)
    W = texto.split()

    def curvas(t):
        c = bpy.data.curves.new('Letras', 'FONT')
        c.body = t
        c.size = alto
        c.align_x = 'LEFT'
        c.resolution_u = 6
        c.offset = peso
        c.font = ft
        o = bpy.data.objects.new('Letras', c)
        e.s.collection.objects.link(o)
        vl.update()
        [x.select_set(False) for x in list(vl.objects) if x]
        vl.objects.active = o
        o.select_set(True)
        bpy.ops.object.convert(target='CURVE')
        o = bpy.context.object
        L = []
        for sp in o.data.splines:
            if sp.type == 'BEZIER':
                B = sp.bezier_points
                k = len(B)
                P = []
                [P.extend(interpolate_bezier(B[i].co, B[i].handle_right, B[(i + 1) % k].handle_left, B[(i + 1) % k].co, 9)[:-1]) for i in range(k)]
            else:
                P = [Vector(q.co[:3]) for q in sp.points]
            L.append([(q.x, q.y) for q in P])
        bpy.data.objects.remove(o)
        return L
    T = curvas(texto)
    x0 = min((q[0] for P in T for q in P))
    x1 = max((q[0] for P in T for q in P))
    cx = (x0 + x1) / 2
    cnt = [len(curvas(' '.join(W[:i + 1]))) for i in range(len(W))]
    ini = [0] + cnt[:-1]
    ca, sa = (math.cos(math.radians(angulo)), math.sin(math.radians(angulo)))
    vs, fs, tu, ts, lo = ([], [], [], [], [])
    cam = []
    for k, t0 in enumerate(palabras):
        E = []
        for P in T[ini[k]:cnt[k]]:
            R_ = [(x * ca + y * sa, -x * sa + y * ca) for x, y in P]
            E += list(zip(R_, R_[1:] + R_[:1]))
        v0 = min((a[1] for a, _ in E))
        v1 = max((a[1] for a, _ in E))
        S = []
        v = v0 + paso * 0.5
        while v < v1:
            X = sorted((a[0] + (v - a[1]) / (b[1] - a[1]) * (b[0] - a[0]) for a, b in E if (a[1] <= v) != (b[1] <= v)))
            for a, b in zip(X[::2], X[1::2]):
                if b - a > 0.00025:
                    S.append((a - engorda, b + engorda, v))
            v += paso
        C = [((a + b) / 2 * ca - v * sa, (a + b) / 2 * sa + v * ca) for a, b, v in S]
        wx0 = min((c[0] for c in C))
        wx1 = max((c[0] for c in C))
        for (a, b, v), (px, py) in zip(S, C):
            u = (px - wx0) / max(1e-06, wx1 - wx0)
            f0 = e.f(t0) - 2 + dura * 24 * (u * 0.86 + 0.14 * (1 - py / alto) * 0.5 + 0.03 * rn.random())
            f1 = 1000000.0
            if sale:
                q = (px - x0) / (x1 - x0)
                f1 = e.f(sale[0]) + (sale[1] - sale[0]) * 24 * ((1 - q) * 0.85 + 0.12 * rn.random())
            n0 = len(vs)
            m_ = max(4, min(10, int((b - a) / 0.0011) + 4))
            al = min(0.0021, 0.0005 + (b - a) * 0.2)
            g = grosor * rn.uniform(0.9, 1.08)
            z0 = rn.uniform(-8e-05, 8e-05)
            v += rn.uniform(-6e-05, 6e-05)
            for i in range(m_):
                w = i / (m_ - 1)
                x = a + (b - a) * w
                z = al * math.sin(math.pi * w) ** 0.6 + z0
                r = g * (0.55 + 0.45 * math.sin(math.pi * w) ** 0.4)
                for j in range(7):
                    an = j / 7 * math.tau
                    y = v + r * math.cos(an)
                    vs.append((x * ca - y * sa - cx, x * sa + y * ca, z + r * math.sin(an)))
                    tu.append(f0)
                    ts.append(f1)
                    lo.append(x)
            for i in range(m_ - 1):
                for j in range(7):
                    fs.append((n0 + i * 7 + j, n0 + i * 7 + (j + 1) % 7, n0 + (i + 1) * 7 + (j + 1) % 7, n0 + (i + 1) * 7 + j))
        for P in T[ini[k]:cnt[k]]:
            Q = [Vector(q) for q in P]
            Q = [q for i, q in enumerate(Q) if (q - Q[i - 1]).length > 1e-06]
            D_ = [(b - a).length for a, b in zip(Q, Q[1:] + Q[:1])]
            tot = sum(D_)
            m_ = max(12, int(tot / 0.0011))
            ac = [0]
            [ac.append(ac[-1] + d) for d in D_]
            X = Q + [Q[0]]
            pts = []
            for i in range(m_):
                d = tot * i / m_
                j = next((j for j in range(len(D_)) if ac[j + 1] >= d))
                pts.append(X[j].lerp(X[j + 1], (d - ac[j]) / max(1e-09, D_[j])))
            n0 = len(vs)
            g = grosor * 0.62
            for i, q in enumerate(pts):
                tg = (pts[(i + 1) % m_] - pts[i - 1]).normalized()
                nr = Vector((-tg.y, tg.x))
                u = (q.x - wx0) / max(1e-06, wx1 - wx0)
                f0 = e.f(t0) - 3 + dura * 24 * (u * 0.88 + 0.12 * (1 - q.y / alto) * 0.5)
                f1 = 1000000.0
                if sale:
                    w = (q.x - x0) / (x1 - x0)
                    f1 = e.f(sale[0]) + (sale[1] - sale[0]) * 24 * ((1 - w) * 0.85 + 0.12)
                for j in range(6):
                    an = j / 6 * math.tau
                    y = q + nr * (g * math.cos(an))
                    vs.append((y.x - cx, y.y, g * 0.5 + g * math.sin(an)))
                    tu.append(f0)
                    ts.append(f1)
                    lo.append(tot * i / m_)
            for i in range(m_):
                a = n0 + i * 6
                b = n0 + (i + 1) % m_ * 6
                for j in range(6):
                    fs.append((a + j, a + (j + 1) % 6, b + (j + 1) % 6, b + j))
        cam.append((t0 - 2 / 24, t0 - 2 / 24 + dura, wx0 - cx, wx1 - cx))
    m = mat('OroCosido', (0.86, 0.5, 0.15), 0.3, 0.75, emision=(1, 0.4, 0.08), fuerza=1)
    N = m.node_tree
    R = Red(N)
    b = N.nodes['Principled BSDF']
    A = lambda q: R.nodo('ShaderNodeAttribute', attribute_name=q).outputs['Fac']
    ah = R.nodo('ShaderNodeValue').outputs[0]
    for f in range(1, e.n + 1):
        ah.default_value = f
        ah.keyframe_insert('default_value', frame=f)
    ed = R.m('SUBTRACT', ah, A('turno'))
    fin = R.m('SUBTRACT', A('suelta'), ah)
    al = R.m('MULTIPLY', R.m('GREATER_THAN', ed, 0), R.m('GREATER_THAN', fin, 0))
    R.une(al, b.inputs['Alpha'])
    ch = R.m('EXPONENT', R.m('MULTIPLY', R.m('MAXIMUM', ed, 0), -0.24))
    cf = R.m('EXPONENT', R.m('MULTIPLY', R.m('MAXIMUM', fin, 0), -0.6))
    h = R.m('ADD', 0.5, R.m('MULTIPLY', R.m('SINE', R.m('MULTIPLY', A('largo'), math.tau / 0.0021)), 0.5))
    R.une(R.m('MULTIPLY', R.m('ADD', 0.45, R.m('MULTIPLY', h, 0.8)), R.m('ADD', brillo, R.m('ADD', R.m('MULTIPLY', ch, 5.5), R.m('MULTIPLY', cf, 4)))), b.inputs['Emission Strength'])
    bu = R.nodo('ShaderNodeBump')
    bu.inputs['Distance'].default_value = 0.0006
    bu.inputs['Strength'].default_value = 0.9
    R.une(h, bu.inputs['Height'])
    R.une(bu.outputs[0], b.inputs['Normal'])
    o = malla('Bordada', vs, fs, m, True)
    for q, v in (('turno', tu), ('suelta', ts), ('largo', lo)):
        at = o.data.attributes.new(q, 'FLOAT', 'POINT')
        at.data.foreach_set('value', np.array(v, 'f4'))
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    o.visible_shadow = False

    def chispa(t):
        for a, b_, p, q in cam:
            if a <= t <= b_:
                u = (t - a) / (b_ - a)
                return Vector(loc) + Vector((p + (q - p) * u, -0.006, alto * (0.26 + 0.15 * math.sin(u * (q - p) / alto * 6))))
        return None
    return (o, chispa)

def enjambre(e, objs, estados, nombre='Enjambre'):
    import atexit
    dr = os.path.join(RAIZ, 'salida', 'sim')
    os.makedirs(dr, exist_ok=True)
    sal = []
    for k, o in enumerate(objs):
        partes = [o] + list(o.children)
        bpy.context.view_layer.update()
        inv = o.matrix_world.inverted()
        for q in partes:
            I = [s for s in estados if s[0] == k]
            if not I:
                continue
            v = np.array([tuple(inv @ q.matrix_world @ x.co) for x in q.data.vertices])
            c = [tuple(p.vertices) for p in q.data.polygons]
            nv = len(v)
            V = np.empty((e.n, nv * len(I), 3), 'f4')
            for j, (_, P, Q, es) in enumerate(I):
                w, x, y, z = (Q[:, 0], Q[:, 1], Q[:, 2], Q[:, 3])
                R = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3)
                V[:, j * nv:(j + 1) * nv] = np.einsum('fab,vb->fva', R, v * es) + P[:, None]
            m = q.data.materials[0]
            h = malla(nombre, V[0].tolist(), [tuple((i + j * nv for i in f)) for j in range(len(I)) for f in c], m, True)
            e.s['_n'] = e.s.get('_n', 0) + 1
            r = f"{dr}/{os.environ.get('PLANO', 'X')}_cosido_enj{e.s['_n']}_{os.getpid()}.pc2"
            g_pc2(r, V)
            atexit.register(lambda r=r: os.path.exists(r) and os.remove(r))
            a = h.modifiers.new('Cache', 'MESH_CACHE')
            a.cache_format = 'PC2'
            a.filepath = r
            a.frame_start = 1
            a.interpolation = 'LINEAR'
            a.forward_axis = 'POS_Y'
            a.up_axis = 'POS_Z'
            sal.append(h)
    for o in objs:
        for q in list(o.children) + [o]:
            bpy.data.objects.remove(q)
    return sal

def rafaga(e, objs, n, origen, seg, vel=((-0.6, 0.6), (-0.5, 0.5), (1.2, 2.6)), tiempo=None, radio=0.006, semilla=3, reb=0.38, limites=(-1.1, 1.1, -0.52, 0.52), piso=0.0, rep=None, esc=(0.8, 1.3)):
    rnd = np.random.default_rng(semilla)
    f0 = e.f(seg)
    tiempo = tiempo or (lambda f: (f - f0) / 24)
    dt = 1 / 240
    est = []
    T = np.array([max(0, tiempo(f)) for f in range(1, e.n + 1)])
    K = int(T.max() / dt) + 2
    for i in range(n):
        p = np.array(origen, float) + rnd.normal(0, 1, 3) * (0.035, 0.03, 0.0) if rep is None else np.array(rep[i], float)
        es = rnd.uniform(*esc)
        p[2] = max(p[2], piso + 0.0015)
        v = np.array([rnd.uniform(*a) for a in vel]) * rnd.uniform(0.6, 1.1)
        eje = rnd.normal(0, 1, 3)
        eje /= np.linalg.norm(eje)
        w = rnd.uniform(6, 30)
        an = 0.0
        giro = rnd.random() * 6.28
        P = np.empty((K, 3))
        A = np.empty(K)
        quieto = 0
        p0 = p.copy()
        for k in range(K):
            P[k] = p
            A[k] = an
            v[2] -= 9.8 * dt
            p = p + v * dt
            en = limites[0] < p[0] < limites[1] and limites[2] < p[1] < limites[3]
            alt = piso + radio * es * (0.9 * abs(math.sin(an)) + 0.02) if en else -9
            if p[2] < alt and p[2] > piso - 0.05:
                p[2] = alt
                if v[2] < 0:
                    v[2] *= -reb * rnd.uniform(0.7, 1.1)
                    v[:2] *= 0.72
                    w *= 0.55
                if abs(v[2]) < 0.1:
                    v[2] = 0
                    v[:2] *= 0.9
                    quieto = min(1, quieto + 0.03)
            an += w * dt * (1 - quieto)
            if quieto:
                ob = round(an / math.pi) * math.pi
                an += (ob - an) * 0.1 * quieto
                w *= 0.97
        I = np.minimum(K - 1, (T / dt).astype(int))
        an = A[I]
        pp = P[I]
        h = an / 2
        q1 = np.stack([np.cos(h), *(eje[j] * np.sin(h) for j in range(3))], 1)
        ej = eje.copy()
        ej[2] = 0
        ej /= np.linalg.norm(ej) + 1e-09
        q1 = np.stack([np.cos(h), ej[0] * np.sin(h), ej[1] * np.sin(h), 0 * h], 1)
        c, s_ = (math.cos(giro / 2), math.sin(giro / 2))
        Q = np.stack([q1[:, 0] * c - q1[:, 3] * s_, q1[:, 1] * c + q1[:, 2] * s_, q1[:, 2] * c - q1[:, 1] * s_, q1[:, 3] * c + q1[:, 0] * s_], 1)
        est.append((i % len(objs), pp, Q, es))
    return enjambre(e, objs, est)

def bandeja(loc, rot=0, w=0.2, d=0.15, h=0.028):
    m = pbr('wood_table_worn', '2k', 2.2, 1, tinte=(0.95, 0.66, 0.42))
    b = caja((w, d, 0.004), (0, 0, 0), m, 0.0008)
    g = 0.005
    for sx in (-1, 1):
        q = caja((g, d, h), (sx * (w / 2 - g / 2), 0, h / 2), m, 0.001)
        q.parent = b
    for sy in (-1, 1):
        q = caja((w - 2 * g, g, h), (0, sy * (d / 2 - g / 2), h / 2), m, 0.001)
        q.parent = b
    b.location = loc
    b.rotation_euler = (0, 0, math.radians(rot))
    return b

def moldes_boton():
    m_ = bronce(0.2, (0.8, 0.52, 0.2))
    return [boton(0.0062, (0.72, 0.6, 0.42)), boton(0.0055, (0.5, 0.06, 0.04)), boton(0.007, (0.1, 0.16, 0.24), 2), boton(0.005, (0.8, 0.76, 0.66)), boton(0.0058, (0.62, 0.4, 0.12), 2), torno([(0, 0.0002), (0.005, 0.0006), (0.006, 0.0014), (0.0052, 0.0022), (0.002, 0.0026), (0, 0.0026)], m_, 26, 'BotonOro')]

def regados(objs, puntos, semilla=4, esc=(0.8, 1.3)):
    rnd = random.Random(semilla)
    bpy.context.view_layer.update()
    M = [(i % len(objs), Matrix.LocRotScale(Vector(p), Euler((math.pi * (rnd.random() < 0.3), 0, rnd.random() * 6.28)), Vector((rnd.uniform(*esc),) * 3))) for i, p in enumerate(puntos)]
    sal = []
    for k, o in enumerate(objs):
        for q in [o] + list(o.children):
            L = o.matrix_world.inverted() @ q.matrix_world
            vs, fs = ([], [])
            for a, T in M:
                if a != k:
                    continue
                n0 = len(vs)
                up = 0.0022 if T.to_euler().x > 1 else 0
                vs += [tuple(T @ (L @ x.co) + Vector((0, 0, up))) for x in q.data.vertices]
                fs += [tuple((i + n0 for i in f.vertices)) for f in q.data.polygons]
            if vs:
                sal.append(malla('Regados', vs, fs, q.data.materials[0], True))
    for o in objs:
        for q in list(o.children) + [o]:
            bpy.data.objects.remove(q)
    return sal

def suelta(p, nombre=None):
    bpy.context.view_layer.update()
    r = None
    for o in list(p.children_recursive):
        if o.type == 'MESH' and (nombre is None or o.name.startswith(nombre)):
            r = o if r is None else r
    M = r.matrix_world.copy()
    r.parent = None
    r.data = r.data.copy()
    r.data.transform(M)
    r.matrix_world = Matrix()
    r.animation_data_clear()
    for o in list(p.children_recursive) + [p]:
        if o != r:
            bpy.data.objects.remove(o)
    v = [x.co for x in r.data.vertices]
    c = Vector(((min((q.x for q in v)) + max((q.x for q in v))) / 2, (min((q.y for q in v)) + max((q.y for q in v))) / 2, min((q.z for q in v))))
    r.data.transform(Matrix.Translation(-c))
    return r

def manzana(e, golpe=None, arruga=None, partida=False):
    o = suelta(modelo('food_apple_01', '2k'))
    M = o.data.materials[0].copy()
    o.data.materials[0] = M
    N = M.node_tree
    R = Red(N)
    b = next((n for n in N.nodes if n.type == 'BSDF_PRINCIPLED'))
    ent = b.inputs['Base Color']
    de = ent.links[0].from_socket if ent.links else None
    t = R.nodo('ShaderNodeTexCoord')
    P = t.outputs['Object']
    if golpe or arruga:
        v = R.valor(golpe or None, 0)
        w = R.valor(arruga or None, 0)
        d = R.nodo('ShaderNodeVectorMath', operation='DISTANCE')
        R.une(P, d.inputs[0])
        d.inputs[1].default_value = (0.012, -0.047, 0.046)
        ra = R.m('ADD', d.outputs['Value'], R.m('MULTIPLY', R.ruido(P, 70, 4), 0.012))
        mk = R.rango(R.m('SUBTRACT', ra, R.m('MULTIPLY', v, 0.034)), 0.0, 0.012, 1, 0)
        mk = R.m('MULTIPLY', mk, R.rango(v, 0, 0.08))
        mx = R.nodo('ShaderNodeMix', data_type='RGBA')
        R.une(R.m('MULTIPLY', mk, 0.93), mx.inputs[0])
        R.une(de, mx.inputs[6])
        mx.inputs[7].default_value = (0.045, 0.016, 0.007, 1)
        m2 = R.nodo('ShaderNodeMix', data_type='RGBA')
        R.une(R.m('MULTIPLY', w, 0.72), m2.inputs[0])
        R.une(mx.outputs[2], m2.inputs[6])
        m2.inputs[7].default_value = (0.13, 0.045, 0.018, 1)
        R.une(m2.outputs[2], ent)
        ww = R.nodo('ShaderNodeTexWave', wave_type='BANDS', bands_direction='Z')
        ww.inputs['Scale'].default_value = 26
        ww.inputs['Distortion'].default_value = 11
        ww.inputs['Detail'].default_value = 3
        ww.inputs['Detail Scale'].default_value = 2
        R.une(P, ww.inputs['Vector'])
        bu = R.nodo('ShaderNodeBump')
        bu.inputs['Distance'].default_value = 0.0035
        R.une(R.m('MULTIPLY', ww.outputs['Fac'], w), bu.inputs['Height'])
        if b.inputs['Normal'].links:
            R.une(b.inputs['Normal'].links[0].from_socket, bu.inputs['Normal'])
        R.une(bu.outputs[0], b.inputs['Normal'])
        if arruga:
            o.shape_key_add(name='B')
            k = o.shape_key_add(name='Vieja')
            for i, x in enumerate(o.data.vertices):
                c = x.co
                z = 0.92 + 0.07 * noise.noise(c * 38) + 0.05 * noise.noise(c * 90)
                k.data[i].co = Vector((c.x * z, c.y * z, c.z * (z - 0.03)))
            for f, a in arruga:
                k.value = a
                k.keyframe_insert('value', frame=f)
    if not partida:
        return o
    pu = mat('Pulpa', (0.86, 0.74, 0.46), 0.32, sss=0.3, radio=(1, 0.6, 0.3), sesc=0.004)
    r2 = Red(pu.node_tree)
    tt = r2.nodo('ShaderNodeTexCoord')
    se = r2.nodo('ShaderNodeSeparateXYZ')
    r2.une(tt.outputs['Object'], se.inputs[0])
    rr = r2.m('SQRT', r2.m('ADD', r2.m('POWER', r2.m('ABSOLUTE', se.outputs[1]), 2), r2.m('POWER', r2.m('ABSOLUTE', r2.m('SUBTRACT', se.outputs[2], 0.04)), 2)))
    hz = r2.rango(r2.m('ADD', rr, r2.m('MULTIPLY', r2.ruido(tt.outputs['Object'], 160, 3), 0.004)), 0.01, 0.0165)
    mm = r2.nodo('ShaderNodeMix', data_type='RGBA')
    r2.une(hz, mm.inputs[0])
    mm.inputs[6].default_value = (0.52, 0.34, 0.12, 1)
    mm.inputs[7].default_value = (0.88, 0.77, 0.5, 1)
    r2.une(mm.outputs[2], pu.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    se_ = mat('Pepa', (0.05, 0.018, 0.008), 0.22, capa=0.6)
    sal = []
    for sg in (1, -1):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(sg, 0.1, 0.06), clear_outer=True)
        ed = [x for x in r['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]
        fc = bmesh.ops.holes_fill(bm, edges=ed, sides=0)['faces']
        for x in fc:
            x.material_index = 1
            x.smooth = False
        me = bpy.data.meshes.new('Mitad')
        bm.to_mesh(me)
        bm.free()
        h = bpy.data.objects.new('Mitad', me)
        e.s.collection.objects.link(h)
        me.materials.append(M)
        me.materials.append(pu)
        for y, z, a in ((0.0062, 0.043, 0.3), (-0.0066, 0.041, -0.35)):
            p = torno([(0, -0.0045), (0.0014, -0.0025), (0.0019, 0.0005), (0.0012, 0.0034), (0, 0.0048)], se_, 14, 'Pepa')
            p.parent = h
            p.location = (-sg * 0.0002 - (0.1 * y + 0.06 * z) * 1.0 / 1 * sg * sg, y, z)
            p.rotation_euler = (a, 0, 0)
            p.scale = (0.55, 1, 1)
        sal.append(h)
    bpy.data.objects.remove(o)
    return sal

def placa(P, g, m, nombre='Placa'):
    bm = bmesh.new()
    a = [bm.verts.new((x, -g / 2, z)) for x, z in P]
    f = bm.faces.new(a)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    [setattr(v, 'co', v.co + Vector((0, g, 0))) for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    o = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(o)
    b = o.modifiers.new('B', 'BEVEL')
    b.width = min(0.0006, g * 0.3)
    b.segments = 2
    return o

def tijeras(largo=0.15, m=None, m2=None):
    a = m or mat('AceroT', (0.62, 0.62, 0.64), 0.2, 1)
    n = m2 or mat('Ojos', (0.03, 0.025, 0.022), 0.35, 0.0, capa=0.5)
    L = largo
    raiz = bpy.data.objects.new('Tijeras', None)
    bpy.context.scene.collection.objects.link(raiz)
    H = []
    for sg in (1, -1):
        h = bpy.data.objects.new('Hoja', None)
        bpy.context.scene.collection.objects.link(h)
        h.parent = raiz
        h.location = (0, sg * 0.0016, 0)
        P = [(-0.045, 0.0), (-0.04, 0.06), (-0.012, 0.56), (0, 0.6), (0.03, 0.4), (0.052, 0.1), (0.05, -0.02), (0.04, -0.12), (0.03, -0.2), (-0.004, -0.2), (-0.03, -0.1)]
        o = placa([(sg * x * L, z * L) for x, z in P], 0.0026, a, 'Hoja')
        o.parent = h
        cu = bpy.data.curves.new('Ojo', 'CURVE')
        cu.dimensions = '3D'
        cu.bevel_depth = L * 0.03
        cu.bevel_resolution = 4
        cu.materials.append(n)
        s = cu.splines.new('POLY')
        K = 40
        s.points.add(K - 1)
        s.use_cyclic_u = True
        for i, p in enumerate(s.points):
            w = i * math.tau / K
            r = 1 + 0.1 * math.cos(2 * w)
            p.co = (sg * (-0.075 + 0.085 * math.cos(w) * 0.85) * L * -1, 0, (-0.335 + 0.145 * math.sin(w) * r) * L, 1)
        k = bpy.data.objects.new('Ojo', cu)
        bpy.context.scene.collection.objects.link(k)
        k.parent = h
        H.append(h)
    r = torno([(0, 0.004), (0.0035, 0.0034), (0.0045, 0.001), (0.0045, -0.004), (0, -0.004)], mat('Remache', (0.75, 0.52, 0.22), 0.25, 1), 20, 'Remache')
    r.rotation_euler = (math.pi / 2, 0, 0)
    r.parent = raiz
    return (raiz, H[0], H[1])

def retazo(color=(0.1, 0.2, 0.32), w=0.11, h=0.09, semilla=2, m=None):
    N = 46
    vs = []
    rnd = random.Random(semilla)
    for j in range(N + 1):
        for i in range(N + 1):
            x, y = ((i / N - 0.5) * w, (j / N - 0.5) * h)
            b = 1 + 0.03 * noise.noise(Vector((i * 0.6, j * 0.6, semilla)))
            z = 0.0025 + 0.01 * max(0, noise.noise(Vector((x * 30, y * 24, semilla)))) + 0.006 * max(0, noise.noise(Vector((x * 60 + 3, y * 50, semilla))))
            vs.append((x * b, y * b, z))
    return malla('Retazo', vs, [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(N) for i in range(N)], m or pbr('denim_fabric', '2k', 9, 1, tinte=tuple((3.2 * c for c in color))) if 0 else m or tela_(color), True)

def tela_(color):
    M = mat('Tela', color, 0.85)
    R = Red(M.node_tree)
    b = M.node_tree.nodes['Principled BSDF']
    t = R.nodo('ShaderNodeTexCoord')
    sx = R.nodo('ShaderNodeSeparateXYZ')
    R.une(t.outputs['Object'], sx.inputs[0])
    k = 2600
    h = R.m('MULTIPLY', R.m('SINE', R.m('MULTIPLY', sx.outputs[0], k)), R.m('SINE', R.m('MULTIPLY', sx.outputs[1], k)))
    bu = R.nodo('ShaderNodeBump')
    bu.inputs['Distance'].default_value = 0.0004
    R.une(h, bu.inputs['Height'])
    R.une(bu.outputs[0], b.inputs['Normal'])
    b.inputs['Sheen Weight'].default_value = 0.5
    mx = R.nodo('ShaderNodeMix', data_type='RGBA')
    R.une(R.rango(h, -0.6, 0.6), mx.inputs[0])
    mx.inputs[6].default_value = (*[c * 0.7 for c in color], 1)
    mx.inputs[7].default_value = (*[min(1, c * 1.35) for c in color], 1)
    R.une(mx.outputs[2], b.inputs['Base Color'])
    return M

def solo_sombra(o):
    for q in [o] + list(o.children_recursive):
        q.visible_camera = False
        q.visible_glossy = False
        q.visible_diffuse = False
        q.visible_transmission = False
    return o

def interior(e, centro=(0, 40, 0), k=16, luces_hilo=1.0):
    from guante import _M
    S = _M['S'].astype(float)
    C = [tuple((int(i) for i in c if i >= 0)) for c in _M['C']]
    c0 = np.array(centro, float)
    P = lambda x, y, z: tuple(c0 + np.array((x, y, z)) * k)
    M = mat('Gamuza', (0.075, 0.04, 0.022), 0.92)
    R = Red(M.node_tree)
    b = M.node_tree.nodes['Principled BSDF']
    t = R.nodo('ShaderNodeTexCoord')
    O = t.outputs['Object']
    h = R.m('ADD', R.m('MULTIPLY', R.ruido(O, 120, 6), 1.0), R.m('MULTIPLY', R.ruido(O, 900, 3), 0.35))
    fi = R.nodo('ShaderNodeTexWave', wave_type='BANDS', bands_direction='X')
    fi.inputs['Scale'].default_value = 60
    fi.inputs['Distortion'].default_value = 9
    fi.inputs['Detail'].default_value = 4
    R.une(O, fi.inputs['Vector'])
    h = R.m('ADD', h, R.m('MULTIPLY', fi.outputs['Fac'], 0.3))
    bu = R.nodo('ShaderNodeBump')
    bu.inputs['Distance'].default_value = 0.0016 * k
    bu.inputs['Strength'].default_value = 0.9
    R.une(h, bu.inputs['Height'])
    R.une(bu.outputs[0], b.inputs['Normal'])
    mx = R.nodo('ShaderNodeMix', data_type='RGBA')
    R.une(R.rango(R.ruido(O, 45, 5), 0.3, 0.7), mx.inputs[0])
    mx.inputs[6].default_value = (0.045, 0.022, 0.012, 1)
    mx.inputs[7].default_value = (0.16, 0.085, 0.045, 1)
    R.une(mx.outputs[2], b.inputs['Base Color'])
    b.inputs['Sheen Weight'].default_value = 0.6
    b.inputs['Sheen Roughness'].default_value = 0.4
    V = S.copy()
    no = np.zeros_like(V)
    for f in C:
        a, b_, c = (S[f[0]], S[f[1]], S[f[2]])
        n = np.cross(b_ - a, c - a)
        no[list(f)] += n
    no /= np.linalg.norm(no, axis=1, keepdims=True) + 1e-12
    for i, v in enumerate(S):
        V[i] -= no[i] * (0.0026 * max(-0.2, noise.noise(Vector((v[0] * 70, v[1] * 26, v[2] * 70)))) + 0.0016 * max(0, noise.noise(Vector((v[0] * 30 + 4, v[1] * 110, v[2] * 30)))) ** 0.8)
    o = malla('Caverna', (V * 1.0).tolist(), C, M, True)
    o.scale = (k,) * 3
    o.location = centro
    o.modifiers.new('s', 'SUBSURF').render_levels = 1
    m = mat('Agujas', (1, 0.6, 0.25), 0.5, emision=(1, 0.5, 0.17), fuerza=9 * luces_hilo)
    g = e.guantes[0] if getattr(e, 'guantes', None) else None
    vs, fs = ([], [])
    BV = BVHTree.FromPolygons([tuple(v) for v in V], [(c[0], c[i], c[i + 1]) for c in C for i in range(1, len(c) - 1)])
    bm = bmesh.new()
    q = [bm.verts.new(v) for v in V]
    [bm.faces.new([q[i] for i in c]) for c in C]
    r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, -0.0015), plane_no=(0, 0, 1))
    bm.normal_update()
    pts = [(v.co.copy(), v.normal.copy()) for v in r['geom_cut'] if isinstance(v, bmesh.types.BMVert)]
    bm.free()
    usados = []
    for p, n in pts:
        if any(((p - u).length < 0.0034 for u in usados)):
            continue
        usados.append(p)
        p = p - n * 0.0002
        x = n.cross(Vector((0, 0, 1))).normalized() if abs(n.z) < 0.95 else Vector((1, 0, 0))
        y = n.cross(x)
        n0 = len(vs)
        vs += [tuple(p - n * 0.0003 + x * 0.00085 * math.cos(w) + y * 0.0003 * math.sin(w)) for w in [z * math.tau / 8 for z in range(8)]]
        fs.append(tuple(range(n0, n0 + 8)))
    h = malla('Agujeros', vs, fs, m)
    h.scale = (k,) * 3
    h.location = centro
    return (P, o)

def alma(e, camino, k=16, energia=12, radio=0.0015, color=(1, 0.6, 0.26), fuerza=lambda f: 1.0, cola=False, brillo=16):
    m = mat('Alma', color, 1, emision=(1, 0.62, 0.28), fuerza=brillo)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radio * k, segments=24, ring_count=16)
    o = bpy.context.object
    bpy.ops.object.shade_smooth()
    o.data.materials.append(m)
    o.visible_shadow = False
    L = luz('POINT', (0, 0, 0), energia, tam=radio * k * 1.6, color=color)
    L.visible_camera = False
    P = []
    for f in range(1, e.n + 1):
        p = camino(f)
        z = fuerza(f) * (1 + 0.1 * math.sin(f * 0.33) + 0.1 * noise.noise(Vector((f * 0.22, 3, 1))))
        P.append(tuple(p))
        o.location = p
        o.scale = (max(0.0001, z),) * 3
        L.location = p
        o.keyframe_insert('location', frame=f)
        o.keyframe_insert('scale', frame=f)
        L.keyframe_insert('location', frame=f)
        L.data.energy = energia * z
        L.data.keyframe_insert('energy', frame=f)
    e._lin(o)
    e._lin(L)
    if cola:
        from types import SimpleNamespace as N_
        estela(e, N_(boca=np.array(P), mat={f: {'base': Matrix.Identity(4)} for f in range(1, e.n + 1)}, hist=[dict(br=fuerza(f) * cola, vacio=0) for f in range(1, e.n + 1)]), ritmo=2.2, radio=radio * k * 0.16, brillo=11)
    return (o, L)

def subida(e, desde=(0.3, -0.02, 0.002), x=None, pasos=12, alza=0.15, huella=0.28, y0=1.0):
    x = e.xp if x is None else x
    a = Vector(desde)
    b = Vector((mezcla(a.x, x, 0.35), 0.576, 0.0012))
    P = [a.lerp(b, t) + Vector((0.012 * math.sin(t * 5.5) * math.sin(t * math.pi), 0, 0)) for t in np.linspace(0, 1, 26)]
    F_ = lambda i: Vector((x + 0.02 * math.sin(i * 1.7), y0 + i * huella - 0.016, -0.78 + (i + 1) * alza + 0.0008))
    P += [Vector(q) for q in cuelga(b, F_(5), (F_(5) - b).length * 1.004, 30)][1:]
    for i in range(5, pasos - 1):
        c, d = (F_(i), F_(i + 1))
        P += [c.lerp(d, t) - Vector((0, 0, 0.022 * math.sin(math.pi * t))) for t in np.linspace(0, 1, 9)][1:]
    c = F_(pasos - 1)
    P += [c + Vector((0.0, 0.05 * t, 0)) for t in range(1, 9)]
    return [tuple(p) for p in P]

def hilo_vivo(e, P, radio=0.0007, brillo=0.35, pulsos=(), ancho=0.03, fuerza=14, color=(0.86, 0.55, 0.2)):
    o = hilo(e, P, radio, color, 1.0, 'HiloVivo')
    M = o.data.materials[0]
    R = Red(M.node_tree)
    t = R.nodo('ShaderNodeTexCoord')
    x = R.nodo('ShaderNodeSeparateXYZ')
    R.une(t.outputs['UV'], x.inputs[0])
    tot = R.valor(None, brillo)
    L = np.linspace(0, 1, len(P))
    for t0, u0, t1, u1 in pulsos:
        v = R.valor([(1, -1.0), (max(1, e.f(t0) - 1), -1.0, 'h'), (e.f(t0), u0, 'h'), (e.f(t1), u1, 'l'), (e.f(t1) + 1, 3.0, 'h')])
        d = R.m('SUBTRACT', x.outputs[0], v)
        tot = R.m('ADD', tot, R.m('MULTIPLY', R.m('EXPONENT', R.m('MULTIPLY', R.m('MULTIPLY', d, d), -1 / ancho ** 2)), fuerza))
    R.une(tot, M.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'])
    A = np.array(P)
    return (o, lambda u: Vector([float(np.interp(u, L, A[:, i])) for i in range(3)]))

def centrada(o, esc=1.0, girada=False):
    if girada:
        o.data.transform(Matrix.Rotation(math.pi, 4, 'X'))
    o.data.transform(Matrix.Scale(esc, 4))
    v = np.array([tuple(x.co) for x in o.data.vertices])
    c = (v.min(0) + v.max(0)) / 2
    o.data.transform(Matrix.Translation(Vector(-c)))
    o['h'] = float(v[:, 2].max() - v[:, 2].min())
    o['r'] = float(max(v[:, 0].max() - v[:, 0].min(), v[:, 1].max() - v[:, 1].min()) / 2)
    return o

def derrumbe(e, objs, suelta_en, desde, empuje=None, mesa=True, masa=0.3, obst=(), rebote=0.18, hasta=None):
    s = e.s
    n = hasta or e.n
    vl = bpy.context.view_layer
    if s.rigidbody_world is None:
        bpy.ops.rigidbody.world_add()
    W = s.rigidbody_world
    W.collection = bpy.data.collections.new('Rigidos')
    W.substeps_per_frame = 40
    W.solver_iterations = 40
    W.point_cache.frame_start = 1
    W.point_cache.frame_end = max(n, 2)
    fijos = []
    if mesa:
        q = caja((2.3, 1.15, 0.4), (0, 0, -0.2), None, 0)
        fijos.append((q, 'BOX'))
        q = caja((8, 8, 0.4), (0, 0, -0.98), None, 0)
        fijos.append((q, 'BOX'))
    fijos += [(o, 'MESH') for o in obst]
    for o, sh in fijos + [(o, 'CONVEX_HULL') for o in objs]:
        W.collection.objects.link(o)
        vl.objects.active = o
        b = o.rigid_body
        b.collision_shape = sh
        b.use_margin = True
        b.collision_margin = 0.0004
        b.friction = 0.55
        b.restitution = rebote
        b.type = 'PASSIVE' if (o, sh) in fijos else 'ACTIVE'
    for o, f0 in zip(objs, suelta_en):
        b = o.rigid_body
        b.mass = masa
        b.linear_damping = 0.04
        b.angular_damping = 0.12
        b.kinematic = True
        b.keyframe_insert('kinematic', frame=1)
        b.keyframe_insert('kinematic', frame=max(1, f0 - 1))
        b.kinematic = False
        b.keyframe_insert('kinematic', frame=f0)
    M = {o: [] for o in objs}
    for f in range(1, n + 1):
        s.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        for o in objs:
            M[o].append(o.evaluated_get(dg).matrix_world.copy())
    for o, sh in fijos + [(o, 0) for o in objs]:
        W.collection.objects.unlink(o)
    bpy.ops.rigidbody.world_remove()
    for o, sh in fijos:
        if sh == 'BOX':
            bpy.data.objects.remove(o)
    for o in objs:
        o.animation_data_clear()
        o.rotation_mode = 'QUATERNION'
        prev = None
        for f, m in enumerate(M[o], 1):
            l, r, _ = m.decompose()
            if prev:
                r.make_compatible(prev)
            prev = r
            o.location = l
            o.rotation_quaternion = r
            o.keyframe_insert('location', frame=f)
            o.keyframe_insert('rotation_quaternion', frame=f)
        e._lin(o)
    return M
import json as _json
SIL = {k: np.array(v) for k, v in _json.load(open(os.path.join(RAIZ, 'lib', 'datos', 'silueta.json'))).items()}

def mat_hebra(color=(0.86, 0.55, 0.2), luz_=0.1, paso=0.0045, largo=1.0, cabos=3, nombre='Hebra'):
    M = mat(nombre, color, 0.42, emision=(1, 0.46, 0.13), fuerza=luz_)
    R = Red(M.node_tree)
    b = M.node_tree.nodes['Principled BSDF']
    t = R.nodo('ShaderNodeTexCoord')
    x = R.nodo('ShaderNodeSeparateXYZ')
    R.une(t.outputs['UV'], x.inputs[0])
    w = R.m('ADD', R.m('MULTIPLY', x.outputs[0], largo / paso * math.tau), R.m('MULTIPLY', x.outputs[1], cabos * math.tau))
    h = R.m('ABSOLUTE', R.m('SINE', R.m('MULTIPLY', w, 0.5)))
    fi = R.m('SINE', R.m('ADD', R.m('MULTIPLY', x.outputs[0], largo / paso * math.tau * 1.0), R.m('MULTIPLY', x.outputs[1], cabos * 9 * math.tau)))
    hh = R.m('ADD', h, R.m('MULTIPLY', fi, 0.1))
    bu = R.nodo('ShaderNodeBump')
    bu.inputs['Distance'].default_value = 0.0006
    bu.inputs['Strength'].default_value = 0.9
    R.une(hh, bu.inputs['Height'])
    R.une(bu.outputs[0], b.inputs['Normal'])
    mx = R.nodo('ShaderNodeMix', data_type='RGBA')
    R.une(R.rango(h, 0.05, 0.6), mx.inputs[0])
    mx.inputs[6].default_value = (*[c * 0.16 for c in color], 1)
    mx.inputs[7].default_value = (*color, 1)
    R.une(mx.outputs[2], b.inputs['Base Color'])
    b.inputs['Sheen Weight'].default_value = 0.5
    b.inputs['Sheen Roughness'].default_value = 0.35
    return M

def ovillo(R=0.045, hebra=0.0011, vueltas=210, color=(0.86, 0.55, 0.2), luz_=0.1, semilla=2, loc=(0, 0, 0), N=44, capas=9):
    rnd = random.Random(semilla)
    P = []
    eje = Vector((0, 0, 1))
    u = Vector((1, 0, 0))
    for i in range(vueltas):
        if i % (vueltas // capas) == 0:
            eje = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
            paso_ = rnd.choice((-1, 1)) * rnd.uniform(0.1, 0.16)
            giro = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).cross(eje).normalized()
        eje = (Quaternion(giro, paso_ * 0.55) @ eje).normalized()
        a = eje.orthogonal().normalized()
        if P:
            u = (P[-1] - eje * P[-1].dot(eje)).normalized() if (P[-1] - eje * P[-1].dot(eje)).length > 1e-06 else a
        else:
            u = a
        v = eje.cross(u)
        r = R * (0.93 + 0.07 * i / vueltas) + rnd.uniform(-0.25, 0.25) * hebra
        for k in range(N):
            w = k / N * math.tau
            P.append((u * math.cos(w) + v * math.sin(w)) * (r + hebra * 0.35 * math.sin(w * 3 + i)))
    cu = bpy.data.curves.new('Ovillo', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = hebra
    cu.bevel_resolution = 2
    cu.resolution_u = 1
    sp = cu.splines.new('POLY')
    sp.points.add(len(P) - 1)
    sp.points.foreach_set('co', [x for p in P for x in (*p, 1)])
    cu.materials.append(mat_hebra(color, luz_, hebra * 5.5, len(P) * math.tau * R / N))
    o = bpy.data.objects.new('Ovillo', cu)
    bpy.context.scene.collection.objects.link(o)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=R * 0.925, segments=96, ring_count=48)
    n = bpy.context.object
    n.data.materials.append(mat('Nucleo', tuple((c * 0.45 for c in color)), 0.95))
    bpy.ops.object.shade_smooth()
    q = bpy.data.objects.new('OvilloEje', None)
    bpy.context.scene.collection.objects.link(q)
    q.location = loc
    o.parent = n.parent = q
    return (q, o)

def pieza(poli, m, ondas=0.0012, grosor=0.0009, paso=0.0035, semilla=1, nombre='Pieza', m2=None, riza=0.0):
    from mathutils.geometry import delaunay_2d_cdt
    P = np.asarray(poli, float)
    a, b = (P.min(0), P.max(0))
    E = [(i, (i + 1) % len(P)) for i in range(len(P))]
    G = [(x + j % 2 * paso / 2, y) for j, y in enumerate(np.arange(a[1] + paso / 2, b[1], paso * 0.87)) for x in np.arange(a[0] + paso / 2, b[0], paso)]
    G = np.array(G)
    D = np.sqrt(((G[:, None] - P[None]) ** 2).sum(2)).min(1)
    G = G[D > paso * 0.45]
    v, _, f, _, _, _ = delaunay_2d_cdt([Vector(p) for p in np.r_[P, G]], E, [list(range(len(P)))], 1, 1e-06)
    V = np.array([tuple(p) for p in v])
    d = np.sqrt(((V[:, None] - P[None, ::2]) ** 2).sum(2)).min(1)
    s = semilla * 7.3
    Z = [ondas * (noise.noise(Vector((x * 28 + s, y * 28, s))) + 0.5 * noise.noise(Vector((x * 75, y * 75 + s, s)))) + riza * math.exp(-q / 0.006) * (0.5 + 0.5 * noise.noise(Vector((x * 30, s, y * 30)))) for (x, y), q in zip(V, d)]
    mi = min(Z)
    o = malla(nombre, [(x, y, z - mi) for (x, y), z in zip(V, Z)], [tuple(c) for c in f], m, True)
    at = o.data.attributes.new('reposo', 'FLOAT_VECTOR', 'POINT')
    at.data.foreach_set('vector', np.c_[V, np.zeros(len(V))].astype('f4').ravel())
    if m2:
        o.data.materials.append(m2)
    q = o.modifiers.new('g', 'SOLIDIFY')
    q.thickness = grosor
    q.offset = 1
    q.material_offset = 1 if m2 else 0
    q.material_offset_rim = 0
    w = o.modifiers.new('b', 'BEVEL')
    w.width = grosor * 0.3
    w.segments = 2
    w.limit_method = 'ANGLE'
    return o

def moldes_guante(semilla=5, color=(0.0085, 0.0076, 0.0074)):
    from guante import cuero
    m = cuero(color, 0.36)
    se = mat('SedaPlana', (0.42, 0.17, 0.03), 0.42)
    c = lambda P: np.asarray(P) - (np.asarray(P).min(0) + np.asarray(P).max(0)) / 2
    D = SIL['dorso']
    ma = D[D[:, 1] > -0.05]
    esp = ma.copy()
    esp[:, 0] *= -1
    esp = esp[::-1]
    L = []

    def tira(l, a):
        return [(x * a * (1 - 0.45 * abs(y / l * 2) ** 2.2), y) for x, y in [(-0.5, -l / 2 + l * i / 14) for i in range(15)] + [(0.5, l / 2 - l * i / 14) for i in range(15)]]
    L.append(pieza(c(ma), m, semilla=semilla, m2=se))
    L.append(pieza(c(esp), m, semilla=semilla + 1, m2=se))
    L.append(pieza(c(SIL['pulgar']) * (1.25, 1.0), m, semilla=semilla + 2, m2=se))
    L += [pieza(tira(0.062, 0.014), m, 0.0008, semilla=semilla + 3 + k, m2=se) for k in range(3)]
    return L

def polvo_mesa(centro=(0, 0), giro=0, tam=(1.0, 0.6), huella=True, color=(0.5, 0.44, 0.38), denso=0.75, z=0.0004):
    M = mat('PolvoFino', color, 1)
    N = M.node_tree
    R = Red(N)
    b = N.nodes['Principled BSDF']
    t = R.nodo('ShaderNodeTexCoord')
    O = t.outputs['Object']
    a = R.m('MULTIPLY', R.rango(R.ruido(O, 9, 5), 0.25, 0.75, 0.45, 1), R.m('ADD', 0.55, R.m('MULTIPLY', R.ruido(O, 1500, 2), 0.9)))
    a = R.m('MULTIPLY', a, denso)
    x = R.nodo('ShaderNodeSeparateXYZ')
    R.une(O, x.inputs[0])
    q = R.m('MAXIMUM', R.m('ABSOLUTE', R.m('DIVIDE', x.outputs[0], tam[0] / 2)), R.m('ABSOLUTE', R.m('DIVIDE', x.outputs[1], tam[1] / 2)))
    a = R.m('MULTIPLY', a, R.rango(q, 1, 0.7, 0, 1))
    if huella:
        ma = R.nodo('ShaderNodeMapping')
        c, s = (math.cos(-giro), math.sin(-giro))
        W, H = (0.13025, 0.29625)
        ma.inputs['Scale'].default_value = (1 / W, 1 / H, 1)
        ma.inputs['Location'].default_value = (0.05403 / W, 0.043 / H, 0)
        R.une(O, ma.inputs[0])
        im = R.nodo('ShaderNodeTexImage')
        im.image = bpy.data.images.load(os.path.join(RAIZ, 'lib', 'datos', 'silueta.png'), check_existing=True)
        im.extension = 'CLIP'
        im.image.colorspace_settings.name = 'Non-Color'
        ru = R.nodo('ShaderNodeVectorMath', operation='ADD')
        R.une(ma.outputs[0], ru.inputs[0])
        nz = R.nodo('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = 260
        R.une(O, nz.inputs['Vector'])
        sc = R.nodo('ShaderNodeVectorMath', operation='SCALE')
        sc.inputs['Scale'].default_value = 0.01
        su = R.nodo('ShaderNodeVectorMath', operation='SUBTRACT')
        su.inputs[1].default_value = (0.5, 0.5, 0.5)
        R.une(nz.outputs[1], su.inputs[0])
        R.une(su.outputs[0], sc.inputs[0])
        R.une(sc.outputs[0], ru.inputs[1])
        R.une(ru.outputs[0], im.inputs[0])
        a = R.m('MULTIPLY', a, R.m('SUBTRACT', 1, R.m('MULTIPLY', im.outputs[0], 0.97)))
    R.une(a, b.inputs['Alpha'])
    n = 2
    o = malla('PolvoMesa', [(-tam[0] / 2, -tam[1] / 2, 0), (tam[0] / 2, -tam[1] / 2, 0), (tam[0] / 2, tam[1] / 2, 0), (-tam[0] / 2, tam[1] / 2, 0)], [(0, 1, 2, 3)], M, False)
    o.location = (*centro, z)
    o.rotation_euler = (0, 0, giro)
    o.visible_shadow = False
    return o

def gancho(loc, m=None):
    a = m or bronce(0.22, (0.72, 0.5, 0.2))
    P = [(0, 0, -0.002), (0, 0, 0.01)] + [(0.0075 * math.sin(t), 0, 0.0185 - 0.0085 * math.cos(t)) for t in np.linspace(0.25, math.tau - 0.25, 30)]
    cu = bpy.data.curves.new('Gancho', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = 0.0016
    cu.bevel_resolution = 4
    cu.materials.append(a)
    s = cu.splines.new('POLY')
    s.points.add(len(P) - 1)
    [setattr(q, 'co', (*p, 1)) for q, p in zip(s.points, P)]
    o = bpy.data.objects.new('Gancho', cu)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    b = torno([(0, 0), (0.0065, 0), (0.0065, 0.0012), (0.004, 0.0022), (0, 0.0024)], a, 24, 'Base')
    b.parent = o
    return o

def tubo(e, P, radio, m, nombre='Tubo', lados=7, R=None):
    P = np.asarray(P, 'f8')
    n, k, _ = P.shape
    T = np.gradient(P, axis=1)
    T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-12
    U = np.zeros_like(P)
    r = np.where(np.abs(T[:, 0, 2:3]) > 0.9, np.array([[1.0, 0, 0]]), np.array([[0, 0, 1.0]]))
    u = r - T[:, 0] * (r * T[:, 0]).sum(1, keepdims=True)
    U[:, 0] = u / (np.linalg.norm(u, axis=1, keepdims=True) + 1e-12)
    for i in range(1, k):
        u = U[:, i - 1] - T[:, i] * (U[:, i - 1] * T[:, i]).sum(1, keepdims=True)
        U[:, i] = u / (np.linalg.norm(u, axis=1, keepdims=True) + 1e-12)
    W = np.cross(T, U)
    a = np.arange(lados) * math.tau / lados
    ra = (np.full((n, k), radio) if R is None else np.asarray(R))[:, :, None, None]
    V = P[:, :, None] + ra * (U[:, :, None] * np.cos(a)[None, None, :, None] + W[:, :, None] * np.sin(a)[None, None, :, None])
    V = V.reshape(n, -1, 3).astype('f4')
    fs = [(i * lados + j, i * lados + (j + 1) % lados, (i + 1) * lados + (j + 1) % lados, (i + 1) * lados + j) for i in range(k - 1) for j in range(lados)]
    from guante import _pc2
    o = malla(nombre, V[0].tolist(), fs, m, True)
    uv = o.data.uv_layers.new(name='UVMap')
    li = np.empty(len(o.data.loops), 'i4')
    o.data.loops.foreach_get('vertex_index', li)
    q = np.stack([li // lados / (k - 1), li % lados / lados], 1).astype('f4')
    uv.data.foreach_set('uv', q.ravel())
    d = os.path.join(RAIZ, 'salida', 'sim')
    os.makedirs(d, exist_ok=True)
    e._tub = getattr(e, '_tub', 0) + 1
    ruta = f"{d}/tubo_{os.environ.get('PLANO', 'X')}_{e._tub}_{len(V[0])}.pc2"
    _pc2(ruta, V)
    c = o.modifiers.new('Cache', 'MESH_CACHE')
    c.cache_format = 'PC2'
    c.filepath = ruta
    c.frame_start = 1
    return o

def suaviza(P, k=60):
    P = [Vector(p) for p in P]
    n = len(P) - 1
    S = []
    for i in range(n):
        a, b, c, d = (P[max(0, i - 1)], P[i], P[i + 1], P[min(n, i + 2)])
        S += [tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)) for t in np.linspace(0, 1, max(2, k // n), endpoint=False)]
    return S + [tuple(P[-1])]
SITIOS = [((-0.115, 0.0), 4), ((0.03, 0.0), -4), ((0.145, 0.062), 14), ((0.125, -0.065), -4), ((0.152, -0.065), 2), ((0.179, -0.065), 7)]

def cursiva(rnd, x, y, largo, raya, alto=0.002, g=0.62):
    fin = x + largo
    while x < fin:
        P = []
        n_ = rnd.randint(2, 7)
        for l in range(n_):
            a = alto * rnd.uniform(0.75, 1.15)
            t_ = rnd.random()
            up = a * 2.3 if t_ < 0.22 else a
            do = -a * 1.5 if 0.22 <= t_ < 0.34 else 0
            w = a * rnd.uniform(0.75, 1.15)
            ov = rnd.uniform(0.25, 0.6)
            for k in range(12):
                u = k / 12 * math.tau
                P.append((x + w * (k / 12) + ov * w * 0.55 * math.sin(u) * (1 if t_ < 0.7 else -1) + 0.3 * (max(0, -math.cos(u) + 0) * (up if up > a else a) * 0.5), y + (do if math.sin(u) < -0.5 and do else 0) * -math.sin(u) + (1 - math.cos(u)) / 2 * up))
            x += w
        if len(P) > 3:
            raya(P, g)
        x += alto * rnd.uniform(0.9, 1.5)
NOTAS = ('Cuero negro, de una sola pieza', 'La costura, siempre por dentro', 'Dejar sitio para la luz', 'Medido para ti')

def patron(loc=(0, 0, 0), rot=(0, 0, 0), w=0.46, h=0.36, firma=True, entero=False, sitios=SITIOS, trasluz=0.0, notas=NOTAS, xn=0.05):
    q = bpy.data.objects.new('Patron', None)
    bpy.context.scene.collection.objects.link(q)
    M = mat('Papel', (0.62, 0.49, 0.33), 0.85)
    R = Red(M.node_tree)
    b = M.node_tree.nodes['Principled BSDF']
    t = R.nodo('ShaderNodeTexCoord')
    O = t.outputs['Object']
    mx = R.nodo('ShaderNodeMix', data_type='RGBA')
    R.une(R.rango(R.m('ADD', R.m('MULTIPLY', R.ruido(O, 9, 5), 0.7), R.m('MULTIPLY', R.ruido(O, 260, 3), 0.3)), 0.3, 0.7), mx.inputs[0])
    mx.inputs[6].default_value = (0.46, 0.33, 0.2, 1)
    mx.inputs[7].default_value = (0.72, 0.59, 0.42, 1)
    R.une(mx.outputs[2], b.inputs['Base Color'])
    bu = R.nodo('ShaderNodeBump')
    bu.inputs['Distance'].default_value = 0.0005
    bu.inputs['Strength'].default_value = 0.6
    R.une(R.ruido(O, 130, 5), bu.inputs['Height'])
    R.une(bu.outputs[0], b.inputs['Normal'])
    b.inputs['Transmission Weight'].default_value = 0
    if trasluz:
        N_ = M.node_tree
        tr = R.nodo('ShaderNodeBsdfTranslucent')
        R.une(mx.outputs[2], tr.inputs[0])
        ms = R.nodo('ShaderNodeMixShader')
        ms.inputs[0].default_value = trasluz
        sa = next((z for z in N_.nodes if z.type == 'OUTPUT_MATERIAL'))
        R.une(b.outputs[0], ms.inputs[1])
        R.une(tr.outputs[0], ms.inputs[2])
        R.une(ms.outputs[0], sa.inputs[0])
    rnd = random.Random(3)
    B = []
    Q = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    for i in range(4):
        a_, c_ = (np.array(Q[i]), np.array(Q[(i + 1) % 4]))
        m_ = int(np.linalg.norm(c_ - a_) / 0.006)
        B += [tuple(a_ + (c_ - a_) * k / m_ + np.array((rnd.uniform(-0.0005, 0.0005), rnd.uniform(-0.0005, 0.0005)))) for k in range(m_)]
    p = pieza(B, M, 0.0011, 0.00022, 0.009, semilla=9, nombre='Papel')
    p.parent = q
    ti = mat('Tinta', (0.035, 0.02, 0.014), 0.8)
    D = SIL['dorso']
    ma = D[D[:, 1] > -0.05]
    esp = ma.copy()
    esp[:, 0] *= -1
    ce = lambda P: np.asarray(P) - (np.asarray(P).min(0) + np.asarray(P).max(0)) / 2
    tira = [(x * 0.014 * (1 - 0.45 * abs(y / 0.031) ** 2.2), y) for x, y in [(-0.5, -0.031 + 0.062 * i / 14) for i in range(15)] + [(0.5, 0.031 - 0.062 * i / 14) for i in range(15)]]
    F = [ce(ma), ce(esp), ce(SIL['pulgar']) * (1.25, 1.0), tira, tira, tira]
    bv = BVHTree.FromObject(p, bpy.context.evaluated_depsgraph_get())
    zp = lambda x, y: (lambda h_: h_[0].z if h_[0] else 0)(bv.ray_cast(Vector((x, y, 0.1)), Vector((0, 0, -1))))
    cu = bpy.data.curves.new('Trazo', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = 0.00034
    cu.bevel_resolution = 1
    cu.materials.append(ti)

    def raya(P, g=1.0):
        s = cu.splines.new('POLY')
        s.points.add(len(P) - 1)
        for i, (k, (x, y)) in enumerate(zip(s.points, P)):
            k.co = (x, y, zp(x, y) + 5e-05, 1)
            k.radius = g * (0.75 + 0.4 * noise.noise(Vector((x * 90, y * 90, g))))
    if entero:
        F = [ce(SIL['mano']) * 1.0]
        sitios = [((-0.03, 0.0), 0)]
    for P, ((x, y), a) in zip(F, sitios):
        c, s_ = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        P = [(x + u * c - v * s_, y + u * s_ + v * c) for u, v in P]
        P = P + P[:1]
        raya(P)
        o2 = np.array(P)
        ce_ = o2.mean(0)
        L = [tuple(ce_ + (u - ce_) * (1 + 0.0045 / max(0.01, np.linalg.norm(u - ce_)))) for u in o2]
        [raya(L[i:i + 4], 0.7) for i in range(0, len(L) - 4, 7)]
        a_, b_ = (o2.min(0), o2.max(0))
        raya([(a_[0], a_[1] - 0.009), (b_[0], a_[1] - 0.009)], 0.6)
        [raya([(u, a_[1] - 0.012), (u, a_[1] - 0.006)], 0.6) for u in (a_[0], b_[0])]
        raya([(ce_[0], a_[1] + 0.2 * (b_[1] - a_[1])), (ce_[0], a_[1] + 0.8 * (b_[1] - a_[1]))], 0.6)
    if entero:
        for x0, x1, y0, y1 in ((0.0165, 0.0205, 0.0, 0.05), (0.0, 0.0, -0.004, 0.055), (-0.015, -0.02, 0.0, 0.046)):
            [raya([(-0.03 + mezcla(x0, x1, t), mezcla(y0, y1, t)), (-0.03 + mezcla(x0, x1, t + 0.05), mezcla(y0, y1, t + 0.05))], 0.7) for t in np.linspace(0, 0.93, 9)]
        raya([(-0.03 + 0.005 * math.sin(t * 7.4), -0.115 + t * 0.1) for t in np.linspace(0, 1, 50)], 0.6)
        raya([(-0.135, -0.146), (-0.135, 0.146)], 0.6)
        [raya([(-0.139, y), (-0.131, y)], 0.6) for y in np.linspace(-0.146, 0.146, 13)]
    for i in range(24):
        raya([(-w / 2 + 0.012 + i * 0.0095, h / 2 - 0.008), (-w / 2 + 0.012 + i * 0.0095, h / 2 - (0.018 if i % 5 == 0 else 0.013))], 0.6)
    for j, t_ in enumerate(notas):
        x, y = (xn, -h / 2 + 0.06 - j * 0.0118) if j < len(notas) - 1 else (w / 2 - 0.083, -h / 2 + 0.0205)
        k_ = bpy.data.curves.new('Nota', 'FONT')
        k_.body = t_
        k_.font = bpy.data.fonts.load(os.path.join(RAIZ, 'lib', 'datos', 'dehaviland.ttf'), check_existing=True)
        k_.size = 0.015
        k_.resolution_u = 6
        k_.offset = 6e-05
        k_.extrude = 4e-05
        k_.materials.append(ti)
        u_ = bpy.data.objects.new('Nota', k_)
        bpy.context.scene.collection.objects.link(u_)
        u_.location = (x, y, max((zp(x + 0.01 * i, y + 0.002) for i in range(8))) + 0.0001)
        u_.rotation_euler = (0, 0, math.radians(rnd.uniform(-0.8, 1.2)))
        u_.parent = q
    o = bpy.data.objects.new('Trazo', cu)
    bpy.context.scene.collection.objects.link(o)
    o.parent = q
    q.location = loc
    q.rotation_euler = [math.radians(v) for v in rot]
    q['fx'], q['fy'] = (w / 2 - 0.026, -h / 2 + 0.024)
    return q

def ondas(e, cen, golpes, r0=0.006, r1=0.215, giro=(0, 0, 0), mota=0.0062, fuerza=7, hasta=None, semilla=24, cuantas=230):
    rn = random.Random(semilla)
    n = e.n
    F = e.f
    O = []
    for t0, fu in golpes:
        M = mat('Onda', (1, 0.7, 0.36), 0.6, emision=(1, 0.5, 0.15), fuerza=0).copy()
        vs, fs = ([], [])
        for j in range(cuantas):
            a = j / cuantas * math.tau + rn.uniform(-0.012, 0.012)
            d = 1 + rn.gauss(0, 0.022)
            z = mota * rn.uniform(0.35, 1)
            q = Vector((d * math.cos(a), rn.gauss(0, 0.05), d * math.sin(a)))
            n0 = len(vs)
            vs += [tuple(q + Vector(v) * z) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
            fs += [tuple((n0 + k for k in t_)) for t_ in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
        o = malla('Onda', vs, fs, M, True)
        o.location = cen
        o.rotation_euler = [math.radians(v) for v in giro]
        o.visible_shadow = False
        O.append(o)
        for f in range(max(1, F(t0) - 1), min(n, F(t0 + 1.7)) + 1):
            u = max(0, (f - 1) / 24 + e.ini - t0)
            r = r0 + r1 * u ** 0.8
            o.scale = (r, 0.5 * r + 0.02, r * 1.04 if not any(giro) else r)
            o.keyframe_insert('scale', frame=f)
        e._lin(o)
        e.valor(M.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 'default_value', [(e.ini, 0), (t0, 0), (t0 + 0.05, fuerza * fu, 'e'), (t0 + 0.5, fuerza * 0.46 * fu), (t0 + 1.3, 0)])
        visible(o, [(F(t0), min(F(t0 + 1.35), F(hasta) - 1 if hasta else n))])
    return O

def traer_escena(e, mod, fn, centro, t0, t1, luz_=0.68):
    s = e.s
    f0, f1 = (e(t0), min(e.n, e.f(t1) - 1))
    ob = set(bpy.data.objects)
    ac = set(bpy.data.actions)
    cap = {}
    nada = lambda *a, **k: None

    def cam(l, m, lente=50, **k):
        cap.update(l=l, m=m, lente=lente, **k)
        return None

    def rec(c, K, t=0.001):
        cap['claves'] = K
    viejo = {k: getattr(mod, k) for k in ('cielo', 'camara', 'recorrido', 'cada_cuadro') if hasattr(mod, k)}
    cy = s.cycles
    gu = {k: getattr(cy, k) for k in ('max_bounces', 'diffuse_bounces', 'glossy_bounces', 'transmission_bounces', 'adaptive_threshold', 'sample_clamp_indirect')}
    w = s.world
    hs = []
    for k, v in (('cielo', nada), ('camara', cam), ('recorrido', rec), ('cada_cuadro', hs.append)):
        if k in viejo:
            setattr(mod, k, v)
    try:
        fn(f1 - f0 + 1)
    finally:
        for k, v in viejo.items():
            setattr(mod, k, v)
        for k, v in gu.items():
            setattr(cy, k, v)
        s.world = w
    for a in set(bpy.data.actions) - ac:
        for fc in a.layers[0].strips[0].channelbags[0].fcurves:
            for p in fc.keyframe_points:
                p.co.x += f0 - 1
                p.handle_left.x += f0 - 1
                p.handle_right.x += f0 - 1
    if hs:

        def h(sc, *_):
            f = max(1, min(f1 - f0 + 1, sc.frame_current - f0 + 1))
            [g(f) for g in hs]
        bpy.app.handlers.frame_change_pre.append(h)
        [g(1) for g in hs]
    q = bpy.data.objects.new('Mundo_' + mod.__name__, None)
    s.collection.objects.link(q)
    nu = [o for o in set(bpy.data.objects) - ob if o is not q and o.name in s.collection.all_objects]
    for o in nu:
        if o.parent is None:
            o.parent = q
        if o.type == 'LIGHT' and (not (o.data.animation_data and o.data.animation_data.action)):
            o.data.energy *= luz_
    q.location = centro
    visible(q, [(f0, f1)])
    return (Vector(centro), cap)

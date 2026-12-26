from violin_entero import *
AJUSTES = dict(muestras=26)
SONIDOS = [(277.26, 'cuerda_pulsada', 0.35, 'A4'), (271.58, 'sinfonia_entra', 0.7), (272.3, 'arco_para', 0.4), (273.38, 'madera_suelta', 0.6), (274.78, 'clavija', 0.55), (275.5, 'cuerdas_saltan', 0.7), (276.39, 'cuerda_pulsada', 0.6, 'A4'), (279.36, 'madera_cae', 0.75)]

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.55)
    F = e.f
    k = 0.75
    VX = Vector((0.1, 0.05, 0.055))
    P, O, CL, CU = violin(e, tuple(VX), (90, 0, 0), k)
    W = lambda v: VX + Vector((v[0], -v[2], v[1])) * k
    f_c = F(279.36)
    for f in range(1, f_c + 1):
        t = (f - 1) / 24
        P.location = VX + Vector((0, 0, 0.006 * math.sin(t * 2.2) + 0.01 * math.exp(-abs(f - F(271.6)) / 6)))
        P.rotation_euler = (math.pi / 2, 0.02 * math.sin(t * 1.7), 0.05 * math.sin(t * 1.1))
        P.keyframe_insert('location', frame=f)
        P.keyframe_insert('rotation_euler', frame=f)
    P.location = VX
    P.rotation_euler = (math.pi / 2, 0, 0)
    P.keyframe_insert('location', frame=f_c + 1)
    P.keyframe_insert('rotation_euler', frame=f_c + 1)
    e._lin(P)

    def lleva(nm, fr, K, R):
        q, c = O[nm]
        q.rotation_mode = 'XYZ'
        for f in range(1, n + 1):
            d = e.curva(K, f)
            r = e.curva(R, f)
            q.location = c + Vector((d[0], d[2], -d[1])) / k
            q.rotation_euler = [math.radians(v) for v in r]
            q.keyframe_insert('location', frame=f)
            q.keyframe_insert('rotation_euler', frame=f)
        e._lin(q)
    ct = W(O['tapa'][1])
    fin = Vector((-0.36, 0.1, 0.02))
    lleva('tapa', 0, [(270.1, (0, 0, 0)), (273.3, (0, 0, 0)), (273.46, (0, -0.055, 0.004), 'b'), (273.95, (-0.02, -0.075, 0.0)), (274.42, tuple(fin - ct + Vector((0, 0, 0.1)))), (274.58, tuple(fin - ct), 'e'), (282.1, tuple(fin - ct))], [(270.1, (0, 0, 0)), (273.3, (0, 0, 0)), (273.46, (3, -7, 0), 'b'), (273.95, (4, -16, 0)), (274.42, (-78, 0, 12)), (274.58, (-90, 0, 16), 'e'), (282.1, (-90, 0, 16))])

    def suelta_(nm, x, y, z, r, t0, alto=0.02):
        c = W(O[nm][1])
        d = Vector((x, y, z)) - c
        h = math.sqrt(2 * max(0.02, c.z - z) / 9.81)
        K = [(270.1, (0, 0, 0)), (t0, (0, 0, 0))]
        R = [(270.1, (0, 0, 0)), (t0, (0, 0, 0))]
        for i in range(1, 7):
            u = i / 6
            K.append((t0 + h * u, (d.x * u, d.y * u, d.z * u * u), 'l'))
            R.append((t0 + h * u, tuple((v * u ** 1.3 for v in r)), 'l'))
        K += [(t0 + h + 0.1, (d.x * 1.03, d.y * 1.03, d.z + alto), 'f'), (t0 + h + 0.2, (d.x * 1.05, d.y * 1.05, d.z), 'e'), (282.1, (d.x * 1.05, d.y * 1.05, d.z))]
        R += [(t0 + h + 0.1, tuple((v * 1.04 for v in r)), 'f'), (t0 + h + 0.2, r, 'e'), (282.1, r)]
        lleva(nm, 0, K, R)
    suelta_('fondo', 0.13, 0.16, 0.012, (-90, 0, -14), 279.36)
    suelta_('aros', 0.1, 0.0, 0.0135, (-90, 0, 22), 279.4, 0.03)
    suelta_('mango', 0.36, -0.1, 0.018, (-82, 64, 38), 279.38, 0.03)
    suelta_('cordal', -0.1, -0.12, 0.006, (-90, 0, -60), 279.44)
    mc = [hilo_ for hilo_ in [mat('Entorchada', (0.62, 0.6, 0.56), 0.22, 1), mat('Entorchada2', (0.66, 0.62, 0.55), 0.22, 1), mat('Entorchada3', (0.72, 0.66, 0.52), 0.22, 1), mat('Mi', (0.78, 0.77, 0.74), 0.16, 1)]]
    NP = 46

    def q_cuerda(i, f):
        a, b, c, d = CU[i]
        t = (f - 1) / 24 + e.ini
        rota = {0: 275.5, 1: 275.58, 3: 275.54, 2: 279.36}[i]
        toca = 271.58 <= t < 272.32
        L = []
        ten = 1.0
        for j in range(NP):
            u = j / (NP - 1)
            if u < 0.13:
                p = a.lerp(b, u / 0.13)
            elif u < 0.9:
                v = (u - 0.13) / 0.77
                p = b.lerp(c, v)
                am = (0.0016 if toca else 0) + (0.0088 * math.exp(-(t - 276.39) * 0.75) if i == 2 and 276.39 <= t < 279.36 else 0)
                p = p + Vector((am * math.sin(math.pi * v) * math.sin(t * 62 + i), 0, 0))
            else:
                p = c.lerp(d, (u - 0.9) / 0.1)
            if 274.78 <= t < rota:
                w = min(1, (t - 274.78) / 0.35) * (1 if i != 2 else 0.0)
                p = p + Vector((0.01 * (i - 1.5) * w * math.sin(math.pi * u) + 0.004 * w * math.sin(u * 14 + i), 0, 0.012 * w * math.sin(math.pi * u)))
            L.append(p)
        if t >= rota:
            m = 1 - math.exp(-(t - rota) * 9)
            r = 0.013 + 0.004 * i
            for j in range(NP):
                u = 1 - j / (NP - 1)
                an = u * math.tau * 4.2 + i
                q = d + Vector((r * math.sin(an) * min(1, u * 6) + (i - 1.5) * 0.03 * u, -0.02 * u - 0.11 * u * (1 - 0.25 * math.sin(t * 6) * math.exp(-(t - rota) * 2)), 0.028 * min(1, u * 4) + r * math.cos(an) * min(1, u * 6)))
                L[j] = L[j].lerp(q, m)
        if t >= 279.36:
            Mq = O['mango'][0].matrix_basis
        return [tuple(p) for p in L]
    b_ = mc[2].node_tree.nodes['Principled BSDF']
    b_.inputs['Emission Color'].default_value = (1, 0.46, 0.11, 1)
    e.valor(b_.inputs['Emission Strength'], 'default_value', [(270.1, 0), (276.36, 0), (276.41, 3.2, 'e'), (277.2, 1.3), (278.4, 0.5), (279.36, 0)])
    mgo = O['mango'][0]
    for i in range(4):
        cu = bpy.data.curves.new('Cuerda', 'CURVE')
        cu.dimensions = '3D'
        cu.bevel_depth = (0.00055, 0.0005, 0.00045, 0.00032)[i]
        cu.bevel_resolution = 2
        cu.materials.append(mc[i])
        sp = cu.splines.new('POLY')
        sp.points.add(NP - 1)
        o = bpy.data.objects.new('Cuerda', cu)
        s.collection.objects.link(o)
        o.parent = mgo
        o.location = -O['mango'][1]
        for f in range(1, min(n, F(281.0)) + 1):
            if f > 2 and (f - 1) / 24 + e.ini < 271.5 and f % 10:
                continue
            for q, p in zip(sp.points, q_cuerda(i, f)):
                q.co = (*p, 1)
                q.keyframe_insert('co', frame=f)
    e.mueve(CL[1][0], rot=[(270.1, (0, 0, 0)), (274.62, (0, 0, 0)), (274.8, (120, 0, 0), 'b'), (275.05, (150, 0, 0)), (275.46, (300, 0, 0), 'e'), (282.1, (300, 0, 0))])
    A = arco(e, k)
    yb = W((0, 0.195, 0.0505))
    ya = yb.y - 0.002

    def bw(t):
        if t < 271.45:
            return (0.42, ya - 0.1, 0.3, 12)
        if t < 271.58:
            u = suave((t - 271.45) / 0.13)
            return tuple((mezcla(a, b, u) for a, b in zip((0.42, ya - 0.1, 0.3, 12), (yb.x + 0.2, ya, yb.z, 0))))
        if t < 272.3:
            w = (t - 271.58) / 0.72 * math.tau
            return (yb.x + 0.2 * math.cos(w), ya, yb.z + 0.002 * math.sin(w * 2), 4 * math.sin(w))
        u = suave(min(1, (t - 272.3) / 0.45))
        q = e.curva([(272.75, (-0.18, -0.2, 0.0105, -38)), (279.9, (-0.18, -0.2, 0.0105, -38)), (280.42, (0.02, -0.1, 0.2, -4)), (280.8, (0.16, -0.1, 0.195, 0), 'e'), (281.25, (-0.1, -0.1, 0.195, 4)), (281.7, (-0.1, -0.1, 0.19, 6)), (282.1, (-0.1, -0.1, 0.188, 6))], F(max(t, 272.75)))
        return tuple((mezcla(a, b, u) for a, b in zip((yb.x + 0.2, ya, yb.z, 0), q)))
    for f in range(1, n + 1):
        x, y, z, r = bw((f - 1) / 24 + e.ini)
        A.location = (x, y, z)
        A.rotation_euler = (0, math.radians(r) if z > 0.02 else 0, math.radians(r) if z <= 0.02 else 0)
        A.keyframe_insert('location', frame=f)
        A.keyframe_insert('rotation_euler', frame=f)
    e._lin(A)
    g = e.guante(loc=(-0.24, -0.02, 0.03), semilla=111)
    g.parche()
    g.K['gira'] = [(1, -40.0, 's')]
    g.p(270.36, 'relajada', gira=-52, dobla=8, ant=3)
    g.p(271.0, 'uno', gira=-30, z=0.075, dobla=-8, ant=7)
    g.p(271.34, 'uno', z=0.1, dobla=-18, ant=5)
    g.p(271.6, 'uno', z=0.05, dobla=26, brillo=1.8, ant=3, dur=1)
    g.p(271.86, 'uno', dobla=2, rueda=16, z=0.07, ant=4, dur=0)
    g.p(272.1, 'uno', dobla=16, rueda=-14, z=0.055, ant=4, dur=0)
    g.p(272.32, 'puno', dobla=8, rueda=0, ant=3)
    g.p(272.8, 'relajada', x=-0.17, gira=-76, dobla=28, z=0.04, ant=6)
    g.p(273.1, 'pinza', x=-0.13, dobla=12, z=0.05, ant=4)
    g.p(273.42, 'pinza', x=-0.21, y=-0.06, dobla=-4, z=0.09, ant=2)
    g.p(273.72, 'susto', dobla=-8, ant=3)
    g.a(274.2, 'relajada', gira=-86, dobla=20, x=-0.14, y=-0.04)
    g.a(274.52, 'pinza', x=-0.09, y=-0.0, z=0.275, gira=-86, vuelca=-34, dobla=10, ant=1, dur=0)
    g.p(274.8, 'pinza', x=-0.075, rueda=26, ant=3, dur=0)
    g.p(275.06, 'pinza', rueda=-6, ant=3)
    g.p(275.4, 'pinza', rueda=34, ant=3)
    g.p(275.56, 'susto', x=-0.17, rueda=0, vuelca=-6, dobla=-16, ant=1, dur=3)
    g.a(276.06, 'senala', x=-0.17, y=-0.06, z=0.1, gira=-84, vuelca=-34, dobla=8, ant=1, dur=0)
    g.p(276.41, 'senala', x=-0.115, ant=4, dur=0, yema=22)
    g.p(276.6, 'abierta', x=-0.08, yema=0, vuelca=-26, ant=3)
    g.a(276.95, 'relajada', x=-0.074, rueda=8, dobla=6, brillo=1.8)
    g.p(277.26, 'abierta', x=-0.055, dobla=-8, rueda=-6, ant=3)
    g.a(277.7, 'relajada', x=-0.042, rueda=8, dobla=8)
    g.p(278.13, 'abierta', x=-0.044, dobla=-6, rueda=0, ant=3)
    g.p(278.7, 'relajada', dobla=14, gira=-60, ant=5)
    g.p(279.2, 'toma', x=-0.13, gira=-84, vuelca=-20, ant=5)
    g.p(279.4, 'susto', x=-0.2, vuelca=6, dobla=-18, z=0.06, ant=1, dur=3)
    g.a(279.86, 'relajada', gira=-40, dobla=22, x=-0.21, y=0.0, z=0.02)
    g.a(280.34, 'toma', x=-0.13, y=-0.04, z=0.03, dobla=6, gira=-60, ant=7)
    g.p(280.8, 'toma', dobla=-4, ant=4)
    g.a(281.2, 'triste', dobla=20)
    g.a(281.8, 'triste', dobla=36, z=0.0, brillo=0.7)
    g.hornea()
    estela(e, g, ritmo=1.0, extra=[(271.6, 30, 1)])
    po = polvo(420, (0.1, -0.03, 0.24), (0.4, 0.22, 0.36), 0.0011, (0.005, 0.012, 0.006), (1, 0.82, 0.55))
    rn = random.Random(24)
    cx = W((0.004, 0.3, 0.05))
    for i, t0 in enumerate((276.41, 276.53, 276.66, 276.8, 276.95, 277.26, 277.4, 277.56, 278.13, 278.26)):
        M = mat('Onda', (1, 0.7, 0.36), 0.6, emision=(1, 0.5, 0.15), fuerza=0)
        M = M.copy()
        vs, fs = ([], [])
        for j in range(230):
            a = j / 230 * math.tau + rn.uniform(-0.012, 0.012)
            d = 1 + rn.gauss(0, 0.022)
            z = 0.0062 * rn.uniform(0.35, 1)
            q = Vector((d * math.cos(a), rn.gauss(0, 0.05), d * math.sin(a)))
            n0 = len(vs)
            vs += [tuple(q + Vector(v) * z) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
            fs += [tuple((n0 + k for k in t_)) for t_ in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
        o = malla('Onda', vs, fs, M, True)
        o.location = cx
        o.visible_shadow = False
        fu = (1.0, 0.8, 0.66, 0.52, 0.42, 0.85, 0.6, 0.45, 0.8, 0.55)[i]
        for f in range(max(1, F(t0) - 1), min(n, F(t0 + 1.7)) + 1):
            u = max(0, (f - 1) / 24 + e.ini - t0)
            r = 0.006 + 0.215 * u ** 0.8
            o.scale = (r, 0.5 * r + 0.02, r * 1.04)
            o.keyframe_insert('scale', frame=f)
        e._lin(o)
        e.valor(M.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 'default_value', [(270.1, 0), (t0, 0), (t0 + 0.05, 7 * fu, 'e'), (t0 + 0.5, 3.2 * fu), (t0 + 1.3, 0)])
        visible(o, [(F(t0), min(F(t0 + 1.35), F(278.36) - 1))])
    l1 = luz('AREA', (-0.55, -0.6, 0.8), 0, (0.1, 0.0, 0.24), 0.26, (1, 0.78, 0.5))
    l2 = luz('AREA', (0.75, 0.35, 0.7), 0, (0.1, 0.05, 0.26), 0.24, (1, 0.62, 0.32))
    l3 = luz('AREA', (-0.5, 0.5, 0.8), 0, (0.1, 0.05, 0.26), 0.3, (0.45, 0.62, 1))
    B = [(270.1, 0.3), (271.5, 0.3), (271.62, 1.5, 'e'), (272.3, 1.25), (272.42, 0.9), (273.36, 0.9), (273.46, 0.72), (275.46, 0.72), (275.56, 0.5), (276.36, 0.5), (276.46, 0.62), (279.32, 0.45), (279.42, 0.26), (282.1, 0.22)]
    for L, v in ((l1, 8.0), (l2, 9.0), (l3, 5.0)):
        L.visible_camera = False
        e.valor(L.data, 'energy', [(q[0], q[1] * v, *q[2:]) for q in B])
    fa, fl, Lf = lampara((0.56, 0.38, 0), 0.62, 7, rot=0.6, semilla=4)
    Lf.data.shadow_soft_size = 0.02
    cb = W((0, 0.52, -0.01))
    q2 = W((0.005, 0.33, 0.045))
    e.camara([(270.1, dict(ve=(), l=(0.0, -1.12, 0.2), m=(0.01, 0.0, 0.245), l2=(0.01, -0.98, 0.21), lente=30, f=4, foco=(0.0, 0.0, 0.2), golpes=[(271.58, 0.003)])), (272.2, dict(ve=(), l=(-0.1, -0.86, 0.24), m=(-0.03, 0.0, 0.215), l2=(-0.12, -0.78, 0.24), lente=31, f=3.8, foco=(0.0, 0.0, 0.2), golpes=[(273.4, 0.002)])), (274.5, dict(ve=(), l=(cb.x - 0.1, cb.y - 0.34, cb.z + 0.05), m=(cb.x - 0.035, cb.y, cb.z - 0.012), l2=(cb.x - 0.08, cb.y - 0.3, cb.z + 0.05), lente=36, f=5, foco=(cb.x - 0.01, cb.y - 0.02, cb.z))), (275.44, dict(ve=(), l=(-0.02, -0.78, 0.3), m=(0.03, 0.02, 0.27), l2=(-0.01, -0.72, 0.29), lente=31, f=3.8, foco=(0.05, 0.0, 0.3))), (276.04, dict(ve=(), l=(q2.x - 0.05, q2.y - 0.3, q2.z + 0.02), m=(q2.x - 0.045, q2.y, q2.z - 0.02), l2=(q2.x - 0.02, q2.y - 0.25, q2.z + 0.03), lente=38, f=5, foco=(q2.x - 0.01, q2.y, q2.z))), (278.36, dict(ve=(), l=(0.02, -1.05, 0.22), m=(0.01, 0.0, 0.205), l2=(0.02, -0.86, 0.24), m2=(0.02, 0.0, 0.125), lente=30, f=4, foco=(0.0, -0.02, 0.12), golpes=[(279.6, 0.004)]))])

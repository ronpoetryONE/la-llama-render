from amiga import *
AJUSTES = dict(muestras=26)
SONIDOS = [(225.06, 'alma_sale', 0.4), (225.3, 'cuero', 0.4), (226.7, 'ovillo_rueda', 0.45), (227.64, 'papel', 0.45), (230.04, 'latido', 0.5, 'D4'), (230.68, 'latido', 0.5, 'D4'), (232.38, 'cuero_resbala', 0.55), (232.86, 'cae_cuero', 0.6), (235.34, 'puntada', 0.5, 'D4'), (236.12, 'tiron', 0.75), (236.86, 'golpe_madera', 0.6), (237.9, 'puntada', 0.4, 'A4'), (238.1, 'puntada', 0.35, 'B4'), (238.3, 'puntada', 0.35, 'D5'), (239.06, 'cuerda_pulsada', 0.4, 'D4'), (239.5, 'paso_suave', 0.45, 'F#4'), (240.24, 'paso_suave', 0.45, 'A4'), (241.14, 'nudo', 0.6, 'B4')]
DO = Vector((0.45, 4.02, 1.045))

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.52)
    F = e.f
    pose0 = dict(vacio=1.0, vida=0.0, brillo=0.0, gira=196.0, vuelca=84.0, z=-0.088, dedos=8.0, abre=6.0, pulgar=4.0)
    g = e.guante(loc=(-0.1, -0.02, -0.088), semilla=91)
    g.parche()
    g.fis['baja'] = [(1, 0.0), (F(231.6), 0.0), (F(231.6) + 1, -9.0)]
    for c, v in pose0.items():
        g.K[c] = [(1, v, 's')]
    a = amiga(e, loc=(0.24, 0.04, 0.02), semilla=92)
    a.K['gira'] = [(1, 50.0, 's')]
    a.K['dobla'] = [(1, 26.0, 's')]
    cic = []
    pm = mat('HiloOroVivo', (1, 0.62, 0.18), 0.35, emision=(1, 0.5, 0.15), fuerza=1.3)
    A_, B_ = ((-0.021, 0.078), (0.021, 0.04))
    for i in range(11):
        u = (i + 0.5) / 11
        c = (mezcla(A_[0], B_[0], u), mezcla(A_[1], B_[1], u))
        d = (0.0022, 0.003)
        P = [g._sobre((c[0] + k * d[0], c[1] + k * d[1]), -1) for k in np.linspace(-1, 1, 7)]
        v, f_ = g.cose([z for z in P if z[0]], paso=0.0068, largo=0.0062, r=0.00055, alto=0.0005)
        cic.append(g.pega(v, f_, pm, f'Cierre{i}'))
    g.p(225.12, vacio=0.5, brillo=1.8, ant=2, dur=1, modo='l')
    g.p(225.34, 'relajada', vacio=0, vida=1, vuelca=0, z=0.07, dobla=-6, gira=180, hincha=0.2, ant=6, dur=2)
    g.a(225.8, z=0.035, dobla=10, hincha=0, brillo=1.2, gira=170)
    g.p(226.2, rueda=8, ant=4)
    a.p(225.36, 'susto', dobla=-4, ant=3)
    a.a(225.9, 'relajada', dobla=10)
    g.a(226.55, 'relajada', gira=-20, x=-0.07, ant=1, dur=0, rueda=0, dobla=8)
    g.p(226.76, 'relajada', gira=56, dobla=20, ant=4)
    a.a(226.6, 'pinza', x=0.34, y=0.02, z=0.07, gira=74, vuelca=-50, dobla=20, ant=1, dur=0)
    a.p(227.52, 'pinza', x=0.3, ant=8, dur=0)
    a.p(227.7, 'abierta', x=0.35, z=0.03, vuelca=0, dobla=0, gira=54, ant=3)
    a.a(228.3, 'relajada')
    g.p(227.72, 'relajada', gira=-58, dobla=22, ant=4)
    g.p(228.3, 'relajada', gira=50, dobla=10, ant=4)
    g.p(228.98, 'relajada', gira=-46, dobla=10, ant=4)
    g.a(229.5, 'relajada', gira=0, dobla=0)
    g.p(230.06, 'pecho', gira=178, dobla=6, brillo=2.0, ant=5)
    g.a(230.45, brillo=1.3, rueda=8)
    g.p(230.7, 'pecho', brillo=2.0, rueda=-8, ant=3)
    g.a(231.3, 'relajada', rueda=0, brillo=1.1)
    a.p(230.72, 'pecho', ant=3)
    a.a(231.4, 'relajada')
    g.a(231.75, 'triste', x=0.0, y=-0.36, gira=60, dobla=22, ant=1, dur=0, brillo=0.9)
    g.a(232.22, 'triste', y=-0.5, dobla=-10, gira=30, ant=8, dur=0)
    g.p(232.42, 'susto', y=-0.565, z=0.05, vuelca=20, dobla=-20, rueda=14, ant=3, dur=1, modo='l')
    g.p(232.62, 'susto', y=-0.66, z=0.02, vuelca=50, rueda=30, modo='e', ant=1, dur=0)
    g.p(232.84, 'triste', y=-0.735, z=-0.255, vuelca=88, rueda=0, gira=160, dobla=16, brillo=0.45, modo='e', ant=1, dur=0)
    g.a(233.2, 'triste', z=-0.262, dedos=46, dobla=30, brillo=0.16)
    g.p(234.02, dedos=40, ant=3, brillo=0.22)
    g.a(234.6, dedos=50, brillo=0.12)
    g.p(235.4, 'triste', dedos=20, brillo=0.6, dobla=20, ant=4)
    g.p(235.74, 'relajada', dedos=4, dobla=2, brillo=1.2, ant=4, vida=1)
    g.a(236.02, 'pinza', dobla=8, ant=5, dur=0)
    g.p(236.1, 'pinza', modo='l', ant=1, dur=0)
    g.p(236.34, 'pinza', x=0.03, y=-0.3, z=0.3, vuelca=-10, gira=20, rueda=-16, dobla=-24, brillo=2.4, ant=4, dur=0, modo='f')
    g.p(236.74, 'susto', x=0.03, y=-0.08, z=0.05, vuelca=0, gira=150, rueda=0, dobla=22, ant=8, dur=1, modo='e')
    g.a(237.05, 'relajada', dobla=4, brillo=1.4, z=0.035)
    g.p(237.3, 'relajada', gira=140, dobla=12, rueda=8)
    g.a(237.68, 'relajada', x=0.03, y=-0.08, gira=184, dobla=4, rueda=0, dedos=6, ant=1, dur=0, vida=0.35, brillo=1.3)
    g.a(238.75, rueda=3)
    PX = 0.43
    g.a(238.86, 'relajada', x=PX, y=2.52, z=0.155, gira=30, dobla=16, ant=1, dur=0, vida=1, brillo=1.0)
    g.p(239.1, 'llama', gira=6, dobla=-8, dedos=6, indice=-8, ant=3, brillo=1.6)
    g.p(239.52, 'relajada', y=2.81, z=0.31, dobla=8, ant=6, dur=2, modo='h' if False else 'b')
    g.a(239.9, dobla=2, rueda=6)
    g.p(240.26, 'relajada', y=3.09, z=0.455, dobla=10, rueda=-4, ant=6, dur=2)
    g.a(240.7, 'abierta', dobla=-10, rueda=0, gira=0, ant=6, dur=0)
    g.a(240.85, 'pinza', gira=112, dobla=10, rueda=0, ant=1, dur=0, vida=0.4, brillo=1.3)
    g.p(241.1, 'pinza', dobla=16, rueda=-5, ant=3, dur=0)
    g.p(241.2, 'pinza', dobla=6, rueda=5, ant=2, brillo=2.2)
    g.a(241.9, 'pinza', dobla=10, rueda=0, brillo=1.5, ant=8, dur=0)
    a.a(231.9, 'relajada', gira=60)
    a.a(236.4, 'susto', x=0.33, y=0.05, gira=40, ant=1, dur=0)
    a.a(236.9, 'relajada', dobla=8)
    g.hornea()
    a.hornea()
    estela(e, g, ritmo=1.0, extra=[(232.4, 14, 1), (236.2, 60, 1), (241.16, 24, 1)])
    for i, o in enumerate(cic):
        f0 = F(237.88) + i
        visible(o, [(f0, n)])
    p1 = Vector((-0.092, -0.085, 0.133))
    m0 = Vector(g.mat[F(225.06)]['base'] @ Vector((0, 0.05, 0)))
    alma(e, lambda f: tuple(p1.lerp(m0, suave(min(1, max(0, (f - F(224.86)) / 5)))) + Vector((0, 0, 0.004 * math.sin(f * 0.3)))), 2.6, energia=0.55, fuerza=lambda f: 1.0 + 0.6 * max(0, (f - F(224.9)) / 5) if f < F(225.1) else 0.0, cola=1.4, brillo=10)
    ov, cu = ovillo(0.045, 0.0017, 150, (0.62, 0.26, 0.06), 0.05, loc=(0, 0, 0))
    O = (-0.335, -0.02, 0.0455)
    e.mueve(ov, loc=[(224.8, (-1.1, 0.05, 0.0455)), (226.2, (-0.95, 0.04, 0.0455)), (226.86, O, 'f'), (231.75, O)], rot=[(224.8, (0, 0, 0)), (226.2, (0, 0, 0)), (226.86, (20, 740, 40), 'f'), (231.75, (20, 740, 40))])
    cd, pt = cuadernillo(e, (0, 0, 0), 0)
    ab = ((0.115, -0.085, 0.0), (0, 0, -12))
    al = ((0.2, -0.05, 0.13), (-52, 0, -12))
    e.mueve(cd, loc=[(224.8, (0.62, -0.04, 0.16)), (226.5, (0.62, -0.04, 0.16)), (227.46, al[0]), (227.66, ab[0], 'e'), (241.9, ab[0])], rot=[(224.8, al[1]), (227.46, al[1]), (227.66, ab[1], 'e'), (241.9, ab[1])])
    visible(cd, [(F(226.45), F(231.6))])
    for t, q, sg in ((230.04, Vector((-0.335, -0.03, 0.15)), -1), (230.68, Vector((0.175, -0.09, 0.075)), 1)):
        c0 = Vector(g.mat[F(t)]['base'] @ Vector((0, 0.06, 0.01)))
        f0 = F(t) - 2

        def fn(f, c0=c0, q=q, f0=f0, sg=sg):
            k = 1 - math.exp(-max(0, f - f0) / 2.6)
            return tuple(c0.lerp(q, k) + Vector((0, 0, 0.075 * math.sin(math.pi * k))) + Vector((0.003 * math.sin(f * 0.21 + sg), 0, 0.004 * math.sin(f * 0.17 + sg))))
        alma(e, fn, 2.5, energia=0.42, fuerza=lambda f, f0=f0: 1.0 + 0.9 * math.exp(-(f - f0) / 4) if f0 <= f < F(231.62) else 0.0, cola=1.2, brillo=10)
    lm = luz('SPOT', (-0.75, -0.35, 0.62), 0, (-0.33, -0.02, 0.03), 0.03, (0.45, 0.62, 1), angulo=math.radians(24), mezcla=0.6)
    e.valor(lm.data, 'energy', [(224.8, 0), (226.5, 0), (226.8, 3.2, 'e'), (231.7, 3.0)])
    lc = luz('SPOT', (0.55, -0.3, 0.55), 0, (0.17, -0.08, 0.0), 0.03, (1, 0.72, 0.4), angulo=math.radians(26), mezcla=0.6)
    e.valor(lc.data, 'energy', [(224.8, 0), (227.5, 0), (227.75, 2.4, 'e'), (231.7, 2.4)])
    CJ = bpy.data.objects.new('Cajon', None)
    s.collection.objects.link(CJ)
    ne = pbr('wood_table_worn', '2k', 1.6, 1, tinte=(0.16, 0.11, 0.085))
    ne2 = mat('Negro', (0.004, 0.0035, 0.003), 0.9)
    W, D, H = (0.42, 0.34, 0.2)
    for o in (caja((W, D, 0.012), (0, 0, -H), ne2, 0), caja((0.014, D, H), (-W / 2, 0, -H / 2), ne, 0.002), caja((0.014, D, H), (W / 2, 0, -H / 2), ne, 0.002), caja((W, 0.014, H), (0, D / 2, -H / 2), ne2, 0.001), caja((W + 0.05, 0.022, H + 0.03), (0, -D / 2, -H / 2), ne, 0.004)):
        o.parent = CJ
    po = torno([(0, 0), (0.006, 0), (0.006, 0.012), (0.015, 0.018), (0.016, 0.024), (0.01, 0.029), (0, 0.03)], bronce(0.3, (0.7, 0.48, 0.2)), 32)
    po.rotation_euler = (math.pi / 2, 0, 0)
    po.location = (0, -D / 2 - 0.01, -H / 2)
    po.parent = CJ
    ab_ = (0, -0.76, -0.055)
    ce = (0, -0.43, -0.055)
    e.mueve(CJ, loc=[(224.8, ab_), (236.66, ab_), (236.86, ce, 'e'), (241.9, ce)])
    caja((2.3, 0.03, 0.03), (0, -0.556, -0.29), e.mesa.data.materials[0], 0.004)
    EV = g.mat
    pun = lambda f: Vector(g.puno(f))
    FA, FB, FC, FD = (F(234.72), F(235.38), F(236.06), F(237.6))
    fin0 = Vector((0.03, -0.7, -0.13))
    K = 22
    f_c = F(238.8)
    f_n = F(241.14)
    sti = lambda f: g.piel(f, (mezcla(A_[0], B_[0], min(1, max(0, (f - F(237.88)) / 11))), mezcla(A_[1], B_[1], min(1, max(0, (f - F(237.88)) / 11))), -0.012))
    ma = lambda f: (Vector(g.yema(f)) + Vector(g.yema(f, 'pulgar'))) / 2
    NF = lambda f: ma(f) + Vector((0, -0.004, 0.007))

    def punta(f):
        if f < FA:
            return DO
        if f < FB:
            u = suave((f - FA) / (FB - FA))
            return Vector((0.1, -0.45, 0.42)).lerp(fin0, u) if u > 0 else Vector((0.1, -0.45, 0.42))
        if f < FD:
            return fin0.lerp(ma(f), suave(min(1, (f - FB) / (F(235.62) - FB))))
        if f < f_c:
            return Vector(sti(f)) + Vector((0.0, -0.0015, 0)) if f < F(238.42) else Vector(sti(f)).lerp(Vector(sti(f)) + Vector((0.1, -0.02, 0.16)), suave((f - F(238.42)) / 7))
        if f < F(240.84):
            return Vector(g.yema(f)) + Vector((0, -0.003, 0.004))
        return NF(f) + Vector((0.02, 0.02, 0.05)) * (1 - suave((f - F(240.84)) / (f_n - F(240.84))))

    def hb(f):
        b = punta(f)
        q = Vector((0.1, -0.45, 0.42))
        ten = e.curva([(224.8, 1.03), (236.06, 1.03), (236.12, 1.0005), (236.6, 1.0005), (237.0, 1.02), (239.0, 1.02), (239.06, 1.0008, 'e'), (239.3, 1.012), (240.8, 1.004), (241.14, 1.0008), (241.9, 1.001)], f)
        return [tuple(p) for p in cuelga(DO, b, (DO - b).length * ten, K)] if f >= FA else [tuple(DO + Vector((0, 0, i * 1e-05))) for i in range(K)]
    h = hilo(e, hb, 0.0011, brillo=2.2)
    visible(h, [(FA, n)])

    def cabo(f):
        p = pun(f)
        u = suave(min(1, max(0, (f - F(240.84)) / (f_n - F(240.84)))))
        q = p + Vector((0.022 + 0.004 * math.sin(f * 0.2), -0.012, -0.062))
        b = q.lerp(NF(f), u)
        return [tuple(x) for x in cuelga(p, b, max((b - p).length * 1.02, 0.07), 16)]
    h2 = hilo(e, cabo, 0.00055, brillo=1.4)
    visible(h2, [(F(238.84), n)])
    nu = nudo(e, (0, 0, 0), 0.0085, (90, 0, 0), 2.2)
    [(setattr(nu, 'location', NF(f)), nu.keyframe_insert('location', frame=f)) for f in range(1, n + 1)]
    NU = NF(F(241.4))
    e.mueve(nu, esc=[(224.8, (0.001,) * 3), (241.1, (0.001,) * 3), (241.2, (1.5,) * 3, 'e'), (241.42, (1,) * 3)])
    visible(nu, [(F(241.1), n)])
    gl = luz('POINT', (0, 0, 0), 0, tam=0.01, color=(1, 0.6, 0.25))
    gl.visible_camera = False
    for f in range(1, n + 1):
        gl.location = punta(f) + Vector((0, -0.012, 0.01))
        gl.keyframe_insert('location', frame=f)
    e._lin(gl)
    e.valor(gl.data, 'energy', [(224.8, 0), (234.7, 0), (235.34, 0.22), (235.42, 0.55, 'e'), (236.0, 0.3), (236.14, 1.1, 'e'), (236.8, 0.18), (237.88, 0.05), (238.4, 0.09), (239.1, 0.16, 'e'), (241.05, 0.1), (241.17, 0.8, 'e'), (241.9, 0.25)])
    e.valor(e.luz_puerta.data, 'energy', [(224.8, 60), (233.0, 60), (233.2, 34), (235.26, 40), (235.38, 170, 'e'), (236.0, 95), (236.14, 240, 'e'), (237.0, 80), (239.02, 80), (239.1, 150, 'e'), (241.0, 90), (241.16, 200, 'e'), (241.9, 120)])
    b0 = [(L, L.data.energy) for L in e.relleno]
    [e.valor(L.data, 'energy', [(224.8, v), (232.7, v), (232.8, v * 0.22), (235.95, v * 0.22), (236.05, v), (241.9, v)]) for L, v in b0]
    es1 = luz('AREA', (-0.0, 1.75, 1.0), 0, (0.45, 2.9, 0.35), 0.4, (0.55, 0.7, 1))
    es1.visible_camera = False
    es2 = luz('AREA', (0.85, 3.5, 1.15), 0, (0.43, 2.8, 0.35), 0.25, (1, 0.68, 0.36))
    es2.visible_camera = False
    for L, v in ((es1, 3.2), (es2, 5.0)):
        e.valor(L.data, 'energy', [(224.8, 0), (238.76, 0), (238.8, v), (241.9, v)])
    fa, fl, Lf = lampara((0.46, 0.36, 0), 0.62, 7, rot=0.6, semilla=4)
    Lf.data.shadow_soft_size = 0.02
    m1 = Vector(sti(F(238.1)))
    nq = NU
    e.camara([(224.8, dict(ve=(), l=(-0.03, -0.6, 0.15), m=(-0.075, -0.04, 0.1), l2=(-0.02, -0.56, 0.16), m2=(-0.08, -0.02, 0.145), lente=36, f=3.6, foco=(-0.09, -0.04, 0.12))), (226.45, dict(ve=(), l=(0.0, -0.84, 0.27), m=(-0.015, -0.03, 0.105), l2=(-0.01, -0.76, 0.25), lente=32, f=4, foco=(-0.05, -0.03, 0.12))), (229.86, dict(ve=(), l=(-0.08, -0.7, 0.2), m=(-0.075, -0.03, 0.115), l2=(-0.075, -0.64, 0.19), lente=31, f=4, foco=(-0.07, -0.04, 0.12), golpes=[(230.04, 0.003), (230.68, 0.003)])), (231.68, dict(ve=(), l=(0.46, -1.36, 0.17), m=(0.01, -0.6, 0.03), l2=(0.4, -1.3, 0.13), m2=(0.01, -0.64, -0.01), lente=35, f=4, foco=(0.0, -0.56, 0.06), golpes=[(232.86, 0.005)])), (232.92, dict(ve=(), l=(0.02, -0.8, 0.52), m=(0.0, -0.735, -0.2), l2=(0.0, -0.78, 0.4), lente=33, f=3.2, foco=(0.0, -0.73, -0.18))), (234.98, dict(ve=(), l=(0.13, -0.985, 0.115), m=(0.01, -0.725, -0.15), l2=(0.1, -0.955, 0.095), m2=(0.012, -0.72, -0.13), lente=33, f=4, foco=(0.0, -0.74, -0.17))), (236.04, dict(ve=(), l=(-0.2, -1.52, 0.17), m=(0.01, -0.45, 0.17), l2=(-0.16, -1.26, 0.17), m2=(0.02, -0.2, 0.145), lente=30, f=4, foco=(0.03, -0.3, 0.15), golpes=[(236.12, 0.006), (236.86, 0.004)])), (237.64, dict(ve=(), l=(m1.x + 0.035, m1.y - 0.185, m1.z + 0.03), m=(m1.x, m1.y, m1.z + 0.004), l2=(m1.x + 0.015, m1.y - 0.15, m1.z + 0.018), lente=44, f=4.5, foco=tuple(m1))), (238.8, dict(ve=(), l=(0.24, 1.76, 0.34), m=(0.44, 2.72, 0.4), l2=(0.28, 2.12, 0.52), m2=(0.44, 3.1, 0.62), lente=30, f=4, foco=(PX, 2.6, 0.3), foco2=(PX, 3.05, 0.58))), (240.84, dict(ve=(), l=(nq.x - 0.05, nq.y - 0.3, nq.z + 0.02), m=(nq.x + 0.004, nq.y, nq.z - 0.014), l2=(nq.x - 0.035, nq.y - 0.25, nq.z + 0.02), lente=38, f=3.8, foco=tuple(nq)))])

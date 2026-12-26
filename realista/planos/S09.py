from cosas import *
AJUSTES = dict(muestras=24)
SONIDOS = [(79.9, 'hilo_corre', 0.5), (81.3, 'puntada', 0.45, 'F#4'), (81.86, 'puntada', 0.45, 'D4'), (83.9, 'hilo_ovillo', 0.4), (87.34, 'cuero_mesa', 0.35), (91.98, 'costura_corre', 0.5), (93.98, 'puntada', 0.55, 'A4')]

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.6)
    F = e.f
    hk = (-0.02, -0.1, 0)
    gancho(hk)
    H = Vector(hk) + Vector((0, 0, 0.0185))
    g = e.guante(loc=(-0.22, 0.0, 0.05), semilla=6)
    g.parche()
    g.K['gira'] = [(1, 196.0, 's')]
    g.K['dobla'] = [(1, 34.0, 's')]
    g.p(77.95, 'triste', ant=1, dur=2, dobla=30)
    g.a(78.75, 'relajada', gira=150, rueda=34, dobla=16, z=0.075, brillo=1.0)
    g.a(79.35, 'toma', rueda=58, z=0.055, x=-0.17, dedos=20, dobla=20)
    g.p(79.92, 'toma', rueda=38, x=-0.25, z=0.115, dobla=4, vuelca=0, ant=5)
    g.a(80.55, x=-0.27, z=0.12, rueda=30)
    g.p(80.96, x=-0.29, z=0.135, rueda=20, ant=5)
    g.p(81.32, 'toma', x=-0.32, z=0.15, dobla=-6, brillo=0.8, ant=3)
    g.p(81.88, x=-0.36, z=0.165, dobla=6, brillo=0.5, rueda=8, ant=3)
    g.a(82.9, 'triste', brillo=0.35, z=0.14, dobla=26)
    g.hornea()
    g.solo((77.85, 82.95), mas=[estela(e, g, ritmo=1.4)])
    ov, cu = ovillo(0.045, 0.00075, 520, (0.62, 0.52, 0.38), 0.0, N=110, capas=20)
    q = [(77.85, 0), (83.0, 0.0), (83.86, 0.12), (83.98, 0.9, 'e'), (84.6, 2.1), (86.6, 4.0), (95.4, 4.6)]
    P0 = Vector((0.42, -0.06, 0.045))
    G0 = Vector((0, 60, 20))
    for f in range(1, n + 1):
        t = f / 24 + e.ini
        a = e.curva([(77.85, 0), (79.9, 0), (80.1, 0.8), (82.9, 5.0)], f)
        mac = F(82.95) <= f < F(86.62)
        ov.location = G0 if mac else P0
        b = e.curva(q, f)
        ov.rotation_euler = (b * 0.55 + 0.3, b * 0.25, b * 0.9) if mac else (0, a, 0)
        ov.keyframe_insert('location', frame=f)
        ov.keyframe_insert('rotation_euler', frame=f)
    constante(ov, [F(82.95), F(86.62)])
    la = lambda f: e.curva([(77.85, 0.42), (79.86, 0.42), (80.0, 0.3), (82.9, 0.42)], f)
    so = e.soga(lambda f: g.puno(f), lambda f: tuple(H), lambda f: max((Vector(g.puno(max(1, min(n, f)))) - H).length * (1.0 + e.curva([(77.85, 0.3), (79.8, 0.26), (79.94, 0.004, 'e'), (82.9, 0.004)], f)), 0.02), k=24, radio=0.00055)
    s2 = e.soga(lambda f: tuple(H), lambda f: tuple(P0 + Vector((-0.045, 0, 0.0))), lambda f: 0.442 + e.curva([(77.85, 0.05), (79.8, 0.05), (80.0, 0.002, 'e')], f), k=26, radio=0.00055, nombre='Hilo2')
    for z in (so, s2):
        visible(z, [(1, F(82.95) - 1)])
    mp = mat('PuntSuelta', (0.9, 0.55, 0.2), 0.4, emision=(1, 0.42, 0.1), fuerza=2.4)
    for i, t in enumerate((81.3, 81.86)):
        c = tuple(Vector(g.puno(F(t))) + Vector((0, -0.004, 0.03)))
        mo = [torno([(0, -0.0021), (0.0004, -0.0016), (0.0004, 0.0016), (0, 0.0021)], mp, 8, 'Pt')]
        z_ = rafaga(e, mo, 7, None, t, vel=((-0.35, 0.35), (-0.5, 0.1), (0.4, 1.1)), rep=[tuple(Vector(c) + Vector((0.002 * j, 0, 0))) for j in range(7)], semilla=40 + i, radio=0.001)
        [visible(z, [(F(t), n)]) for z in z_]
    sol = luz('AREA', tuple(G0 + Vector((-0.52, 0.12, 0.2))), 0, tuple(G0), 0.1, (1, 0.8, 0.55))
    sol.visible_camera = False
    fr = luz('AREA', tuple(G0 + Vector((0.4, 0.36, -0.05))), 0, tuple(G0), 0.16, (0.42, 0.6, 1))
    fr.visible_camera = False
    for L, w in ((sol, 9), (fr, 3.2)):
        e.valor(L.data, 'energy', [(77.85, 0), (82.9, 0), (82.95, w, 'h'), (86.6, w), (86.62, 0, 'h')])
    e.nada = polvo(260, tuple(G0), (0.5, 0.5, 0.35), 0.0003, (0.01, 0.0, 0.004), fuerza=0.6)
    heb = hilo(e, [tuple(G0 + Vector((0.0455 * math.sin(t), 0.0, 0.0455 * math.cos(t)))) for t in np.linspace(-1.2, 0, 20)] + [tuple(G0 + Vector((x, 0, 0.0455))) for x in np.linspace(0.01, 0.5, 10)], 0.0011, (0.86, 0.55, 0.2), 0.15)
    C = Vector((-0.1, -0.02, 0))
    L = moldes_guante()
    D = [((-0.115, 0.02), 8), ((0.045, 0.02), -6), ((0.165, 0.075), 14), ((0.15, -0.055), -4), ((0.18, -0.055), 2), ((0.21, -0.055), 7)]
    t_ = (86.86, 86.98, 87.1, 87.18, 87.26, 87.34)
    r0 = random.Random(4)
    for i, (o, ((x, y), a)) in enumerate(zip(L, D)):
        p = C + Vector((x, y, 0.0006))
        d = Vector((r0.uniform(-0.05, 0.05), -0.05 - r0.random() * 0.04, 0.05))
        e.mueve(o, loc=[(77.85, tuple(p + d)), (t_[i] - 0.22, tuple(p + d)), (t_[i], tuple(p), 'e')], rot=[(77.85, (8, -6, a + r0.uniform(-30, 30))), (t_[i] - 0.22, (8, -6, a + 18)), (t_[i], (0, 0, a), 'e')])
        visible(o, [(F(86.62), F(90.52) - 1)])
    lp = luz('AREA', (-0.75, 0.35, 0.22), 0, (0, 0, 0), 0.3, (0.72, 0.82, 1))
    lp.visible_camera = False
    e.valor(lp.data, 'energy', [(77.85, 0), (86.6, 0), (86.62, 9, 'h'), (90.5, 9), (90.52, 0, 'h')])
    po = polvo_mesa((-0.12, 0.0), math.radians(14), (1.3, 0.75), denso=0.5)
    visible(po, [(F(88.98), F(90.52) - 1)])
    [visible(o, [(F(86.62), F(88.98) - 1)]) for o in L]
    Q = Vector((0.1, 60, 0.0))
    from guante import cuero
    m = cuero((0.0085, 0.0076, 0.0074), 0.34)
    a1 = [(x, y) for x, y in ((-0.09, 0.0009), (0.09, 0.0009), (0.09, 0.055), (-0.09, 0.055))]
    den = lambda A, B, k: [tuple(np.array(A) + (np.array(B) - np.array(A)) * i / k) for i in range(k)]

    def borde(s_):
        return den((-0.1, 0.001 * s_), (0.24, 0.001 * s_), 150) + den((0.24, 0.001 * s_), (0.24, 0.08 * s_), 20) + den((0.24, 0.08 * s_), (-0.1, 0.08 * s_), 80) + den((-0.1, 0.08 * s_), (-0.1, 0.001 * s_), 20)
    for k_ in (1, -1):
        o = pieza(borde(k_), m, 0.0016, 0.0011, 0.0022, semilla=3 + k_, riza=0.0012)
        V = [(77.85, 0), (91.98, 0), (92.5, 0.0012 * k_), (93.98, 0.0024 * k_), (95.3, 0.004 * k_)]
        e.mueve(o, loc=[(t, tuple(Q + Vector((0, d, 0)))) for t, d in V])
    mes = caja((0.9, 0.4, 0.02), tuple(Q - Vector((0, 0, 0.0108))), mat('Fondo', (0.006, 0.004, 0.003), 0.9), 0)
    mh = mat_hebra((0.9, 0.58, 0.22), 0.35, 0.0022, 0.02)
    NP = 17
    xs = [-0.036 + 0.0045 * i for i in range(NP)]
    tt = [91.98 + (93.1 - 91.98) * (i / (NP - 2)) ** 1.15 for i in range(NP - 1)] + [93.98]

    def punt(x):
        cv = bpy.data.curves.new('Punt', 'CURVE')
        cv.dimensions = '3D'
        cv.bevel_depth = 0.00042
        cv.bevel_resolution = 4
        cv.materials.append(mh)
        sp = cv.splines.new('POLY')
        W = [(-0.0017, -0.001), (-0.0016, 0.0011), (-0.001, 0.0021), (0, 0.0024), (0.001, 0.0021), (0.0016, 0.0011), (0.0017, -0.001)]
        W = [(np.interp(u, range(7), [w[0] for w in W]), np.interp(u, range(7), [w[1] for w in W])) for u in np.linspace(0, 6, 25)]
        sp.points.add(24)
        [setattr(q, 'co', (0.0008 * (j / 24 - 0.5), w[0] * 1.6, w[1] + 0.0011, 1)) for j, (q, w) in enumerate(zip(sp.points, W))]
        o = bpy.data.objects.new('Punt', cv)
        s.collection.objects.link(o)
        return o
    ho = mat('Hoyo', (0.002, 0.002, 0.002), 1)
    for x, t in zip(xs, tt):
        o = punt(x)
        p = Q + Vector((x, 0, 0))
        u = 0.34 if t == 93.98 else 0.1
        an = [] if t != 93.98 else [(93.52, tuple(p), 's'), (93.8, tuple(p + Vector((0.0002, 0, 0.0007))), 's')]
        e.mueve(o, loc=[(77.85, tuple(p))] + an + [(t - 0.02, tuple(p + (Vector((0.0002, 0, 0.0007)) if an else Vector()))), (t + u * 0.4, tuple(p + Vector((-0.002, 0.0, 0.0025))), 'f'), (t + u, tuple(p + Vector((-0.05, 0.004, 0.012))), 'i')], rot=[(77.85, (0, 0, 0)), (t, (0, 0, 0)), (t + u, (20, -30, 70), 'e')])
        visible(o, [(1, F(t + u + 0.02))])
        for k_ in (1, -1):
            h_ = torno([(0, 0.0), (0.0006, 0.0), (0.0007, -0.0003)], ho, 14, 'Hoyo')
            h_.location = Q + Vector((x, k_ * 0.0028, 0.00235))

    def cab(f):
        x = float(np.interp(f, [F(t) for t in tt], xs))
        return tuple(Q + Vector((x - 0.001, 0.0004, 0.0036))) if f < F(94.02) else tuple(Q + Vector((0.035 - (f - F(94.02)) * 0.011, 0.002, 0.004 + (f - F(94.02)) * 0.0012)))
    li = e.soga(cab, lambda f: tuple(Q + Vector((-0.16 - max(0, f - F(94.02)) * 0.011, 0.016, 0.034))), lambda f: (Vector(cab(f)) - Q - Vector((-0.16 - max(0, f - F(94.02)) * 0.011, 0.016, 0.034))).length * 1.012, k=22, radio=0.00042, piso=-1, nombre='Suelto')
    ke = luz('AREA', tuple(Q + Vector((-0.16, 0.2, 0.11))), 0, tuple(Q), 0.07, (0.62, 0.76, 1))
    k2 = luz('AREA', tuple(Q + Vector((0.2, -0.02, 0.05))), 0, tuple(Q), 0.05, (1, 0.62, 0.28))
    for L_, w in ((ke, 5.5), (k2, 1.1)):
        L_.visible_camera = False
        e.valor(L_.data, 'energy', [(77.85, 0), (90.5, 0), (90.52, w, 'h'), (94.2, w), (95.3, w * 0.55)])
    pd = polvo(500, tuple(Q + Vector((0.01, 0, 0.016))), (0.12, 0.06, 0.03), 0.0001, (0.004, 0.002, 0.01), color=(1, 0.62, 0.25), fuerza=9)
    visible(pd, [(F(93.98), n)])
    visible(e.nada, [(F(82.95), F(86.62) - 1)])
    visible(heb, [(F(82.95), F(86.62) - 1)])
    e.camara([(77.85, dict(con=[(hk[0], hk[1], 0)], l=(-0.1, -0.62, 0.14), m=(-0.16, 0.0, 0.13), l2=(-0.12, -0.52, 0.14), lente=33, f=3.0, foco=(-0.2, -0.02, 0.14))), (79.86, dict(con=[(hk[0], hk[1], 0), (0.44, -0.06, 0.05)], abre=1.6, l=(0.1, -0.66, 0.12), m=(-0.02, 0.0, 0.14), l2=(0.06, -0.6, 0.13), lente=33, f=3.2, foco=(-0.24, -0.03, 0.15))), (82.95, dict(ve=(), l=tuple(G0 + Vector((0.035, -0.135, 0.03))), m=tuple(G0 + Vector((0.004, 0, 0.01))), l2=tuple(G0 + Vector((-0.06, -0.108, 0.036))), m2=tuple(G0 + Vector((0.0, 0, 0.006))), lente=38, f=5.0, foco=tuple(G0 + Vector((0, -0.045, 0.01))))), (86.62, dict(ve=(), l=(-0.045, -0.24, 0.64), m=(-0.045, -0.005, 0), l2=(-0.045, -0.2, 0.58), lente=34, f=4.5, foco=(-0.07, 0, 0))), (88.98, dict(ve=(), l=(-0.16, -0.46, 0.26), m=(-0.16, 0.1, 0.0), l2=(-0.16, -0.36, 0.22), lente=33, f=4.0, foco=(-0.15, 0.08, 0))), (90.52, dict(ve=(), l=tuple(Q + Vector((-0.052, -0.04, 0.024))), m=tuple(Q + Vector((-0.014, 0.0, 0.001))), l2=tuple(Q + Vector((0.004, -0.046, 0.024))), m2=tuple(Q + Vector((0.034, 0.0, 0.002))), lente=36, f=11, foco=tuple(Q + Vector((-0.022, 0, 0.002))), foco2=tuple(Q + Vector((0.036, 0, 0.002)))))])

from sabios import *
from cinta import *
from carta import carta
from guante import _pc2
AJUSTES = dict(muestras=26)
SONIDOS = [(331.44, 'foco', 0.4), (332.4, 'metro_metal', 0.4), (333.34, 'metro_metal', 0.4), (334.02, 'lapiz_marca', 0.4), (334.9, 'lapiz_marca', 0.4), (336.22, 'aguja_brilla', 0.4, 'D5'), (339.0, 'dias_pasan', 0.45), (340.0, 'papel_abre', 0.4), (342.14, 'papel_dobla', 0.55), (342.56, 'papel_dobla', 0.5)]

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.42)
    F = e.f
    c = Cinta(e, [(0.46, 0.44, 0.15), (0.36, 0.36, 0.135), (0.28, 0.28, 0.075), (0.22, 0.19, 0.01), (0.19, 0.09, 0.0016), (0.13, -0.05, 0.0016), (0.02, -0.145, 0.0016), (-0.16, -0.175, 0.0016), (-0.42, -0.165, 0.0016), (-0.75, -0.16, 0.0016)], hecho=0.13)
    ag, K = c.aguja(330.9, 343.2)
    OA = Vector((0.62, 0.52, 0.62))
    h = hilo(e, lambda f: [tuple(p) for p in cuelga(K[f - 1][1], OA, (OA - K[f - 1][1]).length * 1.03, 16)], 0.0007, brillo=1.4)
    br = bronce(0.24, (0.78, 0.54, 0.22))
    pA, nA = c.en(0.115, 0)
    ar = torno([(0.05, -0.004), (0.0535, -0.004), (0.0535, 0.004), (0.05, 0.004), (0.05, -0.004)], pbr('wood_table_worn', '2k', 4, 1, tinte=(0.9, 0.62, 0.38)), 72, 'Bastidor')
    ar.location = pA
    ar.rotation_mode = 'QUATERNION'
    ar.rotation_quaternion = nA.to_track_quat('Z', 'Y')
    pie = torno([(0, 0), (0.04, 0), (0.04, 0.006), (0.006, 0.012), (0.005, 0.02), (0.005, max(0.03, pA.z - 0.012)), (0, max(0.03, pA.z - 0.012))], br, 48, 'Pie')
    pie.location = (pA.x, pA.y, 0)
    B_ = blanco(e, loc=(-0.1, 0.02, 0.0), semilla=151)
    B_.K['gira'] = [(1, 10.0, 's')]
    W = lambda s_, w=0.0: c.en(s_, w)[0]
    s1 = 0.62
    x1 = W(s1)
    B_.p(331.0, 'relajada', dobla=26, ant=1)
    B_.p(331.5, 'abierta', dobla=4, z=0.02, ant=4)
    B_.p(331.95, 'pinza', dobla=22, gira=-10, ant=5)

    def mide(t, ds, **k):
        p = W(s1 + ds)
        B_.p(t, 'pinza', x=p.x + MX, y=p.y + MY, ant=4, dur=1, **k)
    B_.a(332.26, 'pinza', x=x1.x - 0.159, y=x1.y + 0.045, z=0.052, gira=-84, vuelca=-66, dobla=20, ant=1, dur=0)
    B_.p(332.42, 'pinza', z=0.042, y=x1.y + 0.012, ant=3, dur=0)
    B_.p(332.84, 'pinza', x=x1.x - 0.139, z=0.063, ant=3, dur=0)
    B_.p(333.0, 'pinza', z=0.043, ant=2, dur=0)
    B_.p(333.22, 'pinza', x=x1.x - 0.119, z=0.063, ant=2, dur=0)
    B_.p(333.36, 'pinza', z=0.043, ant=2, dur=0)
    B_.a(333.8, 'pinza', z=0.085, rueda=6)
    O_ = Vector((-0.063, 0.046, -0.01))
    T = lambda t, p, z=0.0, **k: B_.a(t, 'senala', x=p.x + O_.x, y=p.y + O_.y, z=p.z + O_.z + z, gira=-86, vuelca=-128, dobla=8, rueda=0, **{**dict(ant=2, dur=0), **k})
    q = [W(s1 - 0.012 + i * 0.0125, 0.004) for i in range(4)]
    T(334.14, q[0], 0.03, ant=1)
    T(334.27, q[0])
    T(334.5, q[1], 0.022)
    T(334.6, q[1])
    T(334.76, q[2], 0.024)
    T(334.88, q[2])
    T(335.3, q[3], 0.022)
    T(335.56, q[3])
    T(335.9, q[3], 0.03)
    B_.a(336.1, 'relajada', x=-0.115, y=-0.1, z=0.0, gira=60, vuelca=0, dobla=22, rueda=0, ant=1, dur=0)
    B_.p(336.26, 'abierta', gira=112, dobla=26, z=0.015, ant=4, dur=1)
    B_.p(336.7, 'abierta', gira=-34, dobla=24, rueda=-6, ant=5, dur=1)
    B_.p(337.06, 'susto', gira=6, dobla=-16, z=0.045, rueda=0, ant=3, dur=2)
    B_.p(337.5, 'abierta', gira=-8, dobla=10, rueda=12, z=0.005, ant=4, dur=1)
    B_.a(337.9, 'triste', dobla=30, rueda=0, z=0.0)
    B_.a(338.3, 'relajada', dobla=26)
    for i in range(8):
        t = 338.36 + i * 0.155
        B_.a(t, ('pinza', 'senala', 'relajada', 'pinza')[i % 4], x=-0.15 + 0.05 * math.sin(i * 2.3), y=0.0, z=0.0, gira=10 + 34 * math.sin(i * 1.9), vuelca=0, dobla=18 + 14 * math.sin(i * 2.7), rueda=0, ant=2, dur=0)
    CA = Vector((0.03, -0.17, 0.0022))
    L_ = lambda u, v: CA + Vector(((u - 0.5) * 0.148, (v - 0.5) * 0.21, 0.003))
    T(339.6, L_(0.14, 0.8), 0.02, ant=1)
    T(339.82, L_(0.14, 0.8))
    T(340.2, L_(0.8, 0.8))
    T(340.4, L_(0.12, 0.56), 0.012)
    T(340.8, L_(0.78, 0.56))
    T(341.0, L_(0.12, 0.27), 0.012)
    T(341.3, L_(0.6, 0.24))
    T(341.46, L_(0.4, 0.13), 0.01)
    T(341.58, L_(0.45, 0.12))
    T(341.84, L_(0.66, 0.12))
    T(341.98, L_(0.5, 0.03), 0.02)
    B_.a(342.32, 'plana', x=CA.x - 0.11, y=CA.y + 0.055, z=0.0, vuelca=-104, dobla=4, ant=2, dur=0)
    B_.a(342.52, 'plana', y=CA.y + 0.12, z=0.0, ant=2, dur=0)
    B_.a(342.84, 'plana', y=CA.y + 0.015, z=-0.02, ant=2, dur=0)
    B_.a(343.2, 'plana', z=-0.03)
    B_.hornea()
    T_C = (F(332.26), F(334.14) - 1)
    C = calibre(e, B_, baja=(0.006, -0.03, -0.1))
    [visible(q, [(1, T_C[1])]) for q in C.children]
    ti = mat('Tiza', (0.7, 0.68, 0.62), 0.9)
    for i in range(26):
        s_ = s1 - 0.115 + i * 0.0085
        p, nn = c.en(s_, -0.0285 if True else 0)
        q = caja((0.0009, 0.006 if i % 5 else 0.0095, 0.0002), (0, 0, 0), ti, 0)
        q.location = p + nn * 0.0003
        t_ = W(s_ + 0.003) - W(s_ - 0.003)
        q.rotation_euler.z = math.atan2(t_.y, t_.x)
        t1 = {13: 334.27, 14: 334.27, 15: 334.6, 16: 334.88, 17: 334.88, 18: 335.2, 19: 335.56, 20: 335.56}.get(i, None)
        t1 = t1 or (0 if i < 13 else 336.0)
        visible(q, [(F(t1) if t1 else 1, F(339.52) - 1)])
    ca = carta((0, 0, 0), 0, 0.5, 0.004)
    V0 = np.array([v.co[:] for v in ca.data.vertices])
    VV = np.repeat(V0[None], n, 0)
    for f in range(1, n + 1):
        V = V0.copy()
        for si, ks in ((-1, [(339, 0), (342.04, 0), (342.3, 176, 's'), (343.3, 176)]), (1, [(339, 0), (342.52, 0), (342.82, 172, 's'), (343.3, 170)])):
            a = math.radians(e.curva(ks, f))
            m = si * V0[:, 1] > 0.035
            re = si * V0[m, 1] - 0.035
            ex = 0.001 if si < 0 else 0.0022
            V[m, 1] = si * (0.035 + re * math.cos(a))
            V[m, 2] = V0[m, 2] * math.cos(a) + re * math.sin(a) + ex * math.sin(a / 2) * 2
        VV[f - 1] = V
    d = os.path.join(RAIZ, 'salida', 'sim')
    os.makedirs(d, exist_ok=True)
    ruta = f'{d}/carta_S28.pc2'
    _pc2(ruta, VV.astype('f4'))
    mo = ca.modifiers.new('Cache', 'MESH_CACHE')
    mo.cache_format = 'PC2'
    mo.filepath = ruta
    mo.frame_start = 1
    so = ca.modifiers.new('G', 'SOLIDIFY')
    so.thickness = 0.0002
    ca.location = CA
    visible(ca, [(F(339.52), n)])
    fa, fl, Lf = lampara((-0.36, 0.05, 0), 0.62, 6, rot=0.6, semilla=4)
    Lf.data.shadow_soft_size = 0.02
    kl = luz('SPOT', (-0.36, -0.3, 0.6), 0, (-0.04, -0.14, 0.02), 0.04, (1, 0.83, 0.58), angulo=math.radians(50), mezcla=0.7)
    kl.visible_camera = False
    e.valor(kl.data, 'energy', [(330.8, 0.3), (331.42, 0.3), (331.5, 8, 'e'), (336.04, 8), (336.08, 2.2, 'h'), (338.3, 2.2), (338.4, 3), (339.5, 3), (339.6, 7), (341.5, 7), (343.3, 5)])
    pa = K[0][2]
    ka = luz('SPOT', tuple(pa + Vector((0.12, 0.1, 0.42))), 0, tuple(pa), 0.03, (1, 0.7, 0.34), angulo=math.radians(34), mezcla=0.7)
    ka.visible_camera = False
    e.valor(ka.data, 'energy', [(330.8, 1.0), (336.14, 1.0), (336.24, 8, 'e'), (338.3, 6), (343.3, 3)])
    D_ = [338.38, 338.78, 339.18, 339.58]
    sol = luz('SPOT', (-2.4, 3.0, 2.4), 0, (0, 0, 0.1), 0.03, (1, 0.8, 0.54), angulo=math.radians(34), mezcla=0.3)
    for f in range(1, n + 1):
        t = (f - 1) / 24 + e.ini
        u = (t - D_[0]) / 0.4 % 1 if D_[0] <= t < D_[-1] else 0
        q = max(0, math.sin(u * math.tau)) if u else 0
        sol.location = (-3.0 + 3.2 * u * 2 if u < 0.5 else -0.2, 3.0, 1.5 + 1.6 * math.sin(min(1, u * 2) * math.pi))
        dr = Vector((-0.2 + 0.5 * (u * 2 - 0.5), 0.0, 0)) - sol.location
        sol.rotation_euler = dr.to_track_quat('-Z', 'Y').to_euler()
        sol.data.energy = 5200 * q
        sol.keyframe_insert('location', frame=f)
        sol.keyframe_insert('rotation_euler', frame=f)
        sol.data.keyframe_insert('energy', frame=f)
        e.ventana.data.energy = 13 + 90 * q
        e.ventana.data.color = (0.42 + 0.5 * q, 0.6 + 0.28 * q, 1 - 0.15 * q)
        e.ventana.data.keyframe_insert('energy', frame=f)
        e.ventana.data.keyframe_insert('color', frame=f)
    di = mat('Dia', (0, 0, 0), 1, emision=(0.62, 0.8, 1), fuerza=1.6)
    ci = plano(1.4, (-1.25, 1.45, 0.87), di, 1)
    ci.rotation_euler = (math.pi / 2, 0, 0)
    ci.visible_diffuse = False
    ci.visible_shadow = False
    visible(ci, [(F(a + 0.03), F(a + 0.18)) for a in D_[:-1]])
    pm = x1
    e.camara([(330.8, dict(ve=(), l=(-0.22, -0.86, 0.3), m=(0.02, -0.02, 0.105), l2=(-0.16, -0.76, 0.28), lente=31, f=4, foco=(-0.1, -0.02, 0.1))), (332.22, dict(ve=(), l=(pm.x + 0.06, pm.y - 0.32, 0.2), m=(pm.x - 0.03, pm.y, 0.05), l2=(pm.x + 0.05, pm.y - 0.27, 0.18), lente=36, f=5, foco=(pm.x - 0.01, pm.y, 0.02))), (334.12, dict(ve=(), l=(pm.x + 0.05, pm.y - 0.2, 0.13), m=(pm.x - 0.015, pm.y, 0.018), l2=(pm.x + 0.03, pm.y - 0.17, 0.115), lente=38, f=6, foco=(pm.x - 0.01, pm.y - 0.01, 0.004))), (336.08, dict(ve=(), l=(-0.34, -0.7, 0.19), m=(0.03, 0.1, 0.14), l2=(-0.29, -0.62, 0.19), lente=34, f=10, foco=(-0.05, -0.02, 0.12))), (338.34, dict(ve=(), l=(0.1, -1.12, 0.42), m=(-0.02, 0.05, 0.11), l2=(0.06, -1.08, 0.4), lente=27, f=5.6, foco=(-0.1, 0.0, 0.1))), (339.56, dict(ve=(), l=(0.06, -0.56, 0.4), m=(-0.03, -0.17, 0.02), l2=(0.04, -0.52, 0.38), lente=34, f=5, foco=(0.0, -0.16, 0.01))), (341.4, dict(ve=(), l=(CA.x + 0.03, CA.y - 0.34, 0.27), m=(CA.x - 0.03, CA.y - 0.035, 0.02), l2=(CA.x + 0.02, CA.y - 0.36, 0.3), m2=(CA.x - 0.03, CA.y + 0.0, 0.02), lente=36, f=5, foco=(CA.x, CA.y - 0.05, 0.004)))])

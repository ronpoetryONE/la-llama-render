from amiga import *
from granos import *
AJUSTES = dict(muestras=26)
SONIDOS = [(195.7, 'arena_cae', 0.4), (199.28, 'cuero', 0.25), (200.76, 'puntada', 0.4, 'D4'), (202.14, 'placa', 0.55, 'A4'), (204.28, 'arena_salta', 0.55), (207.08, 'arena_barre', 0.5), (208.36, 'arena_barre', 0.5), (210.34, 'placa', 0.6, 'D4')]
LA, ZP = (0.27, 0.088)

def onda(p, m, n):
    c, s, pi = (np.cos, np.sin, np.pi)
    x, y = (p[:, 0] * pi, p[:, 1] * pi)
    w = c(m * x) * c(n * y) + c(n * x) * c(m * y)
    return (w, -pi * (m * s(m * x) * c(n * y) + n * s(n * x) * c(m * y)), -pi * (n * c(m * x) * s(n * y) + m * c(n * x) * s(m * y)))

def apila(x, y, paso=0.0011, alza=0.00072, tope=9, g=None):
    N = len(x)
    k = np.floor((x + 0.2) / paso).astype(int) * 2000 + np.floor((y + 0.2) / paso).astype(int)
    o = np.argsort(k, kind='stable')
    ks = k[o]
    i = np.r_[0, np.flatnonzero(np.diff(ks)) + 1]
    lo = np.diff(np.r_[i, N])
    r = np.empty(N)
    r[o] = np.arange(N) - np.repeat(i, lo)
    return np.minimum(r, tope) * alza

def granos_(e, N=62000, sem=5, boca=(0, 0, 0.262)):
    r = np.random.default_rng(sem)
    F = e.f
    R0, H0 = (0.054, 0.027)
    u = r.random(N) ** (1 / 3)
    th = r.random(N) * math.tau
    q = np.sqrt(r.random(N))
    zr = r.random(N)
    s = u
    rr = s * R0 * np.where(r.random(N) < 0.35, q, 1 - 0.0 * q) * np.where(zr < 1, np.sqrt(1 - zr * 0.999), 1)
    zz = np.maximum(0, s * H0 * (1 - rr / (s * R0 + 1e-09)))
    P0 = np.c_[rr * np.cos(th), rr * np.sin(th), zz] + r.normal(0, 0.0005, (N, 3))
    P0[:, 2] = np.abs(P0[:, 2])
    rad = np.clip(r.lognormal(np.log(0.00058), 0.2, N), 0.00034, 0.00095)
    t0, t1 = (195.62, 198.15)
    lleg = t0 + 0.18 + (t1 - t0) * s ** 3 * (1 - 0.0) + r.normal(0, 0.01, N)
    g = 9.81
    hb = boca[2] - ZP
    D = {}
    lim = LA / 2 - 0.004

    def refl(a):
        a = np.where(a > lim, 2 * lim - a, a)
        a = np.where(a < -lim, -2 * lim - a, a)
        return np.clip(a, -lim, lim)
    P1 = P0.copy()
    an = r.random(N) * math.tau
    dd = np.abs(r.normal(0, 0.02, N)) * (0.35 + zz / H0)
    P1[:, 0] = refl(P0[:, 0] * 1.18 + dd * np.cos(an))
    P1[:, 1] = refl(P0[:, 1] * 1.18 + dd * np.sin(an))
    P1[:, 2] = apila(P1[:, 0], P1[:, 1], 0.0016, 0.0008, 12)
    P2 = P1.copy()
    P2[:, 0] = refl(P1[:, 0] * 0.75 + 0.055 + r.gamma(1.2, 0.02, N) * np.where(r.random(N) < 0.8, 1, -3.2))
    P2[:, 1] = refl(P1[:, 1] * 1.7 + r.normal(0, 0.016, N))
    P2[:, 2] = apila(P2[:, 0], P2[:, 1])
    P3 = P2.copy()
    mz = r.random(N) < 0.9
    P3[:, 0] = refl(np.where(mz, r.uniform(-lim, lim, N), P2[:, 0]))
    P3[:, 1] = refl(np.where(mz, r.uniform(-lim, lim, N) * 0.98, P2[:, 1]) + r.normal(0, 0.01, N))
    n1 = np.array([noise.noise(Vector((a * 22, b * 22, 3))) for a, b in P3[:, :2]])
    P3[:, 0] = refl(P3[:, 0] + n1 * 0.03)
    P3[:, 2] = apila(P3[:, 0], P3[:, 1])
    vj = r.random(N)
    hz = (0.0015 + 0.055 * vj ** 3.2) * (0.45 + 0.55 * np.minimum(1, (zz + 0.004) / 0.02))
    v1 = r.random(N)
    v2 = r.random(N)

    def arco(a, b, t, tt, dur, alto):
        k = np.clip((t - tt) / dur, 0, 1)
        return (a + (b - a) * k[:, None] * np.array([1, 1, 0]) + np.c_[np.zeros(N), np.zeros(N), a[:, 2] + (b[:, 2] - a[:, 2]) * k - a[:, 2] + 4 * k * (1 - k) * alto], k)
    TO = 210.04
    p = (P3[:, :2] / LA + 0.5).copy()
    ag = r.random(N) ** 1.2 * 0.9 + 0.45
    anc = np.abs(r.normal(0, 0.006, N)) * (0.5 + 1.1 * r.random(N) ** 2)
    C = {}
    for f in range(F(TO), e.n + 1):
        t = (f - 1) / 24 + e.ini
        fu = suave(min(1, (t - TO) / 0.16)) * (1 - 0.75 * suave(max(0, min(1, (t - 210.95) / 0.35))))
        w = 0
        for _ in range(9):
            w, gx, gy = onda(p, 4, 8)
            G = np.hypot(gx, gy) + 1.2
            d = np.abs(w) / G - anc
            ps = np.clip(d * 0.075 * ag, -0.004, 0.0085) * fu
            sg = np.sign(w)
            p[:, 0] -= sg * gx / G * ps
            p[:, 1] -= sg * gy / G * ps
            p += r.normal(0, 1, (N, 2)) * (0.0001 + 0.002 * np.minimum(1, np.abs(w) * 0.9))[:, None] * fu
            p = np.where(p < 0.012, 0.024 - p, p)
            p = np.where(p > 0.988, 1.976 - p, p)
        sa = np.abs(np.sin(f * 1.9 * (0.75 + 0.9 * v1) + v2 * 6.28)) ** 1.5 * np.minimum(1, np.abs(w) * 0.8) * fu * 0.012
        x, y = ((p[:, 0] - 0.5) * LA, (p[:, 1] - 0.5) * LA)
        C[f] = np.c_[x, y, apila(x, y, 0.0011, 0.0006, 7) + sa]

    def pos(f):
        t = (f - 1) / 24 + e.ini
        if t < t1 + 1.2:
            tc = t - lleg
            X = P0.copy()
            k = np.clip(tc / 0.3, 0, 1)
            cima = np.c_[np.zeros(N), np.zeros(N), H0 * s * 0.98]
            k_ = (1 - (1 - k) ** 2)[:, None]
            X = cima * (1 - k_) + P0 * k_
            a = tc < 0
            ca = math.sqrt(2 * hb / g)
            tv = tc + ca
            h = np.where(tv > 0, hb - 0.5 * g * np.maximum(tv, 0) ** 2, hb + 0.012)
            jit = 0.0016 * (1 + 1.2 * np.clip(tv / ca, 0, 1))
            X[a] = np.c_[boca[0] * 0 + np.cos(th) * jit * q, np.sin(th) * jit * q, np.maximum(h, H0 * s)][a]
            ra = np.where(a & (tv <= 0), 0, rad)
            X[:, 2] += rad + ZP
            return (X, ra)
        if t < 207.0:
            X, k = arco(P0, P1, t, 204.27 + 0.02 * v1, 0.2 + 0.17 * vj, hz)
        elif t < 208.28:
            tm = 207.02 + np.clip((P1[:, 0] + 0.12) / 0.24, 0, 1) * 0.17
            X, k = arco(P1, P2, t, tm, 0.14 + 0.2 * v1, 0.002 + 0.03 * v2 ** 3)
        elif t < TO:
            tm = 208.3 + np.clip((0.13 - P2[:, 0]) / 0.26, 0, 1) * 0.19
            X, k = arco(P2, P3, t, tm, 0.14 + 0.22 * v2, 0.002 + 0.03 * v1 ** 3)
        else:
            X = C[max(F(TO), min(e.n, f))].copy()
        X[:, 2] += rad + ZP
        return (X, rad)
    a = nube('Arena', rad, mat_arena('Arena', ((0.4, 0.24, 0.1), (0.62, 0.42, 0.2), (0.74, 0.55, 0.3), (0.84, 0.7, 0.46))), pos)
    tono(a, r.random(N))
    return (a, pos)

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.55)
    F = e.f
    os_ = mat('BronceOscuro', (0.02, 0.016, 0.013), 0.34, 0.9)
    R = Red(os_.node_tree)
    b = os_.node_tree.nodes['Principled BSDF']
    tc = R.nodo('ShaderNodeTexCoord')
    R.une(R.rango(R.ruido(tc.outputs['Object'], 34, 6), 0.3, 0.7, 0.26, 0.46), b.inputs['Roughness'])
    br = bronce(0.22, (0.78, 0.54, 0.22))
    M = bpy.data.objects.new('Placa', None)
    s.collection.objects.link(M)
    M.location = (0, 0, ZP)
    pi = [caja((LA, LA, 0.003), (0, 0, -0.0016), os_, 0.0007)]
    for a_, b_ in ((LA + 0.003, 0.0026), (0.0026, LA + 0.003)):
        for q in (-1, 1):
            pi.append(caja((a_, b_, 0.0042), (0, q * LA / 2, -0.0018) if a_ > b_ else (q * LA / 2, 0, -0.0018), br, 0.0008))
    pi.append(torno([(0, 0.0004), (0.0052, 0.0004), (0.0052, 0.0022), (0.003, 0.003), (0, 0.0032)], br, 28))
    [setattr(o, 'parent', M) for o in pi]
    co = torno([(0, 0), (0.052, 0), (0.054, 0.004), (0.05, 0.01), (0.026, 0.014), (0.013, 0.022), (0.01, 0.034), (0.0095, 0.06), (0.013, 0.068), (0.016, 0.074), (0.018, ZP - 0.0036), (0, ZP - 0.0036)], br, 72, 'Columna')
    nudo(e, (0, -0.0525, 0.0065), 0.0042, (90, 0, 0), 0.6)
    for f in range(1, n + 1):
        t = (f - 1) / 24 + e.ini
        z = sum((am * math.exp(-max(0, t - t0) * de) * math.sin((t - t0) * 150) for t0, am, de in ((202.14, 0.0007, 5), (204.24, 0.0011, 6), (210.06, 0.0006, 0.9)) if t >= t0))
        M.location.z = ZP + z
        M.keyframe_insert('location', frame=f)
    e._lin(M)
    ar, pos = granos_(e)
    g = e.guante(loc=(-0.27, 0.02, 0.02), semilla=81)
    g.parche()
    a = amiga(e, loc=(0.29, 0.03, 0.16), semilla=82)
    g.K['gira'] = [(1, -58.0, 's')]
    a.K['gira'] = [(1, 84.0, 's')]
    a.K['vuelca'] = [(1, -62.0, 's')]
    a.K['dedos'] = [(1, 52.0, 's')]
    a.K['pulgar'] = [(1, 40.0, 's')]
    a.K['x'] = [(1, 0.118, 's')]
    a.K['y'] = [(1, -0.04, 's')]
    a.K['z'] = [(1, 0.203, 's')]
    a.a(195.75, 'toma', rueda=0, dobla=6, ant=4, dur=0, dedos=52, pulgar=40, vida=0.4)
    a.a(198.2, 'toma', dobla=4, dedos=52, pulgar=40, ant=20, dur=0)
    a.p(198.66, 'relajada', x=0.3, y=0.03, z=0.03, vuelca=0, gira=60, ant=6, dur=4, vida=1)
    g.p(195.72, 'susto', dobla=14, ant=2, gira=-52)
    g.a(196.3, 'relajada', dobla=26, rueda=8)
    g.p(196.92, dobla=16, rueda=-6)
    g.p(197.54, 'abierta', dobla=8, ant=4)
    g.a(198.3, 'relajada', dobla=16)
    g.p(199.32, 'dos', dobla=0, z=0.035, gira=-36, ant=5, brillo=1.2)
    g.a(199.75, 'dos', rueda=8)
    a.p(199.4, 'abierta', rueda=8, ant=3)
    a.a(199.9, 'relajada')
    g.p(200.78, 'uno', dobla=-2, z=0.045, gira=-28, rueda=0, ant=4, brillo=1.5)
    g.a(201.5, 'uno', rueda=-6, gira=-60)
    g.a(201.95, 'senala', x=-0.285, y=-0.03, z=0.0, vuelca=-58, gira=-86, dobla=14, rueda=0, ant=1, dur=0)
    g.p(202.16, 'senala', x=-0.257, z=-0.038, ant=3, dur=0)
    g.p(202.4, 'senala', z=-0.005, x=-0.275, ant=1, dur=4)
    g.a(203.3, 'senala', dobla=20, z=0.008, vuelca=-50)
    g.p(204.12, 'senala', z=0.02, ant=4, dur=0)
    g.p(204.28, 'senala', z=-0.038, x=-0.255, vuelca=-58, dobla=14, ant=3, dur=0)
    g.p(204.46, 'susto', z=0.055, x=-0.34, vuelca=-10, gira=-60, dobla=-10, ant=1, dur=4)
    a.p(204.34, 'susto', ant=1)
    g.a(205.1, 'relajada', dobla=10, z=0.03)
    a.a(205.2, 'relajada', dobla=12)
    g.p(205.72, 'relajada', gira=-50, rueda=8)
    g.a(206.4, 'plana', x=-0.3, y=-0.01, z=0.045, vuelca=-40, gira=-88, dobla=0, rueda=0, ant=10, dur=0)
    g.a(206.94, 'plana', x=-0.34, z=0.03, vuelca=-74, tuerce=0, ant=8, dur=0)
    g.p(207.18, 'plana', x=-0.1, z=0.018, vuelca=-80, ant=4, dur=1)
    g.a(207.8, 'plana', x=-0.1, z=0.05, dobla=-10, ant=3, dur=4)
    g.a(208.24, 'plana', x=-0.085, z=0.022, dobla=0, ant=5, dur=0)
    g.p(208.46, 'plana', x=-0.36, z=0.022, vuelca=-76, ant=4, dur=1)
    g.p(208.8, 'susto', x=-0.33, z=0.03, vuelca=0, gira=-56, dobla=-8, ant=2, dur=4)
    g.a(209.3, 'relajada', dobla=20)
    a.p(208.42, 'susto', dobla=-10, ant=2)
    a.a(209.1, 'relajada', dobla=16)
    g.a(209.86, 'senala', x=-0.285, y=-0.03, z=0.002, vuelca=-54, gira=-86, dobla=14, ant=7, dur=0)
    g.p(210.06, 'senala', x=-0.257, z=-0.038, vuelca=-58, ant=3, dur=0, brillo=1.8)
    g.a(211.3, 'senala', ant=4, dur=0, vida=0.3)
    g.hornea()
    a.hornea()
    estela(e, g, ritmo=0.9)
    ja = torno([(0.0, 0.0), (0.017, 0.0), (0.0215, 0.004), (0.0225, 0.016), (0.0205, 0.034), (0.0215, 0.042), (0.0195, 0.0425), (0.0187, 0.034), (0.0205, 0.016), (0.0195, 0.005), (0, 0.003)], br, 48, 'Jarro')

    def jarro(f):
        t = (f - 1) / 24 + e.ini
        k = e.curva([(195.25, 118), (195.6, 122), (198.1, 150), (198.22, 60), (199, 20)], f)
        y_ = Vector(a.yema(f)).lerp(Vector(a.yema(f, 'pulgar')), 0.5)
        return (tuple(Vector((0.03, 0.0, 0.272)).lerp(y_, e.curva([(195.25, 0), (198.2, 0), (198.45, 1), (199, 1)], f))), (0, -k, 0))
    en_mano(e, ja, jarro, 195, 300, (0, 0, 0), (0, 0, 0))
    visible(ja, [(1, F(198.86) - 1)])
    lu = luz('POINT', (0, 0, 0), 0, tam=0.004, color=(1, 0.58, 0.24))
    lu.visible_glossy = True
    pu = torno([(0, -0.0017), (0.0012, -0.0012), (0.0017, 0), (0.0012, 0.0012), (0, 0.0017)], mat('Chispa', (1, 0.6, 0.25), 0.5, emision=(1, 0.5, 0.16), fuerza=26), 16, 'Chispa')
    for f in range(1, n + 1):
        y = Vector(g.yema(f))
        d = (y - Vector(g.mat[f]['indice2'].translation)).normalized()
        z = y + d * 0.0036
        lu.location = z
        pu.location = z
        [o.keyframe_insert('location', frame=f) for o in (lu, pu)]
    for o in (lu, pu):
        e._lin(o)
    e.valor(lu.data, 'energy', [(195.25, 0), (200.72, 0), (200.82, 1.5, 'e'), (202.1, 0.55), (202.18, 1.6, 'e'), (203.2, 0.4), (204.2, 0.5), (204.3, 1.9, 'e'), (204.9, 0.3), (205.4, 0), (209.9, 0.3), (210.08, 1.8, 'e'), (211.5, 0.9)])
    visible(pu, [(F(200.76), F(205.3)), (F(209.9), n)])
    fa, fl, Lf = lampara((0.4, 0.36, 0), 0.62, 7, rot=0.6, semilla=4)
    Lf.data.shadow_soft_size = 0.02
    ras = luz('AREA', (0.55, 0.1, 0.24), 3.2, (0, 0, ZP), 0.12, (1, 0.74, 0.44))
    ras.visible_camera = False
    ras.visible_glossy = False
    ra2 = luz('AREA', (-0.45, 0.4, 0.28), 2.2, (0, 0, ZP), 0.14, (0.52, 0.68, 1))
    ra2.visible_camera = False
    ra2.visible_glossy = False
    e.camara([(195.25, dict(ve=[g, a], l=(0.03, -0.92, 0.25), m=(0.01, 0.0, 0.165), l2=(0.02, -0.84, 0.24), lente=34, f=4, foco=(0.0, 0.0, 0.12), margen=(0.94, 0.92))), (197.42, dict(ve=(), l=(-0.12, -0.24, 0.165), m=(0.0, 0.0, 0.115), l2=(-0.09, -0.21, 0.15), lente=45, f=5, foco=(0.0, 0.0, 0.108))), (198.9, dict(ve=[g], l=(-0.1, -0.8, 0.2), m=(-0.1, 0.0, 0.165), l2=(-0.13, -0.7, 0.19), lente=36, f=3.4, foco=(-0.22, 0.0, 0.18), margen=(0.94, 0.92))), (201.92, dict(ve=(), l=(-0.18, -0.36, 0.17), m=(-0.07, -0.01, 0.1), l2=(-0.165, -0.33, 0.16), lente=36, f=5, foco=(-0.12, -0.03, 0.095))), (203.2, dict(ve=(), l=(0.07, -0.155, 0.118), m=(0.0, 0.0, 0.102), l2=(0.06, -0.15, 0.116), lente=44, f=6, foco=(0.0, -0.03, 0.098))), (205.02, dict(ve=[g, a], l=(-0.02, -0.86, 0.33), m=(-0.02, 0.0, 0.125), l2=(-0.02, -0.78, 0.34), lente=35, f=4.5, foco=(-0.02, -0.02, 0.12), margen=(0.94, 0.92), golpes=[(207.1, 0.002), (208.4, 0.002)])), (209.62, dict(ve=(), l=(-0.02, -0.3, 0.86), m=(-0.03, -0.004, ZP), l2=(-0.012, -0.14, 0.86), m2=(-0.014, -0.0, ZP), lente=39, f=8, foco=(0.0, 0.0, ZP)))])

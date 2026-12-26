from cosas import *
AJUSTES = dict(muestras=24)
SONIDOS = [(102.56, 'aguja_roce', 0.45, 'A4'), (104.88, 'hilo_ovillo_reves', 0.5), (107.46, 'cuerdas_suben', 0.35), (108.92, 'acorde_puerta', 0.5), (109.9, 'puntada', 0.6, 'D5'), (111.02, 'cuero', 0.45), (112.3, 'orden', 0.7, 'D3'), (112.88, 'cuero_mesa', 0.55)]

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.55)
    F = e.f
    O = Vector((0.34, 0.02, 0.045))
    X0 = 60.0
    P = subida(e, tuple(O + Vector((0.03, 0.035, -0.0435))))
    hv, pt = hilo_vivo(e, P, 0.001, 0.25, [(103.45, 0.6, 104.75, 0)], 0.02, 8)
    ag = aguja(0.15, 0.0021, mat('AceroCal', (0.95, 0.86, 0.72), 0.27, 1, emision=(1, 0.62, 0.28), fuerza=0.1))
    ag.rotation_mode = 'QUATERNION'
    ys = np.array([q[1] for q in P])
    inv = lambda y: float(np.interp(y, ys, np.linspace(0, 1, len(P))))
    K = [(102.3, 4.25), (102.5, 4.25), (102.62, 4.03, 'f'), (103.2, 3.88, 'l'), (103.45, 3.28, 'e'), (104.75, 0.06, 'l')]
    Lz = luz('POINT', (0, 0, 0), 0, tam=0.02, color=(1, 0.62, 0.28))
    Lz.visible_camera = False
    C = Vector((0.1, -0.06, 0.2))
    for f in range(1, n + 1):
        t = e.ini + (f - 1) / 24
        u = inv(e.curva(K, f))
        p = pt(max(0, u))
        d = pt(min(1, max(0, u) + 0.02)) - pt(max(0, u - 0.02))
        a = p + Vector((0.004, 0, 0.013))
        q = Vector((0, 0, 1)).rotation_difference(d.normalized() if d.length > 1e-06 else Vector((0, 1, 0)))
        if t > 104.6:
            v = suave((t - 104.6) / 0.45)
            v2 = suave((t - 105.0) / 1.6)
            r = 0.075
            w = (t - 104.88) * 5.2
            a2 = O + Vector((r * math.cos(w), r * math.sin(w), 0.02 + 0.05 * v2))
            a = a.lerp(a2, v).lerp(C + Vector((0, 0, 0.105 + 0.004 * math.sin(t * 2.1))), suave((t - 106.4) / 0.9))
            q = q.slerp(Quaternion((0, 0, 1), w + 1.57) @ Quaternion((0, 1, 0), math.radians(38)), v).slerp(Quaternion((0, 0, 1), t * 0.9) @ Quaternion((1, 0, 0), math.radians(180 + 5 * math.sin(t * 1.7))), suave((t - 106.4) / 0.9))
        ag.location = a
        ag.rotation_quaternion = q
        ag.keyframe_insert('location', frame=f)
        ag.keyframe_insert('rotation_quaternion', frame=f)
        Lz.location = a + Vector((-0.05, -0.09, 0.05))
        Lz.data.energy = (1.0 if t < 104.8 else 0.5) if 102.5 < t < 109.6 else 0
        Lz.keyframe_insert('location', frame=f)
        Lz.data.keyframe_insert('energy', frame=f)
    e._lin(ag)
    e._lin(Lz)
    visible(ag, [(F(102.52), F(109.62) - 1)])
    ov, cu = ovillo(0.045, 0.0011, 190, (0.62, 0.52, 0.38), 0.0, loc=tuple(O))
    for f in range(1, n + 1):
        t = e.ini + (f - 1) / 24
        k = max(0, t - 104.88)
        ov.rotation_euler = (0.4, 0.2, 1.0 - (9.0 * k - 1.1 * k * k if k < 4.0 else 18.4))
        z = 1 - 0.72 * suave(k / 2.6)
        ov.scale = (z,) * 3
        ov.location = O + Vector((0, 0, -(1 - z) * 0.045))
        [ov.keyframe_insert(c, frame=f) for c in ('rotation_euler', 'scale', 'location')]
    e._lin(ov)
    N = 9
    pts = 110
    T = np.zeros((n, N, pts, 3))
    rn = np.random.default_rng(5)
    ej = [(rn.uniform(-0.5, 0.5), rn.uniform(-0.5, 0.5), rn.uniform(0, 6.28)) for _ in range(N)]
    for f in range(n):
        t = e.ini + f / 24
        k = t - 104.88
        for i in range(N):
            a = max(0, min(1, (k - 0.09 * i) / 1.5))
            a = 1 - (1 - a) ** 2.2
            r = 0.044 + (0.055 + 0.02 * i) * a
            w = np.linspace(0, math.tau * 0.985, pts) + ej[i][2] - k * (3.2 - 0.22 * i)
            tx, ty = (ej[i][0] * a, ej[i][1] * a)
            B = np.stack([r * np.cos(w), r * np.sin(w), r * (tx * np.cos(w) + ty * np.sin(w)) + 0.004 * a * np.sin(w * 5 + k * 4 + i)], 1)
            c = np.array(O) * (1 - a) + np.array(C + Vector((0, 0.02, 0.0))) * a if k > 1.5 else np.array(O) + np.array((0, 0, 0.1 * a))
            g = suave((k - 1.5) / 0.9)
            c = np.array(O) + np.array((0, 0, 0.1 * a))
            c = c * (1 - g) + np.array(C + Vector((0, 0.0, 0.03))) * g
            h = suave((k - 1.62) / 0.95)
            an = math.pi * i / N + k * 0.35 + 0.95 * max(0, k - 2.5) + 1.5 * suave((k - 4.0) / 0.55)
            R_ = 0.118 * (1 + 0.1 * math.exp(-abs(k - 4.1) * 7))
            z = np.linspace(0, math.tau, pts) + ej[i][2]
            E_ = np.stack([R_ * np.cos(z) * math.cos(an), R_ * np.cos(z) * math.sin(an), R_ * np.sin(z)], 1)
            T[f, i] = (B + c) * (1 - h) + (E_ + np.array(C + Vector((0, 0, 0.03)))) * h
    mh = mat_hebra((0.8, 0.42, 0.12), 0.9, 0.006, 1.0)
    tb = [tubo(e, T[:, i], 0.00085, mh, 'Orbita') for i in range(N)]
    [visible(o, [(F(104.88), F(109.62) - 1)]) for o in tb]
    e.valor(e.luz_puerta.data, 'energy', [(102.3, 60), (108.8, 60), (108.94, 240, 'e'), (109.6, 210), (110.8, 120), (112.2, 120), (112.32, 210, 'e'), (114.1, 150)])
    ba = luz('SPOT', (0.45, 3.5, 2.0), 0, (0.05, -0.02, 0.1), 0.1, (1, 0.68, 0.36), angulo=math.radians(24), mezcla=0.7)
    e.valor(ba.data, 'energy', [(102.3, 0), (108.8, 0), (108.96, 420, 'e'), (110.7, 300), (110.8, 130), (112.24, 130), (112.32, 300, 'e'), (114.1, 200)])
    G = Vector((0, 60, 20))
    a2 = aguja(0.062, 0.0011)
    a2.location = G - Vector((0, 0, 0.0546))
    visible(a2, [(F(109.62), F(110.8) - 1)])
    co = lambda f: (lambda k: G + Vector((0.0006 * math.sin(k * 9) - 0.0, -0.03 * k - 0.0002 * 0, 0.0011 * math.sin(k * 5))))((F(109.92) - f) / 24 * 3.2)
    al, _ = alma(e, lambda f: tuple(co(f)), 0.27, energia=0.008, fuerza=lambda f: 1.0 + 1.6 * math.exp(-abs(f - F(109.92)) / 3) if F(109.62) <= f < F(110.8) else 0.0, cola=1.4, brillo=9)
    H = np.zeros((n, 40, 3))
    for f in range(1, n + 1):
        p = co(f)
        H[f - 1] = [tuple(p + Vector((0.0004 * math.sin(i * 0.5 + f * 0.2) * min(1, i / 8), -0.0016 * i, 0.0006 * math.sin(i * 0.33 + f * 0.13) * min(1, i / 8)))) for i in range(40)]
    hh = tubo(e, H, 0.0003, mat_hebra((0.7, 0.36, 0.1), 0.12, 0.0016, 0.06), 'Enhebra')
    visible(hh, [(F(109.62), F(110.8) - 1)])
    for w_, l_, c_ in ((0.3, (-0.13, 0.05, 0.09), (0.62, 0.76, 1)), (0.12, (0.12, 0.07, -0.02), (1, 0.66, 0.34))):
        L = luz('AREA', tuple(G + Vector(l_)), 0, tuple(G), 0.05, c_)
        L.visible_camera = False
        e.valor(L.data, 'energy', [(102.3, 0), (109.6, 0), (109.62, w_, 'h'), (110.78, w_), (110.8, 0, 'h')])
    fo = plano(3, tuple(G + Vector((0, 1.4, 0))), mat('FondoCal', (0.1, 0.05, 0.02), 1, emision=(1, 0.42, 0.14), fuerza=0.012))
    fo.rotation_euler = (math.pi / 2, 0, 0)
    visible(fo, [(F(109.62), F(110.8) - 1)])
    pa = patron((-0.02, -0.05, 0.0004), xn=0.084)
    L = moldes_guante()
    rd = random.Random(12)
    Q = Vector((-0.02, -0.05, 0))
    for i, (o, ((x, y), a)) in enumerate(zip(L, SITIOS)):
        p0 = Q + Vector((x + rd.uniform(-0.07, 0.07) - 0.05 * (i == 0), y + rd.uniform(-0.06, 0.05), 0.002 + 0.002 * i))
        r0 = a + rd.uniform(-70, 70)
        up = Q + Vector((x * 1.1 + rd.uniform(-0.05, 0.05), y * 0.8 + rd.uniform(-0.04, 0.04), 0.13 + rd.random() * 0.09))
        al_ = Q + Vector((x, y, 0.1))
        fi = Q + Vector((x, y, 0.002))
        r1 = (rd.uniform(-60, 60), rd.uniform(-60, 60), r0 + rd.uniform(-60, 60))
        r2 = tuple((v + rd.uniform(-25, 25) for v in r1))
        d = 0.03 * i
        e.mueve(o, loc=[(102.3, tuple(p0)), (111.0, tuple(p0)), (111.45 + d, tuple(up), 'f'), (112.18, tuple(up + Vector((rd.uniform(-0.015, 0.015), rd.uniform(-0.01, 0.01), 0.018)))), (112.31, tuple(al_), 'e'), (112.72, tuple(al_ + Vector((0, 0, 0.006)))), (112.88 + 0.012 * i, tuple(fi), 'i')], rot=[(102.3, (0, 0, r0)), (111.0, (0, 0, r0)), (111.5 + d, r1, 'f'), (112.18, r2), (112.31, (0, 0, a), 'e'), (114.1, (0, 0, a))])
        visible(o, [(F(110.8), n)])
    visible(pa, [(F(110.8), n)])
    polvareda(e, F(112.9), (-0.02, -0.05, 0.004), n=120, fuerza=0.3, semilla=3)
    e.camara([(102.3, dict(ve=(), mira=lambda f: pt(inv(min(4.06, e.curva(K, f)))) + Vector((0, 0, 0.01)), l=(0.25, 3.5, 1.1), m=(0.455, 3.95, 0.985), l2=(0.29, 3.36, 0.98), m2=(0.455, 3.86, 0.93), lente=48, f=4.5, foco=(0.45, 4.0, 1.02), foco2=(0.45, 3.84, 0.92))), (103.45, dict(ve=(), curva='l', mira=lambda f: pt(inv(e.curva(K, f))) + Vector((0, 0.03, 0.03)), l=(0.27, 2.55, 0.8), m=(0.455, 3.3, 0.66), l2=(0.1, -0.46, 0.15), m2=(0.33, 0.05, 0.05), lente=32, f=4.0, foco=(0.455, 3.2, 0.62), foco2=(0.33, 0.0, 0.05))), (104.8, dict(ve=(), l=(0.12, -0.42, 0.13), m=(0.31, 0.02, 0.075), l2=(0.02, -0.5, 0.16), m2=(0.2, 0.0, 0.15), lente=36, lente2=30, f=4.0, foco=(0.33, 0.0, 0.07), foco2=(0.12, -0.05, 0.18))), (107.4, dict(ve=(), l=(0.0, -0.74, 0.06), m=(0.17, 0.4, 0.3), l2=(0.02, -0.64, 0.055), m2=(0.18, 0.4, 0.335), lente=26, f=4.5, foco=(0.1, -0.06, 0.2))), (109.62, dict(ve=(), l=tuple(G + Vector((0.017, -0.034, 0.007))), m=tuple(G), l2=tuple(G + Vector((0.01, -0.032, 0.005))), lente=60, f=16, foco=tuple(G))), (110.8, dict(ve=(), l=(-0.02, -0.66, 0.3), m=(-0.02, -0.02, 0.105), l2=(-0.02, -0.34, 0.5), m2=(-0.02, -0.045, 0.0), lente=30, lente2=32, f=4.0, foco=(-0.02, -0.05, 0.1), foco2=(-0.02, -0.05, 0.01), pausa=(0.42, 0.72)))])

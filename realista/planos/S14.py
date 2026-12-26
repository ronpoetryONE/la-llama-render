from cosas import *
AJUSTES = dict(muestras=24)
SONIDOS = [(133.28, 'papel', 0.5), (134.16, 'puntada', 0.6, 'A4'), (135.56, 'madera', 0.35), (137.3, 'orden', 0.6, 'D3'), (138.44, 'paso_arriba', 0.5), (138.82, 'paso_arriba', 0.45), (140.44, 'puntada', 0.5, 'F#4'), (141.78, 'hilo_corre', 0.5)]

def nudo_bordado(e, loc, r, rot):
    N = 720
    T = np.linspace(0, math.tau, N, endpoint=False)
    P = np.stack((r * 0.42 * (np.sin(T) + 2 * np.sin(2 * T)), r * 0.42 * (np.cos(T) - 2 * np.cos(2 * T)), -r * 0.17 * np.sin(3 * T)), 1)
    d = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    a = np.cross(d, (0, 0, 1.0))
    a /= np.linalg.norm(a, axis=1)[:, None]
    b = np.cross(d, a)
    O = []
    for k in range(3):
        f = T * 46 + k * math.tau / 3
        Q = P + (a * np.cos(f)[:, None] + b * np.sin(f)[:, None]) * r * 0.052
        o = hilo(e, [tuple(v) for v in np.vstack((Q, Q[:1]))], r * 0.06, (0.86, 0.47, 0.1), 0.1, nombre='NudoBordado')
        o.location = loc
        o.rotation_euler = [math.radians(v) for v in rot]
        O.append(o)
    m = mat('OroBordado', (0.9, 0.5, 0.12), 0.3, 0.75, emision=(1, 0.45, 0.1), fuerza=0.1)
    for o in O:
        o.data.materials.clear()
        o.data.materials.append(m)
    return O

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.55, sombras=[(138.38, 139.75, 1)])
    F = e.f
    D = Vector((-0.1, -0.12, 0.215))
    pa = patron(tuple(D), (90, 0, 0), w=0.4, h=0.36, entero=True, trasluz=0.72)
    T1 = (1, F(135.5) - 1)
    br = bronce(0.25, (0.72, 0.5, 0.2))
    X = [pa]
    for x in (-0.15, 0.15):
        q = caja((0.009, 0.01, 0.026), tuple(D + Vector((x, 0, 0.183))), br, 0.002)
        X.append(q)
    X.append(hilo(e, [(D.x - 1.0, D.y, D.z + 0.225), (D.x - 0.15, D.y, D.z + 0.19), (D.x + 0.15, D.y, D.z + 0.19), (D.x + 1.0, D.y, D.z + 0.225)], 0.0008, (0.86, 0.55, 0.2), 0.12))
    fx, fy = (pa['fx'], pa['fy'])
    nu = nudo_bordado(e, (fx, fy, 0.0021), 0.0066, (0, 0, 0))
    X += nu
    [setattr(o, 'parent', pa) for o in nu]
    [visible(o, [T1]) for o in X]
    for f in range(1, n + 1):
        v = 1.6 * math.sin(f * 0.09) * math.exp(-f / 40) + 0.35 * math.sin(f * 0.05)
        pa.rotation_euler.x = math.radians(90 + v)
        pa.keyframe_insert('rotation_euler', frame=f)
    co = luz('SPOT', (-0.13, 0.95, 0.215), 0, (-0.13, -0.12, 0.215), 0.01, (1, 0.66, 0.34), angulo=math.radians(40), mezcla=0.5)
    e.valor(co.data, 'energy', [(132.9, 105), (133.26, 105), (133.34, 150, 'e'), (135.48, 135), (135.5, 0, 'h')])
    lf = luz('POINT', tuple(D + Vector((fx - 0.035, -0.04, fy + 0.03))), 0, tam=0.006, color=(1, 0.74, 0.44))
    lf.visible_camera = False
    e.valor(lf.data, 'energy', [(132.9, 0), (134.12, 0), (134.18, 0.1, 'e'), (135.48, 0.05), (135.5, 0, 'h')])
    cols = [(0.55, 0.1, 0.07), (0.75, 0.52, 0.18), (0.1, 0.2, 0.32), (0.7, 0.64, 0.52), (0.16, 0.28, 0.2), (0.48, 0.22, 0.1), (0.62, 0.36, 0.3)]
    r = random.Random(9)
    for i in range(9):
        c = carrete((0, 0, 0), 0.062, cols[i % 7])
        x = -0.4 + 0.085 * i
        y = 0.1
        t = 137.05 + 0.032 * i
        a = r.uniform(-180, 180)
        ra = 0.062 * 0.36
        p0 = (x + r.uniform(-0.05, 0.05), y + r.uniform(-0.14, 0.05), ra)
        e.mueve(c, loc=[(132.9, p0), (135.5, p0), (t - 0.12, p0), (t + 0.06, (x, y, 0.045), 'f'), (t + 0.2, (x, y, 0), 'i')], rot=[(132.9, (90, 0, a)), (t - 0.12, (90, 0, a)), (t + 0.12, (0, 0, a + 90), 'f')])
        visible(c, [(F(135.5), n)])
    g = e.guante(loc=(-0.13, 0.28, 0.1), semilla=31)
    g.parche()
    g.K['x'][0] = (1, -0.2, 's')
    g.K['y'][0] = (1, 0.02, 's')
    g.K['dedos'][0] = (1, 4.0, 's')
    g.K['gira'] = [(1, 8.0, 's')]
    g.a(133.28, 'plana', x=-0.141, y=-0.055, z=0.11, gira=0, dobla=0, rueda=0, dedos=0, abre=0, pulgar=0, vida=0.05, brillo=1.3, ant=8, dur=0)
    g.p(134.18, 'susto', y=0.02, z=0.12, ant=1, dur=2)
    g.a(135.2, 'relajada', vida=1)
    g.a(135.48, x=0.3, y=-0.1, z=0.03, gira=150, dur=0, ant=2)
    g.a(135.9, 'relajada', rueda=-10)
    g.p(135.58, 'senala', gira=128, dobla=12, ant=3)
    g.a(136.6, 'relajada', gira=140, dobla=20)
    g.p(137.32, 'susto', z=0.07, x=0.33, ant=1)
    g.a(137.75, 'abierta', z=0.03, rueda=10, brillo=1.5)
    g.a(138.2, 'relajada', gira=172, rueda=-6, dobla=10)
    g.a(138.8, rueda=8)
    g.a(139.3, 'puno', dedos=30, rueda=-6)
    g.a(140.1, 'relajada', rueda=0, dobla=4, z=0.075)
    g.p(140.46, 'susto', z=0.1, dobla=-8, ant=1, dur=3)
    g.a(140.9, 'relajada', z=0.085, rueda=6)
    g.a(141.5, rueda=-4)
    g.p(141.8, 'abierta', z=0.125, dobla=-14, ant=2)
    g.a(141.98, 'relajada', z=0.09)
    g.hornea()
    es = estela(e, g)
    ag = aguja(0.1, 0.0015, mat('AceroCal', (0.95, 0.86, 0.72), 0.27, 1, emision=(1, 0.62, 0.28), fuerza=0.1))
    ag.rotation_mode = 'QUATERNION'
    A_ = []
    zz = lambda t, cl: e.curva(cl, t)
    for f in range(1, n + 1):
        b = Vector(g.boca[f - 1])
        M = g.mat[f]['base']
        d = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
        q0 = Vector((0, 0, 1)).rotation_difference(-d)
        u = e.curva([(132.9, 0.3), (140.0, 0.3), (140.3, 0.1, 's'), (140.46, -0.045, 'i'), (141.0, -0.035), (141.45, -0.05), (141.7, 0.0, 's'), (141.98, 0.55, 'e')], f)
        la = e.curva([(132.9, 0.1), (140.3, 0.03), (140.46, 0), (141.7, 0), (141.98, 0.12, 'e')], f)
        p = b - d * u + Vector((la, -0.02 * abs(la) * 5, 0)) + (Vector((0.004 * math.sin(f * 1.1), 0, 0.003 * math.cos(f * 1.3))) if -0.06 < u < -0.01 else Vector())
        ag.location = p
        ag.rotation_quaternion = q0
        ag.keyframe_insert('location', frame=f)
        ag.keyframe_insert('rotation_quaternion', frame=f)
        A_.append(tuple(p - d * 0.088 * 1.0))
    e._lin(ag)
    visible(ag, [(F(139.9), n)])
    hh = e.soga(lambda f: A_[f - 1], lambda f: (0.45, 0.62, 0.3) if f < F(141.75) else (0.45, 0.9, 0.6), lambda f: 0.95, k=30, radio=0.0006, nombre='HiloAguja')
    visible(hh, [(F(139.9), n)])
    ca = e.soga(lambda f: tuple(Vector(g.puno(f))), None, 0.1, k=14, radio=0.0006, nombre='Cabo')
    visible(ca, [(F(141.72), n)])
    e.valor(e.luz_puerta.data, 'energy', [(132.9, 60), (138.36, 60), (138.5, 95, 'e'), (142, 80)])
    e.camara([(132.9, dict(ve=(), l=tuple(D + Vector((0.05, -0.92, 0.0))), m=tuple(D + Vector((-0.005, 0, 0.0))), l2=tuple(D + Vector((0.03, -0.8, 0.0))), lente=36, f=5, foco=tuple(D))), (134.06, dict(ve=(), l=tuple(D + Vector((fx - 0.055, -0.165, fy + 0.02))), m=tuple(D + Vector((fx - 0.026, 0, fy + 0.006))), l2=tuple(D + Vector((fx - 0.035, -0.115, fy + 0.012))), m2=tuple(D + Vector((fx - 0.019, 0, fy + 0.002))), lente=50, f=9, foco=tuple(D + Vector((fx - 0.02, 0, fy))))), (135.5, dict(con=[(-0.42, 0.1, 0.0), (-0.42, 0.1, 0.07)], abre=1.6, l=(0.1, -0.66, 0.17), m=(0.0, 0.06, 0.07), l2=(0.06, -0.58, 0.15), lente=32, f=4.0, foco=(0.0, 0.08, 0.03))), (138.3, dict(ve=(), l=(0.5, -0.86, 0.1), m=(0.47, 3.9, 0.86), l2=(0.49, -0.8, 0.1), lente=46, f=2.2, foco=(0.32, -0.1, 0.12), foco2=(0.45, 4.0, 1.04), cambio=138.42)), (140.16, dict(ve=(), l=(0.22, -0.42, 0.012), m=(0.33, -0.1, 0.04), l2=(0.235, -0.38, 0.014), m2=(0.33, -0.1, 0.06), lente=40, f=4.0, foco=(0.33, -0.12, 0.04)))])

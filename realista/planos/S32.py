from amiga import *
from despierto import *
from vapor import vapor
from cafe import taza
AJUSTES = dict(muestras=28)
INSERTOS = [(393.06, 393.5, 'S21', 236.04), (393.5, 393.74, 'S23', 269.08), (393.74, 394.5, 'S25', 286.4), (394.5, 394.8, 'S30', 367.56)]
SONIDOS = [(386.18, 'luz_sube', 0.3), (387.36, 'papel_mesa', 0.35), (388.48, 'taza_mesa', 0.35), (390.64, 'dedos_mesa', 0.4), (391.14, 'hilo_corre', 0.5), (393.1, 'cuerda_tensa', 0.5, 'D4'), (393.56, 'cuerda_tensa', 0.5, 'E4'), (393.76, 'cuerda_tensa', 0.55, 'F#4'), (394.56, 'cuerda_tensa', 0.6, 'A4'), (394.84, 'campanas_nudo', 0.6), (397.86, 'tela_roza', 0.3)]
CEN = (0.1, -0.02)
RR = (0.36, 0.3)

def tendido():
    P = lambda t: Vector((CEN[0] + 0.42 * RR[0] * (math.sin(t) + 2 * math.sin(2 * t)), CEN[1] + 0.42 * RR[1] * (math.cos(t) - 2 * math.cos(2 * t)), 0.0014 + 0.0012 * (1 - math.sin(3 * t))))
    return P

def construir(s, n):
    e = Escena(s, n)
    r = cuarto(e, alba=[(385.6, 0.35), (398.4, 0.6)], mesa=False, sitios=dict(violin=(-0.24, 0.3, -60), busto=(-0.66, 0.26, 24), reloj=(0.33, 0.17, 40)), copa=False, claves=[(385.6, 0.42), (398.4, 0.3)])
    F = e.f
    cuenco((-0.47, -0.02, 0), 0.062, bronce(0.15, (0.72, 0.46, 0.17)))
    T1, T2 = ((-0.075, 0.05, 0), (0.235, 0.03, 0))
    k = 0.86
    for c, ro, se in ((T1, 150, 1), (T2, 20, 2)):
        q = taza(c, ro, se, False)
        q.scale = (k,) * 3
    for i, c in enumerate((T1, T2)):
        vapor((c[0], c[1], 0.046), 0.2, 0.06, n, (0, -0.9, 0.25), 0.34, (1, 0.9, 0.76), i + 1)
    cu, pt = cuadernillo(e, (0.43, -0.17, 0.0004), -14)
    P = tendido()
    A0 = math.pi + 0.62
    A1 = math.pi - 0.7
    t0, t1 = (391.14, 392.86)
    dedo = lambda f: P(e.curva([(385, A0), (t0, A0), (t1, A1, 's'), (399, A1)], f))
    g = e.guante(loc=(-0.42, -0.1, 0.0), semilla=191)
    g.parche()
    a = amiga(e, loc=(0.085, 0.03, 0.0), semilla=192)
    g.K['gira'] = [(1, -78.0, 's')]
    a.K['gira'] = [(1, 6.0, 's')]
    a.a(385.72, 'relajada', gira=20, dobla=6, ant=1, dur=0)
    a.p(386.18, 'abierta', gira=26, dobla=-4, z=0.02, rueda=-10, ant=6)
    a.p(386.6, rueda=8, ant=4)
    a.a(387.1, 'relajada', rueda=0, z=0, gira=34)
    g.a(385.72, 'relajada', x=-0.46, dobla=16, ant=1, dur=0)
    g.p(386.5, 'relajada', x=-0.36, dobla=24, ant=8)
    g.p(386.9, 'abierta', x=-0.31, dobla=2, ant=6)
    g.a(387.5, 'relajada', gira=-70, dobla=10, x=-0.295)
    a.p(387.36, 'relajada', gira=-40, dobla=22, ant=6)
    a.p(387.95, 'relajada', gira=34, dobla=8, ant=6)
    g.p(388.48, 'pecho', dobla=16, ant=7)
    g.a(389.0, 'pecho', dobla=20, ladea=6)
    g.p(389.7, 'relajada', dobla=24, ladea=0, ant=7)
    OF = Vector((0.077, -0.022, -0.009))
    pos = lambda t: P(e.curva([(385, A0), (t0, A0), (t1, A1, 's'), (399, A1)], F(t))) + OF
    a.a(390.14, 'senala', x=pos(390).x + 0.03, y=pos(390).y + 0.02, z=0.07, gira=92, vuelca=-112, dobla=6, ant=2, dur=0)
    a.p(390.64, 'senala', x=pos(390).x, y=pos(390).y, z=pos(390).z, vuelca=-128, dobla=8, ant=4, dur=0)
    a.K['x'] = [k_ for k_ in a.K['x'] if k_[0] <= F(390.66)]
    a.K['y'] = [k_ for k_ in a.K['y'] if k_[0] <= F(390.66)]
    for i in range(F(390.68), F(393.06)):
        t = (i - 1) / 24 + e.ini
        a.K['x'].append((i, pos(t).x, 'l'))
        a.K['y'].append((i, pos(t).y, 'l'))
    g.a(390.14, 'relajada', x=-0.2, y=-0.17, z=0.01, gira=-80, dobla=26, vuelca=-10, ant=1, dur=0)
    g.p(391.2, 'relajada', dobla=34, ant=6)
    g.a(392.6, 'relajada', dobla=30, gira=-66)
    a.a(393.12, 'relajada', x=0.135, y=-0.04, z=0.0, gira=40, vuelca=0, dobla=10, ant=1, dur=0)
    g.a(393.12, 'relajada', x=-0.02, y=-0.1, z=0.0, gira=-40, vuelca=0, dobla=14, ant=1, dur=0)
    a.p(395.0, 'abierta', dobla=0, ant=4)
    g.p(395.1, 'abierta', dobla=-6, z=0.02, brillo=1.6, ant=4)
    a.a(396.66, 'relajada', x=0.215, y=-0.09, z=0.0, gira=52, dobla=8, ant=1, dur=0)
    g.a(396.66, 'abierta', x=-0.115, y=-0.1, z=0.0, gira=-46, dobla=8, ant=1, dur=0, brillo=1.0)
    g.p(397.22, 'pecho', dobla=14, gira=-40, ant=6)
    g.p(397.86, 'abierta', dobla=-14, gira=6, z=0.03, rueda=14, ant=6)
    g.p(398.12, rueda=-10, ant=3)
    g.a(398.4, 'relajada', rueda=0, dobla=10, z=0.01, gira=-20)
    a.a(397.7, 'relajada', dobla=8)
    a.p(398.2, 'relajada', ladea=10, dobla=16, ant=6)
    a.soltura = lambda f: 0.0 if F(390.3) <= f < F(393.08) else 1.0
    g.hornea()
    a.hornea()
    [print('AAA', i, [(c, round(a.valor(c, i), 2)) for c in ('x', 'y', 'z', 'gira', 'vuelca', 'dobla', 'ladea', 'rueda')], tuple((round(v, 3) for v in dedo(i)))) for i in (122, 145, 160)] if os.environ.get('YEMAS') else 0
    estela(e, g, ritmo=0.8, extra=[(395.1, 30, 0.8)])
    N = 200
    ta = math.pi - 0.6
    T_ = lambda u: ta + (math.tau - 0.22) * u
    B = P(T_(1))
    ent = P(T_(0))
    pun = lambda f: Vector(g.puno(f)) + Vector((0, -0.004, -0.002))
    med = [P(T_(i / (N - 1))) for i in range(N)]

    def ruta(f):
        p = pun(f)
        q = Vector((p.x + 0.03, p.y - 0.01, 0.0015))
        L = [p.lerp(q, u) - Vector((0, 0, 0.02 * math.sin(math.pi * u))) for u in np.linspace(0, 1, 8)]
        L = [Vector((v.x, v.y, max(0.0015, v.z))) for v in L]
        L += [q.lerp(ent, u) + Vector((0.012 * math.sin(math.pi * u), 0.03 * math.sin(math.pi * u), 0)) for u in np.linspace(0, 1, 14)[1:-1]]
        L += med
        return L + cuelga(B, DO, (DO - B).length * 1.0012, 16)[1:]
    h = hilo(e, ruta, 0.001, color=(0.62, 0.36, 0.1), brillo=0.1)
    M = 60
    vivo = hilo(e, lambda f: [P(mezcla(A0, e.curva([(385, A0), (t0, A0), (t1, A1, 's'), (399, A1)], f), i / (M - 1))) if f >= F(t0) else P(A0 + 0.0001 * i) for i in range(M)], 0.0019, (1, 0.66, 0.25), 7, 'HiloVivo')
    visible(vivo, [(F(390.6), F(394.78))])
    m2 = mat('HiloEntero', (1, 0.62, 0.18), 0.35, emision=(1, 0.5, 0.15), fuerza=0)
    W = 260
    ent2 = hilo(e, lambda f: [med[int((N - 1) * min(i / (W - 1), e.curva([(385, 0.001), (394.86, 0.001), (395.7, 1, 's'), (399, 1)], f)))] for i in range(W)], 0.0021, (1, 0.66, 0.25), 8, 'HiloEntero')
    visible(ent2, [(F(394.8), n)])
    for t, am in ((394.86, 0.0), (395.0, 1.6), (396.5, 1.2)):
        pass
    la = luz('AREA', (CEN[0], CEN[1], 0.55), 0, (CEN[0], CEN[1], 0), 0.5, (1, 0.7, 0.36))
    la.visible_camera = False
    la.visible_glossy = False
    e.valor(la.data, 'energy', [(385.6, 0), (394.8, 0), (395.7, 3.2, 's'), (396.5, 3.0), (396.62, 1.2, 'h'), (399, 1.2)])
    fr = luz('AREA', (-0.75, -0.55, 0.42), 0, (0.0, -0.05, 0.1), 0.35, (0.62, 0.74, 1))
    fr.visible_camera = False
    e.valor(fr.data, 'energy', [(385.6, 3.0), (399, 3.6)])
    for o in list(s.objects):
        if o.name.startswith(('PantallaG', 'Cordon', 'FocoG', 'Cuenta', 'CuentaC')) or (o.parent and o.parent.name.startswith('CadenaG')):
            visible(o, [(1, F(394.8) - 1), (F(396.58), n)])
    polvo(260, (0.0, -0.05, 0.3), (1.0, 0.5, 0.5), 0.0009, (0.004, 0.008, 0.004), (1, 0.86, 0.7), 0, 6)
    e.camara([(385.6, dict(ve=(), l=(-0.06, -1.08, 0.21), m=(-0.07, 0.2, 0.165), l2=(-0.04, -0.96, 0.2), lente=30, f=4, foco=(0.08, 0.0, 0.12))), (388.4, dict(ve=(), l=(-0.1, -0.66, 0.18), m=(-0.13, 0.0, 0.125), l2=(-0.09, -0.62, 0.18), lente=36, f=4, foco=(-0.28, -0.1, 0.13))), (390.1, dict(ve=(), l=(0.12, -0.86, 0.3), m=(0.14, -0.2, 0.055), l2=(0.06, -0.8, 0.27), m2=(0.06, -0.21, 0.05), lente=34, f=5, foco=(0.16, -0.27, 0.01))), (391.98, dict(ve=(), mira=lambda f: tuple(dedo(f) + Vector((0.02, 0.02, 0.035))), l=(0.04, -0.68, 0.13), m=(0.06, -0.27, 0.03), l2=(-0.1, -0.62, 0.11), m2=(-0.05, -0.25, 0.03), lente=42, f=5, foco=(0.02, -0.28, 0.005))), (394.8, dict(ve=(), l=(0.1, -0.2, 0.8), m=(0.1, -0.06, 0), l2=(0.1, -0.09, 1.5), m2=(0.1, -0.055, 0), lente=29, curva='f', f=8, foco=(0.1, -0.02, 0))), (396.6, dict(ve=(), l=(0.04, -0.92, 0.23), m=(0.05, -0.02, 0.12), l2=(0.05, -0.84, 0.22), lente=33, f=4, foco=(-0.08, -0.13, 0.12)))])

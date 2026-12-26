from cosas import *
AJUSTES = dict(muestras=26)
SONIDOS = [(242.2, 'cuerda_pulsada', 0.5, 'D4'), (242.94, 'ovillo_rueda', 0.3), (243.52, 'cuerda_grave', 0.35, 'D3'), (245.4, 'cuero', 0.35), (246.5, 'cuero', 0.3), (248.3, 'cuerda_tensa', 0.4), (248.66, 'cuerda_tensa', 0.75, 'D3')]
DO = Vector((0.45, 4.02, 1.045))
OV = Vector((0.145, 0.06, 0.0455))
PG = Vector((0.43, 2.52, 0.155))

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.55)
    F = e.f
    g = e.guante(loc=tuple(PG), semilla=93)
    g.parche()
    g.K['gira'] = [(1, 150.0, 's')]
    g.p(242.22, 'abierta', gira=186, dobla=-6, brillo=1.9, ant=3)
    g.a(242.8, 'relajada', dobla=10, brillo=1.2)
    g.p(243.56, 'relajada', rueda=8, ant=4)
    g.p(244.1, 'relajada', rueda=-6, ant=4)
    g.a(245.0, 'relajada', rueda=0, gira=196, dobla=12)
    g.p(245.44, 'relajada', gira=214, dobla=36, vuelca=-6, ant=5)
    g.p(245.86, indice=-8, medio=6, ant=3)
    g.a(246.1, dobla=30, indice=0)
    g.p(246.42, 'abierta', gira=366, dobla=-18, vuelca=-4, ant=6, dur=3)
    g.p(246.62, 'abierta', rueda=8, ant=3)
    g.a(246.95, dobla=-12, rueda=0)
    g.p(247.28, 'pecho', gira=540, dobla=14, vuelca=0, ant=6, dur=2)
    g.a(247.7, 'pecho', dobla=22)
    g.p(248.02, 'relajada', gira=628, rueda=14, ladea=6, ant=3)
    g.p(248.32, 'relajada', rueda=-14, ladea=-6, ant=3)
    g.p(248.68, 'susto', rueda=0, ladea=0, dobla=-16, z=0.185, brillo=2.0, ant=2, dur=1)
    g.a(249.1, 'susto', dobla=-12)
    g.hornea()
    estela(e, g, ritmo=0.9, extra=[(248.66, 34, 1)])
    ov, cu = ovillo(0.045, 0.0017, 150, (0.62, 0.26, 0.06), 0.05, loc=(0, 0, 0))
    e.mueve(ov, loc=[(241.9, tuple(OV + Vector((-0.16, 0.0, 0)))), (242.86, tuple(OV + Vector((-0.16, 0.0, 0)))), (243.16, tuple(OV), 'f'), (248.4, tuple(OV)), (248.68, tuple(OV + Vector((0.02, 0.03, 0))), 'e'), (249.25, tuple(OV + Vector((0.022, 0.034, 0))))], rot=[(241.9, (20, 10, 0)), (242.86, (20, 10, 0)), (243.16, (20, 138, 0), 'f'), (248.4, (20, 138, 0)), (248.68, (0, 160, 0), 'e'), (249.25, (0, 161, 0))])
    NF = lambda f: Vector(g.puno(f)) + Vector((0.004, -0.012, -0.01))
    K = 26
    vib = lambda f, u, t0: math.exp(-max(0, f - F(t0)) / 6) * math.sin((f - F(t0)) * 2.5) * math.sin(math.pi * u) * (1 if f >= F(t0) else 0)
    TS = lambda f: e.curva([(241.9, 1.035), (248.0, 1.03), (248.36, 1.01, 'e'), (248.62, 1.012), (248.68, 1.0001, 'e'), (249.25, 1.0001)], f)

    def tramo(a, b, f):
        P = cuelga(a, b, (a - b).length * TS(f), K)
        return [tuple(p + Vector((0.0, 0, 0.016 * vib(f, i / (K - 1), 248.66) + 0.006 * vib(f, i / (K - 1), 242.2)))) for i, p in enumerate(P)]
    hilo(e, lambda f: tramo(DO, NF(f), f), 0.0013, brillo=1.8)
    hilo(e, lambda f: tramo(NF(f), Vector(e.curva([(241.9, tuple(OV + Vector((-0.16, 0, 0.03)))), (242.86, tuple(OV + Vector((-0.16, 0, 0.03)))), (243.16, tuple(OV + Vector((0.01, 0.02, 0.036))), 'f'), (248.4, tuple(OV + Vector((0.01, 0.02, 0.036)))), (248.68, tuple(OV + Vector((0.035, 0.05, 0.03))), 'e'), (249.25, tuple(OV + Vector((0.037, 0.054, 0.03))))], f)), f), 0.0013, (0.8, 0.84, 1), brillo=0.25, nombre='HiloLuna')
    nu = nudo(e, (0, 0, 0), 0.01, (90, 0, 0), 2.2)
    [(setattr(nu, 'location', NF(f)), nu.keyframe_insert('location', frame=f)) for f in range(1, n + 1)]
    e._lin(nu)
    for a, k in ((DO, 1.5), (OV + Vector((0.01, 0.02, 0.036)), 1.9)):
        f0 = F(242.2)

        def fn(f, a=a):
            u = min(1, max(0, (f - f0) / 18))
            u = u * u * (3 - 2 * u)
            P = cuelga(NF(f), a, (a - NF(f)).length * TS(f), K)
            x = u * (K - 1)
            i = min(K - 2, int(x))
            return tuple(P[i].lerp(P[i + 1], x - i))
        alma(e, fn, k * 2.6, energia=0.55, fuerza=lambda f: 1.0 + 0.6 * math.exp(-(f - f0) / 3) if f0 <= f < f0 + 19 else 0.0, cola=1.5, brillo=10)
    lm = luz('SPOT', (-0.7, -0.45, 0.8), 0, tuple(OV), 0.03, (0.42, 0.6, 1), angulo=math.radians(20), mezcla=0.7)
    e.valor(lm.data, 'energy', [(241.9, 8.0), (242.9, 8.0), (243.02, 48.0, 'e'), (249.25, 42.0)])
    e.valor(e.luz_puerta.data, 'energy', [(241.9, 80), (242.9, 80), (243.02, 190, 'e'), (243.6, 130), (246.36, 130), (246.46, 190, 'e'), (247.2, 120), (248.64, 120), (248.7, 200, 'e'), (249.25, 150)])
    es1 = luz('AREA', (0.0, 1.75, 1.0), 6.5, (0.45, 2.6, 0.3), 0.4, (0.5, 0.66, 1))
    es1.visible_camera = False
    es2 = luz('AREA', (0.85, 3.2, 1.05), 4.2, (0.43, 2.5, 0.28), 0.25, (1, 0.68, 0.36))
    es2.visible_camera = False
    q = NF(F(248.7))
    e.camara([(241.9, dict(ve=(), l=(0.2, -0.8, 0.125), m=(0.305, 1.6, 0.3), l2=(0.215, -0.68, 0.12), lente=36, f=5.6, foco=(0.4, 2.4, 0.3), foco2=tuple(OV), cambio=243.0)), (245.18, dict(ve=(), l=(0.22, 1.9, 0.33), m=(0.415, 2.55, 0.265), l2=(0.25, 2.0, 0.33), lente=38, f=3.6, foco=(0.43, 2.5, 0.28))), (247.92, dict(ve=(), l=(q.x - 0.425, q.y - 0.1, q.z + 0.075), m=(q.x, q.y + 0.01, q.z + 0.07), l2=(q.x - 0.385, q.y - 0.06, q.z + 0.06), m2=(q.x, q.y + 0.01, q.z + 0.06), lente=24, f=3.6, foco=tuple(q), golpes=[(248.66, 0.006)]))])

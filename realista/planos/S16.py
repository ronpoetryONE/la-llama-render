from amiga import *
AJUSTES = dict(muestras=26)
SONIDOS = [(151.72, 'carrete_rueda', 0.25), (152.28, 'farol_mesa', 0.55), (153.16, 'papel_mesa', 0.5), (155.14, 'toque', 0.3), (156.9, 'papel', 0.55), (159.98, 'puntada', 0.45, 'A4'), (161.62, 'tela_corre', 0.55), (163.42, 'puerta_luz', 0.35, 'D4'), (165.64, 'puntada', 0.45, 'F#4')]

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.6)
    F = e.f
    EJ = 161.22
    fe = F(EJ)
    mu = pbr('clay_plaster', '2k', 0.55, 1.1, tinte=(0.7, 0.76, 0.86))
    w_ = caja((5.4, 0.05, 4.2), (0, -2.7, 1.3), mu)
    visible(w_, [(fe, n)])
    g = e.guante(loc=(-0.19, 0.03, 0.04), semilla=51)
    g.parche()
    a = amiga(e, loc=(0.62, 0.05, 0.1), semilla=52)
    g.K['gira'] = [(1, -20.0, 's')]
    a.K['gira'] = [(1, 82.0, 's')]
    a.K['vuelca'] = [(1, -64.0, 's')]
    a.K['dedos'] = [(1, 52.0, 's')]
    g.p(151.74, 'susto', gira=-52, dobla=-6, ant=1)
    g.a(152.1, 'relajada', gira=-58, dobla=6)
    a.a(152.0, 'toma', x=0.36, z=0.15, vuelca=-62, ant=9, dur=0, rueda=0)
    a.p(152.28, 'toma', z=0.108, x=0.345, ant=4, dur=2, rueda=0)
    a.a(152.62, 'relajada', vuelca=0, x=0.4, z=0.04, gira=52, dobla=6, ant=6, dur=4)
    g.p(152.34, 'susto', z=0.075, ant=2)
    g.a(152.75, 'abierta', z=0.03, rueda=8, gira=-50)
    a.p(152.72, 'abierta', rueda=-14, gira=46)
    a.a(152.95, rueda=8)
    a.a(153.02, 'plana', x=0.27, y=-0.165, z=-0.07, vuelca=-80, gira=88, ant=2, dur=0, dedos=6)
    a.p(153.22, 'plana', x=0.15, ant=3, dur=3)
    a.a(153.75, 'relajada', x=0.24, z=-0.01, vuelca=-52, y=-0.12)
    g.a(153.05, 'relajada', x=-0.2, y=-0.13, z=-0.02, gira=-70, vuelca=-50, ant=2, dur=0)
    g.p(153.66, 'relajada', vuelca=-44, x=-0.185)
    g.a(154.4, dobla=14)
    g.p(155.14, 'senala', x=-0.125, y=-0.222, z=-0.04, vuelca=-86, gira=-86, dobla=16, ant=7, dur=2)
    g.a(155.7, x=-0.105)
    a.a(155.0, 'relajada', x=0.21, vuelca=-26, y=-0.07, gira=60)
    g.a(156.5, 'pinza', x=-0.215, y=-0.17, z=-0.035, vuelca=-58, gira=-62, dobla=14)
    a.a(156.55, 'pinza', x=0.245, y=-0.18, z=-0.045, vuelca=-64, gira=76, dobla=16)
    a.p(156.92, 'pinza', vuelca=-8, z=0.05, x=0.21, y=-0.05, ant=4, dur=3, gira=56)
    g.p(156.98, 'abierta', vuelca=-4, z=0.045, y=-0.03, x=-0.205, gira=-48, ant=3, dur=4, brillo=1.4)
    g.a(157.6, 'relajada', dobla=24, gira=-56, vuelca=-6)
    a.a(157.7, 'relajada', dobla=22, gira=58)
    g.p(157.98, dobla=30, ant=4)
    g.a(158.62, 'senala', x=-0.118, y=-0.226, z=-0.042, vuelca=-86, gira=-86, dobla=16, ant=2, dur=0)
    g.a(159.9, 'senala', x=-0.075, y=-0.228, dobla=16, ant=26, dur=0, vuelca=-86)
    g.p(160.02, 'susto', z=0.02, vuelca=-46, x=-0.13, ant=1, dur=2, brillo=1.8)
    g.a(160.7, 'relajada', vuelca=-34, brillo=1.3)
    a.a(158.62, 'relajada', x=0.23, y=-0.05, z=0.05, gira=60, vuelca=-10, ant=2, dur=0)
    g.a(EJ, 'triste', x=-0.125, y=-0.02, z=0.012, gira=0, vuelca=0, dobla=30, rueda=0, ant=1, dur=0, brillo=0.45)
    a.a(EJ, 'toma', x=0.235, y=-0.235, z=0.235, vuelca=-66, gira=86, dobla=0, rueda=0, ant=1, dur=0, dedos=30)
    a.p(161.52, 'toma', x=0.205, ant=4, dur=1, dedos=62)
    a.p(161.72, 'toma', x=0.6, z=0.21, ant=2, dur=6, vuelca=-50)
    g.p(161.8, 'susto', dobla=2, z=0.03, ant=2, brillo=0.7)
    g.a(162.4, 'relajada', gira=-6, brillo=0.7)
    g.p(163.44, 'abierta', dobla=-4, z=0.045, brillo=1.35, ant=4, dur=3, gira=0)
    g.a(164.1, rueda=-8, dobla=4)
    a.a(164.62, 'relajada', x=0.3, y=-0.02, z=0.03, vuelca=0, gira=10, ant=8, dur=4, dobla=6)
    a.a(165.0, x=0.055, z=0.035, rueda=6, gira=6, ant=8)
    g.p(164.9, 'relajada', rueda=8, dobla=10, ant=4)
    g.p(165.38, 'pecho', dobla=16, rueda=0, ant=5)
    g.p(165.66, 'abierta', z=0.06, dobla=-6, brillo=1.8, ant=4, dur=3)
    a.p(165.74, 'abierta', rueda=-8, ant=3)
    g.hornea()
    a.hornea()
    for q in g.estrella + a.estrella:
        v = q.data.energy
        e.valor(q.data, 'energy', [(151.55, v), (159.92, v), (160.06, v * 0.06, 'e'), (161.2, v * 0.06), (161.22, v, 'h'), (166.1, v)])
    es = estela(e, g, ritmo=1.2)
    fa, fl, Lf = lampara((0, 0, 0), 0.62, 9.0, rot=0.6, semilla=4)
    Lf.data.shadow_soft_size = 0.02
    h = 0.176
    fin = None
    for f in range(1, n + 1):
        q = Vector(a.punto(f, 'palma', (0, 0.075, -0.012)))
        b = math.sin(f * 0.55) * 0.11 * math.exp(-max(0, f - 8) / 9)
        if f <= F(152.3):
            p = Vector((q.x, q.y, max(0, q.z - h)))
            fin = p if f < F(152.24) else Vector((fin.x, fin.y, 0))
            p = fin
        fa.location = fin
        fa.rotation_euler = (0, b if fin.z > 0.002 else 0, 0.6)
        fa.keyframe_insert('location', frame=f)
        fa.keyframe_insert('rotation_euler', frame=f)
    e._lin(fa)
    visible(fa, [(1, fe - 1)])
    visible(Lf, [(1, fe - 1)])
    x0 = 0.165
    cu, pt = cuadernillo(e, (-0.06, -0.215, 0.0004), 4, abre=[(151.6, 0.0), (156.62, 0.01), (156.92, 0.3, 'i'), (157.25, 0.985, 'e'), (166, 0.985)], linea=(159.96, 160.1))
    e.mueve(cu, loc=[(151.6, (x0, -0.19, 0.0004)), (153.1, (x0, -0.19, 0.0004)), (153.24, (-0.045, -0.215, 0.0004), 'e'), (156.6, (-0.045, -0.215, 0.0004)), (157.2, (0.0, -0.215, 0.0004), 's'), (166, (0.0, -0.215, 0.0004))], rot=[(151.6, (0, 0, -9)), (153.1, (0, 0, -9)), (153.24, (0, 0, 5), 'e'), (156.6, (0, 0, 5)), (157.2, (0, 0, 0))])
    visible(cu, [(1, fe - 1)])
    lu = luz('AREA', (0.0, -0.215, 0.03), 0, (0, -0.1, 0.6), 0.17, (1, 0.7, 0.38))
    lu.visible_camera = False
    e.valor(lu.data, 'energy', [(151.6, 0), (156.8, 0), (157.02, 2.6, 'e'), (158.5, 1.5), (158.58, 0.25, 'h'), (159.9, 0.25), (160.06, 0.02), (161.18, 0.02), (161.22, 0, 'h')])
    Y = -0.3
    L, cj, alto = espejo((0, Y, 0))
    W = 0.4
    nx = 46
    X0, ps, jt = colgado(0.285, -0.012, W, Y - 0.008, alto, 0.24, 0.36, 0.036, nx, pliegues=5)

    def fijos(f):
        t = (f - 1) / 24 + e.ini
        u = e.curva([(151.55, 0), (161.54, 0), (161.62, 0.05, 'e'), (162.02, 1, 'i'), (166.1, 1)], f)
        v = e.curva([(151.55, 0), (161.62, 0), (162.1, 1, 'i'), (166.1, 1)], f)
        return {(jt, i): (0.285 + 0.55 * v + (-0.297 + 0.2 * u - 0.0 * v) * i / (nx - 1) * 1, Y - 0.008 + 0.05 * v, alto + 0.005 + 0.02 * math.sin(math.pi * v) - 0.12 * max(0, v - 0.75)) for i in range(0, nx, 5)}
    pa, V = pano(e, X0, ps, fijos, [cj], mat_lino((0.03, 0.046, 0.09)), previo=46, desde=fe)
    bo = cuenco((0.02, 0.17, 0), 0.056)
    for o in L + [pa, bo]:
        visible(o, [(fe, n)])
    re = luz('AREA', (0.08, Y + 0.03, 0.25), 0, (-0.125, -0.02, 0.13), 0.16, (1, 0.66, 0.34))
    fr = luz('AREA', (-0.42, Y - 0.1, 0.52), 0, (-0.125, -0.02, 0.12), 0.2, (0.5, 0.66, 1))
    fr2 = luz('AREA', (0.16, Y + 0.02, 0.36), 0, (-0.05, -0.02, 0.12), 0.22, (1, 0.74, 0.46))
    for z in (re, fr, fr2):
        z.visible_camera = False
        z.visible_glossy = False
    e.valor(re.data, 'energy', [(151.6, 0), (161.2, 0), (161.22, 0.05, 'h'), (161.9, 0.35), (163.36, 0.45), (163.5, 1.9, 'e'), (166.1, 1.9)])
    e.valor(fr.data, 'energy', [(151.6, 0), (161.2, 0), (161.22, 0.25, 'h'), (162.0, 0.7), (163.4, 0.8), (163.6, 1.4), (166.1, 1.4)])
    e.valor(fr2.data, 'energy', [(151.6, 0), (165.56, 0), (165.72, 1.5, 'e'), (166.1, 1.6)])
    visible(Lf, [(1, F(159.98)), (F(161.0), fe - 1)])
    e.valor(e.luz_puerta.data, 'energy', [(151.6, 60), (161.2, 60), (161.22, 22, 'h'), (163.36, 24), (163.5, 84, 'e'), (166.1, 80)])
    for q in e.relleno + [e.luna, e.ventana]:
        v = q.data.energy
        e.valor(q.data, 'energy', [(151.55, v * 0.35), (151.9, v * 0.6), (152.4, v), (159.92, v), (160.06, v * 0.16, 'e'), (161.2, v * 0.16), (161.22, v * 0.35, 'h'), (163.36, v * 0.5), (163.6, v, 'e'), (166.1, v)])
    e.camara([(151.55, dict(ve=[g, a], l=(0.1, -0.98, 0.2), m=(0.06, 0.0, 0.135), l2=(0.08, -0.9, 0.19), lente=33, f=3.4, foco=(0.0, 0.03, 0.12), margen=(0.9, 0.86))), (153.02, dict(ve=(), l=(-0.02, -0.52, 0.36), m=(0.01, -0.205, 0.0), l2=(-0.005, -0.47, 0.31), m2=(0.012, -0.205, 0.0), lente=36, f=5, foco=(0.0, -0.21, 0))), (154.86, dict(ve=(), l=(0.015, -0.475, 0.25), m=(-0.005, -0.205, 0.005), l2=(0.01, -0.45, 0.23), lente=46, f=5, foco=(0.0, -0.22, 0))), (156.1, dict(ve=[g, a], l=(0.03, -0.84, 0.3), m=(0.01, -0.13, 0.07), l2=(0.02, -0.76, 0.28), lente=36, f=3.6, foco=(-0.02, -0.12, 0.08), margen=(0.92, 0.88))), (158.58, dict(ve=(), l=(0.05, -0.385, 0.12), m=(0.04, -0.208, 0.006), l2=(0.06, -0.355, 0.1), m2=(0.055, -0.209, 0.006), lente=50, f=6, foco=(0.05, -0.212, 0.006))), (EJ, dict(ve=(), l=(0.06, 0.46, 0.22), m=(-0.01, Y, 0.225), l2=(0.05, 0.41, 0.22), lente=31, f=4.5, foco=(-0.06, Y - 0.35, 0.15))), (164.56, dict(ve=(), l=(0.03, 0.44, 0.205), m=(-0.03, Y, 0.195), l2=(0.025, 0.36, 0.2), m2=(-0.035, Y, 0.188), lente=36, f=4.5, foco=(-0.1, Y - 0.3, 0.13)))])

from taller_vivo import *
AJUSTES = dict(muestras=26)
SONIDOS = [(317.78, 'cuenco_canta', 0.6), (320.72, 'cuenco_calla', 0.4), (324.26, 'cuenco_apaga', 0.4), (326.26, 'campanita', 0.3, 'D5'), (326.42, 'cuero', 0.3), (327.04, 'campanita', 0.3, 'E5'), (327.5, 'campanita', 0.3, 'F#5'), (328.1, 'campanita', 0.35, 'A5'), (328.24, 'cuero', 0.35), (330.4, 'cuero_resbala', 0.25)]

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.42)
    F = e.f
    r = 0.082
    CU = Vector((0.02, -0.1, 0.014))
    h = r * 0.92
    D0 = Vector((0.0, 0.0, 0.0))
    cj = torno([(0, 0), (0.052, 0.0), (0.062, 0.004), (0.066, 0.009), (0.06, 0.0145), (0.044, 0.0155), (0, 0.013)], pbr('fabric_pattern_05', '1k', 14, 1, tinte=(0.42, 0.1, 0.07)) if False else mat('Cojin', (0.16, 0.03, 0.022), 0.85), 60, 'Cojin')
    cj.location = (CU.x, CU.y, 0)
    cu = cuenco(tuple(CU), r, bronce(0.13, (0.72, 0.46, 0.17)))
    agua_que_canta(e, tuple(CU + Vector((0, 0, h * 0.62))), r * 0.965, [(317.3, 0), (317.78, 0.1), (318.4, 0.8), (319.3, 1.0), (320.7, 1.0), (321.1, 0.35, 'e'), (324.2, 0.12), (324.7, 0), (331, 0)])
    g = e.guante(loc=(-0.2, -0.1, 0.1), semilla=141)
    g.parche()
    g.K['gira'] = [(1, -88.0, 's')]
    OF = Vector((-0.158, 0.0, 0.0))
    RO = CU.z + h + 0.004
    an = lambda t: math.radians(200) - math.tau * ((t - 317.7) / 1.62 if t > 317.7 else 0)
    g.a(317.34, 'senala', ant=1, dur=0, vuelca=-104, dobla=2, vida=0.25, brillo=1.3)
    tf = 320.72
    for i in range(0, int((tf - 317.34) * 24) + 1, 2):
        t = 317.34 + i / 24
        a = an(t)
        f = F(t)
        for c, v in zip('xyz', (CU.x + r * math.cos(a) - 0.12, CU.y + r * math.sin(a) + 0.03, RO - 0.078)):
            g.K[c].append((f, v, 'l'))
        g.K['rueda'].append((f, 2 * math.sin(a), 'l'))
        g.K['ladea'].append((f, 1.5 * math.cos(a), 'l'))
    g.p(320.78, 'susto', z=0.075, vuelca=-40, dobla=-10, ant=1, dur=1)
    g.a(321.3, 'relajada', x=-0.17, y=-0.04, z=0.02, vuelca=0, dobla=0, rueda=0, ladea=0, gira=-60)
    g.p(321.78, 'relajada', gira=-120, dobla=-4, ant=4)
    g.p(322.5, 'relajada', gira=-20, dobla=2, ant=6)
    g.p(323.0, 'relajada', gira=-60, dobla=12, ant=5)
    g.a(323.3, 'relajada', x=-0.1, y=-0.25, z=0.0, gira=-140, dobla=14, ant=1, dur=0, brillo=1.2)
    g.a(323.9, 'triste', dobla=30)
    g.p(324.28, 'triste', dobla=44, brillo=0.12, ant=1, dur=8)
    g.a(325.0, 'triste', dobla=48, brillo=0.05)
    g.a(325.04, 'triste', x=-0.1, y=-0.16, z=0.0, gira=4, dobla=34, rueda=0, brillo=0.35, ant=1, dur=0)
    g.p(325.7, 'triste', dobla=46, rueda=-5, ant=5)
    g.p(326.4, 'relajada', gira=72, dobla=6, rueda=-8, brillo=0.7, ant=3)
    g.p(327.16, 'relajada', gira=-66, dobla=2, rueda=9, x=-0.085, brillo=0.8, ant=3)
    g.p(327.64, 'relajada', gira=-30, dobla=-4, rueda=14, z=0.012, brillo=0.9, ant=3)
    g.p(328.2, 'abierta', gira=2, dobla=-12, rueda=0, z=0.045, x=-0.06, brillo=1.2, ant=4)
    g.a(328.95, 'toma', gira=4, dobla=16, vuelca=-14, z=0.055, y=-0.12, brillo=1.0)
    g.a(329.7, 'relajada', dobla=24, vuelca=-6, z=0.03, brillo=0.6)
    g.a(330.5, 'triste', dobla=54, vuelca=0, z=0.0, brillo=0.25)
    g.a(331, 'triste', dobla=60, brillo=0.15)
    g.hornea()
    Q = objetos(e, dict(violin=(0.33, 0.05, -24), reloj=(0.16, 0.1, 60), busto=(-0.36, 0.2, 18)))
    T4 = (326.26, 327.04, 327.5, 328.1)
    en = lambda t, v=1.0: [(317.3, 0), (t - 0.02, 0), (t + 0.05, 1.25 * v, 'e'), (t + 0.35, 0.8 * v), (331.1, 0.9 * v)]
    nudo_vivo(e, (-0.355, 0.07, 0.055), 0.0085, (90, 0, 0), en(T4[0]))
    nudo_vivo(e, (0.165, 0.094, 0.026), 0.008, (0, 0, 0), en(T4[1]))
    nudo_vivo(e, (0.355, 0.12, 0.06), 0.0085, (35, 0, 0), en(T4[2]))
    nudo_vivo(e, (0.45, 1.55, -0.12), 0.02, (70, 0, 0), en(T4[3], 1.2), 0.25)
    nudo_vivo(e, (0.45, 2.67, 0.33 + 0.03), 0.024, (70, 0, 0), en(328.4, 1.2), 0.3)
    nudo_vivo(e, (0.45, 3.8, 0.93), 0.026, (70, 0, 0), en(328.72, 1.3), 0.3)
    rn = random.Random(9)
    for x, z in ((-0.62, 0.78), (-0.36, 0.79), (-0.25, 1.115), (-0.66, 1.12), (1.25, 0.44), (1.52, 0.79), (1.8, 0.43), (1.33, 1.12), (1.95, 1.12), (1.68, 1.11)):
        nudo_vivo(e, (x, 0.86, z), 0.012, (90, 0, rn.uniform(-20, 20)), en(329.0 + rn.random() * 0.9, 0.55), 0.03)
    L1 = luz('SPOT', (-0.32, -0.42, 0.62), 0, tuple(CU + Vector((0, 0, 0.05))), 0.03, (1, 0.76, 0.44), angulo=math.radians(40), mezcla=0.6)
    L1.visible_camera = False
    e.valor(L1.data, 'energy', [(317.3, 5), (317.8, 11, 'e'), (320.68, 11), (320.78, 7, 'e'), (323.2, 7), (324.24, 7), (324.6, 1.2), (325.0, 0.8), (331, 0.0)])
    fondo = [(e.luna.data, 1700), (e.ventana.data, 13)]
    for d, v in fondo:
        e.valor(d, 'energy', [(317.3, v), (329.0, v * 0.8), (330.0, v * 0.07), (331.1, v * 0.05)])
    for o in list(s.objects):
        if o.type == 'LIGHT' and o.data.type == 'AREA' and (o.name not in (e.ventana.name, e.luz_puerta.name)) and (not o.data.animation_data) and (o.parent is None) and (o not in g.estrella):
            v = o.data.energy
            e.valor(o.data, 'energy', [(317.3, v), (324.2, v), (324.6, v * 0.6), (329.0, v * 0.6), (330.0, v * 0.05), (331.1, v * 0.04)])
    e.valor(e.luz_puerta.data, 'energy', [(317.3, 60), (328.7, 60), (328.9, 110, 'e'), (329.6, 60), (330.2, 7), (331.1, 5)])
    fa, fl, Lf = lampara((0.62, 0.4, 0), 0.62, 0, rot=0.6, semilla=4)
    e.camara([(317.2, dict(ve=(), l=(0.12, -0.5, 0.34), m=(CU.x - 0.03, CU.y, 0.085), l2=(-0.02, -0.46, 0.37), lente=34, f=4, foco=tuple(CU + Vector((0, -0.04, h))))), (320.62, dict(ve=(), l=(0.1, -0.88, 0.2), m=(-0.04, 0.0, 0.135), l2=(0.08, -0.84, 0.2), lente=33, f=4, foco=(-0.12, -0.05, 0.14))), (323.24, dict(ve=(), l=(0.1, -0.66, 0.17), m=(CU.x - 0.03, CU.y, 0.095), l2=(0.08, -0.56, 0.16), lente=38, f=4, foco=tuple(CU + Vector((0, -r, 0.04))))), (325.02, dict(ve=(), l=(-0.03, -1.0, 0.21), m=(0.09, 0.1, 0.15), l2=(0.0, -0.9, 0.22), m2=(0.14, 0.2, 0.185), lente=29, f=4.5, foco=(-0.1, -0.16, 0.12), foco2=(0.18, 0.12, 0.05), cambio=326.2)), (329.0, dict(ve=(), l=(0.02, -1.1, 0.3), m=(0.24, 0.6, 0.33), l2=(0.0, -1.45, 0.42), m2=(0.28, 0.8, 0.4), lente=27, f=5.6, foco=(0.2, 0.5, 0.2)))])

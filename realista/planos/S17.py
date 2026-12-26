from amiga import *
import oficina as Of
AJUSTES = dict(muestras=26)
SONIDOS = [(167.42, 'cuero', 0.3), (168.86, 'maleta', 0.5), (169.46, 'cuero_salto', 0.5), (170.6, 'libro_mesa', 0.45), (171.1, 'golpe_madera', 0.35), (171.34, 'golpe_madera', 0.35), (171.98, 'lentes', 0.4), (175.86, 'llama_baja', 0.35)]

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.6)
    F = e.f
    g = e.guante(loc=(-0.21, 0.02, 0.02), semilla=61)
    g.parche()
    a = amiga(e, loc=(0.24, 0.0, 0.02), semilla=62)
    H = 0.125
    g.suelo = [(169.5, H)]
    g.K['gira'] = [(1, -52.0, 's')]
    a.K['gira'] = [(1, 52.0, 's')]
    a.p(166.14, 'abierta', dobla=-6, rueda=-10, ant=3)
    a.a(166.7, 'relajada', rueda=10, dobla=12)
    a.p(167.44, 'abierta', gira=36, rueda=-14, z=0.045, ant=5)
    a.a(168.0, 'relajada', rueda=4, gira=58, z=0.02)
    g.a(166.8, dobla=18, rueda=8)
    g.p(167.5, 'relajada', z=0.0, dobla=26, ant=4)
    g.a(168.1, rueda=-6, dobla=8)
    g.a(168.32, 'plana', x=-0.345, y=-0.03, z=0.0, gira=-88, vuelca=-10, dobla=-46, rueda=0, ant=2, dur=0)
    g.p(168.9, 'plana', x=-0.215, dobla=-52, vuelca=-16, ant=8, dur=2)
    g.a(169.14, 'puno', x=-0.17, z=0.02, vuelca=10, dobla=20, ant=4, dur=1, dedos=50)
    g.p(169.46, 'relajada', x=-0.075, y=-0.03, z=0.21, vuelca=0, dobla=-6, gira=-40, ant=5, dur=0)
    g.p(169.6, 'abierta', z=H + 0.006, dobla=2, ant=2, dur=1)
    g.a(170.02, 'abierta', dobla=-10, rueda=-7, gira=-24, brillo=1.35)
    g.a(170.5, rueda=6, gira=-44)
    a.p(169.66, 'susto', rueda=-8, ant=3)
    a.a(170.02, 'plana', x=0.4, y=0.0, z=0.0, gira=88, vuelca=-12, dobla=-46, ant=1, dur=0)
    a.p(170.62, 'plana', x=0.318, ant=8, dur=2, dobla=-50)
    a.a(171.0, 'pinza', x=0.33, z=0.09, vuelca=-40, dobla=10, gira=70)
    g.p(171.12, 'uno', dobla=18, gira=-66, rueda=0, z=H + 0.012, ant=5, dur=1)
    g.p(171.24, z=H + 0.03, dobla=8, ant=1, dur=1)
    g.p(171.36, z=H + 0.01, dobla=22, ant=1, dur=1)
    g.a(171.8, 'uno', dobla=2, gira=-58)
    g.a(172.5, 'relajada', dobla=8, rueda=8, gira=-62)
    a.a(171.6, 'pinza', x=0.29, y=0.0, z=0.1, vuelca=-52, gira=84, dobla=4, ant=8, dur=0)
    a.a(171.98, 'pinza', x=0.262, z=0.045, vuelca=-58, ant=6, dur=0)
    a.p(172.32, 'abierta', x=0.345, z=0.05, vuelca=-10, gira=58, dobla=-4, ant=4, dur=3)
    a.a(172.75, 'relajada', rueda=-8, dobla=10, z=0.012)
    g.p(172.74, 'susto', dobla=-8, ant=3)
    g.a(173.2, 'relajada', dobla=14)
    g.a(173.98, rueda=-10, dobla=18, gira=-50)
    g.a(174.2, 'relajada', rueda=0, dobla=4, vida=0.1, ant=4, dur=2)
    a.a(174.2, 'relajada', rueda=0, dobla=4, vida=0.1, ant=4, dur=2)
    g.a(175.86, brillo=0.75, dedos=20, ant=30, dur=0)
    g.a(176.65, 'relajada', dobla=46, dedos=30, brillo=0.42, ant=18, dur=12)
    a.a(176.55, 'relajada', dobla=44, dedos=28, brillo=0.42, ant=16, dur=12)
    g.hornea()
    a.hornea()
    estela(e, g, ritmo=0.9)
    m = maleta()
    X = lambda f: min(-0.075, Vector(g.mat[f]['base'].translation).x + 0.135)
    e.mueve(m, loc=[(166.05, (-0.215, -0.03, 0)), (168.66, (-0.215, -0.03, 0)), (168.98, (-0.075, -0.03, 0), 'e'), (177.4, (-0.075, -0.03, 0))], rot=[(166.05, (0, 0, 14)), (168.66, (0, 0, 14)), (168.98, (0, 0, -4), 'e'), (169.46, (0, 0, -4)), (169.6, (0, 1.6, -4), 'e'), (169.8, (0, 0, -4))])
    visible(m, [(F(168.3), n)])
    G = 0.056
    li = Of.libro_cerrado(g=G, color=(0.03, 0.01, 0.01))
    e.mueve(li, loc=[(166.05, (0.262, 0.0, 0)), (170.36, (0.262, 0.0, 0)), (170.68, (0.18, 0.0, 0), 'e'), (177.4, (0.18, 0.0, 0))], rot=[(166.05, (0, 0, 70)), (170.36, (0, 0, 70)), (170.68, (0, 0, 82), 'e')])
    visible(li, [(F(170.02), n)])
    ga = Of.gafas((0, 0, 0))
    fin = (0.165, -0.015, G + 0.0232)
    en_mano(e, ga, lambda f: (tuple(Vector(a.yema(f)).lerp(Vector(a.yema(f, 'pulgar')), 0.5) + Vector((-0.055, -0.01, -0.004))) if f < F(171.86) else tuple((Vector(a.yema(f)).lerp(Vector(a.yema(f, 'pulgar')), 0.5) + Vector((-0.055, -0.01, -0.004))).lerp(Vector(fin), min(1, (f - F(171.86) + 1) / 4))), (0, 0, -46)), 166, 172.0, fin, (0, 0, -46))
    visible(ga, [(F(170.86), n)])
    fa, fl, Lf = lampara((0.045, 0.17, 0), 0.62, 10, rot=0.6, semilla=4, encendida=[(1, 1), (F(175.8), 1), (F(175.98), 0.45), (F(176.6), 0.1), (n, 0.07)])
    Lf.data.shadow_soft_size = 0.02
    e.valor(e.luz_puerta.data, 'energy', [(166.05, 60), (174.2, 60), (175.8, 52), (176.6, 40), (177.4, 40)])
    for q in e.relleno + [e.ventana, e.luna] + g.estrella + a.estrella:
        v = q.data.energy
        e.valor(q.data, 'energy', [(166.05, v), (174.2, v * 0.85), (175.8, v * 0.6), (176.02, v * 0.3, 'e'), (176.7, v * 0.16), (177.4, v * 0.16)])
    e.camara([(166.05, dict(ve=[g, a], l=(0.03, -0.92, 0.17), m=(0.02, 0.0, 0.115), l2=(0.02, -0.84, 0.165), lente=34, f=3.4, foco=(0.0, 0.0, 0.12), margen=(0.92, 0.88))), (168.28, dict(ve=[g], l=(-0.02, -0.88, 0.13), m=(-0.07, 0.0, 0.14), l2=(-0.05, -0.9, 0.19), m2=(-0.05, 0.0, 0.185), lente=34, f=3.4, foco=(-0.08, -0.03, 0.1), margen=(0.92, 0.9), golpes=[(169.6, 0.004)])), (170.02, dict(ve=[g, a], l=(0.1, -0.9, 0.2), m=(0.06, 0.0, 0.145), l2=(0.1, -0.84, 0.2), lente=36, f=3.6, foco=(0.05, -0.02, 0.12), margen=(0.94, 0.9))), (171.46, dict(ve=(), l=(0.02, -0.36, 0.135), m=(0.165, -0.01, 0.07), l2=(0.035, -0.32, 0.125), lente=42, f=4.0, foco=(0.16, -0.015, 0.075))), (173.1, dict(ve=[g, a], l=(0.05, -0.98, 0.18), m=(0.05, 0.05, 0.135), l2=(0.05, -0.72, 0.155), m2=(0.047, 0.1, 0.115), lente=36, f=3.4, foco=(0.05, 0.12, 0.08), margen=(0.95, 0.92), curva='s'))])

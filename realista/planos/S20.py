from amiga import *
AJUSTES = dict(muestras=26)
SONIDOS = [(212.48, 'cuero', 0.3), (213.3, 'cuero', 0.4), (215.1, 'entra_cueva', 0.4), (215.58, 'eco', 0.45, 'D3'), (217.1, 'latido', 0.65, 'D4'), (217.7, 'latido', 0.7, 'F#4'), (218.9, 'latido', 0.6, 'D3'), (219.88, 'latido', 0.4, 'A3'), (220.38, 'latido', 0.4, 'D4'), (220.82, 'latido', 0.45, 'A3'), (222.1, 'cuero', 0.35), (223.58, 'alma_sale', 0.6), (223.98, 'cae_cuero', 0.6), (224.04, 'eco', 0.35, 'F#4')]

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.5)
    F = e.f
    g = e.guante(loc=(-0.1, -0.02, 0.03), semilla=91)
    g.parche()
    a = amiga(e, loc=(0.21, 0.04, 0.02), semilla=92)
    g.K['gira'] = [(1, 150.0, 's')]
    a.K['gira'] = [(1, 56.0, 's')]
    a.p(211.7, 'uno', rueda=6, z=0.04, ant=4)
    a.p(212.1, 'uno', rueda=-8, ant=3)
    a.p(212.5, 'senala', x=0.185, y=-0.01, z=-0.005, gira=84, vuelca=-66, dobla=16, rueda=0, ant=5, dur=1)
    a.p(212.72, 'senala', x=0.165, ant=2)
    a.p(212.98, 'senala', x=0.185, ant=3)
    a.a(213.6, 'relajada', x=0.22, y=0.04, z=0.02, vuelca=0, gira=52, dobla=8)
    g.p(211.7, 'relajada', gira=130, dobla=10, ant=4)
    g.p(212.54, 'susto', gira=150, dobla=-6, rueda=-6, ant=3)
    g.a(212.95, 'pecho', gira=176, dobla=8, rueda=0)
    g.p(213.32, 'susto', z=0.075, dobla=-12, gira=184, brillo=1.7, ant=3, dur=2)
    g.a(213.9, 'pecho', dobla=20, z=0.04, brillo=1.2, ant=8)
    g.a(214.62, 'relajada', gira=372, vuelca=-74, dobla=6, rueda=0, z=0.075, y=0.0, x=-0.1, brillo=1.9, ant=9, dur=2)
    g.a(215.3, vuelca=-80, z=0.085, ant=8, dur=0)
    g.a(218.3, 'relajada', gira=380, dobla=0, z=0.05, x=-0.12, ant=1, dur=0, brillo=0.8)
    g.p(218.96, 'abierta', gira=364, dobla=-16, z=0.095, vuelca=-6, brillo=0.8, ant=4, dur=2)
    g.p(219.28, 'pecho', dobla=14, brillo=2.3, z=0.075, ant=2, dur=1)
    g.p(219.62, 'abierta', dobla=-8, brillo=1.0, z=0.095, ant=4, dur=0)
    g.p(220.22, 'uno', dobla=-4, brillo=2.3, z=0.1, ant=2, dur=0)
    g.p(220.38, 'dos', ant=2, dur=0)
    g.p(220.54, 'tres', ant=2, dur=0)
    g.p(220.74, 'abierta', dobla=-10, brillo=1.1, ant=3, dur=0)
    g.p(221.16, 'susto', dobla=-18, brillo=2.6, z=0.125, ant=2, dur=2)
    g.a(221.44, 'abierta', dobla=-6, brillo=1.1, z=0.095, ant=5, dur=0)
    g.a(221.7, 'relajada', gira=340, dobla=8, z=0.07, vuelca=0)
    g.a(221.98, 'abierta', x=-0.1, z=0.045, gira=330, dobla=16, vuelca=0, ant=1, dur=0, brillo=1)
    g.p(222.16, 'abierta', gira=182, dobla=22, ant=5, dur=1)
    g.p(222.46, indice=26, ant=2)
    g.p(222.62, medio=26, ant=2)
    g.p(222.78, anular=26, ant=2)
    g.p(222.94, menique=26, ant=2)
    g.a(223.3, 'relajada', indice=0, medio=0, anular=0, menique=0, gira=186, dobla=10, z=0.05, ant=6, dur=2, brillo=1.3)
    g.p(223.52, 'susto', hincha=0.5, dobla=-14, z=0.085, brillo=2.0, ant=3, dur=0)
    g.p(223.64, 'triste', ant=2, dur=1, modo='l', vacio=1, hincha=0, brillo=0, vida=0)
    g.p(223.8, ant=1, dur=2, modo='l', gira=196, vuelca=84, z=-0.088, dobla=0, dedos=8, abre=6, pulgar=4, rueda=0)
    a.p(223.64, 'susto', x=0.24, gira=40, ant=2)
    a.a(224.3, 'relajada', dobla=26, gira=50)
    g.hornea()
    a.hornea()
    estela(e, g, ritmo=1.0, extra=[(223.6, 40, 1)])
    for L in g.estrella:
        e.valor(L.data, 'energy', [(e.ini, L.data.energy), (223.56, L.data.energy), (223.7, L.data.energy * 0.25, 'e')])
    I, cav = interior(e, (0, 40, 0), 16)
    LAT = (217.1, 217.7)

    def ca(f):
        t = (f - F(215.0)) / 24
        r = 0.0085 * (1 - 0.55 * suave(min(1, max(0, (t - 1.2) / 0.8))))
        w = t * 3.2
        sube = 0.0025 * sum((math.exp(-((f - F(q) - 2) / 3.2) ** 2) for q in LAT))
        return I(r * math.sin(w), 0.116 + 0.012 * math.exp(-t * 2.2) + r * 0.4 * math.cos(w), 0.003 + 0.005 * math.sin(w * 0.6) + sube)
    lat = lambda f: 0.62 + 0.38 * suave(min(1, max(0, (f - F(215.5)) / 3))) + sum((1.05 * math.exp(-max(0, f - F(q)) / 5.0) * (1 if f >= F(q) else 0) for q in LAT))
    alma(e, ca, 17, energia=5.5, fuerza=lambda f: lat(f) if F(214.9) <= f < F(218.7) else 0.0, cola=0.9)
    polvo(320, I(0, 0.11, 0), (0.5, 1.2, 0.28), 0.0022, (0.012, 0.022, 0.008))
    alma(e, lambda f: tuple(g.mat[f]['base'] @ Vector((0.004 * math.sin(f * 0.5), 0.082 + 0.004 * math.cos(f * 0.4), 0))), 1.7, energia=0.1, fuerza=lambda f: 1.0 if F(214.3) <= f < F(215.12) else 0.0, cola=0.5, brillo=9)
    b0 = Vector(g.boca[F(223.52) - 1])
    p0 = Vector(g.mat[F(223.52)]['base'] @ Vector((0, 0.05, 0)))

    def fu(f):
        t = max(0, (f - F(223.56)) / 24)
        k = 1 - math.exp(-t * 7)
        q = Vector((-0.08, -0.085, 0.185))
        m = p0.lerp(q, k) + Vector((0.055 * math.sin(math.pi * min(1, t / 0.42)), -0.02 * math.sin(math.pi * min(1, t / 0.42)), 0))
        baja = suave(min(1, max(0, (t - 0.62) / 0.45)))
        m += Vector((-0.012 * baja, 0, -0.052 * baja))
        return tuple(m + Vector((0.003 * math.sin(t * 5), 0, 0.004 * math.sin(t * 3.6))))
    alma(e, fu, 2.6, energia=0.55, fuerza=lambda f: 1.0 + 1.2 * math.exp(-(f - F(223.56)) / 4) if f >= F(223.56) else 0.0, cola=1.6, brillo=10)
    PU = Vector((0.475, 3.8, 1.03))
    LL = ((218.92, 219.26), (219.86, 220.2), (220.8, 221.14))

    def baja(f):
        t = e.ini + (f - 1) / 24
        i = 0 if t < 219.5 else 1 if t < 220.5 else 2
        a_, b_ = LL[i]
        u = min(1, max(0, (t - a_) / (b_ - a_)))
        q = Vector(g.mat[min(n, f)]['base'] @ Vector((0, 0.09, 0.02)))
        return tuple(PU.lerp(q, u) + Vector((0.1 * math.sin(math.pi * u) * (1, -1, 1)[i], 0, 0.16 * math.sin(math.pi * u))))
    alma(e, baja, 8, energia=0.9, fuerza=lambda f: 1.2 if any((F(a_) <= f <= F(b_) for a_, b_ in LL)) else 0.0, cola=2.0, brillo=10)
    P = [(211.5, 60), (218.84, 60), (218.92, 210, 'e'), (219.18, 120)]
    for t in (219.88, 220.82):
        P += [(t - 0.04, 95), (t + 0.06, 220, 'e'), (t + 0.38, 100)]
    e.valor(e.luz_puerta.data, 'energy', P + [(222.0, 64)])
    fa, fl, Lf = lampara((0.44, 0.36, 0), 0.62, 7, rot=0.6, semilla=4)
    Lf.data.shadow_soft_size = 0.02
    B = Vector(g.boca[F(215.04) - 1])
    e.camara([(211.5, dict(ve=[g, a], l=(0.04, -0.82, 0.2), m=(0.05, 0.0, 0.155), l2=(0.02, -0.7, 0.19), lente=36, f=3.2, foco=(-0.08, -0.03, 0.16), margen=(0.94, 0.92))), (214.48, dict(ve=(), l=(B.x + 0.03, B.y - 0.34, B.z + 0.07), m=(B.x, B.y + 0.05, B.z + 0.05), l2=(B.x + 0.002, B.y - 0.034, B.z + 0.006), m2=(B.x - 0.004, B.y + 0.1, B.z + 0.012), lente=34, f=4.5, foco=(B.x, B.y + 0.01, B.z), curva='e')), (215.1, dict(ve=(), l=I(-0.005, 0.03, 0.004), m=I(-0.002, 0.15, 0.002), l2=I(-0.001, 0.074, 0.004), m2=I(0.0, 0.15, 0.003), lente=17, lente2=20, f=8, foco=I(0, 0.12, 0.002), tiembla=0.002, golpes=[(217.1, 0.05), (217.7, 0.06)])), (218.5, dict(ve=[g], l=(-0.2, -0.74, 0.09), m=(0.1, 0.8, 0.44), l2=(-0.17, -0.62, 0.08), m2=(0.12, 0.9, 0.47), lente=25, f=4, foco=(-0.1, 0.0, 0.17), con=[(0.0, 3.9, 1.05), (0.95, 3.9, 1.05)], margen=(0.95, 0.94))), (221.92, dict(ve=(), l=(-0.03, -0.52, 0.19), m=(-0.095, -0.01, 0.165), l2=(-0.045, -0.45, 0.19), lente=38, f=3.4, foco=(-0.09, -0.05, 0.18))), (223.42, dict(ve=(), l=(-0.02, -0.66, 0.17), m=(-0.06, -0.04, 0.105), l2=(-0.03, -0.54, 0.15), m2=(-0.07, -0.05, 0.085), lente=36, f=3.6, foco=(-0.09, -0.04, 0.14), golpes=[(223.98, 0.003)]))])

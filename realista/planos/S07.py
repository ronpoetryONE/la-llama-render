from cosas import *
AJUSTES = dict(muestras=24)
SONIDOS = [(53.36, 'cuero', 0.4), (54.26, 'puntada', 0.5, 'A4'), (54.72, 'puntada', 0.4, 'F#4'), (54.92, 'puntada', 0.4, 'E4'), (55.04, 'puntada', 0.4, 'D4'), (55.24, 'cae_cuero', 0.5), (57.14, 'hueco', 0.5), (58.32, 'eco', 0.45, 'D4'), (58.54, 'eco', 0.35, 'B3'), (60.74, 'cuerda_grave', 0.45, 'D2'), (60.96, 'cae_cuero', 0.35), (62.02, 'cuerdas_suben', 0.6), (63.18, 'salto', 0.5)]

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.55)
    vela(e, (-0.52, 0.02, 0), 0.058, energia=14)
    F = e.f
    g = e.guante(loc=(-0.12, -0.02, 0.05), semilla=4, vejez=[(1, 1), (e(57.5), 1), (e(57.6), 0), (n + 1, 0)])
    g.parche()
    g.p(53.3, 'relajada', gira=172, dobla=20, brillo=0.6, ant=1)
    g.p(53.64, 'puno', dobla=4, z=0.075, brillo=1.0, ant=5)
    g.a(54.12, dobla=0, rueda=-4)
    g.p(54.28, 'abierta', gira=184, dobla=-4, rueda=5, ant=2, dur=1)
    g.p(54.74, rueda=-3, ant=2, dur=1)
    g.p(54.94, rueda=4, ant=2, dur=1)
    g.p(55.06, rueda=-3, ant=2, dur=1)
    g.p(55.27, 'susto', vuelca=6, z=0.09, ant=1, dur=2)
    g.a(55.9, vuelca=4)
    g.a(56.6, 'relajada', dobla=16, vuelca=0, rueda=-14)
    g.a(57.05, dobla=30, z=0.075)
    g.p(59.9, 'susto', dobla=4, rueda=0, z=0.08, ant=1)
    g.p(60.28, 'toma', dobla=14, pulgar=58, rueda=10, ant=4)
    g.p(60.74, 'relajada', pulgar=96, medio=4, anular=6, rueda=14, dobla=10, ant=4)
    g.a(60.9, rueda=16)
    g.p(61.02, 'triste', rueda=4, dobla=26, pulgar=40, ant=1)
    g.a(61.7, dobla=30, z=0.055)
    g.a(62.02, 'relajada', gira=60, dobla=8, x=0.05, y=0.02, z=0.06, ant=4, dur=0)
    g.p(62.1, 'llama', gira=8, dobla=-6, ant=3)
    g.a(62.95, 'puno', dobla=38, z=-0.03, x=0.1, y=0.05, dedos=60, dur=0, ant=10)
    g.p(63.22, 'senala', dobla=8, vuelca=-16, z=0.2, y=0.4, x=0.22, ant=3, dur=0, modo='l')
    g.a(63.44, 'abierta', indice=-10, abre=8, z=0.62, y=1.15, x=0.33, vuelca=-22, dobla=4, ant=4, dur=3)
    g.a(63.95, z=0.7, y=1.32, dedos=-8, vuelca=-20, brillo=1.6)
    g.a(64.2, z=0.66, y=1.3, dur=0, ant=3)
    g.hornea()
    estela(e, g, ritmo=2.0, extra=[(63.2, 40, 1)])
    f0 = F(55.24)
    pg = lambda f: suave((f - F(60.46)) / 6) if f < F(60.96) else max(0, 1 - (f - F(60.96)))
    la = lambda f: 0.012 + 0.062 * min(1, (f - f0) / 4) if f < F(60.36) else 0.074 * (1 - suave((f - F(60.36)) / 8)) + 0.004 if f < F(60.96) else 0.004 + 0.07 * min(1, (f - F(60.96)) / 4)
    d, so, ba = g.corta('menique', f0, largo=la, pega=pg)
    h = hilo(e, lambda f: cuelga(so(f), ba(f) if f >= f0 else so(f) + Vector((0, 0, -0.001)), max(0.002, la(f) * 1.02)), radio=0.0004, brillo=1.2)
    visible(h, [(f0, n)])
    mp = mat('PuntSuelta', (0.9, 0.55, 0.2), 0.4, emision=(1, 0.42, 0.1), fuerza=2.4)
    for i, t in enumerate((54.26, 54.72, 54.92, 55.04)):
        P = np.array(so(F(t))) + np.array((0.004 * (i - 1.5), -0.006, 0.004))
        mo = [torno([(0, -0.0021), (0.0004, -0.0016), (0.0004, 0.0016), (0, 0.0021)], mp, 8, 'Pt')]
        q = rafaga(e, mo, 3, None, t, vel=((-0.35, 0.2), (-0.5, -0.15), (0.5, 1.1)), rep=[tuple(P + np.array((j * 0.002, 0, 0))) for j in range(3)], semilla=30 + i, radio=0.001)
        [visible(z, [(F(t), n)]) for z in q]
    I, cav = interior(e, (0, 40, 0), 16)
    K = [(57.05, I(-0.026, 0.165, 0.0)), (57.5, I(-0.02, 0.12, 0.002)), (58.05, I(-0.004, 0.098, 0.004)), (58.34, I(-0.01, 0.15, 0.002), 'b'), (58.5, I(-0.01, 0.152, 0.002)), (58.66, I(0.01, 0.157, 0.002), 'b'), (59.02, I(0.01, 0.158, 0.002)), (59.14, I(0.004, 0.112, 0.004), 'b')]

    def ca(f):
        t = (f - F(59.14)) / 24
        if t <= 0:
            return e.curva(K, f)
        w = t * 8.5
        r = 0.0105 * min(1, t * 4)
        return I(0.004 + r * math.sin(w), 0.112 + r * 0.5 * math.cos(w) - 0.005, 0.004 + 0.006 * math.sin(w * 0.5))
    alma(e, ca, 16)
    po = polvo(240, I(0, 0.11, 0), (0.5, 1.1, 0.28), 0.0022, (0.01, 0.02, 0.008))
    e.valor(e.luz_puerta.data, 'energy', [(53.2, 60), (61.95, 60), (62.1, 120, 'b'), (64.2, 120)])
    S1 = so(F(55.0))
    S2 = so(F(60.5))
    c0 = Vector((-0.12, -0.02, 0.16))
    e.camara([(53.2, dict(l=(-0.02, -0.54, 0.13), m=(-0.14, 0.0, 0.16), l2=(-0.03, -0.48, 0.135), lente=34, f=3.2, foco=(-0.12, -0.03, 0.17))), (54.14, dict(ve=(), l=(S1.x - 0.1, S1.y - 0.26, S1.z + 0.03), m=(S1.x + 0.012, S1.y, S1.z - 0.004), l2=(S1.x - 0.09, S1.y - 0.235, S1.z + 0.015), m2=(S1.x + 0.012, S1.y, S1.z - 0.022), lente=40, f=4.0, foco=tuple(S1))), (56.3, dict(ve=(), l=(S1.x - 0.14, S1.y - 0.24, S1.z + 0.05), m=tuple(S1), l2=(S1.x - 0.035, S1.y - 0.055, S1.z + 0.022), lente=36, f=4.0, foco=tuple(S1), curva='e')), (57.1, dict(ve=(), l=I(-0.004, 0.052, 0.003), m=I(-0.004, 0.16, 0.002), l2=I(-0.001, 0.078, 0.003), lente=17, lente2=19, f=8, foco=I(-0.004, 0.14, 0.002), tiembla=0.002)), (59.86, dict(l=(-0.1, -0.5, 0.12), m=(-0.12, 0.0, 0.16), l2=(-0.105, -0.44, 0.125), lente=36, f=3.4, foco=(-0.12, -0.03, 0.16))), (61.98, dict(l=(0.02, -0.86, 0.03), m=(0.34, 1.4, 0.62), l2=(0.06, -0.7, 0.05), m2=(0.4, 1.6, 0.7), lente=22, f=5.6, foco=(0.1, 0.1, 0.2), foco2=(0.33, 1.3, 0.8), con=[(0.0, 3.9, 1.05), (0.95, 3.9, 1.05)], abre=1.5))])

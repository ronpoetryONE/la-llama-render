from cosas import *
AJUSTES = dict(muestras=22)
SONIDOS = [(14.6, 'carretes_cadena', 0.6), (16.44, 'pizz', 0.5, 'D3'), (17.0, 'estallido_botones', 0.8), (17.02, 'pizz_acorde', 0.6, 'G3'), (19.16, 'carrete', 0.55), (19.46, 'carrete', 0.6), (19.68, 'carrete', 0.75), (20.05, 'boton_gira', 0.35)]

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.7)
    K = 0.052
    tronco = [(-0.86 + K * i, -0.02 + 0.035 * math.sin(i * 0.42)) for i in range(17)]
    t_ = lambda i: 14.45 + i * (16.44 - 14.45) / 16.5
    fichas(e, tronco, 0, velocidad=t_)
    ux, uy = tronco[-1]
    ramas = []
    for sg in (-1, 1):
        r = [(ux + 0.05 * math.cos(a) * (j + 1) * 1.0, uy + sg * (0.04 * (j + 1) - 0.0016 * (j + 1) ** 2)) for j, a in enumerate([0.55, 0.45, 0.38, 0.32, 0.26])]
        fichas(e, r, 0, velocidad=lambda j: 16.46 + j * 0.105)
        ramas.append(r)
    ult = [(0.62, -0.16), (0.672, -0.15), (0.724, -0.135)]
    fu = fichas(e, ult, 0, colores=[(0.55, 0.1, 0.07), (0.75, 0.52, 0.18), (0.1, 0.2, 0.32)], velocidad=lambda i: (19.16, 19.46, 19.68)[i], giro_final=64)
    bx = (0.245, -0.02)
    ba = bandeja((*bx, 0), 4)
    e.mueve(ba, rot=[(14.6, (0, 0, 4)), (16.97, (0, 0, 4)), (17.1, (0, 16, 10), 'f'), (17.34, (0, 0, 13), 'e'), (17.42, (0, 3, 13), 'f'), (17.52, (0, 0, 13), 'e')], loc=[(14.6, (*bx, 0)), (16.97, (*bx, 0)), (17.1, (bx[0] + 0.03, bx[1], 0.022), 'f'), (17.34, (bx[0] + 0.055, bx[1], 0), 'e')])

    def ti(f):
        t = (f - e.f(17.0)) / 24
        if t < 0:
            return 0
        return min(t, 0.2) * 1.0 + max(0, min(t, 2.12) - 0.2) * 0.115 + max(0, t - 2.12) * 1.0
    moldes = [boton(0.0062, (0.72, 0.6, 0.42)), boton(0.0055, (0.5, 0.06, 0.04)), boton(0.007, (0.1, 0.16, 0.24), 2), boton(0.005, (0.8, 0.76, 0.66)), boton(0.0058, (0.62, 0.4, 0.12), 2)]
    m_ = bronce(0.2, (0.8, 0.52, 0.2))
    moldes.append(torno([(0, 0.0002), (0.005, 0.0006), (0.006, 0.0014), (0.0052, 0.0022), (0.002, 0.0026), (0, 0.0026)], m_, 26, 'BotonOro'))
    rnd = random.Random(6)
    rep = [(bx[0] + rnd.uniform(-0.088, 0.088), bx[1] + rnd.uniform(-0.064, 0.064), 0.005 + rnd.random() * 0.018) for _ in range(330)]
    rafaga(e, moldes, 330, None, 17.0, vel=((-0.75, 0.95), (-0.95, 0.62), (1.0, 2.75)), tiempo=ti, rep=rep, semilla=5)
    g = e.guante(loc=(-0.86, 0.1, 0.045), semilla=5)
    g.p(14.62, 'susto', gira=170, rueda=0, ant=1)
    g.a(15.05, 'relajada', x=-0.62, rueda=30, dobla=6, z=0.07, gira=184, dur=0)
    g.p(15.32, 'llama', x=-0.46, z=0.03, dobla=36, rueda=12)
    g.p(15.72, 'relajada', x=-0.3, z=0.085, rueda=34, dobla=4)
    g.p(16.02, 'llama', x=-0.16, z=0.03, dobla=38, rueda=10)
    g.p(16.44, 'susto', x=-0.03, z=0.1, rueda=-18, dobla=-6)
    g.p(16.7, gira=150, rueda=8)
    g.p(16.92, 'pecho', gira=190, dobla=10, x=0.02)
    g.p(17.04, 'susto', x=0.03, y=0.16, z=0.1, vuelca=20, rueda=-20, gira=180, ant=3)
    g.a(17.6, 'abierta', vuelca=2, rueda=4, z=0.13, dobla=-10, x=0.1, y=0.1)
    g.a(18.18, dobla=4, rueda=-8, gira=196, indice=10)
    g.a(18.8, 'relajada', rueda=6, dobla=-4)
    g.a(19.12, 'llama', x=0.7, y=-0.02, z=0.03, gira=192, dobla=14, rueda=-6, vuelca=0, dur=0)
    g.p(19.5, 'plana', x=0.765, z=0.012, dobla=22, ant=4)
    g.p(19.7, 'susto', z=0.055, x=0.79, vuelca=10, dobla=-6)
    g.a(20.25, 'triste', dobla=38, vuelca=0, z=0.028)
    g.hornea()
    estela(e, g)
    for i, (x, y) in enumerate(ult):
        polvareda(e, e.f((19.16, 19.46, 19.68)[i]) + 4, (x + 0.03, y, 0), n=30, fuerza=0.2, semilla=40 + i)
    polvareda(e, e.f(17.0), (bx[0], bx[1], 0.02), n=90, fuerza=0.5, semilla=9, dura=70)
    ga = luz('AREA', (0.1, 0.42, 0.62), 0, (0.25, -0.05, 0.22), 0.25, (0.62, 0.76, 1))
    ga.visible_camera = False
    e.valor(ga.data, 'energy', [(14.6, 0), (16.98, 0), (17.15, 5.5), (19.0, 5.5), (19.1, 0, 'h')])
    e.camara([(14.6, dict(abre=1.45, con=[lambda f: (-0.86 + 0.052 * ((f - 1) / 24 - (14.45 - 14.6)) / ((16.44 - 14.45) / 16.5) + 0.1, -0.02, 0.0)], l=(-0.86, -0.62, 0.12), m=(-0.7, 0.0, 0.075), l2=(-0.04, -0.62, 0.12), m2=(0.06, 0.0, 0.075), lente=27, f=3.2, curva='l', foco=(-0.72, 0.02, 0.06), foco2=(0.02, 0.02, 0.06), golpes=[(16.44, 0.004)])), (16.96, dict(l=(0.36, -0.6, 0.075), m=(0.235, 0.02, 0.2), l2=(0.13, -0.52, 0.115), m2=(0.225, 0.02, 0.215), lente=25, f=3.6, foco=(0.12, 0.1, 0.2), golpes=[(17.0, 0.012)])), (19.1, dict(abre=1.5, con=[(0.62, -0.17, 0), (0.78, -0.13, 0)], l=(0.48, -0.58, 0.1), m=(0.7, -0.1, 0.08), l2=(0.505, -0.54, 0.1), lente=33, f=3.2, foco=(0.69, -0.14, 0.04), golpes=[(19.24, 0.002), (19.54, 0.002), (19.8, 0.004)]))])

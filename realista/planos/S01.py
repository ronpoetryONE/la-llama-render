from cosas import *
AJUSTES = dict(muestras=22)
SONIDOS = [(0.6, 'pizz', 0.45, 'D4'), (1.3, 'pizz', 0.45, 'F#4'), (2.0, 'pizz', 0.45, 'A4'), (3.05, 'pizz', 0.5, 'B4'), (4.12, 'aire_entra', 0.35), (4.9, 'cuero', 0.4), (5.28, 'cuero', 0.2), (6.26, 'cuenco', 0.6, 'D3'), (8.2, 'temblor', 0.45), (13.08, 'toque', 0.4), (13.4, 'carrete', 0.6)]

def fila(t):
    return None

def construir(s, n):
    e = Escena(s, n)
    taller(e)
    g = e.guante(loc=(-0.1, -0.05, 0), mesa=0, semilla=1)
    g.K['vacio'] = [(1, 1.0, 's')]
    g.K['vida'] = [(1, 0.0, 's')]
    g.K['brillo'] = [(1, 0.0, 's')]
    g.K['vuelca'] = [(1, 84.0, 's')]
    g.K['z'] = [(1, -0.088, 's')]
    g.K['gira'] = [(1, 196.0, 's')]
    g.K['dedos'] = [(1, 8.0, 's')]
    g.p(4.12, brillo=0.75, ant=1, dur=6, modo='s')
    g.p(4.16, vacio=0.93, hincha=0.35, ant=2, dur=5)
    g.a(4.55, hincha=0.05, ant=6, dur=2)
    g.p(4.9, 'relajada', vacio=0, vida=1, brillo=1.25, vuelca=0, z=0.085, gira=176, dobla=6, hincha=0, ant=8, dur=4)
    g.p(5.28, 'abierta', gira=120, ladea=-26, rueda=-14, z=0.1, dobla=4)
    g.a(5.75, yema=8, ladea=-30, x=-0.08)
    g.a(6.15, 'llama', gira=215, ladea=0, rueda=10, x=0.105, y=-0.05, z=0.045, medio=20, ant=7, dur=0)
    g.p(6.27, medio=-58, ant=2, dur=1)
    g.p(6.75, 'susto', x=0.03, z=0.1, gira=196, rueda=-6)
    g.a(7.35, 'relajada', dobla=18, gira=226, rueda=6, x=0.02)
    g.a(7.85, dobla=26, gira=214)
    g.p(8.22, 'susto', z=0.15, x=-0.03, dobla=-14, gira=150)
    g.a(8.9, 'relajada', z=0.12, dobla=8, gira=60, y=-0.03)
    g.a(9.6, dobla=14, gira=30)
    g.p(10.64, 'abierta', dobla=-6, z=0.14)
    g.a(11.3, 'relajada', x=-0.12, gira=20, z=0.11, dobla=20)
    g.a(12.38, x=-0.2, z=0.1, gira=-40)
    g.apunta(13.0, (-0.31, 0.02, 0.05), x=-0.235, y=-0.045, z=0.055, ant=10, dur=0)
    g.p(13.12, y=-0.022, x=-0.255, ant=2, dur=1)
    g.p(13.42, 'susto', vuelca=8, dobla=-10, x=-0.2, y=-0.1, z=0.1, gira=60)
    g.a(14.1, 'relajada', gira=20, dobla=8, vuelca=0)
    g.hornea()
    estela(e, g, extra=[(4.9, 50, 1), (8.2, 20, 1)])
    e.titulo = [letras(e, dicho('T1'), 0.058, (0, -0.38, 0.235), palabras=(0.6, 0.95, 1.3), sale=(3.4, 3.98)), letras(e, dicho('T2'), 0.036, (0, -0.38, 0.178), palabras=(1.65, 2.0, 2.35, 2.7, 3.05), sale=(3.45, 4.05))]
    for o in e.titulo:
        visible(o, [(1, e(4.1))])
    e.soga(lambda f: tuple(g.puno(f)), lambda f: (0.287, -0.2 + 0.02, 0.18 - min(0.178, max(0, (f - e.f(3.5)) / 14) ** 2 * 0.18)) if f < e.f(3.5) + 20 else (0.287, -0.18, 0.002), 0.46, k=34, brillo=1.4)
    cu = cuenco((0.165, 0.02, 0), 0.06)
    cu.rotation_mode = 'XYZ'
    for f in range(e(6.27), e(8.6)):
        t = (f - e(6.27)) / 24
        cu.rotation_euler = (math.radians(1.6) * math.sin(t * 34) * math.exp(-t * 1.8), math.radians(1.2) * math.cos(t * 31) * math.exp(-t * 1.8), 0)
        cu.keyframe_insert('rotation_euler', frame=f)
    P = [(-0.31 + 0.0, 0.02)]
    a = math.pi * 0.5
    for i in range(34):
        a = math.pi * 0.5 - 0.85 * math.sin(i * 0.19) * 1.25
        P.append((P[-1][0] + 0.046 * math.cos(a) * (1 if i > 0 else 1), P[-1][1] + 0.046 * math.sin(a) * 0.62))
    P = [(-0.31 + 0.047 * i, 0.05 + 0.13 * math.sin(i * 0.33)) for i in range(26)]
    fs = fichas(e, P, 13.4, cada=0.055)
    if True:
        t0 = e.f(8.2)
        for i, (o, t) in enumerate(fs[:]):
            b = o.location.copy() if not o.animation_data else None
            for k in range(0, 9):
                f = t0 + int(i * 0.12) + k
                z = 0.01 * math.sin(math.pi * k / 8) * (1 + 0.5 * math.sin(i * 2.1)) if k < 8 else 0
                o.location = (P[i][0], P[i][1], z)
                o.keyframe_insert('location', frame=f)
            o.location = (P[i][0], P[i][1], 0)
            o.keyframe_insert('location', frame=1)
            o.keyframe_insert('location', frame=t0 - 1)
    for i in range(14):
        polvareda(e, e.f(8.2) + i // 4, (-0.3 + 0.09 * i, 0.02 + 0.12 * math.sin(i * 0.65), 0), n=26, fuerza=0.22, semilla=20 + i, dura=54)
    polvo(120, (0, -0.1, 0.25), (0.9, 0.7, 0.4), 0.0005, (0.008, 0.006, 0.006))
    lt = luz('AREA', (0, -0.55, 0.3), 0.0, (0, 0, 0.1), 0.3, (1, 0.62, 0.3))
    e.valor(lt.data, 'energy', [(0, 0), (0.5, 0), (2.2, 0.9), (3.4, 0.9), (4.1, 0, 'e')])
    for q in e.relleno + [e.luna, e.ventana]:
        v = q.data.energy
        e.valor(q.data, 'energy', [(0, v * 0.05), (3.3, v * 0.12), (5.0, v)])
    e.valor(e.luz_puerta.data, 'energy', [(0, 0), (3.0, 8), (5.0, 60)])
    e.camara([(0, dict(ve=(), l=(0, -0.93, 0.205), m=(0, -0.38, 0.208), l2=(0, -0.87, 0.205), lente=40, foco=(0, -0.38, 0.205), f=2.2)), (3.72, dict(con=[(-0.22, 0.05, 0.0)], l=(0.13, -0.5, 0.075), m=(-0.07, -0.03, 0.045), l2=(0.1, -0.46, 0.085), m2=(-0.08, -0.04, 0.13), lente=30, foco=(-0.09, -0.05, 0.04), foco2=(-0.09, -0.05, 0.15), f=2.8)), (6.02, dict(con=[(0.165, -0.06, -0.005), (0.24, 0.02, 0.05)], l=(0.06, -0.6, 0.115), m=(0.105, 0.0, 0.125), l2=(0.07, -0.56, 0.12), lente=34, foco=(0.13, -0.02, 0.07), f=3.5)), (8.05, dict(con=[(-0.31, 0.03, 0), (0.3, 0.1, 0)], l=(-0.42, -0.7, 0.19), m=(0.02, 0.06, 0.11), l2=(-0.36, -0.66, 0.18), lente=28, foco=(-0.05, -0.02, 0.14), foco2=(-0.02, 0.06, 0.03), cambio=8.6, f=3.2, golpes=[(8.2, 0.008)])), (10.35, dict(con=[(-0.3, 0.05, 0), (-0.21, 0.1, 0.0)], l=(-0.52, -0.1, 0.135), m=(0.2, 0.08, 0.05), l2=(-0.47, -0.09, 0.12), lente=27, foco=(-0.24, 0.05, 0.04), foco2=(0.1, 0.05, 0.04), cambio=10.62, f=4.0)), (12.05, dict(con=[(-0.33, 0.05, 0), (-0.2, 0.09, 0)], l=(-0.44, -0.5, 0.15), m=(-0.27, 0.01, 0.1), l2=(-0.42, -0.46, 0.14), lente=34, foco=(-0.28, 0.02, 0.06), f=3.5))])

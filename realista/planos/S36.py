from umbral import *
AJUSTES = dict(muestras=28)
SONIDOS = [(438.6, 'nudo_aprieta', 0.5), (439.34, 'cuerda_tensa', 0.45, 'D4'), (439.74, 'peldano', 0.5, 'D4'), (440.34, 'peldano', 0.5, 'E4'), (440.64, 'peldano', 0.45, 'F#4'), (441.3, 'peldano', 0.55, 'A4'), (442.22, 'peldano', 0.6, 'B4'), (442.8, 'puerta_luz', 0.4)]

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.5, noche=(0.2, 0.27, 0.46))
    F = e.f
    P = [peldano(i) for i in range(12)]
    g = e.guante(loc=tuple(P[5]), semilla=231, mesa=None)
    g.parche()
    g.K['gira'] = [(1, -24.0, 's')]
    g.p(438.12, 'relajada', dobla=12, ant=6)
    g.p(438.6, 'puno', dobla=26, ant=6, dur=0, brillo=1.8)
    g.p(438.8, 'puno', dobla=18, ladea=-8, ant=3)
    g.a(439.1, 'pecho', dobla=14, ladea=0)
    g.p(439.38, 'relajada', dobla=-10, ladea=8, z=P[5].z + 0.02, ant=3)
    g.a(439.46, 'relajada', x=P[5].x, y=P[5].y, z=P[5].z, gira=0, dobla=16, ladea=0, ant=1, dur=0, brillo=1.2)
    for t, i, la in ((439.74, 6, 8), (440.34, 7, -8), (440.64, 8, 7), (441.3, 9, -7), (442.22, 10, 4)):
        g.p(t - 0.09, 'relajada', y=(P[i - 1].y + P[i].y) / 2, z=P[i].z + 0.055, dobla=-14, rueda=la, ant=4, dur=0, modo='s')
        g.p(t, 'relajada', y=P[i].y, z=P[i].z, dobla=22, rueda=0, ant=2, dur=0, modo='e')
        g.p(t + 0.13, 'relajada', dobla=8, aplasta=0, ant=2)
    g.p(442.84, 'abierta', dobla=-10, brillo=1.8, ant=6)
    g.a(443.6, 'relajada', dobla=2, brillo=1.5)
    g.a(444.0, 'relajada', dobla=5)
    g.hornea()
    estela(e, g, ritmo=1.2, piso=-2, extra=[(438.62, 24, 0.8), (442.24, 30, 0.9)])
    h, nu, NU = bajo_puerta(e, g, cola=[(437.6, 1.02), (438.56, 1.02), (438.62, 1.0005, 'e'), (439.0, 1.01), (439.34, 1.0003, 'e'), (439.6, 1.006), (444.2, 1.006)])
    e.mueve(nu, esc=[(437.6, (1.55,) * 3), (438.46, (1.55,) * 3), (438.62, (0.92,) * 3, 'e'), (438.72, (1,) * 3)])
    e.valor(nu.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 'default_value', [(437.6, 1), (438.52, 1), (438.62, 9, 'e'), (439.4, 3), (444.2, 2.5)])
    e.valor(e.luz_puerta.data, 'energy', [(437.6, 60), (439.4, 62), (442.2, 62), (442.82, 92, 'e'), (444.2, 100)])
    a = luz('AREA', (-0.0, 2.1, 1.05), 2.4, (0.45, 2.7, 0.3), 0.35, (0.5, 0.66, 1))
    b = luz('AREA', (0.86, 2.9, 1.0), 1.6, (0.45, 2.6, 0.28), 0.25, (1, 0.68, 0.36))
    c = luz('AREA', (0.1, 3.05, 1.75), 3.0, (0.45, 3.8, 1.0), 0.35, (0.52, 0.68, 1))
    for q in (a, b, c):
        q.visible_camera = False
    polvo(240, (0.45, 3.2, 0.95), (0.7, 1.6, 0.9), 0.0009, (0.003, 0.008, 0.004), (1, 0.8, 0.55), 0, 6)
    k = NU(F(438.6))
    ce = lambda f: tuple(Vector((mezcla(PX, g.valor('x', f), 1), g.valor('y', f), g.valor('z', f) + 0.13)))
    e.camara([(437.6, dict(ve=(), l=(k.x - 0.11, k.y - 0.33, k.z + 0.1), m=(k.x - 0.015, k.y, k.z + 0.03), l2=(k.x - 0.09, k.y - 0.27, k.z + 0.08), lente=40, f=4, foco=tuple(k))), (439.42, dict(ve=(), mira=ce, atento=0.9, l=(0.16, 1.92, 0.5), m=(0.45, 2.6, 0.3), l2=(0.22, 3.02, 1.1), m2=(0.45, 3.9, 1.0), lente=28, f=5.0, curva='l')), (442.56, dict(ve=(), l=(0.445, 3.18, 1.03), m=(0.45, 4.1, 1.1), l2=(0.446, 3.02, 1.05), m2=(0.45, 4.1, 1.13), lente=26, f=5.6, foco=(0.45, 3.9, 1.05)))])

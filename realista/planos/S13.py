from cosas import *
import P21, P22, P23
AJUSTES = dict(muestras=24)
SONIDOS = [(122.24, 'hilo_corre', 0.3), (123.5, 'acorde_puerta', 0.4), (125.24, 'cuerdas_suben', 0.35), (127.34, 'puntada', 0.5, 'D4'), (128.66, 'puntada', 0.5, 'F#4'), (129.84, 'puntada', 0.5, 'A4'), (131.0, 'madera', 0.55, 'D3')]

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.6)
    F = e.f
    H = suaviza([(-0.62, -0.16, 0.001), (-0.42, -0.1, 0.001), (-0.3, -0.13, 0.001), (-0.16, -0.1, 0.001), (0.0, -0.14, 0.001), (0.16, -0.07, 0.001), (0.3, 0.02, 0.001), (0.42, 0.3, 0.001), (0.45, 0.57, 0.001)], 150)
    hilo_vivo(e, H, 0.0011, 0.16, [(122.3, 0, 123.44, 0.62)], 0.025, 12)
    g = e.guante(loc=(-0.3, -0.01, 0.03), semilla=21)
    g.parche()
    g.K['vuelca'] = [(1, -68.0, 's')]
    g.K['dedos'] = [(1, 62.0, 's')]
    g.K['pulgar'] = [(1, 50.0, 's')]
    g.K['gira'] = [(1, -84.0, 's')]
    g.a(122.24, 'puno', x=-0.26, z=0.03, vuelca=-70, rueda=-8, gira=-80, ant=8)
    g.a(122.74, x=-0.18, rueda=6, gira=-90)
    g.p(123.14, 'puno', x=-0.135, rueda=0, z=0.015, gira=-86, brillo=1.6, ant=5)
    g.hornea()
    g.solo((121.8, 123.46), mas=[estela(e, g)])
    lu = suelta(modelo('magnifying_glass_01', '2k'))
    lu.scale = (0.78,) * 3
    e.sujeta(lu, g, 'palma', 121.8, 133.5, off=(0.004, 0.128, -0.021), rot=(0, 90, 0))
    visible(lu, [(1, F(123.46) - 1)])
    P22.LEE = 2
    c1, k1 = traer_escena(e, P22, lambda m: P22.construir(s, m), (0, 120, 0), 123.46, 127.24)
    for o in bpy.data.objects:
        if o.name.startswith('Giro') and o.animation_data:
            b = None
            for f in range(F(123.46), F(127.24)):
                t = (f - F(125.24)) / 24
                v = 0.0062 * (f - F(123.46)) + (0 if t < 0 else 1.5 * (1 - math.exp(-t * 2.2)))
                o.rotation_euler = (0, 0, 0.4 + v * (1 if b is None else 1))
                o.keyframe_insert('rotation_euler', frame=f)
    c2, _ = traer_escena(e, P23, lambda m: P23.nautilo_(), (0, 160, 0), 127.24, 128.56)
    c3, k3 = traer_escena(e, P21, lambda m: P21.construir(s, m), (0, 200, 0), 128.56, 129.74)
    P23.CORTES = (60, 91)
    c4, _ = traer_escena(e, P23, lambda m: P23.hoja_(), (0, 240, 0), 129.74, 130.9, 0.4)
    c5, _ = traer_escena(e, P23, lambda m: P23.tronco_(), (0, 280, 0), 130.9, 132.95)
    V = lambda c, x, y, z: tuple(c + Vector((x, y, z)))

    def orbita(c, d, el, az):
        el, az = (math.radians(el), math.radians(az))
        return V(c, math.cos(el) * math.cos(az) * d, math.cos(el) * math.sin(az) * d, math.sin(el) * d)
    h = P21.radio(0.1)
    hu = V(c3, 0.004, -h + 0.0025, 0.1)
    e.camara([(121.8, dict(con=[(-0.17, -0.13, 0)], l=(-0.1, -0.56, 0.18), m=(-0.22, -0.06, 0.05), l2=(-0.16, -0.2, 0.085), m2=(-0.172, -0.115, 0.012), lente=36, f=4.0, foco=(-0.24, -0.08, 0.05), foco2=(-0.17, -0.115, 0.02), curva='e', ve=())), (123.46, dict(ve=(), l=V(c1, 0.02, -0.15, 0.02), m=V(c1, 0.002, 0, 0.001), l2=V(c1, -0.006, -0.172, 0.004), m2=V(c1, -0.002, 0, 0), lente=70, f=5.0, foco=V(c1, 0.0, -0.009, 0), tiembla=0.0008)), (127.24, dict(ve=(), l=orbita(c2, 0.33, 66, -84), m=V(c2, 0, 0, -0.004), l2=orbita(c2, 0.27, 66, -78), lente=85, f=8, foco=V(c2, 0, 0, -0.004), tiembla=0.0006, rueda=-4)), (128.56, dict(ve=(), l=V(c3, 0.05, -0.3, 0.135), m=V(c3, 0.004, -0.07, 0.1), l2=V(c3, 0.026, -0.25, 0.122), lente=90, f=8, foco=hu, tiembla=0.0006)), (129.74, dict(ve=(), l=orbita(c4, 0.15, 62, -90), m=tuple(c4), l2=orbita(c4, 0.122, 62, -84), lente=85, f=9, foco=tuple(c4), tiembla=0.0006)), (130.9, dict(ve=(), l=orbita(c5, 0.235, 64, -80), m=tuple(c5), l2=orbita(c5, 0.175, 64, -72), lente=85, f=9, foco=tuple(c5), tiembla=0.0006, rueda=4))])

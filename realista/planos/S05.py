from cosas import *
AJUSTES = dict(muestras=22)
SONIDOS = [(38.24, 'vela', 0.35), (39.32, 'pizz', 0.5, 'D5'), (40.04, 'alas', 0.5), (40.64, 'alas', 0.35), (41.4, 'alas', 0.3), (41.86, 'soplo', 0.4), (42.38, 'pizz', 0.4, 'B3'), (42.88, 'tijeras', 0.7), (43.4, 'cuero', 0.25)]

def pieza(P, m, g=0.004):
    return solo_sombra(placa(P, g, m, 'Sombra'))

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.3, luna=0.55)
    cx, cz = (-0.42, 0.42)
    yp = 0.86
    v = vela(e, (-0.4, -0.2, 0), 0.075, energia=4)
    neg = mat('Negro', (0, 0, 0), 1)
    raiz = bpy.data.objects.new('Pajaro', None)
    s.collection.objects.link(raiz)
    raiz.scale = (1.75,) * 3
    alas = []
    for sg in (1, -1):
        h = bpy.data.objects.new('Ala', None)
        s.collection.objects.link(h)
        h.parent = raiz
        L = 0.165
        P = [(-0.045, 0.0), (-0.04, 0.06), (-0.012, 0.62), (0, 0.66), (0.034, 0.42), (0.06, 0.1), (0.052, -0.02), (0.04, -0.12), (0.03, -0.2), (-0.004, -0.2), (-0.03, -0.1)]
        o = pieza([(sg * x * L * 1.5, z * L) for x, z in P], neg)
        o.parent = h
        an = [(sg * (0.055 + 0.052 * math.cos(w)) * L, (-0.33 + 0.125 * math.sin(w)) * L) for w in [i * math.tau / 22 for i in range(22)]]
        ai = [(sg * (0.055 + 0.03 * math.cos(w)) * L, (-0.33 + 0.09 * math.sin(w)) * L) for w in [i * math.tau / 22 for i in range(22)]]
        vs = [(x, 0, z) for x, z in an + ai]
        a_ = solo_sombra(malla('Aro', vs, [(i, (i + 1) % 22, 22 + (i + 1) % 22, 22 + i) for i in range(22)], neg))
        a_.parent = h
        alas.append(h)
    cuerpo = pieza([(-0.058, -0.012), (-0.03, 0.01), (0.01, 0.02), (0.04, 0.014), (0.05, 0.002), (0.034, -0.014), (0.004, -0.022), (-0.03, -0.02), (-0.074, -0.04), (-0.082, -0.02)], neg)
    cuerpo.parent = raiz
    cab = bpy.data.objects.new('Cab', None)
    s.collection.objects.link(cab)
    cab.parent = raiz
    c_ = pieza([(-0.012, -0.016), (0.012, -0.016), (0.012, -0.011), (0.008, -0.01), (0.008, 0.01), (0.012, 0.011), (0.012, 0.016), (-0.012, 0.016), (-0.012, 0.011), (-0.008, 0.01), (-0.008, -0.01), (-0.012, -0.011)], neg)
    c_.parent = cab
    pico = pieza([(0.009, -0.004), (0.028, 0.001), (0.009, 0.006)], neg)
    pico.parent = cab
    F = e.f
    d0 = 41.8
    for f in range(1, n + 1):
        t = (f - F(39.18)) / 24
        nace = suave(t / 0.3)
        td = (f - F(d0)) / 24
        de = suave(td / 0.55) if td > 0 else 0
        al = (38 + 26 * math.sin((f - F(40.02)) * 0.62) * suave((f - F(40.0)) / 8) + 5 * math.sin(f * 0.2)) * (1 - de) + de * 8
        for sg, h in zip((1, -1), alas):
            h.rotation_euler = (0, math.radians(sg * al * nace + (1 - nace) * sg * 4), 0)
            h.location = (0, 0, 0.004 - de * 0.02)
            h.keyframe_insert('rotation_euler', frame=f)
            h.keyframe_insert('location', frame=f)
        vu = suave((f - F(40.0)) / 10) * (1 - de)
        raiz.location = (cx + 0.045 * math.sin((f - F(40)) * 0.115) * vu - 0.02, yp, cz + 0.03 * math.sin((f - F(40)) * 0.62 + 2.4) * vu + 0.03 * math.sin((f - F(40)) * 0.09) * vu - 0.05 * (1 - nace) - 0.12 * de)
        raiz.rotation_euler = (0, math.radians(-9 * vu + de * 10), 0)
        cuerpo.location = (-0.1 * de, 0, -0.055 * de + 0.012 * (1 - nace))
        cuerpo.rotation_euler = (0, math.radians(50 * de + 40 * (1 - nace)), 0)
        cab.location = (0.058 + 0.085 * de + 0.05 * (1 - nace), 0, 0.022 - 0.09 * de - 0.05 * (1 - nace))
        cab.rotation_euler = (0, math.radians(-14 * (1 - de) - 80 * (1 - nace)), 0)
        for o in (raiz, cuerpo, cab):
            o.keyframe_insert('location', frame=f)
            o.keyframe_insert('rotation_euler', frame=f)
    for o in (raiz, cuerpo, cab, *alas):
        e._lin(o)
    fo = luz('SPOT', (-0.4, -0.42, 0.12), 0, (cx, 1, cz + 0.02), 0.01, (1, 0.7, 0.42), angulo=math.radians(40), mezcla=0.45)
    fo.visible_camera = False
    for f in range(1, n + 1):
        fo.data.energy = 95 * suave((f - F(38.2)) / 12) * (1 + 0.1 * noise.noise(Vector((f * 0.35, 1, 2))) + 0.05 * noise.noise(Vector((f * 0.9, 4, 2))))
        fo.data.keyframe_insert('energy', frame=f)
        fo.location = (-0.4 + 0.006 * noise.noise(Vector((f * 0.3, 7, 1))), -0.42, 0.12 + 0.004 * noise.noise(Vector((f * 0.35, 2, 9))))
        fo.keyframe_insert('location', frame=f)
    tj, A, B = tijeras(0.15)
    tj.location = (-0.3, -0.135, 0.004)
    tj.rotation_euler = (math.radians(-90), 0, math.radians(28))
    e.valor(A, 'rotation_euler', [(37.9, (0, 0.36, 0)), (42.82, (0, 0.36, 0)), (42.9, (0, 0.03, 0), 'e'), (43.2, (0, 0.1, 0))])
    e.valor(B, 'rotation_euler', [(37.9, (0, -0.36, 0)), (42.82, (0, -0.36, 0)), (42.9, (0, -0.03, 0), 'e'), (43.2, (0, -0.1, 0))])
    r = retazo((0.1, 0.2, 0.34), 0.12, 0.09)
    r.location = (-0.43, -0.06, 0)
    r.rotation_euler = (0, 0, 0.4)
    carrete((-0.225, -0.055, 0), 0.056, (0.55, 0.1, 0.07))
    g = e.guante(loc=(-0.1, 0.06, 0.05), semilla=8)
    g.p(37.98, 'relajada', gira=150, dobla=6, ant=1)
    g.p(38.26, 'llama', gira=100, rueda=-6, dobla=10, z=0.06)
    g.a(38.9, gira=70, x=-0.12)
    g.p(39.34, 'susto', gira=28, z=0.09, dobla=-6, brillo=1.5)
    g.a(40.04, 'abierta', gira=16, z=0.1, rueda=-8, dobla=4)
    g.p(40.66, 'llama', dedos=16, indice=-14, gira=8, dobla=22, x=-0.15, y=0.16, z=0.125, rueda=-14)
    g.a(41.4, rueda=-6, x=-0.17, y=0.2)
    g.p(41.9, 'susto', dobla=-8, y=0.12, z=0.1, rueda=4, brillo=1.0)
    g.a(42.3, 'relajada', dobla=10, z=0.06, gira=60)
    g.a(42.62, 'pinza', gira=206, x=-0.2, y=-0.05, z=0.0, dobla=52, rueda=-14, ant=6, dur=0)
    g.p(42.9, dedos=46, dobla=60, ant=2, dur=1)
    g.p(43.22, 'susto', z=0.05, dobla=4, y=0.0, gira=190)
    g.a(43.75, 'triste', dobla=26, z=0.03)
    g.hornea()
    estela(e, g)
    e.camara([(37.95, dict(l=(-0.12, -0.95, 0.2), m=(-0.34, 0.3, 0.28), l2=(-0.16, -0.82, 0.22), lente=30, f=5.0, foco=(-0.3, 0.9, 0.4), con=[(-0.72, 0.95, 0.12), (-0.2, 0.95, 0.62)], abre=1.5)), (39.96, dict(l=(-0.24, -0.62, 0.24), m=(-0.42, 0.95, 0.4), l2=(-0.27, -0.5, 0.25), lente=30, f=5.6, foco=(-0.4, 0.98, 0.4), con=[(-0.7, 0.95, 0.2), (-0.2, 0.95, 0.6)], abre=1.5)), (42.36, dict(l=(-0.2, -0.52, 0.17), m=(-0.29, -0.06, 0.05), l2=(-0.215, -0.47, 0.16), lente=33, f=4.0, foco=(-0.28, -0.12, 0.03), con=[(-0.44, -0.1, 0), (-0.21, -0.09, 0)], abre=1.5))])

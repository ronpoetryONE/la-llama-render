from despierto import *
from efectos_a import lupa
AJUSTES = dict(muestras=28)
SONIDOS = [(378.92, 'lupa_mesa', 0.5), (381.18, 'cuero_cruje', 0.35), (383.24, 'tela_gira', 0.35), (383.82, 'pasos_arriba', 0.5), (384.54, 'tela_paso', 0.35)]

def construir(s, n):
    e = Escena(s, n)
    r = cuarto(e, sombras=[(383.6, 384.5, 1)], claves=[(376.9, 1.0), (382.9, 1.0), (383.6, 0.42), (386, 0.4)])
    F = e.f
    nudos_en_todo(e, r, [(376.9, 0.9), (378.9, 0.8), (379.6, 0.35), (386, 0.3)])
    g = e.guante(loc=(0.05, 0.0, 0.02), semilla=181)
    g.parche()
    g.K['gira'] = [(1, 40.0, 's')]
    g.K['vuelca'] = [(1, -52.0, 's')]
    g.K['dedos'] = [(1, 60.0, 's')]
    g.a(376.96, 'toma', x=0.115, y=-0.05, z=0.075, gira=40, vuelca=-52, dedos=60, ant=1, dur=0)
    g.p(377.58, 'toma', z=0.085, x=0.105, dedos=60, ant=6)
    g.a(378.4, 'toma', x=0.11, z=0.08, dedos=60, gira=44)
    g.p(378.92, 'toma', x=0.165, y=-0.235, z=-0.03, vuelca=-84, dedos=52, gira=66, ant=7, dur=0, modo='f')
    g.p(379.3, 'abierta', z=0.01, vuelca=-60, ant=5)
    g.a(379.62, 'relajada', x=0.13, y=-0.22, z=0.0, vuelca=0, gira=30, dobla=14)
    g.a(379.9, 'relajada', x=0.0, y=-0.12, z=0.02, gira=150, vuelca=0, dobla=10, ant=1, dur=0)
    g.p(380.4, 'abierta', gira=170, dobla=22, ant=7)
    g.p(380.84, 'abierta', gira=186, dobla=30, ant=6, brillo=1.0)
    g.p(381.18, 'puno', gira=196, dobla=26, ant=4, brillo=1.3)
    g.p(381.62, 'abierta', gira=204, dobla=20, ant=6)
    g.p(382.08, 'relajada', gira=196, dobla=30, ant=7)
    g.a(382.7, 'relajada', gira=180, dobla=8)
    g.a(382.98, 'relajada', x=-0.04, y=-0.18, z=0.0, gira=150, dobla=12, vuelca=0, ant=1, dur=0)
    g.p(383.26, 'susto', gira=14, dobla=-8, ant=4, z=0.02)
    g.a(383.72, 'relajada', gira=2, dobla=4, z=0.0)
    g.p(383.86, 'susto', gira=0, dobla=-16, z=0.035, ant=2, brillo=1.5)
    g.a(384.34, 'abierta', dobla=2, z=0.02, ladea=6)
    g.p(384.56, 'relajada', y=-0.07, x=-0.02, z=0.0, dobla=20, ladea=-6, ant=6, brillo=1.6)
    g.a(385.0, 'relajada', y=-0.055, dobla=8, ladea=0)
    g.a(385.7, 'abierta', y=-0.05, dobla=4, z=0.01)
    g.hornea()
    estela(e, g, ritmo=0.8, extra=[(383.86, 24, 0.8)])
    Lp = lupa(radio=0.046, curva=0.42)
    hij = lambda o: [o] + [h for c in o.children for h in hij(c)]
    for q in [q for q in Lp.children if q.name.startswith('Torus')]:
        bpy.data.objects.remove(q)
    for h_ in Lp.children:
        for m_ in h_.data.materials:
            if m_.name.startswith('Cristal'):
                m_.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.12

    def base(D, ax):
        D = Vector(D)
        D = D - Vector(ax) * D.dot(Vector(ax))
        z = -D.normalized()
        y = -Vector(ax)
        y = (y - z * y.dot(z)).normalized()
        x = y.cross(z)
        return Matrix((x, y, z)).transposed().to_quaternion()
    Kn = Vector((-0.071, 0.188, 0.049))
    gr0 = Vector(g.punto(8, 'palma', (0, 0.078, -0.016)))
    ax = Vector((0, -0.5, 0.5)).normalized()
    Q1 = base((-1, 0.18, 0.0), (0, 0, 1))
    for _ in range(30):
        Q0 = base((-0.86, 0.3, -0.1), ax)
        ax = (gr0 + Q0 @ Vector((0, 0, -0.112)) - Kn).normalized()
    Q0 = base((-0.86, 0.3, -0.1), ax)
    Lp.rotation_mode = 'QUATERNION'
    fd = F(378.92)
    C1 = None
    for f in range(1, n + 1):
        gr = Vector(g.punto(min(f, fd), 'palma', (0, 0.078, -0.016)))
        u = suave(min(1, max(0, (f - F(378.55)) / (fd - F(378.55)))))
        Q = Q0.slerp(Q1, u)
        c = gr + Q @ Vector((0, 0, -0.112))
        if C1 is None:
            C1 = Vector(g.punto(fd, 'palma', (0, 0.078, -0.016))) + Q1 @ Vector((0, 0, -0.112))
            C1.z = 0.0085
        Lp.location = c.lerp(Vector((c.x, c.y, C1.z)), u * u) if f < fd else C1
        Lp.rotation_quaternion = Q
        Lp.keyframe_insert('location', frame=f)
        Lp.keyframe_insert('rotation_quaternion', frame=f)
    e._lin(Lp)
    [visible(o, [(1, F(379.8) - 1), (F(382.92), n)]) for o in hij(Lp) if o.type == 'MESH']
    pun = lambda f: Vector(g.puno(f)) + Vector((0, -0.004, -0.002))
    h = hilo(e, lambda f: cuelga(DO, pun(f), (DO - pun(f)).length * 1.003, 26), 0.0011, brillo=1.4)
    visible(h, [(F(382.92), n)])
    k1 = luz('SPOT', (0.36, -0.62, 0.4), 0, (0.0, -0.12, 0.15), 0.1, (1, 0.78, 0.52), angulo=math.radians(40), mezcla=0.7)
    k1.visible_camera = False
    e.valor(k1.data, 'energy', [(376.9, 0), (379.84, 0), (379.88, 30, 'e'), (382.88, 30), (382.92, 0, 'e'), (386, 0)])
    e.valor(e.luz_puerta.data, 'energy', [(376.9, 70), (382.9, 80), (383.6, 130), (386, 150)])
    polvo(260, (0.0, -0.05, 0.3), (1.0, 0.5, 0.5), 0.0009, (0.004, 0.008, 0.004), (1, 0.8, 0.55), 0, 6)
    cL = Lp.matrix_basis
    c0 = Vector(g.punto(8, 'palma', (0, 0.078, -0.016))) + Q0 @ Vector((0, 0, -0.112))
    e.camara([(376.9, dict(ve=(), l=tuple(c0 + ax * 0.27), m=tuple(c0 + Vector((0.012, 0, 0))), l2=tuple(c0 + ax * 0.22), lente=42, f=16, foco=tuple(c0 - ax * 0.16))), (378.34, dict(ve=[g], l=(0.0, -0.8, 0.25), m=(0.05, -0.13, 0.055), l2=(0.01, -0.74, 0.24), lente=34, f=4.5, foco=(0.09, -0.12, 0.08))), (379.84, dict(ve=(), l=(0.02, -0.8, 0.23), m=(0.0, -0.12, 0.186), l2=(0.01, -0.72, 0.22), m2=(0.0, -0.12, 0.188), lente=38, f=4.5, foco=(0.0, -0.15, 0.15))), (382.92, dict(ve=(), l=(0.14, -0.92, 0.15), m=(0.14, 0.4, 0.215), l2=(0.11, -0.8, 0.145), m2=(0.15, 0.4, 0.235), lente=29, f=4, foco=(-0.03, -0.18, 0.13), foco2=(0.45, 3.9, 1.05), cambio=383.58))])

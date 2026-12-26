from umbral import *
from efectos_a import haz
AJUSTES = dict(muestras=30)
SONIDOS = [(444.8, 'tiron', 0.55), (445.4, 'cuero', 0.35), (446.58, 'luz_sube', 0.45), (447.74, 'nudo_campana', 0.65), (449.48, 'arena', 0.35), (450.16, 'arena_va', 0.35), (451.14, 'puerta_abre', 0.7), (451.62, 'costura_corre', 0.5), (452.32, 'luz_plena', 0.6)]

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.4, noche=(0.3, 0.34, 0.5))
    F = e.f
    p = peldano(10)
    z0 = p.z
    y0 = p.y - 0.02
    g = e.guante(loc=(PX, y0, z0), semilla=241, mesa=None)
    g.parche()
    g.K['gira'] = [(1, -40.0, 's')]
    g.a(444.02, 'relajada', gira=-34, dobla=6, ant=1, dur=0, brillo=1.2)
    g.p(444.5, 'toma', gira=-40, dobla=-4, dedos=40, ant=6)
    g.p(444.82, 'puno', y=y0 - 0.045, z=z0 + 0.012, ladea=-10, dobla=-16, ant=3, dur=0)
    g.p(445.02, 'puno', y=y0 - 0.028, dobla=-6, ant=3)
    g.a(445.3, 'relajada', dobla=4, y=y0 - 0.02, ladea=0)
    g.a(445.38, 'relajada', y=y0, z=z0, gira=150, dobla=2, ladea=0, ant=1, dur=0, brillo=1.5)
    g.p(445.7, 'abierta', gira=176, dobla=8, ant=7)
    g.a(446.5, 'relajada', gira=196, dobla=16)
    g.a(446.56, 'relajada', x=PX, y=y0 - 0.1, z=z0 + 0.045, gira=180, vuelca=-74, dobla=6, ant=1, dur=0, brillo=0.1)
    g.p(447.2, 'relajada', vuelca=-82, dobla=2, ant=10)
    g.p(447.8, 'abierta', vuelca=-86, dobla=0, brillo=0.35, ant=4)
    g.a(449.2, 'relajada', vuelca=-84, dobla=6, brillo=0.35)
    g.a(449.3, 'relajada', x=PX, y=y0, z=z0, gira=-10, vuelca=0, dobla=6, ant=1, dur=0, brillo=1.0)
    g.p(449.52, 'relajada', gira=-26, dobla=16, ant=4)
    g.a(450.0, 'relajada', gira=-14, dobla=8)
    g.p(450.24, 'abierta', dobla=-4, gira=0, ant=5, brillo=1.3)
    g.a(450.95, 'relajada', dobla=2)
    g.K['y'].append((F(451.03), y0, 'l'))
    g.p(451.22, 'susto', dobla=-14, y=y0 - 0.055, z=z0 + 0.012, ant=3, brillo=1.4)
    g.p(451.66, 'abierta', dobla=-8, brillo=3.0, ant=4)
    g.a(452.3, 'abierta', dobla=-4, z=z0 + 0.015, brillo=3.2)
    g.a(453, 'relajada', dobla=-6, z=z0 + 0.02, brillo=3.0)
    g.hornea()
    estela(e, g, ritmo=1.0, piso=-2, extra=[(451.64, 40, 1)])
    h, nu, NU = bajo_puerta(e, g, cola=[(443.8, 1.02), (444.62, 1.012), (444.8, 1.0001, 'e'), (445.1, 1.0008), (445.36, 1.01), (453.2, 1.01)])
    e.valor(nu.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 'default_value', [(443.8, 1.2), (444.76, 1.2), (444.84, 10, 'e'), (445.3, 3), (446.5, 1.0), (453.2, 2)])
    [visible(o, [(1, F(446.52) - 1), (F(449.28), n)]) for o in (h, nu)]
    ni = nudo_interior(e, g, [(443.8, 0.02), (447.0, 0.1), (447.68, 0.18), (447.8, 7, 'e'), (448.4, 3.2), (449.3, 3.0), (453.2, 0.0)])
    visible(ni, [(F(446.52), F(449.28) - 1)])
    PU = [(443.8, 95), (444.78, 95), (444.9, 130, 'e'), (445.4, 60), (446.5, 60), (446.54, 2.0, 'h'), (446.95, 5, 'e'), (449.26, 5.5), (449.3, 70, 'h'), (451.05, 70), (451.4, 12, 'e'), (453.2, 10)]
    e.valor(e.luz_puerta.data, 'energy', PU)
    _A, _S = puerta_abre(e, [(443.8, 0), (451.1, 0), (451.24, 9, 'e'), (452.3, 96, 's'), (453.2, 104)], [(443.8, 0), (451.08, 0), (451.3, 1.5), (452.0, 4), (452.4, 6), (453.2, 12)], sol=400)
    lp = next((m for m in bpy.data.materials if m.name.startswith('LuzPuerta'))).node_tree.nodes['Principled BSDF'].inputs
    v = lp['Emission Strength'].default_value
    e.valor(lp['Emission Strength'], 'default_value', [(443.8, v * 1.8), (451.08, v * 1.8), (451.3, 9, 'e'), (451.75, 7), (452.75, 1.6), (453.2, 1.5)])
    e.valor(_A.data, 'energy', [(443.8, 0), (451.08, 0), (451.3, 1.5), (452.0, 5), (452.8, 9), (453.2, 10)])
    e.valor(_S.data, 'energy', [(443.8, 0), (451.08, 0), (451.3, 600), (451.7, 1700, 'e'), (452.75, 320), (453.2, 260)])
    _S.visible_glossy = False
    resplandor(e, (PX - 0.08, 1.42), 0.8)
    luz_viva(e, (PX - 0.08, 1.42))
    hz = haz((PX, 4.62, 2.05), (PX, 2.0, 0.35), 0.4, 1.0, (1, 0.7, 0.4), 0.016, exp=1.6)
    hz.visible_shadow = False
    visible(hz, [(F(451.22), n)])
    li = luz('SPOT', (PX + 0.1, 4.13, 1.13), 0, (PX, y0 - 0.08, z0 + 0.14), 0.012, (1, 0.7, 0.4), angulo=math.radians(46), mezcla=0.7)
    li.visible_camera = False
    e.valor(li.data, 'energy', [(443.8, 0), (446.52, 0), (446.56, 0.02, 'h'), (446.95, 0.22, 'e'), (449.24, 0.24), (449.28, 0, 'h'), (453.2, 0)])
    a = luz('AREA', (0.1, 3.05, 1.75), 3.0, (0.45, 3.8, 1.0), 0.35, (0.52, 0.68, 1))
    b = luz('AREA', (0.82, 3.1, 1.45), 2.0, (0.45, 3.9, 1.0), 0.22, (1, 0.72, 0.42))
    a.visible_camera = b.visible_camera = False
    [e.valor(q.data, 'energy', [(443.8, v), (451.1, v), (452.0, v * 0.5), (453.2, v * 0.4)]) for q, v in ((a, 3.0), (b, 2.0))]
    pd = polvo(700, (PX - 0.05, y0 - 0.1, z0 + 0.13), (0.55, 0.22, 0.26), 0.00035, (0.012, 0.004, 0.006), color=(1, 0.62, 0.25), fuerza=7, semilla=9) if False else polvo(700, (PX - 0.05, y0 - 0.1, z0 + 0.13), (0.55, 0.22, 0.26), 0.00035, (0.02, 0.004, 0.008), color=(1, 0.62, 0.25), fuerza=8)
    e.mueve(pd, loc=[(443.8, (-0.75, 0, 0.0)), (449.3, (-0.62, 0, 0.0)), (449.62, (-0.05, 0, 0), 'f'), (450.1, (0.04, 0, 0.01)), (450.8, (0.75, 0.0, 0.1), 'e'), (453.2, (1.2, 0, 0.2))])
    visible(pd, [(F(449.28), F(451.02))])
    polvo(220, (0.45, 3.4, 1.1), (0.7, 1.4, 0.9), 0.0009, (0.003, 0.008, 0.004), (1, 0.8, 0.55), 0, 6)
    q = Vector((PX, y0 - 0.1, z0 + 0.145))
    e.camara([(443.8, dict(ve=(), l=(0.1, 3.44, 1.13), m=(0.46, 3.98, 1.0), l2=(0.13, 3.49, 1.12), lente=36, f=5, foco=(PX, y0, z0 + 0.08), golpes=[(444.8, 0.004)])), (445.34, dict(ve=(), l=(PX - 0.03, 3.36, 1.05), m=(PX, 3.95, 1.045), l2=(PX - 0.02, 3.44, 1.05), lente=37, f=4, foco=(PX, y0 - 0.03, 1.05))), (446.52, dict(ve=(), l=(PX + 0.03, 4.135, 1.075), m=tuple(q), m2=tuple(q + Vector((0, 0, -0.022))), l2=(PX + 0.005, 4.045, 1.075), lente=30, f=5.6, foco=(PX, y0 - 0.02, z0 + 0.12), curva='s')), (449.28, dict(ve=(), l=(PX - 0.1, 3.34, 1.02), m=(PX, 3.95, 1.06), l2=(PX - 0.07, 3.38, 1.02), lente=34, f=4, foco=(PX, y0, 1.05))), (451.06, dict(ve=(), l=(PX + 0.02, 2.22, 1.72), m=(PX, 3.62, 0.82), l2=(PX + 0.0, 2.55, 1.5), m2=(PX, 3.8, 0.98), lente=28, f=5.6, foco=(PX, y0, 1.05)))])

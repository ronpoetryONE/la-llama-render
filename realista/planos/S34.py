from amiga import *
from despierto import *
from carta import carta
AJUSTES = dict(muestras=28)
INSERTOS = []
SONIDOS = [(418.16, 'tela_roza', 0.35), (419.25, 'carrete', 0.4), (421.48, 'carrete', 0.6), (421.7, 'carretes_fila', 0.35), (423.04, 'nudo_campana', 0.45), (424.2, 'puntada', 0.4, 'D4'), (424.9, 'puntada', 0.45, 'E4'), (425.32, 'puntada', 0.45, 'F#4'), (426.29, 'puntada', 0.5, 'A4'), (427.34, 'papel', 0.45), (429.02, 'campanita', 0.3, 'D5')]

def costura(cam, **k):
    v, f = Guante.cose(None, cam, **k)
    return malla('Puntada', v, f, retorcido(mat('HiloP', (0.86, 0.48, 0.11), 0.34, 0.55, emision=(1, 0.42, 0.08), fuerza=0.12), 0.0026, True), True)

def construir(s, n):
    e = Escena(s, n)
    r = cuarto(e, alba=[(416.9, 0.85), (430.3, 1.15)], mesa=False, sitios=dict(violin=(-0.3, 0.34, -60), busto=(-0.72, 0.26, 24)), copa=False, claves=[(416.9, 0.2), (430.3, 0.12)])
    F = e.f
    cols = [(0.62, 0.08, 0.06), (0.75, 0.52, 0.18), (0.06, 0.2, 0.34), (0.1, 0.3, 0.2), (0.7, 0.62, 0.5), (0.36, 0.07, 0.16), (0.78, 0.34, 0.1)]
    ra = 0.062 * 0.36
    C0 = Vector((0.1, -0.03, 0))
    f1 = F(421.48)
    for i in range(14):
        x = C0.x + 0.08 * (i - 4)
        if i == 4:
            continue
        c = carrete((x, C0.y + 0.012 * math.sin(i * 1.9), 0), 0.062, cols[i % 7])
        c.rotation_euler.z = i * 1.3
        visible(c, [(1, F(424.08) - 1)])
    cz = carrete((0, 0, 0), 0.062, cols[4])
    g = e.guante(loc=(-0.12, -0.19, 0.0), semilla=211)
    g.parche()
    g.K['gira'] = [(1, 4.0, 's')]
    g.p(417.8, 'relajada', dobla=4, gira=0, ant=6)
    g.p(418.24, 'pecho', dobla=44, z=-0.005, ant=7, brillo=1.7)
    g.a(418.85, 'pecho', dobla=48)
    g.p(419.1, 'relajada', dobla=10, ant=5, brillo=1.3)
    g.a(419.18, 'relajada', x=0.3, y=-0.17, z=0.07, gira=84, vuelca=-70, dobla=8, ant=1, dur=0)
    g.p(419.42, 'toma', x=0.275, z=-0.02, vuelca=-96, dedos=44, ant=4, dur=0)
    g.p(419.62, 'toma', dedos=66, ant=2, dur=1)
    g.p(420.24, 'toma', z=0.085, x=0.262, vuelca=-78, dedos=66, ant=6)
    g.a(420.95, 'toma', z=0.095, dedos=66)
    g.p(421.48, 'toma', x=0.232, y=-0.055, z=0.018, vuelca=-74, dedos=66, ant=5, dur=0, modo='f')
    g.p(421.86, 'abierta', x=0.3, z=0.03, vuelca=-40, ant=4)
    g.p(422.42, 'relajada', x=0.3, y=-0.03, vuelca=0, gira=40, z=0.0, dobla=12, ant=7)
    g.a(423.0, 'relajada', dobla=6)
    g.a(423.1, 'relajada', x=0.0, y=-0.2, z=0.02, gira=-30, dobla=10, vuelca=0, ant=1, dur=0, brillo=1.2)
    g.p(423.48, 'pecho', dobla=20, ant=6)
    g.a(424.0, 'pecho', dobla=26)
    PA = Vector((0.02, -1.42, 0.5))
    g.a(426.92, 'pinza', x=PA.x + 0.085, y=PA.y, z=PA.z - 0.1, gira=150, vuelca=0, dobla=6, ant=1, dur=0)
    g.p(427.36, 'pinza', z=PA.z - 0.085, dobla=2, ant=5)
    g.a(428.9, 'pinza', dobla=8)
    g.p(429.1, 'pinza', dobla=4, brillo=1.8, ant=4)
    g.a(430.2, 'pinza', dobla=10, z=PA.z - 0.08)
    g.hornea()
    estela(e, g, ritmo=0.8, extra=[(421.5, 20, 0.7)])
    pz = lambda f: (Vector(g.yema(f)) + Vector(g.yema(f, 'pulgar'))) / 2
    a0 = pz(F(419.6))
    ini = Vector((a0.x - 0.004, a0.y, ra))
    print('pinza', tuple((round(v, 3) for v in a0)), tuple((round(v, 3) for v in pz(f1))), 'fin', C0)
    fin = Vector((C0.x, C0.y + 0.012 * math.sin(4 * 1.9), 0))
    ag = F(419.6)
    base = None
    cz.rotation_mode = 'QUATERNION'
    q0 = Quaternion((0, 0, 1), math.radians(38)) @ Quaternion((1, 0, 0), math.radians(90))
    for f in range(1, n + 1):
        pm = pz(f)
        if f < ag:
            p, q = (ini, q0)
        elif f < f1:
            if base is None:
                base = ini - pm
            u = suave(min(1, (f - ag) / (F(420.3) - ag)))
            w = suave(min(1, max(0, (f - F(421.1)) / (f1 - F(421.1)))))
            q = q0.slerp(Quaternion((0, 0, 1), 0.3), u)
            p = (pm + base * (1 - u) + q @ Vector((0, 0, -0.031)) * u).lerp(fin + Vector((0, 0, 0.0)), w)
        else:
            p = fin
            k = f - f1
            q = Quaternion((0, 1, 0), 0.06 * math.exp(-k * 0.35) * math.cos(k * 1.7)) @ Quaternion((0, 0, 1), 0.3)
        cz.location = p
        cz.rotation_quaternion = q
        cz.keyframe_insert('location', frame=f)
        cz.keyframe_insert('rotation_quaternion', frame=f)
    e._lin(cz)
    visible(cz, [(1, F(424.08) - 1)])
    NU = lambda f: Vector(g.puno(f)) + Vector((0.0, -0.006 if f < F(426.8) else 0.008, 0.0))
    h = hilo(e, lambda f: cuelga(DO, NU(f), (DO - NU(f)).length * 1.004, 30), 0.0011, brillo=0.55)
    visible(h, [(1, F(424.08) - 1)])
    nu = nudo(e, (0, 0, 0), 0.0095, (90, 0, 0), 2.2)
    m = nu.data.materials[0] = nu.data.materials[0].copy()
    [(setattr(nu, 'location', NU(f) + Vector((0, -0.013 if f < F(426.8) else 0.014, 0))), nu.keyframe_insert('location', frame=f)) for f in range(1, n + 1)]
    e._lin(nu)
    e.valor(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 'default_value', [(416.9, 1.2), (423.0, 1.2), (423.1, 6, 'e'), (424.0, 3), (428.9, 1.2), (429.06, 6, 'e'), (430.3, 4)])
    Y = [60.0, 70.0, 80.0, 90.0]
    X = np.linspace(-0.16, 0.16, 120)
    kw = dict(paso=0.0118, largo=0.0082, r=0.00105, alto=0.0004)

    def paño(nm, y, fz, m, nx=150, ny=60, w=0.34, h=0.2):
        V = [(-w / 2 + w * i / nx, y + (-h / 2 + h * j / ny), fz(-w / 2 + w * i / nx, -h / 2 + h * j / ny)) for i in range(nx + 1) for j in range(ny + 1)]
        return malla(nm, V, [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for i in range(nx) for j in range(ny)], m, True)
    ri = lambda x, a: 0.0009 * math.sin(x * math.tau / 0.0118) * math.exp(-(a / 0.01) ** 2)
    f_c = lambda x, y: 0.02 * (1 - min(1, abs(y - 0.002) / 0.09) ** 2) * 0 + 0.016 * (1 - math.exp(-(y / 0.022) ** 2)) + ri(x, y) + 0.0016 * noise.noise(Vector((x * 14, y * 18, 2)))
    f_l = lambda x, y: -0.01 * math.exp(-abs(y) / 0.01) + 0.006 * (1 - math.exp(-abs(y) / 0.05)) + 0.0004 * noise.noise(Vector((x * 30, y * 30, 5)))
    f_t = lambda x, y: 0.012 * math.sin(x * 42 + 0.6 * math.sin(y * 20)) * (0.35 + 0.65 * min(1, max(0, (y + 0.03) / 0.08))) + ri(x, y)
    f_g = lambda x, y: 0.002 * math.tanh(y / 0.0016) + 0.0035 * noise.noise(Vector((x * 16, y * 22, 8))) + ri(x, y) * 0.6
    TE = (tejido_('Terciopelo', (0.24, 0.022, 0.018)), mat('PaginaP', (0.62, 0.54, 0.4), 0.88), tejido_('LinoC', (0.4, 0.38, 0.33)), cuero_())
    for y, fz, m, nm in zip(Y, (f_c, f_l, f_t, f_g), TE, ('Cojin', 'Libro', 'Cortina', 'Cuero')):
        pn = paño(nm, y, fz, m)
        at = pn.data.attributes.new('reposo', 'FLOAT_VECTOR', 'POINT')
        at.data.foreach_set('vector', np.array([(v.co.x * 0.62, (v.co.y - y) * 0.62, 0) for v in pn.data.vertices], 'f4').ravel())
        costura([(Vector((x, y, fz(x, 0) + (0.0034 if nm == 'Libro' else 0.0005))), Vector((0, 0, 1))) for x in X], **kw)
        a = luz('AREA', (-0.22, y + 0.1, 0.1), 0.55, (0, y, 0), 0.06, (1, 0.76, 0.48))
        b = luz('AREA', (0.25, y - 0.05, 0.22), 0.38, (0, y, 0), 0.16, (0.55, 0.68, 1))
        [setattr(q, 'visible_camera', False) for q in (a, b)]
    TX = ['oficio se aprende mirando. Primero la mano imita; después, sin darse cuenta, recuerda.', 'Quien cose no empuja la aguja: la acompaña, y deja que la tela diga por dónde.', 'Una puntada sola no sostiene nada. Es la siguiente la que le da sentido a la primera,', 'y así hasta el final de la costura, donde el hilo vuelve sobre sí mismo y se cierra.', 'Por eso el buen artesano mira siempre el revés: allí se ve lo que nadie iba a ver,', 'los nudos, las dudas, el lugar exacto en que cambió de idea y decidió empezar otra vez.', 'Cada taller tiene su manera de rematar, y quien la conoce no necesita preguntar', 'de quién es la prenda. La reconoce como se reconoce una voz en la habitación de al lado.', 'No hace falta que esté escrito. Está en la distancia entre un punto y el que sigue,', 'en la tensión del hilo, en la paciencia con que se dobla el borde antes de coserlo.', 'Un aprendiz preguntó una vez cuánto tarda en salir bien. El maestro no respondió;', 'le mostró un guante de su primer año, torcido, y el que llevaba puesto esa mañana.', 'La misma puntada, dijo. Solo que ahora sabe adónde va. Y siguió trabajando', 'hasta que la luz de la ventana cambió de lado y la mesa quedó otra vez en sombra.']
    ti = mat('TintaL', (0.03, 0.024, 0.02), 0.9)
    fu = bpy.data.fonts.load(os.path.join(RAIZ, 'lib', 'datos', 'cormorant.ttf'), check_existing=True)
    for sg in (1, -1):
        for j in range(7):
            yy = sg * (0.022 + j * 0.0098) - 0.003
            c = bpy.data.curves.new('Renglon', 'FONT')
            c.body = TX[6 - j if sg > 0 else 7 + j]
            c.font = fu
            c.size = 0.0098
            c.offset = 5e-05
            c.extrude = 2e-05
            c.materials.append(ti)
            o = bpy.data.objects.new('Renglon', c)
            s.collection.objects.link(o)
            y0, y1 = (yy, yy + 0.004)
            o.location = (-0.158, Y[1] + yy, max((f_l(x * 0.01, yy) for x in range(-15, 16, 3))) + 0.0004)
            o.rotation_euler = (math.atan2(f_l(0, y1) - f_l(0, y0), y1 - y0), 0, 0)
    X_, G = pared_dibujos(e, cuantos=62)
    [visible(o, [(F(426.8), n)]) for o in X_]
    ca = carta((0, 0, 0), 0, 0.6, 0.006)
    K = bpy.data.objects.new('EjeCarta', None)
    s.collection.objects.link(K)
    ca.parent = K
    K.rotation_mode = 'XYZ'
    for f in range(1, n + 1):
        q = Vector(g.punto(f, 'palma', (-0.012, 0.105, -0.035)))
        K.location = q + Vector((0.064, 0.016, 0.04))
        K.rotation_euler = (math.radians(90 + 4 * math.sin(f * 0.07)), 0, math.radians(180 + 3 * math.sin(f * 0.05)))
        K.keyframe_insert('location', frame=f)
        K.keyframe_insert('rotation_euler', frame=f)
    qk = lambda t: Vector(g.punto(F(t), 'palma', (-0.012, 0.105, -0.035))) + Vector((0.064, 0.016, 0.04))
    A_ = qk(427.9)
    B_ = qk(429.5)
    e._lin(K)
    visible(ca, [(F(426.8), n)])
    lw = luz('AREA', (0.1, -1.0, 1.9), 0, (0.1, -2.35, 0.65), 0.9, (1, 0.8, 0.55))
    lc = luz('SPOT', (0.55, -0.75, 1.05), 0, tuple(PA), 0.06, (1, 0.84, 0.62), angulo=math.radians(34), mezcla=0.9)
    for L, v in ((lw, 7), (lc, 3.2)):
        L.visible_camera = False
        e.valor(L.data, 'energy', [(416.9, 0), (426.76, 0), (426.8, v, 'h'), (430.3, v)])
    fr = luz('AREA', (-0.75, -0.65, 0.42), 0, (0.0, -0.08, 0.1), 0.35, (0.62, 0.74, 1))
    fr.visible_camera = False
    e.valor(fr.data, 'energy', [(416.9, 3.6), (430.3, 3.6)])
    polvo(260, (0.0, -0.05, 0.3), (1.0, 0.5, 0.5), 0.0009, (0.004, 0.008, 0.004), (1, 0.86, 0.7), 0, 6)
    M_ = lambda y, dx=0: dict(ve=(), l=(0.02 + dx, y - 0.105, 0.09), m=(0.0 + dx, y + 0.006, 0.002), l2=(0.035 + dx, y - 0.1, 0.085), m2=(0.012 + dx, y + 0.006, 0.002), lente=40, f=5, foco=(0.0, y, 0.003))
    e.camara([(416.9, dict(ve=(), l=(-0.11, -0.7, 0.16), m=(-0.1, -0.1, 0.112), l2=(-0.11, -0.64, 0.155), lente=38, f=3.6, foco=(-0.12, -0.2, 0.13))), (419.14, dict(ve=(), l=(0.12, -0.78, 0.19), m=(0.18, -0.12, 0.09), l2=(0.13, -0.72, 0.18), m2=(0.17, -0.1, 0.105), lente=37, f=4.5, foco=(0.17, -0.17, 0.05))), (421.4, dict(ve=(), l=(0.12, -0.66, 0.15), m=(0.13, -0.05, 0.06), l2=(0.24, -1.02, 0.23), m2=(0.2, -0.05, 0.085), lente=36, lente2=31, f=4.5, foco=(0.1, -0.1, 0.05), curva='s')), (423.02, dict(ve=(), l=(0.02, -0.5, 0.1), m=(0.015, -0.2, 0.045), l2=(0.02, -0.45, 0.095), lente=42, f=4, foco=(0.02, -0.22, 0.07))), (424.1, M_(Y[0])), (424.88, M_(Y[1], 0.02)), (425.3, M_(Y[2], 0.04)), (426.06, M_(Y[3], 0.06)), (426.86, dict(ve=(), l=tuple(A_ + Vector((-0.062, 0.44, 0.035))), m=tuple(A_ + Vector((-0.06, 0, 0.012))), l2=tuple(A_ + Vector((-0.05, 0.4, 0.03))), m2=tuple(A_ + Vector((-0.052, 0, 0.012))), lente=36, f=4.5, foco=tuple(A_), foco2=(A_.x - 0.05, -2.34, 0.62), cambio=427.62)), (428.86, dict(ve=(), l=tuple(B_ + Vector((-0.045, 0.3, -0.02))), m=tuple(B_ + Vector((-0.03, 0, -0.048))), l2=tuple(B_ + Vector((-0.05, 0.26, -0.03))), m2=tuple(B_ + Vector((-0.036, 0, -0.066))), lente=40, f=6, foco=tuple(B_ + Vector((0, 0, -0.05)))))])

def tejido_(nm, c):
    M = mat(nm, c, 0.85)
    N = M.node_tree
    R = Red(N)
    b = N.nodes['Principled BSDF']
    t = R.nodo('ShaderNodeTexCoord')
    x = R.nodo('ShaderNodeSeparateXYZ')
    R.une(t.outputs['Object'], x.inputs[0])
    k = 3600
    h = R.m('ADD', R.m('MULTIPLY', R.m('SINE', R.m('MULTIPLY', x.outputs[0], k)), R.m('SINE', R.m('MULTIPLY', x.outputs[1], k))), R.m('MULTIPLY', R.ruido(t.outputs['Object'], 700, 3), 1.4))
    bu = R.nodo('ShaderNodeBump')
    bu.inputs['Distance'].default_value = 0.0007
    bu.inputs['Strength'].default_value = 0.8
    R.une(h, bu.inputs['Height'])
    R.une(bu.outputs[0], b.inputs['Normal'])
    b.inputs['Sheen Weight'].default_value = 0.35
    b.inputs['Sheen Tint'].default_value = (*[min(1, v * 2.4) for v in c], 1)
    return M

def cuero_():
    from guante import cuero
    return cuero((0.0085, 0.0076, 0.0074), 0.36)

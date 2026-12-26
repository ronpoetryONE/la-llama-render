from bloquef import *
AJUSTES = dict(muestras=24, paso=1)
SONIDOS = [(1, 'v2_mecanismo', 0.1, 'largo'), (120, 'v2_mecanismo', 0.08, 'largo')]
VOLANTE = 40
CARAS = (dict(rueda=((0.86, 0.56, 0.22), (0.1, 0.045, 0.012)), aro=((0.93, 0.68, 0.34), (0.14, 0.07, 0.02)), sol=(0.9, 0.48, 0.3), corona=(0.5, 0.5, 0.48), base=(0.2, 0.215, 0.205), puente=(0.6, 0.585, 0.54), tornillo=(0.035, 0.075, 0.36), corazon='puente'), dict(rueda=((0.7, 0.71, 0.72), (0.1, 0.11, 0.13)), aro=((0.9, 0.62, 0.26), (0.12, 0.06, 0.02)), sol=(0.92, 0.66, 0.28), corona=(0.34, 0.36, 0.4), base=(0.012, 0.04, 0.115), puente=(0.86, 0.58, 0.24), tornillo=(0.62, 0.4, 0.16), corazon='volante'), dict(rueda=((0.9, 0.47, 0.3), (0.12, 0.04, 0.02)), aro=((0.66, 0.66, 0.66), (0.08, 0.08, 0.09)), sol=(0.62, 0.62, 0.63), corona=(0.8, 0.52, 0.22), base=(0.03, 0.03, 0.032), puente=(0.7, 0.4, 0.27), tornillo=(0.035, 0.075, 0.36), corazon='calado'))
ZS, ZP, ZR = (28, 36, 100)
MO = 2 / ZR
RP = ZP * MO / 2
RS = ZS * MO / 2
DC = RP + RS
S = 0.262
GIRO = math.radians(38)
HUNDE = -0.012
NIV = 7
VUELTAS = 3.15

def tornillo(r, m, z=0):
    ran = [(-r * 1.2, -r * 0.13), (r * 1.2, -r * 0.13), (r * 1.2, r * 0.13), (-r * 1.2, r * 0.13)]

    def f(X, Y):
        return np.maximum(np.hypot(X, Y) - r, -np.maximum(np.abs(Y) - r * 0.13, np.abs(X) - r * 2))
    return chapa('Tornillo', contorno(f, -r * 1.1, r * 1.1, -r * 1.1, r * 1.1, r / 22), r * 0.55, r * 0.14, m, z)

def piezas(cara):
    q = cara
    laton = metal('Laton', q['rueda'][0], 0.2, q['rueda'][1], 0.45, 'circular')
    laton2 = metal('LatonClaro', q['aro'][0], 0.16, q['aro'][1], 0.3, 'circular')
    cobre = metal('Sol', q['sol'], 0.16, (0.12, 0.04, 0.02), 0.3, 'circular')
    acero = metal('Acero', q['corona'], 0.2, (0.03, 0.03, 0.028), 0.3, 'circular')
    base = metal('Platina', q['base'], 0.32, (0.015, 0.02, 0.018), 0.5, 'perla', 1.0, fuerza=0.16)
    puente = metal('Puente', q['puente'], 0.26, (0.05, 0.045, 0.035), 0.35, 'ginebra', 1.0, fuerza=0.2)
    azul = metal('AzulTemple', q['tornillo'], 0.14, (0.01, 0.01, 0.03), 0.4)
    azul2 = metal('Espiral', (0.05, 0.13, 0.5), 0.16, (0.01, 0.01, 0.03), 0.2)
    rubi = mat('Rubi', (0.62, 0.006, 0.03), 0.04, trans=0.75, ior=1.76)
    oscuro = mat('Hueco', (0.012, 0.011, 0.01), 0.6)
    P = []

    def ad(o, loc=(0, 0, 0), g=0, v=0):
        P.append((o.data, loc, g, v))
        bpy.data.objects.remove(o)
    ad(chapa('Platina', [circ(1.085, 160)], 0.03, 0.004, base, -0.125))
    ad(torno('Collar', [(1.055, -0.1), (1.055, 0.012), (1.062, 0.02), (1.108, 0.02), (1.116, 0.012), (1.116, -0.13)], laton2, 160))
    for k in range(8):
        ad(tornillo(0.021, azul, 0.018), (1.086 * math.cos(k * math.pi / 4 + 0.39), 1.086 * math.sin(k * math.pi / 4 + 0.39), 0), k * 1.37)
    ad(chapa('Corona', [circ(1.052, 200), dientes(ZR, MO, True)], 0.055, 0.0035, acero, -0.045), v=-ZP / ZR)
    ad(chapa('Sol', [dientes(ZS, MO)] + calados(0.085, 0.215, 5, 0.026, 0.012, curva=0.5), 0.06, 0.004, cobre, -0.05), v=ZP / ZS, g=math.pi / ZS)
    ad(chapa('Pinon', [dientes(14, 0.0125), circ(0.03, 40)], 0.05, 0.003, acero, 0.01), v=ZP / ZS)
    ad(torno('Eje', [(0, 0.085), (0.016, 0.085), (0.02, 0.08), (0.02, -0.1)], acero, 40), v=ZP / ZS)
    pos = [(DC * math.cos(a), DC * math.sin(a)) for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2)]
    aro = chapa('PlanetaAro', [dientes(ZP, MO), circ(1.12 * S + 0.004, 140)], 0.058, 0.004, laton, -0.045)
    rueda = chapa('PlanetaRueda', [dientes(ZP, MO)] + calados(0.075, 0.292, 6, 0.024, 0.016), 0.05, 0.004, laton, -0.045)
    for k, (x, y) in enumerate(pos):
        a = k * math.pi / 2
        g = 0
        P.append(((aro if k % 2 == 0 else rueda).data, (x, y, 0), g, -1))
        if k % 2:
            ad(torno('Cubo', [(0, 0.02), (0.028, 0.02), (0.034, 0.014), (0.05, 0.012), (0.055, 0.006), (0.055, -0.05)], laton2, 64), (x, y, 0), 0, -1)
    bpy.data.objects.remove(aro)
    bpy.data.objects.remove(rueda)

    def cap(X, Y, a, b, r0, r1):
        ax, ay = a
        bx, by = b
        h = np.clip(((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
        return np.hypot(X - ax - h * (bx - ax), Y - ay - h * (by - ay)) - (r0 + (r1 - r0) * h)

    def sm(a, b, k):
        h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
        return b + (a - b) * h - k * h * (1 - h)

    def fp(q):

        def f(X, Y):
            X, Y = (q * X, q * Y)
            c, s_ = (math.cos(-0.78), math.sin(-0.78))
            d = np.hypot(X, Y) - 0.115
            d = sm(d, cap(X, Y, (0, 0), (0.09, 0.62), 0.06, 0.05), 0.1)
            d = sm(d, np.hypot(X - 0.0, Y - DC) - 0.088, 0.06)
            d = sm(d, cap(X, Y, (0, DC), (0.42, 0.9), 0.045, 0.055), 0.09)
            return np.minimum(d, np.hypot(X - 0.44, Y - 0.905) - 0.062)
        return f

    def fu(X, Y):
        return sm(fp(1)(X, Y), fp(-1)(X, Y), 0.04)
    if cara['corazon'] == 'puente':
        ag = [circ(0.036, 48), circ(0.036, 48, 0, DC), circ(0.036, 48, 0, -DC)]
        ad(chapa('Puente', contorno(fu, -0.6, 0.6, -1.02, 1.02, 0.006) + ag, 0.034, 0.008, puente, 0.068, 3))
        for x, y in ((0, 0), (0, DC), (0, -DC)):
            ad(torno('Chaton', [(0.022, 0.092), (0.024, 0.104), (0.031, 0.107), (0.038, 0.104), (0.04, 0.098), (0.04, 0.07)], laton2, 56), (x, y, 0))
            ad(torno('Rubi', [(0.0045, 0.088), (0.006, 0.097), (0.014, 0.102), (0.022, 0.1), (0.0245, 0.094), (0.0245, 0.07)], rubi, 48), (x, y, 0))
            ad(torno('Pivote', [(0, 0.097), (0.003, 0.0965), (0.0045, 0.094), (0.0045, 0.05)], acero, 20), (x, y, 0))
        for q in (1, -1):
            ad(tornillo(0.026, azul, 0.1), (q * 0.44, q * 0.905, 0), 0.7 * q + 0.3)
            ad(torno('Pilar', [(0.03, 0.07), (0.03, -0.1)], laton2, 32), (q * 0.44, q * 0.905, 0))
            ad(tornillo(0.014, azul, 0.1), (q * 0.052, q * 0.3, 0), 1.1 * q)
    if cara['corazon'] == 'volante':
        ro = [circ(0.4, 150), circ(0.355, 150)]
        ad(chapa('VolanteAro', ro, 0.04, 0.006, laton2, 0.07), v='volante')
        ad(chapa('VolanteRayos', calado_brazos(0.372, 3), 0.018, 0.004, laton2, 0.08), v='volante')
        for k in range(12):
            a = k * math.pi / 6 + 0.2
            o = torno('Pesa', [(0, 0.03), (0.012, 0.03), (0.016, 0.026), (0.016, 0), (0.007, 0), (0.007, -0.012)], cobre, 20)
            o.data.transform(Matrix.Translation((0.398 * math.cos(a), 0.398 * math.sin(a), 0.09)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
            ad(o, v='volante')
        cv = bpy.data.curves.new('Espiral', 'CURVE')
        cv.dimensions = '3D'
        cv.bevel_depth = 0.0032
        cv.bevel_resolution = 2
        sp = cv.splines.new('POLY')
        m = 700
        sp.points.add(m)
        for i in range(m + 1):
            u = i / m
            r = 0.045 + 0.165 * u
            w = u * 2 * math.pi * 8
            sp.points[i].co = (r * math.cos(w), r * math.sin(w), 0.118, 1)
        o = bpy.data.objects.new('Espiral', cv)
        bpy.context.scene.collection.objects.link(o)
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(o)
        me.materials.clear()
        me.materials.append(azul2)
        me.shade_smooth()
        o = bpy.data.objects.new('Espiral', me)
        bpy.context.scene.collection.objects.link(o)
        ad(o, v='espiral')
        ad(torno('EjeVol', [(0, 0.15), (0.01, 0.15), (0.02, 0.138), (0.02, 0.05)], acero, 32), v='volante')

        def gallo(X, Y):
            return sdf_une(np.hypot(X, Y) - 0.075, sdf_une(sdf_capsula(X, Y, (0.0, 0.0), (-0.42, 0.62), 0.05, 0.075), np.hypot(X + 0.5, Y - 0.74) - 0.13, 0.1), 0.08)
        ad(chapa('Gallo', contorno(gallo, -0.8, 0.2, -0.2, 1.0, 0.006) + [circ(0.03, 48)], 0.03, 0.007, puente, 0.145, 3))
        ad(torno('Pilar', [(0.05, 0.146), (0.05, -0.1)], laton2, 32), (-0.5, 0.74, 0))
        ad(tornillo(0.034, azul, 0.174), (-0.5, 0.74, 0), 0.6)
        ad(torno('Chaton', [(0.018, 0.168), (0.02, 0.18), (0.027, 0.184), (0.036, 0.18), (0.038, 0.172), (0.038, 0.15)], laton2, 56))
        ad(torno('Rubi', [(0, 0.176), (0.012, 0.175), (0.02, 0.17), (0.02, 0.15)], rubi, 48))
    if cara['corazon'] == 'calado':

        def tres(X, Y):
            d = np.maximum(np.hypot(X, Y) - 0.1, 0 * X - 1)
            for k in range(3):
                a = k * 2 * math.pi / 3 + 0.5
                d = sdf_une(d, sdf_capsula(X, Y, (0.0, 0.0), (0.66 * math.cos(a), 0.66 * math.sin(a)), 0.04, 0.026), 0.1)
                d = sdf_une(d, np.hypot(X - 0.7 * math.cos(a), Y - 0.7 * math.sin(a)) - 0.062, 0.05)
            return d
        ad(chapa('Tres', contorno(tres, -0.85, 0.85, -0.85, 0.85, 0.006) + [circ(0.045, 48)], 0.034, 0.009, puente, 0.068, 3))
        ad(torno('Chaton', [(0.028, 0.092), (0.03, 0.106), (0.038, 0.11), (0.048, 0.106), (0.05, 0.098), (0.05, 0.07)], laton2, 56))
        ad(torno('Rubi', [(0.005, 0.088), (0.008, 0.1), (0.018, 0.106), (0.028, 0.103), (0.03, 0.096), (0.03, 0.07)], rubi, 48))
        for k in range(3):
            a = k * 2 * math.pi / 3 + 0.5
            ad(tornillo(0.032, azul, 0.1), (0.7 * math.cos(a), 0.7 * math.sin(a), 0), k * 1.3)
            ad(torno('Pilar', [(0.03, 0.07), (0.03, -0.1)], laton2, 32), (0.7 * math.cos(a), 0.7 * math.sin(a), 0))
    for a in (-0.78, 2.36):
        ad(tornillo(0.032, azul, -0.096), (0.8 * math.cos(a), 0.8 * math.sin(a), 0), a * 2)
        xy = (0.7 * math.cos(a + 0.15), 0.7 * math.sin(a + 0.15), 0)
        ad(torno('Rubi2', [(0.0035, -0.094), (0.006, -0.087), (0.014, -0.08), (0.022, -0.082), (0.028, -0.09), (0.03, -0.1)], rubi, 48), xy)
        ad(torno('Chaton2', [(0.028, -0.092), (0.03, -0.084), (0.038, -0.083), (0.042, -0.09), (0.042, -0.1)], laton2, 56), xy)
        ad(torno('Aceitera', [(0, -0.0955), (0.006, -0.0955)], oscuro, 16), xy)
    return (P, pos)

def calado_brazos(r, k):

    def f(X, Y):
        d = np.hypot(X, Y) - 0.052
        for i in range(k):
            a = i * 2 * math.pi / k
            d = sdf_une(d, sdf_capsula(X, Y, (0, 0), (r * math.cos(a), r * math.sin(a)), 0.02, 0.016), 0.03)
        return d
    return contorno(f, -r * 1.08, r * 1.08, -r * 1.08, r * 1.08, 0.006)

def construir(s, n):
    MU = [piezas(c) for c in CARAS]
    pos = MU[0][1]
    col = [bpy.data.collections.new(f'Nivel{k}') for k in range(NIV)]
    vel = math.radians(17) / 24

    def fase(o, g, v):
        for f in (1, n):
            o.rotation_euler.z = g + v * vel * (f - 1)
            o.keyframe_insert('rotation_euler', index=2, frame=f)
        for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for p in fc.keyframe_points:
                p.interpolation = 'LINEAR'

    def late(o, am):
        for f in range(1, n + 1):
            o.rotation_euler.z = am * math.sin(2 * math.pi * f / VOLANTE)
            o.keyframe_insert('rotation_euler', index=2, frame=f)
    for k, c in enumerate(col):
        for me, loc, g, v in MU[k % 3][0]:
            o = bpy.data.objects.new(me.name, me)
            c.objects.link(o)
            o.location = loc
            o.rotation_euler.z = g
            if v == 'volante':
                late(o, 1.25)
            elif v == 'espiral':
                late(o, 0.35)
            elif v:
                fase(o, g, v)
        for j in (0, 2):
            if k + 1 < NIV and (j == 0 or k < 5):
                e = bpy.data.objects.new('Dentro', None)
                e.instance_type = 'COLLECTION'
                e.instance_collection = col[k + 1]
                c.objects.link(e)
                e.location = (*pos[j], HUNDE)
                e.scale = (S,) * 3
                e.rotation_euler.z = GIRO + j * 0.9
    M = Matrix.Rotation(GIRO, 2) * S
    I = Matrix.Identity(2)
    c2 = (I - M).inverted() @ Vector((pos[0][0], pos[0][1]))
    cz = HUNDE / (1 - S)
    raiz = bpy.data.objects.new('Raiz', None)
    s.collection.objects.link(raiz)
    mundo = bpy.data.objects.new('Mundo', None)
    s.collection.objects.link(mundo)
    mundo.instance_type = 'COLLECTION'
    mundo.instance_collection = col[0]
    mundo.parent = raiz
    mundo.location = (-c2.x, -c2.y, -cz)
    oro = metal('OroCaja', (0.9, 0.62, 0.26), 0.12, (0.12, 0.06, 0.02), 0.4, None)
    cj = torno('Caja', [(1.12, -0.16), (1.12, 0.06), (1.135, 0.085), (1.17, 0.1), (1.22, 0.1), (1.27, 0.07), (1.3, 0.0), (1.29, -0.12), (1.22, -0.25)], oro, 200)
    cj.parent = mundo
    e0 = 0.74
    L = math.log(1 / S)
    for f in range(1, n + 1):
        u = (f - 1) / (n - 1)
        t = VUELTAS * (u * 0.86 + 0.14 * suave(u))
        k = e0 * math.exp(L * t)
        raiz.scale = (k,) * 3
        raiz.rotation_euler.z = -GIRO * t + 1.95
        raiz.keyframe_insert('scale', frame=f)
        raiz.keyframe_insert('rotation_euler', index=2, frame=f)
    s.cycles.adaptive_threshold = 0.04
    s.cycles.max_bounces = 4
    s.cycles.glossy_bounces = 3
    cielo('brown_photostudio_02', 0.16, giro=1.2, color=(0.62, 1.0, 0.78), visible=False)
    luz('AREA', (-2.3, 2.6, 1.7), 300, (0, 0, 0), 1.5, (1, 0.74, 0.46), tam_y=0.8)
    luz('AREA', (2.6, 1.2, 2.4), 18, (0, 0, 0), 1.6, (0.5, 0.88, 0.74))
    luz('AREA', (0.4, -2.2, 2.6), 8, (0, 0, 0), 1.2, (1, 0.8, 0.6))
    c = camara((0, -1.42, 1.82), (0, 0, 0), 50, foco=(0, 0, 0), f=0.7)
    an = None
    Q = [(1, -8, 56), (75, 16, 38), (150, -26, 52), (n, -4, 34)]
    az = np.interp(np.arange(-59, n + 61), [q[0] for q in Q], [q[1] for q in Q])
    el = np.interp(np.arange(-59, n + 61), [q[0] for q in Q], [q[2] for q in Q])
    w = np.exp(-0.5 * (np.arange(-50, 51) / 20) ** 2)
    w /= w.sum()
    for f in range(1, n + 1):
        i = f + 59
        a = math.radians((az[i - 50:i + 51] * w).sum())
        e = math.radians((el[i - 50:i + 51] * w).sum())
        l = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * 2.31
        q = (-l).to_track_quat('-Z', 'Y')
        if an is not None:
            q.make_compatible(an)
        an = q.copy()
        c.location = l
        c.rotation_quaternion = q
        c.keyframe_insert('location', frame=f)
        c.keyframe_insert('rotation_quaternion', frame=f)

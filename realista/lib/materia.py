from bloque_c import *
from nucleo import *
AUREO = math.pi * (3 - math.sqrt(5))
NG = 987
R = 0.25

def _oro(k):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=0.5)
    o = bpy.context.object
    for v in o.data.vertices:
        p = v.co * 1.0
        q = Vector((p.x * 1.15, p.y * 0.92, p.z * 0.72))
        d = noise.fractal(p * 2.6 + Vector((k * 9, 0, 0)), 0.8, 2.1, 4) * 0.16 + noise.cell(p * 4 + Vector((k * 3, 1, 2))) * 0.035
        v.co = q * (1 + d)
    o.data.shade_smooth()
    return o

def _pirita(k):
    rnd = random.Random(k)
    V = []
    C = []
    for i in range(7):
        t = 0.62 if i == 0 else 0.18 + 0.22 * rnd.random()
        c = Vector((0, 0, 0)) if i == 0 else Vector([rnd.uniform(-0.34, 0.34) for _ in range(3)])
        e = Euler([rnd.uniform(-0.5, 0.5) * (i > 0) for _ in range(3)])
        b = len(V)
        for x in (-1, 1):
            for y in (-1, 1):
                for z in (-1, 1):
                    V.append(tuple(c + e.to_matrix() @ Vector((x * t / 2, y * t / 2, z * t / 2))))
        C += [tuple((b + j for j in f)) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    o = malla('Pirita', V, C)
    m = o.modifiers.new('B', 'BEVEL')
    m.width = 0.018
    m.segments = 2
    return o

def _cuarzo(k):
    rnd = random.Random(k + 50)
    V = []
    C = []
    for i in range(4):
        h = 1.0 if i == 0 else rnd.uniform(0.4, 0.7)
        r = 0.24 if i == 0 else rnd.uniform(0.09, 0.15)
        e = Euler((0, 0, 0)) if i == 0 else Euler((rnd.uniform(-0.7, 0.7), rnd.uniform(-0.7, 0.7), 0))
        off = Vector((0, 0, -0.5))
        b = len(V)
        M = e.to_matrix()
        a0 = rnd.random()
        for z, q in ((0, 0.96), (h * rnd.uniform(0.62, 0.72), 1)):
            for j in range(6):
                a = a0 + j * math.pi / 3
                V.append(tuple(off + M @ Vector((math.cos(a) * r * q * (1 + 0.12 * math.sin(j * 2.3 + k)), math.sin(a) * r * q * (1 + 0.1 * math.cos(j * 1.7 + k)), z))))
        V.append(tuple(off + M @ Vector((r * 0.18, r * 0.1, h))))
        V.append(tuple(off + M @ Vector((0, 0, -0.05))))
        C += [(b + j, b + (j + 1) % 6, b + 6 + (j + 1) % 6, b + 6 + j) for j in range(6)] + [(b + 6 + j, b + 6 + (j + 1) % 6, b + 12) for j in range(6)] + [(b + (j + 1) % 6, b + j, b + 13) for j in range(6)]
    o = malla('Cuarzo', V, C)
    m = o.modifiers.new('B', 'BEVEL')
    m.width = 0.01
    m.segments = 2
    return o

def _materiales():
    O, a = material('Oro', Metallic=1.0)
    p = a.obj()
    u = a.atrib('azar', 'INSTANCER')
    r = a.ruido(p, 6, 6, 0.65)
    suc = a.rango(a.ruido(p, 3.1, 5, 0.7), 0.5, 0.68)
    a.pon(Base_Color=a.mix(suc, a.mix(u, (1, 0.6, 0.2), (0.95, 0.5, 0.14)), (0.1, 0.055, 0.025)), Roughness=a.rango(r, 0.3, 0.75, 0.16, 0.46) + suc * 0.3, Metallic=1 - suc * 0.8, Normal=a.bump(a.ruido(p, 14, 6, 0.65), 0.05, 0.6))
    P, a = material('Pirita', Metallic=1.0)
    p = a.obj()
    est = a.m('SINE', a.xyz(p)[2] * 150)
    a.pon(Base_Color=a.mix(a.ruido(p, 4), (0.78, 0.6, 0.3), (0.62, 0.4, 0.16)), Roughness=a.rango(a.ruido(p, 9, 5), 0.35, 0.7, 0.14, 0.42), Normal=a.bump(est * 0.15 + a.ruido(p, 20, 4), 0.012, 0.6))
    Q, a = material('Cuarzo', IOR=1.54)
    p = a.obj()
    t = a.ruido(p, 3.2, 5, 0.6)
    a.pon(Base_Color=a.rampa(t, ((0.3, (0.42, 0.17, 0.04)), (0.55, (0.92, 0.56, 0.2)), (0.75, (1, 0.86, 0.62)))), Transmission_Weight=a.rango(t, 0.35, 0.7, 0.95, 0.55), Roughness=a.rango(a.ruido(p, 8, 5), 0.4, 0.7, 0.05, 0.34), Subsurface_Weight=0.0)
    a.pon(Normal=a.bump(a.ruido(a.vm('MULTIPLY', p, (2, 2, 16)), 3, 4), 0.02, 0.5))
    return (O, P, Q)

def construir_materia(s, n, desfase=0, ordena=176):
    c = cielo('photo_studio_loft_hall', 0.035, giro=1.2, color=(0.55, 0.68, 1.0), visible=False)
    O, Pi, Q = _materiales()
    bases = []
    for k in range(3):
        bases.append(normaliza(poner(_oro(k), O)))
    for k in range(2):
        bases.append(normaliza(poner(_pirita(k), Pi)))
    for k in range(3):
        bases.append(normaliza(poner(_cuarzo(k), Q)))
    rocas = []
    for nom, filtro in (('stone_01', 'LOD1'), ('rock_07', 'LOD2'), ('rock_09', 'LOD1'), ('namaqualand_stones_01', 'LOD1')):
        p = modelo(nom, '1k')
        for o in mallas(p):
            if filtro in o.name:
                rocas.append(normaliza(o))
            else:
                bpy.data.objects.remove(o)
    bases += rocas
    nr = len(rocas)
    g = np.random.default_rng(11)
    N = NG
    i = np.arange(N) + 0.5
    fr = np.sqrt(i / N)
    r = R * fr ** 1.16
    th = i * AUREO
    paso = R * math.sqrt(math.pi / N) * 1.16 * fr ** 0.16
    dom = -0.1 * (r / R) ** 2 * 0.6 + 0.018 * np.exp(-(r / 0.045) ** 2)
    orden = [k * AUREO % (2 * math.pi) for k in range(55)]
    brazo = np.argsort(np.argsort(orden))[np.arange(N) % 55]
    tipo = np.empty(N, int)
    az = g.random(N)
    for k in range(N):
        b = brazo[k] % 5
        if k < 55:
            tipo[k] = (0, 1, 13, 15, 8, 2, 10)[g.integers(0, 7)]
        elif b == 0:
            tipo[k] = g.integers(0, 3) if az[k] < 0.4 else (13, 15, 8)[g.integers(0, 3)] if az[k] < 0.92 else 3 + g.integers(0, 2)
        else:
            tipo[k] = {1: 10, 2: 8, 3: 5 + g.integers(0, 3), 4: (13, 15)[g.integers(0, 2)]}[b]
    roca = tipo >= 8
    tam = paso * np.where(roca, 1.22, np.where(tipo >= 5, 1.42, 1.04)) * (0.74 + 0.44 * g.random(N))
    tam[:34] *= 0.92
    Po = np.stack([r * np.cos(th), r * np.sin(th), dom + paso * 0.1 * (g.random(N) - 0.5)], 1)
    Po[:, :2] += paso[:, None] * 0.055 * g.normal(size=(N, 2))
    Ro = np.stack([g.normal(0, 0.1, N), -0.12 + g.normal(0, 0.1, N), th], 1)
    cz = (tipo >= 5) & (tipo < 8)
    Ro[cz, 1] = math.radians(66) + g.normal(0, 0.1, cz.sum())
    Ro[cz, 0] = g.normal(0, 0.08, cz.sum())
    Ro[roca, 0] = g.uniform(-math.pi, math.pi, roca.sum())
    suelta = np.clip((fr - 0.84) / 0.16, 0, 1) * g.random(N) ** 1.5
    Po[:, :2] *= (1 + 0.16 * suelta)[:, None]
    Po[:, 2] += 0.045 * suelta * g.normal(size=N)
    Ro += suelta[:, None] * g.normal(0, 0.9, (N, 3))
    Pc = np.stack([g.uniform(-0.5, 0.5, N), g.uniform(-0.36, 0.46, N), g.uniform(-0.24, 0.29, N)], 1)
    cam0 = np.array((0.05, -0.62, 0.14))
    cerca = np.linalg.norm(Pc - cam0, axis=1) < 0.25
    Pc[cerca, 1] += 0.45
    Vc = g.normal(0, 0.01, (N, 3))
    Rc = g.uniform(0, 6.28, (N, 3))
    W = g.normal(0, 0.55, (N, 3))
    Rc = Ro + ((Rc - Ro + math.pi) % (2 * math.pi) - math.pi)
    ini = ordena + 54 * fr ** 1.1 + g.random(N) * 7
    dur = 30 + g.random(N) * 10
    mult = np.clip(np.exp(g.normal(0.16, 0.55, N)), 0.5, 3.2)
    giro_c = -1.5 * (0.5 + 0.5 * g.random(N))
    _, ponG = instancias('Materia', bases, Pc, tipo, tam, Rc, az)
    M2 = 5200
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.5)
    d0 = bpy.context.object
    for v in d0.data.vertices:
        v.co *= 1 + 0.45 * noise.noise(v.co * 7)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.5)
    d1 = bpy.context.object
    poner(d0, O)
    mp = mat('Grano', (0.42, 0.3, 0.2), 0.8)
    poner(d1, mp)
    Pd = np.stack([g.uniform(-0.7, 0.7, M2), g.uniform(-0.55, 0.65, M2), g.uniform(-0.34, 0.36, M2)], 1)
    td = 0.0007 + 0.0022 * g.random(M2) ** 4
    Vd = g.normal(0, 0.009, (M2, 3))
    Rd = g.uniform(0, 6.28, (M2, 3))
    fam = g.random(M2) < 0.62
    j = g.uniform(0, N, M2)
    rj = R * np.sqrt(j / N) ** 1.16
    aj = j * AUREO
    aj = np.floor(j) * AUREO + AUREO * 0.5 + g.normal(0, 0.02, M2)
    Pq = np.stack([rj * np.cos(aj), rj * np.sin(aj), -0.06 * (rj / R) ** 2 - 0.004 + 0 * rj], 1)
    inid = 180 + 54 * np.sqrt(j / N) + g.random(M2) * 22
    _, ponD = instancias('Polvillo', [d0, d1], Pd, (g.random(M2) < 0.55).astype(int), td, Rd)

    def vuelo(A, V, B, ini, dur, gt, gc, rot):
        t = gt / 24
        X = A + V * t
        X = X + 0.018 * np.sin(A[:, [1, 2, 0]] * 9 + t * 0.35)
        e = liso((gt - ini) / dur)
        ra = np.hypot(X[:, 0], X[:, 1])
        aa = np.arctan2(X[:, 1], X[:, 0])
        rb = np.hypot(B[:, 0], B[:, 1])
        ab = np.arctan2(B[:, 1], B[:, 0])
        da = (ab - aa + math.pi) % (2 * math.pi) - math.pi
        da = np.where(da < -0.6, da + 2 * math.pi, da)
        a = aa + da * e
        q = ra + (rb - ra) * e
        z = X[:, 2] + (B[:, 2] - X[:, 2]) * e + 0.05 * np.sin(math.pi * e) * (1 - rb / R * 0.5)
        a = a + rot
        return (np.stack([q * np.cos(a), q * np.sin(a), z], 1), e)

    def paso_(f):
        gt = f + desfase
        rot = 0.1 * float(liso(np.array((gt - 176) / 140))) + 0.0011 * max(0, gt - 176)
        X, e = vuelo(Pc, Vc, Po, ini, dur, gt, giro_c, rot)
        A = Rc + W * (np.minimum(gt, ini) / 24)[:, None]
        B = Ro.copy()
        B[:, 2] += rot
        D = (B - A + math.pi) % (2 * math.pi) - math.pi
        ponG(X, A + D * e[:, None], tam * (mult + (1 - mult) * e))
        X, e = vuelo(Pd, Vd, Pq, np.where(fam, inid, 1000000.0), 40, gt, 0, rot * 0.0)
        ponD(X)
    cada_cuadro(paso_)
    g1 = lambda k: k - desfase
    A = luz('AREA', (0.75, 0.95, 0.3), 62, (0, 0.1, 0), 0.7, (0.42, 0.58, 1.0))
    A.visible_volume_scatter = False
    F, a = material('Hondura')
    q = a.vm('LENGTH', a.vec(a.xyz(a.obj())[0] * 0.8, a.xyz(a.obj())[1] * 1.5, 0), sal=1)
    nu = a.ruido(a.obj(), 1.7, 4, 0.6)
    pr = a.valor(1.0)
    a.sale(a.nodo('ShaderNodeEmission', {0: a.rampa(q + (nu - 0.5) * 0.5, ((0, (0.05, 0.088, 0.15)), (0.45, (0.018, 0.034, 0.066)), (1.15, (0.0015, 0.003, 0.007)))), 1: pr}))
    fo = plano(6, (0.1, 2.4, 0.1), F)
    fo.rotation_euler = (math.radians(90), 0, 0)
    fo.visible_diffuse = False
    fo.visible_glossy = False
    H = luz('SPOT', (-1.35, 0.95, 0.95), 0, (0, 0, 0), 0.012, (1.0, 0.7, 0.38), angulo=math.radians(6.5), mezcla=0.16)

    def haz(f):
        q = f + desfase
        L = lambda a, b: float(liso(np.array((q - a) / (b - a))))
        A.data.energy = 62 - 40 * L(40, 130) - 8 * L(170, 240)
        pr.n.outputs[0].default_value = 1 - 0.93 * L(60, 215)
        H.data.energy = 3000 * L(24, 84) * (1 - 0.77 * L(168, 240))
        H.data.spot_size = math.radians(6.5 + 25.5 * L(160, 235))
        H.data.spot_blend = 0.16 + 0.6 * L(160, 235)
        m = mezcla((-0.62, 0.1, -0.05), (0.02, 0.02, 0.0), L(26, 130))
        H.rotation_euler = (Vector(m) - H.location).to_track_quat('-Z', 'Y').to_euler()
        D.outputs[0].default_value = 0.095 - 0.085 * L(165, 240)
    V = niebla((2.6, 2.2, 1.3), (0, 0.1, 0.1), 0.055, 0.45, (1, 0.93, 0.84))
    V.visible_shadow = False
    D = V.active_material.node_tree.nodes.new('ShaderNodeValue')
    V.active_material.node_tree.links.new(D.outputs[0], next((x for x in V.active_material.node_tree.nodes if x.type == 'VOLUME_SCATTER')).inputs['Density'])
    s.cycles.volume_max_steps = 16
    cada_cuadro(haz)
    cam = camara((0.05, -0.62, 0.14), (0, 0, 0.02), 46, foco=(0, 0, 0), f=4.0)
    recorrido(cam, [(g1(1), (0.1, -0.7, 0.13), (0.03, 0.05, 0.045)), (g1(170), (0.05, -0.6, 0.2), (0, 0.02, 0.01)), (g1(272), (0.0, -0.5, 0.6), (0, 0.0, -0.012)), (g1(330), (0.0, -0.46, 0.56), (0, 0.0, -0.012))], 0.002)

from bloquef import *
from bloquef import _ruido, _rango, _op, _color

def ico(sub):
    import bmesh
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1)
    V = np.array([v.co[:] for v in b.verts])
    C = [tuple((v.index for v in f.verts)) for f in b.faces]
    b.free()
    return (V, C)

def ru(V, esc, sem):
    return np.array([noise.noise(Vector((x * esc + sem, y * esc, z * esc))) for x, y, z in V])

def pan(tam=(0.115, 0.092, 0.062), corte=0.015, sem=0, cortes=3, sub=7):
    V, C = ico(sub)
    a, b, c = tam
    P = V * np.array([a, b, c])
    n1 = ru(V, 1.6, sem)
    n2 = ru(V, 5, sem + 9)
    n3 = ru(V, 17, sem + 3)
    P *= (1 + 0.07 * n1 + 0.02 * n2 + 0.006 * n3)[:, None]
    greta = np.zeros(len(V))
    for k in range(cortes):
        x0 = -a * 0.75 + k * a * 0.52
        d = P[:, 0] - x0 + 0.3 * P[:, 1] + 0.006 * np.sin(P[:, 1] * 60 + k)
        up = np.clip(V[:, 2] * 2.0 - 0.55, 0, 1) * np.clip(1.25 - np.abs(P[:, 1]) / (b * 0.72), 0, 1)
        s_ = np.exp(-(d / 0.0085) ** 2) * up
        P[:, 2] -= 0.01 * s_
        l = np.exp(-((d - 0.013) / 0.005) ** 2) * up
        P[:, 2] += 0.0055 * l
        greta = np.maximum(greta, s_)
    zb = -c * 0.62
    P[:, 2] = np.where(P[:, 2] < zb, zb + (P[:, 2] - zb) * 0.06, P[:, 2])
    r1 = np.array([noise.noise(Vector((y * 26 + sem, z * 26, 1.7))) * 0.0085 + noise.noise(Vector((y * 70 + sem, z * 70, 4))) * 0.0021 + noise.noise(Vector((y * 240, z * 240, sem))) * 0.0007 for x, y, z in P])
    xc = corte + r1 - 0.01 * (1 - (P[:, 2] / c) ** 2)
    miga = np.clip((P[:, 0] - xc) / 0.0015, 0, 1)
    borde = np.clip(1 - np.abs(P[:, 0] - xc) / 0.004, 0, 1) * (P[:, 0] <= xc)
    P[:, 0] = np.minimum(P[:, 0], xc)
    P[:, 2] -= P[:, 2].min()
    M = mat('Pan', (0.6, 0.35, 0.15), 0.7, sss=0.45, sesc=0.005, radio=(1, 0.55, 0.25))
    N = M.node_tree
    bs = N.nodes['Principled BSDF']
    K = N.links.new
    tc = N.nodes.new('ShaderNodeTexCoord').outputs['Object']

    def at(n):
        q = N.nodes.new('ShaderNodeAttribute')
        q.attribute_name = n
        return q.outputs['Fac']
    sx = N.nodes.new('ShaderNodeSeparateXYZ')
    K(tc, sx.inputs[0])
    g = _ruido(N, tc, 28, 6, 0.65)
    f = _ruido(N, tc, 260, 4, 0.7)
    co = _color(N, (0.42, 0.165, 0.045), (0.115, 0.034, 0.01), _rango(N, g, 0.36, 0.64, 0, 1))
    co = _color(N, co, (0.62, 0.33, 0.12), _op(N, 'MULTIPLY', _rango(N, f, 0.5, 0.72, 0, 1), 0.5))
    co = _color(N, co, (0.74, 0.5, 0.24), _op(N, 'MULTIPLY', at('greta'), 0.85))
    ha = _ruido(N, tc, 46, 6, 0.75)
    ge = N.nodes.new('ShaderNodeNewGeometry')
    nz = N.nodes.new('ShaderNodeSeparateXYZ')
    K(ge.outputs['Normal'], nz.inputs[0])
    co = _color(N, co, (0.86, 0.8, 0.7), _op(N, 'MULTIPLY', _op(N, 'MULTIPLY', _rango(N, ha, 0.52, 0.7, 0, 0.34), _rango(N, nz.outputs[2], 0.1, 0.7, 0, 1)), _op(N, 'SUBTRACT', 1, at('greta'))))
    v = N.nodes.new('ShaderNodeTexVoronoi')
    v.feature = 'SMOOTH_F1'
    v.inputs['Scale'].default_value = 330
    v.inputs['Smoothness'].default_value = 0.55
    di = N.nodes.new('ShaderNodeTexNoise')
    di.inputs['Scale'].default_value = 60
    K(tc, di.inputs['Vector'])
    mv = N.nodes.new('ShaderNodeVectorMath')
    mv.operation = 'MULTIPLY_ADD'
    mv.inputs[1].default_value = (0.012,) * 3
    K(di.outputs['Color'], mv.inputs[0])
    K(tc, mv.inputs[2])
    K(mv.outputs[0], v.inputs['Vector'])
    v2 = N.nodes.new('ShaderNodeTexVoronoi')
    v2.feature = 'SMOOTH_F1'
    v2.inputs['Scale'].default_value = 105
    v2.inputs['Smoothness'].default_value = 0.35
    K(mv.outputs[0], v2.inputs['Vector'])
    al = _op(N, 'MINIMUM', _rango(N, v.outputs['Distance'], 0.08, 0.36, 0, 1), _rango(N, v2.outputs['Distance'], 0.1, 0.24, 0, 1))
    mi = _color(N, (0.6, 0.41, 0.21), (0.84, 0.69, 0.46), al)
    mi = _color(N, mi, (0.92, 0.81, 0.61), _op(N, 'MULTIPLY', _rango(N, f, 0.45, 0.7, 0, 1), 0.4))
    K(_color(N, co, mi, at('miga')), bs.inputs['Base Color'])
    K(_rango(N, at('miga'), 0, 1, 0.55, 0.9), bs.inputs['Roughness'])
    h = _op(N, 'ADD', _op(N, 'MULTIPLY', _op(N, 'MULTIPLY', al, at('miga')), 1.0), _op(N, 'ADD', _op(N, 'MULTIPLY', f, 0.16), _op(N, 'MULTIPLY', g, 0.12)))
    bu = N.nodes.new('ShaderNodeBump')
    bu.inputs['Strength'].default_value = 0.55
    bu.inputs['Distance'].default_value = 0.0011
    K(h, bu.inputs['Height'])
    K(bu.outputs[0], bs.inputs['Normal'])
    o = malla('Pan', [tuple(p) for p in P], C, M, True)
    for n_, q in (('miga', miga), ('greta', greta)):
        z = o.data.attributes.new(n_, 'FLOAT', 'POINT')
        z.data.foreach_set('value', q.astype('f'))
    return o

def panecillo(k=0, corte=None, sem=0, esc=1.2, tinte=(0.92, 0.7, 0.46)):
    P = modelo('hamburger_buns', '2k')
    bpy.context.view_layer.update()
    x = sorted(mallas(P), key=lambda o: o.name)[k]
    me = x.data.copy()
    me.transform(Matrix.Translation(-x.matrix_world.translation) @ x.matrix_world)
    me.transform(Matrix.Scale(esc, 4))
    M0 = me.materials[0]
    for y in [P] + hijos(P):
        bpy.data.objects.remove(y)
    o = bpy.data.objects.new('Panecillo', me)
    bpy.context.scene.collection.objects.link(o)
    su = o.modifiers.new('S', 'SUBSURF')
    su.levels = su.render_levels = 2 if corte is None else 4
    dg = bpy.context.evaluated_depsgraph_get()
    m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o)
    M = bpy.data.materials.get('PanReal')
    if M is None:
        M = M0.copy()
        M.name = 'PanReal'
        N = M.node_tree
        K = N.links.new
        b = next((q for q in N.nodes if q.type == 'BSDF_PRINCIPLED'))
        s0 = b.inputs['Base Color'].links[0].from_socket
        b.inputs['Subsurface Weight'].default_value = 0.25
        b.inputs['Subsurface Radius'].default_value = (1, 0.5, 0.2)
        b.inputs['Subsurface Scale'].default_value = 0.006

        def at(n):
            q = N.nodes.new('ShaderNodeAttribute')
            q.attribute_name = n
            return q.outputs['Fac']
        tc = N.nodes.new('ShaderNodeTexCoord').outputs['Object']
        f = _ruido(N, tc, 300, 4, 0.7)
        g = _ruido(N, tc, 60, 4, 0.6)
        mi = _color(N, (0.8, 0.64, 0.42), (0.93, 0.84, 0.66), _rango(N, g, 0.35, 0.65, 0, 1))
        mi = _color(N, mi, (0.5, 0.32, 0.15), _op(N, 'MULTIPLY', at('hueco'), 0.75))
        mi = _color(N, mi, (0.62, 0.36, 0.14), _op(N, 'MULTIPLY', at('orilla'), 0.8))
        K(_color(N, _color(N, s0, tinte, 1.0, 'MULTIPLY'), mi, at('miga')), b.inputs['Base Color'])
        r = b.inputs['Roughness']
        r0 = r.links[0].from_socket if r.links else 0.7
        K(_rango(N, at('miga'), 0, 1, r0, 0.92) if isinstance(r0, float) else _color(N, r0, (0.92, 0.92, 0.92), at('miga')), r)
        n0 = b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].links else None
        bu = N.nodes.new('ShaderNodeBump')
        bu.inputs['Distance'].default_value = 0.0007
        K(_op(N, 'MULTIPLY', at('miga'), 0.6), bu.inputs['Strength'])
        K(f, bu.inputs['Height'])
        if n0:
            K(n0, bu.inputs['Normal'])
        K(bu.outputs[0], b.inputs['Normal'])
    m2.materials.clear()
    m2.materials.append(M)
    m2.shade_smooth()
    n = len(m2.vertices)
    V = np.empty(n * 3)
    m2.vertices.foreach_get('co', V)
    V = V.reshape(-1, 3)
    A = {q: np.zeros(n, 'f') for q in ('miga', 'hueco', 'orilla')}
    if corte is not None:
        dy = np.abs(V[:, 1]) / np.abs(V[:, 1]).max()
        xc = np.zeros(n)
        hu = np.zeros(n)
        for i in np.nonzero(V[:, 0] > corte - 0.022)[0]:
            y, z = (V[i, 1], V[i, 2])
            q = Vector((y, z, sem * 0.37))
            w = noise.noise_vector(q * 90) * 0.004
            d1 = noise.voronoi((q + w) * 62)[0][0]
            d2 = noise.voronoi((q + w) * 150 + Vector((3, 1, sem)))[0][0]
            d3 = noise.voronoi((q + w) * 330 + Vector((7, 2, sem)))[0][0]
            gr = noise.noise(q * 22)
            h1 = max(0, 1 - d1 / (0.3 + 0.22 * gr)) if gr > -0.25 else 0
            h2 = max(0, 1 - d2 / 0.4)
            h3 = max(0, 1 - d3 / 0.45)
            xc[i] = corte + 0.0075 * noise.noise(q * 24 + Vector((sem, 0, 0))) + 0.0022 * noise.noise(q * 75) - 0.0052 * h1 ** 0.7 - 0.0021 * h2 ** 0.8 - 0.0008 * h3
            hu[i] = min(1, h1 * 1.3 + h2 * 0.55)
        k_ = (V[:, 0] > corte - 0.022) & (V[:, 0] > xc)
        X0 = V[:, 0].copy()
        V[k_, 0] = xc[k_]
        A['miga'][k_] = 1
        A['hueco'][k_] = hu[k_]
        A['orilla'][k_] = np.clip(1 - (X0[k_] - xc[k_]) / 0.0035, 0, 1)
    V[:, 2] -= V[:, 2].min()
    m2.vertices.foreach_set('co', V.ravel())
    m2.update()
    for q, v in A.items():
        a = m2.attributes.new(q, 'FLOAT', 'POINT')
        a.data.foreach_set('value', v)
    o = bpy.data.objects.new('Panecillo', m2)
    bpy.context.scene.collection.objects.link(o)
    return o

def migas(m, centro, n=90, sem=2, r=0.09):
    V, C = ico(2)
    rnd = random.Random(sem)
    for i in range(n):
        s_ = rnd.uniform(0.0006, 0.0024) * (1.6 if rnd.random() < 0.08 else 1)
        k = rnd.random() * 99
        P = [Vector(p) * (1 + 0.7 * noise.noise(Vector(p) * 1.6 + Vector((k, 0, 0)))) for p in V]
        o = malla('Miga', [tuple(p * s_) for p in P], C, m, True)
        d = r * rnd.random() ** 1.4
        t = rnd.random() * 6.28
        o.location = (centro[0] + d * math.cos(t) * 1.4, centro[1] + d * math.sin(t), centro[2] + s_ * 0.6)

def lino(tam=(0.42, 0.3), sem=1, q=150, m=None, alto=0.01):
    V = []
    C = []
    U = []
    for j in range(q + 1):
        for i in range(q + 1):
            u, v = (i / q, j / q)
            x = (u - 0.5) * tam[0]
            y = (v - 0.5) * tam[1]
            e = 0.006 * noise.noise(Vector((u * 7, v * 7, sem)))
            z = alto * (0.55 * abs(noise.noise(Vector((x * 9 + sem, y * 5, 1)))) + 0.45 * abs(noise.noise(Vector((x * 4 - y * 13, sem, 2)))) + 0.35 * max(0, 1 - abs(noise.noise(Vector((x * 7 + y * 6, y * 9 - x * 3, sem + 5)))) / 0.1) ** 2) + 0.0014 * noise.noise(Vector((x * 60, y * 60, sem))) + 0.0018
            z += 0.0022 * math.exp(-((x - tam[0] * 0.17) / 0.003) ** 2) - 0.0 * y
            V.append((x + e, y + 0.007 * noise.noise(Vector((u * 8, v * 8, sem + 3))), max(0.001, z)))
            U.append((x, y))
    for j in range(q):
        for i in range(q):
            a = j * (q + 1) + i
            C.append((a, a + 1, a + q + 2, a + q + 1))
    o = malla('Lino', V, C, m, True)
    uv = o.data.uv_layers.new(name='UV')
    uv.data.foreach_set('uv', np.array([U[l.vertex_index] for l in o.data.loops], 'f').ravel())
    so = o.modifiers.new('S', 'SOLIDIFY')
    so.thickness = 0.0009
    so.offset = 1
    return o

def vaso(alto=0.105, r=0.036, nivel=0.066, sem=5):
    g = mat('Vidrio', (1, 1, 1), 0.02, trans=1, ior=1.45)
    f = mat('VidrioHumedo', (0.96, 0.98, 1), 0.16, trans=1, ior=1.45)
    N = f.node_tree
    tc = N.nodes.new('ShaderNodeTexCoord').outputs['Object']
    q = _ruido(N, tc, 60, 5, 0.7)
    N.links.new(_rango(N, q, 0.42, 0.6, 0.05, 0.3), N.nodes['Principled BSDF'].inputs['Roughness'])
    P = bpy.data.objects.new('Vaso', None)
    bpy.context.scene.collection.objects.link(P)
    e = 0.0022
    R = lambda z: r * (0.86 + 0.14 * z / alto)
    pr = [(0, 0.0008), (r * 0.7, 0.0008), (r * 0.83, 0.0014), (R(0) + 0.0002, 0.0045)] + [(R(z), z) for z in np.linspace(0.008, alto - 0.002, 14)] + [(R(alto) - 0.0004, alto - 0.0004), (R(alto) - e * 0.5, alto), (R(alto) - e + 0.0003, alto - 0.0006)] + [(R(z) - e, z) for z in np.linspace(alto - 0.003, 0.014, 14)] + [(r * 0.7, 0.0105), (r * 0.4, 0.0095), (0, 0.0092)]
    o = torno('Vidrio', pr, f, 96)
    o.parent = P
    o.visible_shadow = False
    ag = mat('AguaVaso', (1, 1, 1), 0.0, trans=1, ior=1.333)
    w = [(0, 0.0093), (r * 0.4, 0.0096), (r * 0.7, 0.0106)] + [(R(z) - e + 0.00015, z) for z in np.linspace(0.014, nivel, 8)] + [(R(nivel) - e - 0.0012, nivel - 0.0009), (R(nivel) - e - 0.004, nivel - 0.0014), (0, nivel - 0.0015)]
    o = torno('Agua', w, ag, 96)
    o.parent = P
    o.visible_shadow = False
    V, C = ico(2)
    got = bpy.data.meshes.new('Gota')
    got.from_pydata([tuple(v) for v in V], [], C)
    got.shade_smooth()
    got.materials.append(ag)
    rnd = random.Random(sem)
    for i in range(420):
        z = 0.008 + (nivel + 0.012) * rnd.random()
        a = rnd.random() * 6.28
        s_ = rnd.uniform(0.00025, 0.0009) * (1.7 if rnd.random() < 0.06 else 1)
        o = bpy.data.objects.new('Gota', got)
        bpy.context.scene.collection.objects.link(o)
        o.parent = P
        o.location = ((R(z) + s_ * 0.1) * math.cos(a), (R(z) + s_ * 0.1) * math.sin(a), z)
        o.scale = (s_ * 0.75, s_, s_ * rnd.uniform(1, 1.5))
        o.rotation_euler = (0, 0, a)
        o.visible_shadow = False
    return P

def papel(color=(0.62, 0.5, 0.34), sem=0):
    M = mat('Papel', color, 0.75, sss=0.0)
    N = M.node_tree
    b = N.nodes['Principled BSDF']
    tc = N.nodes.new('ShaderNodeTexCoord').outputs['Object']
    a = _ruido(N, tc, 14 + sem, 6, 0.65)
    f = _ruido(N, tc, 300, 3, 0.7)
    c = _color(N, color, tuple((q * 0.5 for q in color)), _rango(N, a, 0.45, 0.75, 0, 0.8))
    c = _color(N, c, tuple((min(1, q * 1.25) for q in color)), _rango(N, f, 0.5, 0.7, 0, 0.35))
    N.links.new(c, b.inputs['Base Color'])
    bu = N.nodes.new('ShaderNodeBump')
    bu.inputs['Strength'].default_value = 0.4
    bu.inputs['Distance'].default_value = 0.0004
    N.links.new(_op(N, 'ADD', a, _op(N, 'MULTIPLY', f, 0.3)), bu.inputs['Height'])
    N.links.new(bu.outputs[0], b.inputs['Normal'])
    return M

def sobre(m, tam=(0.165, 0.112), grosor=0.0022, sem=0):
    q = 36
    V = []
    C = []
    W, H = tam
    t = lambda x, y: 0.0009 * noise.noise(Vector((x * 14, y * 14, sem))) + 0.0013 * (abs(x) / (W / 2)) ** 3
    for cara in (0, 1):
        for j in range(q + 1):
            for i in range(q + 1):
                x = (i / q - 0.5) * W
                y = (j / q - 0.5) * H
                z = t(x, y)
                bor = min(W / 2 - abs(x), H / 2 - abs(y))
                g = grosor * min(1, 0.25 + bor / 0.006)
                if cara:
                    s_ = y - (H / 2 - 0.62 * H * (1 - abs(x) / (W / 2)))
                    z += g + (0.0007 if s_ > 0 else 0)
                V.append((x, y, z))
    n = (q + 1) ** 2
    for j in range(q):
        for i in range(q):
            a = j * (q + 1) + i
            C.append((a, a + q + 1, a + q + 2, a + 1))
            a += n
            C.append((a, a + 1, a + q + 2, a + q + 1))
    b = [i for i in range(q + 1)] + [(j + 1) * (q + 1) - 1 for j in range(1, q + 1)] + [q * (q + 1) + i for i in range(q - 1, -1, -1)] + [j * (q + 1) for j in range(q - 1, 0, -1)]
    for k in range(len(b)):
        a, c = (b[k], b[(k + 1) % len(b)])
        C.append((a, c, c + n, a + n))
    o = malla('Sobre', V, C, m, True)
    o.data.set_sharp_from_angle(angle=math.radians(25))
    return o

def cordel(pts, r=0.0009, color=(0.42, 0.28, 0.14)):
    m = mat('Cordel', color, 0.9)
    N = m.node_tree
    tc = N.nodes.new('ShaderNodeTexCoord').outputs['Object']
    w = N.nodes.new('ShaderNodeTexWave')
    w.bands_direction = 'DIAGONAL'
    w.inputs['Scale'].default_value = 260
    N.links.new(tc, w.inputs['Vector'])
    bu = N.nodes.new('ShaderNodeBump')
    bu.inputs['Distance'].default_value = 0.0006
    N.links.new(w.outputs[0], bu.inputs['Height'])
    N.links.new(bu.outputs[0], N.nodes['Principled BSDF'].inputs['Normal'])
    cv = bpy.data.curves.new('Cordel', 'CURVE')
    cv.dimensions = '3D'
    cv.bevel_depth = r
    cv.bevel_resolution = 3
    cv.materials.append(m)
    sp = cv.splines.new('NURBS')
    sp.points.add(len(pts) - 1)
    sp.use_endpoint_u = True
    sp.order_u = 4
    for p, q in zip(sp.points, pts):
        p.co = (*q, 1)
    o = bpy.data.objects.new('Cordel', cv)
    bpy.context.scene.collection.objects.link(o)
    return o

def fruta(nombre, loc, rot, esc, n, sem=0, encoge=0.16, t0=1, t1=None, corteza=0.0034, oscuro=(0.095, 0.034, 0.014), cae=0.0, baja=0.0):
    P = modelo(nombre, '2k')
    bpy.context.view_layer.update()
    x = mallas(P)[0]
    me = x.data
    M = me.materials[0].copy()
    ob = bpy.data.objects.new(nombre, me.copy())
    ob.data.transform(x.matrix_world)
    bpy.context.scene.collection.objects.link(ob)
    for y in [P] + hijos(P):
        bpy.data.objects.remove(y)
    su = ob.modifiers.new('S', 'SUBSURF')
    su.levels = su.render_levels = 2
    dg = bpy.context.evaluated_depsgraph_get()
    m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    o = bpy.data.objects.new(nombre, m2)
    bpy.context.scene.collection.objects.link(o)
    m2.materials.clear()
    m2.materials.append(M)
    m2.shade_smooth()
    k = len(m2.vertices)
    co = np.empty(k * 3)
    m2.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    c0 = (co.max(0) + co.min(0)) / 2
    co -= c0
    nr = np.empty(k * 3)
    m2.vertices.foreach_get('normal', nr)
    nr = nr.reshape(-1, 3)
    R = np.linalg.norm(co, axis=1).max()
    m2.vertices.foreach_set('co', co.ravel())
    u = co / R
    a = ru(u * np.array([1, 1, 0.55]), 2.3, sem)
    b = ru(u * np.array([1, 1, 0.4]), 6.5, sem + 4)
    c = ru(u * np.array([1, 1, 0.6]), 15, sem + 8)
    pl = 1 - np.abs(b) * 3.2
    pl = np.clip(pl, 0, 1) ** 1.6
    pf = np.clip(1 - np.abs(c) * 3, 0, 1) ** 1.4
    hun = np.clip(a + 0.12, 0, 1)
    d = co * (1 - encoge) - nr * (corteza * (0.9 * pl + 0.45 * pf) + R * 0.2 * hun)[:, None]
    d[:, 2] = np.where(d[:, 2] > 0, d[:, 2] * (1 - 0.12 - cae), d[:, 2])
    gr = np.array((Euler(rot).to_matrix().transposed() @ Vector((0, 0, -1)))[:])
    e0 = (co @ gr).max()
    d += gr * (e0 - (d @ gr).max() + baja / esc)
    o.shape_key_add(name='Basis')
    kb = o.shape_key_add(name='Vieja')
    kb.data.foreach_set('co', d.ravel())
    t1 = t1 or n
    N = M.node_tree
    bs = N.nodes['Principled BSDF'] if 'Principled BSDF' in N.nodes else next((q for q in N.nodes if q.type == 'BSDF_PRINCIPLED'))
    v = N.nodes.new('ShaderNodeValue')
    tc = N.nodes.new('ShaderNodeTexCoord').outputs['Object']
    r = _ruido(N, tc, 38, 6, 0.62)
    r2 = _ruido(N, tc, 170, 4, 0.7)
    at = m2.attributes.new('pliegue', 'FLOAT', 'POINT')
    at.data.foreach_set('value', (0.6 * pl + 0.4 * hun * 2).clip(0, 1).astype('f'))
    qa = N.nodes.new('ShaderNodeAttribute')
    qa.attribute_name = 'pliegue'
    um = _op(N, 'ADD', _op(N, 'ADD', r, _op(N, 'MULTIPLY', qa.outputs['Fac'], 0.16)), _op(N, 'MULTIPLY', _op(N, 'SUBTRACT', v.outputs[0], 1), 0.62))
    mk = _rango(N, um, 0.36, 0.52, 0, 1)
    s0 = bs.inputs['Base Color'].links[0].from_socket
    tono = _color(N, s0, (0.4, 0.27, 0.19), _op(N, 'MULTIPLY', v.outputs[0], 0.9), 'MULTIPLY')
    vi = _color(N, oscuro, tuple((q * 2.6 for q in oscuro)), _rango(N, r2, 0.4, 0.65, 0, 1))
    N.links.new(_color(N, tono, vi, _op(N, 'MULTIPLY', mk, 0.74)), bs.inputs['Base Color'])
    ro = bs.inputs['Roughness']
    s1 = ro.links[0].from_socket if ro.links else None
    if s1:
        N.links.new(_op(N, 'ADD', s1, _op(N, 'MULTIPLY', v.outputs[0], 0.28)), ro)
    for f in range(1, n + 1):
        z = max(0, min(1, (f - t0) / (t1 - t0)))
        kb.value = z ** 1.25
        kb.keyframe_insert('value', frame=f)
        v.outputs[0].default_value = z
        v.outputs[0].keyframe_insert('default_value', frame=f)
    o.location = Vector(loc) + Vector((0, 0, e0 * esc))
    o.rotation_euler = rot
    o.scale = (esc,) * 3
    return o

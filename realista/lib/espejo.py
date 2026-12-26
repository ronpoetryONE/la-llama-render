from nucleo import *
ESC = 1.5
ZE = 0.955 + 0.411 * ESC

class Red:

    def __init__(s, arbol):
        s.N = arbol

    def nodo(s, tipo, **kw):
        n = s.N.nodes.new(tipo)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def une(s, a, b):
        s.N.links.new(a, b)

    def m(s, op, *xs, sat=False):
        n = s.N.nodes.new('ShaderNodeMath')
        n.operation = op
        n.use_clamp = sat
        for i, x in enumerate(xs):
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                s.N.links.new(x, n.inputs[i])
        return n.outputs[0]

    def rango(s, x, a, b, c=0, d=1, suave=True):
        n = s.N.nodes.new('ShaderNodeMapRange')
        n.interpolation_type = 'SMOOTHSTEP' if suave else 'LINEAR'
        for i, v in enumerate((x, a, b, c, d)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                s.N.links.new(v, n.inputs[i])
        return n.outputs[0]

    def valor(s, claves=None, v=0):
        n = s.N.nodes.new('ShaderNodeValue')
        n.outputs[0].default_value = v
        if claves:
            anima(n.outputs[0], 'default_value', claves)
        return n.outputs[0]

    def ruido(s, vec, escala, detalle=2, w=None):
        n = s.N.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = escala
        n.inputs['Detail'].default_value = detalle
        s.N.links.new(vec, n.inputs['Vector'])
        if w is not None:
            n.noise_dimensions = '4D'
            n.inputs['W'].default_value = w
        return n.outputs[0]

def material_vaho(M, n, despeje=None, goteras=(), minimo=0.86, centro=(0, -0.06), tono=(0.46, 0.5, 0.53)):
    N = M.node_tree
    R = Red(N)
    P = N.nodes['Principled BSDF']
    out = next((x for x in N.nodes if x.type == 'OUTPUT_MATERIAL'))
    tc = R.nodo('ShaderNodeTexCoord')
    sx = R.nodo('ShaderNodeSeparateXYZ')
    R.une(tc.outputs['Object'], sx.inputs[0])
    x = R.m('MULTIPLY', sx.outputs[0], ESC)
    z = R.m('MULTIPLY', sx.outputs[2], ESC)
    v = tc.outputs['Object']
    nub = R.ruido(v, 5, 4)
    fino = R.ruido(v, 42, 3)
    vaho = R.rango(R.m('ADD', R.m('MULTIPLY', nub, 0.8), R.m('MULTIPLY', fino, 0.2)), 0.25, 0.62, minimo, 1)
    zar = R.m('MAXIMUM', R.m('SUBTRACT', z, 0.2), 0)
    dbor = R.m('SUBTRACT', 0.362, R.m('SQRT', R.m('ADD', R.m('MULTIPLY', x, x), R.m('MULTIPLY', zar, zar))))
    dbor = R.m('SUBTRACT', dbor, R.m('MULTIPLY', R.rango(R.ruido(v, 9, 4), 0.35, 0.7), 0.03))
    vaho = R.m('MULTIPLY', vaho, R.rango(dbor, -0.004, 0.016, 0.25, 1))
    if despeje:
        r = R.m('SQRT', R.m('ADD', R.m('POWER', R.m('MULTIPLY', R.m('SUBTRACT', x, centro[0]), 1.35), 2), R.m('POWER', R.m('SUBTRACT', z, centro[1]), 2)))
        r = R.m('ADD', r, R.m('MULTIPLY', R.m('SUBTRACT', R.ruido(v, 7, 3), 0.5), 0.26))
        r = R.m('ADD', r, R.m('MULTIPLY', R.m('SUBTRACT', R.ruido(v, 60, 2), 0.5), 0.035))
        q = R.valor(despeje)
        queda = R.rango(R.m('SUBTRACT', r, q), -0.07, 0.08)
        vaho = R.m('MULTIPLY', vaho, queda)
    surco = None
    cab = None
    for k, (gx, z0, z1, c0, c1, an) in enumerate(goteras):
        p = []
        for f in range(int(c0), int(c1) + 1, 4):
            t = (f - c0) / max(1, c1 - c0)
            t2 = t + 0.045 * math.sin(t * 19 + k) + 0.02 * math.sin(t * 43 + k * 2) if 0 < t < 1 else t
            p.append((f, mezcla(z0, z1, max(0, min(1, t2)))))
        val = N.nodes.new('ShaderNodeValue')
        for f, vz in [(1, z0 if c0 > 0 else p[0][1])] + p + [(n + 1, z1)]:
            val.outputs[0].default_value = vz
            val.outputs[0].keyframe_insert('default_value', frame=f)
        zc = val.outputs[0]
        ond = R.m('ADD', R.m('MULTIPLY', R.m('SINE', R.m('ADD', R.m('MULTIPLY', z, 31), k * 2.1)), 0.0035), R.m('MULTIPLY', R.m('SINE', R.m('ADD', R.m('MULTIPLY', z, 83), k * 1.3)), 0.0014))
        dx = R.m('ABSOLUTE', R.m('SUBTRACT', R.m('SUBTRACT', x, gx), ond))
        an2 = R.m('MULTIPLY', R.rango(R.ruido(v, 30, 1), 0.3, 0.7, 0.55, 1.15), an)
        lado = R.rango(dx, R.m('MULTIPLY', an2, 0.6), an2, 1, 0)
        vert = R.m('MULTIPLY', R.m('GREATER_THAN', z, zc), R.rango(z, z0 - 0.03, z0, 1, 0))
        s = R.m('MULTIPLY', lado, vert)
        dz = R.m('SUBTRACT', z, zc)
        d = R.m('SQRT', R.m('ADD', R.m('MULTIPLY', dx, dx), R.m('MULTIPLY', R.m('MULTIPLY', dz, dz), 0.45)))
        h = R.rango(d, 0, an * 1.15, 1, 0)
        surco = s if surco is None else R.m('MAXIMUM', surco, s)
        cab = h if cab is None else R.m('MAXIMUM', cab, h)
    alt = None
    for e, um, hh in ((26, 0.17, 1.0), (70, 0.2, 0.55)):
        vo = R.nodo('ShaderNodeTexVoronoi')
        vo.inputs['Scale'].default_value = e
        R.une(v, vo.inputs['Vector'])
        g = R.m('MULTIPLY', R.rango(vo.outputs['Distance'], um * 0.35, um, 1, 0), R.m('GREATER_THAN', R.nodo_sep(vo.outputs['Color']), 0.72 if e < 50 else 0.55))
        g = R.m('MULTIPLY', g, hh)
        alt = g if alt is None else R.m('MAXIMUM', alt, g)
    gotas = R.m('MULTIPLY', alt, R.m('GREATER_THAN', vaho, 0.35))
    if surco is not None:
        vaho = R.m('MULTIPLY', vaho, R.m('SUBTRACT', 1, surco))
        gotas = R.m('MAXIMUM', R.m('MULTIPLY', gotas, R.m('SUBTRACT', 1, surco)), cab)
    vaho = R.m('MULTIPLY', vaho, R.m('SUBTRACT', 1, R.m('MULTIPLY', gotas, 0.85)))
    bu = R.nodo('ShaderNodeBump')
    bu.inputs['Strength'].default_value = 1
    bu.inputs['Distance'].default_value = 0.0022
    R.une(gotas, bu.inputs['Height'])
    gl = R.nodo('ShaderNodeBsdfGlossy')
    gl.inputs['Color'].default_value = (0.8, 0.84, 0.86, 1)
    gl.inputs['Roughness'].default_value = 0.4
    di = R.nodo('ShaderNodeBsdfDiffuse')
    di.inputs['Color'].default_value = (*tono, 1)
    mx = R.nodo('ShaderNodeMixShader')
    cv = R.nodo('ShaderNodeCombineXYZ')
    R.une(R.m('MULTIPLY', x, 16), cv.inputs[0])
    R.une(R.m('MULTIPLY', z, 1.6), cv.inputs[2])
    velo = R.rango(R.ruido(cv.outputs[0], 1, 3), 0.35, 0.68)
    nube = R.rango(R.ruido(v, 3.4, 5), 0.34, 0.66)
    grano = R.rango(R.ruido(v, 260, 2), 0.36, 0.64)
    R.une(R.m('MULTIPLY', R.m('ADD', 0.12, R.m('ADD', R.m('MULTIPLY', nube, 0.3), R.m('MULTIPLY', velo, 0.16))), R.m('ADD', 0.62, R.m('MULTIPLY', grano, 0.62))), mx.inputs[0])
    gc = R.nodo('ShaderNodeCombineColor')
    lz = R.m('MULTIPLY', R.m('ADD', 0.7, R.m('MULTIPLY', nube, 0.3)), R.m('ADD', 0.78, R.m('MULTIPLY', grano, 0.3)))
    for i, cc in enumerate((0.86, 0.86, 0.86)):
        R.une(R.m('MULTIPLY', lz, cc), gc.inputs[i])
    R.une(gc.outputs[0], gl.inputs['Color'])
    R.une(gl.outputs[0], mx.inputs[1])
    R.une(di.outputs[0], mx.inputs[2])
    lim = R.nodo('ShaderNodeBsdfGlossy')
    lim.inputs['Color'].default_value = (0.9, 0.91, 0.89, 1)
    lim.inputs['Roughness'].default_value = 0
    R.une(bu.outputs[0], lim.inputs['Normal'])
    f = R.nodo('ShaderNodeMixShader')
    R.une(vaho, f.inputs[0])
    R.une(lim.outputs[0], f.inputs[1])
    R.une(mx.outputs[0], f.inputs[2])
    R.une(f.outputs[0], out.inputs['Surface'])
    return M

def _sep(s, c):
    q = s.N.nodes.new('ShaderNodeSeparateColor')
    s.N.links.new(c, q.inputs[0])
    return q.outputs[0]
Red.nodo_sep = _sep

def oculta_en_claro(L):
    d = L.data
    d.use_nodes = True
    N = d.node_tree
    e = next((x for x in N.nodes if x.type == 'EMISSION'))
    lp = N.nodes.new('ShaderNodeLightPath')
    m = N.nodes.new('ShaderNodeMath')
    m.operation = 'SUBTRACT'
    m.inputs[0].default_value = 1
    N.links.new(lp.outputs['Is Singular Ray'], m.inputs[1])
    N.links.new(m.outputs[0], e.inputs['Strength'])

def solo_reflejo(o):
    for x in [o] + list(o.children_recursive):
        x.visible_camera = False

def hojas(centro, normal, n, cant=60, tam=(1.6, 1.6), semilla=2, hoja=0.05, mece=0.03):
    rnd = random.Random(semilla)
    q = Vector(normal).to_track_quat('Z', 'Y')
    V = []
    C = []
    m = mat('Hoja', (0.05, 0.09, 0.03), 0.6)
    ramas = [(Vector(((rnd.random() - 0.5) * tam[0], (rnd.random() - 0.5) * tam[1], 0)), rnd.random() * 6.28) for _ in range(max(1, cant // 9))]
    for i in range(cant):
        b, a = ramas[i % len(ramas)]
        t = i // len(ramas) * 0.075
        c = b + Vector((math.cos(a), math.sin(a), 0)) * t
        g = a + (1 if i % 2 else -1) * (0.7 + rnd.random() * 0.4)
        L = hoja * (0.7 + 0.6 * rnd.random())
        W = L * 0.36
        d = Vector((math.cos(g), math.sin(g), (rnd.random() - 0.5) * 0.7))
        w = Vector((-math.sin(g), math.cos(g), (rnd.random() - 0.5) * 0.5))
        k = len(V)
        for u, h in ((0, 0), (0.25, 0.8), (0.5, 1), (0.78, 0.6), (1, 0)):
            V += [c + d * L * u + w * W * h, c + d * L * u - w * W * h]
        for u in range(4):
            C.append((k + 2 * u, k + 2 * u + 1, k + 2 * u + 3, k + 2 * u + 2))
    o = malla('Hojas', [tuple(v) for v in V], C, m)
    o.location = centro
    o.rotation_mode = 'QUATERNION'
    o.visible_camera = False
    for f in range(1, n + 1, 2):
        a = noise.noise(Vector((f * 0.018, semilla, 0))) * mece * 4 + math.sin(f * 0.05) * mece * 0.4
        o.rotation_quaternion = q @ Euler((a * 0.4, a * 0.6, a)).to_quaternion()
        o.location = Vector(centro) + noise.noise_vector(Vector((f * 0.012, semilla, 7))) * mece
        o.keyframe_insert('rotation_quaternion', frame=f)
        o.keyframe_insert('location', frame=f)
    return o

def ventana(x, y0, y1, z0, z1, m, hojas_v=2, trav=3, gr=0.05):
    for y in (y0, y1):
        caja((0.1, gr * 1.4, z1 - z0 + gr), (x, y, (z0 + z1) / 2), m, 0.006)
    for z in (z0, z1):
        caja((0.1, y1 - y0, gr * 1.4), (x, (y0 + y1) / 2, z), m, 0.006)
    for k in range(1, hojas_v):
        caja((0.05, gr, z1 - z0), (x, y0 + (y1 - y0) * k / hojas_v, (z0 + z1) / 2), m, 0.005)
    for k in range(1, trav):
        caja((0.04, y1 - y0, gr * 0.55), (x, (y0 + y1) / 2, z0 + (z1 - z0) * k / trav), m, 0.004)

def afuera(frio):
    M = mat('Afuera', (0, 0, 0), 1)
    N = M.node_tree
    R = Red(N)
    b = N.nodes['Principled BSDF']
    g = R.nodo('ShaderNodeNewGeometry')
    sx = R.nodo('ShaderNodeSeparateXYZ')
    R.une(g.outputs['Position'], sx.inputs[0])
    z = R.m('ADD', sx.outputs[2], R.m('MULTIPLY', R.m('SUBTRACT', R.ruido(g.outputs['Position'], 2.6, 4), 0.5), 1.5))
    cr = R.nodo('ShaderNodeValToRGB')
    R.une(R.rango(z, 0.5, 2.7, 0, 1, False), cr.inputs[0])
    e = cr.color_ramp.elements
    cs = [(0, (0.05, 0.09, 0.16)), (0.4, (0.07, 0.13, 0.24)), (0.62, (0.13, 0.25, 0.52)), (1, (0.2, 0.36, 0.72))] if frio else [(0, (0.16, 0.14, 0.05)), (0.38, (0.36, 0.27, 0.09)), (0.6, (1.0, 0.66, 0.28)), (1, (1.5, 1.12, 0.66))]
    e[0].color = (*cs[0][1], 1)
    e[1].color = (*cs[-1][1], 1)
    for p, c in cs[1:-1]:
        q = e.new(p)
        q.color = (*c, 1)
    R.une(cr.outputs[0], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 1
    return M

def cuarto(n, frio=True, hojas_v=2):
    muro = pbr('clay_plaster', '2k', 0.55, 1.0, tinte=(0.95, 1.22, 1.5) if frio else (0.86, 0.8, 0.7))
    mad = pbr('dark_wood', '2k', 0.9, 0.6, tinte=(0.55, 0.5, 0.46))
    blanco = mat('Marco', (0.55, 0.54, 0.5), 0.45)
    piso = pbr('herringbone_parquet', '2k', 0.55, 0.8, tinte=(0.75, 0.68, 0.6))
    W = 2.6
    D = 5.4
    H = 3.1
    plano(2 * W, (0, -D / 2, 0), piso, 1, D)
    caja((2 * W + 0.4, 0.2, H), (0, 0.1, H / 2), muro, 0)
    caja((0.2, D, H), (W + 0.1, -D / 2, H / 2), muro, 0)
    te = caja((2 * W, D, 0.1), (0, -D / 2, H + 0.05), mat('Techo', (0.5, 0.49, 0.46), 0.9), 0)
    y0, y1, z0, z1 = (-2.5, -0.85, 0.75, 2.6)
    for t, l in (((0.2, D + y0, H), (-W - 0.1, -(D - y0) / 2 - 0, H / 2)), ((0.2, -y1, H), (-W - 0.1, y1 / 2, H / 2)), ((0.2, y1 - y0, z0), (-W - 0.1, (y0 + y1) / 2, z0 / 2)), ((0.2, y1 - y0, H - z1), (-W - 0.1, (y0 + y1) / 2, (H + z1) / 2))):
        caja(t, l, muro, 0)
    ventana(-W - 0.08, y0, y1, z0, z1, blanco, hojas_v)
    a0, a1, b0, b1 = (-1.2, -0.46, 0.55, 2.62)
    for t, l in (((W + a0, 0.2, H), ((-W + a0) / 2, -D - 0.1, H / 2)), ((W - a1, 0.2, H), ((W + a1) / 2, -D - 0.1, H / 2)), ((a1 - a0, 0.2, b0), ((a0 + a1) / 2, -D - 0.1, b0 / 2)), ((a1 - a0, 0.2, H - b1), ((a0 + a1) / 2, -D - 0.1, (H + b1) / 2))):
        caja(t, l, muro, 0)
    for x in (a0, a1):
        caja((0.07, 0.12, b1 - b0 + 0.07), (x, -D + 0.0, (b0 + b1) / 2), blanco, 0.006)
    for z in (b0, b1):
        caja((a1 - a0, 0.12, 0.07), ((a0 + a1) / 2, -D, z), blanco, 0.006)
    caja((0.045, 0.05, b1 - b0), ((a0 + a1) / 2, -D, (b0 + b1) / 2), blanco, 0.005)
    for k in (1, 2, 3):
        caja((a1 - a0, 0.04, 0.03), ((a0 + a1) / 2, -D, b0 + (b1 - b0) * k / 4), blanco, 0.004)
    for x0, x1 in ((a1 + 0.05, W), (-W, a0 - 0.05)):
        caja((x1 - x0, 0.03, 0.1), ((x0 + x1) / 2, -D + 0.015, 0.92), blanco, 0.008)
        caja((x1 - x0, 0.025, 0.14), ((x0 + x1) / 2, -D + 0.012, 0.07), blanco, 0.006)
    cie = afuera(frio)
    q = plano(3, (-0.5, -D - 0.8, 1.4), cie)
    q.rotation_euler = (math.radians(-90), 0, 0)
    modelo('ClassicConsole_01', '2k', (0, -0.34, 0))
    e = modelo('ornate_mirror_01', '2k', (0, -0.045, ZE), (math.radians(-1.2), 0, 0), ESC)
    o = mallas(e)[0]
    vid = o.data.materials[0].copy()
    vid.name = 'Espejo'
    o.data.materials.append(vid)
    for f in o.data.polygons:
        if f.normal.y < -0.95 and abs(f.center.y + 0.0074) < 0.0006:
            f.material_index = 1
    t = modelo('side_table_tall_01', '2k', (0, -0.8, 0), (0, 0, 0.4), 1.33)
    solo_reflejo(t)
    zl = 1.012
    li = modelo('book_encyclopedia_set_01', '2k')
    solo_reflejo(li)
    for i, o in enumerate(sorted(mallas(li), key=lambda o: ('_book' not in o.name[-8:], o.name))):
        if i > 4:
            bpy.data.objects.remove(o)
            continue
        mw = o.matrix_world.copy() if o.parent is None else o.parent.matrix_world @ o.matrix_parent_inverse @ o.matrix_basis
        o.data.transform(mw)
        w = [v.co.x for v in o.data.vertices]
        x0, x1 = (min(w), max(w))
        o.parent = None
        o.data.transform(Matrix.Translation((-x0, 0.02, -0.118)))
        o.data.transform(Matrix.Rotation(-math.pi / 2, 4, 'Y'))
        z0 = min((v.co.z for v in o.data.vertices))
        o.data.transform(Matrix.Translation((0, 0, -z0)))
        o.matrix_world = Matrix.Translation((0.004 * (i % 2), -0.8, zl)) @ Matrix.Rotation(1.57 + (0.1, -0.16, 0.05, 0.22, -0.06)[i], 4, 'Z')
        zl += x1 - x0 + 0.0005
    F = lampara((0, -0.8, zl), 1.45, 0.55 if frio else 5.0, 0.5, semilla=3, brillo=1.5 if frio else 4.0)
    solo_reflejo(F[0])
    F[2].visible_camera = False
    s = modelo('GreenChair_01', '2k', (0.5, -4.3, 0), (0, 0, math.radians(150)), 1.0)
    solo_reflejo(s)
    if not frio:
        k = modelo('fancy_picture_frame_01', '2k', (0.42, -D + 0.03, 1.72), (0, 0, math.pi), 1.25)
        solo_reflejo(k)
        pl = modelo('potted_plant_01', '2k', (-0.05, -4.75, 0), (0, 0, 0.6), 1.0)
        solo_reflejo(pl)
        so = luz('SPOT', (-2.3, -2.2, 2.6), 260, (0.35, -D, 1.35), 0.02, (1, 0.7, 0.38), angulo=math.radians(34), mezcla=1)
        so.visible_glossy = False
    L = luz('AREA', (1.6, -3.0, 2.7), 14 if frio else 42, (0.2, -5.4, 1.2), 1.0, (0.45, 0.62, 1) if frio else (1, 0.72, 0.42))
    L.visible_glossy = False
    return (vid, F)

def resplandor(F, claves, tam=0.075):
    L = luz('POINT', (0, -0.8, 1.302), claves[0][1], tam=tam, color=(1, 0.23, 0.03))
    L.visible_camera = False
    L.visible_diffuse = False
    L.data.use_shadow = False
    anima(L.data, 'energy', claves)
    oculta_en_claro(L)
    return L

def mesa_objetos(claro):
    c = modelo('brass_candleholders', '2k')
    for o in mallas(c):
        if '02' not in o.name:
            bpy.data.objects.remove(o)
            continue
        for i, m in enumerate(o.data.materials):
            if 'flame' in m.name:
                o.data.materials[i] = mat('Nada', (0, 0, 0), 1)
                N = o.data.materials[i].node_tree
                tr = N.nodes.new('ShaderNodeBsdfTransparent')
                N.links.new(tr.outputs[0], N.nodes['Material Output'].inputs['Surface'])
    c.location = (0.66, -0.2, 0.949)
    c.rotation_euler = (0, 0, 0.5)
    j = modelo('ceramic_vase_01', '2k', (-0.62, -0.17, 0.949), (0, 0, 0.8), 0.72)
    r = modelo('dry_branches_medium_01', '2k')
    for o in mallas(r):
        if not o.name.startswith('dry_branches_medium_01_a'):
            bpy.data.objects.remove(o)
        else:
            o.data.transform(Matrix.Translation((0.385, 0.5, -0.1)))
    r.location = (-0.62, -0.17, 1.16)
    r.rotation_euler = (math.radians(78), 0, math.radians(20))
    r.scale = (0.62,) * 3
CAM = dict(a=(0, -3.25, 1.5), am=(0, 0, 1.488), b=(0, -2.82, 1.5), bm=(0, 0, 1.497))

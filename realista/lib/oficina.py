import numpy as np
from nucleo import *
from nucleo import _img
DAT = os.path.join(RAIZ, 'lib', 'datos')
YV = 3.2
ESC = (0.1, 1.5, 0)
TAPA = 0.775

def cargar(nombre, m, loc=(0, 0, 0), rot=(0, 0, 0), grosor=0.003, sub=1, esc=1, suave_=0):
    d = np.load(f'{DAT}/{nombre}.npz')
    o = malla(nombre, d['v'].tolist(), [tuple(c) for c in d['c'].tolist()], m, True)
    u = o.data.uv_layers.new(name='UV')
    li = np.empty(len(o.data.loops), 'i')
    o.data.loops.foreach_get('vertex_index', li)
    u.data.foreach_set('uv', d['uv'][li].ravel())
    if suave_:
        q = o.modifiers.new('Alisa', 'SMOOTH')
        q.factor = 0.5
        q.iterations = suave_
    if grosor:
        q = o.modifiers.new('G', 'SOLIDIFY')
        q.thickness = grosor
        q.offset = 0
    if sub:
        q = o.modifiers.new('S', 'SUBSURF')
        q.levels = q.render_levels = sub
    o.location = loc
    o.rotation_euler = rot
    o.scale = (esc,) * 3
    return o

def torno(perfil, m, seg=64, loc=(0, 0, 0), nombre='Torno'):
    V = []
    C = []
    n = len(perfil)
    for r, z in perfil:
        V += [(max(r, 1e-05) * math.cos(2 * math.pi * k / seg), max(r, 1e-05) * math.sin(2 * math.pi * k / seg), z) for k in range(seg)]
    for i in range(n - 1):
        C += [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for k in range(seg)]
    o = malla(nombre, V, C, m, True)
    o.location = loc
    e = o.modifiers.new('N', 'EDGE_SPLIT')
    e.split_angle = 0.7
    return o

def tubo(pts, r, m, nombre='Tubo', cerrado=False, suav=True):
    cv = bpy.data.curves.new(nombre, 'CURVE')
    cv.dimensions = '3D'
    cv.bevel_depth = r
    cv.bevel_resolution = 4
    cv.use_fill_caps = True
    cv.materials.append(m)
    sp = cv.splines.new('NURBS' if suav else 'POLY')
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (*q, 1)
    sp.use_cyclic_u = cerrado
    if suav:
        sp.order_u = 3
        sp.use_endpoint_u = True
    o = bpy.data.objects.new(nombre, cv)
    bpy.context.scene.collection.objects.link(o)
    return o

def grupo(nombre, objs, loc=(0, 0, 0), rot=(0, 0, 0)):
    P = bpy.data.objects.new(nombre, None)
    bpy.context.scene.collection.objects.link(P)
    for o in objs:
        if o.parent is None:
            o.parent = P
    P.location = loc
    P.rotation_euler = rot
    return P

def nodo(N, tipo, **kw):
    n = N.nodes.new(tipo)
    for k, v in kw.items():
        if k in ('operation', 'blend_type', 'data_type', 'noise_dimensions', 'attribute_name', 'interpolation_type'):
            setattr(n, k, v)
    return n

class Mats:
    pass

def materiales():
    q = Mats()
    q.nogal = pbr('wood_table_001', '2k', 1.1, 0.7, tinte=(0.62, 0.55, 0.5))
    q.roble = pbr('wood_table_worn', '2k', 1.0, 0.8, tinte=(0.55, 0.46, 0.4))
    q.laton = mat('Laton', (0.6, 0.4, 0.16), 0.3, 1)
    q.negro = mat('Baquelita', (0.01, 0.009, 0.009), 0.18, 0, capa=0.6)
    q.oro = mat('Oro', (0.85, 0.58, 0.24), 0.32, 1)
    q.papel = mat('Papel', (0.8, 0.74, 0.62), 0.75, sss=0.0)
    q.hierro = mat('Hierro', (0.03, 0.028, 0.026), 0.5, 0.9)
    q.blanco = mat('PinturaVentana', (0.62, 0.6, 0.54), 0.42)
    N = q.blanco.node_tree
    t = nodo(N, 'ShaderNodeTexNoise')
    t.inputs['Scale'].default_value = 55
    t.inputs['Detail'].default_value = 5
    b = nodo(N, 'ShaderNodeBump')
    b.inputs['Strength'].default_value = 0.25
    b.inputs['Distance'].default_value = 0.002
    N.links.new(t.outputs[0], b.inputs['Height'])
    N.links.new(b.outputs[0], N.nodes['Principled BSDF'].inputs['Normal'])
    return q

def cuero(color=(0.12, 0.035, 0.018), rug=0.4, grano=520, nombre='Cuero', fuerza=0.35, mancha=1.0, esc=11):
    M = mat(nombre, color, rug)
    N = M.node_tree
    b = N.nodes['Principled BSDF']
    tc = nodo(N, 'ShaderNodeTexCoord')
    v = nodo(N, 'ShaderNodeTexVoronoi')
    v.inputs['Scale'].default_value = grano
    N.links.new(tc.outputs['Object'], v.inputs['Vector'])
    t = nodo(N, 'ShaderNodeTexNoise')
    t.inputs['Scale'].default_value = esc
    t.inputs['Detail'].default_value = 7
    N.links.new(tc.outputs['Object'], t.inputs['Vector'])
    r = nodo(N, 'ShaderNodeMapRange')
    r.inputs[1].default_value = 0.3
    r.inputs[2].default_value = 0.7
    r.inputs[3].default_value = rug - 0.14 * mancha
    r.inputs[4].default_value = rug + 0.2 * mancha
    N.links.new(t.outputs[0], r.inputs[0])
    N.links.new(r.outputs[0], b.inputs['Roughness'])
    cr = nodo(N, 'ShaderNodeValToRGB')
    e = cr.color_ramp.elements
    e[0].position = 0.32
    e[0].color = (*[c * (1 - 0.45 * mancha) for c in color], 1)
    e[1].position = 0.72
    e[1].color = (*[min(1, c * (1 + 0.7 * mancha)) for c in color], 1)
    N.links.new(t.outputs[0], cr.inputs[0])
    N.links.new(cr.outputs[0], b.inputs['Base Color'])
    bu = nodo(N, 'ShaderNodeBump')
    bu.inputs['Strength'].default_value = fuerza
    bu.inputs['Distance'].default_value = 0.0004
    N.links.new(v.outputs['Distance'], bu.inputs['Height'])
    N.links.new(bu.outputs[0], b.inputs['Normal'])
    return M

def gotas(x0, x1, z0, z1, y, n=2600, corren=26, semilla=4, hacia=1, rmin=0.0009, rmax=0.0052, vel=1.0, separa=()):
    r = np.random.default_rng(semilla)
    F = bpy.context.scene.frame_end
    seg, ani = (14, 6)
    th = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    U = []
    for k in range(ani + 1):
        R = math.cos(k / ani * math.pi / 2) if k < ani else 0.0
        h = (1 - R * R) ** 0.8
        for t in th:
            U.append((R * math.cos(t), h * 0.4, R * math.sin(t) - 0.2 * h + 0.1 * R * (math.sin(t) < 0) * math.sin(t)))
    U = np.array(U)
    nU = len(U)
    B = np.array([(np.cos(t), 0, np.sin(t) * 1.0 + 0.1 * (np.sin(t) < 0) * np.sin(t)) for t in th])
    U = np.vstack((U, B))
    nV = len(U)
    ca = [(k * seg + i, k * seg + (i + 1) % seg, (k + 1) * seg + (i + 1) % seg, (k + 1) * seg + i) for k in range(ani) for i in range(seg)]
    fondo = tuple(reversed([nU + i for i in range(seg)]))
    px = r.uniform(x0, x1, n)
    pz = r.uniform(z0, z1, n)
    rr = np.clip(rmin * (1 - r.random(n)) ** (-0.62), rmin, rmax)
    el = r.uniform(0.85, 1.2, n)
    aparece = np.full(n, -9.0)
    muere = np.full(n, 1000000000.0)
    od = np.argsort(-rr)
    viva = np.ones(n, bool)
    for a_ in range(n):
        i = od[a_]
        if viva[i]:
            k = (np.hypot(px - px[i], pz - pz[i]) < (rr + rr[i]) * 1.12) & (rr <= rr[i])
            k[i] = False
            viva &= ~k
    px, pz, rr, el = (px[viva], pz[viva], rr[viva], el[viva])
    n = len(px)
    aparece, muere = (aparece[:n], muere[:n])
    for sx, sw in separa:
        k = np.abs(px - sx) < sw
        px[k] += np.where(px[k] < sx, -1, 1) * sw
    cab = []
    ex, ez, er, et = ([], [], [], [])
    for j in range(corren):
        x = r.uniform(x0 + 0.02, x1 - 0.02)
        z = r.uniform(z0 + 0.2 * (z1 - z0), z1 + 0.12)
        rj = r.uniform(0.003, 0.005)
        Z = []
        X = []
        v = 0
        fr = r.uniform(-90, F * 0.6)
        xf = x
        for f in range(1, F + 2):
            tir = max(0, noise.noise(Vector((f * 0.035, j * 3.7, 1))) + 0.18)
            obj = 0.0055 * tir * 2.6 * vel if f > fr else 0
            v += (obj - v) * 0.12
            z -= v
            xf += 0.00055 * noise.noise(Vector((z * 60, j * 5.1, 4))) * (v > 0.0002) * 3
            Z.append(z)
            X.append(xf)
            if v > 0.0006 and r.random() < 0.75:
                ex.append(xf + r.normal(0, 0.0006))
                ez.append(z + rj * 1.1)
                er.append(rj * r.uniform(0.12, 0.46))
                et.append(f)
        Z = np.array(Z)
        X = np.array(X)
        cab.append((X, Z, rj))
        for i in range(n):
            if abs(px[i] - x) < 0.012:
                g = np.flatnonzero((np.abs(Z - pz[i]) < rj) & (np.abs(X - px[i]) < rj + rr[i] * 0.6))
                if len(g):
                    muere[i] = g[0]
    px = np.r_[px, ex]
    pz = np.r_[pz, ez]
    rr = np.r_[rr, er]
    aparece = np.r_[aparece, et]
    muere = np.r_[muere, np.full(len(ex), 1000000000.0)]
    el = np.r_[el, r.uniform(0.8, 1.3, len(ex))]
    ne = len(px)
    T = ne + corren
    fa, fb = r.uniform(0, 6.28, (2, T))
    aa, ab = (np.abs(r.normal(0, 0.1, T)), np.abs(r.normal(0, 0.055, T)))
    an = np.arctan2(U[:, 2], U[:, 0])
    defo = 1 + aa[:, None] * np.cos(2 * an[None] + fa[:, None]) + ab[:, None] * np.cos(3 * an[None] + fb[:, None])

    def pos(f):
        a = np.clip((f - aparece) / 3, 0, 1) * np.clip((muere - f) / 2, 0, 1)
        R = rr * a
        cx = np.r_[px, [c[0][f - 1] for c in cab]]
        cz = np.r_[pz, [c[1][f - 1] for c in cab]]
        R = np.r_[R, [c[2] for c in cab]]
        E = np.r_[el, [1.35] * corren]
        fuera = (cz < z0) | (cz > z1)
        R = np.where(fuera, 1e-06, np.maximum(R, 1e-06))
        P = U[None] * R[:, None, None]
        P[:, :, 0] *= defo
        P[:, :, 2] *= defo
        P[:, :, 2] *= E[:, None]
        P[:, :, 0] += cx[:, None]
        P[:, :, 2] += cz[:, None]
        P[:, :, 1] = y + hacia * (P[:, :, 1] + 0.0001)
        return P.reshape(-1, 3).astype('f')
    base = np.arange(T) * nV
    caras = (np.array(ca)[None] + base[:, None, None]).reshape(-1, 4)
    fo = np.array(fondo)[None] + base[:, None]
    me = bpy.data.meshes.new('Gotas')
    nq = len(caras)
    nl = nq * 4 + T * seg
    me.vertices.add(T * nV)
    me.loops.add(nl)
    me.polygons.add(nq + T)
    me.loops.foreach_set('vertex_index', np.r_[caras.ravel(), fo.ravel()].astype('i'))
    me.polygons.foreach_set('loop_start', np.r_[np.arange(nq) * 4, nq * 4 + np.arange(T) * seg].astype('i'))
    me.vertices.foreach_set('co', pos(1).ravel())
    me.update(calc_edges=True)
    me.validate()
    me.shade_smooth()
    m = mat('AguaGota', (1, 1, 1), 0.0, trans=1, ior=1.333)
    me.materials.append(m)
    o = bpy.data.objects.new('Gotas', me)
    bpy.context.scene.collection.objects.link(o)
    o.visible_shadow = False
    o.visible_diffuse = False

    def cuadro(esc, *_):
        q = bpy.data.meshes.get('Gotas')
        if q and len(q.vertices) == T * nV:
            q.vertices.foreach_set('co', pos(max(1, min(F, esc.frame_current))).ravel())
            q.update()
    bpy.app.handlers.frame_change_pre.append(cuadro)
    return o

def ventana(q, vaho=0.35, lluvia=2600, corren=26, abierta=False, **kw):
    x0, x1, z0, z1 = (-0.72, 0.72, 0.8, 2.62)
    o = []
    B = q.blanco
    for x in (x0 - 0.06, x1 + 0.06):
        o.append(caja((0.12, 0.16, z1 - z0 + 0.26), (x, YV + 0.02, (z0 + z1) / 2), B, 0.006))
        o.append(caja((0.03, 0.05, z1 - z0 + 0.26), (x + (0.055 if x < 0 else -0.055), YV - 0.055, (z0 + z1) / 2), B, 0.008))
    o.append(caja((x1 - x0 + 0.34, 0.17, 0.13), (0, YV + 0.02, z1 + 0.06), B, 0.008))
    o.append(caja((x1 - x0 + 0.4, 0.21, 0.03), (0, YV - 0.06, z1 + 0.135), B, 0.008))
    o.append(caja((x1 - x0 + 0.36, 0.3, 0.045), (0, YV - 0.06, z0 - 0.022), B, 0.01))
    o.append(caja((x1 - x0 + 0.24, 0.03, 0.1), (0, YV - 0.07, z0 - 0.1), B, 0.006))
    zm = (z0 + z1) / 2
    for a, b, y in ((z0, zm + 0.02, YV), (zm - 0.02, z1, YV + 0.045)):
        for z in (a + 0.024, b - 0.018):
            o.append(caja((x1 - x0, 0.038, 0.044 if z < a + 0.03 else 0.036), (0, y, z), B, 0.005))
        for x in (x0 + 0.02, x1 - 0.02):
            o.append(caja((0.04, 0.038, b - a), (x, y, (a + b) / 2), B, 0.005))
        for x in (-0.24, 0.24):
            o.append(caja((0.018, 0.03, b - a - 0.06), (x, y, (a + b) / 2), B, 0.005))
        o.append(caja((x1 - x0 - 0.06, 0.03, 0.018), (0, y, (a + b) / 2), B, 0.005))
        V = mat('Vidrio', (1, 1, 1), 0)
        N = V.node_tree
        N.nodes.remove(N.nodes['Principled BSDF'])
        tr = nodo(N, 'ShaderNodeBsdfTransparent')
        gl = nodo(N, 'ShaderNodeBsdfGlossy')
        gl.inputs['Roughness'].default_value = 0.01
        fr = nodo(N, 'ShaderNodeFresnel')
        fr.inputs[0].default_value = 1.45
        mx = nodo(N, 'ShaderNodeMixShader')
        N.links.new(fr.outputs[0], mx.inputs[0])
        N.links.new(tr.outputs[0], mx.inputs[1])
        N.links.new(gl.outputs[0], mx.inputs[2])
        sal = mx
        if vaho:
            tl = nodo(N, 'ShaderNodeBsdfTranslucent')
            tl.inputs[0].default_value = (0.75, 0.8, 0.86, 1)
            g = nodo(N, 'ShaderNodeNewGeometry')
            sx = nodo(N, 'ShaderNodeSeparateXYZ')
            N.links.new(g.outputs['Position'], sx.inputs[0])
            ns = nodo(N, 'ShaderNodeTexNoise')
            ns.inputs['Scale'].default_value = 4
            ns.inputs['Detail'].default_value = 5
            N.links.new(g.outputs['Position'], ns.inputs['Vector'])
            mr = nodo(N, 'ShaderNodeMapRange')
            mr.inputs[1].default_value = a + 0.34
            mr.inputs[2].default_value = a
            mr.inputs[3].default_value = 0
            mr.inputs[4].default_value = 1
            N.links.new(sx.outputs[2], mr.inputs[0])
            mu = nodo(N, 'ShaderNodeMath', operation='MULTIPLY')
            N.links.new(mr.outputs[0], mu.inputs[0])
            m2 = nodo(N, 'ShaderNodeMapRange')
            m2.inputs[1].default_value = 0.3
            m2.inputs[2].default_value = 0.7
            m2.inputs[4].default_value = vaho * 1.5
            N.links.new(ns.outputs[0], m2.inputs[0])
            N.links.new(m2.outputs[0], mu.inputs[1])
            m3 = nodo(N, 'ShaderNodeMixShader')
            N.links.new(mu.outputs[0], m3.inputs[0])
            N.links.new(mx.outputs[0], m3.inputs[1])
            N.links.new(tl.outputs[0], m3.inputs[2])
            sal = m3
        N.links.new(sal.outputs[0], N.nodes['Material Output'].inputs[0])
        g = malla('Cristal', [(x0, y, a), (x1, y, a), (x1, y, b), (x0, y, b)], [(0, 1, 2, 3)], V)
        g.visible_shadow = False
        o.append(g)
    o.append(caja((0.05, 0.03, 0.03), (0, YV - 0.03, zm + 0.03), q.laton, 0.006))
    if lluvia:
        gotas(x0 + 0.045, x1 - 0.045, z0 + 0.05, zm - 0.01, YV + 0.0005, lluvia, corren, separa=((-0.24, 0.012), (0.24, 0.012)), **kw)
    return o

def londres(fuerza=1.0, y=13, ancho=19):
    M = bpy.data.materials.new('Londres')
    M.use_nodes = True
    N = M.node_tree
    N.nodes.remove(N.nodes['Principled BSDF'])
    t = nodo(N, 'ShaderNodeTexImage')
    t.image = bpy.data.images.load(f'{DAT}/londres.jpg', check_existing=True)
    e = nodo(N, 'ShaderNodeEmission')
    e.inputs[1].default_value = fuerza
    N.links.new(t.outputs[0], e.inputs[0])
    N.links.new(e.outputs[0], N.nodes['Material Output'].inputs[0])
    h = ancho * 0.5625
    o = malla('Londres', [(-ancho / 2, y, 2.1 - h * 0.45), (ancho / 2, y, 2.1 - h * 0.45), (ancho / 2, y, 2.1 + h * 0.55), (-ancho / 2, y, 2.1 + h * 0.55)], [(0, 1, 2, 3)], M)
    u = o.data.uv_layers.new(name='UV')
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        u.data[i].uv = c
    o.visible_diffuse = False
    o.visible_shadow = False
    return e

def cuarto(q, estante=True):
    muro = pbr('beige_wall_001', '2k', 0.6, 1.0, tinte=(0.17, 0.21, 0.16))
    piso = pbr('herringbone_parquet', '2k', 0.55, 1.0, tinte=(0.36, 0.25, 0.17), rug=0.9)
    x = 2.5
    y0 = -1.9
    al = 3.05
    plano(5.0, (0, (YV + y0) / 2, 0), piso, tam_y=YV - y0 + 0.2)
    for a, b in ((-x, -0.78), (0.78, x)):
        caja((b - a, 0.24, al), ((a + b) / 2, YV + 0.12, al / 2), muro, 0)
    caja((1.56, 0.24, 0.76), (0, YV + 0.12, 0.38), muro, 0)
    caja((1.56, 0.24, al - 2.7), (0, YV + 0.12, (al + 2.7) / 2), muro, 0)
    for s in (-1, 1):
        caja((0.2, YV - y0 + 0.4, al), (s * (x + 0.1), (YV + y0) / 2, al / 2), muro, 0)
        caja((0.03, YV - y0, 0.16), (s * (x - 0.015), (YV + y0) / 2, 0.08), q.roble, 0.006)
        caja((0.035, YV - y0, 0.05), (s * (x - 0.017), (YV + y0) / 2, 0.98), q.roble, 0.01)
    caja((5.2, 0.2, al), (0, y0 - 0.1, al / 2), muro, 0)
    caja((5.2, 5.6, 0.1), (0, (YV + y0) / 2, al + 0.05), mat('Cielorraso', (0.25, 0.23, 0.2), 0.9), 0)
    if estante:
        estanteria(q, (-0.55, y0 + 0.17, 0), 3.7, 2.55)

def libros_fila(ancho, alto, semilla, m, fondo=0.17):
    r = random.Random(semilla)
    V = []
    C = []
    T = []
    Z = []
    x = 0
    incl = 0
    while x < ancho - 0.05:
        if r.random() < 0.05:
            x += r.uniform(0.03, 0.12)
            incl = r.choice((-0.16, 0.13))
            continue
        g = r.uniform(0.016, 0.052)
        h = min(alto - 0.02, r.gauss(0.225, 0.028))
        d = fondo * r.uniform(0.72, 1.0)
        t = r.random()
        ret = r.uniform(0, 0.018)
        perf = [(0, d)] + [(g / 2 - g / 2 * math.cos(a), -ret - 0.01 * math.sin(a)) for a in [math.pi * k / 8 for k in range(9)]] + [(g, d)]
        b = len(V)
        niveles = (0, 0.004, 0.1, 0.12, 0.24, 0.26, 0.7, 0.72, 0.86, 0.88, 0.996, 1)
        for w in niveles:
            e = 0.0016 if w in (0, 1) else 0
            for px, py in perf:
                V.append((x + px * (1 - 2 * e / g) + e + math.sin(incl) * w * h, py + (e if py <= 0 else 0), w * h))
                T.append(t)
                Z.append(w)
        n = len(perf)
        for i in range(len(niveles) - 1):
            C += [(b + i * n + k, b + i * n + k + 1, b + (i + 1) * n + k + 1, b + (i + 1) * n + k) for k in range(n - 1)]
        C.append(tuple((b + (len(niveles) - 1) * n + k for k in range(n))))
        x += g + r.uniform(0.0004, 0.002)
        incl *= 0.6 if r.random() < 0.6 else 0
    o = malla('Libros', V, C, m, False)
    a = o.data.attributes.new('tono', 'FLOAT', 'POINT')
    a.data.foreach_set('value', T)
    a = o.data.attributes.new('alto', 'FLOAT', 'POINT')
    a.data.foreach_set('value', Z)
    return o

def mat_libros():
    M = mat('Lomos', (0.1, 0.04, 0.02), 0.45)
    N = M.node_tree
    b = N.nodes['Principled BSDF']
    a = nodo(N, 'ShaderNodeAttribute', attribute_name='tono')
    cr = nodo(N, 'ShaderNodeValToRGB')
    cr.color_ramp.interpolation = 'CONSTANT'
    e = cr.color_ramp.elements
    pal = [(0.13, 0.03, 0.018), (0.035, 0.055, 0.035), (0.2, 0.095, 0.035), (0.022, 0.03, 0.06), (0.055, 0.022, 0.014), (0.26, 0.17, 0.085), (0.09, 0.018, 0.02), (0.02, 0.018, 0.016), (0.15, 0.07, 0.028), (0.045, 0.05, 0.03)]
    e[0].color = (*pal[0], 1)
    e[1].position = 0.95
    e[1].color = (*pal[-1], 1)
    for i in range(1, len(pal) - 1):
        x = e.new(i / len(pal))
        x.color = (*pal[i], 1)
    N.links.new(a.outputs['Fac'], cr.inputs[0])
    t = nodo(N, 'ShaderNodeTexNoise')
    t.inputs['Scale'].default_value = 30
    t.inputs['Detail'].default_value = 6
    h = nodo(N, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY')
    h.inputs[0].default_value = 0.8
    N.links.new(cr.outputs[0], h.inputs[6])
    N.links.new(t.outputs[0], h.inputs[7])
    z = nodo(N, 'ShaderNodeAttribute', attribute_name='alto')
    w = nodo(N, 'ShaderNodeValToRGB')
    w.color_ramp.interpolation = 'CONSTANT'
    g = w.color_ramp.elements
    g[0].color = (0, 0, 0, 1)
    g[1].position = 0.105
    g[1].color = (1, 1, 1, 1)
    for p, c in ((0.118, 0), (0.245, 1), (0.258, 0), (0.705, 1), (0.718, 0), (0.865, 1), (0.878, 0)):
        x = g.new(p)
        x.color = (c, c, c, 1)
    N.links.new(z.outputs['Fac'], w.inputs[0])
    m2 = nodo(N, 'ShaderNodeMix', data_type='RGBA')
    N.links.new(w.outputs[0], m2.inputs[0])
    N.links.new(h.outputs[2], m2.inputs[6])
    m2.inputs[7].default_value = (0.62, 0.4, 0.14, 1)
    N.links.new(m2.outputs[2], b.inputs['Base Color'])
    N.links.new(w.outputs[0], b.inputs['Metallic'])
    return M

def estanteria(q, loc, ancho=3.7, alto=2.5, niveles=6, semilla=1):
    o = []
    f = 0.27
    w = ancho
    mod = 3
    M = mat_libros()
    o.append(caja((w, 0.02, alto), (0, -0.13, alto / 2), q.roble, 0))
    o.append(caja((w + 0.08, f + 0.08, 0.05), (0, 0.02, alto), q.roble, 0.012))
    o.append(caja((w + 0.04, f + 0.05, 0.12), (0, 0.02, 0.06), q.roble, 0.008))
    for k in range(mod + 1):
        o.append(caja((0.035, f, alto), (-w / 2 + k * w / mod, 0.01, alto / 2), q.roble, 0.004))
    dz = (alto - 0.17) / niveles
    r = random.Random(semilla)
    for i in range(niveles):
        z = 0.12 + i * dz
        o.append(caja((w, f, 0.026), (0, 0.01, z), q.roble, 0.004))
        for k in range(mod):
            a = w / mod - 0.05
            b = libros_fila(a * (1 if r.random() < 0.65 else r.uniform(0.6, 0.85)), dz - 0.03, semilla * 97 + i * 7 + k, M)
            b.location = (w / 2 - k * w / mod - 0.025, 0.13, z + 0.013)
            b.rotation_euler = (0, 0, math.pi)
            o.append(b)
    return grupo('Estanteria', o, loc)

def escritorio(q, loc=ESC, l=1.62, p=0.82, verde=(0.012, 0.045, 0.028)):
    o = []
    z = TAPA
    N = q.nogal
    o.append(caja((l, p, 0.034), (0, 0, z - 0.017), N, 0.009))
    o.append(caja((l - 0.03, p - 0.03, 0.022), (0, 0, z - 0.044), N, 0.008))
    cu = cuero(verde, 0.64, 700, 'CueroMesa', 0.25, 0.35, 26)
    o.append(caja((l - 0.2, p - 0.2, 0.0016), (0, 0, z + 0.0004), cu, 0.0006))
    for d, e in ((0.112, 0.0014), (0.12, 0.0006)):
        for s in (-1, 1):
            o.append(caja((l - 2 * d, e * 2, 0.0005), (0, s * (p / 2 - d), z + 0.0014), q.oro, 0))
            o.append(caja((e * 2, p - 2 * d, 0.0005), (s * (l / 2 - d), 0, z + 0.0014), q.oro, 0))
    for s in (-1, 1):
        cx = s * (l / 2 - 0.25)
        o.append(caja((0.42, p - 0.08, z - 0.12), (cx, 0, (z - 0.12) / 2 + 0.06), N, 0.006))
        o.append(caja((0.46, p - 0.04, 0.07), (cx, 0, 0.035), N, 0.01))
        for lado in (-1, 1):
            for k in range(3):
                h = (z - 0.17) / 3
                zz = 0.095 + h * (k + 0.5)
                o.append(caja((0.36, 0.018, h - 0.02), (cx, lado * (p / 2 - 0.04), zz), N, 0.007))
                o.append(caja((0.31, 0.012, h - 0.06), (cx, lado * (p / 2 - 0.031), zz), N, 0.005))
                o.append(tubo([(cx - 0.042, lado * (p / 2 - 0.024), zz + 0.012), (cx - 0.04, lado * (p / 2 + 0.0), zz - 0.008), (cx - 0.02, lado * (p / 2 + 0.006), zz - 0.02), (cx + 0.02, lado * (p / 2 + 0.006), zz - 0.02), (cx + 0.04, lado * (p / 2 + 0.0), zz - 0.008), (cx + 0.042, lado * (p / 2 - 0.024), zz + 0.012)], 0.0034, q.laton))
    o.append(caja((l - 0.9, 0.02, 0.1), (0, -(p / 2 - 0.05), z - 0.1), N, 0.005))
    o.append(caja((l - 0.9, 0.02, 0.1), (0, p / 2 - 0.05, z - 0.1), N, 0.005))
    return grupo('Escritorio', o, loc)

def lampara_banco(q, loc, rot=0, energia=16, encendida=None, alto=0.36):
    L = q.laton
    o = [torno([(0, 0), (0.092, 0), (0.094, 0.006), (0.088, 0.013), (0.08, 0.015), (0.072, 0.022), (0.04, 0.028), (0.022, 0.036), (0.013, 0.05), (0.01, 0.07), (0.013, 0.078), (0.016, 0.084), (0.013, 0.09), (0.0075, 0.098), (0.0075, alto - 0.06), (0.012, alto - 0.055), (0.012, alto - 0.045), (0.006, alto - 0.04)], L)]
    for s in (-1, 1):
        o.append(tubo([(0, 0, alto - 0.05), (s * 0.05, 0, alto - 0.055), (s * 0.12, 0, alto - 0.045), (s * 0.142, 0, alto - 0.012), (s * 0.142, 0, alto + 0.016)], 0.0042, L))
        o.append(torno([(0, -0.008), (0.009, -0.006), (0.011, 0), (0.009, 0.006), (0, 0.009)], L, 24, (s * 0.146, 0, alto + 0.018)))
    M = mat('PantallaVerde', (0.004, 0.062, 0.028), 0.1, capa=1)
    N = M.node_tree
    b = N.nodes['Principled BSDF']
    tl = nodo(N, 'ShaderNodeBsdfTranslucent')
    tco = nodo(N, 'ShaderNodeTexCoord')
    sz = nodo(N, 'ShaderNodeSeparateXYZ')
    N.links.new(tco.outputs['Object'], sz.inputs[0])
    az = nodo(N, 'ShaderNodeValToRGB')
    ea = az.color_ramp.elements
    ea[0].position = 0
    ea[0].color = (0.0022, 0.026, 0.0095, 1)
    ea[1].position = 1
    ea[1].color = (0.0002, 0.004, 0.0022, 1)
    mz = nodo(N, 'ShaderNodeMapRange')
    mz.inputs[1].default_value = -0.006
    mz.inputs[2].default_value = 0.062
    N.links.new(sz.outputs[2], mz.inputs[0])
    N.links.new(mz.outputs[0], az.inputs[0])
    N.links.new(az.outputs[0], tl.inputs[0])
    mx = nodo(N, 'ShaderNodeMixShader')
    mx.inputs[0].default_value = 0.4
    N.links.new(b.outputs[0], mx.inputs[1])
    N.links.new(tl.outputs[0], mx.inputs[2])
    di = nodo(N, 'ShaderNodeBsdfDiffuse')
    di.inputs[0].default_value = (0.86, 0.82, 0.7, 1)
    ge = nodo(N, 'ShaderNodeNewGeometry')
    m2 = nodo(N, 'ShaderNodeMixShader')
    N.links.new(ge.outputs['Backfacing'], m2.inputs[0])
    N.links.new(mx.outputs[0], m2.inputs[1])
    N.links.new(di.outputs[0], m2.inputs[2])
    N.links.new(m2.outputs[0], N.nodes['Material Output'].inputs[0])
    V = []
    C = []
    nu, nv = (72, 18)
    sg = lambda v, e: math.copysign(abs(v) ** e, v)
    for j in range(nv + 1):
        f = -0.1 + (math.pi / 2 + 0.1) * j / nv
        ce = max(0, math.cos(f))
        se = math.sin(f)
        for i in range(nu):
            t = 2 * math.pi * i / nu
            V.append((0.142 * sg(math.cos(t), 0.42) * sg(ce, 0.55), 0.068 * sg(math.sin(t), 0.75) * sg(ce, 0.7), 0.068 * sg(se, 0.8)))
    for j in range(nv):
        C += [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for i in range(nu)]
    pa = malla('Pantalla', V, C, M, True)
    pa.location = (0, 0, alto + 0.018)
    pa.rotation_euler = (-0.1, 0, 0)
    pa.visible_shadow = False
    o.append(pa)
    o.append(tubo([(*[c for c in V[i][:2]], V[i][2] + alto + 0.018) for i in range(nu)], 0.0016, L, cerrado=True, suav=False))
    o[-1].rotation_euler = (0, 0, 0)
    tapa = torno([(0, 0.012), (0.006, 0.011), (0.009, 0.006), (0.02, 0.002), (0.022, -0.004)], L, 32, (0, 0, alto + 0.086))
    o.append(tapa)
    fo = mat('Foco', (1, 0.9, 0.7), 0.4, emision=(1, 0.66, 0.32), fuerza=60)
    bo = torno([(0, -0.022), (0.011, -0.019), (0.0195, -0.008), (0.021, 0.002), (0.016, 0.014), (0.01, 0.022), (0, 0.024)], fo, 32, (0, 0, alto + 0.022))
    bo.visible_shadow = False
    bo.visible_diffuse = False
    o.append(bo)
    l = luz('POINT', (0, 0, alto + 0.018), energia, tam=0.02, color=(1, 0.6, 0.28))
    l.visible_camera = False
    l.visible_glossy = False
    l.visible_transmission = False
    o.append(l)
    cad = [torno([(0, -0.0016), (0.0016, 0), (0, 0.0016)], L, 10, (0.045, -0.012, alto - 0.012 - k * 0.0042)) for k in range(18)] + [torno([(0, -0.006), (0.003, -0.004), (0.0036, 0), (0.002, 0.005), (0, 0.006)], L, 16, (0.045, -0.012, alto - 0.094))]
    o += cad
    P = grupo('LamparaBanco', o, loc, (0, 0, rot))
    if encendida:
        e = fo.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        anima(l.data, 'energy', [(f, energia * v) for f, v in encendida])
        anima(e, 'default_value', [(f, 60 * v) for f, v in encendida])
    return (P, l)

def sillon(loc=(0, 2.45, 0), rot=0, color=(0.13, 0.04, 0.02), res='2k'):
    p = modelo('ArmChair_01', res, loc, (0, 0, rot))
    M = mallas(p)[0].data.materials[0]
    N = M.node_tree
    b = next((n for n in N.nodes if n.type == 'BSDF_PRINCIPLED'))
    lk = b.inputs['Base Color'].links[0].from_socket
    bw = nodo(N, 'ShaderNodeRGBToBW')
    N.links.new(lk, bw.inputs[0])
    mr = nodo(N, 'ShaderNodeMapRange')
    mr.inputs[1].default_value = 0.16
    mr.inputs[2].default_value = 0.28
    N.links.new(bw.outputs[0], mr.inputs[0])
    tc = nodo(N, 'ShaderNodeTexCoord')
    t = nodo(N, 'ShaderNodeTexNoise')
    t.inputs['Scale'].default_value = 7
    t.inputs['Detail'].default_value = 8
    N.links.new(tc.outputs['Object'], t.inputs['Vector'])
    cr = nodo(N, 'ShaderNodeValToRGB')
    e = cr.color_ramp.elements
    e[0].position = 0.3
    e[0].color = (*[c * 0.7 for c in color], 1)
    e[1].position = 0.75
    e[1].color = (*[c * 1.45 for c in color], 1)
    N.links.new(t.outputs[0], cr.inputs[0])
    mx = nodo(N, 'ShaderNodeMix', data_type='RGBA')
    N.links.new(mr.outputs[0], mx.inputs[0])
    N.links.new(lk, mx.inputs[6])
    N.links.new(cr.outputs[0], mx.inputs[7])
    N.links.new(mx.outputs[2], b.inputs['Base Color'])
    r = nodo(N, 'ShaderNodeMapRange')
    r.inputs[1].default_value = 0.3
    r.inputs[2].default_value = 0.7
    r.inputs[3].default_value = 0.2
    r.inputs[4].default_value = 0.4
    N.links.new(t.outputs[0], r.inputs[0])
    mz = nodo(N, 'ShaderNodeMix')
    mz.inputs[2].default_value = 0.38
    N.links.new(mr.outputs[0], mz.inputs[0])
    N.links.new(r.outputs[0], mz.inputs[3])
    N.links.new(mz.outputs[0], b.inputs['Roughness'])
    v = nodo(N, 'ShaderNodeTexVoronoi')
    v.inputs['Scale'].default_value = 330
    N.links.new(tc.outputs['Object'], v.inputs['Vector'])
    bu = nodo(N, 'ShaderNodeBump')
    bu.inputs['Distance'].default_value = 0.0006
    N.links.new(mr.outputs[0], bu.inputs['Strength'])
    N.links.new(v.outputs['Distance'], bu.inputs['Height'])
    if b.inputs['Normal'].links:
        N.links.new(b.inputs['Normal'].links[0].from_socket, bu.inputs['Normal'])
    N.links.new(bu.outputs[0], b.inputs['Normal'])
    for i in ('Sheen Weight',):
        b.inputs[i].default_value = 0
    return p

def sombrero(loc, rot=(0, 0, 0), color=(0.045, 0.036, 0.03)):
    M = mat('Fieltro', color, 0.92)
    b = M.node_tree.nodes['Principled BSDF']
    b.inputs['Sheen Weight'].default_value = 0.6
    b.inputs['Sheen Roughness'].default_value = 0.5
    b.inputs['Sheen Tint'].default_value = (0.8, 0.7, 0.6, 1)
    N = M.node_tree
    t = nodo(N, 'ShaderNodeTexNoise')
    t.inputs['Scale'].default_value = 900
    bu = nodo(N, 'ShaderNodeBump')
    bu.inputs['Strength'].default_value = 0.35
    bu.inputs['Distance'].default_value = 0.0006
    N.links.new(t.outputs[0], bu.inputs['Height'])
    N.links.new(bu.outputs[0], b.inputs['Normal'])
    perf = [(0, 0.118), (0.03, 0.118), (0.055, 0.117), (0.071, 0.111), (0.079, 0.1), (0.083, 0.08), (0.086, 0.055), (0.088, 0.03), (0.089, 0.01), (0.092, 0.003), (0.1, 0.0005), (0.118, 0), (0.138, 0.001), (0.15, 0.003), (0.1515, 0.0045)]
    seg = 96
    V = []
    C = []
    for r, z in perf:
        for k in range(seg):
            a = 2 * math.pi * k / seg
            ca, sa = (math.cos(a), math.sin(a))
            x, y = (r * ca * 0.9, r * sa * 1.08)
            zz = z
            if r < 0.0895 and z > 0.05:
                u = (z - 0.05) / 0.068
                zz -= u * 0.034 * math.exp(-(x / 0.024) ** 2) * (1 - 0.25 * (y / 0.09))
                zz -= u * 0.01 * max(0, y / 0.09)
                pe = 0.017 * math.exp(-((y + 0.058) / 0.026) ** 2) * u
                x -= math.copysign(min(abs(x), pe), x)
            if r > 0.092:
                w = (r - 0.092) / 0.06
                zz += w * (0.024 * (sa > 0) * sa ** 2 - 0.016 * (sa < 0) * sa ** 2 + 0.012 * ca * ca)
            V.append((x, y, zz))
    for i in range(len(perf) - 1):
        C += [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for k in range(seg)]
    o = malla('Sombrero', V, [tuple(reversed(c)) for c in C], M, True)
    q = o.modifiers.new('G', 'SOLIDIFY')
    q.thickness = 0.0026
    q = o.modifiers.new('S', 'SUBSURF')
    q.levels = q.render_levels = 1
    ci = mat('Cinta', (0.01, 0.009, 0.01), 0.45)
    V = []
    C = []
    for z, ex in ((0.004, 0.0022), (0.006, 0.003), (0.034, 0.003), (0.036, 0.0022)):
        for k in range(seg):
            a = 2 * math.pi * k / seg
            r = (0.0895 if z < 0.02 else 0.0878) + ex
            V.append((r * math.cos(a) * 0.9, r * math.sin(a) * 1.08, z))
    for i in range(3):
        C += [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for k in range(seg)]
    c = malla('Cinta', V, C, ci, True)
    lazo = caja((0.004, 0.03, 0.026), (0.0835, 0, 0.02), ci, 0.0018)
    return grupo('Sombrero', [o, c, lazo], loc, rot)

def pano(color, nombre='Pano', esc=900, sheen=0.5):
    M = mat(nombre, color, 0.9)
    N = M.node_tree
    b = N.nodes['Principled BSDF']
    b.inputs['Sheen Weight'].default_value = sheen
    b.inputs['Sheen Roughness'].default_value = 0.45
    tc = nodo(N, 'ShaderNodeTexCoord')
    w = nodo(N, 'ShaderNodeTexWave')
    w.inputs['Scale'].default_value = esc / 6.28
    w.inputs['Distortion'].default_value = 1.5
    w.bands_direction = 'DIAGONAL'
    N.links.new(tc.outputs['UV'], w.inputs['Vector'])
    bu = nodo(N, 'ShaderNodeBump')
    bu.inputs['Strength'].default_value = 0.4
    bu.inputs['Distance'].default_value = 0.0006
    N.links.new(w.outputs[1], bu.inputs['Height'])
    N.links.new(bu.outputs[0], b.inputs['Normal'])
    return M

def perchero(q, loc, rot=0, sombrero_=True, abrigo=True):
    W = mat('Haya', (0.05, 0.02, 0.01), 0.28, capa=0.4)
    o = [torno([(0, 0.02), (0.021, 0.03), (0.021, 0.6), (0.017, 1.2), (0.016, 1.8), (0.026, 1.81), (0.028, 1.83), (0.018, 1.85), (0.012, 1.86), (0.02, 1.875), (0.022, 1.89), (0.014, 1.905), (0, 1.91)], W)]
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        c, s = (math.cos(a), math.sin(a))
        o.append(tubo([(0.02 * c, 0.02 * s, 0.42), (0.1 * c, 0.1 * s, 0.4), (0.17 * c, 0.17 * s, 0.24), (0.24 * c, 0.24 * s, 0.1), (0.3 * c, 0.3 * s, 0.016)], 0.013, W))
        a = k * math.pi / 2
        c, s = (math.cos(a), math.sin(a))
        o.append(tubo([(0.014 * c, 0.014 * s, 1.58), (0.05 * c, 0.05 * s, 1.6), (0.11 * c, 0.11 * s, 1.66), (0.13 * c, 0.13 * s, 1.74), (0.1 * c, 0.1 * s, 1.8), (0.115 * c, 0.115 * s, 1.845)], 0.0085, W))
        o.append(tubo([(0.014 * c, 0.014 * s, 1.5), (0.04 * c, 0.04 * s, 1.475), (0.085 * c, 0.085 * s, 1.5), (0.09 * c, 0.09 * s, 1.555)], 0.0075, W))
    if abrigo:
        o.append(cargar('abrigo', pano((0.04, 0.034, 0.03), 'Lana', 1500, 0.35), (0, -0.105, 1.6), (0, 0, 0), 0.0045, 1, suave_=7))
    P = grupo('Perchero', o, loc, (0, 0, rot))
    if sombrero_:
        h = sombrero((0, -0.02, 1.86), (0.2, 0.1, 0.6))
        h.parent = P
    return P

def libro_cerrado(loc=(0, 0, 0), rot=(0, 0, 0), a=0.165, l=0.235, g=0.062, color=(0.034, 0.011, 0.008), q=None):
    cu = cuero(color, 0.52, 620, 'Piel', 0.5, 0.45, 26)
    o = []
    t = 0.0042
    e = 0.004
    for z in (t / 2, g - t / 2):
        o.append(caja((a, l, t), (0, 0, z), cu, 0.0016))
    V = []
    C = []
    ns = 20
    ys = [-l / 2 + l * j / 96 for j in range(97)]
    ner = [-l * 0.33, -l * 0.14, l * 0.05, l * 0.24]
    for y in ys:
        for k in range(ns + 1):
            f = -math.pi / 2 + math.pi * k / ns
            ab = max((math.exp(-((y - n) / 0.0032) ** 4) for n in ner)) * 0.0024
            V.append((-a / 2 + 0.002 - (0.013 + ab) * math.cos(f), y, g / 2 + (g / 2 - 0.0002 + ab * 0.5) * math.sin(f)))
    for j in range(96):
        C += [(j * (ns + 1) + k, (j + 1) * (ns + 1) + k, (j + 1) * (ns + 1) + k + 1, j * (ns + 1) + k + 1) for k in range(ns)]
    lo = malla('Lomo', V, C, cu, True)
    s = lo.modifiers.new('G', 'SOLIDIFY')
    s.thickness = 0.002
    s.offset = -1
    o.append(lo)
    pa = mat('Hojas', (0.7, 0.6, 0.42), 0.7)
    N = pa.node_tree
    tc = nodo(N, 'ShaderNodeTexCoord')
    mp = nodo(N, 'ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (6, 6, 2600)
    n = nodo(N, 'ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = 1
    n.inputs['Detail'].default_value = 2
    N.links.new(tc.outputs['Object'], mp.inputs[0])
    N.links.new(mp.outputs[0], n.inputs['Vector'])
    cr = nodo(N, 'ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.35
    cr.color_ramp.elements[0].color = (0.3, 0.21, 0.11, 1)
    cr.color_ramp.elements[1].position = 0.62
    cr.color_ramp.elements[1].color = (0.8, 0.71, 0.52, 1)
    N.links.new(n.outputs[0], cr.inputs[0])
    N.links.new(cr.outputs[0], N.nodes['Principled BSDF'].inputs['Base Color'])
    bu = nodo(N, 'ShaderNodeBump')
    bu.inputs['Strength'].default_value = 0.7
    bu.inputs['Distance'].default_value = 0.0006
    N.links.new(n.outputs[0], bu.inputs['Height'])
    N.links.new(bu.outputs[0], N.nodes['Principled BSDF'].inputs['Normal'])
    V = []
    C = []
    nz = 16
    for k in range(nz + 1):
        z = t + (g - 2 * t) * k / nz
        h = 0.0055 * math.sin(math.pi * k / nz)
        xa = -a / 2 + 0.002
        xb = a / 2 - e - h
        V += [(xa, -l / 2 + e, z), (xb, -l / 2 + e, z), (xb, l / 2 - e, z), (xa, l / 2 - e, z)]
    for k in range(nz):
        C += [(k * 4 + i, k * 4 + (i + 1) % 4, (k + 1) * 4 + (i + 1) % 4, (k + 1) * 4 + i) for i in range(4)]
    o.append(malla('Bloque', V, C, pa))
    or_ = mat('Dorado', (0.8, 0.52, 0.2), 0.28, 1)
    for d, w in ((0.008, 0.0008), (0.0105, 0.0004)):
        for s in (-1, 1):
            o.append(caja((a - 2 * d, w, 0.0003), (0, s * (l / 2 - d), g + 5e-05), or_, 0))
            o.append(caja((w, l - 2 * d, 0.0003), (s * (a / 2 - d), 0, g + 5e-05), or_, 0))
    for y in ner:
        for s in (-1, 1):
            o.append(tubo([(-a / 2 + 0.002 - 0.0134 * math.cos(f), y + s * 0.0062, g / 2 + g / 2 * math.sin(f)) for f in [-1.45 + 2.9 * k / 18 for k in range(19)]], 0.00035, or_))
    return grupo('LibroCerrado', o, loc, rot)

def pluma(q, loc, rot=(0, 0, 0)):
    o = [torno([(0, -0.066), (0.0035, -0.0655), (0.0048, -0.06), (0.006, -0.045), (0.0064, -0.01), (0.0064, 0.022), (0.005, 0.028), (0.0046, 0.044), (0.0044, 0.046), (0.003, 0.047)], q.negro, 40), torno([(0.0065, 0.01), (0.0068, 0.0105), (0.0068, 0.0125), (0.0065, 0.013)], q.oro, 40), torno([(0.0065, 0.016), (0.0067, 0.0165), (0.0067, 0.0175), (0.0065, 0.018)], q.oro, 40)]
    V = []
    C = []
    for k in range(13):
        u = k / 12
        w = 0.0036 * (1 - u ** 1.7) + 0.0002
        x = 0.046 + u * 0.021
        for j in range(7):
            f = -1 + 2 * j / 6
            V.append((w * f, 0.003 - 0.0022 * f * f * (1 - u) - 0.0012 * u, x))
    for k in range(12):
        C += [(k * 7 + j, k * 7 + j + 1, (k + 1) * 7 + j + 1, (k + 1) * 7 + j) for j in range(6)]
    n = malla('Plumin', V, C, q.oro, True)
    s = n.modifiers.new('G', 'SOLIDIFY')
    s.thickness = 0.0004
    o.append(n)
    g = grupo('p', o, (0, 0, 0.0066), (0, math.pi / 2, 0))
    return grupo('Pluma', [g], loc, rot)

def tintero(q, loc, rot=0):
    vi = mat('CristalTallado', (0.93, 0.97, 0.95), 0.02, trans=1, ior=1.5)
    a = caja((0.062, 0.062, 0.046), (0, 0, 0.0235), vi, 0.01)
    ti = torno([(0, 0.01), (0.018, 0.01), (0.02, 0.014), (0.02, 0.034), (0, 0.034)], mat('Tinta', (0.004, 0.005, 0.016), 0.05), 32)
    b = torno([(0.019, 0.0465), (0.021, 0.0475), (0.021, 0.056), (0.017, 0.062), (0.008, 0.066), (0.004, 0.07), (0.006, 0.076), (0, 0.079)], q.laton, 40)
    return grupo('Tintero', [a, ti, b], loc, (0, 0, rot))

def papeles(q, loc, rot=0, n=7, a=0.21, l=0.275, semilla=2):
    r = random.Random(semilla)
    o = []
    for k in range(n):
        V = []
        C = []
        m = 12
        rz = r.gauss(0, 0.035)
        dx, dy = (r.gauss(0, 0.004), r.gauss(0, 0.004))
        cu = r.uniform(0.2, 1) * (0.004 if k > n - 3 else 0.0008)
        for j in range(m + 1):
            for i in range(m + 1):
                x, y = ((i / m - 0.5) * a, (j / m - 0.5) * l)
                z = 0.0002 + k * 0.00034 + cu * (max(0, (i / m - 0.6) / 0.4) ** 2 + max(0, (0.35 - j / m) / 0.35) ** 2)
                V.append((x * math.cos(rz) - y * math.sin(rz) + dx, x * math.sin(rz) + y * math.cos(rz) + dy, z))
        for j in range(m):
            C += [(j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i) for i in range(m)]
        o.append(malla('Hoja', V, C, q.papel, True))
        u = o[-1].data.uv_layers.new(name='UV')
        li = [l.vertex_index for l in o[-1].data.loops]
        for i, v in enumerate(li):
            u.data[i].uv = (v % (m + 1) / m, v // (m + 1) / m)
    T = mat('Carta', (0.8, 0.74, 0.62), 0.75)
    N = T.node_tree
    im = nodo(N, 'ShaderNodeTexImage')
    im.image = _img(f'{DAT}/carta.png', True)
    mx = nodo(N, 'ShaderNodeMix', data_type='RGBA')
    mx.inputs[6].default_value = (0.03, 0.028, 0.05, 1)
    mx.inputs[7].default_value = (0.8, 0.74, 0.62, 1)
    N.links.new(im.outputs[0], mx.inputs[0])
    N.links.new(mx.outputs[2], N.nodes['Principled BSDF'].inputs['Base Color'])
    poner(o[-1], T)
    return grupo('Papeles', o, loc, (0, 0, rot))

def gafas(loc, rot=(0, 0, 0), res='2k', lente=True):
    p = modelo('round_spectacles', res, loc, rot)
    if lente:
        for M in bpy.data.materials:
            if M.name.startswith('round_spectacles_glass'):
                N = M.node_tree
                N.nodes.clear()
                out = nodo(N, 'ShaderNodeOutputMaterial')
                tr = nodo(N, 'ShaderNodeBsdfTransparent')
                tr.inputs[0].default_value = (0.97, 0.98, 0.97, 1)
                gl = nodo(N, 'ShaderNodeBsdfGlossy')
                gl.inputs['Roughness'].default_value = 0.0
                fr = nodo(N, 'ShaderNodeFresnel')
                fr.inputs[0].default_value = 1.55
                mx = nodo(N, 'ShaderNodeMixShader')
                N.links.new(fr.outputs[0], mx.inputs[0])
                N.links.new(tr.outputs[0], mx.inputs[1])
                N.links.new(gl.outputs[0], mx.inputs[2])
                N.links.new(mx.outputs[0], out.inputs[0])
    return p

def cristales(g, Rl=0.16, refuerzo=2.2):
    o = mallas(g)[0]
    me = o.data
    k = next((i for i, m in enumerate(me.materials) if 'glass' in m.name))
    vs = {v for p in me.polygons if p.material_index == k for v in p.vertices}
    ls = []
    M = bpy.data.materials.new('CristalGafas')
    M.use_nodes = True
    N = M.node_tree
    N.nodes.remove(N.nodes['Principled BSDF'])
    tr = nodo(N, 'ShaderNodeBsdfTransparent')
    tr.inputs[0].default_value = (0.97, 0.98, 0.97, 1)
    gl = nodo(N, 'ShaderNodeBsdfGlossy')
    gl.inputs['Roughness'].default_value = 0
    fr = nodo(N, 'ShaderNodeFresnel')
    fr.inputs[0].default_value = 1.55
    mu = nodo(N, 'ShaderNodeMath', operation='MULTIPLY')
    mu.use_clamp = True
    mu.inputs[1].default_value = refuerzo
    mx = nodo(N, 'ShaderNodeMixShader')
    N.links.new(fr.outputs[0], mu.inputs[0])
    N.links.new(mu.outputs[0], mx.inputs[0])
    N.links.new(tr.outputs[0], mx.inputs[1])
    N.links.new(gl.outputs[0], mx.inputs[2])
    N.links.new(mx.outputs[0], N.nodes['Material Output'].inputs[0])
    nada = bpy.data.materials.new('Nada')
    nada.use_nodes = True
    T = nada.node_tree
    T.nodes.remove(T.nodes['Principled BSDF'])
    T.links.new(nodo(T, 'ShaderNodeBsdfTransparent').outputs[0], T.nodes['Material Output'].inputs[0])
    me.materials[k] = nada
    for s in (-1, 1):
        q = [me.vertices[v].co for v in vs if me.vertices[v].co.x * s > 0]
        a = [min((c[i] for c in q)) for i in range(3)]
        b = [max((c[i] for c in q)) for i in range(3)]
        c = [(u + v) / 2 for u, v in zip(a, b)]
        r = (b[0] - a[0]) / 2
        V = [(c[0], b[1] - r * r / (2 * Rl) * 1.0 - 0.0002, c[2])]
        C = []
        sg, an = (64, 14)
        for i in range(1, an + 1):
            for j in range(sg):
                t = 2 * math.pi * j / sg
                rr = r * i / an
                V.append((c[0] + rr * math.cos(t), V[0][1] + Rl - math.sqrt(Rl * Rl - rr * rr), c[2] + rr * math.sin(t)))
        C = [(0, 1 + j, 1 + (j + 1) % sg) for j in range(sg)] + [(1 + (i - 1) * sg + j, 1 + i * sg + j, 1 + i * sg + (j + 1) % sg, 1 + (i - 1) * sg + (j + 1) % sg) for i in range(1, an) for j in range(sg)]
        l = malla('CristalGafas', V, C, M, True)
        l.parent = o
        l.visible_shadow = False
        ls.append((c, r, l))
    return ls

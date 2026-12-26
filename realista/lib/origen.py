from nucleo import *
from lago import _N, vacio
import numpy as np
SOLES = dict(belfast_sunset_puresky=(0.6047, 2.11), industrial_sunset_02_puresky=(0.5996, 2.29), kloppenheim_06_puresky=(0.6118, 4.66), qwantani_sunset_puresky=(0.5999, 6.15), qwantani_sunrise_puresky=(0.6001, 2.2), kloppenheim_01_puresky=(0.5981, 3.34), industrial_sunset_puresky=(0.6011, 4.04), scythian_tombs_puresky=(0.5989, 13.18))

def cielo_oro(nombre, fuerza=1.0, az=0.0, res='4k', tinte=(1, 1, 1), sat=1.0, gama=1.0, alto=None, luz_f=None, baja=0.0, tope=None, comprime=None, alto_r=(0.02, 0.36)):
    w = bpy.context.scene.world
    k = _N(w.node_tree)
    bg = w.node_tree.nodes['Background']
    u, _ = SOLES[nombre]
    g = -(u - 0.5) * 2 * math.pi - math.pi / 2 + az
    tc = k.n('ShaderNodeTexCoord').outputs['Generated']
    v = tc
    if baja:
        r = k.n('ShaderNodeMapping')
        k.pon(r.inputs[0], v)
        r.inputs['Rotation'].default_value = (baja, 0, 0)
        v = r.outputs[0]
    m = k.n('ShaderNodeMapping')
    k.pon(m.inputs[0], v)
    m.inputs['Rotation'].default_value = (0, 0, g)
    e = k.n('ShaderNodeTexEnvironment', interpolation='Cubic')
    e.image = bpy.data.images.load(hdri(nombre, res), check_existing=True)
    k.pon(e.inputs[0], m.outputs[0])
    c = e.outputs[0]
    if tope:
        q = k.n('ShaderNodeVectorMath', operation='MINIMUM')
        k.pon(q.inputs[0], c)
        q.inputs[1].default_value = (tope,) * 3
        c = q.outputs[0]
    if comprime:
        q = k.n('ShaderNodeVectorMath', operation='MULTIPLY_ADD')
        k.pon(q.inputs[0], c)
        q.inputs[1].default_value = (1 / comprime,) * 3
        q.inputs[2].default_value = (1, 1, 1)
        q2 = k.n('ShaderNodeVectorMath', operation='DIVIDE')
        k.pon(q2.inputs[0], c)
        k.pon(q2.inputs[1], q.outputs[0])
        c = q2.outputs[0]
    if gama != 1:
        q = k.n('ShaderNodeGamma')
        k.pon(q.inputs[0], c)
        q.inputs[1].default_value = gama
        c = q.outputs[0]
    if sat != 1:
        q = k.n('ShaderNodeHueSaturation')
        k.pon(q.inputs['Color'], c)
        q.inputs['Saturation'].default_value = sat
        c = q.outputs[0]
    c = k.mix(1.0, c, tinte, 'MULTIPLY')
    if alto:
        sx = k.n('ShaderNodeSeparateXYZ')
        k.pon(sx.inputs[0], tc)
        c = k.mix(k.mr(sx.outputs[2], *alto_r), c, k.mix(1.0, c, alto, 'MULTIPLY'))
    k.pon(bg.inputs[0], c)
    bg.inputs[1].default_value = fuerza
    if luz_f is not None:
        lp = k.n('ShaderNodeLightPath')
        vis = k.m('MAXIMUM', lp.outputs['Is Camera Ray'], k.m('MAXIMUM', lp.outputs['Is Glossy Ray'], lp.outputs['Is Transmission Ray']))
        k.pon(bg.inputs[1], k.m('MULTIPLY', fuerza, k.mr(vis, 0, 1, luz_f, 1, 'LINEAR')))
    return (k, c, bg)

def en_az(az, d, z=0):
    return Vector((math.sin(az) * d, math.cos(az) * d, z))

def aire(nombre, verts, caras, cerca, lejos, alto, oro=None, az=0.0, abre=0.35):
    M, k, out = vacio(nombre)
    p = k.n('ShaderNodeNewGeometry').outputs['Position']
    sx = k.n('ShaderNodeSeparateXYZ')
    k.pon(sx.inputs[0], p)
    c = k.mix(k.mr(sx.outputs[2], 0, alto), lejos, cerca)
    if oro:
        a = k.m('SUBTRACT', k.m('ARCTAN2', sx.outputs[0], sx.outputs[1]), az)
        g = k.m('EXPONENT', k.m('MULTIPLY', k.m('MULTIPLY', a, a), -1 / abre ** 2))
        c = k.mix(1.0, c, k.mix(k.m('MULTIPLY', g, k.mr(sx.outputs[2], 0, alto * 1.6, 1, 0.35)), (0, 0, 0), oro), 'ADD')
    e = k.n('ShaderNodeEmission')
    k.pon(e.inputs[0], c)
    k.pon(out.inputs[0], e.outputs[0])
    o = malla(nombre, verts, caras, M)
    o.visible_shadow = False
    o.visible_diffuse = False
    return o

def arboleda(y, x0, x1, h, sem, forma=None, **kw):
    R = random.Random(sem)
    m = int((x1 - x0) / (h * 0.028))
    xs = np.linspace(x0, x1, m)
    z = np.zeros(m)
    x = x0
    while x < x1:
        gr = 0.5 + 0.5 * noise.noise(Vector((x * 0.9 / h * 0.12, sem * 3.3, 0))) * 1.7
        an = h * R.uniform(0.22, 0.62)
        al = h * max(0.1, gr) * R.uniform(0.55, 1.05)
        q = np.clip(1 - ((xs - x) / an) ** 2, 0, 1) ** 0.55 * al
        z = np.maximum(z, q)
        x += an * R.uniform(0.35, 1.15)
    for i in range(m):
        z[i] = max(h * 0.05, z[i]) * (forma(xs[i]) if forma else 1) * (1 + 0.16 * noise.noise(Vector((xs[i] / h * 9, sem, 1))) + 0.12 * noise.noise(Vector((xs[i] / h * 26, sem, 2))) + 0.05 * noise.noise(Vector((xs[i] / h * 60, sem, 3))))
    V = []
    C = []
    for i in range(m):
        V += [(xs[i], y, -1), (xs[i], y, z[i])]
    for i in range(m - 1):
        C.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    return aire('Arboleda', V, C, **kw)

def cerro(y, x0, x1, h, sem, esc, forma=None, m=600, **kw):
    V = []
    C = []
    for i in range(m + 1):
        x = x0 + (x1 - x0) * i / m
        b = 0
        a = 1
        fr = 1 / esc
        for o in range(6):
            b += a * noise.noise(Vector((x * fr + sem * 3.7, sem * 9.1, o * 3.3)))
            a *= 0.45
            fr *= 2.1
        V += [(x, y, -2), (x, y, h * max(0.02, 0.5 + b * 0.62) * (forma(x) if forma else 1))]
    for i in range(m):
        C.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    return aire('Cerro', V, C, **kw)

class Flujo:

    def __init__(s, sem, esc, n=14, vel=0.5):
        r = np.random.default_rng(sem)
        k = r.normal(size=(n, 3))
        k /= np.linalg.norm(k, axis=1)[:, None]
        mod = 2 * np.pi / esc * r.uniform(0.5, 1.7, n)
        q = r.normal(size=(n, 3))
        d = np.cross(k, q)
        d /= np.linalg.norm(d, axis=1)[:, None]
        s.k = k * mod[:, None]
        s.d = d * (1 / np.sqrt(n)) * r.uniform(0.7, 1.3, n)[:, None]
        s.w = r.uniform(-1, 1, n) * vel * 2
        s.f = r.uniform(0, 6.28, n)

    def __call__(s, p, t):
        return np.cos(p @ s.k.T + s.w * t + s.f) @ s.d

def al_cuadro(fn):

    def h(esc, dep=None):
        fn(esc.frame_current)
    bpy.app.handlers.frame_change_pre.append(h)
    fn(bpy.context.scene.frame_current)

def sol(k, c, alt, az=0.0, radio=0.008, fuerza=40.0, color=(1.0, 0.5, 0.14), aura=1.0, rug=None):
    w = bpy.context.scene.world
    bg = w.node_tree.nodes['Background']
    F = bpy.context.scene.frame_end
    tc = k.n('ShaderNodeTexCoord').outputs['Generated']
    v = k.n('ShaderNodeCombineXYZ')
    for f in range(1, F + 1):
        a = alt(f)
        for i, x in enumerate((math.sin(az) * math.cos(a), math.cos(az) * math.cos(a), math.sin(a))):
            v.inputs[i].default_value = x
            v.inputs[i].keyframe_insert('default_value', frame=f)
    d = k.n('ShaderNodeVectorMath', operation='DISTANCE')
    k.pon(d.inputs[0], tc)
    k.pon(d.inputs[1], v.outputs[0])
    r = d.outputs['Value']
    e = k.m('MULTIPLY', k.mr(r, radio * 0.94, radio * 1.05, 1, 0), fuerza)
    for am, es in ((0.55, 0.018), (0.16, 0.06), (0.045, 0.22)):
        e = k.m('ADD', e, k.m('MULTIPLY', k.m('EXPONENT', k.m('MULTIPLY', r, -1 / es)), am * aura))
    q = k.n('ShaderNodeVectorMath', operation='SCALE')
    q.inputs[0].default_value = color
    k.pon(q.inputs['Scale'], e)
    c = k.mix(1.0, c, q.outputs[0], 'ADD')
    k.pon(bg.inputs[0], c)
    return c

def camina(cam, fn):
    prev = None
    for f in range(1, bpy.context.scene.frame_end + 1):
        l, m, le, fo = fn(f)
        l, m = (Vector(l), Vector(m))
        q = (m - l).to_track_quat('-Z', 'Y')
        if prev is not None:
            q.make_compatible(prev)
        prev = q.copy()
        cam.location = l
        cam.rotation_quaternion = q
        cam.data.lens = le
        cam.data.dof.focus_distance = fo
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_quaternion', frame=f)
        cam.data.keyframe_insert('lens', frame=f)
        cam.data.dof.keyframe_insert('focus_distance', frame=f)

def bruma_oro(y, ancho, alto, alfa, sem, color=(0.55, 0.3, 0.13), az=0.0, vel=0.12, x=0, rizo=1.0, k0=(0.38, 0.7), caida=1.6, sombra=(0.12, 0.09, 0.1), pie=0.02):
    M, k, out = vacio('BrumaOro')
    g = k.n('ShaderNodeNewGeometry').outputs['Position']
    sx = k.n('ShaderNodeSeparateXYZ')
    k.pon(sx.inputs[0], g)
    s = max(1.0, y / 12.0)
    co = k.n('ShaderNodeCombineXYZ')
    k.pon(co.inputs[0], k.m('ADD', sx.outputs[0], k.tiempo(vel)))
    co.inputs[1].default_value = sem * 13.7
    k.pon(co.inputs[2], sx.outputs[2])
    d = k.mr(k.ruido(k.mapa(co.outputs[0], (0.42 / s * rizo, 1, 1.3 / s * rizo)).outputs[0], 1, 5, w=k.tiempo(0.05), rug=0.56), *k0)
    z = k.m('DIVIDE', sx.outputs[2], alto)
    d = k.m('MULTIPLY', k.m('MULTIPLY', d, k.m('POWER', k.m('SUBTRACT', 1.0, z, sat=True), caida)), k.mr(sx.outputs[2], -0.01, alto * pie, 0.0, 1))
    a = k.m('SUBTRACT', k.m('ARCTAN2', sx.outputs[0], sx.outputs[1]), az)
    w = k.m('EXPONENT', k.m('MULTIPLY', k.m('MULTIPLY', a, a), -1 / 0.3 ** 2))
    e = k.n('ShaderNodeEmission')
    k.pon(e.inputs[0], k.mix(w, sombra, color))
    tr = k.n('ShaderNodeBsdfTransparent')
    ms = k.n('ShaderNodeMixShader')
    k.pon(ms.inputs[0], k.m('MULTIPLY', d, alfa))
    k.pon(ms.inputs[1], tr.outputs[0])
    k.pon(ms.inputs[2], e.outputs[0])
    k.pon(out.inputs[0], ms.outputs[0])
    o = malla('BrumaOro', [(x - ancho / 2, y, 0), (x + ancho / 2, y, 0), (x + ancho / 2, y, alto), (x - ancho / 2, y, alto)], [(0, 1, 2, 3)], M)
    o.visible_shadow = False
    o.visible_diffuse = False
    return o

def mat_hierba(tono=(0.5, 0.345, 0.15), seca=0.6):
    M = bpy.data.materials.new('Hierba')
    M.use_nodes = True
    k = _N(M.node_tree)
    M.node_tree.nodes.remove(M.node_tree.nodes['Principled BSDF'])
    out = M.node_tree.nodes['Material Output']
    oi = k.n('ShaderNodeObjectInfo').outputs['Random']
    at = k.n('ShaderNodeAttribute', attribute_name='tono')
    sx = k.n('ShaderNodeSeparateColor')
    k.pon(sx.inputs[0], at.outputs['Color'])
    alto, az_, esp = (sx.outputs[0], sx.outputs[1], sx.outputs[2])
    c = k.mix(k.m('MULTIPLY', az_, 0.75), tono, (0.4, 0.36, 0.12))
    c = k.mix(k.m('MULTIPLY', oi, 0.55), c, (0.6, 0.3, 0.1))
    c = k.mix(k.mr(alto, 0, 0.55, 1, 0), c, (0.075, 0.062, 0.026))
    c = k.mix(k.m('MULTIPLY', esp, 0.8), c, (0.74, 0.52, 0.28))
    d = k.n('ShaderNodeBsdfDiffuse')
    k.pon(d.inputs[0], c)
    t = k.n('ShaderNodeBsdfTranslucent')
    k.pon(t.inputs[0], k.mix(1.0, c, (1.25, 1.0, 0.62), 'MULTIPLY'))
    m = k.n('ShaderNodeMixShader')
    m.inputs[0].default_value = 0.62
    k.pon(m.inputs[1], d.outputs[0])
    k.pon(m.inputs[2], t.outputs[0])
    g = k.n('ShaderNodeBsdfGlossy')
    g.inputs['Roughness'].default_value = 0.42
    g.inputs[0].default_value = (1, 0.9, 0.7, 1)
    m2 = k.n('ShaderNodeMixShader')
    m2.inputs[0].default_value = 0.06
    k.pon(m2.inputs[1], m.outputs[0])
    k.pon(m2.inputs[2], g.outputs[0])
    k.pon(out.inputs[0], m2.outputs[0])
    return M

def mata(sem, m, hojas=70, espigas=16, alto=1.05, radio=0.2, ancho=0.0052):
    R = random.Random(sem)
    V = []
    C = []
    T = []

    def cinta(base, dirx, h, cae, an, a, seg=6, esp=0):
        b = len(V)
        lat = Vector((-math.sin(a), math.cos(a), 0))
        g = R.random()
        for i in range(seg + 1):
            t = i / seg
            p = base + Vector((dirx.x * cae * t ** 2.1, dirx.y * cae * t ** 2.1, h * t - cae * 0.42 * t ** 3.2))
            w = an * (1 - t ** 2.4) * (0.55 + 0.45 * min(1, t * 4)) + 0.0003
            V.extend((p - lat * w, p + lat * w))
            T.extend([(t, g, esp)] * 2)
        for i in range(seg):
            C.append((b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2))
        return V[-1]
    for i in range(hojas):
        a = R.uniform(0, 6.283)
        r = radio * R.random() ** 0.7
        q = a + R.uniform(-0.9, 0.9)
        h = alto * R.uniform(0.38, 0.86)
        cinta(Vector((r * math.cos(a), r * math.sin(a), -0.05)), Vector((math.cos(q), math.sin(q))), h, h * R.uniform(0.1, 0.62), ancho * R.uniform(0.7, 1.3), R.uniform(0, 6.283))
    for i in range(espigas):
        a = R.uniform(0, 6.283)
        r = radio * R.random()
        q = a + R.uniform(-0.8, 0.8)
        h = alto * R.uniform(0.88, 1.28)
        ca = h * R.uniform(0.05, 0.26)
        d = Vector((math.cos(q), math.sin(q)))
        B = Vector((r * math.cos(a), r * math.sin(a), -0.05))
        cinta(B, d, h, ca, ancho * 0.34, R.uniform(0, 6.283), 7)
        L = alto * R.uniform(0.13, 0.22)
        for j in range(26):
            t = 1 - j / 26 * L / h
            p = B + Vector((d.x * ca * t ** 2.1, d.y * ca * t ** 2.1, h * t - ca * 0.42 * t ** 3.2))
            w = R.uniform(0, 6.283)
            l = (0.007 + 0.02 * math.sin(math.pi * min(1, (j + 2) / 24))) * R.uniform(0.7, 1.2) * alto
            u = Vector((math.cos(w) * 0.62, math.sin(w) * 0.62, 0.78)) * l
            n = Vector((-math.sin(w), math.cos(w), 0)) * 0.0017 * alto
            b = len(V)
            V.extend((p, p + u * 0.5 + n, p + u, p + u * 0.5 - n))
            T.extend([(1, R.random(), 1)] * 4)
            C.append((b, b + 1, b + 2, b + 3))
    me = bpy.data.meshes.new('Mata')
    me.from_pydata(V, [], C)
    me.update()
    at = me.color_attributes.new('tono', 'FLOAT_COLOR', 'POINT')
    at.data.foreach_set('color', [x for q in T for x in (*q, 1)])
    me.materials.append(m)
    return me

def pradera(puntos, mallas_, sem=1, viento=0.055, dirv=(1, 0.25)):
    R = random.Random(sem)
    obs = []
    col = bpy.data.collections.new('Pradera')
    bpy.context.scene.collection.children.link(col)
    dv = Vector((*dirv, 0)).normalized()
    P = []
    for x, y, z, e in puntos:
        o = bpy.data.objects.new('M', R.choice(mallas_))
        col.objects.link(o)
        rz = R.uniform(0, 6.283)
        o.rotation_mode = 'QUATERNION'
        o.scale = (e * R.uniform(0.85, 1.15),) * 2 + (e * R.uniform(0.8, 1.2),)
        o.location = (x, y, z)
        obs.append(o)
        P.append((x, y, rz, R.uniform(0, 6.28), Euler((R.uniform(-0.08, 0.08), R.uniform(-0.08, 0.08), rz)).to_quaternion()))
    ax = Vector((-dv.y, dv.x, 0))
    from mathutils import Quaternion as Q

    def cuadro(f):
        t = f / 24
        for o, (x, y, rz, fa, q) in zip(obs, P):
            u = x * dv.x + y * dv.y
            w = viento * (0.55 + 0.55 * math.sin(u * 0.42 - t * 1.15) + 0.3 * math.sin(u * 1.3 - t * 2.0 + fa * 0.4) + 0.16 * math.sin(t * 3.1 + fa))
            o.rotation_quaternion = Q(ax, w) @ q
    al_cuadro(cuadro)
    return obs

def perfil_farol(P, giro=-1.15):
    x0 = 0.4 * 3.4
    e = bpy.data.objects.new('Giro', None)
    bpy.context.scene.collection.objects.link(e)
    e.parent = P
    e.location = (x0, 0, 0)
    e.rotation_euler = (0, 0, giro)
    for o in list(P.children):
        if o.name.startswith(('Gancho', 'Pivote')):
            o.parent = e
            o.location = (o.location.x - x0, o.location.y, o.location.z)
    return e

def nucleo_llama(fl, fuerza=36.0, radio=0.0062):
    M, k, out = vacio('Nucleo')
    e = k.n('ShaderNodeEmission')
    e.inputs[0].default_value = (1, 0.4, 0.085, 1)
    e.inputs[1].default_value = fuerza
    k.pon(out.inputs[0], e.outputs[0])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=radio)
    r = bpy.context.object
    r.data.materials.append(M)
    r.parent = fl
    r.location = (0, 0, 0.0135)
    r.scale = (0.75, 0.75, 1.9)
    for a in ('diffuse', 'volume_scatter', 'shadow'):
        setattr(r, 'visible_' + a, False)
    return r

def fondo_bote(P, L=3.4, z=0.05):
    mi = pbr('weathered_brown_planks', '2k', 1.3, 1.0, tinte=(0.62, 0.52, 0.42))
    mf = pbr('weathered_brown_planks', '2k', 0.9, 1.0, tinte=(0.62, 0.52, 0.44))
    W = 0.62
    os_ = mat('Sentina', (0.01, 0.008, 0.006), 0.9)

    def sec(u):
        m = math.sin(math.pi * min(1, 0.3 + u * 0.7)) ** 0.72 if u > 0.29 else 0.8 + 0.2 * math.sin(math.pi * 0.5 * u / 0.29)
        return (max(0.004, W * m), -0.17 + 0.1 * u ** 4 + 0.03 * (1 - u) ** 3, 0.27 + 0.17 * u ** 2.4 + 0.05 * (1 - u) ** 2)

    def an(u, zz):
        w, a, b = sec(u)
        q = max(0, min(1, (zz - a) / (b - a))) ** (1 / 0.85)
        return w * math.sin(math.acos(max(-1, 1 - q))) ** 0.62
    us = [0.004 + 0.92 * i / 40 for i in range(41)]

    def hoja(f0, f1, zz, m, g):
        V = []
        C = []
        for u in us:
            y = an(u, zz) * 0.985
            V += [((u - 0.5) * L, f0 * y, zz), ((u - 0.5) * L, f1 * y, zz)]
        for i in range(40):
            C.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        o = malla('Piso', V, C, m)
        o.parent = P
        if g:
            so = o.modifiers.new('S', 'SOLIDIFY')
            so.thickness = g
            so.offset = 0
            b = o.modifiers.new('B', 'BEVEL')
            b.width = 0.002
            b.segments = 2
    hoja(-1.02, 1.02, z - 0.02, os_, 0)
    for j in range(8):
        hoja(-1 + 2 * j / 8 + 0.01, -1 + 2 * (j + 1) / 8 - 0.01, z, mi, 0.014)
    w, a, b = sec(0)
    pt = []
    for i in range(25):
        q = i / 24 * math.pi / 2
        pt.append((w * math.sin(q) ** 0.62 + 0.01, a + (b - a) * (1 - math.cos(q)) ** 0.85 - (0.012 if i < 20 else 0)))
    V = [(-L / 2 - 0.004, -y, zz) for y, zz in pt[::-1]] + [(-L / 2 - 0.004, y, zz) for y, zz in pt]
    o = malla('Espejo', V, [tuple(range(len(V)))], mf)
    o.parent = P
    so = o.modifiers.new('S', 'SOLIDIFY')
    so.thickness = 0.034
    so.offset = 0
    b = o.modifiers.new('B', 'BEVEL')
    b.width = 0.004
    b.segments = 2

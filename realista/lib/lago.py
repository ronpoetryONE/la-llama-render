from nucleo import *
from halo import halo
HZ = (0.022, 0.046, 0.092)
CEN = (0.0028, 0.0072, 0.021)
BRUMA = (0.021, 0.044, 0.086)
ORO = (1.0, 0.5, 0.17)

class _N:

    def __init__(s, arbol):
        s.N = arbol

    def n(s, t, **k):
        x = s.N.nodes.new(t)
        for a, b in k.items():
            setattr(x, a, b)
        return x

    def pon(s, ent, v):
        if v is None:
            return
        if hasattr(v, 'is_output'):
            s.N.links.new(v, ent)
        else:
            ent.default_value = v

    def m(s, op, a, b=None, c=None, sat=False):
        x = s.n('ShaderNodeMath', operation=op, use_clamp=sat)
        for e, v in zip(x.inputs, (a, b, c)):
            s.pon(e, v)
        return x.outputs[0]

    def mr(s, v, a, b, c=0, d=1, tipo='SMOOTHSTEP'):
        x = s.n('ShaderNodeMapRange', interpolation_type=tipo)
        for e, w in zip(x.inputs, (v, a, b, c, d)):
            s.pon(e, w)
        return x.outputs[0]

    def mix(s, f, a, b, modo='MIX'):
        x = s.n('ShaderNodeMix', data_type='RGBA', blend_type=modo)
        s.pon(x.inputs[0], f)
        for e, v in ((x.inputs[6], a), (x.inputs[7], b)):
            s.pon(e, (*v, 1) if isinstance(v, tuple) and len(v) == 3 else v)
        return x.outputs[2]

    def ruido(s, vec, esc, det=3, w=None, rug=0.5):
        x = s.n('ShaderNodeTexNoise')
        if w is not None:
            x.noise_dimensions = '4D'
            s.pon(x.inputs['W'], w)
        s.pon(x.inputs['Vector'], vec)
        x.inputs['Scale'].default_value = esc
        x.inputs['Detail'].default_value = det
        x.inputs['Roughness'].default_value = rug
        return x.outputs[0]

    def mapa(s, vec, esc=(1, 1, 1), loc=(0, 0, 0)):
        x = s.n('ShaderNodeMapping')
        s.pon(x.inputs[0], vec)
        x.inputs['Scale'].default_value = esc
        x.inputs['Location'].default_value = loc
        return x

    def valor(s, claves):
        x = s.n('ShaderNodeValue')
        o = x.outputs[0]
        if isinstance(claves, (int, float)):
            o.default_value = claves
            return o
        for f in range(1, bpy.context.scene.frame_end + 1):
            k = 0
            while k < len(claves) - 2 and f > claves[k + 1][0]:
                k += 1
            a, b = (claves[k], claves[min(k + 1, len(claves) - 1)])
            o.default_value = mezcla(a[1], b[1], suave((f - a[0]) / max(1, b[0] - a[0])))
            o.keyframe_insert('default_value', frame=f)
        return o

    def tiempo(s, vel):
        x = s.n('ShaderNodeValue')
        o = x.outputs[0]
        F = bpy.context.scene.frame_end
        for f in range(1, F + 1):
            o.default_value = f / 24 * vel
            o.keyframe_insert('default_value', frame=f)
        return o

def vacio(nombre):
    M = bpy.data.materials.new(nombre)
    M.use_nodes = True
    M.cycles.emission_sampling = 'NONE'
    M.node_tree.nodes.remove(M.node_tree.nodes['Principled BSDF'])
    return (M, _N(M.node_tree), M.node_tree.nodes['Material Output'])

def cielo_noche(fuerza=1.0, alba=0.0, estrellas=1.0, az=0.02):
    w = bpy.context.scene.world
    k = _N(w.node_tree)
    bg = w.node_tree.nodes['Background']
    tc = k.n('ShaderNodeTexCoord').outputs['Generated']
    sx = k.n('ShaderNodeSeparateXYZ')
    k.pon(sx.inputs[0], tc)
    z = k.m('ABSOLUTE', sx.outputs[2])
    x = sx.outputs[0]
    c = k.mix(k.mr(z, 0, 0.42), HZ, CEN)
    c = k.mix(k.m('MULTIPLY', k.m('EXPONENT', k.m('MULTIPLY', z, -16.0)), 0.55), c, (0.048, 0.085, 0.14))
    v = k.mapa(tc, (1.5, 1.5, 13)).outputs[0]
    nb = k.mr(k.ruido(v, 1.7, 6, rug=0.58), 0.44, 0.74)
    nb = k.m('MULTIPLY', nb, k.mr(z, 0.02, 0.16))
    c = k.mix(k.m('MULTIPLY', nb, 0.55), c, (0.02, 0.04, 0.078))
    a = k.valor(alba) if not isinstance(alba, (int, float)) or alba else None
    if a is not None:
        dx = k.m('SUBTRACT', x, az)
        g = k.m('EXPONENT', k.m('MULTIPLY', k.m('MULTIPLY', dx, dx), -5.0))
        nb2 = k.mr(nb, 0, 1, 1, 0.45)
        for col, alt, f in (((0.42, 0.2, 0.17), -9.0, 0.3), ((1.0, 0.42, 0.11), -26.0, 1.35), ((1.0, 0.6, 0.22), -75.0, 2.6)):
            e = k.m('MULTIPLY', k.m('MULTIPLY', k.m('MULTIPLY', k.m('EXPONENT', k.m('MULTIPLY', z, alt)), g), k.m('MULTIPLY', a, f)), nb2)
            q = k.n('ShaderNodeVectorMath', operation='SCALE')
            q.inputs[0].default_value = col
            k.pon(q.inputs['Scale'], e)
            c = k.mix(1.0, c, q.outputs[0], 'ADD')
    if estrellas:
        vo = k.n('ShaderNodeTexVoronoi')
        k.pon(vo.inputs['Vector'], tc)
        vo.inputs['Scale'].default_value = 62
        se = k.n('ShaderNodeSeparateColor')
        k.pon(se.inputs[0], vo.outputs['Color'])
        e = k.m('MULTIPLY', k.mr(vo.outputs['Distance'], 0.022, 0.058, 1, 0), k.m('POWER', se.outputs[0], 7.0))
        e = k.m('MULTIPLY', k.m('MULTIPLY', e, k.mr(z, 0.1, 0.3)), k.m('SUBTRACT', 1.0, nb))
        e = k.m('MULTIPLY', e, 1.6 * estrellas)
        c = k.mix(1.0, c, k.mix(e, (0, 0, 0), (0.8, 0.9, 1.0)), 'ADD')
    k.pon(bg.inputs[0], c)
    bg.inputs[1].default_value = fuerza
    return a

def _capa(nombre, verts, caras, osc, base, h, a=None, calido=0.0):
    M, k, out = vacio(nombre)
    p = k.n('ShaderNodeNewGeometry').outputs['Position']
    sx = k.n('ShaderNodeSeparateXYZ')
    k.pon(sx.inputs[0], p)
    n = k.ruido(k.mapa(p, (0.02, 0.02, 0.05)).outputs[0], 1, 4)
    alt = k.m('ADD', sx.outputs[2], k.m('MULTIPLY', k.m('SUBTRACT', n, 0.5), h * 0.9))
    c = k.mix(k.mr(alt, 0, h), base, osc)
    if a is not None and calido:
        g = k.m('MULTIPLY', k.mr(alt, 0, h * 1.3, 1, 0.25), k.m('MULTIPLY', k.valor(a), calido))
        c = k.mix(1.0, c, k.mix(g, (0, 0, 0), (0.9, 0.42, 0.16)), 'ADD')
    e = k.n('ShaderNodeEmission')
    k.pon(e.inputs[0], c)
    k.pon(out.inputs[0], e.outputs[0])
    o = malla(nombre, verts, caras, M)
    o.visible_shadow = False
    o.visible_diffuse = False
    return o

def cerros(alba=None):

    def cresta(y, x0, x1, h, sem, esc, m=700, forma=None):
        V = []
        C = []
        for i in range(m + 1):
            t = i / m
            x = x0 + (x1 - x0) * t
            b = 0
            amp = 1
            fr = 1 / esc
            for o in range(8):
                b += amp * (1 - abs(noise.noise(Vector((x * fr + sem * 3.7, sem * 9.1, o * 3.3)))) * 2)
                amp *= 0.46
                fr *= 2.13
            z = h * max(0, b * 0.55 + 0.05) * (forma(x) if forma else 1)
            V += [(x, y, -2), (x, y, z)]
        for i in range(m):
            C.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        return (V, C)
    g = lambda c, s: lambda x: 0.3 + 0.95 * math.exp(-((x - c) / s) ** 2)
    g2 = lambda c, s: lambda x: 0.22 + 1.05 * math.exp(-((x - c) / s) ** 2) + 0.55 * math.exp(-((x + 430) / 170) ** 2)
    _capa('Lejos', *cresta(1500, -1300, 1300, 250, 2.3, 420, forma=g2(230, 300)), (0.0085, 0.02, 0.045), (0.024, 0.051, 0.102), 130, alba, 0.05)
    _capa('Medio', *cresta(800, -760, 760, 88, 5.1, 260, forma=g(-330, 240)), (0.006, 0.0145, 0.033), (0.021, 0.045, 0.09), 60, alba, 0.035)
    R = random.Random(11)
    V = []
    C = []

    def abeto(x, y, z, h):
        b = len(V)
        an = h * R.uniform(0.15, 0.21)
        m = R.randint(9, 14)
        iz = []
        de = []
        for i in range(m):
            t = i / m
            r = an * (1 - t) ** 0.85 * R.uniform(0.8, 1.15) + 0.03
            z0 = z + h * (0.1 + 0.9 * t)
            iz += [(x - r, y, z0 - h * 0.022), (x - r * 0.36, y, z0 + h * 0.03)]
            de += [(x + r * R.uniform(0.85, 1.1), y, z0 - h * 0.022), (x + r * 0.36, y, z0 + h * 0.03)]
        V.extend(iz)
        V.extend(de)
        V.append((x, y, z + h * 1.03))
        V.append((x, y, z - 1))
        q = len(iz)
        for i in range(q - 1):
            C.append((b + i, b + q + i, b + q + i + 1, b + i + 1))
        C.append((b + q - 1, b + 2 * q - 1, b + 2 * q))
        C.append((b, b + 2 * q + 1, b + q))
    for lado in (-1, 1):
        for i in range(210):
            t = R.random() ** 1.25
            x = lado * (150 * (1 - t) + (12 if lado < 0 else 46) * t) * 1.0 + R.uniform(-4, 4)
            y = 205 + R.uniform(-14, 14) + t * 42
            abeto(x, y, -0.3 + R.uniform(0, 2.2) * (1 - t), R.uniform(7, 15) * (1.08 - 0.62 * t))
    _capa('Abetos', V, C, (0.0032, 0.008, 0.019), (0.0165, 0.036, 0.073), 13, alba, 0.02)
    V, C = cresta(235, -190, 190, 4.6, 8.7, 40, 300, lambda x: min(1, abs(x + 18) / 70))
    _capa('Orilla', V, C, (0.0034, 0.0085, 0.02), (0.0155, 0.034, 0.069), 7, alba, 0.03)

def carta_niebla(y, ancho, alto, alfa, sem, llama_obj=None, calor=0, radio=1.2, color=BRUMA, vel=0.12, x=0, rizo=1.0, k0=(0.4, 0.68), brillo=None, pie=0):
    M, k, out = vacio('Bruma')
    g = k.n('ShaderNodeNewGeometry').outputs['Position']
    sx = k.n('ShaderNodeSeparateXYZ')
    k.pon(sx.inputs[0], g)
    s = max(1.0, y / 12.0)
    t = k.tiempo(vel)
    co = k.n('ShaderNodeCombineXYZ')
    k.pon(co.inputs[0], k.m('ADD', sx.outputs[0], t))
    co.inputs[1].default_value = sem * 13.7
    k.pon(co.inputs[2], sx.outputs[2])
    n = k.ruido(k.mapa(co.outputs[0], (0.42 / s * rizo, 1, 1.25 / s * rizo)).outputs[0], 1, 5, w=k.tiempo(0.045), rug=0.56)
    d = k.mr(n, *k0)
    z = k.m('DIVIDE', sx.outputs[2], alto)
    d = k.m('MULTIPLY', d, k.m('POWER', k.m('SUBTRACT', 1.0, z, sat=True), 1.7))
    d = k.m('MULTIPLY', d, k.mr(sx.outputs[2], -0.02, pie or alto * 0.1, 0 if pie else 0.35, 1))
    tr = k.n('ShaderNodeBsdfTransparent')
    e = k.n('ShaderNodeEmission')
    k.pon(e.inputs[0], (*color, 1))
    ms = k.n('ShaderNodeMixShader')
    k.pon(ms.inputs[0], k.m('MULTIPLY', d, alfa))
    k.pon(ms.inputs[1], tr.outputs[0])
    k.pon(ms.inputs[2], e.outputs[0])
    sal = ms.outputs[0]
    if calor:
        tc = k.n('ShaderNodeTexCoord', object=llama_obj)
        l = k.n('ShaderNodeVectorMath', operation='LENGTH')
        k.pon(l.inputs[0], tc.outputs['Object'])
        r = l.outputs['Value']
        f = k.m('MULTIPLY', k.m('DIVIDE', calor, k.m('ADD', r, 0.07)), k.m('EXPONENT', k.m('MULTIPLY', r, -1 / radio)))
        f = k.m('MULTIPLY', f, k.m('ADD', 0.35, k.m('MULTIPLY', d, 1.5)))
        if brillo is not None:
            f = k.m('MULTIPLY', f, k.valor(brillo))
        w = k.n('ShaderNodeEmission')
        w.inputs[0].default_value = (1.0, 0.37, 0.055, 1)
        k.pon(w.inputs[1], f)
        ad = k.n('ShaderNodeAddShader')
        k.pon(ad.inputs[0], sal)
        k.pon(ad.inputs[1], w.outputs[0])
        sal = ad.outputs[0]
    k.pon(out.inputs[0], sal)
    o = malla('Bruma', [(x - ancho / 2, y, 0), (x + ancho / 2, y, 0), (x + ancho / 2, y, alto), (x - ancho / 2, y, alto)], [(0, 1, 2, 3)], M)
    o.visible_shadow = False
    o.visible_diffuse = False
    return o

def juncos(centro, n=26, radio=0.3, alto=(0.5, 1.1), sem=1, m=None):
    R = random.Random(sem)
    m = m or mat('Junco', (0.018, 0.02, 0.014), 0.8)
    pad = bpy.data.objects.new('Juncos', None)
    bpy.context.scene.collection.objects.link(pad)
    for i in range(n):
        cv = bpy.data.curves.new('J', 'CURVE')
        cv.dimensions = '3D'
        cv.bevel_depth = 0.0032
        cv.bevel_resolution = 1
        cv.materials.append(m)
        sp = cv.splines.new('POLY')
        sp.points.add(11)
        h = R.uniform(*alto)
        a = R.uniform(0, 6.28)
        r = radio * R.random() ** 0.6
        cu = R.uniform(0.05, 0.34) * h
        b = a + R.uniform(-1, 1)
        for j, p in enumerate(sp.points):
            t = j / 11
            p.co = (r * math.cos(a) + cu * t ** 2.3 * math.cos(b), r * math.sin(a) + cu * t ** 2.3 * math.sin(b), -0.05 + h * t - cu * 0.35 * t ** 4, 1)
            p.radius = (1 - t) ** 0.6 + 0.08
            if i % 4 == 0 and 0.76 < t < 0.93:
                p.radius = 2.6
        o = bpy.data.objects.new('J', cv)
        bpy.context.scene.collection.objects.link(o)
        o.parent = pad
    pad.location = centro
    F = bpy.context.scene.frame_end
    for f in range(1, F + 1, 3):
        pad.rotation_euler = (0.014 * math.sin(f * 0.03 + sem), 0.02 * math.sin(f * 0.024 + sem * 2), 0)
        pad.keyframe_insert('rotation_euler', frame=f)
    return pad

def l_en(l, f):
    c = l.data.animation_data.action.layers[0].strips[0].channelbags[0].fcurves[0]
    return c.evaluate(f)

def escena(s, n, energia=60, encendida=None, viento=None, alba=0.0, estrellas=1.0, onda=0.01, rumbo=-0.62, pos=(0, 9, 0), mece=1.0, calor=1.0, niebla_f=1.0, ondas_bote=True, semilla=0, fuerza=1.0, vel=0.3):
    cielo_noche(fuerza, alba, estrellas)
    s.cycles.adaptive_threshold = 0.05
    s.cycles.adaptive_min_samples = 12
    al = alba if not isinstance(alba, (int, float)) or alba else None
    P, F, fl, l = bote(pos, rumbo=rumbo, energia=energia, encendida=encendida, viento=viento, mece=mece, semilla=semilla)
    cerros(al)
    agua(5000, onda=onda, escala=0.7, vel=vel, estela=P if ondas_bote else None)
    if calor:
        lado = -1 if math.cos(rumbo) > 0 else 1
        for q, e, r in (((1.95, lado * 0.95, 0.62), 1.0, 0.3), ((1.02, 0, 0.74), 0.3, 0.1)):
            a = luz('POINT', (0, 0, 0), 1, tam=r, color=(1, 0.4, 0.11))
            a.parent = P
            a.location = q
            a.visible_glossy = False
            a.visible_camera = False
            for f in range(1, n + 1):
                a.data.energy = l_en(l, f) * e * calor
                a.data.keyframe_insert('energy', frame=f)
    if calor:
        M, k, out = vacio('Reflejo')
        e = k.n('ShaderNodeEmission')
        e.inputs[0].default_value = (1, 0.36, 0.08, 1)
        k.pon(e.inputs[1], k.m('MULTIPLY', 26.0 * calor, k.valor(encendida or 1.0)))
        k.pon(out.inputs[0], e.outputs[0])
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.03)
        r = bpy.context.object
        r.data.materials.append(M)
        r.parent = fl
        r.location = (0, 0, 0.014)
        r.scale = (0.6, 0.6, 1.3)
        for a in ('camera', 'diffuse', 'transmission', 'volume_scatter', 'shadow'):
            setattr(r, 'visible_' + a, False)
        M, k, out = vacio('Nucleo')
        e = k.n('ShaderNodeEmission')
        e.inputs[0].default_value = (1, 0.4, 0.085, 1)
        k.pon(e.inputs[1], k.m('MULTIPLY', 36.0 * calor, k.valor(encendida or 1.0)))
        k.pon(out.inputs[0], e.outputs[0])
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.0062)
        r = bpy.context.object
        r.data.materials.append(M)
        r.parent = fl
        r.location = (0, 0, 0.0135)
        r.scale = (0.75, 0.75, 1.9)
        for a in ('diffuse', 'glossy', 'volume_scatter', 'shadow'):
            setattr(r, 'visible_' + a, False)
        halo(0.45, 0.5, 0.9)
    s.cycles.transparent_max_bounces = 32
    s.cycles.max_bounces = 8
    x = P.matrix_world.translation.x
    R = random.Random(5)
    for y, h, a in ((150, 17, 0.62), (105, 11, 0.5), (70, 7.5, 0.42), (46, 5.2, 0.38), (31, 3.4, 0.36), (21.5, 2.4, 0.34), (16, 1.7, 0.32), (12.6, 1.25, 0.3)):
        carta_niebla(y, y * 2.6 + 20, h, a * niebla_f, y * 0.37, vel=0.1 + R.random() * 0.1)
    lx = pos[0] + 1.715 * math.cos(rumbo)
    ly = pos[1] + 1.715 * math.sin(rumbo)
    carta_niebla(ly + 0.1, 9, 1.75, 0.16 * niebla_f, 3.3, fl, 0.15 * calor, 0.42, vel=0.09, x=lx, rizo=1.5, brillo=encendida)
    carta_niebla(ly + 0.8, 9, 1.5, 0.16 * niebla_f, 7.9, fl, 0.075 * calor, 0.6, vel=0.12, x=lx, rizo=1.3, brillo=encendida)
    carta_niebla(ly - 0.6, 9, 0.75, 0.13 * niebla_f, 1.9, fl, 0.025 * calor, 0.8, vel=0.14, x=lx, rizo=1.8, brillo=encendida)
    return (P, F, fl, l)

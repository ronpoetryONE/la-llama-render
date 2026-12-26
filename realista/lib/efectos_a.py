from nucleo import *
from lago import _N, vacio
from halo import halo
import numpy as np

def cada_cuadro(fn):

    def h(esc, dep=None):
        fn(esc.frame_current)
    bpy.app.handlers.frame_change_pre.append(h)
    return h

def humo(origen, f0, densidad=1.0, sube=0.12, viento=(0.02, 0), ancho=0.0016, amax=5.0, color=(0.45, 0.62, 0.95), amp=1.0, semilla=0, cierre=None, laminar=0.55, filas=260, cols=16, hojas=2, guia=0.0, velo=0.1, filo=3.2):
    og = origen if callable(origen) else lambda f: origen
    N = filas * cols
    C = [(r * cols + c, r * cols + c + 1, (r + 1) * cols + c + 1, (r + 1) * cols + c) for r in range(filas - 1) for c in range(cols - 1)]
    obs = []
    M, k, out = vacio('Humo')
    lw = k.n('ShaderNodeLayerWeight')
    lw.inputs[0].default_value = 0.5
    at = k.n('ShaderNodeAttribute', attribute_name='dens')
    fa = k.m('ADD', velo, k.m('MULTIPLY', k.m('POWER', lw.outputs['Facing'], filo), 1.9))
    e = k.n('ShaderNodeEmission')
    e.inputs[0].default_value = (*color, 1)
    k.pon(e.inputs[1], k.m('MULTIPLY', fa, at.outputs['Fac']))
    tr = k.n('ShaderNodeBsdfTransparent')
    ad = k.n('ShaderNodeAddShader')
    k.pon(ad.inputs[0], e.outputs[0])
    k.pon(ad.inputs[1], tr.outputs[0])
    k.pon(out.inputs[0], ad.outputs[0])
    for h in range(hojas):
        o = malla('Humo', [(0, 0, 0)] * N, C, M, True)
        o.data.attributes.new('dens', 'FLOAT', 'POINT')
        o.visible_shadow = False
        o.visible_diffuse = False
        obs.append(o)

    def cur(cl, f):
        if not cl:
            return 1.0
        k2 = 0
        while k2 < len(cl) - 2 and f > cl[k2 + 1][0]:
            k2 += 1
        p, q = (cl[k2], cl[min(k2 + 1, len(cl) - 1)])
        return mezcla(p[1], q[1], suave((f - p[0]) / max(1, q[0] - p[0])))

    def pon(f):
        t = f / 24
        vivo = max(0, (f - f0) / 24)
        for h, o in enumerate(obs):
            co = np.zeros((N, 3), 'f')
            de = np.zeros(N, 'f')
            for r in range(filas):
                a = min(amax * (r / (filas - 1)) ** 1.35, vivo)
                ta = t - a
                z = sube * (a + 0.1 * a * a)
                g = max(0, a - laminar * (0.8 + 0.2 * noise.noise(Vector((ta * 0.9, semilla, h)))))
                T = amp * (1 - math.exp(-g * 1.1))
                ox, oy, oz = og(ta * 24)
                w = ancho * (1 + 5.5 * a ** 1.1)
                base = noise.noise_vector(Vector((z * 7 - t * 0.1, ta * 0.75, semilla * 5.3 + h * 0.8))) * 0.026 * T + noise.noise_vector(Vector((z * 19, ta * 1.7, semilla * 5.3 + 9))) * 0.01 * T
                dd = cur(cierre, ta * 24) * densidad * math.exp(-a * 0.55) * (1 if a < vivo or vivo == 0 else 0) * min(1, a * 9 + 0.25) * min(1, max(0, vivo - a) * 7 + (1 if vivo > amax else 0))
                for c in range(cols):
                    u = c / (cols - 1) * 2 - 1
                    d = noise.noise_vector(Vector((z * 11 - t * 0.05, ta * 1.1 + u * 0.55, semilla * 3.1 + u * 0.8 + h * 4))) * 0.022 * T
                    i = r * cols + c
                    co[i] = (ox + u * w + base.x + d.x + viento[0] * max(0, a - guia) ** 1.35, oy + u * w * 0.35 + base.y + d.y + viento[1] * max(0, a - guia) ** 1.35, oz + z + d.z * 0.5)
                    de[i] = dd * (1 - abs(u) ** 4) * (0.22 + 2.1 * max(0, noise.noise(Vector((u * 3.4 + h * 7, ta * 2.6, semilla * 2.2)))) + 1.1 * max(0, noise.noise(Vector((u * 9 + h * 3, ta * 5.0, semilla + 4)))))
            o.data.vertices.foreach_set('co', co.ravel())
            o.data.attributes['dens'].data.foreach_set('value', de)
            o.data.update()
    cada_cuadro(pon)
    return obs

def haz(p0, p1, r0, r1, color=(1, 1, 1), fuerza=0.1, grano=0.5, vel=0.05, exp=2.2, caida=1.0):
    a, b = (Vector(p0), Vector(p1))
    L = (b - a).length
    m = 48
    V = []
    C = []
    for i in range(m):
        t = 2 * math.pi * i / m
        V += [(r0 * math.cos(t), r0 * math.sin(t), 0), (r1 * math.cos(t), r1 * math.sin(t), L)]
    for i in range(m):
        j = (i + 1) % m
        C.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    M, k, out = vacio('Haz')
    lw = k.n('ShaderNodeLayerWeight')
    lw.inputs[0].default_value = 0.5
    fr = k.m('POWER', k.m('SUBTRACT', 1.0, lw.outputs['Facing'], sat=True), exp)
    tc = k.n('ShaderNodeTexCoord').outputs['Object']
    sx = k.n('ShaderNodeSeparateXYZ')
    k.pon(sx.inputs[0], tc)
    z = k.m('DIVIDE', sx.outputs[2], L)
    g = k.n('ShaderNodeNewGeometry')
    mp = k.mapa(g.outputs['Position'], (1.6 / max(r1, 0.1),) * 3)
    n = k.ruido(mp.outputs[0], 1, 4, w=k.tiempo(vel))
    f = k.m('MULTIPLY', fr, k.mr(n, 0.25, 0.75, 1 - grano, 1 + grano))
    f = k.m('MULTIPLY', f, k.m('MULTIPLY', k.mr(z, 0, 0.06), k.m('POWER', k.m('SUBTRACT', 1.0, k.m('MULTIPLY', z, caida * 0.9)), 1.4)))
    e = k.n('ShaderNodeEmission')
    e.inputs[0].default_value = (*color, 1)
    k.pon(e.inputs[1], k.m('MULTIPLY', f, fuerza * 0.5))
    tr = k.n('ShaderNodeBsdfTransparent')
    ad = k.n('ShaderNodeAddShader')
    k.pon(ad.inputs[0], e.outputs[0])
    k.pon(ad.inputs[1], tr.outputs[0])
    k.pon(out.inputs[0], ad.outputs[0])
    o = malla('Haz', V, C, M, True)
    o.location = a
    o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    o.visible_shadow = False
    o.visible_diffuse = False
    return o

def torno(perfil, m=None, pasos=64, loc=(0, 0, 0)):
    V = [(r * math.cos(2 * math.pi * i / pasos), r * math.sin(2 * math.pi * i / pasos), z) for r, z in perfil for i in range(pasos)]
    C = [(a * pasos + i, a * pasos + (i + 1) % pasos, (a + 1) * pasos + (i + 1) % pasos, (a + 1) * pasos + i) for a in range(len(perfil) - 1) for i in range(pasos)]
    o = malla('Torno', V, C, m, True)
    o.location = loc
    return o

def laton(rug=0.24, oscuro=0.35):
    M = mat('Laton', (0.62, 0.4, 0.15), rug, 1)
    k = _N(M.node_tree)
    b = M.node_tree.nodes['Principled BSDF']
    tc = k.n('ShaderNodeTexCoord').outputs['Object']
    a = k.mr(k.ruido(tc, 38, 6, rug=0.62), 0.42, 0.68)
    k.pon(b.inputs['Base Color'], k.mix(a, (0.66, 0.43, 0.17), (0.66 * oscuro, 0.4 * oscuro, 0.16 * oscuro)))
    r = k.ruido(k.mapa(tc, (1, 1, 9)).outputs[0], 160, 3)
    k.pon(b.inputs['Roughness'], k.m('ADD', k.m('MULTIPLY', a, 0.28), k.mr(r, 0.3, 0.7, rug * 0.6, rug * 1.4)))
    bu = k.n('ShaderNodeBump')
    bu.inputs['Strength'].default_value = 0.12
    bu.inputs['Distance'].default_value = 0.0004
    k.pon(bu.inputs['Height'], r)
    k.pon(b.inputs['Normal'], bu.outputs[0])
    return M

def lupa(radio=0.05, curva=0.135, ior=1.52):
    P = bpy.data.objects.new('Lupa', None)
    bpy.context.scene.collection.objects.link(P)
    L = laton()
    R = curva
    c = math.sqrt(R * R - radio * radio)
    bo = 0.001
    m = 26
    pas = 96
    f = [(radio * math.sin(math.pi / 2 * i / m), 0) for i in range(m + 1)]
    f1 = [(r, math.sqrt(R * R - r * r) - c + bo) for r, _ in f]
    perfil = [(max(r, 1e-06), -z) for r, z in f1] + [(r, z) for r, z in f1[::-1]]
    v = torno([(max(r, 1e-06), z) for r, z in perfil], mat('Cristal', (1, 1, 1), 0, trans=1, ior=ior), pas)
    v.rotation_euler = (math.pi / 2, 0, 0)
    v.parent = P
    v.visible_shadow = False
    q = [(-0.0052, 0.0), (-0.0052, 0.0042), (-0.004, 0.006), (-0.0012, 0.0066), (0.0012, 0.0066), (0.004, 0.006), (0.0052, 0.0042), (0.0052, 0), (0.0034, -0.0014), (-0.0034, -0.0014), (-0.0052, 0.0)]
    a = torno([(radio + y, x) for x, y in q], L, 128)
    a.rotation_euler = (math.pi / 2, 0, 0)
    a.parent = P
    h = radio + 0.0055
    fe = torno([(0.0001, h), (0.0062, h), (0.0066, h + 0.003), (0.0048, h + 0.005), (0.0048, h + 0.012), (0.006, h + 0.014), (0.006, h + 0.017), (0.0044, h + 0.019)], L, 48)
    fe.parent = P
    ma = torno([(0.0045, h + 0.018), (0.0068, h + 0.026), (0.0078, h + 0.045), (0.007, h + 0.085), (0.005, h + 0.105), (0.0052, h + 0.11), (0.0001, h + 0.112)], mat('Ebano', (0.035, 0.018, 0.012), 0.28, capa=0.5), 48)
    ma.parent = P
    z = h + 0.118
    for i in range(60):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.0042, minor_radius=0.0009, major_segments=20, minor_segments=8)
        e = bpy.context.object
        e.data.materials.append(L)
        e.data.shade_smooth()
        e.scale = (1, 1.45, 1)
        e.rotation_euler = (math.pi / 2, 0, i % 2 * math.pi / 2 + 0.1 * math.sin(i))
        e.location = (0, 0, z + i * 0.0098)
        e.parent = P
    return P

def flor(R0=0.055, m=None, semilla=2):
    P = bpy.data.objects.new('Flor', None)
    bpy.context.scene.collection.objects.link(P)
    R = random.Random(semilla)
    M = mat('Petalo', (0.62, 0.62, 0.61), 0.42, sss=0.55, radio=(1, 0.75, 0.6), sesc=0.004)
    k = _N(M.node_tree)
    b = M.node_tree.nodes['Principled BSDF']
    uv = k.n('ShaderNodeAttribute', attribute_name='uvp')
    sx = k.n('ShaderNodeSeparateXYZ')
    k.pon(sx.inputs[0], uv.outputs['Vector'])
    ve = k.m('SINE', k.m('MULTIPLY', k.m('DIVIDE', sx.outputs[0], k.m('ADD', 0.35, sx.outputs[1])), 34.0))
    ru = k.ruido(k.mapa(uv.outputs['Vector'], (14, 3, 1)).outputs[0], 2, 5)
    al = k.m('ADD', k.m('MULTIPLY', ve, 0.35), ru)
    k.pon(b.inputs['Base Color'], k.mix(k.mr(sx.outputs[1], 0, 0.42), (0.42, 0.46, 0.22), k.mix(k.mr(al, 0.2, 1.1), (0.5, 0.49, 0.48), (0.68, 0.68, 0.67))))
    bu = k.n('ShaderNodeBump')
    bu.inputs['Strength'].default_value = 0.5
    bu.inputs['Distance'].default_value = 0.0006
    k.pon(bu.inputs['Height'], al)
    k.pon(b.inputs['Normal'], bu.outputs[0])
    nu, nv = (22, 26)
    for vu, (np_, el, la) in enumerate(((7, 0.22, 1.0), (6, 0.52, 0.93), (5, 0.86, 0.74))):
        for i in range(np_):
            az = 2 * math.pi * (i + R.uniform(-0.16, 0.16) + vu * 0.5) / np_
            L = R0 * la * R.uniform(0.92, 1.08)
            W = L * R.uniform(0.4, 0.47)
            e0 = el + R.uniform(-0.13, 0.13)
            cu = R.uniform(0.25, 0.75) - vu * 0.22
            se = R.random() * 99
            V = []
            U = []
            C = []
            for j in range(nv):
                t = j / (nv - 1)
                w = W * math.sin(math.pi * min(1, t * 0.8 + 0.1)) ** 0.75 * (1 - 0.0 * t) * (math.sqrt(max(0, 1 - ((t - 0.72) / 0.28) ** 2)) if t > 0.72 else 1) + 0.0008
                an = e0 - cu * t * t
                for i2 in range(nu):
                    u = i2 / (nu - 1) * 2 - 1
                    rr = L * t
                    cop = 0.32 * u * u * W * (1 - 0.3 * t)
                    on = noise.noise(Vector((u * 1.6 + se, t * 2.6, vu))) * 0.1 * L * t + noise.noise(Vector((u * 5 + se, t * 6, vu + 4))) * 0.026 * L * t * abs(u)
                    x = rr * math.cos(an) - (cop + on) * math.sin(an)
                    z = rr * math.sin(an) + (cop + on) * math.cos(an)
                    y = u * w
                    V.append((x * math.cos(az) - y * math.sin(az), x * math.sin(az) + y * math.cos(az), z + 0.0012 * vu))
                    U.append((u, t, se))
            for j in range(nv - 1):
                for i2 in range(nu - 1):
                    a = j * nu + i2
                    C.append((a, a + 1, a + nu + 1, a + nu))
            o = malla('Petalo', V, C, M, True)
            at = o.data.attributes.new('uvp', 'FLOAT_VECTOR', 'POINT')
            at.data.foreach_set('vector', [c for q in U for c in q])
            so = o.modifiers.new('S', 'SOLIDIFY')
            so.thickness = 0.00035
            su = o.modifiers.new('D', 'SUBSURF')
            su.levels = su.render_levels = 1
            o.parent = P
    an = mat('Antera', (0.34, 0.22, 0.06), 0.7)
    fi = mat('Filamento', (0.45, 0.5, 0.3), 0.5, sss=0.3, sesc=0.001)
    gi = mat('Pistilo', (0.16, 0.22, 0.06), 0.5)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=R0 * 0.12, location=(0, 0, R0 * 0.12))
    g = bpy.context.object
    g.data.materials.append(gi)
    g.data.shade_smooth()
    g.scale = (1, 1, 1.2)
    g.parent = P
    for i in range(110):
        a = R.uniform(0, 6.283)
        q = R.uniform(0.35, 1.05)
        l = R0 * R.uniform(0.22, 0.36)
        d = Vector((math.cos(a) * math.sin(q), math.sin(a) * math.sin(q), math.cos(q)))
        cv = bpy.data.curves.new('F', 'CURVE')
        cv.dimensions = '3D'
        cv.bevel_depth = 0.00022
        cv.materials.append(fi)
        sp = cv.splines.new('POLY')
        sp.points.add(3)
        for j, p in enumerate(sp.points):
            t = j / 3
            p.co = (*d * (R0 * 0.05 + l * t) + Vector((0, 0, 0.004 * t * (1 - t))), 1)
        o = bpy.data.objects.new('F', cv)
        bpy.context.scene.collection.objects.link(o)
        o.parent = P
        e = bpy.data.objects.new('A', _esf())
        bpy.context.scene.collection.objects.link(e)
        e.parent = P
        e.location = d * (R0 * 0.05 + l)
        e.scale = (0.0008, 0.0008, 0.0016)
        e.rotation_euler = (R.random() * 3, R.random() * 3, 0)
        if not e.data.materials:
            e.data.materials.append(an)
    return P

def _esf(sub=3, cache={}):
    k = (sub, id(bpy.context.scene))
    if k not in cache:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1)
        o = bpy.context.object
        o.data.shade_smooth()
        cache[k] = o.data
        bpy.data.objects.remove(o)
    return cache[k]

def grano_mat():
    M = mat('Arilo', (0.8, 0.03, 0.05), 0.07, trans=0.82, ior=1.36, sss=0.0, capa=0.5)
    k = _N(M.node_tree)
    b = M.node_tree.nodes['Principled BSDF']
    g = k.n('ShaderNodeObjectInfo')
    no = k.ruido(k.n('ShaderNodeTexCoord').outputs['Object'], 210, 3)
    k.pon(b.inputs['Base Color'], k.mix(k.mr(no, 0.35, 0.7, 0, 0.55), k.mix(g.outputs['Random'], (0.8, 0.035, 0.055), (1.0, 0.2, 0.215)), (1.0, 0.34, 0.3)))
    return M

def granada_abierta(R0=0.046, semilla=4, esc=1.0):
    P = bpy.data.objects.new('Granada', None)
    bpy.context.scene.collection.objects.link(P)
    R = random.Random(semilla)
    arM = grano_mat()
    seM = mat('Pepita', (0.75, 0.55, 0.42), 0.5)
    cre = mat('Membrana', (0.72, 0.52, 0.3), 0.55, sss=0.5, radio=(1, 0.6, 0.3), sesc=0.003)
    kk = _N(cre.node_tree)
    bb = cre.node_tree.nodes['Principled BSDF']
    tc = kk.n('ShaderNodeTexCoord').outputs['Object']
    nn = kk.ruido(tc, 160, 5)
    kk.pon(bb.inputs['Base Color'], kk.mix(kk.mr(nn, 0.35, 0.7), (0.74, 0.55, 0.32), (0.58, 0.25, 0.14)))
    bu = kk.n('ShaderNodeBump')
    bu.inputs['Strength'].default_value = 0.6
    bu.inputs['Distance'].default_value = 0.0008
    kk.pon(bu.inputs['Height'], nn)
    kk.pon(bb.inputs['Normal'], bu.outputs[0])
    pi = mat('Corteza', (0.36, 0.035, 0.03), 0.38, capa=0.25)
    kp = _N(pi.node_tree)
    bp = pi.node_tree.nodes['Principled BSDF']
    t2 = kp.n('ShaderNodeTexCoord').outputs['Object']
    n2 = kp.ruido(t2, 60, 7, rug=0.65)
    kp.pon(bp.inputs['Base Color'], kp.mix(kp.mr(n2, 0.42, 0.68), (0.33, 0.022, 0.022), (0.5, 0.2, 0.07)))

    def irr(a):
        return 1 + 0.035 * noise.noise(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, semilla))) + 0.02 * math.cos(a * 6)
    pas = 128
    ani = 14

    def cuenco(rr, ff, m_, vuelta):
        V = []
        C = []
        for j in range(ani + 1):
            q = math.pi / 2 * j / ani
            for i in range(pas):
                a = 2 * math.pi * i / pas
                r = rr * irr(a) * math.cos(q)
                V.append((r * math.cos(a), r * math.sin(a), -rr * 0.96 * math.sin(q) + (0.0012 * noise.noise(Vector((math.cos(a) * 5, math.sin(a) * 5, ff))) if j == 0 else 0)))
        for j in range(ani):
            for i in range(pas):
                c = (j * pas + i, j * pas + (i + 1) % pas, (j + 1) * pas + (i + 1) % pas, (j + 1) * pas + i)
                C.append(c[::-1] if vuelta else c)
        o = malla('Cuenco', V, C, m_, True)
        o.parent = P
        return V[:pas]
    e = cuenco(R0, 1, pi, True)
    d = cuenco(R0 * 0.9, 2, cre, False)
    V = []
    C = []
    q = 6
    for i in range(pas):
        for j in range(q):
            t = j / (q - 1)
            a, b = (Vector(e[i]), Vector(d[i]))
            p = a.lerp(b, t)
            p.z += 0.0011 * math.sin(math.pi * t)
            V.append(tuple(p))
    for i in range(pas):
        for j in range(q - 1):
            i2 = (i + 1) % pas
            C.append((i * q + j, i * q + j + 1, i2 * q + j + 1, i2 * q + j))
    malla('Borde', V, C, cre, True).parent = P
    pts = []
    ri = R0 * 0.865
    gaj = 6
    off = 0.3
    for _ in range(9000):
        r = ri * math.sqrt(R.random())
        a = R.uniform(0, 2 * math.pi)
        if r < R0 * 0.1 or r > ri * irr(a) - 0.0024:
            continue
        da = (a - off) * gaj / (2 * math.pi) % 1
        da = min(da, 1 - da) * 2 * math.pi / gaj * r
        if da < 0.0024:
            continue
        z = -0.001 + R.uniform(-0.0016, 0.002) + 0.004 * (1 - (r / ri) ** 2)
        p = Vector((r * math.cos(a), r * math.sin(a), z))
        if all(((p - x).length > 0.0062 for x in pts)):
            pts.append(p)
    pts2 = []
    for _ in range(4000):
        r = ri * 0.93 * math.sqrt(R.random())
        a = R.uniform(0, 6.283)
        p = Vector((r * math.cos(a), r * math.sin(a), -0.0085 + R.uniform(-0.001, 0.001)))
        if all(((p - x).length > 0.007 for x in pts2)):
            pts2.append(p)
    todos = pts + pts2
    base = np.array([v.co[:] for v in _esf(3).vertices])
    caras = [tuple(p.vertices) for p in _esf(3).polygons]
    for i, p in enumerate(todos):
        if i < len(pts) and R.random() < 0.05:
            continue
        eje = (p - Vector((p.x * 0.25, p.y * 0.25, -R0 * 0.75))).normalized()
        q = eje.to_track_quat('Z', 'Y').to_matrix()
        s_ = np.array((0.006, 0.0058, 0.0056)) * R.uniform(0.93, 1.07)
        v = base * s_ @ np.array(q).T
        for x in todos:
            dd = x - p
            l = dd.length
            if 0 < l < 0.0128:
                n_ = np.array(dd / l)
                h = v @ n_
                ex = np.maximum(0, h - (l * 0.5 - 0.0001))
                v = v - np.outer(ex * 0.985, n_)
        ej = np.array(eje)
        h = v @ ej
        inc = np.array([R.uniform(-0.28, 0.28), R.uniform(-0.28, 0.28)])
        lat = v - np.outer(h, ej)
        tope = 0.0036 + lat[:, 0] * inc[0] + lat[:, 1] * inc[1]
        ex = np.maximum(0, h - tope)
        v = v - np.outer(ex * 0.72, ej)
        o = malla('Arilo', [tuple(x) for x in v], caras, arM, True)
        o.location = p
        o.parent = P
        if i < len(pts):
            g = bpy.data.objects.new('Pepita', _esf(3).copy())
            g.data.materials.clear()
            g.data.materials.append(seM)
            bpy.context.scene.collection.objects.link(g)
            g.location = p - eje * 0.0006
            g.rotation_euler = q.to_euler()
            g.scale = (0.0011, 0.0014, 0.0026)
            g.parent = P
    for j in range(gaj):
        a = off + 2 * math.pi * j / gaj
        V = []
        C = []
        m = 22
        for i in range(m + 1):
            t = i / m
            r = R0 * (0.05 + 0.84 * t)
            w = 0.001 * math.sin(math.pi * t) + 0.0003
            y = 0.0022 * noise.noise(Vector((t * 3, j * 7, 1)))
            zt = 0.0016 + 0.0042 * (1 - t * t) + 0.0016 * noise.noise(Vector((t * 6, j * 3, 5)))
            for s_ in (-1, 1):
                V += [(r, y + s_ * w * 2.4, -0.012), (r, y + s_ * w, zt)]
        for i in range(m):
            b = i * 4
            C += [(b, b + 4, b + 5, b + 1), (b + 1, b + 5, b + 7, b + 3), (b + 3, b + 7, b + 6, b + 2)]
        o = malla('Membrana', V, C, cre, True)
        o.rotation_euler = (0, 0, a)
        o.parent = P
        so = o.modifiers.new('B', 'BEVEL')
        so.width = 0.0004
    g = torno([(0.0001, 0.0062), (0.0024, 0.0058), (0.004, 0.004), (0.005, -0.004), (0.0052, -0.01)], cre, 24)
    g.parent = P
    return P

def granos_sueltos(pts, semilla=3, esc=1.0):
    R = random.Random(semilla)
    M = grano_mat()
    se = mat('Pepita', (0.75, 0.55, 0.42), 0.5)
    for x, y, z in pts:
        P = bpy.data.objects.new('G', None)
        bpy.context.scene.collection.objects.link(P)
        P.location = (x, y, z + 0.0034 * esc)
        P.rotation_euler = (math.pi / 2 + R.uniform(-0.3, 0.3), 0, R.uniform(0, 6.28))
        P.scale = (esc,) * 3
        b = []
        fa = [(Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 0.5))).normalized(), R.uniform(0.72, 0.95)) for _ in range(7)]
        for v in _esf(4).vertices:
            c = v.co.copy()
            for n_, h in fa:
                e = c.dot(n_) - h
                if e > 0:
                    c -= n_ * e * 0.85
            t = (c.z + 1) / 2
            f = 1 - 0.38 * t ** 2
            b.append((c.x * 0.0036 * f, c.y * 0.0036 * f, c.z * 0.0052))
        o = malla('Arilo', b, [tuple(p.vertices) for p in _esf(4).polygons], M, True)
        o.parent = P
        g = bpy.data.objects.new('P', _esf(3).copy())
        g.data.materials.clear()
        g.data.materials.append(se)
        bpy.context.scene.collection.objects.link(g)
        g.scale = (0.0011, 0.0014, 0.0028)
        g.parent = P

def pabilo(P, cal, frio=None):
    M = mat('Pabilo', (0.3, 0.25, 0.19), 0.95)
    M.cycles.emission_sampling = 'NONE'
    k = _N(M.node_tree)
    b = M.node_tree.nodes['Principled BSDF']
    tc = k.n('ShaderNodeTexCoord').outputs['Object']
    sx = k.n('ShaderNodeSeparateXYZ')
    k.pon(sx.inputs[0], tc)
    no = k.ruido(tc, 620, 5, w=k.tiempo(0.5), rug=0.62)
    z = k.m('ADD', sx.outputs[2], k.m('MULTIPLY', k.m('SUBTRACT', no, 0.5), 0.003))
    k.pon(b.inputs['Base Color'], k.mix(k.mr(z, 0.0006, 0.0026), (0.06, 0.045, 0.032), (0.004, 0.0035, 0.0035)))
    c = k.valor(cal)
    br = k.m('MULTIPLY', k.mr(z, 0.0028, 0.005), k.mr(no, 0.4, 0.62, 0.02, 1.5))
    k.pon(b.inputs['Emission Color'], k.mix(br, (1, 0.05, 0.004), (1, 0.27, 0.045)))
    k.pon(b.inputs['Emission Strength'], k.m('MULTIPLY', c, k.m('POWER', br, 1.6)))
    nx, ny = (48, 8)
    T = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u = i / nx - 0.5
            v = j / ny - 0.5
            T.append((u * 0.0074 + 0.00035 * noise.noise(Vector((u * 9, v * 3, 3))) + 0.00012 * noise.noise(Vector((u * 60, v * 9, 5))), v * 0.0019 + 0.0003 * noise.noise(Vector((u * 7, v * 4, 8))), 0.004 + 0.0009 * noise.noise(Vector((u * 5, v * 2, 1))) + 0.0006 * noise.noise(Vector((u * 19, v * 7, 2))) + 0.00025 * noise.noise(Vector((u * 70, v * 20, 4))) - 0.0012 * abs(u * 2) ** 3))
    B = [((i / nx - 0.5) * 0.0074, (j / ny - 0.5) * 0.0019, 0) for j in range(ny + 1) for i in range(nx + 1)]
    q = len(B)
    W = nx + 1
    C = [(q + j * W + i, q + j * W + i + 1, q + (j + 1) * W + i + 1, q + (j + 1) * W + i) for j in range(ny) for i in range(nx)]
    C += [(i, i + 1, q + i + 1, q + i) for i in range(nx)] + [(ny * W + i + 1, ny * W + i, q + ny * W + i, q + ny * W + i + 1) for i in range(nx)] + [((j + 1) * W, j * W, q + j * W, q + (j + 1) * W) for j in range(ny)] + [(j * W + nx, (j + 1) * W + nx, q + (j + 1) * W + nx, q + j * W + nx) for j in range(ny)]
    o = malla('Pabilo', B + T, C, M, True)
    o.location = (0, 0, LLAMA_Z - 0.003)
    o.parent = P
    R = random.Random(4)
    pe = mat('Hilacha', (0.012, 0.01, 0.009), 0.9)
    for i in range(16):
        x = R.uniform(-0.0035, 0.0035)
        cv = bpy.data.curves.new('Hi', 'CURVE')
        cv.dimensions = '3D'
        cv.bevel_depth = 7e-05
        cv.materials.append(pe)
        sp = cv.splines.new('POLY')
        sp.points.add(5)
        d = Vector((R.gauss(0, 0.5), R.gauss(0, 0.4), 1)).normalized()
        L = R.uniform(0.0006, 0.0017)
        for a, p in enumerate(sp.points):
            t = a / 5
            p.co = (x + d.x * L * t, R.uniform(-0.0002, 0.0002) + d.y * L * t, 0.0036 + d.z * L * t - 0.0005 * t * t, 1)
        h = bpy.data.objects.new('Hi', cv)
        bpy.context.scene.collection.objects.link(h)
        h.parent = o
    return o

def nunca_cero(minimo=0.0001):
    for o in bpy.data.objects:
        if o.type != 'LIGHT':
            continue
        an = o.data.animation_data
        if an and an.action:
            for fc in an.action.layers[0].strips[0].channelbags[0].fcurves:
                for q in fc.keyframe_points:
                    q.co.y = max(minimo, q.co.y)
                    q.handle_left.y = max(minimo, q.handle_left.y)
                    q.handle_right.y = max(minimo, q.handle_right.y)
        elif o.data.energy < minimo:
            o.data.energy = minimo

def solo_lod(p, n=0):
    q = None
    for o in mallas(p):
        if 'LOD' in o.name and f'LOD{n}' not in o.name:
            bpy.data.objects.remove(o)
        else:
            q = o
    return q

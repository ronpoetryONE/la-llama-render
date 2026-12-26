from taller import *
from vapor_hilos import tarjeta
ZM = 0.75
TAZA_CUERO = (-0.15, 0.035)
TAZA_MEZ = (0.12, -0.03)
YV = 1.75
VX = (-1.55, 1.35)
VZ = (0.86, 2.75)
SOL_DIR = Vector((-0.1, 1.0, 0.62)).normalized()

def taza(loc, rot=0, semilla=1, cuchara=True):
    g = vacio('Taza', loc, (0, 0, rot))
    ne = mat('CeramicaNegra', (0.011, 0.01, 0.01), 0.16, capa=0.6)
    N = ne.node_tree
    b = N.nodes['Principled BSDF']
    t = nodo(N, 'ShaderNodeTexNoise')
    t.inputs['Scale'].default_value = 60
    t.inputs['Detail'].default_value = 5
    tc = nodo(N, 'ShaderNodeTexCoord')
    N.links.new(tc.outputs['Object'], t.inputs['Vector'])
    r = nodo(N, 'ShaderNodeMapRange')
    r.inputs[1].default_value = 0.4
    r.inputs[2].default_value = 0.75
    r.inputs[3].default_value = 0.12
    r.inputs[4].default_value = 0.3
    N.links.new(t.outputs[0], r.inputs[0])
    N.links.new(r.outputs[0], b.inputs['Roughness'])
    bl = mat('CeramicaBlanca', (0.8, 0.77, 0.71), 0.14, capa=0.5)
    torno([(0, 0.005), (0.018, 0.005), (0.0225, 0.004), (0.026, 0.0035), (0.04, 0.0055), (0.052, 0.0085), (0.0605, 0.0125), (0.0625, 0.0142), (0.0618, 0.0152), (0.0595, 0.0148), (0.05, 0.0108), (0.038, 0.008), (0.0275, 0.0066), (0.0262, 0.0074), (0.024, 0.0066), (0, 0.0064)], ne, (0, 0, 0), 72, g, 2)
    torno([(0.0225, 0.004), (0.0215, 0.0008), (0.0195, 0.0004), (0.0185, 0.003), (0, 0.0035)], ne, (0, 0, 0), 48, g, 1)
    z = 0.0066
    torno([(0.019, z + 0.0022), (0.02, z + 0.0002), (0.0215, z), (0.0225, z + 0.0015), (0.0262, z + 0.008), (0.031, z + 0.02), (0.0338, z + 0.035), (0.035, z + 0.05), (0.0353, z + 0.056), (0.0349, z + 0.0574), (0.0341, z + 0.0577)], ne, (0, 0, 0), 80, g, 2)
    torno([(0.0341, z + 0.0577), (0.0334, z + 0.0572), (0.033, z + 0.055), (0.0324, z + 0.048), (0.0308, z + 0.033), (0.0275, z + 0.019), (0.021, z + 0.01), (0, z + 0.008)], bl, (0, 0, 0), 80, g, 2)
    P = [(0.0335, 0, z + 0.047), (0.04, 0, z + 0.049), (0.049, 0, z + 0.0475), (0.0535, 0, z + 0.039), (0.05, 0, z + 0.0285), (0.042, 0, z + 0.0215), (0.0315, 0, z + 0.019)]
    o = tubo(P, 0.0036, ne, g, radios=[1.25, 1.0, 0.95, 0.95, 0.95, 1.0, 1.3])
    o.scale = (1, 1.35, 1)
    cr = mat('Crema', (0.3, 0.13, 0.035), 0.3)
    N = cr.node_tree
    b = N.nodes['Principled BSDF']
    tc = nodo(N, 'ShaderNodeTexCoord')
    w = nodo(N, 'ShaderNodeTexNoise')
    w.inputs['Scale'].default_value = 55
    w.inputs['Detail'].default_value = 6
    w.inputs['Distortion'].default_value = 2.2
    mp = nodo(N, 'ShaderNodeMapping')
    mp.inputs['Location'].default_value = (semilla, 0, 0)
    N.links.new(tc.outputs['Object'], mp.inputs[0])
    N.links.new(mp.outputs[0], w.inputs['Vector'])
    c = nodo(N, 'ShaderNodeValToRGB')
    e = c.color_ramp.elements
    e[0].position = 0.36
    e[0].color = (0.055, 0.016, 0.004, 1)
    e[1].position = 0.66
    e[1].color = (0.46, 0.22, 0.065, 1)
    N.links.new(w.outputs[0], c.inputs[0])
    N.links.new(c.outputs[0], b.inputs['Base Color'])
    v = nodo(N, 'ShaderNodeTexVoronoi')
    v.inputs['Scale'].default_value = 900
    N.links.new(tc.outputs['Object'], v.inputs['Vector'])
    bu = nodo(N, 'ShaderNodeBump')
    bu.inputs['Distance'].default_value = 0.0003
    bu.inputs['Strength'].default_value = 0.5
    N.links.new(v.outputs[0], bu.inputs['Height'])
    N.links.new(bu.outputs[0], b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value = 0.6
    torno([(0, z + 0.044), (0.024, z + 0.044), (0.0305, z + 0.0441), (0.0322, z + 0.0452)], cr, (0, 0, 0), 64, g, 2)
    if cuchara:
        ac = mat('Acero', (0.62, 0.6, 0.57), 0.16, 1)
        q = cubierto('cuchara', ac, (0.018, -0.052, 0.0112), 0.0, g)
        q.scale = (0.62, 0.55, 0.62)
        q.rotation_euler = (0, math.radians(0), math.radians(96))
        q.location = (0.05, -0.04, 0.0125)
        q.rotation_euler = (0, math.radians(-3), math.radians(64))
    return g

def lentes(loc, rot=0):
    g = pieza('round_spectacles', [], res='2k')
    g.location = loc
    g.rotation_euler = (0, 0, rot)
    la = laton(0.18, (0.88, 0.62, 0.28))
    cr = vidrio_fino((0.7, 0.48, 0.98), 1.6, 0.0)
    N = cr.node_tree
    o_ = N.nodes['Material Output']
    s_ = o_.inputs['Surface'].links[0].from_socket
    df = nodo(N, 'ShaderNodeBsdfTranslucent')
    df.inputs[0].default_value = (0.42, 0.24, 0.8, 1)
    d2 = nodo(N, 'ShaderNodeBsdfDiffuse')
    d2.inputs[0].default_value = (0.42, 0.24, 0.8, 1)
    ad = nodo(N, 'ShaderNodeMixShader')
    N.links.new(df.outputs[0], ad.inputs[1])
    N.links.new(d2.outputs[0], ad.inputs[2])
    mx = nodo(N, 'ShaderNodeMixShader')
    mx.inputs[0].default_value = 0.24
    N.links.new(s_, mx.inputs[1])
    N.links.new(ad.outputs[0], mx.inputs[2])
    N.links.new(mx.outputs[0], o_.inputs['Surface'])
    g.scale = (0.93,) * 3
    for o in mallas(g):
        for i, s in enumerate(o.material_slots):
            s.material = cr if 'glass' in s.material.name else la
        q = o.modifiers.new('S', 'SUBSURF')
        q.levels = 0
        q.render_levels = 1
    return g

def aro(loc, rot=0, inc=1.25):
    or_ = mat('Oro', (1.0, 0.7, 0.29), 0.1, 1)
    g = vacio('Aro', loc, (0, 0, rot))
    r = 0.0165
    P = [(r * math.cos(a), r * math.sin(a), 0) for a in [math.radians(18) + math.radians(328) * i / 40 for i in range(41)]]
    tubo(P, 0.00135, or_, g, radios=[0.55 + 0.75 * math.sin(math.pi * i / 40) for i in range(41)])
    a = math.radians(18)
    tubo([P[0], (r * math.cos(0.12), r * math.sin(0.12), 0), (r * math.cos(-0.12), r * math.sin(-0.12), 0), P[-1]], 0.0005, or_, g)
    for x in g.children:
        x.location.z = 0.0016
    return g

def mesa():
    ma = pbr('rosewood_veneer_02', '2k', 0.83, 0.5, tinte=(0.6, 0.39, 0.29), rug=0.55)
    N = ma.node_tree
    b = N.nodes['Principled BSDF']
    b.inputs['Coat Weight'].default_value = 1
    b.inputs['Coat IOR'].default_value = 1.5
    g = nodo(N, 'ShaderNodeNewGeometry')
    n = nodo(N, 'ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = 9
    n.inputs['Detail'].default_value = 8
    N.links.new(g.outputs['Position'], n.inputs['Vector'])
    mp = nodo(N, 'ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (3, 260, 1)
    mp.inputs['Rotation'].default_value = (0, 0, 0.25)
    N.links.new(g.outputs['Position'], mp.inputs[0])
    n2 = nodo(N, 'ShaderNodeTexNoise')
    n2.inputs['Scale'].default_value = 1.5
    n2.inputs['Detail'].default_value = 3
    N.links.new(mp.outputs[0], n2.inputs['Vector'])
    r = nodo(N, 'ShaderNodeMapRange')
    r.inputs[1].default_value = 0.35
    r.inputs[2].default_value = 0.72
    r.inputs[3].default_value = 0.045
    r.inputs[4].default_value = 0.2
    N.links.new(n.outputs[0], r.inputs[0])
    r2 = nodo(N, 'ShaderNodeMapRange')
    r2.inputs[1].default_value = 0.6
    r2.inputs[2].default_value = 0.72
    r2.inputs[3].default_value = 0
    r2.inputs[4].default_value = 0.1
    N.links.new(n2.outputs[0], r2.inputs[0])
    s = nodo(N, 'ShaderNodeMath', operation='ADD')
    N.links.new(r.outputs[0], s.inputs[0])
    N.links.new(r2.outputs[0], s.inputs[1])
    N.links.new(s.outputs[0], b.inputs['Coat Roughness'])
    bu = nodo(N, 'ShaderNodeBump')
    bu.inputs['Distance'].default_value = 0.0002
    N.links.new(n.outputs[0], bu.inputs['Height'])
    N.links.new(bu.outputs[0], b.inputs['Coat Normal'])
    o = caja((1.16, 0.74, 0.032), (0, 0, ZM - 0.016), ma, 0.007)
    o.modifiers['Bisel'].segments = 5
    caja((0.98, 0.56, 0.075), (0, 0, ZM - 0.07), ma, 0.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            caja((0.052, 0.052, 0.66), (sx * 0.46, sy * 0.255, 0.33), ma, 0.008)
    return o

def arbol(semilla=4, n=4200, vaiven=1.0, centro=None, hueco=0.1, ojos=(), dist=5.2, tam=(0.055, 0.045), radio=1.55, ramas=38, suelto=0.08):
    r = random.Random(semilla)
    vh = mat('HojaArbol', (0.05, 0.075, 0.012), 0.62)
    N = vh.node_tree
    oi = nodo(N, 'ShaderNodeObjectInfo')
    cr = nodo(N, 'ShaderNodeValToRGB')
    e = cr.color_ramp.elements
    e[0].color = (0.04, 0.062, 0.005, 1)
    e[1].color = (0.3, 0.19, 0.012, 1)
    x = e.new(0.55)
    x.color = (0.15, 0.145, 0.01, 1)
    N.links.new(oi.outputs['Random'], cr.inputs[0])
    tr = nodo(N, 'ShaderNodeBsdfTranslucent')
    N.links.new(cr.outputs[0], tr.inputs[0])
    mx = nodo(N, 'ShaderNodeMixShader')
    mx.inputs[0].default_value = 0.55
    N.links.new(N.nodes['Principled BSDF'].outputs[0], mx.inputs[1])
    N.links.new(tr.outputs[0], mx.inputs[2])
    N.links.new(mx.outputs[0], N.nodes['Material Output'].inputs['Surface'])
    V = []
    C = []
    m = 7
    for i in range(m + 1):
        t = i / m
        w = 0.3 * math.sin(math.pi * t ** 0.85) ** 0.9 * (1 - 0.25 * t)
        y = t
        z = -0.1 * t * t
        V += [(-w, y, z + 0.1 * w), (0, y, z), (w, y, z + 0.1 * w)]
    for i in range(m):
        a = i * 3
        C += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
    base = malla('Hoja0', V, C, vh, True)
    base.hide_render = True
    ram = mat('Rama', (0.045, 0.03, 0.02), 0.9)
    c0 = Vector(centro) if centro else Vector((0, 0, ZM)) + SOL_DIR * dist
    e1 = SOL_DIR.cross(Vector((0, 0, 1))).normalized()
    e2 = e1.cross(SOL_DIR).normalized()
    F = C2.scene.frame_end
    G = []
    k = 0
    R_ = ramas
    for ig in range(R_):
        a = ig * 2.39996
        rr = radio * math.sqrt((ig + 0.6) / R_)
        pc = c0 + e1 * rr * math.cos(a) * 1.35 + e2 * rr * math.sin(a) + SOL_DIR * (r.random() - 0.5) * 1.4
        g = vacio('Racimo', tuple(pc))
        G.append(g)
        d = Vector((r.random() - 0.5, r.random() - 0.5, 0.15 * (r.random() - 0.6))).normalized()
        L = 0.85 + r.random() * 0.5
        pts = [tuple(d * L * (t - 0.5) + Vector((0, 0, -0.18 * (t - 0.3) ** 2)) + noise.noise_vector(Vector((t * 2, ig, 0))) * 0.1) for t in [i / 7 for i in range(8)]]
        tubo(pts, 0.011, ram, g, radios=[1.5 - 1.2 * i / 7 for i in range(8)], res=2)
        for j in range(n // R_):
            t = r.random()
            p = Vector(pts[0]).lerp(Vector(pts[-1]), t)
            q = int(t * 6.99)
            p = Vector(pts[q]).lerp(Vector(pts[q + 1]), t * 7 - q) + Vector((r.gauss(0, suelto), r.gauss(0, suelto), r.gauss(-0.03, suelto)))
            w = pc + p
            ax = w - Vector((0, 0, ZM))
            lat = (ax - SOL_DIR * ax.dot(SOL_DIR)).length
            if lat < hueco * (0.6 + 0.8 * r.random()) or any(((w - Vector(q) - SOL_DIR * (w - Vector(q)).dot(SOL_DIR)).length < h * (0.6 + 0.8 * r.random()) for q, h in ojos)):
                continue
            o = bpy.data.objects.new('H', base.data)
            C2.scene.collection.objects.link(o)
            o.parent = g
            o.location = p
            o.rotation_euler = (r.gauss(-0.5, 0.5), r.gauss(0, 0.6), r.random() * 6.28)
            s = tam[0] + tam[1] * r.random()
            o.scale = (s, s, s)
            k += 1
        for f in range(1, F + 1, 4):
            f_ = f * vaiven
            g.rotation_euler = (0.1 * math.sin(f_ * 0.041 + ig) + 0.035 * math.sin(f_ * 0.13 + ig * 2), 0.09 * math.sin(f_ * 0.036 + ig * 1.7) + 0.03 * math.sin(f_ * 0.15 + ig), 0.06 * math.sin(f_ * 0.03 + ig * 0.6))
            g.keyframe_insert('rotation_euler', frame=f)
    return G

def local(fondo='pretoria_gardens', fuerza=5, giro=0, sol=8, visillo=True, dorado=0.96, ang=0.0105, repisa=True):
    bg = cielo(fondo, fuerza, giro=giro, color=(1, 1, 1))
    N = C2.scene.world.node_tree
    s0 = bg.inputs[0].links[0].from_socket
    bw = nodo(N, 'ShaderNodeRGBToBW')
    N.links.new(s0, bw.inputs[0])
    r = nodo(N, 'ShaderNodeValToRGB')
    N.links.new(bw.outputs[0], r.inputs[0])
    e = r.color_ramp.elements
    e[0].position = 0
    e[0].color = (0.01, 0.008, 0.003, 1)
    e[1].position = 1
    e[1].color = (1.0, 0.5, 0.145, 1)
    for p_, c_ in ((0.12, (0.115, 0.062, 0.015, 1)), (0.4, (0.52, 0.235, 0.045, 1))):
        x = e.new(p_)
        x.color = c_
    mz = nodo(N, 'ShaderNodeMix', data_type='RGBA')
    mz.inputs[0].default_value = dorado
    N.links.new(s0, mz.inputs[6])
    N.links.new(r.outputs[0], mz.inputs[7])
    N.links.new(mz.outputs[2], bg.inputs[0])
    osc = pbr('dark_wood', '2k', 0.8, 0.7, tinte=(1.0, 0.68, 0.5), rug=0.8)
    par = pbr('plastered_wall', '2k', 0.6, 0.8, tinte=(0.62, 0.44, 0.27))
    pi = pbr('old_wooden_floor_02', '1k', 0.5, 1, tinte=(0.8, 0.7, 0.6))
    mr = pintura_oscura()
    X0, X1 = (-3.2, 3.2)
    e = 0.22
    plano(8, (0, -0.6, 0), pi)
    caja((8, 6, 0.1), (0, -0.8, 3.15), par, 0)

    def m(x0, x1, z0, z1, ma=par):
        caja((x1 - x0, e, z1 - z0), ((x0 + x1) / 2, YV + e / 2, (z0 + z1) / 2), ma, 0)
    m(X0 - 0.3, VX[0], 0, 3.1)
    m(VX[1], X1 + 0.3, 0, 3.1)
    m(VX[0], VX[1], 0, VZ[0])
    m(VX[0], VX[1], VZ[1], 3.1)
    for x in (X0, X1):
        caja((0.2, 7, 3.1), (x, -1.4, 1.55), par, 0)
    caja((7, 0.2, 3.1), (0, -4.2, 1.55), par, 0)
    x = X0
    while x < X1 - 0.01:
        caja((0.128, 0.022, 0.84), (x + 0.065, YV - 0.011, 0.42), osc, 0.005)
        x += 0.131
    caja((X1 - X0, 0.05, 0.045), (0, YV - 0.022, 0.862), osc, 0.01)
    w = VX[1] - VX[0]
    cx = (VX[0] + VX[1]) / 2
    y = YV + 0.08
    for z in (VZ[0] + 0.03, VZ[1] - 0.03):
        caja((w, 0.07, 0.07), (cx, y, z), mr, 0.01)
    for q in (0, 1 / 3, 2 / 3, 1):
        caja((0.055, 0.07, VZ[1] - VZ[0]), (VX[0] + 0.03 + (w - 0.06) * q, y, (VZ[0] + VZ[1]) / 2), mr, 0.01)
    caja((w, 0.05, 0.04), (cx, y, 2.16), mr, 0.008)
    if repisa:
        caja((w + 0.24, 0.2, 0.035), (cx, YV - 0.05, VZ[0] - 0.004), mr, 0.01)
    for sx in (VX[0] - 0.05, VX[1] + 0.05):
        caja((0.12, 0.035, VZ[1] - VZ[0] + 0.22), (sx, YV - 0.016, (VZ[0] + VZ[1]) / 2), mr, 0.01)
    caja((w + 0.3, 0.045, 0.13), (cx, YV - 0.02, VZ[1] + 0.06), mr, 0.012)
    g = plano(1, (cx, y, (VZ[0] + VZ[1]) / 2), vidrio_fino((0.98, 0.97, 0.94), 0.7, 0.0), 1)
    g.scale = (w - 0.06, VZ[1] - VZ[0] - 0.06, 1)
    g.rotation_euler = (math.pi / 2, 0, 0)
    if visillo:
        la = laton(0.25)
        zv = 1.36
        tubo([(VX[0] - 0.02, YV - 0.045, zv), (VX[1] + 0.02, YV - 0.045, zv)], 0.007, la)
        vi = tejido((0.8, 0.74, 0.62), 'rough_linen', 4, 0.5, 0.05, 0.15, pasa=0.45)
        import habitacion as HB
        for a, b, s in ((VX[0] + 0.02, VX[0] + 0.98, 1), (VX[1] - 0.98, VX[1] - 0.02, 2)):
            c = HB.cortina(-b, -a, VZ[0] + 0.035, zv + 0.012, 0, vi, 9, 0.02, s, mueve=0.01)
            c.rotation_euler = (0, 0, -math.pi / 2)
            c.location = (0, YV - 0.045, 0)
            for i in range(10):
                xx = a + (b - a) * (i + 0.5) / 10
                tubo([(xx, YV - 0.045 + 0.0105 * math.cos(t), zv + 0.0105 * math.sin(t)) for t in [2 * math.pi * j / 10 for j in range(10)]], 0.0016, la, ciclo=True, res=2)
    L = luz('SUN', (0, 0, 0), sol, (0, 0, 0), ang, (1, 0.61, 0.29))
    L.rotation_euler = SOL_DIR.to_track_quat('Z', 'Y').to_euler()
    return L

def pintura_oscura():
    from habitacion import pintura
    return pintura((0.06, 0.075, 0.055), 0.32, 0.35)

def servicio(t1=TAZA_CUERO, t2=TAZA_MEZ, cosas=True):
    R = {}
    mesa()
    R['t1'] = taza((*t1, ZM), math.radians(205), 1)
    R['t2'] = taza((*t2, ZM), math.radians(-30), 4)
    if cosas:
        lentes((0.255, -0.165, ZM), math.radians(152))
        aro((0.045, -0.185, ZM), 0.6)
    sm = pbr('dark_wood', '2k', 1.3, 0.6, tinte=(0.8, 0.52, 0.4), rug=0.75)
    R['cuero'] = chaqueta('cuero', (-0.6, 0.7, 0), math.radians(33), madera=sm)
    R['mez'] = chaqueta('mezclilla', (0.62, 0.66, 0), math.radians(-36), madera=sm)
    return R

def sol_visible(cam, dist=60, tam=1.0, fuerza=260):
    m = mat('Sol', (0, 0, 0), 1, emision=(1, 0.72, 0.38), fuerza=fuerza)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=tam, location=tuple(SOL_DIR * dist))
    o = C2.object
    o.data.materials.append(m)
    for a in ('visible_diffuse', 'visible_glossy', 'visible_shadow', 'visible_transmission'):
        setattr(o, a, False)
    M = bpy.data.materials.new('Resplandor')
    M.use_nodes = True
    N = M.node_tree
    N.nodes.remove(N.nodes['Principled BSDF'])
    tc = nodo(N, 'ShaderNodeTexCoord')
    ln = nodo(N, 'ShaderNodeVectorMath', operation='LENGTH')
    N.links.new(tc.outputs['Object'], ln.inputs[0])

    def mt(op, x, y, s=False):
        m_ = nodo(N, 'ShaderNodeMath', operation=op, use_clamp=s)
        for i, v in enumerate((x, y)):
            if isinstance(v, (int, float)):
                m_.inputs[i].default_value = v
            else:
                N.links.new(v, m_.inputs[i])
        return m_.outputs[0]
    d = ln.outputs['Value']
    caida = mt('POWER', mt('SUBTRACT', 1, d, True), 2.2)
    nucleo_ = mt('DIVIDE', 1, mt('ADD', 1, mt('POWER', mt('DIVIDE', d, 0.042), 2)))
    ancho = mt('DIVIDE', 0.13, mt('ADD', 1, mt('POWER', mt('DIVIDE', d, 0.22), 2)))
    k_ = mt('MULTIPLY', mt('ADD', nucleo_, ancho), caida)
    em = nodo(N, 'ShaderNodeEmission')
    em.inputs[0].default_value = (1, 0.62, 0.27, 1)
    g_ = nodo(N, 'ShaderNodeMath', operation='MULTIPLY')
    g_.inputs[1].default_value = 1
    N.links.new(k_, g_.inputs[0])
    N.links.new(g_.outputs[0], em.inputs[1])
    tr = nodo(N, 'ShaderNodeBsdfTransparent')
    ad = nodo(N, 'ShaderNodeAddShader')
    N.links.new(tr.outputs[0], ad.inputs[0])
    N.links.new(em.outputs[0], ad.inputs[1])
    N.links.new(ad.outputs[0], N.nodes['Material Output'].inputs['Surface'])
    q = malla('Resplandor', [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], M)
    for a in ('visible_diffuse', 'visible_glossy', 'visible_shadow', 'visible_transmission'):
        setattr(q, a, False)
    for f in range(1, C2.scene.frame_end + 1):
        C2.scene.frame_set(f)
        q.location = cam.matrix_world.translation + SOL_DIR * 0.55
        q.keyframe_insert('location', frame=f)
    q.rotation_euler = SOL_DIR.to_track_quat('Z', 'Y').to_euler()
    q.scale = (0.5,) * 3
    return g_.inputs[1]

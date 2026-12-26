from taller import *
XI, XD, YF, YA, ALTO = (-3.1, 3.55, 5.0, -3.7, 3.0)
MESA = (-1.12, 2.75)
PUERTA = (0.62, 1.0, 2.16)
VENT = (3.05, 1.35, 0.86, 2.52)

def pintura(color, rug=0.42, sucio=0.25):
    M = mat('Pintura', color, rug)
    N = M.node_tree
    b = N.nodes['Principled BSDF']
    tc = nodo(N, 'ShaderNodeTexCoord')
    g = nodo(N, 'ShaderNodeNewGeometry')
    mp = nodo(N, 'ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (60, 60, 3)
    N.links.new(g.outputs['Position'], mp.inputs[0])
    n = nodo(N, 'ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = 1
    n.inputs['Detail'].default_value = 4
    N.links.new(mp.outputs[0], n.inputs['Vector'])
    bu = nodo(N, 'ShaderNodeBump')
    bu.inputs['Distance'].default_value = 0.0009
    N.links.new(n.outputs[0], bu.inputs['Height'])
    N.links.new(bu.outputs[0], b.inputs['Normal'])
    n2 = nodo(N, 'ShaderNodeTexNoise')
    n2.inputs['Scale'].default_value = 2.2
    n2.inputs['Detail'].default_value = 7
    N.links.new(g.outputs['Position'], n2.inputs['Vector'])
    r = nodo(N, 'ShaderNodeValToRGB')
    e = r.color_ramp.elements
    e[0].position = 0.32
    e[0].color = (*[c * (1 - sucio) for c in color], 1)
    e[1].position = 0.62
    e[1].color = (*color, 1)
    N.links.new(n2.outputs[0], r.inputs[0])
    ao = nodo(N, 'ShaderNodeAmbientOcclusion')
    ao.samples = 2
    ao.inputs['Distance'].default_value = 0.05
    m = nodo(N, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY')
    m.inputs[0].default_value = 0.55
    N.links.new(r.outputs[0], m.inputs[6])
    N.links.new(ao.outputs[0], m.inputs[7])
    N.links.new(m.outputs[2], b.inputs['Base Color'])
    rr = nodo(N, 'ShaderNodeMapRange')
    rr.inputs[3].default_value = rug * 0.75
    rr.inputs[4].default_value = rug * 1.35
    N.links.new(n2.outputs[0], rr.inputs[0])
    N.links.new(rr.outputs[0], b.inputs['Roughness'])
    return M

def moldura(perfil, p0, p1, normal, m, padre=None):
    V = []
    C = []
    n = Vector(normal)
    k = len(perfil)
    for p in (p0, p1):
        V += [tuple(Vector(p) + n * a + Vector((0, 0, z))) for a, z in perfil]
    for j in range(k - 1):
        C.append((j, j + k, j + k + 1, j + 1))
    o = malla('Moldura', V, C, m)
    o.modifiers.new('B', 'BEVEL').width = 0.0015
    if padre:
        o.parent = padre
    return o

def marco(cx, cz, w, h, m, r=0.045, s=0.016, padre=None, y=0, eje='x', signo=-1):
    L = []
    for dx, dz, a, b in ((0, h / 2, w + r, r), (0, -h / 2, w + r, r), (-w / 2, 0, r, h - r), (w / 2, 0, r, h - r)):
        o = caja((a, s, b) if eje == 'x' else (s, a, b), (cx + dx, y + signo * s / 2, cz + dz) if eje == 'x' else (y + signo * s / 2, cx + dx, cz + dz), m, s * 0.42)
        if padre:
            o.parent = padre
        L.append(o)
    return L

def arquitectura(abierta=None):
    pared = pbr('plastered_wall', '2k', 0.55, 0.7, tinte=(0.5, 0.6, 0.55), rug=1.0)
    blanco = pintura((0.52, 0.52, 0.46))
    techo = pbr('plastered_wall', '1k', 0.5, 0.5, tinte=(0.95, 0.93, 0.86))
    piso = pbr('old_wooden_floor_02', '2k', 0.45, 1.0, tinte=(0.95, 0.82, 0.7), rug=0.92)
    e = 0.28
    R = {'pared': pared, 'blanco': blanco}
    s = plano(1, ((XI + XD) / 2, (YA + YF) / 2, 0), piso, 1)
    s.scale = (1, 1, 1)
    s.data.vertices[0].co = (0, 0, 0)
    a, b = ((XD - XI) / 2 + 0.3, (YF - YA) / 2 + 0.3)
    [setattr(v, 'co', Vector(q)) for v, q in zip(s.data.vertices, ((-b, -a, 0), (b, -a, 0), (-b, a, 0), (b, a, 0)))]
    s.rotation_euler = (0, 0, math.pi / 2)
    caja((XD - XI + 0.6, YF - YA + 0.6, 0.1), ((XI + XD) / 2, (YA + YF) / 2, ALTO + 0.05), techo, 0)
    px, pw, ph = PUERTA
    vy, vw, v0, v1 = VENT

    def m(x0, x1, y0, y1, z0, z1):
        return caja((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), pared, 0)
    m(XI - e, px - pw / 2, YF, YF + e, 0, ALTO)
    m(px + pw / 2, XD + e, YF, YF + e, 0, ALTO)
    m(px - pw / 2, px + pw / 2, YF, YF + e, ph, ALTO)
    m(XD, XD + e, YA, YF, 0, ALTO)
    m(XI - e, XD + e, YA - e, YA, 0, ALTO)
    m(XI - e, XI, YA, vy - vw / 2, 0, ALTO)
    m(XI - e, XI, vy + vw / 2, YF, 0, ALTO)
    m(XI - e, XI, vy - vw / 2, vy + vw / 2, 0, v0)
    m(XI - e, XI, vy - vw / 2, vy + vw / 2, v1, ALTO)
    zh = 0.98
    zoc = [(0, 0), (0.022, 0), (0.022, 0.135), (0.014, 0.15), (0.01, 0.165), (0, 0.168)]
    cor = [(0, zh - 0.03), (0.012, zh - 0.022), (0.018, zh - 0.005), (0.034, zh + 0.004), (0.036, zh + 0.02), (0.03, zh + 0.026), (0, zh + 0.028)]
    tramos = [((XI, YF, 0), (px - pw / 2 - 0.12, YF, 0), (0, -1, 0)), ((px + pw / 2 + 0.12, YF, 0), (XD, YF, 0), (0, -1, 0)), ((XD, YF, 0), (XD, YA, 0), (-1, 0, 0)), ((XI, YA, 0), (XI, YF, 0), (1, 0, 0))]
    for p, q, n in tramos:
        moldura([(0.004, 0.0), (0.004, zh)], p, q, n, blanco)
        moldura(zoc, p, q, n, blanco)
        moldura(cor, p, q, n, blanco)
        L = (Vector(q) - Vector(p)).length
        k = max(1, round(L / 0.62))
        w = L / k
        for i in range(k):
            c = Vector(p).lerp(Vector(q), (i + 0.5) / k)
            if abs(n[1]):
                marco(c.x, 0.56, w - 0.13, 0.66, blanco, 0.03, 0.014, y=YF - 0.004)
            else:
                marco(c.y, 0.56, w - 0.13, 0.66, blanco, 0.03, 0.014, y=XD - 0.004 if n[0] < 0 else XI + 0.004, eje='y', signo=n[0])
    corn = [(0, ALTO - 0.14), (0.02, ALTO - 0.13), (0.03, ALTO - 0.1), (0.07, ALTO - 0.05), (0.1, ALTO - 0.03), (0.11, ALTO)]
    for p, q, n in (((XI, YF, 0), (XD, YF, 0), (0, -1, 0)), ((XD, YF, 0), (XD, YA, 0), (-1, 0, 0)), ((XI, YA, 0), (XI, YF, 0), (1, 0, 0))):
        moldura(corn, p, q, n, blanco)
    for sx in (-1, 1):
        caja((0.115, 0.045, ph + 0.06), (px + sx * (pw / 2 + 0.05), YF - 0.018, (ph + 0.06) / 2), blanco, 0.01)
        caja((0.03, e, ph), (px + sx * (pw / 2 - 0.004), YF + e / 2, ph / 2), blanco, 0.004)
        caja((0.045, 0.055, ph + 0.02), (px + sx * (pw / 2 + 0.095), YF - 0.022, (ph + 0.02) / 2), blanco, 0.014)
    caja((pw + 0.26, 0.05, 0.125), (px, YF - 0.02, ph + 0.062), blanco, 0.01)
    caja((pw + 0.32, 0.085, 0.035), (px, YF - 0.035, ph + 0.14), blanco, 0.012)
    caja((pw, e, 0.03), (px, YF + e / 2, ph - 0.004), blanco, 0.004)
    umb = pbr('dark_wooden_planks', '2k', 0.9, 1, tinte=(1.1, 0.95, 0.8))
    caja((pw, e + 0.02, 0.03), (px, YF + e / 2, 0.004), umb, 0.006)
    piv = vacio('Puerta', (px - pw / 2 + 0.012, YF + 0.055, 0))
    W = pw - 0.03
    H = ph - 0.03
    caja((W, 0.036, H), (W / 2, 0, H / 2 + 0.012), blanco, 0.004).parent = piv
    for cz, h in ((0.46, 0.62), (1.42, 0.98)):
        for k in (0, 1):
            cx = W * (0.29 + 0.42 * k)
            for sg in (-1, 1):
                marco(cx, cz, W * 0.3, h, blanco, 0.022, 0.012, piv, y=sg * 0.018, signo=sg)
            for sg in (-1, 1):
                o = caja((W * 0.3 - 0.07, 0.008, h - 0.07), (cx, sg * 0.019, cz), blanco, 0.0035)
                o.parent = piv
    la = laton(0.3)
    for sg in (-1, 1):
        torno([(0, 0), (0.026, 0), (0.027, 0.004), (0.01, 0.008), (0.009, 0.03), (0.022, 0.04), (0.028, 0.055), (0.022, 0.069), (0, 0.073)], la, (W - 0.065, sg * 0.018, 1.02), 32, piv, 1, (math.pi / 2 if sg < 0 else -math.pi / 2, 0, 0))
        q = caja((0.04, 0.003, 0.13), (W - 0.065, sg * 0.0195, 0.985), la, 0.001)
        q.parent = piv
    R['puerta'] = piv
    f = XI - 0.1
    vid = vidrio_fino((0.93, 0.97, 0.95), 1.0, 0.01, 0.004)
    for z in (v0 + 0.03, v1 - 0.03):
        caja((0.07, vw, 0.06), (f, vy, z), blanco, 0.008)
    for y in (vy - vw / 2 + 0.03, vy + vw / 2 - 0.03):
        caja((0.07, 0.06, v1 - v0), (f, y, (v0 + v1) / 2), blanco, 0.008)
    caja((0.06, 0.075, v1 - v0 - 0.08), (f + 0.006, vy, (v0 + v1) / 2), blanco, 0.01)
    zt = v0 + (v1 - v0) * 0.7
    caja((0.065, vw - 0.08, 0.06), (f + 0.004, vy, zt), blanco, 0.01)
    for y in (vy - vw / 4 - 0.005, vy + vw / 4 + 0.005):
        caja((0.028, 0.022, v1 - v0 - 0.1), (f, y, (v0 + v1) / 2), blanco, 0.006)
    for z in (v0 + (zt - v0) * 0.36, v0 + (zt - v0) * 0.68):
        caja((0.028, vw - 0.1, 0.022), (f, vy, z), blanco, 0.006)
    g = plano(1, (f - 0.004, vy, (v0 + v1) / 2), vid, 6)
    g.scale = (v1 - v0 - 0.08, vw - 0.08, 1)
    g.rotation_euler = (0, math.pi / 2, 0)
    caja((0.36, vw + 0.16, 0.035), (XI - 0.02, vy, v0 - 0.012), blanco, 0.01)
    for sy in (-1, 1):
        caja((0.03, 0.105, v1 - v0 + 0.16), (XI + 0.012, vy + sy * (vw / 2 + 0.045), (v0 + v1) / 2 + 0.03), blanco, 0.01)
    caja((0.034, vw + 0.26, 0.115), (XI + 0.014, vy, v1 + 0.055), blanco, 0.01)
    caja((0.06, vw + 0.32, 0.03), (XI + 0.024, vy, v1 + 0.125), blanco, 0.01)
    return R

def cortina(y0, y1, z0, z1, x, m, pliegues=9, vuelo=0.045, semilla=0, recoge=0, mueve=0.03):
    nu, nv = (pliegues * 14, 46)
    n = C2.scene.frame_end

    def forma(fase):
        V = []
        for j in range(nv + 1):
            t = j / nv
            z = z1 + (z0 - z1) * t
            for i in range(nu + 1):
                u = i / nu
                w = (y1 - y0) * (1 - recoge * math.sin(math.pi * min(1, t * 1.15)) ** 2 * 0.55)
                y = y0 + w * u
                a = u * pliegues * 2 * math.pi + 1.3 * noise.noise(Vector((u * 3, t * 1.2, semilla)))
                amp = vuelo * (0.55 + 0.45 * t) * (1 + 0.5 * noise.noise(Vector((u * 5, t * 2, semilla + 4))))
                xx = x + amp * math.sin(a) + mueve * t ** 2 * math.sin(fase + u * 2.2 - t * 2.4) + 0.012 * noise.noise(Vector((u * 9, t * 7, semilla + 9)))
                V.append((xx, y + 0.012 * math.cos(a * 0.5 + t * 2), z + 0.01 * math.sin(a) * (t > 0.97)))
        return V
    V = forma(0)
    C = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    o = malla('Cortina', V, C, m, True)
    l = o.data.uv_layers.new(name='UV')
    for lo in o.data.loops:
        i = lo.vertex_index
        l.data[lo.index].uv = (i % (nu + 1) / nu * (y1 - y0) * 1.8, i // (nu + 1) / nv * (z1 - z0))
    if mueve:
        o.shape_key_add(name='Basis')
        T = 96
        for k in range(1, 4):
            sk = o.shape_key_add(name=f'k{k}')
            sk.data.foreach_set('co', np.array(forma(k * math.pi / 2), np.float32).ravel())
        for f in range(1, n + 1, 4):
            fa = 2 * math.pi * f / T
            h = [max(0, math.cos(fa - k * math.pi / 2)) for k in range(4)]
            s = sum(h)
            for k in range(1, 4):
                sk = o.data.shape_keys.key_blocks[f'k{k}']
                sk.value = h[k] / s
                sk.keyframe_insert('value', frame=f)
    return o

def quinque(loc, encendida=None, energia=40, viento=None, semilla=3, cuelga=1.0, alto_llama=0.046):
    g = vacio('Quinque', loc)
    la = laton(0.26)
    n = C2.scene.frame_end
    torno([(0, -0.15), (0.012, -0.149), (0.01, -0.14), (0.03, -0.132), (0.058, -0.112), (0.07, -0.085), (0.066, -0.062), (0.04, -0.046), (0.026, -0.04), (0.024, -0.03), (0.03, -0.026), (0.03, -0.012), (0.019, -0.006), (0.01, -0.002), (0.008, 0.0)], la, (0, 0, 0), 64, g).visible_shadow = False
    v = torno([(0.026, -0.01), (0.0275, 0.004), (0.034, 0.022), (0.034, 0.036), (0.024, 0.066), (0.0205, 0.1), (0.02, 0.205)], vidrio_fino((0.97, 0.96, 0.93), 1.1, 0.02), (0, 0, 0), 40, g)
    v.visible_shadow = False
    M = mat('Opalina', (0.86, 0.84, 0.78), 0.16, ior=1.45)
    N = M.node_tree
    b = N.nodes['Principled BSDF']
    tc = nodo(N, 'ShaderNodeTexCoord')
    sx = nodo(N, 'ShaderNodeSeparateXYZ')
    N.links.new(tc.outputs['Object'], sx.inputs[0])
    r = nodo(N, 'ShaderNodeValToRGB')
    mr = nodo(N, 'ShaderNodeMapRange')
    mr.inputs[1].default_value = 0.052
    mr.inputs[2].default_value = 0.185
    N.links.new(sx.outputs[2], mr.inputs[0])
    N.links.new(mr.outputs[0], r.inputs[0])
    e = r.color_ramp.elements
    e[0].position = 0
    e[0].color = (1, 0.5, 0.17, 1)
    e[1].position = 1
    e[1].color = (0.42, 0.12, 0.025, 1)
    x = e.new(0.4)
    x.color = (0.95, 0.42, 0.13, 1)
    N.links.new(r.outputs[0], b.inputs['Emission Color'])
    fu = b.inputs['Emission Strength']
    fu.default_value = 0
    ca = torno([(0.176, 0.05), (0.18, 0.053), (0.176, 0.062), (0.158, 0.09), (0.128, 0.12), (0.09, 0.146), (0.056, 0.163), (0.044, 0.176), (0.048, 0.186), (0.046, 0.189)], M, (0, 0, 0), 72, g)
    q = ca.modifiers.new('G', 'SOLIDIFY')
    q.thickness = 0.0035
    ca.visible_shadow = False
    ca.visible_diffuse = False
    tubo([(0.183 * math.cos(a), 0.183 * math.sin(a), 0.05) for a in [2 * math.pi * i / 40 for i in range(40)]], 0.0042, la, g, ciclo=True).visible_shadow = False
    for k in range(3):
        a = k * 2 * math.pi / 3 + 0.35
        d = Vector((math.cos(a), math.sin(a), 0))
        P = [d * 0.06 + Vector((0, 0, -0.1)), d * 0.115 + Vector((0, 0, -0.112)), d * 0.165 + Vector((0, 0, -0.06)), d * 0.19 + Vector((0, 0, 0.0)), d * 0.184 + Vector((0, 0, 0.05))]
        tubo([tuple(p) for p in P], 0.0032, la, g).visible_shadow = False
        A = d * 0.186 + Vector((0, 0, 0.052))
        B = d * 0.02 + Vector((0, 0, 0.46))
        L = (B - A).length
        m = int(L / 0.0135)
        for i in range(m):
            p = A.lerp(B, (i + 0.5) / m)
            bpy.ops.mesh.primitive_torus_add(major_radius=0.0062, minor_radius=0.0013, major_segments=14, minor_segments=6) if i == 0 and k == 0 else None
            if i == 0 and k == 0:
                base = C2.object
                base.data.materials.append(la)
                base.data.shade_smooth()
                base.hide_render = True
            o = bpy.data.objects.new('Eslabon', base.data)
            C2.scene.collection.objects.link(o)
            o.parent = g
            o.location = p
            o.rotation_mode = 'QUATERNION'
            o.rotation_quaternion = (B - A).to_track_quat('X', 'Z') @ Euler((i * math.pi / 2, 0, 0)).to_quaternion()
            o.scale = (1.45, 0.85, 1)
            o.visible_shadow = False
    torno([(0, 0.445), (0.02, 0.452), (0.024, 0.462), (0.01, 0.472), (0.006, 0.49)], la, (0, 0, 0), 32, g)
    tubo([(0, 0, 0.485), (0, 0, 0.485 + cuelga)], 0.004, la, g)
    f, l = llama((0, 0, 0.004), alto_llama, 1, semilla, encendida, viento)
    f.parent = g
    f.visible_glossy = True
    l.data.energy = 0
    l.data.shadow_soft_size = 0.045
    ab = luz('SPOT', (0, 0, 0), 1, (0, 0, -1), 0.12, (1, 0.56, 0.24), angulo=math.radians(150), mezcla=0.9)
    ab.parent = g
    ab.location = (0, 0, 0.06)
    ab.data.use_custom_distance = False
    ab.visible_glossy = False
    for q in range(1, n + 1):
        k = 1
        if encendida:
            i = 0
            while i < len(encendida) - 2 and q > encendida[i + 1][0]:
                i += 1
            p0, p1 = (encendida[i], encendida[min(i + 1, len(encendida) - 1)])
            k = mezcla(p0[1], p1[1], suave((q - p0[0]) / max(1, p1[0] - p0[0])))
        t = 1 + 0.05 * noise.noise(Vector((q * 0.09, semilla * 11.7, 0))) + 0.03 * noise.noise(Vector((q * 0.22, semilla * 5, 3)))
        l.data.energy = energia * 0.55 * k * t
        ab.data.energy = energia * 0.9 * k * t
        fu.default_value = 2.1 * k ** 0.8 * t
        l.data.color = (1, 0.52, 0.21)
        for d, c in ((l.data, 'energy'), (ab.data, 'energy')):
            d.keyframe_insert(c, frame=q)
        fu.keyframe_insert('default_value', frame=q)
    return (g, f, l, ab)

def cama(loc, rotz=0):
    g = vacio('Cama', loc, (0, 0, rotz))
    ma = pbr('dark_wood', '2k', 1.1, 0.6, tinte=(0.75, 0.52, 0.42), rug=0.75)

    def c(t, l, b=0.008):
        o = caja(t, l, ma, b)
        o.parent = g
        return o
    for sx in (-1, 1):
        for y, h in ((1.05, 1.28), (-1.05, 0.6)):
            torno([(0, 0), (0.022, 0), (0.03, 0.03), (0.034, 0.1), (0.034, 0.24), (0.036, 0.26), (0.036, h - 0.12), (0.042, h - 0.1), (0.042, h - 0.085), (0.022, h - 0.07), (0.02, h - 0.055), (0.036, h - 0.03), (0.034, h - 0.008), (0.014, h + 0.012), (0, h + 0.014)], ma, (sx * 0.755, y, 0), 36, g)
        c((0.03, 2.06, 0.17), (sx * 0.755, 0, 0.33))
    for y, h in ((1.05, 1.14), (-1.05, 0.46)):
        c((1.47, 0.034, 0.1), (0, y, h - 0.05))
        c((1.47, 0.034, 0.1), (0, y, 0.33))
        c((1.47, 0.05, 0.026), (0, y, h + 0.012), 0.01)
        if h < 1:
            continue
        for i in range(9):
            x = -0.62 + i * 0.155
            torno([(0.009, 0.36), (0.009, 0.38), (0.015, 0.42), (0.011, 0.36 + (h - 0.46) * 0.5), (0.015, h - 0.16), (0.009, h - 0.12), (0.009, h - 0.09)], ma, (x, y, 0), 20, g)
    lino = tejido((0.74, 0.7, 0.61), 'rough_linen', 3, 0.45, 0.07, 0.2)
    col = caja((1.42, 2.02, 0.3), (0, 0, 0.4), lino, 0.07)
    col.parent = g
    col.modifiers['Bisel'].segments = 6
    ed = tejido((0.6, 0.57, 0.49), 'waffle_pique_cotton', 5, 0.8, 0.08, 0.25)
    o = tela('edredon', ed, grosor=0.016, padre=g)
    [setattr(v.co, 'z', max(v.co.z, 0.3)) for v in o.data.vertices]
    tela('doblez', lino, grosor=0.004, padre=g, loc=(0, 0, 0.004))
    ml = tejido((0.26, 0.03, 0.032), 'poly_wool_herringbone', 3.4, 1.1, 0.18, 0.5)
    tela('manta', ml, grosor=0.007, padre=g, loc=(0, 0, 0.004))
    for k in (1, 2):
        tela(f'almohada{k}', lino, grosor=0, padre=g)
    return g

def mesa(R=None, vapor=True):
    x, y = MESA
    g = vacio('Mesa', (x, y, 0))
    z = 0.7585
    li = tejido((0.76, 0.72, 0.63), 'rough_linen', 2.6, 0.55, 0.05, 0.22)
    tela('mantel', li, grosor=0.0018, padre=g, rot=(0, 0, 0.35))
    ma = pbr('dark_wood', '1k', 1.2, tinte=(0.7, 0.5, 0.4))
    for a in (0.8, 2.37, 3.94, 5.51):
        caja((0.05, 0.05, 0.72), (x + 0.36 * math.cos(a), y + 0.36 * math.sin(a), 0.36), ma)

    def en(o, px, py, rz=0, dz=0):
        o.parent = g
        o.location = (px, py, z + dz)
        o.rotation_euler = (0, 0, rz)
        return o
    en(pieza('antique_ceramic_vase_01', [], esc=0.6, res='2k'), -0.2, 0.2, 0.8)
    tulipanes((-0.2, 0.2, z + 0.262), 0.05, 13, alto=0.185, abanico=0.8, padre=g)
    pa = -0.62
    d = Vector((math.cos(pa), math.sin(pa), 0))
    lat = Vector((-d.y, d.x, 0))
    C0 = d * 0.33
    en(pieza('tea_set_01', ['plate_large_circular'], esc=1.38), C0.x, C0.y)
    en(pieza('tea_set_01', ['saucer_circular_03'], esc=1.15), C0.x, C0.y, dz=0.012)
    pl = laton(0.2, (0.8, 0.76, 0.66))
    rz = pa + math.pi / 2
    for t, q in (('tenedor', 0.172), ('cuchillo', -0.17), ('cuchara', -0.2)):
        p = C0 + lat * q + d * 0.1
        o = cubierto(t, pl, (p.x, p.y, z + 0.0005), pa + math.pi / 2 + (0.03 if t == 'cuchara' else -0.02), g)
    sv = tela('servilleta', tejido((0.62, 0.6, 0.52), 'rough_linen', 5, 0.6), grosor=0.0016, padre=g)
    sv.location = (C0.x + lat.x * 0.285, C0.y + lat.y * 0.285, z + 0.001)
    sv.rotation_euler = (0, 0, pa + math.pi / 2 + 0.2)
    sv.scale = (0.62, 0.62, 0.7)
    p = C0 + lat * -0.2 - d * 0.17
    en(pieza('brass_goblets', ['goblet_01'], esc=0.6, res='2k'), p.x, p.y, 0.4)
    en(pieza('tea_set_01', ['teapot'], esc=1.12, res='2k'), 0.1, 0.3, 2.5)
    en(pieza('tea_set_01', ['saucer_circular_04'], esc=1.0), 0.27, 0.1, 0.3)
    en(pieza('tea_set_01', ['cup_small_01'], esc=1.0, res='2k'), 0.27, 0.1, 2.2, 0.007)
    te = torno([(0, 0.0535), (0.03, 0.0535), (0.0335, 0.054)], mat('Te', (0.16, 0.045, 0.01), 0.06, trans=0), (0.262, 0.1, z + 0.004), 32, g)
    en(pieza('carved_wooden_plate', [], esc=0.98, res='2k'), -0.33, -0.13, 0.6)
    for i, (px, py, rz, dz, rx) in enumerate(((-0.36, -0.14, 0.5, 0.022, 0), (-0.29, -0.1, 2.0, 0.024, 0.1), (-0.33, -0.13, 1.2, 0.066, 0.12))):
        o = en(pieza('croissant', [], esc=0.88, res='2k'), px, py, rz, dz)
        o.rotation_euler = (rx, 0, rz)
    en(pieza('food_pomegranate_01', [], esc=0.8, res='2k'), -0.4, 0.1, 1)
    o = en(pieza('food_apple_01', [], esc=0.9, res='1k'), -0.05, 0.02, 0.6)
    re = regalo(loc=(-0.115, -0.315, z + 0.002), rotz=0.2)
    re.parent = g
    return g

def velador(loc, vela=None, energia=14):
    g = vacio('Velador', loc)
    a = pieza('side_table_tall_01', [], esc=0.86, res='2k')
    a.parent = g
    h = 0.761 * 0.86
    b = pieza('book_encyclopedia_set_01', ['book01'], res='2k')
    b.parent = g
    b.rotation_euler = (0, math.pi / 2, 0.0)
    b.location = (-0.115, 0.03, h + 0.02)
    w = vacio('Libro', (0, 0, 0), (0, 0, 0.5), 1, g)
    b.parent = w
    b = pieza('book_encyclopedia_set_01', ['book05'], res='2k')
    w2 = vacio('Libro2', (0.0, 0, 0.0385), (0, 0, 0.18), 1, g)
    b.parent = w2
    b.rotation_euler = (0, math.pi / 2, 0)
    b.location = (-0.115, 0.03, h + 0.011)
    la = laton(0.3)
    x, y = (0.075, 0.075)
    torno([(0, 0.001), (0.046, 0.001), (0.052, 0.006), (0.054, 0.012), (0.05, 0.01), (0.018, 0.006), (0.014, 0.01), (0.0135, 0.03), (0.017, 0.034), (0.0125, 0.036), (0.0125, 0.02)], la, (x, y, h), 40, g)
    tubo([(x + 0.046, y, h + 0.008), (x + 0.075, y, h + 0.012), (x + 0.08, y, h + 0.03), (x + 0.06, y, h + 0.036), (x + 0.046, y, h + 0.014)], 0.003, la, g)
    ce = mat('Cera', (0.86, 0.78, 0.6), 0.38, sss=0.6, radio=(1, 0.55, 0.25), sesc=0.012)
    torno([(0, 0.012), (0.0112, 0.012), (0.0112, 0.082), (0.0116, 0.092), (0.01, 0.095), (0.006, 0.0915), (0, 0.0905)], ce, (x, y, h), 32, g)
    tubo([(x, y, h + 0.09), (x + 0.0005, y, h + 0.097), (x + 0.002, y, h + 0.103)], 0.0009, mat('Pabilo', (0.02, 0.015, 0.01), 0.9), g)
    if vela:
        f, l = llama((x, y, h + 0.099), 0.034, energia, 11, vela)
        f.parent = g
        l.data.shadow_soft_size = 0.012
    return g

def cuadro(loc, esc=1.35):
    c = pieza('fancy_picture_frame_01', [], res='2k', centrar=False)
    c.location = loc
    c.scale = (esc,) * 3
    c.rotation_euler = (math.radians(-2.2), 0, 0)
    la = laton(0.4)
    return c

def alfombra(loc, tam, rot=0):
    x, y = tam
    m = tejido((0.2, 0.04, 0.036), 'quatrefoil_jacquard_fabric', 1.4, 1.0, 0.35, 0.5)
    m2 = tejido((0.42, 0.33, 0.2), 'poly_wool_herringbone', 3, 1, 0.2, 0.4)
    g = vacio('Alfombra', loc, (0, 0, rot))
    nx, ny = (60, 90)
    V = []
    C = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = (i / nx - 0.5, j / ny - 0.5)
            V.append((u * x + 0.006 * noise.noise(Vector((v * 4, 1, 0))), v * y, 0.007 + 0.006 * max(0, noise.noise(Vector((u * 3, v * 4, 2))))))
    C = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    o = malla('Alfombra', V, C, m, True)
    o.data.materials.append(m2)
    o.parent = g
    l = o.data.uv_layers.new(name='UV')
    for lo in o.data.loops:
        l.data[lo.index].uv = V[lo.vertex_index][:2]
    for p in o.data.polygons:
        a, b = (p.center.x / x, p.center.y / y)
        d = min((0.5 - abs(a)) * x, (0.5 - abs(b)) * y)
        p.material_index = 1 if 0.05 < d < 0.09 or d < 0.018 else 0
    q = o.modifiers.new('G', 'SOLIDIFY')
    q.thickness = 0.006
    r = random.Random(2)
    fl = mat('Fleco', (0.55, 0.47, 0.33), 0.95)
    for s in (-1, 1):
        for i in range(70):
            xx = (i / 69 - 0.5) * x * 0.99
            tubo([(xx, s * y / 2, 0.006), (xx + (r.random() - 0.5) * 0.012, s * (y / 2 + 0.025), 0.004), (xx + (r.random() - 0.5) * 0.025, s * (y / 2 + 0.05), 0.002)], 0.0017, fl, g, res=1)
    return g
SILLA = (-0.02, 2.36, -0.62)

def habitacion(encendida=None, energia=40, colgante=True, vela=None, energia_vela=14, silla=SILLA):
    R = arquitectura()
    R['mesa'] = mesa()
    cama((2.62, 3.86, 0))
    velador((1.5, 4.58, 0), vela, energia_vela)
    cuadro((-0.66, YF - 0.012, 1.8), 1.12)
    alfombra((0.62, 3.35, 0.0), (1.15, 1.9), 0.03)
    if silla:
        R['chaqueta'] = chaqueta('cuero', silla[:2] + (0,), silla[2], madera=pbr('dark_wood', '2k', 1.3, 0.6, tinte=(1.5, 1.05, 0.78), rug=0.8))
    vis = tejido((0.62, 0.6, 0.53), 'rough_linen', 3, 0.5, 0.05, 0.2, pasa=0.5)
    vy, vw, v0, v1 = VENT
    cortina(vy + vw / 2 - 0.1, vy + vw / 2 + 0.34, 0.1, v1 + 0.1, XI + 0.13, vis, 6, 0.032, 1)
    cortina(vy - vw / 2 - 0.34, vy - vw / 2 + 0.1, 0.1, v1 + 0.1, XI + 0.13, vis, 6, 0.032, 2)
    la = laton(0.35)
    tubo([(XI + 0.13, vy - vw / 2 - 0.45, v1 + 0.125), (XI + 0.13, vy + vw / 2 + 0.45, v1 + 0.125)], 0.01, la)
    for s in (-1, 1):
        torno([(0, -0.02), (0.014, -0.012), (0.018, 0), (0.012, 0.014), (0, 0.02)], la, (XI + 0.13, vy + s * (vw / 2 + 0.46), v1 + 0.125), 24, None, 1, (math.pi / 2, 0, 0))
    if colgante:
        R['lampara'] = quinque((MESA[0] + 0.03, MESA[1], 1.52), encendida, energia, cuelga=ALTO - 1.52 - 0.485)
    return R

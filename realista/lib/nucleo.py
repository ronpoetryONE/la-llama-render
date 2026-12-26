import bpy, os, json, math, random, hashlib, urllib.request
from mathutils import Vector, Matrix, Euler, noise

def _nv(p, **k):
    p = Vector(p)
    return Vector((noise.noise(p), noise.noise(p + Vector((31.416, -47.853, 12.793))), noise.noise(p + Vector((-77.13, 19.77, 63.31)))))
noise.noise_vector = _nv
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = os.path.join(RAIZ, 'recursos')
PLAN = json.load(open(os.path.join(RAIZ, 'plan.json')))
UA = {'User-Agent': 'Mozilla/5.0 animacion'}
LLAMA = (1.0, 0.42, 0.12)
SOL = (1.0, 0.62, 0.32)
FRIO = (0.32, 0.52, 1.0)
LUNA = (0.45, 0.6, 1.0)

def _bajar(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return dest
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = f'{dest}.{os.getpid()}.tmp'
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r, open(tmp, 'wb') as f:
                f.write(r.read())
            os.replace(tmp, dest)
            return dest
        except Exception as e:
            if i == 3:
                raise

def _ficha(n):
    p = _bajar(f'https://api.polyhaven.com/files/{n}', f'{REC}/fichas/{n}.json')
    return json.load(open(p))

def _res(d, res):
    return d[res] if res in d else d[sorted(d, key=lambda k: abs(int(k[:-1]) - int(res[:-1])))[0]]

def hdri(nombre, res='2k'):
    f = _res(_ficha(nombre)['hdri'], res)
    f = f.get('hdr') or f['exr']
    return _bajar(f['url'], f"{REC}/hdri/{os.path.basename(f['url'])}")

def modelo(nombre, res='1k', loc=(0, 0, 0), rot=(0, 0, 0), esc=1.0, col=None):
    f = _res(_ficha(nombre)['blend'], res)['blend']
    d = f'{REC}/modelos/{nombre}_{res}'
    b = _bajar(f['url'], f"{d}/{os.path.basename(f['url'])}")
    for k, v in f['include'].items():
        _bajar(v['url'], f'{d}/{k}')
    with bpy.data.libraries.load(b, link=False) as (a, t):
        t.objects = list(a.objects)
    padre = bpy.data.objects.new(nombre, None)
    (col or bpy.context.scene.collection).objects.link(padre)
    for o in t.objects:
        if o is None or o.type in ('CAMERA', 'LIGHT'):
            continue
        (col or bpy.context.scene.collection).objects.link(o)
        if o.parent is None:
            o.parent = padre
    for im in bpy.data.images:
        if im.source == 'FILE' and im.filepath.startswith('//') and (im.library is None):
            c = os.path.join(d, im.filepath[2:].replace('\\', '/'))
            if os.path.exists(c):
                im.filepath = c
    padre.location = loc
    padre.rotation_euler = rot
    padre.scale = (esc,) * 3
    return padre

def hijos(o):
    return [x for x in o.children_recursive]

def mallas(o):
    return [x for x in o.children_recursive if x.type == 'MESH']

def _img(path, datos=False):
    im = bpy.data.images.load(path, check_existing=True)
    if datos:
        im.colorspace_settings.name = 'Non-Color'
    return im

def pbr(nombre, res='2k', escala=1.0, relieve=1.0, desplaza=0.0, tinte=None, rug=1.0, caja=True):
    F = _ficha(nombre)
    M = bpy.data.materials.new(nombre)
    M.use_nodes = True
    N = M.node_tree
    b = N.nodes['Principled BSDF']
    out = N.nodes['Material Output']
    tc = N.nodes.new('ShaderNodeTexCoord')
    mp = N.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (escala,) * 3
    N.links.new(tc.outputs['Object' if caja else 'UV'], mp.inputs[0])

    def t(clave, datos, fmt):
        k = next((c for c in F if c.lower() == clave.lower()), None)
        if not k:
            return None
        f = _res(F[k], res)
        f = f.get(fmt) or f.get('jpg') or f.get('png') or f.get('exr')
        p = _bajar(f['url'], f"{REC}/texturas/{os.path.basename(f['url'])}")
        n = N.nodes.new('ShaderNodeTexImage')
        n.image = _img(p, datos)
        if caja:
            n.projection = 'BOX'
            n.projection_blend = 0.25
        N.links.new(mp.outputs[0], n.inputs[0])
        return n
    d = t('Diffuse', False, 'jpg')
    if d:
        s = d.outputs[0]
        if tinte:
            m = N.nodes.new('ShaderNodeMix')
            m.data_type = 'RGBA'
            m.blend_type = 'MULTIPLY'
            m.inputs[0].default_value = 1
            m.inputs[7].default_value = (*tinte, 1)
            N.links.new(s, m.inputs[6])
            s = m.outputs[2]
        N.links.new(s, b.inputs['Base Color'])
    r = t('Rough', True, 'jpg')
    if r:
        m = N.nodes.new('ShaderNodeMath')
        m.operation = 'MULTIPLY'
        m.inputs[1].default_value = rug
        m.use_clamp = True
        N.links.new(r.outputs[0], m.inputs[0])
        N.links.new(m.outputs[0], b.inputs['Roughness'])
    mt = t('Metal', True, 'jpg')
    if mt:
        N.links.new(mt.outputs[0], b.inputs['Metallic'])
    n = t('nor_gl', True, 'jpg')
    if n and relieve:
        nm = N.nodes.new('ShaderNodeNormalMap')
        nm.inputs[0].default_value = relieve
        N.links.new(n.outputs[0], nm.inputs[1])
        N.links.new(nm.outputs[0], b.inputs['Normal'])
    if desplaza:
        h = t('Displacement', True, 'png')
        if h:
            dn = N.nodes.new('ShaderNodeDisplacement')
            dn.inputs['Scale'].default_value = desplaza
            N.links.new(h.outputs[0], dn.inputs['Height'])
            N.links.new(dn.outputs[0], out.inputs['Displacement'])
            M.displacement_method = 'BOTH'
    return M

def mat(nombre='m', color=(0.5, 0.5, 0.5), rug=0.5, metal=0, **kw):
    M = bpy.data.materials.new(nombre)
    M.use_nodes = True
    b = M.node_tree.nodes['Principled BSDF']
    I = b.inputs
    I['Base Color'].default_value = (*color, 1)
    I['Roughness'].default_value = rug
    I['Metallic'].default_value = metal
    if 'trans' in kw:
        I['Transmission Weight'].default_value = kw['trans']
    if 'ior' in kw:
        I['IOR'].default_value = kw['ior']
    if 'sss' in kw:
        I['Subsurface Weight'].default_value = kw['sss']
        I['Subsurface Radius'].default_value = kw.get('radio', (1, 0.3, 0.15))
        I['Subsurface Scale'].default_value = kw.get('sesc', 0.02)
    if 'emision' in kw:
        I['Emission Color'].default_value = (*kw['emision'], 1)
        I['Emission Strength'].default_value = kw.get('fuerza', 1)
    if 'capa' in kw:
        I['Coat Weight'].default_value = kw['capa']
        I['Coat Roughness'].default_value = 0.05
    return M

def poner(o, m):
    for x in [o] if o.type == 'MESH' else mallas(o):
        x.data.materials.clear()
        x.data.materials.append(m)
    return o

def nueva(n_cuadros):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.frame_start = 1
    s.frame_end = n_cuadros
    s.render.fps = 24
    s.render.engine = 'CYCLES'
    c = s.cycles
    c.device = 'CPU'
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.02
    c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 8
    c.diffuse_bounces = 3
    c.glossy_bounces = 4
    c.transmission_bounces = 8
    c.volume_bounces = 0
    c.transparent_max_bounces = 12
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.sample_clamp_indirect = 6
    c.use_light_tree = True
    c.blur_glossy = 0.5
    s.render.use_persistent_data = True
    s.render.resolution_x = PLAN['ancho']
    s.render.resolution_y = PLAN['alto']
    s.render.resolution_percentage = 100
    s.view_settings.view_transform = 'AgX'
    for l in ('AgX - Medium High Contrast', 'Medium High Contrast'):
        try:
            s.view_settings.look = l
            break
        except TypeError:
            pass
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_depth = '16'
    w = bpy.data.worlds.new('Mundo')
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    random.seed(7)
    return s

def cielo(nombre=None, fuerza=1.0, giro=0.0, res='2k', color=(1, 1, 1), visible=True):
    w = bpy.context.scene.world
    N = w.node_tree
    bg = N.nodes['Background']
    bg.inputs[1].default_value = fuerza
    if nombre:
        e = N.nodes.new('ShaderNodeTexEnvironment')
        e.image = bpy.data.images.load(hdri(nombre, res), check_existing=True)
        tc = N.nodes.new('ShaderNodeTexCoord')
        mp = N.nodes.new('ShaderNodeMapping')
        mp.inputs['Rotation'].default_value = (0, 0, giro)
        m = N.nodes.new('ShaderNodeMix')
        m.data_type = 'RGBA'
        m.blend_type = 'MULTIPLY'
        m.inputs[0].default_value = 1
        m.inputs[7].default_value = (*color, 1)
        N.links.new(tc.outputs['Generated'], mp.inputs[0])
        N.links.new(mp.outputs[0], e.inputs[0])
        N.links.new(e.outputs[0], m.inputs[6])
        N.links.new(m.outputs[2], bg.inputs[0])
    else:
        bg.inputs[0].default_value = (*color, 1)
    w.cycles_visibility.camera = visible
    return bg

def luz(tipo, loc, energia, mira=(0, 0, 0), tam=0.5, color=(1, 1, 1), tam_y=None, angulo=None, mezcla=0.5):
    L = bpy.data.lights.new('Luz', tipo)
    L.energy = energia
    L.color = color
    if tipo == 'AREA':
        L.size = tam
        if tam_y:
            L.shape = 'RECTANGLE'
            L.size_y = tam_y
    elif tipo == 'SUN':
        L.angle = tam
    else:
        L.shadow_soft_size = tam
    if tipo == 'SPOT':
        L.spot_size = angulo or math.radians(40)
        L.spot_blend = mezcla
    o = bpy.data.objects.new('Luz', L)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

def camara(loc, mira, lente=35, foco=None, f=2.0):
    c = bpy.data.cameras.new('Camara')
    c.sensor_width = 36
    c.lens = lente
    c.clip_start = 0.005
    c.clip_end = 20000
    o = bpy.data.objects.new('Camara', c)
    s = bpy.context.scene
    s.collection.objects.link(o)
    s.camera = o
    o.location = loc
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = (Vector(mira) - Vector(loc)).to_track_quat('-Z', 'Y')
    o['mira'] = tuple(mira)
    if foco is not None:
        c.dof.use_dof = True
        c.dof.aperture_fstop = f
        c.dof.aperture_blades = 0
        if isinstance(foco, (int, float)):
            c.dof.focus_distance = foco
        elif isinstance(foco, (tuple, Vector)):
            c.dof.focus_distance = (Vector(foco) - Vector(loc)).length
        else:
            c.dof.focus_object = foco
    return o

def suave(t):
    t = max(0, min(1, t))
    return t * t * t * (t * (6 * t - 15) + 10)

def mezcla(a, b, t):
    return a + (b - a) * t if isinstance(a, (int, float)) else tuple((x + (y - x) * t for x, y in zip(a, b)))

def recorrido(cam, claves, respira=0.0, semilla=1, foco=True):
    n = bpy.context.scene.frame_end
    f0, f1 = (claves[0][0], claves[-1][0])
    usa = cam.data.dof.use_dof and (not cam.data.dof.focus_object)
    dist0 = cam.data.dof.focus_distance
    m0 = (Vector(cam['mira']) - cam.location).length
    prev = None
    for f in range(1, n + 1):
        k = 0
        while k < len(claves) - 2 and f > claves[k + 1][0]:
            k += 1
        a = claves[k]
        b = claves[min(k + 1, len(claves) - 1)]
        t = 0 if b[0] == a[0] else (f - a[0]) / (b[0] - a[0])
        t = max(0, min(1, t))
        t = 0.35 * t + 0.65 * suave(t) if len(claves) == 2 else suave(t)
        l = Vector(mezcla(a[1], b[1], t))
        m = Vector(mezcla(a[2], b[2], t))
        le = mezcla(a[3], b[3], t) if len(a) > 3 else None
        if respira:
            v = noise.noise_vector(Vector((f * 0.012, semilla * 7.3, 0))) * respira
            l = l + v
            m = m + noise.noise_vector(Vector((f * 0.015, semilla * 3.1, 5))) * respira
        cam.location = l
        q = (m - l).to_track_quat('-Z', 'Y')
        if prev is not None:
            q.make_compatible(prev)
        prev = q.copy()
        cam.rotation_quaternion = q
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_quaternion', frame=f)
        if le:
            cam.data.lens = le
            cam.data.keyframe_insert('lens', frame=f)
        if usa and foco:
            cam.data.dof.focus_distance = max(0.01, (m - l).length + dist0 - m0)
            cam.data.dof.keyframe_insert('focus_distance', frame=f)

def anima(dueno, ruta, claves, indice=-1):
    a0, a1 = (int(claves[0][0]), int(claves[-1][0]))
    for f in range(a0, a1 + 1):
        k = 0
        while k < len(claves) - 2 and f > claves[k + 1][0]:
            k += 1
        a, b = (claves[k], claves[min(k + 1, len(claves) - 1)])
        t = 0 if b[0] == a[0] else (f - a[0]) / (b[0] - a[0])
        v = mezcla(a[1], b[1], suave(t))
        if indice >= 0:
            getattr(dueno, ruta)[indice] = v
        else:
            setattr(dueno, ruta, v)
        dueno.keyframe_insert(ruta, index=indice, frame=f)

def parpadeo(luz_obj, base, amp=0.12, vel=0.35, semilla=0, n=None):
    for f in range(1, (n or bpy.context.scene.frame_end) + 1):
        v = noise.noise(Vector((f * vel * 0.25, semilla * 11.7, 0))) * 0.7 + noise.noise(Vector((f * vel * 0.7, semilla * 5.1, 3))) * 0.3
        luz_obj.data.energy = base * (1 + amp * v * 1.6)
        luz_obj.data.keyframe_insert('energy', frame=f)

def malla(nombre, verts, caras, m=None, liso=False, aristas=()):
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(verts, aristas, caras)
    me.update()
    o = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(o)
    if m:
        me.materials.append(m)
    if liso:
        me.shade_smooth()
    return o

def plano(tam=10, loc=(0, 0, 0), m=None, sub=1, tam_y=None):
    ty = tam_y or tam
    v = [((i / sub - 0.5) * tam, (j / sub - 0.5) * ty, 0) for j in range(sub + 1) for i in range(sub + 1)]
    c = [(j * (sub + 1) + i, j * (sub + 1) + i + 1, (j + 1) * (sub + 1) + i + 1, (j + 1) * (sub + 1) + i) for j in range(sub) for i in range(sub)]
    o = malla('Plano', v, c, m, True)
    o.location = loc
    return o

def caja(tam=(1, 1, 1), loc=(0, 0, 0), m=None, bisel=0.005):
    x, y, z = [t / 2 for t in tam]
    o = malla('Caja', [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
    o.location = loc
    if bisel:
        b = o.modifiers.new('Bisel', 'BEVEL')
        b.width = bisel
        b.segments = 3
    return o

def niebla(tam=(40, 40, 10), loc=(0, 0, 5), densidad=0.01, aniso=0.5, color=(1, 1, 1), variacion=0, altura=None):
    M = bpy.data.materials.new('Niebla')
    M.use_nodes = True
    N = M.node_tree
    N.nodes.remove(N.nodes['Principled BSDF'])
    v = N.nodes.new('ShaderNodeVolumeScatter')
    v.inputs['Color'].default_value = (*color, 1)
    v.inputs['Anisotropy'].default_value = aniso
    v.inputs['Density'].default_value = densidad
    N.links.new(v.outputs[0], N.nodes['Material Output'].inputs['Volume'])
    if variacion or altura:
        g = N.nodes.new('ShaderNodeNewGeometry')
        d = N.nodes.new('ShaderNodeValue')
        d.outputs[0].default_value = densidad
        s = d.outputs[0]

        def mul(a, b):
            m = N.nodes.new('ShaderNodeMath')
            m.operation = 'MULTIPLY'
            N.links.new(a, m.inputs[0])
            N.links.new(b, m.inputs[1])
            return m.outputs[0]
        if variacion:
            t = N.nodes.new('ShaderNodeTexNoise')
            t.inputs['Scale'].default_value = 0.35
            t.inputs['Detail'].default_value = 3
            N.links.new(g.outputs['Position'], t.inputs['Vector'])
            r = N.nodes.new('ShaderNodeMapRange')
            r.inputs[1].default_value = 0.35
            r.inputs[2].default_value = 0.7
            r.inputs[3].default_value = 1 - variacion
            r.inputs[4].default_value = 1 + variacion
            N.links.new(t.outputs[0], r.inputs[0])
            s = mul(s, r.outputs[0])
        if altura:
            x = N.nodes.new('ShaderNodeSeparateXYZ')
            N.links.new(g.outputs['Position'], x.inputs[0])
            r = N.nodes.new('ShaderNodeMapRange')
            r.interpolation_type = 'SMOOTHSTEP'
            r.inputs[1].default_value = 0
            r.inputs[2].default_value = altura
            r.inputs[3].default_value = 1
            r.inputs[4].default_value = 0
            N.links.new(x.outputs[2], r.inputs[0])
            s = mul(s, r.outputs[0])
        N.links.new(s, v.inputs['Density'])
    o = caja(tam, loc, M, 0)
    o.name = 'Niebla'
    o.visible_shadow = False
    bpy.context.scene.cycles.volume_step_rate = 4
    bpy.context.scene.cycles.volume_max_steps = 96
    return o

def polvo(n=400, centro=(0, 0, 1), tam=(2, 2, 2), radio=0.0012, deriva=(0.02, 0.01, 0.015), color=(1, 0.9, 0.75), fuerza=0, semilla=3):
    rnd = random.Random(semilla)
    m = mat('Mota', color, 0.6, emision=color, fuerza=fuerza)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1)
    base = bpy.context.object
    base.data.materials.append(m)
    v = [tuple((centro[i] + (rnd.random() - 0.5) * tam[i] for i in range(3))) for _ in range(n)]
    o = malla('Polvo', v, [])
    me = o.data
    F = bpy.context.scene.frame_end
    o.shape_key_add(name='Basis')
    k = o.shape_key_add(name='Deriva')
    for i, p in enumerate(v):
        q = noise.noise_vector(Vector(p) * 1.7) * 0.12
        k.data[i].co = Vector(p) + Vector(deriva) * (F / 24) * (0.4 + rnd.random()) + q
    k.value = 0
    k.keyframe_insert('value', frame=1)
    k.value = 1
    k.keyframe_insert('value', frame=F)
    kk = o.data.shape_keys.animation_data.action
    try:
        for fc in kk.layers[0].strips[0].channelbags[0].fcurves:
            for p in fc.keyframe_points:
                p.interpolation = 'LINEAR'
    except Exception:
        pass
    base.parent = o
    o.instance_type = 'VERTS'
    base.scale = (radio,) * 3
    o.show_instancer_for_render = False
    return o

def llama(loc=(0, 0, 0), alto=0.03, energia=6, semilla=0, encendida=None, viento=None, brillo=1.0):
    n = bpy.context.scene.frame_end
    a = alto
    M = bpy.data.materials.new('Llama')
    M.use_nodes = True
    N = M.node_tree
    N.nodes.remove(N.nodes['Principled BSDF'])
    out = N.nodes['Material Output']
    K = N.links.new

    def mt(op, x, y=None, z=None, sat=False):
        m = N.nodes.new('ShaderNodeMath')
        m.operation = op
        m.use_clamp = sat
        for j, v in enumerate((x, y, z)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                m.inputs[j].default_value = v
            else:
                K(v, m.inputs[j])
        return m.outputs[0]

    def val(v):
        q = N.nodes.new('ShaderNodeValue')
        q.outputs[0].default_value = v
        return q
    tc = N.nodes.new('ShaderNodeTexCoord')
    sx = N.nodes.new('ShaderNodeSeparateXYZ')
    K(tc.outputs['Object'], sx.inputs[0])
    vx, vy, vz = (val(0), val(0), val(1))
    t = mt('DIVIDE', mt('DIVIDE', sx.outputs[2], a), mt('MAXIMUM', vz.outputs[0], 0.02))
    t2 = mt('POWER', mt('MAXIMUM', t, 0), 1.8)
    X = mt('DIVIDE', mt('SUBTRACT', sx.outputs[0], mt('MULTIPLY', mt('MULTIPLY', t2, vx.outputs[0]), a)), a)
    Y = mt('DIVIDE', mt('SUBTRACT', sx.outputs[1], mt('MULTIPLY', mt('MULTIPLY', t2, vy.outputs[0]), a)), a)
    r = mt('SQRT', mt('ADD', mt('MULTIPLY', X, X), mt('MULTIPLY', Y, Y)))
    fc = N.nodes.new('ShaderNodeFloatCurve')
    K(t, fc.inputs[1])
    cu = fc.mapping.curves[0]
    cu.points[0].location = (0, 0.1)
    cu.points[1].location = (1, 0)
    for p in ((0.1, 0.4), (0.28, 0.54), (0.5, 0.42), (0.75, 0.2)):
        cu.points.new(*p)
    fc.mapping.update()
    R = mt('MULTIPLY', mt('MULTIPLY', fc.outputs[0], 0.34), mt('POWER', mt('MAXIMUM', vz.outputs[0], 0.001), 0.5))
    d = mt('SUBTRACT', 1, mt('DIVIDE', r, mt('MAXIMUM', R, 0.0001)), sat=True)
    d = mt('POWER', d, 1.15)
    dentro = mt('MULTIPLY', mt('GREATER_THAN', t, 0), mt('LESS_THAN', t, 1))
    d = mt('MULTIPLY', d, dentro)
    cr = N.nodes.new('ShaderNodeValToRGB')
    K(t, cr.inputs[0])
    e = cr.color_ramp.elements
    e[0].position = 0
    e[0].color = (0.05, 0.16, 1, 1)
    e[1].position = 1
    e[1].color = (1, 0.2, 0.02, 1)
    for p, c in ((0.12, (0.22, 0.2, 0.55, 1)), (0.24, (1, 0.36, 0.07, 1)), (0.5, (1, 0.52, 0.15, 1)), (0.8, (1, 0.36, 0.06, 1))):
        x = e.new(p)
        x.color = c
    fr = N.nodes.new('ShaderNodeValToRGB')
    K(t, fr.inputs[0])
    g = fr.color_ramp.elements
    g[0].color = (0.05,) * 3 + (1,)
    g[1].color = (0.5,) * 3 + (1,)
    for p, c in ((0.14, 0.3), (0.3, 0.75), (0.5, 1), (0.8, 0.85)):
        x = g.new(p)
        x.color = (c,) * 3 + (1,)
    em = N.nodes.new('ShaderNodeEmission')
    K(cr.outputs[0], em.inputs[0])
    K(mt('MULTIPLY', mt('MULTIPLY', d, fr.outputs[0]), 24 * brillo / a), em.inputs[1])
    K(em.outputs[0], out.inputs['Volume'])
    try:
        M.volume_intersection_method = 'ACCURATE'
    except Exception:
        pass
    sc = bpy.context.scene
    sc.cycles.volume_step_rate = min(sc.cycles.volume_step_rate, 1)
    sc.cycles.volume_max_steps = max(256, sc.cycles.volume_max_steps) if sc.cycles.volume_max_steps < 1024 else 1024
    o = caja((a * 0.9, a * 0.7, a * 1.02), (0, 0, 0), M, 0)
    o.name = 'Llama'
    for v in o.data.vertices:
        v.co.z += a * 0.51
    o.location = loc
    o.visible_shadow = False
    o.visible_diffuse = False
    L = luz('POINT', loc, energia, tam=a * 0.16, color=LLAMA)
    L.visible_glossy = False
    L.visible_camera = False
    L.visible_transmission = False
    L.parent = o
    L.location = (0, 0, a * 0.45)

    def curva(cl, f, por=1):
        if not cl:
            return por
        k = 0
        while k < len(cl) - 2 and f > cl[k + 1][0]:
            k += 1
        p, q = (cl[k], cl[min(k + 1, len(cl) - 1)])
        return mezcla(p[1], q[1], suave((f - p[0]) / max(1, q[0] - p[0])))
    for f in range(1, n + 1):
        z = curva(encendida, f)
        w = curva(viento, f, 0)
        nx = noise.noise(Vector((f * 0.055, 1, semilla * 4.7)))
        ny = noise.noise(Vector((f * 0.05, 9, semilla * 4.7)))
        nz = noise.noise(Vector((f * 0.08, 17, semilla * 4.7)))
        vx.outputs[0].default_value = 0.1 * nx + 0.34 * w
        vy.outputs[0].default_value = 0.08 * ny
        vz.outputs[0].default_value = max(0.0, z * (0.9 + 0.1 * nz - 0.25 * abs(w)))
        for q in (vx, vy, vz):
            q.outputs[0].keyframe_insert('default_value', frame=f)
        v = noise.noise(Vector((f * 0.09, semilla * 11.7, 0))) * 0.7 + noise.noise(Vector((f * 0.24, semilla * 5.1, 3))) * 0.3
        L.data.energy = energia * z * (1 + 0.18 * v)
        L.data.keyframe_insert('energy', frame=f)
    return (o, L)
LLAMA_Z = 0.088

def lampara(loc=(0, 0, 0), esc=1.0, energia=3, rot=0, semilla=0, encendida=None, viento=None, res='2k', asa=True, brillo=1.0):
    p = modelo('Lantern_01', res)
    for x in mallas(p):
        if 'glass' in x.name.lower():
            m = mat('VidrioFarol', (1, 1, 1), 0.03, trans=1, ior=1.12)
            poner(x, m)
            x.visible_shadow = False
    f, l = llama((0, 0, LLAMA_Z), 0.028, energia, semilla, encendida, viento, brillo)
    f.parent = p
    p.location = loc
    p.rotation_euler = (0, 0, rot)
    p.scale = (esc,) * 3
    return (p, f, l)

def agua(tam=400, loc=(0, 0, 0), color=(0.004, 0.008, 0.012), onda=0.02, escala=0.5, vel=0.25, rug=0.015, estela=None):
    M = mat('Agua', color, rug, ior=1.333)
    N = M.node_tree
    b = N.nodes['Principled BSDF']
    b.inputs['Specular IOR Level'].default_value = 0.5
    g = N.nodes.new('ShaderNodeNewGeometry')
    sal = None
    F = bpy.context.scene.frame_end
    for k, (e, h, v) in enumerate(((escala * 0.35, 1, 0.5), (escala * 1.6, 0.35, 1), (escala * 7, 0.06, 1.8))):
        t = N.nodes.new('ShaderNodeTexNoise')
        t.noise_dimensions = '4D'
        t.inputs['Scale'].default_value = e
        t.inputs['Detail'].default_value = 2
        N.links.new(g.outputs['Position'], t.inputs['Vector'])
        w = t.inputs['W']
        for f in (1, F):
            w.default_value = k * 5 + f / 24 * vel * v
            w.keyframe_insert('default_value', frame=f)
        m = N.nodes.new('ShaderNodeMath')
        m.operation = 'MULTIPLY'
        m.inputs[1].default_value = h
        N.links.new(t.outputs[0], m.inputs[0])
        if sal:
            a = N.nodes.new('ShaderNodeMath')
            a.operation = 'ADD'
            N.links.new(sal, a.inputs[0])
            N.links.new(m.outputs[0], a.inputs[1])
            sal = a.outputs[0]
        else:
            sal = m.outputs[0]
    if estela:
        tc = N.nodes.new('ShaderNodeTexCoord')
        tc.object = estela
        ln = N.nodes.new('ShaderNodeVectorMath')
        ln.operation = 'LENGTH'
        N.links.new(tc.outputs['Object'], ln.inputs[0])
        r = ln.outputs['Value']
        s1 = N.nodes.new('ShaderNodeMath')
        s1.operation = 'MULTIPLY_ADD'
        s1.inputs[1].default_value = 9
        for f in (1, F):
            s1.inputs[2].default_value = -f / 24 * 3.2
            s1.inputs[2].keyframe_insert('default_value', frame=f)
        N.links.new(r, s1.inputs[0])
        s2 = N.nodes.new('ShaderNodeMath')
        s2.operation = 'SINE'
        N.links.new(s1.outputs[0], s2.inputs[0])
        fa = N.nodes.new('ShaderNodeMapRange')
        fa.inputs[1].default_value = 1
        fa.inputs[2].default_value = 9
        fa.inputs[3].default_value = 0.1
        fa.inputs[4].default_value = 0
        N.links.new(r, fa.inputs[0])
        mm = N.nodes.new('ShaderNodeMath')
        mm.operation = 'MULTIPLY_ADD'
        N.links.new(s2.outputs[0], mm.inputs[0])
        N.links.new(fa.outputs[0], mm.inputs[1])
        N.links.new(sal, mm.inputs[2])
        sal = mm.outputs[0]
    bu = N.nodes.new('ShaderNodeBump')
    bu.inputs['Strength'].default_value = 1
    bu.inputs['Distance'].default_value = onda
    N.links.new(sal, bu.inputs['Height'])
    N.links.new(bu.outputs[0], b.inputs['Normal'])
    for f in N.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for p in f.keyframe_points:
            p.interpolation = 'LINEAR'
    return plano(tam, loc, M)

def _tabla(m, l, w, e, loc, rotz=0):
    o = caja((l, w, e), loc, m, 0.006)
    o.rotation_euler = (0, 0, rotz)
    return o

def bote(loc=(0, 0, 0), rumbo=0, largo=3.4, farol=True, energia=9, encendida=None, viento=None, mece=1.0, semilla=0):
    P = bpy.data.objects.new('Bote', None)
    bpy.context.scene.collection.objects.link(P)
    L = largo
    W = 0.62
    H = 0.46
    mf = pbr('weathered_brown_planks', '2k', 0.9, 1.0, tinte=(0.62, 0.52, 0.44))
    mi = pbr('weathered_brown_planks', '2k', 1.3, 1.0, tinte=(0.8, 0.68, 0.55))
    ns = 44
    nt = 7

    def sec(u):
        man = math.sin(math.pi * min(1, 0.3 + u * 0.7)) ** 0.72 if u > 0.29 else 0.8 + 0.2 * math.sin(math.pi * 0.5 * u / 0.29)
        man = man if u < 0.995 else 0
        return (max(0.004, W * man), -0.17 + 0.1 * u ** 4 + 0.03 * (1 - u) ** 3, 0.27 + 0.17 * u ** 2.4 + 0.05 * (1 - u) ** 2)

    def pt(u, q):
        w, z0, z1 = sec(u)
        a = q * math.pi * 0.5
        y = w * math.sin(a) ** 0.62
        z = z0 + (z1 - z0) * (1 - math.cos(a)) ** 0.85
        x = (u - 0.5) * L + 0.16 * (z - z0) / (z1 - z0) * max(0, (u - 0.6) / 0.4) ** 2
        return Vector((x, y, z))
    for lado in (1, -1):
        for k in range(nt):
            q0, q1 = (k / nt, (k + 1.16) / nt if k < nt - 1 else 1.0)
            V = []
            C = []
            for i in range(ns + 1):
                u = i / ns
                A = pt(u, q0)
                B = pt(u, q1)
                nrm = Vector((0, B.z - A.z, -(B.y - A.y))).normalized() if (B - A).length > 0.0001 else Vector((0, 1, 0))
                A = A + nrm * 0.012
                V += [(A.x, A.y * lado, A.z), (B.x, B.y * lado, B.z)]
            for i in range(ns):
                a = i * 2
                C.append((a, a + 2, a + 3, a + 1) if lado > 0 else (a, a + 1, a + 3, a + 2))
            o = malla('Traca', V, C, mf, True)
            so = o.modifiers.new('S', 'SOLIDIFY')
            so.thickness = 0.014
            so.offset = 0
            be = o.modifiers.new('B', 'BEVEL')
            be.width = 0.003
            be.segments = 2
            o.parent = P
        cv = bpy.data.curves.new('Regala', 'CURVE')
        cv.dimensions = '3D'
        sp = cv.splines.new('POLY')
        sp.points.add(ns)
        cv.bevel_depth = 0.02
        cv.bevel_resolution = 3
        for i in range(ns + 1):
            p = pt(i / ns, 1)
            sp.points[i].co = (p.x, (p.y + 0.006) * lado, p.z + 0.004, 1)
        o = bpy.data.objects.new('Regala', cv)
        bpy.context.scene.collection.objects.link(o)
        cv.materials.append(mi)
        o.parent = P
    for u, an in ((0.16, 0.24), (0.47, 0.22), (0.76, 0.2)):
        w, _, zt = sec(u)
        o = _tabla(mi, an, w * 1.86, 0.026, ((u - 0.5) * L, 0, 0.15 + 0.05 * u))
        o.parent = P
    for i in range(16):
        u = 0.06 + 0.055 * i
        w, z0, _ = sec(u)
        o = caja((0.024, w * 1.25, 0.02), ((u - 0.5) * L, 0, z0 + 0.075), mi, 0.004)
        o.parent = P
    for j in (-1.5, -0.5, 0.5, 1.5):
        o = caja((L * 0.7, 0.15, 0.014), (-0.05 * L, j * 0.165, -0.075), mi, 0.004)
        o.rotation_euler = (0, 0, j * 0.004)
        o.parent = P
    w, z0, z1 = sec(0)
    o = caja((0.03, w * 1.88, z1 - z0), (-0.5 * L + 0.005, 0, (z0 + z1) / 2), mf, 0.006)
    o.parent = P
    pr = pt(1, 1)
    pb = pt(1, 0)
    d = pr - pb
    o = caja((0.05, 0.045, d.length + 0.12), tuple((pr + pb) / 2 + Vector((0.012, 0, 0.02))), mf, 0.012)
    o.rotation_euler = (0, math.atan2(d.x, d.z), 0)
    o.parent = P
    F = (None, None, None)
    if farol:
        x0 = 0.4 * L
        z0 = 0.3
        hierro = mat('Hierro', (0.035, 0.032, 0.03), 0.62, 0.9)
        cv = bpy.data.curves.new('Gancho', 'CURVE')
        cv.dimensions = '3D'
        cv.bevel_depth = 0.009
        cv.bevel_resolution = 4
        cv.materials.append(hierro)
        sp = cv.splines.new('POLY')
        pts = [Vector((x0, 0, z0 - 0.25 + k * 0.05)) for k in range(18)] + [Vector((x0 + 0.17 - 0.17 * math.cos(t), 0, z0 + 0.6 + 0.17 * math.sin(t))) for t in [math.pi * k / 22 for k in range(1, 22)]] + [Vector((x0 + 0.34, 0, z0 + 0.57)), Vector((x0 + 0.352, 0, z0 + 0.555)), Vector((x0 + 0.37, 0, z0 + 0.56)), Vector((x0 + 0.378, 0, z0 + 0.58))]
        sp.points.add(len(pts) - 1)
        for p, q in zip(sp.points, pts):
            p.co = (*q, 1)
        o = bpy.data.objects.new('Gancho', cv)
        bpy.context.scene.collection.objects.link(o)
        o.parent = P
        g = bpy.data.objects.new('Pivote', None)
        bpy.context.scene.collection.objects.link(g)
        g.parent = P
        g.location = (x0 + 0.355, 0, z0 + 0.565)
        F = lampara((0, 0, -0.292), energia=energia, encendida=encendida, viento=viento, rot=0.4, semilla=semilla)
        F[0].parent = g
        for f in range(1, bpy.context.scene.frame_end + 1, 2):
            g.rotation_euler = (math.sin(f * 0.085 + semilla) * 0.045 * mece, math.sin(f * 0.071 + 2 + semilla) * 0.05 * mece, 0)
            g.keyframe_insert('rotation_euler', frame=f)
    P.location = loc
    P.rotation_euler = (0, 0, rumbo)
    if mece:
        for f in range(1, bpy.context.scene.frame_end + 1, 2):
            P.rotation_euler = (math.sin(f * 0.035 + semilla) * 0.018 * mece, math.sin(f * 0.027 + 1 + semilla) * 0.01 * mece, rumbo + math.sin(f * 0.011) * 0.02 * mece)
            P.keyframe_insert('rotation_euler', frame=f)
    return (P,) + tuple(F)

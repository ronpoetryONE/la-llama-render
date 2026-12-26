import P39
from P39 import *
from cosas import *

def mecanismo(e, marcha):
    n = e.n
    MU = [P39.piezas(c) for c in CARAS]
    pos = MU[0][1]
    col = [bpy.data.collections.new(f'Nivel{k}') for k in range(NIV)]
    mallas_ = {}
    for k, c in enumerate(col):
        for me, loc, g, v in MU[k % 3][0]:
            if k < 3:
                mallas_.setdefault(me.name.split('.')[0], []).append(me)
            o = bpy.data.objects.new(me.name, me)
            c.objects.link(o)
            o.location = loc
            o.rotation_euler.z = g
            if v in ('volante', 'espiral'):
                am = 1.25 if v == 'volante' else 0.35
                for f in range(1, n + 1):
                    o.rotation_euler.z = am * math.sin(math.radians(e.curva(marcha, f)) * 5)
                    o.keyframe_insert('rotation_euler', index=2, frame=f)
                e._lin(o)
            elif v:
                for f in range(1, n + 1):
                    o.rotation_euler.z = g + v * math.radians(e.curva(marcha, f))
                    o.keyframe_insert('rotation_euler', index=2, frame=f)
                e._lin(o)
        for j in (0, 2):
            if k + 1 < NIV and (j == 0 or k < 5):
                q = bpy.data.objects.new('Dentro', None)
                q.instance_type = 'COLLECTION'
                q.instance_collection = col[k + 1]
                c.objects.link(q)
                q.location = (*pos[j], HUNDE)
                q.scale = (S,) * 3
                q.rotation_euler.z = GIRO + j * 0.9
    M = Matrix.Rotation(GIRO, 2) * S
    c2 = (Matrix.Identity(2) - M).inverted() @ Vector((pos[0][0], pos[0][1]))
    return (col[0], Vector((c2.x, c2.y, HUNDE / (1 - S))), mallas_)

def caja_reloj(padre):
    oro = metal('OroCaja', (0.9, 0.62, 0.26), 0.12, (0.12, 0.06, 0.02), 0.4, None)
    cj = P39.torno('Caja', [(1.12, -0.16), (1.12, 0.06), (1.135, 0.085), (1.17, 0.1), (1.22, 0.1), (1.27, 0.07), (1.3, 0.0), (1.29, -0.12), (1.22, -0.25), (0, -0.27)], oro, 200)
    cj.parent = padre
    return (cj, oro)

def mundo_grande(e, col, fijo, centro, caida):
    s = e.s
    r = bpy.data.objects.new('Raiz', None)
    s.collection.objects.link(r)
    r.location = centro
    m = bpy.data.objects.new('Mundo', None)
    s.collection.objects.link(m)
    m.instance_type = 'COLLECTION'
    m.instance_collection = col
    m.parent = r
    m.location = -fijo
    caja_reloj(m)
    L = math.log(1 / S)
    for f in range(1, e.n + 1):
        t = e.curva(caida, f)
        r.scale = (0.74 * math.exp(L * t),) * 3
        r.rotation_euler.z = -GIRO * t + 1.95
        r.keyframe_insert('scale', frame=f)
        r.keyframe_insert('rotation_euler', index=2, frame=f)
    e._lin(r)
    c = Vector(centro)
    [setattr(q, 'visible_camera', False) for q in (luz('AREA', tuple(c + Vector((-2.3, 2.6, 1.7))), 300, tuple(c), 1.5, (1, 0.74, 0.46), tam_y=0.8), luz('AREA', tuple(c + Vector((2.6, 1.2, 2.4))), 30, tuple(c), 1.6, (0.5, 0.7, 1)), luz('AREA', tuple(c + Vector((0.4, -2.2, 2.6))), 12, tuple(c), 1.2, (1, 0.8, 0.6)))]
    return r

def bolsillo(e, col, loc, rot=0, k=0.04):
    s = e.s
    r = bpy.data.objects.new('Bolsillo', None)
    s.collection.objects.link(r)
    r.location = Vector(loc) + Vector((0, 0, 0.27 * k))
    r.scale = (k,) * 3
    r.rotation_euler.z = math.radians(rot)
    m = bpy.data.objects.new('MundoB', None)
    s.collection.objects.link(m)
    m.instance_type = 'COLLECTION'
    m.instance_collection = col
    m.parent = r
    cj, oro = caja_reloj(r)
    b = bpy.data.objects.new('Bisagra', None)
    s.collection.objects.link(b)
    b.parent = r
    b.location = (0, 1.27, 0.09)
    t = P39.torno('Tapa', [(0, 0.2), (0.6, 0.17), (1.0, 0.1), (1.22, 0.03), (1.29, 0.0), (1.28, -0.02), (1.0, 0.05), (0.6, 0.12), (0, 0.15)], oro, 160)
    t.parent = b
    t.location = (0, -1.27, 0.02)
    t2 = P39.torno('Corona', [(0, 0.0), (0.09, 0.0), (0.09, 0.16), (0.17, 0.18), (0.17, 0.4), (0.12, 0.44), (0, 0.45)], oro, 40)
    t2.rotation_euler = (math.pi / 2, 0, 0)
    t2.parent = r
    t2.location = (0, -1.27, -0.05)
    ar = bpy.data.curves.new('Aro', 'CURVE')
    ar.dimensions = '3D'
    ar.bevel_depth = 0.045
    ar.materials.append(oro)
    sp = ar.splines.new('POLY')
    sp.points.add(39)
    sp.use_cyclic_u = True
    for i, p in enumerate(sp.points):
        a = i * math.tau / 40
        p.co = (0.27 * math.cos(a), -1.92 + 0.27 * math.sin(a), -0.05, 1)
    o = bpy.data.objects.new('Aro', ar)
    s.collection.objects.link(o)
    o.parent = r
    return (r, b)

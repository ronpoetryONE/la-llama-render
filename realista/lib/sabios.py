from pano import *
from guante import Guante, forrar, cuero

def _tela(nombre, c1, c2, k=4300, rug=0.88, relieve=0.55, sucio=None):
    M = mat(nombre, c1, rug)
    N = M.node_tree
    R = Red(N)
    b = N.nodes['Principled BSDF']
    at = R.nodo('ShaderNodeAttribute', attribute_name='reposo')
    V = at.outputs['Vector']
    x = R.nodo('ShaderNodeSeparateXYZ')
    R.une(V, x.inputs[0])
    X, Y = (x.outputs[0], x.outputs[1])
    zz = R.m('ABSOLUTE', R.m('SINE', R.m('MULTIPLY', X, k * 0.5)))
    a = R.m('SINE', R.m('ADD', R.m('MULTIPLY', Y, k * 1.25), R.m('MULTIPLY', zz, 2.4)))
    h = R.m('ADD', R.m('MULTIPLY', a, 0.5), R.m('ADD', R.m('MULTIPLY', zz, 0.7), R.m('MULTIPLY', R.ruido(V, 1500, 3), 0.7)))
    mx = R.nodo('ShaderNodeMix', data_type='RGBA')
    R.une(R.rango(h, -0.2, 1.2, 1, 0), mx.inputs[0])
    mx.inputs[6].default_value = (*c1, 1)
    mx.inputs[7].default_value = (*c2, 1)
    sal = mx.outputs[2]
    if sucio:
        m2 = R.nodo('ShaderNodeMix', data_type='RGBA')
        d = R.m('MULTIPLY', R.rango(R.m('ADD', Y, R.m('MULTIPLY', R.ruido(V, 30, 4), 0.1)), 0.085, 0.2), R.rango(R.ruido(V, 70, 5), 0.32, 0.62, 0.25, 1))
        R.une(R.m('MAXIMUM', d, R.rango(R.ruido(V, 24, 5), 0.6, 0.78, 0, 0.6)), m2.inputs[0])
        R.une(sal, m2.inputs[6])
        m2.inputs[7].default_value = (*sucio, 1)
        sal = m2.outputs[2]
    R.une(sal, b.inputs['Base Color'])
    bu = R.nodo('ShaderNodeBump')
    bu.inputs['Distance'].default_value = 0.00035
    bu.inputs['Strength'].default_value = relieve
    R.une(h, bu.inputs['Height'])
    R.une(bu.outputs[0], b.inputs['Normal'])
    b.inputs['Sheen Weight'].default_value = 0.18
    b.inputs['Specular IOR Level'].default_value = 0.18
    return M

class Sabio(Guante):

    def _bordado(g, brillo=1.0):
        pass

def _hacer(e, m, **k):
    g = Sabio(e.s, e.n, **k)
    g.e = e
    e.__dict__.setdefault('guantes', []).append(g)
    g.o.data.materials[0] = forrar(m, g.vbr, (0.05, 0.035, 0.022), (1, 0.55, 0.25))
    for L, q in zip(g.estrella, (0.55, 0.45, 0.8)):
        L.data.energy *= q
    return g

def blanco(e, **k):
    k.setdefault('nombre', 'Blanco')
    k.setdefault('puntadas', 0.03)
    k.setdefault('luz_e', 0.07)
    return _hacer(e, _tela('Algodon', (0.4, 0.385, 0.345), (0.17, 0.16, 0.14)), **k)

def jardinero(e, **k):
    k.setdefault('nombre', 'Jardinero')
    k.setdefault('esc', 1.1)
    k.setdefault('puntadas', 0.03)
    k.setdefault('luz_e', 0.07)
    return _hacer(e, _tela('Lona', (0.17, 0.15, 0.072), (0.065, 0.058, 0.026), 2600, 0.92, 0.9, (0.045, 0.026, 0.014)), **k)

def fina(e, **k):
    k.setdefault('nombre', 'Fina')
    k.setdefault('esc', 0.97)
    k.setdefault('puntadas', 0.03)
    k.setdefault('luz_e', 0.07)
    return _hacer(e, cuero((0.115, 0.016, 0.018), 0.36), **k)

def calibre(e, g, claves=None, reposo=None, t_deja=None, giro=-8, baja=(0.006, -0.012, -0.085)):
    from cosas import bronce
    s = e.s
    la = bronce(0.22, (0.8, 0.58, 0.24))
    C = bpy.data.objects.new('Calibre', None)
    s.collection.objects.link(C)
    mk = mat('Marca', (0.02, 0.015, 0.01), 0.6)
    for q in (caja((0.0016, 0.007, 0.115), (0, 0, 0.0575), la, 0.0004), caja((0.03, 0.006, 0.004), (0.015, 0, 0.002), la, 0.0008), caja((0.026, 0.006, 0.004), (0.013, 0, 0.05), la, 0.0008), caja((0.01, 0.0085, 0.018), (0, 0, 0.056), la, 0.0012)):
        q.parent = C
    for i in range(24):
        q = caja((0.0004, 0.0005, 0.0004), (0, 0, 0), mk, 0)
        q.scale = (3.2 if i % 5 == 0 else 2, 1, 1)
        q.parent = C
        q.location = (0, -0.0037, 0.004 + i * 0.0045)
    for f in range(1, e.n + 1):
        y = Vector(g.yema(f))
        u = suave(min(1, max(0, (f - e.f(t_deja)) / 7))) if t_deja else 0
        C.location = (y + Vector(baja)).lerp(Vector(reposo or (0, 0, 0)), u)
        C.rotation_euler = (u * math.pi / 2, math.radians(4 * math.sin(f * 0.09)) * (1 - u), math.radians(giro) * (1 - u) + u * 1.1)
        C.keyframe_insert('location', frame=f)
        C.keyframe_insert('rotation_euler', frame=f)
    e._lin(C)
    return C

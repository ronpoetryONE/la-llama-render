from espejo import *

def vapor(loc, alto, ancho, n, mira, fuerza=0.55, color=(1, 0.93, 0.82), semilla=0, vel=0.045, capas=2):
    out = []
    for k in range(capas):
        M = bpy.data.materials.new('Vapor')
        M.use_nodes = True
        N = M.node_tree
        N.nodes.remove(N.nodes['Principled BSDF'])
        R = Red(N)
        tc = R.nodo('ShaderNodeTexCoord')
        sx = R.nodo('ShaderNodeSeparateXYZ')
        R.une(tc.outputs['Object'], sx.inputs[0])
        x = R.m('DIVIDE', sx.outputs[0], ancho)
        z = R.m('DIVIDE', sx.outputs[2], alto)
        t = N.nodes.new('ShaderNodeValue').outputs[0]
        for f in range(1, n + 1, max(1, n // 40)):
            t.default_value = f / 24 * vel
            t.keyframe_insert('default_value', frame=f)
        t.default_value = n / 24 * vel
        t.keyframe_insert('default_value', frame=n)

        def coord(ex, ez, w):
            c = R.nodo('ShaderNodeCombineXYZ')
            R.une(R.m('MULTIPLY', sx.outputs[0], ex), c.inputs[0])
            R.une(R.m('MULTIPLY', R.m('SUBTRACT', sx.outputs[2], t), ez), c.inputs[2])
            c.inputs[1].default_value = w
            return c.outputs[0]
        onda = R.m('SUBTRACT', R.ruido(coord(4 / ancho * 0.25, 1.6 / alto, semilla * 3.1 + k * 7), 1, 2), 0.5)
        xx = R.m('ADD', x, R.m('MULTIPLY', onda, R.m('MULTIPLY', R.rango(z, 0, 0.6, 0.15, 1.5), 1)))
        an = R.rango(z, 0, 1, 0.16, 0.42, False)
        perfil = R.rango(R.m('ABSOLUTE', xx), 0, an, 1, 0)
        wx = R.nodo('ShaderNodeCombineXYZ')
        R.une(R.m('MULTIPLY', xx, 5.5), wx.inputs[0])
        R.une(R.m('MULTIPLY', R.m('SUBTRACT', sx.outputs[2], t), 2.6 / alto), wx.inputs[2])
        wx.inputs[1].default_value = semilla * 1.7 + k * 3
        hu = R.rango(R.ruido(wx.outputs[0], 1, 4), 0.44, 0.72)
        a = R.m('MULTIPLY', R.m('MULTIPLY', perfil, hu), R.m('MULTIPLY', R.rango(z, 0.0, 0.12), R.rango(z, 0.45, 1, 1, 0)))
        a = R.m('MULTIPLY', a, fuerza, sat=True)
        e = R.nodo('ShaderNodeEmission')
        e.inputs[0].default_value = (*color, 1)
        tr = R.nodo('ShaderNodeBsdfTransparent')
        mx = R.nodo('ShaderNodeMixShader')
        R.une(a, mx.inputs[0])
        R.une(tr.outputs[0], mx.inputs[1])
        R.une(e.outputs[0], mx.inputs[2])
        R.une(mx.outputs[0], N.nodes['Material Output'].inputs['Surface'])
        o = malla('Vapor', [(-ancho / 2, 0, 0), (ancho / 2, 0, 0), (ancho / 2, 0, alto), (-ancho / 2, 0, alto)], [(0, 1, 2, 3)], M)
        d = Vector(mira) - Vector(loc)
        o.location = Vector(loc) + Vector((0, (k - 0.5) * 0.01, 0))
        o.rotation_euler = (0, 0, math.atan2(d.y, d.x) + math.pi / 2 + (k - 0.5) * 0.5)
        o.visible_shadow = False
        o.visible_diffuse = False
        out.append((o, e))
    return out

from cosas import *

class Flexo:

    def __init__(q, e, loc, giro=0, k=1.0, energia=14, alcance=1.0):
        s = e.s
        q.e = e
        la = bronce(0.2, (0.8, 0.57, 0.24))
        es = mat('Esmalte', (0.018, 0.035, 0.03), 0.22, capa=0.8)
        N = lambda n, p=None, l=(0, 0, 0): q._n(n, p, l)
        q.base = N('FlexoBase', None, loc)
        q.base.rotation_euler.z = math.radians(giro)
        q.base.scale = (k,) * 3

        def pon(o, p, l=(0, 0, 0), r=(0, 0, 0)):
            o.parent = p
            o.location = l
            o.rotation_euler = r
            return o
        pon(torno([(0, 0), (0.052, 0), (0.054, 0.004), (0.05, 0.011), (0.03, 0.016), (0.012, 0.02), (0.008, 0.03), (0.008, 0.05), (0, 0.052)], es, 64, 'Pie'), q.base)
        q.j1 = N('J1', q.base, (0, 0, 0.05))
        q.j2 = N('J2', q.j1, (0, 0, 0.185))
        q.j3 = N('J3', q.j2, (0, 0, 0.17))
        for j in (q.j1, q.j2, q.j3):
            pon(torno([(0, -0.013), (0.0085, -0.013), (0.0095, -0.009), (0.0095, 0.009), (0.0085, 0.013), (0, 0.013)], la, 32, 'Rotula'), j, (0, 0, 0), (math.pi / 2, 0, 0))
        for j, L in ((q.j1, 0.185), (q.j2, 0.17)):
            for y in (-0.0075, 0.0075):
                pon(caja((0.005, 0.0022, L), (0, 0, 0), la, 0.0008), j, (0, y, L / 2))
            P = [(0.0125 + 0.0032 * math.cos(a), 0.0032 * math.sin(a), 0.03 + L * 0.55 * a / (math.tau * 26)) for a in np.linspace(0, math.tau * 26, 420)]
            pon(hilo(e, P, 0.0006, (0.5, 0.5, 0.48), 0, 'Muelle'), j)
        pan = torno([(0.0, -0.012), (0.016, -0.012), (0.018, 0.004), (0.02, 0.022), (0.034, 0.05), (0.052, 0.082), (0.0535, 0.084), (0.0515, 0.082), (0.033, 0.0505), (0.0185, 0.024), (0.0, 0.02)], es, 72, 'Pantalla')
        pan.data.materials.append(mat('Dentro', (0.8, 0.74, 0.6), 0.3))
        for p_ in pan.data.polygons:
            p_.material_index = 1 if p_.normal.dot(Vector((p_.center.x, p_.center.y, 0))) < 0 and p_.center.z > 0.022 else 0
        q.cab = N('Cabeza', q.j3)
        q.cab.rotation_euler = (0, math.radians(120), 0)
        pon(pan, q.cab)
        q.vid = mat('Bombilla', (1, 1, 1), 0.0, trans=1, ior=1.05)
        b = pon(torno([(0, 0.018), (0.008, 0.022), (0.0095, 0.03), (0.0155, 0.044), (0.0165, 0.053), (0.013, 0.063), (0.006, 0.068), (0, 0.069)], q.vid, 40, 'Bombilla'), q.cab)
        b.visible_shadow = False
        q.nudo = nudo(e, (0, 0, 0.05), 0.01, (math.pi / 2, 0, 0), 2, q.cab)
        q.fil = q.nudo.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        q.nudo.visible_shadow = False
        q.L = luz('SPOT', (0, 0, 0), 0, (0, 0, -1), 0.016, (1, 0.66, 0.34), angulo=math.radians(62), mezcla=0.35)
        q.L.parent = q.cab
        q.L.location = (0, 0, 0.056)
        q.L.rotation_euler = (math.pi, 0, 0)
        q.L.visible_camera = False
        q.P = luz('POINT', (0, 0, 0), 0, tam=0.01, color=(1, 0.66, 0.34))
        q.P.parent = q.cab
        q.P.location = (0, 0, 0.05)
        q.P.visible_camera = False
        for o in (q.L, q.P):
            o.visible_transmission = False
            o.visible_glossy = False
        from efectos_a import haz
        q.haz = haz((0, 0, 0), (0, 0, alcance), 0.036, 0.036 + alcance * 0.5, (1, 0.62, 0.3), 1.0, 0.6)
        q.haz.parent = q.cab
        q.haz.location = (0, 0, 0.078)
        q.haz.rotation_euler = (0, 0, 0)
        T = q.haz.data.materials[0].node_tree
        m = next((n for n in T.nodes if n.type == 'EMISSION')).inputs[1].links[0].from_node
        q.hf = m.inputs[1]
        q.energia = energia

    def _n(q, n, p, l):
        o = bpy.data.objects.new(n, None)
        q.e.s.collection.objects.link(o)
        o.parent = p
        o.location = l
        return o

    def brilla(q, claves, haz_=0.1):
        c = lambda k: [(z[0], z[1] * k, *z[2:]) for z in claves]
        q.e.valor(q.L.data, 'energy', c(q.energia))
        q.e.valor(q.P.data, 'energy', c(q.energia * 0.007))
        q.e.valor(q.fil, 'default_value', c(4.5))
        q.e.valor(q.hf, 'default_value', c(haz_))

    def posa(q, claves):
        e = q.e
        for i, (o, ax, sg) in enumerate(((q.base, 2, 1), (q.j1, 1, 1), (q.j2, 1, 1), (q.cab, 1, 1))):
            K = [(c[0], c[1 + i], *c[5:]) for c in claves]
            for f in range(1, e.n + 1):
                o.rotation_euler[ax] = math.radians(e.curva(K, f))
                o.keyframe_insert('rotation_euler', index=ax, frame=f)
            e._lin(o)

from nucleo import *
import busto as B
AJUSTES=dict(muestras=56,paso=2)
CRUJE=11; ABRE=27     # se agrieta con «hecho» (13) y se abre con «partes que se pueden separar» (31 a 51)
SONIDOS=[(CRUJE,'v2_piedra_golpe',.11),(ABRE,'v2_marmol_roce',.12,'largo')]
def esquirlas(piezas,padre,n,m,semilla=2,lejos=.45):
    """Lascas de marmol que se desprenden de los cantos y flotan con cada pieza, mas despacio cuanto mas grandes."""
    r=random.Random(semilla); F=bpy.context.scene.frame_end; formas=[]
    for k in range(6):
        v=[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]; v=[tuple(c*r.uniform(.35,1.1)+r.uniform(-.2,.2) for c in p) for p in v]
        me=bpy.data.meshes.new('Lasca'); me.from_pydata(v,[],[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]); me.materials.append(m); formas.append(me)
    for i in range(n):
        o0=r.choice(piezas); e=[x for x in o0.data.edges if False]; me=o0.data; borde=o0.get('_b')
        if borde is None:
            c={}
            for p in me.polygons:
                for a in p.edge_keys: c[a]=c.get(a,0)+1
            borde=[a[0] for a,q in c.items() if q==1]; o0['_b']=borde
        v=me.vertices[r.choice(list(borde))]; p0=Vector(o0['casa'])+v.co-v.normal*r.uniform(.002,.015); o=bpy.data.objects.new('Lasca',r.choice(formas)); bpy.context.scene.collection.objects.link(o); o.parent=padre
        t=r.random(); o.scale=[(.0008+.0042*t**5)*r.uniform(.5,1.3) for _ in range(3)]; d=(Vector(o0['afuera'])*r.uniform(.03,.13)+Vector((r.gauss(0,.02),r.gauss(0,.02),r.gauss(.0,.022)))); g=[r.uniform(-1,1)*2.2 for _ in range(3)]
        ini=CRUJE if r.random()<.35 else ABRE+r.randint(-4,16)
        if r.random()<lejos: d=Vector((r.uniform(.12,.95),r.uniform(-.25,.35),r.gauss(.02,.10))); d.rotate(Euler((0,0,-.62))); o.scale=[c*r.uniform(1.2,2.6) for c in o.scale]; ini=ABRE+r.randint(-6,10)     # las que se van de verdad, hacia donde mira el rostro
        for f in range(1,F+1,3):
            u=max(0,(f-ini)/(F-ini)); u=1-(1-u)**1.7 if u<1 else 1; u=u if f>ini else 0
            o.location=p0+d*u; o.rotation_euler=[a*u for a in g]; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
def construir(s,n):
    # El busto se abre como una flor de piedra. Dentro no hay nadie: solo se ve pasar la luz.
    P,z=B.fragmentos(n=24,semilla=4,grosor=.013,rot=(0,0,.62))
    r=random.Random(5); extra=[r.uniform(.75,1.35) for _ in z]
    for f in range(1,n+1):
        t=max(0,(f-ABRE)/(n-ABRE)); a=t*t*(3-2*t)*.6+t*.4 if t else 0; cr=1-(1-max(0,min(1,(f-CRUJE)/5)))**3       # un crujido seco, una pausa, y se abre flotando
        def d(o,i):
            h=o['casa'][2]; pie=.0 if h<.09 else min(1,(h-.09)/.10); return (.0055*cr+.0555*a*extra[i])*pie
        def g(o,i):
            h=o['casa'][2]; return (.34*a*extra[i])*(0 if h<.09 else 1)
        B.explotar(z,f,d,g)
    esquirlas(z,P,760,B.roca((.62,.61,.60)))
    # Contraluz de luna alta por detras a la izquierda, filo a la derecha, relleno muy bajo.
    luz('AREA',(-1.25,.15,.95),62,(0,0,.34),.28,(.72,.84,1.0))
    luz('AREA',(.75,1.5,.95),52,(0,0,.33),.45,(.42,.60,1.0))
    luz('AREA',(-.5,-2.0,.5),1.3,(0,0,.32),.9,(.5,.68,1.0))
    fondo=mat('Fondo',(0,0,0),1); N=fondo.node_tree; N.nodes.remove(N.nodes['Principled BSDF']); e=N.nodes.new('ShaderNodeEmission'); tc=N.nodes.new('ShaderNodeTexCoord'); mp=N.nodes.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=(-.30,-.02,0); mp.inputs['Scale'].default_value=(.42,.75,1); gr=N.nodes.new('ShaderNodeTexGradient'); gr.gradient_type='SPHERICAL'; cr=N.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation='EASE'; cr.color_ramp.elements[0].color=(.0012,.002,.004,1); cr.color_ramp.elements[1].color=(.020,.036,.066,1)
    K=N.links.new; K(tc.outputs['Object'],mp.inputs[0]); K(mp.outputs[0],gr.inputs[0]); K(gr.outputs[0],cr.inputs[0]); K(cr.outputs[0],e.inputs[0]); K(e.outputs[0],N.nodes['Material Output'].inputs['Surface'])
    o=plano(9,(0,3.2,.33),fondo); o.rotation_euler=(math.pi/2,0,0)
    polvo(420,(.25,-.1,.33),(1.7,1.0,.8),.0007,(.01,.0,.012),(.8,.88,1))
    # Empieza cerca, casi en la piel, y se aleja a medida que deja de haber alguien. Termina en el encuadre exacto con que arranca P42.
    c=camara((0,-2.3,.34),(0.17,0,.285),62,foco=(0,-.10,.35),f=2.8)
    recorrido(c,[(1,(.30,-1.42,.40),(.075,0,.355)),(n,(-.04,-2.34,.34),(.17,0,.300))],.002)

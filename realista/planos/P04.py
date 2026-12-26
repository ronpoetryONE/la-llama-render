from nucleo import *
from efectos_a import *
from efectos_a import _N
AJUSTES=dict(muestras=20,paso=2)
SONIDOS=[]   # la lente pasa por el aire sin tocar nada
X=(-.275,-.090,.090,.268)   # piedra, flor, fruto, caracola
def construir(s,n):
    # Una lente de laton cuelga de su cadena y pasa como un pendulo lento ante lo que hay en el mundo: piedra, flor, fruto, caracola. Refraccion real.
    s.cycles.transmission_bounces=8; s.cycles.max_bounces=9; s.cycles.diffuse_bounces=2; s.cycles.adaptive_threshold=.06; s.cycles.blur_glossy=0
    halo(.18,.5,1.2); cielo(None,.05,color=(.35,.55,1.0))
    me=pbr('slate_floor','2k',1.15,1.0,tinte=(.42,.46,.55),rug=1.35); plano(3,(0,.6,0),me)
    fo=plano(6,(0,2.6,1.4),pbr('plastered_stone_wall','1k',.35,1,tinte=(.20,.25,.34))); fo.rotation_euler=(math.pi/2,0,0)
    p=modelo('moon_rock_03','2k',(X[0],.012,-.001),(0,0,.5),1.62); solo_lod(p)
    f=flor(.052); f.rotation_euler=(math.radians(58),.10,.15); bpy.context.view_layer.update(); f.location=(X[1],.010,.0004-min((o.matrix_world@v.co).z for o in mallas(f) for v in o.data.vertices))   # apoyada en sus petalos, sin cortar la losa
    pe=bpy.data.materials['Petalo']; kp=_N(pe.node_tree); bp=pe.node_tree.nodes['Principled BSDF'].inputs['Base Color']; kp.pon(bp,kp.mix(1.,bp.links[0].from_socket,(.80,.79,.80),'MULTIPLY')); zf=f.location.z
    cv=bpy.data.curves.new('Tallo','CURVE'); cv.dimensions='3D'; cv.bevel_depth=.0019; cv.bevel_resolution=4; cv.materials.append(mat('Tallo',(.10,.16,.06),.5,sss=.2,sesc=.002)); sp=cv.splines.new('BEZIER'); sp.bezier_points.add(2)
    for q,c in zip(sp.bezier_points,((X[1],.012,zf),(X[1]+.012,.060,zf*.35),(X[1]+.055,.135,.003))): q.co=c; q.handle_left_type=q.handle_right_type='AUTO'
    s.collection.objects.link(bpy.data.objects.new('Tallo',cv))
    g2=granada_abierta(.039,9); g2.location=(X[2]+.040,.055,.036); g2.rotation_euler=(math.radians(58),.06,.42); g=granada_abierta(.042); g.location=(X[2]-.010,-.012,.041); g.rotation_euler=(math.radians(68),.0,-.20)
    granos_sueltos([(X[2]-.062,-.045,0),(X[2]-.052,-.058,0),(X[2]+.040,-.056,0),(X[2]+.052,-.046,0),(X[2]+.028,-.066,0),(X[2]-.078,-.020,0)])
    modelo('lambis_shell','2k',(X[3],.012,.021),(math.radians(48),math.radians(-8),.30),1.45)
    # luz de una ventana alta a la izquierda y detras: rasante, fria
    def ventana(*a,**k):   # la fuente se apaga hacia los bordes: en la lente queda un brillo suave, no un cuadrilatero
        o=luz(*a,**k); L=o.data; L.use_nodes=True; q=_N(L.node_tree); em=next(x for x in L.node_tree.nodes if x.type=='EMISSION'); d=q.n('ShaderNodeVectorMath',operation='DISTANCE'); q.pon(d.inputs[0],q.n('ShaderNodeNewGeometry').outputs['Parametric']); d.inputs[1].default_value=(.5,.5,0); q.pon(em.inputs[1],q.m('MULTIPLY',2.6,q.mr(d.outputs['Value'],.05,.5,1,0))); return o
    ventana('AREA',(-1.25,.95,.85),135,(-.02,0,.03),.55,(.62,.78,1.0),tam_y=.9); ventana('AREA',(1.3,.9,.5),24,(.1,0,.05),.4,(.40,.58,1.0)); ventana('AREA',(-.5,-1.2,1.1),11,(0,0,.04),.9,(.6,.75,1.0))
    haz((-1.5,1.35,1.15),(.55,.10,-.10),.10,.42,(.45,.62,1.0),.16,.6)
    luz('SPOT',(-1.4,1.2,2.2),220,(.35,2.6,.35),.2,(.42,.60,1.0),angulo=1.1,mezcla=1)   # la pared recibe un resto de la misma ventana
    # pendulo
    Lp=lupa(curva=.180); 
    # se detiene ante cada cosa, y cruza sin prisa a la siguiente: la mirada examina, no patina
    paradas=[(1,X[0]-.030),(36,X[0]+.022),(56,X[1]-.020),(82,X[1]+.016),(102,X[2]-.026),(130,X[2]+.022),(151,X[3]-.024),(n,X[3]+.016)]
    def lin(f):
        f=max(1,min(n,f)); q=next((q for q in range(len(paradas)-1) if f<=paradas[q+1][0]),len(paradas)-2); a,b=paradas[q],paradas[q+1]; return mezcla(a[1],b[1],(f-a[0])/(b[0]-a[0]))
    pe_=[math.exp(-.5*(d/4.5)**2) for d in range(-14,15)]; xs=[sum(w_*lin(i+d) for w_,d in zip(pe_,range(-14,15)))/sum(pe_) for i in range(1,n+1)]; ve=[(xs[min(n-1,i+2)]-xs[max(0,i-2)])/4 for i in range(n)]
    for i in range(1,n+1):
        x=xs[i-1]; Lp.location=(x,-.088+.003*math.sin(i*.05),.0625+.010*(x/.4)**2); Lp.rotation_euler=(.03*math.sin(i*.043),-x*.09+7.*ve[max(0,i-5)],.09*math.sin(i*.052+.6)); Lp.keyframe_insert('location',frame=i); Lp.keyframe_insert('rotation_euler',frame=i)
    polvo(260,(0,0,.14),(1.0,.5,.30),.00035,(.012,.0,.004),(.7,.82,1.0))
    c=camara((-.20,-.80,.165),(-.20,0,.058),66,foco=(-.2,.0,.05),f=8.0)
    pc=[math.exp(-.5*(d/22)**2) for d in range(-60,61)]; cx=[sum(w_*lin(i+d) for w_,d in zip(pc,range(-60,61)))/sum(pc)*.74 for i in range(1,n+1)]   # la camara acompana con retraso
    recorrido(c,[(i,(cx[i-1],-.80,.165),(cx[i-1],0,.058)) for i in range(1,n+1)],0,foco=False)

from bloquef import *
from bloquef import _ruido,_rango,_op,_color
import numpy as np
# «Pero si levanto la vista...»: de las raices al sol. Sequoias; una sola luz, el sol, que entra por la copa y se hace haz en la niebla.
AJUSTES=dict(muestras=24,paso=4)
SONIDOS=[]     # nada se golpea ni se rompe: el bosque suena en la pista de ambiente
SOL_DIR=Vector((.10,.36,1.0)).normalized()     # hacia el sol: casi en lo alto; al final la camara mira hacia el y todo converge ahi
# ---------- aire: neblina por distancia, mas luminosa hacia el sol. Va en cada material, asi no hay volumen, ni ruido, ni troncos lavados ----------
def _aire_color(N,dir_,claro):
    """Color del aire en una direccion. claro=True anade el cielo abierto y el disco del sol."""
    K=N.links.new; d=N.nodes.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; K(dir_,d.inputs[0]); d.inputs[1].default_value=SOL_DIR; d=_op(N,'MAXIMUM',d.outputs['Value'],0)
    z=N.nodes.new('ShaderNodeSeparateXYZ'); K(dir_,z.inputs[0]); c=_color(N,(.030,.055,.040),(.085,.125,.105),_rango(N,z.outputs[2],-.05,.9,0,1))
    if claro: c=_color(N,c,(.34,.47,.46),_rango(N,z.outputs[2],.12,.75,0,1))
    for ex,co in((5,(.10,.075,.035)),(26,(.42,.27,.115)),(190,(1.1,.72,.34)))+(((1500,(5,3.6,2.0)),(9000,(30,24,16))) if claro else ()):
        c=_suma(N,c,co,_op(N,'POWER',d,ex))
    return c
def _suma(N,c,co,f):
    m=N.nodes.new('ShaderNodeVectorMath'); m.operation='MULTIPLY_ADD'; k=N.nodes.new('ShaderNodeCombineXYZ'); [N.links.new(f,k.inputs[i]) for i in range(3)]; N.links.new(k.outputs[0],m.inputs[0]); m.inputs[1].default_value=co; N.links.new(c,m.inputs[2]); return m.outputs[0]
AIRES=[]
def aire(M):
    if M is None or M.get('aire'): return
    M['aire']=1; N=M.node_tree; K=N.links.new; out=next(q for q in N.nodes if q.type=='OUTPUT_MATERIAL' and q.is_active_output); s0=out.inputs['Surface'].links[0].from_socket; b=next((q for q in N.nodes if q.type=='BSDF_PRINCIPLED'),None)
    g=N.nodes.new('ShaderNodeNewGeometry'); v=N.nodes.new('ShaderNodeVectorMath'); v.operation='SCALE'; v.inputs[3].default_value=-1; K(g.outputs['Incoming'],v.inputs[0]); cd=N.nodes.new('ShaderNodeCameraData'); den=N.nodes.new('ShaderNodeValue'); AIRES.append(den)
    f=_op(N,'SUBTRACT',1,_op(N,'EXPONENT',_op(N,'MULTIPLY',cd.outputs['View Distance'],_op(N,'MULTIPLY',den.outputs[0],-1)))); lp=N.nodes.new('ShaderNodeLightPath'); f=_op(N,'MULTIPLY',f,lp.outputs['Is Camera Ray'])
    if b and b.inputs['Alpha'].links: f=_op(N,'MULTIPLY',f,b.inputs['Alpha'].links[0].from_socket)
    e=N.nodes.new('ShaderNodeEmission'); K(_aire_color(N,v.outputs[0],False),e.inputs[0]); m=N.nodes.new('ShaderNodeMixShader'); K(f,m.inputs[0]); K(s0,m.inputs[1]); K(e.outputs[0],m.inputs[2]); K(m.outputs[0],out.inputs['Surface'])
def rayos(lista,n):
    """Haces de sol: cilindros que solo suman luz, con el grosor de aire que la vista atraviesa. Sin ruido y nitidos. lista=[(x,y,radio,fuerza,semilla)]"""
    M=bpy.data.materials.new('Haz'); M.use_nodes=True; N=M.node_tree; N.nodes.remove(N.nodes['Principled BSDF']); K=N.links.new; g=N.nodes.new('ShaderNodeNewGeometry')
    def dot(a,b):
        d=N.nodes.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; K(a,d.inputs[0]); (K(b,d.inputs[1]) if not isinstance(b,Vector) else setattr(d.inputs[1],'default_value',b)); return d.outputs['Value']
    ca=dot(g.outputs['Incoming'],SOL_DIR); sn=_op(N,'SQRT',_op(N,'MAXIMUM',_op(N,'SUBTRACT',1,_op(N,'MULTIPLY',ca,ca)),.0004)); cf=_op(N,'DIVIDE',_op(N,'MAXIMUM',dot(g.outputs['Incoming'],g.outputs['Normal']),0),sn); cf=_op(N,'POWER',_op(N,'MINIMUM',cf,1),3.4)
    tc=N.nodes.new('ShaderNodeTexCoord'); sx=N.nodes.new('ShaderNodeSeparateXYZ'); K(tc.outputs['Object'],sx.inputs[0]); z=sx.outputs[2]; pie=_rango(N,z,0,3.0,.25,1); alto=_rango(N,z,17,34,1,0); ru_=_rango(N,_ruido(N,tc.outputs['Object'],.35,3,.6),.32,.68,.45,1.25)
    hacia=_op(N,'POWER',_op(N,'MAXIMUM',_op(N,'MULTIPLY',ca,-1),0),7); fs=_op(N,'ADD',1,_op(N,'MULTIPLY',hacia,1.2)); oi=N.nodes.new('ShaderNodeObjectInfo'); fu=N.nodes.new('ShaderNodeSeparateColor'); K(oi.outputs['Color'],fu.inputs[0])
    t=_op(N,'DIVIDE',cf,_op(N,'MAXIMUM',sn,.20))
    for q in(pie,alto,ru_,fs,fu.outputs[0],_op(N,'SUBTRACT',1,g.outputs['Backfacing'])): t=_op(N,'MULTIPLY',t,q)
    e=N.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,.70,.36,1); K(t,e.inputs[1]); a=N.nodes.new('ShaderNodeAddShader'); K(N.nodes.new('ShaderNodeBsdfTransparent').outputs[0],a.inputs[0]); K(e.outputs[0],a.inputs[1]); K(a.outputs[0],N.nodes['Material Output'].inputs['Surface'])
    for x,y,r,fz,sm in lista:
        m=28; V=[(r*math.cos(2*math.pi*k/m),r*math.sin(2*math.pi*k/m),h) for h in np.linspace(0,36,7) for k in range(m)]; C=[(j*m+k,j*m+(k+1)%m,(j+1)*m+(k+1)%m,(j+1)*m+k) for j in range(6) for k in range(m)]
        o=malla('Haz',V,C,M,True); o.location=(x,y,suelo_z(x,y)-.1); o.rotation_euler=SOL_DIR.to_track_quat('Z','Y').to_euler()
        for q in('shadow','diffuse','glossy','transmission'): setattr(o,'visible_'+q,False)
        for f in range(1,n+1,4): u=.35+.65*suave((f-20)/125); o.color=(fz*u*(1+.35*noise.noise(Vector((f*.022,sm*3.7,0)))),0,0,1); o.keyframe_insert('color',index=0,frame=f)
def suelo_z(x,y): return .55*noise.noise(Vector((x*.09,y*.09,3)))+.16*noise.noise(Vector((x*.45,y*.45,7)))+.03*noise.noise(Vector((x*1.9,y*1.9,1)))+.010*max(0,abs(x)-3)**1.4
def tronco(x,y,r,alto,m,sem,fino=False):
    rnd=random.Random(sem); na=200 if fino else 96; nz=190 if fino else 90; nl=rnd.randint(6,9); fa=[rnd.random()*6.28 for _ in range(4)]; inc=(rnd.uniform(-.012,.012),rnd.uniform(-.012,.012)); z0=suelo_z(x,y); rep=max(2,round(2*math.pi*r/1.5))
    V=[];C=[];U=[]
    for j in range(nz+1):
        t=j/nz; z=-.5+(alto+.5)*t**2.2; h=max(0,z)
        for i in range(na):
            a=2*math.pi*i/na; lob=.5+.5*math.sin(nl*a+fa[0]+.6*math.sin(2*a+fa[1])); lob=lob**1.6
            R=r*(1-.62*(h/alto)**.9)*(1+.35*math.exp(-h/2.6))+r*.75*math.exp(-h/(.55*r+.12))*(.35+lob)+r*.07*lob*math.exp(-h/7)
            R+=r*(.05*noise.noise(Vector((math.cos(a)*2.2,math.sin(a)*2.2,z*.12+sem)))+.085*(abs(noise.noise(Vector((math.cos(a)*7,math.sin(a)*7,z*.22+sem))))-.2)+.05*abs(noise.noise(Vector((math.cos(a)*19,math.sin(a)*19,z*.45+sem)))))
            V.append((x+inc[0]*h+R*math.cos(a),y+inc[1]*h+R*math.sin(a),z0+z)); U.append((i/na*rep,z/1.5))
    for j in range(nz):
        for i in range(na): C.append((j*na+i,j*na+(i+1)%na,(j+1)*na+(i+1)%na,(j+1)*na+i))
    o=malla('Tronco',V,C,m,True); uv=o.data.uv_layers.new(name='UV'); L=np.empty(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',L); Ua=np.array(U)[L]
    k=np.arange(len(L)).reshape(-1,4); im=(k//4%na)==na-1; q=Ua.reshape(-1,4,2); ii=np.arange(len(q))%na==na-1; q[ii,1,0]=rep; q[ii,2,0]=rep; uv.data.foreach_set('uv',q.reshape(-1)); return o,inc
def raiz(p0,ang,largo,r,m,sem):
    rnd=random.Random(sem); cv=bpy.data.curves.new('Raiz','CURVE'); cv.dimensions='3D'; cv.bevel_depth=1; cv.bevel_resolution=5; cv.use_fill_caps=True; sp=cv.splines.new('POLY'); N=46; sp.points.add(N); x,y=p0
    for i in range(N+1):
        t=i/N; ang+=rnd.uniform(-.16,.16); x+=math.cos(ang)*largo/N; y+=math.sin(ang)*largo/N; R=r*(1-t)**.8*(1+.25*noise.noise(Vector((t*9,sem,0))))+.006
        sp.points[i].co=(x,y,suelo_z(x,y)+R*(.55-.9*t)+.05*noise.noise(Vector((t*5,sem,4))),1); sp.points[i].radius=R
    o=bpy.data.objects.new('Raiz',cv); bpy.context.scene.collection.objects.link(o); cv.materials.append(m)
    for s_ in cv.splines: s_.use_smooth=True
    return o
def instancia(src,loc,rot,esc):
    o=bpy.data.objects.new('i',src.data); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; o.scale=(esc,)*3; return o
def limpio(nombre,res='1k',girar=True):
    """Mallas de un modelo centradas en su base, listas para instanciar."""
    P=modelo(nombre,res); out=[]
    bpy.context.view_layer.update()
    for x in mallas(P):
        me=x.data.copy(); me.transform(x.matrix_world); c=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',c); c=c.reshape(-1,3); z=c[:,2].min(); b=c[c[:,2]<z+.15*(c[:,2].max()-z)].mean(0); me.transform(Matrix.Translation((-b[0],-b[1],-z))); o=bpy.data.objects.new(nombre,me); out.append(o)
    for x in [P]+hijos(P): bpy.data.objects.remove(x)
    return out
def limpio_ramas():
    """Abetos jovenes de aguja fina: tumbados, son las ramas de los gigantes."""
    P=modelo('fir_sapling_medium','1k'); bpy.context.view_layer.update(); out=[]
    for x in mallas(P):
        if x.name.split('.')[0] in('fir_sapling_medium_a_LOD0','fir_sapling_medium_b_LOD0','fir_sapling_medium_c_LOD0'):
            me=x.data.copy(); me.transform(x.matrix_world); c=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',c); c=c.reshape(-1,3); z=c[:,2].min(); b=c[c[:,2]<z+.3][:,:2].mean(0); me.transform(Matrix.Translation((-b[0],-b[1],-z))); out.append(bpy.data.objects.new('Rama',me))
    for x in [P]+hijos(P): bpy.data.objects.remove(x)
    return out
def construir(s,n):
    AIRES.clear(); s.cycles.adaptive_threshold=.05; s.cycles.transparent_max_bounces=32; s.cycles.max_bounces=3; s.cycles.diffuse_bounces=2; s.cycles.glossy_bounces=1; s.cycles.transmission_bounces=2
    rnd=random.Random(11); cor=pbr('japanese_cedar_bark','2k',1.0,3.2,tinte=(1.25,.80,.55),caja=False); tie=pbr('forest_ground_04','2k',.45,1.2,tinte=(.40,.36,.22)); rz=pbr('japanese_cedar_bark','2k',1.2,1.6,tinte=(.62,.50,.34))
    # suelo
    q=170; V=[];C=[]
    for j in range(q+1):
        for i in range(q+1):
            u=(i/q-.5)*2; v=j/q; x=60*u*abs(u)**.8; y=-6+72*v**1.7; V.append((x,y,suelo_z(x,y)))
    for j in range(q):
        for i in range(q): a=j*(q+1)+i; C.append((a,a+1,a+q+2,a+q+1))
    N=tie.node_tree; b=N.nodes['Principled BSDF']; sal=b.inputs['Base Color'].links[0].from_socket; g=N.nodes.new('ShaderNodeNewGeometry'); r=_ruido(N,g.outputs['Position'],1.3,5,.65)
    N.links.new(_color(N,sal,(.030,.052,.010),_rango(N,r,.42,.60,0,.85)),b.inputs['Base Color']); malla('Suelo',V,C,tie,True)
    T=[(-3.3,4.9,.86,56),(4.0,6.4,.98,60),(-6.6,9.6,.80,52),(-1.7,13.5,.90,58),(8.6,11.0,.80,54),(-4.6,16.5,.95,60),(2.9,20,1.0,60),(-6.2,.6,.85,55),(6.3,1.3,.90,57),(3.7,-3.4,.80,54),(-3.2,-3.6,.88,56),(.6,-6.4,.90,58),(10.8,15.5,.8,58),(8.4,20.5,.8,58),(12.5,9.0,.7,54),(7.0,14.2,.6,55),(14.5,13,.8,56),(-9.5,-4,.8,56),(9.5,-5,.8,56),(16,18.5,.8,58)]
    haz=lambda x,y,m: 11<y<40 and abs(x-y*SOL_DIR.x/SOL_DIR.y)<m   # claro por donde entra el sol hasta la camara
    ram=limpio_ramas(); hel=limpio('fern_02'); tr=limpio('shrub_sorrel_01')
    def copa(x,y,r,h,inc,z0,destino,nb=40,desde=.40):
        for i in range(nb):   # ramas de conifera caidas, mas largas abajo
            t=(i+rnd.random())/nb; z=h*(desde+(.98-desde)*t); a=i*2.4+rnd.random(); e=(1-t)**.7*.42+.20
            o=instancia(ram[rnd.randrange(len(ram))],(x+inc[0]*z+math.cos(a)*r*.35,y+inc[1]*z+math.sin(a)*r*.35,z0+z),(0,math.radians(92+rnd.uniform(-14,20)),a),e*rnd.uniform(.75,1.2))
            o.visible_shadow=rnd.random()<.45
            if destino: s.collection.objects.unlink(o); destino.objects.link(o)
    for k,(x,y,r,h) in enumerate(T):
        o,inc=tronco(x,y,r,h,cor,k+1,k<4); copa(x,y,r,h,inc,suelo_z(x,y),None)
        for i in range(8 if k<5 else 0): a=rnd.random()*6.28; raiz((x+math.cos(a)*r*1.05,y+math.sin(a)*r*1.05),a,rnd.uniform(1.2,3.2),rnd.uniform(.05,.12),rz,k*31+i)
    # el resto del bosque: cuatro arboles completos instanciados
    TI=[]
    for k in range(4):
        cl=bpy.data.collections.new(f'Arbol{k}'); z=suelo_z(k*200,900); o,inc=tronco(k*200,900,.75,52+k*3,cor,50+k); s.collection.objects.unlink(o); cl.objects.link(o); copa(k*200,900,.75,52+k*3,inc,z,cl,34,.36); cl.instance_offset=(k*200,900,z); TI.append(cl)
    puestos=[t[:2] for t in T]; claro=lambda x,y: (abs(x-.25-.10*y)<1.0+.02*y and y<60) or haz(x,y,2.4)
    for i in range(1500):
        if len(puestos)>150: break
        y=13+95*rnd.random()**1.3; x=rnd.uniform(-1,1)*(12+y*.62)
        if claro(x,y) or any((x-p[0])**2+(y-p[1])**2<(2.6+.02*y)**2 for p in puestos): continue
        puestos.append((x,y)); e=bpy.data.objects.new('Arbol',None); e.instance_type='COLLECTION'; e.instance_collection=TI[rnd.randrange(4)]; s.collection.objects.link(e); e.location=(x,y,suelo_z(x,y)); e.rotation_euler=(0,0,rnd.random()*6.28); q=rnd.uniform(.7,1.25); e.scale=(q,q,rnd.uniform(.9,1.1))
    for i in range(900):   # y alrededor: al mirar arriba las copas cierran el cielo por todos lados
        if len(puestos)>222: break
        a=rnd.random()*6.28; d=9+24*rnd.random()**1.2; x,y=d*math.cos(a),d*math.sin(a)
        if y>12 or (abs(x)<6 and y>0) or any((x-p[0])**2+(y-p[1])**2<3.0**2 for p in puestos): continue
        puestos.append((x,y)); e=bpy.data.objects.new('Arbol',None); e.instance_type='COLLECTION'; e.instance_collection=TI[rnd.randrange(4)]; s.collection.objects.link(e); e.location=(x,y,suelo_z(x,y)); e.rotation_euler=(0,0,rnd.random()*6.28); q=rnd.uniform(.8,1.3); e.scale=(q,q,rnd.uniform(.85,1.1))
    libre=lambda x,y: all((x-t[0])**2+(y-t[1])**2>(t[2]*1.45)**2 for t in T)
    for i in range(520):
        y=.9+34*rnd.random()**1.8; x=rnd.uniform(-1,1)*(2.2+y*.75)
        if not libre(x,y) or (abs(x-.25)<.35+.02*y and y<9): continue
        instancia(hel[rnd.randrange(len(hel))],(x,y,suelo_z(x,y)-.02),(rnd.uniform(-.15,.15),rnd.uniform(-.15,.15),rnd.random()*6.28),rnd.uniform(.8,1.9))
    for i in range(420):
        y=.5+7*rnd.random()**1.5; x=rnd.uniform(-1,1)*(1.2+y*.7)
        if libre(x,y): instancia(tr[rnd.randrange(len(tr))],(x,y,suelo_z(x,y)-.005),(0,0,rnd.random()*6.28),rnd.uniform(.8,1.7))
    # helecho en primer termino, fuera de foco
    for x,y,e,g in((-.62,.95,1.0,.4),(.95,1.15,1.1,2.2)): instancia(hel[0],(x,y,suelo_z(x,y)-.03),(0,0,g),e)
    # el sol, casi cenital: baja por los claros, roza la corteza y enciende los helechos
    bg=cielo(None,1.0,color=(.42,.78,.62)); W=s.world.node_tree; wb=W.nodes.new('ShaderNodeBackground'); wt=W.nodes.new('ShaderNodeTexCoord'); W.links.new(_aire_color(W,wt.outputs['Generated'],True),wb.inputs[0]); lp=W.nodes.new('ShaderNodeLightPath'); mx=W.nodes.new('ShaderNodeMixShader'); W.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); W.links.new(bg.outputs[0],mx.inputs[1]); W.links.new(wb.outputs[0],mx.inputs[2]); W.links.new(mx.outputs[0],next(q for q in W.nodes if q.type=='OUTPUT_WORLD').inputs[0]); bg.inputs[1].default_value=.30
    luz('SUN',(0,0,50),9,tuple(Vector((0,0,50))-SOL_DIR),math.radians(1.0),(1,.70,.38))
    for x,y,w,e in((.9,4.2,.85,.8),(-1.3,6.4,1.0,.9),(2.4,3.4,.8,.7),(-2.6,2.6,.7,.7),(1.2,9.5,1.2,1.2),(-3.6,11.5,1.0,1.1),(.6,17,1.6,1.8),(8.5,17,1.5,1.5)):
        p=Vector((x,y,suelo_z(x,y))); q=p+SOL_DIR*24; o=luz('SPOT',q,34000*e,p,.12,(1,.72,.40),angulo=2*math.atan(w/24),mezcla=.35); o.visible_camera=False
    # el sol roza los troncos cercanos por el lado que mira al claro
    for (x,y,r,h),e in zip(T[:12],(1,1,.8,.8,.6,.6,.8,1.1,1.1,1,1,1)):
        d=Vector((.3-x,2.2-y,0)); d.normalize(); q=Vector((x,y,0))+d*3.4+Vector((0,0,27)); luz('SPOT',q,30000*e,(x,y,9),.25,(1,.66,.34),angulo=math.radians(17),mezcla=1.0).visible_camera=False
    luz('AREA',(4,-6,6),700,(0,6,5),4,(.55,.95,.80))
    haces=[]; Rz=random.Random(4)     # solo los que bajan libres entre los troncos: un haz que atraviesa madera se delata
    lib=lambda x,y,r: all(math.hypot(x+SOL_DIR.x/SOL_DIR.z*h-q[0],y+SOL_DIR.y/SOL_DIR.z*h-q[1])>r+q[2]*(1.9 if h<1.5 else 1.25 if h<8 else 1.0)+.12 for q in T for h in range(0,31))
    for i in range(6000):
        if len(haces)>=19: break
        a=Rz.random()*6.28; d=1.5+11*Rz.random()**1.3; x=.25+d*math.cos(a); y=.4+d*math.sin(a)+(1.5 if math.sin(a)>0 else 0); r=Rz.uniform(.09,.17)+.028*d*Rz.random()
        if lib(x,y,r) and all(math.hypot(x-q[0],y-q[1])>.9+r+q[2] for q in haces): haces.append((x,y,r,Rz.uniform(.026,.050),i))
    rayos(haces,n); polvo(420,(.2,2.6,1.9),(5,5,3.6),.0013,(.05,.02,.03),(1,.78,.45),1.6)
    for M in list(bpy.data.materials):
        if M.users and M.use_nodes and M.name.split('.')[0] not in('Haz','Mota'): aire(M)
    for d in AIRES: anima(d.outputs[0],'default_value',[(1,1/24),(70,1/27),(170,1/62),(n,1/66)])   # la niebla se abre
    g0=suelo_z(0,0); c=camara((0,-.6,g0+.42),(.2,8,g0+1.0),24,foco=5.0,f=2.8); an=None
    for f in range(1,n+1):   # un solo gesto: la cabeza que se echa hacia atras. Entra lento, sube y se queda mirando
        u=(f-1)/(n-1); t=.10*u+.90*suave((f-4)/178); v=noise.noise_vector(Vector((f*.012,3,0)))*.012; el=math.radians(mezcla(5,77,t)); az=math.radians(mezcla(1.5,9,t)); d=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)))
        c.location=Vector(mezcla((.05,-.80,g0+.40),(.25,.35,g0+1.25),t))+v; q=d.to_track_quat('-Z','Y')@Euler((0,0,math.radians(-7*suave((f-50)/160)))).to_quaternion()
        if an is not None: q.make_compatible(an)
        an=q.copy(); c.rotation_quaternion=q; c.data.lens=mezcla(26,17,suave((f-20)/160)); c.data.dof.focus_distance=mezcla(4.5,16,t)
        c.keyframe_insert('location',frame=f); c.keyframe_insert('rotation_quaternion',frame=f); c.data.keyframe_insert('lens',frame=f); c.data.dof.keyframe_insert('focus_distance',frame=f)

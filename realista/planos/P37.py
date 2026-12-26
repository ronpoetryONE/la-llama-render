from nucleo import *
import arena as A, numpy as np
AJUSTES=dict(muestras=18,paso=4)
SONIDOS=[]     # un bote que apenas deriva, visto desde lo alto: basta el aire del ambiente
def centros():
    """Eje del rio: un tronco que llega de la camara y dos brazos que se abren (izquierda al bosque en sombra, derecha al sol)."""
    def curva(pts,k=90):
        P=[Vector((*p,0)) for p in pts]; P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; r=[]
        for i in range(1,len(P)-2):
            for q in range(k): t=q/k; a,b,c,d=P[i-1:i+3]; r.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
        return np.array([(v.x,v.y) for v in r],np.float32)
    T=curva([(6,-140),(5,-70),(-1,-10),(0,40),(0,74)],40); I=curva([(0,74),(-12,104),(-44,140),(-84,182),(-104,240),(-150,310),(-238,375),(-300,470),(-430,600)],50); D=curva([(0,74),(13,104),(43,138),(66,184),(76,246),(126,318),(178,398),(196,520),(262,680),(300,900)],50)
    return T,I,D
_C=None
def orilla(x,y):
    """Distancia al borde del agua (negativa dentro del rio)."""
    global _C
    if _C is None:
        T,I,D=centros(); w=lambda c,a,b:np.linspace(a,b,len(c)); _C=(np.vstack([T,I,D]),np.concatenate([w(T,17,15),w(I,11,15),w(D,11,20)]).astype(np.float32))
    P=np.stack([np.ravel(x),np.ravel(y)],1).astype(np.float32); out=np.empty(len(P),np.float32)
    for i in range(0,len(P),20000): q=P[i:i+20000]; d=np.sqrt(((q[:,None]-_C[0][None])**2).sum(2))-_C[1]; out[i:i+20000]=d.min(1)
    return out.reshape(np.shape(x))
def suelo(x,y,d=None):
    d=orilla(x,y) if d is None else d; d=d+2.6*A.perlin(x*.06,y*.06,2)+1.0*A.perlin(x*.22,y*.22,5)
    b=np.where(d<0,np.maximum(-3,d*.35),1.25*(1-np.exp(-np.maximum(d,0)/2.4))+.012*np.maximum(d,0)); s=np.clip(d/110,0,1)**1.3; lejos=np.clip((y-250)/900,0,1)
    b=b+s*(16*A.fbm(x*.0075+3,y*.0075,5,11)+9)+s*lejos*(150*np.maximum(0,A.fbm(x*.0021+9,y*.0021+4,6,21)+.32))+np.clip(d/6,0,1)*(.9*A.perlin(x*.05,y*.05,9)+.22*A.perlin(x*.3,y*.3,7))
    return b
def mat_ribera():
    """Limo mojado en el borde, hierba alta seca y verde, tierra en las pendientes. Coordenadas de mundo."""
    M=pbr('aerial_grass_rock','2k',.045,1.6,tinte=(.25,.28,.13)); N=M.node_tree; b=N.nodes['Principled BSDF']; K=N.links.new; s=b.inputs['Base Color'].links[0].from_socket; g=N.nodes.new('ShaderNodeNewGeometry'); sx=N.nodes.new('ShaderNodeSeparateXYZ'); K(g.outputs['Position'],sx.inputs[0])
    r=N.nodes.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value=.05; r.inputs[2].default_value=.75; K(sx.outputs[2],r.inputs[0]); m=N.nodes.new('ShaderNodeMix'); m.data_type='RGBA'; K(r.outputs[0],m.inputs[0]); m.inputs[6].default_value=(.030,.024,.017,1); K(s,m.inputs[7])
    t=N.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=.03; t.inputs['Detail'].default_value=8; t.inputs['Roughness'].default_value=.65; K(g.outputs['Position'],t.inputs['Vector']); c=N.nodes.new('ShaderNodeValToRGB'); c.color_ramp.elements[0].position=.36; c.color_ramp.elements[0].color=(.35,.42,.22,1); c.color_ramp.elements[1].position=.64; c.color_ramp.elements[1].color=(1.0,.82,.48,1); K(t.outputs[0],c.inputs[0]); q=N.nodes.new('ShaderNodeMix'); q.data_type='RGBA'; q.blend_type='MULTIPLY'; q.inputs[0].default_value=1; K(m.outputs[2],q.inputs[6]); K(c.outputs[0],q.inputs[7]); K(q.outputs[2],b.inputs['Base Color'])
    f=N.nodes.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value=2.4; f.inputs['Detail'].default_value=6; f.inputs['Roughness'].default_value=.7; K(g.outputs['Position'],f.inputs['Vector']); u=N.nodes.new('ShaderNodeBump'); u.inputs['Distance'].default_value=.5; u.inputs['Strength'].default_value=.8; K(f.outputs[0],u.inputs['Height']); K(b.inputs['Normal'].links[0].from_socket,u.inputs['Normal']); K(u.outputs[0],b.inputs['Normal']); return M
def cielo_partido(az):
    """Un solo cielo con dos horas: a la derecha amanece, a la izquierda sigue la noche."""
    w=bpy.context.scene.world; N=w.node_tree; K=N.links.new; bg=N.nodes['Background']; tc=N.nodes.new('ShaderNodeTexCoord').outputs['Generated']
    def dot(v): d=N.nodes.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; K(tc,d.inputs[0]); d.inputs[1].default_value=v; return d.outputs['Value']
    def rampa(x,cs,a=0,b=1):
        r=N.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=a; r.inputs[2].default_value=b; K(x,r.inputs[0]); c=N.nodes.new('ShaderNodeValToRGB'); c.color_ramp.interpolation='EASE'; e=c.color_ramp.elements; e[0].position,e[0].color=cs[0][0],(*cs[0][1],1); e[1].position,e[1].color=cs[-1][0],(*cs[-1][1],1)
        for p,q in cs[1:-1]: x_=e.new(p); x_.color=(*q,1)
        K(r.outputs[0],c.inputs[0]); return c.outputs[0]
    z=dot((0,0,1)); lado=dot((math.sin(az),math.cos(az),0)); noche=rampa(z,((0,(.040,.072,.130)),(.25,(.020,.040,.088)),(1,(.006,.013,.034))),0,.8); alba=rampa(z,((0,(1.25,.52,.17)),(.10,(.80,.42,.22)),(.28,(.26,.24,.27)),(1,(.04,.075,.15))),0,.8)
    m=N.nodes.new('ShaderNodeMix'); m.data_type='RGBA'; r=N.nodes.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHERSTEP'; r.inputs[1].default_value=.50; r.inputs[2].default_value=1.0; K(lado,r.inputs[0]); K(r.outputs[0],m.inputs[0]); K(noche,m.inputs[6]); K(alba,m.inputs[7]); K(m.outputs[2],bg.inputs[0])
def bruma(tam,loc,az):
    """Niebla sin ruido: absorbe y emite segun el lado (azul de noche, miel de amanecer), pegada al valle y con jirones."""
    M=bpy.data.materials.new('Bruma'); M.use_nodes=True; N=M.node_tree; N.nodes.remove(N.nodes['Principled BSDF']); K=N.links.new; g=N.nodes.new('ShaderNodeNewGeometry').outputs['Position']; sx=N.nodes.new('ShaderNodeSeparateXYZ'); K(g,sx.inputs[0])
    def mt(op,x,y=None,sat=False):
        m=N.nodes.new('ShaderNodeMath'); m.operation=op; m.use_clamp=sat
        for j,v in enumerate((x,y)):
            if v is None: continue
            if isinstance(v,(int,float)): m.inputs[j].default_value=v
            else: K(v,m.inputs[j])
        return m.outputs[0]
    def rg(x,a,b,c,d): r=N.nodes.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value=a; r.inputs[2].default_value=b; r.inputs[3].default_value=c; r.inputs[4].default_value=d; K(x,r.inputs[0]); return r.outputs[0]
    lado=mt('DIVIDE',sx.outputs[0],mt('ADD',mt('ABSOLUTE',sx.outputs[1]),60)); der=rg(lado,-.10,.38,0,1); lej=rg(sx.outputs[1],30,420,.12,1)
    mp=N.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.011,.011,.030); K(g,mp.inputs[0]); F=bpy.context.scene.frame_end
    for f in(1,F): mp.inputs['Location'].default_value=(f*.00042,f*.0002,0); mp.inputs['Location'].keyframe_insert('default_value',frame=f)
    t=N.nodes.new('ShaderNodeTexNoise'); t.inputs['Detail'].default_value=2.5; t.inputs['Roughness'].default_value=.6; t.inputs['Scale'].default_value=1; K(mp.outputs[0],t.inputs['Vector']); ji=rg(t.outputs[0],.38,.66,.10,1.9)
    h=mt('EXPONENT',mt('MULTIPLY',mt('MAXIMUM',sx.outputs[2],0),-.055)); d=mt('MULTIPLY',mt('MULTIPLY',mt('MULTIPLY',h,ji),lej),mt('ADD',.0029,mt('MULTIPLY',mt('SUBTRACT',1,der),.0125)))
    a=N.nodes.new('ShaderNodeVolumeAbsorption'); a.inputs[0].default_value=(0,0,0,1); K(d,a.inputs[1]); e=N.nodes.new('ShaderNodeEmission'); c=N.nodes.new('ShaderNodeMix'); c.data_type='RGBA'; K(der,c.inputs[0]); c.inputs[6].default_value=(.030,.052,.092,1); c.inputs[7].default_value=(.95,.47,.18,1); K(c.outputs[2],e.inputs[0]); K(d,e.inputs[1]); s=N.nodes.new('ShaderNodeAddShader'); K(a.outputs[0],s.inputs[0]); K(e.outputs[0],s.inputs[1]); K(s.outputs[0],N.nodes['Material Output'].inputs['Volume'])
    o=caja(tam,loc,M,0); o.name='Bruma'; o.visible_shadow=o.visible_diffuse=False; return o
def bosque(sem=5):
    """Abetos escaneados, instanciados: espesura a la izquierda, claros a la derecha, uno solo en la punta."""
    p=modelo('fir_tree_01','1k'); L={}
    for o in mallas(p):
        for k in 'abc':
            if o.name==f'fir_tree_01_{k}_LOD2': L[k]=o
    base=[]
    for k,o in L.items():
        me=o.data; vs=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',vs); vs=vs.reshape(-1,3); b=vs[vs[:,2]<vs[:,2].min()+.4]; me.transform(Matrix.Translation((-float(b[:,0].mean()),-float(b[:,1].mean()),0))); base.append(me)
        for sl in me.materials:   # al contraluz las agujas dejan pasar algo de sol
            q=next((n for n in sl.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
            if q: q.inputs['Subsurface Weight'].default_value=0
    for o in list(p.children_recursive)+[p]: bpy.data.objects.remove(o)
    r=np.random.default_rng(sem); M=26000; t=r.random(M); y=-30+t**1.7*900; x=r.uniform(-1,1,M)*(70+y*.95+40); d=orilla(x,y); den=np.clip(.5+1.5*A.fbm(x*.012,y*.012,3,31),0,1)*np.where(x<0,1.0,.40); ok=(d>7)&(r.random(M)<den*np.clip((d-5)/22,.10,1)); x,y,d=x[ok],y[ok],d[ok]
    cam=np.array([0,-28.]); sel=[]; ocup={}
    for i in range(len(x)):   # separacion minima
        c=(int(x[i]//5),int(y[i]//5))
        if any((c[0]+a,c[1]+b) in ocup for a in(0,) for b in(0,)): continue
        ocup[c]=1; sel.append(i)
    x,y,d=x[sel],y[sel],d[sel]; z=suelo(x,y,d); cl=(np.hypot(x-cam[0],y-cam[1])>30); s=bpy.context.scene; col=bpy.data.collections.new('Bosque'); s.collection.children.link(col); k=0
    for a,b,c in zip(x[cl],y[cl],z[cl]):
        o=bpy.data.objects.new('Abeto',base[k%3]); k+=1; col.objects.link(o); e=float(r.uniform(.45,1.15)*(1 if r.random()<.8 else .5)); o.location=(a,b,c-.15); o.scale=(e*r.uniform(.9,1.1),e*r.uniform(.9,1.1),e); o.rotation_euler=(r.normal(0,.025),r.normal(0,.025),r.uniform(0,6.28))
    o=bpy.data.objects.new('Abeto solo',base[1]); col.objects.link(o); y0=112.; o.location=(1.5,y0,float(suelo(np.array([1.5]),np.array([y0]))[0])-.15); o.scale=(.95,)*3; return k
def tomar(nm,filtro,centrar=True):
    """Mallas de un modelo que pasan el filtro, centradas en su base, sin dejar el original en la escena."""
    p=modelo(nm,'1k'); r=[]
    for o in mallas(p):
        if filtro(o.name):
            me=o.data; c=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',c); c=c.reshape(-1,3); me.transform(Matrix.Translation((-float(c[:,0].mean()),-float(c[:,1].mean()),0))); r.append(me)
    for o in list(p.children_recursive)+[p]: bpy.data.objects.remove(o)
    return r
def ribera(sem=8):
    """Lo que hace creible una orilla vista desde el aire: matas altas que prende el sol, arbustos y piedras medio hundidas."""
    r=np.random.default_rng(sem); s=bpy.context.scene; col=bpy.data.collections.new('Matas'); s.collection.children.link(col)
    def siembra(ms,N,x0,x1,y0,y1,d0,d1,e0,e1,hunde,junta=0.,aire=.12):
        x=r.uniform(x0,x1,N); y=r.uniform(y0,y1,N); d=orilla(x,y); q=(d>d0)&(d<d1)
        if junta: q&=(A.fbm(x*.09,y*.09,3,44)*.9+.5)>r.random(N)*junta
        x,y,d=x[q],y[q],d[q]; z=suelo(x,y,d)
        for i in range(len(x)): o=bpy.data.objects.new('Mata',ms[int(r.integers(len(ms)))]); col.objects.link(o); e=float(e0+(e1-e0)*r.random()**2.2); o.location=(x[i],y[i],z[i]-hunde*e); o.scale=(e*r.uniform(.85,1.15),e*r.uniform(.85,1.15),e*r.uniform(.8,1.3)); o.rotation_euler=(r.normal(0,aire),r.normal(0,aire),r.uniform(0,6.28))
        return len(x)
    h=tomar('grass_medium_01',lambda k:'geonodes' not in k and k.startswith('grass_medium_01_large') and k.endswith('LOD2'))
    for me in h:
        for m in me.materials:
            b=next((q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'),None)
            if b and b.inputs['Base Color'].links and not m.get('seca'):
                N=m.node_tree; m['seca']=1; x=N.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[0].default_value=.55; N.links.new(b.inputs['Base Color'].links[0].from_socket,x.inputs[6]); x.inputs[7].default_value=(.30,.21,.085,1); N.links.new(x.outputs[2],b.inputs['Base Color'])
    n=siembra(h,30000,-75,75,-20,135,1.2,75,2.2,6.5,.01,1.0)
    n+=siembra(tomar('wild_rooibos_bush',lambda k:k.endswith('LOD3')),2600,-85,85,-20,170,2.5,80,2.0,5.5,.02,1.2)
    n+=siembra(tomar('rock_moss_set_01',lambda k:'rock0' in k),1500,-60,60,-20,170,-.6,3.2,.16,.75,.15,1.1,.3); return n
def construir(s,n):
    # Del mismo lugar parten dos caminos: uno se pierde en la niebla, el otro entra en la luz.
    az=math.radians(27); cielo_partido(math.radians(34))
    A.terreno(lambda X,Y:suelo(X,Y),-260,260,-60,420,840,900,mat_ribera(),'Ribera',1.5)
    A.terreno(lambda X,Y:suelo(X,Y)-np.where((np.abs(X)<250)&(Y<410),14,0),-1500,1500,60,2300,520,520,bpy.data.materials['aerial_grass_rock'],'Sierra',1.7)
    print('abetos',bosque(),'matas',ribera()); s.view_settings.exposure=.45
    B,F,fl,l=bote((0,41,0),rumbo=math.pi/2-.50,energia=900,mece=.7)
    for f in(1,n): B.location=(-.4+.2*f/n,41+4.5*f/n,0); B.keyframe_insert('location',frame=f)
    agua(4200,onda=.040,escala=.42,vel=.5,color=(.006,.012,.014),rug=.03)
    e=mat('Brasa',LLAMA,1,emision=(1,.36,.08),fuerza=110); bpy.ops.mesh.primitive_uv_sphere_add(radius=.035,segments=16,ring_count=10); o=bpy.context.object; o.scale=(1,1,1.7); o.data.materials.append(e); o.parent=F; o.location=(0,0,LLAMA_Z+.012); o.visible_shadow=False; o.visible_diffuse=False
    luz('SUN',(math.sin(az)*100,math.cos(az)*100,17.5),6.5,(0,0,0),.035,(1.0,.60,.30))
    luz('SUN',(-60,100,150),.42,(0,0,0),.03,(.42,.60,1.0))     # luna alta a la izquierda: el bosque de noche se adivina, copa por copa
    # Una sierra fuera de cuadro tapa el sol del brazo izquierdo: ahi sigue siendo de noche.
    q=lambda u,D,z:(u*math.cos(az)+D*math.sin(az),-u*math.sin(az)+D*math.cos(az),z)
    o=malla('Tapa',[q(-2500,520,-60),q(-46,520,-60),q(-24,520,700),q(-2500,520,700)],[(0,1,2,3)],mat('Negro',(0,0,0),1)); o.visible_camera=o.visible_diffuse=o.visible_glossy=o.visible_transmission=False
    bruma((1800,1500,130),(0,700,62),az)
    s.cycles.transparent_max_bounces=10; s.cycles.max_bounces=3; s.cycles.diffuse_bounces=1; s.cycles.glossy_bounces=2; s.cycles.transmission_bounces=1; s.cycles.adaptive_threshold=.06; s.cycles.volume_step_rate=12; s.cycles.volume_max_steps=24
    import halo; halo.halo(.22,.6,1.3)
    c=camara((0,-30,30),(0,60,4),26)
    recorrido(c,[(1,(.5,-26,25),(0,70,4.5)),(n,(-.5,-18,33),(0,78,3.5))],0)

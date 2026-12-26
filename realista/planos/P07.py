from nucleo import *
import busto as B, arena as A, numpy as np, bmesh
AJUSTES=dict(muestras=24,paso=1)     # la arena no se puede interpolar: cada cuadro se dibuja
SUELTA=8     # primer grano que se lleva el viento
SONIDOS=[(SUELTA,'v2_arena',.14,'largo'),(SUELTA+54,'v2_arena',.10,'largo')]     # la arena corre de principio a fin: dos tomas encadenadas
R0=-math.pi/2+.10; HUNDE=.098
def suelo(x,y):
    """Cresta de duna: sube hacia el fondo y el busto queda enterrado hasta el pie."""
    d=np.hypot(x,y); z=.10*np.exp(-((x-.05)/.75)**2-((y+.05)/.6)**2)-.10+.055*A.perlin(x*.55+3,y*.55,4)+.02*A.perlin(x*1.7,y*1.7,8)
    z=z-.035*np.maximum(0,-y-.5)**1.4+.03*np.exp(-((d-.15)/.05)**2)*.55
    return z+A.rizos(x,y,.075,.0065,.12)*(1-np.exp(-(d/.13)**4)*.5)
def grano_encendido(g,color,fuerza,semilla,L=(1.5,2.6,1.25)):
    """Grano a contraluz sin ruido: la luz de luna se calcula (cae con la distancia al foco) y cada grano brilla distinto, como cuarzo."""
    r=np.random.default_rng(semilla); a=g.me.attributes.new('brillo','FLOAT','POINT'); a.data.foreach_set('value',np.clip(np.exp(r.normal(-.35,.75,g.n)),.08,5).astype(np.float32))
    M=g.me.materials[0]; N=M.node_tree; N.nodes.clear(); K=N.links.new; o=N.nodes.new('ShaderNodeOutputMaterial'); e=N.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*color,1); q=N.nodes.new('ShaderNodeAttribute'); q.attribute_name='brillo'; p=N.nodes.new('ShaderNodeNewGeometry'); v=N.nodes.new('ShaderNodeVectorMath'); v.operation='SUBTRACT'; K(p.outputs['Position'],v.inputs[0]); v.inputs[1].default_value=L; d=N.nodes.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; K(v.outputs[0],d.inputs[0]); K(v.outputs[0],d.inputs[1]); m=N.nodes.new('ShaderNodeMath'); m.operation='DIVIDE'; K(q.outputs['Fac'],m.inputs[0]); K(d.outputs['Value'],m.inputs[1]); u=N.nodes.new('ShaderNodeMath'); u.operation='MULTIPLY'; u.inputs[1].default_value=fuerza; K(m.outputs[0],u.inputs[0]); K(u.outputs[0],e.inputs[1]); K(e.outputs[0],o.inputs['Surface']); M.cycles.emission_sampling='NONE'; g.o.visible_diffuse=g.o.visible_glossy=False
def grano_de_cine(s,parte=.55):
    """El limpiador de ruido convierte la arena en pelo: se mezcla con la imagen sin limpiar para que cada grano siga siendo un punto."""
    s.view_layers[0].cycles.denoising_store_passes=True; g=bpy.data.node_groups.new('Mezcla','CompositorNodeTree'); g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); s.compositing_node_group=g; s.render.use_compositing=True
    r=g.nodes.new('CompositorNodeRLayers'); r.scene=s; m=g.nodes.new('ShaderNodeMix'); m.data_type='RGBA'; m.inputs[0].default_value=parte; o=g.nodes.new('NodeGroupOutput'); g.links.new(r.outputs['Image'],m.inputs[6]); g.links.new(r.outputs['Noisy Image'],m.inputs[7]); g.links.new(m.outputs[2],o.inputs[0])
def construir(s,n):
    # El busto mira al viento; la nuca se deshace primero y lo ultimo que queda es el perfil: una mascara vacia.
    z0=float(suelo(np.array([0.]),np.array([0.]))[0])-HUNDE; rot=Matrix.Rotation(R0,4,'Z'); T=Matrix.Translation((0,0,z0))@rot
    b=B._fina(2); b.transform(T); b.normal_update(); me=bpy.data.meshes.new('Piel'); b.to_mesh(me); nv=len(me.vertices); co=np.empty(nv*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); no=np.empty(nv*3,np.float32); me.vertices.foreach_get('normal',no); no=no.reshape(-1,3)
    # Cuadro en que el viento alcanza cada punto: de sotavento (+X) al rostro (-X), con lenguas de ruido; la coronilla antes que el pecho.
    ru=np.array([noise.noise(Vector(p)*7)*.6+noise.noise(Vector(p)*19)*.30+noise.noise(Vector(p)*55)*.13 for p in co],np.float32)
    u=-(co[:,0]-co[:,0].min())/np.ptp(co[:,0])*1.0+.15*ru-.22*(co[:,2]-z0)/.5+.55*np.exp(-((co[:,2]-z0)/.11)**2); q=np.argsort(np.argsort(u))/nv; te=SUELTA+(n-SUELTA)*(q/.70)**(1/1.3)
    te=np.where(co[:,0]>co[:,0].min()+.10,np.minimum(te,132-20*np.clip((co[:,0]-co[:,0].min()-.10)/.1,0,1)),te)   # sin islas sueltas al final
    h=.013; dentro=co-no*h
    # Una sola malla: piel y pared interior (caras invertidas).
    ca=np.array([p.vertices[:] if len(p.vertices)==4 else (*p.vertices,-1) for p in me.polygons]); caras=[tuple(x for x in f if x>=0) for f in ca]; o=malla('Busto',np.vstack([co,dentro]).tolist(),caras+[tuple(nv+x for x in reversed(f)) for f in caras],None,True)
    uv0=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uv0); uv0=uv0.reshape(-1,2); ls=[list(p.loop_indices) for p in me.polygons]; ord2=np.array([i for l in ls for i in l]+[i for l in ls for i in l[::-1]]); uv=o.data.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv',uv0[ord2].ravel())
    at=o.data.attributes.new('te','FLOAT','POINT'); at.data.foreach_set('value',np.concatenate([te,te]).astype(np.float32)); ad=o.data.attributes.new('dentro','FLOAT','POINT'); ad.data.foreach_set('value',np.concatenate([np.zeros(nv),np.ones(nv)]).astype(np.float32))
    M=B.marmol().copy(); N=M.node_tree; p=N.nodes['Principled BSDF']; K=N.links.new; o.data.materials.append(M)
    def mt(op,x,y=None,sat=False):
        m=N.nodes.new('ShaderNodeMath'); m.operation=op; m.use_clamp=sat
        for j,v in enumerate((x,y)):
            if v is None: continue
            if isinstance(v,(int,float)): m.inputs[j].default_value=v
            else: K(v,m.inputs[j])
        return m.outputs[0]
    def atr(nm): a=N.nodes.new('ShaderNodeAttribute'); a.attribute_name=nm; return a.outputs['Fac']
    tc=N.nodes.new('ShaderNodeTexCoord'); nz=N.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=210; nz.inputs['Detail'].default_value=5; nz.inputs['Roughness'].default_value=.75; K(tc.outputs['Object'],nz.inputs['Vector'])
    cu=N.nodes.new('ShaderNodeValue'); cu.name='cuadro'; falta=mt('ADD',mt('SUBTRACT',atr('te'),cu.outputs[0]),mt('MULTIPLY',mt('SUBTRACT',nz.outputs[0],.5),16)); K(mt('GREATER_THAN',falta,0),p.inputs['Alpha'])
    cerca=mt('SUBTRACT',1,mt('DIVIDE',falta,13),True); seco=mt('MAXIMUM',mt('POWER',cerca,.8),mt('MULTIPLY',atr('dentro'),.85))
    vo=N.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=620; K(tc.outputs['Object'],vo.inputs['Vector']); sc=N.nodes.new('ShaderNodeSeparateColor'); K(vo.outputs['Color'],sc.inputs[0]); cr=N.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.26,.23,.19,1); cr.color_ramp.elements[1].color=(.80,.75,.67,1); K(sc.outputs[0],cr.inputs[0])
    l=p.inputs['Base Color'].links[0].from_socket; mx=N.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; K(seco,mx.inputs[0]); K(l,mx.inputs[6]); K(cr.outputs[0],mx.inputs[7]); K(mx.outputs[2],p.inputs['Base Color'])
    l=p.inputs['Roughness'].links[0].from_socket; K(mt('MAXIMUM',l,mt('MULTIPLY',seco,.9)),p.inputs['Roughness']); K(mt('MULTIPLY',mt('SUBTRACT',1,seco,True),.12),p.inputs['Coat Weight'])
    l=p.inputs['Normal'].links[0].from_socket; bu=N.nodes.new('ShaderNodeBump'); bu.inputs['Distance'].default_value=.0022; K(seco,bu.inputs['Strength']); K(mt('SUBTRACT',nz.outputs[0],mt('MULTIPLY',vo.outputs['Distance'],.6)),bu.inputs['Height']); K(l,bu.inputs['Normal']); K(bu.outputs[0],p.inputs['Normal'])
    # Granos: nacen donde y cuando la piel desaparece.
    rg=np.random.default_rng(3); me.calc_loop_triangles(); tr=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',tr); tr=tr.reshape(-1,3); a,b_,c_=co[tr[:,0]],co[tr[:,1]],co[tr[:,2]]; ar=np.linalg.norm(np.cross(b_-a,c_-a),axis=1); NG=620000; t=rg.choice(len(tr),NG,p=ar/ar.sum()); w=rg.random((NG,2)); f=w.sum(1)>1; w[f]=1-w[f]; w=np.c_[1-w.sum(1),w]
    P0=np.einsum('ij,ijk->ik',w,co[tr[t]]); T0=(w*te[tr[t]]).sum(1); NN=np.einsum('ij,ijk->ik',w,no[tr[t]]); P0=P0-NN*rg.random((NG,1))*h*.9+NN*.0006
    nace=T0+rg.exponential(4,NG)-6+rg.normal(0,1.5,NG); nace=nace+2.6*np.sin(nace*.62+P0[:,2]*26)+1.6*np.sin(nace*1.35-P0[:,2]*61+P0[:,1]*30); k=nace<n; g=A.Granos(P0[k],nace[k],A.mat_grano((.86,.82,.75),.5),(.00016,.00075),(.55,.05,.035),.42,(.09,.8),suelo,5,v0=NN[k]*.10)
    # Arena que corre a ras de la duna.
    m=26000; P1=np.c_[rg.uniform(-1.6,1.0,m),rg.uniform(-1.2,1.0,m),np.zeros(m)]; P1[:,2]=suelo(P1[:,0],P1[:,1])+rg.exponential(.006,m); g1=A.Granos(P1,rg.uniform(-55,n,m),A.mat_grano((.70,.64,.55),.4),(.0002,.0006),(.8,.04,.012),.16,(.12,.9),suelo,9,vida=70)
    grano_encendido(g,(.66,.80,1.0),2.6,21); grano_encendido(g1,(.55,.68,.90),1.3,22)
    def cuadro(f):
        cu.outputs[0].default_value=f; x=np.clip((te-f)/15,0,1); x=1-x*x*(3-2*x); fu=co-no*(h*.96*x)[:,None]; o.data.vertices.foreach_set('co',np.vstack([fu,dentro]).astype(np.float32).ravel()); o.data.update(); g.cuadro(f); g1.cuadro(f)
    A.al_cuadro(cuadro); bpy.data.meshes.remove(me)
    A.terreno(suelo,-1.9,2.3,-1.9,2.2,840,760,A.mat_arena((.17,.142,.112)),'Duna',None)
    lej=A.mat_arena((.13,.12,.11),3,rizo=.01,largo=.2); b=lej.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(.35,.58,1,1); b.inputs['Emission Strength'].default_value=.007
    for y,h2,sm in((9,.35,1),(26,1.7,5),(70,6.5,9)):   # crestas lejanas
        A.terreno(lambda X,Y:-.6+h2*(.5+.9*A.perlin(X/(y*.42)+sm,Y*0+sm,sm))*np.clip((Y-y*.35)/(y*.65),0,1)**1.2,-y,y,y*.3,y,160,40,lej,'Lejos')
    # Noche con luna detras a la derecha: los granos se encienden a contraluz.
    w=s.world; W=w.node_tree; bg=W.nodes['Background']; tc=W.nodes.new('ShaderNodeTexCoord'); sx=W.nodes.new('ShaderNodeSeparateXYZ'); W.links.new(tc.outputs['Generated'],sx.inputs[0]); r=W.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='EASE'; e=r.color_ramp.elements; e[0].position=0; e[0].color=(.030,.052,.092,1); e[1].position=.35; e[1].color=(.0025,.0055,.013,1); W.links.new(sx.outputs[2],r.inputs[0]); W.links.new(r.outputs[0],bg.inputs[0])
    # La duna recibe menos contraluz que el marmol y los granos: el desierto queda oscuro.
    cg=bpy.data.collections.new('Iluminados'); [cg.objects.link(x) for x in(o,g.o,g1.o)]; ca=bpy.data.collections.new('Suelo'); [ca.objects.link(x) for x in s.collection.objects if x.name.startswith(('Duna','Lejos'))]
    La=luz('AREA',(1.5,2.6,1.25),190,(.15,0,.25),.5,(.62,.78,1.0)); La.light_linking.receiver_collection=cg; Lb=luz('AREA',(2.1,3.4,1.1),46,(.15,0,.1),.5,(.55,.72,1.0)); Lb.light_linking.receiver_collection=ca
    luz('AREA',(-1.7,1.5,.75),38,(0,0,.3),.35,(.55,.72,1.0)); luz('AREA',(-1.2,-2.2,1.2),2.2,(0,0,.25),1.2,(.45,.62,1.0))
    s.cycles.transparent_max_bounces=32; s.cycles.max_bounces=4; s.cycles.adaptive_threshold=.05; s.render.use_motion_blur=True; s.render.motion_blur_shutter=.35; grano_de_cine(s)
    c=camara((.20,-2.55,.22),(.30,0,.175),72,foco=(0,0,.20),f=2.8)
    recorrido(c,[(1,(.12,-2.55,.20),(.27,0,.172)),(n,(.28,-2.25,.17),(.26,0,.185))],.003)

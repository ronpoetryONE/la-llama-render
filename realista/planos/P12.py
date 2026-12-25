from nucleo import *
from bloqueg import *
import numpy as np
AJUSTES=dict(muestras=48,paso=1)
REV=74          # cuadro en que la voz dice «ilusion»
SONIDOS=[(REV,'bubblePop',.16)]
def material_pompa(origen):
    """Pelicula delgada de agua jabonosa: interferencia calculada por color segun espesor y angulo; el espesor corre y se escurre hacia abajo."""
    M=bpy.data.materials.new('Pompa'); M.use_nodes=True; N,K,mt,mz,ruido=nodos(M); N.nodes.remove(N.nodes['Principled BSDF']); out=N.nodes['Material Output']
    tc=N.nodes.new('ShaderNodeTexCoord').outputs['Object']; F=bpy.context.scene.frame_end
    def r4(vec,e,vel,det,dis=0):
        t=N.nodes.new('ShaderNodeTexNoise'); t.noise_dimensions='4D'; t.inputs['Scale'].default_value=e; t.inputs['Detail'].default_value=det; t.inputs['Distortion'].default_value=dis; K(vec,t.inputs['Vector'])
        for f in(1,F): t.inputs['W'].default_value=f/24*vel; t.inputs['W'].keyframe_insert('default_value',frame=f)
        return t
    q=N.nodes.new('ShaderNodeMapping'); q.inputs['Scale'].default_value=(1,1,2.3); K(tc,q.inputs[0])
    w=r4(q.outputs[0],1.5,.10,2); vm=N.nodes.new('ShaderNodeVectorMath'); vm.operation='SCALE'; K(w.outputs[1],vm.inputs[0]); vm.inputs['Scale'].default_value=1.15
    va=N.nodes.new('ShaderNodeVectorMath'); K(q.outputs[0],va.inputs[0]); K(vm.outputs[0],va.inputs[1])
    a=r4(va.outputs[0],1.7,.16,5,.6).outputs[0]
    sx=N.nodes.new('ShaderNodeSeparateXYZ'); K(tc,sx.inputs[0]); alto=mt('ADD',mt('MULTIPLY',sx.outputs[2],.5),.5)
    esp=mt('ADD',mt('ADD',mt('MULTIPLY',mt('POWER',mt('SUBTRACT',1.02,alto,sat=True),1.1),620),170),mt('MULTIPLY',mt('SUBTRACT',a,.5),620)); esp=mt('MAXIMUM',esp,30)   # nm
    g=N.nodes.new('ShaderNodeNewGeometry'); dp=N.nodes.new('ShaderNodeVectorMath'); dp.operation='DOT_PRODUCT'; K(g.outputs['Incoming'],dp.inputs[0]); K(g.outputs['Normal'],dp.inputs[1]); cos=mt('ABSOLUTE',dp.outputs['Value'])
    cost=mt('SQRT',mt('SUBTRACT',1,mt('MULTIPLY',mt('SUBTRACT',1,mt('MULTIPLY',cos,cos)),.5653)))
    can=[]
    for lam in(640,540,455): 
        f=mt('SINE',mt('DIVIDE',mt('MULTIPLY',mt('MULTIPLY',esp,cost),2*math.pi*1.33),lam)); can.append(mt('ADD',mt('MULTIPLY',mt('MULTIPLY',f,f),.80),.14))
    cb=N.nodes.new('ShaderNodeCombineColor'); [K(c,cb.inputs[i]) for i,c in enumerate(can)]
    fr=mt('ADD',.045,mt('MULTIPLY',mt('POWER',mt('SUBTRACT',1,cos,sat=True),3.6),.95)); refl=mt('MULTIPLY',fr,4.6)
    col=N.nodes.new('ShaderNodeVectorMath'); col.operation='SCALE'; K(cb.outputs[0],col.inputs[0]); K(refl,col.inputs['Scale'])
    mn=N.nodes.new('ShaderNodeVectorMath'); mn.operation='MINIMUM'; K(col.outputs[0],mn.inputs[0]); mn.inputs[1].default_value=(1,1,1)
    gl=N.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=0; BR=N.nodes.new('ShaderNodeVectorMath'); BR.operation='MULTIPLY_ADD'; K(mn.outputs[0],BR.inputs[2]); BR.inputs[1].default_value=(1,.86,.62); K(BR.outputs[0],gl.inputs[0])
    tr=N.nodes.new('ShaderNodeBsdfTransparent'); iv=N.nodes.new('ShaderNodeVectorMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=(1,1,1); s2=N.nodes.new('ShaderNodeVectorMath'); s2.operation='SCALE'; s2.inputs['Scale'].default_value=.85; K(mn.outputs[0],s2.inputs[0]); K(s2.outputs[0],iv.inputs[1]); K(iv.outputs[0],tr.inputs[0])
    ad=N.nodes.new('ShaderNodeAddShader'); K(gl.outputs[0],ad.inputs[0]); K(tr.outputs[0],ad.inputs[1])
    # agujero que se abre: angulo desde el punto de ruptura, con borde festoneado
    nz=N.nodes.new('ShaderNodeVectorMath'); nz.operation='NORMALIZE'; K(tc,nz.inputs[0]); d2=N.nodes.new('ShaderNodeVectorMath'); d2.operation='DOT_PRODUCT'; K(nz.outputs[0],d2.inputs[0]); d2.inputs[1].default_value=origen; ang=mt('ARCCOSINE',mt('MULTIPLY',d2.outputs['Value'],.99999))
    ang=mt('ADD',ang,mt('ADD',mt('MULTIPLY',mt('SUBTRACT',ruido(nz.outputs[0],7,2),.5),.16),mt('MULTIPLY',mt('SUBTRACT',ruido(nz.outputs[0],26,2),.5),.07)))
    fre=N.nodes.new('ShaderNodeValue'); fre.name='Frente'
    for f in range(1,F+1): fre.outputs[0].default_value=frente(f); fre.outputs[0].keyframe_insert('default_value',frame=f)
    bd=mt('MULTIPLY',mt('POWER',mt('SUBTRACT',1,mt('DIVIDE',mt('ABSOLUTE',mt('SUBTRACT',ang,fre.outputs[0])),.045),sat=True),2),.8); K(bd,BR.inputs[0])   # cordon de liquido en el borde
    viva=mt('GREATER_THAN',ang,fre.outputs[0]); t0=N.nodes.new('ShaderNodeBsdfTransparent'); mx=N.nodes.new('ShaderNodeMixShader'); K(viva,mx.inputs[0]); K(t0.outputs[0],mx.inputs[1]); K(ad.outputs[0],mx.inputs[2]); K(mx.outputs[0],out.inputs[0]); return M
def frente(f):
    if f<REV: return -1.0
    t=(f-REV+.35)/15; return math.pi*1.08*min(1.2,t**.92)
def construir(s,n):
    # Vanitas: lo perfecto que no dura. El palacio dorado existe solo en el reflejo.
    s.cycles.transparent_max_bounces=24; s.cycles.glossy_bounces=3
    w=s.world; N=w.node_tree; bg=N.nodes['Background']; cielo('old_hall',1.35,giro=.6,res='2k',color=(1.0,.66,.30)); K=N.links.new
    # la camara ve un fondo azul de noche; el palacio solo lo ven los reflejos
    lp=N.nodes.new('ShaderNodeLightPath'); b2=N.nodes.new('ShaderNodeBackground'); mx=N.nodes.new('ShaderNodeMixShader'); tc=N.nodes.new('ShaderNodeTexCoord'); gr=N.nodes.new('ShaderNodeValToRGB')
    dp=N.nodes.new('ShaderNodeVectorMath'); dp.operation='DISTANCE'; K(tc.outputs['Window'],dp.inputs[0]); dp.inputs[1].default_value=(.60,.42,0); K(dp.outputs['Value'],gr.inputs[0]); e=gr.color_ramp.elements; gr.color_ramp.interpolation='EASE'; e[0].color=(.020,.040,.085,1); e[1].position=.85; e[1].color=(.0012,.0025,.006,1)
    K(gr.outputs[0],b2.inputs[0]); b2.inputs[1].default_value=1.0; K(lp.outputs['Is Camera Ray'],mx.inputs[0]); K(bg.outputs[0],mx.inputs[1]); K(b2.outputs[0],mx.inputs[2]); K(mx.outputs[0],N.nodes['World Output'].inputs[0])
    R=.30; C0=Vector((0,0,1.5)); O=Vector((.52,-.62,.58)).normalized(); MP=material_pompa(tuple(O))
    def esfera(r,m,loc,sub=96):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=sub*2,ring_count=sub,radius=1,location=loc); o=bpy.context.object; o.scale=(r,)*3; o.data.materials.append(m); o.data.shade_smooth(); return o
    P=esfera(R,MP,C0); base=np.empty(len(P.data.vertices)*3,np.float32); P.data.vertices.foreach_get('co',base); base=base.reshape(-1,3)
    # pompas pequenas, delante y detras: profundidad (no revientan)
    M2=MP.copy(); M2.node_tree.animation_data_clear(); M2.node_tree.nodes['Frente'].outputs[0].default_value=-1; chicas=[]
    for r,x,y,z,k in((.050,-.50,-.75,1.36,1),(.030,.36,-1.05,1.66,2),(.085,.62,1.1,1.80,3),(.045,-.78,.9,1.72,4),(.022,-.30,-.35,1.80,5),(.030,.86,.4,1.30,6)):
        o=esfera(r,M2,(x,y,z),40); chicas.append((o,Vector((x,y,z)),k))
    # gotas: nacen cuando pasa el frente de la pelicula, salen tangentes, se frenan y caen
    rng=np.random.default_rng(5); ng=2600; v=rng.normal(size=(ng,3)); v/=np.linalg.norm(v,axis=1)[:,None]; o3=np.array(O); an=np.arccos(np.clip(v@o3,-1,1))
    nace=REV-.35+15*(np.clip(an/(math.pi*1.08),0,1.1))**(1/.92)
    tg=v*(v@o3)[:,None]-o3; tg/=np.maximum(np.linalg.norm(tg,axis=1)[:,None],1e-6); rad=np.exp(rng.normal(math.log(.00105),.55,ng)).clip(.0004,.0050)
    grupo=rng.normal(size=(ng,3)); vel=tg*rng.uniform(.15,.75,ng)[:,None]+v*rng.normal(.06,.12,ng)[:,None]+grupo*.05
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); ico=bpy.context.object; iv=np.array([q.co[:] for q in ico.data.vertices],np.float32); ic=np.array([p.vertices[:] for p in ico.data.polygons]); bpy.data.objects.remove(ico); m=len(iv)
    caras=(ic[None]+np.arange(ng)[:,None,None]*m).reshape(-1,3); G=malla('Gotas',np.zeros((ng*m,3)).tolist(),caras.tolist(),mat('Gota',(1,1,1),0,trans=1,ior=1.33),True)
    def cuadro(sc,*_):
        f=sc.frame_current; t=f/24; c=C0+Vector((.022*math.sin(t*.7),0,.018*math.sin(t*.9+1)+.012*t/4)); P.location=c
        x,y,z=base[:,0],base[:,1],base[:,2]; a=.020*math.sin(t*3.1); b=.013*math.sin(t*4.3+1); e=.007*math.sin(t*6.1+2); r=1+a*(1.5*z*z-.5)+b*(x*x-y*y)+e*(5*x*x*x-3*x)*.5
        P.data.vertices.foreach_set('co',(base*r[:,None]).ravel()); P.data.update(); P.hide_render=frente(f)>math.pi*1.12
        for o,p,k in chicas: o.location=p+Vector((.03*math.sin(t*.6+k),.02*math.sin(t*.5+k*2),.02*math.sin(t*.8+k*3)+.016*t))
        ed=np.maximum(0,(f-nace)/24); viv=f>=nace; k=3.2; fr=(1-np.exp(-k*ed))/k; cp=np.array(c)
        pos=cp+v*R+vel*fr[:,None]*1.7; pos[:,2]-=1.1*(ed-fr)/k*1.6          # camara lenta: gravedad a un cuarto
        d=vel/np.linalg.norm(vel,axis=1)[:,None]; est=1+2.6*np.exp(-ed*9)     # hilos que se recogen en gotas
        q=iv[None]*rad[:,None,None]; al=np.einsum('nij,nj->ni',q,d); q=q*(1/np.sqrt(est))[:,None,None]+al[:,:,None]*d[:,None,:]*(est-1/np.sqrt(est))[:,None,None]
        q=np.where(viv[:,None,None],q+pos[:,None,:],0).astype(np.float32); q[~viv]=(0,0,-50); G.data.vertices.foreach_set('co',q.ravel()); G.data.update()
    bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(cuadro); s.frame_set(1); cuadro(s)
    # un contraluz frio dibuja el contorno y enciende las gotas
    luz('AREA',(-1.2,1.6,2.6),16,tuple(C0),.5,FRIO); luz('AREA',(1.3,1.2,1.0),10,tuple(C0),.35,(1,.7,.4))
    c=camara((0,-2.6,1.46),(0,0,1.5),85,foco=(0,-.22,1.5),f=2.0)
    recorrido(c,[(1,(-.05,-3.98,1.47),(.0,0,1.505)),(n,(.03,-3.75,1.47),(.0,0,1.500))],.003)

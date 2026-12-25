from nucleo import *
from espejo import *
AJUSTES=dict(muestras=32,paso=2)
SUP=3.6
def haz(n,claves,r0,r1,z0,z1,color,semilla,vel,m0=.42,m1=.72):
    """Manto de luz que baja desde la superficie: conos de emision con bordes que se funden y vetas que se mueven."""
    M=bpy.data.materials.new('Haz'); M.use_nodes=True; N=M.node_tree; N.nodes.remove(N.nodes['Principled BSDF']); R=Red(N); tc=R.nodo('ShaderNodeTexCoord'); sx=R.nodo('ShaderNodeSeparateXYZ'); R.une(tc.outputs['Object'],sx.inputs[0])
    an=R.m('ARCTAN2',sx.outputs[1],sx.outputs[0]); rr=R.m('SQRT',R.m('ADD',R.m('MULTIPLY',sx.outputs[0],sx.outputs[0]),R.m('MULTIPLY',sx.outputs[1],sx.outputs[1]))); cx=R.nodo('ShaderNodeCombineXYZ'); R.une(R.m('DIVIDE',sx.outputs[0],rr),cx.inputs[0]); R.une(R.m('DIVIDE',sx.outputs[1],rr),cx.inputs[1]); R.une(R.m('MULTIPLY',sx.outputs[2],.10),cx.inputs[2])
    w=N.nodes.new('ShaderNodeValue').outputs[0]
    for f in(1,n): w.default_value=semilla*4+f/24*vel; w.keyframe_insert('default_value',frame=f)
    t=R.nodo('ShaderNodeTexNoise',noise_dimensions='4D'); t.inputs['Scale'].default_value=2.6; t.inputs['Detail'].default_value=3; R.une(cx.outputs[0],t.inputs['Vector']); R.une(w,t.inputs['W']); vet=R.rango(t.outputs[0],m0,m1,.12,1)
    lw=R.nodo('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; bor=R.m('POWER',R.m('SUBTRACT',1,lw.outputs['Facing']),1.7)
    zz=R.m('DIVIDE',R.m('SUBTRACT',sx.outputs[2],z0),z1-z0); lar=R.m('MULTIPLY',R.rango(zz,0,.42),R.m('ADD',.35,R.m('MULTIPLY',zz,.9))); lar=R.m('MULTIPLY',lar,R.rango(zz,.93,1,1,0))
    fu=R.valor(claves); q=R.m('MULTIPLY',R.m('MULTIPLY',R.m('MULTIPLY',vet,bor),lar),fu)
    e=R.nodo('ShaderNodeEmission'); e.inputs[0].default_value=(*color,1); R.une(q,e.inputs[1]); tr=R.nodo('ShaderNodeBsdfTransparent'); ad=R.nodo('ShaderNodeAddShader'); R.une(e.outputs[0],ad.inputs[0]); R.une(tr.outputs[0],ad.inputs[1]); R.une(ad.outputs[0],N.nodes['Material Output'].inputs['Surface'])
    V=[];C=[];s=64
    for j in(0,1):
        for k in range(s): r=(r0,r1)[j]; V.append((r*math.cos(k*math.tau/s),r*math.sin(k*math.tau/s),(z0,z1)[j]))
    for k in range(s): C.append((k,(k+1)%s,s+(k+1)%s,s+k))
    o=malla('Haz',V,C,M,True); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False; return o
def superficie(n):
    """La superficie vista desde abajo: ventana de Snell dorada, red de ondas y total oscuridad alrededor."""
    M=bpy.data.materials.new('Superficie'); M.use_nodes=True; N=M.node_tree; N.nodes.remove(N.nodes['Principled BSDF']); R=Red(N); g=R.nodo('ShaderNodeNewGeometry'); sx=R.nodo('ShaderNodeSeparateXYZ'); R.une(g.outputs['Position'],sx.inputs[0]); w=N.nodes.new('ShaderNodeValue').outputs[0]
    for f in(1,n): w.default_value=f/24*.42; w.keyframe_insert('default_value',frame=f)
    def rz(esc,det,ww):
        t=R.nodo('ShaderNodeTexNoise',noise_dimensions='4D'); t.inputs['Scale'].default_value=esc; t.inputs['Detail'].default_value=det; R.une(g.outputs['Position'],t.inputs['Vector']); R.une(ww,t.inputs['W']); return t
    d=rz(.9,2,w); v=R.nodo('ShaderNodeVectorMath',operation='SCALE'); vs=R.nodo('ShaderNodeVectorMath',operation='SUBTRACT'); R.une(d.outputs['Color'],vs.inputs[0]); vs.inputs[1].default_value=(.5,.5,.5); R.une(vs.outputs[0],v.inputs[0]); v.inputs['Scale'].default_value=1.1; ad=R.nodo('ShaderNodeVectorMath',operation='ADD'); R.une(g.outputs['Position'],ad.inputs[0]); R.une(v.outputs[0],ad.inputs[1])
    def red(esc,ww):  # crestas de ruido = red de causticas
        t=R.nodo('ShaderNodeTexNoise',noise_dimensions='4D'); t.inputs['Scale'].default_value=esc; t.inputs['Detail'].default_value=1; R.une(ad.outputs[0],t.inputs['Vector']); R.une(ww,t.inputs['W']); return R.m('POWER',R.m('SUBTRACT',1,R.m('MINIMUM',1,R.m('MULTIPLY',R.m('ABSOLUTE',R.m('SUBTRACT',t.outputs[0],.5)),9))),6)
    ca=R.m('ADD',red(2.0,w),R.m('MULTIPLY',red(4.6,R.m('MULTIPLY',w,1.4)),.6)); fi=rz(3.2,2,R.m('MULTIPLY',w,1.6)); x=R.m('ADD',sx.outputs[0],R.m('MULTIPLY',R.m('SUBTRACT',d.outputs[0],.5),1.7)); y=sx.outputs[1]; r=R.m('ADD',R.m('SQRT',R.m('ADD',R.m('MULTIPLY',x,x),R.m('MULTIPLY',y,y))),R.m('MULTIPLY',R.m('SUBTRACT',fi.outputs[0],.5),1.5))
    ven=R.rango(r,.2,3.1,1,0); nuc=R.m('POWER',R.rango(r,0,1.35,1,0),1.6)
    cr=R.nodo('ShaderNodeValToRGB'); R.une(ven,cr.inputs[0]); e=cr.color_ramp.elements; e[0].color=(.004,.022,.030,1); e[1].color=(1,.70,.34,1)
    for p,c in((.30,(.012,.075,.085,1)),(.58,(.12,.22,.16,1)),(.80,(.75,.46,.17,1))): q=e.new(p); q.color=c
    f0=R.valor([(1,.10),(84,.12),(140,.42),(n,.72)]); fz=R.m('MULTIPLY',R.m('ADD',R.m('ADD',.28,R.m('MULTIPLY',ca,1.0)),R.m('MULTIPLY',nuc,1.5)),f0)
    em=R.nodo('ShaderNodeEmission'); R.une(cr.outputs[0],em.inputs[0]); R.une(fz,em.inputs[1]); tr=R.nodo('ShaderNodeBsdfTransparent'); mx=R.nodo('ShaderNodeMixShader'); R.une(R.rango(r,2.6,5.5,1,0),mx.inputs[0]); R.une(tr.outputs[0],mx.inputs[1]); R.une(em.outputs[0],mx.inputs[2]); R.une(mx.outputs[0],N.nodes['Material Output'].inputs['Surface']); o=plano(60,(0,0,SUP),M); o.visible_shadow=False; return o
def brasa(n,vida):
    """Un trozo de carbon con el fuego por dentro. vida: [(cuadro,0..1)]."""
    M=mat('Carbon',(.016,.013,.012),.85); N=M.node_tree; b=N.nodes['Principled BSDF']; R=Red(N); tc=R.nodo('ShaderNodeTexCoord'); v=tc.outputs['Object']
    vo=R.nodo('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); vo.inputs['Scale'].default_value=62; dv=R.nodo('ShaderNodeTexNoise'); dv.inputs['Scale'].default_value=50; R.une(v,dv.inputs['Vector']); mx=R.nodo('ShaderNodeMix',data_type='VECTOR'); mx.inputs[0].default_value=.022; R.une(v,mx.inputs[4]); R.une(dv.outputs['Color'],mx.inputs[5]); R.une(mx.outputs[1],vo.inputs['Vector'])
    gr=R.rango(vo.outputs['Distance'],.0,.16,1,0); ma=R.rango(R.ruido(v,34,3),.36,.64); vi=R.valor(vida); lat=N.nodes.new('ShaderNodeValue').outputs[0]
    for f in range(1,n+1,2): lat.default_value=.5+.5*noise.noise(Vector((f*.05,3,1))); lat.keyframe_insert('default_value',frame=f)
    um=R.rango(R.m('ADD',ma,R.m('MULTIPLY',lat,.12)),R.m('SUBTRACT',1.02,vi),R.m('SUBTRACT',1.35,vi)); cal=R.m('MULTIPLY',R.m('ADD',R.m('MULTIPLY',gr,.9),R.m('MULTIPLY',ma,.35)),R.m('ADD',um,R.m('MULTIPLY',gr,R.m('MULTIPLY',vi,.25)))); cr=R.nodo('ShaderNodeValToRGB'); R.une(cal,cr.inputs[0]); e=cr.color_ramp.elements; e[0].color=(.35,.02,.0,1); e[1].color=(1,.52,.16,1); q=e.new(.45); q.color=(1,.16,.02,1)
    R.une(cr.outputs[0],b.inputs['Emission Color']); R.une(R.m('MULTIPLY',R.m('POWER',cal,1.6),5.5),b.inputs['Emission Strength']); bu=R.nodo('ShaderNodeBump'); bu.inputs['Distance'].default_value=.0016; R.une(R.m('SUBTRACT',1,gr),bu.inputs['Height']); R.une(bu.outputs[0],b.inputs['Normal'])
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6,radius=.021); o=bpy.context.object; o.name='Brasa'; o.data.materials.append(M); o.data.shade_smooth()
    for q in o.data.vertices:
        p=q.co.copy(); u=p.normalized(); k=1+.30*noise.noise(u*1.5+Vector((3,1,2)))+.13*noise.noise(u*4)+.05*noise.noise(u*11); c=noise.cell(u*2.3); k*=1+.05*c; q.co=Vector((p.x*1.12,p.y*.9,p.z*.88))*k
    return o
def construir(s,n):
    # Se hunde y casi se apaga; en «Dios» (cuadro 92) baja la luz, la envuelve y la sube hasta la superficie de oro.
    w=s.world; N=w.node_tree; R=Red(N); tc=R.nodo('ShaderNodeTexCoord'); sx=R.nodo('ShaderNodeSeparateXYZ'); R.une(tc.outputs['Generated'],sx.inputs[0]); cr=R.nodo('ShaderNodeValToRGB'); R.une(R.rango(sx.outputs[2],-.7,1,0,1,False),cr.inputs[0]); e=cr.color_ramp.elements; e[0].color=(.0012,.0045,.0085,1); e[1].color=(.018,.085,.10,1); q=e.new(.42); q.color=(.004,.020,.032,1); R.une(cr.outputs[0],N.nodes['Background'].inputs[0]); anima(N.nodes['Background'].inputs[1],'default_value',[(1,1.0),(84,.62),(150,1.5),(n,2.0)])
    superficie(n); B=brasa(n,[(1,.92),(40,.62),(86,.20),(104,.22),(150,.85),(n,1.0)])
    def zb(f):
        if f<=92: t=f/92; return .62-1.25*(1-(1-t)**1.5)
        t=(f-92)/(n-92); return -.63+3.25*(suave(t)*.75+t**2.2*.25)
    for f in range(1,n+1,2):
        sw=1-min(1,max(0,(f-92)/70)); B.location=(.035*math.sin(f*.045)*sw+.012*math.sin(f*.09),.02*math.sin(f*.031)*sw,zb(f)); B.rotation_euler=(f*.013,.4*math.sin(f*.02),f*.017); B.keyframe_insert('location',frame=f); B.keyframe_insert('rotation_euler',frame=f)
    L=luz('POINT',(0,0,0),.1,tam=.02,color=(1,.33,.08)); L.parent=B; L.visible_glossy=False; L.visible_camera=False; L.data.use_shadow=False; anima(L.data,'energy',[(1,.34),(40,.2),(86,.035),(104,.045),(150,.40),(n,.6)])
    # el halo tibio en el agua, siempre frente a la camara
    H=bpy.data.materials.new('Halo'); H.use_nodes=True; NH=H.node_tree; NH.nodes.remove(NH.nodes['Principled BSDF']); Q=Red(NH); tc=Q.nodo('ShaderNodeTexCoord'); ln=Q.nodo('ShaderNodeVectorMath',operation='LENGTH'); Q.une(tc.outputs['Object'],ln.inputs[0]); hh=Q.m('POWER',Q.rango(ln.outputs['Value'],0,.34,1,0),4.2); fu=Q.valor([(1,.34),(40,.2),(86,.045),(104,.055),(150,.42),(n,.6)]); em=Q.nodo('ShaderNodeEmission'); em.inputs[0].default_value=(1,.30,.07,1); Q.une(Q.m('MULTIPLY',hh,fu),em.inputs[1]); tr=Q.nodo('ShaderNodeBsdfTransparent'); ad=Q.nodo('ShaderNodeAddShader'); Q.une(em.outputs[0],ad.inputs[0]); Q.une(tr.outputs[0],ad.inputs[1]); Q.une(ad.outputs[0],NH.nodes['Material Output'].inputs['Surface'])
    ha=plano(.7,(0,0,0),H); ha.visible_shadow=False; ha.visible_diffuse=False
    # mantos de luz
    haz(n,[(1,0),(86,0),(128,.20),(n,.26)],.10,.42,-1.3,SUP,(1,.66,.30),1,.5); haz(n,[(1,0),(92,0),(140,.12),(n,.17)],.24,.95,-1.2,SUP,(1,.74,.42),2,.4); haz(n,[(1,.035),(84,.035),(150,.07),(n,.09)],.7,2.0,-.8,SUP,(.36,.78,.72),3,.3,.5,.75)
    so=luz('SPOT',(0,0,SUP-.1),0,(0,0,-2),.10,(1,.74,.42),angulo=math.radians(24),mezcla=1); so.visible_glossy=False; anima(so.data,'energy',[(1,0),(88,0),(135,150),(n,260)])
    # nieve marina y burbujas
    polvo(900,(0,.3,1.0),(2.4,2.6,5.0),.0013,(.012,.006,-.03),(.75,.85,.8),.012,3); polvo(120,(0,-.35,1.0),(.9,.4,5.0),.0016,(.02,.0,-.02),(.75,.85,.8),.01,9)
    vid=mat('Burbuja',(1,1,1),.0,trans=1,ior=.75); rnd=random.Random(8); bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=1); bm=bpy.context.object.data; bm.shade_smooth(); bm.materials.append(vid); bpy.data.objects.remove(bpy.context.object)
    for i in range(46):
        o=bpy.data.objects.new('Burbuja',bm); s.collection.objects.link(o); o.visible_shadow=False; f0=rnd.randint(-10,n-20) if i<34 else rnd.randint(96,150); r=.0011+.0042*rnd.random()**2.2; o.scale=(r,r,r*.86); vz=.16+r*42; x0,y0=rnd.gauss(0,.012),rnd.gauss(0,.012); z0=zb(max(1,f0)); fa=rnd.random()*6
        for f in range(max(1,f0),n+1,3):
            t=(f-f0)/24; o.location=(x0+.014*math.sin(t*5+fa)*min(1,t*2)+rnd.gauss(0,.0004)+x0*t*1.5,y0+.012*math.cos(t*4.3+fa)*min(1,t*2)+y0*t*1.5,z0+.02+vz*t); o.keyframe_insert('location',frame=f)
        o.hide_render=True; o.keyframe_insert('hide_render',frame=max(0,f0-1)); o.hide_render=False; o.keyframe_insert('hide_render',frame=max(1,f0))
    # camara: baja con ella, se detiene en lo hondo y luego levanta la vista
    c=camara((0,-.62,.5),(0,0,.5),45,foco=(0,0,.5),f=2.0); prev=None; zs=zb(1)+.03
    for f in range(1,n+1):
        zs+=(zb(f)-zs)*.15; k=suave((f-118)/(n-118)); l=Vector((.05*math.sin(f*.01),-mezcla(.60,.98,k),mezcla(zs-.02,zs-.62,k))); m=Vector((0,0,mezcla(zs+.03,zb(f)+.26,k))); q=(m-l).to_track_quat('-Z','Y')
        if prev: q.make_compatible(prev)
        prev=q.copy(); c.location=l; c.rotation_quaternion=q; c.keyframe_insert('location',frame=f); c.keyframe_insert('rotation_quaternion',frame=f); bl=Vector((0,0,zb(f))); c.data.dof.focus_distance=(bl-l).length; c.data.dof.keyframe_insert('focus_distance',frame=f); c.data.lens=mezcla(45,32,k); c.data.keyframe_insert('lens',frame=f)
        ha.location=bl+(bl-l).normalized()*.03; ha.rotation_mode='QUATERNION'; ha.rotation_quaternion=(l-bl).to_track_quat('Z','Y'); ha.keyframe_insert('location',frame=f); ha.keyframe_insert('rotation_quaternion',frame=f)

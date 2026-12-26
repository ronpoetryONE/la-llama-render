from nucleo import *
from espejo import *
AJUSTES=dict(muestras=22,paso=2)
HUNDE=1; SUBE=92   # burbujas: mientras se hunde y cuando la luz lo levanta
SONIDOS=[(HUNDE,'v2_burbujas',.12,'largo'),(SUBE,'v2_burbujas',.08,'largo')]
BAJA=[(78,6.6),(122,-3.4)]   # frente del haz: cruza el farol hacia el cuadro 108 («Dios quien lo rescato»)
SUP=5.2
def haz(n,claves,r0,r1,z0,z1,color,semilla,vel,inclina=(0,0),baja=None,ancho=2.0):
    """Manto de luz que baja desde la superficie: conos de emision con bordes que se funden y vetas que se mueven."""
    M=bpy.data.materials.new('Haz'); M.use_nodes=True; N=M.node_tree; N.nodes.remove(N.nodes['Principled BSDF']); R=Red(N); tc=R.nodo('ShaderNodeTexCoord'); sx=R.nodo('ShaderNodeSeparateXYZ'); R.une(tc.outputs['Object'],sx.inputs[0])
    an=R.m('ARCTAN2',sx.outputs[1],sx.outputs[0]); rr=R.m('SQRT',R.m('ADD',R.m('MULTIPLY',sx.outputs[0],sx.outputs[0]),R.m('MULTIPLY',sx.outputs[1],sx.outputs[1]))); cx=R.nodo('ShaderNodeCombineXYZ'); R.une(R.m('DIVIDE',sx.outputs[0],rr),cx.inputs[0]); R.une(R.m('DIVIDE',sx.outputs[1],rr),cx.inputs[1]); R.une(R.m('MULTIPLY',sx.outputs[2],.10),cx.inputs[2])
    w=N.nodes.new('ShaderNodeValue').outputs[0]
    for f in(1,n): w.default_value=semilla*4+f/24*vel; w.keyframe_insert('default_value',frame=f)
    
    # tres tamanos de veta multiplicados: grupos anchos, rayos dentro de cada grupo y cortes a lo largo. Nunca un peine parejo.
    def ru(vec,e,det,vv):
        t=R.nodo('ShaderNodeTexNoise',noise_dimensions='4D'); t.inputs['Scale'].default_value=e; t.inputs['Detail'].default_value=det; R.une(vec,t.inputs['Vector']); R.une(R.m('MULTIPLY',w,vv),t.inputs['W']); return t.outputs[0]
    grupo=R.rango(ru(cx.outputs[0],ancho,1,.8),.32,.74); rayo=R.rango(ru(cx.outputs[0],ancho*2.7,2,1.3),.28,.80,.22,1); largo=R.rango(ru(tc.outputs['Object'],.55,2,1.6),.30,.68,.15,1); vet=R.m('ADD',.05,R.m('MULTIPLY',R.m('MULTIPLY',grupo,rayo),largo))
    lejos=R.rango(R.m('DIVIDE',sx.outputs[1],rr),-.75,.55,.16,1)   # casi todo el haz queda detras del farol: delante solo un velo
    lw=R.nodo('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; bor=R.m('POWER',R.m('SUBTRACT',1,lw.outputs['Facing']),1.7)
    zz=R.m('DIVIDE',R.m('SUBTRACT',sx.outputs[2],z0),z1-z0); lar=R.m('MULTIPLY',R.rango(zz,0,.42),R.m('ADD',.35,R.m('MULTIPLY',zz,.9))); ge=R.nodo('ShaderNodeNewGeometry'); sg=R.nodo('ShaderNodeSeparateXYZ'); R.une(ge.outputs['Position'],sg.inputs[0]); lar=R.m('MULTIPLY',lar,R.rango(sg.outputs[2],SUP-1.1,SUP-.12,1,0))
    fu=R.valor(claves); q=R.m('MULTIPLY',R.m('MULTIPLY',R.m('MULTIPLY',R.m('MULTIPLY',vet,lejos),bor),lar),fu)
    if baja: fr=R.valor(baja); q=R.m('MULTIPLY',q,R.rango(R.m('SUBTRACT',sx.outputs[2],fr),0,2.2))
    e=R.nodo('ShaderNodeEmission'); e.inputs[0].default_value=(*color,1); R.une(q,e.inputs[1]); tr=R.nodo('ShaderNodeBsdfTransparent'); ad=R.nodo('ShaderNodeAddShader'); R.une(e.outputs[0],ad.inputs[0]); R.une(tr.outputs[0],ad.inputs[1]); R.une(ad.outputs[0],N.nodes['Material Output'].inputs['Surface'])
    V=[];C=[];s=64
    for j in(0,1):
        for k in range(s): r=(r0,r1)[j]; V.append((r*math.cos(k*math.tau/s),r*math.sin(k*math.tau/s),(z0,z1)[j]))
    for k in range(s): C.append((k,(k+1)%s,s+(k+1)%s,s+k))
    o=malla('Haz',V,C,M,True); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False; o.rotation_euler=(math.radians(inclina[0]),math.radians(inclina[1]),0); return o
def superficie(n):
    """Superficie real vista desde abajo: refraccion (ventana de Snell), ondas que la rompen y agua que se traga la distancia."""
    M=bpy.data.materials.new('Superficie'); M.use_nodes=True; N=M.node_tree; N.nodes.remove(N.nodes['Principled BSDF']); R=Red(N); g=R.nodo('ShaderNodeNewGeometry'); w=N.nodes.new('ShaderNodeValue').outputs[0]
    for f in(1,n): w.default_value=f/24*.55; w.keyframe_insert('default_value',frame=f)
    mp=R.nodo('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.80,1.35,1); mp.inputs['Rotation'].default_value=(0,0,.5); R.une(g.outputs['Position'],mp.inputs[0]); pos=mp.outputs[0]   # olas con rumbo, de borde liso: no nubes
    h=None
    for e,k,v in((.55,.62,.6),(1.7,.36,1),(4.9,.125,1.4),(13,.026,1.8)):
        t=R.nodo('ShaderNodeTexNoise',noise_dimensions='4D'); t.inputs['Scale'].default_value=e; t.inputs['Detail'].default_value=0; R.une(pos,t.inputs['Vector']); R.une(R.m('MULTIPLY',w,v),t.inputs['W']); q=R.m('MULTIPLY',t.outputs[0],k); h=q if h is None else R.m('ADD',h,q)
    bu=R.nodo('ShaderNodeBump'); bu.inputs['Distance'].default_value=.36; R.une(h,bu.inputs['Height']); gl=R.nodo('ShaderNodeBsdfGlass'); gl.inputs['IOR'].default_value=1.333; gl.inputs['Roughness'].default_value=.20; R.une(bu.outputs[0],gl.inputs['Normal'])
    lp=R.nodo('ShaderNodeLightPath'); em=R.nodo('ShaderNodeEmission'); em.inputs[0].default_value=(.0055,.0275,.0375,1); em.inputs[1].default_value=1; mx=R.nodo('ShaderNodeMixShader'); R.une(R.rango(lp.outputs['Ray Length'],1.5,10.5,0,1),mx.inputs[0]); R.une(gl.outputs[0],mx.inputs[1]); R.une(em.outputs[0],mx.inputs[2]); R.une(mx.outputs[0],N.nodes['Material Output'].inputs['Surface']); o=plano(200,(0,0,SUP),M); o.visible_shadow=False; o.visible_diffuse=False; return o
def construir(s,n):
    # El farol se hunde y casi se apaga; en «Dios» (cuadro 92) baja la luz, lo envuelve y lo sube hasta la superficie de oro.
    w=s.world; N=w.node_tree; R=Red(N); tc=R.nodo('ShaderNodeTexCoord'); sx=R.nodo('ShaderNodeSeparateXYZ'); R.une(tc.outputs['Generated'],sx.inputs[0]); z=sx.outputs[2]
    def rampa(x,cs):
        c=R.nodo('ShaderNodeValToRGB'); R.une(x,c.inputs[0]); e=c.color_ramp.elements; e[0].position,e[0].color=cs[0][0],(*cs[0][1],1); e[1].position,e[1].color=cs[-1][0],(*cs[-1][1],1)
        for p,q in cs[1:-1]: k=e.new(p); k.color=(*q,1)
        return c.outputs[0]
    hondo=rampa(R.rango(z,-.85,.0,0,1,False),[(0,(.0005,.0020,.0046)),(.55,(.0024,.0115,.0200)),(1,(.0055,.0275,.0375))])
    zs_=R.m('ADD',R.m('MULTIPLY',z,.905),R.m('MULTIPLY',sx.outputs[1],.425)); cie=rampa(R.rango(zs_,0,1,0,1,False),[(0,(.01,.03,.045)),(.55,(.012,.036,.042)),(.78,(.10,.045,.02)),(.90,(.36,.13,.022)),(.955,(1.1,.44,.085)),(.985,(4.2,2.0,.52)),(1,(20,12,4.6))])
    su=R.valor([(1,.10),(80,.08),(140,1.0),(210,3.4),(n,4.6)]); es=R.nodo('ShaderNodeVectorMath',operation='SCALE'); R.une(cie,es.inputs[0]); R.une(su,es.inputs['Scale']); lp=R.nodo('ShaderNodeLightPath'); arr=R.m('MULTIPLY',R.m('GREATER_THAN',z,0),R.m('GREATER_THAN',lp.outputs['Transmission Depth'],.5)); mx=R.nodo('ShaderNodeMix',data_type='RGBA'); R.une(arr,mx.inputs[0]); R.une(hondo,mx.inputs[6]); R.une(es.outputs[0],mx.inputs[7]); R.une(mx.outputs[2],N.nodes['Background'].inputs[0]); N.nodes['Background'].inputs[1].default_value=1
    superficie(n)
    B=bpy.data.objects.new('Hundido',None); s.collection.objects.link(B); vida=[(1,.95),(46,.62),(88,.20),(104,.22),(150,.85),(n,1.0)]
    P,F,l=lampara((0,0,-.13),1.0,1.5,rot=.5,semilla=6,encendida=vida,brillo=5); P.parent=B
    def zb(f):
        if f<=92: t=f/92; return .9-1.7*(1-(1-t)**1.6)
        t=(f-92)/(n-92); return -.80+4.6*(suave(t)*.7+t**2.1*.3)
    for f in range(1,n+1):
        k=1-suave((f-96)/70); B.location=(.07*math.sin(f*.040)*k,.03*math.sin(f*.031)*k,zb(f)); B.rotation_euler=((.30*math.sin(f*.028+.5)+.10)*k,(.42*math.sin(f*.036))*k,(.35*math.sin(f*.012)+f*.004)*k); B.keyframe_insert('location',frame=f); B.keyframe_insert('rotation_euler',frame=f)
    # el halo tibio en el agua, siempre frente a la camara
    H=bpy.data.materials.new('Halo'); H.use_nodes=True; NH=H.node_tree; NH.nodes.remove(NH.nodes['Principled BSDF']); Q=Red(NH); tc=Q.nodo('ShaderNodeTexCoord'); ln=Q.nodo('ShaderNodeVectorMath',operation='LENGTH'); Q.une(tc.outputs['Object'],ln.inputs[0]); hh=Q.m('POWER',Q.rango(ln.outputs['Value'],0,.62,1,0,False),6.5); fu=Q.valor([(1,.55),(46,.34),(88,.07),(104,.08),(150,.46),(n,.66)]); em=Q.nodo('ShaderNodeEmission'); em.inputs[0].default_value=(1,.30,.07,1); Q.une(Q.m('MULTIPLY',hh,fu),em.inputs[1]); tr=Q.nodo('ShaderNodeBsdfTransparent'); ad=Q.nodo('ShaderNodeAddShader'); Q.une(em.outputs[0],ad.inputs[0]); Q.une(tr.outputs[0],ad.inputs[1]); Q.une(ad.outputs[0],NH.nodes['Material Output'].inputs['Surface'])
    ha=plano(1.3,(0,0,0),H); ha.visible_shadow=False; ha.visible_diffuse=False; ha.visible_glossy=False; ha.visible_transmission=False
    # mantos de luz
    haz(n,[(1,0),(84,0),(100,.80),(n,.95)],.20,.46,-3.0,SUP,(1,.50,.15),1,.35,(0,3.5),BAJA,1.5); haz(n,[(1,0),(84,0),(110,.17),(n,.26)],.42,1.05,-3.0,SUP,(1,.58,.22),2,.30,(0,3),BAJA,1.9); haz(n,[(1,.20),(84,.13),(150,.24),(n,.30)],1.0,2.4,-3.2,SUP,(.20,.60,.70),3,.22,(0,7),None,2.3)
    so=luz('SPOT',(0,-.25,SUP-.1),0,(0,0,-2),.12,(1,.72,.40),angulo=math.radians(26),mezcla=1); so.visible_glossy=False; so.visible_transmission=False; anima(so.data,'energy',[(1,14),(88,8),(132,900),(n,1000)])
    for lo,en,ta,co in(((-1.1,.9,1.0),230,.9,(.25,.66,.90)),((.9,-1.5,.7),60,1.0,(.30,.60,.75))):   # la luz fria del agua acompana al farol
        q=luz('AREA',lo,en,(0,0,0),ta,co); q.visible_glossy=False; q.visible_transmission=False; sg=bpy.data.objects.new('Sigue',None); s.collection.objects.link(sg); q.parent=sg
        for f in range(1,n+1,2): sg.location=(0,0,zb(f)); sg.keyframe_insert('location',frame=f)
    polvo(1100,(0,.5,1.2),(3.2,3.2,6.5),.0016,(.012,.006,-.03),(.75,.85,.8),.03,3); polvo(150,(0,-.7,1.2),(1.2,.6,6.5),.0016,(.02,.0,-.02),(.75,.85,.8),.03,9)
    vid=mat('Burbuja',(1,1,1),.0,trans=1,ior=.75); rnd=random.Random(8); bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=1); bm=bpy.context.object.data; bm.shade_smooth(); bm.materials.append(vid); bpy.data.objects.remove(bpy.context.object)
    for i in range(90):
        o=bpy.data.objects.new('Burbuja',bm); s.collection.objects.link(o); o.visible_shadow=False; f0=int(-14+i*1.5) if i<66 else rnd.randint(SUBE,SUBE+58); r=.0016+.0085*rnd.random()**2.4; o.scale=(r,r,r*.84); vz=.20+r*30; x0,y0=rnd.gauss(0,.022),rnd.gauss(0,.022); z0=zb(max(1,f0)); fa=rnd.random()*6
        for f in range(max(1,f0),n+1,3):
            t=(f-f0)/24; o.location=(x0+.07*math.sin(f0*.040)+.022*math.sin(t*5+fa)*min(1,t*2)+x0*t*1.3,y0+.020*math.cos(t*4.3+fa)*min(1,t*2)+y0*t*1.3,z0+.10+vz*t); o.keyframe_insert('location',frame=f)
        if f0>1: o.hide_render=True; o.keyframe_insert('hide_render',frame=f0-1); o.hide_render=False; o.keyframe_insert('hide_render',frame=f0)
    # camara: baja con el, se detiene en lo hondo y luego levanta la vista
    c=camara((0,-1.5,.5),(0,0,.5),45,foco=(0,0,.5),f=2.0); prev=None; zs=zb(1)-.02; xs=0
    for f in range(1,n+1):
        s.frame_set(f); zs+=(zb(f)-zs)*.24; k=suave((f-104)/(n-112)); xs+=(B.location.x-xs)*.04; l=Vector((.10*math.sin(f*.01),-mezcla(1.25,1.36,k),mezcla(zs-.05,zs-.68,k))); m=Vector((xs*.7,0,mezcla(zs-.03,zb(f)+.34,k))); q=(m-l).to_track_quat('-Z','Y')
        if prev: q.make_compatible(prev)
        prev=q.copy(); c.location=l; c.rotation_quaternion=q; c.keyframe_insert('location',frame=f); c.keyframe_insert('rotation_quaternion',frame=f); bl=B.matrix_world@Vector((0,0,-.035)); c.data.dof.focus_distance=(bl-l).length; c.data.dof.keyframe_insert('focus_distance',frame=f); c.data.lens=mezcla(45,27,k); c.data.keyframe_insert('lens',frame=f)
        ha.location=bl+(bl-l).normalized()*.12; ha.rotation_mode='QUATERNION'; ha.rotation_quaternion=(l-bl).to_track_quat('Z','Y'); ha.keyframe_insert('location',frame=f); ha.keyframe_insert('rotation_quaternion',frame=f)

from nucleo import *
from espejo import *
import numpy as np
AJUSTES=dict(muestras=34,paso=2)
LLENA=14   # cuadro en que el puno empieza a abrirse
SONIDOS=[(LLENA,'cloth',.13,'largo')]
# Guante de cuero modelado en reposo: dedos hacia +y, dorso hacia +z, pulgar hacia +x. Es guante: costuras, boca abierta y vacio por dentro.
DED=[(.0345,.152,.075,.0100,.10),(.0115,.157,.083,.0103,.025),(-.0115,.153,.076,.0099,-.05),(-.0335,.143,.060,.0088,-.13)]   # x, y del nudillo, largo, radio, apertura
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def molde():
    import bmesh
    obs=[]
    def casco(pts):
        bm=bmesh.new()
        for p in pts: bm.verts.new(p)
        r=bmesh.ops.convex_hull(bm,input=bm.verts[:]); bmesh.ops.delete(bm,geom=[g for g in r['geom_interior'] if isinstance(g,bmesh.types.BMVert)],context='VERTS'); me=bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('c',me); bpy.context.scene.collection.objects.link(o); obs.append(o)
    def esf(c,r,ez=1): return [(c[0]+r*math.cos(a)*math.cos(b),c[1]+r*math.sin(a)*math.cos(b),c[2]+r*ez*math.sin(b)) for a in[k*math.tau/20 for k in range(20)] for b in[(j-5)*math.pi/10 for j in range(11)]]
    def eli(y,w,h,z=0): return [(w*math.cos(a),y,z+h*math.sin(a)) for a in[k*math.tau/40 for k in range(40)]]
    for x,y,L,r,ab in DED:
        p=[Vector((x+ab*t*L,y+t*L,0)) for t in(-.30,0,.45,.78,1)]; ra=[r*1.05,r*1.04,r*1.03,r*.95,r*.86]
        for i in range(4): casco(esf(p[i],ra[i])+esf(p[i+1],ra[i+1]))
    casco(esf((.030,.146,0),.0125,1.0)+esf((-.031,.138,0),.0115,1.0)+esf((.026,.080,0),.0155,1.05)+esf((-.026,.078,0),.0145,1.05)+esf((0,.110,.002),.018))
    casco(esf((.022,.076,-.002),.0165)+esf((.046,.106,-.004),.0135)); casco(esf((.046,.106,-.004),.0135)+esf((.0625,.133,-.004),.0112)); casco(esf((.0625,.133,-.004),.0112)+esf((.071,.152,-.004),.0098))
    casco(eli(.092,.036,.0165)+eli(.052,.0315,.0170)); casco(eli(.053,.0315,.0170)+eli(.020,.0350,.0195)); casco(eli(.021,.0350,.0195)+eli(-.034,.0440,.0250))
    ctx=bpy.context; 
    for o in ctx.view_layer.objects: o.select_set(False)
    for o in obs: o.select_set(True)
    ctx.view_layer.objects.active=obs[0]; bpy.ops.object.join(); o=ctx.object; m=o.modifiers.new('R','REMESH'); m.mode='VOXEL'; m.voxel_size=.00125; m=o.modifiers.new('S','SMOOTH'); m.factor=.5; m.iterations=9
    me=bpy.data.meshes.new_from_object(o.evaluated_get(ctx.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,-.0305,0),plane_no=(0,-1,0),clear_outer=True); bm.to_mesh(me); bm.free(); return me
def cuero(n,frente):
    M=pbr('brown_leather','2k',5.5,.55,tinte=(2.0,1.28,.84)); N=M.node_tree; R=Red(N); b=N.nodes['Principled BSDF']; mp=next(x for x in N.nodes if x.type=='MAPPING'); at=R.nodo('ShaderNodeAttribute',attribute_name='reposo'); R.une(at.outputs['Vector'],mp.inputs[0]); sx=R.nodo('ShaderNodeSeparateXYZ'); R.une(at.outputs['Vector'],sx.inputs[0]); x,y,z=sx.outputs
    ab=lambda q:R.m('ABSOLUTE',q); lin=lambda d,w:R.rango(d,0,w,1,0)
    canto=lin(ab(R.m('ADD',z,.0002)),.0011)                      # costura del contorno
    pun=lin(ab(R.m('SUBTRACT',ab(z),.0022)),.00042); cad=R.m('GREATER_THAN',R.m('FRACT',R.m('MULTIPLY',R.m('ADD',y,R.m('MULTIPLY',x,.55)),330)),.38); punt=R.m('MULTIPLY',pun,cad)
    ner=None                                                      # tres nervios del dorso
    for x0,k in((.0225,.10),(0,.0),(-.0215,-.09)):
        d=ab(R.m('SUBTRACT',x,R.m('ADD',x0,R.m('MULTIPLY',R.m('SUBTRACT',y,.13),k)))); q=R.m('MULTIPLY',lin(d,.0013),R.m('MULTIPLY',R.m('MULTIPLY',R.rango(y,.080,.088),R.rango(y,.134,.142,1,0)),R.m('GREATER_THAN',z,.004))); ner=q if ner is None else R.m('MAXIMUM',ner,q)
    rib=R.m('MAXIMUM',lin(ab(R.m('SUBTRACT',y,-.0245)),.0007),lin(ab(R.m('SUBTRACT',y,.050)),.0010)); arr=None   # arrugas de los nudillos
    for yy,am in((.152,.7),(.186,1),(.209,.8),(.060,.9)):
        e=R.m('MULTIPLY',R.rango(ab(R.m('SUBTRACT',y,yy)),0,.011,1,0),am); arr=e if arr is None else R.m('MAXIMUM',arr,e)
    cv=R.nodo('ShaderNodeCombineXYZ'); R.une(R.m('MULTIPLY',x,60),cv.inputs[0]); R.une(R.m('MULTIPLY',y,430),cv.inputs[1]); R.une(R.m('MULTIPLY',z,60),cv.inputs[2]); pl=R.ruido(cv.outputs[0],1,3); fin=R.ruido(at.outputs['Vector'],95,4)
    h=R.m('ADD',R.m('MULTIPLY',canto,1.0),R.m('MULTIPLY',ner,.9)); h=R.m('SUBTRACT',h,R.m('MULTIPLY',rib,.6)); h=R.m('ADD',h,R.m('MULTIPLY',punt,.35)); h=R.m('ADD',h,R.m('MULTIPLY',R.m('MULTIPLY',pl,arr),1.3)); h=R.m('ADD',h,R.m('MULTIPLY',fin,.55))
    bu=R.nodo('ShaderNodeBump'); bu.inputs['Distance'].default_value=.0011; R.une(h,bu.inputs['Height']); nm=next(q for q in N.nodes if q.type=='NORMAL_MAP'); R.une(nm.outputs[0],bu.inputs['Normal']); R.une(bu.outputs[0],b.inputs['Normal'])
    pat=R.nodo('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); pat.inputs[0].default_value=1; R.une(b.inputs['Base Color'].links[0].from_socket,pat.inputs[6]); cp=R.nodo('ShaderNodeValToRGB'); R.une(R.m('ADD',R.m('MULTIPLY',R.ruido(at.outputs['Vector'],22,5),.75),R.m('MULTIPLY',arr,.10)),cp.inputs[0]); ee=cp.color_ramp.elements; ee[0].position=.26; ee[0].color=(.32,.27,.25,1); ee[1].position=.56; ee[1].color=(1.35,1.18,.98,1); R.une(cp.outputs[0],pat.inputs[7]); base=pat.outputs[2];   # patina: el uso aclara y oscurece
    mx=R.nodo('ShaderNodeMix',data_type='RGBA'); R.une(R.m('MULTIPLY',punt,.8),mx.inputs[0]); R.une(base,mx.inputs[6]); mx.inputs[7].default_value=(.55,.36,.17,1); R.une(mx.outputs[2],b.inputs['Base Color'])
    fr=R.valor(frente); pas=R.rango(R.m('SUBTRACT',fr,y),0,.05); luz_c=R.m('MULTIPLY',R.m('ADD',R.m('MULTIPLY',canto,R.m('ADD',.35,cad)),R.m('MULTIPLY',ner,.7)),pas); b.inputs['Emission Color'].default_value=(1,.33,.07,1); R.une(R.m('MULTIPLY',R.m('MULTIPLY',luz_c,R.rango(R.ruido(at.outputs['Vector'],55,2),.3,.7,.35,1.1)),.40),b.inputs['Emission Strength']); b.inputs['Specular IOR Level'].default_value=.45; return M
def pose(p,y_llena,muneca,dedos,pulgar,aire):
    """p: vertices en reposo. y_llena: hasta donde llego el aire (m). muneca, dedos: grados."""
    x,y,z=p[:,0].copy(),p[:,1].copy(),p[:,2].copy(); I=1-ss(y_llena-.07,y_llena,y); dt=np.linalg.norm(p[:,None,:2]-np.array([[(.046+t*.026),(.106+t*.046)] for t in np.linspace(0,1,9)])[None],axis=2).min(1); esp=(dt<.0165)&(x>.043)&(y>.095)
    W=[];cx=[]
    for (x0,y0,L,r,ab) in DED: c=x0+ab*(y-y0); cx.append(c); W.append(np.exp(-((x-c)/.0075)**2))
    W=np.array(W)+1e-9; W=W/W.sum(0); cxm=(W*np.array(cx)).sum(0); ded=ss(.150,.170,y)*(~esp)
    # vacio: se aplasta, se ensancha y se arruga
    f=.20+.80*I; ru=(1-I); nz=np.array([noise.noise(Vector((a*38,b*30,2)))*.7+noise.noise(Vector((a*90,b*75,5)))*.3 for a,b in p[:,:2]]) if ru.max()>0 else 0
    z=z*f+ru*(.0030*nz+.0012)*(1+.8*(p[:,2]>0)); x=x+ru*(x-(cxm*ded+0*(1-ded)))*(.16*ded+.07)
    z=z*(1+aire*.05*I); eje=np.interp(y,[-.03,.02,.06,.15,.24],[.0255,.0200,.0175,.0150,.0100])*f   # cada tramo descansa en la mesa segun lo lleno que este
    th=np.zeros_like(y); gr=math.pi/180; dobl=ss(.030,.098,y)*muneca*gr
    for k,(x0,y0,L,r,ab) in enumerate(DED):
        a=[q*dedos*g for q,g in zip((13,24,17),(1,1,1))]; fk=(.80,.95,1.12,1.32)[k]; q=np.zeros_like(y)
        for yj,an,w in((y0+.004,a[0],.016),(y0+L*.44,a[1],.011),(y0+L*.74,a[2],.009)): q+=ss(yj-w,yj+w,y)*an*fk
        th-=W[k]*q*gr*(~esp)
    th=th+dobl
    # integracion de la curva por tramos (doblado sin quiebres)
    m=260; ys=np.linspace(y.min(),y.max(),m); out=np.empty_like(p)
    Y=np.zeros_like(y);Z=np.zeros_like(y); pasos=48; ult=np.zeros_like(y)
    def ang(yy):
        q=ss(.030,.098,yy)*muneca*gr
        for k,(x0,y0,L,r,ab) in enumerate(DED):
            fk=(.80,.95,1.12,1.32)[k]*dedos
            for yj,an,w in((y0+.004,13,.016),(y0+L*.44,24,.011),(y0+L*.74,17,.009)): q=q-W[k]*ss(yj-w,yj+w,yy)*an*fk*gr*(~esp)
        return q
    y00=-.0305; h=(y-y00)/pasos
    for i in range(pasos): a=ang(y00+(i+.5)*h); Y+=np.cos(a)*h; Z+=np.sin(a)*h
    a=ang(y); zz=z
    if pulgar: # el pulgar cae un poco
        zz=zz-esp*ss(.0,.05,(y-.10))*.016*pulgar
    out[:,0]=x; out[:,1]=y00+Y-np.sin(a)*zz; out[:,2]=Z+eje+np.cos(a)*zz; b=out[:,1]<.045; out[:,2]-=np.percentile(out[b,2],.5); 
    out[:,2]=np.where(out[:,2]<.0012,.0012+.0006*np.tanh((out[:,2]-.0012)/.004),out[:,2]); return out
def chispas(s,n):
    """Brasas finas: suben con el aire caliente del farol, se dispersan, y la boca del guante las va llamando. Unas pocas se pierden y se apagan."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); base=bpy.context.object.data; bpy.data.objects.remove(bpy.context.object); tipos=[]
    for col,fz in(((1,.22,.035),5),((1,.30,.06),12),((1,.42,.11),30)): b=base.copy(); b.materials.append(mat('Chispa',col,.5,emision=col,fuerza=fz)); tipos.append(b)
    rnd=random.Random(6); boca=Vector((.034,-.022,.022)); ga=rnd.gauss
    for i in range(150):
        tam=rnd.random()**3.2; r=.00016+.00072*tam; q=bpy.data.objects.new('Chispa',tipos[0 if tam<.05 else 1 if tam<.35 else 2]); s.collection.objects.link(q); q.visible_shadow=False; q.visible_diffuse=False
        pierde=rnd.random()<.24; f0=rnd.uniform(-44,38); dur=rnd.uniform(34,62)*(1.15-.3*tam); a=Vector((-.085+ga(0,.016),-.205+ga(0,.016),.128+rnd.uniform(-.006,.03)))
        p1=a+Vector((ga(.01,.030),ga(.022,.026),rnd.uniform(.012,.085))); fin=boca+Vector((ga(0,.006),ga(0,.004),ga(0,.005))); p2=fin+Vector((ga(.0,.030),ga(-.055,.022),abs(ga(.030,.030))))
        if pierde: p2=p1+Vector((ga(0,.05),ga(.05,.05),rnd.uniform(-.02,.06))); fin=p2+Vector((ga(0,.04),ga(.04,.05),rnd.uniform(-.04,.05)))
        am=rnd.uniform(.006,.020); se=rnd.random()*90; fase=rnd.random()*6.28; ti=rnd.uniform(.25,.7)
        for f in range(1,n+1):
            t=(f-f0)/dur
            if 0<=t<=1:
                e=.55*t+.45*t**2.4; u=1-e; b=a*u**3+p1*(3*u*u*e)+p2*(3*u*e*e)+fin*e**3; b=b+noise.noise_vector(Vector((f*.035,se,t*1.5)))*am*2*math.sin(math.pi*min(1,t*1.02))**.8
                k=r*min(1,t*7)*min(1,(1-t)*(2.2 if pierde else 12))*(.80+.32*math.sin(f*ti+fase)); b.z=max(b.z,.002)
                q.location=b; q.keyframe_insert('location',frame=f)
            else: k=0
            q.scale=(max(k,0),)*3; q.keyframe_insert('scale',frame=f)
def construir(s,n):
    # «Era su mano, pero no era el»: del farol sale una luz, entra en el guante vacio, lo llena y lo incorpora.
    me=molde(); p=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',p); p=p.reshape(-1,3); o=bpy.data.objects.new('Guante',me); s.collection.objects.link(o); me.shade_smooth(); at=me.attributes.new('reposo','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',p.ravel())
    M=cuero(n,[(1,-.06),(10,-.05),(48,.24),(n,.27)]); me.materials.clear(); me.materials.append(M); forro=mat('Forro',(.20,.095,.045),.9); me.materials.append(forro)
    cl=list(range(1,n,5))+[n]; o.shape_key_add(name='Base'); g=[]
    for f in cl:
        yl=mezcla(-.03,.34,suave((f-LLENA+6)/40)); q=suave((f-20)/(n-22)); g.append(pose(p,yl,mezcla(0,47,q),mezcla(.10,1.0,suave((f-26)/(n-28))),suave((f-24)/40),math.sin(f*.25)))
    for f,v in zip(cl,g): k=o.shape_key_add(name=f'c{f}'); k.data.foreach_set('co',v.astype(np.float32).ravel())
    ks=o.data.shape_keys.key_blocks
    for i,f in enumerate(cl):
        for ff,va in((cl[i-1] if i else None,0),(f,1),(cl[i+1] if i<len(cl)-1 else None,0)):
            if ff is not None: ks[f'c{f}'].value=va; ks[f'c{f}'].keyframe_insert('value',frame=ff)
    for fc in o.data.shape_keys.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for kp in fc.keyframe_points: kp.interpolation='LINEAR'
    so=o.modifiers.new('S','SOLIDIFY'); so.thickness=.0013; so.offset=-1; so.material_offset=1; so.material_offset_rim=0; o.rotation_euler=(0,0,math.radians(30)); o.location=(.03,.0,0)
    caja((1.6,2.2,.04),(-.25,.1,-.02),pbr('wood_table_worn','2k',1.15,1.2,tinte=(.85,.72,.60)),.006)
    # el farol: de el sale la vida que entra
    P,F,l=lampara((-.085,-.205,0),1.0,2.6,rot=.9,semilla=2,brillo=1.3)
    en=luz('POINT',(0,-.12,.02),0,tam=.012,color=(1,.42,.12)); en.visible_camera=False; en.visible_glossy=False; anima(en,'location',[(1,(-.03,-.13,.045)),(16,(.050,-.045,.022)),(40,(-.002,.052,.026)),(n,(-.006,.064,.030))]); anima(en.data,'energy',[(1,.0),(12,.07),(40,.26),(n,.34)])
    chispas(s,n)
    luz('AREA',(-.9,.75,.62),15,(0,.08,.04),.45,(.50,.66,1)); luz('AREA',(.75,.35,.70),3.4,(0,.10,.04),.5,(1,.80,.60)); cielo(None,.02,color=(.4,.45,.6)); polvo(90,(-.05,.05,.12),(.35,.5,.2),.00035,(.006,.01,.004))
    pa=plano(5,(-1.3,0,0),pbr('clay_plaster','2k',.6,1,tinte=(.35,.30,.27))); pa.rotation_euler=(0,math.radians(90),0)
    c=camara((.60,-.03,.15),(0,.045,.06),52,foco=(.02,.07,.05),f=2.8); recorrido(c,[(1,(.70,-.03,.155),(0,.045,.045)),(n,(.64,.035,.120),(0,.060,.062))],.0008)

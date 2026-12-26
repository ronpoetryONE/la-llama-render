"""Las cosas del taller: cuenco, fichas de carretes, botones, aguja, letras de hilo, libro, etc."""
from escena import *
def bronce(rug=.24,tono=(.62,.40,.16)):
    M=mat('Bronce',tono,rug,1); N=M.node_tree; R=Red(N); b=N.nodes['Principled BSDF']; t=R.nodo('ShaderNodeTexCoord'); vo=R.nodo('ShaderNodeTexVoronoi',feature='SMOOTH_F1'); vo.inputs['Scale'].default_value=95; R.une(t.outputs['Object'],vo.inputs['Vector']); bu=R.nodo('ShaderNodeBump'); bu.inputs['Distance'].default_value=.0010; bu.inputs['Strength'].default_value=.55; R.une(vo.outputs['Distance'],bu.inputs['Height']); R.une(bu.outputs[0],b.inputs['Normal'])
    mx=R.nodo('ShaderNodeMix',data_type='RGBA'); R.une(R.rango(R.ruido(t.outputs['Object'],22,5),.42,.68),mx.inputs[0]); mx.inputs[6].default_value=(*tono,1); mx.inputs[7].default_value=(tono[0]*.25,tono[1]*.20,tono[2]*.22,1); R.une(mx.outputs[2],b.inputs['Base Color']); return M
def cuenco(loc,r=.072,m=None):
    """Cuenco de bronce martillado."""
    h=r*.92; ext=[(r*.0,0),(r*.40,0),(r*.62,h*.07),(r*.84,h*.24),(r*.98,h*.52),(r*1.03,h*.78),(r*1.0,h*.97),(r*1.01,h)]; e_=.0032; inn=[(r*.955,h),(r*.95,h*.95),(r*.975,h*.78),(r*.93,h*.53),(r*.79,h*.27),(r*.58,h*.12),(r*.36,h*.065),(0,h*.06)]
    def den(P,k=6):
        P=[Vector(p) for p in P]; P=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; o=[]
        for a in range(1,len(P)-2):
            p0,p1,p2,p3=P[a-1:a+3]
            for t in[z/k for z in range(k)]: o.append(tuple(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3)))
        return o+[tuple(P[-2])]
    o=torno([(max(0,a),b) for a,b in den(ext)+den(inn)],m or bronce(),96,'Cuenco'); o.location=loc; return o
def fichas(e,pts,t0,cada=.045,alto=.062,colores=None,giro_final=62,parar=None,velocidad=None):
    """Hilera de carretes que caen uno a uno. pts: posiciones (x,y) en orden. t0: segundo en que cae el primero. Devuelve lista de objetos y sus segundos."""
    cols=colores or [(.55,.10,.07),(.75,.52,.18),(.10,.20,.32),(.70,.64,.52),(.16,.28,.20),(.48,.22,.10)]; P=[Vector((*p[:2],p[2] if len(p)>2 else 0)) for p in pts]; sal=[]; rnd=random.Random(3)
    for i,p in enumerate(P):
        o=carrete(p,alto,rnd.choice(cols)); t=velocidad(i) if velocidad else t0+i*cada; sal.append((o,t))
        if parar and i>=parar: continue
        q=P[i+1] if i+1<len(P) else p+(p-P[i-1]); d=(q-p).normalized(); r=alto*.36; eje=Vector((-d.y,d.x,0)); piv=p+d*r; dist=(q-p).length; lim=math.degrees(math.asin(min(.98,max(.2,(dist-r*.55)/alto)))) if i+1<len(P) else 90; lim=min(giro_final+rnd.uniform(-3,3),lim) if i+1<len(P) else 90; o.rotation_mode='QUATERNION'; f0=e.f(t); T=5 if i+1<len(P) else 7
        for k in range(-1,T+7):
            if k<=0: a=0
            elif k<=T: a=lim*(k/T)**1.9
            else: a=lim-(3.2 if lim<89 else 7)*math.exp(-(k-T)*.7)*abs(math.sin((k-T)*1.25))
            Q=Quaternion(eje,math.radians(a)); f=f0+k
            if 1<=f<=e.n: o.location=piv+Q@(p-piv); o.rotation_quaternion=Q; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
        if f0+T+6<1: o.keyframe_insert('location',frame=1); o.keyframe_insert('rotation_quaternion',frame=1)
        if o.animation_data: e._lin(o)
    return sal
def boton(r=.006,color=(.62,.50,.34),huecos=4):
    m=mat('Boton',color,.22,capa=.4); o=torno([(0,r*.10),(r*.55,r*.12),(r*.72,r*.26),(r*.92,r*.30),(r,r*.18),(r*.96,0),(0,0)],m,28,'Boton'); n=mat('Hoyo',(.01,.008,.006),1)
    for i in range(huecos): a=i*math.tau/huecos+.785; h=torno([(0,r*.128),(r*.10,r*.128)],n,10,'h'); h.location=(r*.25*math.cos(a),r*.25*math.sin(a),0); h.parent=o
    return o
def aguja(largo=.052,r=.00065,m=None):
    """Aguja a lo largo de +z, punta abajo en el origen, ojo arriba."""
    a=m or mat('Acero',(.80,.80,.82),.14,1); o=torno([(0,0),(r*.35,largo*.05),(r*.8,largo*.16),(r,largo*.35),(r,largo*.80)],a,16,'Aguja'); w=r*1.9
    pts=[(w*math.sin(t)*.62,0,largo*.88+largo*.085*-math.cos(t)) for t in[i*math.tau/28 for i in range(29)]]; cu=bpy.data.curves.new('Ojo','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r*.55; cu.materials.append(a); q=cu.splines.new('POLY'); q.points.add(28); [setattr(x,'co',(*p,1)) for x,p in zip(q.points,pts)]; k=bpy.data.objects.new('Ojo',cu); bpy.context.scene.collection.objects.link(k); k.parent=o; return o
def letras(e,texto,alto=.05,loc=(0,0,0),rot=(90,0,0),fuente=os.path.join(RAIZ,'lib','datos','cormorant.ttf'),grosor=.00045,brillo=2.2,entra=None,sale=None,ancho=None):
    """Texto dibujado con hilo de luz: el hilo recorre el contorno de cada letra. entra/sale=(seg0,seg1)."""
    c=bpy.data.curves.new('Letras','FONT'); c.body=texto; c.size=alto; c.align_x='CENTER'; c.fill_mode='NONE'; c.resolution_u=5
    if fuente: c.font=bpy.data.fonts.load(fuente,check_existing=True)
    o=bpy.data.objects.new('Letras',c); e.s.collection.objects.link(o); bpy.context.view_layer.update(); me=None
    bpy.context.view_layer.objects.active=o; [x.select_set(False) for x in list(bpy.context.view_layer.objects) if x]; o.select_set(True); bpy.ops.object.convert(target='CURVE'); o=bpy.context.object; c=o.data; c.dimensions='3D'; c.fill_mode='FULL'; c.bevel_depth=grosor; c.bevel_resolution=2; c.materials.clear(); m=mat('HiloLetra',(1,.62,.22),.4,emision=(1,.55,.19),fuerza=brillo); c.materials.append(m); o.location=loc; o.rotation_euler=[math.radians(a) for a in rot]; c.bevel_factor_mapping_start=c.bevel_factor_mapping_end='SPLINE'
    for f in range(1,e.n+1):
        if entra: c.bevel_factor_end=max(0,min(1,(f-e.f(entra[0]))/max(1,e.f(entra[1])-e.f(entra[0]))))**.8; c.keyframe_insert('bevel_factor_end',frame=f)
        if sale: c.bevel_factor_start=max(0,min(1,(f-e.f(sale[0]))/max(1,e.f(sale[1])-e.f(sale[0]))))**1.4; c.keyframe_insert('bevel_factor_start',frame=f)
    return o

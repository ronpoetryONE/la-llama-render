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
def letras(e,texto,alto=.05,loc=(0,0,0),rot=(90,0,0),fuente=os.path.join(RAIZ,'lib','datos','cormorant.ttf'),grosor=.00034,brillo=1.7,entra=None,sale=None,relleno=.55,palabras=None):
    """Texto bordado con hilo de luz: cada letra se dibuja al llegar su turno y luego se rellena. palabras=[seg de cada palabra]. sale=(seg0,seg1)."""
    from mathutils.geometry import interpolate_bezier
    c=bpy.data.curves.new('Letras','FONT'); c.body=texto; c.size=alto; c.align_x='CENTER'; c.resolution_u=6; c.font=bpy.data.fonts.load(fuente,check_existing=True); o=bpy.data.objects.new('Letras',c); e.s.collection.objects.link(o); vl=bpy.context.view_layer; vl.update(); re_=o.copy(); re_.data=c.copy(); e.s.collection.objects.link(re_); [x.select_set(False) for x in list(vl.objects) if x]; vl.objects.active=o; o.select_set(True); bpy.ops.object.convert(target='CURVE'); o=bpy.context.object; L=[]
    for sp in o.data.splines:
        if sp.type=='BEZIER': B=sp.bezier_points; n_=len(B); P=[]; [P.extend(interpolate_bezier(B[i].co,B[i].handle_right,B[(i+1)%n_].handle_left,B[(i+1)%n_].co,9)[:-1]) for i in range(n_)]
        else: P=[Vector(p.co[:3]) for p in sp.points]
        L.append(P+[P[0]])
    bpy.data.objects.remove(o); x0=min(p.x for P in L for p in P); x1=max(p.x for P in L for p in P); m=mat('HiloLetra',(1,.55,.18),.4,emision=(1,.44,.11),fuerza=brillo); raiz=bpy.data.objects.new('Titulo',None); e.s.collection.objects.link(raiz); raiz.location=loc; raiz.rotation_euler=[math.radians(a) for a in rot]
    # a que palabra pertenece cada trazo: por los huecos entre palabras
    iv=[]
    if palabras:
        t_=texto.split(); cur=0; anc=[]
        for w in t_:
            q=bpy.data.curves.new('w','FONT'); q.font=c.font; q.size=alto; q.body=' '.join(t_[:t_.index(w)+1]) if t_.count(w)==1 else ' '.join(t_[:cur+1]); k=bpy.data.objects.new('w',q); e.s.collection.objects.link(k); vl.update(); anc.append(x0+k.dimensions.x+alto*.04); bpy.data.objects.remove(k); cur+=1
        iv=anc
    for P in L:
        cx=min(p.x for p in P); 
        if palabras:
            k=next((i for i,b in enumerate(iv) if cx<b),len(iv)-1); a_=iv[k-1] if k else x0; t0=palabras[k]-.06+.24*max(0,min(1,(cx-a_)/max(1e-6,iv[k]-a_))); t1=t0+.26
        else: u=(cx-x0)/(x1-x0); t0=entra[0]+(entra[1]-entra[0]-.3)*u; t1=t0+.3
        cu=bpy.data.curves.new('Trazo','CURVE'); cu.dimensions='3D'; cu.bevel_depth=grosor; cu.bevel_resolution=2; cu.use_fill_caps=True; cu.materials.append(m); s_=cu.splines.new('POLY'); s_.points.add(len(P)-1); [setattr(a,'co',(*b,1)) for a,b in zip(s_.points,P)]; k=bpy.data.objects.new('Trazo',cu); e.s.collection.objects.link(k); k.parent=raiz
        for f in range(1,e.n+1):
            cu.bevel_factor_end=max(0,min(1,(f-e.f(t0))/max(1,e.f(t1)-e.f(t0)))); cu.keyframe_insert('bevel_factor_end',frame=f)
            if sale: u=(cx-x0)/(x1-x0); a=sale[0]+(sale[1]-sale[0]-.3)*(1-u); cu.bevel_factor_start=max(0,min(1,(f-e.f(a))/7)); cu.keyframe_insert('bevel_factor_start',frame=f)
    if relleno:   # el interior se enciende detras del trazo, de izquierda a derecha
        re_.parent=raiz; re_.data.materials.clear(); rm=mat('Relleno',(.5,.25,.08),.6,emision=(1,.44,.11),fuerza=relleno); re_.data.materials.append(rm); re_.data.fill_mode='FRONT'; N=rm.node_tree; R=Red(N); b=N.nodes['Principled BSDF']; t=R.nodo('ShaderNodeTexCoord'); sx=R.nodo('ShaderNodeSeparateXYZ'); R.une(t.outputs['Object'],sx.inputs[0]); K=[(e(q)+7,x) for q,x in zip(palabras,iv)] if palabras else [(e(entra[0])+8,x0),(e(entra[1])+6,x1)]; K=[(1,x0-.01)]+K; pr=R.valor(K); al=R.rango(R.m('SUBTRACT',pr,sx.outputs[0]),-.002,.012)
        if sale: al=R.m('MULTIPLY',al,R.valor([(1,1),(e(sale[0]),1),(e(sale[1])-3,0),(e.n+1,0)]))
        R.une(al,b.inputs['Alpha'])
    return raiz
def enjambre(e,objs,estados,nombre='Enjambre'):
    """Cientos de cosas rigidas como una malla por molde. objs: moldes (objeto con hijos). estados[i]=(molde, P[f,3], Q[f,4], escala)."""
    import atexit; dr=os.path.join(RAIZ,'salida','sim'); os.makedirs(dr,exist_ok=True); sal=[]
    for k,o in enumerate(objs):
        partes=[o]+list(o.children); bpy.context.view_layer.update(); inv=o.matrix_world.inverted()
        for q in partes:
            I=[s for s in estados if s[0]==k]
            if not I: continue
            v=np.array([tuple(inv@q.matrix_world@x.co) for x in q.data.vertices]); c=[tuple(p.vertices) for p in q.data.polygons]; nv=len(v); V=np.empty((e.n,nv*len(I),3),'f4')
            for j,(_,P,Q,es) in enumerate(I):
                w,x,y,z=Q[:,0],Q[:,1],Q[:,2],Q[:,3]; R=np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],1).reshape(-1,3,3); V[:,j*nv:(j+1)*nv]=np.einsum('fab,vb->fva',R,v*es)+P[:,None]
            m=q.data.materials[0]; h=malla(nombre,V[0].tolist(),[tuple(i+j*nv for i in f) for j in range(len(I)) for f in c],m,True); e.s['_n']=e.s.get('_n',0)+1; r=f"{dr}/{os.environ.get('PLANO','X')}_cosido_enj{e.s['_n']}_{os.getpid()}.pc2"; g_pc2(r,V); atexit.register(lambda r=r:os.path.exists(r) and os.remove(r)); a=h.modifiers.new('Cache','MESH_CACHE'); a.cache_format='PC2'; a.filepath=r; a.frame_start=1; a.interpolation='LINEAR'; a.forward_axis='POS_Y'; a.up_axis='POS_Z'; sal.append(h)
    for o in objs:
        for q in list(o.children)+[o]: bpy.data.objects.remove(q)
    return sal
def rafaga(e,objs,n,origen,seg,vel=((-.6,.6),(-.5,.5),(1.2,2.6)),tiempo=None,radio=.006,semilla=3,reb=.38,limites=(-1.1,1.1,-.52,.52),piso=.0,rep=None,esc=(.8,1.3)):
    """Estallido con rebotes. tiempo(f)->segundos fisicos transcurridos (para frenar el mundo); rep: posiciones de reposo antes del golpe."""
    rnd=np.random.default_rng(semilla); f0=e.f(seg); tiempo=tiempo or (lambda f:(f-f0)/24); dt=1/240; est=[]
    T=np.array([max(0,tiempo(f)) for f in range(1,e.n+1)]); K=int(T.max()/dt)+2
    for i in range(n):
        p=np.array(origen,float)+rnd.normal(0,1,3)*(.035,.030,.0) if rep is None else np.array(rep[i],float); es=rnd.uniform(*esc); p[2]=max(p[2],piso+.0015); v=np.array([rnd.uniform(*a) for a in vel])*rnd.uniform(.6,1.1); eje=rnd.normal(0,1,3); eje/=np.linalg.norm(eje); w=rnd.uniform(6,30); an=0.; giro=rnd.random()*6.28; P=np.empty((K,3)); A=np.empty(K); quieto=0; p0=p.copy()
        for k in range(K):
            P[k]=p; A[k]=an
            v[2]-=9.8*dt; p=p+v*dt; en=limites[0]<p[0]<limites[1] and limites[2]<p[1]<limites[3]; alt=piso+radio*es*(.9*abs(math.sin(an))+.02) if en else -9
            if p[2]<alt and p[2]>piso-.05:
                p[2]=alt
                if v[2]<0: v[2]*=-reb*rnd.uniform(.7,1.1); v[:2]*=.72; w*=.55
                if abs(v[2])<.10: v[2]=0; v[:2]*=.90; quieto=min(1,quieto+.03)
            an+=w*dt*(1-quieto)
            if quieto: ob=round(an/math.pi)*math.pi; an+=(ob-an)*.10*quieto; w*=.97
        I=np.minimum(K-1,(T/dt).astype(int)); an=A[I]; pp=P[I]; h=an/2; q1=np.stack([np.cos(h),*(eje[j]*np.sin(h) for j in range(3))],1); ej=eje.copy(); ej[2]=0; ej/=np.linalg.norm(ej)+1e-9; q1=np.stack([np.cos(h),ej[0]*np.sin(h),ej[1]*np.sin(h),0*h],1); c,s_=math.cos(giro/2),math.sin(giro/2); Q=np.stack([q1[:,0]*c-q1[:,3]*s_,q1[:,1]*c+q1[:,2]*s_,q1[:,2]*c-q1[:,1]*s_,q1[:,3]*c+q1[:,0]*s_],1); est.append((i%len(objs),pp,Q,es))
    return enjambre(e,objs,est)
def bandeja(loc,rot=0,w=.20,d=.15,h=.028):
    """Cajita de madera sin tapa, para botones."""
    m=pbr('wood_table_worn','2k',2.2,1,tinte=(.95,.66,.42)); b=caja((w,d,.004),(0,0,0),m,.0008); g=.005
    for sx in(-1,1): q=caja((g,d,h),(sx*(w/2-g/2),0,h/2),m,.0010); q.parent=b
    for sy in(-1,1): q=caja((w-2*g,g,h),(0,sy*(d/2-g/2),h/2),m,.0010); q.parent=b
    b.location=loc; b.rotation_euler=(0,0,math.radians(rot)); return b
def moldes_boton():
    m_=bronce(.2,(.80,.52,.20)); return [boton(.0062,(.72,.60,.42)),boton(.0055,(.50,.06,.04)),boton(.0070,(.10,.16,.24),2),boton(.0050,(.80,.76,.66)),boton(.0058,(.62,.40,.12),2),torno([(0,.0002),(.0050,.0006),(.0060,.0014),(.0052,.0022),(.0020,.0026),(0,.0026)],m_,26,'BotonOro')]
def regados(objs,puntos,semilla=4,esc=(.8,1.3)):
    """Cosas quietas y sueltas sobre la mesa, en una malla por molde. puntos=[(x,y,z)]"""
    rnd=random.Random(semilla); bpy.context.view_layer.update(); M=[(i%len(objs),Matrix.LocRotScale(Vector(p),Euler((math.pi*(rnd.random()<.3),0,rnd.random()*6.28)),Vector((rnd.uniform(*esc),)*3))) for i,p in enumerate(puntos)]; sal=[]
    for k,o in enumerate(objs):
        for q in [o]+list(o.children):
            L=o.matrix_world.inverted()@q.matrix_world; vs,fs=[],[]
            for a,T in M:
                if a!=k: continue
                n0=len(vs); up=.0022 if T.to_euler().x>1 else 0; vs+=[tuple(T@(L@x.co)+Vector((0,0,up))) for x in q.data.vertices]; fs+=[tuple(i+n0 for i in f.vertices) for f in q.data.polygons]
            if vs: sal.append(malla('Regados',vs,fs,q.data.materials[0],True))
    for o in objs:
        for q in list(o.children)+[o]: bpy.data.objects.remove(q)
    return sal
def suelta(p,nombre=None):
    """Saca de un modelo una sola pieza y la deja como objeto libre con su origen en la base (0,0,0)."""
    bpy.context.view_layer.update(); r=None
    for o in list(p.children_recursive):
        if o.type=='MESH' and (nombre is None or o.name.startswith(nombre)): r=o if r is None else r
    M=r.matrix_world.copy(); r.parent=None; r.data=r.data.copy(); r.data.transform(M); r.matrix_world=Matrix(); r.animation_data_clear()
    for o in list(p.children_recursive)+[p]:
        if o!=r: bpy.data.objects.remove(o)
    v=[x.co for x in r.data.vertices]; c=Vector(((min(q.x for q in v)+max(q.x for q in v))/2,(min(q.y for q in v)+max(q.y for q in v))/2,min(q.z for q in v))); r.data.transform(Matrix.Translation(-c)); return r
def manzana(e,golpe=None,arruga=None,partida=False):
    """Manzana real. golpe y arruga: claves [(cuadro,0..1)]. partida: devuelve las dos mitades con su pulpa."""
    o=suelta(modelo('food_apple_01','2k')); M=o.data.materials[0].copy(); o.data.materials[0]=M; N=M.node_tree; R=Red(N); b=next(n for n in N.nodes if n.type=='BSDF_PRINCIPLED'); ent=b.inputs['Base Color']; de=ent.links[0].from_socket if ent.links else None; t=R.nodo('ShaderNodeTexCoord'); P=t.outputs['Object']
    if golpe or arruga:
        v=R.valor(golpe or None,0); w=R.valor(arruga or None,0); d=R.nodo('ShaderNodeVectorMath',operation='DISTANCE'); R.une(P,d.inputs[0]); d.inputs[1].default_value=(.012,-.047,.046); ra=R.m('ADD',d.outputs['Value'],R.m('MULTIPLY',R.ruido(P,70,4),.012)); mk=R.rango(R.m('SUBTRACT',ra,R.m('MULTIPLY',v,.034)),.0,.012,1,0); mk=R.m('MULTIPLY',mk,R.rango(v,0,.08))
        mx=R.nodo('ShaderNodeMix',data_type='RGBA'); R.une(R.m('MULTIPLY',mk,.93),mx.inputs[0]); R.une(de,mx.inputs[6]); mx.inputs[7].default_value=(.045,.016,.007,1); m2=R.nodo('ShaderNodeMix',data_type='RGBA'); R.une(R.m('MULTIPLY',w,.72),m2.inputs[0]); R.une(mx.outputs[2],m2.inputs[6]); m2.inputs[7].default_value=(.13,.045,.018,1); R.une(m2.outputs[2],ent)
        ww=R.nodo('ShaderNodeTexWave',wave_type='BANDS',bands_direction='Z'); ww.inputs['Scale'].default_value=26; ww.inputs['Distortion'].default_value=11; ww.inputs['Detail'].default_value=3; ww.inputs['Detail Scale'].default_value=2; R.une(P,ww.inputs['Vector']); bu=R.nodo('ShaderNodeBump'); bu.inputs['Distance'].default_value=.0035; R.une(R.m('MULTIPLY',ww.outputs['Fac'],w),bu.inputs['Height'])
        if b.inputs['Normal'].links: R.une(b.inputs['Normal'].links[0].from_socket,bu.inputs['Normal'])
        R.une(bu.outputs[0],b.inputs['Normal'])
        if arruga:   # se encoge y se hunde de verdad
            o.shape_key_add(name='B'); k=o.shape_key_add(name='Vieja')
            for i,x in enumerate(o.data.vertices): c=x.co; z=.92+.07*noise.noise(c*38)+.05*noise.noise(c*90); k.data[i].co=Vector((c.x*z,c.y*z,c.z*(z-.03)))
            for f,a in arruga: k.value=a; k.keyframe_insert('value',frame=f)
    if not partida: return o
    pu=mat('Pulpa',(.86,.74,.46),.32,sss=.3,radio=(1,.6,.3),sesc=.004); r2=Red(pu.node_tree); tt=r2.nodo('ShaderNodeTexCoord'); se=r2.nodo('ShaderNodeSeparateXYZ'); r2.une(tt.outputs['Object'],se.inputs[0]); rr=r2.m('SQRT',r2.m('ADD',r2.m('POWER',r2.m('ABSOLUTE',se.outputs[1]),2),r2.m('POWER',r2.m('ABSOLUTE',r2.m('SUBTRACT',se.outputs[2],.040)),2))); hz=r2.rango(r2.m('ADD',rr,r2.m('MULTIPLY',r2.ruido(tt.outputs['Object'],160,3),.004)),.010,.0165); mm=r2.nodo('ShaderNodeMix',data_type='RGBA'); r2.une(hz,mm.inputs[0]); mm.inputs[6].default_value=(.52,.34,.12,1); mm.inputs[7].default_value=(.88,.77,.50,1); r2.une(mm.outputs[2],pu.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    se_=mat('Pepa',(.05,.018,.008),.22,capa=.6); sal=[]
    for sg in(1,-1):
        bm=bmesh.new(); bm.from_mesh(o.data); r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(sg,.10,.06),clear_outer=True); ed=[x for x in r['geom_cut'] if isinstance(x,bmesh.types.BMEdge)]; fc=bmesh.ops.holes_fill(bm,edges=ed,sides=0)['faces']
        for x in fc: x.material_index=1; x.smooth=False
        me=bpy.data.meshes.new('Mitad'); bm.to_mesh(me); bm.free(); h=bpy.data.objects.new('Mitad',me); e.s.collection.objects.link(h); me.materials.append(M); me.materials.append(pu)
        for y,z,a in((.0062,.043,.3),(-.0066,.041,-.35)):
            p=torno([(0,-.0045),(.0014,-.0025),(.0019,.0005),(.0012,.0034),(0,.0048)],se_,14,'Pepa'); p.parent=h; p.location=(-sg*.0002-(.10*y+.06*z)*1.0/1*sg*sg,y,z); p.rotation_euler=(a,0,0); p.scale=(.55,1,1)
        sal.append(h)
    bpy.data.objects.remove(o); return sal
def placa(P,g,m,nombre='Placa'):
    """Silueta plana (x,z) con espesor g en y."""
    bm=bmesh.new(); a=[bm.verts.new((x,-g/2,z)) for x,z in P]; f=bm.faces.new(a); r=bmesh.ops.extrude_face_region(bm,geom=[f]); [setattr(v,'co',v.co+Vector((0,g,0))) for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); me=bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free(); me.materials.append(m); o=bpy.data.objects.new(nombre,me); bpy.context.scene.collection.objects.link(o); b=o.modifiers.new('B','BEVEL'); b.width=min(.0006,g*.3); b.segments=2; return o
def tijeras(largo=.15,m=None,m2=None):
    """Tijeras de sastre. Devuelve (raiz, hojaA, hojaB): las hojas giran en y sobre el remache; puntas hacia +z, plano xz."""
    a=m or mat('AceroT',(.62,.62,.64),.20,1); n=m2 or mat('Ojos',(.03,.025,.022),.35,.0,capa=.5); L=largo; raiz=bpy.data.objects.new('Tijeras',None); bpy.context.scene.collection.objects.link(raiz); H=[]
    for sg in(1,-1):
        h=bpy.data.objects.new('Hoja',None); bpy.context.scene.collection.objects.link(h); h.parent=raiz; h.location=(0,sg*.0016,0)
        P=[(-.045,.0),(-.040,.06),(-.012,.56),(0,.60),(.030,.40),(.052,.10),(.050,-.02),(.040,-.12),(.030,-.20),(-.004,-.20),(-.030,-.10)]; o=placa([(sg*x*L,z*L) for x,z in P],.0026,a,'Hoja'); o.parent=h
        cu=bpy.data.curves.new('Ojo','CURVE'); cu.dimensions='3D'; cu.bevel_depth=L*.030; cu.bevel_resolution=4; cu.materials.append(n); s=cu.splines.new('POLY'); K=40; s.points.add(K-1); s.use_cyclic_u=True
        for i,p in enumerate(s.points): w=i*math.tau/K; r=1+.10*math.cos(2*w); p.co=(sg*(-.075+.085*math.cos(w)*.85)*L*(-1),0,(-.335+.145*math.sin(w)*r)*L,1)
        k=bpy.data.objects.new('Ojo',cu); bpy.context.scene.collection.objects.link(k); k.parent=h; H.append(h)
    r=torno([(0,.0040),(.0035,.0034),(.0045,.0010),(.0045,-.004),(0,-.004)],mat('Remache',(.75,.52,.22),.25,1),20,'Remache'); r.rotation_euler=(math.pi/2,0,0); r.parent=raiz; return raiz,H[0],H[1]
def retazo(color=(.10,.20,.32),w=.11,h=.09,semilla=2,m=None):
    """Trozo de tela con ondas y borde deshilachado, apoyado en la mesa."""
    N=46; vs=[]; rnd=random.Random(semilla)
    for j in range(N+1):
        for i in range(N+1):
            x,y=(i/N-.5)*w,(j/N-.5)*h; b=1+.03*noise.noise(Vector((i*.6,j*.6,semilla))); z=.0025+.010*max(0,noise.noise(Vector((x*30,y*24,semilla))))+.006*max(0,noise.noise(Vector((x*60+3,y*50,semilla)))); vs.append((x*b,y*b,z))
    return malla('Retazo',vs,[(j*(N+1)+i,j*(N+1)+i+1,(j+1)*(N+1)+i+1,(j+1)*(N+1)+i) for j in range(N) for i in range(N)],m or pbr('denim_fabric','2k',9,1,tinte=tuple(3.2*c for c in color)) if 0 else (m or tela_(color)),True)
def tela_(color):
    M=mat('Tela',color,.85); R=Red(M.node_tree); b=M.node_tree.nodes['Principled BSDF']; t=R.nodo('ShaderNodeTexCoord'); sx=R.nodo('ShaderNodeSeparateXYZ'); R.une(t.outputs['Object'],sx.inputs[0]); k=2600; h=R.m('MULTIPLY',R.m('SINE',R.m('MULTIPLY',sx.outputs[0],k)),R.m('SINE',R.m('MULTIPLY',sx.outputs[1],k))); bu=R.nodo('ShaderNodeBump'); bu.inputs['Distance'].default_value=.0004; R.une(h,bu.inputs['Height']); R.une(bu.outputs[0],b.inputs['Normal']); b.inputs['Sheen Weight'].default_value=.5; mx=R.nodo('ShaderNodeMix',data_type='RGBA'); R.une(R.rango(h,-.6,.6),mx.inputs[0]); mx.inputs[6].default_value=(*[c*.7 for c in color],1); mx.inputs[7].default_value=(*[min(1,c*1.35) for c in color],1); R.une(mx.outputs[2],b.inputs['Base Color']); return M
def solo_sombra(o):
    for q in[o]+list(o.children_recursive): q.visible_camera=False; q.visible_glossy=False; q.visible_diffuse=False; q.visible_transmission=False
    return o
def interior(e,centro=(0,40,0),k=16,luces_hilo=1.0):
    """Dentro del guante: una caverna de cuero vuelto, con puntos de luz por donde paso la aguja. Devuelve P(x,y,z) en coordenadas del guante en reposo -> mundo."""
    from guante import _M
    S=_M['S'].astype(float); C=[tuple(int(i) for i in c if i>=0) for c in _M['C']]; c0=np.array(centro,float); P=lambda x,y,z:tuple(c0+np.array((x,y,z))*k)
    M=mat('Gamuza',(.075,.040,.022),.92); R=Red(M.node_tree); b=M.node_tree.nodes['Principled BSDF']; t=R.nodo('ShaderNodeTexCoord'); O=t.outputs['Object']; h=R.m('ADD',R.m('MULTIPLY',R.ruido(O,120,6),1.0),R.m('MULTIPLY',R.ruido(O,900,3),.35)); fi=R.nodo('ShaderNodeTexWave',wave_type='BANDS',bands_direction='X'); fi.inputs['Scale'].default_value=60; fi.inputs['Distortion'].default_value=9; fi.inputs['Detail'].default_value=4; R.une(O,fi.inputs['Vector']); h=R.m('ADD',h,R.m('MULTIPLY',fi.outputs['Fac'],.30)); bu=R.nodo('ShaderNodeBump'); bu.inputs['Distance'].default_value=.0016*k; bu.inputs['Strength'].default_value=.9; R.une(h,bu.inputs['Height']); R.une(bu.outputs[0],b.inputs['Normal']); mx=R.nodo('ShaderNodeMix',data_type='RGBA'); R.une(R.rango(R.ruido(O,45,5),.3,.7),mx.inputs[0]); mx.inputs[6].default_value=(.045,.022,.012,1); mx.inputs[7].default_value=(.16,.085,.045,1); R.une(mx.outputs[2],b.inputs['Base Color']); b.inputs['Sheen Weight'].default_value=.6; b.inputs['Sheen Roughness'].default_value=.4
    # pliegues grandes: el cuero nunca es un tubo liso
    V=S.copy(); no=np.zeros_like(V)
    for f in C: a,b_,c=S[f[0]],S[f[1]],S[f[2]]; n=np.cross(b_-a,c-a); no[list(f)]+=n
    no/=np.linalg.norm(no,axis=1,keepdims=True)+1e-12
    for i,v in enumerate(S): V[i]-=no[i]*(.0026*max(-.2,noise.noise(Vector((v[0]*70,v[1]*26,v[2]*70))))+.0016*max(0,noise.noise(Vector((v[0]*30+4,v[1]*110,v[2]*30))))**.8)
    o=malla('Caverna',(V*1.0).tolist(),C,M,True); o.scale=(k,)*3; o.location=centro; o.modifiers.new('s','SUBSURF').render_levels=1
    # agujeros de la costura: puntitos de luz calida a lo largo del canto
    m=mat('Agujas',(1,.6,.25),.5,emision=(1,.50,.17),fuerza=9*luces_hilo); g=e.guantes[0] if getattr(e,'guantes',None) else None; vs,fs=[],[]
    BV=BVHTree.FromPolygons([tuple(v) for v in V],[(c[0],c[i],c[i+1]) for c in C for i in range(1,len(c)-1)]); bm=bmesh.new(); q=[bm.verts.new(v) for v in V]; [bm.faces.new([q[i] for i in c]) for c in C]; r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,-.0015),plane_no=(0,0,1)); bm.normal_update(); pts=[(v.co.copy(),v.normal.copy()) for v in r['geom_cut'] if isinstance(v,bmesh.types.BMVert)]; bm.free(); usados=[]
    for p,n in pts:
        if any((p-u).length<.0034 for u in usados): continue
        usados.append(p); p=p-n*.0002; x=n.cross(Vector((0,0,1))).normalized() if abs(n.z)<.95 else Vector((1,0,0)); y=n.cross(x); n0=len(vs); vs+=[tuple(p-n*.0003+x*.00085*math.cos(w)+y*.00030*math.sin(w)) for w in[z*math.tau/8 for z in range(8)]]; fs.append(tuple(range(n0,n0+8)))
    h=malla('Agujeros',vs,fs,m); h.scale=(k,)*3; h.location=centro; return P,o
def alma(e,camino,k=16,energia=12,radio=.0015,color=(1,.60,.26)):
    """Su luz: una brasa pequena que alumbra lo que mira. camino(f)->punto del mundo."""
    m=mat('Alma',color,1,emision=(1,.62,.28),fuerza=16); bpy.ops.mesh.primitive_uv_sphere_add(radius=radio*k,segments=24,ring_count=16); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.visible_shadow=False; L=luz('POINT',(0,0,0),energia,tam=radio*k*1.6,color=color); L.visible_camera=False
    for f in range(1,e.n+1):
        p=camino(f); z=1+.10*math.sin(f*.33)+.10*noise.noise(Vector((f*.22,3,1))); o.location=p; o.scale=(z,)*3; L.location=p; o.keyframe_insert('location',frame=f); o.keyframe_insert('scale',frame=f); L.keyframe_insert('location',frame=f); L.data.energy=energia*z; L.data.keyframe_insert('energy',frame=f)
    e._lin(o); e._lin(L); return o,L

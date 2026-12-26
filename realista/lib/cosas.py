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
def alma(e,camino,k=16,energia=12,radio=.0015,color=(1,.60,.26),fuerza=lambda f:1.,cola=False,brillo=16):
    """Su luz: una brasa pequena que alumbra lo que mira. camino(f)->punto del mundo. fuerza(f) 0..1. cola: polvo de luz que deja al moverse."""
    m=mat('Alma',color,1,emision=(1,.62,.28),fuerza=brillo); bpy.ops.mesh.primitive_uv_sphere_add(radius=radio*k,segments=24,ring_count=16); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.visible_shadow=False; L=luz('POINT',(0,0,0),energia,tam=radio*k*1.6,color=color); L.visible_camera=False; P=[]
    for f in range(1,e.n+1):
        p=camino(f); z=fuerza(f)*(1+.10*math.sin(f*.33)+.10*noise.noise(Vector((f*.22,3,1)))); P.append(tuple(p)); o.location=p; o.scale=(max(.0001,z),)*3; L.location=p; o.keyframe_insert('location',frame=f); o.keyframe_insert('scale',frame=f); L.keyframe_insert('location',frame=f); L.data.energy=energia*z; L.data.keyframe_insert('energy',frame=f)
    e._lin(o); e._lin(L)
    if cola:
        from types import SimpleNamespace as N_; estela(e,N_(boca=np.array(P),mat={f:{'base':Matrix.Identity(4)} for f in range(1,e.n+1)},hist=[dict(br=fuerza(f)*cola,vacio=0) for f in range(1,e.n+1)]),ritmo=2.2,radio=radio*k*.16,brillo=11)
    return o,L
def subida(e,desde=(.30,-.02,.002),x=None,pasos=12,alza=.15,huella=.28,y0=1.0):
    """Camino real del hilo: por la mesa, cae del borde, se apoya en el filo de cada peldano y entra bajo la puerta."""
    x=e.xp if x is None else x; a=Vector(desde); b=Vector((mezcla(a.x,x,.35),.576,.0012)); P=[a.lerp(b,t)+Vector((.012*math.sin(t*5.5)*math.sin(t*math.pi),0,0)) for t in np.linspace(0,1,26)]; F_=lambda i:Vector((x+.02*math.sin(i*1.7),y0+i*huella-.016,-.78+(i+1)*alza+.0008)); P+=[Vector(q) for q in cuelga(b,F_(5),(F_(5)-b).length*1.004,30)][1:]
    for i in range(5,pasos-1): c,d=F_(i),F_(i+1); P+=[c.lerp(d,t)-Vector((0,0,.022*math.sin(math.pi*t))) for t in np.linspace(0,1,9)][1:]
    c=F_(pasos-1); P+=[c+Vector((.0,.05*t,0)) for t in range(1,9)]; return [tuple(p) for p in P]
def hilo_vivo(e,P,radio=.0007,brillo=.35,pulsos=(),ancho=.03,fuerza=14,color=(.86,.55,.20)):
    """Hilo con latidos de luz que lo recorren. pulsos=[(seg0,u0,seg1,u1)], u de 0 a 1 a lo largo. Devuelve (objeto, punto(u))."""
    o=hilo(e,P,radio,color,1.0,'HiloVivo'); M=o.data.materials[0]; R=Red(M.node_tree); t=R.nodo('ShaderNodeTexCoord'); x=R.nodo('ShaderNodeSeparateXYZ'); R.une(t.outputs['UV'],x.inputs[0]); tot=R.valor(None,brillo); L=np.linspace(0,1,len(P))
    for t0,u0,t1,u1 in pulsos:
        v=R.valor([(1,-1.),(max(1,e.f(t0)-1),-1.,'h'),(e.f(t0),u0,'h'),(e.f(t1),u1,'l'),(e.f(t1)+1,3.,'h')]); d=R.m('SUBTRACT',x.outputs[0],v); tot=R.m('ADD',tot,R.m('MULTIPLY',R.m('EXPONENT',R.m('MULTIPLY',R.m('MULTIPLY',d,d),-1/ancho**2)),fuerza))
    R.une(tot,M.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']); A=np.array(P); return o,lambda u:Vector([float(np.interp(u,L,A[:,i])) for i in range(3)])
def centrada(o,esc=1.0,girada=False):
    """Aplica escala y deja el origen en el centro de la caja (centro de masa). Devuelve (objeto, medio alto)."""
    if girada: o.data.transform(Matrix.Rotation(math.pi,4,'X'))
    o.data.transform(Matrix.Scale(esc,4)); v=np.array([tuple(x.co) for x in o.data.vertices]); c=(v.min(0)+v.max(0))/2; o.data.transform(Matrix.Translation(Vector(-c))); o['h']=float(v[:,2].max()-v[:,2].min()); o['r']=float(max(v[:,0].max()-v[:,0].min(),v[:,1].max()-v[:,1].min())/2); return o
def derrumbe(e,objs,suelta_en,desde,empuje=None,mesa=True,masa=.3,obst=(),rebote=.18,hasta=None):
    """Fisica rigida de verdad. objs ya animados con claves; cada uno se suelta en su cuadro suelta_en[i] y hereda su velocidad. Deja claves y quita la fisica."""
    s=e.s; n=hasta or e.n; vl=bpy.context.view_layer
    if s.rigidbody_world is None: bpy.ops.rigidbody.world_add()
    W=s.rigidbody_world; W.collection=bpy.data.collections.new('Rigidos'); W.substeps_per_frame=40; W.solver_iterations=40; W.point_cache.frame_start=1; W.point_cache.frame_end=max(n,2)
    fijos=[]
    if mesa: q=caja((2.3,1.15,.4),(0,0,-.2),None,0); fijos.append((q,'BOX')); q=caja((8,8,.4),(0,0,-.98),None,0); fijos.append((q,'BOX'))
    fijos+=[(o,'MESH') for o in obst]
    for o,sh in fijos+[(o,'CONVEX_HULL') for o in objs]:
        W.collection.objects.link(o); vl.objects.active=o; b=o.rigid_body; b.collision_shape=sh; b.use_margin=True; b.collision_margin=.0004; b.friction=.55; b.restitution=rebote; b.type='PASSIVE' if (o,sh) in fijos else 'ACTIVE'
    for o,f0 in zip(objs,suelta_en):
        b=o.rigid_body; b.mass=masa; b.linear_damping=.04; b.angular_damping=.12; b.kinematic=True; b.keyframe_insert('kinematic',frame=1); b.keyframe_insert('kinematic',frame=max(1,f0-1)); b.kinematic=False; b.keyframe_insert('kinematic',frame=f0)
    M={o:[] for o in objs}
    for f in range(1,n+1):
        s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
        for o in objs: M[o].append(o.evaluated_get(dg).matrix_world.copy())
    for o,sh in fijos+[(o,0) for o in objs]: W.collection.objects.unlink(o)
    bpy.ops.rigidbody.world_remove()
    for o,sh in fijos:
        if sh=='BOX': bpy.data.objects.remove(o)
    for o in objs:
        o.animation_data_clear(); o.rotation_mode='QUATERNION'; prev=None
        for f,m in enumerate(M[o],1):
            l,r,_=m.decompose(); 
            if prev: r.make_compatible(prev)
            prev=r; o.location=l; o.rotation_quaternion=r; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
        e._lin(o)
    return M
import json as _json
SIL={k:np.array(v) for k,v in _json.load(open(os.path.join(RAIZ,'lib','datos','silueta.json'))).items()}   # contornos planos del guante (herramientas/silueta.py)
def mat_hebra(color=(.86,.55,.20),luz_=.10,paso=.0045,largo=1.0,cabos=3,nombre='Hebra'):
    """Hilo de verdad: cabos retorcidos, pelusa y brillo de seda. paso = metros por vuelta, largo = metros de la curva."""
    M=mat(nombre,color,.42,emision=(1,.46,.13),fuerza=luz_); R=Red(M.node_tree); b=M.node_tree.nodes['Principled BSDF']; t=R.nodo('ShaderNodeTexCoord'); x=R.nodo('ShaderNodeSeparateXYZ'); R.une(t.outputs['UV'],x.inputs[0])
    w=R.m('ADD',R.m('MULTIPLY',x.outputs[0],largo/paso*math.tau),R.m('MULTIPLY',x.outputs[1],cabos*math.tau)); h=R.m('ABSOLUTE',R.m('SINE',R.m('MULTIPLY',w,.5))); fi=R.m('SINE',R.m('ADD',R.m('MULTIPLY',x.outputs[0],largo/paso*math.tau*1.0),R.m('MULTIPLY',x.outputs[1],cabos*9*math.tau))); hh=R.m('ADD',h,R.m('MULTIPLY',fi,.10)); bu=R.nodo('ShaderNodeBump'); bu.inputs['Distance'].default_value=.0006; bu.inputs['Strength'].default_value=.9; R.une(hh,bu.inputs['Height']); R.une(bu.outputs[0],b.inputs['Normal'])
    mx=R.nodo('ShaderNodeMix',data_type='RGBA'); R.une(R.rango(h,.05,.6),mx.inputs[0]); mx.inputs[6].default_value=(*[c*.16 for c in color],1); mx.inputs[7].default_value=(*color,1); R.une(mx.outputs[2],b.inputs['Base Color']); b.inputs['Sheen Weight'].default_value=.5; b.inputs['Sheen Roughness'].default_value=.35; return M
def ovillo(R=.045,hebra=.0011,vueltas=210,color=(.86,.55,.20),luz_=.10,semilla=2,loc=(0,0,0)):
    """Ovillo: el hilo da vueltas de verdad, en capas que cambian de rumbo. Devuelve (padre, curva). curva.bevel_factor_end lo hace crecer."""
    rnd=random.Random(semilla); P=[]; N=44; eje=Vector((0,0,1)); u=Vector((1,0,0)); capas=9
    for i in range(vueltas):
        if i%(vueltas//capas)==0: eje=Vector((rnd.gauss(0,1),rnd.gauss(0,1),rnd.gauss(0,1))).normalized(); paso_=rnd.choice((-1,1))*rnd.uniform(.10,.16); giro=Vector((rnd.gauss(0,1),rnd.gauss(0,1),rnd.gauss(0,1))).cross(eje).normalized()
        eje=(Quaternion(giro,paso_*.55)@eje).normalized(); a=eje.orthogonal().normalized(); 
        if P: u=(P[-1]-eje*P[-1].dot(eje)).normalized() if (P[-1]-eje*P[-1].dot(eje)).length>1e-6 else a
        else: u=a
        v=eje.cross(u); r=R*(.93+.07*i/vueltas)+rnd.uniform(-.25,.25)*hebra
        for k in range(N): w=k/N*math.tau; P.append((u*math.cos(w)+v*math.sin(w))*(r+hebra*.35*math.sin(w*3+i)))
    cu=bpy.data.curves.new('Ovillo','CURVE'); cu.dimensions='3D'; cu.bevel_depth=hebra; cu.bevel_resolution=2; cu.resolution_u=1; sp=cu.splines.new('POLY'); sp.points.add(len(P)-1); sp.points.foreach_set('co',[x for p in P for x in(*p,1)]); cu.materials.append(mat_hebra(color,luz_,hebra*5.5,len(P)*math.tau*R/N)); o=bpy.data.objects.new('Ovillo',cu); bpy.context.scene.collection.objects.link(o)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=R*.925,segments=48,ring_count=24); n=bpy.context.object; n.data.materials.append(mat('Nucleo',(.20,.10,.03),.9)); bpy.ops.object.shade_smooth(); q=bpy.data.objects.new('OvilloEje',None); bpy.context.scene.collection.objects.link(q); q.location=loc; o.parent=n.parent=q; return q,o
def pieza(poli,m,ondas=.0012,grosor=.0009,paso=.0035,semilla=1,nombre='Pieza',m2=None,riza=.0):
    """Trozo plano de cuero, papel o tela con el contorno dado: malla con ondas suaves y bordes que se levantan un poco."""
    from mathutils.geometry import delaunay_2d_cdt
    P=np.asarray(poli,float); a,b=P.min(0),P.max(0); E=[(i,(i+1)%len(P)) for i in range(len(P))]; G=[(x+((j%2)*paso/2),y) for j,y in enumerate(np.arange(a[1]+paso/2,b[1],paso*.87)) for x in np.arange(a[0]+paso/2,b[0],paso)]; G=np.array(G); D=np.sqrt(((G[:,None]-P[None])**2).sum(2)).min(1); G=G[D>paso*.45]
    v,_,f,_,_,_=delaunay_2d_cdt([Vector(p) for p in np.r_[P,G]],E,[list(range(len(P)))],1,1e-6); V=np.array([tuple(p) for p in v]); d=np.sqrt(((V[:,None]-P[None,::2])**2).sum(2)).min(1); s=semilla*7.3
    Z=[ondas*(noise.noise(Vector((x*28+s,y*28,s)))+.5*noise.noise(Vector((x*75,y*75+s,s))))+riza*math.exp(-q/.006)*(.5+.5*noise.noise(Vector((x*30,s,y*30)))) for (x,y),q in zip(V,d)]; mi=min(Z); o=malla(nombre,[(x,y,z-mi) for (x,y),z in zip(V,Z)],[tuple(c) for c in f],m,True); at=o.data.attributes.new('reposo','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',np.c_[V,np.zeros(len(V))].astype('f4').ravel())
    if m2: o.data.materials.append(m2)
    q=o.modifiers.new('g','SOLIDIFY'); q.thickness=grosor; q.offset=1; q.material_offset=1 if m2 else 0; q.material_offset_rim=0; w=o.modifiers.new('b','BEVEL'); w.width=grosor*.3; w.segments=2; w.limit_method='ANGLE'; return o
def moldes_guante(semilla=5,color=(.0085,.0076,.0074)):
    """Las piezas con que se corta un guante, listas para ordenar en la mesa: palma, dorso, pulgar, tres horquillas y el puno. Centradas."""
    from guante import cuero
    m=cuero(color,.36); se=mat('SedaPlana',(.42,.17,.030),.42); c=lambda P:np.asarray(P)-(np.asarray(P).min(0)+np.asarray(P).max(0))/2; D=SIL['dorso']; ma=D[D[:,1]>-.05]; esp=ma.copy(); esp[:,0]*=-1; esp=esp[::-1]; L=[]
    def tira(l,a): return [(x*a*(1-.45*abs(y/l*2)**2.2),y) for x,y in [(-.5,-l/2+l*i/14) for i in range(15)]+[(.5,l/2-l*i/14) for i in range(15)]]
    L.append(pieza(c(ma),m,semilla=semilla,m2=se)); L.append(pieza(c(esp),m,semilla=semilla+1,m2=se)); L.append(pieza(c(SIL['pulgar'])*(1.25,1.0),m,semilla=semilla+2,m2=se)); L+=[pieza(tira(.062,.014),m,.0008,semilla=semilla+3+k,m2=se) for k in range(3)]; return L
def polvo_mesa(centro=(0,0),giro=0,tam=(1.0,.6),huella=True,color=(.50,.44,.38),denso=.75,z=.0004):
    """Capa de polvo fino sobre la mesa. Con huella, queda limpio el sitio exacto donde estuvo el guante."""
    M=mat('PolvoFino',color,1); N=M.node_tree; R=Red(N); b=N.nodes['Principled BSDF']; t=R.nodo('ShaderNodeTexCoord'); O=t.outputs['Object']; a=R.m('MULTIPLY',R.rango(R.ruido(O,9,5),.25,.75,.45,1),R.m('ADD',.55,R.m('MULTIPLY',R.ruido(O,1500,2),.9))); a=R.m('MULTIPLY',a,denso); x=R.nodo('ShaderNodeSeparateXYZ'); R.une(O,x.inputs[0]); q=R.m('MAXIMUM',R.m('ABSOLUTE',R.m('DIVIDE',x.outputs[0],tam[0]/2)),R.m('ABSOLUTE',R.m('DIVIDE',x.outputs[1],tam[1]/2))); a=R.m('MULTIPLY',a,R.rango(q,1,.7,0,1))
    if huella:
        ma=R.nodo('ShaderNodeMapping'); c,s=math.cos(-giro),math.sin(-giro); W,H=.13025,.29625; ma.inputs['Scale'].default_value=(1/W,1/H,1); ma.inputs['Location'].default_value=(.05403/W,.043/H,0); R.une(O,ma.inputs[0]); im=R.nodo('ShaderNodeTexImage'); im.image=bpy.data.images.load(os.path.join(RAIZ,'lib','datos','silueta.png'),check_existing=True); im.extension='CLIP'; im.image.colorspace_settings.name='Non-Color'; ru=R.nodo('ShaderNodeVectorMath',operation='ADD'); R.une(ma.outputs[0],ru.inputs[0]); nz=R.nodo('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=260; R.une(O,nz.inputs['Vector']); sc=R.nodo('ShaderNodeVectorMath',operation='SCALE'); sc.inputs['Scale'].default_value=.010; su=R.nodo('ShaderNodeVectorMath',operation='SUBTRACT'); su.inputs[1].default_value=(.5,.5,.5); R.une(nz.outputs[1],su.inputs[0]); R.une(su.outputs[0],sc.inputs[0]); R.une(sc.outputs[0],ru.inputs[1]); R.une(ru.outputs[0],im.inputs[0]); a=R.m('MULTIPLY',a,R.m('SUBTRACT',1,R.m('MULTIPLY',im.outputs[0],.97)))
    R.une(a,b.inputs['Alpha']); n=2; o=malla('PolvoMesa',[(-tam[0]/2,-tam[1]/2,0),(tam[0]/2,-tam[1]/2,0),(tam[0]/2,tam[1]/2,0),(-tam[0]/2,tam[1]/2,0)],[(0,1,2,3)],M,False); o.location=(*centro,z); o.rotation_euler=(0,0,giro); o.visible_shadow=False; return o
def gancho(loc,m=None):
    """Armella de laton atornillada a la mesa: por ella pasa el hilo."""
    a=m or bronce(.22,(.72,.50,.20)); P=[(0,0,-.002),(0,0,.010)]+[(.0075*math.sin(t),0,.0185-.0085*math.cos(t)) for t in np.linspace(.25,math.tau-.25,30)]; cu=bpy.data.curves.new('Gancho','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0016; cu.bevel_resolution=4; cu.materials.append(a); s=cu.splines.new('POLY'); s.points.add(len(P)-1); [setattr(q,'co',(*p,1)) for q,p in zip(s.points,P)]; o=bpy.data.objects.new('Gancho',cu); bpy.context.scene.collection.objects.link(o); o.location=loc; b=torno([(0,0),(.0065,0),(.0065,.0012),(.004,.0022),(0,.0024)],a,24,'Base'); b.parent=o; return o
def tubo(e,P,radio,m,nombre='Tubo',lados=7,R=None):
    """Hilos animados sin costo: P[cuadro,punto,3] -> malla con cache. radio fijo o R[cuadro,punto]."""
    P=np.asarray(P,'f8'); n,k,_=P.shape; T=np.gradient(P,axis=1); T/=np.linalg.norm(T,axis=2,keepdims=True)+1e-12; U=np.zeros_like(P); r=np.where(np.abs(T[:,0,2:3])>.9,np.array([[1.,0,0]]),np.array([[0,0,1.]])); u=r-T[:,0]*(r*T[:,0]).sum(1,keepdims=True); U[:,0]=u/(np.linalg.norm(u,axis=1,keepdims=True)+1e-12)
    for i in range(1,k): u=U[:,i-1]-T[:,i]*(U[:,i-1]*T[:,i]).sum(1,keepdims=True); U[:,i]=u/(np.linalg.norm(u,axis=1,keepdims=True)+1e-12)
    W=np.cross(T,U); a=np.arange(lados)*math.tau/lados; ra=(np.full((n,k),radio) if R is None else np.asarray(R))[:,:,None,None]; V=P[:,:,None]+ra*(U[:,:,None]*np.cos(a)[None,None,:,None]+W[:,:,None]*np.sin(a)[None,None,:,None]); V=V.reshape(n,-1,3).astype('f4'); fs=[(i*lados+j,i*lados+(j+1)%lados,(i+1)*lados+(j+1)%lados,(i+1)*lados+j) for i in range(k-1) for j in range(lados)]
    from guante import _pc2
    o=malla(nombre,V[0].tolist(),fs,m,True); uv=o.data.uv_layers.new(name='UVMap'); li=np.empty(len(o.data.loops),'i4'); o.data.loops.foreach_get('vertex_index',li); q=np.stack([(li//lados)/(k-1),(li%lados)/lados],1).astype('f4'); uv.data.foreach_set('uv',q.ravel()); d=os.path.join(RAIZ,'salida','sim'); os.makedirs(d,exist_ok=True); e._tub=getattr(e,'_tub',0)+1; ruta=f"{d}/tubo_{os.environ.get('PLANO','X')}_{e._tub}_{len(V[0])}.pc2"; _pc2(ruta,V); c=o.modifiers.new('Cache','MESH_CACHE'); c.cache_format='PC2'; c.filepath=ruta; c.frame_start=1; return o
def suaviza(P,k=60):
    """Curva suave (Catmull-Rom) por esos puntos."""
    P=[Vector(p) for p in P]; n=len(P)-1; S=[]
    for i in range(n):
        a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(n,i+2)]
        S+=[tuple(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)) for t in np.linspace(0,1,max(2,k//n),endpoint=False)]
    return S+[tuple(P[-1])]
SITIOS=[((-.115,.0),4),((.030,.0),-4),((.145,.062),14),((.125,-.065),-4),((.152,-.065),2),((.179,-.065),7)]   # donde va cada pieza en el patron
def cursiva(rnd,x,y,largo,raya,alto=.0020,g=.62):
    """Letra ligada, ilegible pero de mano: palabras con bucles, astas altas y colas."""
    fin=x+largo
    while x<fin:
        P=[]; n_=rnd.randint(2,7); 
        for l in range(n_):
            a=alto*rnd.uniform(.75,1.15); t_=rnd.random(); up=a*2.3 if t_<.22 else a; do=-a*1.5 if .22<=t_<.34 else 0; w=a*rnd.uniform(.75,1.15); ov=rnd.uniform(.25,.6)
            for k in range(12): u=k/12*math.tau; P.append((x+w*(k/12)+ov*w*.55*math.sin(u)*(1 if t_<.7 else -1)+.30*(max(0,-math.cos(u)+0)*(up if up>a else a)*.5),y+(do if math.sin(u)<-.5 and do else 0)*(-math.sin(u))+(1-math.cos(u))/2*up))
            x+=w
        if len(P)>3: raya(P,g)
        x+=alto*rnd.uniform(.9,1.5)
def patron(loc=(0,0,0),rot=(0,0,0),w=.46,h=.36,firma=True,entero=False,sitios=SITIOS,trasluz=0.):
    """Papel de sastre con las piezas del guante dibujadas a mano, medidas y, en la esquina, un nudo dorado. Devuelve el padre."""
    q=bpy.data.objects.new('Patron',None); bpy.context.scene.collection.objects.link(q); M=mat('Papel',(.62,.49,.33),.85); R=Red(M.node_tree); b=M.node_tree.nodes['Principled BSDF']; t=R.nodo('ShaderNodeTexCoord'); O=t.outputs['Object']; mx=R.nodo('ShaderNodeMix',data_type='RGBA'); R.une(R.rango(R.m('ADD',R.m('MULTIPLY',R.ruido(O,9,5),.7),R.m('MULTIPLY',R.ruido(O,260,3),.3)),.3,.7),mx.inputs[0]); mx.inputs[6].default_value=(.46,.33,.20,1); mx.inputs[7].default_value=(.72,.59,.42,1); R.une(mx.outputs[2],b.inputs['Base Color']); bu=R.nodo('ShaderNodeBump'); bu.inputs['Distance'].default_value=.0005; bu.inputs['Strength'].default_value=.6; R.une(R.ruido(O,130,5),bu.inputs['Height']); R.une(bu.outputs[0],b.inputs['Normal']); b.inputs['Transmission Weight'].default_value=0
    if trasluz:   # papel fino: la luz de atras lo enciende
        N_=M.node_tree; tr=R.nodo('ShaderNodeBsdfTranslucent'); R.une(mx.outputs[2],tr.inputs[0]); ms=R.nodo('ShaderNodeMixShader'); ms.inputs[0].default_value=trasluz; sa=next(z for z in N_.nodes if z.type=='OUTPUT_MATERIAL'); R.une(b.outputs[0],ms.inputs[1]); R.une(tr.outputs[0],ms.inputs[2]); R.une(ms.outputs[0],sa.inputs[0])
    rnd=random.Random(3); B=[]; Q=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]
    for i in range(4):
        a_,c_=np.array(Q[i]),np.array(Q[(i+1)%4]); m_=int(np.linalg.norm(c_-a_)/.006); B+=[tuple(a_+(c_-a_)*k/m_+np.array((rnd.uniform(-.0005,.0005),rnd.uniform(-.0005,.0005)))) for k in range(m_)]
    p=pieza(B,M,.0011,.00022,.009,semilla=9,nombre='Papel'); p.parent=q; ti=mat('Tinta',(.035,.020,.014),.8); D=SIL['dorso']; ma=D[D[:,1]>-.05]; esp=ma.copy(); esp[:,0]*=-1; ce=lambda P:np.asarray(P)-(np.asarray(P).min(0)+np.asarray(P).max(0))/2; tira=[(x*.014*(1-.45*abs(y/.031)**2.2),y) for x,y in [(-.5,-.031+.062*i/14) for i in range(15)]+[(.5,.031-.062*i/14) for i in range(15)]]; F=[ce(ma),ce(esp),ce(SIL['pulgar'])*(1.25,1.0),tira,tira,tira]; bv=BVHTree.FromObject(p,bpy.context.evaluated_depsgraph_get()); zp=lambda x,y:(lambda h_:h_[0].z if h_[0] else 0)(bv.ray_cast(Vector((x,y,.1)),Vector((0,0,-1))))
    cu=bpy.data.curves.new('Trazo','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.00034; cu.bevel_resolution=1; cu.materials.append(ti)
    def raya(P,g=1.0):
        s=cu.splines.new('POLY'); s.points.add(len(P)-1)
        for i,(k,(x,y)) in enumerate(zip(s.points,P)): k.co=(x,y,zp(x,y)+.00005,1); k.radius=g*(.75+.4*noise.noise(Vector((x*90,y*90,g))))
    if entero: F=[ce(SIL['mano'])*1.0]; sitios=[((-.03,.0),0)]
    for P,((x,y),a) in zip(F,sitios):
        c,s_=math.cos(math.radians(a)),math.sin(math.radians(a)); P=[(x+u*c-v*s_,y+u*s_+v*c) for u,v in P]; P=P+P[:1]; raya(P)
        o2=np.array(P); ce_=o2.mean(0); L=[tuple(ce_+(u-ce_)*(1+.0045/max(.01,np.linalg.norm(u-ce_)))) for u in o2]; [raya(L[i:i+4],.7) for i in range(0,len(L)-4,7)]
        a_,b_=o2.min(0),o2.max(0); raya([(a_[0],a_[1]-.009),(b_[0],a_[1]-.009)],.6); [raya([(u,a_[1]-.012),(u,a_[1]-.006)],.6) for u in(a_[0],b_[0])]; raya([(ce_[0],a_[1]+.2*(b_[1]-a_[1])),(ce_[0],a_[1]+.8*(b_[1]-a_[1]))],.6)
    if entero:   # los tres puntos, la enredadera apenas insinuada y las medidas
        for x0,x1,y0,y1 in((.0165,.0205,.0,.05),(.0,.0,-.004,.055),(-.015,-.02,.0,.046)): [raya([(-.03+mezcla(x0,x1,t),mezcla(y0,y1,t)),(-.03+mezcla(x0,x1,t+.05),mezcla(y0,y1,t+.05))],.7) for t in np.linspace(0,.93,9)]
        raya([(-.03+.005*math.sin(t*7.4),-.115+t*.10) for t in np.linspace(0,1,50)],.6); raya([(-.135,-.146),(-.135,.146)],.6); [raya([(-.139,y),(-.131,y)],.6) for y in np.linspace(-.146,.146,13)]
    for i in range(24): raya([(-w/2+.012+i*.0095,h/2-.008),(-w/2+.012+i*.0095,h/2-(.018 if i%5==0 else .013))],.6)
    for j in range(5): cursiva(rnd,.045,-h/2+.056-j*.0098,rnd.uniform(.055,.088) if j<4 else .036,raya)
    o=bpy.data.objects.new('Trazo',cu); bpy.context.scene.collection.objects.link(o); o.parent=q
    q.location=loc; q.rotation_euler=[math.radians(v) for v in rot]; q['fx'],q['fy']=w/2-.026,-h/2+.024; return q
def traer_escena(e,mod,fn,centro,t0,t1,luz_=.68):
    """Mete en esta escena algo construido por otra (modulo mod), entero y con sus luces, lejos y solo visible de t0 a t1. fn(cuadros) lo construye. Devuelve (centro, dict de camara original)."""
    s=e.s; f0,f1=e(t0),e(t1)-1; ob=set(bpy.data.objects); ac=set(bpy.data.actions); cap={}; nada=lambda *a,**k:None
    def cam(l,m,lente=50,**k): cap.update(l=l,m=m,lente=lente,**k); return None
    def rec(c,K,t=.001): cap['claves']=K
    viejo={k:getattr(mod,k) for k in('cielo','camara','recorrido','cada_cuadro') if hasattr(mod,k)}; cy=s.cycles; gu={k:getattr(cy,k) for k in('max_bounces','diffuse_bounces','glossy_bounces','transmission_bounces','adaptive_threshold','sample_clamp_indirect')}; w=s.world; hs=[]
    for k,v in(('cielo',nada),('camara',cam),('recorrido',rec),('cada_cuadro',hs.append)):
        if k in viejo: setattr(mod,k,v)
    try: fn(f1-f0+1)
    finally:
        for k,v in viejo.items(): setattr(mod,k,v)
        for k,v in gu.items(): setattr(cy,k,v)
        s.world=w
    for a in set(bpy.data.actions)-ac:
        for fc in a.layers[0].strips[0].channelbags[0].fcurves:
            for p in fc.keyframe_points: p.co.x+=f0-1; p.handle_left.x+=f0-1; p.handle_right.x+=f0-1
    if hs:
        def h(sc,*_):
            f=max(1,min(f1-f0+1,sc.frame_current-f0+1)); [g(f) for g in hs]
        bpy.app.handlers.frame_change_pre.append(h); [g(1) for g in hs]
    q=bpy.data.objects.new('Mundo_'+mod.__name__,None); s.collection.objects.link(q); nu=[o for o in set(bpy.data.objects)-ob if o is not q and o.name in s.collection.all_objects]
    for o in nu:
        if o.parent is None: o.parent=q
        if o.type=='LIGHT' and not (o.data.animation_data and o.data.animation_data.action): o.data.energy*=luz_
    q.location=centro; visible(q,[(f0,f1)]); return Vector(centro),cap

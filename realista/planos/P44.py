from nucleo import *
from espejo import *
AJUSTES=dict(muestras=40,paso=6)
def mat_arilo():
    M=mat('Arilo',(.46,.004,.012),.09,ior=1.40,trans=.55,sss=.35,radio=(1,.12,.06),sesc=.004,capa=.6); N=M.node_tree; b=N.nodes['Principled BSDF']; R=Red(N); oi=R.nodo('ShaderNodeObjectInfo'); cr=R.nodo('ShaderNodeValToRGB'); R.une(oi.outputs['Random'],cr.inputs[0]); e=cr.color_ramp.elements; e[0].color=(.30,.002,.008,1); e[1].color=(.66,.030,.035,1); R.une(cr.outputs[0],b.inputs['Base Color']); return M
def arilo_malla(k,m):
    """Grano de granada: gota facetada por la presion de sus vecinos."""
    rnd=random.Random(40+k); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1); o=bpy.context.object; me=o.data; pl=[(Vector((rnd.gauss(0,1),rnd.gauss(0,1),rnd.gauss(0,.45))).normalized(),rnd.uniform(.74,.92)) for _ in range(7)]
    for v in me.vertices:
        p=v.co.copy()
        for q,d in pl:
            e=p.dot(q)-d
            if e>0: p-=q*e*.86
        s=1-.34*max(0,-p.z)**1.3; v.co=Vector((p.x*s,p.y*s,p.z*1.22))
    me.shade_smooth(); me.materials.append(m); bpy.data.objects.remove(o); return me
def media_granada(col,m_ar,semilla=1,esc=1.0,abre=.0):
    """Granada escaneada cortada por el ecuador, con su corteza, membranas y granos."""
    P=bpy.data.objects.new('Media',None); col.objects.link(P); g=modelo('food_pomegranate_01','2k'); o=mallas(g)[0]; bpy.context.view_layer.update(); o.data=o.data.copy(); o.data.transform(o.matrix_world); o.parent=None; o.matrix_world=Matrix.Identity(4); bpy.data.objects.remove(g); o.parent=P
    import bmesh
    bm=bmesh.new(); bm.from_mesh(o.data); c=Vector((-.0025,0,.054)); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=c,plane_no=(0,0,-1),clear_outer=True)   # queda la mitad con la corona
    bor=[e for e in bm.edges if e.is_boundary]; vs={v for e in bor for v in e.verts}; bor2=sorted([(math.atan2(v.co.y-c.y,v.co.x-c.x),(v.co-c).length) for v in vs if abs(v.co.z-c.z)<.002]); bm.to_mesh(o.data); bm.free()
    A=[a for a,_ in bor2]; Rr=[r for _,r in bor2]
    def radio(a):
        a=(a+math.pi)%math.tau-math.pi
        for i in range(len(A)):
            if A[i]>=a: j=i-1; w=(A[i]-A[j])%math.tau or 1; return Rr[j]+(Rr[i]-Rr[j])*((a-A[j])%math.tau)/w
        return Rr[-1]
    rnd=random.Random(semilla); pul=mat('Medula',(.80,.62,.34),.42,sss=.5,radio=(1,.55,.25),sesc=.004); N=pul.node_tree; R=Red(N); b=N.nodes['Principled BSDF']; tc=R.nodo('ShaderNodeTexCoord'); q=R.ruido(tc.outputs['Object'],260,4); cr=R.nodo('ShaderNodeValToRGB'); R.une(R.ruido(tc.outputs['Object'],95,3),cr.inputs[0]); e=cr.color_ramp.elements; e[0].position=.33; e[0].color=(.60,.10,.06,1); e[1].position=.55; e[1].color=(.84,.66,.38,1); R.une(cr.outputs[0],b.inputs['Base Color']); bu=R.nodo('ShaderNodeBump'); bu.inputs['Distance'].default_value=.0007; R.une(q,bu.inputs['Height']); R.une(bu.outputs[0],b.inputs['Normal'])
    # borde de la corteza + cuenco interior (perfil barrido)
    s=128; per=[(1.0,0),(.985,.0007),(.955,.0004),(.925,-.0008),(.905,-.004),(.86,-.014),(.72,-.026),(.45,-.034),(.0,-.037)]; V=[];C=[]
    for j,(k,z) in enumerate(per):
        for i in range(s):
            a=i*math.tau/s; r=radio(a)*k*(1+(.010*noise.noise(Vector((math.cos(a)*3,math.sin(a)*3,j*.6))) if 1<j<8 else 0)); V.append((c.x+r*math.cos(a),c.y+r*math.sin(a),c.z-z))   # la cara cortada mira a -z
    for j in range(len(per)-1):
        for i in range(s): C.append((j*s+i,j*s+(i+1)%s,(j+1)*s+(i+1)%s,(j+1)*s+i))
    q=malla('Corte',V,C,pul,True); q.parent=P
    # membranas: seis tabiques irregulares que salen del centro
    ang=[k*math.tau/6+rnd.uniform(-.16,.16)+.3 for k in range(6)]; mem=mat('Membrana',(.86,.70,.42),.4,sss=.6,radio=(1,.6,.3),sesc=.004)
    def cen(a,t): return Vector((c.x+math.cos(a+.16*math.sin(t*5+a))*radio(a)*t*.92,c.y+math.sin(a+.16*math.sin(t*5+a))*radio(a)*t*.92,0))
    for a in ang:
        V=[];C=[];m=26
        for i in range(m+1):
            t=i/m; p=cen(a,t); d=(cen(a,min(1,t+.02))-cen(a,max(0,t-.02))).normalized(); no=Vector((-d.y,d.x,0)); w=.00055+.0011*(1-t)**3+.0011*t**6+.0002*noise.noise(p*300)
            top=c.z+.0012+.0014*noise.noise(p*130+Vector((0,0,a))); V+=[tuple(p+no*w+Vector((0,0,top))),tuple(p-no*w+Vector((0,0,top))),tuple(p-no*w*1.6+Vector((0,0,c.z+.028))),tuple(p+no*w*1.6+Vector((0,0,c.z+.028)))]
        for i in range(m):
            for k in range(4): C.append((4*i+k,4*i+(k+1)%4,4*i+4+(k+1)%4,4*i+4+k))
        q=malla('Tabique',V,C,mem,True); be=q.modifiers.new('B','BEVEL'); be.width=.0003; be.segments=2; q.parent=P
    # granos: relleno por rechazo con relajacion, en tres capas
    ms=[arilo_malla(k,m_ar) for k in range(7)]; pal=mat('Pepita',(.62,.42,.24),.5)
    for capa,(z,rm,des) in enumerate(((.0010,.00395,0),(.0072,.0042,.5),(.0135,.0044,.2))):
        P2=[]
        for _ in range(9000):
            a=rnd.random()*math.tau; t=math.sqrt(rnd.random())*.90; p=Vector((c.x+math.cos(a)*radio(a)*t,c.y+math.sin(a)*radio(a)*t,0))
            if t<.07 or any((p-x).length<rm*1.62 for x in P2): continue
            if any((p-cen(b,i/22)).length<rm*.98 for b in ang for i in range(1,23)): continue
            P2.append(p)
        for p in P2:
            o=bpy.data.objects.new('Arilo',ms[rnd.randrange(7)]); col.objects.link(o); o.parent=P; rr=rm*rnd.uniform(.94,1.12); o.scale=(rr,rr,rr*1.05); hacia=Vector((p.x-c.x,p.y-c.y,-.030 if capa==0 else -.012)); o.rotation_mode='QUATERNION'; o.rotation_quaternion=(-hacia).to_track_quat('-Z','Y')@Euler((rnd.uniform(-.3,.3),rnd.uniform(-.3,.3),rnd.random()*6.28)).to_quaternion(); o.location=(p.x,p.y,c.z+z+rnd.uniform(-.0011,.0009))
    return P,c,ms
def espejo_grande(y,mira,m_marco,giro=0,ancho=.92,alto=.40,z0=-.004):
    """Espejo viejo: cada reflejo roba luz y deja un poco de verde."""
    M=mat('Azogue',(.0,.0,.0),.0,1); N=M.node_tree; R=Red(N); g=R.nodo('ShaderNodeBsdfGlossy'); g.inputs['Color'].default_value=(.70,.86,.75,1); g.inputs['Roughness'].default_value=0; R.une(g.outputs[0],N.nodes['Material Output'].inputs['Surface'])
    E=bpy.data.objects.new('Espejo',None); bpy.context.scene.collection.objects.link(E); o=malla('Luna',[(-ancho/2,0,z0),(ancho/2,0,z0),(ancho/2,0,z0+alto),(-ancho/2,0,z0+alto)],[(0,1,2,3)],M); o.parent=E; a=.045
    for t,l in(((ancho+2*a,.035,a),(0,0,z0+alto+a/2)),((a,.035,alto),(-ancho/2-a/2,0,z0+alto/2)),((a,.035,alto),(ancho/2+a/2,0,z0+alto/2))): q=caja(t,l,m_marco,.008); q.parent=E
    for t,l in(((ancho,.044,.010),(0,0,z0+alto-.002)),((.010,.044,alto),(-ancho/2+.002,0,z0+alto/2)),((.010,.044,alto),(ancho/2-.002,0,z0+alto/2))): q=caja(t,l,LATON,.003); q.parent=E
    E.location=(0,y,0); E.rotation_euler=(0,0,giro); return E
def construir(s,n):
    # «Si yo miro desde la carne, concluyo que no soy mas que carne»: la misma fruta, hasta el infinito, cada vez mas oscura.
    global LATON
    LATON=mat('Laton',(.55,.36,.13),.34,1); s.cycles.max_bounces=26; s.cycles.glossy_bounces=26; s.cycles.transmission_bounces=6; s.cycles.blur_glossy=.2
    negro=pbr('dark_wood','2k',1.4,.8,tinte=(.5,.42,.38)); espejo_grande(.20,1,negro,math.radians(.55)); tr=espejo_grande(-.17,-1,negro,math.radians(-.35))
    for o in tr.children: o.visible_camera=False; o.visible_diffuse=False; o.visible_shadow=False   # la camara mira a traves del espejo de atras: solo existe en los reflejos
    mesa=pbr('wood_table_worn','2k',1.3,1.0,tinte=(.42,.34,.30),rug=.62); caja((1.6,1.5,.03),(0,-.40,-.015),mesa,.004)
    col=s.collection; ma=mat_arilo(); P,c,ms=media_granada(col,ma,1)
    # la mitad abierta: apoyada en su corteza, la cara mira a camara y un poco arriba
    rot=Euler((math.radians(-72),0,math.radians(17))).to_matrix().to_4x4(); base=rot@Matrix.Rotation(0,4,'Z')@Matrix.Translation(-c); bpy.context.view_layer.update(); P.rotation_mode='QUATERNION'
    zmin=min((base@o.matrix_basis@v.co).z for o in P.children if o.name.startswith('food') for v in o.data.vertices); L0=Matrix.Translation((-.045,.005,-zmin-.0005))@base; P.matrix_world=L0
    e=modelo('food_pomegranate_01','2k',(-.215,.085,0),(0,0,2.1),1.02)
    rnd=random.Random(12); jugo=mat('Jugo',(.30,.002,.006),.03,trans=.8,ior=1.36)
    for i in range(23):
        o=bpy.data.objects.new('Suelto',ms[i%7]); col.objects.link(o); a=rnd.uniform(-1.9,.5); r=.055+.10*rnd.random()**1.4; k=.0043*rnd.uniform(.9,1.1); o.scale=(k,k,k); o.rotation_euler=(1.35+rnd.uniform(-.3,.3),rnd.uniform(-.4,.4),rnd.random()*6.28); o.location=(-.045+math.cos(a)*r*1.25,-.01+math.sin(a)*r*.85,.0036)
    V=[];C=[]
    for i in range(16):
        a=rnd.uniform(-1.9,.3); r=.05+.09*rnd.random(); x,y=-.045+math.cos(a)*r*1.2,-.01+math.sin(a)*r*.85; rr=.0012+.0045*rnd.random()**2; b=len(V)
        for j in range(5):
            f=j/4*math.pi/2
            for k in range(18): g=k*math.tau/18; q=1+.12*noise.noise(Vector((math.cos(g)*1.4,math.sin(g)*1.4,i))); V.append((x+rr*q*math.cos(f)*math.cos(g)*1.2,y+rr*q*math.cos(f)*math.sin(g),.0003+rr*.30*math.sin(f)))
        for j in range(4):
            for k in range(18): C.append((b+j*18+k,b+j*18+(k+1)%18,b+j*18+18+(k+1)%18,b+j*18+18+k))
    malla('Jugo',V,C,jugo,True)
    k1=luz('AREA',(-.75,-.85,.62),17,(-.045,.0,.05),.20,(1,.82,.60)); k2=luz('AREA',(.95,.02,.42),4.5,(0,.02,.04),.30,(.45,.85,.62)); cielo(None,.008,color=(.35,.7,.55))
    c=camara((.12,-.50,.14),(.0,.06,.06),42,foco=(-.045,-.045,.055),f=5.0); recorrido(c,[(1,(.135,-.53,.135),(.045,.10,.088)),(n,(.085,-.43,.122),(.035,.10,.082))],.0008)

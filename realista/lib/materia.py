"""P18 + P19: una sola toma de 291 cuadros partida en dos. La misma materia (piedra escaneada, oro, pirita, cuarzo ahumado)
pasa del caos a la filotaxis del girasol (angulo aureo). P18 muestra los cuadros 1-154 y P19 los 155-291."""
from bloque_c import *
from nucleo import *
AUREO=math.pi*(3-math.sqrt(5)); NG=987; R=.25
def _oro(k):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=.5); o=bpy.context.object
    for v in o.data.vertices:
        p=v.co*1.0; q=Vector((p.x*1.15,p.y*.92,p.z*.72)); d=noise.fractal(p*2.6+Vector((k*9,0,0)),.8,2.1,4)*.16+noise.cell(p*4+Vector((k*3,1,2)))*.035; v.co=q*(1+d)
    o.data.shade_smooth(); return o
def _pirita(k):
    rnd=random.Random(k); V=[];C=[]
    for i in range(7):
        t=(.62 if i==0 else .18+.22*rnd.random()); c=Vector((0,0,0)) if i==0 else Vector([rnd.uniform(-.34,.34) for _ in range(3)]); e=Euler([rnd.uniform(-.5,.5)*(i>0) for _ in range(3)]); b=len(V)
        for x in(-1,1):
            for y in(-1,1):
                for z in(-1,1): V.append(tuple(c+e.to_matrix()@Vector((x*t/2,y*t/2,z*t/2))))
        C+=[tuple(b+j for j in f) for f in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))]
    o=malla('Pirita',V,C); m=o.modifiers.new('B','BEVEL'); m.width=.018; m.segments=2; return o
def _cuarzo(k):
    rnd=random.Random(k+50); V=[];C=[]
    for i in range(4):
        h=1.0 if i==0 else rnd.uniform(.4,.7); r=.24 if i==0 else rnd.uniform(.09,.15); e=Euler((0,0,0)) if i==0 else Euler((rnd.uniform(-.7,.7),rnd.uniform(-.7,.7),0)); off=Vector((0,0,-.5)); b=len(V); M=e.to_matrix(); a0=rnd.random()
        for z,q in((0,.96),(h*rnd.uniform(.62,.72),1)):
            for j in range(6): a=a0+j*math.pi/3; V.append(tuple(off+M@Vector((math.cos(a)*r*q*(1+.12*math.sin(j*2.3+k)),math.sin(a)*r*q*(1+.10*math.cos(j*1.7+k)),z))))
        V.append(tuple(off+M@Vector((r*.18,r*.1,h)))); V.append(tuple(off+M@Vector((0,0,-.05))))
        C+=[(b+j,b+(j+1)%6,b+6+(j+1)%6,b+6+j) for j in range(6)]+[(b+6+j,b+6+(j+1)%6,b+12) for j in range(6)]+[(b+(j+1)%6,b+j,b+13) for j in range(6)]
    o=malla('Cuarzo',V,C); m=o.modifiers.new('B','BEVEL'); m.width=.010; m.segments=2; return o
def _materiales():
    O,a=material('Oro',Metallic=1.0); p=a.obj(); u=a.atrib('azar','INSTANCER'); r=a.ruido(p,6,6,.65); suc=a.rango(a.ruido(p,3.1,5,.7),.50,.68)
    a.pon(Base_Color=a.mix(suc,a.mix(u,(1,.60,.20),(.95,.50,.14)),(.10,.055,.025)),Roughness=a.rango(r,.3,.75,.16,.46)+suc*.3,Metallic=1-suc*.8,Normal=a.bump(a.ruido(p,14,6,.65),.05,.6))
    P,a=material('Pirita',Metallic=1.0); p=a.obj(); est=a.m('SINE',a.xyz(p)[2]*150); a.pon(Base_Color=a.mix(a.ruido(p,4),(.78,.60,.30),(.62,.40,.16)),Roughness=a.rango(a.ruido(p,9,5),.35,.7,.14,.42),Normal=a.bump(est*.15+a.ruido(p,20,4),.012,.6))
    Q,a=material('Cuarzo',IOR=1.54); p=a.obj(); t=a.ruido(p,3.2,5,.6); a.pon(Base_Color=a.rampa(t,((.3,(.42,.17,.04)),(.55,(.92,.56,.20)),(.75,(1,.86,.62)))),Transmission_Weight=a.rango(t,.35,.7,.95,.55),Roughness=a.rango(a.ruido(p,8,5),.4,.7,.05,.34),Subsurface_Weight=.0)
    a.pon(Normal=a.bump(a.ruido(a.vm('MULTIPLY',p,(2,2,16)),3,4),.02,.5)); return O,P,Q
def construir_materia(s,n,desfase=0,ordena=176):
    c=cielo('photo_studio_loft_hall',.035,giro=1.2,color=(.55,.68,1.0),visible=False)
    O,Pi,Q=_materiales(); bases=[]
    for k in range(3): bases.append(normaliza(poner(_oro(k),O)))
    for k in range(2): bases.append(normaliza(poner(_pirita(k),Pi)))
    for k in range(3): bases.append(normaliza(poner(_cuarzo(k),Q)))
    rocas=[]
    for nom,filtro in(('stone_01','LOD1'),('rock_07','LOD2'),('rock_09','LOD1'),('namaqualand_stones_01','LOD1')):
        p=modelo(nom,'1k')
        for o in mallas(p):
            if filtro in o.name: rocas.append(normaliza(o))
            else: bpy.data.objects.remove(o)
    bases+=rocas; nr=len(rocas); g=np.random.default_rng(11); N=NG
    # --- orden: filotaxis. Los brazos (familia de 55) alternan mineral, para que la espiral se lea
    i=np.arange(N)+.5; fr=np.sqrt(i/N); r=R*fr**1.16; th=i*AUREO; paso=R*math.sqrt(math.pi/N)*1.16*fr**.16
    dom=-.10*(r/R)**2*.6+.018*np.exp(-(r/.045)**2)
    orden=[(k*AUREO)%(2*math.pi) for k in range(55)]; brazo=np.argsort(np.argsort(orden))[(np.arange(N)%55)]
    tipo=np.empty(N,int); az=g.random(N)
    for k in range(N):
        b=brazo[k]%5   # cada brazo es de un solo mineral: oro, roca oscura, jaspe, cuarzo ahumado, marfil
        if k<55: tipo[k]=(0,1,13,15,8,2,10)[g.integers(0,7)]   # el corazon es piedra comun con algo de oro, no un broche
        elif b==0: tipo[k]=g.integers(0,3) if az[k]<.40 else ((13,15,8)[g.integers(0,3)] if az[k]<.92 else 3+g.integers(0,2))
        else: tipo[k]={1:10,2:8,3:5+g.integers(0,3),4:(13,15)[g.integers(0,2)]}[b]
    roca=tipo>=8; tam=paso*np.where(roca,1.22,np.where(tipo>=5,1.42,1.04))*(.74+.44*g.random(N)); tam[:34]*=.92
    Po=np.stack([r*np.cos(th),r*np.sin(th),dom+paso*.10*(g.random(N)-.5)],1); Po[:,:2]+=paso[:,None]*.055*g.normal(size=(N,2))
    # orientacion en el orden: eje largo radial y levemente levantado; cada una con su error humano
    Ro=np.stack([g.normal(0,.10,N),-.12+g.normal(0,.10,N),th],1); cz=(tipo>=5)&(tipo<8); Ro[cz,1]=math.radians(66)+g.normal(0,.10,cz.sum()); Ro[cz,0]=g.normal(0,.08,cz.sum())
    Ro[roca,0]=g.uniform(-math.pi,math.pi,roca.sum())   # cada piedra apoya una cara distinta: no se ve el mismo escaneo en fila
    suelta=np.clip((fr-.84)/.16,0,1)*g.random(N)**1.5; Po[:,:2]*=(1+.16*suelta)[:,None]; Po[:,2]+=.045*suelta*g.normal(size=N); Ro+=suelta[:,None]*g.normal(0,.9,(N,3))   # el borde sigue llegando
    # --- caos: nube a la deriva, cada grano gira a su ritmo
    Pc=np.stack([g.uniform(-.50,.50,N),g.uniform(-.36,.46,N),g.uniform(-.24,.29,N)],1); cam0=np.array((.05,-.62,.14)); cerca=np.linalg.norm(Pc-cam0,axis=1)<.25; Pc[cerca,1]+=.45
    Vc=g.normal(0,.010,(N,3)); Rc=g.uniform(0,6.28,(N,3)); W=g.normal(0,.55,(N,3)); Rc=Ro+((Rc-Ro+math.pi)%(2*math.pi)-math.pi)
    ini=ordena+54*fr**1.1+g.random(N)*7; dur=30+g.random(N)*10; mult=np.clip(np.exp(g.normal(.16,.55,N)),.5,3.2); giro_c=-1.5*(.5+.5*g.random(N))
    _,ponG=instancias('Materia',bases,Pc,tipo,tam,Rc,az)
    # --- polvo mineral: miles de motas; una parte cae en los huecos de la espiral, el resto queda en el aire
    M2=5200; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.5); d0=bpy.context.object
    for v in d0.data.vertices: v.co*=1+.45*noise.noise(v.co*7)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.5); d1=bpy.context.object; poner(d0,O); mp=mat('Grano',(.42,.30,.20),.8); poner(d1,mp)
    Pd=np.stack([g.uniform(-.70,.70,M2),g.uniform(-.55,.65,M2),g.uniform(-.34,.36,M2)],1); td=.0007+.0022*g.random(M2)**4; Vd=g.normal(0,.009,(M2,3)); Rd=g.uniform(0,6.28,(M2,3)); fam=g.random(M2)<.62
    j=g.uniform(0,N,M2); rj=R*np.sqrt(j/N)**1.16; aj=j*AUREO; aj=np.floor(j)*AUREO+AUREO*.5+g.normal(0,.02,M2); Pq=np.stack([rj*np.cos(aj),rj*np.sin(aj),-.06*(rj/R)**2-.004+0*rj],1); inid=180+54*np.sqrt(j/N)+g.random(M2)*22
    _,ponD=instancias('Polvillo',[d0,d1],Pd,(g.random(M2)<.55).astype(int),td,Rd)
    def vuelo(A,V,B,ini,dur,gt,gc,rot):
        t=gt/24; X=A+V*t; X=X+.018*np.sin(A[:,[1,2,0]]*9+t*.35); e=liso((gt-ini)/dur)
        ra=np.hypot(X[:,0],X[:,1]); aa=np.arctan2(X[:,1],X[:,0]); rb=np.hypot(B[:,0],B[:,1]); ab=np.arctan2(B[:,1],B[:,0]); da=(ab-aa+math.pi)%(2*math.pi)-math.pi; da=np.where(da<-.6,da+2*math.pi,da)
        a=aa+da*e; q=ra+(rb-ra)*e; z=X[:,2]+(B[:,2]-X[:,2])*e+.05*np.sin(math.pi*e)*(1-rb/R*.5); a=a+rot; return np.stack([q*np.cos(a),q*np.sin(a),z],1),e
    def paso_(f):
        gt=f+desfase; rot=.10*float(liso(np.array((gt-176)/140)))+.0011*max(0,gt-176)
        X,e=vuelo(Pc,Vc,Po,ini,dur,gt,giro_c,rot); A=Rc+W*(np.minimum(gt,ini)/24)[:,None]; B=Ro.copy(); B[:,2]+=rot; D=(B-A+math.pi)%(2*math.pi)-math.pi; ponG(X,A+D*e[:,None],tam*(mult+(1-mult)*e))
        X,e=vuelo(Pd,Vd,Pq,np.where(fam,inid,1e6),40,gt,0,rot*.0); ponD(X)
    cada_cuadro(paso_)
    # --- luz: contraluz frio muy bajo (caos) y un unico haz calido que entra por la izquierda y ordena
    g1=lambda k:k-desfase
    A=luz('AREA',(.75,.95,.30),62,(0,.1,0),.7,(.42,.58,1.0)); A.visible_volume_scatter=False
    F,a=material('Hondura'); q=a.vm('LENGTH',a.vec(a.xyz(a.obj())[0]*.8,a.xyz(a.obj())[1]*1.5,0),sal=1); nu=a.ruido(a.obj(),1.7,4,.6); pr=a.valor(1.0); a.sale(a.nodo('ShaderNodeEmission',{0:a.rampa(q+(nu-.5)*.5,((0,(.050,.088,.150)),(.45,(.018,.034,.066)),(1.15,(.0015,.003,.007)))),1:pr}))
    fo=plano(6,(.1,2.4,.1),F); fo.rotation_euler=(math.radians(90),0,0); fo.visible_diffuse=False; fo.visible_glossy=False   # claridad fria detras: recorta las siluetas desde el primer cuadro
    H=luz('SPOT',(-1.35,.95,.95),0,(0,0,0),.012,(1.0,.70,.38),angulo=math.radians(6.5),mezcla=.16)
    def haz(f):   # entra estrecho, cruza la nube, y al ordenar se abre hasta abrazar todo el disco
        q=f+desfase; L=lambda a,b:float(liso(np.array((q-a)/(b-a)))); A.data.energy=62-40*L(40,130)-8*L(170,240); pr.n.outputs[0].default_value=1-.93*L(60,215); H.data.energy=(3000*L(24,84))*(1-.77*L(168,240)); H.data.spot_size=math.radians(6.5+25.5*L(160,235)); H.data.spot_blend=.16+.6*L(160,235)
        m=mezcla((-.62,.10,-.05),(.02,.02,.0),L(26,130)); H.rotation_euler=(Vector(m)-H.location).to_track_quat('-Z','Y').to_euler(); D.outputs[0].default_value=.095-.085*L(165,240)
    V=niebla((2.6,2.2,1.3),(0,.1,.1),.055,.45,(1,.93,.84)); V.visible_shadow=False; D=V.active_material.node_tree.nodes.new('ShaderNodeValue'); V.active_material.node_tree.links.new(D.outputs[0],next(x for x in V.active_material.node_tree.nodes if x.type=='VOLUME_SCATTER').inputs['Density'])
    s.cycles.volume_max_steps=16; cada_cuadro(haz)
    cam=camara((.05,-.62,.14),(0,0,.02),46,foco=(0,0,0),f=4.0)
    recorrido(cam,[(g1(1),(.10,-.70,.13),(.03,.05,.045)),(g1(170),(.05,-.60,.20),(0,.02,.01)),(g1(272),(.0,-.50,.60),(0,.0,-.012)),(g1(330),(.0,-.46,.56),(0,.0,-.012))],.002)

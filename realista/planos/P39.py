from bloquef import *
# Zoom infinito real: el mecanismo es autosimilar. Cada rueda planetaria aloja en su cubo el mecanismo completo, reducido y girado.
# La camara no se mueve: crece el mundo alrededor del punto fijo de la semejanza, asi la luz y la profundidad de campo son iguales en cada escala.
AJUSTES=dict(muestras=24,paso=1)
SONIDOS=[(1,'v2_mecanismo',.10,'largo'),(120,'v2_mecanismo',.08,'largo')]     # las ruedas giran de principio a fin
VOLANTE=40     # cuadros de una oscilacion completa del volante
# Cada mundo dentro del anterior es otro: laton sobre gris, plata sobre esmalte azul, oro rosa sobre negro.
CARAS=(dict(rueda=((.86,.56,.22),(.10,.045,.012)),aro=((.93,.68,.34),(.14,.07,.02)),sol=(.90,.48,.30),corona=(.50,.50,.48),base=(.20,.215,.205),puente=(.60,.585,.54),tornillo=(.035,.075,.36),corazon='puente'),
       dict(rueda=((.70,.71,.72),(.10,.11,.13)),aro=((.90,.62,.26),(.12,.06,.02)),sol=(.92,.66,.28),corona=(.34,.36,.40),base=(.012,.040,.115),puente=(.86,.58,.24),tornillo=(.62,.40,.16),corazon='volante'),
       dict(rueda=((.90,.47,.30),(.12,.04,.02)),aro=((.66,.66,.66),(.08,.08,.09)),sol=(.62,.62,.63),corona=(.80,.52,.22),base=(.030,.030,.032),puente=(.70,.40,.27),tornillo=(.035,.075,.36),corazon='calado'))
ZS,ZP,ZR=28,36,100; MO=2/ZR; RP=ZP*MO/2; RS=ZS*MO/2; DC=RP+RS   # sol, planetas, corona; condicion de montaje (28+100)/4 entera
S=.262; GIRO=math.radians(38); HUNDE=-.012; NIV=7; VUELTAS=3.15
def tornillo(r,m,z=0):
    ran=[(-r*1.2,-r*.13),(r*1.2,-r*.13),(r*1.2,r*.13),(-r*1.2,r*.13)]
    def f(X,Y): return np.maximum(np.hypot(X,Y)-r,-np.maximum(np.abs(Y)-r*.13,np.abs(X)-r*2))
    return chapa('Tornillo',contorno(f,-r*1.1,r*1.1,-r*1.1,r*1.1,r/22),r*.55,r*.14,m,z)
def piezas(cara):
    """Mallas de un nivel, en radio 1. Devuelve [(malla, posicion, giro0, velocidad, tipo)]."""
    q=cara; laton=metal('Laton',q['rueda'][0],.20,q['rueda'][1],.45,'circular'); laton2=metal('LatonClaro',q['aro'][0],.16,q['aro'][1],.3,'circular')
    cobre=metal('Sol',q['sol'],.16,(.12,.04,.02),.3,'circular'); acero=metal('Acero',q['corona'],.20,(.03,.03,.028),.3,'circular')
    base=metal('Platina',q['base'],.32,(.015,.02,.018),.5,'perla',1.0,fuerza=.16); puente=metal('Puente',q['puente'],.26,(.05,.045,.035),.35,'ginebra',1.0,fuerza=.20)
    azul=metal('AzulTemple',q['tornillo'],.14,(.01,.01,.03),.4); azul2=metal('Espiral',(.05,.13,.50),.16,(.01,.01,.03),.2); rubi=mat('Rubi',(.62,.006,.03),.04,trans=.75,ior=1.76); oscuro=mat('Hueco',(.012,.011,.010),.6)
    P=[]
    def ad(o,loc=(0,0,0),g=0,v=0): P.append((o.data,loc,g,v)); bpy.data.objects.remove(o)
    ad(chapa('Platina',[circ(1.085,160)],.03,.004,base,-.125))
    # collar fijo que aloja la corona, con tornillos azules
    ad(torno('Collar',[(1.055,-.10),(1.055,.012),(1.062,.020),(1.108,.020),(1.116,.012),(1.116,-.13)],laton2,160))
    for k in range(8): ad(tornillo(.021,azul,.018),(1.086*math.cos(k*math.pi/4+.39),1.086*math.sin(k*math.pi/4+.39),0),k*1.37)
    # corona interna de acero
    ad(chapa('Corona',[circ(1.052,200),dientes(ZR,MO,True)],.055,.0035,acero,-.045),v=-ZP/ZR)
    # sol: rueda de oro rosa con rayos, y encima un pinon
    ad(chapa('Sol',[dientes(ZS,MO)]+calados(.085,.215,5,.026,.012,curva=.5),.06,.004,cobre,-.05),v=ZP/ZS,g=math.pi/ZS)
    ad(chapa('Pinon',[dientes(14,.0125),circ(.03,40)],.05,.003,acero,.01),v=ZP/ZS)
    ad(torno('Eje',[(0,.085),(.016,.085),(.02,.08),(.02,-.1)],acero,40),v=ZP/ZS)
    pos=[(DC*math.cos(a),DC*math.sin(a)) for a in (0,math.pi/2,math.pi,3*math.pi/2)]
    # planetas: 0 y 2 llevan dentro otro mecanismo; 1 y 3 son ruedas de rayos con rubi
    aro=chapa('PlanetaAro',[dientes(ZP,MO),circ(1.12*S+.004,140)],.058,.004,laton,-.045); rueda=chapa('PlanetaRueda',[dientes(ZP,MO)]+calados(.075,.292,6,.024,.016),.05,.004,laton,-.045)
    for k,(x,y) in enumerate(pos):
        a=k*math.pi/2; g=0
        P.append(((aro if k%2==0 else rueda).data,(x,y,0),g,-1))
        if k%2:
            ad(torno('Cubo',[(0,.02),(.028,.02),(.034,.014),(.05,.012),(.055,.006),(.055,-.05)],laton2,64),(x,y,0),0,-1)
    bpy.data.objects.remove(aro); bpy.data.objects.remove(rueda)
    # puente en S sobre el sol y las dos ruedas de rayos: rayas de Ginebra, bisel pulido, rubies en chatones de oro
    def cap(X,Y,a,b,r0,r1):
        ax,ay=a; bx,by=b; h=np.clip(((X-ax)*(bx-ax)+(Y-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2),0,1); return np.hypot(X-ax-h*(bx-ax),Y-ay-h*(by-ay))-(r0+(r1-r0)*h)
    def sm(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
    def fp(q):
        def f(X,Y):
            X,Y=q*X,q*Y; c,s_=math.cos(-.78),math.sin(-.78)
            d=np.hypot(X,Y)-.115; d=sm(d,cap(X,Y,(0,0),(.09,.62),.06,.05),.10); d=sm(d,np.hypot(X-.0,Y-DC)-.088,.06); d=sm(d,cap(X,Y,(0,DC),(.42,.90),.045,.055),.09)
            return np.minimum(d,np.hypot(X-.44,Y-.905)-.062)
        return f
    def fu(X,Y): return sm(fp(1)(X,Y),fp(-1)(X,Y),.04)
    if cara['corazon']=='puente':
        ag=[circ(.036,48),circ(.036,48,0,DC),circ(.036,48,0,-DC)]
        ad(chapa('Puente',contorno(fu,-.6,.6,-1.02,1.02,.006)+ag,.034,.008,puente,.068,3))
        for x,y in((0,0),(0,DC),(0,-DC)):
            ad(torno('Chaton',[(.022,.092),(.024,.104),(.031,.107),(.038,.104),(.040,.098),(.040,.07)],laton2,56),(x,y,0)); ad(torno('Rubi',[(.0045,.088),(.006,.097),(.014,.102),(.022,.100),(.0245,.094),(.0245,.07)],rubi,48),(x,y,0)); ad(torno('Pivote',[(0,.097),(.003,.0965),(.0045,.094),(.0045,.05)],acero,20),(x,y,0))
        for q in(1,-1): ad(tornillo(.026,azul,.100),(q*.44,q*.905,0),.7*q+.3); ad(torno('Pilar',[(.03,.07),(.03,-.10)],laton2,32),(q*.44,q*.905,0)); ad(tornillo(.014,azul,.100),(q*.052,q*.30,0),1.1*q)
    if cara['corazon']=='volante':   # el corazon del reloj: volante con tornillos de oro y espiral que respira
        ro=[circ(.40,150),circ(.355,150)]; ad(chapa('VolanteAro',ro,.040,.006,laton2,.070),v='volante'); ad(chapa('VolanteRayos',calado_brazos(.372,3),.018,.004,laton2,.080),v='volante')
        for k in range(12): a=k*math.pi/6+.2; o=torno('Pesa',[(0,.030),(.012,.030),(.016,.026),(.016,0),(.007,0),(.007,-.012)],cobre,20); o.data.transform(Matrix.Translation((.398*math.cos(a),.398*math.sin(a),.090))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(math.pi/2,4,'Y')); ad(o,v='volante')
        cv=bpy.data.curves.new('Espiral','CURVE'); cv.dimensions='3D'; cv.bevel_depth=.0032; cv.bevel_resolution=2; sp=cv.splines.new('POLY'); m=700; sp.points.add(m)
        for i in range(m+1): u=i/m; r=.045+.165*u; w=u*2*math.pi*8; sp.points[i].co=(r*math.cos(w),r*math.sin(w),.118,1)
        o=bpy.data.objects.new('Espiral',cv); bpy.context.scene.collection.objects.link(o); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(azul2); me.shade_smooth(); o=bpy.data.objects.new('Espiral',me); bpy.context.scene.collection.objects.link(o); ad(o,v='espiral')
        ad(torno('EjeVol',[(0,.150),(.010,.150),(.020,.138),(.020,.05)],acero,32),v='volante')
        def gallo(X,Y): return sdf_une(np.hypot(X,Y)-.075,sdf_une(sdf_capsula(X,Y,(.0,.0),(-.42,.62),.05,.075),np.hypot(X+.50,Y-.74)-.13,.10),.08)
        ad(chapa('Gallo',contorno(gallo,-.8,.2,-.2,1.0,.006)+[circ(.030,48)],.030,.007,puente,.145,3)); ad(torno('Pilar',[(.05,.146),(.05,-.10)],laton2,32),(-.50,.74,0)); ad(tornillo(.034,azul,.174),(-.50,.74,0),.6)
        ad(torno('Chaton',[(.018,.168),(.020,.180),(.027,.184),(.036,.180),(.038,.172),(.038,.15)],laton2,56)); ad(torno('Rubi',[(0,.176),(.012,.175),(.020,.170),(.020,.15)],rubi,48))
    if cara['corazon']=='calado':   # puente de tres brazos, calado, con el sol a la vista
        def tres(X,Y):
            d=np.maximum(np.hypot(X,Y)-.10,0*X-1); 
            for k in range(3): a=k*2*math.pi/3+.5; d=sdf_une(d,sdf_capsula(X,Y,(.0,.0),(.66*math.cos(a),.66*math.sin(a)),.040,.026),.10); d=sdf_une(d,np.hypot(X-.70*math.cos(a),Y-.70*math.sin(a))-.062,.05)
            return d
        ad(chapa('Tres',contorno(tres,-.85,.85,-.85,.85,.006)+[circ(.045,48)],.034,.009,puente,.068,3)); ad(torno('Chaton',[(.028,.092),(.030,.106),(.038,.110),(.048,.106),(.050,.098),(.050,.07)],laton2,56)); ad(torno('Rubi',[(.005,.088),(.008,.100),(.018,.106),(.028,.103),(.030,.096),(.030,.07)],rubi,48))
        for k in range(3): a=k*2*math.pi/3+.5; ad(tornillo(.032,azul,.100),(.70*math.cos(a),.70*math.sin(a),0),k*1.3); ad(torno('Pilar',[(.03,.07),(.03,-.10)],laton2,32),(.70*math.cos(a),.70*math.sin(a),0))
    # joyas y tornillos en la platina, entre ruedas
    for a in(-.78,2.36): ad(tornillo(.032,azul,-.096),(.80*math.cos(a),.80*math.sin(a),0),a*2); xy=(.70*math.cos(a+.15),.70*math.sin(a+.15),0); ad(torno('Rubi2',[(.0035,-.094),(.006,-.087),(.014,-.080),(.022,-.082),(.028,-.090),(.030,-.10)],rubi,48),xy); ad(torno('Chaton2',[(.028,-.092),(.030,-.084),(.038,-.083),(.042,-.090),(.042,-.10)],laton2,56),xy); ad(torno('Aceitera',[(0,-.0955),(.006,-.0955)],oscuro,16),xy)
    return P,pos
def calado_brazos(r,k):
    def f(X,Y):
        d=np.hypot(X,Y)-.052
        for i in range(k): a=i*2*math.pi/k; d=sdf_une(d,sdf_capsula(X,Y,(0,0),(r*math.cos(a),r*math.sin(a)),.020,.016),.03)
        return d
    return contorno(f,-r*1.08,r*1.08,-r*1.08,r*1.08,.006)
def construir(s,n):
    MU=[piezas(c) for c in CARAS]; pos=MU[0][1]; col=[bpy.data.collections.new(f'Nivel{k}') for k in range(NIV)]; vel=math.radians(17)/24   # rad por cuadro del planeta
    def fase(o,g,v):
        for f in(1,n): o.rotation_euler.z=g+v*vel*(f-1); o.keyframe_insert('rotation_euler',index=2,frame=f)
        for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for p in fc.keyframe_points: p.interpolation='LINEAR'
    def late(o,am):   # vaiven del volante
        for f in range(1,n+1): o.rotation_euler.z=am*math.sin(2*math.pi*f/VOLANTE); o.keyframe_insert('rotation_euler',index=2,frame=f)
    for k,c in enumerate(col):
        for me,loc,g,v in MU[k%3][0]:
            o=bpy.data.objects.new(me.name,me); c.objects.link(o); o.location=loc; o.rotation_euler.z=g
            if v=='volante': late(o,1.25)
            elif v=='espiral': late(o,.35)
            elif v: fase(o,g,v)
        for j in(0,2):
            if k+1<NIV and (j==0 or k<5):
                e=bpy.data.objects.new('Dentro',None); e.instance_type='COLLECTION'; e.instance_collection=col[k+1]; c.objects.link(e); e.location=(*pos[j],HUNDE); e.scale=(S,)*3; e.rotation_euler.z=GIRO+j*.9
    # punto fijo c = P0 + S R c
    M=Matrix.Rotation(GIRO,2)*S; I=Matrix.Identity(2); c2=(I-M).inverted()@Vector((pos[0][0],pos[0][1])); cz=HUNDE/(1-S)
    raiz=bpy.data.objects.new('Raiz',None); s.collection.objects.link(raiz); mundo=bpy.data.objects.new('Mundo',None); s.collection.objects.link(mundo); mundo.instance_type='COLLECTION'; mundo.instance_collection=col[0]; mundo.parent=raiz; mundo.location=(-c2.x,-c2.y,-cz)
    # caja del reloj que envuelve el primer nivel
    oro=metal('OroCaja',(.90,.62,.26),.12,(.12,.06,.02),.4,None); cj=torno('Caja',[(1.12,-.16),(1.12,.06),(1.135,.085),(1.17,.10),(1.22,.10),(1.27,.07),(1.30,.0),(1.29,-.12),(1.22,-.25)],oro,200); cj.parent=mundo
    e0=.74; L=math.log(1/S)
    for f in range(1,n+1):
        u=(f-1)/(n-1); t=VUELTAS*(u*.86+.14*suave(u))   # avance casi constante: caer sin fin
        k=e0*math.exp(L*t); raiz.scale=(k,)*3; raiz.rotation_euler.z=-GIRO*t+1.95; raiz.keyframe_insert('scale',frame=f); raiz.keyframe_insert('rotation_euler',index=2,frame=f)
    s.cycles.adaptive_threshold=.04; s.cycles.max_bounces=4; s.cycles.glossy_bounces=3
    cielo('brown_photostudio_02',.16,giro=1.2,color=(.62,1.0,.78),visible=False)
    luz('AREA',(-2.3,2.6,1.7),300,(0,0,0),1.5,(1,.74,.46),tam_y=.8); luz('AREA',(2.6,1.2,2.4),18,(0,0,0),1.6,(.50,.88,.74)); luz('AREA',(.4,-2.2,2.6),8,(0,0,0),1.2,(1,.8,.6))
    # la camara se inclina y rodea mientras cae: cada mundo se ve desde otro lado, con otro brillo
    c=camara((0,-1.42,1.82),(0,0,0),50,foco=(0,0,0),f=.7); an=None; Q=[(1,-8,56),(75,16,38),(150,-26,52),(n,-4,34)]
    az=np.interp(np.arange(-59,n+61),[q[0] for q in Q],[q[1] for q in Q]); el=np.interp(np.arange(-59,n+61),[q[0] for q in Q],[q[2] for q in Q]); w=np.exp(-.5*(np.arange(-50,51)/20)**2); w/=w.sum()
    for f in range(1,n+1):
        i=f+59; a=math.radians((az[i-50:i+51]*w).sum()); e=math.radians((el[i-50:i+51]*w).sum()); l=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*2.31; q=(-l).to_track_quat('-Z','Y')
        if an is not None: q.make_compatible(an)
        an=q.copy(); c.location=l; c.rotation_quaternion=q; c.keyframe_insert('location',frame=f); c.keyframe_insert('rotation_quaternion',frame=f)

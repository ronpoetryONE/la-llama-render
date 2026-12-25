from bloquef import *
# Zoom infinito real: el mecanismo es autosimilar. Cada rueda planetaria aloja en su cubo el mecanismo completo, reducido y girado.
# La camara no se mueve: crece el mundo alrededor del punto fijo de la semejanza, asi la luz y la profundidad de campo son iguales en cada escala.
AJUSTES=dict(muestras=24,paso=2)
ZS,ZP,ZR=28,36,100; MO=2/ZR; RP=ZP*MO/2; RS=ZS*MO/2; DC=RP+RS   # sol, planetas, corona; condicion de montaje (28+100)/4 entera
S=.262; GIRO=math.radians(38); HUNDE=-.012; NIV=7; VUELTAS=3.15
def tornillo(r,m,z=0):
    ran=[(-r*1.2,-r*.13),(r*1.2,-r*.13),(r*1.2,r*.13),(-r*1.2,r*.13)]
    def f(X,Y): return np.maximum(np.hypot(X,Y)-r,-np.maximum(np.abs(Y)-r*.13,np.abs(X)-r*2))
    return chapa('Tornillo',contorno(f,-r*1.1,r*1.1,-r*1.1,r*1.1,r/22),r*.55,r*.14,m,z)
def piezas():
    """Mallas de un nivel, en radio 1. Devuelve [(malla, posicion, giro0, velocidad, tipo)]."""
    laton=metal('Laton',(.86,.56,.22),.20,(.10,.045,.012),.45,'circular'); laton2=metal('LatonClaro',(.93,.68,.34),.16,(.14,.07,.02),.3,'circular')
    cobre=metal('OroRosa',(.90,.48,.30),.16,(.12,.04,.02),.3,'circular'); acero=metal('Acero',(.50,.50,.48),.20,(.03,.03,.028),.3,'circular')
    base=metal('Platina',(.20,.215,.205),.30,(.015,.02,.018),.5,'perla',1.0,fuerza=.5); puente=metal('Puente',(.60,.585,.54),.24,(.05,.045,.035),.35,'ginebra',1.0,fuerza=.45)
    azul=metal('AzulTemple',(.035,.075,.36),.14,(.01,.01,.03),.4); rubi=mat('Rubi',(.62,.006,.03),.04,trans=.75,ior=1.76); oscuro=mat('Hueco',(.012,.011,.010),.6)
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
    ag=[circ(.036,48),circ(.036,48,0,DC),circ(.036,48,0,-DC)]
    ad(chapa('Puente',contorno(fu,-.6,.6,-1.02,1.02,.006)+ag,.034,.008,puente,.068,3))
    for x,y in((0,0),(0,DC),(0,-DC)):
        ad(torno('Chaton',[(.022,.092),(.024,.104),(.031,.107),(.038,.104),(.040,.098),(.040,.07)],laton2,56),(x,y,0)); ad(torno('Rubi',[(.0045,.088),(.006,.097),(.014,.102),(.022,.100),(.0245,.094),(.0245,.07)],rubi,48),(x,y,0)); ad(torno('Pivote',[(0,.097),(.003,.0965),(.0045,.094),(.0045,.05)],acero,20),(x,y,0))
    for q in(1,-1): ad(tornillo(.026,azul,.100),(q*.44,q*.905,0),.7*q+.3); ad(torno('Pilar',[(.03,.07),(.03,-.10)],laton2,32),(q*.44,q*.905,0)); ad(tornillo(.014,azul,.100),(q*.052,q*.30,0),1.1*q)
    # joyas y tornillos en la platina, entre ruedas
    for a in(-.78,2.36): ad(tornillo(.032,azul,-.096),(.80*math.cos(a),.80*math.sin(a),0),a*2); xy=(.70*math.cos(a+.15),.70*math.sin(a+.15),0); ad(torno('Rubi2',[(.0035,-.094),(.006,-.087),(.014,-.080),(.022,-.082),(.028,-.090),(.030,-.10)],rubi,48),xy); ad(torno('Chaton2',[(.028,-.092),(.030,-.084),(.038,-.083),(.042,-.090),(.042,-.10)],laton2,56),xy); ad(torno('Aceitera',[(0,-.0955),(.006,-.0955)],oscuro,16),xy)
    return P,pos
def construir(s,n):
    P,pos=piezas(); col=[bpy.data.collections.new(f'Nivel{k}') for k in range(NIV)]; vel=math.radians(17)/24   # rad por cuadro del planeta
    def fase(o,g,v):
        for f in(1,n): o.rotation_euler.z=g+v*vel*(f-1); o.keyframe_insert('rotation_euler',index=2,frame=f)
        for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for p in fc.keyframe_points: p.interpolation='LINEAR'
    for k,c in enumerate(col):
        for me,loc,g,v in P:
            o=bpy.data.objects.new(me.name,me); c.objects.link(o); o.location=loc; o.rotation_euler.z=g
            if v: fase(o,g,v)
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
    luz('AREA',(-2.3,2.6,1.7),300,(0,0,0),1.5,(1,.70,.40),tam_y=.8); luz('AREA',(2.6,1.2,2.4),16,(0,0,0),1.6,(.50,.88,.74)); luz('AREA',(.4,-2.2,2.6),7,(0,0,0),1.2,(1,.8,.6))
    camara((0,-1.42,1.82),(0,.0,0),50,foco=(0,.0,0),f=.6)

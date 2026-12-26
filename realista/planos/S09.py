from cosas import *
AJUSTES=dict(muestras=24)
SONIDOS=[(79.90,'hilo_corre',.5),(81.30,'puntada',.45,'F#4'),(81.86,'puntada',.45,'D4'),(83.90,'hilo_ovillo',.4),(87.34,'cuero_mesa',.35),(91.98,'costura_corre',.5),(93.98,'puntada',.55,'A4')]
def construir(s,n):
    """Renuncia al yo: tira de su hilo. El ovillo gira como un mundo, el cuero vuelve a ser piezas, y sale la ultima puntada."""
    e=Escena(s,n); taller(e,relleno=.6); F=e.f; hk=(-.02,-.10,0); gancho(hk); H=Vector(hk)+Vector((0,0,.0185))
    g=e.guante(loc=(-.22,.0,.05),semilla=6)
    g.K['gira']=[(1,196.,'s')]; g.K['dobla']=[(1,34.,'s')]
    g.p(77.95,'triste',ant=1,dur=2,dobla=30); g.a(78.75,'relajada',gira=150,rueda=34,dobla=16,z=.075,brillo=1.0); g.a(79.35,'toma',rueda=58,z=.055,x=-.17,dedos=20,dobla=20)
    g.p(79.92,'toma',rueda=38,x=-.25,z=.115,dobla=4,vuelca=0,ant=5); g.a(80.55,x=-.27,z=.12,rueda=30); g.p(80.96,x=-.29,z=.135,rueda=20,ant=5)
    g.p(81.32,'toma',x=-.32,z=.15,dobla=-6,brillo=.8,ant=3); g.p(81.88,x=-.36,z=.165,dobla=6,brillo=.5,rueda=8,ant=3); g.a(82.9,'triste',brillo=.35,z=.14,dobla=26)
    g.hornea(); g.solo((77.85,82.95),mas=[estela(e,g,ritmo=1.4)])
    # el hilo sale del puno, pasa por la armella y se va hacia la derecha, al ovillo que lo recoge
    ov,cu=ovillo(.045,.0011,210,(.70,.36,.10),.05); q=[(77.85,0),(83.0,.0),(83.86,.12),(83.98,.9,'e'),(84.6,2.1),(86.6,4.0),(95.4,4.6)]
    P0=Vector((.42,-.06,.045)); G0=Vector((0,60,20))
    for f in range(1,n+1):
        t=f/24+e.ini; a=e.curva([(77.85,0),(79.9,0),(80.1,.8),(82.9,5.0)],f)
        mac=F(82.95)<=f<F(86.62); ov.location=G0 if mac else P0; b=e.curva(q,f); ov.rotation_euler=(b*.55+.3,b*.25,b*.9) if mac else (0,a,0); ov.keyframe_insert('location',frame=f); ov.keyframe_insert('rotation_euler',frame=f)
    constante(ov,[F(82.95),F(86.62)])
    la=lambda f:e.curva([(77.85,.42),(79.86,.42),(80.0,.30),(82.9,.42)],f)
    so=e.soga(lambda f:g.puno(f),lambda f:tuple(H),lambda f:max((Vector(g.puno(max(1,min(n,f))))-H).length*(1.0+e.curva([(77.85,.30),(79.80,.26),(79.94,.004,'e'),(82.9,.004)],f)),.02),k=24,radio=.00055); s2=e.soga(lambda f:tuple(H),lambda f:tuple(P0+Vector((-.045,0,.0))),lambda f:.442+e.curva([(77.85,.05),(79.8,.05),(80.0,.002,'e')],f),k=26,radio=.00055,nombre='Hilo2')
    for z in(so,s2): visible(z,[(1,F(82.95)-1)])
    mp=mat('PuntSuelta',(.9,.55,.2),.4,emision=(1,.42,.10),fuerza=2.4)
    for i,t in enumerate((81.30,81.86)):
        c=tuple(Vector(g.puno(F(t)))+Vector((0,-.004,.03))); mo=[torno([(0,-.0021),(.0004,-.0016),(.0004,.0016),(0,.0021)],mp,8,'Pt')]; z_=rafaga(e,mo,7,None,t,vel=((-.35,.35),(-.5,.1),(.4,1.1)),rep=[tuple(Vector(c)+Vector((.002*j,0,0))) for j in range(7)],semilla=40+i,radio=.001); [visible(z,[(F(t),n)]) for z in z_]
    # el mundo del ovillo: la ventana es su sol, y una hebra entra por el horizonte
    sol=luz('AREA',tuple(G0+Vector((-.52,.12,.20))),0,tuple(G0),.10,(1,.80,.55)); sol.visible_camera=False; fr=luz('AREA',tuple(G0+Vector((.40,.36,-.05))),0,tuple(G0),.16,(.42,.60,1)); fr.visible_camera=False
    for L,w in((sol,9),(fr,3.2)): e.valor(L.data,'energy',[(77.85,0),(82.9,0),(82.95,w,'h'),(86.6,w),(86.62,0,'h')])
    e.nada=polvo(260,tuple(G0),(.5,.5,.35),.00030,(.01,.0,.004),fuerza=.6)
    heb=hilo(e,[tuple(G0+Vector((.0455*math.sin(t),.0,.0455*math.cos(t)))) for t in np.linspace(-1.2,0,20)]+[tuple(G0+Vector((x,0,.0455))) for x in np.linspace(.01,.5,10)],.0011,(.86,.55,.20),.15)
    # las piezas, en su sitio
    C=Vector((-.10,-.02,0)); L=moldes_guante(); D=[((-.115,.02),8),((.045,.02),-6),((.165,.075),14),((.150,-.055),-4),((.180,-.055),2),((.210,-.055),7)]; t_=(86.86,86.98,87.10,87.18,87.26,87.34); r0=random.Random(4)
    for i,(o,((x,y),a)) in enumerate(zip(L,D)):
        p=C+Vector((x,y,.0006)); d=Vector((r0.uniform(-.05,.05),-.05-r0.random()*.04,.05)); e.mueve(o,loc=[(77.85,tuple(p+d)),(t_[i]-.22,tuple(p+d)),(t_[i],tuple(p),'e')],rot=[(77.85,(8,-6,a+r0.uniform(-30,30))),(t_[i]-.22,(8,-6,a+18)),(t_[i],(0,0,a),'e')]); visible(o,[(F(86.62),F(90.52)-1)])
    lp=luz('AREA',(-.75,.35,.22),0,(0,0,0),.30,(.72,.82,1)); lp.visible_camera=False; e.valor(lp.data,'energy',[(77.85,0),(86.6,0),(86.62,9,'h'),(90.5,9),(90.52,0,'h')])
    # donde estuvo: la huella limpia en el polvo
    po=polvo_mesa((-.12,.0),math.radians(14),(1.3,.75),denso=.5); visible(po,[(F(88.98),F(90.52)-1)]); [visible(o,[(F(86.62),F(88.98)-1)]) for o in L]
    # muy cerca: la ultima costura une dos piezas y se va
    Q=Vector((.10,60,.0)); from guante import cuero
    m=cuero((.0085,.0076,.0074),.34); a1=[(x,y) for x,y in((-.09,.0009),(.09,.0009),(.09,.055),(-.09,.055))]; den=lambda A,B,k:[tuple(np.array(A)+(np.array(B)-np.array(A))*i/k) for i in range(k)]
    def borde(s_): return den((-.10,.0010*s_),(.24,.0010*s_),150)+den((.24,.0010*s_),(.24,.08*s_),20)+den((.24,.08*s_),(-.10,.08*s_),80)+den((-.10,.08*s_),(-.10,.0010*s_),20)
    for k_ in(1,-1):
        o=pieza(borde(k_),m,.0016,.0011,.0022,semilla=3+k_,riza=.0012); V=[(77.85,0),(91.98,0),(92.5,.0012*k_),(93.98,.0024*k_),(95.3,.0040*k_)]; e.mueve(o,loc=[(t,tuple(Q+Vector((0,d,0)))) for t,d in V])
    mes=caja((.9,.4,.02),tuple(Q-Vector((0,0,.0108))),mat('Fondo',(.006,.004,.003),.9),0)
    mh=mat_hebra((.90,.58,.22),.35,.0022,.02); NP=17; xs=[-.036+.0045*i for i in range(NP)]; tt=[91.98+(93.10-91.98)*(i/(NP-2))**1.15 for i in range(NP-1)]+[93.98]
    def punt(x):
        cv=bpy.data.curves.new('Punt','CURVE'); cv.dimensions='3D'; cv.bevel_depth=.00042; cv.bevel_resolution=4; cv.materials.append(mh); sp=cv.splines.new('POLY'); W=[(-.0017,-.0010),(-.0016,.0011),(-.0010,.0021),(0,.0024),(.0010,.0021),(.0016,.0011),(.0017,-.0010)]; W=[(np.interp(u,range(7),[w[0] for w in W]),np.interp(u,range(7),[w[1] for w in W])) for u in np.linspace(0,6,25)]; sp.points.add(24); [setattr(q,'co',(.0008*(j/24-.5),w[0]*1.6,w[1]+.0011,1)) for j,(q,w) in enumerate(zip(sp.points,W))]; o=bpy.data.objects.new('Punt',cv); s.collection.objects.link(o); return o
    ho=mat('Hoyo',(.002,.002,.002),1)
    for x,t in zip(xs,tt):
        o=punt(x); p=Q+Vector((x,0,0)); u=.34 if t==93.98 else .10; an=[] if t!=93.98 else [(93.52,tuple(p),'s'),(93.80,tuple(p+Vector((.0002,0,.0007))),'s')]
        e.mueve(o,loc=[(77.85,tuple(p))]+an+[(t-.02,tuple(p+(Vector((.0002,0,.0007)) if an else Vector()))),(t+u*.4,tuple(p+Vector((-.002,.0,.0025))),'f'),(t+u,tuple(p+Vector((-.050,.004,.012))),'i')],rot=[(77.85,(0,0,0)),(t,(0,0,0)),(t+u,(20,-30,70),'e')]); visible(o,[(1,F(t+u+.02))])
        for k_ in(1,-1): h_=torno([(0,.0),(.0006,.0),(.0007,-.0003)],ho,14,'Hoyo'); h_.location=Q+Vector((x,k_*.0028,.00235))
    def cab(f): x=float(np.interp(f,[F(t) for t in tt],xs)); return tuple(Q+Vector((x-.0010,.0004,.0036))) if f<F(94.02) else tuple(Q+Vector((.035-(f-F(94.02))*.011,.002,.004+(f-F(94.02))*.0012)))
    li=e.soga(cab,lambda f:tuple(Q+Vector((-.16-max(0,f-F(94.02))*.011,.016,.034))),lambda f:(Vector(cab(f))-Q-Vector((-.16-max(0,f-F(94.02))*.011,.016,.034))).length*1.012,k=22,radio=.00042,piso=-1,nombre='Suelto')
    ke=luz('AREA',tuple(Q+Vector((-.16,.20,.11))),0,tuple(Q),.07,(.62,.76,1)); k2=luz('AREA',tuple(Q+Vector((.20,-.02,.05))),0,tuple(Q),.05,(1,.62,.28))
    for L_,w in((ke,5.5),(k2,1.1)): L_.visible_camera=False; e.valor(L_.data,'energy',[(77.85,0),(90.5,0),(90.52,w,'h'),(94.2,w),(95.3,w*.55)])
    pd=polvo(500,tuple(Q+Vector((.01,0,.016))),(.12,.06,.03),.00010,(.004,.002,.010),color=(1,.62,.25),fuerza=9); visible(pd,[(F(93.98),n)]); visible(e.nada,[(F(82.95),F(86.62)-1)]); visible(heb,[(F(82.95),F(86.62)-1)])
    e.camara([(77.85,dict(con=[(hk[0],hk[1],0)],l=(-.10,-.62,.14),m=(-.16,.0,.13),l2=(-.12,-.52,.14),lente=33,f=3.0,foco=(-.20,-.02,.14))),
     (79.86,dict(con=[(hk[0],hk[1],0),(.44,-.06,.05)],abre=1.6,l=(.10,-.66,.12),m=(-.02,.0,.14),l2=(.06,-.60,.13),lente=33,f=3.2,foco=(-.24,-.03,.15))),
     (82.95,dict(ve=(),l=tuple(G0+Vector((.035,-.135,.030))),m=tuple(G0+Vector((.004,0,.010))),l2=tuple(G0+Vector((-.060,-.108,.036))),m2=tuple(G0+Vector((.0,0,.006))),lente=38,f=5.0,foco=tuple(G0+Vector((0,-.045,.01))))),
     (86.62,dict(ve=(),l=(-.045,-.24,.64),m=(-.045,-.005,0),l2=(-.045,-.20,.58),lente=34,f=4.5,foco=(-.07,0,0))),
     (88.98,dict(ve=(),l=(-.16,-.46,.26),m=(-.16,.10,.0),l2=(-.16,-.36,.22),lente=33,f=4.0,foco=(-.15,.08,0))),
     (90.52,dict(ve=(),l=tuple(Q+Vector((-.052,-.040,.024))),m=tuple(Q+Vector((-.014,.0,.001))),l2=tuple(Q+Vector((.004,-.046,.024))),m2=tuple(Q+Vector((.034,.0,.002))),lente=36,f=11,foco=tuple(Q+Vector((-.022,0,.002))),foco2=tuple(Q+Vector((.036,0,.002)))))])

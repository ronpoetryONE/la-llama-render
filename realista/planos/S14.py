from cosas import *
AJUSTES=dict(muestras=24)
SONIDOS=[(133.28,'papel',.5),(134.16,'puntada',.6,'A4'),(135.56,'madera',.35),(137.30,'orden',.6,'D3'),(138.44,'paso_arriba',.5),(138.82,'paso_arriba',.45),(140.44,'puntada',.5,'F#4'),(141.78,'hilo_corre',.5)]
def construir(s,n):
    """El patron a contraluz: su sombra encaja en el dibujo, y en la esquina hay una firma. Los carretes vuelven a la fila; alguien cruza la luz de la puerta. La aguja firma algo dentro de su puno."""
    e=Escena(s,n); taller(e,relleno=.55,sombras=[(138.38,139.75,1)]); F=e.f
    # papel colgado de un hilo, con dos pinzas de laton
    D=Vector((-.10,-.12,.215)); pa=patron(tuple(D),(90,0,0),w=.40,h=.36,entero=True,trasluz=.72); T1=(1,F(135.50)-1); br=bronce(.25,(.72,.50,.20)); X=[pa]
    for x in(-.15,.15): q=caja((.009,.010,.026),tuple(D+Vector((x,0,.183))),br,.002); X.append(q)
    X.append(hilo(e,[(D.x-1.0,D.y,D.z+.225),(D.x-.15,D.y,D.z+.190),(D.x+.15,D.y,D.z+.190),(D.x+1.0,D.y,D.z+.225)],.0008,(.86,.55,.20),.12))
    fx,fy=pa['fx'],pa['fy']; nu=nudo(e,tuple(D+Vector((fx,-.0022,fy))),.0060,(90,0,0),1.0); X.append(nu); [visible(o,[T1]) for o in X]
    for f in range(1,n+1): v=1.6*math.sin(f*.09)*math.exp(-f/40)+.35*math.sin(f*.05); pa.rotation_euler.x=math.radians(90+v); pa.keyframe_insert('rotation_euler',frame=f)
    co=luz('SPOT',(-.13,.95,.215),0,(-.13,-.12,.215),.010,(1,.66,.34),angulo=math.radians(40),mezcla=.5); e.valor(co.data,'energy',[(132.9,105),(133.26,105),(133.34,150,'e'),(135.48,135),(135.50,0,'h')]); lf=luz('POINT',tuple(D+Vector((fx-.03,-.05,fy+.02))),0,tam=.01,color=(1,.62,.28)); lf.visible_camera=False; e.valor(lf.data,'energy',[(132.9,0),(134.12,0),(134.18,.10,'e'),(135.48,.05),(135.50,0,'h')])
    # los carretes: caidos; con «orden», de pie y en fila
    cols=[(.55,.10,.07),(.75,.52,.18),(.10,.20,.32),(.70,.64,.52),(.16,.28,.20),(.48,.22,.10),(.62,.36,.30)]; r=random.Random(9)
    for i in range(9):
        c=carrete((0,0,0),.062,cols[i%7]); x=-.40+.085*i; y=.10; t=137.05+.032*i; a=r.uniform(-180,180); ra=.062*.36; p0=(x+r.uniform(-.05,.05),y+r.uniform(-.14,.05),ra); e.mueve(c,loc=[(132.9,p0),(135.50,p0),(t-.12,p0),(t+.06,(x,y,.045),'f'),(t+.20,(x,y,0),'i')],rot=[(132.9,(90,0,a)),(t-.12,(90,0,a)),(t+.12,(0,0,a+90),'f')]); visible(c,[(F(135.50),n)])
    g=e.guante(loc=(-.13,.28,.10),semilla=31); g.K['x'][0]=(1,-.20,'s'); g.K['y'][0]=(1,.02,'s'); g.K['dedos'][0]=(1,4.,'s')
    g.K['gira']=[(1,8.,'s')]
    # detras del papel: su sombra crece y encaja (133,28)
    g.a(133.28,'plana',x=-.141,y=-.055,z=.110,gira=0,dobla=0,rueda=0,dedos=0,abre=0,pulgar=0,vida=.05,brillo=1.3,ant=8,dur=0); g.p(134.18,'susto',y=.02,z=.12,ant=1,dur=2); g.a(135.2,'relajada',vida=1)
    # delante de la fila
    g.a(135.48,x=.30,y=-.10,z=.03,gira=150,dur=0,ant=2); g.a(135.9,'relajada',rueda=-10); g.p(135.58,'senala',gira=128,dobla=12,ant=3); g.a(136.6,'relajada',gira=140,dobla=20); g.p(137.32,'susto',z=.07,x=.33,ant=1); g.a(137.75,'abierta',z=.03,rueda=10,brillo=1.5); g.a(138.2,'relajada',gira=172,rueda=-6,dobla=10)
    g.a(138.8,rueda=8); g.a(139.3,'puno',dedos=30,rueda=-6); g.a(140.1,'relajada',rueda=0,dobla=4,z=.075)
    g.p(140.46,'susto',z=.10,dobla=-8,ant=1,dur=3); g.a(140.9,'relajada',z=.085,rueda=6); g.a(141.5,rueda=-4); g.p(141.80,'abierta',z=.125,dobla=-14,ant=2); g.a(141.98,'relajada',z=.09)
    g.hornea(); es=estela(e,g)
    # la aguja: entra en el puno, no vemos que cose, y se va llevandose el hilo
    ag=aguja(.10,.0015,mat('AceroCal',(.95,.86,.72),.27,1,emision=(1,.62,.28),fuerza=.10)); ag.rotation_mode='QUATERNION'; A_=[]; zz=lambda t,cl:e.curva(cl,t)
    for f in range(1,n+1):
        b=Vector(g.boca[f-1]); M=g.mat[f]['base']; d=(M.to_3x3()@Vector((0,1,0))).normalized(); q0=Vector((0,0,1)).rotation_difference(-d)   # punta hacia adentro
        u=e.curva([(132.9,.30),(140.0,.30),(140.30,.10,'s'),(140.46,-.045,'i'),(141.0,-.035),(141.45,-.05),(141.70,.0,'s'),(141.98,.55,'e')],f); la=e.curva([(132.9,.10),(140.3,.03),(140.46,0),(141.7,0),(141.98,.12,'e')],f)
        p=b-d*u+Vector((la,-.02*abs(la)*5,0))+(Vector((.004*math.sin(f*1.1),0,.003*math.cos(f*1.3))) if -.06<u<-.01 else Vector()); ag.location=p; ag.rotation_quaternion=q0; ag.keyframe_insert('location',frame=f); ag.keyframe_insert('rotation_quaternion',frame=f); A_.append(tuple(p-d*.088*1.0))
    e._lin(ag); visible(ag,[(F(139.9),n)]); hh=e.soga(lambda f:A_[f-1],lambda f:(.45,.62,.30) if f<F(141.75) else (.45,.9,.6),lambda f:.95,k=30,radio=.0006,nombre='HiloAguja'); visible(hh,[(F(139.9),n)])
    ca=e.soga(lambda f:tuple(Vector(g.puno(f))),None,.10,k=14,radio=.0006,nombre='Cabo'); visible(ca,[(F(141.72),n)])
    e.valor(e.luz_puerta.data,'energy',[(132.9,60),(138.36,60),(138.5,95,'e'),(142,80)])
    e.camara([(132.9,dict(ve=(),l=tuple(D+Vector((.05,-.92,.0))),m=tuple(D+Vector((-.005,0,.0))),l2=tuple(D+Vector((.03,-.80,.0))),lente=36,f=5,foco=tuple(D))),
     (134.06,dict(ve=(),l=tuple(D+Vector((fx-.055,-.165,fy+.020))),m=tuple(D+Vector((fx-.022,0,fy+.012))),l2=tuple(D+Vector((fx-.035,-.115,fy+.012))),m2=tuple(D+Vector((fx-.012,0,fy+.006))),lente=50,f=5,foco=tuple(D+Vector((fx,0,fy))))),
     (135.50,dict(con=[(-.42,.10,.0),(-.42,.10,.07)],abre=1.6,l=(.10,-.66,.17),m=(.0,.06,.07),l2=(.06,-.58,.15),lente=32,f=4.0,foco=(.0,.08,.03))),
     (138.30,dict(ve=(),l=(.50,-.86,.10),m=(.47,3.9,.86),l2=(.49,-.80,.10),lente=46,f=2.2,foco=(.32,-.10,.12),foco2=(.45,4.0,1.04),cambio=138.42)),
     (140.16,dict(ve=(),l=(.22,-.42,.012),m=(.330,-.10,.040),l2=(.235,-.38,.014),m2=(.330,-.10,.060),lente=40,f=4.0,foco=(.33,-.12,.04)))])

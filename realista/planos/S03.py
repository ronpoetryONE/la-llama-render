from cosas import *
AJUSTES=dict(muestras=22)
SONIDOS=[(20.98,'cuero',.35),(22.06,'metal_toma',.5),(23.05,'cristal',.3),(24.30,'pizz',.5,'A4'),(25.44,'pizz',.45,'D4'),(25.84,'pizz',.45,'F#4'),(26.28,'pizz',.55,'A4'),(28.28,'tiron_madera',.5),(28.50,'manzana_cae',.7),(29.74,'golpe_sordo',.6),(30.34,'cruje_piel',.6),(31.40,'toque',.4),(31.55,'rueda_fruta',.4),(32.46,'manzana_parte',.9)]
Z0=-.78
def construir(s,n):
    """Tres pruebas para una manzana: que no dependa de nada, que no cambie, que no se parta. No pasa ninguna."""
    e=Escena(s,n); taller(e,relleno=.7); rnd=random.Random(2)
    pts=[(rnd.gauss(.05,.42),rnd.gauss(-.02,.20),0) for _ in range(300)]; ax,ay=.02,.02; H=.075
    regados(moldes_boton(),[p for p in pts if abs(p[0])<1.05 and abs(p[1])<.5 and (p[0]-ax)**2+(p[1]-ay)**2>.0045])
    cc=[(.55,.10,.07),(.75,.52,.18),(.10,.20,.32),(.70,.64,.52),(.16,.28,.20)]
    for i,(x,y,r,z) in enumerate(((-.40,.16,20,0),(-.31,.20,70,0),(.30,.21,100,0),(.42,.10,15,0),(-.52,-.05,140,0),(.55,.24,60,0),(.23,.30,0,1))): c=carrete((x,y,0 if z else .023),.062,cc[i%5],rot=(0,0 if z else 90,r))
    ca=carrete((ax,ay,0),H,(.55,.10,.07)); ca.rotation_mode='XYZ'
    mz=manzana(e,golpe=[(1,0),(e(29.70),0),(e(29.86),.75),(e(30.4),1),(n+1,1)],arruga=[(1,0),(e(30.28),0),(e(30.55),.75),(e(31.2),1),(n+1,1)])
    # le quitan el apoyo, cae a plomo, rebota y se balancea; despues rueda hasta el borde
    bx=(ax+.02,ay-.35)
    e.mueve(ca,loc=[(20.7,(ax,ay,0)),(28.24,(ax,ay,0)),(28.36,(ax-.16,ay-.02,.004),'e'),(28.60,(ax-.24,ay-.03,.05),'f')],rot=[(20.7,(0,0,0)),(28.24,(0,0,0)),(28.60,(0,-50,40),'f')]); visible(ca,[(1,e(29.4))])
    e.mueve(mz,loc=[(20.7,(ax,ay,H)),(28.30,(ax,ay,H)),(28.43,(ax+.004,ay,0),'e'),(28.54,(ax+.010,ay-.003,.017),'f'),(28.65,(ax+.014,ay-.004,0),'e'),(28.70,(ax+.016,ay-.005,.004),'f'),(28.76,(ax+.018,ay-.006,0),'e'),(31.38,(ax+.018,ay-.006,0)),(32.02,(ax+.05,-.595,.0),'l'),(32.16,(ax+.06,-.68,-.10),'e')],
        rot=[(20.7,(0,0,0)),(28.30,(0,0,0)),(28.43,(0,5,2)),(28.65,(6,-9,8)),(28.95,(-3,8,12)),(29.2,(0,0,12)),(29.52,(0,0,12)),(30.1,(0,0,14)),(31.38,(0,0,18))])
    # al rodar gira alrededor de su centro
    mz.rotation_mode='QUATERNION'; R=.043; q0=Euler((0,0,math.radians(18))).to_quaternion(); P0=Vector((ax+.018,ay-.006,0)); Q=Quaternion((1,0,0),0); prev=P0.copy()
    for f in range(1,n+1):
        if f<e.f(31.38): E_=Euler([math.radians(v) for v in e.curva([(20.7,(0,0,0)),(28.30,(0,0,0)),(28.43,(0,5,2)),(28.65,(6,-9,8)),(28.95,(-3,8,12)),(29.2,(0,0,12)),(29.52,(0,0,12)),(30.1,(0,0,14)),(31.38,(0,0,18))],f)]).to_quaternion(); mz.rotation_quaternion=E_
        else:
            u=(f-e.f(31.38))/24; d=min(1.2,.72*u+.25*u*u); c=P0+Vector((.10*d,-d,R)); 
            if c.y<-.575: t=u-.70; c.z=R-4.9*max(0,t)**2
            Q=Quaternion((1,.08,0),d/R)@q0; mz.rotation_quaternion=Q; mz.location=c+Q@Vector((0,0,-R)); mz.keyframe_insert('location',frame=f)
        mz.keyframe_insert('rotation_quaternion',frame=f)
    e._lin(mz); visible(mz,[(1,e(32.44))])
    # el piso: cae y se abre en dos con la palabra
    pf=Vector((.10,-.86,Z0)); m1,m2=manzana(e,golpe=[(1,1),(2,1)],arruga=None,partida=True)
    for sg,h in((1,m1),(-1,m2)):
        h.rotation_mode='QUATERNION'
        for f in range(1,n+1):
            t=(f-e.f(32.46))/24
            if t<0: q=Quaternion((1,0,0),2.2*(t*3)-.3); c=pf+Vector((0,0,.043+4.4*(-t)+0)); 
            else:
                u=1-math.exp(-t*5.2); ab=sg*u*1.42; z=.043*(1-u*.38)+.055*max(0,math.sin(min(math.pi,t*10)))*math.exp(-t*2); q=Quaternion((0,0,1),sg*.55*u+.15)@Quaternion((0,1,0),-ab-sg*.10*math.exp(-t*3)*math.sin(t*22))@Quaternion((1,0,0),-.3*(1-u)); c=pf+Vector((sg*(.004+.058*u),-.02*u*(1 if sg>0 else -.6),z))
            h.location=c+q@Vector((0,0,-.043)); h.rotation_quaternion=q; h.keyframe_insert('location',frame=f); h.keyframe_insert('rotation_quaternion',frame=f)
        e._lin(h); visible(h,[(e(32.24),n)])
    polvareda(e,e.f(32.46),tuple(pf),n=70,fuerza=.4,semilla=3); gotas=[]
    g=e.guante(loc=(-.26,.02,.03),semilla=6)
    g.p(20.72,'triste',gira=186,dobla=26,ant=1); g.p(20.98,'uno',dobla=-4,z=.09,gira=176,rueda=-6); g.a(21.45,rueda=5,z=.08)                 # tengo una idea
    g.p(22.06,'puno',gira=20,x=-.30,y=-.09,z=-.045,vuelca=-62,dobla=0,rueda=0,dedos=62,brillo=1.2,ant=9); g.a(22.62,gira=4,x=-.34,z=.02,vuelca=-72,rueda=-10,dur=2)   # toma la lupa
    g.a(23.04,x=-.30,rueda=6,dur=2); g.a(23.52,x=-.36,rueda=-8,gira=-6); g.p(24.30,x=-.150,y=-.095,rueda=0,z=.010,gira=0,vuelca=-74,ant=10)  # recorre el mundo y se detiene
    g.a(25.0,x=-.156,rueda=-4); g.p(25.44,'uno',vuelca=0,brillo=1.0,x=-.17,y=-.03,z=.07,gira=184,rueda=-5,dobla=0); g.p(25.84,'dos',rueda=4,z=.08); g.p(26.28,'tres',rueda=-4,z=.095,dobla=-5); g.a(27.1,rueda=5,z=.085); g.a(27.7,'relajada',gira=200,dobla=12)
    g.a(28.12,'pinza',gira=250,x=-.085,y=.01,z=-.035,dobla=62,rueda=0,ant=8,dur=0); g.p(28.32,x=-.26,z=.0,y=-.02,ant=2,dur=2); g.p(28.62,'relajada',x=-.30,z=.05,gira=214,dobla=14,ant=3)
    g.a(29.3,'pecho',gira=220,x=-.25,z=.05); g.p(29.76,'susto',x=-.27,gira=216,vuelca=8,dobla=-6); g.p(30.36,'relajada',dobla=24,vuelca=0,x=-.23); g.a(30.9,dobla=30)
    g.a(31.22,'puno',gira=120,x=-.02,y=.17,z=.0,dobla=46,indice=-20,ant=7,dur=0); g.p(31.40,indice=-84,ant=2,dur=1); g.a(31.9,'abierta',dobla=20,y=.12); g.a(32.2,'susto',y=-.30,x=.02,z=.05,gira=190,dobla=40,dur=0)
    g.p(32.50,'susto',x=.06,y=-.60,z=-.02,gira=190,dobla=96,vuelca=-6,ant=3); g.a(33.1,'relajada',dobla=104,z=-.05); g.a(33.6,'triste',dobla=112)
    g.hornea(); estela(e,g)
    lu=suelta(modelo('magnifying_glass_01','2k')); lu.scale=(.78,)*3   # aro arriba (z), mango abajo
    e.mueve(lu,loc=[(20.7,(-.30,-.14,.012))],rot=[(20.7,(90,0,-80))]); e.sujeta(lu,g,'palma',22.06,25.36,off=(.004,.128,-.021),rot=(0,90,0)); visible(lu,[(1,e(25.36))])
    e.valor(g.luces[0],'hide_render',[(20.7,False)]) if 0 else None
    lp=luz('AREA',(.35,-1.35,-.25),2.2,(.10,-.86,Z0),.25,(1,.74,.46)); lp.visible_camera=False; e.valor(lp.data,'energy',[(20.7,0),(32.1,0),(32.2,3.2,'h')])
    c3=dict(l=(.115,-.30,.105),m=(ax-.005,ay,.055),l2=(.09,-.275,.10),lente=36,f=3.6,foco=(ax,ay-.03,.05))
    e.camara([(20.7,dict(l=(-.05,-.66,.13),m=(-.14,.02,.095),l2=(-.09,-.58,.13),lente=30,f=3.2,foco=(-.24,.0,.12))),
     (22.70,dict(con=[(ax+.03,ay-.05,.13),(ax,ay,.04)],abre=1.5,l=(-.04,-.58,.16),m=(-.13,.0,.11),l2=(.0,-.52,.15),m2=(-.03,.0,.105),lente=33,f=3.2,foco=(-.2,-.05,.12),foco2=(ax,ay-.03,.11),cambio=24.25)),
     (25.40,dict(l=(-.10,-.50,.14),m=(-.12,.0,.135),l2=(-.095,-.46,.14),lente=34,f=3.2,foco=(-.17,-.03,.17))),
     (27.90,dict(con=[(ax,ay,.0),(ax,ay,H+.09)],abre=1.5,l=(.13,-.34,.075),m=(ax-.045,ay,.060),l2=(.12,-.32,.075),lente=30,f=3.6,foco=(ax,ay-.03,.05),golpes=[(28.44,.004)])),
     (29.40,dict(ve=(),l=(.075,-.205,.070),m=(ax+.012,ay,.040),l2=(.055,-.180,.062),lente=42,f=5.0,foco=(ax+.018,ay-.045,.045))),
     (31.10,dict(ve=(),l=(.33,-.70,.055),m=(ax+.02,-.10,.045),l2=(.30,-.76,.04),m2=(ax+.05,-.35,.02),lente=30,f=3.2,foco=(ax,ay,.05),foco2=(.06,-.5,.03))),
     (32.20,dict(ve=(),l=(.17,-1.22,Z0+.10),m=(.10,-.86,Z0+.055),l2=(.15,-1.15,Z0+.13),m2=(.10,-.83,Z0+.085),lente=33,f=4.0,foco=(.10,-.88,Z0+.04),golpes=[(32.46,.008)]))])

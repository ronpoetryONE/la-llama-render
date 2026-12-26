from escena import *
AJUSTES=dict(muestras=22)
SONIDOS=[(44.40,'cuero',.20),(44.72,'cuerda_grave',.5,'D2'),(45.80,'pizz',.5,'A3'),(45.88,'pizz',.5,'B3'),(45.96,'pizz',.5,'D4'),(47.24,'aire_entra',.4),(47.82,'soplo',.55),(47.95,'cae_cuero',.6),(48.52,'gota',.6,'A4'),(49.56,'cuero',.25),(49.84,'pizz',.45,'F#4'),(50.08,'pizz',.5,'A4'),(51.33,'vela',.45),(51.84,'madera',.45),(52.38,'cruje',.6)]
def construir(s,n):
    e=Escena(s,n); taller(e,relleno=.6)
    vela(e,(-.43,-.27,0),.125,energia=26,baja=[(1,.125),(e(51.33),.125),(e(51.33)+3,.058)])
    g=e.guante(vejez=[(1,0),(e(52.34),0),(e(52.95),1),(n+1,1)],aceite=[(1,0),(e(48.52),0),(e(49.35),1),(n+1,1)],loc=(-.34,.06,.05)); g.parche()
    g.p(44.27,'relajada',gira=150)
    g.p(44.42,'susto',gira=60,vuelca=14,y=.0,z=.07,ladea=-8)            # ve su sombra enorme
    g.p(44.72,'pecho',gira=182,vuelca=-4,dobla=6,y=-.03,z=.05,ladea=0)   # yo?
    g.p(45.00,'abierta',dobla=-6,vuelca=0,z=.075,gira=176); g.p(45.80,'tres',dobla=-4,rueda=-10,z=.085)
    g.a(46.35,dobla=5,rueda=-3,z=.07); g.a(46.9,dobla=9,yema=8,z=.055)
    g.p(47.22,'abierta',hincha=.75,dobla=-16,z=.10,brillo=1.5,rueda=0,yema=0); g.p(47.56,hincha=1.15,dobla=-20,pulgar=-10)
    g.p(47.82,'triste',ant=2,dur=3,modo='e',vacio=1,hincha=0,brillo=.10,vuelca=82,z=-.088,dobla=0,gira=200,pulgar=10,dedos=6,vida=0,aplasta=0)
    g.p(48.98,vacio=.45,brillo=.5,vida=.6,dur=5); g.p(49.54,'relajada',vacio=0,brillo=1.15,vuelca=0,z=.05,dobla=8,gira=178,vida=1,ant=9,dur=5)
    g.p(49.80,'pecho',dobla=14,pulgar=70); g.p(50.08,pulgar=96,saluda=8,ant=4); g.a(50.45,pulgar=88,saluda=-6,dur=4,ant=5); g.a(50.85,pulgar=97,saluda=8,dur=5,ant=8)
    g.p(51.33,'susto',gira=120,vuelca=8,dobla=-6,z=.08,pulgar=-5); g.p(51.84,'relajada',gira=196,dobla=4,z=.07)
    g.p(52.36,'triste',dobla=34,z=.022,vuelca=-4,brillo=.42,dedos=36,yema=14,ant=3,dur=14,modo='s')
    g.hornea(); g.mat
    gota(e,48.52,g.punto(e(48.5),'palma',(0,.10,-.004)))
    # pasa un dia: el sol cruza la ventana y barre la mesa
    d=luz('SPOT',(-1.6,3.2,2.3),0,(-.3,0,.1),.03,(1,.80,.52),angulo=math.radians(40),mezcla=.3)
    for f in range(1,n+1):
        t=(f-e(51.60))/(e(52.22)-e(51.60)); v=max(0,min(1,t)); d.data.energy=5200*math.sin(math.pi*v)**.7 if 0<t<1 else 0; d.location=(-2.9+3.3*v,3.2,1.5+1.5*math.sin(math.pi*v)); d.rotation_euler=(Vector((-.35,.02,.08))-Vector(d.location)).to_track_quat('-Z','Y').to_euler(); d.data.keyframe_insert('energy',frame=f); d.keyframe_insert('location',frame=f); d.keyframe_insert('rotation_euler',frame=f)
    polvo(160,(-.3,.0,.25),(.8,.6,.4),.0007,(.01,.006,.006))
    P=g.punto(e(50.1),'palma',(.004,.116,-.016))
    e.camara([(44.25,dict(l=(.10,-.92,.12),m=(-.30,.2,.235),l2=(.08,-.86,.12),lente=27,foco=(-.34,.03,.17))),
     (47.02,dict(l=(-.22,-.62,.15),m=(-.33,.05,.215),l2=(-.23,-.58,.15),lente=29,foco=(-.34,.02,.16),golpes=[(47.95,.004)])),
     (48.36,dict(l=(-.20,-.34,.115),m=(-.335,.035,.045),l2=(-.21,-.33,.12),lente=42,foco=(-.34,.0,.01),f=3.5)),
     (49.62,dict(l=(P.x+.05,P.y-.20,P.z+.02),m=(P.x+.006,P.y,P.z+.004),l2=(P.x+.035,P.y-.185,P.z+.012),lente=48,f=4,foco=tuple(P))),
     (51.26,dict(l=(.06,-.68,.12),m=(-.27,.05,.165),l2=(.04,-.62,.12),lente=30,foco=(-.34,.02,.16)))])

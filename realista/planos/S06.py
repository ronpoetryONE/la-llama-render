from escena import *
AJUSTES=dict(muestras=22)
SONIDOS=[(44.40,'cuero',.20),(44.72,'cuerda_grave',.5,'D2'),(45.80,'pizz',.5,'A3'),(45.88,'pizz',.5,'B3'),(45.96,'pizz',.5,'D4'),(47.24,'aire_entra',.4),(47.82,'soplo',.55),(48.02,'cae_cuero',.6),(48.52,'gota',.6,'A4'),(49.56,'cuero',.25),(49.84,'pizz',.45,'F#4'),(50.08,'pizz',.5,'A4'),(51.33,'vela',.45),(51.84,'madera',.45),(52.38,'cruje',.6)]
def construir(s,n):
    e=Escena(s,n); taller(e,relleno=.6)
    vela(e,(-.47,-.24,0),.125,energia=11,baja=[(1,.125),(e(51.33),.125),(e(51.33)+3,.058)])
    g=e.guante(vejez=[(1,0),(e(52.34),0),(e(52.95),1),(n+1,1)],aceite=[(1,0),(e(48.52),0),(e(49.35),1),(n+1,1)],loc=(-.34,.06,.05),mesa=0,semilla=4); g.parche()
    g.p(44.27,'relajada',gira=150,ant=1)
    g.p(44.42,'susto',gira=60,vuelca=16,y=-.02,z=.075,ladea=-10)                  # descubre su sombra enorme
    g.p(44.72,'pecho',gira=182,vuelca=-4,dobla=8,y=-.05,z=.05,ladea=0)            # yo?
    g.p(45.02,'abierta',dobla=-8,vuelca=0,z=.085,gira=172); g.p(45.80,'tres',dobla=-4,rueda=-12,z=.095,gira=182)
    g.a(46.35,dobla=6,rueda=-3,z=.075); g.a(46.9,dobla=11,yema=10,z=.055)
    g.p(47.22,'abierta',hincha=.6,dobla=-18,z=.11,brillo=1.5,rueda=0,yema=0); g.p(47.56,hincha=1.0,dobla=-23,pulgar=-10,rueda=8)
    g.p(47.82,'triste',ant=2,dur=1,modo='l',vacio=1,hincha=0,brillo=.10,vida=0)    # se queda sin aire y cae de verdad
    g.p(47.98,ant=1,dur=2,modo='l',gira=206,vuelca=84,z=-.088,dobla=0,dedos=6,abre=6,pulgar=2,rueda=0)
    g.p(49.00,vacio=.55,brillo=.5,vida=.4,dur=5); g.p(49.54,'relajada',vacio=0,brillo=1.15,vuelca=0,z=.05,dobla=10,gira=180,vida=1,ant=8,dur=4)
    g.p(49.80,'pecho',dobla=14,pulgar=66); g.p(50.08,pulgar=94,saluda=10,ant=4); g.a(50.45,pulgar=84,saluda=-8,dur=4,ant=5); g.a(50.85,pulgar=95,saluda=10,dur=5,ant=8)
    g.p(51.33,'susto',gira=120,vuelca=10,dobla=-8,z=.09,pulgar=-5); g.p(51.84,'relajada',gira=200,dobla=4,z=.07)
    g.p(52.36,'triste',dobla=40,z=.030,vuelca=-6,brillo=.42,dedos=38,yema=16,rueda=-10,ant=3,dur=14,modo='s')
    g.hornea(); estela(e,g,extra=[(47.84,46,1),(49.5,26,1)])
    P0=g.piel(e(48.5),(0,.10,-.012)); gota(e,48.52,tuple(P0+Vector((0,0,.002))))
    d=luz('SPOT',(-1.6,3.2,2.3),0,(-.3,0,.1),.03,(1,.80,.52),angulo=math.radians(40),mezcla=.3)   # pasa un dia: el sol cruza la ventana y barre la mesa
    for f in range(1,n+1):
        t=(f-e(51.60))/(e(52.22)-e(51.60)); v=max(0,min(1,t)); d.data.energy=5200*math.sin(math.pi*v)**.7 if 0<t<1 else 0; d.location=(-2.9+3.3*v,3.2,1.5+1.5*math.sin(math.pi*v)); d.rotation_euler=(Vector((-.35,.02,.08))-Vector(d.location)).to_track_quat('-Z','Y').to_euler(); d.data.keyframe_insert('energy',frame=f); d.keyframe_insert('location',frame=f); d.keyframe_insert('rotation_euler',frame=f)
    polvo(120,(-.3,.0,.25),(.8,.6,.4),.0006,(.01,.006,.006)); P=g.piel(e(50.2),(.001,.104,-.014)); c=lambda t:Vector((g.valor('x',e(t)),g.valor('y',e(t)),g.valor('z',e(t))+.10))
    e.camara([(44.25,dict(l=(-.10,-.74,.12),m=(-.32,.2,.215),l2=(-.14,-.66,.12),lente=31,foco=(-.34,.0,.17))),
     (47.02,dict(l=(-.24,-.60,.15),m=(-.335,.03,.195),l2=(-.25,-.56,.15),lente=33,foco=(-.34,.0,.18),golpes=[(48.02,.004)])),
     (48.36,dict(l=(P0.x+.13,P0.y-.33,.13),m=tuple(P0+Vector((0,.01,.012))),l2=(P0.x+.12,P0.y-.31,.14),lente=40,foco=tuple(P0),f=4)),
     (49.62,dict(l=(P.x+.06,P.y-.22,P.z+.02),m=(P.x+.004,P.y,P.z+.004),l2=(P.x+.045,P.y-.20,P.z+.012),lente=50,f=4.5,foco=tuple(P))),
     (51.26,dict(l=(-.10,-.62,.12),m=(-.335,.05,.165),l2=(-.13,-.55,.12),lente=33,foco=(-.34,.02,.16)))])

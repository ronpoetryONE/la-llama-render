from costurero import *
AJUSTES=dict(muestras=26)
SONIDOS=[(177.64,'madera_mesa',.45),(179.12,'golpe_madera',.35),(180.20,'madera_cruje',.4),(180.86,'madera',.25),(183.16,'madera_cruje',.45),(187.90,'madera_cruje',.4),(188.30,'madera_cruje',.35),(189.86,'argolla',.45),(191.68,'cerrojo',.4),(193.62,'costurero_abre',.7),(194.94,'madera_mesa',.35)]
def construir(s,n):
    """El costurero: quiere abrir la ultima tapa y no cede. Ella le muestra la primera asa. Tira, y todo se despliega a la vez, cada cosa en su sitio."""
    e=Escena(s,n); taller(e,relleno=.62); F=e.f; C=Vector((0,.02,0))
    ab=[(177.35,0),(191.60,0),(191.70,.055,'e'),(193.50,.060),(193.58,.045),(193.90,1.03,'f'),(194.06,.985),(194.2,1.0),(195.3,1.0)]
    ta=[(177.35,0),(180.14,0),(180.22,3.4,'e'),(180.62,3.0),(180.70,0,'e'),(183.10,0),(183.18,2.6,'e'),(183.42,2.4),(183.48,0,'e'),(187.80,0),(187.88,3.2,'e'),(188.10,.8),(188.28,3.6,'e'),(188.46,3.2),(188.54,0,'e'),(193.66,0),(193.98,112,'f'),(194.12,104),(194.3,107),(195.3,107)]
    P,B,asa=costurero(e,tuple(C),ab,ta); base=P.location.copy()
    for f in range(1,n+1):   # el mueble entero se queja con cada tiron
        t=(f-1)/24+e.ini; q=sum(am*math.exp(-(t-t0)*9)*math.sin((t-t0)*38) for t0,am in((180.20,1.),(180.70,.8),(183.16,.9),(183.48,1.),(187.88,1.1),(188.28,1.2),(188.54,1.0),(193.62,1.3)) if t>=t0); P.rotation_euler=(0,math.radians(.55*q),0); P.location=base+Vector((0,0,.0008*abs(q))); P.keyframe_insert('rotation_euler',frame=f); P.keyframe_insert('location',frame=f)
    e._lin(P)
    g=e.guante(loc=(-.27,.02,.02),semilla=71); a=amiga(e,loc=(.27,.03,.02),semilla=72); g.K['gira']=[(1,-60.,'s')]; a.K['gira']=[(1,60.,'s')]
    # ella lo presenta con una palmada; responde: «no»
    a.p(177.66,'plana',x=.235,z=.045,vuelca=-40,dobla=22,gira=74,ant=6,dur=1); a.a(178.2,'relajada',x=.27,z=.02,vuelca=0,dobla=6); g.p(177.74,'susto',ant=2,dobla=-8); g.a(178.3,'relajada',dobla=18,rueda=8)
    a.p(178.86,'abierta',rueda=-10); a.p(179.16,'puno',x=.225,z=.060,vuelca=-46,dobla=30,ant=5,dur=0); a.a(179.60,'uno',x=.27,z=.03,vuelca=0,dobla=4); a.p(179.92,'uno',rueda=14,ant=3); a.p(180.10,'uno',rueda=-10,ant=2); a.a(180.6,'relajada',rueda=0)
    # quiere abrir la ultima tapa
    g.a(179.80,'pinza',x=-.113,y=.02,z=.052,vuelca=-46,gira=-86,dobla=20,ant=8,dur=0); g.p(180.18,'pinza',z=.066,dobla=12,rueda=6,ant=3,dur=1); g.a(180.60,'pinza',z=.070,rueda=-4,dobla=12,ant=3,dur=0); g.p(180.74,'susto',x=-.31,z=.05,vuelca=-6,dobla=-14,ant=1,dur=4); g.p(181.15,'abierta',rueda=16,z=.03,ant=3); g.p(181.40,'abierta',rueda=-14,ant=3); g.a(181.9,'relajada',rueda=4,dobla=20,gira=-60)
    a.a(181.4,'relajada',dobla=16,rueda=-8)
    g.p(182.34,'relajada',dobla=2,ant=4); g.a(182.86,'toma',x=-.104,y=.02,z=.055,vuelca=-54,gira=-86,dobla=26,ant=9,dur=0); g.p(183.18,'toma',z=.072,dobla=14,ant=3,dur=1); g.p(183.50,'susto',x=-.33,z=.03,vuelca=10,dobla=-20,ant=1,dur=3); g.a(183.9,'triste',vuelca=0,dobla=34,z=.0,x=-.30)
    # «nuestro Padre Celestial»: miran la puerta
    g.a(184.6,'triste',gira=-40,dobla=26); a.a(184.9,'relajada',gira=26,dobla=4); a.p(185.42,'senala',gira=10,dobla=26,vuelca=-6,ant=6); g.p(185.60,'susto',gira=-8,dobla=-4,z=.02,ant=5); g.a(186.2,'relajada',gira=-6,dobla=6,brillo=1.3); a.a(186.6,'relajada',gira=20)
    # insiste
    g.a(187.42,'toma',x=-.104,y=.02,z=.055,vuelca=-54,gira=-86,dobla=26,ant=6,dur=0); g.p(187.88,'toma',z=.074,dobla=12,ant=3,dur=1); g.p(188.08,'toma',z=.060,dobla=24,ant=2,dur=1); g.p(188.28,'toma',z=.076,dobla=10,rueda=8,ant=2,dur=1); g.p(188.56,'susto',x=-.30,z=.05,vuelca=-6,dobla=-10,rueda=0,ant=1,dur=3)
    a.a(188.0,'relajada',gira=70,dobla=12); a.a(188.52,'relajada',x=-.02,y=-.20,z=.02,gira=74,ant=9,dur=0); a.p(188.74,'senala',x=-.045,y=-.118,z=-.004,vuelca=-78,gira=78,dobla=10,ant=5,dur=2); a.a(190.2,'senala',x=-.040); a.a(190.75,'relajada',x=.27,y=.06,z=.02,gira=60,vuelca=0,dobla=6,ant=1,dur=0)
    # la primera asa
    g.a(189.12,'pinza',x=-.325,y=.03,z=.026,vuelca=-76,gira=-90,dobla=8,rueda=0,ant=1,dur=0); g.p(189.88,'pinza',x=-.250,ant=9,dur=1,brillo=1.3); g.a(190.75,'pinza',x=-.250,ant=1,dur=0)
    g.p(191.70,'pinza',x=-.264,ant=3,dur=1); g.p(191.84,'pinza',rueda=5,ant=1); a.p(191.80,'susto',ant=2); g.a(192.6,rueda=-3); a.a(192.4,'relajada',dobla=14); a.p(192.72,'abierta',dobla=30,ant=5); a.a(193.1,'relajada',dobla=4)
    g.p(193.48,'pinza',x=-.248,ant=5,dur=0); g.p(193.64,'pinza',x=-.36,ant=2,dur=1); g.p(193.80,'susto',x=-.40,y=.26,z=.09,vuelca=0,gira=-40,dobla=-8,ant=1,dur=4,brillo=1.8); g.a(194.3,'abierta',z=.03,gira=-30); a.p(193.72,'susto',x=.40,y=.26,z=.10,gira=40,ant=1,dur=4); a.a(194.3,'abierta',z=.03,gira=30)
    g.hornea(); a.hornea(); estela(e,g,ritmo=1.0)
    fa,fl,Lf=lampara((.43,.34,0),.62,8,rot=.6,semilla=4); Lf.data.shadow_soft_size=.02
    # la luz de adentro asoma por la rendija y despues lo llena todo
    for x,w in((-.06,1.),(.06,1.)):
        L=luz('AREA',(C.x+x,C.y,.10),0,(C.x+x*1.0,C.y,.0),.10,(1,.68,.36)); L.visible_camera=False; e.valor(L.data,'energy',[(177.35,0),(191.62,0),(191.74,.35*w,'e'),(193.5,.35*w),(193.72,1.1*w,'e'),(194.0,.34*w),(195.3,.30*w)])
    lt=luz('AREA',(0,-.25,.62),0,(0,.02,.05),.50,(1,.80,.56)); lt.visible_camera=False; e.valor(lt.data,'energy',[(177.35,0),(193.62,0),(193.95,4.,'e'),(195.3,4.6)])
    la=luz('SPOT',(-.36,-.20,.30),0,(-.15,.02,.07),.02,(1,.80,.5),angulo=math.radians(22),mezcla=.6); e.valor(la.data,'energy',[(177.35,0),(188.7,0),(188.95,2.6,'e'),(190.6,2.),(191.0,.6),(193.0,0)])
    e.valor(e.luz_puerta.data,'energy',[(177.35,60),(185.36,60),(185.52,92,'e'),(187.2,64)])
    e.camara([(177.35,dict(ve=[g,a],l=(.04,-.98,.22),m=(.01,.0,.125),l2=(.03,-.90,.21),lente=34,f=3.6,foco=(.0,-.02,.10),margen=(.94,.90),golpes=[(177.70,.003)])),
     (179.70,dict(ve=[g],l=(-.16,-.68,.25),m=(-.115,.02,.145),l2=(-.17,-.60,.235),lente=40,f=3.6,foco=(-.12,.0,.15),margen=(.94,.90),golpes=[(180.2,.002),(180.72,.004)])),
     (182.10,dict(ve=[g,a],l=(-.02,-.92,.17),m=(-.02,.02,.130),l2=(-.04,-.84,.17),lente=36,f=3.6,foco=(-.10,.0,.13),margen=(.94,.90),golpes=[(183.5,.004)])),
     (184.90,dict(ve=[g,a],l=(.02,-.94,.07),m=(.10,.4,.27),l2=(.04,-.86,.08),lente=30,f=3.2,foco=(.0,.0,.15),foco2=(.45,4,1.),cambio=185.40,margen=(.95,.92))),
     (187.18,dict(ve=[g,a],l=(-.10,-.80,.26),m=(-.08,.0,.125),l2=(-.12,-.72,.25),lente=36,f=3.6,foco=(-.12,-.02,.12),margen=(.94,.90),golpes=[(188.55,.004)])),
     (189.10,dict(ve=(),l=(-.225,-.260,.165),m=(-.165,.015,.076),l2=(-.220,-.230,.150),lente=42,f=4.5,foco=(-.158,.0,.075))),
     (190.72,dict(ve=(),l=(-.20,-.40,.20),m=(-.09,.02,.085),l2=(-.18,-.36,.19),lente=38,f=4.5,foco=(-.10,-.06,.09))),
     (192.98,dict(ve=(),l=(.02,-1.02,.40),m=(.0,.05,.115),l2=(.01,-.94,.42),lente=31,f=5,foco=(.0,.02,.10),golpes=[(193.66,.004)])),
     (194.24,dict(ve=(),l=(.03,-.34,.93),m=(.0,.030,.06),l2=(.0,-.30,.86),lente=33,f=6,foco=(.0,.02,.09)))])

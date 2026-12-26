from amiga import *
AJUSTES=dict(muestras=26)
SONIDOS=[(151.72,'carrete_rueda',.25),(152.28,'farol_mesa',.55),(153.16,'papel_mesa',.5),(155.14,'toque',.3),(156.90,'papel',.55),(159.98,'puntada',.45,'A4'),(161.62,'tela_corre',.55),(163.42,'puerta_luz',.35,'D4'),(165.64,'puntada',.45,'F#4')]
def construir(s,n):
    """Llega la amiga con un farol y un discurso. Lo abren juntos; ella aparta el pano, vuelve la luz de la puerta y el se ve entero."""
    e=Escena(s,n); taller(e,relleno=.60); F=e.f; EJ=161.22; fe=F(EJ)
    mu=pbr('clay_plaster','2k',.55,1.1,tinte=(.70,.76,.86)); w_=caja((5.4,.05,4.2),(0,-2.7,1.3),mu); visible(w_,[(fe,n)])
    g=e.guante(loc=(-.19,.03,.04),semilla=51); a=amiga(e,loc=(.62,.05,.10),semilla=52)
    # --- ella entra con el farol
    g.K['gira']=[(1,-20.,'s')]; a.K['gira']=[(1,82.,'s')]; a.K['vuelca']=[(1,-64.,'s')]; a.K['dedos']=[(1,52.,'s')]
    g.p(151.74,'susto',gira=-52,dobla=-6,ant=1); g.a(152.1,'relajada',gira=-58,dobla=6)
    a.a(152.0,'toma',x=.36,z=.150,vuelca=-62,ant=9,dur=0,rueda=0); a.p(152.28,'toma',z=.108,x=.345,ant=4,dur=2,rueda=0); a.a(152.62,'relajada',vuelca=0,x=.40,z=.04,gira=52,dobla=6,ant=6,dur=4)
    g.p(152.34,'susto',z=.075,ant=2); g.a(152.75,'abierta',z=.03,rueda=8,gira=-50); a.p(152.72,'abierta',rueda=-14,gira=46); a.a(152.95,rueda=8)
    # --- «discurso»: se lo acerca
    a.a(153.02,'plana',x=.27,y=-.165,z=-.070,vuelca=-80,gira=88,ant=2,dur=0,dedos=6); a.p(153.22,'plana',x=.150,ant=3,dur=3); a.a(153.75,'relajada',x=.24,z=-.01,vuelca=-52,y=-.12)
    g.a(153.05,'relajada',x=-.20,y=-.13,z=-.02,gira=-70,vuelca=-50,ant=2,dur=0); g.p(153.66,'relajada',vuelca=-44,x=-.185); g.a(154.4,dobla=14); g.p(155.14,'senala',x=-.125,y=-.222,z=-.040,vuelca=-86,gira=-86,dobla=16,ant=7,dur=2); g.a(155.7,x=-.105)
    a.a(155.0,'relajada',x=.21,vuelca=-26,y=-.07,gira=60)
    # --- «Expiacion»: lo abren juntos
    g.a(156.5,'pinza',x=-.215,y=-.17,z=-.035,vuelca=-58,gira=-62,dobla=14); a.a(156.55,'pinza',x=.245,y=-.18,z=-.045,vuelca=-64,gira=76,dobla=16)
    a.p(156.92,'pinza',vuelca=-8,z=.05,x=.21,y=-.05,ant=4,dur=3,gira=56); g.p(156.98,'abierta',vuelca=-4,z=.045,y=-.03,x=-.205,gira=-48,ant=3,dur=4,brillo=1.4); g.a(157.6,'relajada',dobla=24,gira=-56,vuelca=-6); a.a(157.7,'relajada',dobla=22,gira=58); g.p(157.98,dobla=30,ant=4)
    # --- lee con el dedo
    g.a(158.62,'senala',x=-.118,y=-.226,z=-.042,vuelca=-86,gira=-86,dobla=16,ant=2,dur=0); g.a(159.9,'senala',x=-.075,y=-.228,dobla=16,ant=26,dur=0,vuelca=-86); g.p(160.02,'susto',z=.02,vuelca=-46,x=-.13,ant=1,dur=2,brillo=1.8); g.a(160.7,'relajada',vuelca=-34,brillo=1.3)
    a.a(158.62,'relajada',x=.23,y=-.05,z=.05,gira=60,vuelca=-10,ant=2,dur=0)
    # --- el espejo
    g.a(EJ,'triste',x=-.125,y=-.02,z=.012,gira=0,vuelca=0,dobla=30,rueda=0,ant=1,dur=0,brillo=.45); a.a(EJ,'toma',x=.235,y=-.235,z=.235,vuelca=-66,gira=86,dobla=0,rueda=0,ant=1,dur=0,dedos=30)
    a.p(161.52,'toma',x=.205,ant=4,dur=1,dedos=62); a.p(161.72,'toma',x=.60,z=.21,ant=2,dur=6,vuelca=-50); g.p(161.80,'susto',dobla=2,z=.03,ant=2,brillo=.7); g.a(162.4,'relajada',gira=-6,brillo=.7)
    g.p(163.44,'abierta',dobla=-4,z=.045,brillo=1.35,ant=4,dur=3,gira=0); g.a(164.1,rueda=-8,dobla=4); a.a(164.62,'relajada',x=.30,y=-.02,z=.03,vuelca=0,gira=10,ant=8,dur=4,dobla=6); a.a(165.0,x=.055,z=.035,rueda=6,gira=6,ant=8)
    g.p(164.90,'relajada',rueda=8,dobla=10,ant=4); g.p(165.38,'pecho',dobla=16,rueda=0,ant=5); g.p(165.66,'abierta',z=.06,dobla=-6,brillo=1.8,ant=4,dur=3); a.p(165.74,'abierta',rueda=-8,ant=3)
    g.hornea(); a.hornea()
    for q in g.estrella+a.estrella: v=q.data.energy; e.valor(q.data,'energy',[(151.55,v),(159.92,v),(160.06,v*.06,'e'),(161.20,v*.06),(161.22,v,'h'),(166.1,v)])
    es=estela(e,g,ritmo=1.2)
    # farol: cuelga de sus dedos hasta que lo apoya
    fa,fl,Lf=lampara((0,0,0),.62,9.,rot=.6,semilla=4); Lf.data.shadow_soft_size=.02; h=.176; fin=None
    for f in range(1,n+1):
        q=Vector(a.punto(f,'palma',(0,.075,-.012))); b=math.sin(f*.55)*.11*math.exp(-max(0,f-8)/9)
        if f<=F(152.30): p=Vector((q.x,q.y,max(0,q.z-h))); fin=p if f<F(152.24) else Vector((fin.x,fin.y,0)); p=fin; 
        fa.location=fin; fa.rotation_euler=(0,b if fin.z>.002 else 0,.6); fa.keyframe_insert('location',frame=f); fa.keyframe_insert('rotation_euler',frame=f)
    e._lin(fa); visible(fa,[(1,fe-1)]); visible(Lf,[(1,fe-1)])
    # cuadernillo
    x0=.165; cu,pt=cuadernillo(e,(-.060,-.215,.0004),4,abre=[(151.6,.0),(156.62,.01),(156.92,.30,'i'),(157.25,.985,'e'),(166,.985)],linea=(159.96,160.10))
    e.mueve(cu,loc=[(151.6,(x0,-.19,.0004)),(153.10,(x0,-.19,.0004)),(153.24,(-.045,-.215,.0004),'e'),(156.6,(-.045,-.215,.0004)),(157.2,(.0,-.215,.0004),'s'),(166,(.0,-.215,.0004))],rot=[(151.6,(0,0,-9)),(153.10,(0,0,-9)),(153.24,(0,0,5),'e'),(156.6,(0,0,5)),(157.2,(0,0,0))]); visible(cu,[(1,fe-1)])
    lu=luz('AREA',(.0,-.215,.030),0,(0,-.10,.6),.17,(1,.70,.38)); lu.visible_camera=False; e.valor(lu.data,'energy',[(151.6,0),(156.80,0),(157.02,2.6,'e'),(158.5,1.5),(158.58,.25,'h'),(159.9,.25),(160.06,.02),(161.18,.02),(161.22,0,'h')])
    # espejo y pano
    Y=-.30; L,cj,alto=espejo((0,Y,0)); W=.40; nx=46; X0,ps,jt=colgado(.285,-.012,W,Y-.008,alto,.24,.36,.036,nx,pliegues=5)
    def fijos(f):
        t=(f-1)/24+e.ini; u=e.curva([(151.55,0),(161.54,0),(161.62,.05,'e'),(162.02,1,'i'),(166.1,1)],f); v=e.curva([(151.55,0),(161.62,0),(162.10,1,'i'),(166.1,1)],f)
        return {(jt,i):(.285+.55*v+(-.297+.20*u-.0*v)*i/(nx-1)*(1),Y-.008+.05*v,alto+.005+.02*math.sin(math.pi*v)-.12*max(0,v-.75)) for i in range(0,nx,5)}
    pa,V=pano(e,X0,ps,fijos,[cj],mat_lino((.030,.046,.090)),previo=46,desde=fe)
    bo=cuenco((.02,.17,0),.056)
    for o in L+[pa,bo]: visible(o,[(fe,n)])
    # luz del espejo: vuelve con «Dios» y lo cubre entero con «soy»
    re=luz('AREA',(.08,Y+.03,.25),0,(-.125,-.02,.13),.16,(1,.66,.34)); fr=luz('AREA',(-.42,Y-.10,.52),0,(-.125,-.02,.12),.20,(.50,.66,1)); fr2=luz('AREA',(.16,Y+.02,.36),0,(-.05,-.02,.12),.22,(1,.74,.46))
    for z in(re,fr,fr2): z.visible_camera=False; z.visible_glossy=False
    e.valor(re.data,'energy',[(151.6,0),(161.20,0),(161.22,.05,'h'),(161.9,.35),(163.36,.45),(163.50,1.9,'e'),(166.1,1.9)]); e.valor(fr.data,'energy',[(151.6,0),(161.20,0),(161.22,.25,'h'),(162.0,.7),(163.4,.8),(163.6,1.4),(166.1,1.4)]); e.valor(fr2.data,'energy',[(151.6,0),(165.56,0),(165.72,1.5,'e'),(166.1,1.6)])
    visible(Lf,[(1,F(159.98)),(F(161.0),fe-1)])
    e.valor(e.luz_puerta.data,'energy',[(151.6,60),(161.20,60),(161.22,22,'h'),(163.36,24),(163.50,84,'e'),(166.1,80)])
    for q in e.relleno+[e.luna,e.ventana]: v=q.data.energy; e.valor(q.data,'energy',[(151.55,v*.35),(151.9,v*.6),(152.4,v),(159.92,v),(160.06,v*.16,'e'),(161.20,v*.16),(161.22,v*.35,'h'),(163.36,v*.5),(163.6,v,'e'),(166.1,v)])
    e.camara([(151.55,dict(ve=[g,a],l=(.10,-.98,.20),m=(.06,.0,.135),l2=(.08,-.90,.19),lente=33,f=3.4,foco=(.0,.03,.12),margen=(.9,.86))),
     (153.02,dict(ve=(),l=(-.02,-.52,.36),m=(.010,-.205,.0),l2=(-.005,-.47,.31),m2=(.012,-.205,.0),lente=36,f=5,foco=(.0,-.21,0))),
     (154.86,dict(ve=(),l=(.015,-.475,.25),m=(-.005,-.205,.005),l2=(.01,-.45,.23),lente=46,f=5,foco=(.0,-.22,0))),
     (156.10,dict(ve=[g,a],l=(.03,-.84,.30),m=(.01,-.13,.070),l2=(.02,-.76,.28),lente=36,f=3.6,foco=(-.02,-.12,.08),margen=(.92,.88))),
     (158.58,dict(ve=(),l=(.050,-.385,.120),m=(.040,-.208,.006),l2=(.060,-.355,.100),m2=(.055,-.209,.006),lente=50,f=6,foco=(.05,-.212,.006))),
     (EJ,dict(ve=(),l=(.06,.46,.22),m=(-.01,Y,.225),l2=(.05,.41,.22),lente=31,f=4.5,foco=(-.06,Y-.35,.15))),
     (164.56,dict(ve=(),l=(.03,.44,.205),m=(-.03,Y,.195),l2=(.025,.36,.200),m2=(-.035,Y,.188),lente=36,f=4.5,foco=(-.10,Y-.30,.13)))])

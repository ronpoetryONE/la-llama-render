from cosas import *
AJUSTES=dict(muestras=24)
SONIDOS=[(53.36,'cuero',.4),(54.26,'puntada',.5,'A4'),(54.72,'puntada',.4,'F#4'),(54.92,'puntada',.4,'E4'),(55.04,'puntada',.4,'D4'),(55.24,'cae_cuero',.5),(57.14,'hueco',.5),(58.32,'eco',.45,'D4'),(58.54,'eco',.35,'B3'),(60.74,'cuerda_grave',.45,'D2'),(60.96,'cae_cuero',.35),(62.02,'cuerdas_suben',.6),(63.18,'salto',.5)]
def construir(s,n):
    """Se le sueltan las puntadas y cae el menique. Se busca por dentro: no hay nadie, salvo la luz que esta mirando. Salta hacia la puerta y no llega."""
    e=Escena(s,n); taller(e,relleno=.55); vela(e,(-.52,.02,0),.058,energia=14); F=e.f
    g=e.guante(loc=(-.12,-.02,.05),semilla=4,vejez=[(1,1),(e(57.5),1),(e(57.6),0),(n+1,0)]); g.parche()
    g.p(53.3,'relajada',gira=172,dobla=20,brillo=.6,ant=1); g.p(53.64,'puno',dobla=4,z=.075,brillo=1.0,ant=5); g.a(54.12,dobla=0,rueda=-4)
    g.p(54.28,'abierta',gira=184,dobla=-4,rueda=5,ant=2,dur=1); g.p(54.74,rueda=-3,ant=2,dur=1); g.p(54.94,rueda=4,ant=2,dur=1); g.p(55.06,rueda=-3,ant=2,dur=1)
    g.p(55.27,'susto',vuelca=6,z=.09,ant=1,dur=2); g.a(55.9,vuelca=4); g.a(56.60,'relajada',dobla=16,vuelca=0,rueda=-14); g.a(57.05,dobla=30,z=.075)
    g.p(59.90,'susto',dobla=4,rueda=0,z=.08,ant=1); g.p(60.28,'toma',dobla=14,pulgar=58,rueda=10,ant=4); g.p(60.74,'relajada',pulgar=96,medio=4,anular=6,rueda=14,dobla=10,ant=4); g.a(60.90,rueda=16); g.p(61.02,'triste',rueda=4,dobla=26,pulgar=40,ant=1); g.a(61.7,dobla=30,z=.055)
    g.a(62.02,'relajada',gira=60,dobla=8,x=.05,y=.02,z=.06,ant=4,dur=0); g.p(62.10,'llama',gira=8,dobla=-6,ant=3); g.a(62.95,'puno',dobla=38,z=-.03,x=.10,y=.05,dedos=60,dur=0,ant=10)       # se agacha
    g.p(63.22,'senala',dobla=8,vuelca=-16,z=.20,y=.40,x=.22,ant=3,dur=0,modo='l'); g.a(63.44,'abierta',indice=-10,abre=8,z=.62,y=1.15,x=.33,vuelca=-22,dobla=4,ant=4,dur=3); g.a(63.95,z=.70,y=1.32,dedos=-8,vuelca=-20,brillo=1.6); g.a(64.2,z=.66,y=1.30,dur=0,ant=3)
    g.hornea(); estela(e,g,ritmo=2.0,extra=[(63.2,40,1)])
    f0=F(55.24); pg=lambda f: suave((f-F(60.46))/6) if f<F(60.96) else max(0,1-(f-F(60.96)))
    la=lambda f: .012+.062*min(1,(f-f0)/4) if f<F(60.36) else (.074*(1-suave((f-F(60.36))/8))+.004 if f<F(60.96) else .004+.07*min(1,(f-F(60.96))/4))
    d,so,ba=g.corta('menique',f0,largo=la,pega=pg); h=hilo(e,lambda f:cuelga(so(f),ba(f) if f>=f0 else so(f)+Vector((0,0,-.001)),max(.002,la(f)*1.02)),radio=.0004,brillo=1.2); visible(h,[(f0,n)])
    mp=mat('PuntSuelta',(.9,.55,.2),.4,emision=(1,.42,.10),fuerza=2.4)
    for i,t in enumerate((54.26,54.72,54.92,55.04)):
        P=np.array(so(F(t)))+np.array((.004*(i-1.5),-.006,.004)); mo=[torno([(0,-.0021),(.0004,-.0016),(.0004,.0016),(0,.0021)],mp,8,'Pt')]; q=rafaga(e,mo,3,None,t,vel=((-.35,.2),(-.5,-.15),(.5,1.1)),rep=[tuple(P+np.array((j*.002,0,0))) for j in range(3)],semilla=30+i,radio=.001); [visible(z,[(F(t),n)]) for z in q]
    # por dentro
    I,cav=interior(e,(0,40,0),16); K=[(57.05,I(-.026,.165,.0)),(57.5,I(-.020,.120,.002)),(58.05,I(-.004,.098,.004)),(58.34,I(-.0100,.150,.002),'b'),(58.50,I(-.0100,.152,.002)),(58.66,I(.0100,.157,.002),'b'),(59.02,I(.0100,.158,.002)),(59.14,I(.004,.112,.004),'b')]
    def ca(f):
        t=(f-F(59.14))/24
        if t<=0: return e.curva(K,f)
        w=t*8.5; r=.0105*min(1,t*4); return I(.004+r*math.sin(w),.112+r*.5*math.cos(w)-.005,.004+.006*math.sin(w*.5))
    alma(e,ca,16); po=polvo(240,I(0,.11,0),(.5,1.1,.28),.0022,(.01,.02,.008))
    e.valor(e.luz_puerta.data,'energy',[(53.2,60),(61.95,60),(62.10,120,'b'),(64.2,120)])
    S1=so(F(55.0)); S2=so(F(60.5)); c0=Vector((-.12,-.02,.16))
    e.camara([(53.2,dict(l=(-.02,-.54,.13),m=(-.14,.0,.16),l2=(-.03,-.48,.135),lente=34,f=3.2,foco=(-.12,-.03,.17))),
     (54.14,dict(ve=(),l=(S1.x-.10,S1.y-.26,S1.z+.03),m=(S1.x+.012,S1.y,S1.z-.004),l2=(S1.x-.09,S1.y-.235,S1.z+.015),m2=(S1.x+.012,S1.y,S1.z-.022),lente=40,f=4.0,foco=tuple(S1))),
     (56.30,dict(ve=(),l=(S1.x-.14,S1.y-.24,S1.z+.05),m=tuple(S1),l2=(S1.x-.035,S1.y-.055,S1.z+.022),lente=36,f=4.0,foco=tuple(S1),curva='e')),
     (57.10,dict(ve=(),l=I(-.004,.052,.003),m=I(-.004,.16,.002),l2=I(-.001,.078,.003),lente=17,lente2=19,f=8,foco=I(-.004,.14,.002),tiembla=.002)),
     (59.86,dict(l=(-.10,-.50,.12),m=(-.12,.0,.16),l2=(-.105,-.44,.125),lente=36,f=3.4,foco=(-.12,-.03,.16))),
     (61.98,dict(l=(.02,-.86,.03),m=(.34,1.4,.62),l2=(.06,-.70,.05),m2=(.40,1.6,.70),lente=22,f=5.6,foco=(.1,.1,.2),foco2=(.33,1.3,.8),con=[(.0,3.9,1.05),(.95,3.9,1.05)],abre=1.5))])

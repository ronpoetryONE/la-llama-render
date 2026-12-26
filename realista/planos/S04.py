from cosas import *
AJUSTES=dict(muestras=22)
SONIDOS=[(34.12,'cuero',.25),(34.86,'pizz',.45,'A4'),(35.04,'pizz',.45,'F#4'),(35.24,'pizz',.45,'D4'),(36.62,'aire_entra',.4),(36.88,'cuerda_larga',.5,'A4')]
def construir(s,n):
    """Baja los tres dedos. Levanta la vista: arriba, bajo una puerta, hay luz; lo unico que no tembló. Estira la mano."""
    e=Escena(s,n); taller(e,relleno=.6); rnd=random.Random(2)
    regados(moldes_boton(),[p for p in[(rnd.gauss(.05,.42),rnd.gauss(-.02,.20),0) for _ in range(240)] if abs(p[0])<1.05 and abs(p[1])<.5])
    for i,(x,y,r) in enumerate(((-.42,.16,20),(-.33,.22,70),(.36,.21,100),(.50,.10,15),(-.55,-.05,140),(.62,.24,60))): carrete((x,y,.023),.062,((.55,.10,.07),(.75,.52,.18),(.10,.20,.32),(.70,.64,.52),(.16,.28,.20))[i%5],rot=(0,90,r))
    g=e.guante(loc=(.06,-.02,.06),semilla=7)
    g.p(33.92,'tres',gira=182,dobla=2,ant=1); g.p(34.12,rueda=-7,z=.075); g.a(34.5,rueda=5)
    g.p(34.86,'dos',dobla=6,ant=3,dur=1); g.p(35.04,'uno',dobla=9,ant=3,dur=1); g.p(35.26,'puno',dobla=16,z=.055,ant=3,dur=1)
    g.a(35.84,'relajada',dobla=20,gira=196); g.a(36.24,dobla=10,gira=150,z=.07,x=.0)
    g.p(36.62,'abierta',gira=40,dobla=-12,z=.095,x=-.06,brillo=1.4,ant=8,dur=3)                      # se vuelve y la ve
    g.p(36.90,'llama',gira=2,dobla=30,dedos=10,indice=-10,abre=6,x=-.05,y=.02,z=.12,vuelca=-14,ant=5,dur=5); g.a(37.8,dobla=34,x=-.035,y=.06,z=.135,dedos=6)   # hacia la luz, y se queda quieto
    g.hornea(); estela(e,g,ritmo=2.0)
    e.valor(e.luz_puerta.data,'energy',[(33.9,60),(36.6,60),(36.9,105),(37.9,95)])
    ha=luz('SPOT',(.45,3.6,1.55),0,(.12,.05,.2),.05,(1,.66,.36),angulo=math.radians(24),mezcla=.8); e.valor(ha.data,'energy',[(33.9,0),(36.5,0),(37.0,240),(37.9,210)])
    polvo(260,(.2,.7,.45),(.5,1.2,.7),.0007,(.004,.004,.004))
    e.camara([(33.9,dict(l=(-.04,-.62,.16),m=(.06,.0,.165),l2=(-.02,-.56,.16),lente=34,f=3.0,foco=(.06,-.03,.18))),
     (36.52,dict(l=(.06,-.60,.13),m=(.12,.9,.36),l2=(.055,-.50,.14),m2=(.14,.9,.40),lente=27,f=4.5,foco=(.07,.0,.2),foco2=(.12,.1,.28),con=[(.0,3.9,1.02),(.95,3.9,1.08)],abre=1.6))])

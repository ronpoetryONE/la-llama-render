from escena import *
AJUSTES=dict(muestras=22)
def construir(s,n):
    """Prueba de vida del guante: despierta, saluda, se rie de si mismo, senala la puerta y tiende la mano."""
    e=Escena(s,n,0.); taller(e,relleno=.8); vela(e,(.30,-.02,0),.09,energia=6)
    g=e.guante(loc=(-.42,.10,.0),semilla=2)
    g.p(0.02,'relajada',gira=120,dobla=30,z=.02,x=-.40,ant=1)
    g.a(0.75,'relajada',gira=175,x=-.16,y=-.02,z=.10,dobla=-8,rueda=16,dur=6,ant=16); g.p(1.05,'abierta',rueda=-14,dobla=-4)
    for i in range(3): g.p(1.30+i*.17,rueda=(20,-16,14)[i],ladea=(16,-14,10)[i],tuerce=(10,-10,6)[i],ant=3,dur=1)      # saluda, chiquito
    g.p(2.05,'relajada',rueda=0,ladea=0,tuerce=0,dobla=22,z=.075)                                                    # reverencia
    g.a(2.65,'llama',dobla=0,z=.11,gira=205,rueda=-8)
    g.p(3.05,indice=26,medio=20); g.p(3.27,indice=-26,medio=-20,ant=4); g.p(3.50,indice=26,medio=22,ant=4); g.p(3.75,'relajada',ant=4)                 # ven
    g.apunta(4.25,(.45,4.0,1.1),x=-.10,y=-.04,z=.10,ant=8); g.p(4.62,dobla=52,y=.0,ant=4); g.p(4.80,dobla=43,ant=3)    # alla
    g.a(5.35,'relajada',gira=330,vuelca=0,dobla=10,z=.13,rueda=0,x=-.05,ant=9); g.p(5.75,'abierta',gira=540-7,x=-.03,z=.09,rueda=0,ant=9,dur=3)       # gira sobre si mismo
    g.a(6.55,gira=530,vuelca=-56,dobla=-10,dedos=8,abre=5,y=-.10,z=.03,pulgar=0,brillo=1.7,ant=12,dur=8)                                              # tiende la mano
    g.hornea()
    estela(e,g,extra=[(5.62,60,1),(6.5,30,1)])
    polvo(120,(-.1,-.05,.25),(.9,.7,.45),.0006,(.01,.006,.006))
    e.camara([(0,dict(l=(-.10,-.74,.17),m=(-.16,.10,.215),l2=(-.06,-.66,.17),lente=30,foco=(-.17,-.0,.2),f=2.4))])

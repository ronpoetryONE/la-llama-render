from amiga import *
import oficina as Of
AJUSTES=dict(muestras=26)
SONIDOS=[(167.42,'cuero',.3),(168.86,'maleta',.5),(169.46,'cuero_salto',.5),(170.60,'libro_mesa',.45),(171.10,'golpe_madera',.35),(171.34,'golpe_madera',.35),(171.98,'lentes',.4),(175.86,'llama_baja',.35)]
def construir(s,n):
    """Los dos cuentan la historia con cosas de la mesa: una maleta es el misionero; un libro con lentes redondos, el apostol. Con «Jesus» se quedan quietos y la llama baja."""
    e=Escena(s,n); taller(e,relleno=.60); F=e.f
    g=e.guante(loc=(-.21,.02,.02),semilla=61); a=amiga(e,loc=(.24,.0,.02),semilla=62); H=.125
    g.K['gira']=[(1,-52.,'s')]; a.K['gira']=[(1,52.,'s')]
    # ella empieza a contar; el se acomoda a escuchar
    a.p(166.14,'abierta',dobla=-6,rueda=-10,ant=3); a.a(166.7,'relajada',rueda=10,dobla=12); a.p(167.44,'abierta',gira=36,rueda=-14,z=.045,ant=5); a.a(168.0,'relajada',rueda=4,gira=58,z=.02); g.a(166.8,dobla=18,rueda=8); g.p(167.50,'relajada',z=.0,dobla=26,ant=4); g.a(168.1,rueda=-6,dobla=8)
    # «misionero»: empuja la maleta; «diecisiete»: se sube
    g.a(168.32,'plana',x=-.345,y=-.03,z=.0,gira=-88,vuelca=-10,dobla=-46,rueda=0,ant=2,dur=0); g.p(168.90,'plana',x=-.215,dobla=-52,vuelca=-16,ant=8,dur=2); g.a(169.14,'puno',x=-.17,z=.02,vuelca=10,dobla=20,ant=4,dur=1,dedos=50)
    g.p(169.46,'relajada',x=-.075,y=-.03,z=.21,vuelca=0,dobla=-6,gira=-40,ant=5,dur=0); g.p(169.60,'abierta',z=H+.006,dobla=2,ant=2,dur=1); g.a(170.02,'abierta',dobla=-10,rueda=-7,gira=-24,brillo=1.35); g.a(170.5,rueda=6,gira=-44); a.p(169.66,'susto',rueda=-8,ant=3)
    # ella trae el libro
    a.a(170.02,'plana',x=.40,y=.0,z=.0,gira=88,vuelca=-12,dobla=-46,ant=1,dur=0); a.p(170.62,'plana',x=.318,ant=8,dur=2,dobla=-50); a.a(171.0,'pinza',x=.33,z=.09,vuelca=-40,dobla=10,gira=70)
    # «pregunto»: dedo arriba y dos golpecitos
    g.p(171.12,'uno',dobla=18,gira=-66,rueda=0,z=H+.012,ant=5,dur=1); g.p(171.24,z=H+.03,dobla=8,ant=1,dur=1); g.p(171.36,z=H+.010,dobla=22,ant=1,dur=1); g.a(171.8,'uno',dobla=2,gira=-58); g.a(172.5,'relajada',dobla=8,rueda=8,gira=-62)
    # «apostol John A. Widtsoe»: los lentes sobre el libro
    a.a(171.60,'pinza',x=.29,y=.0,z=.10,vuelca=-52,gira=84,dobla=4,ant=8,dur=0); a.a(171.98,'pinza',x=.262,z=.045,vuelca=-58,ant=6,dur=0); a.p(172.32,'abierta',x=.345,z=.05,vuelca=-10,gira=58,dobla=-4,ant=4,dur=3); a.a(172.75,'relajada',rueda=-8,dobla=10,z=.012); g.p(172.74,'susto',dobla=-8,ant=3); g.a(173.2,'relajada',dobla=14)
    # «que»... «Jesus»: quietos. «crucificado»: la llama baja y los dos se inclinan
    g.a(173.98,rueda=-10,dobla=18,gira=-50); g.a(174.20,'relajada',rueda=0,dobla=4,vida=.10,ant=4,dur=2); a.a(174.20,'relajada',rueda=0,dobla=4,vida=.10,ant=4,dur=2); g.a(175.86,brillo=.75,dedos=20,ant=30,dur=0); g.a(176.65,'relajada',dobla=46,dedos=30,brillo=.42,ant=18,dur=12); a.a(176.55,'relajada',dobla=44,dedos=28,brillo=.42,ant=16,dur=12)
    g.hornea(); a.hornea(); estela(e,g,ritmo=.9)
    m=maleta(); X=lambda f:min(-.075,Vector(g.mat[f]['base'].translation).x+.135)
    e.mueve(m,loc=[(166.05,(-.215,-.03,0)),(168.66,(-.215,-.03,0)),(168.98,(-.075,-.03,0),'e'),(177.4,(-.075,-.03,0))],rot=[(166.05,(0,0,14)),(168.66,(0,0,14)),(168.98,(0,0,-4),'e'),(169.46,(0,0,-4)),(169.60,(0,1.6,-4),'e'),(169.8,(0,0,-4))]); visible(m,[(F(168.30),n)])
    G=.056; li=Of.libro_cerrado(g=G,color=(.030,.010,.010)); e.mueve(li,loc=[(166.05,(.262,.0,0)),(170.36,(.262,.0,0)),(170.68,(.180,.0,0),'e'),(177.4,(.18,.0,0))],rot=[(166.05,(0,0,70)),(170.36,(0,0,70)),(170.68,(0,0,82),'e')]); visible(li,[(F(170.02),n)])
    ga=Of.gafas((0,0,0)); fin=(.165,-.015,G+.0232); en_mano(e,ga,lambda f:(tuple(Vector(a.yema(f)).lerp(Vector(a.yema(f,'pulgar')),.5)+Vector((-.055,-.01,-.004))) if f<F(171.86) else tuple((Vector(a.yema(f)).lerp(Vector(a.yema(f,'pulgar')),.5)+Vector((-.055,-.01,-.004))).lerp(Vector(fin),min(1,(f-F(171.86)+1)/4))),(0,0,-46)),166,172.0,fin,(0,0,-46)); visible(ga,[(F(170.86),n)])
    fa,fl,Lf=lampara((.045,.17,0),.62,10,rot=.6,semilla=4,encendida=[(1,1),(F(175.80),1),(F(175.98),.45),(F(176.6),.10),(n,.07)]); Lf.data.shadow_soft_size=.02
    # sin la llama solo queda la franja de la puerta
    e.valor(e.luz_puerta.data,'energy',[(166.05,60),(174.2,60),(175.8,52),(176.6,40),(177.4,40)])
    for q in e.relleno+[e.ventana,e.luna]+g.estrella+a.estrella: v=q.data.energy; e.valor(q.data,'energy',[(166.05,v),(174.2,v*.85),(175.80,v*.60),(176.02,v*.30,'e'),(176.7,v*.16),(177.4,v*.16)])
    e.camara([(166.05,dict(ve=[g,a],l=(.03,-.92,.17),m=(.02,.0,.115),l2=(.02,-.84,.165),lente=34,f=3.4,foco=(.0,.0,.12),margen=(.92,.88))),
     (168.28,dict(ve=[g],l=(-.02,-.88,.13),m=(-.07,.0,.140),l2=(-.05,-.90,.19),m2=(-.05,.0,.185),lente=34,f=3.4,foco=(-.08,-.03,.1),margen=(.92,.90),golpes=[(169.60,.004)])),
     (170.02,dict(ve=[g,a],l=(.10,-.90,.20),m=(.06,.0,.145),l2=(.10,-.84,.20),lente=36,f=3.6,foco=(.05,-.02,.12),margen=(.94,.90))),
     (171.46,dict(ve=(),l=(.02,-.36,.135),m=(.165,-.01,.070),l2=(.035,-.32,.125),lente=42,f=4.0,foco=(.16,-.015,.075))),
     (173.10,dict(ve=[g,a],l=(.05,-.98,.18),m=(.05,.05,.135),l2=(.05,-.72,.155),m2=(.047,.10,.115),lente=36,f=3.4,foco=(.05,.12,.08),margen=(.95,.92),curva='s'))])

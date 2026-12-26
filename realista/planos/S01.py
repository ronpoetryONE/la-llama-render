from cosas import *
AJUSTES=dict(muestras=22)
SONIDOS=[(.60,'pizz',.45,'D4'),(1.30,'pizz',.45,'F#4'),(2.00,'pizz',.45,'A4'),(3.05,'pizz',.5,'B4'),(4.12,'aire_entra',.35),(4.90,'cuero',.4),(5.28,'cuero',.2),(6.26,'cuenco',.6,'D3'),(8.20,'temblor',.45),(13.08,'toque',.4),(13.40,'carrete',.6)]
def fila(t):   # la hilera: nace a la derecha, serpentea y se pierde hacia el fondo y vuelve
    return None
def construir(s,n):
    e=Escena(s,n); taller(e); g=e.guante(loc=(-.10,-.05,0),mesa=0,semilla=1)
    g.K['vacio']=[(1,1.,'s')]; g.K['vida']=[(1,0.,'s')]; g.K['brillo']=[(1,.0,'s')]; g.K['vuelca']=[(1,84.,'s')]; g.K['z']=[(1,-.088,'s')]; g.K['gira']=[(1,196.,'s')]; g.K['dedos']=[(1,8.,'s')]
    g.p(4.12,brillo=.75,ant=1,dur=6,modo='s'); g.p(4.16,vacio=.93,hincha=.35,ant=2,dur=5); g.a(4.55,hincha=.05,ant=6,dur=2)
    g.p(4.90,'relajada',vacio=0,vida=1,brillo=1.25,vuelca=0,z=.085,gira=176,dobla=6,hincha=0,ant=8,dur=4)             # se levanta cuando entra la voz
    g.p(5.28,'abierta',gira=120,ladea=-26,rueda=-14,z=.10,dobla=4); g.a(5.75,yema=8,ladea=-30,x=-.08)                   # escucha
    g.a(6.15,'llama',gira=215,ladea=0,rueda=10,x=.105,y=-.05,z=.045,medio=20,ant=7,dur=0); g.p(6.27,medio=-58,ant=2,dur=1) # le da un golpecito al cuenco
    g.p(6.75,'susto',x=.03,z=.10,gira=196,rueda=-6); g.a(7.35,'relajada',dobla=18,gira=226,rueda=6,x=.02); g.a(7.85,dobla=26,gira=214)
    g.p(8.22,'susto',z=.15,x=-.03,dobla=-14,gira=150); g.a(8.9,'relajada',z=.12,dobla=8,gira=60,y=-.03)
    g.a(9.60,dobla=14,gira=30); g.p(10.64,'abierta',dobla=-6,z=.14); g.a(11.3,'relajada',x=-.12,gira=20,z=.11,dobla=20); g.a(12.38,x=-.20,z=.10,gira=-40)
    g.apunta(13.0,(-.31,.02,.05),x=-.235,y=-.045,z=.055,ant=10,dur=0); g.p(13.12,y=-.022,x=-.255,ant=2,dur=1); g.p(13.42,'susto',vuelca=8,dobla=-10,x=-.20,y=-.10,z=.10,gira=60); g.a(14.1,'relajada',gira=20,dobla=8,vuelca=0)
    g.hornea(); estela(e,g,extra=[(4.9,50,1),(8.2,20,1)])
    e.titulo=[letras(e,'Conocer a Dios',.058,(0,-.38,.235),palabras=(.60,.95,1.30),sale=(3.40,3.98)),letras(e,'para conocerme a mí mismo',.036,(0,-.38,.178),palabras=(1.65,2.0,2.35,2.70,3.05),sale=(3.45,4.05))]
    for o in e.titulo: visible(o,[(1,e(4.1))])
    # de la ultima letra se suelta el hilo, cae y queda sobre la mesa hasta el puno
    e.soga(lambda f:tuple(g.puno(f)),lambda f:(.287,-.20+.02,.18-min(.178,max(0,(f-e.f(3.5))/14)**2*.18)) if f<e.f(3.5)+20 else (.287,-.18,.002),.46,k=34,brillo=1.4)
    cu=cuenco((.165,.02,0),.060); cu.rotation_mode='XYZ'
    for f in range(e(6.27),e(8.6)): t=(f-e(6.27))/24; cu.rotation_euler=(math.radians(1.6)*math.sin(t*34)*math.exp(-t*1.8),math.radians(1.2)*math.cos(t*31)*math.exp(-t*1.8),0); cu.keyframe_insert('rotation_euler',frame=f)
    P=[(-.31+.0,.02)]; a=math.pi*.5
    for i in range(34): a=math.pi*.5-.85*math.sin(i*.19)*1.25; P.append((P[-1][0]+.046*math.cos(a)*(1 if i>0 else 1),P[-1][1]+.046*math.sin(a)*.62))
    # la hilera cruza la mesa de izquierda a derecha en una S amplia
    P=[(-.31+.047*i,.05+.13*math.sin(i*.33)) for i in range(26)]
    fs=fichas(e,P,13.40,cada=.055)
    if True:   # el temblor de «realidad»: todo salta un dedo y vuelve
        t0=e.f(8.20)
        for i,(o,t) in enumerate(fs[:]):
            b=o.location.copy() if not o.animation_data else None
            for k in range(0,9): f=t0+int(i*.12)+k; z=.010*math.sin(math.pi*k/8)*(1+.5*math.sin(i*2.1)) if k<8 else 0; o.location=(P[i][0],P[i][1],z); o.keyframe_insert('location',frame=f)
            o.location=(P[i][0],P[i][1],0); o.keyframe_insert('location',frame=1); o.keyframe_insert('location',frame=t0-1)
    for i in range(14): polvareda(e,e.f(8.20)+i//4,(-.30+.09*i,.02+.12*math.sin(i*.65),0),n=26,fuerza=.22,semilla=20+i,dura=54)
    polvo(120,(0,-.1,.25),(.9,.7,.4),.0005,(.008,.006,.006))
    lt=luz('AREA',(0,-.55,.30),0.0,(0,0,.1),.3,(1,.62,.3)); e.valor(lt.data,'energy',[(0,0,),(.5,0),(2.2,.9),(3.4,.9),(4.1,0,'e')])
    for q in e.relleno+[e.luna,e.ventana]: v=q.data.energy; e.valor(q.data,'energy',[(0,v*.05),(3.3,v*.12),(5.0,v)])
    e.valor(e.luz_puerta.data,'energy',[(0,0),(3.0,8),(5.,60)])
    e.camara([(0,dict(ve=(),l=(0,-.93,.205),m=(0,-.38,.208),l2=(0,-.87,.205),lente=40,foco=(0,-.38,.205),f=2.2)),
     (3.72,dict(con=[(-.22,.05,.0)],l=(.13,-.50,.075),m=(-.07,-.03,.045),l2=(.10,-.46,.085),m2=(-.08,-.04,.13),lente=30,foco=(-.09,-.05,.04),foco2=(-.09,-.05,.15),f=2.8)),
     (6.02,dict(con=[(.165,-.06,-.005),(.24,.02,.05)],l=(.06,-.60,.115),m=(.105,.0,.125),l2=(.07,-.56,.12),lente=34,foco=(.13,-.02,.07),f=3.5)),
     (8.05,dict(con=[(-.31,.03,0),(.30,.1,0)],l=(-.42,-.70,.19),m=(.02,.06,.11),l2=(-.36,-.66,.18),lente=28,foco=(-.05,-.02,.14),foco2=(-.02,.06,.03),cambio=8.6,f=3.2,golpes=[(8.2,.008)])),
     (10.35,dict(con=[(-.30,.05,0),(-.21,.1,.0)],l=(-.52,-.10,.135),m=(.20,.08,.05),l2=(-.47,-.09,.12),lente=27,foco=(-.24,.05,.04),foco2=(.10,.05,.04),cambio=10.62,f=4.0)),
     (12.05,dict(con=[(-.33,.05,0),(-.20,.09,0)],l=(-.44,-.50,.15),m=(-.27,.01,.10),l2=(-.42,-.46,.14),lente=34,foco=(-.28,.02,.06),f=3.5))])

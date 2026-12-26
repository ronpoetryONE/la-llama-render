from cosas import *
AJUSTES=dict(muestras=22)
SONIDOS=[(38.24,'vela',.35),(39.32,'pizz',.5,'D5'),(40.04,'alas',.5),(40.64,'alas',.35),(41.40,'alas',.3),(41.86,'soplo',.4),(42.38,'pizz',.4,'B3'),(42.88,'tijeras',.7),(43.4,'cuero',.25)]
def pieza(P,m,g=.004): return solo_sombra(placa(P,g,m,'Sombra'))
def construir(s,n):
    """En la pared, las sombras de unas tijeras, un retazo y un carrete son un pajaro. Se mueve la llama y se deshace."""
    e=Escena(s,n); taller(e,relleno=.30,luna=.55); cx,cz=-.42,.42; yp=.86
    v=vela(e,(-.40,-.20,0),.075,energia=4)
    neg=mat('Negro',(0,0,0),1); raiz=bpy.data.objects.new('Pajaro',None); s.collection.objects.link(raiz); raiz.scale=(1.75,)*3
    # las piezas: dos hojas de tijera son las alas, el retazo es el cuerpo y la cola, el carrete la cabeza
    alas=[]
    for sg in(1,-1):
        h=bpy.data.objects.new('Ala',None); s.collection.objects.link(h); h.parent=raiz; L=.165; P=[(-.045,.0),(-.040,.06),(-.012,.62),(0,.66),(.034,.42),(.060,.10),(.052,-.02),(.040,-.12),(.030,-.20),(-.004,-.20),(-.030,-.10)]
        o=pieza([(sg*x*L*1.5,z*L) for x,z in P],neg); o.parent=h; an=[(sg*(.055+.052*math.cos(w))*L,(-.33+.125*math.sin(w))*L) for w in[i*math.tau/22 for i in range(22)]]; ai=[(sg*(.055+.030*math.cos(w))*L,(-.33+.090*math.sin(w))*L) for w in[i*math.tau/22 for i in range(22)]]; vs=[(x,0,z) for x,z in an+ai]; a_=solo_sombra(malla('Aro',vs,[(i,(i+1)%22,22+(i+1)%22,22+i) for i in range(22)],neg)); a_.parent=h; alas.append(h)
    cuerpo=pieza([(-.058,-.012),(-.030,.010),(.010,.020),(.040,.014),(.050,.002),(.034,-.014),(.004,-.022),(-.030,-.020),(-.074,-.040),(-.082,-.020)],neg); cuerpo.parent=raiz
    cab=bpy.data.objects.new('Cab',None); s.collection.objects.link(cab); cab.parent=raiz; c_=pieza([(-.012,-.016),(.012,-.016),(.012,-.011),(.008,-.010),(.008,.010),(.012,.011),(.012,.016),(-.012,.016),(-.012,.011),(-.008,.010),(-.008,-.010),(-.012,-.011)],neg); c_.parent=cab; pico=pieza([(.009,-.004),(.028,.001),(.009,.006)],neg); pico.parent=cab
    F=e.f; d0=41.80
    for f in range(1,n+1):
        t=(f-F(39.18))/24; nace=suave(t/.30); td=(f-F(d0))/24; de=suave(td/.55) if td>0 else 0
        al=(38+26*math.sin((f-F(40.02))*.62)*suave((f-F(40.0))/8)+5*math.sin(f*.2))*(1-de)+de*8
        for sg,h in zip((1,-1),alas): h.rotation_euler=(0,math.radians(sg*al*nace+(1-nace)*sg*4),0); h.location=(0,0,.004-de*.02); h.keyframe_insert('rotation_euler',frame=f); h.keyframe_insert('location',frame=f)
        vu=suave((f-F(40.0))/10)*(1-de); raiz.location=(cx+.045*math.sin((f-F(40))*.115)*vu-.02,yp,cz+.030*math.sin((f-F(40))*.62+2.4)*vu+.030*math.sin((f-F(40))*.09)*vu-.05*(1-nace)-.12*de); raiz.rotation_euler=(0,math.radians(-9*vu+de*10),0)
        cuerpo.location=(-.10*de,0,-.055*de+.012*(1-nace)); cuerpo.rotation_euler=(0,math.radians(50*de+40*(1-nace)),0); cab.location=(.058+.085*de+.05*(1-nace),0,.022-.090*de-.05*(1-nace)); cab.rotation_euler=(0,math.radians(-14*(1-de)-80*(1-nace)),0)
        for o in(raiz,cuerpo,cab): o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
    for o in(raiz,cuerpo,cab,*alas): e._lin(o)
    fo=luz('SPOT',(-.40,-.42,.12),0,(cx,1,cz+.02),.010,(1,.70,.42),angulo=math.radians(40),mezcla=.45); fo.visible_camera=False
    for f in range(1,n+1): fo.data.energy=95*suave((f-F(38.2))/12)*(1+.10*noise.noise(Vector((f*.35,1,2)))+.05*noise.noise(Vector((f*.9,4,2)))); fo.data.keyframe_insert('energy',frame=f); fo.location=(-.40+.006*noise.noise(Vector((f*.3,7,1))),-.42,.12+.004*noise.noise(Vector((f*.35,2,9)))); fo.keyframe_insert('location',frame=f)
    # las cosas de verdad
    tj,A,B=tijeras(.15); tj.location=(-.30,-.135,.004); tj.rotation_euler=(math.radians(-90),0,math.radians(28)); e.valor(A,'rotation_euler',[(37.9,(0,.36,0)),(42.82,(0,.36,0)),(42.90,(0,.03,0),'e'),(43.2,(0,.10,0))]); e.valor(B,'rotation_euler',[(37.9,(0,-.36,0)),(42.82,(0,-.36,0)),(42.90,(0,-.03,0),'e'),(43.2,(0,-.10,0))])
    r=retazo((.10,.20,.34),.12,.09); r.location=(-.43,-.06,0); r.rotation_euler=(0,0,.4); carrete((-.225,-.055,0),.056,(.55,.10,.07))
    g=e.guante(loc=(-.10,.06,.05),semilla=8)
    g.p(37.98,'relajada',gira=150,dobla=6,ant=1); g.p(38.26,'llama',gira=100,rueda=-6,dobla=10,z=.06); g.a(38.9,gira=70,x=-.12)
    g.p(39.34,'susto',gira=28,z=.09,dobla=-6,brillo=1.5); g.a(40.04,'abierta',gira=16,z=.10,rueda=-8,dobla=4); g.p(40.66,'llama',dedos=16,indice=-14,gira=8,dobla=22,x=-.15,y=.16,z=.125,rueda=-14)   # quiere tocarlo
    g.a(41.40,rueda=-6,x=-.17,y=.20); g.p(41.90,'susto',dobla=-8,y=.12,z=.10,rueda=4,brillo=1.0); g.a(42.3,'relajada',dobla=10,z=.06,gira=60)
    g.a(42.62,'pinza',gira=206,x=-.20,y=-.05,z=.0,dobla=52,rueda=-14,ant=6,dur=0); g.p(42.90,dedos=46,dobla=60,ant=2,dur=1); g.p(43.22,'susto',z=.05,dobla=4,y=.0,gira=190); g.a(43.75,'triste',dobla=26,z=.03)
    g.hornea(); estela(e,g)
    e.camara([(37.95,dict(l=(-.12,-.95,.20),m=(-.34,.3,.28),l2=(-.16,-.82,.22),lente=30,f=5.0,foco=(-.30,.9,.40),con=[(-.72,.95,.12),(-.2,.95,.62)],abre=1.5)),
     (39.96,dict(l=(-.24,-.62,.24),m=(-.42,.95,.40),l2=(-.27,-.50,.25),lente=30,f=5.6,foco=(-.40,.98,.40),con=[(-.70,.95,.20),(-.20,.95,.60)],abre=1.5)),
     (42.36,dict(l=(-.20,-.52,.17),m=(-.29,-.06,.05),l2=(-.215,-.47,.16),lente=33,f=4.0,foco=(-.28,-.12,.03),con=[(-.44,-.10,0),(-.21,-.09,0)],abre=1.5))])

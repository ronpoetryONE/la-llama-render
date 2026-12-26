from nucleo import *
from efectos_a import *
from lago import *
from lago import _N
AJUSTES=dict(muestras=28,paso=4)
SONIDOS=[]   # nadie que regrese: solo el agua del ambiente
def construir(s,n):
    # El mismo cuadro de P02, sin llama: el bote deriva, el ultimo humo se suelta y la bruma lo borra todo.
    P,F,fl,l=escena(s,n,energia=0,encendida=[(1,0),(n,0)],calor=0,estrellas=.8,onda=.007,mece=.55,semilla=3,rumbo=-.42,pos=(.1,9,0),vel=.18,ondas_bote=True,fuerza=1.05); s.view_settings.exposure=.55   # el ojo ya se hizo a la noche: el bote se lee tambien en un telefono
    x0,y0=.1,9
    for f in range(1,n+1):   # a la deriva: se aleja y gira despacio
        t=(f-1)/(n-1); P.location=(x0+.25*t,y0+1.5*t,0); P.keyframe_insert('location',frame=f); P.rotation_euler=(math.sin(f*.035)*.010,math.sin(f*.027+1)*.006,-.42-.34*t); P.keyframe_insert('rotation_euler',frame=f)
    bpy.context.scene.frame_set(1)
    pos={}
    for f in range(-60,n+1):
        s.frame_set(max(1,f)); pos[f]=tuple(fl.matrix_world@Vector((0,0,.01)))
    s.frame_set(1)
    h=humo(lambda f:pos[max(-60,min(n,int(round(f))))],-90,1.0,sube=.21,viento=(.045,.0),ancho=.006,amax=5.2,color=(.16,.27,.46),amp=2.6,semilla=5,laminar=.6,filas=220,cols=14,cierre=[(-90,.9),(20,.75),(70,.18),(105,0),(n,0)])
    # la luna, sola, dibuja la borda
    for q,e in(((-9,24,9),32000),((-7,1,5),900)): a=luz('AREA',q,e,(.4,9,.3),5,(.42,.62,1.0)); a.visible_glossy=False
    # la bruma avanza hacia nosotros hasta borrar
    crece=[(1,0),(40,.10),(n,1)]
    for y,h_,a,sem in((9.9,3.4,.80,2.2),(8.4,3.0,.88,6.4),(7.0,2.2,.80,9.6),(5.2,1.3,.55,12.8)):
        o=carta_niebla(y,26,h_,a,sem,vel=.22,rizo=.8,k0=(.12,.55),color=(.036,.070,.128),pie=.55); N=o.data.materials[0].node_tree
        ms=next(q for q in N.nodes if q.type=='MIX_SHADER'); k=_N(N); ms_l=ms.inputs[0].links[0].from_socket; k.pon(ms.inputs[0],k.m('MULTIPLY',ms_l,k.valor(crece)))
    juncos((-1.55,-3.3,0),30,.34,(.55,1.15),3)
    c=camara((-.6,-5.5,.85),(.25,9,1.15),40,foco=(1.2,8.2,.6),f=2.0)
    recorrido(c,[(1,(-.9,-6.0,1.10),(-.2,9,1.12)),(n,(-.82,-6.5,1.18),(-.16,9,1.16))],.008)
    nunca_cero()

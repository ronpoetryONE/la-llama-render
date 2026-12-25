from nucleo import *
from cafe import *
AJUSTES=dict(muestras=48,paso=1)
def construir(s,n):
    # el sol cruza la mesa y enciende las tazas una tras otra; dos hilos de vapor se trenzan
    A,B=(-.088,.0),(.088,.012); local(sol=10,fuerza=2.6); servicio(A,B,cosas=False); arbol(hueco=.16)
    luz('AREA',(-1.2,-1.4,1.6),2.5,(0,0,.8),1.2,(1,.66,.40))
    # una nube baja (panel opaco fuera de cuadro) se retira y deja pasar el sol de izquierda a derecha
    g=plano(3.2,tuple(Vector((0,0,ZM))+SOL_DIR*3.4),mat('Nube',(0,0,0),1)); g.rotation_euler=SOL_DIR.to_track_quat('Z','Y').to_euler(); g.visible_camera=False; g.visible_glossy=False; g.visible_diffuse=False; g.visible_transmission=False
    x0=g.location.copy(); anima(g,'location',[(1,tuple(x0+Vector((1.38,0,0)))),(20,tuple(x0+Vector((1.40,0,0)))),(150,tuple(x0+Vector((2.05,0,0)))),(n,tuple(x0+Vector((2.3,0,0))))])
    c=camara((.05,-1.22,.90),(0,0,.862),85,foco=(0,.0,.80),f=2.8)
    v,fu=tarjeta((0,.006,ZM+.050),.36,.30,[(A[0],0,.025),(B[0],0,.025)],c,fuerza=1.5,W=620,trenza=.036,semilla=3)
    anima(fu,'default_value',[(1,.55),(30,.6),(150,1.9),(n,2.2)])
    recorrido(c,[(1,(-.05,-1.26,.875),(0,0,.850)),(n,(.05,-1.08,.905),(0,0,.868))],.0)

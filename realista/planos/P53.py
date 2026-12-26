from nucleo import *
from cafe import *
AJUSTES=dict(muestras=32,paso=2)
def construir(s,n):
    # el sol cruza la mesa y enciende las tazas una tras otra; dos hilos de vapor se trenzan
    s.cycles.adaptive_threshold=.035; s.cycles.max_bounces=6; s.cycles.diffuse_bounces=2; s.cycles.glossy_bounces=3
    A,B=(-.086,.0),(.086,.012); local(sol=9,fuerza=3,repisa=False); servicio(A,B,cosas=False); arbol(hueco=.16)
    luz('AREA',(-1.2,-1.4,1.6),7,(0,0,.8),1.2,(1,.66,.40))
    # una nube baja (panel opaco fuera de cuadro) se retira y deja pasar el sol de izquierda a derecha
    g=plano(3.2,tuple(Vector((0,0,ZM))+SOL_DIR*3.4),mat('Nube',(0,0,0),1)); g.rotation_euler=SOL_DIR.to_track_quat('Z','Y').to_euler(); g.visible_camera=False; g.visible_glossy=False; g.visible_diffuse=False; g.visible_transmission=False
    x0=g.location.copy(); anima(g,'location',[(1,tuple(x0+Vector((1.38,0,0)))),(20,tuple(x0+Vector((1.40,0,0)))),(150,tuple(x0+Vector((2.05,0,0)))),(n,tuple(x0+Vector((2.3,0,0))))])
    w=s.world.node_tree.nodes['Background'].inputs[1]; anima(w,'default_value',[(1,2.4),(30,2.6),(160,2.8),(n,3.0)])
    c=camara((.05,-1.22,.90),(0,0,.862),85,foco=(0,.0,.80),f=2.8)
    v,fu=tarjeta((0,.006,ZM+.050),.34,.27,[(A[0],0,.023),(B[0],0,.023)],c,fuerza=1.5,color=(1,.74,.46),W=620,trenza=.030,semilla=3)
    anima(fu,'default_value',[(1,.45),(30,.5),(150,1.15),(n,1.35)])
    recorrido(c,[(1,(-.06,-1.40,1.07),(0,0,.846)),(n,(.05,-1.24,1.06),(0,0,.853))],.0)

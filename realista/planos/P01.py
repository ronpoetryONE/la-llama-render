from nucleo import *
AJUSTES=dict(muestras=64)
SONIDOS=[(12,'v2_fosforo',.20),(36,'v2_llamas',.10,'largo')]
def construir(s,n):
    lampara((0,0,0),energia=1.2,rot=.35,encendida=[(1,0),(12,0),(36,.8),(60,1),(n,1)])
    plano(4,(0,0,0),pbr('dark_wooden_planks','2k',.8))
    luz('AREA',(-.8,.9,.7),5,(0,0,.12),.5,FRIO)
    c=camara((.06,-.62,.14),(.10,0,.115),75,foco=(0,0,.10),f=2.8)
    recorrido(c,[(1,(.06,-.66,.14),(.10,0,.115)),(n,(.06,-.5,.135),(.085,0,.11))],.001)

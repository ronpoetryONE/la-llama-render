from nucleo import *
from cafe import *
AJUSTES=dict(muestras=40,paso=2)
def construir(s,n):
    # dos sillas vacias con sus prendas, dos tazas que alguien acaba de servir
    local(sol=16,fuerza=4,color=(1,.76,.48)); servicio(); arbol()
    luz('AREA',(-1.9,-1.7,1.9),26,(0,.6,.9),1.4,(1,.68,.42)); luz('AREA',(2.2,.2,1.7),10,(.4,.6,.9),.8,(1,.62,.34))
    c=camara((-.52,-1.12,1.05),(-.03,.10,.86),35,foco=(-.02,.0,.79),f=2.4)
    for (x,y),se in((TAZA_CUERO,1),(TAZA_MEZ,4)): tarjeta((x,y,ZM+.050),.15,.26,[(0,0,.024)],c,fuerza=1.3,W=300,semilla=se)
    recorrido(c,[(1,(-.54,-1.10,1.02),(-.02,.12,.86)),(n,(.40,-1.00,1.08),(.02,.12,.85))],.0)

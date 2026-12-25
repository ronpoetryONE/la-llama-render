from nucleo import *
from cafe import *
AJUSTES=dict(muestras=40,paso=2)
def construir(s,n):
    # dos sillas vacias con sus prendas, dos tazas que alguien acaba de servir
    local(sol=9); servicio(); arbol()
    luz('AREA',(-1.6,-1.9,1.9),9,(0,.5,.9),1.6,(1,.66,.40))
    c=camara((-.52,-1.12,.96),(-.03,.10,.86),35,foco=(-.02,.0,.79),f=2.4)
    for (x,y),se in((TAZA_CUERO,1),(TAZA_MEZ,4)): tarjeta((x,y,ZM+.050),.15,.26,[(0,0,.024)],c,fuerza=1.6,W=300,semilla=se)
    recorrido(c,[(1,(-.52,-1.12,.93),(-.02,.10,.87)),(n,(.40,-1.02,.97),(.02,.10,.865))],.0)

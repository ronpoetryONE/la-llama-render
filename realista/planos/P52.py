from nucleo import *
from cafe import *
AJUSTES=dict(muestras=40,paso=2)
def construir(s,n):
    local(); servicio(); arbol()
    c=camara((-.80,-1.25,.93),(.02,.02,.80),35,foco=(-.02,-.02,.79),f=2.2)
    for (x,y),se in((TAZA_CUERO,1),(TAZA_MEZ,4)): tarjeta((x,y,ZM+.050),.15,.26,[(0,0,.024)],c,fuerza=1.4,W=300,semilla=se)
    recorrido(c,[(1,(-.80,-1.22,.90),(.06,.02,.815)),(n,(.72,-1.16,.94),(-.05,.0,.80))],.0)

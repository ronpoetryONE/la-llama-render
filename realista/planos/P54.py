from nucleo import *
from cafe import *
AJUSTES=dict(muestras=48,paso=2)
def construir(s,n):
    # el patron (sombras de hojas) y luego quien lo dibuja: la mirada sube hacia el sol
    ojo=(.02,-.42,1.02); local(sol=34,fuerza=2.2,color=(1,.74,.44),ang=.0075); servicio(); arbol(hueco=.05,ojos=[(ojo,.050)],n=3800,dist=3.3,tam=(.075,.055),radio=1.25)
    c=camara((.05,-.80,1.30),(.0,-.02,.75),35,foco=(0,0,.76),f=3.2); L=Vector(ojo); m=tuple(L+SOL_DIR*3.6-Vector((0,0,.30)))
    recorrido(c,[(1,(.05,-.30,1.62),(.02,.01,.75)),(112,(.02,-.36,1.50),(.0,.03,.76)),(n,ojo,m)],.0)
    k=sol_visible(c); anima(k,'default_value',[(1,0),(130,0),(205,1.6),(n,1.8)])
    for (x,y),se in((TAZA_CUERO,1),(TAZA_MEZ,4)): tarjeta((x,y,ZM+.050),.15,.26,[(0,0,.024)],c,fuerza=1.0,W=300,semilla=se)

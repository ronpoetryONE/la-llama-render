from nucleo import *
from cafe import *
AJUSTES=dict(muestras=48,paso=2)
def construir(s,n):
    # el patron (sombras de hojas) y luego quien lo dibuja: la mirada sube hacia el sol
    ojo=(.02,-.62,1.20); local(sol=11); servicio(); arbol(hueco=.10,ojos=[(ojo,.055)],n=3000)
    c=camara((.05,-.80,1.30),(.0,-.02,.75),35,foco=(0,0,.76),f=3.2); L=Vector(ojo); m=tuple(L+SOL_DIR*4.6-Vector((0,0,.35)))
    recorrido(c,[(1,(.10,-.80,1.22),(.02,-.01,.75)),(112,(.03,-.72,1.22),(-.01,.02,.76)),(n,ojo,m)],.0)
    k=sol_visible(c); anima(k,'default_value',[(1,0),(120,0),(200,1),(n,1.05)])
    for (x,y),se in((TAZA_CUERO,1),(TAZA_MEZ,4)): tarjeta((x,y,ZM+.050),.15,.26,[(0,0,.024)],c,fuerza=1.0,W=300,semilla=se)

from nucleo import *
from cafe import *
import cafe
AJUSTES=dict(muestras=28,paso=3)
def construir(s,n):
    # el patron (sombras de hojas) y luego quien lo dibuja: la mirada sube hacia el sol
    s.cycles.adaptive_threshold=.035; s.cycles.max_bounces=6; s.cycles.diffuse_bounces=2; s.cycles.glossy_bounces=3
    cafe.SOL_DIR=SOL_DIR=Vector((0,1.0,.62)).normalized(); ojo=(-.10,-.42,1.02); local(sol=26,fuerza=3.6,ang=.0075); servicio(); arbol(hueco=.05,ojos=[(ojo,.12)],n=5600,dist=3.3,tam=(.060,.045),radio=1.25)
    luz('AREA',(-.9,-1.2,2.3),12,(0,0,.75),1.4,(1,.70,.45))
    c=camara((.05,-.80,1.30),(.0,-.02,.75),35,foco=(0,0,.76),f=1.7); L=Vector(ojo); m=tuple(L+SOL_DIR*2.6-Vector((0,0,.22)))
    recorrido(c,[(1,(.10,-.40,1.66),(.06,-.065,.75)),(112,(.05,-.44,1.56),(.035,-.06,.76)),(n,ojo,m)],.0)
    k=sol_visible(c); anima(k,'default_value',[(1,0),(130,0),(205,4.5),(n,5.0)])
    for (x,y),se in((TAZA_CUERO,1),(TAZA_MEZ,4)): tarjeta((x,y,ZM+.050),.15,.26,[(0,0,.024)],c,fuerza=1.0,W=300,semilla=se)

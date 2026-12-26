from nucleo import *
from espejo import *
AJUSTES=dict(muestras=26,paso=4)
SONIDOS=[]   # nada suena: solo el ambiente de la noche
def construir(s,n):
    # «No conozco a Dios, por lo tanto no me conozco a mi mismo»: el espejo existe, la llama existe, pero no se deja ver.
    M,F=cuarto(n,True); mesa_objetos(False)
    material_vaho(M,n,None,[(-.17,.42,.05,-60,150,.0055),(.135,.34,-.12,20,235,.0065),(.215,.47,.16,-200,-10,.005),(-.255,.18,-.36,-300,40,.006),(-.075,.50,.12,70,260,.005)],.975)
    luz('AREA',(-3.1,-1.7,1.9),92,(0,-.6,1.3),1.6,(.36,.57,1.0),1.8)
    resplandor(F,[(1,3.6),(int(n*.3),4.8),(int(n*.6),3.2),(n,5.0)],.014)
    cielo(None,.10,color=(.25,.4,.8)); s.cycles.glossy_bounces=5
    c=camara(CAM['a'],CAM['am'],36.5,foco=(0,0,1.5),f=2.8); recorrido(c,[(1,CAM['a'],CAM['am']),(n,CAM['b'],CAM['bm'])],.002)

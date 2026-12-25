from nucleo import *
from efectos_a import *
from lago import *
AJUSTES=dict(muestras=40,paso=3)
def construir(s,n):
    # Buscabamos abajo: el bote invertido en el agua negra. La camara levanta la vista y en el horizonte nace una linea de oro.
    alba=[(1,.0),(62,.03),(n-8,1.0),(n,1.0)]
    P,F,fl,l=escena(s,n,energia=0,encendida=[(1,0),(n,0)],calor=0,estrellas=.8,onda=.0055,mece=.45,semilla=3,rumbo=-.62,pos=(0,9,0),vel=.16,alba=alba,niebla_f=.72,ondas_bote=False)
    r=luz('AREA',(-6,60,7),0,(0,9,.4),10,(1,.50,.20)); anima(r.data,'energy',[(60,0),(n-8,5200)])
    luz('AREA',(-9,24,9),900,(.4,9,.3),6,(.42,.62,1.0))
    c=camara((-.6,.2,.95),(0,9,1),40,foco=(0,8.4,0),f=4.0)
    recorrido(c,[(1,(-.55,.9,1.00),(-.05,5.0,-.62)),(54,(-.55,.75,1.00),(-.05,5.0,-.60)),(n-14,(-.55,.2,1.10),(-.05,9,1.30)),(n,(-.55,.1,1.12),(-.05,9,1.36))],.006,foco=False)

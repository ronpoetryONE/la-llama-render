from nucleo import *
from lago import *
AJUSTES=dict(muestras=32)
def construir(s,n):
    # Friedrich: lo pequeno frente a lo inmenso. Lago espejo antes del alba; la llama es lo unico calido.
    P,F,fl,l=escena(s,n)
    juncos((-1.55,-3.3,0),30,.34,(.55,1.15),3); 
    c=camara((-.6,-5.5,.85),(.25,9,1.15),40,foco=(1.2,8.2,.6),f=2.0)
    recorrido(c,[(1,(-.9,-6.2,1.12),(-.2,9,1.12)),(n,(-.2,-1.6,.86),(.05,9,.86))],.010)

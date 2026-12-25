from nucleo import *
from habitacion import *
AJUSTES=dict(muestras=48)
def construir(s,n):
    # a oscuras solo hay formas; al encenderse la lampara se entiende que todo estaba preparado para alguien
    cielo(None,1.0,color=(.010,.022,.060))
    habitacion([(1,0),(158,0),(170,.30),(200,.70),(320,1),(n,1)],155,vela=[(1,0),(226,0),(246,.8),(290,1),(n,1)],energia_vela=24)
    luz('SUN',(-9.5,4.4,5.2),1.7,(-1.1,2.6,.8),.02,LUNA)
    luz('AREA',(-3.75,3.05,1.9),34,(-.5,2.6,.8),1.3,(.34,.52,1),1.6)
    # rebote calido de la propia lampara en el muro de atras: da lectura al cuero y al piecero
    r=luz('AREA',(1.6,-2.6,2.3),0,(-.1,2.4,.6),2.4,(1,.60,.30)); r.visible_glossy=True; anima(r.data,'energy',[(1,0),(158,0),(200,12),(320,22),(n,22)])
    c=camara((-.75,1.30,1.10),(-1.12,2.85,1.02),35,foco=(-1.12,2.65,.95),f=2.8)
    recorrido(c,[(1,(-.70,1.10,1.08),(-1.10,2.80,1.00)),(n,(.22,-3.05,1.58),(.12,2.9,1.04))],.0)

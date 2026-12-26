from nucleo import *
from habitacion import *
from vapor_hilos import tarjeta
AJUSTES=dict(muestras=32)
def construir(s,n):
    # a oscuras solo hay formas; al encenderse la lampara se entiende que todo estaba preparado para alguien
    s.cycles.adaptive_threshold=.035; s.cycles.max_bounces=6; s.cycles.diffuse_bounces=2; s.cycles.glossy_bounces=3
    cielo(None,1.0,color=(.010,.022,.060))
    habitacion([(1,0),(158,0),(170,.30),(200,.70),(320,1),(n,1)],165,vela=[(1,0),(226,0),(246,.8),(290,1),(n,1)],energia_vela=36)
    luz('SUN',(-9.5,4.4,5.2),1.7,(-1.1,2.6,.8),.02,LUNA)
    luz('AREA',(-3.75,3.05,1.9),34,(-.5,2.6,.8),1.3,(.34,.52,1),1.6)
    # rebote calido de la propia lampara en el muro de atras: da lectura al cuero y al piecero
    r=luz('AREA',(1.6,-2.6,2.3),0,(-.1,2.4,.6),2.4,(1,.60,.30)); r.visible_glossy=True; anima(r.data,'energy',[(1,0),(158,0),(200,16),(320,22),(n,20)])
    v,fu=tarjeta((MESA[0]+.27,MESA[1]+.10,.822),.15,.24,[(0,0,.026)],None,color=(1,.72,.46),fuerza=0,W=220,semilla=6); anima(fu,'default_value',[(1,.012),(158,.012),(200,.35),(320,.5),(n,.5)])   # el te esta recien servido
    c=camara((-.75,1.30,1.10),(-1.12,2.85,1.02),35,foco=(-1.12,2.65,.95),f=2.8)
    recorrido(c,[(1,(-.74,.52,1.14),(-1.02,2.80,1.09)),(n,(.22,-3.05,1.56),(.12,2.9,1.06))],.0)

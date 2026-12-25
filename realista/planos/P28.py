from nucleo import *
from oficina import *
AJUSTES=dict(muestras=40,paso=2)
# Londres, 1930: desde la calle, bajo la lluvia. El foco pasa de las gotas al despacho encendido y sin nadie.
def construir(s,n):
    q=materiales(); cuarto(q); ventana(q,.30,4200,44,vel=1.0,rmin=.0011,rmax=.0062)
    escritorio(q); sillon((-.42,2.52,0),math.radians(-24))
    x,y,_=ESC; z=TAPA+.0016
    lampara_banco(q,(x+.10,y-.10,z),math.pi+.18,energia=20)
    papeles(q,(x-.22,y+.10,z),.2,9); libro_cerrado((x+.50,y+.05,z),(0,0,.5),q=q); pluma(q,(x-.14,y+.06,z+.0042),(0,0,.7)); tintero(q,(x-.42,y-.10,z),.3); gafas((x-.22,y+.17,z+.026),(0,0,.35))
    # la visita: silla, maleta de viaje, abrigo y sombrero
    modelo('GreenChair_01','1k',(.62,.42,0),(0,0,math.radians(162)))
    p=modelo('vintage_suitcase','2k',(1.62,.10,0),(0,0,math.radians(-14)))
    for o in mallas(p):
        if '_02_' not in o.name: bpy.data.objects.remove(o)
    p.location=(1.75,.35,0)
    perchero(q,(-1.02,.35,0),math.radians(150))
    luz('AREA',(-1.5,1.3,2.85),34,(-.8,-.6,1.0),.5,(1,.62,.32))       # apliques del cuarto, fuera de cuadro
    luz('AREA',(2.0,.9,2.6),30,(1.2,-.8,.9),.4,(1,.60,.30)); luz('AREA',(.3,-.2,2.95),16,(.3,-1.7,1.4),.9,(1,.62,.34),tam_y=.3)
    cielo(None,.05,color=(.30,.42,.62)); k=luz('AREA',(1.6,5.2,3.6),26,(0,3.2,1.5),1.6,(.45,.62,1.0)); k.visible_camera=False
    polvo(150,(.2,1.2,1.3),(1.6,1.4,.9),.0008,(.01,.01,-.012))
    c=camara((.05,4.0,1.52),(.02,1.2,1.05),35,foco=(.0,YV,1.45),f=2.2)
    recorrido(c,[(1,(-.03,3.72,1.54),(.10,1.2,1.26)),(n,(.03,3.46,1.50),(.14,1.2,1.02))],.003,foco=False)
    anima(c.data.dof,'focus_distance',[(1,.53),(70,.46),(140,2.05),(n,1.98)])

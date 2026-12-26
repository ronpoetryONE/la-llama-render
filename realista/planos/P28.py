from nucleo import *
from oficina import *
AJUSTES=dict(muestras=24,paso=3)
SONIDOS=[]
# Londres, 1930: desde la calle, bajo la lluvia. El foco pasa de las gotas al despacho encendido y sin nadie.
def construir(s,n):
    q=materiales(); cuarto(q); ventana(q,.30,7600,60,vel=1.0,rmin=.0012,rmax=.0062)
    escritorio(q); sillon((-.42,2.52,0),math.radians(-24))
    x,y,_=ESC; z=TAPA+.0016
    lampara_banco(q,(x+.10,y-.10,z),math.pi+.18,energia=32)
    papeles(q,(x-.22,y+.10,z),.2,9); libro_cerrado((x+.50,y+.05,z),(0,0,.5),q=q); pluma(q,(x-.14,y+.06,z+.0042),(0,0,.7)); tintero(q,(x-.42,y-.10,z),.3); gafas((x-.22,y+.17,z+.026),(0,0,.35))
    # la visita: silla, maleta de viaje, abrigo y sombrero
    modelo('GreenChair_01','1k',(.62,.42,0),(0,0,math.radians(162)))
    p=modelo('vintage_suitcase','2k',(1.62,.10,0),(0,0,math.radians(-14)))
    for o in mallas(p):
        if '_02_' not in o.name: bpy.data.objects.remove(o)
    p.location=(1.95,.45,0)
    perchero(q,(-1.05,-.15,0),math.radians(150)).scale=(.93,)*3
    modelo('fancy_picture_frame_01','2k',(1.92,-1.885,1.62),(0,0,math.pi),1.25)
    luz('AREA',(-1.5,1.3,2.85),46,(-.8,-.6,1.0),.5,(1,.62,.32))       # apliques del cuarto, fuera de cuadro
    luz('AREA',(2.0,.9,2.6),42,(1.2,-.4,.7),.4,(1,.60,.30)); luz('AREA',(.3,-.2,2.95),22,(.3,-1.7,1.4),.9,(1,.62,.34),tam_y=.3)
    cielo(None,.22,color=(.30,.42,.62)); k=luz('AREA',(1.6,5.2,3.6),26,(0,3.2,1.5),1.6,(.45,.62,1.0)); k.visible_camera=False
    polvo(150,(.2,1.2,1.3),(1.6,1.4,.9),.0008,(.01,.01,-.012))
    c=camara((.05,4.0,1.52),(.02,1.2,1.05),28,foco=(.0,YV,1.45),f=2.2)
    recorrido(c,[(1,(-.02,3.70,1.53),(.10,1.2,1.24)),(n,(.02,3.44,1.52),(.10,1.2,1.19))],.003,foco=False)
    anima(c.data.dof,'focus_distance',[(1,.51),(70,.43),(140,2.03),(n,1.96)]); anima(c.data.dof,'aperture_fstop',[(1,1.5),(80,1.5),(140,2.4),(n,2.4)])

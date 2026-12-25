from nucleo import *
from oficina import *
AJUSTES=dict(muestras=40,paso=3)
# El otro lado del escritorio: el sillon vacio del apostol contra la ventana lluviosa. La luz se abre paso y descubre el libro cerrado.
def construir(s,n):
    q=materiales(); cuarto(q,estante=False); ventana(q,.25,2600,22,vel=.8,rmin=.0013,rmax=.0065); londres(4.2)
    escritorio(q); sillon((.02,2.50,0),math.radians(7))
    x,y,_=ESC; z=TAPA+.0016
    lampara_banco(q,(x-.56,y+.16,z),.25,energia=11)
    libro_cerrado((x+.27,y-.20,z),(0,0,math.radians(-24)),q=q)
    gafas((x+.02,y-.17,z+.0232),(0,0,math.radians(197)))
    papeles(q,(x-.10,y-.16,z),.12,9); pluma(q,(x-.03,y-.285,z+.0042),(0,0,math.radians(28))); tintero(q,(x-.33,y+.05,z),.3)
    modelo('fancy_picture_frame_01','2k',(1.40,YV-.005,1.52),(0,0,0),1.15)
    # cielo encapotado que se abre: fria al principio, luego un rayo calido y bajo sobre el libro
    a=luz('AREA',(0,4.3,2.3),150,(0,1.6,.8),2.2,(.58,.74,1.0),tam_y=2.0); a.visible_camera=False; a.visible_transmission=False; anima(a.data,'energy',[(1,150),(120,150),(n,80)])
    r=luz('SPOT',(-.74,7.0,2.86),0,(x+.27,y-.20,z+.05),.05,(1,.70,.38),angulo=math.radians(5.4),mezcla=1); anima(r.data,'energy',[(1,0),(105,120),(190,5200),(n,6500)])
    luz('AREA',(-2.1,.9,2.0),30,(.1,2.4,.75),.8,(1,.70,.42))
    polvo(170,(x+.1,y+.35,1.15),(1.3,.9,.8),.00045,(.02,-.02,-.015),(1,.95,.85))
    c=camara((.16,.42,1.10),(.10,2.4,.88),40,foco=(.05,2.3,.9),f=2.0)
    recorrido(c,[(1,(-.04,.30,1.20),(.0,2.4,.98)),(n,(.17,.52,1.12),(.15,2.4,.61))],.003,foco=False)
    d=lambda f,p: (Vector(p)-c.location).length
    anima(c.data.dof,'focus_distance',[(1,2.02),(95,1.96),(165,.88),(n,.84)])

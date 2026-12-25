from nucleo import *
from espejo import *
AJUSTES=dict(muestras=28)
def construir(s,n):
    # El mismo espejo, el mismo encuadre. «Conozco a Dios, por lo tanto puedo conocer quien soy»: entra el sol, el vaho se abre y la llama aparece.
    M,F=cuarto(n,False); mesa_objetos(True)
    material_vaho(M,n,[(1,.02),(14,.03),(62,.20),(112,.52),(160,.95),(n,1.0)],[(-.17,.42,-.40,-60,95,.0055),(.115,.30,-.44,10,100,.0065),(.215,.47,-.30,-160,60,.005),(-.255,.18,-.45,-120,40,.006),(.03,.33,-.45,40,120,.005)],.975)
    resplandor(F,[(1,9),(50,8),(84,0),(n,0)],.014); vu=luz('POINT',(.07,-.60,1.30),0,tam=.03,color=LLAMA); vu.visible_glossy=False; vu.visible_camera=False; anima(vu.data,'energy',[(1,0),(60,.0),(120,.55),(n,.6)])   # la llama devuelta por el espejo tine el laton
    d=Vector((1,.60,-.235)); so=luz('SUN',tuple(-d*6),0,(0,0,0),.012,(1,.73,.46)); anima(so.data,'energy',[(1,.4),(70,5.4),(n,6.4)])
    ce=Vector((-2.6,-1.68,1.68))-d*1.5; hojas(tuple(ce),tuple(d),n,150,(2.4,2.4),5,.10,.03)
    v=luz('AREA',(-3.1,-1.7,1.9),40,(0,-.6,1.3),1.6,(1,.80,.60),1.8); anima(v.data,'energy',[(1,34),(70,48),(n,55)])
    cielo(None,.16,color=(1,.78,.55)); s.cycles.glossy_bounces=5
    polvo(260,(-.6,-.8,1.5),(2.6,1.5,1.3),.0011,(.03,.01,-.01))
    c=camara(CAM['a'],CAM['am'],36.5,foco=(0,0,1.5),f=2.8); recorrido(c,[(1,CAM['a'],CAM['am']),(n,CAM['b'],CAM['bm'])],.002,foco=False)
    for f in range(1,n+1): c.data.dof.focus_distance=-c.location.y+mezcla(0,.80,suave((f-50)/80)); c.data.dof.keyframe_insert('focus_distance',frame=f)   # el foco cruza el vidrio y llega a la llama

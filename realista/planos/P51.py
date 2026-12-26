from nucleo import *
from habitacion import *
AJUSTES=dict(muestras=28)
def construir(s,n):
    # la misma habitacion; la puerta se abre sola y el alba entra hasta nuestros pies. En el umbral espera el farol.
    s.cycles.adaptive_threshold=.035; s.cycles.max_bounces=6; s.cycles.diffuse_bounces=2; s.cycles.glossy_bounces=3
    cielo('qwantani_sunrise',.30,giro=-2.13,color=(1,.84,.70))
    R=habitacion([(1,0),(n,0)],1,silla=None); px,pw,ph=PUERTA; p=R['puerta']
    for f in range(1,n+1): t=max(0,min(1,(f-10)/140)); p.rotation_euler=(0,0,-math.radians(106)*(suave(t)*.7+t*.3 if t<1 else 1)); p.keyframe_insert('rotation_euler',frame=f)
    caja((1.9,1.0,.10),(px,YF+.28+.50,-.045),pbr('concrete_floor_worn_001','2k',.7,1,tinte=(.34,.29,.24)),.014)
    lampara((px-.02,YF+.17,.019),energia=9,rot=.5,brillo=4.0)
    d=Vector((math.sin(.07),math.cos(.07),math.tan(math.radians(10)))); luz('SUN',tuple(d*10),5,(0,0,0),.012,(1,.60,.30))
    luz('AREA',(-3.75,3.05,1.9),46,(-.5,2.6,.8),1.3,(.34,.52,1),1.6)
    b=luz('AREA',(px,YF+.35,1.25),0,(px,1,.5),.9,(1,.62,.36),1.9); anima(b.data,'energy',[(1,0),(12,0),(120,46),(n,60)])
    polvo(420,(px,3.2,1.0),(1.3,3.6,1.9),.0011)
    c=camara((.62,-.9,1.35),(.62,5,1.05),35,foco=(px,YF+.17,.15),f=2.8)
    recorrido(c,[(1,(.62,-1.6,1.46),(.62,5,.86)),(n,(.62,2.35,.36),(.62,5,.56))],.0)

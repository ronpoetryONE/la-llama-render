from nucleo import *
from habitacion import *
AJUSTES=dict(muestras=40)
def construir(s,n):
    # la misma habitacion; la puerta se abre sola y el alba entra hasta nuestros pies. En el umbral espera el farol.
    cielo('qwantani_sunrise',1.0,giro=0,color=(1,.86,.74))
    R=habitacion([(1,0),(n,0)],1)
    px,pw,ph=PUERTA; p=R['puerta']
    for f in range(1,n+1): t=max(0,min(1,(f-14)/138)); p.rotation_euler=(0,0,-math.radians(104)*(suave(t)*.7+t*.3 if t<1 else 1)); p.keyframe_insert('rotation_euler',frame=f)
    pi=pbr('stone_wall_04' if False else 'old_stone_wall','2k',.8,1); caja((1.7,.62,.10),(px,YF+.28+.31,-.045),pbr('concrete_floor_worn_001','2k',.7,1,tinte=(.8,.74,.66)),.014)
    lampara((px+.02,YF+.20,.020),energia=5,rot=.5)
    luz('AREA',(-3.75,3.05,1.9),14,(-.5,2.6,.8),1.3,(.34,.52,1),1.6)
    c=camara((.62,-.9,1.35),(.62,5,1.05),32,foco=(px,YF+.2,.2),f=2.8)
    recorrido(c,[(1,(.62,-1.15,1.36),(.62,5,1.10)),(n,(.62,.15,1.22),(.62,5,1.00))],.0)

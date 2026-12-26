from nucleo import *
from efectos_a import *
from lago import *
AJUSTES=dict(muestras=24,paso=3)
SONIDOS=[]   # el agua ya suena en el ambiente
def construir(s,n):
    # Buscabamos abajo: el bote invertido en el agua negra. La camara levanta la vista y en el horizonte nace una linea de oro.
    alba=[(1,.0),(62,.03),(n-8,.85),(n,.88)]
    P,F,fl,l=escena(s,n,energia=0,encendida=[(1,0),(n,0)],calor=0,estrellas=.3,onda=.0055,mece=.45,semilla=3,rumbo=-.62,pos=(0,9,0),vel=.16,alba=alba,niebla_f=.72,ondas_bote=False,fuerza=1.35)
    bg=s.world.node_tree.nodes['Background'].inputs[1]   # el ojo se acostumbra a lo oscuro: el agua se lee
    for f in range(1,n+1): bg.default_value=mezcla(2.3,1.35,suave((f-50)/70)); bg.keyframe_insert('default_value',frame=f)
    r=luz('AREA',(-6,60,7),0,(0,9,.4),10,(1,.50,.20)); anima(r.data,'energy',[(60,0),(n-8,5200)])
    r.visible_glossy=False
    for q,e in(((-9,24,9),9000),((-7,1,5),230)): a=luz('AREA',q,e,(.4,9,.3),5,(.42,.62,1.0)); a.visible_glossy=False
    c=camara((-.6,.2,.95),(0,9,1),40,foco=(0,8.4,0),f=4.0)
    recorrido(c,[(1,(-.55,.75,1.02),(.42,9,-1.44),54),(58,(-.55,.65,1.02),(.42,9,-1.40),53),(n-20,(-.55,-.1,1.12),(-.02,9,1.02),40.5),(n,(-.55,-.2,1.13),(-.03,9,1.06),40)],.006,foco=False)
    nunca_cero()

from nucleo import *
from efectos_a import *
from lago import carta_niebla
AJUSTES=dict(muestras=40,paso=2)
ENCIENDE=12   # el roce del fosforo; la mecha prende medio segundo despues, con el segundo golpe del mismo sonido
SONIDOS=[(ENCIENDE,'v2_fosforo',.20)]
def construir(s,n):
    # Casi negro: apenas el perfil azul de un farol. Una chispa en la mecha, la llama duda, crece, y con ella aparece el mundo. A la derecha, vacio para el titulo.
    s.cycles.adaptive_threshold=.03; halo(.40,.5,1.0); s.cycles.transparent_max_bounces=24
    enc=[(1,0),(ENCIENDE+2,0),(ENCIENDE+8,.34),(ENCIENDE+13,.20),(36,.78),(44,.68),(62,1),(n,1)]
    P,fl,l=lampara((0,0,0),energia=2.0,rot=.35,encendida=enc,brillo=.62)
    pabilo(P,[(1,0),(ENCIENDE-1,0),(ENCIENDE+2,10.),(ENCIENDE+14,7.),(48,1.2),(n,.8)])
    plano(4,(0,0,0),pbr('dark_wooden_planks','2k',.8))
    luz('AREA',(-.8,.9,.7),5,(0,0,.12),.5,FRIO); luz('AREA',(.55,.95,.55),2.2,(0,0,.13),.35,(.42,.62,1.0))   # perfil frio del laton, por los dos cantos
    for y,c_,ra,q in((.16,.0100,.10,2.),(.42,.0060,.16,5.)): g=carta_niebla(y,2.2,1.2,.0,q,fl,c_,ra,rizo=9.,brillo=enc); g.location.z=-.4   # el aire se tine alrededor
    polvo(70,(0,.02,.13),(.34,.30,.22),.00028,(.012,0,.020),(1,.85,.65))
    c=camara((.06,-.62,.14),(.10,0,.115),75,foco=(0,0,.10),f=2.8)
    recorrido(c,[(1,(.050,-.67,.137),(.096,0,.113)),(n,(.050,-.53,.128),(.082,0,.110))],.001)
    nunca_cero()

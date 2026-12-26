from nucleo import *
from efectos_a import *
from efectos_a import _N
from lago import *
AJUSTES=dict(muestras=32,paso=2)
APAGA=84    # muere al llegar la voz a «ese pequeno yo soy»
RAFAGA=41   # nace la rafaga; su golpe mas fuerte (35 cuadros despues) es el que la vence
SONIDOS=[(RAFAGA,'wind',.17,'largo')]
def construir(s,n):
    # «Renunciar a ese pequeno yo soy»: la llama se dobla, resiste, y se extingue. Queda la brasa y un humo hermoso a contraluz azul.
    cielo_noche(.55,0,0); cerros(); agua(5000,loc=(0,0,-.75),onda=.012,escala=.7); s.cycles.adaptive_threshold=.03; halo(.40,.5,1.0); s.cycles.transparent_max_bounces=40; s.cycles.max_bounces=12
    enc=[(1,1),(36,1),(46,.62),(54,1.08),(63,.42),(71,.95),(78,.36),(APAGA-2,.26),(APAGA,.0),(n,0)]   # cae, se levanta, cae, se levanta, y no vuelve
    vi=[(1,0),(22,.05),(36,.30),(46,.85),(54,.15),(63,1.05),(71,.20),(78,1.2),(APAGA,.8),(n,0)]
    P,fl,l=lampara((0,0,0),energia=2.4,rot=.35,encendida=enc,viento=vi,brillo=.85)
    tab=pbr('weathered_brown_planks','2k',1.6,1,tinte=(.55,.48,.42)); caja((1.6,.42,.03),(0,.02,-.015),tab,.004)
    pabilo(P,[(1,.5),(APAGA-10,1.),(APAGA-1,9.),(APAGA+7,6.5),(n-6,1.2),(n,.8)])   # la brasa queda a la vista cuando la llama se va, y se enfria a trozos
    br=luz('POINT',(0,-.004,LLAMA_Z+.006),.0,tam=.003,color=(1,.2,.03)); br.visible_camera=br.visible_glossy=br.visible_transmission=False; anima(br.data,'energy',[(APAGA-6,0),(APAGA,.05),(n,.008)])
    # humo: nace cuando muere la llama; sube recto dentro del vidrio y se rompe afuera
    humo((0,0,LLAMA_Z+.003),APAGA-3,3.0,sube=.24,viento=(.11,.004),ancho=.0010,amax=1.75,color=(.42,.62,1.0),amp=3.6,semilla=2,laminar=.30,filas=320,cols=20,hojas=3,guia=.44,velo=.035,filo=4.5)

    # contraluz de luna detras a la derecha; la llama es la otra unica fuente
    luz('AREA',(.55,.95,.55),13,(0,0,.13),.45,(.42,.62,1.0)); luz('AREA',(-.75,.55,.30),2.6,(0,0,.12),.30,(.36,.56,1.0))
    H=carta_niebla(1.6,4,2.4,.35,4.1,color=(.020,.045,.095),rizo=3.0); H.location.z=-.75
    # el aire alrededor vive de esa llama: cuando se va, medio cuadro pasa del ambar al azul
    for y,c_,ra,x_ in((.16,.0125,.17,2.),(.42,.0085,.30,5.)): g=carta_niebla(y,2.2,1.2,.0,x_,fl,c_,ra,rizo=9.,brillo=[(f,max(0.,v)) for f,v in enc]); g.location.z=-.4
    polvo(90,(0,0,.15),(.6,.4,.3),.00030,(.03,0,.006),(.8,.88,1.0))
    # se acerca mientras lucha, se queda con la brasa un instante, y solo despues sigue al humo
    c=camara((-.05,-.62,.125),(.035,0,.108),100,foco=(0,0,.10),f=3.5)
    recorrido(c,[(1,(-.05,-.60,.122),(.040,0,.1075)),(APAGA,(-.042,-.485,.115),(.032,0,.1035)),(APAGA+13,(-.042,-.500,.118),(.034,0,.108)),(n+10,(-.035,-.90,.205),(.066,0,.215))],.0005)
    nunca_cero()

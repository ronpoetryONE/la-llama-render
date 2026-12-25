from nucleo import *
from efectos_a import *
from efectos_a import _N
from lago import *
AJUSTES=dict(muestras=48,paso=2)
APAGA=84
def construir(s,n):
    # «Renunciar a ese pequeno yo soy»: la llama se dobla, resiste, y se extingue. Queda la brasa y un humo hermoso a contraluz azul.
    cielo_noche(.55,0,0); cerros(); agua(5000,loc=(0,0,-.75),onda=.012,escala=.7); s.cycles.adaptive_threshold=.03; halo(.40,.5,1.0); s.cycles.transparent_max_bounces=40; s.cycles.max_bounces=12
    enc=[(1,1),(38,1),(50,.72),(58,.95),(68,.55),(74,.70),(APAGA-3,.34),(APAGA,.0),(n,0)]
    vi=[(1,0),(22,.04),(38,.75),(47,.35),(56,.95),(64,.45),(76,1.15),(APAGA,.8),(n,0)]
    P,fl,l=lampara((0,0,0),energia=2.4,rot=.35,encendida=enc,viento=vi,brillo=.75)
    tab=pbr('weathered_brown_planks','2k',1.6,1,tinte=(.55,.48,.42)); caja((1.6,.42,.03),(0,.02,-.015),tab,.004)
    # brasa del pabilo
    M,k,o=vacio('Brasa'); no=k.ruido(k.n('ShaderNodeTexCoord').outputs['Object'],2.4,3,w=k.tiempo(.8)); e=k.n('ShaderNodeEmission'); e.inputs[0].default_value=(1,.13,.012,1); k.pon(e.inputs[1],k.m('MULTIPLY',k.valor([(1,0),(APAGA-12,.0),(APAGA,5.5),(APAGA+10,3.4),(n,1.1)]),k.mr(no,.3,.7,.35,1.5))); k.pon(o.inputs[0],e.outputs[0])
    b=bpy.data.objects.new('Brasa',__import__('efectos_a')._esf(3).copy()); s.collection.objects.link(b); b.data.materials.clear(); b.data.materials.append(M); b.location=(0,0,LLAMA_Z+.0012); b.scale=(.0021,.0008,.0010)
    br=luz('POINT',(0,-.004,LLAMA_Z+.006),.0,tam=.003,color=(1,.2,.03)); anima(br.data,'energy',[(APAGA-6,0),(APAGA,.05),(n,.008)])
    # humo: nace cuando muere la llama; sube recto dentro del vidrio y se rompe afuera
    humo((0,0,LLAMA_Z+.003),APAGA-5,2.6,sube=.175,viento=(.030,.004),ancho=.0014,amax=1.7,color=(.42,.62,1.0),amp=1.25,semilla=2,laminar=.38,filas=300,cols=18,hojas=2)
    # contraluz de luna detras a la derecha; la llama es la otra unica fuente
    luz('AREA',(.55,.95,.55),13,(0,0,.13),.45,(.42,.62,1.0)); luz('AREA',(-.75,.55,.30),2.6,(0,0,.12),.30,(.36,.56,1.0))
    H=carta_niebla(1.6,4,2.4,.35,4.1,color=(.020,.045,.095),rizo=3.0); H.location.z=-.75
    polvo(90,(0,0,.15),(.6,.4,.3),.00030,(.03,0,.006),(.8,.88,1.0))
    c=camara((-.05,-.62,.125),(.035,0,.108),85,foco=(0,0,.10),f=3.2)
    recorrido(c,[(1,(-.05,-.60,.128),(.040,0,.110)),(APAGA-14,(-.045,-.545,.124),(.036,0,.108)),(n,(-.035,-.80,.170),(.050,0,.172))],.0006)

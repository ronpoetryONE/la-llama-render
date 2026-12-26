from nucleo import *
from efectos_a import *
from efectos_a import _N
from lago import *
AJUSTES=dict(muestras=36,paso=2)
APAGA=84
def construir(s,n):
    # «Renunciar a ese pequeno yo soy»: la llama se dobla, resiste, y se extingue. Queda la brasa y un humo hermoso a contraluz azul.
    cielo_noche(.55,0,0); cerros(); agua(5000,loc=(0,0,-.75),onda=.012,escala=.7); s.cycles.adaptive_threshold=.03; halo(.40,.5,1.0); s.cycles.transparent_max_bounces=40; s.cycles.max_bounces=12
    enc=[(1,1),(38,1),(50,.72),(58,.95),(68,.55),(74,.70),(APAGA-3,.34),(APAGA,.0),(n,0)]
    vi=[(1,0),(22,.04),(38,.75),(47,.35),(56,.95),(64,.45),(76,1.15),(APAGA,.8),(n,0)]
    P,fl,l=lampara((0,0,0),energia=2.4,rot=.35,encendida=enc,viento=vi,brillo=.55)
    tab=pbr('weathered_brown_planks','2k',1.6,1,tinte=(.55,.48,.42)); caja((1.6,.42,.03),(0,.02,-.015),tab,.004)
    # el pabilo: cinta de algodon chamuscada; su borde queda en brasa y se enfria a trozos
    M=mat('Pabilo',(.30,.25,.19),.95); M.cycles.emission_sampling='NONE'; k=_N(M.node_tree); b=M.node_tree.nodes['Principled BSDF']; tc=k.n('ShaderNodeTexCoord').outputs['Object']; sx=k.n('ShaderNodeSeparateXYZ'); k.pon(sx.inputs[0],tc); no=k.ruido(tc,900,4,w=k.tiempo(.5)); z=k.m('ADD',sx.outputs[2],k.m('MULTIPLY',k.m('SUBTRACT',no,.5),.0016))
    k.pon(b.inputs['Base Color'],k.mix(k.mr(z,.0010,.0032),(.030,.022,.015),(.004,.0035,.0035))); b.inputs['Emission Color'].default_value=(1,.10,.008,1)
    cal=k.valor([(1,.12),(APAGA-10,.4),(APAGA-2,7.5),(APAGA+8,5.),(n,1.6)]); k.pon(b.inputs['Emission Strength'],k.m('MULTIPLY',k.m('MULTIPLY',cal,k.mr(z,.0033,.0047)),k.mr(no,.38,.66,.05,1.6)))
    o=malla('Pabilo',[((i/28-.5)*.0074,(j/6-.5)*.0019,0) for j in range(7) for i in range(29)]+[((i/28-.5)*.0074+.0003*noise.noise(Vector((i*.7,j,3))),(j/6-.5)*.0019+.0003*noise.noise(Vector((i*.5,j,8))),.0040+.0011*noise.noise(Vector((i*.45,j*.5,1)))-.0009*abs(i/14-1)**3) for j in range(7) for i in range(29)],[(203+j*29+i,204+j*29+i,233+j*29+i,232+j*29+i) for j in range(6) for i in range(28)]+[(i,i+1,204+i,203+i) for i in range(28)]+[(175+i,174+i,377+i,378+i) for i in range(28,0,-1)]+[(j*29,203+j*29,232+j*29,29+j*29) for j in range(6)]+[(28+j*29,57+j*29,260+j*29,231+j*29) for j in range(6)],M,True); o.location=(0,0,LLAMA_Z-.0030); o.rotation_euler=(0,0,.0); o.parent=P
    br=luz('POINT',(0,-.004,LLAMA_Z+.006),.0,tam=.003,color=(1,.2,.03)); br.visible_camera=br.visible_glossy=br.visible_transmission=False; anima(br.data,'energy',[(APAGA-6,0),(APAGA,.05),(n,.008)])
    # humo: nace cuando muere la llama; sube recto dentro del vidrio y se rompe afuera
    humo((0,0,LLAMA_Z+.003),APAGA-3,2.4,sube=.24,viento=(.11,.004),ancho=.0010,amax=1.75,color=(.42,.62,1.0),amp=3.6,semilla=2,laminar=.30,filas=320,cols=20,hojas=3,guia=.44,velo=.035,filo=4.5)

    # contraluz de luna detras a la derecha; la llama es la otra unica fuente
    luz('AREA',(.55,.95,.55),13,(0,0,.13),.45,(.42,.62,1.0)); luz('AREA',(-.75,.55,.30),2.6,(0,0,.12),.30,(.36,.56,1.0))
    H=carta_niebla(1.6,4,2.4,.35,4.1,color=(.020,.045,.095),rizo=3.0); H.location.z=-.75
    polvo(90,(0,0,.15),(.6,.4,.3),.00030,(.03,0,.006),(.8,.88,1.0))
    c=camara((-.05,-.62,.125),(.035,0,.108),85,foco=(0,0,.10),f=3.2)
    recorrido(c,[(1,(-.05,-.60,.128),(.040,0,.110)),(APAGA-14,(-.045,-.545,.124),(.036,0,.108)),(APAGA+6,(-.043,-.56,.128),(.038,0,.116)),(n,(-.035,-.84,.195),(.062,0,.205))],.0006)
    nunca_cero()

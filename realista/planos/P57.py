from nucleo import *
from origen import *
from lago import juncos,cerros,vacio
from lago import _N
from halo import halo
AJUSTES=dict(muestras=28,paso=5)
SONIDOS=[(1,'v2_amb_noche',.05,'largo'),(96,'v2_respiro',.10)]
BLANCO=172       # «...dejar de sufrir»: ya solo queda blanco
def construir(s,n):
    # El lago del comienzo, el mismo encuadre, sin llama y sin nadie: un amanecer sin sol. La niebla se lleva primero los cerros, luego el agua, al final el farol.
    k=_N(s.world.node_tree); bg=s.world.node_tree.nodes['Background']; sx=k.n('ShaderNodeSeparateXYZ'); tc=k.n('ShaderNodeTexCoord').outputs['Generated']; k.pon(sx.inputs[0],tc); z=k.m('ABSOLUTE',sx.outputs[2])
    nb=k.mr(k.ruido(k.mapa(tc,(1.5,1.5,11)).outputs[0],1.6,6,rug=.58),.36,.72); c=k.mix(k.mr(z,0,.50),(.50,.545,.585),(.235,.285,.345)); c=k.mix(k.m('MULTIPLY',nb,.42),c,(.60,.625,.645)); k.pon(bg.inputs[0],c); bg.inputs[1].default_value=1.
    s.cycles.adaptive_threshold=.04; s.cycles.transparent_max_bounces=40
    # muelle viejo: entra desde la izquierda y termina en nada
    P,F,fl,l=bote((0,9,0),rumbo=-.62,energia=0,encendida=[(1,0),(n,0)],mece=.35,semilla=3)
    gris=dict(oro=None)
    g=lambda c_,s_:(lambda x:.30+.95*math.exp(-((x-c_)/s_)**2))
    cerro(1500,-1300,1300,250,2.3,420,forma=lambda x:.22+1.05*math.exp(-((x-230)/300)**2)+.55*math.exp(-((x+430)/170)**2),alto=200,cerca=(.185,.225,.27),lejos=(.44,.485,.525))
    cerro(800,-760,760,88,5.1,260,forma=g(-330,240),alto=80,cerca=(.13,.165,.20),lejos=(.42,.465,.505))
    arboleda(235,-190,-26,11,8,alto=14,cerca=(.075,.098,.118),lejos=(.38,.42,.46),forma=lambda x:min(1,(-26-x)/30)**.7 if x<-26 else 0)
    agua(5000,onda=.006,escala=.7,vel=.18,color=(.010,.016,.020),estela=P)
    crece=lambda a,b,f,v0=0.,v1=1.: mezcla(v0,v1,suave((f-a)/(b-a)))
    # la niebla llega en capas, desde el fondo hacia nosotros
    R=random.Random(5)
    def velo(y,alto,sem,a,b,rizo=1.,k0=(.18,.60),v0=.25,v1=1.,vel=.20,tono=(.62,.655,.685),muro=True):
        M,k,out=vacio('Velo'); g=k.n('ShaderNodeNewGeometry').outputs['Position']; sx=k.n('ShaderNodeSeparateXYZ'); k.pon(sx.inputs[0],g); sc=max(1.,y/12.)
        co=k.n('ShaderNodeCombineXYZ'); k.pon(co.inputs[0],k.m('ADD',sx.outputs[0],k.tiempo(vel))); co.inputs[1].default_value=sem*13.7; k.pon(co.inputs[2],sx.outputs[2]); r=k.ruido(k.mapa(co.outputs[0],(.34/sc*rizo,1,.85/sc*rizo)).outputs[0],1,5,w=k.tiempo(.07),rug=.55)
        u=k.valor([(1,0.),(a,0.),(b,1.),(n,1.)] if a>1 else [(1,0.),(b,1.),(n,1.)])      # frente: el umbral baja y lo ralo se cierra
        d=k.mr(k.m('ADD',r,k.m('MULTIPLY',u,.62)),*k0); al=k.m('ADD',v0,k.m('MULTIPLY',u,v1-v0)); zz=k.m('DIVIDE',sx.outputs[2],k.m('ADD',alto,k.m('MULTIPLY',u,alto*5.))); d=k.m('MULTIPLY',k.m('MULTIPLY',d,al),k.m('POWER',k.m('SUBTRACT',1.,zz,sat=True),1.3)); d=k.m('MULTIPLY',d,k.mr(sx.outputs[2],-.02,alto*.25,.25,1))
        e=k.n('ShaderNodeEmission'); k.pon(e.inputs[0],k.mix(k.valor([(1,0.),(n-20,1.),(n,1.)]),tono,(.80,.81,.815))); tr=k.n('ShaderNodeBsdfTransparent'); ms=k.n('ShaderNodeMixShader'); k.pon(ms.inputs[0],d); k.pon(ms.inputs[1],tr.outputs[0]); k.pon(ms.inputs[2],e.outputs[0]); k.pon(out.inputs[0],ms.outputs[0])
        w=y*2.8+26; o=malla('Velo',[(-w/2,y,0),(w/2,y,0),(w/2,y,alto*6.2),(-w/2,y,alto*6.2)],[(0,1,2,3)],M); o.visible_shadow=False; o.visible_diffuse=False; return o
    for y,h,se,a,b in((900,60,1.1,1,70),(420,34,2.7,1,80),(150,15,4.9,8,92),(70,7.5,6.1,22,104),(34,4.0,8.3,38,116),(19,2.4,3.9,52,130),(12.2,1.7,5.5,66,142)): velo(y,h,se,a,b,vel=.10+.12*R.random())
    velo(10.7,1.5,7.7,84,156,v0=.12); velo(7.3,1.2,2.3,104,166,v0=.10,k0=(.30,.72)); velo(5.4,.95,9.1,112,170,v0=.10,k0=(.34,.74)); velo(3.0,.7,4.4,122,BLANCO+6,v0=.10,k0=(.38,.76))
    # el ultimo velo va pegado a la lente: el blanco final es completo y uniforme
    c=camara((-.6,-5.5,.85),(.25,9,1.15),40,foco=(1.2,8.2,.6),f=2.8)
    M,k,out=vacio('Final'); e=k.n('ShaderNodeEmission'); k.pon(e.inputs[0],k.mix(k.valor([(1,0.),(100,0.),(BLANCO,1.),(n,1.)]),(.72,.75,.775),(2.5,2.42,2.28)))
    tc=k.n('ShaderNodeTexCoord').outputs['Object']; q=k.n('ShaderNodeVectorMath',operation='DISTANCE'); k.pon(q.inputs[0],tc); q.inputs[1].default_value=(.043,-.010,-.35); d=k.m('MULTIPLY',q.outputs['Value'],1/.17); rz=k.ruido(k.mapa(tc,(14,22,1)).outputs[0],1,4,w=k.tiempo(.10))
    u=k.valor([(1,0.),(84,0.),(BLANCO,1.),(n,1.)]); al=k.mr(k.m('ADD',k.m('ADD',k.m('MULTIPLY',u,2.75),d),k.m('MULTIPLY',k.m('SUBTRACT',rz,.5),.55)),1.45,2.45)      # la blancura se cierra en torno al farol, que es lo ultimo que queda
    tr=k.n('ShaderNodeBsdfTransparent'); ms=k.n('ShaderNodeMixShader'); k.pon(ms.inputs[0],al); k.pon(ms.inputs[1],tr.outputs[0]); k.pon(ms.inputs[2],e.outputs[0]); k.pon(out.inputs[0],ms.outputs[0])
    o=malla('Final',[(-.5,-.3,-.35),(.5,-.3,-.35),(.5,.3,-.35),(-.5,.3,-.35)],[(0,1,2,3)],M); o.parent=c; o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False
    juncos((-1.55,-3.3,0),30,.34,(.55,1.15),3,mat('JuncoGris',(.050,.055,.050),.8))
    recorrido(c,[(1,(-.9,-6.2,1.12),(-.2,9,1.12)),(n,(-.62,-4.6,1.02),(-.1,9,1.05))],.008)

from nucleo import *
from espejo import *
AJUSTES=dict(muestras=28)
def construir(s,n):
    # El mismo espejo, el mismo encuadre. «Conozco a Dios, por lo tanto puedo conocer quien soy»: entra el sol, el vaho se abre y la llama aparece.
    M,F=cuarto(n,False); mesa_objetos(True)
    material_vaho(M,n,[(1,.02),(14,.03),(62,.20),(112,.52),(160,.95),(n,1.0)],[(-.17,.42,-.40,-60,95,.0055),(.115,.30,-.44,10,100,.0065),(.215,.47,-.30,-160,60,.005),(-.255,.18,-.45,-120,40,.006),(.03,.33,-.45,40,120,.005)],.975)
    resplandor(F,[(1,9),(50,8),(84,0),(n,0)],.014); vu=luz('POINT',(.07,-.60,1.30),0,tam=.03,color=LLAMA); vu.visible_glossy=False; vu.visible_camera=False; anima(vu.data,'energy',[(1,0),(60,.0),(120,1.5),(n,1.7)])   # la llama devuelta por el espejo tine el laton
    # aura de la llama en el aire del cuarto (solo en el reflejo)
    H=bpy.data.materials.new('Aura'); H.use_nodes=True; N=H.node_tree; N.nodes.remove(N.nodes['Principled BSDF']); Q=Red(N); tc=Q.nodo('ShaderNodeTexCoord'); ln=Q.nodo('ShaderNodeVectorMath',operation='LENGTH'); Q.une(tc.outputs['Object'],ln.inputs[0]); em=Q.nodo('ShaderNodeEmission'); em.inputs[0].default_value=(1,.36,.09,1); Q.une(Q.m('MULTIPLY',Q.m('POWER',Q.rango(ln.outputs['Value'],0,.36,1,0,False),3.6),.85),em.inputs[1]); tr=Q.nodo('ShaderNodeBsdfTransparent'); ad=Q.nodo('ShaderNodeAddShader'); Q.une(em.outputs[0],ad.inputs[0]); Q.une(tr.outputs[0],ad.inputs[1]); Q.une(ad.outputs[0],N.nodes['Material Output'].inputs['Surface'])
    au=plano(.74,(0,-.96,1.30),H); au.rotation_euler=(math.radians(90),0,0); au.visible_camera=False; au.visible_shadow=False; au.visible_diffuse=False
    d=Vector((1,.60,-.235)); so=luz('SUN',tuple(-d*6),0,(0,0,0),.012,(1,.73,.46)); anima(so.data,'energy',[(1,.4),(70,5.4),(n,6.4)])
    ce=Vector((-2.6,-1.68,1.68))-d*1.5; hojas(tuple(ce),tuple(d),n,150,(2.4,2.4),5,.10,.03)
    v=luz('AREA',(-3.1,-1.7,1.9),40,(0,-.6,1.3),1.6,(1,.80,.60),1.8); anima(v.data,'energy',[(1,34),(70,48),(n,55)])
    cielo(None,.16,color=(1,.78,.55)); s.cycles.glossy_bounces=5
    polvo(260,(-.6,-.8,1.5),(2.6,1.5,1.3),.0011,(.03,.01,-.01))
    c=camara(CAM['a'],CAM['am'],36.5,foco=(0,0,1.5),f=2.8); recorrido(c,[(1,CAM['a'],CAM['am']),(n,CAM['b'],CAM['bm'])],.002,foco=False)
    for f in range(1,n+1): c.data.dof.focus_distance=-c.location.y+mezcla(0,.80,suave((f-50)/80)); c.data.dof.keyframe_insert('focus_distance',frame=f)   # el foco cruza el vidrio y llega a la llama
